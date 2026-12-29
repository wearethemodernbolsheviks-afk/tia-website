import { spawn } from 'node:child_process'; import { mkdtempSync, rmSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
import { Room, M, mls, b64, un64, hex, sha, lane, rnd } from '../src/engine.js'; import { Net } from '../src/net.js';
import * as C from '../src/council.js';
const BASE = process.env.RELAY || ''; let procs = [];
function relay(port, dir) { return new Promise((ok) => { const p = spawn('node', ['relay.mjs'], { env: { ...process.env, PORT: port, DATA: dir }, stdio: ['ignore', 'pipe', 'inherit'] }); procs.push(p); p.stdout.once('data', () => ok(p)); }); }
const dir = mkdtempSync(join(tmpdir(), 'rl-')), dir2 = mkdtempSync(join(tmpdir(), 'rl-')); let R1 = null; if (!BASE) R1 = await relay(8791, dir); await relay(8792, dir2);
const base = BASE || 'http://localhost:8791';
let pass = 0, fail = 0; const ok = (c, m) => { if (c) pass++; else { fail++; console.log('  FAIL', m); } };
const sleep = (t) => new Promise((r) => setTimeout(r, t)); let skew = 0; const errs = [];
function dev(b = base) { const n = new Net(b), store = { rec: null, msgs: new Map() }; const env = { now: () => Date.now() + skew, pace: 20, debug: (e) => errs.push(now_ + ': ' + e.message), store, down: false,
  net: { open: (L) => env.down ? off() : n.open(L), put: (L, x) => env.down ? off() : n.put(L, x), get: (L, a) => env.down ? off() : n.get(L, a) },
  save: async (rec, ms, del) => { store.rec = JSON.stringify(rec); for (const m of ms) store.msgs.set(m.id, JSON.stringify(m)); for (const d of del) store.msgs.delete(d); } }; const off = () => { const e = new Error('offline'); e.code = 'offline'; return Promise.reject(e); }; return env; }
const reload = (r) => { r.stop(); return Room.load(r.env, JSON.parse(r.env.store.rec), [...r.env.store.msgs.values()].map((x) => JSON.parse(x))); };
const settleAll = async (rs, n = 7) => { for (let i = 0; i < n; i++) { for (const r of rs) await r.sync().catch(() => {}); await sleep(110); } };
const texts = (r) => r.msgs.filter((m) => m.kind === 'msg').map((m) => m.name + ':' + m.x);
const same = (rs, m) => { const f = (r) => JSON.stringify(r.r.S) + r.epoch + r.r.lane.s + hex(r.safety()); ok(rs.every((r) => f(r) === f(rs[0])), 'identical state: ' + m); };
const open = (r, k) => Object.keys(r.r.S.motions).find((i) => r.r.S.motions[i].st === 'open' && (!k || r.r.S.motions[i].k === k));
const join_ = async (via, all, who) => { const j = await Room.knock(dev(), { ...Room.readLink(via.link()), who, note: 'it is me' }); await settleAll([via], 1); const kid = Object.keys(via.r.S.knocks)[0]; await via.propose('admit', kid); await settleAll(all, 1); for (const r of all) if (r !== via && open(r, 'admit')) await r.vote(open(r, 'admit'), 1); await settleAll([...all, j], 5); return j; };
let now_ = ''; const T = async (n, f) => { now_ = n; const t = Date.now(); try { await f(); } catch (e) { fail++; console.log('  THROW', n, e.stack.split('\n').slice(0, 4).join('\n')); } console.log(n, (Date.now() - t) + ' ms'); };

let a, b, c, d;
await T('open a room, knock, vote in, talk', async () => {
  a = await Room.create(dev(), { name: 'Print shop', who: 'Rosa', rule: 'vote' });
  b = await join_(a, [a], 'Karl'); ok(b.r.phase === 'in', 'second member is in'); same([a, b], 'two');
  await a.text('first'); await b.text('second'); await settleAll([a, b], 2); ok(texts(a).join() === 'Rosa:first,Karl:second' && texts(a).join() === texts(b).join(), 'both read both: ' + texts(a) + ' | ' + texts(b));
  c = await join_(a, [a, b], 'Clara'); ok(c.r.phase === 'in', 'third'); ok(texts(c).length === 0, 'a newcomer cannot read what was said before'); same([a, b, c], 'three');
});
await T('admission needs a majority', async () => {
  const j = await Room.knock(dev(), { ...Room.readLink(a.link()), who: 'Stranger' }); await settleAll([a, b, c], 1); const kid = Object.keys(a.r.S.knocks)[0];
  await a.propose('admit', kid); await settleAll([a, b, c, j], 3); ok(j.r.phase === 'knocking', 'one of three is not enough');
  ok((await a.admit(kid)) === false, 'own device refuses'); const m = open(a, 'admit'); await b.vote(m, 0); await c.vote(m, 0); await settleAll([a, b, c, j], 3); ok(a.r.S.motions[m].st === 'lost' && j.r.phase === 'knocking', 'voted down');
  // a cheating client skips its own check: honest devices must refuse the change
  const cheat = await Room.load(dev(), JSON.parse(a.env.store.rec), []); const ctx = await mls();
  const cc = await M.createCommit({ context: ctx, state: cheat.g, ratchetTreeExtension: true, extraProposals: [{ proposalType: M.defaultProposalTypes.add, add: { keyPackage: M.decode(M.keyPackageDecoder, un64(cheat.r.S.knocks[kid].kp)) } }] });
  await put(cheat, cc.commit, { kid, w: b64(M.encode(M.mlsMessageEncoder, cc.welcome)) }); const e0 = b.epoch; await settleAll([b, c], 3); ok(b.epoch === e0 && c.epoch === e0 && b.members.length === 3, 'unlawful admission ignored by everyone');
  await b.text('still working'); await settleAll([b, c], 2); ok(texts(c).includes('Karl:still working'), 'room goes on'); j.stop();
  a = await reload(a);
});
async function put(r, message, w) { const L = await lane(un64(r.r.lane.s), r.r.lane.relay), te = new TextEncoder(), x = M.encode(M.mlsMessageEncoder, message), y = w ? te.encode(JSON.stringify(w)) : new Uint8Array(0);
  const body = new Uint8Array(4 + x.length + y.length); new DataView(body.buffer).setUint32(0, x.length); body.set(x, 4); body.set(y, 4 + x.length);
  let size = 512; while (size < 13 + body.length) size *= 2; const p = new Uint8Array(size), v = new DataView(p.buffer); p[0] = 2; v.setBigUint64(1, BigInt(r.epoch)); v.setUint32(9, body.length); p.set(body, 13); const iv = rnd(12), ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, L.key, p)), o = new Uint8Array(12 + ct.length); o.set(iv); o.set(ct, 12); await r.env.net.put(L, o); return o; }
await T('restart from storage and carry on', async () => {
  await settleAll([a, b, c], 3); a = await reload(a); b = await reload(b); await a.text('after restart'); await settleAll([a, b, c], 3); ok(texts(b).includes('Rosa:after restart') && texts(c).includes('Rosa:after restart'), 'restart'); same([a, b, c], 'after restart');
});
await T('everyone writes at once, while keys turn over', async () => {
  await Promise.all([a.text('x1'), b.text('x2'), c.text('x3'), a.change({ k: 'refresh' }), b.change({ k: 'refresh' }), c.change({ k: 'refresh' }), a.text('x4'), b.text('x5'), c.text('x6')]); await settleAll([a, b, c], 6);
  for (const r of [a, b, c]) for (let i = 1; i < 7; i++) ok(texts(r).filter((t) => t.endsWith(':x' + i)).length === 1, 'x' + i + ' once at ' + r.r.me.name); const xs = (r) => texts(r).filter((t) => /:x\d$/.test(t)).join(); ok(xs(a) === xs(b) && xs(b) === xs(c), 'same order'); same([a, b, c], 'race'); ok([a, b, c].every((r) => !r.r.out.length), 'nothing stuck');
});
await T('work offline, send later', async () => {
  c.env.down = true; await c.text('from the tunnel'); ok(c.r.out.length === 1, 'queued'); await a.change({ k: 'refresh' }); await settleAll([a, b], 2); c = await reload(c); c.env.down = false; await settleAll([a, b, c], 3); ok(texts(a).includes('Clara:from the tunnel') && texts(c).includes('Clara:from the tunnel'), 'delivered'); same([a, b, c], 'offline');
});
await T('motions: name, delegate, recall, vanish, lapse', async () => {
  await a.propose('name', 'Print shop 2'); await settleAll([a, b, c], 1); await b.vote(open(b), 1); await settleAll([a, b, c], 2); ok(c.r.S.name === 'Print shop 2', 'renamed');
  await b.propose('delegate', c.r.me.mid); await settleAll([a, b, c], 1); await a.vote(open(a), 1); await settleAll([a, b, c], 2); ok(a.r.S.delegates.includes(c.r.me.mid), 'delegate');
  d = await Room.knock(dev(), { ...Room.readLink(a.link()), who: 'Dora' }); await settleAll([a, b, c], 1); ok((await a.admit(Object.keys(a.r.S.knocks).find((k) => a.r.S.knocks[k].n === 'Dora'))) === false, 'non-delegate cannot'); await c.admit(Object.keys(c.r.S.knocks).find((k) => c.r.S.knocks[k].n === 'Dora')); await settleAll([a, b, c, d], 5); ok(d.r.phase === 'in', 'delegate lets in'); same([a, b, c, d], 'delegate');
  await d.propose('recall', c.r.me.mid); await settleAll([a, b, c, d], 1); await a.vote(open(a, 'recall'), 1); await b.vote(open(b, 'recall'), 1); await settleAll([a, b, c, d], 2); ok(!d.r.S.delegates.length, 'recalled'); same([a, b, c, d], 'recall');
  await a.propose('question', 'Strike on Friday?'); const m = (await settleAll([a, b, c, d], 1), open(a, 'question')); ok(m, 'asked'); await b.text('gone soon'); const i = b.msgs.find((x) => x.x === 'gone soon').id; await b.erase(i); await settleAll([a, b, c, d], 2); ok(!texts(a).includes('Karl:gone soon'), 'own message withdrawn'); await a.erase((c.msgs.find((x) => x.x === 'x2') || {}).id); await settleAll([a, b, c, d], 1); ok(texts(c).includes('Karl:x2'), "cannot withdraw another's");
});
await T('removal: shut out of everything that follows', async () => {
  const oldLane = JSON.parse(JSON.stringify(b.r.lane)), oldRec = JSON.parse(b.env.store.rec);
  await a.propose('remove', b.r.me.mid); await settleAll([a, b, c, d], 1); await b.vote(open(b, 'remove'), 0); await c.vote(open(c, 'remove'), 1); await settleAll([a, b, c, d], 6);
  ok(b.r.phase === 'out', 'Karl is out: ' + b.r.phase); ok(b.r.g === null && !b.env.store.rec.includes(oldRec.g.slice(0, 200)), 'his keys are gone from storage'); ok(a.members.length === 3 && a.r.lane.s !== oldLane.s, 'new address'); same([a, c, d], 'removal');
  await a.text('without him'); await settleAll([a, c, d], 2); ok(texts(d).includes('Rosa:without him'), 'they go on');
  // he kept a copy of his old device
  const spy = await Room.load({ ...dev(), pace: 1e9 }, { ...oldRec }, []); await spy.sync().catch(() => {}); ok(!texts(spy).some((t) => t.includes('without him')), 'an old copy reads nothing new');
  const L = await lane(un64(a.r.lane.s), a.r.lane.relay), wrong = await lane(un64(oldLane.s), oldLane.relay); let denied = false; try { await a.env.net.get({ ...L, token: wrong.token }, 0); } catch (e) { denied = e.code === 'denied'; } ok(denied, 'old token refused at the new address');
});
await T('leaving, and a second newcomer straight after', async () => {
  await d.leave(); await settleAll([a, c, d], 6); ok(d.r.phase === 'out' && a.members.length === 2, 'Dora left'); same([a, c], 'leave');
  b = await join_(a, [a, c], 'Karl again'); ok(b.r.phase === 'in', 'back by vote'); same([a, b, c], 'rejoin');
  const e = await join_(b, [a, b, c], 'Eve'); ok(e.r.phase === 'in' && a.members.length === 4, 'fourth'); same([a, b, c, e], 'four'); d = e;
});
await T('moving to another relay by vote', async () => {
  await a.propose('relay', 'http://localhost:8792'); await settleAll([a, b, c, d], 1); await b.vote(open(b, 'relay'), 1); await c.vote(open(c, 'relay'), 1); await settleAll([a, b, c, d], 5); ok([a, b, c, d].every((r) => r.r.lane.relay === 'http://localhost:8792'), 'moved'); await d.text('hello from the new relay'); await settleAll([a, b, c, d], 2); ok(texts(a).includes('Eve:hello from the new relay'), 'talks there'); same([a, b, c, d], 'moved');
  ok(Room.readLink('https://x.org/rooms/#' + a.link()).relay === 'http://localhost:8792', 'link carries the relay');
});
await T('a relay that loses everything', async () => {
  const L = await lane(un64(a.r.lane.s), a.r.lane.relay); const { DatabaseSync } = await import('node:sqlite'); const db = new DatabaseSync(join(dir2, L.id + '.db')); db.exec("DELETE FROM log; DELETE FROM sqlite_sequence; UPDATE meta SET v = 'new' WHERE k = 'g'"); db.close();
  await a.text('are you there'); await settleAll([a, b, c, d], 4); ok(texts(d).includes('Rosa:are you there'), 'goes on: ' + texts(d).slice(-1)); same([a, b, c, d], 'wiped relay');
});
await T('jobs, polls, voice notes and agreeing', async () => {
  const x = await Room.create(dev(), { name: 'Jobs', who: 'Rosa', rule: 'any' }), y = await join_(x, [x], 'Karl'), J = (r) => Object.values(r.r.S.jobs || {}), L = (r) => Object.values(r.r.S.polls || {});
  await x.job('Collect the paper'); await settleAll([x, y], 2); const j = Object.keys(y.r.S.jobs)[0]; await y.take(j, 1); await x.take(j, 1); await x.take(j, 0); await settleAll([x, y], 2); ok(J(x)[0].who.join() === y.r.me.mid, 'one person has the job'); await x.did(j, 1); await settleAll([x, y], 2); ok(J(y)[0].ok === x.r.me.mid, 'done');
  await x.poll('Which evening?', ['Tue', 'Wed', 'Sun']); await settleAll([x, y], 2); const p = Object.keys(y.r.S.polls)[0]; await y.suit(p, [2, 1, 9, -1, 1.5, 2]); await y.nopoll(p); await settleAll([x, y], 2); ok(L(x)[0].v[y.r.me.mid].join() === '2,1', 'only real choices count, and only the asker takes it down');
  await x.text('six o’clock?'); await x.sound('data:audio/webm;base64,AAAA', 3); await settleAll([x, y], 2); const m = y.msgs.find((q) => q.kind === 'msg'), a = y.msgs.find((q) => q.kind === 'aud'); ok(a && a.d === 3, 'voice note arrives'); await y.agree(m.id, 1); await x.agree(m.id, 1); await settleAll([x, y], 2); ok(x.msgs.find((q) => q.id === m.id).ok.join() === y.r.me.mid, 'agreed once, and not with yourself');
  await x.say_({ t: 'aud', i: 'n000000000001', x: 'data:text/html;base64,AAAA', d: 1 }); await x.say_({ t: 'job', id: 'j000000000001', x: ' ' }); await settleAll([x, y], 2); ok(y.msgs.filter((q) => q.kind === 'aud').length === 1 && J(y).length === 1, 'nonsense is ignored');
  const z = await join_(x, [x, y], 'Vera'); ok(J(z).length === 1 && L(z).length === 1, 'a newcomer is given the jobs and polls'); same([x, y, z], 'three with jobs'); for (const r of [x, y, z]) r.stop();
});
await T('vanishing messages, closing the room', async () => {
  await a.propose('ttl', 1); await settleAll([a, b, c, d], 1); await b.vote(open(b, 'ttl'), 1); await c.vote(open(c, 'ttl'), 1); await settleAll([a, b, c, d], 2); ok(d.r.S.ttl === 1, 'ttl'); await a.text('brief'); await settleAll([a, b, c, d], 1); ok(texts(d).includes('Rosa:brief'), 'read'); skew = 2 * 36e5; { const ph = d.r.phase; d.r.phase = 'out'; for (const r of [a, b, c, d]) await r.tidy(); d.r.phase = ph; } ok(!texts(d).length && ![...d.env.store.msgs.values()].some((x) => x.includes('brief')), 'gone from storage too'); skew = 0;
  await a.propose('close', 1); await settleAll([a, b, c, d], 1); await b.vote(open(b, 'close'), 1); await c.vote(open(c, 'close'), 1); await settleAll([a, b, c, d], 3); ok([a, b, c, d].every((r) => r.r.phase === 'closed' && !r.g), 'closed everywhere');
});
await T('what the relay holds', async () => {
  const x = await Room.create(dev(), { name: 'SECRETNAME', who: 'WHOEVER', rule: 'any' }); const y = await join1(x); await x.text('PLAINTEXTMARK'); await x.image('data:image/webp;base64,' + b64(rnd(60000)), 'cap'); await settleAll([x, y], 2); ok(y.msgs.some((m) => m.kind === 'img'), 'image arrives');
  const L = await lane(un64(x.r.lane.s), ''), g = await x.env.net.get(L, 0), all = g.items.map((i) => Buffer.from(i[2], 'base64')); ok(!all.some((u) => /SECRETNAME|WHOEVER|PLAINTEXTMARK/.test(u.toString('latin1'))), 'nothing readable'); ok(all.every((u) => [540, 1052, 2076, 4124, 8220, 16412, 32796, 65564, 131100, 262172, 524316, 716828].includes(u.length)), 'only standard sizes');
  let nope = false; const z = await Room.create(dev(), { name: 'z', who: 'z' }); try { await z.env.net.get({ ...L, token: z.L.token }, 0); } catch (e) { nope = e.code === 'denied'; } ok(nope, 'no token, no blobs');
  // tampering
  const bad = Buffer.from(all[all.length - 1]); bad[40] ^= 1; await x.env.net.put(L, new Uint8Array(bad)); await x.env.net.put(L, new Uint8Array(all[2])); await x.env.net.put(L, rnd(540)); await y.text('fine'); await settleAll([x, y], 2); ok(texts(x).includes('Late:fine'), 'junk, copies and altered entries are ignored'); same([x, y], 'tamper');
});
async function join1(x) { const j = await Room.knock(dev(), { ...Room.readLink(x.link()), who: 'Late' }); await settleAll([x], 1); await x.admit(Object.keys(x.r.S.knocks)[0]); await settleAll([x, j], 4); ok(j.r.phase === 'in', 'open door'); return j; }
await T('two people let the same caller in at once', async () => {
  const x = await Room.create(dev(), { name: 'r', who: 'one', rule: 'any' }), y = await join1(x), j = await Room.knock(dev(), { ...Room.readLink(x.link()), who: 'three' }), k = await Room.knock(dev(), { ...Room.readLink(x.link()), who: 'four' }); await settleAll([x, y], 1);
  const id = (n) => Object.keys(x.r.S.knocks).find((q) => x.r.S.knocks[q].n === n); await Promise.all([x.admit(id('three')), y.admit(id('three'))]); await settleAll([x, y, j, k], 3); await Promise.all([x.admit(id('four')), y.admit(id('four')), x.text('hey'), y.text('ho')]); await settleAll([x, y, j, k], 6); ok([j, k].every((r) => r.r.phase === 'in') && x.members.length === 4, 'one of each: ' + x.members.length + j.r.phase + k.r.phase); same([x, y, j, k], 'double admit');
});
await T('twenty in one room', async () => {
  const x = await Room.create(dev(), { name: 'assembly', who: 'm0', rule: 'any' }), all = [x]; for (let i = 1; i < 20; i++) { const j = await Room.knock(dev(), { ...Room.readLink(x.link()), who: 'm' + i }); await x.sync(); await x.admit(Object.keys(x.r.S.knocks)[0]); for (const r of all) r.stop(); await x.sync(); await sleep(30); await x.sync(); await j.sync(); all.push(j); }
  await settleAll(all, 5);
  for (const r of all) await r.sync(); ok(all.every((r) => r.r.phase === 'in' && r.members.length === 20), 'all in'); const t = Date.now(); await all[7].text('to all'); const t2 = Date.now(); await all[3].sync(); console.log('   send', t2 - t, 'ms; read', Date.now() - t2, 'ms; stored', Math.round(all[3].env.store.rec.length / 1024), 'KB'); same(all, 'twenty'); all.forEach((r) => r.stop());
});
console.log(pass + ' checks passed, ' + fail + ' failed'); const u = [...new Set(errs)]; console.log('refusals seen:', u.slice(0, 8)); procs.forEach((p) => p.kill()); rmSync(dir, { recursive: true, force: true }); rmSync(dir2, { recursive: true, force: true }); process.exit(fail ? 1 : 0);
