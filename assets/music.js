/* Background music: "Tense Close Quarters", our own track.
   It starts quietly on the first click or key press anywhere (browsers allow no sound before that), fades in, loops,
   and carries on into the next page: it resumes at once, at the point it would have reached (where the browser allows
   sound on a new page without a fresh click; Safari and Firefox need one tap first). The sound switch in the header turns it off, and that is remembered.
   It steps aside while the reader reads aloud or a video plays, and it never starts on a data-saving connection. */
(function () {
  'use strict';
  var SRC = '/assets/audio/tense-close-quarters.m4a?v=1', KEY = 'tia-music', POS = 'tia-music-pos', AT = 'tia-music-at', LIVE = 'tia-music-live', VOL = 0.3;
  function ss(k, v) { try { if (v === undefined) return sessionStorage.getItem(k); if (v === null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v); } catch (e) {} return null; }
  function pref() { try { return localStorage.getItem(KEY) || 'on'; } catch (e) { return 'on'; } }
  function save(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  var a = null, playing = false, stepped = false, fadeT = null;
  var btns = [].slice.call(document.querySelectorAll('[data-snd]'));
  function ui() { btns.forEach(function (b) { b.setAttribute('aria-pressed', playing ? 'true' : 'false'); var l = b.querySelector('span'); if (l) l.textContent = playing ? 'Sound on' : 'Sound off'; }); }
  function ensure() {
    if (a) return a;
    a = new Audio(SRC); a.loop = true; a.preload = 'auto'; a.volume = 0;
    // where it was when the last page closed, plus the time the new page took to load, so it sounds unbroken
    var t = parseFloat(ss(POS)) || 0, at = parseFloat(ss(AT)) || 0;
    if (t && at && Date.now() - at < 60000) t += (Date.now() - at) / 1000;
    if (t) a.addEventListener('loadedmetadata', function () { if (a.duration) a.currentTime = t % a.duration; }, { once: true });
    return a;
  }
  function fade(to, ms, done) {
    clearInterval(fadeT); var from = a.volume, n = 0, steps = Math.max(1, Math.round(ms / 40));
    fadeT = setInterval(function () { n++; a.volume = Math.max(0, Math.min(1, from + (to - from) * n / steps)); if (n >= steps) { clearInterval(fadeT); if (done) done(); } }, 40);
  }
  function play(ms) { ensure(); var p = a.play(); playing = true; ui(); if (p && p.catch) p.catch(function () { playing = false; ui(); }); fade(VOL, ms || 2200); }
  function stop(keep) { if (!a) { playing = false; ui(); return; } fade(0, 500, function () { a.pause(); }); if (!keep) playing = false; ui(); }
  var saveData = navigator.connection && navigator.connection.saveData;
  // the first click or key press anywhere starts it, unless it was switched off or the click was on a player
  function inMedia(el) { return el && el.closest && el.closest('[data-snd], [data-rd-listen], .rd-mini, video, audio, iframe, [data-quiz], .yt, .dsp-film'); }
  function first(e) {
    document.removeEventListener('pointerdown', first, true); document.removeEventListener('keydown', first, true);
    if (playing || pref() === 'off' || saveData || inMedia(e.target)) return;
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
  addEventListener('pagehide', function () {
    if (a && playing && !stepped) { ss(POS, String(a.currentTime)); ss(AT, String(Date.now())); ss(LIVE, '1'); } else ss(LIVE, null);
  });
  // it was playing on the page before: carry straight on (if the browser refuses, the next click or key starts it)
  // no fade-in when carrying on: it should sound as if it never stopped
  if (ss(LIVE) === '1' && pref() !== 'off' && !saveData) { ensure(); a.volume = VOL; play(60); }
  ui();
  // the level of the music, for anything on the page that wants to move with it (cine.js), and the audio context for its
  // interface sounds. The track is only routed through Web Audio after a click or key on this page: a context made without
  // one can start suspended and would silence the music
  var ctx = null, an = null, bins = null;
  function tap() {
    if (an || !a || !playing) { if (ctx && ctx.state === 'suspended') ctx.resume(); return; }
    var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    try { ctx = new AC(); var src = ctx.createMediaElementSource(a); an = ctx.createAnalyser(); an.fftSize = 256; an.smoothingTimeConstant = 0.7;
      src.connect(an); an.connect(ctx.destination); bins = new Uint8Array(an.frequencyBinCount); if (ctx.state === 'suspended') ctx.resume(); } catch (e) { an = null; }
  }
  document.addEventListener('pointerdown', function () { setTimeout(tap, 0); }, true);
  document.addEventListener('keydown', function () { setTimeout(tap, 0); }, true);
  window.TIAMusic = {
    playing: function () { return playing && !stepped && !!a && !a.paused; },
    level: function () { if (!an || !this.playing()) return 0; an.getByteFrequencyData(bins); var s = 0; for (var i = 1; i < 14; i++) s += bins[i]; return s / (13 * 255); },
    ctx: function () { return an && ctx && ctx.state === 'running' ? ctx : null; }
  };
})();
