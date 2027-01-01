// Pluribus, the fast way (/api/fast). The reader's page sends the question and the passages it found; an open model on Cloudflare writes the answer.
// Nothing of it is written down here: no question, no answer, no address. What's kept is how much of the day's free allowance has gone, and a count
// for each reader under a name made from their address and a random word that's thrown away at midnight (UTC).
// The cap is ours and stands below Cloudflare's free 10,000 neurons a day, so this can't run up a bill. The page falls back to the reader's own device.
import { plan, plain, answer } from '../assets/pluribus/prompts.js';
// neurons for a million tokens in and out: developers.cloudflare.com/workers-ai/platform/pricing. If one is retired the next is tried. Change them here.
export const MODELS = [['@cf/google/gemma-4-26b-a4b-it', 9091, 27273], ['@cf/openai/gpt-oss-20b', 18182, 27273], ['@cf/meta/llama-3.1-8b-instruct-fp8-fast', 4119, 34868]];
const SPENT = /neuron|daily free|\b4006\b/i;   // what Cloudflare says when the day's allowance is gone
export const DAY = 9000, EACH = 25;
const json = (o, status) => new Response(JSON.stringify(o), { status: status || 200, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
const tokens = (n) => Math.ceil(n / 3.2), cost = (m, i, o) => (m[1] * i + m[2] * o) / 1e6;
const str = (x, n) => (typeof x === 'string' ? x.slice(0, n) : '');

export function job(b) {        // only what the page may ask for, cut to size
  if (!b || typeof b !== 'object') return null; const q = str(b.q, 400).trim();
  if (b.task === 'plan') return q ? { m: plan(q), max: 80 } : null;
  if (b.task === 'plain') { const line = str(b.line, 700).trim(); return line ? { m: plain({ line, ti: str(b.ti, 160), by: str(b.by, 80), around: str(b.around, 4200) }), max: 300 } : null; }
  if (b.task !== 'answer' || !q || !Array.isArray(b.ps)) return null;
  const ps = b.ps.slice(0, 8).map((p) => ({ by: str(p && p.by, 80), ti: str(p && p.ti, 200), t: str(p && p.t, 1500) })).filter((p) => p.t), said = (Array.isArray(b.said) ? b.said : []).slice(-2).map((x) => ({ q: str(x && x.q, 400), a: str(x && x.a, 420) }));
  return { m: answer({ q, ps, said, cmp: !!b.cmp, back: !!b.back, big: true, wage: !!b.wage, note: str(b.note, 2600) }), max: b.back ? 500 : 1100, full: 1 };
}

// what a piece of the stream says, whichever of the two ways the model has of saying it
export function piece(line) {
  const d = line.trim(); if (!d.startsWith('data:')) return null; const t = d.slice(5).trim(); if (!t || t === '[DONE]') return null;
  try { const o = JSON.parse(t), c = o.choices && o.choices[0], x = c ? (c.delta && c.delta.content) || c.text || '' : typeof o.response === 'string' ? o.response : ''; return { x: typeof x === 'string' ? x : '', u: o.usage || null }; } catch (e) { return null; }
}

export async function fastRoute(request, env, ctx) {
  const led = env.FAST && env.FAST.get(env.FAST.idFromName('day')), tell = (p, o) => led.fetch('https://fast' + p, { method: 'POST', body: JSON.stringify(o) }).then((r) => r.json());
  const who = request.headers.get('cf-connecting-ip') || 'nobody';
  if (!env.AI || !led) return json({ on: false });
  if (request.method === 'GET') return json(await tell('/look', { who }));
  if (request.method !== 'POST') return json({ error: 'method' }, 405);
  const from = request.headers.get('sec-fetch-site'), o = request.headers.get('origin'); if ((from && from !== 'same-origin') || (o && new URL(o).host !== new URL(request.url).host)) return json({ error: 'origin' }, 403);
  const raw = await request.text(); if (raw.length > 24000) return json({ error: 'long' }, 413); let j; try { j = job(JSON.parse(raw)); } catch (e) { j = null; } if (!j) return json({ error: 'bad' }, 400);
  const size = tokens(j.m.reduce((n, x) => n + x.content.length, 0)), most = Math.max(...MODELS.map((m) => cost(m, size, j.max))), t = await tell('/take', { who, est: most, full: !!j.full }); if (!t.ok) return json({ error: t.why }, 429);
  let stream = null, M = null, last = '';
  for (const m of MODELS) {
    try { const r = await env.AI.run(m[0], { messages: j.m, stream: true, max_tokens: j.max, temperature: .35, chat_template_kwargs: { enable_thinking: false } }); stream = r && r.getReader ? r : r && r.body; M = m; if (stream) break; } catch (e) { last = String((e && e.message) || e); if (SPENT.test(last)) { await tell('/shut', {}); break; } }
  }
  if (!stream) { await tell('/settle', { est: most, used: 0, back: !!j.full, who }); return json({ error: SPENT.test(last) ? 'empty' : 'down' }, 503); }
  const rd = stream.getReader(), dec = new TextDecoder(), enc = new TextEncoder(); let buf = '', n = 0, use = null, over = false;
  const done = () => { if (over) return; over = true; const u = use ? cost(M, use.prompt_tokens || size, use.completion_tokens || tokens(n)) : cost(M, size, tokens(n) + 20); ctx.waitUntil(tell('/settle', { est: most, used: Math.min(most * 1.5, u), who })); };
  return new Response(new ReadableStream({
    async pull(c) {
      for (;;) {
        let x; try { x = await rd.read(); } catch (e) { done(); c.close(); return; }
        if (!x.done) buf += dec.decode(x.value, { stream: true }); const l = (x.done ? buf + '\n' : buf).split('\n'); buf = l.pop(); let out = '';
        for (const s of l) { const p = piece(s); if (p) { out += p.x; if (p.u) use = p.u; } } n += out.length; if (out) c.enqueue(enc.encode(out));
        if (x.done) { done(); c.close(); return; } if (out) return;
      }
    }, cancel() { done(); return rd.cancel().catch(() => {}); }
  }), { headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store, no-transform', 'x-content-type-options': 'nosniff', 'x-robots-tag': 'noindex' } });
}

export class Fast {
  constructor(state) { this.sql = state.storage.sql; this.sql.exec('CREATE TABLE IF NOT EXISTS day (d TEXT PRIMARY KEY, used REAL, salt TEXT); CREATE TABLE IF NOT EXISTS who (d TEXT, h TEXT, n INTEGER, small INTEGER, PRIMARY KEY (d, h));'); }
  today() {
    const d = new Date().toISOString().slice(0, 10); let r = this.sql.exec('SELECT * FROM day WHERE d = ?', d).toArray()[0];
    if (!r) { this.sql.exec('DELETE FROM who'); this.sql.exec('DELETE FROM day'); r = { d, used: 0, salt: [...crypto.getRandomValues(new Uint8Array(16))].map((x) => x.toString(16)).join('') }; this.sql.exec('INSERT INTO day VALUES (?, 0, ?)', d, r.salt); } return r;
  }
  async fetch(request) {
    const b = await request.json(), p = new URL(request.url).pathname, t0 = this.today(), h = b.who ? [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t0.salt + b.who)))].slice(0, 12).map((x) => x.toString(16).padStart(2, '0')).join('') : '';
    const t = this.today(), me = h ? this.sql.exec('SELECT n, small FROM who WHERE d = ? AND h = ?', t.d, h).toArray()[0] || { n: 0, small: 0 } : { n: 0, small: 0 }, add = (x) => this.sql.exec('UPDATE day SET used = MAX(0, used + ?) WHERE d = ?', x, t.d);
    if (p === '/look') return json({ on: t.used < DAY - 110, yours: Math.max(0, EACH - me.n) });
    if (p === '/take') {
      if (me.n >= EACH && b.full || me.small >= EACH * 4) return json({ ok: false, why: 'you' }); if (t.used + b.est > DAY) return json({ ok: false, why: 'empty' });
      add(b.est); this.sql.exec('INSERT INTO who VALUES (?, ?, ?, ?) ON CONFLICT(d, h) DO UPDATE SET n = n + excluded.n, small = small + excluded.small', t.d, h, b.full ? 1 : 0, b.full ? 0 : 1); return json({ ok: true });
    }
    if (p === '/settle') { add(b.used - b.est); if (b.back && h) this.sql.exec('UPDATE who SET n = MAX(0, n - 1) WHERE d = ? AND h = ?', t.d, h); return json({ ok: true }); }
    if (p === '/shut') { add(DAY); return json({ ok: true }); }
    return json({ error: 'no' }, 404);
  }
}
