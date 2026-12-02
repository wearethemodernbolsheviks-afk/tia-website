/* Reading circles: a shared schedule held entirely in the link. */
(function () {
  'use strict';
  var form = document.getElementById('cc-form'), view = document.getElementById('cc-view');
  if (!form) return;
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function iso(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  function parse(s) { var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ''); return m ? new Date(+m[1], m[2] - 1, +m[3]) : null; }
  function fmt(d) { return d.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' }); }
  function prog() { try { return JSON.parse(localStorage.getItem('tia-prog-v1') || '{}'); } catch (e) { return {}; } }

  fetch('/assets/circle.json').then(function (r) { return r.json(); }).then(function (data) {
    var q = new URLSearchParams(location.search);
    if (q.get('w') && data[q.get('w')]) return show(data, q);
    build(data);
  }).catch(function () { view.hidden = false; view.textContent = 'The list of texts could not be loaded. Try again with a connection.'; });

  function build(data) {
    var sel = document.getElementById('cc-w');
    var ids = Object.keys(data).sort(function (a, b) { return (data[a][1] + data[a][0]).localeCompare(data[b][1] + data[b][0]); });
    var last = '', grp = null;
    ids.forEach(function (id) {
      var d = data[id];
      if (d[1] !== last) { grp = document.createElement('optgroup'); grp.label = d[1] || 'Others'; sel.appendChild(grp); last = d[1]; }
      var o = document.createElement('option'); o.value = id; o.textContent = d[0] + ' (' + d[3].length + (d[3].length === 1 ? ' part)' : ' chapters)'); grp.appendChild(o);
    });
    var pre = new URLSearchParams(location.search).get('pick');
    sel.value = pre && data[pre] ? pre : (data['marx-engels-1848-manifesto'] ? 'marx-engels-1848-manifesto' : ids[0]);
    var s = document.getElementById('cc-s'), t = new Date(); t.setDate(t.getDate() + ((8 - t.getDay()) % 7 || 7)); s.value = iso(t);
    form.hidden = false;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var p = document.getElementById('cc-p').value;
      var u = new URLSearchParams({ w: sel.value, s: s.value, n: p.charAt(0), f: p.charAt(1) === 'd' ? 'day' : 'week' });
      var name = document.getElementById('cc-t').value.trim();
      if (name) u.set('t', name);
      location.search = u.toString();
    });
  }

  function show(data, q) {
    var id = q.get('w'), d = data[id], start = parse(q.get('s')) || new Date();
    var per = Math.max(1, Math.min(10, parseInt(q.get('n'), 10) || 1)), day = q.get('f') === 'day', step = day ? 1 : 7;
    var title = (q.get('t') || '').slice(0, 60), chs = d[3], sessions = [];
    for (var i = 0; i < chs.length; i += per) {
      var date = new Date(start); date.setDate(date.getDate() + step * sessions.length);
      sessions.push({ date: date, chs: chs.slice(i, i + per), end: chs[i + per] ? chs[i + per][1] : null });
    }
    var pnum = function (pid) { return parseInt(String(pid).replace(/\D/g, ''), 10) || 0; };
    var p = prog()[id], at = p ? (p.pct >= 99 ? Infinity : pnum(p.p)) : 0;
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var cur = -1;
    sessions.forEach(function (s, k) { if (s.date <= today) cur = k; });
    var rows = sessions.map(function (s, k) {
      var endP = s.end ? pnum(s.end) : Infinity, done = at && at >= endP - 1;
      var cls = done ? 'done' : k === cur ? 'now' : k < cur ? 'behind' : '';
      var st = done ? 'Read' : k === cur ? 'This ' + (day ? 'day' : 'week') : k < cur ? 'Catch up' : '';
      var links = s.chs.map(function (c) { return '<a href="' + esc(d[2]) + '#' + esc(c[1]) + '">' + esc(c[0]) + '</a>'; }).join('<br>');
      return '<li class="' + cls + '"><span class="d">' + esc(fmt(s.date)) + '</span><span>' + links + '</span><span class="s">' + st + '</span></li>';
    }).join('');
    var now = sessions[Math.max(0, cur)], endDate = sessions[sessions.length - 1].date;
    var nowTxt = cur < 0 ? 'The circle starts on ' + fmt(sessions[0].date) + ' with ' + sessions[0].chs.map(function (c) { return c[0]; }).join(', ') + '.'
      : cur >= sessions.length - 1 && today > endDate ? 'The schedule finished on ' + fmt(endDate) + '.'
      : now.chs.map(function (c) { return c[0]; }).join(', ');
    view.innerHTML = '<h2>' + esc(title || d[0]) + '</h2><p class="cc-sub">' + (title ? esc(d[0]) + ' · ' : '') + esc(d[1]) + ' · ' + sessions.length + ' sessions, ' + (day ? 'daily' : 'weekly') + ', ' + esc(fmt(sessions[0].date)) + ' to ' + esc(fmt(endDate)) + '</p>' +
      '<div class="cc-now"><b>' + (cur < 0 ? 'Coming up' : 'Now reading') + '</b><p>' + esc(nowTxt) + '</p></div>' +
      '<div class="cc-acts"><a class="dk-btn" href="' + esc(d[2]) + (now ? '#' + esc(now.chs[0][1]) : '') + '">Open the text</a><button type="button" class="dk-btn alt" id="cc-share">Share the link</button><a class="dk-btn alt" href="/circle/">New circle</a></div>' +
      '<ol class="cc-list">' + rows + '</ol><p class="cc-sub" style="font-size:15px">Your progress is read from this device: chapters you have read past are marked Read.</p>';
    view.hidden = false;
    document.title = (title || d[0]) + ' · Reading circle · TIA';
    document.getElementById('cc-share').addEventListener('click', function () {
      var url = location.href, b = this;
      if (navigator.share) navigator.share({ title: document.title, url: url }).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(url).then(function () { b.textContent = 'Link copied'; setTimeout(function () { b.textContent = 'Share the link'; }, 2000); });
    });
  }
})();
