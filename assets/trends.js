/* Word trends: look a word up in the index of the Marxist full texts and chart it by decade and writer. */
(function () {
  'use strict';
  var form = document.getElementById('tr-f'), out = document.getElementById('tr-out'), inp = document.getElementById('tr-q');
  if (!form) return;
  var texts = null, cache = {};
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function shard(w) { var k = w.slice(0, 2); while (k.length < 2) k += '_'; return k.replace(/[^a-z]/g, '_'); }
  function get(k) { return cache[k] || (cache[k] = fetch('/assets/trends/' + k + '.json').then(function (r) { return r.ok ? r.json() : {}; }).catch(function () { return {}; })); }
  function base() { return texts ? Promise.resolve(texts) : fetch('/assets/trends/texts.json').then(function (r) { return r.json(); }).then(function (t) { texts = t; return t; }); }
  function look(raw) {
    var w = raw.toLowerCase().trim().replace(/’/g, "'");
    if (!/^[a-zà-öø-ÿ'’-]{2,30}$/.test(w)) { out.innerHTML = '<p class="tr-sum">Type one word of two letters or more.</p>'; return; }
    history.replaceState(null, '', '?w=' + encodeURIComponent(w));
    out.innerHTML = '<p class="tr-sum">Looking…</p>';
    var forms = [w]; if (!/s$/.test(w)) forms.push(w + 's');
    Promise.all([base()].concat(forms.map(function (f) { return get(shard(f)); }))).then(function (r) {
      var T = r[0], per = {};
      forms.forEach(function (f, i) { (r[i + 1][f] || []).forEach(function (p) { var o = per[p[0]] || (per[p[0]] = [0, p[2]]); o[0] += p[1]; o[1] = Math.min(o[1], p[2]); }); });
      var ids = Object.keys(per).map(Number), total = ids.reduce(function (s, i) { return s + per[i][0]; }, 0);
      if (!total) { out.innerHTML = '<p class="tr-sum">“' + esc(w) + '” does not appear in these texts.</p>'; return; }
      // by decade, per 10,000 words
      var dec = {}, words = {};
      T.forEach(function (t, i) { if (!t[2]) return; var d = Math.floor(t[2] / 10) * 10; words[d] = (words[d] || 0) + t[3]; if (per[i]) dec[d] = (dec[d] || 0) + per[i][0]; });
      var ds = Object.keys(words).map(Number).sort(), rates = ds.map(function (d) { return (dec[d] || 0) / words[d] * 1e4; }), mx = Math.max.apply(null, rates) || 1;
      var bars = ds.map(function (d, i) { return '<span' + (rates[i] ? '' : ' class="z"') + ' style="height: ' + Math.max(0.5, rates[i] / mx * 100).toFixed(1) + '%" title="' + d + 's: ' + rates[i].toFixed(2) + ' per 10,000 words"><small>' + d + 's</small></span>'; }).join('');
      // by writer
      var au = {};
      T.forEach(function (t, i) { var a = au[t[6]] || (au[t[6]] = { n: t[1], c: t[5], w: 0, k: 0 }); a.w += t[3]; if (per[i]) a.k += per[i][0]; });
      var al = Object.keys(au).map(function (k) { return au[k]; }).filter(function (a) { return a.k; }).map(function (a) { a.r = a.k / a.w * 1e4; return a; }).sort(function (a, b) { return b.r - a.r; }).slice(0, 12);
      var amx = al[0] ? al[0].r : 1;
      var abars = al.map(function (a) { return '<li><span>' + esc(a.n) + '</span><i style="--c: ' + a.c + '; width: ' + (a.r / amx * 100).toFixed(1) + '%"></i><em>' + a.r.toFixed(1) + '</em></li>'; }).join('');
      var list = ids.sort(function (a, b) { return per[b][0] - per[a][0]; }).slice(0, 30).map(function (i) {
        var t = T[i]; return '<li><span class="y">' + (t[2] || '') + '</span><span><a href="' + esc(t[4]) + '#p' + per[i][1] + '">' + esc(t[0]) + '</a><small>' + esc(t[1]) + ' · first use</small></span><span class="n">' + per[i][0] + '×</span></li>';
      }).join('');
      out.innerHTML = '<p class="tr-sum"><b>“' + esc(w) + '”' + (forms.length > 1 ? ' and “' + esc(forms[1]) + '”' : '') + '</b>: ' + total.toLocaleString() + ' times in ' + ids.length + ' of ' + T.length + ' texts.</p>' +
        '<div class="tr-grid"><div class="tr-box"><h2>By decade written, per 10,000 words</h2><div class="tr-dec">' + bars + '</div></div>' +
        '<div class="tr-box"><h2>By writer, per 10,000 words</h2><ul class="tr-bars">' + abars + '</ul></div></div><ol class="tr-list">' + list + '</ol>';
    });
  }
  form.addEventListener('submit', function (e) { e.preventDefault(); look(inp.value); });
  document.querySelectorAll('[data-w]').forEach(function (b) { b.addEventListener('click', function () { inp.value = b.getAttribute('data-w'); look(inp.value); }); });
  var w0 = new URLSearchParams(location.search).get('w'); if (w0) { inp.value = w0; look(w0); }
})();
