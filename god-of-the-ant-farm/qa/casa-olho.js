// casa-olho: what the eye of the book sees of a house with a picture (P.quadro, D-1493; planos/interiores-3-onda-b.md §2.1), by rays, in Node
// — the pieces and the way up as they stand (the ladder's rungs, the steps and the strings of a flight: the gaps between them are seen
// through), the body of who stopped in the doorway, the leaf of the street door open on its jamb. Loaded by the proofs of the plans and by
// the measures: const O = require('./casa-olho.js')(G); O.ve(plan) → { heroi, sinal, parede: the hundredths of each piece's whole outline
// that reach the eye — what falls outside the frame is lost too —, or null where the house has none; largo: how broad the sign looks
// beside its height — on a side wall seen edge on it is a post, under 0.7 no sign: L-2929l —; fogo: what of the people's piece the way
// up alone hides; corpo, folha: the hundredths of the frame they fill; claro: the openings of the wall one faces, the hundredths of the frame }
//   o.olho: 'livro' (0.95 m behind who stops on the sill, 0.60 m to the wide side, 1.50 m high: the one that judges, L-2904c) or 'soleira'
//   (who stands on it, 1.60 m high); o.corpo, o.folha: 0 leaves them out; o.W, o.H: the rays (224 × 126: with half as many a ladder's rails and a post
//   before the sign were counted a third wider than they are — 48.9 in 100 of it seen where finer rays said 62.8 —; and each row and column a little off the one
//   before: in a plain grid a rail two or three rays wide was either, up to 2.7 in 100 off the truth of four times the rays each way; so, 0.4 at the most: T-2729c)
'use strict';
module.exports = function (G) {
  const N0 = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  const piso = p => p.levels.find(l => l.lv === (p.entryLv || 0));
  // (what stands on the storey of the door, in boxes [x0, y0, z0, x1, y1, z1] with the name of what they are)
  function caixas(p) {
    const S = [], L0 = piso(p), y0 = L0.y;
    for (const it of p.items) { if (it.lv !== L0.lv || it.noite) continue; const y = y0 + (it.y || 0); S.push({ id: it.id, b: [it.r[0], y, it.r[1], it.r[2], y + Math.max(0.02, it.h), it.r[3]] }); }
    for (const s of p.stairs) {
      if (s.lv0 !== L0.lv || s.kind === 'degraus') continue; const r = s.r, [dx, dz] = s.dir, len = dx ? r[2] - r[0] : r[3] - r[1], wid = dx ? r[3] - r[1] : r[2] - r[0], y1 = p.levels.find(l => l.lv === s.lv1).y;
      const at = (t, a) => (dx ? [(dx > 0 ? r[0] : r[2]) + dx * t, (r[1] + r[3]) / 2 + a] : [(r[0] + r[2]) / 2 + a, (dz > 0 ? r[1] : r[3]) + dz * t]);
      const box = (t0, t1, a0, a1, ya, yb) => { const p0 = at(t0, a0), p1 = at(t1, a1); S.push({ id: 'subida', b: [Math.min(p0[0], p1[0]), ya, Math.min(p0[1], p1[1]), Math.max(p0[0], p1[0]), yb, Math.max(p0[1], p1[1])] }); };
      if (s.volta) { S.push({ id: 'subida', b: [r[0], y0, r[1], r[2], y1, r[3]] }); continue; }
      if (s.kind === 'escada-de-mao') { const top = s.hole ? y1 - 0.02 : y1 + 0.9, m = 24, n = Math.max(2, Math.round((top - y0) / 0.28)), t = f => 0.08 + (len - 0.16) * f, y = f => y0 + (top - y0) * f;
        for (const a of [-wid / 2 + 0.06, wid / 2 - 0.06]) for (let q = 0; q < m; q++) box(t(q / m) - 0.02, t((q + 1) / m) + 0.02, a - 0.03, a + 0.03, y(q / m), y((q + 1) / m)); for (let k = 1; k < n; k++) box(t(k / n) - 0.02, t(k / n) + 0.02, -wid / 2 + 0.06, wid / 2 - 0.06, y(k / n) - 0.02, y(k / n) + 0.02); continue; }
      const rise = y1 - y0, n = Math.max(2, Math.round(rise / 0.19)), T = 0.055, m = 40; for (let k = 0; k < n; k++) box(len * k / n, len * (k + 1) / n, -wid / 2 + T, wid / 2 - T, y0 + rise * (k + 1) / n - 0.045, y0 + rise * (k + 1) / n);
      for (const a of [-1, 1]) for (let q = 0; q < m; q++) { const nariz = t => y0 + rise / n + rise * t - 0.005, c = a * (wid / 2 - T / 2), yb = Math.max(y0, nariz(q / m) - 0.26), yt = Math.min(y1, nariz((q + 1) / m)); if (yt > yb) box(len * q / m, len * (q + 1) / m, c - T / 2, c + T / 2, yb, yt); }
    }
    const J = p.levels.find(l => l.kind === 'jirau'), leito = J && p.rooms.find(m => m.lv === J.lv); if (leito) S.push({ id: 'jirau', b: [leito.r[0], J.y - 0.2, leito.r[1], leito.r[2], J.y, leito.r[3]] });
    return S;
  }
  // (who stopped in the doorway: a man of 1.72 m, his feet on the sill)
  function corpo(p) {
    const e = p.entrance, n = N0[p.side || 'S'], y = piso(p).y; const cx = (w, d, a, b) => ({ id: 'corpo', b: n[1] ? [e.x - w / 2, y + a, e.z - d / 2, e.x + w / 2, y + b, e.z + d / 2] : [e.x - d / 2, y + a, e.z - w / 2, e.x + d / 2, y + b, e.z + w / 2] });
    return [cx(0.46, 0.24, 0.85, 1.45), cx(0.36, 0.22, 0, 0.85), cx(0.17, 0.2, 1.45, 1.72)];
  }
  // (the leaf of the street door, 83° open on its jamb, hung in the wall's middle)
  function folha(p) {
    const d = p.doors[p.entrance.door], w = p.walls[d.wall], L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, t = [(w.b[0] - w.a[0]) / L, (w.b[1] - w.a[1]) / L], n = N0[p.side || 'S'], y = piso(p).y, ab = 1.45, out = [], k0 = d.hinge === 'a' ? d.at - d.w / 2 : d.at + d.w / 2, s = d.hinge === 'a' ? 1 : -1;
    const pt = r => [w.a[0] + t[0] * (k0 + s * r * Math.cos(ab)) - n[0] * r * Math.sin(ab), w.a[1] + t[1] * (k0 + s * r * Math.cos(ab)) - n[1] * r * Math.sin(ab)];
    for (let k = 0; k < 24; k++) { const a = pt(d.w * k / 24), b = pt(d.w * (k + 1) / 24); out.push({ id: 'folha', b: [Math.min(a[0], b[0]) - 0.02, y, Math.min(a[1], b[1]) - 0.005, Math.max(a[0], b[0]) + 0.02, y + d.h, Math.max(a[1], b[1]) + 0.005] }); } return out;
  }
  function olho(p, qual) {
    const e = p.entrance, n = N0[p.side || 'S'], lado = p.quadro && p.quadro.espelho ? -1 : 1, livro = qual !== 'soleira', tras = livro ? 0.95 : -0.12, larg = livro ? 0.6 : 0, alto = livro ? 1.5 : 1.6, mira = livro ? 1.19 : 1.15, y0 = piso(p).y;
    const E = [e.x + n[0] * tras + n[1] * larg * lado, y0 + alto, e.z + n[1] * tras - n[0] * larg * lado], f = [-n[0] * 3, mira - alto, -n[1] * 3], l = Math.hypot(...f); for (let k = 0; k < 3; k++) f[k] /= l;
    const r = [-f[2], 0, f[0]], rl = Math.hypot(r[0], r[2]); r[0] /= rl; r[2] /= rl; let u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; if (u[1] < 0) u = u.map(v => -v);
    return { E, f, r, u, th: Math.tan(29 * Math.PI / 180), asp: 16 / 9 };
  }
  const bate = (E, d, b) => { let t0 = 1e-4, t1 = 1e9; for (let k = 0; k < 3; k++) { if (Math.abs(d[k]) < 1e-12) { if (E[k] < b[k] || E[k] > b[k + 3]) return Infinity; continue; } let q = (b[k] - E[k]) / d[k], w = (b[k + 3] - E[k]) / d[k]; if (q > w) { const t = q; q = w; w = t; } if (q > t0) t0 = q; if (w < t1) t1 = w; if (t0 > t1) return Infinity; } return t0; };
  const FORA = 2; // (the outline of a piece is counted over twice the frame each way: what of it falls outside is lost to the eye)
  function ve(p, o) {
    o = o || {}; const Q = p.quadro; if (!Q || !p.entrance) return null; const W = o.W || 224, H = o.H || 126, C = olho(p, o.olho), S = caixas(p).concat(o.corpo === 0 || o.olho === 'soleira' ? [] : corpo(p), o.folha === 0 ? [] : folha(p));
    const NX = W * FORA, NY = H * FORA, D = new Float64Array(NX * NY).fill(1e9), Q1 = new Array(NX * NY).fill(null), quer = { heroi: Q.heroi, sinal: Q.sinal, parede: Q.parede }, ids = new Set(Object.values(quer).filter(Boolean)), so = {}, sub = new Uint8Array(NX * NY), DH = new Float64Array(NX * NY).fill(1e9);
    const meio = v => (0.5 + v * 0.618034) % 1, raio = (i, j) => { const a = ((i + meio(j)) / NX * 2 - 1) * FORA * C.th * C.asp, c = (1 - (j + meio(i)) / NY * 2) * FORA * C.th; return [0, 1, 2].map(k => C.f[k] + C.r[k] * a + C.u[k] * c); };
    const dentro = (i, j) => i >= (NX - W) / 2 && i < (NX + W) / 2 && j >= (NY - H) / 2 && j < (NY + H) / 2;
    const proj = P => { const v = P.map((x, k) => x - C.E[k]), z = v[0] * C.f[0] + v[1] * C.f[1] + v[2] * C.f[2]; if (z < 0.05) return null; return [((v[0] * C.r[0] + v[1] * C.r[1] + v[2] * C.r[2]) / z / (C.th * C.asp * FORA) + 1) / 2 * NX, (1 - (v[0] * C.u[0] + v[1] * C.u[1] + v[2] * C.u[2]) / z / (C.th * FORA)) / 2 * NY]; };
    const anda = (b, f) => { let x0 = 0, x1 = NX - 1, y0 = 0, y1 = NY - 1; const P = []; for (let k = 0; k < 8; k++) P.push(proj([b[k & 1 ? 3 : 0], b[k & 2 ? 4 : 1], b[k & 4 ? 5 : 2]])); if (P.every(q => !q)) return; if (P.every(q => q)) { x0 = Math.max(0, Math.floor(Math.min(...P.map(q => q[0])))); x1 = Math.min(NX - 1, Math.ceil(Math.max(...P.map(q => q[0])))); y0 = Math.max(0, Math.floor(Math.min(...P.map(q => q[1])))); y1 = Math.min(NY - 1, Math.ceil(Math.max(...P.map(q => q[1])))); }
      for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) { const t = bate(C.E, raio(i, j), b); if (t !== Infinity) f(j * NX + i, t, i, j); } };
    for (const s of S) anda(s.b, (k, t) => { if (ids.has(s.id)) (so[s.id] = so[s.id] || new Set()).add(k); if (s.id === Q.heroi) DH[k] = Math.min(DH[k], t); if (t < D[k]) { D[k] = t; Q1[k] = s.id; } });
    for (const s of S) if (s.id === 'subida') anda(s.b, (k, t) => { if (t < DH[k]) sub[k] = 1; });
    const cem = (a, b) => (b ? Math.round(1000 * a / b) / 10 : 0), out = {};
    for (const n in quer) { const id = quer[n], T = id && so[id]; if (!id) { out[n] = null; continue; } let v = 0; if (T) for (const k of T) if (Q1[k] === id && dentro(k % NX, Math.floor(k / NX))) v++; out[n] = cem(v, T ? T.size : 0); }
    { const T = so[Q.heroi]; let v = 0; if (T) for (const k of T) if (sub[k]) v++; out.fogo = cem(v, T ? T.size : 0); }
    { const s = Q.sinal && S.find(k => k.id === Q.sinal), P = s ? Array.from({ length: 8 }, (_, k) => proj([s.b[k & 1 ? 3 : 0], s.b[k & 2 ? 4 : 1], s.b[k & 4 ? 5 : 2]])) : [null]; if (P.every(k => k)) { const vao = i => Math.max(...P.map(k => k[i])) - Math.min(...P.map(k => k[i])); out.largo = Math.round(100 * vao(0) / vao(1)) / 100; } else out.largo = null; }
    const conta = id => { let v = 0; for (let j = (NY - H) / 2; j < (NY + H) / 2; j++) for (let i = (NX - W) / 2; i < (NX + W) / 2; i++) if (Q1[Math.floor(j) * NX + Math.floor(i)] === id) v++; return cem(v, W * H); }; out.corpo = conta('corpo'); out.folha = conta('folha');
    // (the light one faces: the windows of the wall over against the door, whatever stands before them, in the frame)
    { const n = N0[p.side || 'S'], r = p.rooms[Q.room].r, y0 = piso(p).y; let v = 0; for (const h of p.holes) { const w = p.walls[h.wall]; if (h.kind !== 'janela' || w.lv !== Q.lv) continue; const hz = Math.abs(w.a[1] - w.b[1]) < 1e-6; if (hz !== !!n[1]) continue; const c = hz ? w.a[1] : w.a[0], fundo = n[0] + n[1] > 0 ? r[hz ? 1 : 0] : r[hz ? 3 : 2]; if (Math.abs(c - fundo) > w.t) continue;
        const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), a = (h.at - h.w / 2) / L, b = (h.at + h.w / 2) / L, P = [a, b].map(f => [w.a[0] + (w.b[0] - w.a[0]) * f, w.a[1] + (w.b[1] - w.a[1]) * f]); anda([Math.min(P[0][0], P[1][0]) - (hz ? 0 : 0.01), y0 + h.sill, Math.min(P[0][1], P[1][1]) - (hz ? 0.01 : 0), Math.max(P[0][0], P[1][0]) + (hz ? 0 : 0.01), y0 + h.sill + h.h, Math.max(P[0][1], P[1][1]) + (hz ? 0.01 : 0)], (k, t, i, j) => { if (dentro(i, j)) v++; }); } out.claro = cem(v, W * H); }
    return out;
  }
  // what stands before a window: the way up by a side wall whose window is behind it; a trunk or a carved post on the line from the eye to a window of the wall one
  // faces — [{ oque: 'subida' | the kind of the piece, janela: the number of the opening }]
  function diante(p) {
    const Q = p.quadro, out = []; if (!Q) return out; const r = p.rooms[Q.room].r, E = olho(p).E, y0 = piso(p).y;
    p.holes.forEach((h, k) => { const w = p.walls[h.wall]; if (h.kind !== 'janela' || w.lv !== Q.lv || !w.outer) return; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, pt = a => [w.a[0] + (w.b[0] - w.a[0]) * a / L, w.a[1] + (w.b[1] - w.a[1]) * a / L], A = pt(h.at - h.w / 2), B = pt(h.at + h.w / 2), hz = Math.abs(A[1] - B[1]) < 1e-6, m = w.t / 2 + 0.3, a0 = Math.min(A[hz ? 0 : 1], B[hz ? 0 : 1]), a1 = Math.max(A[hz ? 0 : 1], B[hz ? 0 : 1]), c = hz ? A[1] : A[0];
      if (Math.min(Math.abs(c - r[hz ? 1 : 0]), Math.abs(c - r[hz ? 3 : 2])) > w.t) return;
      for (const s of p.stairs) if (s.lv0 === Q.lv && s.kind !== 'degraus' && Math.min(a1, s.r[hz ? 2 : 3]) - Math.max(a0, s.r[hz ? 0 : 1]) > 0.05 && Math.min(Math.abs(s.r[hz ? 1 : 0] - c), Math.abs(s.r[hz ? 3 : 2] - c)) < m) out.push({ oque: 'subida', janela: k });
      if (hz !== !!N0[p.side || 'S'][1] || (hz ? (c - E[2]) : (c - E[0])) ** 2 < 4) return; const C = [(A[0] + B[0]) / 2, y0 + h.sill + h.h / 2, (A[1] + B[1]) / 2];
      for (const it of p.items) if ((it.kind === 'tronco' || it.kind === 'poste-entalhado') && it.lv === Q.lv && bate(E, C.map((v, q) => v - E[q]), [it.r[0], y0, it.r[1], it.r[2], y0 + it.h, it.r[3]]) < 1) out.push({ oque: it.kind, janela: k }); });
    return out;
  }
  return { ve, diante, caixas, corpo, folha, olho };
};
