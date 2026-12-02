/* Whose line? One passage a day; five guesses; a clue after each miss. Results and streaks stay in this browser. */
(function () {
  'use strict';
  var box = document.getElementById('wl'); if (!box) return;
  var KEY = 'tia-whose-v1', START = Date.UTC(2026, 11, 1);
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function st() { try { return JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { return {}; } }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  var now = new Date(), day = Math.floor((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - START) / 864e5), num = day + 1;
  fetch('/assets/whose.json').then(function (r) { return r.json(); }).then(function (D) {
    var P = D.p[((day % D.p.length) + D.p.length) % D.p.length], A = D.a, ans = P[1], s = st();
    var g = (s.games || {})[day] || { tries: [], done: false };
    function clues() {
      var a = A[ans], c = [['Written in the', P[2].slice(0, 3) + '0s'], ['Current', a[2]], ['From', P[3]], ['Born in', a[4] || '…']];
      return c.slice(0, Math.min(4, g.tries.length));
    }
    function stats() {
      var gs = s.games || {}, ks = Object.keys(gs).map(Number).sort(function (a, b) { return a - b; }), won = 0, streak = 0;
      ks.forEach(function (k) { if (gs[k].won) won++; });
      for (var k = day; gs[k] && gs[k].won; k--) streak++;
      return '<div class="wl-stats"><span><b>' + ks.filter(function (k) { return gs[k].done; }).length + '</b>played</span><span><b>' + won + '</b>won</span><span><b>' + streak + '</b>day streak</span></div>';
    }
    function grid() { return g.tries.map(function (t) { return t === ans ? '🟩' : '🟥'; }).join(''); }
    function render() {
      var h = '<blockquote class="wl-q">' + esc(P[0]) + '</blockquote><p class="wl-meta"><span>Whose line? No. ' + num + '</span><span>' + (5 - g.tries.length) + ' of 5 guesses left</span></p>';
      h += '<div class="wl-tries">' + [0, 1, 2, 3, 4].map(function (i) { var t = g.tries[i]; return '<i class="' + (t == null ? '' : t === ans ? 'ok' : 'x') + '" title="' + (t == null ? '' : esc(A[t][0])) + '"></i>'; }).join('') + '</div>';
      var cl = clues();
      if (cl.length && !g.done) h += '<ul class="wl-clues">' + cl.map(function (c) { return '<li><span>' + esc(c[0]) + ':</span> ' + esc(c[1]) + '</li>'; }).join('') + '</ul>';
      if (g.done) {
        h += '<div class="wl-end"><h2>' + (g.won ? 'Got it in ' + g.tries.length : 'Not this time') + '</h2><p>It was <b>' + esc(A[ans][0]) + '</b>, from <i>' + esc(P[3]) + '</i>' + (P[2] ? ' (' + esc(P[2]) + ')' : '') + '.</p>' +
          '<div class="acts"><a class="dk-btn" href="' + esc(P[4]) + '">Read it in the text</a><button type="button" class="dk-btn alt" id="wl-share">Share</button></div>' + stats() + '<p style="margin-top:14px;font-size:15px;color:#ABA097">A new line tomorrow.</p></div>';
      } else {
        h += '<div class="wl-pick" role="group" aria-label="Who wrote it?">' + A.map(function (a, i) { return '<button type="button" data-i="' + i + '" style="--c: ' + a[3] + '"' + (g.tries.indexOf(i) >= 0 ? ' disabled' : '') + '>' + esc(a[0]) + '</button>'; }).join('') + '</div>';
      }
      box.innerHTML = h;
      var sh = document.getElementById('wl-share');
      if (sh) sh.addEventListener('click', function () {
        var txt = 'Whose line? No. ' + num + ' · ' + (g.won ? g.tries.length : 'X') + '/5\n' + grid() + '\ninvariancetech.info/arcade/whose-line/';
        if (navigator.share) navigator.share({ text: txt }).catch(function () {});
        else if (navigator.clipboard) navigator.clipboard.writeText(txt).then(function () { sh.textContent = 'Copied'; });
      });
    }
    box.addEventListener('click', function (e) {
      var b = e.target.closest('[data-i]'); if (!b || g.done) return;
      var i = +b.getAttribute('data-i'); if (g.tries.indexOf(i) >= 0) return;
      g.tries.push(i);
      if (i === ans) { g.done = true; g.won = true; } else if (g.tries.length >= 5) { g.done = true; g.won = false; }
      s = st(); s.games = s.games || {}; s.games[day] = g; save(s);
      render();
    });
    render();
  }).catch(function () { box.innerHTML = '<p>The game could not be loaded. Try again with a connection.</p>'; });
})();
