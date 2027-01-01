// Cloudflare Worker for invariancetech.info.
// Static files are served straight from the repository. This script only runs for
// paths with no matching file: it answers /api/substack, /api/build (when and from which commit the site was built), runs the Cybersyn planning networks (/api/cyb/, see cybersyn.js) and the public board Mass (/api/mass/, see mass.js), counts visits (/api/hit), serves the
// private visitor statistics (/stats, read with the STATS_KEY secret) and the 404 page otherwise.
//
// Visits are counted without cookies and without keeping anyone's IP address: each page view adds one to
// its page and day; a visitor is counted once a day by a salted hash of the day, address and browser,
// which is thrown away after two days. Referring sites are kept by domain only, countries by code.

import { cybRoute, Cybersyn } from './cybersyn.js';
import { roomRoute, RoomLane } from './rooms.js';
import { meetRoute, Meet } from './meet.js';
import { modelRoute } from './model.js';
import { fastRoute, Fast } from './fast.js';
import { massRoute, Mass, MassMedia } from './mass.js';
// written by tools/build_archive.py; if a deploy ever runs without the built archive, this import fails,
// the deploy is refused and the site stays as it was
import { BUILT } from '../archive/_build.js';
export { Cybersyn, RoomLane, Mass, MassMedia, Meet, Fast };

const PUB = 'https://technicalinvariance.substack.com';

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/substack') return substack(request, ctx);
    if (url.pathname.startsWith('/api/cyb/')) return cybRoute(request, env, url);
    if (url.pathname.startsWith('/api/room/')) return roomRoute(request, env, url);
    if (url.pathname.startsWith('/api/mass/')) return massRoute(request, env, url);
    if (url.pathname === '/api/meet') return meetRoute(request, env);
    if (url.pathname === '/api/fast') return fastRoute(request, env, ctx);
    if (url.pathname.startsWith('/api/model/')) return modelRoute(request, url);
    if (url.pathname === '/api/orbits') return orbits();
    if (url.pathname === '/api/hit') return hit(request, env, ctx);
    if (url.pathname === '/api/stats') return statsApi(request, env);
    if (url.pathname === '/api/build') return new Response(JSON.stringify(BUILT), { headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
    if (url.pathname === '/stats' || url.pathname === '/stats/') return new Response(STATS_PAGE, { headers: { 'content-type': 'text/html; charset=utf-8', 'x-robots-tag': 'noindex', 'cache-control': 'no-store' } });
    // "/404" serves 404.html (with auto-trailing-slash, "/404.html" would only redirect there)
    const notFound = await env.ASSETS.fetch(new Request(new URL('/404', url)));
    const headers = new Headers(notFound.headers);
    headers.delete('location');
    return new Response(notFound.body, { status: 404, headers });
  },
};

// Today's satellite orbits for /watching/: the public CelesTrak list, from copies that are renewed several times a day. Passed straight
// through and kept at the edge for six hours; the page picks out what it needs, and has older orbits of its own if nothing answers.
const ORBITS = ['https://raw.githubusercontent.com/PeanutButte7/satellite-globe-proxy/main/snapshots/active.tle', 'https://raw.githubusercontent.com/ztimson/satellites/master/satellites.tle'];
async function orbits() {
  for (const u of ORBITS) {
    try {
      const r = await fetch(u, { headers: { 'User-Agent': 'invariancetech.info' }, cf: { cacheTtl: 21600, cacheEverything: true } });
      if (r.ok && Number(r.headers.get('content-length') || 1e6) > 1e5) return new Response(r.body, { headers: { 'content-type': 'text/plain; charset=utf-8', 'x-content-type-options': 'nosniff', 'cache-control': 'public, max-age=21600' } });
    } catch (e) {}
  }
  return json({ error: 'none' }, 502);
}

async function substack(request, ctx) {
  const cache = caches.default;
  const key = new Request(new URL('/api/substack', request.url).toString());
  const hit = await cache.match(key);
  if (hit) return hit;

  let posts = [];
  try {
    const r = await fetch(`${PUB}/api/v1/archive?sort=new&offset=0&limit=50`, {
      headers: { Accept: 'application/json', 'User-Agent': 'invariancetech.info' },
    });
    if (r.ok) {
      const data = await r.json();
      posts = (Array.isArray(data) ? data : []).map((p) => ({
        title: p.title || '',
        subtitle: p.subtitle || p.description || '',
        date: p.post_date || '',
        url: p.canonical_url || `${PUB}/p/${p.slug}`,
        image: p.cover_image || '',
        paid: Boolean(p.audience && p.audience !== 'everyone'),
      }));
    }
  } catch (e) {}

  if (!posts.length) {
    try {
      const r = await fetch(`${PUB}/feed`, { headers: { 'User-Agent': 'invariancetech.info' } });
      if (r.ok) posts = parseRss(await r.text());
    } catch (e) {}
  }

  const res = new Response(JSON.stringify({ publication: PUB, updated: new Date().toISOString(), posts }), {
    headers: {
      'content-type': 'application/json; charset=utf-8',
      'cache-control': 'public, max-age=900',
    },
  });
  ctx.waitUntil(cache.put(key, res.clone()));
  return res;
}

function parseRss(xml) {
  const text = (s) => (s || '').replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1').replace(/<[^>]+>/g, '').trim();
  const tag = (block, name) => {
    const m = block.match(new RegExp(`<${name}[^>]*>([\\s\\S]*?)</${name}>`));
    return m ? m[1] : '';
  };
  const items = xml.match(/<item>[\s\S]*?<\/item>/g) || [];
  return items.map((it) => {
    const enc = it.match(/<enclosure[^>]+url="([^"]+)"/);
    return {
      title: text(tag(it, 'title')),
      subtitle: text(tag(it, 'description')),
      date: text(tag(it, 'pubDate')),
      url: text(tag(it, 'link')),
      image: enc ? enc[1] : '',
      paid: false,
    };
  });
}


/* ---------------------------------------------------------------- visitor counting */
const BOT = /bot|crawl|spider|slurp|preview|headless|lighthouse|monitor|curl|wget|python|scrapy|facebookexternalhit|embedly/i;

async function hit(request, env, ctx) {
  const ok = new Response(null, { status: 204, headers: { 'cache-control': 'no-store' } });
  if (request.method !== 'POST' || !env.STATS) return ok;
  const ua = request.headers.get('user-agent') || '';
  if (!ua || BOT.test(ua)) return ok;
  let body = {};
  try { body = JSON.parse((await request.text()).slice(0, 2000)); } catch (e) { return ok; }
  let path = String(body.p || '/').slice(0, 200);
  if (!path.startsWith('/') || path.startsWith('/api/') || path.startsWith('/stats')) return ok;
  let ref = '';
  try {
    const h = new URL(String(body.r || '')).hostname.replace(/^www\./, '');
    if (h && !/invariancetech\.info$/.test(h)) ref = h.slice(0, 80);
  } catch (e) {}
  const day = new Date().toISOString().slice(0, 10);
  const ip = request.headers.get('cf-connecting-ip') || '';
  const salt = env.STATS_KEY || 'tia';
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(`${salt}|${day}|${ip}|${ua}`));
  const vh = [...new Uint8Array(buf)].slice(0, 10).map((b) => b.toString(16).padStart(2, '0')).join('');
  const cc = (request.cf && request.cf.country) || '';
  const mob = /Mobi|Android|iPhone|iPad/i.test(ua) ? 'phone' : 'desktop';
  const stub = env.STATS.get(env.STATS.idFromName('main'));
  ctx.waitUntil(stub.fetch('https://stats/hit', { method: 'POST', body: JSON.stringify({ day, path, ref, vh, cc, dev: mob }) }));
  return ok;
}

async function statsApi(request, env) {
  const key = request.headers.get('x-key') || '';
  if (!env.STATS_KEY) return json({ error: 'nokey' }, 503);
  if (!env.STATS) return json({ error: 'nostore' }, 503);
  if (!key || key !== env.STATS_KEY) return json({ error: 'denied' }, 401);
  const stub = env.STATS.get(env.STATS.idFromName('main'));
  const r = await stub.fetch('https://stats/read');
  return new Response(r.body, { headers: { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
}

function json(o, status) {
  return new Response(JSON.stringify(o), { status: status || 200, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
}

export class Stats {
  constructor(state) {
    this.sql = state.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS days (day TEXT PRIMARY KEY, views INTEGER, visitors INTEGER);
      CREATE TABLE IF NOT EXISTS pages (day TEXT, path TEXT, n INTEGER, PRIMARY KEY (day, path));
      CREATE TABLE IF NOT EXISTS refs (day TEXT, host TEXT, n INTEGER, PRIMARY KEY (day, host));
      CREATE TABLE IF NOT EXISTS lands (day TEXT, cc TEXT, n INTEGER, PRIMARY KEY (day, cc));
      CREATE TABLE IF NOT EXISTS devs (day TEXT, dev TEXT, n INTEGER, PRIMARY KEY (day, dev));
      CREATE TABLE IF NOT EXISTS seen (day TEXT, h TEXT, PRIMARY KEY (day, h));`);
  }

  async fetch(request) {
    const u = new URL(request.url);
    if (u.pathname === '/hit') {
      const d = await request.json();
      const fresh = this.sql.exec('INSERT OR IGNORE INTO seen (day, h) VALUES (?, ?)', d.day, d.vh).rowsWritten > 0;
      this.sql.exec('INSERT INTO days (day, views, visitors) VALUES (?, 1, ?) ON CONFLICT(day) DO UPDATE SET views = views + 1, visitors = visitors + ?', d.day, fresh ? 1 : 0, fresh ? 1 : 0);
      this.sql.exec('INSERT INTO pages VALUES (?, ?, 1) ON CONFLICT(day, path) DO UPDATE SET n = n + 1', d.day, d.path);
      if (fresh) {
        if (d.ref) this.sql.exec('INSERT INTO refs VALUES (?, ?, 1) ON CONFLICT(day, host) DO UPDATE SET n = n + 1', d.day, d.ref);
        if (d.cc) this.sql.exec('INSERT INTO lands VALUES (?, ?, 1) ON CONFLICT(day, cc) DO UPDATE SET n = n + 1', d.day, d.cc);
        this.sql.exec('INSERT INTO devs VALUES (?, ?, 1) ON CONFLICT(day, dev) DO UPDATE SET n = n + 1', d.day, d.dev);
        // forget yesterday's visitor hashes; keep counts for about 13 months
        const old = new Date(Date.now() - 2 * 864e5).toISOString().slice(0, 10);
        this.sql.exec('DELETE FROM seen WHERE day < ?', old);
        const far = new Date(Date.now() - 400 * 864e5).toISOString().slice(0, 10);
        for (const t of ['days', 'pages', 'refs', 'lands', 'devs']) this.sql.exec(`DELETE FROM ${t} WHERE day < ?`, far);
      }
      return new Response('ok');
    }
    if (u.pathname === '/read') {
      const since = (n) => new Date(Date.now() - n * 864e5).toISOString().slice(0, 10);
      const rows = (q, ...a) => [...this.sql.exec(q, ...a)];
      const d30 = since(29);
      return Response.json({
        days: rows('SELECT day, views, visitors FROM days WHERE day >= ? ORDER BY day', since(89)),
        total: rows('SELECT SUM(views) AS views, SUM(visitors) AS visitors, MIN(day) AS first FROM days')[0],
        pages: rows('SELECT path, SUM(n) AS n FROM pages WHERE day >= ? GROUP BY path ORDER BY n DESC LIMIT 40', d30),
        refs: rows('SELECT host, SUM(n) AS n FROM refs WHERE day >= ? GROUP BY host ORDER BY n DESC LIMIT 25', d30),
        lands: rows('SELECT cc, SUM(n) AS n FROM lands WHERE day >= ? GROUP BY cc ORDER BY n DESC LIMIT 30', d30),
        devs: rows('SELECT dev, SUM(n) AS n FROM devs WHERE day >= ? GROUP BY dev ORDER BY n DESC', d30),
      });
    }
    return new Response('not found', { status: 404 });
  }
}

const STATS_PAGE = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow"><title>Visitors · TIA</title>
<style>
:root { color-scheme: dark; --ink: #EDE6DC; --mute: #ABA097; --line: #3A1412; --red: #FF2A2A; }
body { margin: 0; background: #070404; color: var(--ink); font: 16px/1.5 system-ui, sans-serif; }
main { max-width: 1100px; margin: 0 auto; padding: 32px 20px 60px; }
h1 { margin: 0 0 4px; font-size: 30px; letter-spacing: 0.04em; }
.mono, th, .k { font-family: ui-monospace, Menlo, monospace; font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--mute); }
form { display: flex; gap: 8px; margin: 24px 0; } input { flex: 1; max-width: 360px; height: 42px; padding: 0 12px; background: #120808; border: 1px solid var(--line); color: #fff; font-size: 16px; }
button { height: 42px; padding: 0 18px; border: 0; background: var(--red); color: #000; font-weight: 700; cursor: pointer; }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1px; background: var(--line); border: 1px solid var(--line); margin: 24px 0; }
.tiles div { background: #0C0606; padding: 14px 16px; } .tiles b { display: block; font-size: 30px; color: #fff; }
svg { width: 100%; height: 200px; display: block; background: #0C0606; border: 1px solid var(--line); }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 24px; margin-top: 28px; }
table { width: 100%; border-collapse: collapse; } td, th { padding: 7px 4px; border-bottom: 1px solid var(--line); text-align: left; } td.n, th.n { text-align: right; font-variant-numeric: tabular-nums; }
td a { color: var(--ink); } .msg { color: #F2C14E; } [hidden] { display: none !important; }
</style></head><body><main>
<h1>Visitors</h1><p class="mono">invariancetech.info · private · no cookies, no addresses kept</p>
<form id="f"><label for="k" class="mono" style="align-self:center">Key</label><input id="k" type="password" autocomplete="current-password"><button>Open</button></form>
<p class="msg" id="m"></p>
<section id="out" hidden>
<div class="tiles" id="t"></div>
<p class="k">Last 90 days · bars: visitors · line: page views</p><svg id="c" viewBox="0 0 900 200" preserveAspectRatio="none"></svg>
<div class="grid">
<div><p class="k">Top pages · 30 days</p><table id="pg"></table></div>
<div><p class="k">Came from · 30 days</p><table id="rf"></table><p class="k" style="margin-top:24px">Countries · 30 days</p><table id="ld"></table><p class="k" style="margin-top:24px">Devices · 30 days</p><table id="dv"></table></div>
</div></section>
</main><script>
var f = document.getElementById('f'), k = document.getElementById('k'), m = document.getElementById('m');
try { k.value = localStorage.getItem('tia-stats-key') || ''; } catch (e) {}
function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
function tab(id, rows, a, b, link) { document.getElementById(id).innerHTML = rows.length ? rows.map(function (r) { var v = esc(r[a] || '(direct)'); return '<tr><td>' + (link ? '<a href="' + esc(r[a]) + '" target="_blank" rel="noopener">' + v + '</a>' : v) + '</td><td class="n">' + r[b] + '</td></tr>'; }).join('') : '<tr><td class="mono">Nothing yet</td></tr>'; }
function load() {
  m.textContent = 'Loading…';
  fetch('/api/stats', { headers: { 'x-key': k.value } }).then(function (r) { return r.json().then(function (j) { return [r.status, j]; }); }).then(function (x) {
    var j = x[1];
    if (j.error === 'denied') { m.textContent = 'That key is not right.'; return; }
    if (j.error === 'nokey') { m.textContent = 'The STATS_KEY secret is not set yet in Cloudflare (Workers > tia-website > Settings > Variables and secrets).'; return; }
    if (j.error) { m.textContent = 'The counter is not available yet.'; return; }
    try { localStorage.setItem('tia-stats-key', k.value); } catch (e) {}
    m.textContent = ''; f.hidden = true; document.getElementById('out').hidden = false;
    var today = new Date().toISOString().slice(0, 10), by = {};
    j.days.forEach(function (d) { by[d.day] = d; });
    var days = []; for (var i = 89; i >= 0; i--) { var dd = new Date(Date.now() - i * 864e5).toISOString().slice(0, 10); days.push(by[dd] || { day: dd, views: 0, visitors: 0 }); }
    var sum = function (n, key) { return days.slice(-n).reduce(function (s, d) { return s + d[key]; }, 0); };
    var tiles = [['Visitors today', (by[today] || {}).visitors || 0], ['Views today', (by[today] || {}).views || 0], ['Visitors · 7 days', sum(7, 'visitors')], ['Visitors · 30 days', sum(30, 'visitors')], ['Views · 30 days', sum(30, 'views')], ['Views · all time', (j.total && j.total.views) || 0]];
    document.getElementById('t').innerHTML = tiles.map(function (t) { return '<div><span class="k">' + t[0] + '</span><b>' + Number(t[1]).toLocaleString() + '</b></div>'; }).join('');
    var mx = Math.max(1, Math.max.apply(null, days.map(function (d) { return d.views; }))), w = 900 / days.length, svg = '', pts = [];
    days.forEach(function (d, i) { var h = d.visitors / mx * 180; svg += '<rect x="' + (i * w + 1) + '" y="' + (195 - h) + '" width="' + (w - 2) + '" height="' + h + '" fill="#FF2A2A" opacity="0.75"><title>' + d.day + ': ' + d.visitors + ' visitors, ' + d.views + ' views</title></rect>'; pts.push((i * w + w / 2) + ',' + (195 - d.views / mx * 180)); });
    svg += '<polyline points="' + pts.join(' ') + '" fill="none" stroke="#F2C14E" stroke-width="2" vector-effect="non-scaling-stroke"/>';
    document.getElementById('c').innerHTML = svg;
    tab('pg', j.pages, 'path', 'n', true); tab('rf', j.refs, 'host', 'n'); tab('ld', j.lands, 'cc', 'n'); tab('dv', j.devs, 'dev', 'n');
  }).catch(function () { m.textContent = 'Could not reach the counter.'; });
}
f.addEventListener('submit', function (e) { e.preventDefault(); load(); });
if (k.value) load();
</script></body></html>`;
