'use strict';
// ============================================================
//  The noble rooms, the first cities' (the classical people): the recipe of its halls of
//  power — G.Sala3D (js/sala3d.js) runs it, with the pieces of
//  its pack js/nobre-classico.js (made by arte/nobre/povos/classico*.py).
//  «The hall of the griffin». The throne: eight red columns that widen
//  upward round the great round hearth, and over the fire the square
//  lantern with its shaft of day and smoke; the nave's painted ceiling
//  high over the aisles'; the walls one country of rolling bands of
//  earth, ochre and cream — the griffins among the lilies on either
//  side of the throne, the bearers walking to it down both sides —;
//  behind the throne the grotto and its palm; the shields and the
//  bulls over them; on the painted floor the octopus and the dolphins.
//  The council, a red room under the shields; the audience, the grove
//  of palms; the banquet, the sea; the chambers, lilies.
//  The contract and the art direction: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], VERM = '#c4493a', CREME = '#fff6e4', AZUL = '#5d93ad', OCRE = '#e6ab55';
  const paredeDe = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d];
  const MJ = 0.22, MP = 0.30, CHAO = 0.012; // (the frames of a window, of a door)
  const Y = { orto: 1.10, esp: 1.40, fresco: 5.20, roseta: 5.90 }; // (the heights of a wall's courses: the slabs' top, the spiral's, the fresco's, the rosettes')
  const topo = (S, K, ate) => { let t = 0; for (const k of LADOS) for (const v of K.vaos(k)) { const y = v.y1 + (v.tipo === 'janela' ? MJ : MP); if (y < ate) t = Math.max(t, y); } return t; };
  function molduras(S, K) { for (const k of LADOS) if (paredeDe(S, k)) for (const v of K.vaos(k)) K.moldura(k, v, { trim: 'batente', w: v.tipo === 'janela' ? MJ : MP, sai: v.tipo === 'janela' ? 0.07 : 0.085 }); }
  function livres(S, K, k, y0, y1) { const F = S.lados[k], L = F.len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = v.tipo === 'janela' ? MJ : MP; if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }

  // the foot of every wall: the dark plinth, the slabs of veined gypsum, the running spiral on them
  function pe(S, K, y) { const h = y || Y.orto; K.linha('rodape', { y: 0, h: 0.24, perfil: 'rodape', sai: 0.06 }); for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de: 0.2, ate: h + 0.12, tile: 'ortostato', sai: 0.045 }); K.linha('espiral', { y: h, sai: 0.06 }); }
  // the painted country of the rolling bands from the spiral up to the rosettes, on one side: the murals told (m: [name, the u of its left edge
  // — a hair's breadth or more of it may lie outside the wall], each whole or cut by the corner), and between them the tile that runs on from their edges, for
  // the bands close every three metres and a half. fundo: the tile (the bare bands, the garden)
  const LARGO = 7.0, PASSO = 3.5;
  function campo(S, K, k, m, o) {
    o = Object.assign({ fundo: 'jardim', de: Y.esp, fase: 0 }, o); if (!paredeDe(S, k)) return; const L = S.lados[k].len / 2, q = { de: o.de, ate: Math.min(o.ate || 99, o.de + 3.8), sai: 0.02 }; let u = -L, f = o.fase - L;
    for (const [mural, a] of (m || []).filter(e => K.tem('mural', e[0]))) { const u0 = Math.max(-L, a), u1 = Math.min(L, a + LARGO), corta = LARGO - (u1 - u0); if (u0 > u + 0.02) K.parede(k, Object.assign({ tile: o.fundo, u0: u, u1: u0, inicio: u0 - (u0 - a) }, q)); K.parede(k, Object.assign({ mural, u0, u1, escala: 1, ax: corta < 0.01 ? 0.5 : (u0 - a) / corta }, q)); u = u1; f = a; }
    if (u < L - 0.02) K.parede(k, Object.assign({ tile: o.fundo, u0: u, inicio: f }, q));
  }
  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', 'lar-redondo': 'lar' };
  // a box of a piece in its own frame (its head at −d), its colours the gypsum's under the paint
  const caixa = (K, it) => { const c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0); return (x0, y0, z0, x1, y1, z1, q) => { const u = (x0 + x1) / 2, v = (z0 + z1) / 2, X = it.x + u * c + v * s, Z = it.z - u * s + v * c, a = (x1 - x0) / 2, b = (z1 - z0) / 2, y = it.y || 0; K.bloco([X - a, y + y0, Z - b, X + a, y + y1, Z + b], Object.assign({ ry: it.ry || 0, tile: q && q.trim ? undefined : 'gesso', faces: 'xXzZY', corte: 'trama' }, q)); }; };
  const PAU = '#8c5334', MADEIRA = { cor: PAU }, LA = { tile: 'teto-espiral' };
  // the bed: the red wood of its rails with the running wave, a woollen cover woven with the ceiling's spirals, the pillow at a head with its scalloped rail
  // a cushion: full in the middle, its corners drawn out, (x, z) its middle in the piece's own frame
  function almofada(K, it, x, z, a, b, y, e, cor) { const c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0); K.superficie({ tile: 'gesso', cor, corte: 'trama', nu: 10, nv: 8, f: (u, v) => { const p = 2 * u - 1, q = 1 - 2 * v, X = x + a * p * (1 - 0.10 * (1 - p * p) * q * q), Z = z + b * q * (1 - 0.14 * (1 - q * q) * p * p), h = e * Math.pow(Math.max(0, (1 - p * p * p * p) * (1 - q * q * q * q)), 0.45); return [it.x + X * c + Z * s, (it.y || 0) + y + h, it.z - X * s + Z * c]; } }); }
  function leito(S, K, it) { const B = caixa(K, it), w = it.w / 2, d = it.d / 2, h = it.h; K.toma(it); for (const a of [-1, 1]) for (const b of [-1, 1]) B(a * (w - 0.05) - 0.045, 0.012, b * (d - 0.05) - 0.045, a * (w - 0.05) + 0.045, h - 0.2, b * (d - 0.05) + 0.045, MADEIRA);
    B(-w, h - 0.26, -d, w, h - 0.11, d, { trim: 'degrau', topo: 'gesso', base: 'gesso', faces: 'xXzZyY' }); B(-w + 0.03, h - 0.11, -d + 0.07, w - 0.03, h - 0.015, d - 0.03, { cor: CREME }); if (S.tem('la')) { B(-w + 0.004, h - 0.13, -d + 0.55, w - 0.004, h, d - 0.004, LA); B(-w, h - 0.135, -d + 0.50, w, h + 0.005, -d + 0.60, { cor: VERM }); }
    const n = w > 0.55 ? 2 : 1, p = (2 * w - 0.12) / n; for (let i = 0; i < n; i++) almofada(K, it, -w + 0.06 + p * (i + 0.5), -d + 0.27, p / 2 - 0.03, 0.17, h - 0.02, 0.13, i ? OCRE : AZUL);
    B(-w, h - 0.26, -d, w, h + 0.30, -d + 0.06, MADEIRA); B(-w - 0.015, h + 0.27, -d - 0.005, w + 0.015, h + 0.42, -d + 0.075, { trim: 'degrau', topo: 'gesso', faces: 'xXzZY' }); }
  // the chest: red wood, a band of spirals round it, the lid
  function arca(K, it) { const B = caixa(K, it), w = it.w / 2, d = it.d / 2, h = it.h; K.toma(it); B(-w + 0.02, 0.012, -d + 0.02, w - 0.02, h - 0.05, d - 0.02, MADEIRA); if (h > 0.34) B(-w + 0.012, h * 0.30, -d + 0.012, w - 0.012, h * 0.30 + Math.min(0.24, h * 0.42), d - 0.012, { trim: 'espiral', faces: 'xXzZ' }); B(-w, h - 0.06, -d, w, h, d, { cor: PAU, faces: 'xXzZyY' }); }
  // the table, the stool: a board of red wood — a table's inlaid with a panel of gypsum in a blue line — on turned red legs that widen upward, as the columns do
  function mesa(K, it, banco) { const B = caixa(K, it), w = it.w / 2, d = it.d / 2, h = it.h, t = banco ? 0.05 : 0.06, g = banco ? 0.05 : 0.10, c = Math.cos(it.ry || 0), s = Math.sin(it.ry || 0), e = 0.075, H = h - t - g; K.toma(it); B(-w, h - t, -d, w, h, d, { cor: PAU, faces: 'xXzZyY' }); if (!banco && Math.min(w, d) > 0.35) { B(-w + 0.07, h - 0.01, -d + 0.07, w - 0.07, h + 0.004, d - 0.07, { cor: AZUL, faces: 'xXzZY' }); B(-w + 0.11, h, -d + 0.11, w - 0.11, h + 0.009, d - 0.11, { faces: 'xXzZY' }); } B(-w + 0.03, h - t - g, -d + 0.03, w - 0.03, h - t, d - 0.03, { trim: 'degrau', faces: 'xXzZ' });
    for (const a of [-1, 1]) for (const b of [-1, 1]) { const u = a * (w - e), v = b * (d - e); K.torno([[0.034, 0], [0.034, 0.03], [0.020, 0.05], [0.036, H - 0.05], [0.050, H - 0.02], [0.050, H + 0.01]], { p: [it.x + u * c + v * s, (it.y || 0) + 0.012, it.z - u * s + v * c], tile: 'gesso', cor: VERM, n: 14, corte: 'trama' }); } }
  const pecas = (S, K) => { for (const it of S.itens) if (it.kind === 'mesa-conselho' && Math.max(it.w, it.d) > 5) K.item(it, 'mesa-conselho-grande'); else if (it.kind === 'mesa' && it.w > 2.4 && K.tem('modelo', 'mesa-conselho-grande')) K.item(it, it.w > 5 ? 'mesa-conselho-grande' : 'mesa-conselho', { ajusta: true }); else if (it.kind === 'banco' && Math.max(it.w, it.d) > 1.9) K.item(it, 'banco-corte', { ajusta: true }); else if (it.kind === 'banco' || it.kind === 'mesa' || it.kind === 'mesa-escriba') mesa(K, it, it.kind === 'banco'); else if (/^cama/.test(it.kind)) leito(S, K, it); else if (it.kind === 'arca' || it.kind === 'cofre') arca(K, it); else if (PECAS[it.kind]) K.item(it, PECAS[it.kind]); };
  // the dais: its steps' faces the running wave, its treads and its top gypsum
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'gesso', faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' });
    return { x0, x1, z0, z1, h: e.h };
  }

  function trono(S, K) {
    const W = S.W / 2, D = S.D / 2, cs = S.colunas, xs = [...new Set(cs.map(c => Math.round(c.x * 10) / 10))].filter(x => Math.abs(x) > 1).sort((a, b) => a - b); if (xs.length !== 2 || S.H < 8.8) return simples(S, K);
    const e = 0.42, yA = 7.52, yL = 8.32, xi = xs[1] - e, FD = S.lados.fundo, t = S.itens.find(q => q.as === 'trono'); molduras(S, K); pe(S, K);
    campo(S, K, 'fundo', [['lirios', -LARGO / 2]]); campo(S, K, 'esq', [['procissao', S.lados.esq.len / 2 - LARGO]]); campo(S, K, 'dir', [['procissao-2', -S.lados.dir.len / 2]]); campo(S, K, 'frente', null, { fase: S.lados.frente.len / 2 - 1.4 });
    K.linha('rosetas', { y: Y.fresco, sai: 0.05 });
    for (const k of LADOS) if (paredeDe(S, k)) { K.parede(k, { de: Y.fresco - 0.02, ate: Y.roseta, tile: 'gesso', sai: 0.02, cor: VERM }); K.parede(k, { de: Y.roseta - 0.02, ate: S.H, tile: 'gesso', sai: 0.02, cor: CREME }); }
    // the shields and the bulls' heads, on the walls no window breaks: a head over the throne
    const vj = FD.vaos.map(v => Math.min(Math.abs(v.u0), Math.abs(v.u1)) - MJ).filter(x => x > 0), uf = Math.min(4.0, ...vj); K.linha('escudos', { y: Y.roseta, lados: ['fundo'], de: -uf, ate: uf, sai: 0.05, fase: 0.25 }); K.linha('escudos', { y: Y.roseta, lados: ['esq'], sai: 0.05 }); K.linha('escudos', { y: Y.roseta, lados: ['dir'], sai: 0.05 });
    // the aisles: under their lower ceiling the ends of its beams, disc by disc; the beams, the painted boards
    const nave = { u0: xs[0] - e, u1: xs[1] + e, y0: yA, y1: S.H }, sem = { fundo: [nave], frente: [nave] }; K.linha('discos', { y: yL - 0.68, sai: 0.06, sem });
    for (const r of [[-W, -D, xs[0] - e, D], [xs[1] + e, -D, W, D]]) { K.teto({ tile: 'teto-espiral', r, y: yL, cor: CLARO }); K.vigas({ r, eixo: 'x', passo: 1.3, sec: [0.22, 0.28], y: yL, trim: 'viga' }); }
    // the nave's own walls over the columns: the architrave, the ends of the aisles' beams, a course of red, the ceiling's moulding — and
    // the same courses across the two ends
    for (const x of xs) { const s = x < 0 ? 'X' : 'x', q = { corte: 'olho', teto: 1 }; K.bloco([x - e, yA, -D, x + e, yA + 0.32, D], Object.assign({ trim: 'viga', base: 'gesso', faces: 'xXy' }, q)); K.bloco([x - e + 0.05, yA + 0.32, -D, x + e - 0.05, yA + 0.72, D], Object.assign({ trim: 'discos', faces: 'xX' }, q)); K.bloco([x - e + 0.08, yA + 0.72, -D, x + e - 0.08, S.H - 0.42, D], Object.assign({ tile: 'gesso', cor: VERM, faces: s }, q)); K.bloco([x - e + 0.03, S.H - 0.42, -D, x + e - 0.03, S.H - 0.02, D], Object.assign({ trim: 'viga', faces: s + 'y', base: 'gesso' }, q)); }
    for (const k of ['fundo', 'frente']) { const de = -xi, ate = xi; K.parede(k, { u0: de, u1: ate, de: yA + 0.7, ate: S.H - 0.4, tile: 'gesso', cor: VERM, sai: 0.03 }); K.linha('viga', { y: yA, h: 0.32, lados: [k], de, ate, sai: 0.06 }); K.linha('discos', { y: yA + 0.32, lados: [k], de, ate, sai: 0.05 }); K.linha('viga', { y: S.H - 0.42, h: 0.4, lados: [k], de, ate, sai: 0.09 }); }
    // the nave's ceiling round the lantern: its boards, its beams; the lantern's own shaft
    const r = [-xi, -D, xi, D]; K.emVolta(r, q => { K.teto({ tile: 'teto-espiral', r: q, y: S.H - 0.03, cor: CLARO }); if (q[2] - q[0] > 2 * xi - 0.1) K.vigas({ r: q, eixo: 'x', passo: 1.15, sec: [0.24, 0.24], y: S.H - 0.03, trim: 'viga' }); });
    K.lanterna({ tile: 'jardim', faixa: 'espiral', hFaixa: 0.3, trim: 'viga', sec: [0.30, 0.30], cor: CREME });
    for (const c of cs) K.coluna(c, { ate: yA + 0.01, base: c.z < -D * 0.6 ? 'pilar-cones' : 'coluna-base' });
    // behind the throne: the grotto's frame, from the dais up, the palm in it; the griffins of stone at its foot
    const E = estrado(S, K), y0 = E ? E.h + CHAO : CHAO; if (t && !FD.vaos.some(v => v.u1 > -1.4 && v.u0 < 1.4 && v.y0 < 4.7) && K.tem('modelo', 'moldura-gruta')) {
      K.parede('fundo', { u0: t.x - 0.92, u1: t.x + 0.92, de: y0, ate: y0 + 3.62, mural: 'palmeira', escala: 1, ay: 1, sai: 0.03 }); K.modelo('moldura-gruta', { p: em(FD, t.x, y0, 0.03), ry: giro(FD), corte: 'olho' });
      if (E) for (const s of [-1, 1]) { const k = 0.72, z = -D + 0.26, x = t.x + s * 1.10; K.bloco([x - 0.42, y0 - 0.01, z - 0.15, x + 0.42, y0 + 0.15, z + 0.15], { trim: 'degrau', topo: 'gesso', faces: 'xXZY' }); K.modelo(s < 0 ? 'grifo' : 'grifo-esq', { p: [x, y0 + 0.15, z], k }); }
    }
    pecas(S, K); chao(S, K, xs); K.fachos();
  }
  // the pavement: gypsum, and down the nave the painted squares in their running wave; the octopus before the throne, the dolphins at the door
  function chao(S, K, xs) {
    const W = S.W / 2, D = S.D / 2, b = 0.3, l = S.itens.find(q => q.kind === 'lar-redondo'), E = S.itens.find(q => q.kind === 'estrado-trono'), x = Math.min(W - 0.3, xs[1] - 0.6), z0 = E ? E.z + E.d / 2 + 0.06 : -D + 0.4, z1 = D - 0.1, nx = Math.floor((2 * x - 2 * b) / 0.6 + 0.01) * 0.6, nz = Math.floor((z1 - z0 - 2 * b) / 0.6 + 0.01) * 0.6, zm = (z0 + z1) / 2, r = [-nx / 2 - b, zm - nz / 2 - b, nx / 2 + b, zm + nz / 2 + b];
    K.piso({ tile: 'gesso', y: 0.014, cor: CHAO_COR }); K.piso({ tile: 'quadros', r: [r[0] + b, r[1] + b, r[2] - b, r[3] - b], y: 0.017 }); K.cercadura('borda-piso', { r, w: b, y: 0.018 });
    if (l) { const a = l.z - 1.24 - (r[1] + b), k = Math.min(1, a / 1.8), kl = Math.min(1.15, a / 0.84, 2 * x / 3.3); if (k > 0.62) K.medalhao('polvo', { x: 0, z: r[1] + b + 0.9 * k, k, y: 0.021 }); else if (kl > 0.7) K.medalhao('polvo-largo', { x: 0, z: r[1] + b + a / 2, k: kl, y: 0.021 }); // (between the dais and the hearth: where the round one has no room, the one that lies along the step)
      const c = r[3] - b - (l.z + 1.24), g = Math.min(1.1, c / 1.8); if (g > 0.5) K.medalhao('golfinhos', { x: 0, z: r[3] - b - 0.9 * g, k: g, y: 0.021 }); }
  }
  // ------------------------------ the other rooms ------------------------------
  const CEU = [1.12, 1.04, 0.92], CLARO = [0.88, 0.82, 0.74], CAL = [1.0, 0.94, 0.84], CHAO_COR = '#ece4d6'; // (never far over one: lit by the hearth alone, a ceiling painted lighter than its own picture was as clear by night as by day)
  // the ceiling of a room: flat and lower than its walls where they go on far over its windows, its beams across the short way; → its height
  function teto(S, K, folga) {
    const y = Math.min(S.H - 0.02, Math.max(topo(S, K, S.H) + folga, S.H < 6 ? 0 : 5.6)), x = S.W <= S.D; K.teto({ tile: 'teto-espiral', y, cor: CEU }); const L = x ? S.D : S.W, n = Math.max(2, Math.round(L / 1.25)); K.vigas({ eixo: x ? 'x' : 'z', passo: L / n, sec: [0.18, 0.20], y, trim: 'viga' }); return y;
  }
  // the floor: gypsum, and in the middle its own pavement in the running wave (the council's net, the banquet's sea; the chambers' plain)
  function tapete(S, K, folga, tile) { const nx = Math.floor((S.W - 2 * folga - 0.6) / 0.4) * 0.2, nz = Math.floor((S.D - 2 * folga - 0.6) / 0.4) * 0.2; K.piso({ tile: 'gesso', y: 0.014, cor: CHAO_COR }); if (nx < 0.6 || nz < 0.6) return; if (tile) K.piso({ tile, r: [-nx, -nz, nx, nz], y: 0.017 }); K.cercadura('borda-piso', { r: [-nx - 0.3, -nz - 0.3, nx + 0.3, nz + 0.3], w: 0.3, y: 0.018 }); }
  const liso = (S, K, de, ate, cor) => { if (ate - de > 0.02) for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de, ate, tile: 'gesso', cor, sai: 0.018 }); };
  // the top of a wall under its ceiling: the rosettes where there is height, else the discs
  const coroa = (S, K, y) => { const alto = y > 5; K.linha(alto ? 'rosetas' : 'discos', { y: y - (alto ? 0.72 : 0.42), sai: 0.05 }); liso(S, K, y - (alto ? 0.74 : 0.44), Math.min(S.H, y + 0.02), VERM); return y - (alto ? 0.72 : 0.42); };
  // a plain field of a wall ruled in panels by a painted fillet, on the stretches free of openings (so: not on a side its windows come down into)
  function paineis(S, K, y0, y1, l, so, um) { if (y1 - y0 > 0.55) for (const k of um ? [um] : LADOS) if (paredeDe(S, k) && !(so && K.vaos(k).some(v => v.tipo === 'janela' && v.y0 - MJ < y1))) for (const [a, b] of livres(S, K, k, y0, y1)) { const n = Math.max(1, Math.round((b - a) / l)), p = (b - a) / n, g = Math.min(0.14, p * 0.12); if (p > 0.5) for (let i = 0; i < n; i++) K.moldura(k, { u0: a + p * i + g + 0.12, u1: a + p * (i + 1) - g - 0.12, y0: y0 + g + 0.12, y1: y1 - g - 0.12 }, { trim: 'moldura', w: 0.12, sai: 0.035 }); } }
  // the great shields of hide hung on a wall, one by one on the stretches free of openings, their middle at y, h tall
  function escudos(S, K, k, y, h, fora) {
    if (!paredeDe(S, k) || !S.tem('couro')) return; const F = S.lados[k], L = F.len / 2, PELE = [undefined, '#e8b98c', '#b9a39a']; let vagos = livres(S, K, k, y - h / 2, y + h / 2); if (fora) vagos = vagos.flatMap(([a, b]) => [[a, Math.min(b, fora[0])], [Math.max(a, fora[1]), b]]).filter(q => q[1] - q[0] > 0.7); for (const [a, b] of vagos) { const w = b - a, e = Math.min(h / 1.1, (w - 0.12) / 0.66); if (e < 0.6) continue; const n = Math.max(1, Math.floor(w / (0.66 * e + 0.42))), p = w / n; for (let i = 0; i < n; i++) { const u = a + p * (i + 0.5); if (Math.abs(u) + 0.33 * e < L - 0.03) K.modelo('escudo-oito', { p: em(F, u, y - 0.56 * e, 0.03), ry: giro(F), k: e, cor: PELE[(i + LADOS.indexOf(k)) % 3] }); } }
  }

  // the council: the ships. A frieze of them goes round the room at the eye's height; over it, on the longest wall, the fleet comes home between its two towns; on the
  // red of the others the shields of the houses; the high seats, the great table
  function conselho(S, K) {
    molduras(S, K); pe(S, K, 1.0); const y1 = teto(S, K, 0.62), yT = coroa(S, K, y1), navios = K.tem('trim', 'friso-navios'), yE = LADOS.reduce((y, k) => K.vaos(k).reduce((y, v) => (v.tipo === 'janela' && v.y0 > 1.9 ? Math.min(y, v.y0 - MJ - 0.01) : y), y), 2.35), topoE = yE + 0.28; if (navios) K.linha('friso-navios', { y: 1.28, h: yE - 1.285, sai: 0.03 }); else { liso(S, K, 1.28, yE + 0.02, OCRE); paineis(S, K, 1.3, yE, 1.55, true); } K.linha('espiral', { y: yE, sai: 0.05 });
    // (the fleet's wall: where it is largest, whole)
    let m = null; if (K.tem('mural', 'frota') && yT - topoE > 1.6) for (const k of LADOS) if (paredeDe(S, k)) for (const [a, b] of livres(S, K, k, topoE, topoE + 2.4)) { const e = Math.min(1.25, (b - a - 0.5) / 5.2, (yT - topoE - 0.5) / 2.6); if (e > 0.5 && (!m || e > m.e + 0.01)) m = { k, e, u: (a + b) / 2 }; }
    for (const k of LADOS) if (paredeDe(S, k)) { const F = S.lados[k], dele = m && m.k === k, h = Math.min(1.3, yT - topoE - 0.3), alto = dele ? topoE + 2.6 * m.e + 0.56 : topoE + h + 0.42, y2 = yT - alto > 0.9 ? alto : yT; K.parede(k, { de: topoE, ate: y2 + 0.02, tile: 'gesso', cor: VERM, sai: 0.018 });
      if (dele) { const w = 2.6 * m.e, y0 = topoE + (y2 - topoE - w) / 2; quadro(S, K, k, 'frota', m.u - w, m.u + w, y0, y0 + w, 'batente'); } if (h > 0.7) escudos(S, K, k, topoE + (y2 - topoE) / 2, h, dele ? [m.u - 2.6 * m.e - 0.2, m.u + 2.6 * m.e + 0.2] : null);
      if (y2 < yT) { K.linha('espiral', { y: y2, lados: [k], sai: 0.05 }); K.parede(k, { de: y2 + 0.28, ate: yT + 0.02, tile: 'gesso', cor: CAL, sai: 0.018 }); paineis(S, K, y2 + 0.3, yT, 2.3, false, k); } }
    tapete(S, K, 0.25, 'rede'); pecas(S, K); K.fachos({ k: 0.8 });
  }
  // a picture on a wall in its painted frame, whole or cut to its own middle: its left edge at u0, its foot at y0
  function quadro(S, K, k, mural, u0, u1, y0, y1, trim) { if (!K.tem('mural', mural)) return; const w = 0.12; K.parede(k, { mural, u0, u1, de: y0, ate: y1, sai: 0.03 }); K.moldura(k, { u0: u0 + 0.01, u1: u1 - 0.01, y0: y0 + 0.01, y1: y1 - 0.01 }, { trim: trim || 'moldura', w, sai: 0.05 }); }
  // the pictures of one stretch of wall, evenly along it; a gap that would stay bare takes a tall framed field of colour, the pictures' own height
  function mostra(S, K, k, a, b, L, y0, y1, cor) {
    const g = (b - a - L.reduce((t, e) => t + e[1], 0)) / (L.length + 1); let u = a; const campo1 = (u0, u1) => { const l = u1 - u0; if (l < 1.0) return; const n = Math.max(1, Math.floor((l - 0.3) / 1.45)), p = l / n, w = Math.min(1.0, p - 0.56); for (let i = 0; i < n; i++) { const m = u0 + p * (i + 0.5), q = { u0: m - w / 2, u1: m + w / 2 }; K.parede(k, Object.assign({ tile: 'gesso', de: y0, ate: y1, sai: 0.026 }, typeof cor === 'string' ? { cor } : cor, q)); K.moldura(k, Object.assign({ y0, y1 }, q), { trim: 'moldura', w: 0.12, sai: 0.045 }); } };
    for (const [m, w] of L) { campo1(u, u + g); quadro(S, K, k, m, u + g, u + g + w, y0, y1); u += g + w; } campo1(u, b);
  }
  // the audience: the blue garden all round, and on its widest stretch of wall the holy palms, side by side in their frames
  function audiencia(S, K) {
    molduras(S, K); pe(S, K); const y1 = teto(S, K, 0.62), yT = coroa(S, K, y1), azul = K.tem('tile', 'ondas-azul') ? 'ondas-azul' : 'jardim', ate = Math.min(yT, Y.esp + 3.8); for (const k of LADOS) campo(S, K, k, null, { fundo: azul, ate: ate + 0.02, fase: LADOS.indexOf(k) * 0.9 });
    const h = Math.min(3.2, ate - Y.esp - 0.3), w = h * 1.836 / 3.62; let m = null; for (const k of LADOS) if (paredeDe(S, k)) for (const [a, b] of livres(S, K, k, Y.esp, ate)) if (!m || b - a > m.b - m.a + 0.01) m = { k, a, b }; if (m) { const { k, a, b } = m, n = Math.min(3, Math.floor((b - a - 0.4) / (w + 0.5))), p = Math.min((b - a) / Math.max(1, n), w + 0.9), c = (a + b) / 2 - p * n / 2; for (let i = 0; i < n; i++) { const u = c + p * (i + 0.5); quadro(S, K, k, 'palmeira', u - w / 2, u + w / 2, Y.esp + 0.15, Y.esp + 0.15 + h, 'batente'); } }
    if (yT - ate > 0.6) { K.linha('espiral', { y: ate, sai: 0.05 }); liso(S, K, ate + 0.28, yT + 0.02, VERM); paineis(S, K, ate + 0.3, yT, 2.3); } else liso(S, K, ate, yT + 0.02, VERM);
    tapete(S, K, 0.4, 'rede'); pecas(S, K); K.fachos({ k: 0.8 });
  }
  // the banquet: the sea all round — the dolphins and the octopus by turns on pale plaster, between hangings woven with spirals
  const banquete = (S, K) => mar(S, K, S.tem('la') ? { tile: 'teto-espiral' } : AZUL, 0.4, CAL);
  function mar(S, K, campos, folga, cal) {
    molduras(S, K); pe(S, K, 1.0); const y1 = teto(S, K, 0.62), yT = coroa(S, K, y1), h = Math.min(1.8, yT - 1.85), y0 = 1.3 + Math.min(0.35, (yT - 1.3 - h) / 2); liso(S, K, 1.28, yT > y0 + h + 1.2 ? y0 + h + 0.37 : yT + 0.02, cal || CREME); if (yT > y0 + h + 1.2) { K.linha('espiral', { y: y0 + h + 0.35, sai: 0.05 }); liso(S, K, y0 + h + 0.63, yT + 0.02, CAL); paineis(S, K, y0 + h + 0.65, yT, 2.3); }
    let n = 0; for (const k of ['fundo', 'esq', 'dir', 'frente']) if (paredeDe(S, k)) for (const [a, b] of livres(S, K, k, y0 - 0.12, y0 + h + 0.12)) { let l = b - a - 0.3; const L = []; let q = n++ % 2; while (l > h + 0.2) { const m = (q % 2 === 0 && l > 2 * h + 0.2) ? 2 : 1; if (m === 1 && L.length && L[L.length - 1][1] < 1.5 * h) break; L.push([m === 2 ? 'golfinhos' : 'polvo', m * h]); l -= m * h + 0.5; q++; } mostra(S, K, k, a, b, L, y0, y0 + h, campos); }
    tapete(S, K, folga, 'mar-chao'); pecas(S, K); K.fachos({ k: 0.8 });
  }
  // the hall one waits in, the chambers: the garden all round, as far up as the room goes
  function jardim(S, K, o) {
    molduras(S, K); pe(S, K, o.y); const y0 = o.y + 0.3, y1 = teto(S, K, 0.62), yT = coroa(S, K, y1), ate = Math.min(yT, y0 + 3.8); for (const k of LADOS) campo(S, K, k, null, { de: y0, ate: ate + 0.02, fundo: 'jardim', fase: S.dado(LADOS.indexOf(k) + 11) * PASSO }); if (ate < yT - 0.05) { K.linha('espiral', { y: ate, sai: 0.05, h: Math.min(0.3, yT - ate) }); liso(S, K, ate + 0.28, yT + 0.02, CAL); paineis(S, K, ate + 0.3, yT, 2.3); } tapete(S, K, o.folga); pecas(S, K); K.fachos({ k: 0.8 });
  }
  // (the court: its walls are the front's — js/sala-classico-fora.js —; here a line of waves along them, the sea laid round the basin, and what stands there)
  const patio = (S, K) => { const f = S.itens.find(i => /fonte|bacia|poco/.test(i.kind)) || { x: 0, z: 0, w: 2 }, borda = (r, w, y) => K.cercadura('borda-piso', { r, w, y }), a = S.W / 2 - 0.7, b = S.D / 2 - 0.7, m = Math.min(3.2, a - Math.abs(f.x) - 0.8, b - Math.abs(f.z) - 0.8);
    for (const k of LADOS) for (const v of paredeDe(S, k) ? K.vaos(k) : []) K.ombreira(k, v, { tile: 'gesso' });
    borda([-a, -b, a, b], 0.36, 0.016); if (m > 1.4) { K.piso({ tile: 'mar-chao', r: [f.x - m, f.z - m, f.x + m, f.z + m], y: 0.014 }); borda([f.x - m - 0.3, f.z - m - 0.3, f.x + m + 0.3, f.z + m + 0.3], 0.32, 0.018); } pecas(S, K); };
  const vestibulo = (S, K) => jardim(S, K, { y: 1.1, folga: 0.3 });
  // (the chambers by turns, one and the next: the garden; the dolphins over a pale wall)
  function aposento(S, K) { if ((S.m ? S.m.id : 0) % 2) mar(S, K, '#e08a6a', 0.5); else jardim(S, K, { y: 0.8, folga: 0.5 }); }
  function simples(S, K) { jardim(S, K, { y: 1.1, folga: 0.4 }); }
  Sa.estilo('classico', { trono, conselho, audiencia, banquete, vestibulo, aposento, patio });
  Sa.oficina = Sa.oficina || {}; Sa.oficina.classico = Object.assign(Sa.oficina.classico || {}, { molduras, livres, pe, campo, caixa, pecas, em, giro, liso, coroa, paineis }); // (for the temple's nave)
})(window.G);
