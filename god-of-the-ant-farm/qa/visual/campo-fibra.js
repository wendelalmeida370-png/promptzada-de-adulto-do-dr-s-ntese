// ============================================================
//  The fields of fibre in the 3D (front V, D-1066), in Node: every plant of the flax and the cotton at each age, near and from
//  afar, by the game's own recipe (js/fibra3d.js).
//   f1. every number whole; the plant stands on its tile (half a metre over its edge at most) and no taller than it is
//   f2. each age is a different picture: the sprout, the plant, the flower, the ripe
//   f3. pure: twice the same, the world's chance untouched, the field as it was
//   f4. a whole field of nine in budget: 40 thousand triangles near, 60 boxes from afar
//  Usage: node campo-fibra.js   (seconds)
// ============================================================
'use strict';
const path = require('path');
const T = require(path.join(__dirname, 'tres-node.js')); const L = T.load(); const G = L.G, THREE = L.THREE;
const F3 = G.Fibra3D, Es = G.Estates, TL = G.Space.TILE; G.S = { typeVer: 0 }; G.W.hAt = () => 1; const CH = 1 * G.Space.HM;
let falhas = 0; const ok = (n, c, d) => { if (!c) falhas++; console.log((c ? 'ok     ' : 'FALHOU ') + n + ' | ' + d); };
const V = new THREE.Vector3();
function faz(b, longe) { // the triangles of a whole field: the blades and the balls, their points and colours
  const r = { n: 0, box: 0, pts: [], ruim: 0 }; const pt = (x, y, z) => { if (![x, y, z].every(Number.isFinite)) r.ruim++; r.pts.push(x, y, z); };
  const g = { put(geo, m, c) { const p = geo.attributes.position; r.n += (geo.index ? geo.index.count : p.count) / 3; r.box++; if (!c || !c.every(Number.isFinite)) r.ruim++; for (let i = 0; i < p.count; i++) { V.fromBufferAttribute(p, i).applyMatrix4(m); pt(V.x, V.y, V.z); } } };
  const gp = { blade(x, y, z, w, ax, tx, ty, tz, cb, ct) { r.n++; if (![w, ax, ...cb, ...ct].every(Number.isFinite)) r.ruim++; pt(x, y, z); pt(tx, ty, tz); } };
  b.pl.forEach((p, k) => longe ? F3.longe(g, b, k, p) : F3.planta({ L: TL, g, gp }, b, k, p)); return r;
}
const IDADES = { broto: { g: 0.2, f: 0 }, planta: { g: 0.8, f: 0 }, flor: { g: 1, f: 0.6 }, maduro: { g: 1, f: 2 } };
const fora = [], iguais = [], cara = []; let rng = 0; const R0 = G.R; G.R = () => { rng++; return R0(); }; let puro = true;
for (const crop of Object.keys(Es.FIBRE_COL)) {
  const vistas = [];
  for (const i in IDADES) for (const longe of [false, true]) {
    const b = { id: 31, x: 10, y: 20, crop, pl: Array.from({ length: 9 }, () => ({ ...IDADES[i] })) }; const antes = JSON.stringify(b); const r = faz(b, longe), s = faz(b, longe);
    if (JSON.stringify(r) !== JSON.stringify(s) || JSON.stringify(b) !== antes) puro = false;
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, y0 = 1e9, y1 = -1e9; for (let k = 0; k < r.pts.length; k += 3) { const [x, y, z] = [r.pts[k], r.pts[k + 1], r.pts[k + 2]]; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    if (r.ruim || (r.n && (x0 < 10 * TL - 0.5 || x1 > 13 * TL + 0.5 || z0 < 20 * TL - 0.5 || z1 > 23 * TL + 0.5 || y0 < CH - 0.3 || y1 > CH + F3.ALTO[crop] * 1.45))) fora.push([crop, i, longe, r.ruim, +(y1 - CH).toFixed(2)]);
    if (!longe) { vistas.push(JSON.stringify(r.pts.slice(0, 3000)) + r.n); if (r.n > 40000) cara.push([crop, i, r.n]); } else if (r.box > 60) cara.push([crop, i, 'longe', r.box]);
    if (!longe) console.log(`       ${crop} ${i}: ${r.n} triângulos, até ${(y1 - CH).toFixed(2)} m`);
  }
  if (new Set(vistas).size !== vistas.length) iguais.push(crop);
}
G.R = R0;
ok('f1. as plantas no seu chão, os números inteiros', !fora.length, JSON.stringify(fora));
ok('f2. cada idade com o seu desenho', !iguais.length, JSON.stringify(iguais));
ok('f3. puro: igual duas vezes, sem sortear, o campo como estava', puro && !rng, 'sorteios ' + rng);
ok('f4. no orçamento', !cara.length, JSON.stringify(cara));
console.log(falhas ? 'FALHOU: ' + falhas : 'PASSOU'); process.exit(falhas ? 1 : 0);
