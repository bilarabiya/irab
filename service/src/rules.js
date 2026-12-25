export const PARTS = ['role', 'state', 'sign', 'kind', 'subject', 'clause'];
export const ROLES = ['مبتدأ', 'خبر', 'فاعل', 'نائب فاعل', 'مفعول به', 'مفعول به ثان', 'مفعول مطلق', 'نائب عن المفعول المطلق', 'مفعول لأجله', 'مفعول معه', 'ظرف زمان', 'ظرف مكان', 'حال', 'تمييز', 'مستثنى', 'اسم كان', 'خبر كان', 'اسم إن', 'خبر إن', 'اسم لا', 'اسم مجرور', 'مضاف إليه', 'نعت', 'معطوف', 'بدل', 'توكيد', 'منادى', 'ضمير فصل', 'غير ذلك'];
export const ENOUGH = 5;
export const AGREE = 0.8;

const WHO = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
export const isWho = (x) => typeof x === 'string' && WHO.test(x);

export function clean(answer, index) {
  if (!answer || typeof answer !== 'object') return null;
  const { word, rev, say } = answer;
  if (typeof word !== 'string' || !['yes', 'no', 'unsure'].includes(say)) return null;
  const test = Object.hasOwn(index.checks, word);
  if (!test && (!Object.hasOwn(index.words, word) || index.words[word] !== rev)) return null;
  const no = say === 'no' && !test;
  const parts = no && Array.isArray(answer.parts) ? PARTS.filter((p) => answer.parts.includes(p)).join(',') : '';
  const role = no && ROLES.includes(answer.role) ? answer.role : '';
  const why = no && typeof answer.why === 'string' ? [...answer.why.replace(/\s+/g, ' ').trim()].slice(0, 500).join('') : '';
  return { word, rev: test ? '' : rev, say, parts, role, why, test: test ? 1 : 0, good: test && say !== 'unsure' ? Number(index.checks[word] === say) : null };
}
