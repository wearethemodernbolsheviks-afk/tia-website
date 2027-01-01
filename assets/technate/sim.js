/* Technate: the workings, with no page attached, so a program can play it (tools/play_technate.js). Everything is in joules, watts and seconds. */
(function (root) {
  'use strict';
  var D = Math.PI / 180, SUN = 3.8e26, STARS = 1e22, LIGHT = 9e16, DEAD = 1.335e53, ALIVE = 1.5e52, WARM = 1.6e15;
  var REG = [['8040', 'Pittsburgh', -80, 40.4], ['8741', 'Chicago', -87.6, 41.9], ['7340', 'New York', -74, 40.7], ['9038', 'St Louis', -90.2, 38.6], ['7943', 'Toronto', -79.4, 43.7], ['9529', 'Houston', -95.4, 29.8], ['12247', 'Grand Coulee', -119, 47.9], ['11834', 'Los Angeles', -118.2, 34.1], ['9749', 'Winnipeg', -97.1, 49.9], ['9919', 'Mexico City', -99.1, 19.4], ['8223', 'Havana', -82.4, 23.1], ['14961', 'Anchorage', -149.9, 61.2],
    ['', 'South America', -60, -15], ['', 'Africa', 15, 0], ['', 'Europe', 20, 48], ['', 'The north, Moscow to Vladivostok', 100, 55], ['', 'India and the south', 78, 22], ['', 'China, the islands and Australia', 125, 8]];
  // what you can build. w: watts each, c: cost of the first, g: how fast the price climbs
  var ONE = { hand: { n: 'Hands', u: 75, c: 2.5, g: 1.085 }, wheel: { n: 'Water wheels', u: 2000, c: 26, g: 1.14 }, steam: { n: 'Steam engines', u: 150e3, c: 190, g: 1.16 }, turb: { n: 'Turbines', u: 25e6, c: 2600, g: 1.3 } };
  var TWO = { hyd: { n: 'Dams', w: 1e8, c: 3.2e9, g: 1.06 }, coal: { n: 'Coal sets', w: 3e8, c: 7e9, g: 1.045 }, wind: { n: 'Wind', w: 2.5e8, c: 1.1e10, g: 1.045 }, sun: { n: 'Sun', w: 1.5e9, c: 5e10, g: 1.04 }, fis: { n: 'Fission', w: 6e9, c: 5e11, g: 1.05 }, fus: { n: 'Fusion', w: 6e12, c: 3.2e14, g: 1.06 }, store: { n: 'Lakes, pumped full', w: 0, c: 6e9, g: 1.22 } };
  var STATS = ['reach', 'search', 'copy', 'shield', 'harvest', 'invar', 'force', 'convert'];
  function fresh(k) { return { v: 1, t: 0, act: 1, J: 0, m: 0, E: 0, F: 0, pk: 0, p: .1, B: 0, cap: 4000, one: { hand: 0, wheel: 0, steam: 0, turb: 0 }, lines: 0, hm: 1, tm: 1, hold: 1, cr: 1, two: { hyd: 1, coal: 0, wind: 0, sun: 0, fis: 0, fus: 0, store: 0 }, mul: { hyd: 1, coal: 1, wind: 1, sun: 1, fis: 1, fus: 1 }, all: 1, reg: 1, regb: 1, sh: .2, h: 8, wc: 18, week: 40, red: false, gm: 1, did: {}, docs: [], ev: [], u: 0, uk: 1, sm: .7, p4: null, earth: 0, spin: 0, k: k || 0, end: '', sold: 0, mean: 0, P: 0, hz: 60, lost: 0, inc: 0, ta: 0 }; }
  function doc(S, id) { if (S.docs.indexOf(id) < 0) { S.docs.push(id); S.ev.push(id); } }
  function price(S, id) { return S.act === 1 ? ONE[id].c * Math.pow(ONE[id].g, S.one[id]) : TWO[id].c * Math.pow(TWO[id].g, S.two[id]); }
  function bulk(S, id, n) { var g = (S.act === 1 ? ONE : TWO)[id].g; return price(S, id) * (Math.pow(g, n) - 1) / (g - 1); }
  function most(S, id) { var g = (S.act === 1 ? ONE : TWO)[id].g, have = S.act === 1 ? S.m : S.E; return Math.max(0, Math.floor(Math.log(1 + have * (g - 1) / price(S, id)) / Math.log(g) + 1e-9)); }
  function buy(S, id, n) { n = Math.min(n, most(S, id)); if (n < 1) return 0; var c = bulk(S, id, n); if (S.act === 1) { S.m -= c; S.one[id] += n; if (id === 'hand') { doc(S, 'hand'); if (S.one.hand >= 5) doc(S, 'hands5'); } if (id === 'wheel') doc(S, 'wheel'); if (id === 'steam') doc(S, 'steam'); if (id === 'turb') doc(S, 'turbine'); } else { S.E -= c; S.two[id] += n; if (id === 'coal' && S.two.coal >= 25) doc(S, 'smoke'); } return n; }
  function capW(S) { var o = S.one; return o.hand * 75 * S.hm + o.wheel * 2000 * S.tm + o.steam * 150e3 * S.tm + o.turb * 25e6 * S.tm; }
  function wages(S) { return S.one.hand * .03 + S.one.steam * .06 + S.one.turb * .33; }
  function demand(S) { return 330 * Math.pow(1.95, S.lines) * Math.pow(.1 / S.p, 1.5) * S.cr * S.hold; }
  function best(S) { var c = Math.max(75, capW(S)); return Math.max(1e-7, .1 * Math.pow(330 * Math.pow(1.95, S.lines) * S.cr * S.hold / c, 1 / 1.5)); }
  function lineCost(S) { return 6 * Math.pow(2.05, S.lines); }
  function turn(S, f) { var j = 50 * f * (S.did.bear ? 2 : 1); S.J += j; if (S.act === 1) S.B += j; if (S.end === 'all') S.J = S.J; return j; }
  // the day: each kind of plant has its own hours
  var sunAt = function (h) { return h > 6 && h < 18 ? Math.sin((h - 6) / 12 * Math.PI) * Math.PI : 0; }, windAt = function (h) { return 1 + .55 * Math.cos((h - 3) / 24 * 2 * Math.PI); }, want = function (h) { return .72 + .3 * Math.exp(-Math.pow((h - 18.5) / 2.6, 2)) * 2.4 + .18 * Math.exp(-Math.pow((h - 8) / 2, 2)); };
  function plant(S) { var a = S.two, m = S.mul, sm = 1 / (1 + a.coal * .0045), z = S.all * (1 + .16 * (Math.min(S.reg, 12) - 1)) * Math.pow(1.45, Math.max(0, S.reg - 12)) * S.regb; var o = { hyd: a.hyd * TWO.hyd.w * m.hyd * z, coal: a.coal * TWO.coal.w * m.coal * sm * z, wind: a.wind * TWO.wind.w * m.wind * z * (sm + 1) / 2, sun: a.sun * TWO.sun.w * m.sun * z * sm, fis: a.fis * TWO.fis.w * m.fis * z, fus: a.fus * TWO.fus.w * m.fus * z }; o.sum = o.hyd + o.coal + o.wind + o.sun + o.fis + o.fus; return o; }
  function at(o, h, flat) { return flat ? o.sum : o.hyd + o.coal + o.fis + o.fus + o.wind * windAt(h) + o.sun * sunAt(h); }
  function inWin(S, h) { var d = Math.abs(((h - S.wc + 36) % 24) - 12); return d <= 4.5; }
  function keep(S, o) { return Math.min(1, S.two.store * 9e9 * Math.pow(S.two.store, 1.6) / Math.max(1, o.sum * 6)); }
  // of what's made at hour h: how much is caught
  function caught(S, o, h) { var s = at(o, h, S.flat), d = o.sum * S.sh * want(h), x = s - d; if (x <= 0) return { s: s, d: d, got: 0, lost: 0, short: -x }; var k = S.flat ? 1 : inWin(S, h) ? 1 : .3 + .7 * keep(S, o); return { s: s, d: d, got: x * k, lost: x * (1 - k), short: 0 }; }
  function dayShare(S) { var o = plant(S), g = 0, l = 0; for (var h = .5; h < 24; h++) { var c = caught(S, o, h); g += c.got; l += c.lost; } return g / (g + l || 1); }
  function free(S) { return .25 + .75 * (40 - S.week) / 40; }
  function found(S) { if (S.act < 2) return 0; var w = Math.max(8, Math.log(Math.max(10, S.P)) / Math.LN10); return .085 * Math.pow(w - 7, 1.35) * free(S) * (S.red ? .35 + 1.9 * S.sh : .3) * S.gm * (S.act >= 3 ? 1.5 : 1); }
  function regCost(S) { var k = S.reg; return k < 12 ? 9e9 * Math.pow(2.35, k - 1) : 1.6e14 * Math.pow(3.1, k - 12); }
  function sync(S, off) { if (S.reg >= 18 || S.E < regCost(S)) return 'no'; var q = Math.abs(off); if (q > 42) { S.E -= regCost(S) * .15; return 'trip'; } S.E -= regCost(S); S.reg++; S.regb *= q < 7 ? 1.05 : q < 20 ? 1.02 : 1; S.nq = (S.nq || 0) + (q < 7 ? 1 : 0); doc(S, S.reg <= 12 ? 'r' + (S.reg - 1) : 'g' + (S.reg - 1)); if (S.reg === 18) { S.flat = true; } return q < 7 ? 'dead' : 'ok'; }

  var x = function (k) { return function (S) { return !!S.did[k]; }; };
  var ORD = [
    // the price system
    { id: 'bear', t: 'Grease the bearings', d: 'The handle does twice as much.', w: function (S) { return S.act === 1 && S.one.hand >= 1; }, m: 6 },
    { id: 'cells', t: 'A rack of old batteries', d: 'Keeps fifty times more for the evening.', w: function (S) { return S.act === 1 && S.one.hand >= 2; }, m: 9, go: function (S) { S.cap *= 50; } },
    { id: 'clerk', t: 'Give a clerk the price list', d: 'He sets the price for you, all day, at whatever sells the lot.', w: function (S) { return S.act === 1 && S.lines >= 1; }, m: 24, go: function (S) { S.auto = 1; } },
    { id: 'stop', t: 'Hire a man with a stopwatch', d: 'Hands do 60 per cent more, for the same pay.', w: function (S) { return S.act === 1 && S.one.hand >= 7; }, m: 32, go: function (S) { S.hm *= 1.6; doc(S, 'stopwatch'); } },
    { id: 'gov', t: 'Set the governors', d: 'Every machine gives half as much again.', w: function (S) { return S.act === 1 && S.one.steam >= 1; }, m: 420, go: function (S) { S.tm *= 1.5; S.cap *= 200; } },
    { id: 'laid', t: 'Let the hands go', d: 'A steam engine doesn’t want paying. They were some of your customers.', w: function (S) { return S.act === 1 && S.one.steam >= 3 && S.one.hand > 0; }, m: 0, go: function (S) { S.one.hand = 0; S.m += 240; S.hold *= .9; doc(S, 'laid'); } },
    { id: 'hold', t: 'Form a holding company', d: 'Borrow against the plant, then borrow against that. $3,000, now.', w: function (S) { return S.act === 1 && S.one.steam >= 6; }, m: 0, go: function (S) { S.m += 3000; S.frag = 1; doc(S, 'holding'); } },
    { id: 'rotor', t: 'Bigger rotors', d: 'Machines give twice as much.', w: function (S) { return S.act === 1 && S.one.turb >= 1; }, m: 5200, go: function (S) { S.tm *= 2; } },
    { id: 'dump', t: 'Run the surplus to earth', d: 'If there’s less of it about, the price might hold.', w: function (S) { return S.act === 1 && S.cr < .55; }, m: 0, go: function (S) { S.dumped = 1; doc(S, 'dump'); } },
    { id: 'sign', t: 'Sign it over to the Technate', d: 'They’ve got a continent to run and they don’t want money for it. They don’t want money at all.', big: 1, w: function (S) { return S.act === 1 && S.cr < .25; }, m: 0, go: function (S) { S.act = 2; S.ta = 0; S.m = 0; S.E = 1.2e10; S.two.hyd = 2; doc(S, 'signed'); doc(S, 'cert'); doc(S, 'who'); doc(S, 'r0'); } },
    // the technate
    { id: 'turbo', t: 'Recut the turbine blades', d: 'Dams and coal sets, doubled.', w: function (S) { return S.act === 2 && S.reg >= 2; }, f: 4, go: function (S) { S.mul.hyd *= 2; S.mul.coal *= 2; } },
    { id: 'windo', t: 'Try a big propeller on a hill', d: 'Wind. It blows hardest at night.', w: function (S) { return S.act === 2 && S.reg >= 3; }, f: 9, go: function (S) { S.ok_wind = 1; doc(S, 'wind'); } },
    { id: 'hydl', t: 'Turn the rivers round', d: 'One river system from the Yukon to the Gulf. Dams, times three.', w: function (S) { return S.act === 2 && S.reg >= 5; }, f: 34, e: 1.5e12, go: function (S) { S.mul.hyd *= 3; S.ok_store = 1; } },
    { id: 'drop', t: 'Open your breaker', d: 'Everybody else has.', big: 1, w: function (S) { return S.dropping > 0 && !S.red; }, m: 0, go: function (S) { S.red = true; S.dropping = 0; S.ta = 0; S.sh = .35; S.dark = 1; doc(S, 'dark'); doc(S, 'sheet'); doc(S, 'suits'); } },
    { id: 'w30', t: 'Thirty hours', d: 'Shorter week. People who aren’t tired find things out.', w: function (S) { return S.red; }, f: 14, go: function (S) { S.week = 30; doc(S, 'w30'); doc(S, 'vote'); } },
    { id: 'rota', t: 'Tear up Order 212', d: 'Everybody who’s here is from here. Findings come in half as fast again.', w: function (S) { return S.red && S.did.w30; }, f: 30, go: function (S) { S.gm *= 1.5; doc(S, 'rota'); } },
    { id: 'cert', t: 'Stop printing certificates', d: 'Take what you need. Takes the count out of it, and frees everybody who was doing the counting.', w: function (S) { return S.red && S.did.w30 && S.reg >= 8; }, f: 70, go: function (S) { S.gm *= 1.5; S.all *= 1.5; doc(S, 'certs'); } },
    { id: 'sheet', t: 'Print the sheet', d: 'Same two sides everywhere. Every station runs to one plan. Half as much again.', w: function (S) { return S.act === 2 && S.red; }, f: 45, go: function (S) { S.all *= 1.5; doc(S, 'print'); } },
    { id: 'suno', t: 'Strips of silicon', d: 'Sun. Noon, mostly.', w: function (S) { return S.act === 2 && S.red; }, f: 60, go: function (S) { S.ok_sun = 1; doc(S, 'sun'); } },
    { id: 'w16', t: 'Sixteen hours', d: 'The number in the pamphlet.', w: x('cert'), f: 130, go: function (S) { S.week = 16; doc(S, 'w16'); } },
    { id: 'fiso', t: 'Split the atom', d: 'Fission. Runs all day and all night.', w: function (S) { return S.act === 2 && S.red && S.did.suno; }, f: 150, e: 2e14, go: function (S) { S.ok_fis = 1; doc(S, 'fission'); } },
    { id: 'sun2', t: 'Grow the crystals in sheets', d: 'Sun, times six.', w: function (S) { return S.act === 2 && S.did.suno; }, f: 190, go: function (S) { S.mul.sun *= 6; } },
    { id: 'wind2', t: 'Hundred-metre blades', d: 'Wind, times eight.', w: function (S) { return S.act === 2 && S.red && S.did.windo; }, f: 110, go: function (S) { S.mul.wind *= 8; } },
    { id: 'shut', t: 'Rake out the coal sets', d: 'Nothing burns any more, and the sky’s back.', w: function (S) { return S.act === 2 && S.red && S.did.sun2 && S.two.coal > 0; }, f: 120, go: function (S) { S.two.coal = 0; S.nocoal = 1; S.all *= 1.35; doc(S, 'shut'); } },
    { id: 'w8', t: 'Eight hours, a week', d: 'Two mornings.', w: x('w16'), f: 300, go: function (S) { S.week = 8; doc(S, 'w8'); } },
    { id: 'fis2', t: 'Run it on its own ashes', d: 'Fission, times five. Most of what was waste is fuel.', w: function (S) { return S.act === 2 && S.did.fiso; }, f: 380, go: function (S) { S.mul.fis *= 5; doc(S, 'dust'); } },
    { id: 'dc', t: 'Lines a continent long', d: 'Direct current, a million volts. Everything, doubled.', w: function (S) { return S.act === 2 && S.red && S.reg >= 12; }, f: 260, go: function (S) { S.all *= 2; } },
    { id: 'fuso', t: 'Hold a piece of the sun', d: 'Fusion. Ninety seconds to start with.', w: function (S) { return S.act === 2 && S.reg >= 14 && S.did.fiso; }, f: 480, e: 3e15, go: function (S) { S.ok_fus = 1; doc(S, 'fusion'); } },
    { id: 'fus2', t: 'Run it on sea water', d: 'Fusion, times five.', w: function (S) { return S.act === 2 && S.did.fuso; }, f: 520, go: function (S) { S.mul.fus *= 5; doc(S, 'sea'); } },
    { id: 'w3', t: 'Three hours', d: 'If you like.', w: x('w8'), f: 560, go: function (S) { S.week = 3; doc(S, 'w3'); } },
    { id: 'merc', t: 'Take Mercury apart', d: 'There’s no more room for heat down here. Make mirrors out of it, and hang them round the sun.', big: 1, w: function (S) { return S.reg >= 18 && S.warm > .93; }, f: 640, e: 2.5e16, go: function (S) { S.act = 3; S.ta = 0; S.u = 2e-12; doc(S, 'mercury'); doc(S, 'mirror1'); } },
    // round the sun
    { id: 'm1', t: 'Mirrors that make mirrors', d: 'They spread twice as fast.', w: function (S) { return S.act === 3 && S.u > 1e-10; }, f: 500, go: function (S) { S.uk *= 1.7; } },
    { id: 'm2', t: 'Foundries on the day side', d: 'Half as fast again.', w: x('m1'), f: 900, e: 1e19, go: function (S) { S.uk *= 1.5; } },
    { id: 'm3', t: 'Sails, so they fly themselves', d: 'Half as fast again.', w: x('m2'), f: 1500, e: 1e22, go: function (S) { S.uk *= 1.5; } },
    { id: 'gap', t: 'Leave a gap for the Earth', d: 'Half a billionth of the output.', w: function (S) { return S.act === 3 && S.u > .02; }, m: 0, go: function (S) { S.gm *= 1.5; doc(S, 'gap'); } },
    { id: 'w0', t: 'Stop counting hours', d: 'Nobody can tell which ones were work.', w: function (S) { return S.did.w3 && S.act >= 3; }, f: 1400, go: function (S) { S.week = 0; S.gm *= 1.3; doc(S, 'w0'); } },
    { id: 'tin', t: 'Send a tin', d: 'A machine the size of a coffee tin, that makes more of itself and lights up whatever it lands by.', big: 1, w: function (S) { return S.act === 3 && S.u > .9; }, f: 2600, e: 4e27, go: function (S) { S.act = 4; S.ta = 0; S.p4 = { p: 1, q: 0, found: 1, lit: 1, conv: 0, pts: 10, used: 0, s: { reach: 0, search: 0, copy: 0, shield: 0, harvest: 0, invar: 0, force: 0, convert: 0 }, won: 0, lost: 0, clock: 0, buys: 0 }; doc(S, 'tin'); } },
    // the stars
    { id: 'relay', t: 'Say it every second', d: 'The sheet, both sides, on every frequency, for ever. Half as many go over.', w: function (S) { return S.p4 && S.docs.indexOf('drift') > -1; }, f: 1700, go: function (S) { S.p4.relay = 1; } },
    { id: 'force', t: 'Close the line to them', d: 'Tins can shut down a trader’s station. They’ll try to shut yours.', w: function (S) { return S.p4 && S.p4.q > 200; }, f: 1500, go: function (S) { S.p4.war = 1; S.p4.clock = 21; doc(S, 'padlock'); } },
    { id: 'flood', t: 'Give it away in their market', d: 'Nobody can sell what’s lying about free. Three traders in four come back.', rep: 1, w: function (S) { return S.p4 && S.did.force && S.p4.q / (S.p4.p + S.p4.q) > .004; }, cost: function (S) { return { e: S.P * 25 }; }, go: function (S) { var k = S.p4.q * .75; S.p4.q -= k; S.p4.p += k; doc(S, 'flood'); } },
    { id: 'fast', t: 'Smaller tins', d: 'Thimbles. They double and arrive a third quicker.', w: function (S) { return S.p4 && S.p4.p > 1e6; }, f: 2600, go: function (S) { S.p4.fast = 1.33; } },
    { id: 'anti', t: 'Turn matter into light', d: 'All of it, with nothing left over. The dust and the dead stars first. New setting on the tins: Convert.', big: 1, w: function (S) { return S.p4 && S.p4.found > 1e12; }, f: 4200, go: function (S) { S.p4.anti = 1; S.p4.pts += 3; doc(S, 'anti'); } },
    { id: 'leave', t: 'Leave them lit', d: 'Stop here.', big: 1, w: function (S) { return S.fork && !S.end; }, m: 0, go: function (S) { S.end = 'lit'; S.endt = 0; } },
    { id: 'every', t: 'Convert them', d: 'It’s the last eleven per cent.', big: 1, w: function (S) { return S.fork && !S.end; }, m: 0, go: function (S) { S.end = 'all'; S.endt = 0; } }
  ];
  function cost(S, o) { var c = o.cost ? o.cost(S) : { e: o.e || 0, f: o.f || 0, m: o.m || 0 }; if (S.k) c = { e: c.e || 0, m: c.m || 0, f: (c.f || 0) * Math.pow(.75, S.k) }; return c; }
  function open(S) { return ORD.filter(function (o) { return (!S.did[o.id] || o.rep) && o.w(S); }); }
  function can(S, o) { var c = cost(S, o); return S.m >= (c.m || 0) && S.E >= (c.e || 0) && S.F >= (c.f || 0); }
  function give(S, id) { var o = ORD.filter(function (q) { return q.id === id; })[0]; if (!o || (S.did[id] && !o.rep) || !o.w(S) || !can(S, o)) return false; var c = cost(S, o); S.m -= c.m || 0; S.E -= c.e || 0; S.F -= c.f || 0; S.did[id] = (S.did[id] || 0) + 1; if (o.go) o.go(S); return true; }
  function ptCost(S) { return 2e28 * Math.pow(40, S.p4.buys); }
  function pt(S) { var q = S.p4; if (S.E < ptCost(S) || q.pts >= 20 + Math.floor(q.won / 2)) return false; S.E -= ptCost(S); q.buys++; q.pts++; return true; }
  function set(S, k, d) { var q = S.p4, n = q.s[k] + d; if (n < 0 || (d > 0 && q.used >= q.pts)) return false; q.s[k] = n; q.used += d; return true; }

  function step(S, dt) {
    S.t += dt; S.ta += dt; if (S.end) { ending(S, dt); return; }
    if (S.act === 1) {
      if (S.auto) S.p += (best(S) - S.p) * Math.min(1, dt * 2);
      var C = capW(S), gen = C * dt; S.J += gen; S.B += gen; var D1 = demand(S), sell = Math.min(S.B, D1 * dt); S.B -= sell; if (S.B > S.cap + C) { S.lost += S.B - S.cap - C; S.B = S.cap + C; }
      var inc = sell / 50 * S.p; if (sell > 0 && S.J > 400) doc(S, 'sold'); S.m += inc; S.sold = sell / dt; var wg = wages(S) * dt; S.m = Math.max(0, S.m - wg); S.inc = (inc - wg) / dt; S.P = C;
      if (S.one.turb >= 4 || S.cr < 1) { if (S.cr === 1) { doc(S, 'crash'); } S.cr = Math.max(.02, S.cr * Math.exp(-dt / (S.dumped ? 26 : 30))); if (S.cr < .45) doc(S, 'cutoff'); }
      return;
    }
    if (S.act === 2) {
      var o = plant(S); S.h = (S.h + dt) % 24; var c = caught(S, o, S.h);
      S.warm = o.sum / WARM; var choke = S.warm > 1 ? 1 / S.warm : 1;
      if (S.dark > 0) { S.dark -= dt / 9; S.hz = Math.max(0, 60 * (1 - S.dark) - 20 * S.dark); choke = Math.max(0, 1 - S.dark * 1.2); }
      S.P = o.sum * choke; S.J += c.s * choke * dt; S.E += c.got * choke * dt; S.inc = c.got * choke; S.lostw = c.lost * choke; if (S.warm > 1) doc(S, 'heat');
      if (!S.dark || S.dark <= 0) { S.dark = 0; S.hz = 60 - Math.min(1.4, c.short / (o.sum || 1) * 3) + .015 * Math.sin(S.t * 1.7); }
      S.F += found(S) * dt * (c.short ? .5 : 1);
      if (!S.red) { if (S.ta > 50) doc(S, 'survey'); if (S.reg >= 4) doc(S, 'day'); if (S.reg >= 5) doc(S, 'barred'); if (S.reg >= 6) { doc(S, 'expand'); S.sh = .12; } if (S.reg >= 6 && S.ta > 200) doc(S, 'pamphlet'); if (S.reg >= 7) { S.wt = (S.wt || 0) + dt; if (S.wt > 12) doc(S, 'why'); if (S.wt > 30 && !S.dropping) { S.dropping = 1e-6; doc(S, 'drop'); } } if (S.dropping) { S.dropping = Math.min(1, S.dropping + dt / 16); S.hz = 60 - 1.6 * S.dropping - 3 * Math.pow(S.dropping, 6); } }
      return;
    }
    if (S.act === 3) {
      var k = .052 * S.uk * S.sm * (1 - S.u), nu = Math.min(.9999, S.u * Math.exp(k * dt)); S.u = nu; S.P = SUN * S.u + WARM; S.J += S.P * dt; S.inc = S.P * (1 - S.sm); S.E += S.inc * dt; S.F += found(S) * dt * (1 + (1 - S.sm)); S.hz = 60; if (S.u > .3) doc(S, 'dimmer'); return;
    }
    var q = S.p4, s = q.s, n = Math.max(1, Math.ceil(dt / .5)), h = dt / n; S.hz = 60;
    for (var i = 0; i < n; i++) four(S, q, s, h);
    S.F += found(S) * dt;
    if (q.conv >= DEAD * .9999) { q.conv = DEAD; doc(S, 'nine'); S.wait = (S.wait || 0) + dt; if (S.wait > 7) doc(S, 'drawer'); if (S.wait > 16) { doc(S, 'fork'); S.fork = 1; } }
  }
  function four(S, q, s, h) {
    var tot = q.p + q.q, tr = q.q / (tot || 1), far = Math.log(q.found + 1) / Math.LN10, room = 1 - Math.min(1, Math.log(1 + tot) / Math.LN10 / 34), fx = q.fast || 1;
    var grow = .0235 * s.copy * room * fx, die = .05 / (1 + Math.pow(s.shield, 1.5) * 1.3) * (1 + far * .05), dr = (q.p > 300 ? .0034 * (1 + far * .22) / (1 + Math.pow(s.invar, 1.7) * .9) * (q.relay ? .5 : 1) : 0);
    if (far > 21.9) die *= .4;
    var np = q.p * Math.exp((grow - die - dr) * h); q.q += q.p * dr * h; q.q *= Math.exp((.03 + .006 * s.copy) * room * h); q.p = np; if (q.p < 1) q.p = 1;
    if (q.q > 20) doc(S, 'drift'); if (q.q > 2e3) doc(S, 'terms'); if (tr > .03) doc(S, 'market'); if (q.lit > 1.5) doc(S, 'first');
    q.found = Math.min(STARS, q.found + Math.min(q.found * .5 + 1, q.p * s.reach * s.search * .0022 * (1 - tr) * fx) * h); if (q.found > STARS * .995) q.found = STARS;
    q.lit = Math.min(q.found, q.lit + Math.min(q.p * s.harvest * .012 * (1 - tr), (q.found - q.lit) * .2) * h);
    var mine = q.lit * (1 - tr * .6), cw = 0; S.P = SUN * .95 * mine;
    if (q.anti && s.convert) { var there = DEAD * q.found / STARS, d = Math.min(there - q.conv, q.p * s.convert * 1.2e29 * h, (there - q.conv) * .035 * Math.sqrt(s.convert) * h); d = Math.max(0, d) * (1 - tr); q.conv += d; cw = d * LIGHT / h; if (q.conv * LIGHT > S.J * .5) doc(S, 'anti2'); }
    S.P += cw; S.J += S.P * h; S.E += S.P * .5 * h; S.inc = S.P * .5;
    if (q.war && q.q > 30) { q.clock += h; if (q.clock > 27) { q.clock = 0; var a = q.p * Math.pow(.25 + s.force, 1.6), b = q.q * 4, w = a / (a + b), win = a > b; q.q *= 1 - .8 * w; q.p *= 1 - .12 * (1 - w); if (win) q.won++; else q.lost++; q.bat = { n: q.won + q.lost, win: win, w: w, t: S.t }; S.ev.push('battle'); } }
  }
  function ending(S, dt) { S.endt += dt; if (S.end === 'all') { var q = S.p4, a = ALIVE * LIGHT; S.J = DEAD * LIGHT + a * Math.min(1, S.endt / 16); S.P = S.endt < 16 ? a / 16 : 0; S.E = 0; if (q && S.endt > 16) { q.p = 0; q.q = 0; q.lit = 0; } } }
  var api = { REG: REG, ONE: ONE, TWO: TWO, STATS: STATS, ORD: ORD, SUN: SUN, STARS: STARS, DEAD: DEAD, LIGHT: LIGHT, fresh: fresh, step: step, buy: buy, price: price, bulk: bulk, most: most, turn: turn, capW: capW, wages: wages, demand: demand, best: best, lineCost: lineCost, plant: plant, at: at, caught: caught, want: want, dayShare: dayShare, keep: keep, inWin: inWin, found: found, regCost: regCost, sync: sync, open: open, cost: cost, can: can, give: give, pt: pt, ptCost: ptCost, set: set, doc: doc, D: D };
  if (typeof module !== 'undefined') module.exports = api; else root.TechnateSim = api;
})(typeof window === 'undefined' ? globalThis : window);
