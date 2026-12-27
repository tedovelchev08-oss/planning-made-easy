/* ============================================================
   THE SKY, COMPUTED
   ------------------------------------------------------------
   Nothing here is drawn from imagination: the bright stars stand where they
   stood over the couple at ten that night, the Milky Way runs along the real
   galactic plane, and the moon is as old as it was. Only the faintest stars are
   scattered by chance.
   One approximation: the clock is taken as local solar time, which makes the
   longitude cancel out, so no coordinates are asked for. The sky can be turned by
   up to half a time zone, about seven degrees.
     Sky.night(iso)                    -> { lst, age, lit, phase, shower }
     Sky.paint(canvas, w, h, night, o)   the sky overhead (o.zoom, o.lines)
     Sky.chart(svg, night)               the northern sky as a chart: the pole in the middle, the equator the rim
     Sky.trails(canvas, w, h, degrees)   what a camera would see round the pole star
   ============================================================ */
(function () {
'use strict';
var SYNODIC = 29.530588853, NEW_MOON = 2451550.1, RAD = Math.PI / 180, NS = 'http://www.w3.org/2000/svg';
/* bright northern stars, J2000: name, right ascension (hours), declination (degrees), magnitude */
var STARS = [
    ['Polaris',      2.530, 89.264, 1.98], ['Kochab',     14.845, 74.155, 2.08],
    ['Pherkad',     15.345, 71.834, 3.05], ['DeltaUMi',   17.537, 86.586, 4.36],
    ['EpsilonUMi',  16.766, 82.037, 4.23], ['ZetaUMi',    15.734, 77.794, 4.32],
    ['EtaUMi',      16.291, 75.755, 4.95],

    ['Dubhe',       11.062, 61.751, 1.79], ['Merak',      11.031, 56.382, 2.37],
    ['Phecda',      11.897, 53.695, 2.44], ['Megrez',     12.257, 57.033, 3.31],
    ['Alioth',      12.900, 55.960, 1.77], ['Mizar',      13.399, 54.925, 2.23],
    ['Alkaid',      13.792, 49.313, 1.86],

    ['Schedar',      0.675, 56.537, 2.24], ['Caph',        0.153, 59.150, 2.28],
    ['GammaCas',     0.945, 60.717, 2.47], ['Ruchbah',     1.430, 60.235, 2.68],
    ['EpsilonCas',   1.907, 63.670, 3.38],

    ['Deneb',       20.690, 45.280, 1.25], ['Sadr',       20.371, 40.257, 2.23],
    ['Albireo',     19.512, 27.960, 3.08], ['DeltaCyg',   19.750, 45.131, 2.87],
    ['Gienah',      20.770, 33.970, 2.48],

    ['Vega',        18.615, 38.784, 0.03], ['Altair',     19.846,  8.868, 0.76],
    ['Capella',      5.278, 45.998, 0.08], ['Arcturus',   14.261, 19.182, -0.05],

    ['Castor',       7.577, 31.888, 1.58], ['Pollux',      7.755, 28.026, 1.14],
    ['Betelgeuse',   5.919,  7.407, 0.50], ['Bellatrix',   5.418,  6.350, 1.64],

    ['Mirfak',       3.405, 49.861, 1.79], ['Algol',       3.136, 40.956, 2.09],
    ['Alpheratz',    0.140, 29.090, 2.06], ['Mirach',      1.162, 35.620, 2.06],
    ['Almach',       2.065, 42.330, 2.10],

    ['Eltanin',     17.943, 51.489, 2.23], ['Rastaban',   17.507, 52.301, 2.79],
    ['Thuban',      14.073, 64.376, 3.65], ['Edasich',    15.415, 58.966, 3.29],

    ['Alphecca',    15.578, 26.715, 2.22], ['Regulus',    10.140, 11.967, 1.40],
    ['Denebola',    11.818, 14.572, 2.14], ['Algieba',    10.333, 19.841, 2.08],

    ['Aldebaran',    4.599, 16.509, 0.85], ['Elnath',      5.438, 28.608, 1.65],
    ['CorCaroli',   12.934, 38.318, 2.89], ['Kornephoros', 16.504, 21.490, 2.77],
    ['ZetaHer',     16.688, 31.603, 2.81], ['Rasalhague',  17.582, 12.560, 2.08],

    ['Markab',      23.079, 15.205, 2.48], ['Scheat',     23.063, 28.083, 2.42],
    ['Algenib',      0.220, 15.184, 2.83], ['Alderamin',  21.309, 62.585, 2.45],
    ['BetaCep',     21.477, 70.561, 3.23], ['GammaCep',   23.656, 77.632, 3.21],
    ['Unukalhai',   15.738,  6.426, 2.63]
];

/* Real asterisms, not decorative joins. The Plough and Cassiopeia's W
   are the two shapes almost anyone can pick out, and the Summer
   Triangle spans three constellations, so between them something
   recognisable is on the chart whatever the date. */
var LINES = [
    ['Alkaid', 'Mizar'], ['Mizar', 'Alioth'], ['Alioth', 'Megrez'],
    ['Megrez', 'Phecda'], ['Phecda', 'Merak'], ['Merak', 'Dubhe'], ['Dubhe', 'Megrez'],

    ['Polaris', 'DeltaUMi'], ['DeltaUMi', 'EpsilonUMi'], ['EpsilonUMi', 'ZetaUMi'],
    ['ZetaUMi', 'EtaUMi'], ['EtaUMi', 'Pherkad'], ['Pherkad', 'Kochab'], ['Kochab', 'ZetaUMi'],

    ['Caph', 'Schedar'], ['Schedar', 'GammaCas'], ['GammaCas', 'Ruchbah'], ['Ruchbah', 'EpsilonCas'],

    ['Deneb', 'Sadr'], ['Sadr', 'Albireo'], ['DeltaCyg', 'Sadr'], ['Sadr', 'Gienah'],

    ['Vega', 'Deneb'], ['Deneb', 'Altair'], ['Altair', 'Vega']
];

/* the annual showers: name, peak month, peak day, days either side */
var SHOWERS = [
    ['the Quadrantids',  1,  3, 3],
    ['the Lyrids',       4, 22, 4],
    ['the Eta Aquariids',5,  6, 5],
    ['the Perseids',     8, 12, 6],
    ['the Orionids',    10, 21, 5],
    ['the Leonids',     11, 17, 4],
    ['the Geminids',    12, 14, 5]
];

var by = {}; STARS.forEach(function (s) { by[s[0]] = s; });
/* always the same chance */
function dice(seed) { return function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647; }; }
var FAINT = (function () { var r = dice(77), out = [], i; for (i = 0; i < 2600; i++) out.push([r() * 24, Math.asin(r() * 2 - 1) / RAD, 3.6 + 2.6 * Math.pow(r(), .5), r()]); return out; })();
/* the galactic plane, thickest towards Sagittarius: [ra, dec, how bright, how wide] */
var MILK = (function () {
  var r = dice(5), out = [], pole = [192.859 * RAD, 27.128 * RAD], node = 122.932 * RAD; for (var i = 0; i < 5200; i++) {
    var l = r() * 360, b = (r() + r() + r() + r() - 2) * 13 + 3 * Math.sin(l * .05), L = node - l * RAD, B = b * RAD, sd = Math.sin(pole[1]) * Math.sin(B) + Math.cos(pole[1]) * Math.cos(B) * Math.cos(L), d = Math.asin(sd), a = Math.atan2(Math.cos(B) * Math.sin(L), (Math.sin(B) - Math.sin(pole[1]) * sd) / Math.cos(pole[1])) + pole[0], core = .55 + .45 * Math.cos((l - 10) * RAD), rift = Math.exp(-Math.pow((b - 1.5 * Math.sin(l * .11)) / 2.6, 2)) * (l < 100 || l > 340 ? .85 : .3);
    if (r() < rift) continue; out.push([((a / RAD / 15) % 24 + 24) % 24, d / RAD, core * (.4 + .6 * r()), r()]);
  } return out;
})();
function julian(y, m, d) { if (m <= 2) { y -= 1; m += 12; } var A = Math.floor(y / 100); return Math.floor(365.25 * (y + 4716)) + Math.floor(30.6001 * (m + 1)) + d + 2 - A + Math.floor(A / 4) - 1524.5; }
function night(iso) {
  var p = (iso || '2027-06-12').split('-').map(Number), jd = julian(p[0], p[1], p[2]), lst = (((100.46 + .985647 * (jd - 2451545) + 15 * 22) % 360 + 360) % 360) / 15, age = ((jd + 22 / 24 - NEW_MOON) % SYNODIC + SYNODIC) % SYNODIC, sh = SHOWERS.filter(function (s) { return s[1] === p[1] && Math.abs(p[2] - s[2]) <= s[3]; })[0];
  return { lst: lst, age: age, frame: Math.round(age / SYNODIC * 30) % 30, lit: Math.round((1 - Math.cos(2 * Math.PI * age / SYNODIC)) * 50), phase: age < 1.85 || age >= 27.68 ? 'New Moon' : age < 5.54 ? 'Waxing Crescent' : age < 9.23 ? 'First Quarter' : age < 12.91 ? 'Waxing Gibbous' : age < 16.61 ? 'Full Moon' : age < 20.30 ? 'Waning Gibbous' : age < 23.99 ? 'Last Quarter' : 'Waning Crescent', shower: sh ? sh[0] : '' };
}
function size(c, w, h) { var r = Math.min(2, window.devicePixelRatio || 1); c.width = w * r; c.height = h * r; var g = c.getContext('2d'); if (g) g.setTransform(r, 0, 0, r, 0, 0); return g; }
var TINT = ['255,244,224', '214,228,255', '255,255,255', '255,222,184'];
function star(g, x, y, m, n) {
  var r = Math.max(.35, 2.35 - .5 * m), a = Math.min(1, 1.25 - m * .15), t = TINT[n % 4];
  if (m < 2.7) { var k = r * (m < 1.2 ? 9 : 6.5), q = g.createRadialGradient(x, y, 0, x, y, k); q.addColorStop(0, 'rgba(' + t + ',.55)'); q.addColorStop(.25, 'rgba(' + t + ',.13)'); q.addColorStop(1, 'rgba(' + t + ',0)'); g.fillStyle = q; g.beginPath(); g.arc(x, y, k, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(' + t + ',' + a + ')'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
}
/* looking up from halfway between the equator and the pole */
function paint(c, w, h, N, o) {
  var g = size(c, w, h); if (!g) return; o = o || {}; var S = Math.max(w, h) * (o.zoom || .62), d0 = 48 * RAD, bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, '#050a1c'); bg.addColorStop(1, '#0d1938'); g.fillStyle = bg; g.fillRect(0, 0, w, h);
  function at(ra, dec) { var H = (ra - N.lst) * 15 * RAD, d = dec * RAD, k = 1 + Math.sin(d0) * Math.sin(d) + Math.cos(d0) * Math.cos(d) * Math.cos(H); if (k < .25) return null; return [w / 2 - S * Math.cos(d) * Math.sin(H) / k, h / 2 - S * (Math.cos(d0) * Math.sin(d) - Math.sin(d0) * Math.cos(d) * Math.cos(H)) / k]; }
  g.globalCompositeOperation = 'lighter';
  MILK.forEach(function (s, i) { var p = at(s[0], s[1]); if (!p || p[0] < -90 || p[0] > w + 90 || p[1] < -90 || p[1] > h + 90) return; if (i % 6 === 0) { var k = S * (.05 + .10 * s[3]), q = g.createRadialGradient(p[0], p[1], 0, p[0], p[1], k); q.addColorStop(0, 'rgba(132,148,205,' + .055 * s[2] + ')'); q.addColorStop(1, 'rgba(132,148,205,0)'); g.fillStyle = q; g.fillRect(p[0] - k, p[1] - k, 2 * k, 2 * k); } g.fillStyle = 'rgba(214,222,255,' + (.10 + .40 * s[3] * s[2]) + ')'; g.fillRect(p[0], p[1], .8, .8); });
  FAINT.forEach(function (s, i) { var p = at(s[0], s[1]); if (p) star(g, p[0], p[1], s[2], i); });
  if (o.lines) { g.strokeStyle = 'rgba(196,208,255,.26)'; g.lineWidth = .8; LINES.forEach(function (l) { var a = at(by[l[0]][1], by[l[0]][2]), b = at(by[l[1]][1], by[l[1]][2]); if (a && b) { g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); } }); }
  STARS.forEach(function (s, i) { var p = at(s[1], s[2]); if (p) star(g, p[0], p[1], s[3], i); }); g.globalCompositeOperation = 'source-over';
}
function el(n, a) { var e = document.createElementNS(NS, n); for (var k in a) e.setAttribute(k, a[k]); return e; }
function chart(svg, N) {
  svg.textContent = ''; svg.setAttribute('viewBox', '-100 -100 200 200'); function at(s) { var r = 96 * (90 - s[2]) / 90, a = (N.lst - s[1]) * 15 * RAD; return [r * Math.sin(a), -r * Math.cos(a)]; }
  [32, 64, 96].forEach(function (r) { svg.appendChild(el('circle', { r: r, class: 'ring' })); }); for (var h = 0; h < 24; h += 2) { var a = (N.lst - h) * 15 * RAD; svg.appendChild(el('line', { class: 'ring', x1: 8 * Math.sin(a), y1: -8 * Math.cos(a), x2: 96 * Math.sin(a), y2: -96 * Math.cos(a) })); }
  LINES.forEach(function (l) { var a = at(by[l[0]]), b = at(by[l[1]]); svg.appendChild(el('line', { class: 'join', x1: a[0], y1: a[1], x2: b[0], y2: b[1] })); });
  STARS.forEach(function (s) { var p = at(s); svg.appendChild(el('circle', { class: 'star', cx: p[0].toFixed(2), cy: p[1].toFixed(2), r: Math.max(.6, 2.3 - .42 * s[3]).toFixed(2) })); });
}
var POLE = (function () { var r = dice(31), out = []; for (var i = 0; i < 260; i++) out.push([Math.pow(r(), .62), r() * 360, .25 + .75 * Math.pow(r(), 2.2), i]); return out; })();
function trails(c, w, h, deg) {
  var g = size(c, w, h); if (!g) return; var x = w * .5, y = h * .40, far = Math.hypot(w, h) * .72, bg = g.createRadialGradient(x, y, 0, x, y, far); bg.addColorStop(0, '#14224a'); bg.addColorStop(1, '#040817'); g.fillStyle = bg; g.fillRect(0, 0, w, h); g.lineCap = 'round';
  POLE.forEach(function (s) { var a = -s[1] * RAD; g.strokeStyle = 'rgba(' + TINT[s[3] % 4] + ',' + s[2] * .85 + ')'; g.lineWidth = .7 + s[2] * 1.3; g.beginPath(); g.arc(x, y, 7 + s[0] * far, a - Math.max(.004, deg * RAD), a); g.stroke(); }); star(g, x, y, .6, 0);
}
window.Sky = { night: night, paint: paint, chart: chart, trails: trails, star: star, size: size };
})();
