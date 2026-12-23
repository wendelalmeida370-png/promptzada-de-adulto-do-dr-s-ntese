'use strict';
// ============================================================
//  The Greek temple seen from the street — «o mármore, o azul e o ouro»
//  (planos/vitrine.md §9; D-1287): the recipe `templo` (js/fachada3d.js,
//  D-1286). Fluted columns all round, a carved egg-and-dart under each
//  square abacus; over them the painted architrave, the blue triglyphs
//  with the red metopes on the four sides, the cornice, the pediment of
//  the chariot, the painted gutter up the gables, the gilded palmettes;
//  the roof of marble tiles, course over course. In the shade behind the
//  columns, high on the wall, the procession goes round; over the walk,
//  the coffers; before the bronze door, two columns with volutes between
//  the ends of the walls. The precinct: the wall of waves and rosettes,
//  the altars that burn at night, the statues on their pedestals. The
//  pieces are the palace's (js/nobre-grego*.js). F.longe: the same things
//  taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const AZUL = '#2a4f8c', BRONZE = '#6e4a22';
  const giro = n => Math.atan2(n[0], n[1]), vezes = (P, k) => P.map(q => [q[0] * k, q[1] * k]);
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d];

  // the roof: flat pans of marble and the ridged covers between them, each course lying on the one below it
  const ONDA = [[0, 0.004], [0.80, 0.004], [0.90, 0.090]], FIADA = [0.015, 0.60, 0.985], LUZ = [1, 0.97, 0.58];
  function telhado(F, K, t) {
    const m = (t.x0 + t.x1) / 2, meia = (t.x1 - t.x0) / 2, k = (t.y1 - t.y0) / meia, ov = t.ov + 0.24, z0 = t.z0 - 0.26, z1 = t.z1 + 0.26, longe = F.longe; const n = Math.round((z1 - z0) / 0.62), p = (z1 - z0) / n, Lm = Math.hypot(meia + ov, (meia + ov) * k), c = Math.round(Lm / 0.70), N = ONDA.length; const y = d => t.y0 + (meia - d) * k + 0.04;
    for (const s of [-1, 1]) {
      const ao = u => { const w = (s < 0 ? u : 1 - u) * n, i = Math.min(n - 1, Math.floor(w)), f = (w - i) * N, j = Math.min(N - 1, Math.floor(f)), A = ONDA[j], B = ONDA[j + 1] || [1, ONDA[0][1]], g = f - j; return [z0 + (i + A[0] + (B[0] - A[0]) * g) * p, A[1] + (B[1] - A[1]) * g]; };
      const sobe = v => { const w = v * c * 3, j = Math.min(c * 3 - 1, Math.floor(w)), g = w - j, a = Math.floor(j / 3), b = j % 3; const A = [(a + FIADA[b]) / c, 0.040 * (1 - FIADA[b])], B = b < 2 ? [(a + FIADA[b + 1]) / c, 0.040 * (1 - FIADA[b + 1])] : a + 1 < c ? [(a + 1 + FIADA[0]) / c, 0.040 * (1 - FIADA[0])] : [1, 0]; return [A[0] + (B[0] - A[0]) * g, A[1] + (B[1] - A[1]) * g]; };
      if (longe) K.superficie({ tile: 'liso', corte: 'trama', nu: 2, nv: 1, f: (u, v) => { const d = (meia + ov) * (1 - v); return [m + s * d, y(d) + 0.03, z0 + (s < 0 ? u : 1 - u) * (z1 - z0)]; } });
      else K.superficie({ tile: 'liso', corte: 'trama', nu: n * N, nv: c * 3, sh: (u, v) => LUZ[Math.round(v * c * 3) % 3] * 0.98, f: (u, v) => { const [z, h] = ao(u), [q, a] = sobe(v), d = (meia + ov) * (1 - q); return [m + s * d, y(d) + h + a, z]; }, uv: (u, v) => [ao(u)[0] / 1.6, v * Lm / 1.6 + 0.13 * Math.floor((s < 0 ? u : 1 - u) * n)] });
      // (the edge of the marble, and the palmettes standing at the end of every row of covers)
      const X = m + s * (meia + ov - 0.03), Y = y(meia + ov); K.trave([X, Y - 0.02, z0], [X, Y - 0.02, z1], [0.07, 0.11], { tile: 'liso', corte: 'trama' });
      if (!longe) for (let i = 0; i < n; i += F.D > 30 ? 2 : 1) K.modelo('antefixa', { p: [X + s * 0.04, Y - 0.02, z0 + (i + 0.90) * p], ry: s * Math.PI / 2, k: 1.12, corte: 'trama', lod: 1 });
    }
    // (the ridge, and the palmettes along it)
    const q = longe ? 4 : 8, cu = Array.from({ length: q + 1 }, (_, i) => { const a = Math.PI * (1.10 - 1.20 * i / q); return [Math.cos(a) * 0.19, Math.sin(a) * 0.17]; }); K.varre(cu, [[m, y(0) + 0.02, z0], [m, y(0) + 0.02, z1]], { tile: 'liso', corte: 'trama' });
    if (!longe) for (let i = 1, a = Math.round((z1 - z0) / 1.9); i < a; i++) for (const s of [-1, 1]) K.modelo('antefixa', { p: [m + s * 0.02, y(0) + 0.15, z0 + (z1 - z0) * i / a], ry: s * Math.PI / 2, k: 0.95, corte: 'trama', lod: 1 });
  }

  // a gable: the cornice up its two slopes, the painted gutter standing on it, the gilded palmettes on its head and at its feet
  function empena(F, K, q, He) {
    const [nx, nz] = q.n, w = q.w / 2, k = q.h / w, e = 0.40, longe = F.longe, fr = nz > 0; const P = (u, y, d) => [q.c[0] + nz * u + nx * d, y, q.c[1] - nx * u + nz * d], ry = giro(q.n), y = u => q.y + q.h - Math.abs(u) * k + 0.02; const g = He * 0.24, s = 0.44, c = He * 0.28;
    if (fr && K.tem('modelo', 'timpano')) K.modelo('timpano', { p: P(0, q.y, 0.01), ry, k: [q.w / 8.96, q.h / 2.0, 1.15], corte: 'trama', lod: longe ? 1 : 0 });
    else { K.superficie({ tile: 'liso', corte: 'trama', nu: 2, nv: 1, f: (u, v) => { const a = (u - 0.5) * 2 * w; return P(a, q.y + v * Math.max(0.001, q.h - Math.abs(a) * k), 0.02); } }); K.modelo('escudo', { p: P(0, q.y + q.h * 0.10, 0.05), ry, k: q.h * 0.42, corte: 'trama', lod: 1 }); }
    const sobe = d => [P(-(w + e), y(w + e), d), P(0, y(0), d), P(w + e, y(w + e), d)];
    K.varre([[0, -g], [s * 0.55, -g], [s * 0.60, -g * 0.62], [s * 0.93, -g * 0.52], [s, -g * 0.16], [s, 0.02], [0, 0.02]], sobe(0), { trim: 'gola', corte: 'trama' });
    K.varre([[0, 0], [0.03, c * 0.12], [0.05, c * 0.52], [0.13, c * 0.88], [0.13, c]], sobe(s - 0.10), { trim: 'cornija', corte: 'trama' }); K.varre([[0.13, c], [-0.06, c], [-0.06, -0.10]], sobe(s - 0.10), { tile: 'liso', corte: 'trama' });
    const a = He * 0.86, lod = longe || !fr ? 1 : 0, d = s - 0.16; if (longe && !fr) return; K.modelo('acroterio', { p: P(0, y(0) + c - 0.02, d), ry, k: a * 1.12, corte: 'trama', lod }); for (const g of [-1, 1]) K.modelo('acroterio', { p: P(g * (w + e - 0.36 * a), y(w + e - 0.36 * a) + c * 0.9, d), ry, k: a * 0.80, corte: 'trama', lod: 1 });
  }

  // a low wall round a yard: panels of waves and rosettes between piers, a coping of eggs
  function muro(F, K, q) {
    const longe = F.longe; const x = q.x1 - q.x0 > q.z1 - q.z0, a0 = x ? q.x0 : q.z0, a1 = x ? q.x1 : q.z1, m = x ? (q.z0 + q.z1) / 2 : (q.x0 + q.x1) / 2, e = (x ? q.z1 - q.z0 : q.x1 - q.x0) / 2, at = (l0, y0, l1, y1, h, o) => K.bloco(x ? [l0, y0, m - h, l1, y1, m + h] : [m - h, y0, l0, m + h, y1, l1], o);
      at(a0, q.y0, a1, q.y1 - 0.14, e - 0.05, { trim: 'arquitrave', faces: x ? 'zZ' : 'xX' }); at(a0, q.y1 - 0.14, a1, q.y1, e, { trim: 'moldura', topo: 'liso', base: 'liso', faces: longe ? 'xXzZY' : 'xXzZYy' });
      const n = Math.max(1, Math.round((a1 - a0) / 2.6)); if (longe) return; for (let i = 0; i <= n; i++) { if ((i === 0 || i === n) && !x && F.parapeitos.length > 3) continue; const l = Math.min(a1 - 0.19, Math.max(a0 + 0.19, a0 + (a1 - a0) * i / n)); at(l - 0.19, q.y0, l + 0.19, q.y1 + 0.03, e + 0.04, { tile: 'liso', faces: 'xXzZ' }); at(l - 0.24, q.y1 + 0.03, l + 0.24, q.y1 + 0.13, e + 0.09, { trim: 'ovos', topo: 'liso', base: 'liso' }); }
  }

  function templo(F, K) {
    const longe = F.longe, lod = longe ? 1 : 0, Hp = F.cela.y, frente = Math.max(...F.colunas.map(c => c.z)), perto = (x, z) => (longe || z < frente - 0.6 || Math.abs(x) > 5 ? 1 : 0);
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); K.toma(F.colunas); if (F.disco) K.toma(F.disco);
    const E = F.entablamentos[0], He = E.y1 - E.y0, ya = E.y0, yf = ya + He * 0.34, yc = yf + He * 0.42, yt = E.y1, teto = ya + He * 0.36; // (the architrave, the frieze, the cornice; the walk's ceiling)

    // ---- the platform: a plinth, one course of blocks, its crown; the paving; the waves of pebbles round the walk and up the way in
    for (const k of F.podio) K.parede(k, { de: 0.22, ate: Hp - 0.18, tile: 'bloco', sai: 0.03 }); K.linha('rodape', { lados: F.podio, y: 0, perfil: 'rodape', sai: 0.10 }); K.linha('moldura', { lados: F.podio, y: Hp - 0.19, h: 0.18, sai: 0.09 });
    const T = F.estilobata, Q = F.quintal, L = F.escada; K.bloco([T.x0, Hp, T.z0, T.x1, Hp + 0.012, T.z1], { tile: 'marmore', faces: 'Y' });
    if (!longe) { K.cercadura('borda-ondas', { r: [T.x0, T.z0, T.x1, T.z1], w: 0.36, y: Hp + 0.017, corte: 'trama' }); if (Q) { K.bloco([Q.x0, Hp, T.z1, Q.x1, Hp + 0.009, Q.z1], { tile: 'liso', cor: '#efe6d4', faces: 'Y' }); K.bloco([Q.x0, Hp, Q.z0, Q.x1, Hp + 0.009, T.z0], { tile: 'liso', cor: '#efe6d4', faces: 'Y' }); K.bloco([Q.x0, Hp, T.z0, T.x0, Hp + 0.009, T.z1], { tile: 'liso', cor: '#efe6d4', faces: 'Y' }); K.bloco([T.x1, Hp, T.z0, Q.x1, Hp + 0.009, T.z1], { tile: 'liso', cor: '#efe6d4', faces: 'Y' }); if (L) K.cercadura('borda-flores', { r: [L.x0 + 0.1, T.z1 + 0.15, L.x1 - 0.1, Q.z1 - 0.15], w: 0.5, y: Hp + 0.015, corte: 'trama' }); } }

    // ---- the flight between its two cheeks
    for (const d of F.degraus) K.bloco([d.x0, 0.01, d.z0 - 0.025, d.x1, d.y + 0.012, d.z1], { trim: 'degrau', topo: 'liso', faces: 'xXZY' });
    const bacia = (x, y, z, k, l) => { // (a fire's bowl: the sculptor's brazier, or one turned in bronze on a foot; the world lights it)
      if (!longe && K.tem('modelo', 'braseiro')) { K.modelo('braseiro', { p: [x, y, z], k, corte: 'trama', lod: l === undefined ? lod : l }); K.fogo([x, y + 1.02 * k, z], { r: 0.34 * k, alto: 0.80 * k }); return; }
      K.torno(vezes([[0.26, 0], [0.26, 0.05], [0.10, 0.12], [0.07, 0.30], [0.13, 0.38], [0.30, 0.46], [0.43, 0.60], [0.48, 0.74], [0.54, 0.77], [0.54, 0.81], [0.47, 0.81], [0.38, 0.64], [0.02, 0.56]], k), { p: [x, y, z], tile: 'liso', cor: BRONZE, n: 28 }); K.fogo([x, y + 0.66 * k, z], { r: 0.38 * k, alto: 0.80 * k }); };
    if (L) for (const s of [-1, 1]) { const x = s > 0 ? L.x1 + 0.70 : L.x0 - 0.70, z0 = L.z0 + 0.02, z1 = L.z1 - 0.04, y = L.h; const cx = (a, y0, y1, q) => K.bloco([x - 0.54 - a, y0, z0, x + 0.54 + a, y1, z1 + a], q);
      cx(0.07, 0.01, 0.20, { trim: 'rodape', topo: 'liso', faces: 'xXZY' }); cx(0, 0.20, y - 0.16, { tile: 'liso', faces: 'xXZ' }); cx(0.08, y - 0.16, y + 0.02, { trim: 'moldura', topo: 'liso', faces: 'xXZYy' }); if (y > 0.8) K.modelo('escudo', { p: [x, 0.24, z1], ry: 0, k: (y - 0.46) / 1.49, corte: 'trama', lod }); bacia(x, y + 0.02, (z0 + z1) / 2, 1); }

    // ---- the walls behind the columns: dark orthostates, drafted marble, the procession under the ceiling
    const paredes = [...F.corpo, ...(F.antas || [])], alto = teto - Hp, hF = Math.min(1.1, alto * 0.125), yF = alto - 0.10 - hF;
    for (const k of paredes) { K.parede(k, { de: 0.20, ate: 1.25, tile: 'ortostato', sai: 0.05, corte: 'trama' }); K.parede(k, { de: 1.36, ate: yF - 0.12, tile: 'bloco', sai: 0.02, corte: 'trama' }); }
    K.linha('rodape', { lados: paredes, y: 0, perfil: 'rodape', sai: 0.10, corte: 'trama' }); K.linha('moldura', { lados: paredes, y: 1.24, h: 0.14, sai: 0.09, corte: 'trama' }); K.linha('ovos', { lados: paredes, y: yF - 0.14, h: 0.15, perfil: longe ? undefined : 'cornija', sai: 0.09, corte: 'trama' }); K.linha('friso', { lados: paredes, y: yF, h: hF, sai: 0.035, mais: ['friso-2'], corte: 'trama' }); K.linha('ovos', { lados: paredes, y: yF + hF, h: 0.11, sai: 0.07, corte: 'trama' });

    // ---- over the walk: the inner face of the beams, the coffers
    const cx = F.colunas.filter(c => c.papel === 'peristilo'), xs = [...new Set(cx.map(c => c.x))].sort((a, b) => a - b), dentro = E.x1 - (E.x1 - xs[xs.length - 1]) * 2, w = E.x1 - dentro, C = F.cela;
    K.bloco([E.x0, ya, E.z1 - w, E.x1, teto, E.z1], { trim: 'arquitrave', base: 'liso', faces: 'zy' }); K.bloco([E.x0, ya, E.z0, E.x1, teto, E.z0 + w], { trim: 'arquitrave', base: 'liso', faces: 'Zy' }); K.bloco([E.x0, ya, E.z0 + w, E.x0 + w, teto, E.z1 - w], { trim: 'arquitrave', base: 'liso', faces: 'Xy' }); K.bloco([E.x1 - w, ya, E.z0 + w, E.x1, teto, E.z1 - w], { trim: 'arquitrave', base: 'liso', faces: 'xy' });
    const V = F.lados['cela-frente'], zP = V.o[1], a0 = F.antas ? F.lados['anta-esq'].o[0] : C.x0, a1 = F.antas ? F.lados['anta-dir'].o[0] : C.x1; const forro = [[E.x0 + w, E.z0 + w, C.x0, E.z1 - w], [C.x1, E.z0 + w, E.x1 - w, E.z1 - w], [C.x0, E.z0 + w, C.x1, C.z0], [C.x0, C.z1, C.x1, E.z1 - w], [a0, zP, a1, C.z1]].filter(r => r[2] - r[0] > 0.3 && r[3] - r[1] > 0.3);
    for (const r of forro) if (longe || !K.caixoes({ r, y: teto + 0.24, fundo: 0.24, desce: 0, corte: 'trama' })) K.bloco([r[0], teto, r[1], r[2], teto + 0.04, r[3]], { tile: 'caixao', faces: 'y' });

    // ---- the columns: round the temple, fluted from the pavement to the abacus; between the walls' ends, with base and volutes
    for (const c of F.colunas) {
      if (c.papel === 'anta' && Math.abs(c.x) > Math.min(-C.x0, C.x1) - 0.8) { // (the end of the wall: a square pier with its own base and head)
        const r = c.r + 0.03, y0 = c.y, y1 = c.y + c.h, q = (a, y2, y3, o) => K.bloco([c.x - r - a, y2, c.z - r - a, c.x + r + a, y3, c.z + r + a], o); q(0.07, y0 + 0.005, y0 + 0.20, { trim: 'rodape', topo: 'liso' }); q(0.045, y0 + 0.20, y0 + 0.34, { trim: 'ovos', topo: 'liso' }); q(0, y0 + 0.34, y1 - 0.44, { tile: 'liso', faces: 'xXzZ' }); q(0.02, y1 - 0.44, y1 - 0.20, { trim: 'meandro' }); q(0.05, y1 - 0.20, y1 - 0.08, { trim: 'ovos' }); q(0.10, y1 - 0.08, y1, { tile: 'liso' }); continue; }
      if (c.papel === 'anta') { const k = c.r / 0.355, y1 = c.y + c.h, b = 0.45 * k, h = 0.75 * k; if (longe) K.torno(vezes([[0.484, 0], [0.47, 0.16], [0.36, 0.45]], k), { p: [c.x, c.y + 0.005, c.z], tile: 'liso', n: 12 }); else K.modelo('coluna-base', { p: [c.x, c.y + 0.005, c.z], k, corte: 'trama', lod }); K.modelo('coluna-fuste', { p: [c.x, c.y + b, c.z], k: [k, c.h - b - h, k], corte: 'trama', lod }); K.modelo('coluna-capitel', { p: [c.x, y1 - h, c.z], k, corte: 'trama', lod }); continue; }
      const k = c.r * 1.17 / 0.34, hc = 0.36 * k, y1 = c.y + c.h - hc, l = perto(c.x, c.z); K.modelo('coluna-fuste', { p: [c.x, c.y + 0.004, c.z], k: [k, c.h - hc - 0.004, k], corte: 'trama', lod: l });
      K.torno(vezes(longe ? [[0.29, 0], [0.45, 0.19]] : l ? [[0.288, 0], [0.31, 0.05], [0.405, 0.13], [0.455, 0.20]] : [[0.288, 0], [0.305, 0.02], [0.302, 0.045], [0.355, 0.085], [0.415, 0.135], [0.452, 0.185], [0.450, 0.215]], k), { p: [c.x, y1, c.z], trim: 'ovos', n: longe ? 10 : l ? 16 : 28 }); const a = 0.475 * k; K.bloco([c.x - a, y1 + 0.205 * k, c.z - a, c.x + a, y1 + 0.36 * k, c.z + a], { trim: 'moldura', base: 'liso', faces: 'xXzZy' }); }

    // ---- over the columns: the architrave with its shields, the triglyphs and the metopes on the four sides, the cornice
    const volta = (y, d) => [[E.x0 - d, y, E.z1 + d], [E.x1 + d, y, E.z1 + d], [E.x1 + d, y, E.z0 - d], [E.x0 - d, y, E.z0 - d]]; K.bloco([E.x0, ya, E.z0, E.x1, yf, E.z1], { trim: 'arquitrave', faces: 'xXzZ' }); K.varre([[0, -0.09], [0.03, -0.09], [0.07, -0.01], [0, -0.01]], volta(yf, 0), { trim: 'ovos', fechado: true, corte: 'trama' });
    K.bloco([E.x0 + 0.02, yf - 0.02, E.z0 + 0.02, E.x1 - 0.02, yc, E.z1 - 0.02], { tile: 'liso', faces: 'xXzZ' });
    { const k = (yc - yf) / 0.525, wT = 0.34 * k; let j = Math.floor(F.dado(5) * 8);
      for (const [n, W, c] of [[[0, 1], E.x1 - E.x0, [0, E.z1 - 0.02]], [[1, 0], E.z1 - E.z0, [E.x1 - 0.02, (E.z0 + E.z1) / 2]], [[0, -1], E.x1 - E.x0, [0, E.z0 + 0.02]], [[-1, 0], E.z1 - E.z0, [E.x0 + 0.02, (E.z0 + E.z1) / 2]]]) { const m = Math.max(3, Math.round((W - wT) / (0.80 * k))), p = (W - 0.04 - wT) / m, ry = giro(n), at = (u, d) => [c[0] + n[1] * u + n[0] * d, yf, c[1] - n[0] * u + n[1] * d];
        for (let i = 0; i <= m; i++) { const u = (i - m / 2) * p; K.modelo('triglifo', { p: at(u, 0), ry, k, cor: AZUL, corte: 'trama', lod }); if (i < m) K.modelo('metopa-' + (j++ % 8 + 1), { p: at(u + p / 2, 0.004), ry, k: [(p - wT) / 0.46, k, k], corte: 'trama', lod: n[1] > 0 && !longe && Math.abs(u) < 5.5 ? 0 : 1 }); } } }
    { const h = yt - yc, s = 0.42; K.varre([[-0.02, 0], [0.10, 0], [0.12, h * 0.20], [s - 0.03, h * 0.30], [s, h * 0.62], [s + 0.05, h * 0.92], [s + 0.05, h], [-0.02, h]], volta(yc, -0.02), { trim: 'gola', fechado: true }); }
    if (!longe) for (let i = 0; i + 1 < xs.length; i++) K.modelo('escudo', { p: [(xs[i] + xs[i + 1]) / 2, ya + He * 0.035, E.z1 + 0.01], ry: 0, k: He * 0.27 / 1.49, corte: 'trama', lod: 1 });

    // ---- the gables and the roof of marble
    if (F.frontao) telhado(F, K, F.frontao); for (const q of F.empenas) empena(F, K, q, He);

    // ---- the great door: its frame of rosettes, the consoles under its cornice, two leaves of bronze
    for (const p of F.portais) { const v = V.vaos.find(q => q.tipo === 'porta'), u = p.w / 2, wB = p.w * 0.16; if (v) { K.moldura('cela-frente', v, { trim: 'batente', w: wB, sai: 0.15, corte: 'trama' }); const y = v.y1 + wB; K.linha('denticulo', { lados: ['cela-frente'], de: v.u0 - wB, ate: v.u1 + wB, y, h: 0.15, sai: 0.14, corte: 'trama' }); K.linha('cornija', { lados: ['cela-frente'], de: v.u0 - wB - 0.12, ate: v.u1 + wB + 0.12, y: y + 0.15, h: 0.36, perfil: longe ? undefined : 'cornija', sai: 0.30, corte: 'trama' }); }
      K.fecha([p.x, p.y, p.z], 0, p.w, p.h, { lod }); for (const g of [-1, 1]) { K.modelo('console', { p: [p.x + g * (u + wB + 0.10), p.y + p.h - 0.02, p.z + 0.13], ry: 0, k: 1.05, corte: 'trama', lod }); } }

    // ---- the precinct's wall
    for (const q of F.parapeitos) muro(F, K, q);

    // ---- what stands in the precinct: the altars, the statues' pedestals (the statues and the cypresses are the form's)
    for (const it of F.itens) {
      if (it.kind === 'altar') { K.toma(it); K.torno([[0.44, 0], [0.44, 0.09], [0.38, 0.12], [0.34, 0.16]], { p: [it.x, it.y, it.z], tile: 'liso', n: longe ? 12 : 24 }); K.torno([[0.335, 0.16], [0.335, 0.62]], { p: [it.x, it.y, it.z], trim: 'meandro', n: longe ? 12 : 24 }); K.torno([[0.34, 0.62], [0.38, 0.66], [0.45, 0.73], [0.45, 0.80], [0.02, 0.80]], { p: [it.x, it.y, it.z], tile: 'liso', n: longe ? 12 : 24 }); bacia(it.x, it.y + 0.80, it.z, 0.72, 1); }
      else if (it.kind === 'estatua') { const b = F.els.find(q => q.id === it.ids[0]), e = F.els.find(q => q.id === it.ids[1]); if (!b || b.k !== 'bloco') continue; K.toma(b); const q = (a, y0, y1, o) => K.bloco([b.x0 - a, y0, b.z0 - a, b.x1 + a, y1, b.z1 + a], o); q(0.06, b.y0, b.y0 + 0.14, { trim: 'rodape', topo: 'liso', faces: 'xXzZY' }); q(-0.02, b.y0 + 0.14, b.y1 - 0.14, { tile: 'liso', faces: 'xXzZ' }); q(0.05, b.y1 - 0.14, b.y1, { trim: 'moldura', topo: 'liso', base: 'liso' }); if (!longe) K.modelo('escudo', { p: [it.x, b.y0 + 0.22, b.z1 - 0.02], ry: 0, k: 0.36, corte: 'trama', lod: 1 });
        // (on it a votive column as high as the world's statue, and on its head the people's lion, of ivory and gold)
        if (e && K.tem('modelo', 'estatua') && K.tem('modelo', 'coluna-capitel')) { K.toma(e); const k = 0.66, kl = 0.46, y0 = b.y1, y1 = e.y1 - 1.88 * kl - 0.08, hb = 0.45 * k, hc = 0.75 * k; if (!longe) K.modelo('coluna-base', { p: [it.x, y0, it.z], k, corte: 'trama', lod: 1 }); else K.torno(vezes([[0.484, 0], [0.47, 0.16], [0.36, 0.45]], k), { p: [it.x, y0, it.z], tile: 'liso', n: 10 });
          K.modelo('coluna-fuste', { p: [it.x, y0 + hb, it.z], k: [k, y1 - hc - y0 - hb, k], corte: 'trama', lod }); if (!longe) K.modelo('coluna-capitel', { p: [it.x, y1 - hc, it.z], k, corte: 'trama', lod: 1 }); else K.torno(vezes([[0.29, 0], [0.45, 0.60], [0.42, 0.75]], k), { p: [it.x, y1 - hc, it.z], tile: 'liso', n: 10 }); K.bloco([it.x - 0.27, y1, it.z - 0.47, it.x + 0.27, y1 + 0.08, it.z + 0.47], { trim: 'moldura', topo: 'liso', base: 'liso', faces: 'xXzZyY' }); K.modelo('estatua', { p: [it.x, y1 + 0.08, it.z], ry: 0, k: kl, corte: 'trama', lod: perto(it.x, it.z) }); } } }
  }
  Sa.estilo('grego', { templo });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.grego = Object.assign(Sa.oficina.grego || {}, { muro }); // (for the people's other buildings)
})(window.G);
