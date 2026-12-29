/* One room on one device. No DOM in here: storage, network and clock are handed in, so the tests can run a whole
   assembly in Node. Encryption between members is MLS (RFC 9420) from ts-mls, with the hybrid X25519 + ML-KEM-768 suite.

   What travels: every entry on the relay is  iv(12) + AES-256-GCM(lane key, kind(1) + epoch(8) + length(4) + body + zero padding).
   That outer layer hides from the relay what sort of entry it is. The body of a member's entry is an MLS PrivateMessage, which is
   what keeps it from people who merely hold an old link. */
import * as M from 'ts-mls';
import { fresh, apply, settle, may, done, MAX_MEMBERS } from './council.js';

export const SUITE = 'MLS_256_XWING_AES128GCM_SHA256_Ed25519';
const te = new TextEncoder(), td = new TextDecoder();
const KNOCK = 1, MLS = 2, DAY = 864e5;
export const b64 = (u) => { let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
export const un64 = (s) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
export const b64u = (u) => b64(u).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export const un64u = (s) => un64(s.replace(/-/g, '+').replace(/_/g, '/'));
export const hex = (u) => [...u].map((x) => x.toString(16).padStart(2, '0')).join('');
export const rnd = (n) => crypto.getRandomValues(new Uint8Array(n));
export const sha = async (u) => new Uint8Array(await crypto.subtle.digest('SHA-256', u));
export const newId = (p) => p + hex(rnd(6));
const cut = (s, n) => String(s == null ? '' : s).replace(/[\u0000-\u0008\u000b-\u001f\u202a-\u202e\u2066-\u2069]/g, '').trim().slice(0, n);

/* Nobody can change the key behind a name: a member's leaf keeps the identity and the signing key it came in with. */
const same = (a, b) => a.length === b.length && a.every((x, i) => x === b[i]);
const authService = { batchSize: 32, async validateCredentialBatch(bs) {
  for (const c of bs.flat()) { if (c.credential.credentialType !== M.defaultCredentialTypes.basic) return { kind: 'error', error: 'credential' };
    if (c.oldCredential && !(same(c.signaturePublicKey, c.oldCredential.signaturePublicKey) && same(c.credential.identity, c.oldCredential.credential.identity))) return { kind: 'error', error: 'changed identity' }; }
  return { kind: 'ok' }; } };
let ctx_ = null;
export async function mls() {
  if (!ctx_) ctx_ = { cipherSuite: await M.getCiphersuiteImpl(SUITE), authService, clientConfig: { keyRetentionConfig: { retainKeysForGenerations: 0, retainKeysForEpochs: 0, maximumForwardRatchetSteps: 2000 }, lifetimeConfig: M.defaultLifetimeConfig, keyPackageEqualityConfig: M.defaultKeyPackageEqualityConfig, paddingConfig: { kind: 'padUntilLength', padUntilLength: 0 } } };
  return ctx_;
}

/* ---------- lanes: an address, a key and a token, all from one secret ---------- */
export async function lane(secret, relay) {
  const k = await crypto.subtle.importKey('raw', secret, 'HKDF', false, ['deriveBits']);
  const d = async (info, n) => new Uint8Array(await crypto.subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt: te.encode('tia council rooms 1'), info: te.encode(info) }, k, n * 8));
  return { s: b64(secret), relay: relay || '', id: hex(await d('address', 16)), token: b64u(await d('token', 32)), key: await crypto.subtle.importKey('raw', await d('key', 32), 'AES-GCM', false, ['encrypt', 'decrypt']) };
}
async function wrap(L, kind, epoch, body) {
  const need = 13 + body.length; let size = 512; while (size < need) size *= 2;       // sizes come in steps, so length says little
  if (size > 524288 && need <= 716800) size = 716800;
  const p = new Uint8Array(size), v = new DataView(p.buffer); p[0] = kind; v.setBigUint64(1, BigInt(epoch)); v.setUint32(9, body.length); p.set(body, 13);
  const iv = rnd(12), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, L.key, p)), o = new Uint8Array(12 + c.length); o.set(iv); o.set(c, 12); return o;
}
async function unwrap(L, u) {
  const p = new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: u.subarray(0, 12) }, L.key, u.subarray(12))), v = new DataView(p.buffer), n = v.getUint32(9);
  return { kind: p[0], epoch: Number(v.getBigUint64(1)), body: p.slice(13, 13 + n) };
}
const pack = (a, b) => { const o = new Uint8Array(4 + a.length + b.length); new DataView(o.buffer).setUint32(0, a.length); o.set(a, 4); o.set(b, 4 + a.length); return o; };
const unpack = (u) => { const n = new DataView(u.buffer, u.byteOffset).getUint32(0); return [u.slice(4, 4 + n), u.slice(4 + n)]; };

/* ---------- people ---------- */
const midOf = async (pub) => hex((await sha(pub)).subarray(0, 8));
async function newcomer(name) {
  const ctx = await mls(), identity = te.encode(JSON.stringify({ n: cut(name, 32) || 'Comrade' }));
  const kp = await M.generateKeyPackage({ credential: { credentialType: M.defaultCredentialTypes.basic, identity }, cipherSuite: ctx.cipherSuite });
  const pub = M.encode(M.keyPackageEncoder, kp.publicPackage);
  return { pub: b64(pub), priv: b64(M.encode(M.privateKeyPackageEncoder, kp.privatePackage)), mid: await midOf(kp.publicPackage.leafNode.signaturePublicKey), kid: hex((await sha(pub)).subarray(0, 12)), raw: kp };
}

export class Room {
  /* env: { net: {open, put, get}, save(rec, msgs, dropIds), now(), pace } */
  constructor(env, rec, msgs) { this.env = env; this.r = rec; this.msgs = msgs || []; this.g = null; this.L = null; this.q = Promise.resolve(); this.dirty = []; this.dropped = []; this.on = () => {}; this.wait = {}; this.online = true; }

  static async create(env, { name, who, rule, relay }) {
    const ctx = await mls(), me = await newcomer(who), secret = rnd(32);
    const g = await M.createGroup({ context: ctx, groupId: rnd(16), keyPackage: me.raw.publicPackage, privateKeyPackage: me.raw.privatePackage });
    const S = fresh(cut(name, 60) || 'Council', rule === 'any' ? 'any' : 'vote'); S.relay = relay || '';
    const R = new Room(env, { id: newId('r'), v: 1, lane: { s: b64(secret), relay: relay || '' }, cursor: 0, S, me: { mid: me.mid, name: cut(who, 32) || 'Comrade' }, phase: 'in', out: [], made: env.now(), seen: 0, fresh: env.now(), label: S.name });
    await R.setG(g); await R.lanes(); await R.net('open'); R.note('sys', { x: 'made' }, env.now()); await R.save(); return R;
  }
  /* Ask to be let in. Nothing is readable until a member's device has added this device's keys. */
  static async knock(env, { secret, relay, who, note }) {
    const me = await newcomer(who), R = new Room(env, { id: newId('r'), v: 1, lane: { s: b64(secret), relay: relay || '' }, cursor: 0, S: null, me: { mid: me.mid, name: cut(who, 32) || 'Comrade', kid: me.kid, pub: me.pub, priv: me.priv }, phase: 'knocking', out: [], made: env.now(), seen: 0, label: 'Waiting to be let in' });
    await R.lanes(); const old = await R.net('get', 0); R.r.cursor = old.last;         // a wrong or dead link fails here, before anything is said
    const blob = await wrap(R.L, KNOCK, 0, te.encode(JSON.stringify({ n: R.r.me.name, x: cut(note, 200), kp: me.pub })));
    await R.net('put', blob); await R.save(); return R;
  }
  static async load(env, rec, msgs) { const R = new Room(env, rec, msgs); await R.lanes(); if (rec.g) await R.setG(M.decode(M.clientStateDecoder, un64(rec.g)), true); return R; }

  async lanes() { this.L = await lane(un64(this.r.lane.s), this.r.lane.relay); }
  net(op, x) { return this.env.net[op](this.L, x); }
  async setG(g, clean) {
    this.g = g; if (!clean) this.gd = true;
    if (this.mapE !== g.groupContext.epoch) {
      this.mapE = g.groupContext.epoch; const by = {}, who = {}, tree = g.ratchetTree;
      for (let i = 0; i < tree.length; i += 2) { const n = tree[i]; if (!n || !n.leaf) continue; const mid = await midOf(n.leaf.signaturePublicKey); let nm = 'Comrade'; try { nm = cut(JSON.parse(td.decode(n.leaf.credential.identity)).n, 32) || nm; } catch (e) {} by[i / 2] = mid; who[mid] = { name: nm, leaf: i / 2, key: n.leaf.signaturePublicKey }; }
      this.byLeaf = by; this.people = who;
    }
  }
  get members() { return Object.keys(this.byLeaf || {}).map((i) => this.byLeaf[i]); }
  get epoch() { return this.g ? Number(this.g.groupContext.epoch) : -1; }
  nameOf(mid) { const p = (this.people || {})[mid] || (this.r.past || {})[mid]; return p ? p.name : 'someone who has left'; }
  safety() { return this.g ? this.g.keySchedule.epochAuthenticator.slice(0, 8) : null; }
  link() { return b64u(un64(this.r.lane.s)) + (this.r.lane.relay ? '~' + b64u(te.encode(this.r.lane.relay)) : ''); }
  static readLink(s) { const m = /^#?([A-Za-z0-9_-]{43})(?:~([A-Za-z0-9_-]+))?$/.exec(String(s).trim().replace(/^.*#/, '')); if (!m) return null; try { const relay = m[2] ? td.decode(un64u(m[2])) : ''; if (relay && !/^https?:\/\/[a-z0-9.:-]+$/i.test(relay)) return null; return { secret: un64u(m[1]), relay }; } catch (e) { return null; } }

  note(kind, o, ts, id) { const m = { id: id || newId('n'), n: (this.r.count = (this.r.count || 0) + 1), kind, ts, ...o }; this.msgs.push(m); this.dirty.push(m); return m; }
  async save() {
    if (this.g && this.gd) { this.r.g = b64(M.encode(M.clientStateEncoder, this.g)); this.gd = false; }
    const d = this.dirty, x = this.dropped; this.dirty = []; this.dropped = []; await this.env.save(this.r, d, x); this.on();
  }
  lock(f) { const p = this.q.then(f, f); this.q = p.catch(() => {}); return p; }

  /* ---------- reading the log ---------- */
  sync() { return this.lock(() => this.sync_()); }
  async sync_() {
    if (['out', 'closed', 'lost'].includes(this.r.phase)) return;
    let guard = 0;
    for (;;) {
      if (++guard > 400) break;
      let a; try { a = await this.net('get', this.r.cursor); this.online = true; } catch (e) { if (e.code === 'no_lane' && this.r.phase === 'in') { await this.net('open'); this.restart(); continue; } this.online = false; this.on(); throw e; }
      if (this.r.gen && a.gen !== this.r.gen || a.last < this.r.cursor) { this.r.gen = a.gen; if (this.r.cursor || a.last < this.r.cursor) { this.restart(); continue; } }
      this.r.gen = a.gen;                      // the relay was wiped and began again
      if (this.r.phase === 'in' && a.min > this.r.cursor + 1 && this.r.cursor) this.r.gap = true;
      if (!a.items.length) break;
      let moved = false;
      for (const [seq, ts, b] of a.items) {
        try { moved = await this.entry(seq, ts, un64(b)); } catch (e) { if (this.env.debug) this.env.debug(e); }
        if (moved) break; this.r.cursor = seq;
        if (['out', 'closed', 'lost'].includes(this.r.phase)) break;
      }
      this.prune(); await this.save();
      if (['out', 'closed', 'lost'].includes(this.r.phase)) return;
      if (!moved && !a.more) break;
    }
    await this.flush(); this.duties();
  }
  /* true if the room moved to a new lane */
  async entry(seq, ts, blob) {
    let e; try { e = await unwrap(this.L, blob); } catch (x) { return false; }
    this.last = Math.max(this.last || 0, ts);
    if (e.kind === KNOCK) {
      if (this.r.phase !== 'in') return false;
      const k = JSON.parse(td.decode(e.body)), kid = hex((await sha(un64(k.kp))).subarray(0, 12)), S = this.r.S;
      if (S.closed || S.knocks[kid] || Object.keys(S.knocks).length >= 20 || k.kp.length > 12000) return false;
      const kp = M.decode(M.keyPackageDecoder, un64(k.kp)); if (!kp) return false;
      let n = ''; try { n = cut(JSON.parse(td.decode(kp.leafNode.credential.identity)).n, 32); } catch (x) {}        // the name inside the keys, not the one beside them
      S.knocks[kid] = { n: n || 'Comrade', x: cut(k.x, 200), kp: k.kp, mid: await midOf(kp.leafNode.signaturePublicKey), ts };
      this.note('sys', { x: 'knock', a: n || 'Comrade' }, ts); return false;
    }
    if (e.kind !== MLS) return false;
    const [mb, wb] = unpack(e.body), h = hex(await sha(blob));
    if (this.r.phase === 'knocking' || this.r.phase === 'limbo') return this.arriving(seq, ts, e, mb, wb);
    if (e.epoch > this.epoch && this.r.gap) { this.r.phase = 'lost'; this.note('sys', { x: 'lost' }, ts); return false; }
    const mine = this.r.out.find((o) => o.h === h);
    if (e.epoch !== this.epoch) { if (mine) this.again(mine); return false; }             // sealed for an older room: everyone skips it, and its writer sends it again
    if (mine) {
      this.r.out = this.r.out.filter((o) => o !== mine);
      if (mine.k === 'app') return this.heard(this.r.me.mid, mine.p, seq, ts);
      if (!may(this.r.S, this.members, this.r.me.mid, mine.op)) return false;
      const before = this.people; await this.setG(M.decode(M.clientStateDecoder, un64(mine.next))); return this.changed(mine.op, this.r.me.mid, before, ts);
    }
    const msg = M.decode(M.mlsMessageDecoder, mb);
    if (!msg || msg.wireformat !== M.wireformats.mls_private_message || Number(msg.privateMessage.epoch) !== this.epoch) return false;
    let op = null; const before = this.people;
    const res = await M.processMessage({ context: await mls(), state: this.g, message: msg, callback: (x) => { op = x.kind === 'commit' ? this.judge(this.byLeaf[x.senderLeafIndex], x.proposals) : null; return op ? 'accept' : 'reject'; } });
    const who = this.byLeaf[res.senderLeafIndex]; await this.setG(res.newState);
    if (res.kind === 'applicationMessage') { let p; try { p = JSON.parse(td.decode(res.message)); } catch (x) { return false; } return this.heard(who, p, seq, ts); }
    return res.actionTaken === 'accept' ? this.changed(op, who, before, ts) : false;
  }
  /* What a change to the membership amounts to, or null if the room's own rules forbid it */
  judge(who, props) {
    if (!who || props.length > 1) return null; let op = { k: 'refresh' };
    if (props.length) {
      const p = props[0].proposal;
      if (p.proposalType === M.defaultProposalTypes.add) { const kp = b64(M.encode(M.keyPackageEncoder, p.add.keyPackage)), kid = Object.keys(this.r.S.knocks).find((k) => this.r.S.knocks[k].kp === kp); if (!kid) return null; op = { k: 'add', kid }; }
      else if (p.proposalType === M.defaultProposalTypes.remove) op = { k: 'remove', mid: this.byLeaf[p.remove.removed] };
      else return null;
    }
    return may(this.r.S, this.members, who, op) ? op : null;
  }
  /* The keys turned over. After a removal the whole room moves to an address only those still in it can work out. */
  async changed(op, who, before, ts) {
    const S = this.r.S; for (const o of this.r.out) this.again(o); this.r.out = this.r.out.filter((o) => o.k !== 'commit');
    if (op.k === 'refresh') { if (who === this.r.me.mid) this.r.fresh = this.env.now(); return false; }
    if (op.k === 'add') { if (who === this.r.me.mid) this.adder = op.kid; const n = S.knocks[op.kid]; done(S, op); this.note('sys', { x: 'in', a: n.n, by: who }, ts); this.after(settle(S, this.members, ts), ts); return false; }
    const left = !!S.leaving[op.mid]; this.r.past = { ...(this.r.past || {}), [op.mid]: { name: (before[op.mid] || {}).name } };
    done(S, op); this.note('sys', { x: left ? 'left' : 'removed', a: (before[op.mid] || {}).name }, ts);
    if (op.mid === this.r.me.mid || this.g.groupActiveState.kind === 'removedFromGroup') { this.r.phase = 'out'; this.r.g = null; this.g = null; this.r.out = []; return false; }
    this.after(settle(S, this.members, ts), ts);
    await this.move(await M.mlsExporter(this.g.keySchedule.exporterSecret, 'tia-lane', new Uint8Array(0), 32, (await mls()).cipherSuite), S.relay); return true;
  }
  async move(secret, relay) { this.r.lane = { s: b64(secret), relay: relay || '' }; this.r.cursor = 0; this.r.gen = ''; this.r.gap = false; await this.lanes(); await this.net('open').catch(() => {}); this.movedLane = true; }
  after(res, ts) { for (const v of res.ev) this.note('sys', { x: v.e, a: v.a, k: v.k, m: v.id }, ts); if (this.r.S.closed && this.r.phase === 'in') { this.r.phase = 'closed'; this.r.g = null; this.g = null; this.r.out = []; } this.r.label = this.r.S.name; return res.move; }
  async heard(who, p, seq, ts) {
    const S = this.r.S; if (S.closed) return false;
    if (p.t === 'msg' && typeof p.x === 'string' && p.x.trim() && p.x.length <= 8000) this.note('msg', { by: who, name: this.nameOf(who), x: p.x, re: typeof p.re === 'string' ? p.re.slice(0, 20) : undefined }, ts, this.fresh(p.i));
    else if (p.t === 'img' && typeof p.x === 'string' && /^data:image\/(webp|jpeg);base64,[A-Za-z0-9+/=]+$/.test(p.x)) this.note('img', { by: who, name: this.nameOf(who), x: p.x, c: cut(p.c, 300) }, ts, this.fresh(p.i));
    else if (p.t === 'aud' && typeof p.x === 'string' && /^data:audio\/(webm|mp4|ogg)(;codecs=[a-z0-9.]+)?;base64,[A-Za-z0-9+/=]+$/.test(p.x)) this.note('aud', { by: who, name: this.nameOf(who), x: p.x, d: Math.min(600, Math.max(0, +p.d || 0)) }, ts, this.fresh(p.i));
    else if (p.t === 'ok') { const m = this.msgs.find((y) => y.id === p.i && ['msg', 'img', 'aud'].includes(y.kind)); if (m && m.by !== who) { m.ok = (m.ok || []).filter((x) => x !== who); if (p.v === 1) m.ok.push(who); this.dirty.push(m); } }
    else if (p.t === 'del') { const m = this.msgs.find((y) => y.id === p.i && y.by === who); if (m) { this.drop(m); this.note('sys', { x: 'del', by: who }, ts); } }
    else {
      const mem = this.members, ev = apply(S, mem, who, p, ts);
      if (ev) for (const v of ev) if (v.e === 'motion') this.note('motion', { by: who, name: this.nameOf(who), m: v.id, k: v.k, a: v.a, said: this.say(v.k, v.a) }, ts); else if (v.e === 'job' || v.e === 'did' || v.e === 'poll') this.note('sys', { x: v.e, by: who, a: v.a, m: v.id }, ts); else if (v.e === 'leaving') this.note('sys', { x: 'leaving', by: who }, ts);
    }
    const mv = this.after(settle(S, this.members, ts), ts);
    if (mv && this.g) { await this.move(await M.mlsExporter(this.g.keySchedule.exporterSecret, 'tia-lane', te.encode(mv), 32, (await mls()).cipherSuite), S.relay); return true; }
    return false;
  }
  /* who or what a motion is about, in words, kept because the person may be gone later */
  say(k, a) { const S = this.r.S; return k === 'admit' ? (S.knocks[a] || {}).n : k === 'remove' || k === 'delegate' || k === 'recall' ? this.nameOf(a) : undefined; }
  fresh(i) { return typeof i === 'string' && /^n[0-9a-f]{12}$/.test(i) && !this.msgs.some((m) => m.id === i) ? i : undefined; }
  drop(m) { this.msgs = this.msgs.filter((y) => y !== m); this.dirty = this.dirty.filter((y) => y !== m); this.dropped.push(m.id); }
  tidy() { return this.lock(async () => { const n = this.msgs.length; this.prune(); if (this.msgs.length !== n) await this.save(); }); }   // vanishing goes on without a relay, and after leaving
  prune() { const t = this.r.S && this.r.S.ttl; if (!t) return; const lim = this.env.now() - t * 36e5; for (const m of this.msgs.filter((y) => y.ts < lim && y.kind !== 'motion')) this.drop(m); }

  /* ---------- getting in ----------
     A welcome may come from a change that lost a race, so every welcome is tried, and the one under which a member hands over
     the room's rules (the 'snap' entry) is the real one. */
  async arriving(seq, ts, e, mb, wb) {
    const ctx = await mls(), me = this.r.me; this.c = this.c || (this.r.cands || []).map((x) => ({ g: M.decode(M.clientStateDecoder, un64(x.g)), buf: x.buf }));
    if (wb.length) {
      const w = JSON.parse(td.decode(wb));
      if (w.kid === me.kid) { const m = M.decode(M.mlsMessageDecoder, un64(w.w)); const g = await M.joinGroup({ context: ctx, welcome: m.welcome, keyPackage: M.decode(M.keyPackageDecoder, un64(me.pub)), privateKeys: M.decode(M.privateKeyPackageDecoder, un64(me.priv)) }); this.c.push({ g, buf: [] }); this.r.phase = 'limbo'; this.keepC(); return false; }
    }
    const msg = M.decode(M.mlsMessageDecoder, mb); if (!msg || msg.wireformat !== M.wireformats.mls_private_message) return false;
    for (const c of this.c) {
      if (Number(msg.privateMessage.epoch) !== Number(c.g.groupContext.epoch)) continue;
      let res, gone = false; try { res = await M.processMessage({ context: ctx, state: c.g, message: msg, callback: (x) => { if (x.kind !== 'commit') return 'reject'; gone = x.proposals.some((y) => y.proposal.proposalType === M.defaultProposalTypes.remove); return 'accept'; } }); } catch (x) { continue; }
      await this.setG(c.g); const who = this.byLeaf[res.senderLeafIndex]; c.g = res.newState;
      if (gone) { c.buf = []; this.c = [c]; this.keepC(); await this.move(await M.mlsExporter(c.g.keySchedule.exporterSecret, 'tia-lane', new Uint8Array(0), 32, ctx.cipherSuite), this.r.lane.relay); return true; }
      if (res.kind !== 'applicationMessage') continue;
      let p; try { p = JSON.parse(td.decode(res.message)); } catch (x) { continue; }
      if (p.t !== 'snap' || !p.s || p.s.v !== 1) { c.buf.push([who, p, seq, ts]); continue; }
      this.r.S = p.s; this.r.phase = 'in'; this.r.fresh = 0; this.r.cands = null; delete me.priv; delete me.pub; await this.setG(c.g); this.r.label = p.s.name;
      this.note('sys', { x: 'welcome', a: p.s.name }, ts); const later = c.buf.filter((b) => b[2] > p.at); this.c = null; let mv = false;
      for (const b of [...later, [who, p, seq, ts]]) mv = (await this.heard(...b)) || mv;
      return mv;
    }
    this.keepC(); return false;
  }
  keepC() { this.r.cands = this.c.map((x) => ({ g: b64(M.encode(M.clientStateEncoder, x.g)), buf: x.buf })); }

  /* ---------- writing to the log ---------- */
  again(o) { delete o.sent; if (o.k === 'app') { delete o.h; delete o.blob; } }
  restart() { this.r.cursor = 0; this.r.gap = false; this.r.out = this.r.out.filter((o) => o.k !== 'commit'); for (const o of this.r.out) this.again(o); }
  /* resolves when the entry is on the relay, or is queued because there is no connection */
  say_(p) { return this.lock(async () => { if (this.r.phase !== 'in') return; this.r.out.push({ k: 'app', p, id: p.i || newId('o') }); await this.save(); await this.flush(); }).then(() => this.sync().catch(() => {})); }
  text(x, re) { return this.say_({ t: 'msg', i: newId('n'), x: String(x).slice(0, 8000), re }); }
  image(x, c) { return this.say_({ t: 'img', i: newId('n'), x, c }); }
  sound(x, d) { return this.say_({ t: 'aud', i: newId('n'), x, d }); }
  agree(i, v) { return this.say_({ t: 'ok', i, v }); }
  job(x) { return this.say_({ t: 'job', id: newId('j'), x }); }
  take(j, v) { return this.say_({ t: 'take', j, v }); }
  did(j, v) { return this.say_({ t: 'did', j, v }); }
  nojob(j) { return this.say_({ t: 'nojob', j }); }
  poll(q, o) { return this.say_({ t: 'poll', id: newId('p'), q, o }); }
  suit(p, v) { return this.say_({ t: 'suit', p, v }); }
  nopoll(p) { return this.say_({ t: 'nopoll', p }); }
  erase(i) { return this.say_({ t: 'del', i }); }
  propose(k, a) { return this.say_({ t: 'motion', id: newId('m'), k, a }); }
  vote(m, v) { return this.say_({ t: 'vote', m, v }); }
  leave() { return this.members.length < 2 ? this.lock(async () => { this.r.phase = 'out'; this.r.g = null; this.g = null; await this.save(); }) : this.say_({ t: 'leave' }); }

  async flush() {
    if (this.r.phase !== 'in') return;
    for (const o of [...this.r.out]) {
      if (o.sent) continue;                                                             // on the relay, waiting to be read back
      if (!o.blob) {
        if (o.k !== 'app') continue;
        if (o.p.t === 'snap') { if (!this.r.S.snap[o.p.f]) { this.r.out = this.r.out.filter((y) => y !== o); continue; } o.p.s = this.r.S; o.p.at = this.r.cursor; }
        const m = await M.createApplicationMessage({ context: await mls(), state: this.g, message: te.encode(JSON.stringify(o.p)) });
        await this.setG(m.newState); const blob = await wrap(this.L, MLS, this.epoch, pack(M.encode(M.mlsMessageEncoder, m.message), new Uint8Array(0)));
        if (o.p.t === 'snap') o.p = { t: 'snap', f: o.p.f };
        o.blob = b64(blob); o.h = hex(await sha(blob)); await this.save();             // the used key is gone from storage before the message leaves
      }
      try { await this.net('put', un64(o.blob)); this.online = true; o.blob = ''; o.sent = 1; } catch (e) { this.online = false; if (e.code === 'full' || e.code === 'size') this.r.out = this.r.out.filter((y) => y !== o); break; }
    }
  }
  /* Change who is in the room. The change only counts if it reaches the log first and the rules allow it. */
  change(op) { return this.lock(async () => {
    if (this.r.phase !== 'in' || this.r.out.some((o) => o.k === 'commit') || !may(this.r.S, this.members, this.r.me.mid, op)) return false;
    const props = op.k === 'add' ? [{ proposalType: M.defaultProposalTypes.add, add: { keyPackage: M.decode(M.keyPackageDecoder, un64(this.r.S.knocks[op.kid].kp)) } }] : op.k === 'remove' ? [{ proposalType: M.defaultProposalTypes.remove, remove: { removed: this.people[op.mid].leaf } }] : [];
    const c = await M.createCommit({ context: await mls(), state: this.g, extraProposals: props, ratchetTreeExtension: true });
    const w = c.welcome ? te.encode(JSON.stringify({ kid: op.kid, w: b64(M.encode(M.mlsMessageEncoder, c.welcome)) })) : new Uint8Array(0);
    const blob = await wrap(this.L, MLS, this.epoch, pack(M.encode(M.mlsMessageEncoder, c.commit), w)), next = b64(M.encode(M.clientStateEncoder, c.newState));
    await this.setG(c.newStateOnReject); this.r.out.push({ k: 'commit', id: newId('o'), op, next, blob: b64(blob), h: hex(await sha(blob)) }); await this.save(); await this.flush(); return true;
  }).then((ok) => ok && this.sync().catch(() => {})); }
  /* if another change reaches the log first, duties() tries again until the person is in or the room says no */
  admit(kid) { this.r.want = { ...(this.r.want || {}), [kid]: 1 }; return this.change({ k: 'add', kid }); }

  /* Work any member's device may do for the room: carry out what was decided. Everyone waits a different, random moment, the first
     to reach the log wins, and the rest see it is done. */
  duties() {
    if (this.r.phase !== 'in') return; const S = this.r.S, me = this.r.me.mid, todo = {};
    for (const [k, f] of Object.keys(S.motions).filter((i) => S.motions[i].st === 'passed').map((i) => [i, S.motions[i].k === 'admit' ? { k: 'add', kid: S.motions[i].a } : { k: 'remove', mid: S.motions[i].a }])) if (may(S, this.members, me, f)) todo[k] = [S.motions[k].by === me ? 0 : 1, () => this.change(f)];
    for (const k of Object.keys(this.r.want || {})) if (!S.knocks[k]) delete this.r.want[k]; else if (may(S, this.members, me, { k: 'add', kid: k })) todo['w' + k] = [0, () => this.change({ k: 'add', kid: k })];
    for (const m of Object.keys(S.leaving)) if (may(S, this.members, me, { k: 'remove', mid: m })) todo['l' + m] = [1, () => this.change({ k: 'remove', mid: m })];
    for (const k of Object.keys(S.snap)) todo['s' + k] = [this.adder === k ? 0 : 1, async () => { if (!this.r.S.snap[k] || this.r.out.some((o) => o.p && o.p.t === 'snap')) return; await this.say_({ t: 'snap', f: k }); }];
    if (this.env.now() - (this.r.fresh || 0) > DAY && this.members.length > 1 && !Object.keys(todo).length) todo.fresh = [2, () => this.change({ k: 'refresh' })];
    for (const k of Object.keys(todo)) if (!this.wait[k]) { const [late, f] = todo[k], p = this.env.pace == null ? 1500 : this.env.pace; this.wait[k] = setTimeout(() => { delete this.wait[k]; if (this.r.phase === 'in') Promise.resolve(f()).catch(() => {}); }, late * p * (1 + 3 * Math.random())); }
  }
  stop() { for (const k of Object.keys(this.wait)) clearTimeout(this.wait[k]); this.wait = {}; }
}
export { M, MAX_MEMBERS };
