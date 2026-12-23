'use strict';
// ============================================================
//  The fields of fibre in the 3D (G.Fibra3D; the front V, D-1060):
//  the flax and the cotton as the world grows them (b.pl), drawn as
//  the grain is — thin blades in clumps on the ground of each tile —,
//  with the shape Estates.fibrePlot says for both views: the flax up
//  to the waist and thick as it is sown, blue in its flower, gold
//  when it is pulled; the cotton in rows of leafy bushes, white with
//  the bolls open in their husks. Only seen:
//  it reads the field and writes nothing; every scatter by G.hash.
//  A new fibre: its colours in Estates.FIBRE_COL and its plant here.
//   planta(K, b, k, p)  one tile of a field, near (Build3D's kit K)
//   longe(g, b, k, p)   the same from afar: a low bed of its colour
// ============================================================
(function (G) {
  const F3 = G.Fibra3D = {};
  const W = G.W, TAU = Math.PI * 2;
  const at = (x, z, L) => W.hAt(x / L, z / L) * G.Space.HM - 0.02;
  const mix = (a, b, t) => G.lerpColor(a, b, t);
  // (the metres a plant stands at its tallest)
  F3.ALTO = { flax: 1.05, cotton: 1.2 };
  F3.planta = function (K, b, k, p) {
    const Es = G.Estates, C = Es.FIBRE_COL[b.crop]; if (!C) return; const q = Es.fibrePlot(p), L = K.L, gp = K.gp; const alto = F3.ALTO[b.crop] * q.h;
    const X0 = (b.x + (k % 3)) * L, Z0 = (b.y + Math.floor(k / 3)) * L; const col = mix(C.verde, C.maduro, q.maduro), pe = [col[0] * 0.6, col[1] * 0.62, col[2] * 0.5];
    const hv = n => G.hash(b.id * 97 + k * 131 + n * 7);
    // (a blade ends in a point: what sits on a stem sits below its end, where there is still a stem under it — flowers at the very tip hung
    // in the air)
    if (b.crop === 'flax') {
      // (sown broadcast and thick, as flax is, to grow tall and straight: a dozen tufts a side of the tile, each a hand of stems close
      // together — the mass one sees — and two that stand over it, with their flower or their seed heads)
      const nT = 12, st = L / nT, cc = q.maduro > 0 ? mix(C.maduro, [150, 106, 48], 0.45) : C.flor, bl = q.flor || q.maduro > 0;
      for (let r = 0; r < nT; r++) for (let c = 0; c < nT; c++) {
        const n = r * nT + c, h0 = hv(n), h1 = hv(n + 200); const x = X0 + (c + 0.5 + (h0 - 0.5) * 0.8) * st, z = Z0 + (r + 0.5 + (h1 - 0.5) * 0.8) * st, Y = at(x, z, L); const h = alto * (0.8 + hv(n + 400) * 0.3); const tc = mix(col, [70, 118, 60], h1 * 0.35 * (1 - q.maduro));
        for (let s = 0; s < 4; s++) { const a = h0 * 9 + s * 1.57, u = 0.03 + h * 0.13; gp.blade(x + Math.cos(a) * 0.05, Y, z + Math.sin(a) * 0.05, 0.05, a + s, x + Math.cos(a) * u, Y + h * (0.78 + s * 0.05), z + Math.sin(a) * u, pe, tc, 0.45); }
        if (q.h < 0.3) continue; // (just sprouted: a green down)
        for (let s = 0; s < 2; s++) {
          const a = h1 * 7 + s * 3.3, u = h * 0.12, H = h * (1.14 + s * 0.08); const tx = x + Math.cos(a) * u, tz = z + Math.sin(a) * u; gp.blade(x, Y, z, 0.034, a + 1.57, tx, Y + H, tz, pe, col, 0.5);
          if (!bl) continue; const f = 0.86, fx = x + Math.cos(a) * u * f, fz = z + Math.sin(a) * u * f, fy = Y + H * f, w = q.maduro > 0 ? 0.034 : 0.062, up = q.maduro > 0 ? 0.075 : 0.055;
          for (let e = 0; e < 2; e++) gp.blade(fx, fy, fz, w, a + e * 1.57, fx, fy + up, fz, cc, cc, 0.5); // (two leaves crossed: a flower, or the round head of the seed)
        }
      }
      return;
    }
    // (the cotton in rows, a bush at a time: a woody stem and its branches, the dark of its leaves in the middle, broad leaves about them all
    // the way down, and at the end of a branch the boll, open in its brown husk)
    const SH = G.Realm.SH, R3 = G.Realm, PAU = [104, 78, 52], CASCA = [122, 88, 54]; const jovem = q.h < 0.3;
    // (a leaf: two blades back to back on its widest line — narrow at the stalk, broad, a point; two in three hang, as the cotton's do in the heat)
    const folha = (x, y, z, a, len, w, dy, c0, c1) => { const ca = Math.cos(a), sa = Math.sin(a), mx = x + ca * len * 0.42, mz = z + sa * len * 0.42, my = y + 0.02 + Math.min(0, dy) * 0.3; gp.blade(mx, my, mz, w, a + 1.57, x, y, z, c1, c0, 0.5); gp.blade(mx, my, mz, w, a + 1.57, x + ca * len, y + dy, z + sa * len, c1, c1, 0.6); };
    for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) {
      const n = r * 4 + c, h0 = hv(n), h1 = hv(n + 60); const x = X0 + 0.5 + c + (h0 - 0.5) * 0.2, z = Z0 + 0.5 + r + (h1 - 0.5) * 0.14, Y = at(x, z, L); const h = alto * (0.86 + h0 * 0.26), w = 0.12 + 0.42 * q.h;
      gp.blade(x, Y, z, 0.05, h0 * 6, x + (h1 - 0.5) * 0.1, Y + h * 1.1, z, PAU, [96, 104, 62], 0.5);
      const nb = jovem ? 0 : 6; const ram = s => { const a = h1 * 8 + s * 2.4, f = 0.3 + s * 0.12, e = w * (1.12 - f * 0.5); return [a, f, x + Math.cos(a) * e, Y + h * (f + 0.13), z + Math.sin(a) * e]; };
      for (let s = 0; s < nb; s++) { const [a, f, bx, by, bz] = ram(s); gp.blade(x, Y + h * f, z, 0.026, a + 1.57, bx + Math.cos(a) * 0.08, by + 0.05, bz + Math.sin(a) * 0.08, PAU, CASCA, 0.5); }
      const esc = mix(col, [34, 54, 30], 0.62); if (!jovem) for (let s = 0; s < 3; s++) { const a = h0 * 5 + s * 2.1, e = w * 0.22, d = w * (0.92 - s * 0.13); K.g.put(SH.ico0, R3.mat(x + Math.cos(a) * e, Y + h * (0.36 + s * 0.2), z + Math.sin(a) * e, a, d, h * 0.34, d), mix(esc, col, s * 0.12)); }
      const nl = jovem ? 8 : 38;
      for (let s = 0; s < nl; s++) { const a = h0 * 7 + s * 2.4, f = 0.14 + s / nl * 0.88, e = w * (1.1 - f * 0.55), i0 = e * (jovem ? 0.1 : 0.5), cai = s % 3 > 0 && !jovem, up = cai ? -0.13 - hv(n * 41 + s) * 0.12 : (hv(n * 41 + s) - 0.4) * 0.22; const lc = mix(col, s % 3 ? [58, 98, 44] : [128, 158, 84], 0.15 + hv(n * 29 + s) * 0.45);
        folha(x + Math.cos(a) * i0, Y + h * f, z + Math.sin(a) * i0, a + (hv(n * 13 + s) - 0.5) * 0.9, cai ? 0.13 : e * 0.4 + 0.17, 0.12 + 0.13 * q.h, up, mix(lc, [40, 60, 34], 0.45), lc); }
      if (q.maduro > 0.2) for (let s = 0; s < 5; s++) { const [a, , bx, by, bz] = ram(s + 1); const d = (0.115 + hv(n * 7 + s + 200) * 0.035) * q.maduro;
        for (let e = 0; e < 3; e++) { const g = a + e * 2.1; gp.blade(bx, by - 0.03, bz, 0.05, g + 1.57, bx + Math.cos(g) * d * 1.1, by + d * 0.55, bz + Math.sin(g) * d * 1.1, CASCA, CASCA, 0.5); }
        K.g.put(SH.ico0, R3.mat(bx, by + d * 0.55, bz, a, d * 1.35, d * 1.1, d * 1.35), mix(C.capulho, [222, 212, 188], hv(n * 3 + s) * 0.4)); }
      else if (q.flor) for (let s = 1; s < 5; s++) { const [a, , bx, by, bz] = ram(s); for (let e = 0; e < 3; e++) gp.blade(bx, by, bz, 0.05, a + e * 2.1 + 1.57, bx + Math.cos(a + e * 2.1) * 0.06, by + 0.08, bz + Math.sin(a + e * 2.1) * 0.06, C.flor, C.flor, 0.5); }
    }
  };
  // (from afar: the flax one low bed, the cotton its four rows, the white of the bolls in their colour)
  F3.longe = function (g, b, k, p) {
    const Es = G.Estates, C = Es.FIBRE_COL[b.crop]; const q = Es.fibrePlot(p); if (!C || q.h < 0.25) return; const L = G.Space.TILE, R3 = G.Realm, SH = R3.SH; const h = F3.ALTO[b.crop] * q.h;
    const X = (b.x + (k % 3) + 0.5) * L, Z = (b.y + Math.floor(k / 3) + 0.5) * L; let col = mix(C.verde, C.maduro, q.maduro); if (q.flor) col = mix(col, C.flor, 0.25);
    if (b.crop === 'flax') { g.put(SH.box, R3.mat(X, at(X, Z, L), Z, 0, L * 0.94, h * 0.85, L * 0.94), col); return; }
    if (C.capulho) col = mix(col, C.capulho, q.maduro * 0.5);
    for (let r = 0; r < 4; r++) { const z = Z + r - 1.5; g.put(SH.box, R3.mat(X, at(X, z, L), z, 0, L * 0.94, h * 0.8, 0.62), col); }
  };
  // (how they are carried from the field: a bundle on the shoulder, as the wool, in the good's own colour — the 3D's table of loads, People3D.GOOD)
  F3.CARGA = { linho: ['fardo', 'ombro', 2, 0], algodao: ['fardo', 'ombro', 1.5, 0] };
  G.worldHooks.push(() => { const T = G.People3D && G.People3D.GOOD; if (T) for (const k in F3.CARGA) if (!T[k]) T[k] = F3.CARGA[k]; });
})(window.G);
