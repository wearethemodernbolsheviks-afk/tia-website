/* Strike fund calculator. */
(function () {
  'use strict';
  var f = document.getElementById('sf-f'), out = document.getElementById('sf-out'); if (!f) return;
  function v(id) { var x = parseFloat(document.getElementById(id).value); return isFinite(x) && x > 0 ? x : 0; }
  function m(x) { return Math.round(x).toLocaleString(); }
  function calc() {
    var n = v('sf-n'), w = v('sf-w'), d = v('sf-d'), share = v('sf-p') / 100, saved = v('sf-s'), mem = v('sf-m'), c = v('sf-c'), val = v('sf-v');
    document.getElementById('sf-pv').textContent = Math.round(share * 100) + '%';
    if (!n || !d) { out.innerHTML = '<p class="tl2-big">Fill in the numbers.</p>'; return; }
    var lostDay = n * w, lost = lostDay * d, payDay = lostDay * share, fund = payDay * d, gap = Math.max(0, fund - saved);
    var weekly = mem * c, weeks = weekly > 0 ? Math.ceil(gap / weekly) : Infinity, holdDays = payDay > 0 ? Math.floor(saved / payDay) : Infinity;
    var empDay = n * val, emp = empDay * d, ratio = lostDay > 0 ? empDay / lostDay : 0;
    out.innerHTML = '<p class="tl2-big">A ' + d + '-day strike costs the strikers <b>' + m(lost) + '</b> in pay, and the employer about <b>' + m(emp) + '</b> in lost output.</p>' +
      '<div class="tl2-stats">' +
      '<div><b>' + m(fund) + '</b><small>fund for ' + Math.round(share * 100) + '% strike pay for ' + d + ' days</small></div>' +
      '<div><b>' + (gap ? m(gap) : 'covered') + '</b><small>' + (gap ? 'still to raise' : 'the fund already covers it') + '</small></div>' +
      '<div><b>' + (gap ? (isFinite(weeks) ? weeks + ' wk' : '—') : '0') + '</b><small>to raise it at ' + m(weekly) + ' a week</small></div>' +
      '<div><b>' + (isFinite(holdDays) ? holdDays + (holdDays === 1 ? ' day' : ' days') : '—') + '</b><small>of strike pay the fund pays now</small></div>' +
      '<div><b>' + m(lostDay) + '</b><small>wages lost per day</small></div>' +
      '<div><b>' + m(empDay) + '</b><small>employer loses per day' + (ratio ? ', ' + ratio.toFixed(1) + '× the wages' : '') + '</small></div></div>' +
      '<ul class="tl2-bars" aria-label="Per day"><li><span>Strikers</span><i style="width:' + (Math.max(lostDay, empDay) ? lostDay / Math.max(lostDay, empDay) * 100 : 0).toFixed(1) + '%"></i><em>' + m(lostDay) + '</em></li>' +
      '<li><span>With strike pay</span><i style="width:' + (Math.max(lostDay, empDay) ? (lostDay - payDay) / Math.max(lostDay, empDay) * 100 : 0).toFixed(1) + '%;background:#F2C14E"></i><em>' + m(lostDay - payDay) + '</em></li>' +
      '<li class="me"><span>Employer</span><i style="width:' + (Math.max(lostDay, empDay) ? empDay / Math.max(lostDay, empDay) * 100 : 0).toFixed(1) + '%;background:#4DA3FF"></i><em>' + m(empDay) + '</em></li></ul>';
  }
  f.addEventListener('input', calc); calc();
})();
