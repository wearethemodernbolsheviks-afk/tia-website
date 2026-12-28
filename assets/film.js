/* The film, full screen and with sound. Anything with data-film opens it; without this script the link goes to the file itself.
   Some servers don't hand out a video in pieces, and iPhones won't play one unless they do. If it hasn't started, the whole file is fetched and played from memory. */
(function () {
  'use strict';
  var A = '/assets/film/what-they-took-av1.mp4', H = '/assets/film/what-they-took.mp4', d = null, v, end, from = null;
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; }
  function tell(on) { document.dispatchEvent(new CustomEvent('tia-film', { detail: on })); }
  /* the whole film into memory, then on from the same second */
  function whole() {
    if (v.dataset.whole) return; v.dataset.whole = 1; if (v.readyState < 2) note('Loading the film…'); var src = v.canPlayType('video/mp4; codecs="av01.0.08M.08, mp4a.40.2"') === 'probably' && !v.error ? A : H;
    fetch(src).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) { var t = v.currentTime || 0, go = d.open && (!v.paused || t === 0) && !v.ended; v.addEventListener('loadedmetadata', function () { if (t) v.currentTime = t; note(''); if (go) play(); }, { once: true }); v.src = URL.createObjectURL(b); v.load(); })
      .catch(function () { delete v.dataset.whole; if (v.readyState < 2) note('The film didn’t load. Check your connection and open it again.'); });
  }
  function play() { var p = v.play(); if (p) p.catch(function () {}); }
  function note(t) { d.querySelector('.fm-note').textContent = t; }
  var CSS = '.fm{position:fixed;inset:0;width:100vw;height:100vh;height:100dvh;max-width:none;max-height:none;margin:0;padding:0;border:0;background:#000;color:#FFE9E4;overflow:hidden}.fm[open]{display:grid;place-items:center}.fm::backdrop{background:#000}' +
    '.fm video{width:100%;height:100%;max-height:100dvh;object-fit:contain;background:#000;display:block}.fm button,.fm a{font:400 17px/1.2 Invariance Text,monospace!important;color:#FFE9E4!important;background:#070102!important;border:1px solid rgba(255,233,228,.45)!important;padding:12px 16px;min-height:44px;cursor:pointer;text-decoration:none!important;display:inline-flex;align-items:center}.fm button:hover,.fm a:hover{background:#FFE9E4!important;color:#070102!important}' +
    '.fm .fm-x{position:absolute;right:max(16px,env(safe-area-inset-right));top:max(16px,env(safe-area-inset-top));z-index:2}.fm-note{position:absolute;left:0;right:0;bottom:22%;margin:0;text-align:center;font:400 17px/1.4 Invariance Text,monospace;pointer-events:none}.fm-end{position:absolute;left:0;right:0;bottom:16%;margin:0;display:flex;flex-wrap:wrap;gap:12px;justify-content:center}.fm-end[hidden]{display:none}';
  function make() {
    var css = el('style'); css.textContent = CSS; document.head.append(css);
    d = el('dialog', 'fm'); d.setAttribute('aria-label', 'What they took, a film of one minute and six seconds'); v = el('video'); v.controls = true; v.playsInline = true; v.preload = 'metadata'; v.poster = '/assets/film/poster.jpg';
    [[A, 'video/mp4; codecs="av01.0.08M.08, mp4a.40.2"'], [H, 'video/mp4; codecs="avc1.64001f, mp4a.40.2"']].forEach(function (s, i) { var o = el('source'); o.src = s[0]; o.type = s[1]; if (i) o.addEventListener('error', whole); v.append(o); });
    var x = el('button', 'fm-x', 'Close'), n = el('p', 'fm-note'); x.type = 'button'; n.setAttribute('role', 'status'); end = el('p', 'fm-end'); end.hidden = true; var a = el('a', '', 'Start with the Manifesto →'), r = el('button', '', 'Watch again'); a.href = '/archive/marx/communist-manifesto/'; r.type = 'button'; end.append(r, a);
    d.append(x, v, n, end); document.body.append(d); fetch(H, { headers: { Range: 'bytes=0-1' } }).then(function (r) { if (r.body && r.body.cancel) r.body.cancel(); if (r.status !== 206) whole(); }).catch(function () {}); x.addEventListener('click', function () { d.close(); }); r.addEventListener('click', function () { v.currentTime = 0; play(); });
    v.addEventListener('ended', function () { end.hidden = false; }); v.addEventListener('play', function () { end.hidden = true; }); v.addEventListener('error', whole);
    d.addEventListener('close', function () { v.pause(); tell(false); if (location.hash === '#film') history.replaceState(null, '', location.pathname + location.search); if (from) from.focus({ preventScroll: true }); });
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  }
  function open(by) { if (!window.HTMLDialogElement) { location.href = H; return; } if (!d) make(); from = by || null; if (!d.open) d.showModal(); tell(true); play(); setTimeout(function () { if (d.open && v.readyState < 1) whole(); }, 7000); }
  document.addEventListener('click', function (e) { var b = e.target.closest('[data-film]'); if (!b || e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); open(b); });
  if (location.hash === '#film') open(); addEventListener('hashchange', function () { if (location.hash === '#film') open(); });
})();
