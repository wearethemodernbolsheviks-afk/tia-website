/* The rules of a room, as a pure function of its log. Every member's device replays the same log and comes to the same result,
   so nobody has to be trusted to count the votes, and there is nobody who could overrule them. No clock and no randomness here:
   time is the number the relay stamped on each entry. */
export const WEEK = 7 * 864e5, MAX_MEMBERS = 50;
export const KINDS = ['question', 'name', 'admit', 'remove', 'rule', 'ttl', 'delegate', 'recall', 'relay', 'close'];
export const fresh = (name, rule) => ({ v: 1, name, rule, ttl: 0, relay: '', delegates: [], knocks: {}, motions: {}, leaving: {}, snap: {}, closed: false });

function goodArg(k, a, S, members) {
  if (k === 'question') return typeof a === 'string' && a.trim().length > 0 && a.length <= 600;
  if (k === 'name') return typeof a === 'string' && a.trim().length > 0 && a.length <= 60;
  if (k === 'admit') return !!S.knocks[a];
  if (k === 'remove') return members.includes(a);
  if (k === 'delegate') return members.includes(a) && !S.delegates.includes(a);
  if (k === 'recall') return S.delegates.includes(a);
  if (k === 'rule') return a === 'any' || a === 'vote';
  if (k === 'ttl') return [0, 1, 24, 168, 720].includes(a);
  if (k === 'relay') return typeof a === 'string' && a.length <= 200 && (a === '' || /^https:\/\/[a-z0-9.-]+(:\d+)?$/i.test(a) || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(a));
  return k === 'close' && a === 1;
}
/* A majority of everyone in the room, not of those who happen to vote. The person a removal is about does not vote on it. */
export function count(m, members) {
  const el = members.filter((x) => !(m.k === 'remove' && x === m.a)); let yes = 0, no = 0;
  for (const x of el) { if (m.votes[x] === 1) yes++; else if (m.votes[x] === 0) no++; }
  return { of: el.length, yes, no, need: Math.floor(el.length / 2) + 1 };
}
/* Settle everything that can be settled at this moment of the log. Returns what happened, for the transcript, and a new relay if one was chosen. */
export function settle(S, members, ts) {
  const ev = []; let move = null;
  S.delegates = S.delegates.filter((d) => members.includes(d));
  for (const id of Object.keys(S.motions)) {
    const m = S.motions[id]; if (m.st !== 'open') continue;
    if ((m.k === 'remove' || m.k === 'delegate') && !members.includes(m.a) || m.k === 'recall' && !S.delegates.includes(m.a) || m.k === 'admit' && !S.knocks[m.a]) { m.st = 'moot'; continue; }
    const c = count(m, members);
    if (c.yes >= c.need) {
      m.st = m.k === 'admit' || m.k === 'remove' ? 'passed' : 'done'; m.at = ts; ev.push({ e: 'pass', id, k: m.k, a: m.a });
      if (m.k === 'name') S.name = m.a.trim(); else if (m.k === 'rule') S.rule = m.a; else if (m.k === 'ttl') S.ttl = m.a;
      else if (m.k === 'delegate') S.delegates.push(m.a); else if (m.k === 'recall') S.delegates = S.delegates.filter((d) => d !== m.a);
      else if (m.k === 'close') S.closed = true; else if (m.k === 'relay') { S.relay = m.a; move = id; }
    } else if (c.of - c.no < c.need) { m.st = 'lost'; m.at = ts; ev.push({ e: 'fail', id, k: m.k, a: m.a }); }
    else if (ts - m.ts > WEEK) { m.st = 'lapsed'; m.at = ts; ev.push({ e: 'lapse', id, k: m.k, a: m.a }); }
  }
  const old = Object.keys(S.motions).filter((i) => !['open', 'passed'].includes(S.motions[i].st)); for (const i of old.slice(0, Math.max(0, old.length - 40))) delete S.motions[i];
  return { ev, move };
}
/* An entry written by a member. Returns events, or null if the entry breaks the rules and is to be ignored. */
export function apply(S, members, who, p, ts) {
  if (!p || typeof p !== 'object' || S.closed || !members.includes(who)) return null;
  if (p.t === 'motion') {
    if (typeof p.id !== 'string' || !/^m[0-9a-f]{12}$/.test(p.id) || S.motions[p.id] || !KINDS.includes(p.k) || !goodArg(p.k, p.a, S, members)) return null;
    if (Object.values(S.motions).filter((m) => m.st === 'open').length >= 30) return null;
    if (p.k !== 'question' && Object.values(S.motions).some((m) => (m.st === 'open' || m.st === 'passed') && m.k === p.k && m.a === p.a)) return null;
    S.motions[p.id] = { k: p.k, a: p.a, by: who, ts, st: 'open', votes: { [who]: 1 } };
    if (p.k === 'remove' && p.a === who) S.motions[p.id].votes = {};
    return [{ e: 'motion', id: p.id, k: p.k, a: p.a }];
  }
  if (p.t === 'vote') { const m = S.motions[p.m]; if (!m || m.st !== 'open' || (p.v !== 0 && p.v !== 1) || (m.k === 'remove' && m.a === who)) return null; m.votes[who] = p.v; return []; }
  if (p.t === 'leave') { S.leaving[who] = 1; return [{ e: 'leaving' }]; }
  if (p.t === 'snap') { delete S.snap[p.f]; return []; }
  return null;
}
/* May this member make this change to who is in the room? op: {k:'refresh'} | {k:'add', kid} | {k:'remove', mid} */
export function may(S, members, who, op) {
  if (S.closed || !members.includes(who)) return false;
  if (op.k === 'refresh') return true;
  const passed = (k, a) => Object.values(S.motions).some((m) => m.st === 'passed' && m.k === k && m.a === a);
  if (op.k === 'add') return members.length < MAX_MEMBERS && !!S.knocks[op.kid] && (S.rule === 'any' || S.delegates.includes(who) || passed('admit', op.kid));
  if (op.k === 'remove') return members.includes(op.mid) && op.mid !== who && (!!S.leaving[op.mid] || passed('remove', op.mid));
  return false;
}
export function done(S, op) {
  for (const m of Object.values(S.motions)) if ((op.k === 'add' && m.k === 'admit' && m.a === op.kid || op.k === 'remove' && m.k === 'remove' && m.a === op.mid) && ['open', 'passed'].includes(m.st)) m.st = 'done';
  if (op.k === 'add') { delete S.knocks[op.kid]; S.snap[op.kid] = 1; }
  if (op.k === 'remove') { delete S.leaving[op.mid]; S.knocks = {}; }   // the room moves house, so callers at the old door must ask again
}
