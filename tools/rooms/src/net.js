/* Talking to a relay: three plain requests and one socket that only ever says "there is something new". */
export class Net {
  constructor(base) { this.base = base; }
  url(L, op) { return (L.relay || this.base) + '/api/room/' + L.id + '/' + op; }
  async call(L, op, init, q) {
    const c = new AbortController(), t = setTimeout(() => c.abort(), 25000); let r;
    try { r = await fetch(this.url(L, op) + (q || ''), { ...init, headers: { authorization: 'Bearer ' + L.token }, credentials: 'omit', referrerPolicy: 'no-referrer', cache: 'no-store', signal: c.signal }); } catch (e) { const x = new Error('offline'); x.code = 'offline'; throw x; } finally { clearTimeout(t); }
    let o = {}; try { o = await r.json(); } catch (e) {} if (!r.ok) { const x = new Error(o.error || 'relay'); x.code = o.error || 'relay'; throw x; } return o;
  }
  open(L) { return this.call(L, 'open', { method: 'POST' }); }
  put(L, blob) { return this.call(L, 'put', { method: 'POST', body: blob }); }
  get(L, after) { return this.call(L, 'get', {}, '?after=' + after); }
  live(L, f) { try { const w = new WebSocket(this.url(L, 'live').replace(/^http/, 'ws'), ['tia-room', L.token]); w.onmessage = f; return w; } catch (e) { return null; } }
}
