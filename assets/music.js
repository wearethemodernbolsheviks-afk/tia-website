/* Background music: "Tense Close Quarters", our own track.
   It starts quietly on the first click or key press anywhere (browsers allow no sound before that), fades in, loops,
   and picks up where it left off on the next page. The sound switch in the header turns it off, and that is remembered.
   It steps aside while the reader reads aloud or a video plays, and it never starts on a data-saving connection. */
(function () {
  'use strict';
  var SRC = '/assets/audio/tense-close-quarters.m4a?v=1', KEY = 'tia-music', POS = 'tia-music-pos', VOL = 0.3;
  function pref() { try { return localStorage.getItem(KEY) || 'on'; } catch (e) { return 'on'; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  var a = null, playing = false, stepped = false, fadeT = null;
  var btns = [].slice.call(document.querySelectorAll('[data-snd]'));
  function ui() { btns.forEach(function (b) { b.setAttribute('aria-pressed', playing ? 'true' : 'false'); var l = b.querySelector('span'); if (l) l.textContent = playing ? 'Sound on' : 'Sound off'; }); }
  function ensure() {
    if (a) return a;
    a = new Audio(SRC); a.loop = true; a.preload = 'auto'; a.volume = 0;
    var t = 0; try { t = parseFloat(sessionStorage.getItem(POS)) || 0; } catch (e) {}
    if (t) a.addEventListener('loadedmetadata', function () { if (a.duration) a.currentTime = t % a.duration; }, { once: true });
    return a;
  }
  function fade(to, ms, done) {
    clearInterval(fadeT); var from = a.volume, n = 0, steps = Math.max(1, Math.round(ms / 40));
    fadeT = setInterval(function () { n++; a.volume = Math.max(0, Math.min(1, from + (to - from) * n / steps)); if (n >= steps) { clearInterval(fadeT); if (done) done(); } }, 40);
  }
  function play() { ensure(); var p = a.play(); playing = true; ui(); if (p && p.catch) p.catch(function () { playing = false; ui(); }); fade(VOL, 2200); }
  function stop(keep) { if (!a) { playing = false; ui(); return; } fade(0, 500, function () { a.pause(); }); if (!keep) playing = false; ui(); }
  var saveData = navigator.connection && navigator.connection.saveData;
  // the first click or key press anywhere starts it, unless it was switched off or the click was on a player
  function inMedia(el) { return el && el.closest && el.closest('[data-snd], [data-rd-listen], .rd-mini, video, audio, iframe, [data-quiz], .yt, .dsp-film'); }
  function first(e) {
    document.removeEventListener('pointerdown', first, true); document.removeEventListener('keydown', first, true);
    if (pref() === 'off' || saveData || inMedia(e.target)) return;
    play();
  }
  document.addEventListener('pointerdown', first, true); document.addEventListener('keydown', first, true);
  btns.forEach(function (b) {
    b.addEventListener('click', function () {
      if (playing) { save('off'); stop(); } else { save('on'); play(); }
    });
  });
  // step aside for read-aloud and for anything else that plays sound, and come back after
  function aside() { if (playing && !stepped) { stepped = true; stop(true); } }
  function back() { if (stepped) { stepped = false; if (pref() !== 'off') play(); } }
  document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('[data-rd-listen], .rd-mini [data-a="play"]')) { if (stepped) back(); else aside(); } }, true);
  document.addEventListener('play', function (e) { if (e.target !== a) aside(); }, true);
  document.addEventListener('visibilitychange', function () { if (!a) return; if (document.hidden) { if (playing) a.pause(); } else if (playing && !stepped) a.play().catch(function () {}); });
  addEventListener('pagehide', function () { if (a && playing) { try { sessionStorage.setItem(POS, String(a.currentTime)); } catch (e) {} } });
  ui();
})();
