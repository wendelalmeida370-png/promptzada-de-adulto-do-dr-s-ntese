'use strict';
// ============================================================
//  The Greek palace seen from the street — «o marfim e o mar»
//  (planos/vitrine.md §9): the recipe `fora` (js/fachada3d.js).
//  A tall flight between two couched lions; six Ionic columns —
//  the hall's own, taller —; over them the architrave in three
//  steps, the blue triglyphs with the carved metopes, the cornice,
//  the pediment where riders converge on a chariot, the gilded
//  palmettes on its corners; behind it the court, its bronze door,
//  the walls of drafted marble with a painted band under the eaves,
//  the roofs of fired tiles with their antefixes. The pieces: the
//  hall's (js/nobre-grego.js, -2) and the outside's own
//  (js/nobre-grego-3.js, made by arte/nobre/povos/grego_fora.py).
//  F.longe: the same things taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const PITCH = 0.42, TELHA = [1.68, 1.65]; // (a pan and its cover; the picture's metres: four of them, three courses)
  const AZUL = '#2a4f8c', BARRO = '#ffffff', BRONZE = '#6e4a22';
  // (a cover tile and its pan, across one pitch: where, how high)
  const ONDA = [[0, 0.008], [0.262, 0.008], [0.290, 0.062], [0.345, 0.098], [0.400, 0.062]];

  // one roof: two slopes of tiles to beyond the eaves, their edge, the ridge, a palmette at the end of a row
  function telhado(F, K, t, o) {
    o = o || {}; const x = t.ao === 'x', a0 = (x ? t.x0 : t.z0) - (o.ponta === undefined ? t.ov : o.ponta), a1 = (x ? t.x1 : t.z1) + (o.ponta === undefined ? t.ov : o.ponta), m = x ? (t.z0 + t.z1) / 2 : (t.x0 + t.x1) / 2, meia = (x ? t.z1 - t.z0 : t.x1 - t.x0) / 2, dy = t.y1 - t.y0, k = dy / meia;
    const de = o.de === undefined ? a0 : o.de, n = Math.max(2, Math.round((a1 - de) / PITCH)), p = (a1 - de) / n, ov = t.ov, Lm = Math.hypot(meia + ov, (meia + ov) * k), N = ONDA.length; const at = (l, y, d, s) => (x ? [l, y, m + s * d] : [m + s * d, y, l]);
    for (const s of [-1, 1]) {
      // (its way along so that the face looks up: the ridge's end first or last)
      const vai = x ? s > 0 : s < 0; const pos = u => { const w = (vai ? u : 1 - u) * n, i = Math.min(n - 1, Math.floor(w)), f = (w - i) * N, j = Math.min(N - 1, Math.floor(f)), A = ONDA[j], B = ONDA[j + 1] || [PITCH, ONDA[0][1]]; const g = f - j; return [de + (i + (A[0] + (B[0] - A[0]) * g) / PITCH) * p, A[1] + (B[1] - A[1]) * g]; };
      const f = (u, v) => { const [l, h] = F.longe ? [de + (vai ? u : 1 - u) * (a1 - de), 0.04] : pos(u), d = (meia + ov) * (1 - v); return at(l, t.y0 + dy - d * k + 0.035 + h, d, s); };
      const nu = F.longe ? 2 : n * N, nv = o.corta ? 4 : 1; K.superficie({ tile: 'telha', f, nu, nv, corte: 'trama', cor: BARRO, uv: (u, v) => [((F.longe ? de + (vai ? u : 1 - u) * (a1 - de) : pos(u)[0]) - de) / p * PITCH / TELHA[0], v * Lm / TELHA[1]], tem: o.corta ? (i, j) => { const q = f((i + 0.5) / nu, (j + 0.5) / nv); return !o.corta(q); } : null });
      // (the edge of the tiles: a hand thick)
      const e = at(0, 0, meia + ov, s), y = t.y0 - ov * k; const beira = (l0, l1) => K.trave(at(l0, y + 0.02, meia + ov - 0.02, s), at(l1, y + 0.02, meia + ov - 0.02, s), [0.05, 0.075], { tile: 'telha', cor: '#c98a70', corte: 'trama', pontas: 1 }); void e; beira(o.beira === undefined ? de : o.beira, a1);
      if (!F.longe && o.antefixas !== false) for (let i = 0; i < n; i += F.tipo === 'palacio_colossal' ? 10 : F.tipo !== 'palacio' ? 4 : n > 24 ? 3 : 2) { const l = de + (i + 0.345 / PITCH) * p; if (o.beira !== undefined && l < o.beira) continue; K.modelo('antefixa', { p: at(l, y + 0.015, meia + ov + 0.005, s), ry: x ? (s > 0 ? 0 : Math.PI) : (s > 0 ? Math.PI / 2 : -Math.PI / 2), k: 0.92, corte: 'trama', lod: 1 }); }
    }
    // (the ridge: a row of great covers)
    const c = Array.from({ length: F.longe ? 5 : 9 }, (_, i, L) => { const a = Math.PI * (1.08 - 1.16 * i / ((F.longe ? 5 : 9) - 1)); return [Math.cos(a) * 0.17, Math.sin(a) * 0.17]; }); K.varre(c, [at(o.cume === undefined ? de : o.cume, t.y1 + 0.03, 0, 1), at(a1 + 0.02, t.y1 + 0.03, 0, 1)], { tile: 'telha', cor: '#e8c9b8', corte: 'trama' });
  }

  // a gable: its field, its shield, the raking cornice, a gilded palmette on its head and at its two feet
  function empena(F, K, q, o) {
    const [nx, nz] = q.n, w = q.w / 2, k = q.h / w; const P = (u, y, d) => [q.c[0] + nz * u + nx * d, y, q.c[1] - nx * u + nz * d]; const ry = Math.atan2(nx, nz);
    if (o.campo) K.superficie({ tile: o.campo, corte: 'trama', cor: o.cor, nu: 2, nv: 1, f: (u, v) => { const a = (u - 0.5) * 2 * w; return P(a, q.y + v * Math.max(0.001, q.h - Math.abs(a) * k), 0.02); }, uv: (u, v) => { const a = (u - 0.5) * 2 * w; return [a / 3, v * Math.max(0.001, q.h - Math.abs(a) * k) / 1.5]; } });
    if (o.escudo && !(F.longe && F.tipo !== 'palacio')) K.modelo('escudo', { p: P(0, q.y + q.h * 0.40 - 0.75 * o.escudo, 0.05), ry, k: o.escudo, corte: 'trama', lod: 1 });
    // (the raking cornice: up one slope and down the other)
    const s = o.sai, h = o.alto, e = o.ov, per = [[0, -h], [s * 0.30, -h], [s * 0.34, -h * 0.72], [s * 0.86, -h * 0.60], [s * 0.90, -h * 0.30], [s, -0.02], [s, 0.05], [0, 0.05]];
    const y = u => q.y + q.h - Math.abs(u) * k + 0.02; const sobe = [P(-(w + e), y(w + e), 0), P(0, y(0), 0), P(w + e, y(w + e), 0)]; K.varre(per, sobe, { trim: 'gola', corte: 'trama' });
    if (o.palma && !(F.longe && (nz < 0 || (F.tipo === 'palacio_colossal' && !o.fino))) && K.tem('modelo', 'acroterio')) { const a = o.palma, z = s * 0.45, lod = F.longe || !o.fino ? 1 : 0; K.modelo('acroterio', { p: P(0, q.y + q.h + 0.03, z), ry, k: a, corte: 'trama', lod }); if (o.fino ? !F.longe || F.tipo === 'palacio' : !F.longe && F.tipo !== 'palacio_colossal') for (const g of [-1, 1]) K.modelo('acroterio', { p: P(g * (w + e - 0.32 * a), y(w + e - 0.32 * a) + 0.0, z), ry, k: a * 0.72, corte: 'trama', lod: 1 }); }
  }

  // (a place on a face: along it, its height from the face's foot, out from it)
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d];

  function fora(F, K) {
    const vasto = F.tipo !== 'palacio', colosso = F.tipo === 'palacio_colossal'; // (a greater palace has more of everything: each thing a little plainer)
    const H = F.H, longe = F.longe, lod = longe ? 1 : 0; const zF = Math.max(...F.colunas.map(c => c.z), -1e9), perto = (z, x) => (longe || z < zF - 1.2 || Math.abs(x || 0) > (vasto ? 2.4 : 4) ? 1 : 0); // (the finest pieces: the front row's middle)
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.cornijas); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); if (F.frontao) K.toma(F.frontao); for (const e of F.els) if (e.k === 'disco') K.toma(e); // (the form's gold disc: the sun is carved on the pediment)

    // ---- the podium: a plinth, one tall course, its crowning
    for (const k of F.podio) K.parede(k, { de: 0.22, ate: F.lados[k].h - 0.20, tile: 'ortostato', sai: 0.03 });
    { const h = (F.lados[F.podio[0]] || { h: 1.5 }).h; K.linha('rodape', { lados: F.podio, y: 0, perfil: 'rodape', sai: 0.10 }); if (!longe) K.linha('ovos', { lados: F.podio, y: h - 0.20, h: 0.18, perfil: vasto ? undefined : 'cornija', sai: 0.10 }); }

    // ---- the walls: base, orthostates, courses, the painted band, the crown
    const rica = k => k.startsWith('frente') || k.startsWith('patio'); const topo = H + 0.70; // (the eaves' block over the walls)
    for (const L of [F.corpo, F.patio]) { if (!L.length) continue; for (const k of L) { K.parede(k, { de: 0.22, ate: 1.32, tile: 'ortostato', sai: 0.06 }); K.parede(k, { de: 1.42, ate: H - 0.98, tile: 'bloco', sai: 0.025 }); }
      K.linha('rodape', { lados: L.filter(rica), y: 0, perfil: 'rodape', sai: 0.12 }); if (L.some(k => !rica(k))) K.linha('rodape', { lados: L.filter(k => !rica(k)), y: 0, perfil: vasto ? undefined : 'rodape', sai: 0.12 }); K.linha('moldura', { lados: L, y: 1.31, h: 0.14, sai: 0.10 }); K.linha('beiral', { lados: L, y: H - 1.0, h: 0.86, sai: 0.05 });
      K.linha('denticulo', { lados: L, y: H - 0.16, h: 0.32, sai: 0.16 }); K.linha('gola', { lados: L, y: H + 0.14, h: topo - H - 0.14, perfil: longe && colosso ? undefined : 'cornija', sai: 0.40 }); }
    const porta0 = V => V.vaos.some(v => v.tipo === 'porta');
    // (the pilasters: where the wall stands plain between its openings and at its corners)
    for (const k of [...F.corpo, ...F.patio]) { const V = F.lados[k], vs = V.vaos.filter(v => v.visto !== false || v.rua).sort((a, b) => a.u0 - b.u0), w = 0.56, alto = H - 1.0; const us = []; const livre = u => Math.abs(u) + w / 2 < V.len / 2 + 0.01 && V.vaos.every(v => u + w / 2 < v.u0 - 0.42 || u - w / 2 > v.u1 + 0.42);
      if (V.len < 3) continue; for (const s of [-1, 1]) us.push(s * (V.len / 2 - w / 2)); const cs = vs.map(v => (v.u0 + v.u1) / 2).filter((u, i, A) => !i || u - A[i - 1] > 0.8); for (let i = 0; i + 1 < cs.length; i++) { const d = cs[i + 1] - cs[i], m = Math.round(d / 3.4); if (d < 6) us.push((cs[i] + cs[i + 1]) / 2); else { for (let j = 1; j < m; j++) us.push(cs[i] + d * j / m + 0); // (a long plain stretch: its own rhythm, a shield of the sun between)
        if (!porta0(V) && !(longe && vasto)) for (let j = 1; j + 1 < m; j++) K.modelo('escudo', { p: ponto(V, cs[i] + d * (j + 0.5) / m, 4.2, 0.03), ry: Math.atan2(V.n[0], V.n[1]), k: 1.15, corte: 'trama', lod: 1 }); } }
      for (const u of us) { if (!livre(u) || (colosso && Math.abs(u) < V.len / 2 - w)) continue; const a = u - w / 2, b = u + w / 2; if ((longe && (vasto || !rica(k))) || (colosso && !k.startsWith('frente'))) continue; K.modelo('coluna-fuste', { p: ponto(V, u, 1.52, 0.01), ry: Math.atan2(V.n[0], V.n[1]), k: [0.80, alto - 0.34 - 1.52, 0.40], corte: 'olho', lod: 1 }); if (longe) continue; K.linha('moldura', { lados: [k], de: a - 0.03, ate: b + 0.03, y: 1.44, h: 0.16, sai: 0.18 }); if (!vasto) K.linha('ovos', { lados: [k], de: a - 0.04, ate: b + 0.04, y: alto - 0.36, h: 0.18, sai: 0.18 }); K.linha('meandro', { lados: [k], de: a - 0.02, ate: b + 0.02, y: alto - 0.19, h: 0.19, sai: 0.16 }); } }
    // (the openings: a frame of rosettes, over it a small cornice; under a window, its sill)
    for (const k of [...F.corpo, ...F.patio]) for (const v of F.lados[k].vaos) { if (v.pintada) K.toma(v); const some = longe && vasto && !rica(k); // (from afar the far sides of a great one are the bare opening)
      const porta = v.tipo === 'porta', grande = porta && v.u1 - v.u0 > 2, w = grande ? 0.40 : 0.24; { const sai = grande ? 0.16 : 0.11; if (!some && !(longe && colosso && !porta)) K.moldura(k, v, { trim: 'batente', w, sai, perfil: grande || (rica(k) && !longe && !vasto) ? undefined : longe || colosso ? [[sai, 0, 0.02], [sai, w, 0.99], [0, w, 1]] : [[0, -0.006, 0.004], [sai, 0, 0.02], [sai, w, 0.99], [0, w, 1]] }); }
      const y = v.y1 + w; if (y + 0.3 < H - 1.0 && (rica(k) || !(longe || colosso))) { K.linha('denticulo', { lados: [k], de: v.u0 - w, ate: v.u1 + w, y: y, h: grande ? 0.16 : 0.10, sai: 0.14 }); K.linha('gola', { lados: [k], de: v.u0 - w - 0.10, ate: v.u1 + w + 0.10, y: y + (grande ? 0.16 : 0.10), h: grande ? 0.34 : 0.22, perfil: grande || (rica(k) && !longe && !vasto) ? 'cornija' : undefined, sai: grande ? 0.30 : rica(k) ? 0.20 : 0.14 }); }
      const V = F.lados[k], u = (v.u0 + v.u1) / 2, h = v.y1 - v.y0;
      // (a court's opening that is only there with the inside drawn: till then its leaf, or the dark behind its lattice)
      if (v.visto === false && porta && (longe || vasto)) K.folhas.superficie({ tile: 'bloco', cor: '#5d4022', nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + (v.u1 - v.u0) * a, v.y0 + h * c, 0.03), uv: (a, c) => [a, c] });
      else if (v.visto === false && porta) K.fecha(ponto(V, u, v.y0, 0), Math.atan2(V.n[0], V.n[1]), v.u1 - v.u0, h, { lod: 1 });
      if (v.pintada && !porta) K.folhas.superficie({ tile: 'bloco', cor: '#1c1d24', nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + (v.u1 - v.u0) * a, v.y0 + h * c, 0.012), uv: (a, c) => [a, c] });
      if (v.tipo === 'janela' && !longe) { const d = v.pintada ? 0.035 : -0.05, q = { tile: 'bloco', cor: BRONZE }; // (a lattice of bronze in the reveal)
        for (const x of [-1 / 6, 1 / 6]) K.trave(ponto(V, u + x * (v.u1 - v.u0), v.y0, d), ponto(V, u + x * (v.u1 - v.u0), v.y1, d), [0.035, 0.035], q); for (let i = 1, n = colosso || (vasto && !rica(k)) ? 0 : Math.max(3, Math.round(h / (vasto ? 0.8 : 0.5))); i < n; i++) K.trave(ponto(V, v.u0, v.y0 + h * i / n, d), ponto(V, v.u1, v.y0 + h * i / n, d), [0.03, 0.03], q); }
      if (!porta && v.y0 > 0.5 && (rica(k) || !(longe || colosso))) K.linha('moldura', { lados: [k], de: v.u0 - w - 0.06, ate: v.u1 + w + 0.06, y: v.y0 - 0.17, h: 0.17, sai: 0.18 }); }

    // ---- the flight: its steps, and at its sides the lions on their pedestals
    degraus(F, K);
    if (F.escada) for (const s of [-1, 1]) { const e = F.escada, x = s > 0 ? e.x1 + 0.80 : e.x0 - 0.80, z0 = e.z0 + 0.02, z1 = e.z1 - 0.04, y = e.h, zm = (z0 + z1) / 2; const cx = (a, y0, y1, q) => K.bloco([x - 0.62 - a, y0, z0, x + 0.62 + a, y1, z1 + a], q);
      cx(0.07, 0.01, 0.20, { trim: 'rodape', topo: 'liso', faces: 'xXZY' }); cx(0, 0.20, y - 0.16, { tile: 'bloco', faces: 'xXZ' }); cx(0.08, y - 0.16, y + 0.02, { trim: 'moldura', topo: 'liso', faces: 'xXZYy' });
      if (K.tem('modelo', 'escudo')) K.modelo('escudo', { p: [x, 0.30, z1], ry: 0, k: 0.62, corte: 'trama', lod }); K.modelo('leao', { p: [x, y + 0.02, zm + 0.02], ry: -s * 0.10, corte: 'trama', lod }); }

    // ---- the fires of the door: a bowl of bronze on a fluted shaft, either side of the lions (the world lights them: K.fogo)
    if (F.escada && K.fogo) for (const s of [-1, 1]) { const e = F.escada, x = s > 0 ? e.x1 + 2.75 : e.x0 - 2.75, z = e.z0 + 0.85; K.torno([[0.52, 0], [0.52, 0.16], [0.44, 0.17], [0.44, 0.30], [0.34, 0.33], [0.37, 0.43], [0.27, 0.52]], { p: [x, 0.01, z], tile: 'liso', n: 20 });
      K.modelo('coluna-fuste', { p: [x, 0.52, z], k: [0.72, 1.12, 0.72], corte: 'trama', lod }); K.torno([[0.25, 0], [0.33, 0.06], [0.33, 0.12], [0.22, 0.15], [0.20, 0.22]], { p: [x, 1.64, z], tile: 'liso', n: 20 });
      K.torno([[0.13, 0], [0.30, 0.07], [0.44, 0.20], [0.50, 0.33], [0.56, 0.35], [0.56, 0.39], [0.49, 0.39], [0.40, 0.24], [0.02, 0.16]], { p: [x, 1.86, z], tile: 'liso', cor: bacia(F), n: 28 }); K.fogo([x, 2.22, z], { r: 0.42, alto: 0.85 });
      if (!longe) for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; K.modelo('antefixa', { p: [x + Math.sin(a) * 0.50, 2.02, z + Math.cos(a) * 0.50], ry: a, k: 0.72, corte: 'trama', lod: 1 }); } }

    // ---- the columns: the hall's own, a third larger
    const E0 = F.entablamentos[0], y2 = E0 ? E0.y1 : 9.2, y0 = y2 - 1.25, kc = 1.27; const cb = 0.45 * kc, cc = 0.75 * kc;
    for (const c of F.colunas) { const topoF = Math.min(y0, c.y + c.h), k = c.r / 0.45 * kc; if (longe || (colosso && perto(c.z, c.x))) K.torno((longe ? [[0.484, 0], [0.47, 0.16], [0.36, 0.45]] : [[0.484, 0], [0.484, 0.12], [0.43, 0.14], [0.46, 0.20], [0.38, 0.26], [0.42, 0.33], [0.40, 0.40], [0.34, 0.45]]).map(q => [q[0] * k, q[1] * k]), { p: [c.x, c.y + 0.005, c.z], tile: 'liso', n: longe ? 12 : 18 }); else K.modelo('coluna-base', { p: [c.x, c.y + 0.005, c.z], k, corte: 'trama', lod: perto(c.z, c.x) }); K.modelo('coluna-fuste', { p: [c.x, c.y + cb, c.z], k: [k, topoF - cc - c.y - cb, k], corte: 'trama', lod: perto(c.z, c.x) }); if (longe && colosso) { const y = topoF - cc; K.torno([[0.32, 0], [0.33, 0.45], [0.36, 0.60]].map(q => [q[0] * k, q[1] * k]), { p: [c.x, y, c.z], tile: 'liso', n: 12 }); K.bloco([c.x - 0.43 * k, y + 0.34 * k, c.z - 0.36 * k, c.x + 0.43 * k, y + 0.75 * k, c.z + 0.36 * k], { trim: 'gola', base: 'liso', faces: 'xXzZy' }); } else K.modelo('coluna-capitel', { p: [c.x, topoF - cc, c.z], k, corte: 'trama', lod: perto(c.z, c.x) }); K.toma(c); }

    // ---- the entablature: three steps, the triglyphs and the metopes, the cornice
    for (const E of F.entablamentos) { const xs = F.colunas.map(c => c.x).sort((a, b) => a - b), passo = xs.length > 1 ? (xs[1] - xs[0]) / 3 : 0.78, z0 = E.z0, z1 = E.z1, a1 = y0 + 0.45, f1 = a1 + 0.525;
      K.bloco([E.x0, y0, z0, E.x1, a1, z1], { trim: 'arquitrave', base: 'liso', faces: 'xXzZy' }); K.bloco([E.x0, a1, z0 + 0.02, E.x1, f1, z1 - 0.02], { tile: 'bloco', faces: 'xXzZ' });
      const cor = [[E.x0, f1, z1 - 0.02], [E.x1, f1, z1 - 0.02]], volta = [[E.x1, f1, z0 + 0.02], [E.x0, f1, z0 + 0.02]], h = y2 - f1, per = [[0, 0], [0.09, 0], [0.12, h * 0.22], [0.36, h * 0.34], [0.38, h * 0.62], [0.44, h * 0.92], [0.44, h + 0.02], [-0.02, h + 0.02]]; K.varre(per, cor, { trim: 'gola' }); K.varre(per, volta, { trim: 'gola' });
      const n0 = Math.round((xs[xs.length - 1] - xs[0]) / passo); let j = Math.floor(F.dado(5) * 8);
      for (const face of [1, -1]) { const z = face > 0 ? z1 - 0.02 : z0 + 0.02, ry = face > 0 ? 0 : Math.PI; for (let i = 0; i <= n0; i++) { const x = xs[0] + i * passo; K.modelo('triglifo', { p: [x, a1, z], ry, cor: AZUL, corte: 'trama', lod }); if (i < n0 && K.tem('modelo', 'metopa-1')) K.modelo('metopa-' + (j++ % 8 + 1), { p: [x + passo / 2, a1, z + face * 0.004], ry, k: [(passo - 0.33) / 0.45, 1, 1], corte: 'trama', lod: face < 0 ? 1 : perto(z1, x) }); } } }

    // ---- the pediment: the riders and the chariot on the sea's blue
    const P = F.frontao; if (P) { telhado(F, K, P, { ponta: 0.30, antefixas: false }); for (const q of F.empenas.filter(e => e.frontao || e.de === P.id)) { const f = q.n[1] > 0; if (f) K.modelo('timpano', { p: [q.c[0], q.y, q.c[1] + 0.01], ry: 0, k: [q.w / 8.96, q.h / 2.0, 1], corte: 'trama', lod }); empena(F, K, q, { campo: f ? null : 'bloco', escudo: f ? 0 : 0.72, sai: f ? 0.42 : 0.30, alto: 0.24, ov: 0.12, palma: f ? 1.05 : 0, fino: f }); } }

    // ---- the roofs, the lesser ones running into the great one's slope; their gables
    const M = F.telhados.find(t => t.ao === 'x'); const some = q => { if (!M) return false; const m = (M.z0 + M.z1) / 2, k = (M.y1 - M.y0) / ((M.z1 - M.z0) / 2); return q[2] < M.z1 + 0.2 && q[1] < M.y1 - Math.abs(q[2] - m) * k + 0.0; };
    for (const t of F.telhados) { if (t.ao === 'x' || !M) telhado(F, K, t); else { const m = (M.z1 - M.z0) / 2, k = (M.y1 - M.y0) / m; const de = M.z1 - (t.y1 - M.y0) / k - 0.1; telhado(F, K, t, { de, corta: some, beira: M.z1 + M.ov, cume: de }); } }
    for (const q of F.empenas) { if (F.frontao && (q.frontao || q.de === F.frontao.id)) continue; const T = F.telhados.find(t => t.id === q.de); if (T && M && T !== M && q.n[1] < 0) continue; const g = q.w > 8; empena(F, K, q, { campo: 'bloco', escudo: g ? 1.15 : 0.50, sai: 0.34, alto: 0.24, ov: T ? T.ov : 0.3, palma: g ? 1.0 : 0.72, perto: q.n[1] > 0 }); }

    // ---- the great door: two leaves of bronze, the consoles under its cornice
    const dono = F.portais.reduce((a, p) => (!a || Math.abs(p.x) + Math.abs(p.z + 0.9) * 0.2 < Math.abs(a.x) + Math.abs(a.z + 0.9) * 0.2 ? p : a), null);
    for (const p of F.portais) { const w = p.w / 2, ry = Math.atan2(p.n ? p.n[0] : 0, p.n ? p.n[1] : 1), c = Math.cos(ry), s = Math.sin(ry), at = (u, d) => [p.x + c * u + s * d, p.z - s * u + c * d]; if (longe && p !== dono) { const [x, z] = at(0, 0.04); K.folhas.superficie({ tile: 'bloco', cor: '#5d4022', nu: 1, nv: 1, f: (u, v) => [x + c * (u - 0.5) * p.w, p.y + v * p.h, z - s * (u - 0.5) * p.w], uv: (u, v) => [u, v] }); continue; } K.fecha([p.x, p.y, p.z], ry, p.w, p.h, { lod: longe || p !== dono ? 1 : 0 }); for (const g of [-1, 1]) { const [X, Z] = at(g * (w + 0.52), 0.14); K.modelo('console', { p: [X, p.y + p.h - 0.02, Z], ry, k: 1.0, corte: 'trama', lod: longe || p !== dono ? 1 : 0 }); } }

    // ---- the court: the fountain turned in marble round the form's water, the cypresses in their vases
    for (const e of F.els) { const x = (e.x0 + e.x1) / 2, z = (e.z0 + e.z1) / 2, r = (e.x1 - e.x0) / 2, y = e.y0;
      if (e.k === 'bacia') { K.torno([[r + 0.14, 0], [r + 0.14, 0.09], [r + 0.05, 0.16], [r + 0.02, 0.36], [r + 0.10, 0.47], [r + 0.13, 0.53], [r + 0.13, 0.62], [r - 0.12, 0.62], [r - 0.12, 0.50]], { p: [x, y, z], tile: 'liso', n: 40 }); K.torno([[r + 0.026, 0.17], [r + 0.030, 0.36]], { p: [x, y, z], trim: 'meandro', n: 40 }); }
      else if (e.k === 'coluna' && r < 0.2 && e.y1 - e.y0 < 2) { K.toma(e); K.torno([[0.25, 0], [0.25, 0.60], [0.21, 0.66], [0.13, 0.74], [0.09, 0.90], [0.10, 1.02], [0.17, 1.10], [0.20, 1.13], [0.15, 1.17], [0.30, 1.22], [0.46, 1.33], [0.50, 1.42], [0.47, 1.44], [0.40, 1.37], [0.02, 1.33]], { p: [x, y, z], tile: 'liso', n: 28 }); for (const g of [0, 1, 2, 3]) if (!longe) K.modelo('antefixa', { p: [x + Math.sin(g * Math.PI / 2) * 0.10, y + 1.30, z + Math.cos(g * Math.PI / 2) * 0.10], ry: g * Math.PI / 2, k: 1.1, corte: 'trama', lod: 1 }); }
      else if (e.k === 'bola' && e.y1 - e.y0 > 3) { const y0 = F.quintal ? F.quintal.y : 1.5; // (a cypress — the world's, with its leaves —: the jar of clay it stands in)
        K.torno([[r * 0.50, 0], [r * 0.52, 0.06], [r * 0.46, 0.10], [r * 0.80, 0.34], [r * 0.90, 0.52], [r * 0.80, 0.60], [r * 0.95, 0.64], [r * 0.95, 0.70], [r * 0.78, 0.70], [r * 0.70, 0.62], [0.02, 0.62]], { p: [x, y0, z], tile: 'liso', cor: '#c9805c', n: 24 }); } }

    // ---- between the columns: the low walls
    for (const q of F.parapeitos) parapeito(F, K, q);
  }
  // a flight: on each riser the strip at its own height — from the tread below to its own —, the block behind plain; no strip drawn out down to the ground
  function degraus(F, K) {
    for (const d of F.degraus) { let y0 = 0.01; for (const o of F.degraus) if (o.y < d.y - 0.01 && o.y + 0.012 > y0) y0 = o.y + 0.012;
      K.bloco([d.x0, y0, d.z0 - 0.025, d.x1, d.y + 0.012, d.z1], { trim: 'degrau', topo: 'liso', faces: 'ZY' }); K.bloco([d.x0, 0.01, d.z0 - 0.025, d.x1, d.y + 0.012, d.z1], { tile: 'liso', faces: 'xX' }); }
  }
  // a low wall between two columns: a foot, a slab of marble let in, a hand of meander under the coping, a small sun in the middle
  function parapeito(F, K, q) {
    const x = q.x1 - q.x0 > q.z1 - q.z0, m = x ? (q.z0 + q.z1) / 2 : (q.x0 + q.x1) / 2, e = (x ? q.z1 - q.z0 : q.x1 - q.x0) / 2, a0 = x ? q.x0 : q.z0, a1 = x ? q.x1 : q.z1, at = (y0, y1, h, o) => K.bloco(x ? [a0, y0, m - h, a1, y1, m + h] : [m - h, y0, a0, m + h, y1, a1], o), f = x ? 'zZ' : 'xX';
    if (F.longe) { at(q.y0, q.y1, e - 0.02, { tile: 'liso', topo: 'liso' }); return; }
    at(q.y0, q.y0 + 0.15, e, { trim: 'rodape', topo: 'liso', faces: f + 'Y' }); at(q.y0 + 0.15, q.y1 - 0.34, e - 0.05, { tile: 'ortostato', faces: f }); at(q.y1 - 0.34, q.y1 - 0.12, e - 0.025, { trim: 'meandro', base: 'liso', faces: f + 'y' }); at(q.y1 - 0.12, q.y1, e + 0.02, { trim: 'moldura', topo: 'liso', base: 'liso', faces: f + 'Yy' });
    const d = Math.min(0.40, (q.y1 - q.y0 - 0.49) * 0.9); if (d > 0.2 && a1 - a0 > 0.8 && K.tem('modelo', 'escudo')) for (const s of [-1, 1]) { const c = (a0 + a1) / 2, h = m + s * (e - 0.05); K.modelo('escudo', { p: x ? [c, q.y0 + 0.17, h] : [h, q.y0 + 0.17, c], ry: x ? (s > 0 ? 0 : Math.PI) : s * Math.PI / 2, k: [d / 1.47, d / 1.47, 0.34], corte: 'trama', lod: 1 }); }
  }
  // (a bowl of bronze where the people has it, of its red clay where not)
  const bacia = F => (F.tem('bronze') || F.tem('ouro') ? BRONZE : '#b9694a');
  Sa.estilo('grego', { fora });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.grego = Object.assign(Sa.oficina.grego || {}, { telhado, empena, degraus, bacia }); // (the roof of fired tiles and the painted gable, for the people's other buildings: js/sala-grego-saber.js)
})(window.G);
