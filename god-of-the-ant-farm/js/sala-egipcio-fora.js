'use strict';
// ============================================================
//  The Egyptian palace seen from the street — «a noite de estrelas
//  sobre o papiro» (planos/vitrine.md §9): the recipe `fora`
//  (js/fachada3d.js). A pylon as wide as the palace: two battered
//  towers bound with a torus and crowned with the feathered cornice,
//  the king and the god of the sun in giant sunk relief on each, the
//  flag masts in their grooves; between them the gate under the
//  winged sun, its leaves of cedar and bronze; before it two seated
//  colossi, a sphinx on either side, the fires. Behind, the painted
//  walls — the niches of the palace's face at their foot, the strip of
//  signs, the bundled reeds, the cornice —, the flat roofs, the court with
//  its pool. The pieces: js/nobre-egipcio-3.js (made by
//  arte/nobre/povos/egipcio_fora.py). The towers stand where the form's do,
//  thickened by a batter over the strip where nobody walks.
//  F.longe: the same things taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const AZUL = '#1f3a7a', VERM = '#a4452c', TURQ = '#2f7f8f', OCRE = '#d9a441', VERDE = '#3f7d4e', CEDRO = '#8a5230', BRONZE = '#7d5a34', OURO = '#c9983f', TERRA = '#b59a6c', PEDRA = '#e0cda2', FOLHA = '#5d7a4c', ESCURO = '#2a1f18';
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d];
  // (the cavetto's section: out from the wall, up — a quarter of a hollow, the square lip)
  const gola = (s, h, n) => { const P = [[0, 0]]; for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; P.push([0.02 + (s - 0.02) * (1 - Math.cos(a)), h * 0.78 * Math.sin(a)]); } P.push([s, h * 0.78], [s + 0.01, h], [0, h]); return P; };
  const toro = (r, n) => { const P = []; for (let i = 0; i <= n; i++) { const a = -Math.PI / 2 + i / n * Math.PI; P.push([r * Math.cos(a) * 1.05, r + r * Math.sin(a)]); } return P; };

  // a battered tower: q { x0, x1 at its foot, z0 behind, z1 before, y0, y1 its top, e: how much each side leans in }: its faces, the torus up its
  // corners and round its head, the cornice; topo(t) its four corners at a height of 0..1
  function torre(F, K, q) {
    const longe = F.longe, h = q.y1 - q.y0; const X = (s, t) => (s < 0 ? q.x0 + q.e[0] * t : q.x1 - q.e[1] * t), Z = (s, t) => (s < 0 ? q.z0 + q.e[2] * t : q.z1 - q.e[3] * t); const T = { tile: 'bloco-fora', corte: 'olho' };
    const face = (a, b, de, tem) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]) ? Math.max(Math.abs(X(b[0], 0) - X(a[0], 0)), Math.abs(Z(b[1], 0) - Z(a[1], 0))) : 1, f = (u, v) => { const t = de + (1 - de) * v; return [X(a[0], t) + (X(b[0], t) - X(a[0], t)) * u, q.y0 + h * t, Z(a[1], t) + (Z(b[1], t) - Z(a[1], t)) * u]; }; K.superficie(Object.assign({ f, nu: tem ? tem.nu : 2, nv: tem ? tem.nv : 3, tem: tem ? tem.f : null, uv: (u, v) => { const p = f(u, v); return [(Math.abs(b[0] - a[0]) ? p[0] : p[2]) / 3, p[1] / 1.5]; } }, T)); };
    const y = v => (v - q.y0) / h; face([-1, 1], [1, 1], y(q.pe || q.y0)); face([1, 1], [1, -1], 0); face([1, -1], [-1, -1], 0); face([-1, -1], [-1, 1], 0);
    const c = (a, b, t) => [X(a, t), q.y0 + h * t, Z(b, t)]; const r = q.r || 0.13; const np = longe ? 6 : 10, pau = Array.from({ length: np + 1 }, (_, i) => { const a = i / np * Math.PI * 2; return [Math.cos(a) * r, Math.sin(a) * r]; });
    for (const s of [-1, 1]) if (!(q.sem && q.sem === s)) K.varre(pau, [c(s, 1, q.quina || 0.004), c(s, 1, 1)], { trim: 'toro-fora', corte: 'trama' });
    // (round its head: the torus, the cornice)
    const volta = [c(-1, 1, 1), c(1, 1, 1), c(1, -1, 1), c(-1, -1, 1)]; const k = q.k || 1; K.varre(toro(0.12 * k, longe ? 4 : 8), volta.map(p => [p[0], p[1] - 0.12 * k, p[2]]), { trim: 'toro-fora', fechado: true, corte: 'trama' }); K.varre(gola(0.46 * k, 0.86 * k, longe ? 4 : 8), volta.map(p => [p[0], p[1] + 0.10 * k, p[2]]), { trim: 'gola-fora', fechado: true, corte: 'trama' });
    const yt = q.y1 + 0.90 * k, o = 0.42 * k, a = c(-1, -1, 1), b = c(1, 1, 1); K.superficie({ tile: 'liso-fora', cor: TERRA, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [a[0] - o + (b[0] - a[0] + 2 * o) * u, yt, b[2] + o + (a[2] - b[2] - 2 * o) * v] });
    return { X, Z, em: (x, yy) => { const t = (yy - q.y0) / h; return [x, yy, Z(1, t)]; }, cai: q.e[3] / h };
  }

  // a flag mast: the trunk of a cedar shod with bronze, its point gilt, ribbons at its head
  function mastro(F, K, x, z, y0, alto, cai) {
    const longe = F.longe, s = cai || 0, em = y => [x, y, z - s * (y - y0)]; const n = longe ? 6 : 12, sec = r => Array.from({ length: n + 1 }, (_, i) => [Math.cos(i / n * Math.PI * 2) * r, Math.sin(i / n * Math.PI * 2) * r]);
    K.torno([[0.24, 0], [0.24, 0.10], [0.19, 0.14], [0.18, 0.62], [0.20, 0.64], [0.20, 0.70], [0.15, 0.72]], { p: [x, y0, z], tile: 'liso-fora', cor: BRONZE, n: longe ? 8 : 16 }); K.varre(sec(0.135), [em(y0 + 0.6), em(y0 + alto * 0.55)], { tile: 'liso-fora', cor: CEDRO, corte: 'trama' }); K.varre(sec(0.105), [em(y0 + alto * 0.55), em(y0 + alto)], { tile: 'liso-fora', cor: CEDRO, corte: 'trama' });
    if (!longe) for (const [t, r] of [[0.16, 0.135], [0.29, 0.135], [0.42, 0.135], [0.55, 0.135], [0.68, 0.105], [0.82, 0.105], [0.93, 0.105]]) { const p = em(y0 + alto * t); K.torno([[r - 0.01, 0], [r + 0.03, 0.02], [r + 0.03, 0.13], [r - 0.01, 0.15]], { p, tile: 'liso-fora', cor: t > 0.9 ? OURO : BRONZE, n: 12 }); }
    const p = em(y0 + alto); K.torno([[0.105, 0], [0.15, 0.04], [0.14, 0.12], [0.05, 0.40], [0.01, 0.62]], { p, tile: 'liso-fora', cor: OURO, n: longe ? 6 : 12 });
    // (four streamers of wool from its head, one longer than the other, each turned its own way)
    [[VERM, 3.4], ['#efe6d0', 3.0], [AZUL, 3.2], [OCRE, 2.6]].forEach(([cor, h], i) => { if (longe && i % 2) return; const a = 0.35 - i * 0.55; K.pano({ tile: 'liso-fora', cor, x: p[0] + Math.cos(a) * 0.24, y: p[1] - 0.06 - i * 0.05, z: p[2] - Math.sin(a) * 0.24 + 0.05, ry: a, w: 0.24, h, ondas: 0.45, dobras: 0.05 }); });
  }

  // a flat roof: its beaten earth, the hoods that catch the north wind, a stair's hut
  function telhado(F, K, e, i) { if (e.y1 - e.y0 > 1) return; const y = e.y1 + 0.02; K.superficie({ tile: 'liso-fora', cor: TERRA, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [e.x0 + (e.x1 - e.x0) * u, y, e.z1 + (e.z0 - e.z1) * v] });
    const w = e.x1 - e.x0, d = e.z1 - e.z0, ao = w > d, L = ao ? w : d, n = Math.max(1, Math.floor(L / 6)); if (F.longe && F.tipo !== 'palacio') return;
    for (let k = 0; k < n; k++) { const t = (k + 0.5 + (F.dado(40 + i * 7 + k) - 0.5) * 0.4) / n, x = ao ? e.x0 + w * t : (e.x0 + e.x1) / 2, z = ao ? (e.z0 + e.z1) / 2 : e.z0 + d * t, s = 0.75; // (the hood: its back sloping to the ground, its mouth to the wind)
      if (F.tipo !== 'palacio' && k % 2) continue; const a = y + 1.15; K.superficie({ tile: 'liso-fora', cor: PEDRA, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [x - s + 2 * s * u, y + 1.15 * v, z + s - 2 * s * v] }); for (const g of [-1, 1]) K.superficie({ tile: 'liso-fora', cor: PEDRA, corte: 'trama', nu: 1, nv: 1, f: (u, v) => { const q = g < 0 ? u : 1 - u; return [x + g * s, y + v * 1.15 * (1 - q), z - s + 2 * s * q]; } });
      K.superficie({ tile: 'liso-fora', cor: ESCURO, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [x + s - 2 * s * u, y + v * 1.15, z - s + 0.03] }); K.bloco([x - s - 0.06, a - 0.10, z - s - 0.08, x + s + 0.06, a + 0.05, z - s + 0.16], { tile: 'liso-fora', cor: PEDRA, corte: 'trama' }); } }

  function fora(F, K) {
    const longe = F.longe, lod = longe ? 1 : 0, vasto = F.tipo !== 'palacio', colosso = F.tipo === 'palacio_colossal'; const H = F.H;
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.cornijas); K.toma(F.portais); K.toma(F.torres); K.toma(F.mastros); K.toma(F.entablamentos);
    const T = F.torres.filter(t => t.x1 - t.x0 > 2).sort((a, b) => a.x0 - b.x0), Hp = F.lados[F.podio[0]].h, zF = F.lados['podio-frente'] ? F.lados['podio-frente'].o[1] : 0; const portao = F.portais.find(p => p.rua) || F.portais[0];

    // ---- the walls: the niches at their foot, the painted courses, the strip of signs, the reeds, the torus and the cornice
    const cheio = !longe || !vasto, y1 = H + 0.02, frente = k => k.startsWith('frente');
    for (const k of F.podio) if (!(T.length && k === 'podio-frente')) K.parede(k, { de: 0.12, ate: F.lados[k].h - 0.12, tile: 'bloco-fora', sai: 0.05 });
    const pod = F.podio; K.linha('toro-fora', { lados: pod, y: Hp - 0.20, h: 0.20, perfil: toro(0.10, longe ? 4 : 8) }); K.bloco && K.linha('signos-fora', { lados: pod, y: 0, h: 0.16, sai: 0.12 });
    const capa = k => T.length === 2 && frente(k) && Math.abs(F.lados[k].o[1] - zF) < 0.5; // (the wings' own fronts: the pylon stands over them)
    for (const L of [F.corpo.filter(k => !capa(k)), F.patio]) { if (!L.length) continue; for (const k of L) K.parede(k, { de: 1.08, ate: H - 0.55, tile: 'bloco-fora', sai: 0.02 });
      K.linha('rodape-fora', { lados: L, y: 0, h: 1.10, sai: 0.04 }); K.linha('toro-fora', { lados: L, y: 1.09, h: 0.13, perfil: toro(0.065, longe ? 3 : 6) });
      K.linha('signos-fora', { lados: L, y: H - 1.72, h: 0.56, sai: 0.035 }); K.linha('kheker-fora', { lados: L, y: H - 0.98, h: 0.78, sai: 0.035 }); K.linha('toro-fora', { lados: L, y: H - 0.16, h: 0.22, perfil: toro(0.11, longe ? 4 : 8) }); K.linha('gola-fora', { lados: L, y: H + 0.04, h: 0.80, perfil: gola(0.38, 0.80, longe ? 4 : 8), corte: 'trama' }); }
    // (the corners: a bound torus from the ground to the cornice)
    if (cheio) for (const k of F.corpo) { const V = F.lados[k]; if (V.cantos[1] === -1 && !(T.length && frente(k) && V.n[1] > 0)) { const n = longe ? 6 : 10, sec = Array.from({ length: n + 1 }, (_, i) => [Math.cos(i / n * Math.PI * 2) * 0.12, Math.sin(i / n * Math.PI * 2) * 0.12]); K.varre(sec, [ponto(V, V.len / 2, 0.02, 0), ponto(V, V.len / 2, H - 0.1, 0)], { trim: 'toro-fora', corte: 'trama' }); } }

    // ---- the openings: a frame of its own with a small cornice, a grille of stone in the reveal
    const pilar = 0.30;
    for (const k of [...F.corpo, ...F.patio]) { const V = F.lados[k], ry = Math.atan2(V.n[0], V.n[1]); for (const v of V.vaos) { if (v.pintada) K.toma(v); if (T.length && frente(k) && V.n[1] > 0) continue; const porta = v.tipo === 'porta', w = v.u1 - v.u0, h = v.y1 - v.y0, u = (v.u0 + v.u1) / 2, grande = porta && w > 2, b = grande ? 0.42 : porta ? 0.20 : 0.15, sai = grande ? 0.18 : 0.10; if (longe && vasto && !porta) continue;
      { const ya = Math.max(0, v.y0 - (porta ? 0 : 0.12)), yb = v.y1, S0 = G.Nobre3D.trim('egipcio', 'signos-fora'); for (const s of [-1, 1]) { const m = s < 0 ? v.u0 - b / 2 : v.u1 + b / 2, f = (g, d) => (a, c) => ponto(V, m + g * (a - 0.5), ya + (yb - ya) * c, d); // (a jamb: its face with the signs one over the other, its two flanks)
        K.superficie({ trim: 'signos-fora', nu: 1, nv: 1, f: f(b, sai), uv: (a, c) => (S0 ? [c * (yb - ya) / (S0.len * b / S0.h), S0.v[0] + (S0.v[1] - S0.v[0]) * (0.996 - 0.992 * a)] : [a, c]) }); for (const g of [-1, 1]) K.superficie({ tile: 'liso-fora', cor: PEDRA, nu: 1, nv: 1, f: (a, c) => ponto(V, m + g * b / 2, ya + (yb - ya) * c, g > 0 ? sai * (1 - a) : sai * a) }); } }
      K.linha('signos-fora', { lados: [k], de: v.u0 - b, ate: v.u1 + b, y: v.y1, h: grande ? 0.5 : 0.2, sai }); const y = v.y1 + (grande ? 0.5 : 0.2); K.linha('toro-fora', { lados: [k], de: v.u0 - b - 0.03, ate: v.u1 + b + 0.03, y: y - 0.02, h: grande ? 0.16 : 0.09, perfil: toro(grande ? 0.08 : 0.045, longe ? 3 : 6).map(p => [p[0] + sai, p[1]]).concat([[0, grande ? 0.16 : 0.09]]) }); K.linha('gola-fora', { lados: [k], de: v.u0 - b, ate: v.u1 + b, y: y + (grande ? 0.13 : 0.06), h: grande ? 0.62 : 0.28, perfil: gola(sai + (grande ? 0.26 : 0.12), grande ? 0.62 : 0.28, longe ? 3 : 7) });
      if (!porta) K.linha('toro-fora', { lados: [k], de: v.u0 - b - 0.05, ate: v.u1 + b + 0.05, y: v.y0 - 0.22, h: 0.12, perfil: [[0, 0], [sai + 0.05, 0.02], [sai + 0.05, 0.12], [0, 0.12]] });
      if (grande && !(longe && colosso) && K.tem('modelo', 'sol-alado')) K.modelo('sol-alado', { p: ponto(V, u, v.y1 + 0.42, sai + 0.12), ry, k: (w + 0.7) / 4.4, corte: 'trama', lod: vasto ? 1 : lod });
      if (v.visto === false && porta) { if (longe) K.folhas.superficie({ tile: 'liso-fora', cor: CEDRO, nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + w * a, v.y0 + h * c, 0.03) }); else K.fecha(ponto(V, u, v.y0, 0), ry, w, h, { lod: 1 }); }
      if (v.pintada && !porta) K.folhas.superficie({ tile: 'liso-fora', cor: '#17131a', nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + w * a, v.y0 + h * c, 0.012) });
      if (v.tipo === 'janela' && !longe) { const d = v.pintada ? 0.06 : -0.05, n = vasto ? 3 : 4, g = { tile: 'liso-fora', cor: PEDRA }; for (let i = 0; i < n; i++) { const x = v.u0 + w * (i + 0.5) / n; K.trave(ponto(V, x, v.y0, d), ponto(V, x, v.y1, d), [w / n * 0.46, 0.09], Object.assign({ cima: [V.n[0], 0, V.n[1]] }, g)); } for (const t of [0.5]) K.trave(ponto(V, v.u0, v.y0 + h * t, d), ponto(V, v.u1, v.y0 + h * t, d), [0.10, 0.10], g); } } }

    // ---- the painted walls: the relief of the gate again, smaller, wherever a wall has room between its doors and its windows; a course of great
    // signs halfway up; in the court, bundles of papyrus half out of the wall, from the niches to the frieze
    const cabe = (V, a, b, y0, y) => !V.vaos.some(v => v.u1 + 0.45 > a && v.u0 - 0.45 < b && v.y1 + 0.75 > y0 && v.y0 - 0.25 < y); const cenas = [];
    for (const k of [...F.patio, ...F.corpo]) { const V = F.lados[k]; if (capa(k)) continue; const patio = F.patio.includes(k), kr = patio ? 0.76 : 0.84, w = 5 * kr, h = 5.6 * kr, y = 1.42; if (longe && vasto && (colosso || !patio)) continue; const L = V.len / 2, cs = patio ? (V.len > 9 ? [L * 0.56] : [0]) : V.len > 20 ? [L * 0.30, L * 0.78] : [L * 0.5];
      for (const c0 of cs) for (const s of c0 ? [-1, 1] : [1]) { let c = null; for (const d of [0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.7, -1.7, 2.2, -2.2]) { const u = s * (c0 + d); if (Math.abs(u) + w / 2 < L - 0.35 && (s * u > w / 2 + 0.1 || !c0) && cabe(V, u - w / 2, u + w / 2, y, y + h) && !cenas.some(q => q.k === k && Math.abs(q.u - u) < w + 0.2)) { c = u; break; } }
        if (c === null) continue; cenas.push({ k, u: c }); K.modelo(s < 0 ? 'painel-rei' : 'painel-rei-2', { p: ponto(V, c, y, 0.085), ry: Math.atan2(V.n[0], V.n[1]), k: kr, corte: 'olho', lod: longe || !patio || vasto ? 1 : 0 }); }
      if (patio && !longe) { const r = 0.17, ya = 1.22, yb = H - 1.74, np = Math.max(2, Math.round(V.len / 2.6)); for (let i = 0; i <= np; i++) { const u = -L + 0.32 + (V.len - 0.64) * i / np; if (!cabe(V, u - r, u + r, ya, yb) || cenas.some(q => q.k === k && Math.abs(q.u - u) < w / 2 + r + 0.05)) continue; const p = ponto(V, u, ya, 0.0), g = (yb - ya); // (its foot in sheaths, its stalk, the bonds, the open flower)
        K.torno([[r * 0.8, 0], [r, 0.25], [r, 0.8]], { p, trim: 'gola-fora', n: 14, corte: 'olho' }); K.torno([[r * 0.98, 0.8], [r * 0.80, g - 0.75]], { p, tile: 'liso-fora', cor: '#7f8f5c', n: 14, corte: 'olho' }); for (let j = 0; j < 4; j++) K.torno([[r * 0.80, 0], [r * 0.95, 0.03], [r * 0.80, 0.06]], { p: [p[0], p[1] + g - 0.75 + j * 0.065, p[2]], tile: 'liso-fora', cor: j % 2 ? VERM : OCRE, n: 14, corte: 'olho' }); K.torno([[r * 0.80, g - 0.50], [r * 0.95, g - 0.34], [r * 1.5, g - 0.06], [r * 1.55, g], [0, g]], { p, trim: 'gola-fora', n: 14, corte: 'olho' }); } } }

    // ---- the flight: its steps of pale stone, a strip of signs on their faces
    for (const d of F.degraus) { K.bloco([d.x0, 0.01, d.z0 - 0.025, d.x1, d.y - 0.03, d.z1], { trim: 'signos-fora', faces: 'xXZ' }); K.bloco([d.x0 - 0.03, d.y - 0.03, d.z0 - 0.025, d.x1 + 0.03, d.y + 0.012, d.z1 + 0.02], { tile: 'liso-fora', cor: PEDRA, faces: 'xXZY' }); }

    // ---- the pylon, over the whole front: the towers grown from the form's to the palace's corners, standing on the ground
    if (T.length === 2) {
      for (const e of F.els) if (e.k === 'bloco' && !e.ala && e.x0 < -1 && e.x1 > 1 && e.y0 > Hp + 5 && e.z0 > T[0].z0 - 0.3) K.toma(e); // (the plain lintel between them)
      for (const e of F.els) if (e.k === 'faixa' && e.z0 > T[0].z0 - 0.1 && e.y0 > T[0].y1 - 2.2) K.toma(e); // (the bands painted on their heads)
      const zf = Math.max(T[0].z1, zF, ...F.els.filter(e => e.k === 'bloco' && Math.abs(e.x0) < 11.5 && e.y0 > 0.9 && e.y1 < 7 && e.z1 > T[0].z1 - 0.5 && e.x1 - e.x0 > 1).map(e => e.z1)); const perto = Math.abs(zf - zF) < 0.5; const topo = T[0].y1, frenteX = perto && !colosso ? Math.max(...F.corpo.map(k => Math.abs(F.lados[k].o[0]) + (Math.abs(F.lados[k].u[0]) * F.lados[k].len) / 2)) : T[1].x1; const gx = portao ? portao.w / 2 : 2;
      const pe = perto ? 0 : Hp, sai = perto ? 0.30 : 0.12, xf = frenteX + 0.20; let R = null;
      for (const s of [-1, 1]) { const x0 = s < 0 ? -xf - 0.42 : gx + 0.05, x1 = s < 0 ? -gx - 0.05 : xf + 0.42; const q = { x0, x1, z0: Math.min(T[0].z0, zf - 2.6), z1: zf + sai, y0: pe, y1: topo, e: s < 0 ? [0.46, 0.42, 0.2, sai - 0.05] : [0.42, 0.46, 0.2, sai - 0.05], r: 0.14 }; R = torre(F, K, q); const L = x1 - x0, m = (x0 + x1) / 2, cai = R.cai, incl = [0, cai, 1], up = [0, 1, -cai];
        const pos = (x, y, d) => { const p = R.em(x, y); return [p[0], p[1] + cai * d, p[2] + d]; };
        // its foot: the niches of the palace's face, a course of signs, the bound torus
        const faixa = (nome, ya, yb, d) => { const T0 = G.Nobre3D.trim('egipcio', nome); if (!T0) return; const f = (u, v) => { const y = ya + (yb - ya) * v, t = (y - pe) / (topo - pe), a = x0 + q.e[0] * t, b = x1 - q.e[1] * t; return pos(a + (b - a) * u, y, d); }; K.superficie({ trim: nome, nu: 1, nv: 1, f, uv: (u, v) => [(x0 + L * u) / (T0.len * (yb - ya) / T0.h), T0.v[0] + (T0.v[1] - T0.v[0]) * (0.004 + 0.992 * v)] }); };
        faixa('rodape-fora', pe + 0.0, pe + 1.55, 0.03); faixa('toro-fora', pe + 1.55, pe + 1.72, 0.05); faixa('signos-fora', topo - 1.0, topo - 0.42, 0.025); faixa('toro-fora', topo - 0.42, topo - 0.32, 0.03);
        // (its back, that the court sees: the niches, the king and the god once more)
        { const Q = (x, y, d) => { const v = (y - pe) / (topo - pe); return [x, y, R.Z(-1, v) - d]; }, ym = Hp + 0.02, T0 = G.Nobre3D.trim('egipcio', 'rodape-fora'), bx0 = Math.max(x0 + q.e[0] * 0.2, perto && F.patio.length && !colosso ? -Math.max(...F.patio.map(k => Math.abs(F.lados[k].o[0]))) : -1e9), bx1 = Math.min(x1 - q.e[1] * 0.2, perto && F.patio.length && !colosso ? Math.max(...F.patio.map(k => Math.abs(F.lados[k].o[0]))) : 1e9), W = bx1 - bx0, xm = (bx0 + bx1) / 2;
          if (T0) K.superficie({ trim: 'rodape-fora', nu: 1, nv: 1, f: (u, v) => Q(bx1 - W * u, ym + 1.1 * v, 0.03), uv: (u, v) => [W * u / T0.len, T0.v[0] + (T0.v[1] - T0.v[0]) * (0.004 + 0.992 * v)] }); const kb = Math.min(1.05, (W - 0.5) / 5); if (kb > 0.5) K.modelo(s < 0 ? 'painel-rei-2' : 'painel-rei', { p: Q(xm, ym + 2.0, 0.10), ry: Math.PI, k: kb, corte: 'olho', lod: longe ? 1 : 0 }); }
        // where things stand along it: the great relief toward the gate, the masts either side of the windows' line
        const jan = (F.lados[s < 0 ? 'frente-esq' : 'frente-dir'] || { vaos: [], o: [0, 0], u: [1, 0] }); const xj = jan.vaos.length && perto ? [...new Set(jan.vaos.map(v => Math.round((jan.o[0] + jan.u[0] * (v.u0 + v.u1) / 2) * 100) / 100))] : []; const J = xj.length ? xj.reduce((a, b) => (Math.abs(a) < Math.abs(b) ? a : b)) : null;
        const vai = J !== null && L > 7, xi = Math.max(gx + 0.85, F.escada ? F.escada.x1 + 0.42 : 0), xe_ = Math.max(Math.abs(x0), Math.abs(x1)) - 1.55, xm = vai ? [s * (Math.abs(J) - 0.95), s * (Math.abs(J) + 0.95)] : L > 7 ? [s * xi, s * xe_] : [];
        const a0 = vai || !xm.length ? gx + 0.35 : xi + 0.42, a1 = vai ? Math.abs(J) - 1.30 : xm.length ? xe_ - 0.42 : gx + L - 0.65, larg = a1 - a0, alto = topo - 1.15 - (pe + (perto ? 4.9 : 2.0)), duas = larg > 7.6, kr = Math.min(larg / (duas ? 10.2 : 5.0), alto / 5.6), xr = s * (a0 + a1) / 2, yr = topo - 1.12 - 5.6 * kr;
        // (room for two: the king comes from either side, and the two gods stand back to back in the middle)
        for (const [n, x] of duas ? [['painel-rei', xr - 2.55 * kr], ['painel-rei-2', xr + 2.55 * kr]] : [[s < 0 ? 'painel-rei' : 'painel-rei-2', xr]]) K.modelo(n, { m: K.posto(pos(x, yr, 0.075), { z: incl, y: up, k: [kr, kr, kr] }), corte: 'olho', lod });
        // the masts in their grooves
        for (const x of xm) { const w = 0.27, ya = pe + 0.05, yb = topo - 1.05; K.superficie({ tile: 'liso-fora', cor: '#b39a6e', nu: 1, nv: 1, f: (u, v) => pos(x - w + 2 * w * u, ya + (yb - ya) * v, 0.055) }); if (!longe) for (const g of [-1, 1]) K.trave(pos(x + g * (w + 0.05), ya, 0.03), pos(x + g * (w + 0.05), yb, 0.03), [0.10, 0.14], { tile: 'liso-fora', cor: PEDRA }); const p = pos(x, ya, 0.10); mastro(F, K, x, p[2], 0.02, topo + (x === xm[1] ? 2.6 : 3.6), cai);
          for (const y of [pe + 5.2, pe + 9.2]) { const a = pos(x - 0.30, y, 0.05), b = pos(x + 0.30, y, 0.05); if (!longe) K.bloco([a[0], y - 0.09, a[2] - 0.1, b[0], y + 0.09, a[2] + 0.36], { tile: 'liso-fora', cor: BRONZE, corte: 'trama' }); } }
        // its windows: a deep frame round each, dark behind the grille
        for (const v of perto ? jan.vaos : []) { const x = jan.o[0] + jan.u[0] * (v.u0 + v.u1) / 2, w = (v.u1 - v.u0) / 2, ya = jan.y + v.y0, yb = jan.y + v.y1; if (Math.abs(Math.abs(x) - Math.abs(J === null ? x : J)) > 0.3) continue; K.superficie({ tile: 'liso-fora', cor: '#17131a', nu: 1, nv: 1, f: (a, c) => pos(x - w + 2 * w * a, ya + (yb - ya) * c, 0.02) }); const g = { tile: 'liso-fora', cor: PEDRA };
          for (const e of [-1, 1]) K.trave(pos(x + e * (w + 0.08), ya - 0.1, 0.05), pos(x + e * (w + 0.08), yb + 0.02, 0.05), [0.16, 0.20], g); K.trave(pos(x - w - 0.16, yb + 0.10, 0.06), pos(x + w + 0.16, yb + 0.10, 0.06), [0.22, 0.16], { trim: 'signos-fora' }); K.trave(pos(x - w - 0.22, ya - 0.16, 0.08), pos(x + w + 0.22, ya - 0.16, 0.08), [0.26, 0.12], g); K.varre(gola(0.24, 0.30, longe ? 3 : 7), [pos(x - w - 0.16, yb + 0.18, 0.12), pos(x + w + 0.16, yb + 0.18, 0.12)], { trim: 'gola-fora', corte: 'trama' });
          if (!longe) for (let i = 0; i < 3; i++) { const xx = x - w + 2 * w * (i + 0.5) / 3; K.trave(pos(xx, ya, 0.05), pos(xx, yb, 0.05), [0.14, 0.10], g); } } }
      // ---- the gate between them: its jambs, its lintel, the winged sun, the cornice
      if (portao) { const w = portao.w / 2, yg = portao.y + portao.h, z = zf, zz = z + 0.30, h1 = vasto ? 1.1 : 0.82; K.bloco([-w - 0.52, yg, z - 1.3, w + 0.52, yg + h1, zz], { trim: 'signos-fora', faces: 'xXZzy', base: 'liso-fora' }); K.varre(toro(0.11, longe ? 4 : 8), [[-w - 0.5, yg + h1 - 0.02, zz], [w + 0.5, yg + h1 - 0.02, zz]], { trim: 'toro-fora', corte: 'trama' }); const hc = vasto ? 1.5 : 1.15; for (const [g, d] of [[zz, 1], [z - 1.3, -1]]) K.varre(gola(0.42, hc, longe ? 4 : 10), d > 0 ? [[-w - 0.5, yg + h1 + 0.18, g], [w + 0.5, yg + h1 + 0.18, g]] : [[w + 0.5, yg + h1 + 0.18, g], [-w - 0.5, yg + h1 + 0.18, g]], { trim: 'gola-fora', corte: 'trama' });
        K.bloco([-w - 0.5, yg + h1, z - 1.3, w + 0.5, yg + h1 + 0.18 + hc, zz], { tile: 'bloco-fora', faces: 'xXzZ' }); K.superficie({ tile: 'liso-fora', cor: TERRA, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [-w - 0.9 + (2 * w + 1.8) * u, yg + h1 + 0.19 + hc, zz + 0.42 - (zz - z + 2.14) * v] }); if (K.tem('modelo', 'sol-alado')) K.modelo('sol-alado', { m: K.posto([0, yg + h1 + 0.12, zz + 0.16], { z: [0, -0.16, 1], y: [0, 1, 0.16], k: (2 * w + 0.7) / 4.4 }), corte: 'trama', lod });
        for (const s of [-1, 1]) { K.bloco([s < 0 ? -w - 0.44 : w + 0.0, portao.y, z - 0.1, s < 0 ? -w - 0.0 : w + 0.44, yg, zz], { tile: 'bloco-fora', faces: 'xXZ' }); if (!longe) K.superficie({ trim: 'signos-fora', nu: 1, nv: 1, f: (u, v) => [s * (w + 0.22) - 0.17 + 0.34 * u, portao.y + 0.25 + (portao.h - 0.35) * v, zz + 0.012], uv: (u, v) => { const t = G.Nobre3D.trim('egipcio', 'signos-fora'); return t ? [v * (portao.h - 0.35) / (t.len * 0.34 / t.h), t.v[0] + (t.v[1] - t.v[0]) * (1 - u)] : [u, v]; } }); } }

      // ---- before it, where nobody walks: the colossi, the fires, the sphinxes
      if (F.escada && perto) { const e = F.escada; for (const s of [-1, 1]) { const xe = s > 0 ? e.x1 : e.x0; const xc = xe + s * 2.55; K.modelo('estatua-colosso', { p: [xc, 0, zf + 0.87], ry: 0, corte: 'trama', lod });
        const xs = s * (Math.min(frenteX, Math.abs(xc) + 6.4) - 1.75); if (Math.abs(xs) > Math.abs(xc) + 2.6) K.modelo('estatua-esfinge', { p: [xs, 0, zf + 1.04], ry: -s * Math.PI / 2, k: 0.9, corte: 'trama', lod });
        // (a bowl like an open lotus on a bundle of papyrus: the world lights it)
        const x = xe + s * 0.98, z = zf + 0.98, n = longe ? 10 : 24; K.torno([[0.40, 0], [0.40, 0.14], [0.34, 0.16], [0.20, 0.17], [0.17, 0.22], [0.23, 0.50], [0.19, 0.95], [0.155, 1.18]], { p: [x, 0.01, z], tile: 'liso-fora', cor: FOLHA, n }); K.torno([[0.177, 0.20], [0.238, 0.50], [0.215, 0.74]], { p: [x, 0.01, z], trim: 'gola-fora', n }); if (!longe) for (const y of [0.98, 1.04, 1.10]) K.torno([[0.165, 0], [0.20, 0.018], [0.165, 0.04]], { p: [x, y, z], tile: 'liso-fora', cor: y > 1.0 && y < 1.08 ? VERM : OCRE, n });
        K.torno([[0.155, 0], [0.19, 0.08], [0.33, 0.26], [0.47, 0.40], [0.49, 0.44], [0.44, 0.44], [0.30, 0.30], [0.02, 0.24]], { p: [x, 1.18, z], tile: 'liso-fora', cor: BRONZE, n: longe ? 12 : 32 }); if (!longe) for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, c = Math.cos(a), d = Math.sin(a), t = [-d, 0, c]; K.superficie({ tile: 'liso-fora', cor: i % 2 ? AZUL : TURQ, dupla: true, corte: 'trama', nu: 4, nv: 5, f: (u, v) => { const r = 0.17 + 0.36 * Math.pow(v, 0.8) + 0.03 * v * v, w = 0.11 * Math.sin(Math.PI * Math.min(1, 0.22 + v * 0.78)) * (u * 2 - 1); return [x + c * r + t[0] * w, 1.20 + 0.50 * v - Math.abs(w) * 0.12, z + d * r + t[2] * w]; } }); }
        if (K.fogo) K.fogo([x, 1.56, z], { r: 0.38, alto: 0.95 }); } }
    }

    // ---- the lone walls (the court's front, the fore-court of the colossal): the niches at their foot on both faces, the courses, the reeds, the cornice
    for (const e of F.els) { const fino = Math.min(e.x1 - e.x0, e.z1 - e.z0), h = e.y1 - e.y0; if (e.k !== 'bloco' || e.ala || fino > 0.6 || h < 3 || h > 6) continue; const ao = e.x1 - e.x0 > e.z1 - e.z0, cego = T.length === 2 && ao && e.z1 > zF - 0.2 && Math.abs((e.x0 + e.x1) / 2) + (e.x1 - e.x0) / 2 < Math.max(...T.map(t => t.x1)) + 1, L = ao ? e.x1 - e.x0 : e.z1 - e.z0, m = [(e.x0 + e.x1) / 2, (e.z0 + e.z1) / 2], g = 0.03;
      for (const s of [-1, 1]) { const f = (ya, yb, d) => (u, v) => { const a = (u - 0.5) * L * s, y = ya + (yb - ya) * v; return ao ? [m[0] + a, y, m[1] + s * (fino / 2 + d)] : [m[0] + s * (fino / 2 + d), y, m[1] - a]; }; if (cego && s > 0) continue; // (its street face: the pylon stands on it)
        K.superficie({ tile: 'bloco-fora', nu: 1, nv: 1, f: f(e.y0 + 1.05, e.y1 - 0.7, g) }); const fx = (nome, ya, yb, d) => K.superficie({ trim: nome, nu: 1, nv: 1, f: f(ya, yb, d) }); fx('rodape-fora', e.y0, e.y0 + 1.10, g + 0.02); fx('kheker-fora', e.y1 - 0.72, e.y1 - 0.06, g + 0.02); }
      const w = fino / 2 + g + 0.01, l = L / 2, volta = (cego ? [[l, -w], [-l, -w]] : ao ? [[-l, w], [l, w], [l, -w], [-l, -w]] : [[-w, l], [w, l], [w, -l], [-w, -l]]).map(p => [m[0] + p[0], e.y1, m[1] + p[1]]), fechado = !cego, xs = volta.map(p => p[0]), zs = volta.map(p => p[2]); K.varre(toro(0.07, longe ? 3 : 6), volta.map(p => [p[0], p[1] - 0.08, p[2]]), { trim: 'toro-fora', fechado, corte: 'trama' }); K.varre(gola(0.24, 0.50, longe ? 3 : 7), volta.map(p => [p[0], p[1] + 0.05, p[2]]), { trim: 'gola-fora', fechado, corte: 'trama' });
      const a = [Math.min(...xs) - (cego ? 0 : 0.24), Math.min(...zs) - 0.24], b = [Math.max(...xs) + (cego ? 0 : 0.24), Math.max(...zs) + 0.24]; K.superficie({ tile: 'liso-fora', cor: PEDRA, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [a[0] + (b[0] - a[0]) * u, e.y1 + 0.55, b[1] + (a[1] - b[1]) * v] }); }

    // ---- the palms of the court: the trunk in its rings of old stalks, the crown of long leaves, each split to its rib, the hanging dates
    for (const e of F.els) { if (e.k !== 'palmeira') continue; const p = [(e.x0 + e.x1) / 2, e.y0, (e.z0 + e.z1) / 2], h = (e.it && e.it.h) || e.y1 - e.y0 - 0.5, al = Math.max(1.6, ((e.it && e.it.s) || 0.7) * 2.3), na = longe ? 5 : 13, pf = [[0.30, 0], [0.24, 0.10]], nf = longe ? 9 : vasto ? 17 : 24, nl = longe ? 4 : vasto ? 11 : 17; let y = 0.10;
      for (let i = 0; i < na; i++) { const d = (h - 0.10) / na, r = 0.21 - 0.07 * i / na; pf.push([r, y + 0.02], [r + 0.035, y + d * 0.92]); y += d; } pf.push([0.17, h], [0, h + 0.1]); K.torno(pf, { p, tile: 'liso-fora', cor: '#94734a', n: longe ? 6 : 12, corte: 'olho' }); const T = [p[0], p[1] + h, p[2]];
      for (let i = 0; i < nf; i++) { const a = i * 2.39996 + F.dado(7) * 6.28, g = i / nf, sobe = 1.15 - 1.35 * g, cai = 0.9 + 0.5 * g, L = al * (0.86 + 0.24 * ((i * 7) % 5) / 4), c = Math.cos(a), q = Math.sin(a), n2 = nl * 2; // (the young ones stand up, the old ones hang)
        K.superficie({ tile: 'liso-fora', dupla: true, corte: 'olho', cor: i % 3 ? '#5d7f3c' : g > 0.8 ? '#8d8a48' : '#6f9247', nu: n2, nv: 2, f: (u, v) => { const k = Math.round(u * n2), ponta = k % 2, w = (ponta ? 0.30 : 0.05) * Math.pow(Math.sin(Math.PI * Math.min(1, 0.10 + 0.88 * u)), 0.6), m = (v - 0.5) * 2, r = L * u * (1 - 0.18 * u * cai), t = u + (ponta ? 0.05 : 0) * Math.abs(m), yy = L * (sobe * 0.62 * t - cai * 0.72 * t * t); return [T[0] + c * r - q * m * w, T[1] + yy - Math.abs(m) * w * 0.55, T[2] + q * r + c * m * w]; } }); }
      if (!longe) for (let i = 0; i < 4; i++) { const a = i * 1.57 + 0.5; K.torno([[0, -0.62], [0.085, -0.52], [0.11, -0.30], [0.05, -0.05], [0, 0]], { p: [T[0] + Math.cos(a) * 0.30, T[1] - 0.05, T[2] + Math.sin(a) * 0.30], tile: 'liso-fora', cor: '#a2541f', n: 7, corte: 'olho' }); } K.toma(e); }

    // ---- the leaves of the doors
    for (const p of F.portais) { const ry = Math.atan2(p.n ? p.n[0] : 0, p.n ? p.n[1] : 1); K.fecha([p.x, p.y, p.z + (p === portao && T.length ? 0.012 : 0)], ry, p.w, p.h, { lod: vasto && p !== portao ? 1 : lod }); }

    // ---- the flat roofs; the lone flag at the back
    F.cornijas.forEach((e, i) => telhado(F, K, e, i)); for (const m of F.mastros) { if (T.length && m.z0 > T[0].z0 - 1) continue; mastro(F, K, (m.x0 + m.x1) / 2, (m.z0 + m.z1) / 2, Math.min(m.y0, H + Hp + 0.45), 5.2, 0); }

    // ---- the columns, where the form has them (the great porch): a bundle of papyrus, its open flower
    for (const c of F.colunas) { K.toma(c); const r = c.r, n = longe ? 8 : 18, h = c.h, y = c.y, hc = Math.min(1.4, h * 0.18); K.torno([[r * 1.35, 0], [r * 1.35, 0.22], [r * 1.2, 0.26]], { p: [c.x, y, c.z], tile: 'liso-fora', n }); K.torno([[r * 0.80, 0.26], [r * 1.02, 0.95], [r * 1.0, h * 0.5], [r * 0.86, h - hc]], { p: [c.x, y, c.z], tile: 'bloco-fora', n }); if (K.tem('trim', 'rodape-fora')) K.torno([[r * 0.90, 0.27], [r * 1.05, 0.95], [r * 1.045, 1.5]], { p: [c.x, y, c.z], trim: 'gola-fora', n }); K.torno([[r * 0.90, h - hc - 0.5], [r * 0.90, h - hc]], { p: [c.x, y, c.z], tile: 'liso-fora', cor: OCRE, n }); K.torno([[r * 0.86, h - hc], [r * 1.0, h - hc * 0.62], [r * 1.45, h - hc * 0.24], [r * 1.72, h - hc * 0.18], [r * 1.70, h - hc * 0.12], [r * 0.9, h - hc * 0.12]], { p: [c.x, y, c.z], trim: 'gola-fora', n }); K.bloco([c.x - r * 0.8, y + h - hc * 0.13, c.z - r * 0.8, c.x + r * 0.8, y + h, c.z + r * 0.8], { tile: 'liso-fora', cor: PEDRA }); }
    for (const e of F.entablamentos) { K.bloco([e.x0, e.y0, e.z0, e.x1, e.y1, e.z1], { trim: 'signos-fora', base: 'liso-fora', topo: 'liso-fora' }); }

    // ---- the court: the pool with its rim of lotus, the vases of the palms, the obelisks
    for (const e of F.els) { const x = (e.x0 + e.x1) / 2, z = (e.z0 + e.z1) / 2, r = (e.x1 - e.x0) / 2; if (e.k === 'bacia') { K.torno([[r + 0.30, 0], [r + 0.30, 0.10], [r + 0.10, 0.12], [r + 0.07, 0.44], [r + 0.16, 0.50], [r + 0.16, 0.62], [r - 0.12, 0.62], [r - 0.12, 0.45]], { p: [x, e.y0, z], tile: 'liso-fora', cor: PEDRA, n: longe ? 16 : 40 }); if (!longe) K.torno([[r + 0.115, 0.125], [r + 0.088, 0.435]], { p: [x, e.y0, z], trim: 'kheker-fora', n: 40 }); }
      else if (e.k === 'talude' && e.x1 - e.x0 < 2) { K.toma(e); const h = e.y1 - e.y0, w = (e.x1 - e.x0) / 2; const f = (s, c) => (u, v) => { const q = w - 0.18 * v, a = (u * 2 - 1) * q; return [x + s * q + (c ? c * a : 0), e.y0 + h * v, z + (s ? -s * a : c * q)]; }; for (const [s, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { K.superficie({ tile: 'liso-fora', cor: '#b98a72', corte: 'trama', nu: 1, nv: 2, f: f(s, c) }); if (!longe) { const g = f(s, c); K.superficie({ trim: 'signos-fora', cor: '#d8b096', corte: 'trama', nu: 1, nv: 2, f: (u, v) => { const p = g(0.2 + u * 0.6, 0.06 + v * 0.88); return [p[0] + s * 0.012, p[1], p[2] + c * 0.012]; }, uv: (u, v) => { const t = G.Nobre3D.trim('egipcio', 'signos-fora'); return t ? [v * h * 0.88 / (t.len * 0.5 / t.h), t.v[0] + (t.v[1] - t.v[0]) * (1 - u)] : [u, v]; } }); } } K.bloco([x - w - 0.25, e.y0, z - w - 0.25, x + w + 0.25, e.y0 + 0.5, z + w + 0.25], { trim: 'rodape-fora', topo: 'liso-fora', faces: 'xXzZY' }); } }
  }
  Sa.estilo('egipcio', { fora });
})(window.G);
