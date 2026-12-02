/* Anatomy of an uprising: light the event in view and its place on the map. */
(function () {
  'use strict';
  var tl = document.getElementById('up-tl'), map = document.getElementById('up-map'); if (!tl || !map) return;
  var items = Array.prototype.slice.call(tl.children), cur = -1;
  function set(i) {
    if (i === cur) return; cur = i;
    var seen = {};
    items.forEach(function (li, k) { li.classList.toggle('on', k === i); if (k < i) seen[li.getAttribute('data-k')] = 1; });
    var key = items[i].getAttribute('data-k');
    Array.prototype.forEach.call(map.querySelectorAll('.pt'), function (g) {
      var k = g.getAttribute('data-k'), on = k === key;
      g.classList.toggle('on', on); g.classList.toggle('was', !on && !!seen[k]);
      g.querySelector('circle').setAttribute('r', on ? 10 : 6);
      if (on) g.parentNode.appendChild(g);
    });
  }
  function onScroll() {
    var mid = innerHeight * 0.45, best = 0, bd = 1e9;
    items.forEach(function (li, k) { var r = li.getBoundingClientRect(), d = Math.abs(r.top + 20 - mid); if (d < bd) { bd = d; best = k; } });
    set(best);
  }
  addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll);
  onScroll();
})();
