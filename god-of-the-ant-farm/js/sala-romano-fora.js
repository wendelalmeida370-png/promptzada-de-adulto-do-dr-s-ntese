'use strict';
// ============================================================
//  The Roman palace seen from the street — «a aula do mármore»
//  (planos/vitrine.md §9): the recipe `fora` (js/fachada3d.js).
//  A flight between two gilt eagles on their pedestals; six
//  Corinthian columns — the hall's own —; over them the architrave
//  in three fasciae, the scroll of acanthus on porphyry, dentils,
//  modillions, the gutter; the pediment with the eagle in its wreath
//  between arms; on its head the quadriga, at its corners the
//  trophies; the walls faced in blocks between fluted pilasters,
//  garlands under the eaves, panels of coloured stone and of arms;
//  the bronze door with its lions; hipped roofs of tiles; in the
//  court a fountain in two tiers. The pieces: the hall's
//  (js/nobre-romano.js, -2) and the outside's own
//  (js/nobre-romano-3.js, made by arte/nobre/povos/romano_fora.py).
//  F.longe: the same things taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const PITCH = 0.42, TELHA = [1.68, 1.65]; // (a pan and its cover; the picture's metres: four of them, three courses)
  const BRONZE = '#6e4a22', PORFIRO = '#8a3a3c', SERPENTINA = '#4c7a62', GIALLO = '#d9ab58', BARRO = '#f4e6dc';
  const ONDA = [[0, 0.008], [0.262, 0.008], [0.290, 0.062], [0.345, 0.098], [0.400, 0.062]]; // (a cover tile and its pan, across one pitch: where, how high)
  const PI = Math.PI;

  // one roof of tiles: its four slopes cut by the hips (nasce: the ridge's near end runs on under a greater roof — no hip there), the
  // tiles' edge with its palmettes, the great covers along the ridge and down the hips
  function telhado(F, K, t, o) {
    o = o || {}; const x = t.ao === 'x', ov = o.ov === undefined ? t.ov : o.ov, w = (x ? t.z1 - t.z0 : t.x1 - t.x0) / 2, m = x ? (t.z0 + t.z1) / 2 : (t.x0 + t.x1) / 2, k = (t.y1 - t.y0) / (w + t.ov), D = w + ov, topo = t.y1 + 0.02; // (the ridge where the form has it)
    const hip = t.quatro !== false, a0 = o.nasce === undefined ? (x ? t.x0 : t.z0) - ov : o.nasce, a1 = (x ? t.x1 : t.z1) + ov, h0 = hip && o.nasce === undefined, h1 = hip; const at = (l, y, d) => (x ? [l, y, m + d] : [m + d, y, l]);
    const y0 = topo - D * k; const c0 = h0 ? a0 + D : a0, c1 = h1 ? a1 - D : a1; const Lm = Math.hypot(1, k);
    // (a slope: P(s, d) a place s along its eave, d in from it; how far in it goes at s; which way s runs so that its face looks up)
    const agua = (len, fundo, P, vai, dentro) => { const n = Math.max(2, Math.round(len / PITCH)), p = len / n, N = ONDA.length; const pos = u => { const q = (vai ? u : 1 - u) * n, i = Math.min(n - 1, Math.floor(q)), f = (q - i) * N, j = Math.min(N - 1, Math.floor(f)), A = ONDA[j], B = ONDA[j + 1] || [PITCH, ONDA[0][1]], g = f - j; return [(i + (A[0] + (B[0] - A[0]) * g) / PITCH) * p, A[1] + (B[1] - A[1]) * g]; };
      if (F.longe) { const cs = [0, ...dentro, len].filter((s, i, A) => !i || s - A[i - 1] > 0.01), nu = cs.length - 1; const S = u => { const q = (vai ? u : 1 - u) * nu, i = Math.min(nu - 1, Math.floor(q)); return cs[i] + (cs[i + 1] - cs[i]) * (q - i); }; K.superficie({ tile: 'telha-fora', cor: BARRO, corte: 'trama', nu, nv: 1, f: (u, v) => { const s = S(u); return P(s, fundo(s) * v, 0.04); }, uv: (u, v) => { const s = S(u); return [s / p * PITCH / TELHA[0], fundo(s) * v * Lm / TELHA[1]]; } }); }
      else K.superficie({ tile: 'telha-fora', cor: BARRO, corte: 'trama', nu: n * N, nv: 1, f: (u, v) => { const [s, h] = pos(u); return P(s, fundo(s) * v, h); }, uv: (u, v) => { const s = pos(u)[0]; return [s / p * PITCH / TELHA[0], fundo(s) * v * Lm / TELHA[1]]; } });
      return { n, p }; };
    const beira = (A, B, ry, g) => { K.trave(A, B, [0.06, 0.085], { tile: 'telha-fora', cor: '#cf9a80', corte: 'trama', pontas: 1 }); if (F.longe || o.antefixas === false) return; const cada = F.tipo === 'palacio_colossal' ? 8 : F.tipo !== 'palacio' ? 6 : 3; for (let i = 0; i < g.n; i += cada) { const f = (i + 0.345 / PITCH) / g.n; K.modelo('palmeta-fora', { p: [A[0] + (B[0] - A[0]) * f + Math.sin(ry) * 0.03, A[1] - 0.02, A[2] + (B[2] - A[2]) * f + Math.cos(ry) * 0.03], ry, k: 0.62, corte: 'trama', lod: 1 }); } };
    const comp = a1 - a0, dl = s => Math.min(D, h0 ? s : 1e9, h1 ? comp - s : 1e9); const quebras = [...(h0 ? [D] : []), ...(h1 ? [comp - D] : [])];
    for (const s of [-1, 1]) { const g = agua(comp, dl, (l, d, h) => at(a0 + l, y0 + d * k + h, s * (D - d)), x ? s > 0 : s < 0, quebras); const ry = x ? (s > 0 ? 0 : PI) : (s > 0 ? PI / 2 : -PI / 2), de = o.beira === undefined ? a0 : o.beira; beira(at(de, y0 + 0.02, s * (D - 0.02)), at(a1, y0 + 0.02, s * (D - 0.02)), ry, { n: g.n, p: g.p }); }
    for (const e of [...(h0 ? [-1] : []), ...(h1 ? [1] : [])]) { const L0 = e < 0 ? a0 : a1; const g = agua(2 * D, s => Math.min(s, 2 * D - s), (s, d, h) => at(L0 - e * d, y0 + d * k + h, s - D), x ? e < 0 : e > 0, [D]); beira(at(L0 - e * 0.02, y0 + 0.02, -D), at(L0 - e * 0.02, y0 + 0.02, D), x ? (e > 0 ? PI / 2 : -PI / 2) : (e > 0 ? 0 : PI), g); }
    // (the great covers)
    const nc = F.longe ? 4 : 8, cob = Array.from({ length: nc }, (_, i) => { const a = PI * (1.08 - 1.16 * i / (nc - 1)); return [Math.cos(a) * 0.16, Math.sin(a) * 0.16]; }), capa = pts => K.varre(cob, pts, { tile: 'telha-fora', cor: '#ecc9b4', corte: 'trama' });
    capa([at(o.cume === undefined ? c0 : o.cume, topo + 0.03, 0), at(c1, topo + 0.03, 0)]); for (const [ok, L0, c] of [[h0, a0, c0], [h1, a1, c1]]) if (ok) for (const s of [-1, 1]) capa([at(L0, y0 + 0.05, s * D), at(c, topo + 0.05, 0)]);
    if (hip && !F.longe && o.remate !== false) for (const [ok, c, e] of [[h0, c0, -1], [h1, c1, 1]]) if (ok) K.modelo('palmeta-fora', { p: at(c, topo + 0.12, 0), ry: x ? e * PI / 2 : (e > 0 ? 0 : PI), k: 1.5, corte: 'trama', lod: 1 });
  }

  // a pediment: the raking cornice over its field
  function empena(F, K, q, o) {
    const [nx, nz] = q.n, w = q.w / 2, k = q.h / w; const P = (u, y, d) => [q.c[0] + nz * u + nx * d, y, q.c[1] - nx * u + nz * d];
    if (o.campo) K.superficie({ tile: o.campo, corte: 'trama', nu: 2, nv: 1, f: (u, v) => { const a = (u - 0.5) * 2 * w; return P(a, q.y + v * Math.max(0.001, q.h - Math.abs(a) * k), 0.02); }, uv: (u, v) => { const a = (u - 0.5) * 2 * w; return [a / 3.2, v * Math.max(0.001, q.h - Math.abs(a) * k) / 1.6]; } });
    const s = o.sai, e = o.ov, y = u => q.y + q.h - Math.abs(u) * k; const sobe = d => [P(-(w + e), y(w + e) + d, 0), P(0, y(0) + d, 0), P(w + e, y(w + e) + d, 0)];
    K.varre([[0, -0.36], [0.09, -0.36], [0.11, -0.26], [0.16, -0.20], [0, -0.20]], sobe(0), { trim: 'coroa-fora', corte: 'trama' }); K.varre([[0, -0.20], [s * 0.80, -0.19], [s * 0.82, -0.08], [s * 0.88, -0.06], [s * 0.97, 0.08], [s, 0.14], [0, 0.15]], sobe(0), { trim: 'sima-fora', corte: 'trama' });
  }

  // (a place on a face: along it, its height from the face's foot, out from it)
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d], vira = V => Math.atan2(V.n[0], V.n[1]);

  function fora(F, K) {
    const vasto = F.tipo !== 'palacio', colosso = F.tipo === 'palacio_colossal', H = F.H, longe = F.longe, lod = longe ? 1 : 0; const T = K.tem; // (a greater palace has more of everything: each thing a little plainer)
    const zF = Math.max(...F.colunas.map(c => c.z), -1e9), perto = (z, x) => (longe || z < zF - 1.2 || Math.abs(x || 0) > (vasto ? 2.4 : 4) ? 1 : 0); // (the finest pieces: the front row's middle)
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.cornijas); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); if (F.frontao) K.toma(F.frontao); for (const e of F.els) if (e.k === 'disco') K.toma(e);
    const faces = [...F.corpo, ...F.patio], rica = k => k.startsWith('frente') || k.startsWith('patio'), topo = H + 0.70; // (topo: the top of the eaves' block over the walls)
    const livre = (V, a, b, y0, y1, g) => V.vaos.every(v => b < v.u0 - g || a > v.u1 + g || y1 < v.y0 - g || y0 > v.y1 + g);
    // (a slab of coloured stone in its frame of marble; a relief carved on a panel, a roundel)
    const quadro = (k, a, b, y0, y1, cor) => { if (b - a < 0.35 || y1 - y0 < 0.3) return; K.parede(k, { de: y0, ate: y1, u0: a, u1: b, tile: 'liso-fora', cor: '#fff8ea', sai: 0.055 }); K.parede(k, { de: y0 + 0.075, ate: y1 - 0.075, u0: a + 0.075, u1: b - 0.075, tile: 'liso-fora', cor: GIALLO, sai: 0.062 }); K.parede(k, { de: y0 + 0.10, ate: y1 - 0.10, u0: a + 0.10, u1: b - 0.10, tile: 'liso-fora', cor, sai: 0.066 }); };
    const placa = (V, nome, u, y, k, l) => K.modelo(nome, { p: ponto(V, u, y, 0.03), ry: vira(V), k, corte: 'trama', lod: l === undefined ? 1 : l });

    // ---- the podium: its base, the courses, the crowning
    { const h = (F.lados[F.podio[0]] || { h: 1.5 }).h; for (const k of F.podio) K.parede(k, { de: 0.22, ate: h - 0.20, tile: 'bloco-fora', sai: 0.03 }); K.linha('base-fora', { lados: F.podio, y: 0, h: 0.26, perfil: [[0.16, 0, 0.004], [0.16, 0.08, 0.30], [0.13, 0.17, 0.66], [0.06, 0.26, 0.996], [0, 0.26, 1]] }); K.linha('sima-fora', { lados: F.podio, y: h - 0.24, h: 0.24, perfil: longe ? undefined : [[0, 0, 0.004], [0.06, 0, 0.02], [0.06, 0.07, 0.32], [0.13, 0.20, 0.86], [0.13, 0.24, 0.99], [0, 0.24, 1]], sai: 0.12 }); }

    // ---- the walls: base, dado, the band of laurel, the courses, the garlands, dentils, modillions, the gutter
    const y1D = 0.98, yG = H - 1.16;
    for (const L of [F.corpo, F.patio]) { if (!L.length) continue; for (const k of L) { K.parede(k, { de: 0.22, ate: y1D - 0.14, tile: 'bloco-fora', sai: 0.06 }); K.parede(k, { de: y1D, ate: yG, tile: 'bloco-fora', sai: 0.025 }); }
      K.linha('base-fora', { lados: L, y: 0, h: 0.24, perfil: longe ? undefined : [[0.17, 0, 0.004], [0.17, 0.08, 0.30], [0.14, 0.16, 0.66], [0.07, 0.24, 0.996], [0, 0.24, 1]], sai: 0.16 }); K.linha('louro-fora', { lados: L, y: y1D - 0.15, h: 0.17, perfil: longe ? undefined : [[0, 0, 0.004], [0.06, 0.012, 0.10], [0.105, 0.05, 0.32], [0.115, 0.085, 0.5], [0.105, 0.12, 0.68], [0.06, 0.158, 0.9], [0, 0.17, 0.996]], sai: 0.11 });
      K.linha('guirlanda-fora', { lados: L, y: yG, h: 0.86, sai: 0.06 }); K.linha('coroa-fora', { lados: L, y: H - 0.30, h: 0.30, perfil: longe ? undefined : [[0.02, 0, 0.004], [0.09, 0.03, 0.12], [0.09, 0.14, 0.46], [0.15, 0.15, 0.52], [0.19, 0.30, 0.996], [0, 0.30, 1]], sai: 0.16 });
      K.linha('sima-fora', { lados: L, y: topo - 0.52, h: 0.38, perfil: [[0.10, 0, 0.002], [0.46, 0, 0.02], [0.46, 0.12, 0.31], [0.50, 0.14, 0.36], [0.56, 0.30, 0.80], [0.58, 0.38, 0.99], [0, 0.38, 1]] }); }
    if (!(longe && vasto)) for (const k of faces) { const V = F.lados[k]; if (longe && !rica(k)) continue; const p = rica(k) ? 0.58 : 0.78, n = Math.max(1, Math.round((V.len - 0.3) / p)); for (let i = 0; i <= n; i++) K.modelo('modilhao-fora', { p: ponto(V, (V.len / 2 - 0.12) * (2 * i / n - 1), H - 0.005, 0.10), ry: vira(V), k: [1, 1, 0.98], corte: 'trama', lod: k.startsWith('frente') && !longe && !vasto ? 0 : 1 }); }

    // (the pilasters: at the corners and where the wall stands plain between its openings; the hall's fluted shaft, a hand out of the wall)
    const fuste = T('modelo', 'coluna-fuste'), onde = {}; for (const k of faces) { const V = F.lados[k]; if (V.len < 3) continue; const w = 0.62, us = [-V.len / 2 + w / 2 + 0.02, V.len / 2 - w / 2 - 0.02]; const cs = V.vaos.filter(v => v.visto !== false || v.rua).map(v => (v.u0 + v.u1) / 2).sort((a, b) => a - b).filter((u, i, A) => !i || u - A[i - 1] > 0.8);
      for (let i = 0; i + 1 < cs.length; i++) { const d = cs[i + 1] - cs[i], m = Math.max(2, Math.round(d / 3.2)); for (let j = 1; j < (d < 5.4 ? 2 : m); j++) us.push(cs[i] + d * j / (d < 5.4 ? 2 : m)); }
      onde[k] = us.filter((u, i) => livre(V, u - w / 2, u + w / 2, 0, H, 0.30) && !(colosso && i > 1)); if ((longe && (vasto || !rica(k))) || (colosso && !k.startsWith('frente'))) continue;
      for (const u of onde[k]) { const a = u - w / 2, b = u + w / 2, yc = yG - 0.80; K.parede(k, { de: 0.24, ate: y1D + 0.04, u0: a - 0.05, u1: b + 0.05, tile: 'liso-fora', sai: 0.17 }); K.parede(k, { de: y1D, ate: yc + 0.03, u0: a + 0.03, u1: b - 0.03, tile: 'liso-fora', sai: 0.09 });
        if (!longe) { K.linha('base-fora', { lados: [k], de: a - 0.04, ate: b + 0.04, y: y1D + 0.02, h: 0.20, perfil: [[0.21, 0, 0.004], [0.21, 0.05, 0.25], [0.19, 0.12, 0.6], [0.13, 0.20, 0.996], [0, 0.20, 1]] }); if (fuste) K.modelo('coluna-fuste', { p: ponto(V, u, y1D + 0.20, 0.04), ry: vira(V), k: [0.66, yc - y1D - 0.19, 0.34], corte: 'olho', lod: 1 }); else K.parede(k, { de: y1D + 0.34, ate: yc - 0.12, u0: a + 0.13, u1: b - 0.13, tile: 'liso-fora', cor: '#f0e4d0', sai: 0.125 }); }
        K.modelo('capitel-pilastra-fora', { p: ponto(V, u, yc, 0.085), ry: vira(V), k: [0.86, 0.93, 1.0], corte: 'trama', lod: longe || vasto || !k.startsWith('frente') || Math.abs(ponto(V, u, 0, 0)[0]) > 8 ? 1 : 0 }); } }

    // (the openings: the frame with its laurel, over it a small cornice, under a window its sill; the lattice of bronze)
    for (const k of faces) { const V = F.lados[k]; for (const v of V.vaos) { if (v.pintada) K.toma(v); const pobre = longe && vasto && !rica(k), porta = v.tipo === 'porta', grande = porta && v.u1 - v.u0 > 2, w = grande ? 0.42 : 0.24, sai = grande ? 0.17 : 0.12;
      if (!pobre && !(longe && colosso && !porta)) K.moldura(k, v, { trim: 'batente-fora', w, sai, perfil: longe || colosso ? [[sai, 0, 0.02], [sai, w, 0.99], [0, w, 1]] : grande ? [[-0.05, -0.006, 0.004], [0.06, 0, 0.02], [0.10, w * 0.44, 0.44], [0.10, w * 0.74, 0.75], [sai, w * 0.93, 0.92], [sai, w, 0.99], [0, w, 1]] : [[0, -0.006, 0.004], [sai * 0.75, 0, 0.02], [sai * 0.75, w * 0.75, 0.75], [sai, w * 0.95, 0.94], [sai, w, 0.99], [0, w, 1]] });
      const y = v.y1 + w, u = (v.u0 + v.u1) / 2, h = v.y1 - v.y0; if (!grande && y + 0.35 < yG && (rica(k) || !(longe || colosso)) && livre({ vaos: V.vaos.filter(o => o !== v) }, v.u0 - w, v.u1 + w, y, y + 0.35, 0.05)) { K.linha('coroa-fora', { lados: [k], de: v.u0 - w, ate: v.u1 + w, y, h: 0.13, sai: 0.14 }); K.linha('sima-fora', { lados: [k], de: v.u0 - w - 0.10, ate: v.u1 + w + 0.10, y: y + 0.13, h: 0.20, perfil: longe || !rica(k) ? undefined : [[0.10, 0, 0.004], [0.24, 0, 0.02], [0.24, 0.06, 0.31], [0.30, 0.17, 0.88], [0.30, 0.20, 0.99], [0, 0.20, 1]], sai: 0.26 }); }
      // (a court's opening that is only there with the inside drawn: till then its leaf, or the dark behind its lattice)
      if (v.visto === false && porta && (longe || vasto)) K.folhas.superficie({ tile: 'liso-fora', cor: '#5d4022', nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + (v.u1 - v.u0) * a, v.y0 + h * c, 0.03), uv: (a, c) => [a, c] });
      else if (v.visto === false && porta) K.fecha(ponto(V, u, v.y0, 0), vira(V), v.u1 - v.u0, h, { lod: 1 });
      if (v.pintada && !porta) K.folhas.superficie({ tile: 'liso-fora', cor: '#1c1d24', nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + (v.u1 - v.u0) * a, v.y0 + h * c, 0.012), uv: (a, c) => [a, c] });
      if (v.tipo === 'janela' && !longe) { const d = v.pintada ? 0.035 : -0.05, q = { tile: 'liso-fora', cor: BRONZE }, W = v.u1 - v.u0, n = colosso || (vasto && !rica(k)) ? 0 : Math.max(2, Math.round(h / (W * (vasto ? 0.9 : 0.5)))); K.trave(ponto(V, u, v.y0, d), ponto(V, u, v.y1, d), [0.045, 0.045], q);
        for (let i = 1; i < n; i++) K.trave(ponto(V, v.u0, v.y0 + h * i / n, d), ponto(V, v.u1, v.y0 + h * i / n, d), [0.04, 0.04], q); if (!vasto && rica(k)) for (let i = 0; i < n; i++) for (const s of [-1, 1]) for (const g of [0, 1]) { const a = s < 0 ? v.u0 : u; K.trave(ponto(V, a + (g ? W / 2 : 0), v.y0 + h * i / n, d - 0.01), ponto(V, a + (g ? 0 : W / 2), v.y0 + h * (i + 1) / n, d - 0.01), [0.022, 0.022], q); } } // (the Roman lattice: squares, each with its saltire)
      if (!porta && v.y0 > 0.5 && (rica(k) || !(longe || colosso))) { K.linha('arquitrave-fora', { lados: [k], de: v.u0 - w - 0.08, ate: v.u1 + w + 0.08, y: v.y0 - w - 0.15, h: 0.16, sai: 0.20 }); if (!longe && rica(k)) for (const s of [-1, 1]) K.modelo('modilhao-fora', { p: ponto(V, u + s * ((v.u1 - v.u0) / 2 + w * 0.4), v.y0 - w - 0.33, 0.02), ry: vira(V), k: [0.9, 1, 0.5], corte: 'trama', lod: 1 }); } } }

    // (the fields that are left: coloured stone, the panels of arms and of torches, the roundels)
    if (!(longe && vasto)) for (const k of faces) { const V = F.lados[k], ps = (onde[k] || []).slice().sort((a, b) => a - b); if (V.len < 3) continue; const bordas = [-V.len / 2, ...ps, V.len / 2]; let j = Math.floor(F.dado(3) * 2);
      const janelas = V.vaos.filter(v => v.tipo === 'janela').sort((a, b) => a.u0 - b.u0);
      for (const v of janelas) { const u = (v.u0 + v.u1) / 2; if (longe && !rica(k)) continue; // under a tall window, a slab; between two, one over the other, the arms
        if (v.y0 > 2.1 && v.y0 < 3) quadro(k, v.u0 - 0.16, v.u1 + 0.16, y1D + 0.16, v.y0 - 0.50, j++ % 2 ? PORFIRO : SERPENTINA); else if (v.y0 > 4 && !longe) { const b = janelas.find(o => o !== v && Math.abs((o.u0 + o.u1) / 2 - u) < 0.4 && o.y1 < v.y0); if (b && rica(k)) { const y = b.y1 + 0.62, h = v.y0 - 0.62 - y; if (h > 0.4) quadro(k, v.u0 - 0.10, v.u1 + 0.10, y, y + h, PORFIRO); } } }
      if (longe) continue; for (let i = 0; i + 1 < bordas.length; i++) { const a = bordas[i] + (i ? 0.40 : 0.66), b = bordas[i + 1] - (i + 2 < bordas.length ? 0.40 : 0.66); void a; void b; }
      // (a field with no opening from the dado up to the garlands: slabs one over another, a relief between)
      const cortesU = [...new Set([-V.len / 2 + 0.70, V.len / 2 - 0.70, ...ps.flatMap(u => [u - 0.40, u + 0.40]), ...V.vaos.flatMap(v => [v.u0 - 0.36, v.u1 + 0.36])])].filter(u => Math.abs(u) <= V.len / 2 - 0.69).sort((a, b) => a - b);
      for (let i = 0; i + 1 < cortesU.length; i++) { const a = cortesU[i], b = cortesU[i + 1], w = b - a, u = (a + b) / 2; if (w < 0.62 || ps.some(p => Math.abs(p - u) < 0.40)) continue; const l = Math.min(1.25, w - 0.14); const tenta = [[1.25, 3.05], [3.45, 5.05], [5.45, 7.05]];
        for (const [y0, y1] of tenta) { if (!livre(V, u - l / 2, u + l / 2, y0, y1, 0.30) || y1 > yG - 0.2) continue; const arte = rica(k) && l > 0.60 && y0 < 5; if (arte) { const kk = Math.min(1.08, l / 1.2); placa(V, j++ % 2 ? 'painel-lumes-fora' : 'painel-armas-fora', u, (y0 + y1) / 2 - 0.81 * kk, kk, vasto || !k.startsWith('frente') ? 1 : 0); } else quadro(k, u - l / 2, u + l / 2, y0, y1, j++ % 2 ? PORFIRO : SERPENTINA); } } }

    // ---- the flight: its steps, and at its sides the eagles on their pedestals
    for (const d of F.degraus) K.bloco([d.x0, 0.01, d.z0 - 0.025, d.x1, d.y + 0.012, d.z1], { tile: 'liso-fora', topo: 'liso-fora', faces: 'xXZY' });
    if (F.escada) for (const s of [-1, 1]) { const e = F.escada, x = s > 0 ? e.x1 + 0.80 : e.x0 - 0.80, z0 = e.z0 + 0.02, z1 = e.z1 - 0.04, y = e.h, zm = z1 - 0.72, P = 0.55; const cx = (a, y0, y1, q, w, Z0) => K.bloco([x - (w || 0.66) - a, y0, Z0 || z0, x + (w || 0.66) + a, y1, (Z0 ? zm + (w || 0.66) : z1) + a], q);
      cx(0.10, 0.01, 0.24, { trim: 'base-fora', topo: 'liso-fora', faces: 'xXZY' }); cx(0, 0.24, y - 0.20, { tile: 'bloco-fora', faces: 'xXZ' }); cx(0.09, y - 0.20, y + 0.02, { trim: 'sima-fora', topo: 'liso-fora', faces: 'xXZYy' });
      cx(0.05, y + 0.02, y + 0.18, { trim: 'louro-fora', topo: 'liso-fora', faces: 'xXzZY' }, 0.50, zm - 0.50); cx(0, y + 0.18, y + P - 0.04, { tile: 'liso-fora', cor: PORFIRO, faces: 'xXzZ' }, 0.44, zm - 0.44); cx(0.07, y + P - 0.06, y + P + 0.05, { trim: 'arquitrave-fora', topo: 'liso-fora', faces: 'xXzZYy' }, 0.44, zm - 0.44);
      K.modelo('clipeo-fora', { p: [x, 0.27, z1], ry: 0, k: 0.92, corte: 'trama', lod }); K.modelo('aguia-fora', { p: [x, y + P + 0.05, zm], ry: -s * 0.16, k: 1.0, corte: 'trama', lod }); }

    // ---- the fires of the door: a bronze bowl with its palmettes on a candelabrum of marble (the world lights them: K.fogo)
    if (F.escada && K.fogo) for (const s of [-1, 1]) { const e = F.escada, x = s > 0 ? e.x1 + 2.75 : e.x0 - 2.75, z = e.z0 + 0.85, n = longe ? 12 : 28, m = { p: [x, 0.01, z], tile: 'liso-fora', n };
      K.bloco([x - 0.50, 0.01, z - 0.50, x + 0.50, 0.20, z + 0.50], { trim: 'base-fora', topo: 'liso-fora', faces: 'xXzZY' }); K.bloco([x - 0.38, 0.20, z - 0.38, x + 0.38, 0.86, z + 0.38], { tile: 'liso-fora', cor: '#fff4e4', faces: 'xXzZ' }); K.bloco([x - 0.45, 0.86, z - 0.45, x + 0.45, 1.00, z + 0.45], { trim: 'sima-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' });
      if (!longe) for (let i = 0; i < 4; i++) { const a = i * PI / 2; K.modelo('carranca-fora', { p: [x + Math.sin(a) * 0.375, 0.33, z + Math.cos(a) * 0.375], ry: a, k: 1.05, corte: 'trama', lod: i === 0 || i === (s > 0 ? 3 : 1) ? 0 : 1 }); }
      K.torno([[0.34, 1.0], [0.36, 1.06], [0.28, 1.12], [0.17, 1.17], [0.15, 1.24], [0.25, 1.36], [0.28, 1.46], [0.23, 1.58], [0.12, 1.68], [0.11, 1.74], [0.18, 1.78], [0.18, 1.82], [0.12, 1.86]], m); K.torno([[0.12, 1.84], [0.22, 1.88], [0.44, 2.02], [0.55, 2.18], [0.60, 2.22], [0.60, 2.27], [0.53, 2.27], [0.44, 2.13], [0.02, 2.04]], Object.assign({}, m, { cor: BRONZE })); K.fogo([x, 2.12, z], { r: 0.44, alto: 0.95 });
      if (!longe) for (let i = 0; i < 8; i++) { const a = i * PI / 4; K.modelo('palmeta-fora', { p: [x + Math.sin(a) * 0.575, 2.20, z + Math.cos(a) * 0.575], ry: a, k: 0.52, corte: 'trama', lod: 1 }); K.modelo('palmeta-fora', { p: [x + Math.sin(a) * 0.17, 1.16, z + Math.cos(a) * 0.17], ry: a, k: [0.42, 0.62, 0.8], corte: 'trama', lod: 1 }); } }

    // ---- the columns: the hall's own (until they are there, turned: the base, the shaft, the bell with the pilaster's leaves on its four sides)
    const E0 = F.entablamentos[0], y2 = E0 ? E0.y1 + 0.03 : 9.2, y0 = y2 - 1.42, base = T('modelo', 'coluna-base'), cap = T('modelo', 'coluna-capitel');
    for (const c of F.colunas) { const k = c.r / 0.45 * 0.98, ty = Math.min(y0, c.y + c.h), cb = 0.42 * k, cc = 0.95 * k, l = perto(c.z, c.x), at = y => [c.x, y, c.z]; K.toma(c);
      if (base && !longe && !(colosso && l)) K.modelo('coluna-base', { p: at(c.y + 0.005), k, corte: 'trama', lod: l }); else { K.bloco([c.x - 0.58 * k, c.y, c.z - 0.58 * k, c.x + 0.58 * k, c.y + 0.13 * k, c.z + 0.58 * k], { tile: 'liso-fora', faces: 'xXzZY' }); K.torno((longe ? [[0.56, 0.13], [0.54, 0.24], [0.44, 0.42]] : [[0.54, 0.13], [0.575, 0.17], [0.57, 0.22], [0.51, 0.25], [0.46, 0.29], [0.47, 0.32], [0.51, 0.34], [0.50, 0.38], [0.44, 0.42]]).map(q => [q[0] * k, q[1] * k]), { p: at(c.y), tile: 'liso-fora', n: longe ? 12 : 24 }); }
      if (fuste) K.modelo('coluna-fuste', { p: at(c.y + cb), k: [k, ty - cc - c.y - cb, k], corte: 'trama', lod: l }); else { const h = ty - cc - c.y - cb; K.torno([[0.42 * k, 0], [0.42 * k, h * 0.35], [0.40 * k, h * 0.7], [0.36 * k, h - 0.05], [0.40 * k, h - 0.04], [0.40 * k, h]], { p: at(c.y + cb), tile: 'liso-fora', n: longe ? 12 : 28 }); }
      if (cap && !(longe && colosso)) K.modelo('coluna-capitel', { p: at(ty - cc), k, corte: 'trama', lod: l }); else { const y = ty - cc; K.torno([[0.36, 0], [0.37, 0.45], [0.46, 0.80]].map(q => [q[0] * k, q[1] * k]), { p: at(y), tile: 'liso-fora', n: longe ? 10 : 20 }); K.bloco([c.x - 0.50 * k, y + 0.82 * k, c.z - 0.50 * k, c.x + 0.50 * k, y + 0.95 * k, c.z + 0.50 * k], { trim: 'arquitrave-fora', base: 'liso-fora', faces: 'xXzZy' }); if (!longe) for (let i = 0; i < 4; i++) { const a = i * PI / 2; K.modelo('capitel-pilastra-fora', { p: [c.x + Math.sin(a) * 0.36 * k, y, c.z + Math.cos(a) * 0.36 * k], ry: a, k: [1.12 * k, 1.10 * k, k], corte: 'trama', lod: 1 }); } } }

    // ---- the entablature: three fasciae, the scroll, dentils, modillions, the gutter
    for (const E of F.entablamentos) { const z0 = E.z0, z1 = E.z1, a1 = y0 + 0.42, f1 = a1 + 0.50, c1 = f1 + 0.20, g1 = c1; K.bloco([E.x0, y0, z0, E.x1, a1, z1], { trim: 'arquitrave-fora', base: 'liso-fora', faces: 'xXzZy' }); K.bloco([E.x0 - 0.03, a1 - 0.03, z0 - 0.03, E.x1 + 0.03, a1 + 0.02, z1 + 0.03], { trim: 'arquitrave-fora', faces: 'xXzZyY', base: 'liso-fora', topo: 'liso-fora' }); K.bloco([E.x0, a1, z0 + 0.02, E.x1, f1, z1 - 0.02], { trim: 'friso-fora', faces: 'xXzZ' });
      const X0 = E.x0, X1 = E.x1, volta = y => [[X0, y, z1 - 0.02], [X1, y, z1 - 0.02], [X1, y, z0 + 0.02], [X0, y, z0 + 0.02]], h = y2 - c1; K.varre([[0, 0], [0.09, 0.01], [0.09, 0.09], [0.15, 0.10], [0.19, 0.20], [0, 0.20]], volta(f1), { trim: 'coroa-fora', fechado: true }); const s = 0.12; K.varre([[0.10, s], [0.46, s], [0.46, s + 0.05], [0.50, s + 0.06], [0.56, h - 0.02], [0.57, h + 0.02], [-0.06, h + 0.02]], volta(g1), { trim: 'sima-fora', fechado: true });
      if (longe && vasto) continue; const np = Math.round((X1 - X0) / 0.39), nl = Math.max(1, Math.round((z1 - z0) / 0.45)); const mod = (x, z, ry, l) => K.modelo('modilhao-fora', { p: [x, g1 - 0.055, z], ry, k: [1, 0.95, 0.98], corte: 'trama', lod: l }); for (let i = 0; i <= np; i++) { const x = X0 + 0.10 + (X1 - X0 - 0.2) * i / np; mod(x, z1 + 0.08, 0, longe || vasto ? 1 : 0); if (!longe) mod(x, z0 - 0.08, PI, 1); } if (!longe) for (let i = 0; i <= nl; i++) for (const g of [-1, 1]) mod(g > 0 ? X1 + 0.10 : X0 - 0.10, z0 + 0.1 + (z1 - z0 - 0.2) * i / nl, g * PI / 2, 1); }

    // ---- the pediment: the eagle in its wreath; on its head the quadriga, on the corners of the entablature the trophies
    const P = F.frontao; if (P) { telhado(F, K, Object.assign({}, P, { quatro: false }), { ov: 0.30, antefixas: false }); for (const q of F.empenas.filter(e => e.frontao || e.de === P.id)) { const f = q.n[1] > 0; if (f) K.modelo('timpano-fora', { p: [q.c[0], q.y, q.c[1] + 0.01], ry: 0, k: [q.w / 8.96, q.h / 2.0, 1], corte: 'trama', lod }); empena(F, K, q, { campo: f ? null : 'bloco-fora', sai: f ? 0.46 : 0.30, ov: 0.14 }); }
      const e = P.w ? P.w / 8.96 : (P.x1 - P.x0) / 8.96, q = 0.74 * Math.min(1.35, Math.max(1, e)), cx = (P.x0 + P.x1) / 2, zf = P.z1 + 0.20, yb = P.y1 - 0.62 * e, yt = P.y1 + 0.46, w = 1.42 * q / 0.74, zt = zf - 2.62 * q / 0.74 * 0.92, m = 0.06;
      // (its base: an attic block that sits on the gable's head and, behind it, on two great brackets over the court)
      K.bloco([cx - w, yb, zt, cx + w, yt - 0.18, zf - m], { tile: 'bloco-fora', base: 'liso-fora', faces: 'xXzZy' }); K.bloco([cx - w - m, yt - 0.20, zt - m, cx + w + m, yt, zf], { trim: 'sima-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' }); K.bloco([cx - w - 0.04, yb + 0.02, zt - 0.04, cx + w + 0.04, yb + 0.16, zf - m + 0.04], { trim: 'louro-fora', faces: 'xXzZ' });
      if (!longe) { for (const g of [-1, 1]) K.modelo('misula-fora', { p: [cx + g * (w - 0.35), yb - 0.74 * 1.5, P.z0 - 0.02], ry: PI, k: [1.4, 1.5, 2.6], corte: 'trama', lod: 1 }); }
      const sq = q, zc = zf - 0.20, dz = 1.18 * sq; [-1.5, -0.5, 0.5, 1.5].forEach((i, j) => K.modelo(j % 3 ? 'quadriga-cavalo-b' : 'quadriga-cavalo-a', { p: [cx + i * 0.64 * sq, yt, zc - dz + (j % 3 ? 0.10 : 0)], ry: i * 0.07, k: sq, corte: 'trama', lod: longe || j % 3 && vasto ? 1 : 0 })); K.modelo('quadriga-carro', { p: [cx, yt, zc - dz - 1.62 * sq], ry: 0, k: sq, corte: 'trama', lod }); K.modelo('estatua-vitoria-fora', { p: [cx, yt + 0.62 * sq, zc - dz - 1.64 * sq], ry: 0, k: sq * 1.10, corte: 'trama', lod });
      for (const E of F.entablamentos.slice(0, 1)) for (const g of [-1, 1]) { const x = g > 0 ? E.x1 - 0.62 : E.x0 + 0.62, z = (E.z0 + E.z1) / 2; K.bloco([x - 0.42, y2 + 0.01, z - 0.36, x + 0.42, y2 + 0.38, z + 0.36], { trim: 'louro-fora', topo: 'liso-fora', faces: 'xXzZY' }); K.modelo('trofeu-fora', { p: [x, y2 + 0.38, z], ry: g * 0.12, k: 1.0, corte: 'trama', lod }); } }

    // ---- the roofs: the wings run in under the great one's slope
    const M = F.telhados.find(t => t.ao === 'x'); for (const t of F.telhados) { if (t.ao === 'x' || !M) telhado(F, K, t, { ov: 0.62 }); else { const k = (M.y1 - M.y0) / ((M.z1 - M.z0) / 2 + M.ov), de = M.z1 + M.ov - (t.y1 - M.y0) / k - 0.15; telhado(F, K, t, { ov: 0.62, nasce: de, beira: M.z1 + 0.62 }); } }
    for (const q of F.empenas) { if (F.frontao && (q.frontao || q.de === F.frontao.id)) continue; empena(F, K, q, { campo: 'bloco-fora', sai: 0.40, ov: 0.3 }); }

    // ---- the great door: two leaves of bronze, the brackets under its cornice
    const dono = F.portais.reduce((a, p) => (!a || Math.abs(p.x) + Math.abs(p.z + 0.9) * 0.2 < Math.abs(a.x) + Math.abs(a.z + 0.9) * 0.2 ? p : a), null);
    for (const p of F.portais) { const w = p.w / 2, ry = Math.atan2(p.n ? p.n[0] : 0, p.n ? p.n[1] : 1), c = Math.cos(ry), s = Math.sin(ry), at = (u, d) => [p.x + c * u + s * d, p.z - s * u + c * d]; if (longe && p !== dono) { const [x, z] = at(0, 0.04); K.folhas.superficie({ tile: 'liso-fora', cor: '#5d4022', nu: 1, nv: 1, f: (u, v) => [x + c * (u - 0.5) * p.w, p.y + v * p.h, z - s * (u - 0.5) * p.w], uv: (u, v) => [u, v] }); continue; } K.fecha([p.x, p.y, p.z], ry, p.w, p.h, { lod: longe || p !== dono ? 1 : 0 });
      const k = faces.find(k => { const V = F.lados[k]; return Math.abs((p.x - V.o[0]) * V.n[0] + (p.z - V.o[1]) * V.n[1]) < 0.2 && Math.abs((p.x - V.o[0]) * V.u[0] + (p.z - V.o[1]) * V.u[1]) < V.len / 2; }), y = p.h + 0.42; if (k && y + 0.8 < yG) { const V = F.lados[k], u0 = (p.x - V.o[0]) * V.u[0] + (p.z - V.o[1]) * V.u[1], L = w + 0.72, li = (n, dy, h, q) => K.linha(n, Object.assign({ lados: [k], de: u0 - L - (q.mais_ || 0), ate: u0 + L + (q.mais_ || 0), y: y + dy, h }, q)); li('friso-fora', 0, 0.30, { sai: 0.10 }); li('coroa-fora', 0.30, 0.15, { sai: 0.18 }); li('sima-fora', 0.45, 0.28, { mais_: 0.12, perfil: longe ? undefined : [[0.10, 0, 0.004], [0.36, 0, 0.02], [0.36, 0.08, 0.31], [0.44, 0.24, 0.88], [0.44, 0.28, 0.99], [0, 0.28, 1]], sai: 0.4 }); }
      for (const g of [-1, 1]) { const [X, Z] = at(g * (w + 0.57), 0.02); K.modelo('misula-fora', { p: [X, p.y + p.h + 0.42 + 0.45 - 0.80, Z], ry, k: [1.0, 1.08, 1.15], corte: 'trama', lod: longe || p !== dono ? 1 : 0 }); } }

    // ---- the court: the fountain in two tiers with its lions and its pine cone, the cypresses in their jars
    for (const e of F.els) { const x = (e.x0 + e.x1) / 2, z = (e.z0 + e.z1) / 2, r = (e.x1 - e.x0) / 2, y = e.y0;
      if (e.k === 'bacia') { K.torno([[r + 0.16, 0], [r + 0.16, 0.08], [r + 0.10, 0.12], [r + 0.02, 0.16], [r + 0.02, 0.42], [r + 0.08, 0.48], [r + 0.13, 0.55], [r + 0.13, 0.63], [r - 0.12, 0.63], [r - 0.12, 0.50]], { p: [x, y, z], tile: 'liso-fora', n: longe ? 16 : 40 }); K.torno([[r + 0.028, 0.17], [r + 0.034, 0.42]], { p: [x, y, z], trim: 'friso-fora', n: longe ? 16 : 40 }); }
      else if (e.k === 'coluna' && r < 0.2 && e.y1 - e.y0 < 2) { K.toma(e); const m = { p: [x, y, z], tile: 'liso-fora', n: longe ? 14 : 30 }; K.torno([[0.34, 0], [0.34, 0.12], [0.24, 0.18], [0.17, 0.30], [0.20, 0.46], [0.24, 0.58], [0.16, 0.72], [0.14, 0.84], [0.22, 0.90], [0.52, 0.98], [0.74, 1.10], [0.80, 1.20], [0.77, 1.23], [0.66, 1.15], [0.10, 1.10]], m); K.torno([[0.12, 1.08], [0.09, 1.24], [0.15, 1.30], [0.08, 1.34], [0.07, 1.40]], m); K.torno([[0.07, 1.38], [0.15, 1.44], [0.19, 1.54], [0.17, 1.68], [0.10, 1.82], [0.02, 1.90]], Object.assign({}, m, { cor: '#b07a34', n: 12 }));
        if (!longe) for (let i = 0; i < 6; i++) { const a = i * PI / 3; K.modelo('carranca-fora', { p: [x + Math.sin(a) * 0.70, y + 0.98, z + Math.cos(a) * 0.70], ry: a, k: 0.62, corte: 'trama', lod: 1 }); K.modelo('palmeta-fora', { p: [x + Math.sin(a + 0.5) * 0.20, y + 0.40, z + Math.cos(a + 0.5) * 0.20], ry: a + 0.5, k: 0.5, corte: 'trama', lod: 1 }); } }
      else if (e.k === 'bola' && e.y1 - e.y0 > 3) { const y0 = F.quintal ? F.quintal.y : 1.5; K.torno([[r * 0.62, 0], [r * 0.62, 0.08], [r * 0.40, 0.14], [r * 0.38, 0.20], [r * 0.74, 0.34], [r * 0.94, 0.54], [r * 0.90, 0.64], [r * 1.04, 0.70], [r * 1.04, 0.76], [r * 0.82, 0.76], [r * 0.70, 0.64], [0.02, 0.62]], { p: [x, y0, z], tile: 'liso-fora', cor: PORFIRO, n: longe ? 12 : 28 }); } } // (a cypress — the world's, with its leaves —: the jar of porphyry it stands in)

    // ---- between the columns: the low walls, a roundel on the face of each
    for (const q of F.parapeitos) { K.bloco([q.x0, q.y0, q.z0, q.x1, q.y1 - 0.14, q.z1], { tile: 'liso-fora', faces: 'xXzZ' }); K.bloco([q.x0 - 0.03, q.y0, q.z0 - 0.05, q.x1 + 0.03, q.y0 + 0.16, q.z1 + 0.05], { trim: 'base-fora', topo: 'liso-fora', faces: 'xXzZY' }); K.bloco([q.x0 - 0.03, q.y1 - 0.15, q.z0 - 0.05, q.x1 + 0.03, q.y1, q.z1 + 0.05], { trim: 'louro-fora', topo: 'liso-fora', base: 'liso-fora', faces: 'xXzZYy' }); const x = (q.x0 + q.x1) / 2, w = q.x1 - q.x0; if (!longe && w > 0.9) K.modelo('clipeo-fora', { p: [x, q.y0 + 0.17, q.z1 + 0.005], ry: 0, k: 0.62, corte: 'trama', lod: 1 }); }
  }
  Sa.estilo('romano', { fora });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.romano = Object.assign(Sa.oficina.romano || {}, { telhado, empena }); // (the hipped roof of tiles and the raking cornice, for the people's other buildings)
})(window.G);
