/* Compare editions: keep the English and German columns at the same place. */
(function () {
  'use strict';
  var en = document.getElementById('cmp-en'), de = document.getElementById('cmp-de'), sync = document.getElementById('cmp-sync');
  if (!en || !de) return;
  var hEn = en.querySelectorAll('.text h2'), hDe = de.querySelectorAll('.text h2');
  var byChapter = hEn.length > 1 && hEn.length === hDe.length;
  function marks(col, hs) {
    var top = col.getBoundingClientRect().top - col.scrollTop, out = [0];
    hs.forEach(function (h) { out.push(h.getBoundingClientRect().top - top); });
    out.push(col.scrollHeight - col.clientHeight);
    return out;
  }
  function pos(col, m) {
    var y = col.scrollTop;
    for (var i = 0; i < m.length - 1; i++) if (y < m[i + 1] || i === m.length - 2) return i + Math.max(0, Math.min(1, (y - m[i]) / Math.max(1, m[i + 1] - m[i])));
    return 0;
  }
  function at(m, f) { var i = Math.min(m.length - 2, Math.floor(f)); return m[i] + (m[i + 1] - m[i]) * (f - i); }
  var lock = null;
  function follow(src, dst, hs, hd) {
    if (!sync.checked || lock === dst) return;
    var y;
    if (byChapter) y = at(marks(dst, hd), pos(src, marks(src, hs)));
    else y = src.scrollTop / Math.max(1, src.scrollHeight - src.clientHeight) * (dst.scrollHeight - dst.clientHeight);
    lock = src; dst.scrollTop = y;
    requestAnimationFrame(function () { requestAnimationFrame(function () { lock = null; }); });
  }
  en.addEventListener('scroll', function () { if (lock !== en) follow(en, de, hEn, hDe); }, { passive: true });
  de.addEventListener('scroll', function () { if (lock !== de) follow(de, en, hDe, hEn); }, { passive: true });
})();
