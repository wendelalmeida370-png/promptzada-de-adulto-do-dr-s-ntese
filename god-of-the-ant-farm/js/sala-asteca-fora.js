'use strict';
// ============================================================
//  The outside of an Aztec palace — «o jaguar e as plumas»
//  (planos/vitrine.md §7, §9): the platform of sloping stone
//  under its framed band of discs, the flight between two plumed
//  serpents whose bodies are the balustrades, the warriors of
//  the eagle and of the jaguar marching round the walls, the
//  serpents among flowers over them, the great stepped fret in
//  white stucco, the merlons of cut shell; the square pillars of
//  the porch and, over them, the sun between two serpents.
//  The pieces: arte/nobre/povos/asteca_fora.py → js/nobre-asteca-3.js.
//  F and K: js/fachada3d.js. Only drawn; pure of F.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const VERM = '#a63525', SANGUE = '#7c2219', REB = '#efe6d2', TURQ = '#2a9d9a', OCRE = '#d79a35', CEDRO = '#6f3f24', PISO = '#d8c6a4', ESCURO = '#1a1210';
  const N3 = () => G.Nobre3D, ponto = (V, u, y, d) => [V.o[0] + V.u[0] * u + V.n[0] * d, V.y + y, V.o[1] + V.u[1] * u + V.n[1] * d], giro = V => Math.atan2(V.n[0], V.n[1]);
  // (a strip's picture over a face told by its metres: s along it, v across, larg its width)
  const ao = (nome, s, v, larg, fase) => { const T = N3().trim('asteca', nome); return T ? [(fase || 0) + s / (T.len * larg / T.h), T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)] : [s, v]; };
  const caixa = (s, h, p) => [[p || 0, 0], [s, 0], [s, h], [p || 0, h]];

  // a block of six flat faces, for what the eye does not reach (the kit's has its edges eased, eight times the triangles)
  function cubo(K, [x0, y0, z0, x1, y1, z1], q) {
    const R = { x: [[x0, z0], [x0, z1], z1 - z0], X: [[x1, z1], [x1, z0], z1 - z0], z: [[x1, z0], [x0, z0], x1 - x0], Z: [[x0, z1], [x1, z1], x1 - x0] }, o = { cor: q.cor, corte: q.corte, nu: 1, nv: 1 }, h = y1 - y0;
    for (const f of q.faces || 'xXzZY') { const L = R[f]; if (L) K.superficie(Object.assign({ f: (u, v) => [L[0][0] + (L[1][0] - L[0][0]) * u, y0 + h * v, L[0][1] + (L[1][1] - L[0][1]) * u] }, o, q.trim ? { trim: q.trim, uv: (u, v) => ao(q.trim, L[2] * (u - 0.5), v, h) } : { tile: q.tile })); else K.superficie(Object.assign({}, o, q.topo || {}, { tile: q.tile || 'reboco-fora', f: (u, v) => [x0 + (x1 - x0) * u, f === 'Y' ? y1 : y0, f === 'Y' ? z1 + (z0 - z1) * v : z0 + (z1 - z0) * v] })); } }

  // what is free of a face between two heights: [a, b] the stretches that no opening (nor its frame) crosses
  function livres(V, y0, y1, m, borda) { let L = [[-V.len / 2 + borda, V.len / 2 - borda]]; for (const v of V.vaos) { if (v.y0 - m >= y1 || v.y1 + m <= y0) continue; L = L.flatMap(([a, b]) => (v.u1 + m <= a || v.u0 - m >= b ? [[a, b]] : [[a, v.u0 - m], [v.u1 + m, b]])); } return L.filter(([a, b]) => b - a > 0.05); }
  // as many things w wide as fit in each stretch, evenly, no more than one every passo
  function reparte(L, w, passo) { const out = []; for (const [a, b] of L) { const n = Math.floor((b - a + (passo - w)) / passo); for (let i = 0; i < n; i++) out.push(a + (b - a) * (i + 0.5) / n); } return out; }

  // the sloping foot: dark stones set in mortar, leaning in from s0 to s1; it goes round the corners and stops at the doors
  function talude(K, V, y0, y1, s0, s1, tile, cor) {
    const L = V.len / 2, c = V.cantos; for (const [a, b] of livres(V, y0, y1, 0.16, 0)) { const e = (k, s) => (k ? (Math.abs(b - L) < 1e-3 ? L - c[1] * s : b) : (Math.abs(a + L) < 1e-3 ? -L + c[0] * s : a));
      K.superficie({ tile, cor, nu: 1, nv: 1, f: (u, v) => { const s = s0 + (s1 - s0) * v; return ponto(V, e(0, s) + (e(1, s) - e(0, s)) * u, y0 + (y1 - y0) * v, s); }, uv: (u, v) => { const s = s0 + (s1 - s0) * v; return [(e(0, s) + (e(1, s) - e(0, s)) * u) / 2, (y0 + (y1 - y0) * v) / 2]; } }); } }

  // a painted panel on a face: its relief near, its picture flat from afar
  function quadro(F, K, V, nome, u, y, w, h, k, vira, lod, sai) {
    if (lod < 2) { K.modelo('painel-' + nome + (vira ? '-2' : ''), { p: ponto(V, u, y, sai || 0.03), ry: giro(V), k, corte: 'olho', lod }); return; }
    const M = K.tem('mural', nome + '-fora') && N3().mural('asteca', nome + '-fora'); if (!M) return; const q = M.uv, d = (sai || 0.03) + 0.03; K.superficie({ mural: nome + '-fora', nu: 1, nv: 1, f: (a, c) => ponto(V, u + (a - 0.5) * w * k, y + h * k * c, d), uv: (a, c) => { const t = vira ? 1 - a : a; return [q[0] + (q[2] - q[0]) * t, q[1] + (q[3] - q[1]) * c]; } });
  }

  // a frame of beads laid flat round an opening
  function aro(K, V, v, w, d) { const faixa = (f, L) => K.superficie({ trim: 'contas-fora', nu: 1, nv: 1, f, uv: (a, c) => ao('contas-fora', L * (a - 0.5), c, w) }); const h = v.y1 - v.y0, l = v.u1 - v.u0;
    faixa((a, c) => ponto(V, v.u0 - w + (l + 2 * w) * a, v.y1 + w * c, d), l + 2 * w); if (v.tipo !== 'porta') faixa((a, c) => ponto(V, v.u0 - w + (l + 2 * w) * a, v.y0 - w + w * c, d), l + 2 * w); for (const s of [0, 1]) faixa((a, c) => ponto(V, (s ? v.u1 + w : v.u0) - w * c, v.y0 + h * a, d), h); }

  // a square pillar of the porch: its stepped foot, the panel at the eye's height on every face, the bands, the jewel, the corbels
  function pilar(F, K, c, i) {
    const longe = F.longe, perto = !longe && Math.abs(c.x) < 7.5, bl = perto ? K.bloco : (a, q) => cubo(K, a, q), x = c.x, z = c.z, y = c.y, s = Math.max(0.36, c.r - 0.03), H = c.h; const b = (a, y0, y1, q) => (y0 > 4.2 ? (e, g) => cubo(K, e, g) : bl)([x - a, y + y0, z - a, x + a, y + y1, z + a], Object.assign({ faces: 'xXzZ' }, q)); const w = s * 2 / 0.85, t = 2.9 * w, y0 = 0.40;
    b(s + 0.10, 0, 0.22, { tile: 'reboco-fora', cor: SANGUE, faces: 'xXzZY' }); b(s + 0.05, 0.22, 0.40, { trim: 'cordao-fora', faces: 'xXzZY' }); b(s - 0.012, y0, H - 1.30, { tile: 'reboco-fora', cor: VERM });
    const V = [[0, 1], [1, 0], [0, -1], [-1, 0]].map(n => ({ o: [x + n[0] * (s - 0.012), z + n[1] * (s - 0.012)], u: [n[1], -n[0]], n, y, len: s * 2, vaos: [], cantos: [-1, -1] }));
    V.forEach((P, k) => quadro(F, K, P, k % 2 ? 'pilar2' : 'pilar', 0, y0, 0.85, 2.9, w, (x > 0) !== (k > 1), longe || k === 2 || (!perto && k) ? 2 : k === 0 && perto ? 0 : 1, 0.004));
    const a = y0 + t; b(s + 0.05, a, a + 0.12, { trim: 'contas-fora', faces: 'xXzZYy' }); b(s + 0.02, a + 0.12, a + 0.52, { trim: 'grega-fora' }); b(s + 0.05, a + 0.52, a + 0.64, { trim: 'contas-fora', faces: 'xXzZYy' });
    const m = (a + 0.64 + H - 1.42) / 2, kd = Math.min(0.56, (H - 1.42 - a - 0.70) / 1.38); if (kd > 0.3 && !longe) V.forEach((P, k) => { if (k !== 2 && (perto || !k)) K.modelo('disco-fora', { p: ponto(P, 0, m - 0.70 * kd, 0.0), ry: giro(P), k: [kd, kd, kd], corte: 'olho', lod: 1 }); });
    b(s + 0.05, H - 1.42, H - 1.28, { trim: 'cordao-fora', faces: 'xXzZYy' }); b(s + 0.03, H - 1.28, H - 0.86, { trim: 'plumas-fora' }); b(s + 0.13, H - 0.86, H - 0.46, { trim: 'grega-fora', faces: 'xXzZy' }); b(s + 0.24, H - 0.46, H, { trim: 'discos-fora', faces: 'xXzZy' });
  }

  // the merlons along a line of the roof: cut shells, one every pace
  function ameias(K, V, y, d, k, lod, passo, de, ate) { const a = de === undefined ? -V.len / 2 : de, b = ate === undefined ? V.len / 2 : ate, n = Math.max(1, Math.round((b - a) / passo)); for (let i = 0; i < n; i++) K.modelo('ameia', { p: ponto(V, a + (b - a) * (i + 0.5) / n, y, d), ry: giro(V), k, corte: 'trama', lod }); }

  // a pot of flowers: a clay bowl, a round of leaves, the open flowers about it
  function vaso(F, K, x, y, z, r) {
    const n = F.longe ? 6 : 14, t = y + r * 1.15; K.torno([[r * 0.62, 0], [r * 0.62, 0.03], [r * 0.52, 0.05], [r * 0.98, r * 0.95], [r * 1.10, r * 1.0], [r * 1.10, r * 1.15], [r * 0.92, r * 1.15]], { p: [x, y, z], tile: 'reboco-fora', cor: '#a4552d', n }); K.torno([[r * 0.80, 0], [r * 1.32, r * 0.45], [r * 1.38, r * 0.85], [r * 1.05, r * 1.40], [r * 0.45, r * 1.70], [0.005, r * 1.76]], { p: [x, t - 0.02, z], tile: 'reboco-fora', cor: '#2f6a35', n });
    if (!F.longe) for (const [m, h, d, f] of (F.tipo === 'palacio' ? [[7, 0.42, 1.30, 0], [6, 1.02, 1.18, 0.5]] : [[5, 0.42, 1.30, 0], [4, 1.02, 1.18, 0.5]])) for (let i = 0; i < m; i++) { const a = (i + f) * 2 * Math.PI / m, k = r * 0.62; K.modelo('disco-fora', { p: [x + Math.sin(a) * r * d, t + r * h - 0.70 * k, z + Math.cos(a) * r * d], ry: a, k, corte: 'trama', lod: 1, cor: i % 2 ? '#ffd27a' : '#ffb0a0' }); } }

  // a banner of plumes on its pole of cedar
  function estandarte(F, K, x, y, z, k, pe, lod) {
    const n = F.longe ? 6 : 12, t = y + pe; K.torno([[0.20, 0], [0.20, 0.10], [0.12, 0.16], [0.075, 0.18], [0.060, pe + 3.45 * k]], { p: [x, y, z - 0.09], tile: 'reboco-fora', cor: CEDRO, n }); if (!F.longe) for (const h of [0.55, 0.62, 0.69]) K.torno([[0.07, 0], [0.095, 0.02], [0.07, 0.05]], { p: [x, y + h, z - 0.09], tile: 'reboco-fora', cor: OCRE, n });
    K.modelo('estandarte', { p: [x, t, z], k, corte: 'trama', lod: F.longe ? 1 : lod || 0 });
  }

  function fora(F, K) {
    const imenso = F.tipo === 'palacio_colossal', longe = F.longe, H = F.H, vasto = F.tipo !== 'palacio'; const Hp = F.podio.length ? F.lados[F.podio[0]].h : 0; const B = longe ? (a, q) => cubo(K, a, q) : K.bloco;
    K.toma(F.roupa); K.toma(F.degraus); K.toma(F.cornijas); K.toma(F.portais); K.toma(F.mastros); K.toma(F.entablamentos); K.toma(F.colunas); K.toma(F.parapeitos);
    const ornato = F.els.filter(e => (e.k === 'bloco' || e.k === 'bola') && !e.ala && e.y0 >= Hp + H + 0.4 && e.x1 - e.x0 < 0.8); K.toma(ornato);

    // ---- the platform: the slope of stones, over it the framed band that stands out, full of discs
    const pod = F.podio, hs = Hp * 0.56; for (const k of pod) talude(K, F.lados[k], 0, hs, 0.27, 0.10, 'pedra-fora', '#e4d8c6');
    if (pod.length) { K.linha('contas-fora', { lados: pod, y: hs - 0.02, h: 0.12, perfil: caixa(0.20, 0.12) }); K.linha('discos-fora', { lados: pod, y: hs + 0.10, h: Hp - hs - 0.10, perfil: [[0, 0], [0.25, 0], [0.25, Hp - hs - 0.10], [0, Hp - hs - 0.10]] }); }

    // ---- the walls, one order all round: the stones at the foot, the march of the warriors, the serpent that runs round the palace, the discs, the
    // serpents among flowers, the fret
    const yc = H - 1.56, yg = yc + 0.14, yp = H - 0.46; const y1 = 0.78, y2 = 3.80, y3 = 4.16, y4 = yc - 2.02;
    for (const grupo of [F.corpo, F.patio]) { if (!grupo.length) continue; const patio = grupo === F.patio;
      for (const k of grupo) { const V = F.lados[k], frente = V.n[1] > 0.5; if (longe && vasto && !frente && !patio) { K.parede(k, { de: 0.66, ate: yc, tile: 'reboco-fora', cor: VERM, sai: 0.012 }); talude(K, V, 0, 0.66, 0.18, 0.06, 'pedra-fora', '#e4d8c6'); continue; }
        talude(K, V, 0, 0.66, 0.18, 0.06, 'pedra-fora', '#e4d8c6'); K.parede(k, { de: y1, ate: y2, tile: 'reboco-fora', cor: VERM, sai: 0.012 }); K.parede(k, { de: y3, ate: y4, tile: 'reboco-fora', cor: REB, sai: 0.012 }); K.parede(k, { de: y4, ate: yc, tile: 'reboco-fora', cor: VERM, sai: 0.012 });
        const lod = longe ? 2 : frente && !patio ? 0 : vasto && !patio && !frente ? 2 : 1;
        // (the warriors come from either end toward the middle, an eagle, a jaguar)
        const G1 = reparte(livres(V, y1, y2, 0.16, 0.04), 1.72, vasto ? 2.5 : 2.05); const ala = V.len < 8 && !patio, dir = V.o[0] > 0; G1.forEach((u, i) => quadro(F, K, V, (ala ? i + (dir ? 1 : 0) : u > 0 ? G1.length - 1 - i : i) % 2 ? 'onca' : 'aguia', u, y1 + 0.05, 1.72, 2.9, 1, ala ? dir : u > 0, imenso && !lod && Math.abs(u) > 9 ? 1 : lod));
        if (!longe) for (const [a, b] of livres(V, y1, y2, 0.16, 0.04)) { const X = G1.filter(u => u > a && u < b); for (let i = 0; i + 1 < X.length; i++) if (X[i + 1] - X[i] > 2.15) { const m = (X[i] + X[i + 1]) / 2, w = Math.min(0.30, X[i + 1] - X[i] - 1.80); K.superficie({ trim: 'grega-fora', nu: 1, nv: 1, f: (p, q) => ponto(V, m - w / 2 + w * p, y1 + 0.05 + 2.9 * q, 0.05), uv: (p, q) => ao('grega-fora', 2.9 * q, 1 - p, w) }); } }
        // (and under a window that opens among them, a disc of its own)
        if (!(longe && !frente)) for (const v of V.vaos) if (v.tipo !== 'porta' && v.y0 > y1 + 1.6 && v.y0 < y2) K.modelo('disco-fora', { p: ponto(V, (v.u0 + v.u1) / 2, (y1 + v.y0 - 0.14) / 2 - 0.70 * 0.86, 0.012), ry: giro(V), k: 0.86, corte: 'olho', lod: longe || !frente || patio || imenso ? 1 : 0 });
        // (the discs between the windows, on the white)
        const kd = Math.min(1, (y4 - y3 - 0.12) / 1.40); if (kd > 0.5 && !(longe && !(frente && !patio))) for (const u of reparte(livres(V, y3, y4, 0.24, 0.15), 1.4 * kd, imenso && !frente ? 4.6 : vasto ? 2.2 : 1.75)) K.modelo('disco-fora', { p: ponto(V, u, (y3 + y4) / 2 - 0.70 * kd, 0.012), ry: giro(V), k: kd, corte: 'olho', lod: longe || !frente || patio || imenso ? 1 : 0 });
        // (the great serpents)
        for (const [a, b] of livres(V, y4, yc, 0.20, 0.12)) { const L = b - a, n = Math.max(1, Math.floor(L / 4.5)), ks = Math.min(1, (L / n - 0.1) / 4.4); if (ks < 0.50) { if (longe && !frente) continue; const kp = 0.655, m = Math.min(3, Math.max(1, Math.floor(L / 0.78))); if (L > 0.6) for (let i = 0; i < m; i++) quadro(F, K, V, (i + (a > 0)) % 2 ? 'pilar' : 'pilar2', a + L * (i + 0.5) / m, y4 + 0.05, 0.85, 2.9, kp, a > 0, longe ? 2 : 1); continue; } for (let i = 0; i < n; i++) { const u = a + L * (i + 0.5) / n; quadro(F, K, V, 'serpente', u, y4 + 0.03 + 0.98 * (1 - ks), 4.4, 1.96, ks, u > 0.01 || (Math.abs(u) < 0.01 && i % 2), !frente && !patio ? 2 : imenso && !lod ? 1 : lod); } }
        // (the stepped fret, in the round over its red ground)
        K.parede(k, { de: yg, ate: yp, tile: 'reboco-fora', cor: SANGUE, sai: 0.012 }); if (imenso ? longe || !frente : longe && !frente) K.linha('grega-fora', { lados: [k], y: yg + 0.04, h: yp - yg - 0.06, sai: 0.03 }); else { const n = Math.max(1, Math.round(V.len / 1.06)), e = V.len / n; for (let i = 0; i < n; i++) K.modelo('greca-coroa', { p: ponto(V, -V.len / 2 + e * (i + 0.5), yg + 0.06, 0.012), ry: giro(V), k: [e / 1.06, (yp - yg - 0.12) / 0.83, 1], corte: 'olho' }); }
      }
      K.linha('cordao-fora', { lados: grupo, y: 0.65, h: 0.14, perfil: caixa(0.10, 0.14) }); K.linha('cobra-fora', { lados: grupo, y: y2, h: y3 - y2, perfil: caixa(0.07, y3 - y2) });
      K.linha('contas-fora', { lados: grupo, y: yc, h: 0.14, perfil: caixa(0.13, 0.14) }); K.linha('cordao-fora', { lados: grupo, y: yp - 0.02, h: 0.12, perfil: caixa(0.15, 0.12) });
      K.linha('plumas-fora', { lados: grupo, y: yp + 0.10, h: 0.40, perfil: [[0.03, 0], [0.12, 0.14], [0.26, 0.40]] }); K.linha('discos-fora', { lados: grupo, y: H + 0.02, h: 0.46, perfil: [[0.02, 0], [0.32, 0], [0.32, 0.46], [0, 0.46]], corte: 'trama' });
      for (const k of grupo) { const V = F.lados[k], frente = V.n[1] > 0.5; ameias(K, V, H + 0.46, -0.04, 1, 1, longe && imenso ? (patio ? 6 : 4.8) : longe ? 2.6 : imenso && !frente ? 5 : imenso ? 2.4 : vasto ? 2.0 : 1.62); }
    }

    // ---- the roofs: beaten stucco within a red border
    for (const c of F.cornijas) { const y = Hp + H + 0.47; K.superficie({ tile: 'reboco-fora', cor: VERM, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [c.x0 + (c.x1 - c.x0) * u, y, c.z1 + (c.z0 - c.z1) * v] }); const e = 0.75; K.superficie({ tile: 'reboco-fora', cor: PISO, corte: 'trama', nu: 1, nv: 1, f: (u, v) => [c.x0 + e + (c.x1 - c.x0 - 2 * e) * u, y + 0.012, c.z1 - e + (c.z0 - c.z1 + 2 * e) * v] }); }

    // ---- the openings: a frame of beads under a small lintel, a lattice of painted wood
    for (const k of [...F.corpo, ...F.patio]) { const V = F.lados[k]; for (const v of V.vaos) { if (v.pintada) K.toma(v); const porta = v.tipo === 'porta', w = v.u1 - v.u0, h = v.y1 - v.y0, u = (v.u0 + v.u1) / 2, grande = porta && w > 2; if (longe && vasto && !porta && !(V.n[1] > 0.5)) continue;  const b = porta ? 0.18 : 0.14;
      if (grande) { // (the great door: a pillar's serpent up either side, the running serpent and the fret over it)
        const kj = 1.42, wj = 0.85 * kj * 0.62; for (const s of [-1, 1]) { const x = s < 0 ? v.u0 - wj / 2 : v.u1 + wj / 2; K.superficie({ trim: 'cobra-fora', nu: 1, nv: 1, f: (a, c) => ponto(V, x + (a - 0.5) * wj, h * c, 0.15), uv: (a, c) => ao('cobra-fora', h * c, s < 0 ? 1 - a : a, wj) }); for (const g of [-1, 1]) K.superficie({ tile: 'reboco-fora', cor: OCRE, nu: 1, nv: 1, f: (a, c) => ponto(V, x + g * wj / 2, h * c, g > 0 ? 0.15 * (1 - a) : 0.15 * a) }); }
        K.linha('contas-fora', { lados: [k], de: v.u0 - wj - 0.06, ate: v.u1 + wj + 0.06, y: v.y1, h: 0.12, perfil: caixa(0.19, 0.12) }); K.linha('grega-fora', { lados: [k], de: v.u0 - wj, ate: v.u1 + wj, y: v.y1 + 0.12, h: 0.24, perfil: caixa(0.16, 0.24) }); continue; }
      const simples = longe || (vasto && !porta && V.n[1] < 0.5); if (simples) aro(K, V, v, b, 0.05); else K.moldura(k, v, { trim: 'contas-fora', w: b, sai: 0.10 }); K.linha('cordao-fora', { lados: [k], de: v.u0 - b - 0.06, ate: v.u1 + b + 0.06, y: v.y1 + b, h: 0.10, perfil: caixa(0.15, 0.10) });
      if (v.visto === false && porta) K.fecha(ponto(V, u, v.y0, 0), giro(V), w, h, { lod: 1 });
      if (porta) continue; if (v.pintada) K.folhas.superficie({ tile: 'reboco-fora', cor: ESCURO, nu: 1, nv: 1, f: (a, c) => ponto(V, v.u0 + w * a, v.y0 + h * c, 0.016) });
      if (!longe && !(imenso && simples)) { const d = v.pintada ? 0.05 : -0.06, g = { tile: 'reboco-fora', cor: TURQ, cima: [V.n[0], 0, V.n[1]] }; for (const t of [0.25, 0.5, 0.75]) K.trave(ponto(V, v.u0 + w * t, v.y0, d), ponto(V, v.u0 + w * t, v.y1, d), [0.075, 0.05], g); const n = Math.round(h / 0.4); for (let i = 1; i < n; i++) K.trave(ponto(V, v.u0, v.y0 + h * i / n, d + 0.01), ponto(V, v.u1, v.y0 + h * i / n, d + 0.01), [0.06, 0.05], Object.assign({}, g, { cor: OCRE })); } } }
    for (const p of F.portais) K.fecha([p.x, p.y, p.z], Math.atan2(p.n[0], p.n[1]), p.w, p.h, { lod: longe || p.w < 2 ? 1 : 0 });

    // ---- the porch: the pillars, the low walls between them, the fringe of plumes that hangs over the way, the beam, the sun
    const C = F.colunas.slice().sort((a, b) => a.x - b.x); C.forEach((c, i) => pilar(F, K, c, i));
    for (const e of F.parapeitos) { const h = e.y1 - e.y0; B([e.x0, e.y0, e.z0, e.x1, e.y1 - 0.12, e.z1], { trim: 'cobra-fora', faces: 'xXzZ' }); B([e.x0, e.y1 - 0.12, e.z0 - 0.06, e.x1, e.y1 + 0.02, e.z1 + 0.06], { trim: 'contas-fora', topo: { tile: 'reboco-fora', cor: PISO }, faces: 'xXzZYy' }); if (Math.abs(e.x1 - e.x0) > 0.8 && e.x1 - e.x0 < 4 && !longe) vaso(F, K, (e.x0 + e.x1) / 2, e.y1 + 0.02, (e.z0 + e.z1) / 2, 0.20); }
    for (const e of F.entablamentos) { const z = (e.z0 + e.z1) / 2, cx = (e.x0 + e.x1) / 2, largo = e.x1 - e.x0, yt = e.y1; const V = { o: [cx, e.z1], u: [1, 0], n: [0, 1], y: 0, len: largo, vaos: [], cantos: [-1, -1] }, A = { o: [cx, e.z0], u: [-1, 0], n: [0, -1], y: 0, len: largo, vaos: [], cantos: [-1, -1] };
      for (let i = 0; i + 1 < C.length; i++) { const a = C[i].x + 0.66, b = C[i + 1].x - 0.66, y = e.y0; if (b - a < 0.3) continue; K.superficie({ trim: 'plumas-fora', nu: 1, nv: 1, dupla: true, corte: 'trama', f: (u, v) => [a + (b - a) * u, y - 0.52 + 0.52 * v, z + 0.03], uv: (u, v) => ao('plumas-fora', (b - a) * (u - 0.5), v, 0.52) }); }
      cubo(K, [e.x0, e.y0, e.z0, e.x1, yt, e.z1], { tile: 'reboco-fora', cor: SANGUE, faces: 'xXzZyY' });
      for (const P of [V, A]) { const n = Math.max(1, Math.round(largo / 1.06)), w = largo / n, hg = yt - e.y0 - 0.26; const tira = (nome, ya, yb, s) => K.superficie({ trim: nome, nu: 1, nv: 1, f: (u, v) => ponto(P, (u - 0.5) * (largo + 2 * s), ya + (yb - ya) * v, s), uv: (u, v) => ao(nome, (u - 0.5) * (largo + 2 * s), v, yb - ya) }); tira('contas-fora', e.y0, e.y0 + 0.12, 0.05); for (let i = 0; i < n; i++) K.modelo('greca-coroa', { p: ponto(P, -largo / 2 + w * (i + 0.5), e.y0 + 0.13, 0.0), ry: giro(P), k: [w / 1.06, hg / 0.83, 1], corte: 'olho' }); }
      cubo(K, [e.x0 - 0.05, e.y0, e.z0 - 0.05, e.x1 + 0.05, e.y0 + 0.12, e.z1 + 0.05], { trim: 'contas-fora', faces: 'xXYy' });
      cubo(K, [e.x0, yt - 0.13, e.z0 - 0.14, e.x1, yt, e.z1 + 0.14], { trim: 'cordao-fora', faces: 'xXzZy' }); cubo(K, [e.x0, yt, e.z0 - 0.22, e.x1, yt + 0.40, e.z1 + 0.22], { trim: 'discos-fora', topo: { tile: 'reboco-fora', cor: PISO }, faces: 'xXzZyY' });
      // (over the way in, the sun and its two serpents on their own stepped wall)
      const yb = yt + 0.40, ks = Math.min(1.16, largo / 11); const ws = 5 * ks, hs2 = 2.1484 * ks, zs = e.z1 - 0.02; cubo(K, [cx - ws / 2 - 0.10, yb, zs - 0.62, cx + ws / 2 + 0.10, yb + hs2 + 0.12, zs], { tile: 'reboco-fora', cor: VERM, faces: 'xXzZY', corte: 'trama' }); K.modelo('painel-sol', { p: [cx, yb + 0.05, zs], k: ks, corte: 'trama', lod: longe ? 1 : 0 }); K.modelo('painel-sol', { p: [cx, yb + 0.05, zs - 0.62], ry: Math.PI, k: ks, corte: 'trama', lod: 1 });
      cubo(K, [cx - ws / 2 - 0.22, yb + hs2 + 0.08, zs - 0.74, cx + ws / 2 + 0.22, yb + hs2 + 0.36, zs + 0.16], { trim: 'discos-fora', topo: { tile: 'reboco-fora', cor: PISO }, faces: 'xXzZyY', corte: 'trama' }); { const n = 3; for (let i = 0; i < n; i++) K.modelo('ameia', { p: [cx + (i - 1) * ws * 0.33, yb + hs2 + 0.36, zs - 0.28], k: i === 1 ? 1.22 : 0.95, corte: 'trama', lod: longe ? 1 : 0 }); }
      const resto = (largo - ws - 0.2) / 2, m = Math.max(1, Math.round(resto / (longe && vasto ? 3 : vasto ? 2 : 1.5))); for (const s of [-1, 1]) for (let i = 0; i < m; i++) K.modelo('ameia', { p: [cx + s * (ws / 2 + 0.1 + resto * (i + 0.5) / m), yb, z + 0.1], k: 1, corte: 'trama', lod: longe || vasto ? 1 : 0 }); }

    // ---- the flight: red risers, white treads; the balustrades are the bodies of two plumed serpents, their heads on the ground
    for (const d of F.degraus) { B([d.x0, 0.01, d.z0 - 0.02, d.x1, d.y - 0.05, d.z1], { tile: 'reboco-fora', cor: VERM, faces: 'xXZ' }); if (!longe) for (const y of [d.y - 0.225, d.y - 0.09]) K.superficie({ tile: 'reboco-fora', cor: OCRE, nu: 1, nv: 1, f: (u, v) => [d.x0 + 0.1 + (d.x1 - d.x0 - 0.2) * u, y + 0.022 * v, d.z1 + 0.006] }); B([d.x0, d.y - 0.05, d.z0 - 0.02, d.x1, d.y + 0.012, d.z1 + 0.025], { tile: 'reboco-fora', cor: REB, faces: 'xXZYy' }); }
    if (F.escada) { const e = F.escada, zf = e.z0, w = 0.92, m = e.h / (e.z1 - e.z0 + 0.42), zt = zf + 0.72, zb = zf + 1.78, yt = z => e.h + 0.46 - m * (z - zf), ya = yt(zt), yb = yt(zb), Lr = Math.hypot(zb - zt, ya - yb);
      const boca = (N3().modelo('asteca', 'cabeca-serpente') || { box: [0, 0, 0, 0, 0, 0.6] }).box[5]; // (how far out its tongue reaches: never over the street)
      for (const s of [-1, 1]) { const x0 = s < 0 ? e.x0 - w : e.x1, x1 = x0 + w, cx = (x0 + x1) / 2;
        for (const x of [x0, x1]) K.superficie({ tile: 'pedra-fora', cor: '#e4d8c6', corte: 'trama', nu: 1, nv: 1, vira: x === x0, f: (u, v) => { const z = zb + (zt - zb) * u; return [x, (yt(z) - 0.10) * v, z]; }, uv: (u, v) => { const z = zb + (zt - zb) * u; return [z / 2, (yt(z) - 0.1) * v / 2]; } });
        K.superficie({ trim: 'cobra-fora', corte: 'trama', nu: 1, nv: 1, f: (u, v) => [x0 - 0.05 + (w + 0.10) * u, yb + (ya - yb) * v + 0.02, zb + (zt - zb) * v], uv: (u, v) => ao('cobra-fora', Lr * v, s < 0 ? 1 - u : u, w + 0.1) }); for (const g of [0, 1]) K.superficie({ trim: 'contas-fora', corte: 'trama', nu: 1, nv: 1, vira: !g, f: (u, v) => { const z = zb + (zt - zb) * u; return [g ? x1 + 0.05 : x0 - 0.05, yt(z) + 0.02 - 0.14 * (1 - v), z]; }, uv: (u, v) => ao('contas-fora', Lr * u, v, 0.14) });
        // (at its head the upright block, a disc on its face)
        const h = e.h + 0.62; B([x0 - 0.03, 0, zf, x1 + 0.03, h - 0.34, zt], { tile: 'reboco-fora', cor: VERM, faces: 'xXZ', corte: 'trama' }); B([x0 - 0.07, h - 0.34, zf - 0.25, x1 + 0.07, h, zt + 0.05], { trim: 'discos-fora', topo: { tile: 'reboco-fora', cor: PISO }, faces: 'xXzZYy', corte: 'trama' }); K.modelo('disco-fora', { p: [cx, h - 0.98, zt - 0.005], k: 0.42, corte: 'trama', lod: 1 });
        K.modelo('cabeca-serpente', { p: [cx, 0, Math.min(zb - 0.12, F.D / 2 - 0.98 * boca)], k: 0.98, corte: 'trama', lod: longe ? 1 : 0 });
        // (the braziers where nobody walks: one by the flight, one before the wing's corner)
        const xw = F.lados['podio-frente'] ? F.lados['podio-frente'].len / 2 : 11; const X = [[cx + s * 1.95, zf + 1.55, 1.05]]; if (xw - Math.abs(cx) > 5.5) X.push([s * (xw - 1.15), zf + 1.55, 1.05]); if (xw > 14 && !imenso) X.push([s * (Math.abs(cx) + xw) / 2, zf + 1.55, 1.05]);
        for (const [x, z, k] of X) { B([x - 0.74, 0, z - 0.74, x + 0.74, 0.40, z + 0.74], { tile: 'pedra-fora', cor: '#e4d8c6', faces: 'xXzZ', corte: 'trama' }); B([x - 0.80, 0.40, z - 0.80, x + 0.80, 0.58, z + 0.80], { trim: 'contas-fora', topo: { tile: 'reboco-fora', cor: PISO }, faces: 'xXzZYy', corte: 'trama' }); K.modelo('braseiro-fora', { p: [x, 0.58, z], k, corte: 'trama', lod: longe ? 1 : 0 }); if (K.fogo) K.fogo([x, 0.58 + 1.16 * k, z], { r: 0.38 * k, alto: 0.95 }); } } }

    // ---- the banners of plumes over the wings and at the back
    { const y = Hp + H + 0.47, W = F.cornijas.filter(c => c.x1 - c.x0 < 8), R = F.cornijas.find(c => c.x1 - c.x0 >= 8); for (const c of W) estandarte(F, K, (c.x0 + c.x1) / 2, y, c.z1 - 1.5, 0.92, 2.3); if (R) for (const s of imenso && longe ? [] : vasto ? [-0.36, 0, 0.36] : [-0.30, 0.30]) estandarte(F, K, (R.x0 + R.x1) / 2 + s * (R.x1 - R.x0), y, R.z1 - 1.6, 0.92, 2.3, 1); }
  }

  Sa.estilo('asteca', { fora });
})(window.G);
