/* Monogrid: grid glyphs to polygons, and a small TrueType writer. Shared by the page and the Node test. */
var MG = (function () {
  var TRI = {
    '7': [[0, 0], [1, 0], [0, 1]],          // solid top-left      (x right, y down inside the cell)
    '9': [[0, 0], [1, 0], [1, 1]],          // solid top-right
    '3': [[1, 0], [1, 1], [0, 1]],          // solid bottom-right
    '1': [[0, 0], [1, 1], [0, 1]]           // solid bottom-left
  };
  var SQ = [[0, 0], [1, 0], [1, 1], [0, 1]];

  function unit(st) { return Math.floor(1000 / (st.capRows + st.descRows + 1)); }

  /* Without a pixel gap, merge the cells of a glyph into clean outlines: each cell is four quarter
     triangles meeting at its centre, a half-square is two of them, and only edges that no two
     quarters share are kept. Works on a half-unit grid, y down. */
  var QUARTERS = { '#': ['t', 'r', 'b', 'l'], '7': ['t', 'l'], '9': ['t', 'r'], '3': ['r', 'b'], '1': ['b', 'l'] };
  function mergedLoops(rows) {
    var edges = {}, key = function (a, b) { return a[0] + ',' + a[1] + '>' + b[0] + ',' + b[1]; };
    function add(a, b) {
      var rk = key(b, a);
      if (edges[rk]) { delete edges[rk]; return; }
      edges[key(a, b)] = [a, b];
    }
    for (var r = 0; r < rows.length; r++) for (var c = 0; c < rows[r].length; c++) {
      var q = QUARTERS[rows[r][c]]; if (!q) continue;
      var X = 2 * c, Y = 2 * r, C = [X + 1, Y + 1], TL = [X, Y], TR = [X + 2, Y], BR = [X + 2, Y + 2], BL = [X, Y + 2];
      q.forEach(function (s) {
        var tri = s === 't' ? [TL, TR, C] : s === 'r' ? [TR, BR, C] : s === 'b' ? [BR, BL, C] : [BL, TL, C];
        add(tri[0], tri[1]); add(tri[1], tri[2]); add(tri[2], tri[0]);
      });
    }
    var from = {};
    Object.keys(edges).forEach(function (k) { var e = edges[k], s = e[0].join(); (from[s] = from[s] || []).push(e); });
    var loops = [];
    Object.keys(edges).forEach(function () {});
    var left = Object.keys(edges).length;
    while (left > 0) {
      var startKey = Object.keys(from).find(function (s) { return from[s].length; });
      if (!startKey) break;
      var e = from[startKey].pop(); left--;
      var loop = [e[0]], cur = e[1];
      var guard = 0;
      while (cur.join() !== loop[0].join() && guard++ < 10000) {
        loop.push(cur);
        var outs = from[cur.join()];
        if (!outs || !outs.length) break;
        var prev = loop[loop.length - 2], best = 0;
        if (outs.length > 1) {
          // at a pinch point take the sharpest right turn so loops stay simple
          var din = Math.atan2(cur[1] - prev[1], cur[0] - prev[0]), bestA = 99;
          outs.forEach(function (o, i) {
            var a = Math.atan2(o[1][1] - cur[1], o[1][0] - cur[0]) - din;
            while (a <= -Math.PI) a += 2 * Math.PI; while (a > Math.PI) a -= 2 * Math.PI;
            var turn = -a; if (turn < bestA) { bestA = turn; best = i; }
          });
        }
        var nx = outs.splice(best, 1)[0]; left--;
        cur = nx[1];
      }
      // drop points in the middle of straight runs
      var clean = loop.filter(function (p, i) {
        var a = loop[(i - 1 + loop.length) % loop.length], b = loop[(i + 1) % loop.length];
        return (p[0] - a[0]) * (b[1] - p[1]) - (p[1] - a[1]) * (b[0] - p[0]) !== 0;
      });
      if (clean.length >= 3) loops.push(clean);
    }
    return loops;
  }

  /* cell shapes of one glyph in font units, y up, baseline 0 */
  function glyphPolys(st, rows) {
    var u = unit(st), out = [];
    var off = st.spacing * u / 2, gap = st.gap, tan = Math.tan(st.slant * Math.PI / 180);
    if (!(gap > 0)) {
      var loops = mergedLoops(rows).map(function (lp) {
        return lp.map(function (p) {
          var x = off + p[0] / 2 * u, y = (st.capRows - p[1] / 2) * u;
          return [Math.round(x + y * tan), Math.round(y)];
        });
      });
      if (!loops.length) return [];
      // outer outlines clockwise, counters the other way: flip all if the largest runs the wrong way
      var big = loops.reduce(function (m, l) { return Math.abs(area(l)) > Math.abs(area(m)) ? l : m; }, loops[0]);
      if (area(big) > 0) loops = loops.map(function (l) { return l.slice().reverse(); });
      return loops;
    }
    for (var r = 0; r < rows.length; r++) {
      for (var c = 0; c < rows[r].length; c++) {
        var ch = rows[r][c];
        var shape = ch === '#' ? SQ : TRI[ch];
        if (!shape) continue;
        var pts = shape.map(function (p) { return [p[0], p[1]]; });
        if (gap > 0) {
          var cx = 0, cy = 0;
          pts.forEach(function (p) { cx += p[0]; cy += p[1]; });
          cx /= pts.length; cy /= pts.length;
          var k = 1 - gap;
          pts = pts.map(function (p) { return [cx + (p[0] - cx) * k, cy + (p[1] - cy) * k]; });
        }
        var top = (st.capRows - r) * u;
        out.push(pts.map(function (p) {
          var x = off + (c + p[0]) * u, y = top - p[1] * u;
          return [Math.round(x + y * tan), Math.round(y)];
        }));
      }
    }
    return out.map(cw);
  }

  function area(c) {
    var a = 0;
    for (var i = 0; i < c.length; i++) { var p = c[i], q = c[(i + 1) % c.length]; a += p[0] * q[1] - q[0] * p[1]; }
    return a / 2;
  }
  /* TrueType wants outer contours clockwise (negative area with y up) */
  function cw(c) { return area(c) > 0 ? c.slice().reverse() : c; }

  /* ---------- binary helpers ---------- */
  function W() { this.b = []; }
  W.prototype.u8 = function (v) { this.b.push(v & 255); return this; };
  W.prototype.u16 = function (v) { this.b.push((v >> 8) & 255, v & 255); return this; };
  W.prototype.i16 = function (v) { return this.u16(v < 0 ? v + 65536 : v); };
  W.prototype.u32 = function (v) { this.b.push((v >>> 24) & 255, (v >>> 16) & 255, (v >>> 8) & 255, v & 255); return this; };
  W.prototype.tag = function (s) { for (var i = 0; i < 4; i++) this.u8(s.charCodeAt(i)); return this; };
  W.prototype.bytes = function (a) { for (var i = 0; i < a.length; i++) this.b.push(a[i]); return this; };
  W.prototype.pad4 = function () { while (this.b.length % 4) this.b.push(0); return this; };

  function checksum(b) {
    var s = 0;
    for (var i = 0; i < b.length; i += 4) s = (s + (((b[i] || 0) << 24) | ((b[i + 1] || 0) << 16) | ((b[i + 2] || 0) << 8) | (b[i + 3] || 0))) >>> 0;
    return s;
  }

  function encodeGlyph(contours) {
    if (!contours.length) return { bytes: [], box: null, pts: 0 };
    var xs = [], ys = [];
    contours.forEach(function (c) { c.forEach(function (p) { xs.push(p[0]); ys.push(p[1]); }); });
    var box = [Math.min.apply(null, xs), Math.min.apply(null, ys), Math.max.apply(null, xs), Math.max.apply(null, ys)];
    var w = new W();
    w.i16(contours.length).i16(box[0]).i16(box[1]).i16(box[2]).i16(box[3]);
    var n = 0;
    contours.forEach(function (c) { n += c.length; w.u16(n - 1); });
    w.u16(0);                                             // no instructions
    for (var i = 0; i < n; i++) w.u8(1);                  // every point on the curve, coordinates as int16
    var px = 0;
    contours.forEach(function (c) { c.forEach(function (p) { w.i16(p[0] - px); px = p[0]; }); });
    var py = 0;
    contours.forEach(function (c) { c.forEach(function (p) { w.i16(p[1] - py); py = p[1]; }); });
    w.pad4();
    return { bytes: w.b, box: box, pts: n, cnt: contours.length };
  }

  function utf16(s) { var a = []; for (var i = 0; i < s.length; i++) { var c = s.charCodeAt(i); a.push(c >> 8, c & 255); } return a; }

  /* build a .ttf from the editor state; returns a Uint8Array */
  function build(st, order) {
    var u = unit(st);
    var adv = Math.round((st.cols + st.spacing) * u);
    var asc = st.capRows * u, desc = st.descRows * u;
    var family = (st.name || 'Monogrid').replace(/[^\x20-\x7E]/g, '').trim() || 'Monogrid';
    var ps = family.replace(/[^A-Za-z0-9-]/g, '') || 'Monogrid';
    var italic = st.slant > 0;

    var glyphs = [];
    var nd = Math.round(u * 0.5);
    glyphs.push({ code: null, contours: [cw([[nd, 0], [nd, asc], [adv - nd, asc], [adv - nd, 0]]), cw([[nd + 60, 60], [adv - nd - 60, 60], [adv - nd - 60, asc - 60], [nd + 60, asc - 60]]).reverse()] });
    glyphs.push({ code: 32, contours: [] });
    order.forEach(function (ch) {
      if (!st.glyphs[ch]) return;
      glyphs.push({ code: ch.codePointAt(0), contours: glyphPolys(st, st.glyphs[ch]) });
    });
    glyphs = glyphs.filter(function (g) { return g.code === null || g.code < 0xFFFF; });

    var enc = glyphs.map(function (g) { return encodeGlyph(g.contours); });
    var glyf = new W(), loca = new W();
    var bb = [32767, 32767, -32768, -32768], maxPts = 0, maxCnt = 0, minR = 32767, maxExt = 0;
    enc.forEach(function (e) {
      loca.u32(glyf.b.length);
      glyf.bytes(e.bytes);
      if (e.box) {
        bb = [Math.min(bb[0], e.box[0]), Math.min(bb[1], e.box[1]), Math.max(bb[2], e.box[2]), Math.max(bb[3], e.box[3])];
        maxPts = Math.max(maxPts, e.pts); maxCnt = Math.max(maxCnt, e.cnt);
        minR = Math.min(minR, adv - e.box[2]); maxExt = Math.max(maxExt, e.box[2]);
      }
    });
    loca.u32(glyf.b.length);
    if (bb[0] > bb[2]) bb = [0, 0, 0, 0];

    var secs = Math.floor(Date.now() / 1000) + 2082844800;
    var head = new W();
    head.u32(0x00010000).u32(0x00010000).u32(0).u32(0x5F0F3CF5).u16(0x000B).u16(1000)
      .u32(Math.floor(secs / 4294967296)).u32(secs >>> 0).u32(Math.floor(secs / 4294967296)).u32(secs >>> 0)
      .i16(bb[0]).i16(bb[1]).i16(bb[2]).i16(bb[3]).u16(italic ? 2 : 0).u16(8).i16(2).i16(1).i16(0);

    var hhea = new W();
    hhea.u32(0x00010000).i16(asc).i16(-desc).i16(u * 2).u16(adv).i16(Math.min(0, bb[0])).i16(minR === 32767 ? 0 : minR).i16(maxExt)
      .i16(italic ? 1000 : 1).i16(italic ? Math.round(1000 * Math.tan(st.slant * Math.PI / 180)) : 0).i16(0)
      .i16(0).i16(0).i16(0).i16(0).i16(0).u16(glyphs.length);

    var hmtx = new W();
    enc.forEach(function (e) { hmtx.u16(adv).i16(e.box ? e.box[0] : 0); });

    var maxp = new W();
    maxp.u32(0x00010000).u16(glyphs.length).u16(maxPts).u16(maxCnt).u16(0).u16(0).u16(2).u16(0).u16(0).u16(0).u16(0).u16(0).u16(0).u16(0).u16(0);

    var codes = glyphs.map(function (g, i) { return [g.code, i]; }).filter(function (x) { return x[0] !== null; }).sort(function (a, b) { return a[0] - b[0]; });
    var segs = codes.map(function (x) { return [x[0], x[0], (x[1] - x[0] + 65536) % 65536]; });
    segs.push([0xFFFF, 0xFFFF, 1]);
    var sc = segs.length, sr = 2 * Math.pow(2, Math.floor(Math.log2(sc))), es = Math.floor(Math.log2(sc));
    var sub = new W();
    sub.u16(4).u16(16 + sc * 8).u16(0).u16(sc * 2).u16(sr).u16(es).u16(sc * 2 - sr);
    segs.forEach(function (s) { sub.u16(s[1]); }); sub.u16(0);
    segs.forEach(function (s) { sub.u16(s[0]); });
    segs.forEach(function (s) { sub.u16(s[2]); });
    segs.forEach(function () { sub.u16(0); });
    var cmap = new W();
    cmap.u16(0).u16(1).u16(3).u16(1).u32(12).bytes(sub.b);

    var names = [[1, family], [2, italic ? 'Italic' : 'Regular'], [3, ps + '-' + (italic ? 'Italic' : 'Regular') + '-' + secs], [4, family + (italic ? ' Italic' : ' Regular')], [5, 'Version 1.000'], [6, ps + '-' + (italic ? 'Italic' : 'Regular')]];
    var strs = names.map(function (n) { return utf16(n[1]); });
    var name = new W();
    name.u16(0).u16(names.length).u16(6 + 12 * names.length);
    var so = 0;
    names.forEach(function (n, i) { name.u16(3).u16(1).u16(0x409).u16(n[0]).u16(strs[i].length).u16(so); so += strs[i].length; });
    strs.forEach(function (s) { name.bytes(s); });

    var first = codes.length ? codes[0][0] : 32, last = codes.length ? codes[codes.length - 1][0] : 32;
    var os2 = new W();
    os2.u16(4).i16(adv).u16(400).u16(5).u16(0)
      .i16(650).i16(600).i16(0).i16(75).i16(650).i16(600).i16(0).i16(350)
      .i16(u).i16(Math.round(asc * 0.45)).i16(0)
      .bytes([2, 0, 0, 9, 0, 0, 0, 0, 0, 0])
      .u32(3).u32(0).u32(0).u32(0).tag('MGRD')
      .u16(italic ? 0x01 : 0x40).u16(Math.min(first, 0xFFFF)).u16(Math.min(last, 0xFFFF))
      .i16(asc).i16(-desc).i16(u * 2).u16(asc).u16(desc).u32(1).u32(0)
      .i16(st.xRows * u).i16(asc).u16(0).u16(32).u16(1);

    var post = new W();
    var ia = -st.slant;
    var iaFixed = Math.round(ia * 65536);
    post.u32(0x00030000).u32(iaFixed >>> 0).i16(-Math.round(u * 1.2)).i16(Math.round(u * 0.6)).u32(1).u32(0).u32(0).u32(0).u32(0);

    var tables = [['OS/2', os2], ['cmap', cmap], ['glyf', glyf], ['head', head], ['hhea', hhea], ['hmtx', hmtx], ['loca', loca], ['maxp', maxp], ['name', name], ['post', post]];
    var n = tables.length, srch = 16 * Math.pow(2, Math.floor(Math.log2(n)));
    var out = new W();
    out.u32(0x00010000).u16(n).u16(srch).u16(Math.floor(Math.log2(n))).u16(n * 16 - srch);
    var offset = 12 + 16 * n, headAt = 0;
    tables.forEach(function (t) {
      var b = t[1].b;
      out.tag(t[0]).u32(checksum(b)).u32(offset).u32(b.length);
      if (t[0] === 'head') headAt = offset;
      offset += Math.ceil(b.length / 4) * 4;
    });
    tables.forEach(function (t) { out.bytes(t[1].b).pad4(); });
    var adj = (0xB1B0AFBA - checksum(out.b)) >>> 0;
    out.b[headAt + 8] = adj >>> 24; out.b[headAt + 9] = (adj >>> 16) & 255; out.b[headAt + 10] = (adj >>> 8) & 255; out.b[headAt + 11] = adj & 255;
    return new Uint8Array(out.b);
  }

  return { build: build, glyphPolys: glyphPolys, unit: unit, TRI: TRI, SQ: SQ };
})();
if (typeof module !== 'undefined') module.exports = MG;
