// A meeting point for people who carry the archive (/carry/). Two browsers can't find each other by themselves, so each leaves a sealed
// note here and picks up the other's; after that they talk directly and this is out of it. It speaks the small part of the Nostr
// relay language that Trystero uses, keeps nothing on disk, and is one of several: the page also asks public relays we don't run.
const MAXMSG = 64 * 1024;
export async function meetRoute(request, env) {
  if (request.headers.get('upgrade') !== 'websocket') return new Response('A meeting point for the archive’s carriers. It answers WebSockets.', { status: 426, headers: { 'content-type': 'text/plain; charset=utf-8' } });
  return env.MEET.get(env.MEET.idFromName('one')).fetch(request);
}
export const fits = (f, ev) => (!f.kinds || f.kinds.includes(ev.kind)) && (!f.since || ev.created_at >= f.since) && Object.entries(f).every(([k, v]) => k[0] !== '#' || ev.tags.some((t) => t[0] === k.slice(1) && v.includes(t[1])));
export function clean(f) { const o = {}; if (Array.isArray(f.kinds)) o.kinds = f.kinds.slice(0, 40).map(Number); if (f.since) o.since = Number(f.since); for (const k of Object.keys(f)) if (/^#[a-zA-Z]$/.test(k) && Array.isArray(f[k])) o[k] = f[k].slice(0, 40).map((x) => String(x).slice(0, 100)); return o; }
export class Meet {
  constructor(state) { this.state = state; }
  async fetch() { const [a, b] = Object.values(new WebSocketPair()); if (this.state.getWebSockets().length > 4000) return new Response('Full', { status: 503 }); this.state.acceptWebSocket(b); b.serializeAttachment({ s: {}, n: 0, t: 0 }); return new Response(null, { status: 101, webSocket: a }); }
  webSocketMessage(ws, raw) {
    if (typeof raw !== 'string' || raw.length > MAXMSG) return ws.close(1009, 'Too long'); let m; try { m = JSON.parse(raw); } catch (e) { return; } if (!Array.isArray(m)) return;
    const st = ws.deserializeAttachment() || { s: {}, n: 0, t: 0 }, now = Math.floor(Date.now() / 1e4); if (st.t !== now) { st.t = now; st.n = 0; } if (++st.n > 300) return ws.close(1008, 'Slow down');      // 300 notes in ten seconds is a machine gone wrong
    const keep = () => { try { ws.serializeAttachment(st); return true; } catch (e) { return false; } };
    if (m[0] === 'REQ') { const id = String(m[1]).slice(0, 64); st.s[id] = m.slice(2, 6).filter((f) => f && typeof f === 'object').map(clean); if (!keep()) { delete st.s[id]; keep(); return ws.send(JSON.stringify(['CLOSED', id, 'error: too many topics'])); } ws.send(JSON.stringify(['EOSE', id])); return; }
    if (m[0] === 'CLOSE') { delete st.s[String(m[1])]; keep(); return; }
    if (m[0] === 'EVENT') { const ev = m[1]; keep(); if (!ev || typeof ev.id !== 'string' || !Array.isArray(ev.tags) || !Number.isInteger(ev.kind)) return; ws.send(JSON.stringify(['OK', ev.id, true, '']));
      for (const o of this.state.getWebSockets()) { const s = (o === ws ? st : o.deserializeAttachment() || { s: {} }).s; for (const id in s) if (s[id].some((f) => fits(f, ev))) { try { o.send(JSON.stringify(['EVENT', id, ev])); } catch (e) {} break; } } }
  }
  webSocketClose(ws, code) { try { ws.close(code === 1006 ? 1000 : code); } catch (e) {} }
  webSocketError() {}
}
