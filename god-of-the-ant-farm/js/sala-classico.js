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
  // the country of the rolling bands from the spiral up to the rosettes, on one side: the mural whole where one is told (its left edge at u), the
  // same bands running on from its edges, for they close every three metres and a half
  function campo(S, K, k, mural, u, y0) {
    const F = S.lados[k], L = F.len / 2, a = y0 === undefined ? Y.esp : y0, o = { de: a, ate: a + 3.8, sai: 0.02 }; if (!mural || !K.tem('mural', mural)) return K.parede(k, Object.assign({ tile: 'ondas-fresco', inicio: -L }, o)); const w = 7.0, u1 = Math.min(L, u + w), u0 = Math.max(-L, u);
    K.parede(k, Object.assign({ mural, u0, u1, escala: 1, ax: w - (u1 - u0) < 0.01 ? 0.5 : (u0 - u) / (w - (u1 - u0)) }, o)); if (u0 > -L + 0.02) K.parede(k, Object.assign({ tile: 'ondas-fresco', u1: u0, inicio: u0 }, o)); if (u1 < L - 0.02) K.parede(k, Object.assign({ tile: 'ondas-fresco', u0: u1, inicio: u1 }, o)); return true;
  }
  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', banco: 'banco-corte', 'lar-redondo': 'lar' };
  const AJUSTA = { banco: 1 };
  const pecas = (S, K) => { for (const it of S.itens) if (it.kind === 'mesa-conselho' && Math.max(it.w, it.d) > 5) K.item(it, 'mesa-conselho-grande'); else if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: !!AJUSTA[it.kind] }); };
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
    campo(S, K, 'fundo', 'lirios', -3.5); campo(S, K, 'esq', 'procissao', S.lados.esq.len / 2 - 7.0); campo(S, K, 'dir', 'procissao-2', -S.lados.dir.len / 2); campo(S, K, 'frente');
    K.linha('rosetas', { y: Y.fresco, sai: 0.05 });
    for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de: Y.roseta - 0.02, ate: S.H, tile: 'gesso', sai: 0.02, cor: CREME });
    // the shields and the bulls' heads, on the walls no window breaks: a head over the throne
    const vj = FD.vaos.map(v => Math.min(Math.abs(v.u0), Math.abs(v.u1)) - MJ).filter(x => x > 0), uf = Math.min(4.0, ...vj); K.linha('escudos', { y: Y.roseta, lados: ['fundo'], de: -uf, ate: uf, sai: 0.05, fase: 0.25 }); K.linha('escudos', { y: Y.roseta, lados: ['esq'], sai: 0.05 }); K.linha('escudos', { y: Y.roseta, lados: ['dir'], sai: 0.05 });
    // the aisles: under their lower ceiling the ends of its beams, disc by disc; the beams, the painted boards
    const nave = { u0: xs[0] - e, u1: xs[1] + e, y0: yA, y1: S.H }, sem = { fundo: [nave], frente: [nave] }; K.linha('discos', { y: yL - 0.68, sai: 0.06, sem });
    for (const r of [[-W, -D, xs[0] - e, D], [xs[1] + e, -D, W, D]]) { K.teto({ tile: 'teto-espiral', r, y: yL }); K.vigas({ r, eixo: 'x', passo: 1.3, sec: [0.22, 0.28], y: yL, trim: 'viga' }); }
    // the nave's own walls over the columns: the architrave, the ends of the aisles' beams, a course of red, the ceiling's moulding — and
    // the same courses across the two ends
    for (const x of xs) { const s = x < 0 ? 'X' : 'x', q = { corte: 'olho', teto: 1 }; K.bloco([x - e, yA, -D, x + e, yA + 0.32, D], Object.assign({ trim: 'viga', base: 'gesso', faces: 'xXy' }, q)); K.bloco([x - e + 0.05, yA + 0.32, -D, x + e - 0.05, yA + 0.72, D], Object.assign({ trim: 'discos', faces: 'xX' }, q)); K.bloco([x - e + 0.08, yA + 0.72, -D, x + e - 0.08, S.H - 0.42, D], Object.assign({ tile: 'gesso', cor: VERM, faces: s }, q)); K.bloco([x - e + 0.03, S.H - 0.42, -D, x + e - 0.03, S.H - 0.02, D], Object.assign({ trim: 'viga', faces: s + 'y', base: 'gesso' }, q)); }
    for (const k of ['fundo', 'frente']) { const de = -xi, ate = xi; K.parede(k, { u0: de, u1: ate, de: yA + 0.7, ate: S.H - 0.4, tile: 'gesso', cor: VERM, sai: 0.03 }); K.linha('viga', { y: yA, h: 0.32, lados: [k], de, ate, sai: 0.06 }); K.linha('discos', { y: yA + 0.32, lados: [k], de, ate, sai: 0.05 }); K.linha('viga', { y: S.H - 0.42, h: 0.4, lados: [k], de, ate, sai: 0.09 }); }
    // the nave's ceiling round the lantern: its boards, its beams; the lantern's own shaft
    const r = [-xi, -D, xi, D]; K.emVolta(r, q => { K.teto({ tile: 'teto-espiral', r: q, y: S.H - 0.03 }); if (q[2] - q[0] > 2 * xi - 0.1) K.vigas({ r: q, eixo: 'x', passo: 1.15, sec: [0.24, 0.24], y: S.H - 0.03, trim: 'viga' }); });
    K.lanterna({ tile: 'gesso', faixa: 'espiral', hFaixa: 0.3, trim: 'viga', sec: [0.30, 0.30], cor: CREME });
    for (const c of cs) K.coluna(c, { ate: yA + 0.01, base: c.z < -D * 0.6 ? 'pilar-cones' : 'coluna-base' });
    // behind the throne: the grotto's frame, from the dais up, the palm in it; the griffins of stone at its foot
    const E = estrado(S, K), y0 = E ? E.h + CHAO : CHAO; if (t && !FD.vaos.some(v => v.u1 > -1.4 && v.u0 < 1.4 && v.y0 < 4.7) && K.tem('modelo', 'moldura-gruta')) {
      K.parede('fundo', { u0: t.x - 0.92, u1: t.x + 0.92, de: y0, ate: y0 + 3.62, mural: 'palmeira', escala: 1, ay: 1, sai: 0.03 }); K.modelo('moldura-gruta', { p: em(FD, t.x, y0, 0.03), ry: giro(FD), corte: 'olho' });
      if (E) for (const s of [-1, 1]) { const k = 0.8, z = -D + 0.26, x = t.x + s * 1.17; K.bloco([x - 0.56, y0 - 0.01, z - 0.15, x + 0.56, y0 + 0.15, z + 0.15], { trim: 'degrau', topo: 'gesso', faces: 'xXZY' }); K.modelo(s < 0 ? 'grifo' : 'grifo-esq', { p: [x, y0 + 0.15, z], k }); }
    }
    pecas(S, K); chao(S, K, xs); K.fachos();
  }
  // the pavement: gypsum, and down the nave the painted squares in their running wave; the octopus before the throne, the dolphins at the door
  function chao(S, K, xs) {
    const W = S.W / 2, D = S.D / 2, b = 0.3, l = S.itens.find(q => q.kind === 'lar-redondo'), E = S.itens.find(q => q.kind === 'estrado-trono'), x = Math.min(W - 0.3, xs[1] - 0.6), z0 = E ? E.z + E.d / 2 + 0.06 : -D + 0.4, z1 = D - 0.1, nx = Math.floor((2 * x - 2 * b) / 0.6 + 0.01) * 0.6, nz = Math.floor((z1 - z0 - 2 * b) / 0.6 + 0.01) * 0.6, zm = (z0 + z1) / 2, r = [-nx / 2 - b, zm - nz / 2 - b, nx / 2 + b, zm + nz / 2 + b];
    K.piso({ tile: 'gesso', y: 0.014 }); K.piso({ tile: 'quadros', r: [r[0] + b, r[1] + b, r[2] - b, r[3] - b], y: 0.017 }); K.cercadura('borda-piso', { r, w: b, y: 0.018 });
    if (l) { const a = l.z - 1.24 - (r[1] + b), k = Math.min(1, a / 1.8); if (k > 0.5) K.medalhao('polvo', { x: 0, z: r[1] + b + 0.9 * k, k, y: 0.021 }); const c = r[3] - b - (l.z + 1.24), g = Math.min(1.1, c / 1.8); if (g > 0.5) K.medalhao('golfinhos', { x: 0, z: r[3] - b - 0.9 * g, k: g, y: 0.021 }); }
  }
  function simples(S, K) { molduras(S, K); pe(S, K); for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de: 1.4, tile: 'gesso', sai: 0.02 }); K.teto({ tile: 'teto-espiral' }); K.piso({ tile: 'gesso' }); pecas(S, K); }
  Sa.estilo('classico', { trono });
})(window.G);
