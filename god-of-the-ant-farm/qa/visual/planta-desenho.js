// The drawing of a building's plan, storey by storey, to scale (planos/interiores-3-onda-a.md §9): the walls, the windows, the
// doors with the way they open, the stairs, each piece by its footprint and its name, the places people use with the way they
// face, the posts' places (papel) and the ways a feast keeps, each room by its name, its size and its height. An SVG and, from
// it, a PNG (qa/visual/planta-png.py: the Python of PLANTA_PY, or python3, with skia-python).
//   node qa/visual/planta-desenho.js PASTA palacio,grande_palacio grego,nordico [id=1234] [lado=S] [raiz=PASTA_DO_JOGO] [festa=1] [px=46] [sala=banquete]
'use strict';
const path = require('path'), fs = require('fs'), { execFileSync } = require('child_process');
const [out, tipos, povos, ...rest] = process.argv.slice(2);
if (!out || !tipos) { console.log('uso: node qa/visual/planta-desenho.js PASTA tipo[,tipo] [povo[,povo]] [id=] [lado=] [raiz=] [festa=1] [px=] [sala=]'); process.exit(2); }
const o = Object.fromEntries(rest.map(q => q.split('='))); const ROOT = path.resolve(o.raiz || path.join(__dirname, '../..'));
const G = require(ROOT + '/qa/nodemundo.js').load({ pacotes: false }); const In = G.Interiors; const PX = +(o.px || 46);
const N = { palacio: 6, grande_palacio: 8, palacio_colossal: 10 };
const f1 = x => (Math.round(x * 10) / 10).toFixed(1), f2 = x => (Math.round(x * 100) / 100), esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
function planoDe(t, c) {
  const n = +(o.n || N[t] || 0), id = +(o.id || 1234), s = o.lado || 'S'; const b = { id, type: t, style: c, x: 8, y: 8, w: n, h: n };
  b.ip = { v: In.REC_V, f: o.fam || 'forma.palacio', r: 0, t, u: In.TYPES[t].use, s, o: (1 << n) - 1, c, e: 3, k: 'ae', cl: c === 'egipcio' ? 'q' : 't', fl: 0, d: 1, w: 1, pw: 0, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0, n };
  return In.makeFam(b, b.ip, b.ip.f);
}
function andar(p, lv, W) {
  const E = []; const l = p.levels.find(q => q.lv === lv); const at = (w, a) => { const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; return [w.a[0] + (w.b[0] - w.a[0]) * a / L, w.a[1] + (w.b[1] - w.a[1]) * a / L]; };
  const R = (r, f, e) => E.push(`<rect x="${f2(r[0])}" y="${f2(r[1])}" width="${f2(r[2] - r[0])}" height="${f2(r[3] - r[1])}" fill="${f}" ${e || ''}/>`), T = (x, y, s, t, e) => E.push(`<text x="${f2(x)}" y="${f2(y)}" font-size="${s}" ${e || ''}>${esc(t)}</text>`);
  const PL = (pts, st, w, e) => E.push(`<polyline points="${pts.map(q => f2(q[0]) + ',' + f2(q[1])).join(' ')}" fill="none" stroke="${st}" stroke-width="${w}" ${e || ''}/>`);
  for (const m of p.rooms) if (m.lv === lv) R(m.r, m.open ? '#e9efe0' : '#fbf6ea');
  for (const z of (p._P.zones || []).filter(z => z.aisle && z.lv === lv)) R(rot(p, z.r), '#cfe6cf', 'fill-opacity="0.8"');
  for (const z of p.zones || []) if (z.lv === lv) R(z.r, '#f3d9a6', 'fill-opacity="0.9"');
  const Fz = o.festa && p.festa && !lv ? p.festa : null; if (Fz) { for (const q of Fz.caminhos || []) R(q, '#cfe6cf', 'fill-opacity="0.9"'); for (const q of Fz.mudadas || []) { R(q.de, '#faf6ea', ''); R(q.r, '#d9b98a', 'stroke="#6b5636" stroke-width="0.03"'); } for (const q of Fz.pecas) { R(q.r, /banco/.test(q.kind) ? '#c79a62' : '#e0b06a', 'stroke="#8a5a20" stroke-width="0.03"'); } }
  for (const s of p.stairs) if (s.lv0 === lv || s.lv1 === lv) { const up = s.lv0 === lv; R(s.r, up ? '#d8d2c4' : '#eeeae0', 'stroke="#8d8677" stroke-width="0.03"'); const v = Math.abs(s.dir[1]) > 0.5, len = v ? s.r[3] - s.r[1] : s.r[2] - s.r[0]; for (let k = 0.3; k < len; k += 0.3) PL(v ? [[s.r[0], s.r[1] + k], [s.r[2], s.r[1] + k]] : [[s.r[0] + k, s.r[1]], [s.r[0] + k, s.r[3]]], '#a59d8c', 0.02);
    PL([s.a, s.b], '#a0522d', 0.05); E.push(`<circle cx="${f2(s.b[0])}" cy="${f2(s.b[1])}" r="0.1" fill="#a0522d"/>`); }
  for (const it of p.items) if (it.lv === lv) { const c = it.form ? '#cfd6c4' : it.places > 0 ? '#b9cbe6' : it.fire ? '#f0b08a' : it.piso ? '#ece0c2' : it.low ? '#e6cfa6' : '#d8b98c'; for (const q of it.parts || [it.r]) R(q, c, 'stroke="#6b5636" stroke-width="0.025"'); }
  for (const w of p.walls) if (w.lv === lv || (lv > 0 && w.lv === lv - 1 && w.h > l.y - p.levels.find(q => q.lv === w.lv).y + 0.5)) { const low = w.lv !== lv; const v = Math.abs(w.a[0] - w.b[0]) < 0.01; const r = v ? [w.a[0] - w.t / 2, Math.min(w.a[1], w.b[1]), w.a[0] + w.t / 2, Math.max(w.a[1], w.b[1])] : [Math.min(w.a[0], w.b[0]), w.a[1] - w.t / 2, Math.max(w.a[0], w.b[0]), w.a[1] + w.t / 2]; R(r, low ? '#b8b1a4' : w.kind === 'colunata' ? '#c9c2b6' : '#3b352c'); }
  const dy = lv > 0 ? l.y - p.levels[0].y : 0;
  for (const h of p.holes) { const w = p.walls[h.wall]; const y0 = p.levels.find(q => q.lv === w.lv).y + (h.sill || 0) - l.y; if (y0 + h.h < 0.3 || y0 > l.h - 0.2) continue; if (w.lv !== lv && !(lv > 0 && w.h > dy + 0.5)) continue;
    // (and none whose sill is over this storey's ceiling, where a room stands above: the wing of state's high windows light the storey over the study: T-2224)
    { const c0 = at(w, h.at), cima = p.rooms.some(m => m.lv === lv + 1 && c0[0] > m.r[0] - 0.7 && c0[0] < m.r[2] + 0.7 && c0[1] > m.r[1] - 0.7 && c0[1] < m.r[3] + 0.7), nx = p.levels.find(q => q.lv === lv + 1); if (cima && nx && y0 > nx.y - l.y - 0.2) continue; }
    const v = Math.abs(w.a[0] - w.b[0]) < 0.01, c = at(w, h.at), k = h.w / 2, t = w.t / 2 + 0.005; const r = v ? [c[0] - t, c[1] - k, c[0] + t, c[1] + k] : [c[0] - k, c[1] - t, c[0] + k, c[1] + t];
    R(r, h.kind === 'janela' ? '#a9d3ea' : '#fbf6ea', h.kind === 'janela' ? 'stroke="#3b352c" stroke-width="0.02"' : ''); }
  for (const d of p.doors) { const w = p.walls[d.wall]; if (w.lv !== lv || d.kind === 'vao') continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, u = [(w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L], nn = [-u[1], u[0]], c = at(w, d.at), s = d.hinge === 'a' ? -1 : 1, k = d.into < 0 || d.into === 0 ? -1 : 1; const H = [c[0] + u[0] * s * d.w / 2, c[1] + u[1] * s * d.w / 2]; const arc = [H]; for (let q = 0; q <= 8; q++) { const a = q / 8 * Math.PI / 2; arc.push([H[0] - u[0] * s * d.w * Math.sin(a) + nn[0] * k * d.w * Math.cos(a), H[1] - u[1] * s * d.w * Math.sin(a) + nn[1] * k * d.w * Math.cos(a)]); } PL(arc, d.tranca ? '#b00020' : '#c0392b', d.tranca ? 0.05 : 0.025); }
  const LYR = { deitar: '#2457a6', guardar: '#7a5c22' };
  const spot = (x, z, ry, ok, use, on, papel) => { const c = !ok ? '#e00000' : papel ? '#7b1fa2' : LYR[use] || (on ? '#0b7a3b' : '#2a6f97'); const r = on ? 0.11 : 0.08; E.push(`<circle cx="${f2(x)}" cy="${f2(z)}" r="${r}" fill="${c}"/>`); PL([[x, z], [x + Math.sin(ry) * 0.27, z + Math.cos(ry) * 0.27]], c, 0.035); };
  for (const it of p.items) if (it.lv === lv) for (const s of it.spots) if (s.use !== 'acesso' && s.use !== 'entrar') spot(s.x, s.z, s.ry, s.ok, s.use, s.on, it.papel);
  for (const M of p.marks || []) if (M.lv === lv) for (const q of M.pts) spot(q.x, q.z, q.ry, q.ok, M.use, 0, M.papel);
  if (Fz) for (const q of Fz.lugares) spot(q.x, q.z, q.ry, 1, 'comer', 1);
  const halo = 'paint-order="stroke" stroke="#ffffff" stroke-width="0.05"';
  for (const it of p.items) if (it.lv === lv && it.kind !== 'solido') { const w = it.r[2] - it.r[0], d = it.r[3] - it.r[1], v = d > w * 1.3; const nm = (it.kind + (it.papel ? ' · ' + it.papel : '')).replace('cadeira-alta', 'c.alta').replace('banquinho', 'b.'); const s = Math.min(0.2, Math.max(0.1, Math.max(w, d) * 1.75 / nm.length)); T(it.x, it.z + (v ? 0 : s * 0.35), f2(s), nm, `text-anchor="middle" fill="#3a2508" ${halo}` + (v ? ` transform="rotate(-90 ${f2(it.x)} ${f2(it.z)})"` : '')); }
  for (const m of p.rooms) if (m.lv === lv) { const S = G.Sala3D && G.Sala3D.sala ? null : null; void S; const w = m.r[2] - m.r[0], d = m.r[3] - m.r[1]; T(m.r[0] + 0.08, m.r[3] - 0.1, 0.27, `${m.fn} ${f1(w)}×${f1(d)}`, `fill="#8b0000" font-weight="bold" ${halo}`); }
  void W; return E.join('\n');
}
// (a rectangle of the recipe's own frame, turned to the lot)
const rot = (p, r) => { const L = p.lot.w; const q = (u, v) => (p.side === 'S' ? [u, v] : p.side === 'N' ? [L - u, L - v] : p.side === 'E' ? [v, L - u] : [L - v, u]); const a = q(r[0], r[1]), b = q(r[2], r[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]; };
fs.mkdirSync(out, { recursive: true }); const png = path.join(__dirname, 'planta-png.py');
for (const t of tipos.split(',')) for (const c of (povos || 'grego').split(',')) {
  const p = planoDe(t, c); const nome = `${t}-${c}${o.festa ? '-festa' : ''}${o.sala ? '-' + o.sala : ''}`; console.log(nome, p.ok ? 'ok' : 'RUIM', (p.errs || []).slice(0, 14).join(' | '), 'tentativa', p.attempt || 0);
  if (!p.rooms || !p.walls) continue; const lvs = p.levels.map(l => l.lv).filter(lv => p.rooms.some(m => m.lv === lv)); const L = p.lot.w; let boxes;
  if (o.sala) boxes = p.rooms.filter(m => m.fn === o.sala).map(m => [m.lv, [m.r[0] - 0.7, m.r[1] - 0.7, m.r[2] + 0.7, m.r[3] + 0.7]]); else boxes = lvs.map(lv => [lv, [0, 0, L, L]]);
  let x = 0, H = 0; const parts = []; boxes.forEach(([lv, r], k) => { const w = r[2] - r[0], h = r[3] - r[1]; H = Math.max(H, h); parts.push(`<svg x="${f2(x)}" y="0.6" width="${f2(w)}" height="${f2(h)}" viewBox="${r.map((q, i) => f2(i < 2 ? q : i === 2 ? w : h)).join(' ')}">\n<rect x="${f2(r[0])}" y="${f2(r[1])}" width="${f2(w)}" height="${f2(h)}" fill="#dcd8cf"/>\n${andar(p, lv)}\n</svg>`, `<text x="${f2(x + 0.1)}" y="0.45" font-size="0.4" fill="#222">${esc(`${p.famName || t} · ${c} · andar ${lv} (piso ${p.levels.find(q => q.lv === lv).y} m, ${p.levels.find(q => q.lv === lv).h} m de alto)`)}</text>`); x += w + 0.5; void k; });
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${Math.round(x * PX)}" height="${Math.round((H + 0.6) * PX)}" viewBox="0 0 ${f2(x)} ${f2(H + 0.6)}" font-family="DejaVu Sans">\n<rect x="0" y="0" width="${f2(x)}" height="${f2(H + 0.6)}" fill="#fff"/>\n${parts.join('\n')}\n</svg>\n`;
  const F = path.join(out, nome); fs.writeFileSync(F + '.svg', svg);
  try { execFileSync(process.env.PLANTA_PY || 'python3', [png, F + '.svg', F + '.png', String(PX)], { stdio: ['ignore', 'ignore', 'pipe'] }); } catch (e) { console.log('  (sem o PNG: ' + String(e.stderr || e.message).trim().split('\n').pop() + ')'); }
}
