/* Influence map: pick a writer to light up their links and list them with the texts where they happened. */
(function () {
  'use strict';
  var el = document.getElementById('nw-data'); if (!el) return;
  var D = JSON.parse(el.textContent), svg = document.querySelector('.nw-svg'), side = document.getElementById('nw-side');
  var by = {}; D.nodes.forEach(function (n) { by[n.id] = n; });
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function pick(id) {
    var n = by[id]; if (!n) return;
    svg.classList.add('sel');
    svg.querySelectorAll('.on, .rel').forEach(function (x) { x.classList.remove('on', 'rel'); });
    var g = svg.querySelector('.nn[data-id="' + id + '"]'); g.classList.add('on');
    var rows = [];
    D.links.forEach(function (l, i) {
      if (l.f !== id && l.t !== id) return;
      svg.querySelector('.ne[data-i="' + i + '"]').classList.add('on');
      var o = l.f === id ? l.t : l.f, og = svg.querySelector('.nn[data-id="' + o + '"]'); if (og) og.classList.add('rel');
      var verb = l.f === id ? D.names[l.k] : { influence: 'Shaped by', partner: 'Worked with', polemic: 'Written against by', debate: 'Debated', break: 'Broke with' }[l.k];
      var w = l.w ? (l.h ? ' <a href="' + esc(l.h) + '"' + (/^https?:/.test(l.h) ? ' target="_blank" rel="noopener"' : '') + '>' + esc(l.w) + (/^https?:/.test(l.h) ? ' ↗' : '') + '</a>' : ' <i>' + esc(l.w) + '</i>') : '';
      rows.push('<li style="--c: ' + D.colours[l.k] + '"><b>' + esc(verb) + ' · <a href="' + esc(by[o].u) + '">' + esc(by[o].n) + '</a></b>' + esc(l.n) + w + '</li>');
    });
    side.innerHTML = '<h2><a href="' + esc(n.u) + '">' + esc(n.n) + '</a></h2><ul>' + rows.join('') + '</ul>';
    var p = new URLSearchParams(location.search); if (p.get('w') !== id) history.replaceState(null, '', '?w=' + id);
  }
  svg.addEventListener('click', function (e) { var g = e.target.closest('.nn'); if (g) pick(g.getAttribute('data-id')); });
  svg.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.closest('.nn')) { e.preventDefault(); pick(e.target.closest('.nn').getAttribute('data-id')); } });
  var start = new URLSearchParams(location.search).get('w');
  if (start && by[start]) { pick(start); var g = svg.querySelector('.nn[data-id="' + start + '"] circle'); if (g) { var sc = document.querySelector('.nw-sc'); sc.scrollLeft = +g.getAttribute('cx') - sc.clientWidth / 2; } }
})();
