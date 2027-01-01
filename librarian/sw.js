/* Pluribus with no connection. Made by tools/build_librarian.py from tools/pluribus_sw.js.
   The page and its scripts come fresh when there is a connection and from here when there isn't. The archive's index, once
   somebody has downloaded it (assets/pluribus.js puts it in the cache named below), always comes from here. The model
   file looks after itself: the engine keeps it in the browser's own file store. */
const V = 'dac365db5f', DATA = 'pluribus-data-33b26fe800', SHELL = 'pluribus-shell-' + V, SEEN = 'pluribus-seen-v1', LIST = ["/librarian/", "/assets/fonts/fonts.css?v=6", "/assets/fonts/text-all.css?v=1", "/assets/fonts/plain.css?v=1", "/assets/deco.css?v=2fd9b7ca", "/assets/study.css?v=2f50703b", "/assets/plx.css?v=a0f1bbc5", "/assets/beside.css?v=c637966d", "/assets/pluribus.svg?v=ebe17f9c", "/assets/pluribus.css?v=c577966b", "/assets/one.css?v=c46310b0", "/assets/pluribus.js?v=927c7970", "/assets/one.js?v=8b7cbfa1", "/assets/deco.js?v=aa4e567d", "/assets/app.js?v=da62e346", "/assets/study.js?v=f15dca6d", "/assets/extras.js?v=218ce6d9", "/assets/music.js?v=dbe3f605", "/assets/pluribus/wllama.js", "/assets/pluribus/prompts.js?v=dd671ce5", "/librarian/app.webmanifest", "/librarian/canon.json?v=563cdd55fd", "/assets/app/pluribus-192.png"];
self.addEventListener('install', (e) => e.waitUntil(caches.open(SHELL).then((c) => Promise.all(LIST.map((u) => c.add(new Request(u, { cache: 'no-cache' })).catch(() => {})))).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((x) => (x.startsWith('pluribus-shell-') && x !== SHELL) || (x.startsWith('pluribus-data-') && x !== DATA)).map((x) => caches.delete(x)))).then(() => self.clients.claim())));
const put = (name, req, res) => { if (res.ok && res.type === 'basic' && res.status === 200) { const copy = res.clone(); caches.open(name).then((c) => c.put(req, copy)).catch(() => {}); } return res; };
self.addEventListener('fetch', (e) => {
  const q = e.request, u = new URL(q.url); if (q.method !== 'GET' || u.origin !== location.origin || u.pathname.startsWith('/api/') || q.headers.has('range')) return;
  if (u.pathname.startsWith('/librarian/data/')) { e.respondWith(caches.open(DATA).then((c) => c.match(u.pathname)).then((hit) => hit || fetch(q))); return; }
  if (q.mode === 'navigate') { e.respondWith(fetch(q).then((r) => put(SHELL, '/librarian/', r)).catch(() => caches.match('/librarian/', { cacheName: SHELL }))); return; }
  if (/^\/assets\//.test(u.pathname) || u.pathname === '/librarian/canon.json') { e.respondWith(caches.match(q).then((hit) => hit || fetch(q).then((r) => put(SEEN, q, r)))); }   // these carry a version in the address, so a kept copy is never an old one
});
