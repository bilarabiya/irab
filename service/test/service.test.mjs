import { test, before, after } from 'node:test';
import assert from 'node:assert/strict';
import { spawn, execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { randomUUID } from 'node:crypto';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const W = process.env.WRANGLER ?? 'wrangler';
const cwd = new URL('..', import.meta.url).pathname;
const index = JSON.parse(readFileSync(join(cwd, 'src/index.json')));
const ids = Object.keys(index.words);
const [good, bad] = ['yes', 'no'].map((a) => Object.keys(index.checks).filter((c) => index.checks[c] === a));
const home = mkdtempSync(join(tmpdir(), 'irab-'));
const env = { ...process.env, WRANGLER_SEND_METRICS: 'false', CI: '1' };
const base = 'http://127.0.0.1:8791';
let server;
let address = 0;
const call = (path, method = 'GET', body, headers = {}) => fetch(base + path, { method, body: body && (typeof body === 'string' ? body : JSON.stringify(body)), headers: { 'cf-connecting-ip': `10.0.${address >> 8}.${address++ & 255}`, origin: 'https://bilarabiya.github.io', ...headers } });
const send = (who, answers) => call('/answers', 'POST', { who, answers }).then((r) => r.json());
const say = (word, s, more = {}) => ({ word, rev: index.words[word], say: s, ...more });
const results = () => call('/results').then((r) => r.json());

before(async () => {
  execFileSync(W, ['d1', 'execute', 'irab', '--local', '--persist-to', home, '--file', 'schema.sql'], { cwd, env, stdio: 'ignore' });
  server = spawn(W, ['dev', '--port', '8791', '--ip', '127.0.0.1', '--persist-to', home, '--var', 'FRESH:0'], { cwd, env, stdio: 'ignore', detached: true });
  for (let i = 0; i < 100; i++) {
    try {
      if ((await fetch(base + '/results')).ok) return;
    } catch {}
    await new Promise((r) => setTimeout(r, 200));
  }
  throw new Error('the service did not start');
});
after(() => {
  try { process.kill(-server.pid); } catch {}
  rmSync(home, { recursive: true, force: true });
});

test('an answer is saved, and a second one from the same person replaces it', async () => {
  const who = randomUUID();
  assert.deepEqual(await send(who, [say(ids[0], 'yes')]), { saved: [ids[0]] });
  await send(who, [say(ids[0], 'no', { parts: ['sign', 'x', 'role'], role: 'حال', why: '  سبب \n طويل ' })]);
  const r = await results();
  assert.deepEqual(r.words[ids[0]], { yes: 0, no: 1, unsure: 0, roles: { حال: 1 } });
  assert.deepEqual(r.parts, { role: 1, sign: 1 });
  assert.equal(JSON.stringify(r).includes('سبب'), false);
  assert.equal(JSON.stringify(r).includes(who), false);
});

test('answers to an old wording, unknown words and broken requests are refused', async () => {
  const who = randomUUID();
  assert.deepEqual(await send(who, [{ word: ids[1], rev: 'old', say: 'yes' }, say('9999.1', 'yes'), say('constructor', 'yes'), say(ids[1], 'maybe'), null]), { saved: [] });
  for (const body of ['{', { who: 'x', answers: [say(ids[1], 'yes')] }, { who, answers: [] }, { who, answers: Array(26).fill(say(ids[1], 'yes')) }, 'x'.repeat(20001)]) assert.equal((await call('/answers', 'POST', body)).status, 400);
  assert.equal((await results()).words[ids[1]], undefined);
});

test('people who fail the easy words are not counted, and unsure does not harm', async () => {
  const [careless, honest, shy] = [randomUUID(), randomUUID(), randomUUID()];
  const w = ids[2];
  await send(careless, [say(w, 'yes'), ...bad.slice(0, 3).map((c) => say(c, 'yes'))]);
  await send(honest, [say(w, 'no'), ...bad.slice(0, 3).map((c) => say(c, 'no')), say(good[0], 'yes')]);
  await send(shy, [say(w, 'no'), ...bad.slice(0, 3).map((c) => say(c, 'unsure'))]);
  const r = await results();
  assert.deepEqual(r.words[w], { yes: 0, no: 2, unsure: 0 });
  assert.equal(r.people - r.trusted, 1);
});

test('a check answer cannot be changed afterwards', async () => {
  const who = randomUUID();
  const w = ids[3];
  await send(who, [say(w, 'yes'), ...bad.slice(0, 3).map((c) => say(c, 'yes'))]);
  await send(who, bad.slice(0, 3).map((c) => say(c, 'no')));
  assert.equal((await results()).words[w], undefined);
});

test('many answers without any easy word are not counted', async () => {
  await send(randomUUID(), ids.slice(20, 32).map((w) => say(w, 'yes')));
  assert.equal((await results()).words[ids[20]], undefined);
});

test('a person can delete everything they sent', async () => {
  const who = randomUUID();
  await send(who, [say(ids[5], 'yes'), say(ids[6], 'no')]);
  assert.deepEqual(await (await call('/answers', 'DELETE', { who })).json(), { deleted: 2 });
  assert.equal((await results()).words[ids[5]], undefined);
});

test('only our website may read replies, and floods are stopped', async () => {
  assert.equal((await call('/results')).headers.get('access-control-allow-origin'), 'https://bilarabiya.github.io');
  assert.equal((await call('/results', 'GET', undefined, { origin: 'https://example.com' })).headers.get('access-control-allow-origin'), null);
  assert.equal((await call('/answers', 'OPTIONS')).status, 204);
  assert.equal((await call('/other')).status, 404);
  assert.equal((await fetch(base + '/', { redirect: 'manual' })).headers.get('location'), 'https://bilarabiya.github.io/irab/');
  const who = randomUUID();
  const codes = [];
  for (let i = 0; i < 70; i++) codes.push((await call('/answers', 'POST', { who, answers: [say(ids[7], 'yes')] }, { 'cf-connecting-ip': '10.9.9.9' })).status);
  assert.ok(codes.includes(429));
});
