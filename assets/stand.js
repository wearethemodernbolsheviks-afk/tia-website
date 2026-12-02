/* Where would you have stood? Fifteen questions; each answer counts for the currents that held it. */
(function () {
  'use strict';
  var box = document.getElementById('sd'), el = document.getElementById('sd-data'); if (!box || !el) return;
  var D = JSON.parse(el.textContent), Q = D.q, C = {}, KEY = 'tia-stand-v1';
  D.cur.forEach(function (c) { C[c.id] = c; });
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var ans = [];
  try { ans = JSON.parse(sessionStorage.getItem(KEY) || '[]') || []; } catch (e) {}
  function save() { try { sessionStorage.setItem(KEY, JSON.stringify(ans)); } catch (e) {} }
  function ask(k) {
    var q = Q[k];
    box.innerHTML = '<div class="sd-prog" aria-hidden="true">' + Q.map(function (_, i) { return '<i' + (i <= k ? ' class="on"' : '') + '></i>'; }).join('') + '</div>' +
      '<p class="sd-y">' + (k + 1) + ' of ' + Q.length + ' · ' + esc(q.y) + ' · ' + esc(q.p) + '</p><h2 class="sd-q">' + esc(q.q) + '</h2>' +
      '<div class="sd-o">' + q.o.map(function (o, i) { return '<button type="button" data-i="' + i + '">' + esc(o.t) + '</button>'; }).join('') + '</div>' +
      '<div class="sd-nav">' + (k ? '<button type="button" data-back>← Back</button>' : '<span></span>') + '<button type="button" data-skip>Skip this one →</button></div>';
    box.querySelector('.sd-q').focus && box.querySelector('.sd-o button').focus({ preventScroll: true });
  }
  function result() {
    var score = {}, max = {};
    D.cur.forEach(function (c) { score[c.id] = 0; max[c.id] = 0; });
    Q.forEach(function (q, k) {
      if (ans[k] == null || ans[k] < 0) return;
      var all = {}; q.o.forEach(function (o) { o.c.forEach(function (c) { all[c] = 1; }); });
      Object.keys(all).forEach(function (c) { max[c]++; });   // a question counts only for the currents it can tell apart
      q.o[ans[k]].c.forEach(function (c) { score[c]++; });
    });
    var list = D.cur.map(function (c) { return { c: c, p: max[c.id] ? score[c.id] / max[c.id] : 0 }; }).sort(function (a, b) { return b.p - a.p; });
    var top = list[0].c, n = ans.filter(function (a) { return a != null && a >= 0; }).length;
    var rev = Q.map(function (q, k) {
      if (ans[k] == null || ans[k] < 0) return '';
      var o = q.o[ans[k]];
      return '<li><b>' + esc(q.y) + ' · ' + esc(q.p) + '</b><span>' + esc(o.t) + '</span><small>' + o.c.map(function (c) { return esc(C[c].n); }).join(', ') +
        (o.r.length ? ' · Read: ' + o.r.map(function (r) { return '<a href="' + esc(r[1]) + '"' + (/^https?:/.test(r[1]) ? ' target="_blank" rel="noopener"' : '') + '>' + esc(r[0]) + '</a>'; }).join('') : '') + '</small></li>';
    }).join('');
    box.innerHTML = '<div class="sd-top" style="--c: ' + top.c + '"><p>Closest to you, on ' + n + ' answers</p><h2>' + esc(top.n) + '</h2><div class="d">' + esc(top.d) + '</div><div class="a">' +
      top.a.map(function (a) { return '<a href="' + esc(a[1]) + '">' + esc(a[0]) + ' →</a>'; }).join('') + '</div></div>' +
      '<ul class="sd-bars">' + list.map(function (x) { return '<li><span>' + esc(x.c.n) + '</span><i style="--c: ' + x.c.c + '; width: ' + Math.max(1, Math.round(x.p * 100)) + '%"></i><em>' + Math.round(x.p * 100) + '%</em></li>'; }).join('') + '</ul>' +
      '<div class="sd-acts"><button type="button" class="dk-btn" id="sd-share">Share my result</button><button type="button" class="dk-btn alt" data-again>Start again</button><a class="dk-btn alt" href="/archive/network/">Influence map</a></div>' +
      '<h2 style="font-size:20px;color:#FFFFFF;margin-top:30px">Your answers, and where they were argued</h2><ul class="sd-rev">' + rev + '</ul>' +
      '<p class="sd-note">The percentage is how often you chose the position each current took, on the questions where its answer differs from others. History rarely fits fifteen buttons: read the texts.</p>';
    document.getElementById('sd-share').addEventListener('click', function () {
      var b = this, txt = 'Where would I have stood? ' + top.n + ' (' + Math.round(list[0].p * 100) + '%). Second: ' + list[1].c.n + '.\ninvariancetech.info/arcade/where-would-you-stand/';
      if (navigator.share) navigator.share({ text: txt }).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(txt).then(function () { b.textContent = 'Copied'; });
    });
    window.scrollTo({ top: box.getBoundingClientRect().top + scrollY - 90, behavior: 'smooth' });
  }
  function next() { var k = ans.length; if (k >= Q.length) result(); else ask(k); }
  box.addEventListener('click', function (e) {
    var b = e.target.closest('[data-i]');
    if (b) { ans.push(+b.getAttribute('data-i')); save(); next(); return; }
    if (e.target.closest('[data-skip]')) { ans.push(-1); save(); next(); return; }
    if (e.target.closest('[data-back]')) { ans.pop(); save(); next(); return; }
    if (e.target.closest('[data-again]')) { ans = []; save(); next(); }
  });
  next();
})();
