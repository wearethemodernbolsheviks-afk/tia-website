/* Background music: "Tense Close Quarters", our own track.
   It starts quietly on the first click (browsers allow no sound before that), fades in, loops, and carries on into the next
   page from the same place. The Music switch in the bar turns it off, and that is remembered. It steps aside while the reader
   reads aloud or a film plays with sound, comes back after, and never starts by itself on a data-saving connection.
   Carrying on needs the whole file in memory: some servers don't hand out a file in pieces, and then a browser can't jump to a place in it. */
(function () {
  'use strict';
  var SRC = '/assets/audio/tense-close-quarters.m4a?v=1', KEY = 'tia-music', PL = 'tia-music-place', VOL = 0.3;
  var btns = [].slice.call(document.querySelectorAll('[data-snd]')); if (!btns.length || !window.Audio || !document.documentElement.hasAttribute('data-one')) return;   // no switch in the high-contrast view, so no music there either
  function pref() { try { return localStorage.getItem(KEY) || 'on'; } catch (e) { return 'on'; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function place(v) { try { if (v === undefined) return JSON.parse(sessionStorage.getItem(PL)); if (v) sessionStorage.setItem(PL, JSON.stringify(v)); else sessionStorage.removeItem(PL); } catch (e) {} return null; }
  var a = null, on = false, away = false, timer = null, whole = false;       // on: the reader wants it playing. away: something else has the sound
  function ui() { btns.forEach(function (b) { b.hidden = false; b.setAttribute('aria-pressed', on ? 'true' : 'false'); b.title = on ? 'Turn the music off' : 'Turn the music on'; }); }
  function fade(to, ms, then) {
    clearInterval(timer); var from = a.volume, n = 0, k = Math.max(1, Math.round(ms / 40));
    timer = setInterval(function () { n++; a.volume = Math.max(0, Math.min(1, from + (to - from) * n / k)); if (n >= k) { clearInterval(timer); if (then) then(); } }, 40);
  }
  function make() { if (a) return; a = new Audio(); a.loop = true; a.preload = 'auto'; a.volume = 0; a.addEventListener('error', function () { if (a.src && !whole) memory(0); }); }
  /* the whole track into memory, then on from second t (or from a function that says where it should be by now) */
  function memory(t, ms) {
    whole = true;
    fetch(SRC).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (b) {
      a.addEventListener('loadedmetadata', function () { var s = typeof t === 'function' ? t() : t; if (s && a.duration) a.currentTime = s % a.duration; }, { once: true });
      a.src = URL.createObjectURL(b); if (on && !away) go(ms);
    }).catch(function () { whole = false; on = false; ui(); arm(); });
  }
  function go(ms) {
    var p = a.play(); if (ms) fade(VOL, ms); else { clearInterval(timer); a.volume = VOL; }
    if (p && p.catch) p.catch(function (e) { if (e && e.name === 'NotAllowedError') { on = false; ui(); arm(); } else if (e && e.name === 'NotSupportedError' && !whole) memory(0, ms); });
  }
  function start(ms) { make(); on = true; away = false; if (!a.src) a.src = SRC; go(ms || 2200); ui(); }
  function stop() { on = false; away = false; if (a) fade(0, 500, function () { a.pause(); }); ui(); }
  function aside() { if (on && !away) { away = true; fade(0, 300, function () { a.pause(); }); } }
  function back() { if (away) { away = false; if (on && !document.hidden) go(1200); } }
  /* the first click anywhere starts it, unless it was switched off or the click was on something that plays */
  var SKIP = '[data-snd], [data-rd-listen], [data-film], .rd-mini, #rd-mini, video, audio, iframe, .yt', armed = false;
  var saver = navigator.connection && navigator.connection.saveData;
  function first(e) { if (e.type === 'keydown' && e.key !== 'Enter') return; if (e.target.closest && e.target.closest(SKIP)) return; disarm(); if (!on && pref() !== 'off') start(); }
  function arm() { if (armed || saver || pref() === 'off') return; armed = true; document.addEventListener('click', first, true); document.addEventListener('keydown', first, true); }
  function disarm() { armed = false; document.removeEventListener('click', first, true); document.removeEventListener('keydown', first, true); }
  btns.forEach(function (b) { b.addEventListener('click', function () { disarm(); if (on) { save('off'); stop(); } else { save('on'); start(600); } }); });
  /* reading aloud, and anything else with sound. The silent loops behind the titles don't count */
  document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('[data-rd-listen], .rd-mini [data-a="play"]')) { if (away) back(); else aside(); } }, true);
  function loud(m) { return m && m !== a && !m.muted && m.volume > 0; }
  document.addEventListener('play', function (e) { if (loud(e.target)) aside(); }, true);
  ['pause', 'ended'].forEach(function (n) { document.addEventListener(n, function (e) { if (e.target !== a && !e.target.muted) back(); }, true); });
  addEventListener('blur', function () { setTimeout(function () { var x = document.activeElement; if (x && x.tagName === 'IFRAME' && /youtu/.test(x.src)) aside(); }, 0); });
  document.addEventListener('visibilitychange', function () { if (!a || !on || away) return; if (document.hidden) a.pause(); else go(400); });
  /* into the next page: where it was, and when */
  addEventListener('pagehide', function () { place(a && on && !away ? { t: a.currentTime, at: Date.now() } : null); });
  addEventListener('pageshow', function (e) { if (e.persisted && a && on && !away) go(400); });
  var p = place(); ui();
  if (p && pref() !== 'off' && Date.now() - p.at < 60000) { make(); on = true; ui(); memory(function () { return p.t + (Date.now() - p.at) / 1000; }, 250); } else arm();
})();
