/* TIA-3 page: the weight check and the group-build cost planner. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); }, B = window.DR_BOM || [];
  var ins = document.querySelectorAll('[data-w]');
  function weigh() {
    var g = 0; ins.forEach(function (el) { g += (parseFloat(el.value) || 0) * +el.getAttribute('data-w'); });
    var bar = $('dr-wbar'); if (!bar) return;
    bar.querySelector('i').style.width = Math.min(100, g / 250 * 100) + '%'; bar.classList.toggle('over', g > 250);
    $('dr-wout').innerHTML = 'Ready to fly with one battery: <b>' + g.toFixed(0) + ' g</b>. ' + (g > 250 ? 'That is over 250 g: different rules apply, so lighten the build (a smaller battery or the carbon plates).' : (250 - g).toFixed(0) + ' g under the 250 g limit. Weigh the real thing before you fly: glue, tape and longer wires add up.');
  }
  ins.forEach(function (el) { el.addEventListener('input', weigh); }); weigh();
  function plan() {
    var nd = Math.max(1, +$('dr-nd').value || 1), np = Math.max(1, +$('dr-np').value || 1), sp = Math.max(0, +$('dr-sp').value || 0) / 100;
    var lo = 0, hi = 0, plo = 0, phi = 0, slo = 0, shi = 0;
    B.forEach(function (b) { var l = b[1] * b[3], h = b[2] * b[3]; if (b[4] === 'drone') { lo += l; hi += h; } else if (b[4] === 'pilot') { plo += l; phi += h; } else { slo += l; shi += h; } });
    var tl = nd * lo * (1 + sp) + np * plo + slo, th = nd * hi * (1 + sp) + np * phi + shi;
    $('dr-gout').innerHTML = nd + (nd === 1 ? ' drone' : ' drones') + ' for ' + np + (np === 1 ? ' pilot' : ' pilots') + ', with spares and one shared set of tools: <b>$' + Math.round(tl).toLocaleString() + '–' + Math.round(th).toLocaleString() + '</b> in all, or <b>$' + Math.round(tl / np).toLocaleString() + '–' + Math.round(th / np).toLocaleString() + ' each</b>. ' +
      'Bought alone, one pilot with one drone and their own tools pays $' + Math.round(lo * (1 + sp) + plo + slo) + '–' + Math.round(hi * (1 + sp) + phi + shi) + '.';
  }
  ['dr-nd', 'dr-np', 'dr-sp'].forEach(function (k) { $(k).addEventListener('input', plan); }); plan();
})();
