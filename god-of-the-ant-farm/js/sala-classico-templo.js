'use strict';
// ============================================================
//  The first cities' temple seen from the street — «a casa do
//  machado» (planos/vitrine.md §9; D-1294): the recipe `templo`
//  (js/fachada3d.js, D-1286). A ring of red columns that widen
//  upward, under black cushions; over them the red beam, the half
//  rosettes and the row of beam ends, blue, white and red; the
//  gable in blue where two griffins look at their pillar among the
//  lilies; a roof of painted clay in chevrons, horns of stone along
//  its eaves and one great pair on each head of the ridge, with the
//  gilded double axe between them. In the shade behind the columns
//  the procession goes round the wall, over slabs of gypsum, under
//  the bulls and the shields; over the walk, the ceiling of spirals.
//  The precinct: the wall of running spirals crowned with horns, the
//  altars with hollow sides, the ladies with raised hands on their
//  pedestals; before it the axes on their poles, the bowls of fire,
//  the great jars. Its own pieces: js/nobre-classico-5.js
//  (arte/nobre/povos/classico_templo.py). F.longe: the same things
//  taken, fewer triangles. Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const PI = Math.PI, VERM = '#a63a2a', OCRE = '#d9a441', PRETO = '#26211e', AZUL = '#2e6c8e', CREME = '#fff8ea', BARRO = '#c98a5e', BRONZE = '#8a5c2c';
  const ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d], vezes = (P, k) => P.map(q => [q[0] * k, q[1] * k]);

  // the column that widens upward: the hall's three pieces, the shaft alone drawn out; from afar, turned here. k: its size (1: 0.45 m of radius at its head)
  function coluna(K, x, z, y0, y1, k, o) {
    const at = y => [x, y, z]; if (!o.longe && K.tem('modelo', 'coluna-fuste')) { K.modelo('coluna-base', { p: at(y0), k, corte: 'trama', lod: o.lod }); K.modelo('coluna-fuste', { p: at(y0 + 0.54 * k), k: [k, y1 - y0 - 1.57 * k, k], corte: 'trama', lod: o.lod }); K.modelo('coluna-capitel', { p: at(y1 - 1.03 * k), k, corte: 'trama', lod: o.lod }); return; }
    const n = o.n || 24, t = (P, y, cor, tile) => K.torno(P, { p: at(y), tile: tile || 'reboco-fora', cor, n }), H = y1 - y0; t(vezes([[0.56, 0], [0.56, 0.14], [0.37, 0.20]], k), y0, undefined, 'gesso-fora'); t([[0.37 * k, 0], [0.37 * k, 0.34 * k]], y0 + 0.20 * k, AZUL); t([[0.36 * k, 0], [0.45 * k, H - 1.48 * k]], y0 + 0.53 * k, VERM); t(vezes([[0.46, 0], [0.52, 0.10], [0.47, 0.18]], k), y1 - 1.0 * k, OCRE); t(vezes([[0.47, 0], [0.68, 0.20], [0.66, 0.36], [0.46, 0.46]], k), y1 - 0.82 * k, PRETO);
    const a = 0.66 * k; K.bloco([x - a, y1 - 0.36 * k, z - a, x + a, y1, z + a], { tile: 'reboco-fora', cor: AZUL, faces: 'xXzZy' });
  }

  // an altar with hollow sides, h high, w half its foot; its slab
  function altar(K, x, y, z, w, h, o) {
    const m = o.longe ? 3 : 9; K.bloco([x - w, y, z - w, x + w, y + h * 0.13, z + w], { tile: 'gesso-fora', faces: 'xXzZY' });
    for (let i = 0; i < 4; i++) { const a = i * PI / 2, c = Math.cos(a), d = Math.sin(a); K.superficie({ tile: 'gesso-fora', cor: o.cor || CREME, corte: 'trama', nu: 2, nv: m, f: (u, v) => { const t = 2 * v - 1, q = w * (0.58 + 0.34 * t * t), U = (u - 0.5) * 2 * q; return [x + c * U + d * q, y + h * (0.13 + 0.70 * v), z - d * U + c * q]; } }); }
    K.bloco([x - w * 0.96, y + h * 0.82, z - w * 0.96, x + w * 0.96, y + h * 0.88, z + w * 0.96], { tile: 'reboco-fora', cor: VERM, faces: 'xXzZy' }); K.bloco([x - w * 1.06, y + h * 0.87, z - w * 1.06, x + w * 1.06, y + h, z + w * 1.06], { tile: 'gesso-fora', faces: 'xXzZYy' });
    if (!o.longe && K.tem('modelo', 'medalha')) for (let i = 0; i < 4; i++) { const a = i * PI / 2; K.modelo('medalha', { p: [x + Math.sin(a) * w * 0.60, y + h * 0.26, z + Math.cos(a) * w * 0.60], ry: a, k: h * 0.56, corte: 'trama', lod: 1 }); }
  }

  // the roof: clay in courses, painted in chevrons; its red edges; the stone horns along its eaves
  function telhado(F, K, t, He) {
    const longe = F.longe, m = (t.x0 + t.x1) / 2, meia = (t.x1 - t.x0) / 2, k = (t.y1 - t.y0) / meia, ov = t.ov + 0.40, z0 = t.z0 - 0.34, z1 = t.z1 + 0.34, L = z1 - z0, D = meia + ov, Lm = Math.hypot(D, D * k), c = Math.round(Lm / 0.64), y = d => t.y0 + (meia - d) * k + 0.06, tile = K.tem('tile', 'telha-templo') ? 'telha-templo' : 'reboco-fora', TL = 3.2;
    for (const s of [-1, 1]) {
      const onde = u => (s < 0 ? u : 1 - u), sobe = v => { const t = v * c * 2, j = Math.round(t), a = j >> 1; if (longe || Math.abs(t - j) > 1e-6) return [v, 0]; return j & 1 ? [(a + 0.965) / c, 0] : [a / c, a < c ? 0.045 : 0]; }; // (off its own lines, the plain slope: its normals are the slope's)
      K.superficie({ tile, corte: 'trama', nu: longe ? 2 : Math.round(L / 1.5), nv: longe ? 1 : c * 2, f: (u, v) => { const [q, h] = sobe(v), d = D * (1 - q); return [m + s * d, y(d) + h, z0 + onde(u) * L]; }, uv: (u, v) => [(z0 + onde(u) * L) / TL, sobe(v)[0] * Lm / TL], sh: (u, v) => (longe || !(Math.round(v * c * 2) & 1) ? 1 : 0.72) });
      const X = m + s * D, Y = y(D); K.trave([X - s * 0.04, Y - 0.06, z0], [X - s * 0.04, Y - 0.06, z1], [0.10, 0.20], { trim: 'viga-fora', corte: 'trama' }); K.superficie({ tile: 'reboco-fora', cor: '#d8b48c', corte: 'trama', nu: 1, nv: 1, vira: s > 0, f: (u, v) => { const d = meia - 0.1 + (ov + 0.06) * v; return [m + s * d, y(d) - 0.14, z0 + u * L]; } }); // (its underside, seen from the ground)
      if (K.tem('modelo', 'chifres')) Sa.oficina.classico.chifres(K, [m + s * (D - 0.16), z0], [m + s * (D - 0.16), z1], y(D - 0.16) + 0.02, s * PI / 2, { k: He * 0.62, passo: He * (longe ? 4.4 : 1.5), folga: 0.5, lod: 1 }); }
    const q = longe ? 4 : 10, cu = Array.from({ length: q + 1 }, (_, i) => { const a = PI * (1.12 - 1.24 * i / q); return [Math.cos(a) * 0.24, Math.sin(a) * 0.20]; }); K.varre(cu, [[m, y(0) + 0.02, z0], [m, y(0) + 0.02, z1]], { tile: 'reboco-fora', cor: VERM, corte: 'trama' });
    if (!longe) for (let i = 1, n = Math.round(L / 2.4); i < n; i++) { const z = z0 + L * i / n; K.varre(cu.map(p => [p[0] * 1.16, p[1] * 1.16]), [[m, y(0) + 0.02, z - 0.07], [m, y(0) + 0.02, z + 0.07]], { tile: 'reboco-fora', cor: OCRE, corte: 'trama' }); }
    return { y, z0, z1, m };
  }

  // a gable: the field in blue, the griffins at their pillar, the medallions that lessen toward the corners, the beam ends climbing the two slopes, the great horns and their axe
  function empena(F, K, q, He) {
    const [nx, nz] = q.n, w = q.w / 2, k = q.h / w, longe = F.longe, fr = nz > 0, ry = Math.atan2(nx, nz), P = (u, y, d) => [q.c[0] + nz * u + nx * d, y, q.c[1] - nx * u + nz * d], y = u => q.y + q.h - Math.abs(u) * k, e = 0.60, hd = He * 0.30, lod = longe || !fr ? 1 : 0, T = K.tem;
    const f = (u, v) => { const a = (u - 0.5) * 2 * w; return P(a, q.y + v * Math.max(0.001, q.h - Math.abs(a) * k), 0.02); };
    const M = T('mural', 'timpano') && G.Nobre3D.mural('classico', 'timpano').uv; if (M) K.superficie({ mural: 'timpano', corte: 'trama', nu: 2, nv: 1, f, uv: (u, v) => { const a = Math.abs(2 * u - 1); return [M[0] + (M[2] - M[0]) * a, M[1] + (M[3] - M[1]) * v * (1 - a)]; } }); else K.superficie({ tile: 'reboco-fora', cor: AZUL, corte: 'trama', nu: 2, nv: 1, f });
    const s = 0.34, sobe = (d, dy) => [P(-(w + e), y(w + e) + dy, d), P(0, y(0) + dy, d), P(w + e, y(w + e) + dy, d)]; const base = 0.06;
    K.varre([[0.02, -hd, 0.004], [s * 0.62, -hd, 0.006], [s * 0.62, -0.02, 0.99], [0, -0.02, 0.996]], sobe(0, base), { trim: 'vigas-fora', corte: 'trama' }); K.varre([[0, -0.03, 0.004], [s, -0.03, 0.006], [s, 0.17, 0.99], [-0.06, 0.19, 0.996]], sobe(0, base), { trim: 'meias-fora', corte: 'trama' }); if (!longe) K.varre([[0.02, -hd - 0.10, 0.02], [s * 0.42, -hd - 0.10, 0.03], [s * 0.42, -hd + 0.01, 0.98], [0.02, -hd + 0.01, 0.99]], sobe(0, base), { trim: 'viga-fora', corte: 'trama' });
    const top = q.h - hd - 0.12, kg = q.h * 0.67; if (!(longe && !fr)) for (const g of [-1, 1]) if (T('modelo', 'grifo')) K.modelo(g < 0 ? 'grifo' : 'grifo-esq', { p: P(g * kg * 1.12, q.y + 0.02, 0.06), ry, k: [kg, kg, kg * 0.85], corte: 'trama', lod });
    if (!(longe && !fr)) { const kc = q.h * 0.225, a = kc * 0.72; K.bloco(fr ? [q.c[0] - a, q.y, q.c[1], q.c[0] + a, q.y + 0.10 * q.h, q.c[1] + 0.34] : [q.c[0] - a, q.y, q.c[1] - 0.34, q.c[0] + a, q.y + 0.10 * q.h, q.c[1]], { tile: 'gesso-fora', faces: 'xXzZY' }); coluna(K, P(0, 0, 0.05)[0], P(0, 0, 0.05)[2], q.y + 0.10 * q.h, q.y + top * 0.985, kc, { longe, lod, n: 16 }); }
    if (!longe && !M && T('modelo', 'medalha')) for (const [t, r] of [[0.545, 0.62], [0.665, 0.43], [0.76, 0.28]]) for (const g of [-1, 1]) { const u = t * w, h = (q.h - u * k - (hd + 0.10) * 1.05) * r / 0.62; if (h > 0.18) K.modelo('medalha', { p: P(g * u, q.y + 0.05, 0.02), ry, k: h / 0.80, corte: 'trama', lod: fr ? 0 : 1 }); }
    // (on the head of the ridge)
    const kh = He * 1.55, yh = y(0) + base + 0.16, d = 0.12; if (T('modelo', 'chifres')) { K.bloco([q.c[0] - kh * 0.60, yh - 0.42, (fr ? q.c[1] + d - 0.26 : q.c[1] - d - 0.26), q.c[0] + kh * 0.60, yh, (fr ? q.c[1] + d + 0.26 : q.c[1] - d + 0.26)], { tile: 'gesso-fora', faces: 'xXzZYy' }); K.modelo('chifres', { p: P(0, yh - 0.01, d), ry, k: [kh, kh, kh * 0.9], corte: 'trama', lod: fr && !longe ? 0 : 1 }); }
    if (T('modelo', 'labrys') && (fr || !longe)) K.modelo('labrys', { p: P(0, yh + kh * 0.30, d), ry, k: He * 1.25, corte: 'trama', lod });
  }

  // the precinct's wall: the running spiral between a foot and a coping of gypsum, the horns on it
  function muro(F, K, q) {
    const longe = F.longe, x = q.x1 - q.x0 > q.z1 - q.z0, t = x ? q.z1 - q.z0 : q.x1 - q.x0, c = x || F.parapeitos.length < 4 ? 0 : t, a0 = (x ? q.x0 : q.z0) + c, a1 = (x ? q.x1 : q.z1) - c, m = x ? (q.z0 + q.z1) / 2 : (q.x0 + q.x1) / 2, e = t / 2, h = q.y1 - q.y0, at = (y0, y1, s, o) => K.bloco(x ? [a0 - (s > e ? s - e : 0), q.y0 + y0, m - s, a1 + (s > e ? s - e : 0), q.y0 + y1, m + s] : [m - s, q.y0 + y0, a0, m + s, q.y0 + y1, a1], o), F4 = x ? 'xXzZ' : 'xX';
    at(0, h * 0.17, e + 0.03, { tile: 'gesso-fora', faces: longe ? F4 : F4 + 'Y' }); at(h * 0.17, h * 0.79, e, { trim: 'espiral-fora', faces: F4 }); at(h * 0.785, h * 0.87, e + 0.03, { tile: 'reboco-fora', cor: VERM, faces: F4 }); at(h * 0.865, h, e + 0.08, { tile: 'gesso-fora', faces: longe ? F4 + 'Y' : F4 + 'Yy' });
    if (!K.tem('modelo', 'chifres')) return; const fr = x && q.z0 > 0, fora = x ? (fr ? 0 : PI) : q.x0 > 0 ? PI / 2 : -PI / 2; Sa.oficina.classico.chifres(K, x ? [q.x0, m] : [m, q.z0 + c], x ? [q.x1, m] : [m, q.z1 - c], q.y1 - 0.01, fora, { k: 0.56, passo: longe ? (fr ? 4 : 7) : fr ? 1.25 : 1.75, folga: 0.3, lod: 1 });
  }

  function templo(F, K) {
    const longe = F.longe, lod = longe ? 1 : 0, T = K.tem, Hp = F.cela.y, C = F.cela, S = F.estilobata, Q = F.quintal, L = F.escada; K.toma(F.roupa); K.toma(F.degraus); K.toma(F.portais); K.toma(F.telhados); K.toma(F.entablamentos); K.toma(F.parapeitos); K.toma(F.colunas); if (F.disco) K.toma(F.disco);
    const E = F.entablamentos[0], He = E.y1 - E.y0, ya = E.y0, yR = ya + He * 0.19, yD = yR + He * 0.44, yT = E.y1 - 0.10, teto = ya + He * 0.17, frente = Math.max(...F.colunas.map(c => c.z)), jarro = (x, y, z, k, g, l) => T('modelo', 'jarro-chao') && K.modelo('jarro-chao', { p: [x, y, z], ry: g, k, corte: 'trama', lod: l });

    // ---- the platform: dark blocks between two ledges of gypsum; the paving, its painted border, the painted way in
    for (const k of F.podio) K.parede(k, { de: 0.16, ate: Hp - 0.14, tile: 'pedra-fora', sai: 0.03 }); K.linha('viga-fora', { lados: F.podio, y: 0, h: 0.18, cor: '#6d665f', perfil: [[0.13, 0, 0.004], [0.13, 0.17, 0.7], [0, 0.18, 1]] }); K.linha('rodape-fora', { lados: F.podio, y: Hp - 0.17, h: 0.17, perfil: [[0, 0, 0.14], [0.11, 0.01, 0.20], [0.11, 0.17, 0.70], [0, 0.17, 0.79]] });
    const chao = (r, dy, o) => { if (r[2] - r[0] > 0.02 && r[3] - r[1] > 0.02) K.bloco([r[0], Hp, r[1], r[2], Hp + dy, r[3]], Object.assign({ faces: 'Y' }, o)); }; chao([S.x0, S.z0, S.x1, S.z1], 0.012, { tile: 'gesso' });
    if (Q) for (const r of [[Q.x0, S.z1, Q.x1, Q.z1], [Q.x0, Q.z0, Q.x1, S.z0], [Q.x0, S.z0, S.x0, S.z1], [S.x1, S.z0, Q.x1, S.z1]]) chao(r, 0.009, { tile: 'gesso-fora', cor: '#e9d9c0' });
    if (!longe) { K.cercadura('borda-piso', { r: [S.x0, S.z0, S.x1, S.z1], w: 0.30, y: Hp + 0.017, corte: 'trama' }); if (L && T('tile', 'quadros')) { const n = Math.max(2, Math.floor((L.x1 - L.x0 - 0.5) / 0.6 / 2)) * 0.6, z0 = F.lados['cela-frente'].o[1] + 0.05, z1 = Q ? Q.z1 - 0.1 : S.z1, a = [-n, z0 + 0.3, n, z1 - 0.3]; K.superficie({ tile: 'quadros', corte: 'trama', nu: 6, nv: 12, f: (u, v) => [a[0] + (a[2] - a[0]) * u, Hp + 0.021, a[3] + (a[1] - a[3]) * v], uv: (u, v) => [u * (a[2] - a[0]) / 2.4, v * (a[3] - a[1]) / 2.4] }); K.cercadura('borda-piso', { r: [a[0] - 0.3, z0, a[2] + 0.3, z1], w: 0.30, y: Hp + 0.020, corte: 'trama' }); } }

    // ---- the flight: treads of gypsum, a running wave on every riser; at its sides the bowls of fire
    for (const d of F.degraus) { K.bloco([d.x0, d.y - 0.24, d.z0, d.x1, d.y - 0.045, d.z1 - 0.03], { trim: 'degrau', faces: 'Z' }); K.bloco([d.x0, 0.01, d.z0 - 0.02, d.x1, d.y - 0.045, d.z1 - 0.03], { tile: 'pedra-fora', faces: 'xX' }); K.bloco([d.x0, d.y - 0.05, d.z0 - 0.045, d.x1, d.y + 0.012, d.z1], { tile: 'gesso-fora', faces: longe ? 'ZY' : 'xXZYy' }); }
    const bacia = (x, y, z, k, l) => { if (T('modelo', 'braseiro') && !longe) { K.modelo('braseiro', { p: [x, y, z], k, corte: 'trama', lod: l }); K.fogo([x, y + 1.02 * k, z], { r: 0.30 * k, alto: 0.95 * k }); return; } K.torno(vezes([[0.20, 0], [0.10, 0.10], [0.10, 0.45], [0.30, 0.66], [0.37, 1.00], [0.33, 1.0], [0.02, 0.86]], k), { p: [x, y, z], tile: 'reboco-fora', cor: BRONZE, n: 24 }); K.fogo([x, y + 1.02 * k, z], { r: 0.30 * k, alto: 0.95 * k }); };
    if (L) for (const s of [-1, 1]) { const w = 0.62, x = s > 0 ? L.x1 + w + 0.08 : L.x0 - w - 0.08, z0 = L.z0 + 0.03, z1 = Math.min(L.z1 - 0.04, z0 + 1.45), h = Math.max(0.62, L.h * 0.86), b = (a, y0, y1, o) => K.bloco([x - w - a, y0, z0, x + w + a, y1, z1 + a], o); b(0.05, 0.01, 0.13, { tile: 'pedra-fora', faces: 'xXZY' }); b(0, 0.12, h - 0.11, { trim: 'meias-fora', faces: 'xXZ' }); b(0.05, h - 0.12, h, { tile: 'gesso-fora', faces: 'xXZYy' }); bacia(x, h, (z0 + z1) / 2, 1.22, lod); }

    // ---- before the podium, where nobody walks: the double axes on their poles, the jars
    const zf = F.lados[F.podio.find(k => F.lados[k].n[1] > 0.9)].o[1]; if (L) for (const s of [-1, 1]) {
      const lim = F.L / 2 - 0.8, dama = F.itens.reduce((m, i) => (i.kind === 'estatua' && i.z > 0 ? Math.max(m, Math.abs(i.x)) : m), 0), x = s * Math.min(lim, Math.max(S.x1 + 0.55, dama + 1.55)), z = zf + 0.62, H = Hp + F.arq * 0.80, r = 0.055 + He * 0.014, anel = (y, h, cor, m) => K.torno([[r * m, 0], [r * m, h]], { p: [x, y, z], tile: 'reboco-fora', cor, n: longe ? 10 : 18 }); for (const [a, y0, y1] of [[0.46, 0, 0.26], [0.34, 0.25, 0.50], [0.22, 0.49, 0.74]]) K.bloco([x - a, y0 + 0.01, z - a, x + a, y1, z + a], { tile: 'gesso-fora', faces: 'xXzZY' });
      // (cream, banded in blue and red: the columns behind it are red)
      K.torno([[r * 1.25, 0.72], [r, H]], { p: [x, 0, z], tile: 'reboco-fora', cor: CREME, n: longe ? 10 : 18 }); if (!longe) for (let y = 1.15, i = 0; y < H - 0.5; y += 0.62, i++) anel(y, 0.24, i & 1 ? VERM : AZUL, 1.33 - 0.25 * y / H); K.torno([[r * 1.0, 0], [r * 1.8, 0.05], [r * 1.8, 0.13], [r * 1.0, 0.18]], { p: [x, H - 0.16, z], tile: 'reboco-fora', cor: OCRE, n: longe ? 10 : 18 }); if (T('modelo', 'labrys')) K.modelo('labrys', { p: [x, H - 0.05, z], ry: 0, k: He * 0.95, corte: 'trama', lod });
      for (const [dx, k] of [[1.30, 1.35], [2.25, 1.10], [3.05, 0.92]]) if (Math.abs(x) - dx > L.x1 + 1.75) jarro(x - s * dx, 0.01, zf + 0.60, k, PI / 2 + dx, 1); }

    // ---- the walls behind the columns: slabs of gypsum, a band of spirals, the painted country with the procession, the bulls and the shields under the ceiling
    const paredes = [...F.corpo, ...(F.antas || [])], alto = teto - Hp, grande = alto > 6, yA = 1.64, hTop = grande ? 1.30 : 0.40, yB = alto - hTop - 0.03, kM = Math.min(1.32, (yB - 0.12 - yA) / 3.8), yM = yA + 3.8 * kM; const nome = grande ? 'escudos' : 'discos';
    for (const k of paredes) K.parede(k, { de: 0.22, ate: 1.35, tile: 'ortostato', sai: 0.05, corte: 'trama' });
    const V = F.lados['cela-frente'], porta = V.vaos.find(v => v.tipo === 'porta'), wB = porta ? Math.min(0.42, (porta.u1 - porta.u0) * 0.17) : 0, u0 = porta ? porta.u0 - wB : 0, u1 = porta ? porta.u1 + wB : 0;
    K.linha('rodape', { lados: paredes, y: 0, h: 0.24, sai: 0.09, corte: 'trama' }); K.linha('espiral', { lados: paredes, y: 1.34, h: 0.30, sai: 0.075, corte: 'trama' }); K.linha('moldura', { lados: paredes, y: yB - 0.10, h: 0.12, sai: 0.07, corte: 'trama', sem: porta ? { 'cela-frente': [{ u0: u0 - 0.2, u1: u1 + 0.2, y0: 0, y1: yB }] } : undefined }); K.linha(nome, { lados: paredes, y: yB, h: hTop, sai: 0.05, corte: 'trama' });
    // (a stretch of painted wall from u0 to u1, y0 to y1: the rolling country, or a mural of its own size; `de`: where the country's 3.5 m begin; at: the mural's left edge)
    const pinta = (W, a, b, y0, y1, o) => { if (b - a < 0.03 || y1 - y0 < 0.03) return; const w = 7 * kM, h = 3.8 * kM, m = o.mural; K.superficie({ [m ? 'mural' : 'tile']: m || 'ondas-fresco', corte: 'trama', nu: 2, nv: 2, f: (u, v) => ponto(W, a + (b - a) * u, y0 + (y1 - y0) * v, 0.02), uv: (u, v) => [(a + (b - a) * u - o.at) / (m ? w : w / 2), Math.min(0.998, (y0 + (y1 - y0) * v - yA) / h)], sh: (u, v) => 1 - 0.22 * Math.exp(-(1 - v) * (y1 - y0) / 0.4) }); };
    const MUR = { 'cela-fundo': 'lirios', 'cela-esq': 'procissao', 'cela-dir': 'procissao' }; for (const k of paredes) { const W = F.lados[k], l = W.len / 2;
      if (k === 'cela-frente' && porta) { const c = 3.5 * kM; for (const s of [-1, 1]) { const a = s < 0 ? -l : u1, b = s < 0 ? u0 : l, r = b - a, cabe = r > 2.12 * kM, d = Math.min(c, r); // (either side of the door a griffin that looks at it, cut to the wall's width round the beast)
          if (!cabe) { pinta(W, a, b, yA, yM, { at: a }); continue; } const x = s < 0 ? Math.min(0.86 * kM, c - d) : Math.max(0, 2.64 * kM - d), at = s < 0 ? b - d - x : a - x - c; pinta(W, s < 0 ? b - d : a, s < 0 ? b : a + d, yA, yM, { mural: 'lirios', at }); if (r > d + 0.03) pinta(W, s < 0 ? a : a + d, s < 0 ? b - d : b, yA, yM, { at }); } pinta(W, u0, u1, porta.y1 + wB - 0.02, yM, { at: 0 }); }
      else { const m = MUR[k], w = 3.5 * kM; if (m && W.len > 7 * kM - 0.02) { pinta(W, -w, w, yA, yM, { mural: m, at: -w }); pinta(W, -l, -w, yA, yM, { at: -w }); pinta(W, w, l, yA, yM, { at: -w }); } else pinta(W, -l, l, yA, yM, { at: -l }); }
      if (yB - 0.08 - yM > 0.05) K.parede(k, { de: yM, ate: yB - 0.08, tile: 'gesso', cor: CREME, sai: 0.02, corte: 'trama' }); }

    // ---- over the walk: the red beam's inner face, the ceiling of spirals
    const xs = [...new Set(F.colunas.filter(c => c.papel === 'peristilo').map(c => c.x))].sort((a, b) => a - b), w = 2 * (E.x1 - xs[xs.length - 1]), viga = { tile: 'reboco-fora', cor: VERM }; K.bloco([E.x0, ya, E.z1 - w, E.x1, teto, E.z1], Object.assign({ faces: 'zy' }, viga)); K.bloco([E.x0, ya, E.z0, E.x1, teto, E.z0 + w], Object.assign({ faces: 'Zy' }, viga)); K.bloco([E.x0, ya, E.z0 + w, E.x0 + w, teto, E.z1 - w], Object.assign({ faces: 'Xy' }, viga)); K.bloco([E.x1 - w, ya, E.z0 + w, E.x1, teto, E.z1 - w], Object.assign({ faces: 'xy' }, viga));
    const zP = V.o[1], a0 = F.antas ? F.lados['anta-esq'].o[0] : C.x0, a1 = F.antas ? F.lados['anta-dir'].o[0] : C.x1; for (const r of [[E.x0 + w, E.z0 + w, C.x0, E.z1 - w], [C.x1, E.z0 + w, E.x1 - w, E.z1 - w], [C.x0, E.z0 + w, C.x1, C.z0], [C.x0, C.z1, C.x1, E.z1 - w], [a0, zP, a1, C.z1]]) if (r[2] - r[0] > 0.3 && r[3] - r[1] > 0.3) K.bloco([r[0], teto, r[1], r[2], teto + 0.04, r[3]], { tile: 'teto-espiral', faces: 'y' });

    // ---- the columns
    for (const c of F.colunas) {
      if (c.papel === 'anta' && Math.abs(c.x) > Math.min(-C.x0, C.x1) - 0.8) { const r = c.r + 0.03, q = (a, y0, y1, o) => K.bloco([c.x - r - a, c.y + y0, c.z - r - a, c.x + r + a, c.y + y1, c.z + r + a], o), h = c.h; q(0.07, 0.005, 0.24, { trim: 'rodape', topo: 'gesso-fora', faces: 'xXzZY' }); q(0, 0.24, h - 0.62, { tile: 'reboco-fora', cor: CREME, faces: 'xXzZ' }); for (const [i, j] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const m = r - 0.045; K.bloco([c.x + i * m - 0.055, c.y + 1.62, c.z + j * m - 0.055, c.x + i * m + 0.055, c.y + h - 0.60, c.z + j * m + 0.055], { tile: 'reboco-fora', cor: VERM, faces: 'xXzZ' }); } q(0.03, 1.34, 1.64, { trim: 'espiral', topo: 'gesso-fora', base: 'gesso-fora' }); q(0.03, h - 0.62, h - 0.28, { trim: 'rosas-fora', topo: 'gesso-fora', base: 'gesso-fora' }); q(0.10, h - 0.28, h, { tile: 'reboco-fora', cor: AZUL, faces: 'xXzZy' }); continue; }
      const perto = !longe && (c.papel === 'anta' || (c.z > frente - 0.6 && Math.abs(c.x) < 5.4)); coluna(K, c.x, c.z, c.y + 0.004, c.y + c.h, c.r / 0.42, { longe, lod: perto ? 0 : 1, n: 14 }); }

    // ---- what lies on them: the red beam, the half rosettes, the row of beam ends
    const volta = y => [[E.x0, y, E.z1], [E.x1, y, E.z1], [E.x1, y, E.z0], [E.x0, y, E.z0]], hR = yD - yR, hD = yT - yD; K.varre([[-0.02, 0, 0.004], [0.13, 0, 0.02], [0.13, yR - ya, 0.98], [0, yR - ya, 0.996]], volta(ya), { trim: 'viga-fora', fechado: true });
    K.varre([[0.05, 0, 0.002], [0.07, 0, 0.004], [0.07, hR, 0.996], [0, hR, 0.998]], volta(yR), { trim: 'rosetas', fechado: true }); K.varre([[0.06, 0, 0.002], [0.22, 0, 0.004], [0.22, hD, 0.996], [0, hD, 0.998]], volta(yD), { trim: 'vigas-fora', fechado: true }); K.varre([[0, 0, 0.004], [0.30, 0, 0.01], [0.30, 0.13, 0.98], [0, 0.13, 0.99]], volta(yT - 0.01), { trim: 'viga-fora', fechado: true });

    // ---- the roof and its two gables
    if (F.frontao) telhado(F, K, F.frontao, He); for (const q of F.empenas) empena(F, K, q, He);

    // ---- the great door: its frame of rosettes, over it the horns on their shelf
    for (const p of F.portais) { if (porta) { K.moldura('cela-frente', porta, { trim: 'batente', w: wB, sai: 0.16, corte: 'trama' }); const y = p.y + p.h + wB, h = p.w * 0.40; K.bloco([p.x + u0 - 0.10, y - 0.01, p.z, p.x + u1 + 0.10, y + 0.14, p.z + 0.30], { trim: 'meias-fora', topo: 'gesso-fora', base: 'gesso-fora', faces: 'xXZYy' }); if (T('modelo', 'chifres') && y + 0.14 + h < Hp + yB - 0.05) K.modelo('chifres', { p: [p.x, y + 0.13, p.z + 0.15], ry: 0, k: [h, h, 0.75], corte: 'trama', lod }); } K.fecha([p.x, p.y, p.z], 0, p.w, p.h, { lod }); }

    // ---- the precinct: its wall, the altars, the ladies on their pedestals, the cypresses in their jars
    for (const q of F.parapeitos) muro(F, K, q);
    for (const it of F.itens) {
      if (it.kind === 'altar') { K.toma(it); altar(K, it.x, it.y, it.z, 0.40, 0.80, { longe }); const k = 0.62; K.torno(vezes([[0.26, 0], [0.24, 0.06], [0.14, 0.12], [0.14, 0.20], [0.40, 0.30], [0.60, 0.48], [0.64, 0.62], [0.70, 0.64], [0.70, 0.69], [0.60, 0.69], [0.48, 0.52], [0.02, 0.44]], k), { p: [it.x, it.y + 0.80, it.z], tile: 'reboco-fora', cor: F.tem('bronze') ? BRONZE : '#5a4a40', n: 30 }); K.fogo([it.x, it.y + 0.80 + 0.58 * k, it.z], { r: 0.30, alto: 0.78 }); }
      else if (it.kind === 'estatua') { const b = F.els.find(q => q.id === it.ids[0]), e = F.els.find(q => q.id === it.ids[1]); if (!b || b.k !== 'bloco') continue; K.toma(b); const q = (a, y0, y1, o) => K.bloco([b.x0 - a, y0, b.z0 - a, b.x1 + a, y1, b.z1 + a], o); q(0.06, b.y0, b.y0 + 0.14, { tile: 'pedra-fora', faces: 'xXzZY' }); q(-0.01, b.y0 + 0.14, b.y1 - 0.13, { trim: 'espiral-fora', faces: 'xXzZ' }); q(0.05, b.y1 - 0.14, b.y1, { tile: 'gesso-fora' }); if (e && T('modelo', 'estatua-senhora')) { K.toma(e); K.modelo('estatua-senhora', { p: [it.x, b.y1, it.z], ry: 0, corte: 'trama', lod: longe || it.z < 0 ? 1 : 0 }); } }
      else if (it.kind === 'cipreste') { const r = 0.45, m = { p: [it.x, it.y, it.z], n: 26 }; K.torno([[r * 0.72, 0], [r * 0.74, 0.04], [r * 0.90, 0.16]], Object.assign({ tile: 'reboco-fora', cor: BARRO }, m)); K.torno([[r * 0.90, 0.15], [r * 1.06, 0.60]], Object.assign({ trim: 'espiral-fora' }, m)); K.torno([[r * 1.06, 0.59], [r * 1.16, 0.62], [r * 1.16, 0.72], [r * 0.92, 0.72], [r * 0.82, 0.62], [0.02, 0.60]], Object.assign({ tile: 'reboco-fora', cor: BARRO }, m)); } }
  }
  Sa.estilo('classico', { templo });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.classico = Object.assign(Sa.oficina.classico || {}, { altar, muro, colunaDoSalao: coluna }); // (for the people's other buildings)
})(window.G);
