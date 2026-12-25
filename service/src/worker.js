import index from './index.json';
import { clean, isWho } from './rules.js';

const FRESH = 10 * 60 * 1000;
const TRUSTED = `WITH people AS (
  SELECT who, COUNT(*) AS n, SUM(test) AS tests, COUNT(good) AS judged, COALESCE(SUM(good), 0) AS right FROM answers GROUP BY who
), trusted AS (
  SELECT who FROM people WHERE NOT (judged >= 3 AND right * 3 < judged * 2) AND NOT (n > 10 AND tests < 2)
)`;

const head = (request, env) => {
  const origin = request.headers.get('origin');
  const allowed = env.ORIGINS.split(' ').includes(origin);
  return allowed ? { 'access-control-allow-origin': origin, vary: 'origin' } : { vary: 'origin' };
};
const reply = (body, status, headers) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'x-content-type-options': 'nosniff', ...headers } });

async function read(request) {
  const text = await request.text();
  if (text.length > 20000) return null;
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

async function save(request, env, headers) {
  const body = await read(request);
  if (!isWho(body?.who) || !Array.isArray(body.answers) || !body.answers.length || body.answers.length > 25) return reply({ error: 'bad request' }, 400, headers);
  const good = body.answers.map((a) => clean(a, index)).filter(Boolean);
  const day = new Date().toISOString().slice(0, 10);
  if (good.length) {
    await env.DB.batch(good.map((a) => env.DB.prepare(
      `INSERT INTO answers (who, word, rev, say, parts, role, why, test, good, day) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
       ON CONFLICT (who, word, rev) DO UPDATE SET say = excluded.say, parts = excluded.parts, role = excluded.role, why = excluded.why, day = excluded.day WHERE test = 0`
    ).bind(body.who, a.word, a.rev, a.say, a.parts, a.role, a.why, a.test, a.good, day)));
  }
  return reply({ saved: good.map((a) => a.word) }, 200, headers);
}

async function forget(request, env, headers) {
  const body = await read(request);
  if (!isWho(body?.who)) return reply({ error: 'bad request' }, 400, headers);
  const { meta } = await env.DB.prepare('DELETE FROM answers WHERE who = ?').bind(body.who).run();
  return reply({ deleted: meta.changes }, 200, headers);
}

async function count(env) {
  const [words, parts, roles, totals] = await env.DB.batch([
    env.DB.prepare(`${TRUSTED} SELECT word, rev, say, COUNT(*) AS n FROM answers JOIN trusted USING (who) WHERE test = 0 GROUP BY word, rev, say`),
    env.DB.prepare(`${TRUSTED} SELECT word, rev, parts, COUNT(*) AS n FROM answers JOIN trusted USING (who) WHERE test = 0 AND parts <> '' GROUP BY word, rev, parts`),
    env.DB.prepare(`${TRUSTED} SELECT word, rev, role, COUNT(*) AS n FROM answers JOIN trusted USING (who) WHERE test = 0 AND role <> '' GROUP BY word, rev, role`),
    env.DB.prepare(`${TRUSTED} SELECT (SELECT COUNT(*) FROM people) AS people, (SELECT COUNT(*) FROM trusted) AS trusted, (SELECT COUNT(*) FROM answers WHERE test = 0) AS answers`),
  ]);
  const out = { at: new Date().toISOString(), ...totals.results[0], words: {}, parts: {} };
  const live = (r) => index.words[r.word] === r.rev;
  for (const r of words.results.filter(live)) (out.words[r.word] ??= { yes: 0, no: 0, unsure: 0 })[r.say] = r.n;
  for (const r of parts.results.filter(live)) for (const p of r.parts.split(',')) out.parts[p] = (out.parts[p] ?? 0) + r.n;
  for (const r of roles.results.filter(live)) (out.words[r.word].roles ??= {})[r.role] = r.n;
  return out;
}

async function results(env, headers) {
  const age = env.FRESH === undefined ? FRESH : Number(env.FRESH);
  const old = await env.DB.prepare('SELECT at, body FROM snapshot WHERE id = 1').first();
  const cache = { 'content-type': 'application/json; charset=utf-8', 'cache-control': `public, max-age=${age / 1000}`, ...headers };
  if (old && Date.now() - old.at < age) return new Response(old.body, { headers: cache });
  const body = JSON.stringify(await count(env));
  await env.DB.prepare('INSERT INTO snapshot (id, at, body) VALUES (1, ?1, ?2) ON CONFLICT (id) DO UPDATE SET at = ?1, body = ?2').bind(Date.now(), body).run();
  return new Response(body, { headers: cache });
}

export default {
  async fetch(request, env) {
    const headers = head(request, env);
    const { pathname } = new URL(request.url);
    const { method } = request;
    if (method === 'OPTIONS') return new Response(null, { status: 204, headers: { ...headers, 'access-control-allow-methods': 'GET, POST, DELETE', 'access-control-allow-headers': 'content-type', 'access-control-max-age': '86400' } });
    if (pathname === '/' && method === 'GET') return Response.redirect('https://bilarabiya.github.io/irab/', 302);
    if (pathname === '/results' && method === 'GET') return results(env, headers);
    if (pathname === '/answers' && (method === 'POST' || method === 'DELETE')) {
      const { success } = await env.LIMIT.limit({ key: request.headers.get('cf-connecting-ip') ?? 'none' });
      if (!success) return reply({ error: 'slow down' }, 429, { ...headers, 'retry-after': '60' });
      return method === 'POST' ? save(request, env, headers) : forget(request, env, headers);
    }
    return reply({ error: 'not found' }, 404, headers);
  },
};
