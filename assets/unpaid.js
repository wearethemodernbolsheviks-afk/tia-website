/* Unpaid hours: paid share of the day = wage per hour ÷ value added per hour (Capital, vol. I, ch. 9). */
(function () {
  'use strict';
  var f = document.getElementById('up-f'), out = document.getElementById('up-out'); if (!f) return;
  var $ = function (id) { return document.getElementById(id); };
  function num(id) { var v = parseFloat($(id).value); return isFinite(v) ? v : 0; }
  function hm(h) { var m = Math.round(h * 60); return Math.floor(m / 60) + ' h ' + String(m % 60).padStart(2, '0') + ' min'; }
  function money(x) { return x >= 1e6 ? (x / 1e6).toFixed(2) + ' million' : Math.round(x).toLocaleString(); }
  function calc() {
    var w = num('up-w'), h = num('up-h'), d = num('up-d'), mode = f.querySelector('[name=up-m]:checked').value;
    $('up-share').hidden = mode !== 'share'; $('up-firm').hidden = mode !== 'firm';
    $('up-sv').textContent = $('up-s').value + '%';
    var v;
    if (mode === 'share') v = w / (num('up-s') / 100);
    else { var hours = num('up-e') * h * d; v = hours ? (num('up-r') - num('up-c')) / hours : 0; }
    if (!(w > 0 && h > 0 && v > 0)) { out.innerHTML = '<p class="up-big">Fill in your wage and hours.</p>'; return; }
    if (v <= w) {
      out.innerHTML = '<p class="up-big">On these numbers your work adds no more than you are paid (value added ' + v.toFixed(2) + ' an hour against a wage of ' + w.toFixed(2) + '), so no part of the day is unpaid. Check the accounts: a business in this position is making no profit from wages.</p>';
      return;
    }
    var paid = h * w / v, unpaid = h - paid, rate = (v - w) / w, year = (v - w) * h * d;
    var start = 9, endPaid = start + paid, clock = function (x) { var m = Math.round(x * 60); return String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
    out.innerHTML = '<p class="up-big">Of your ' + h + '-hour day, about <b>' + hm(unpaid) + '</b> is unpaid.</p>' +
      '<div class="up-day" role="img" aria-label="Paid ' + hm(paid) + ', unpaid ' + hm(unpaid) + '"><span class="p" style="width: ' + (paid / h * 100).toFixed(1) + '%">paid</span><span class="u" style="width: ' + (unpaid / h * 100).toFixed(1) + '%">unpaid</span></div>' +
      '<div class="up-clock"><span>Start ' + clock(start) + '</span><span>Your wage is covered by ' + clock(endPaid) + '</span><span>' + clock(start + h) + '</span></div>' +
      '<div class="up-stats"><div><b>' + v.toFixed(2) + '</b><small>value added per hour</small></div><div><b>' + Math.round(rate * 100) + '%</b><small>rate of surplus value</small></div>' +
      '<div><b>' + money(year) + '</b><small>unpaid value in a year</small></div><div><b>' + Math.round(unpaid / h * d) + '</b><small>whole days a year worked unpaid</small></div></div>' +
      '<div class="up-acts"><button type="button" class="dk-btn" id="up-share-b">Share</button><a class="dk-btn alt" id="up-poster" href="#">Make it a poster</a></div>';
    var line = 'Of my ' + h + '-hour working day, about ' + hm(unpaid) + ' is unpaid.';
    $('up-poster').href = '/make/?q=' + encodeURIComponent(line) + '&a=' + encodeURIComponent('Rate of surplus value: ' + Math.round(rate * 100) + '%');
    $('up-share-b').addEventListener('click', function () {
      var b = this, txt = line + ' Rate of surplus value: ' + Math.round(rate * 100) + '%.\nWork yours out: invariancetech.info/calculators/#unpaid';
      if (navigator.share) navigator.share({ text: txt }).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(txt).then(function () { b.textContent = 'Copied'; });
    });
  }
  f.addEventListener('input', calc); f.addEventListener('change', calc);
  calc();
})();
