'use strict';
// ============================================================
//  The Norse palace seen from the street — «a floresta entalhada»
//  (planos/vitrine.md §9): the recipe `fora` (js/fachada3d.js).
//  A hall of upright staves on a footing of boulders, held between
//  round posts wound with plait and by raking shores; the painted
//  shields in a row under a carved frieze of beasts; steep roofs of
//  shingles laid course by course, two of each ridge's red, their
//  serpents' comb along the ridge, the barge boards crossed into
//  dragons' heads over gables carved with two beasts at the tree; the
//  lantern over all. Before it the yard's stockade and its gate:
//  two dragon posts, a carved board either side as deep as a hand,
//  the leaves with their iron, two picture stones, the fires. In the
//  yard the well under its own roof, the stones, the racks. The pieces:
//  js/nobre-nordico-3.js (made by arte/nobre/povos/nordico_fora.py).
//  F.longe: the same things taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const CARV = '#80553a', PINHO = '#ab7746', VERM = '#9c3827', FERRO = '#2f2d2c', OURO = '#c9983f', PEDRA = '#77736c', AMAR = '#cf9a36';
  // (outdoors under the northern sky the front stands half the day in its own shade: the woods a step paler than their pictures)
  const PALIDA = [1.9, 1.95, 2.05], CLARA = [1.45, 1.45, 1.45];
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d];
  const mais = (a, ...q) => { const r = a.slice(); for (const [v, k] of q) for (let i = 0; i < 3; i++) r[i] += v[i] * k; return r; };
  const cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const T = n => G.Nobre3D.trim('nordico', n), sec = (n, r) => Array.from({ length: n + 1 }, (_, i) => [Math.cos(i / n * Math.PI * 2) * r, Math.sin(i / n * Math.PI * 2) * r]);
  const NUCA = 0.50; // (from the middle of the dragon's plank to the middle of its neck)
  const FAIXA = 0.32; // (a course of shingles, laid on the slope)

  // a board: from p along the unit d for L, its width w the way of l, its thickness e out along d × l; its face a strip (trim) or timber
  function tabua(K, p, d, l, L, w, e, q) {
    const n = cruz(d, l), P = (s, t, o) => mais(p, [d, s], [l, t], [n, o]), t = q.trim && T(q.trim), v = (a, k) => t.v[0] + (t.v[1] - t.v[0]) * (0.004 + 0.992 * k), len = t ? t.len * w / t.h : 1; const o = { nu: 1, nv: 1, corte: q.corte || 'trama', cor: q.cor };
    K.superficie(Object.assign({}, o, t ? { trim: q.trim, cor: q.tinta || CLARA, uv: (a, k) => [((q.s0 || 0) + a * L) / len, v(0, k)] } : { tile: 'liso-fora', uv: (a, k) => [a * L / 1.6, k * w / 0.4] }, { f: (a, k) => P(a * L, k * w, e) }));
    const m = Object.assign({}, o, { tile: 'liso-fora', cor: q.cor || CARV }); K.superficie(Object.assign({}, m, { f: (a, k) => P(a * L, 0, k * e), uv: (a, k) => [a * L / 1.6, k * 0.2] })); K.superficie(Object.assign({}, m, { f: (a, k) => P(a * L, w, e - k * e), uv: (a, k) => [a * L / 1.6, k * 0.2] }));
    if (q.costas) K.superficie(Object.assign({}, m, { f: (a, k) => P(L - a * L, k * w, 0), uv: (a, k) => [a * L / 1.6, k * w / 0.4] })); if (q.pontas) { K.superficie(Object.assign({}, m, { f: (a, k) => P(L, k * w, e - a * e), uv: (a, k) => [a * 0.1, k * 0.3] })); K.superficie(Object.assign({}, m, { f: (a, k) => P(0, k * w, a * e), uv: (a, k) => [a * 0.1, k * 0.3] })); }
  }
  // a round post from a to b: its grain along it — or a strip wound along it, `voltas` of them side by side
  function poste(K, a, b, r, q) {
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], L = Math.hypot(...d), t = d.map(c => c / L); let x = cruz(Math.abs(t[1]) > 0.95 ? [0, 0, 1] : [0, 1, 0], t); const lx = Math.hypot(...x); x = x.map(c => c / lx); const z = cruz(t, x), r1 = q.r1 === undefined ? r : q.r1; const f = (g0, g1) => (u, v) => { const g = g0 + (g1 - g0) * v, R = r + (r1 - r) * u; return mais(a, [t, L * u], [x, Math.cos(g) * R], [z, Math.sin(g) * R]); };
    const o = { nu: 1, corte: q.corte || 'trama', cor: q.cor, vira: false }; const S = q.trim && T(q.trim), n = q.n || 10, k = S ? q.voltas || 4 : 1; for (let i = 0; i < k; i++) { const w = Math.PI * 2 * r / k; K.superficie(Object.assign({}, o, { nv: Math.max(2, Math.round(n / k)), f: f(-Math.PI * 2 * i / k, -Math.PI * 2 * (i + 1) / k) }, S ? { trim: q.trim, cor: CLARA, uv: (u, v) => [u * L / (S.len * w / S.h) + i * 0.13, S.v[0] + (S.v[1] - S.v[0]) * (0.004 + 0.992 * v)] } : { tile: 'liso-fora', uv: (u, v) => [u * L / 1.6, v * w / 0.4] })); }
  }

  // one slope of a roof: o its eave's start, da along it, up the way up the slope (da × up looks out), L its length; partes [{ a0(t), a1(t), t0, t1 }]
  // what of it there is; every course a step of its own, two of them red; k: how much of a step
  function agua(F, K, q) {
    const n = cruz(q.da, q.up), at = (a, t, d) => mais(q.o, [q.da, a], [q.up, t], [n, d]), g = F.longe ? 4 : 1, passo = FAIXA * g, N = Math.ceil(q.L / passo - 1e-6), fora = q.grosso === undefined ? 0.055 : q.grosso;
    for (let j = 0; j < N; j++) { const y0 = j * passo, y1 = Math.min(q.L, y0 + passo), r = q.verm ? q.verm(y0 / q.L, j) : 0, cor = r ? [1.12, 0.44, 0.30] : q.cor || (F.longe ? null : [0.94 + 0.12 * F.dado(300 + j), 0.96, 0.94]);
      for (const p of q.partes) { const t0 = Math.max(y0, p.t0), t1 = Math.min(y1, p.t1); if (t1 - t0 < 0.02) continue; const A = t => p.a0(t), B = t => p.a1(t); if (B(t0) - A(t0) < 0.02 && B(t1) - A(t1) < 0.02) continue; const s = t => (F.longe ? 0.03 : fora + (0.006 - fora) * (t - y0) / passo);
        const f = (u, v) => { const t = t0 + (t1 - t0) * v, a = A(t), b = Math.max(a, B(t)); return at(a + (b - a) * u, t, s(t)); }; const X = (u, t) => { const a = A(t), b = Math.max(a, B(t)); return a + (b - a) * u; };
        K.superficie({ tile: 'telha-fora', cor, corte: 'olho', nu: 1, nv: 1, f, uv: (u, v) => { const t = t0 + (t1 - t0) * v; return [X(u, t) / 1.6 + (j * 7 % 5) * 0.21, t / 1.6]; } });
        if (!F.longe && t0 === y0) K.superficie({ tile: 'telha-fora', cor: cor && cor.map(c => c * 0.55), corte: 'olho', nu: 1, nv: 1, f: (u, v) => at(X(u, t0), t0, v * fora), uv: (u, v) => [X(u, t0) / 1.6 + (j * 7 % 5) * 0.21, (j + 0.30 + v * 0.12) / 5] }); } }
    // (under the eave: its boards, the rafters' tails)
    if (q.beiral) for (const p of q.partes) { if (p.t0 > 0.01) continue; const h = q.beiral, a = p.a0(0), b = p.a1(0); K.superficie({ tile: 'liso-fora', cor: CARV, corte: 'olho', nu: 1, nv: 1, f: (u, v) => at(b + (a - b) * u, h * v, -0.07), uv: (u, v) => [u * (b - a) / 1.6, v * h / 0.4] }); K.superficie({ tile: 'liso-fora', cor: PINHO, corte: 'olho', nu: 1, nv: 1, f: (u, v) => at(a + (b - a) * u, 0, -0.10 + 0.105 * v), uv: (u, v) => [u * (b - a) / 1.6, v * 0.25] });
      if (!F.longe) { const m = Math.max(1, Math.round((b - a) / 0.85)); for (let i = 0; i <= m; i++) { const c = a + 0.12 + (b - a - 0.24) * i / m; K.trave(at(c, 0.05, -0.15), at(c, h, -0.15), [0.11, 0.15], { tile: 'liso-fora', cor: PINHO, cima: n, pontas: true, corte: 'olho' }); } } }
  }

  // a gabled roof: c0..c1 along its ridge, m half its width at the wall's head y0, h its height, ov its eave
  function telhado(F, K, t, q) {
    const x = t.ao === 'x', c = x ? (t.z0 + t.z1) / 2 : (t.x0 + t.x1) / 2, m = (x ? t.z1 - t.z0 : t.x1 - t.x0) / 2, h = t.y1 - t.y0, k = h / m, ov = t.ov, R = Math.hypot(1, k), L = (m + ov) * R, tw = ov * R; const P = (a, y, d) => (x ? [a, y, c + d] : [c + d, y, a]);
    for (const s of [-1, 1]) { const da = x ? [s, 0, 0] : [0, 0, -s], up = x ? [0, k / R, -s / R] : [-s / R, k / R, 0], g = x ? s : -s; const o = P(0, t.y0 - ov * k, s * (m + ov)); // (a along da: the ridge's own coordinate times g)
      const partes = q.partes(s, { L, tw, R, k, m, ov, y: tt => t.y0 - ov * k + tt * k / R }).map(p => (g > 0 ? p : { t0: p.t0, t1: p.t1, a0: tt => -p.a1(tt), a1: tt => -p.a0(tt) })); agua(F, K, { o, da, up, L, partes, beiral: q.beiral === undefined ? tw : q.beiral, verm: q.verm, grosso: q.grosso, cor: q.cor }); }
    return { x, c, m, h, k, R, ov, P };
  }

  // a gable: its staves, the two beasts at the tree, the tie beam, the barge boards crossed into dragons
  function empena(F, K, p, q) { // p { at(u, y, d), n, m, h, y0 }: the middle of its foot, u to the right of who looks at it, d out
    const { at, m, h, y0 } = p, k = h / m, R = Math.hypot(1, k), n = p.n, longe = F.longe, lod = longe || q.lod ? 1 : 0; const dir = (u, y) => { const a = at(0, 0, 0), b = at(u, y, 0); return [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; };
    if (!q.vazio) K.superficie({ tile: 'prancha-fora', cor: PALIDA, corte: 'olho', nu: 2, nv: 1, f: (u, v) => { const w = m * (1 - v); return at(-w + 2 * w * u, y0 + h * v, 0.03); }, uv: (u, v) => [(-m * (1 - v) + 2 * m * (1 - v) * u) / 1.8, h * v / 1.8] });
    // (the carving fills the triangle between the boards)
    const kw = q.kw || (2 * m * 0.86) / 4.5, kh = q.kh || h * 0.80 / 3.3; if (!q.liso) K.modelo('empena-fora', { p: at(0, y0 + (q.sobe === undefined ? h * 0.055 : q.sobe), q.sai || 0.05), ry: Math.atan2(n[0], n[2]), k: [kw, kh, Math.min(1.8, Math.max(1, (kw + kh) / 2 * 1.25))], corte: 'olho', lod });
    if (!q.semviga) tabua(K, at(-m - 0.05, y0 - 0.16, 0.0), dir(1, 0), [0, 1, 0], 2 * m + 0.1, 0.34, 0.16, { trim: 'viga-fora', corte: 'olho' });
    // (the barge boards, one a hand before the other, to the crossing and past it)
    const w = q.larg || 0.40, ov = q.ov, fora = q.ov2 === undefined ? 0.42 : q.ov2, L = (m + ov) * R + (q.passa || 0), cr = q.dragao || 0.8;
    // (the boards under the verge, from the gable to the barge boards)
    if (fora > 0.1) for (const s of [-1, 1]) { const M = (m + ov) * R, e = t => at(s * (m + ov) * (1 - t), y0 - ov * k + (h + ov * k) * t - 0.10, 0), A = e(0), B = e(1); K.superficie({ tile: 'liso-fora', cor: PINHO, corte: 'olho', nu: 1, nv: 1, vira: s > 0, f: (u, v) => [A[0] + (B[0] - A[0]) * u + n[0] * fora * v, A[1] + (B[1] - A[1]) * u, A[2] + (B[2] - A[2]) * u + n[2] * fora * v], uv: (u, v) => [u * M / 1.6, v * fora / 0.4] }); }
    for (const s of [-1, 1]) { const d = dir(-s / R, k / R), l = dir(s * k / R, 1 / R), o = at(s * (m + ov), y0 - ov * k, fora - (s > 0 ? 0.0 : 0.06)); const b = mais(o, [l, -w + 0.10]); // (l: out of the roof, up)
      if (s > 0) { const e = mais(b, [d, L]); tabua(K, e, d.map(c => -c), l, L, w, 0.055, { trim: 'viga-fora', costas: true, pontas: true }); } else tabua(K, b, d, l, L, w, 0.055, { trim: 'viga-fora', costas: true, pontas: true });
      if (q.dragao) { const t = mais(o, [d, L - 0.16 * cr], [l, 0.10 - w / 2 - NUCA * cr], [n, s > 0 ? 0.03 : 0.0]), e = [n[0] * 1, n[1], n[2] * 1]; K.modelo('dragao-fora', { m: K.posto(mais(t, [l, 0]), { z: s > 0 ? e.map(c => -c) : e, y: d, k: [cr, cr, cr * 1.1] }), corte: 'trama', lod: q.dlod === undefined ? lod : q.dlod }); } }
  }

  // the comb along a ridge from a to b
  function crista(F, K, a, b, k, lod) { const L = Math.hypot(b[0] - a[0], b[2] - a[2]), n = Math.max(1, Math.round(L / (1.3 * k * (F.longe ? 2 : 1)))), kx = L / n / 1.3, ry = Math.atan2(-(b[2] - a[2]), b[0] - a[0]); poste(K, [a[0], a[1] + 0.02, a[2]], [b[0], b[1] + 0.02, b[2]], 0.13, { cor: CARV, n: F.longe ? 6 : 8, corte: 'olho' }); for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; K.modelo('crista-fora', { p: [a[0] + (b[0] - a[0]) * t, a[1] + 0.08, a[2] + (b[2] - a[2]) * t], ry, k: [kx, k, 1], corte: 'trama', lod }); } }

  // a bowl of iron on a post of its own, wound with plait, that burns by the door at night
  function fogo(F, K, x, y, z, h) {
    const n = F.longe ? 8 : 18; K.torno([[0.40, 0], [0.40, 0.10], [0.34, 0.16], [0.24, 0.20]], { p: [x, y, z], tile: 'base-fora', cor: CLARA, n }); poste(K, [x, y + 0.14, z], [x, y + h - 0.22, z], 0.17, { trim: 'batente-fora', voltas: 4, n: F.longe ? 8 : 16 });
    for (const t of [0.24, h - 0.30]) K.torno([[0.17, 0], [0.215, 0.02], [0.215, 0.09], [0.17, 0.11]], { p: [x, y + t, z], tile: 'liso-fora', cor: FERRO, n }); K.torno([[0.06, 0], [0.22, 0.03], [0.36, 0.13], [0.42, 0.26], [0.46, 0.27], [0.46, 0.32], [0.40, 0.32], [0.33, 0.20], [0.02, 0.12]], { p: [x, y + h - 0.24, z], tile: 'liso-fora', cor: FERRO, n });
    if (!F.longe) for (let i = 0; i < 4; i++) { const a = Math.PI / 4 + i * Math.PI / 2, c = Math.cos(a), s = Math.sin(a); K.varre(sec(5, 0.022), [[x + c * 0.20, y + h - 0.42, z + s * 0.20], [x + c * 0.40, y + h - 0.22, z + s * 0.40], [x + c * 0.50, y + h + 0.02, z + s * 0.50], [x + c * 0.46, y + h + 0.16, z + s * 0.46], [x + c * 0.40, y + h + 0.13, z + s * 0.40]], { tile: 'liso-fora', cor: FERRO }); }
    if (K.fogo) K.fogo([x, y + h + 0.05, z], { r: 0.34, alto: 0.95 });
  }

  function fora(F, K0) {
    const K = Object.assign(Object.create(K0), { modelo: (n, q) => K0.modelo(n, q.cor || n.startsWith('escudo') ? q : Object.assign({ cor: CLARA }, q)), linha: (n, q) => K0.linha(n, Object.assign({ cor: CLARA }, q)), moldura: (k, v, q) => K0.moldura(k, v, Object.assign({ cor: CLARA }, q)) });
    const longe = F.longe, lod = longe ? 1 : 0, vasto = F.tipo !== 'palacio', colosso = F.tipo === 'palacio_colossal', H = F.H, luxo = longe ? 0 : vasto ? 1 : 2; const Hp = F.lados[F.podio[0]].h;
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.cornijas); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); if (F.frontao) K.toma(F.frontao);
    const portao = F.portais.find(p => p.rua) || null, els = F.els, lan = els.filter(q => q.e.lanterna); let nesc = 0; const escudo = (p, ry, k, l) => { if (F.longe && vasto) return; K.modelo('escudo-fora-' + (1 + (nesc++ % 4)), { p, ry, k, corte: 'trama', lod: l === undefined ? lod : l }); };

    // ---- the footing of boulders, its sill
    for (const k of F.podio) { K.parede(k, { de: 0, ate: Hp - 0.06, tile: 'base-fora', cor: CLARA, sai: 0.06 }); K.linha('cordao-fora', { lados: [k], y: Hp - 0.10, h: 0.12, sai: 0.10 }); }
    for (const d of F.degraus) { K.bloco([d.x0, 0.0, d.z0 - 0.02, d.x1, d.y - 0.05, d.z1 - 0.03], { tile: 'base-fora', cor: CLARA, faces: 'xXZ' }); K.bloco([d.x0 - 0.04, d.y - 0.06, d.z0 - 0.02, d.x1 + 0.04, d.y + 0.012, d.z1 + 0.02], { tile: 'liso-fora', cor: '#a49c8e', faces: 'xXZY' }); }

    // ---- the walls: the sill beam, the staves, the frieze of beasts under the eaves
    const tabuas = F.portais.filter(p => p !== portao && p.w >= 1.6); // (the hall's door keeps the wall either side of it for its carved boards)
    for (const L of [F.corpo, F.patio]) { if (!L.length) continue; for (const k of L) K.parede(k, { de: 0.30, ate: H - 0.42, tile: 'prancha-fora', cor: PALIDA, sai: 0.04 }); K.linha('viga-fora', { lados: L, y: 0, h: 0.34, perfil: [[0, 0], [0.13, 0], [0.13, 0.30], [0.10, 0.34], [0, 0.34]] }); const lisos = L.filter(k => !tabuas.some(p => { const V = F.lados[k], n = p.n || [0, 1]; return n[0] * V.n[0] + n[1] * V.n[1] > 0.9 && Math.abs((p.x - V.o[0]) * V.n[0] + (p.z - V.o[1]) * V.n[1]) < 0.6; })); if (!longe && lisos.length) K.linha('cordao-fora', { lados: lisos, y: 1.12, h: 0.16, perfil: [[0, 0], [0.09, 0.01], [0.10, 0.08], [0.09, 0.15], [0, 0.16]] }); K.linha('entalhe-fora', { lados: L, y: H - 0.50, h: 0.46, sai: 0.09 }); K.linha('cordao-fora', { lados: L, y: H - 0.06, h: 0.13, perfil: [[0, 0], [0.13, 0.01], [0.15, 0.06], [0.13, 0.12], [0, 0.13]] }); if (!longe) K.linha('cordao-fora', { lados: L, y: H - 0.60, h: 0.10, perfil: [[0, 0], [0.07, 0.02], [0.07, 0.08], [0, 0.10]] }); }
    const livre = (V, u, r, ya, yb) => !tabuas.some(p => { const n = p.n || [0, 1], dx = p.x - V.o[0], dz = p.z - V.o[1]; return n[0] * V.n[0] + n[1] * V.n[1] > 0.9 && Math.abs(dx * V.n[0] + dz * V.n[1]) < 0.6 && Math.abs(dx * V.u[0] + dz * V.u[1] - u) < p.w / 2 + 1.95 + r; }) && !V.vaos.some(v => v.u1 + r > u && v.u0 - r < u && v.y1 > ya && v.y0 < yb);
    for (const k of [...F.corpo, ...F.patio]) { const V = F.lados[k], ry = Math.atan2(V.n[0], V.n[1]), M = V.len / 2, patio = F.patio.includes(k), frente = V.n[1] > 0;
      // (the corner posts, wound with plait, a collar at their head)
      if (V.cantos[1] === -1) { const p = ponto(V, M, 0, 0.0), r = 0.24, a = [p[0] - V.u[0] * 0.06 - V.n[0] * 0.06, p[1], p[2] - V.u[1] * 0.06 - V.n[1] * 0.06]; if (longe) poste(K, a, [a[0], a[1] + H, a[2]], r, { trim: 'batente-fora', voltas: 4, n: 8 }); else { poste(K, a, [a[0], a[1] + H, a[2]], r, { trim: 'batente-fora', voltas: 5, n: 20 }); for (const y of [0.32, 1.9, H - 0.70]) K.torno([[r, 0], [r + 0.05, 0.03], [r + 0.05, 0.11], [r, 0.14]], { p: [a[0], a[1] + y, a[2]], tile: 'liso-fora', cor: y > 1 && y < 2 ? OURO : FERRO, n: 20 }); K.torno([[r + 0.10, 0], [r + 0.10, 0.10], [r, 0.28]], { p: a, tile: 'base-fora', cor: CLARA, n: 16 }); } }
      // (the half posts between, and on the outer sides the shores that lean on them)
      const n = Math.max(1, Math.round(V.len / 2.5)), pes = []; if (V.len > 5.8) for (let i = 1; i < n; i++) { let u = -M + V.len * i / n; for (const d of [0, 0.3, -0.3, 0.6, -0.6, 0.9, -0.9]) if (livre(V, u + d, 0.42, -1, 9)) { u += d; break; } if (!livre(V, u, 0.30, -1, 9)) continue; if (!longe) pes.push(u); if (longe && (patio || vasto)) continue;
        poste(K, ponto(V, u, 0.32, 0.03), ponto(V, u, H - 0.58, 0.03), 0.13, { cor: CARV, n: longe ? 6 : 10, corte: 'olho' }); if (!longe) for (const y of [1.25, 2.6]) K.torno([[0.13, 0], [0.165, 0.02], [0.165, 0.07], [0.13, 0.09]], { p: ponto(V, u, y, 0.03), tile: 'liso-fora', cor: VERM, n: 10, corte: 'olho' });
        if (!patio && !frente && k !== 'frente' && i % 2) { const a = ponto(V, u, -Hp + 0.02, 0.72), b = ponto(V, u, H - 0.72, 0.14); K.trave(a, b, [0.20, 0.24], { tile: 'liso-fora', cor: PINHO, cima: [V.n[0], 0, V.n[1]], pontas: true, corte: 'trama' }); if (!longe) { const c = ponto(V, u, -Hp, 0.72); K.torno([[0.24, 0], [0.24, 0.12], [0.16, 0.20]], { p: c, tile: 'base-fora', cor: CLARA, n: 9 }); } } }
      // (the shields, side by side under the frieze, wherever no window is)
      const y = H - 1.08, us = [], nos = [-M + 0.22, ...pes, M - 0.22]; for (let j = 0; j + 1 < nos.length; j++) { const w = nos[j + 1] - nos[j] - 0.26, m = Math.floor(w / 0.94); for (let i = 0; i < m; i++) us.push((nos[j] + nos[j + 1]) / 2 + (i - (m - 1) / 2) * Math.min(1.02, w / m)); } for (const u of us) { if (!livre(V, u, 0.62, y - 0.45, y + 0.45)) continue; escudo(ponto(V, u, y, patio ? 0.10 : 0.16), ry, 0.98, luxo === 2 && (frente || patio) ? 0 : 1); }
      // (the openings: a frame of plait, a hood; the windows' painted shutters thrown open)
      for (const v of V.vaos) { if (v.pintada) K.toma(v); const porta = v.tipo === 'porta', w = v.u1 - v.u0, h = v.y1 - v.y0, u = (v.u0 + v.u1) / 2, grande = porta && w > 1.6, b = grande ? 0.24 : 0.16;
        if (longe && vasto && !porta) continue; K.moldura(k, v, { trim: 'batente-fora', w: b, sai: grande ? 0.16 : 0.10 }); if (!longe && !grande) { tabua(K, ponto(V, v.u0 - b - 0.10, v.y1 + b - 0.02, 0.03), [V.u[0], 0, V.u[1]], [0, 1, 0], w + 2 * b + 0.2, 0.13, 0.15, { cor: VERM, pontas: true, corte: 'olho' }); if (!porta) tabua(K, ponto(V, v.u0 - b - 0.06, v.y0 - b - 0.06, 0.03), [V.u[0], 0, V.u[1]], [0, 1, 0], w + 2 * b + 0.12, 0.10, 0.17, { cor: CARV, pontas: true, corte: 'olho' }); }
        if (porta && v.visto === false && !longe) K.fecha(ponto(V, u, v.y0, 0), ry, w, h, { lod: 1 }); if ((v.pintada && !porta) || (porta && v.visto === false && longe)) K.folhas.superficie({ tile: 'liso-fora', cor: porta ? CARV : '#120c0a', nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + w * a, v.y0 + h * c, 0.012) });
        if (!porta && !longe) { for (const s of [-1, 1]) { const a = (s < 0 ? v.u0 - b - 0.03 - w * 0.5 : v.u1 + b + 0.03); if (!livre(V, a + w * 0.25, w * 0.25 - 0.02, v.y0, v.y1) || Math.abs(a + w * 0.25) + w * 0.3 > M) continue; tabua(K, ponto(V, a, v.y0, 0.05), [V.u[0], 0, V.u[1]], [0, 1, 0], w * 0.5, h, 0.045, { cor: '#a03c2a', pontas: true, corte: 'olho' }); for (const y of [0.2, 0.8]) K.trave(ponto(V, a, v.y0 + h * y, 0.105), ponto(V, a + w * 0.5, v.y0 + h * y, 0.105), [0.03, 0.06], { tile: 'liso-fora', cor: FERRO, corte: 'olho' }); }
          for (const t of [1 / 3, 2 / 3]) poste(K, ponto(V, v.u0 + w * t, v.y0, v.pintada ? 0.05 : -0.05), ponto(V, v.u0 + w * t, v.y1, v.pintada ? 0.05 : -0.05), 0.028, { cor: CARV, n: 5, corte: 'olho' }); } } }

    // ---- the roofs: the great ones along x first, the wings' let into their slopes (the valleys told by the planes)
    const TX = F.telhados.filter(t => t.ao === 'x'), TZ = F.telhados.filter(t => t.ao === 'z'); const G2 = 0.42, verm = (t, j) => (longe ? j === 1 || j === 4 : t > 0 && [3, 4, 14, 15].includes(j)); const enc = (t, z) => TX.find(q => z > q.z0 - 0.6 && z < q.z1 + 0.6);
    for (const t of TX) { const e = els.find(q => q.id === t.id), fu = e && e.e.furo ? { x0: lan.length ? Math.min(...lan.filter(q => q.k === 'bloco').map(q => q.x0)) + 0.12 : 0, x1: lan.length ? Math.max(...lan.filter(q => q.k === 'bloco').map(q => q.x1)) - 0.12 : 0, d: 1.10 } : null; const X0 = t.x0 - G2, X1 = t.x1 + G2;
      telhado(F, K, t, { verm, partes: (s, q) => { const zf = s > 0 ? t.z1 : t.z0, as = TZ.filter(a => (s > 0 ? Math.abs(a.z0 - zf) : Math.abs(a.z1 - zf)) < 0.6).sort((a, b) => a.x0 - b.x0); const cs = [X0]; const lim = []; for (const a of as) { cs.push(a.x0 < t.x0 + 0.3 ? X0 : a.x0 - a.ov, a.x1 > t.x1 - 0.3 ? X1 : a.x1 + a.ov); lim.push([cs[cs.length - 2], cs[cs.length - 1]]); } cs.push(X1); const tf = fu ? q.L - fu.d * q.R : q.L; if (fu) cs.push(fu.x0, fu.x1); const xs = [...new Set(cs)].sort((a, b) => a - b); const out = [];
        for (let i = 0; i + 1 < xs.length; i++) { const a = xs[i], b = xs[i + 1], m = (a + b) / 2; if (b - a < 0.02) continue; const sob = lim.some(r => m > r[0] && m < r[1]), f = fu && m > fu.x0 && m < fu.x1; out.push({ t0: sob ? q.tw : 0, t1: f ? tf : q.L, a0: () => a, a1: () => b }); } return out; } }); }
    for (const t of TZ) { const A = enc(t, t.z0 - 0.01), B = enc(t, t.z1 + 0.01); const vale = (Q, s, y) => { const c = (Q.z0 + Q.z1) / 2, k = (Q.y1 - Q.y0) / ((Q.z1 - Q.z0) / 2); return c + s * Math.max(0, (Q.y1 - y) / k); };
      telhado(F, K, t, { verm, partes: (s, q) => [{ t0: 0, t1: q.L, a0: tt => (A ? vale(A, 1, q.y(tt)) - 0.05 : t.z0 - G2), a1: tt => (B ? vale(B, -1, q.y(tt)) + 0.05 : t.z1 + G2) }] }); const c = (t.x0 + t.x1) / 2, za = A ? vale(A, 1, t.y1) : t.z0 - G2, zb = B ? vale(B, -1, t.y1) : t.z1 + G2; crista(F, K, [c, t.y1, zb], [c, t.y1, za], 0.9, luxo === 2 ? 0 : 1); }
    for (const t of TX) { const c = (t.z0 + t.z1) / 2; const L = lan.length && t.y1 > 10 ? [[t.x0 - G2, Math.min(...lan.map(q => q.x0)) + 0.2], [Math.max(...lan.map(q => q.x1)) - 0.2, t.x1 + G2]] : [[t.x0 - G2, t.x1 + G2]]; for (const [a, b] of L) crista(F, K, [a, t.y1, c], [b, t.y1, c], t.y1 > 10 ? 1.2 : 0.9, 1); }

    // ---- the gables
    for (const q of F.empenas) { const t = F.telhados.find(t => t.id === q.de); if (!t || (F.frontao && t === F.frontao)) continue; if (t.ao === 'z' && enc(t, q.n[1] > 0 ? t.z1 + 0.01 : t.z0 - 0.01)) continue; const u = [q.n[1], -q.n[0]], alto = t.y1 > 10; const at = (a, y, d) => [q.c[0] + u[0] * a + q.n[0] * d, y, q.c[1] + u[1] * a + q.n[1] * d]; const rua = q.n[1] > 0;
      empena(F, K, { at, n: [q.n[0], 0, q.n[1]], m: q.w / 2, h: q.h, y0: t.y0 }, { ov: t.ov, larg: alto ? 0.52 : 0.40, passa: alto ? 0.55 : 0, dragao: alto ? 0 : 0.78, lod: rua ? 0 : 1, dlod: longe ? 1 : alto || !rua || vasto ? 1 : 0 });
      if (alto) { for (const e of els) if (e.k === 'dragao' && Math.abs(e.x0 + e.x1 - 2 * q.c[0]) < 1.6 && Math.abs(e.y0 - t.y1) < 1) K.toma(e); K.modelo('dragao-fora', { p: [q.c[0] + q.n[0] * (NUCA * 1.5 - 0.05), t.y1 - 0.12, q.c[1]], ry: q.n[0] > 0 ? 0 : Math.PI, k: [1.5, 1.5, 1.9], corte: 'trama', lod }); } }
    for (const e of els) if (e.k === 'dragao') K.toma(e);

    // ---- the lantern: its box in staves, a carved frieze over its louvres, its own small roof with a comb and four dragons
    if (F.frontao && lan.length) { const t = F.frontao, cx = lan.filter(q => q.k === 'bloco' && q.y1 - q.y0 > 1.8)[0], P = lan.filter(q => q.k === 'tora' && q.y1 > t.y1); for (const q of P) K.toma(q);
      if (cx) for (const [nx, nz] of [[0, 1], [0, -1], [1, 0], [-1, 0]]) { const u = [nz, -nx], L = nz ? cx.x1 - cx.x0 : cx.z1 - cx.z0, o = [(cx.x0 + cx.x1) / 2 + nx * (cx.x1 - cx.x0) / 2, (cx.z0 + cx.z1) / 2 + nz * (cx.z1 - cx.z0) / 2], at = (a, y, d) => [o[0] + u[0] * a + nx * d, y, o[1] + u[1] * a + nz * d], y0 = cx.y0, y1 = 11.25; K.superficie({ tile: 'prancha-fora', cor: PALIDA, corte: 'olho', nu: 1, nv: 1, f: (a, v) => at(-L / 2 + L * a, y0 + (y1 - y0) * v, 0.03), uv: (a, v) => [L * a / 1.8, (y1 - y0) * v / 1.8] }); tabua(K, at(-L / 2 - 0.08, y1 - 0.12, 0.0), [u[0], 0, u[1]], [0, 1, 0], L + 0.16, 0.24, 0.08, { trim: 'viga-fora', corte: 'olho' }); tabua(K, at(-L / 2 - 0.10, t.y0 - 0.34, 0.02), [u[0], 0, u[1]], [0, 1, 0], L + 0.2, 0.34, 0.09, { trim: 'entalhe-fora', corte: 'olho', costas: true }); }
      telhado(F, K, Object.assign({}, t, { ov: 0.34 }), { verm: (a, j) => j === 1 || j === 2, partes: (s, q) => [{ t0: 0, t1: q.L, a0: () => (t.ao === 'x' ? t.x0 : t.z0) - 0.3, a1: () => (t.ao === 'x' ? t.x1 : t.z1) + 0.3 }], grosso: 0.04 });
      const x = t.ao === 'x', c = x ? (t.z0 + t.z1) / 2 : (t.x0 + t.x1) / 2; crista(F, K, x ? [t.x0 - 0.3, t.y1, c] : [c, t.y1, t.z1 + 0.3], x ? [t.x1 + 0.3, t.y1, c] : [c, t.y1, t.z0 - 0.3], 0.62, 1);
      for (const q of F.empenas.filter(e => e.de === t.id)) { const u = [q.n[1], -q.n[0]], at = (a, y, d) => [q.c[0] + u[0] * a + q.n[0] * d, y, q.c[1] + u[1] * a + q.n[1] * d]; empena(F, K, { at, n: [q.n[0], 0, q.n[1]], m: q.w / 2, h: q.h, y0: t.y0 }, { ov: 0.34, ov2: 0.3, larg: 0.24, dragao: 0.52, semviga: true, lod: 1, dlod: 1 }); } }

    // ---- the yard's stockade: every stake a trunk with its head cut to a point, two rails, a row of shields toward the street
    const gx = portao ? portao.x : 0, gz = portao ? portao.z : 0; const estacas = els.filter(q => q.k === 'tora' && !q.e.lanterna && q.y0 < 1 && q.y1 - q.y0 > 1.5 && q.y1 - q.y0 < 3.5), panos = els.filter(q => q.k === 'pano' && !q.e.lanterna); for (const q of els) if (q.k === 'piramide' && q.e.fino) K.toma(q); K.toma(estacas); K.toma(panos);
    const PX = 3.9; // (the gate's carved boards end here)
    for (const q of estacas) { const x = (q.x0 + q.x1) / 2, z = (q.z0 + q.z1) / 2, r = (q.x1 - q.x0) / 2 + 0.03; if (portao && Math.abs(z - gz) < 0.6 && Math.abs(x - gx) < PX - 0.05) continue; const i = Math.round(x * 7 + z * 3), y1 = 3.42 + F.dado(500 + i) * 0.22, y0 = q.y0; if (longe) { if (vasto && i % 2) continue; K.torno([[r, 0], [r, y1 - y0], [0.01, y1 - y0 + 0.5]], { p: [x, y0, z], tile: 'liso-fora', cor: CARV, n: 6 }); continue; }
      poste(K, [x, y0, z], [x, y1, z], r, { cor: F.dado(700 + i) > 0.5 ? CARV : '#8d6443', n: 8 }); K.torno([[r, 0], [r + 0.025, 0.03], [r + 0.025, 0.10], [r, 0.13], [r * 0.85, 0.20], [0.01, 0.58]], { p: [x, y1, z], tile: 'liso-fora', cor: PINHO, n: 8 }); }
    for (const q of panos) { const p = q.e.p; if (!p || !p[0].length) continue; const c = F.L / 2, a = [p[0][0] - c, p[0][1] - c], b = [p[1][0] - c, p[1][1] - c], L = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], hz = Math.abs(d[0]) > 0.5; const y0 = p[0][2], y1 = p[2][2]; for (const f of [0, 1]) K.superficie({ tile: 'prancha-fora', cor: PALIDA, corte: 'olho', nu: 1, nv: 1, vira: !!f, f: (u, v) => [a[0] + (b[0] - a[0]) * u, y0 + (y1 - y0) * v, a[1] + (b[1] - a[1]) * u], uv: (u, v) => [L * u / 1.8, (y1 - y0) * v / 1.8] });
      const naRua = hz && portao && Math.abs(a[1] - gz) < 0.6; const s0 = naRua ? (a[0] + b[0] < 2 * gx ? [a[0], Math.min(b[0], gx - PX)] : [Math.max(a[0], gx + PX), b[0]]) : null; if (!naRua) { for (const y of [1.1, 2.7]) for (const s of [-1, 1]) K.trave([a[0] - d[1] * 0.2 * s, y, a[1] + d[0] * 0.2 * s], [b[0] - d[1] * 0.2 * s, y, b[1] + d[0] * 0.2 * s], [0.10, 0.16], { tile: 'liso-fora', cor: PINHO }); continue; }
      const w = s0[1] - s0[0]; if (w < 0.3) continue; tabua(K, [s0[0], 2.86, a[1] + 0.17], [1, 0, 0], [0, 1, 0], w, 0.32, 0.07, { trim: 'viga-fora', costas: true }); tabua(K, [s0[1], 2.86, a[1] - 0.17], [-1, 0, 0], [0, 1, 0], w, 0.32, 0.07, { trim: 'viga-fora' }); tabua(K, [s0[0], y0 - 0.03, a[1] - 0.02], [1, 0, 0], [0, 1, 0], w, 0.26, 0.20, { trim: 'viga-fora' }); tabua(K, [s0[0], 0.92, a[1] + 0.17], [1, 0, 0], [0, 1, 0], w, 0.16, 0.06, { cor: PINHO });
      const n = Math.floor(w / 0.96); for (let i = 0; i < n; i++) escudo([s0[0] + w * (i + 0.5) / n, 2.24, a[1] + 0.20], 0, 0.98, vasto ? 1 : lod); }

    // ---- the gate: two posts that end in dragons, a lintel carved with the chase, its small gable; a board of beasts either side
    if (portao) { const p = portao, w = p.w / 2, y0 = p.y, yl = y0 + p.h; const V = []; for (const q of els) if (q.k === 'tora' && !q.e.lanterna && q.y1 - q.y0 > 3.5 && Math.abs((q.z0 + q.z1) / 2 - p.z) < 0.6) { K.toma(q); V.push(q); }
      const zp = p.z - 0.15, xp = w + 0.22; K.trave([p.x - xp, yl - 0.02, p.z + 0.02], [p.x + xp, yl - 0.02, p.z + 0.02], [0.20, 0.14], { tile: 'liso-fora', cor: VERM }); K.fecha([p.x, y0, p.z + 0.005], 0, p.w + 0.06, p.h + 0.05, { lod }); K.trave([p.x - xp, y0 + 0.03, p.z + 0.05], [p.x + xp, y0 + 0.03, p.z + 0.05], [0.16, 0.075], { tile: 'liso-fora', cor: CARV, pontas: true });
      for (const s of [-1, 1]) { const x = p.x + s * xp; poste(K, [x, y0, zp], [x, 5.15, zp], 0.25, { trim: 'batente-fora', voltas: 6, n: longe ? 6 : 24 }); K.torno([[0.36, 0], [0.36, 0.14], [0.27, 0.32]], { p: [x, y0, zp], tile: 'base-fora', cor: CLARA, n: longe ? 8 : 16 }); for (const [y, c] of [[1.35, FERRO], [yl + 0.02, OURO], [5.02, OURO]]) K.torno([[0.25, 0], [0.31, 0.03], [0.31, 0.14], [0.25, 0.17]].concat(y > 5 ? [[0.01, 0.22]] : []), { p: [x, y, zp], tile: 'liso-fora', cor: c, n: longe ? 8 : 24 });
        K.modelo('dragao-fora', { p: [x + s * NUCA * 1.12, 5.14, zp], ry: s > 0 ? 0 : Math.PI, k: [1.12, 1.12, 2.4], corte: 'trama', lod });
        // (the carved board, in its frame, on the stockade's face; a cap over it, two shields over that)
        const c = p.x + s * (xp + 0.28 + 0.95); K.modelo(s < 0 ? 'painel-fora' : 'painel-fora-2', { p: [c, y0 + 0.04, p.z - 0.04], ry: 0, k: [1, 1, 1.7], corte: 'olho', lod }); K.bloco([c - 0.95, y0, p.z - 0.30, c + 0.95, y0 + 3.2, p.z - 0.05], { tile: 'prancha-fora', cor: '#8a6a52', faces: 'xXzZY', corte: 'olho' }); if (!longe) K.modelo(s < 0 ? 'painel-fora' : 'painel-fora-2', { p: [c, y0 + 0.04, p.z - 0.31], ry: Math.PI, k: [1, 1, 1.4], corte: 'olho', lod: 1 });
        tabua(K, [c - 0.99, y0 - 0.03, p.z - 0.06], [1, 0, 0], [0, 1, 0], 1.98, 0.17, 0.15, { cor: CARV, pontas: true }); tabua(K, [c - 0.98, y0 + 2.86, p.z - 0.06], [1, 0, 0], [0, 1, 0], 1.96, 0.36, 0.16, { trim: 'entalhe-fora', pontas: true }); K.trave([c - 1.05, y0 + 3.28, p.z - 0.12], [c + 1.05, y0 + 3.28, p.z - 0.12], [0.44, 0.12], { tile: 'liso-fora', cor: VERM, pontas: true }); poste(K, [p.x + s * (xp + 0.28 + 2.02), y0, zp], [p.x + s * (xp + 0.28 + 2.02), y0 + 3.75, zp], 0.16, { trim: 'cordao-fora', voltas: 4, n: longe ? 8 : 16 }); K.torno([[0.16, 0], [0.21, 0.03], [0.21, 0.10], [0.12, 0.18], [0.15, 0.30], [0.01, 0.58]], { p: [p.x + s * (xp + 0.28 + 2.02), y0 + 3.75, zp], tile: 'liso-fora', cor: AMAR, n: longe ? 6 : 14 }); }
      // (over the leaves: the lintel, the little gable on it under shingles)
      const lx = xp + 0.02; tabua(K, [p.x - lx, yl + 0.02, p.z - 0.10], [1, 0, 0], [0, 1, 0], 2 * lx, 0.52, 0.26, { trim: 'entalhe-fora', pontas: true, costas: true }); K.trave([p.x - lx, yl + 0.60, p.z - 0.05], [p.x + lx, yl + 0.60, p.z - 0.05], [0.40, 0.12], { tile: 'liso-fora', cor: CARV, pontas: true });
      const mg = 1.42, hg = 1.95, yg = yl + 0.66, z0 = p.z - 0.62, z1 = p.z + 0.20; for (const [n, z] of longe ? [[1, p.z + 0.02]] : [[1, p.z + 0.02], [-1, p.z - 0.42]]) empena(F, K, { at: (a, y, d) => [p.x + n * a, y, z + n * d], n: [0, 0, n], m: mg, h: hg, y0: yg }, { ov: 0.20, ov2: 0.20, larg: 0.24, semviga: true, kw: 2.55 / 4.5, kh: 1.68 / 3.3, sobe: 0.03, sai: 0.035, lod: n < 0 ? 1 : 0, dragao: n > 0 ? 0.46 : 0, dlod: 1 });
      telhado(F, K, { ao: 'z', x0: p.x - mg, x1: p.x + mg, z0, z1, y0: yg, y1: yg + hg, ov: 0.20 }, { verm: (a, j) => j === 1 || j === 5, partes: (s, q) => [{ t0: 0, t1: q.L, a0: () => z0, a1: () => z1 }], grosso: 0.035, beiral: 0.3 }); }

    // ---- before the gate, on the ground: the fires by the step, a picture stone further out either side
    if (F.escada && portao) { const e = F.escada, z = e.z1 + 0.02; for (const s of [-1, 1]) { fogo(F, K, s > 0 ? e.x1 + 0.52 : e.x0 - 0.52, 0, z, 1.30); const x = portao.x + s * (PX + (vasto ? 1.9 : 1.32)); K.modelo('pedra-runas', { p: [x, -0.04, e.z1 - 0.02], ry: -s * 0.05, k: s < 0 ? 1 : [-1, 1, 1].map(Math.abs), corte: 'trama', lod }); K.torno([[0.62, 0], [0.60, 0.08], [0.40, 0.16]], { p: [x, 0, e.z1 - 0.02], tile: 'base-fora', cor: CLARA, n: 9 }); } }

    // ---- the hall's own door, across the yard: boards of beasts either side, the dragons over it; every other door shut
    for (const p of F.portais) { if (p === portao) continue; const ry = Math.atan2(p.n ? p.n[0] : 0, p.n ? p.n[1] : 1), c = Math.cos(ry), s = Math.sin(ry), at = (u, y, d) => [p.x + c * u + s * d, p.y + y, p.z - s * u + c * d], w = p.w / 2; if (longe) { K.folhas.superficie({ tile: 'liso-fora', cor: CARV, nu: 1, nv: 1, f: (u, v) => at((u - 0.5) * p.w, v * p.h, 0.03) }); continue; } K.fecha(at(0, 0, 0), ry, p.w, p.h, { lod: 1 }); if (p.w < 1.6) continue;
      for (const g of [-1, 1]) { const u = g * (w + 0.26 + 0.84), kx = p.h > 3.2 ? 0.9 : 0.78, ky = p.h > 3.2 ? 0.95 : 0.71; K.superficie({ tile: 'prancha-fora', cor: '#8a6a52', corte: 'olho', nu: 1, nv: 1, f: (a, v) => at(u + (a - 0.5) * 1.88 * kx, 0.35 + v * 2.76 * ky, 0.062), uv: (a, v) => [a, v * 1.4] }); K.modelo(g < 0 ? 'painel-fora' : 'painel-fora-2', { p: at(u, 0.34, 0.07), ry, k: [kx, ky, 1.4], corte: 'olho', lod: vasto ? 1 : lod }); } }
    // (its discs are the row of shields now)
    for (const q of els) if (q.k === 'disco') K.toma(q);

    // ---- the yard: the well under its roof, the stones at the corners, the racks along the wings
    for (const q of els) { const x = (q.x0 + q.x1) / 2, z = (q.z0 + q.z1) / 2, y = q.y0;
      if (q.k === 'pedra') { K.toma(q); const cx = x < 0 ? 1 : -1; if (!longe || !vasto) K.modelo('pedra-runas', { p: [x, y - 0.03, z], ry: cx * (z < 0 && !colosso ? 0.5 : 1.2), k: 0.72, corte: 'trama', lod: 1 }); K.torno([[0.44, 0], [0.42, 0.10], [0.22, 0.17]], { p: [x, y, z], tile: 'base-fora', cor: CLARA, n: 8 }); }
      if (q.k === 'bacia') { K.toma(q); const r = (q.x1 - q.x0) / 2, h = q.y1 - y; K.torno([[r, 0], [r + 0.03, h * 0.5], [r, h - 0.08], [r + 0.05, h - 0.07], [r + 0.05, h + 0.03], [r - 0.26, h + 0.03], [r - 0.26, h * 0.4]], { p: [x, y, z], tile: 'base-fora', cor: CLARA, n: longe ? 10 : 22 }); K.torno([[r - 0.24, 0], [0.01, 0.001]], { p: [x, y + h * 0.55, z], tile: 'liso-fora', cor: '#141c1c', n: longe ? 10 : 22 });
        for (const s of [-1, 1]) { poste(K, [x + s * (r - 0.10), y + h, z], [x + s * (r - 0.10), y + 2.55, z], 0.11, { trim: 'cordao-fora', voltas: 4, n: longe ? 6 : 12 }); } K.trave([x - r, y + 2.1, z], [x + r, y + 2.1, z], [0.16, 0.16], { tile: 'liso-fora', cor: PINHO, pontas: true }); const ty = y + 2.55, m = 0.95; telhado(F, K, { ao: 'x', x0: x - r, x1: x + r, z0: z - m, z1: z + m, y0: ty, y1: ty + 1.25, ov: 0.18 }, { verm: (a, j) => j === 1, partes: (s, w) => [{ t0: 0, t1: w.L, a0: () => x - r - 0.25, a1: () => x + r + 0.25 }], grosso: 0.035 });
        if (!longe) { crista(F, K, [x - r - 0.25, ty + 1.25, z], [x + r + 0.25, ty + 1.25, z], 0.42, 1); K.torno([[0.13, 0], [0.17, 0.30], [0.15, 0.30], [0.12, 0.04]], { p: [x + 0.25, y + 1.05, z], tile: 'liso-fora', cor: PINHO, n: 12 }); K.varre(sec(5, 0.014), [[x + 0.25, y + 1.34, z], [x + 0.25, y + 2.1, z]], { tile: 'liso-fora', cor: '#b59a6c' }); }
        for (const n of [-1, 1]) empena(F, K, { at: (a, yy, d) => [x + n * (r + d), yy, z - n * a], n: [n, 0, 0], m, h: 1.25, y0: ty }, { ov: 0.18, ov2: 0.25, larg: 0.18, semviga: true, liso: true, dragao: longe ? 0 : 0.36, dlod: 1 }); } }
    if (!longe) for (const k of F.patio) { const V = F.lados[k]; if (V.n[1] > 0 || V.n[1] < 0) continue; for (const s of [-1, 1]) { let u = null; for (const d of [2.6, 3.0, 3.6, 4.2, 4.9]) if (livre(V, s * d, 1.15, -1, 1.7)) { u = s * d; break; } if (u === null) continue; // (a rack: two forked posts, a rail, the spears leaning on it)
      for (const g of [-1, 1]) poste(K, ponto(V, u + g * 0.85, 0.02, 0.46), ponto(V, u + g * 0.85, 1.35, 0.46), 0.05, { cor: PINHO, n: 6 }); K.trave(ponto(V, u - 0.95, 1.30, 0.46), ponto(V, u + 0.95, 1.30, 0.46), [0.08, 0.09], { tile: 'liso-fora', cor: PINHO, pontas: true });
      for (let i = 0; i < 5; i++) { const a = u - 0.68 + i * 0.34, b = ponto(V, a, 0.04, 0.62), c = ponto(V, a + (F.dado(900 + i) - 0.5) * 0.16, 2.25, 0.30); poste(K, b, c, 0.020, { cor: '#9a7448', n: 5 }); const d = [c[0] - b[0], c[1] - b[1], c[2] - b[2]], L = Math.hypot(...d), e = d.map(v => v / L); K.superficie({ tile: 'liso-fora', cor: '#6d6a66', corte: 'trama', dupla: true, nu: 2, nv: 1, f: (t, v) => mais(c, [e, t * 0.34], [[V.u[0], 0, V.u[1]], (v - 0.5) * 0.085 * (t < 0.5 ? 0.5 + t : 2 - 2 * t)]) }); } } }
  }

  Sa.estilo('nordico', { fora });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.nordico = Object.assign(Sa.oficina.nordico || {}, { tabua, poste, agua, telhado, empena, crista }); // (the carpenter's bench, for the people's other buildings: js/sala-nordico-templo.js)
})(window.G);
