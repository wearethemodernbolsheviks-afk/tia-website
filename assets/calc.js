(function () {
  var tabs = [].slice.call(document.querySelectorAll('.cx-tabs a')), ps = [].slice.call(document.querySelectorAll('.cx-p'));
  function show(id) {
    if (!ps.some(function (p) { return p.id === id; })) id = ps[0].id;
    ps.forEach(function (p) { p.hidden = p.id !== id; });
    tabs.forEach(function (t) { t.setAttribute('aria-selected', t.hash === '#' + id ? 'true' : 'false'); });
  }
  tabs.forEach(function (t) { t.addEventListener('click', function (e) { e.preventDefault(); history.replaceState(null, '', t.hash); show(t.hash.slice(1)); }); });
  window.addEventListener('hashchange', function () { show(location.hash.slice(1)); });
  show(location.hash.slice(1));
})();
