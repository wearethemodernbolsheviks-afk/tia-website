/* The archive's search box has two tabs: search, and word trends. Word trends opens by itself for /archive/?w=… or #trends. */
(function () {
  'use strict';
  var tabs = [].slice.call(document.querySelectorAll('.ar-tabs [data-pane]')), panes = [].slice.call(document.querySelectorAll('.ar-pane')), out = document.getElementById('tr-out');
  if (!tabs.length) return;
  function show(p) {
    tabs.forEach(function (t) { t.setAttribute('aria-selected', t.getAttribute('data-pane') === p ? 'true' : 'false'); });
    panes.forEach(function (x) { x.hidden = x.getAttribute('data-pane') !== p; });
    if (out) out.hidden = p !== 'trends';
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { var p = t.getAttribute('data-pane'); show(p); var i = document.getElementById(p === 'trends' ? 'tr-q' : 'ar-q'); if (i) i.focus(); }); });
  if (location.hash === '#trends' || new URLSearchParams(location.search).get('w')) show('trends');
})();
