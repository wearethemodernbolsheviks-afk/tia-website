/* The scale test's controls, and the arithmetic that carries the measured rates up to the world. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  if (!$('cy-srun')) return;
  var SIZES = [10000, 100000, 1000000], last = null, worker = null;
  var mem = navigator.deviceMemory || 4, small = mem < 4 || /Mobi/.test(navigator.userAgent);
  if (small) { $('cy-sn').max = 1; }
  function words(x) {
    if (x >= 1e9) return (x / 1e9).toFixed(x >= 1e10 ? 0 : 1).replace(/\.0$/, '') + ' billion';
    if (x >= 1e6) return (x / 1e6).toFixed(x >= 1e7 ? 0 : 1).replace(/\.0$/, '') + ' million';
    return Math.round(x).toLocaleString();
  }
  function dur(s) {
    if (s < 1) return (s * 1000).toFixed(0) + ' ms';
    if (s < 120) return s.toFixed(1) + ' s';
    if (s < 7200) return (s / 60).toFixed(0) + ' min';
    if (s < 172800) return (s / 3600).toFixed(1) + ' h';
    if (s < 3e7 * 2) return (s / 86400).toFixed(0) + ' days';
    return (s / 3.15e7).toFixed(0) + ' years';
  }
  function devices(x) { return x < 1 ? 'less than one' : Math.ceil(x).toLocaleString(); }
  $('cy-sn').addEventListener('input', function () { $('cy-snv').textContent = SIZES[+this.value].toLocaleString(); });
  $('cy-sm').addEventListener('input', function () { $('cy-smv').textContent = this.value; });
  ['cy-wn', 'cy-wpop', 'cy-wtx'].forEach(function (id) { $(id).addEventListener('input', world); });
  function world() {
    var P = Math.pow(10, +$('cy-wn').value), pop = +$('cy-wpop').value * 1e9, tx = +$('cy-wtx').value;
    $('cy-wnv').textContent = words(P); $('cy-wpopv').textContent = (+$('cy-wpop').value).toFixed(1) + ' billion'; $('cy-wtxv').textContent = tx;
    if (!last) return;
    var o = last, m = o.m, links = P * m;
    var tValues = links * (o.values / 1000) / o.nnz, tPlan = links * (o.plan / 1000) / o.nnz;
    var ledgerS = pop * tx / o.txRate, memTB = links * 8 / 1e12;
    $('cy-wtiles').innerHTML =
      '<div>Every labour value in the world<b>' + dur(tValues) + '</b>on this one device; ' + dur(tValues / 1000) + ' on a thousand</div>' +
      '<div>A full balanced plan<b>' + dur(tPlan) + '</b>on this device. A fresh plan every hour takes ' + devices(tPlan / 3600) + ' like it</div>' +
      '<div>Every voucher purchase on Earth, for a day<b>' + dur(ledgerS) + '</b>of this device\'s time: ' + devices(ledgerS / 86400) + ' running all day</div>' +
      '<div>The whole table in memory<b>' + (memTB < 1 ? (memTB * 1000).toFixed(0) + ' GB' : memTB.toFixed(1) + ' TB') + '</b>' + words(links) + ' input links, 8 bytes each</div>';
  }
  world();
  $('cy-srun').addEventListener('click', function () {
    if (worker) return;
    var N = SIZES[+$('cy-sn').value], m = +$('cy-sm').value, bar = $('cy-scale-bar').firstChild;
    $('cy-sout').textContent = 'Starting…'; bar.style.width = '1%'; this.disabled = true;
    worker = new Worker(window.CY_SCALE);
    worker.onmessage = function (e) {
      if (e.data.progress) { bar.style.width = (e.data.progress * 100) + '%'; $('cy-sout').textContent = e.data.stage + '…'; return; }
      if (!e.data.done) return;
      var o = e.data.out; last = o; bar.style.width = '100%'; worker.terminate(); worker = null; $('cy-srun').disabled = false;
      $('cy-sout').innerHTML =
        '<b>' + o.n.toLocaleString() + '</b> products, <b>' + o.nnz.toLocaleString() + '</b> input links\n\n' +
        '<em>Building it</em>                ' + dur(o.build / 1000) + '\n' +
        '<em>Every labour value</em>         ' + dur(o.values / 1000) + '  (' + o.vIters + ' sweeps)\n' +
        '<em>Gross output for targets</em>   ' + dur(o.gross / 1000) + '  (' + o.xIters + ' sweeps)\n' +
        '<em>A balanced plan</em>            ' + dur(o.plan / 1000) + '  (' + o.planOuter + ' rounds; capacity overrun ' + (o.planOver * 100).toFixed(2) + '%; labour used ' + (o.planUsed * 100).toFixed(1) + '%)\n' +
        '<em>Voucher ledger</em>             ' + (o.txRate / 1e6).toFixed(0) + ' million purchases a second\n\n' +
        'Sustained: <b>' + (o.linkRate / 1e6).toFixed(0) + ' million</b> input links a second, on one thread of a browser.';
      world();
    };
    worker.onerror = function (err) { $('cy-sout').textContent = 'The test stopped: ' + (err.message || 'out of memory?') + ' Try fewer products.'; worker = null; $('cy-srun').disabled = false; };
    worker.postMessage({ n: N, m: m, core: window.CY_CORE });
  });
})();
