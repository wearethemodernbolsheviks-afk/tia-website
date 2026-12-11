/* Apocalypse mode: adds the poster pieces to the page heading, and posters and figures to the front page.
   Runs only while <html> carries data-apoc (set by the Apocalypse theme); takes everything away again if the theme changes. */
(function () {
  'use strict';
  var root = document.documentElement, made = [];
  function el(tag, cls, html) { var e = document.createElement(tag); e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function txt(e) { return e ? e.textContent.replace(/\s+/g, ' ').trim() : ''; }
  function clean(s) { return s.replace(/^[IVX]+\s*·\s*/, '').replace(/^Sheet\s+\d+\s*·\s*/i, '').split('·')[0].trim(); }
  var GR = function (k) { return 'url(/assets/plates/graded/' + k + '.webp)'; };

  function front() {
    var after = document.querySelector('.s-hm') || document.querySelector('.s-tb');
    if (!after) return;
    var nums = el('div', 'apo-nums',
      '<a href="/spectre/capital/"><b>$2.4tn</b><em>Net profit of the 500 biggest US companies. Ten of them hold 38% of it.</em><span class="k">The map of capital →</span></a>' +
      '<a href="/spectre/strikes/"><b class="r">1.24m</b><em>Workers in 83 major US strikes, 2017 to 2023.</em><span class="k">Strike monitor →</span></a>' +
      '<a href="/models/profit-rate/"><b>4.7%</b><em>The US rate of profit in 2001. In 1966 it was 15.2%.</em><svg width="300" height="80" aria-hidden="true"></svg><span class="k">Models →</span></a>');
    var slices = ''; var off = [-40, 30, -90, 60, -20, 40, -70];
    for (var i = 0; i < 7; i++) slices += '<i style="background-position:' + (-i * 60 - 220) + 'px ' + off[i] + 'px"></i>';
    var row = el('div', 'apo-row',
      '<a class="apo-po apo-knock" href="/archive/" style="--pl:' + GR('red-corridor') + '"><span class="n">I · READ</span><h3>RE<br>AD.</h3><span class="go">245 full texts →</span></a>' +
      '<a class="apo-po apo-slice" href="/models/world-plan/" style="--pl:' + GR('dam') + '">' + slices + '<span class="n">II · ANALYSE</span><div class="bar">PLAN THE<br>WORLD ECONOMY</div><span class="go">2,464 industries →</span></a>' +
      '<a class="apo-po apo-wedge" href="/models/" style="--pl:' + GR('shuttle') + '"><div class="c"></div><div class="w"></div><span class="n">III · RUN</span><h3>THEORY<br>YOU CAN<br><em>RUN.</em></h3><span class="go">Models · Futures →</span></a>');
    after.parentNode.insertBefore(row, after.nextSibling);
    after.parentNode.insertBefore(nums, row);
    made.push(nums, row);
    fetch('/assets/models/us-profit-rate.json').then(function (r) { return r.json(); }).then(function (d) {
      var p = d.rows.map(function (r, j) { return (j ? 'L' : 'M') + (4 + (r[0] - 1946) / 79 * 292).toFixed(1) + ' ' + (76 - r[3] / 16 * 72).toFixed(1); }).join(' ');
      var s = nums.querySelector('svg'); if (s) s.innerHTML = '<path d="' + p + '" fill="none" stroke="#FF2A2A" stroke-width="2.2"/>';
    }).catch(function () {});
  }

  function on() {
    if (made.length || document.querySelector('.rd-facts')) return;
    var hero = document.querySelector('.dk-hero') || document.querySelector('.s-tb');
    if (hero) {
      var h1 = hero.querySelector('h1, .dk-h1'), kick = hero.querySelector('.dk-kick, .s-kick .s-lb');
      var words = txt(h1).split(' '), ghost = words.slice(0, 2).join(' ');
      if (ghost) { var g = el('span', 'apo-ghost'); g.setAttribute('aria-hidden', 'true'); g.textContent = ghost; hero.appendChild(g); made.push(g); }
      var side = clean(txt(kick)) || 'TIA';
      if (hero.classList.contains('dk-hero')) { var w = el('span', 'apo-wedge-el'); w.setAttribute('aria-hidden', 'true'); hero.appendChild(w); made.push(w); var s = el('span', 'apo-side'); s.setAttribute('aria-hidden', 'true'); s.textContent = side; hero.insertBefore(s, hero.firstChild); made.push(s);
        s.textContent = side.toUpperCase();
        var fs = 104; s.style.fontSize = fs + 'px';
        var fit = function () { fs = 104; s.style.fontSize = fs + 'px'; while (fs > 30 && s.getBoundingClientRect().height > hero.clientHeight - 116) { fs -= 4; s.style.fontSize = fs + 'px'; } };   // shrink the word until it fits the heading's height
        fit(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit); }
    }
    if (location.pathname === '/' || location.pathname === '/index.html') front();
  }
  function off() { made.forEach(function (e) { e.remove(); }); made = []; }
  function sync() { if (root.hasAttribute('data-apoc')) on(); else off(); }
  sync();
  new MutationObserver(sync).observe(root, { attributes: true, attributeFilter: ['data-apoc'] });
})();
