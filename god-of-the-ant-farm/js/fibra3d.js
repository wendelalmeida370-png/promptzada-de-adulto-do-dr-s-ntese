'use strict';
// ============================================================
//  The fields of fibre in the 3D (G.Fibra3D; the front V, D-1060):
//  the flax and the cotton as the world grows them (b.pl), drawn as
//  the grain is — thin blades in clumps on the ground of each tile —,
//  with the shape Estates.fibrePlot says for both views: the flax up
//  to the waist, blue in its flower, gold when it is pulled; the
//  cotton in rows of bushes, white with its open bolls. Only seen:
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
    if (b.crop === 'flax') {
      // (sown broadcast: clumps of three thin stems, each forking at its top into its flowers or its seed heads)
      for (let r = 0; r < 7; r++) for (let c = 0; c < 7; c++) {
        const n = r * 7 + c, h0 = hv(n), h1 = hv(n + 60); const x = X0 + 0.28 + c * 0.57 + (h0 - 0.5) * 0.36, z = Z0 + 0.28 + r * 0.57 + (h1 - 0.5) * 0.36, Y = at(x, z, L);
        for (let s = 0; s < 3; s++) {
          const a = h0 * 9 + s * 2.1, h = alto * (0.82 + hv(n + s * 50 + 120) * 0.3); const tx = x + Math.cos(a) * (0.05 + h * 0.09), tz = z + Math.sin(a) * (0.05 + h * 0.09);
          gp.blade(x + Math.cos(a) * 0.04, Y, z + Math.sin(a) * 0.04, 0.022, a, tx, Y + h, tz, pe, col, 0.5);
          if (q.h > 0.3) gp.blade(x + Math.cos(a) * 0.05, Y + h * 0.45, z + Math.sin(a) * 0.05, 0.016, a + 1.2, tx + Math.cos(a + 1.6) * 0.1, Y + h * 0.78, tz + Math.sin(a + 1.6) * 0.1, col, col, 0.4); // (its narrow leaf)
          if (q.flor || q.maduro > 0) { const cc = q.maduro > 0 ? mix(C.maduro, [150, 106, 48], 0.45) : C.flor; const w = q.maduro > 0 ? 0.03 : 0.05; gp.blade(tx, Y + h - w * 0.4, tz, w, a + 1.57, tx, Y + h + w * 1.5, tz, cc, cc, 0.9); gp.blade(tx, Y + h - w * 0.4, tz, w, a, tx, Y + h + w * 1.5, tz, cc, cc, 0.9); }
        }
      }
      return;
    }
    // (the cotton in rows, a bush at a time: a stem, broad leaves about it, and its bolls open where they ripen)
    const SH = G.Realm.SH, R3 = G.Realm;
    for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) {
      const n = r * 4 + c, h0 = hv(n), h1 = hv(n + 60); const x = X0 + 0.5 + c + (h0 - 0.5) * 0.24, z = Z0 + 0.66 + r * 1.32 + (h1 - 0.5) * 0.2, Y = at(x, z, L); const h = alto * (0.85 + h0 * 0.3), w = 0.12 + 0.32 * q.h;
      gp.blade(x, Y, z, 0.03, h0 * 6, x + (h1 - 0.5) * 0.1, Y + h, z, [108, 84, 58], [96, 104, 62], 0.6);
      for (let s = 0; s < 9; s++) { const a = h0 * 7 + s * 2.4, f = 0.25 + s / 9 * 0.7, e = w * (1.15 - f * 0.6); const lc = mix(col, [60, 100, 46], hv(n * 9 + s) * 0.5); gp.blade(x, Y + h * f, z, 0.1 + 0.06 * q.h, a + 1.57, x + Math.cos(a) * e, Y + h * f + 0.05, z + Math.sin(a) * e, lc, col, 0.7); }
      if (q.maduro > 0.2) for (let s = 0; s < 4; s++) { const a = h1 * 8 + s * 1.9, f = 0.4 + s * 0.17, e = w * (1 - f * 0.55), d = (0.1 + hv(n * 5 + s + 200) * 0.05) * q.maduro; K.g.put(SH.ico0, R3.mat(x + Math.cos(a) * e, Y + h * f + 0.06, z + Math.sin(a) * e, a, d, d, d), C.capulho); }
      else if (q.flor) { const a = h1 * 8; gp.blade(x + Math.cos(a) * w * 0.5, Y + h * 0.9, z + Math.sin(a) * w * 0.5, 0.05, a, x + Math.cos(a) * w * 0.6, Y + h * 0.9 + 0.08, z + Math.sin(a) * w * 0.6, C.flor, C.flor, 0.9); }
    }
  };
  // (from afar: the flax one low bed, the cotton its three rows, the white of the bolls in their colour)
  F3.longe = function (g, b, k, p) {
    const Es = G.Estates, C = Es.FIBRE_COL[b.crop]; const q = Es.fibrePlot(p); if (!C || q.h < 0.25) return; const L = G.Space.TILE, R3 = G.Realm, SH = R3.SH; const h = F3.ALTO[b.crop] * q.h;
    const X = (b.x + (k % 3) + 0.5) * L, Z = (b.y + Math.floor(k / 3) + 0.5) * L; let col = mix(C.verde, C.maduro, q.maduro); if (q.flor) col = mix(col, C.flor, 0.25);
    if (b.crop === 'flax') { g.put(SH.box, R3.mat(X, at(X, Z, L), Z, 0, L * 0.94, h * 0.85, L * 0.94), col); return; }
    if (C.capulho) col = mix(col, C.capulho, q.maduro * 0.5);
    for (let r = 0; r < 3; r++) { const z = Z + (r - 1) * 1.32; g.put(SH.box, R3.mat(X, at(X, z, L), z, 0, L * 0.94, h * 0.8, 0.7), col); }
  };
  // (how they are carried from the field: a bundle on the shoulder, as the wool, in the good's own colour — the 3D's table of loads, People3D.GOOD)
  F3.CARGA = { linho: ['fardo', 'ombro', 2, 0], algodao: ['fardo', 'ombro', 1.5, 0] };
  G.worldHooks.push(() => { const T = G.People3D && G.People3D.GOOD; if (T) for (const k in F3.CARGA) if (!T[k]) T[k] = F3.CARGA[k]; });
})(window.G);
