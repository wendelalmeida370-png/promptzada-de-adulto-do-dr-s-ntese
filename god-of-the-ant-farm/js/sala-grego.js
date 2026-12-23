'use strict';
// ============================================================
//  The noble rooms, the Greek's: the recipe of its halls of
//  power — G.Sala3D (js/sala3d.js) runs it, with the pieces of
//  its pack js/nobre-grego.js (made by arte/nobre/povos/grego.py).
//  «The ivory and the sea». The throne: grey marble slabs and red
//  stucco between fluted pilasters, the bronze shields of the wars
//  on the ivory over them, the procession whole round the hall
//  under the dentils, blue coffers with their gilded roses, a
//  carpet of pebbles down the nave to the throne, and behind it, up
//  from the dais, the aedicule with the two griffins. The council:
//  yellow earth, the painted sea, a coffered vault. The audience:
//  the frieze of the eight emblems under a loggia. The banquet: the
//  liveliest wall. The temple: the goddess of ivory and gold. The contract and the art direction: planos/vitrine.md.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const LADOS = ['fundo', 'dir', 'frente', 'esq'], AZUL = '#2a4f8c', MARFIM = '#fbf1dd', MARMORE = '#f6f1e8', CEU = '#a9c3d2', OCRE = '#f1dfbd', CORAL = '#e6ab92';
  const paredeDe = (S, k) => !S.lados[k].aberto, giro = F => Math.atan2(F.n[0], F.n[1]), em = (F, u, y, d) => [F.o[0] + F.u[0] * u + F.n[0] * d, y, F.o[1] + F.u[1] * u + F.n[1] * d];
  // (the frames of every opening, before the walls: the bands know them; and the free runs of a side between two heights, their frames out)
  const MJ = 0.24, MP = 0.32;
  function molduras(S, K) { for (const k of LADOS) if (paredeDe(S, k)) for (const v of K.vaos(k)) if (v.tipo === 'janela') K.moldura(k, v, { trim: 'batente', w: MJ, sai: 0.075 }); else K.moldura(k, v, { trim: 'batente', w: MP, sai: 0.09 }); }
  function livres(S, K, k, y0, y1) { const F = S.lados[k], L = F.len / 2; let out = [[-L, L]]; for (const v of K.vaos(k)) { const m = v.tipo === 'janela' ? MJ : MP; if (v.y1 + m < y0 || (v.y0 > 0.1 ? v.y0 - m : 0) > y1) continue; out = out.flatMap(([a, b]) => [[a, Math.min(b, v.u0 - m)], [Math.max(a, v.u1 + m), b]]).filter(q => q[1] - q[0] > 0.02); } return out; }
  // (the highest top of the openings, their frames on, up to a height)
  const topo = (S, K, ate) => { let t = 0; for (const k of LADOS) for (const v of K.vaos(k)) { const y = v.y1 + (v.tipo === 'janela' ? MJ : MP); if (y < ate) t = Math.max(t, y); } return t; };

  // the walls of the hall, from the foot to the ceiling's soffit (y1): grey slabs, the red stucco, the meander over the doors' frames, the ivory
  // field, the architrave; the procession whole over the windows' frames, right under the dentils — or, where they climb too high for it,
  // at the height one reads it best, stopped at their frames, a pale course over it
  function paredes(S, K, y1, o) {
    o = o || {}; const alto = y1 > 6.2, friso = alto && o.friso !== false, tJ = topo(S, K, y1 - 0.6); const yC = y1 - 0.36, yD = yC - 0.25, yO = yD - 0.11;
    const cabe = Math.min(1, yO - Math.max(6.2, tJ + 0.01)), junto = friso && cabe > 0.58, hF = junto ? cabe : 1, yF = !friso ? yO : junto ? yO - hF : Math.min(6.3, yO - 1.2), yA = alto ? yF - (friso ? 0.46 : 0) : yF; const yM = alto ? Math.min(yA - 0.9, Math.max(3.6, topo(S, K, 5) + 0.01)) : yA - 0.32;
    const cor = o.cor, meio = o.meio || 'reboco'; molduras(S, K); K.linha('rodape', { y: 0, perfil: 'rodape', sai: 0.07 });
    // (each facing runs on behind the band that covers its joint: over a door the band stops at, the wall is whole)
    for (const k of LADOS) if (paredeDe(S, k)) { K.parede(k, { de: 0.2, ate: 1.42, tile: 'ortostato', sai: 0.045 }); K.parede(k, { de: 1.42, ate: yM + (alto ? 0.31 : 0.34), tile: meio, sai: 0.03, cor }); if (alto) K.parede(k, { de: yM + 0.31, ate: yC + 0.1, tile: 'muro', sai: 0.02, cor: o.corAlta || MARFIM }); }
    K.linha('moldura', { y: 1.34, sai: 0.075, perfil: [[0, 0], [0.05, 0.005], [0.075, 0.03, 0.12], [0.075, 0.13, 0.92], [0.06, 0.155], [0, 0.16]] });
    K.linha('meandro', { y: yM, sai: 0.04 });
    if (friso) { K.linha('arquitrave', { y: yA, h: 0.46, sai: 0.07 }); K.linha('friso', { y: yF, h: hF, sai: 0.035, mais: K.tem('trim', 'friso-2') ? ['friso-2'] : null }); if (!junto) K.linha('moldura', { y: yF + hF, sai: 0.06 }); }
    K.linha('ovos', { y: yO, h: 0.12, perfil: [[0, 0, 0], [0.045, 0.005, 0.04], [0.075, 0.04], [0.095, 0.085], [0.1, 0.11, 0.97], [0, 0.11, 1]] }); K.linha('denticulo', { y: yD, h: 0.25, sai: 0.15 });
    K.linha('cornija', { y: yC, perfil: Sa.perfil('gola', 0.36, 0.34, 0.17) });
    return { yM, yA, yF, yO, yC, alto };
  }
  // a half column on a wall: the column's own pieces pressed flat — under the twelve centimetres a body may meet —, its head whole
  function pilastra(S, K, k, u, y1, y0, e) {
    const F = S.lados[k], ry = giro(F), f = e || 1, hb = 0.45 * f, hc = 0.75 * f, p = f * (e ? 0.6 : 0.33), y = y0 || 0.012; if (!K.tem('modelo', 'coluna-fuste')) return;
    K.modelo('coluna-base', { p: em(F, u, y, 0), ry, k: [f, f, p * 0.72], corte: 'olho', lod: 1 }); K.modelo('coluna-fuste', { p: em(F, u, y + hb - 0.012, 0), ry, k: [f, y1 - hc - hb - y + 0.012, p], corte: 'olho', lod: 1 }); K.modelo('coluna-capitel', { p: em(F, u, y1 - hc, 0), ry, k: [f, f, e ? f * 0.7 : 0.5], corte: 'olho', lod: 1 });
  }
  // (an order of half columns on the dado: each on a small block at the slabs' moulding, over whatever bench the plan stands by the wall)
  function meiaColuna(S, K, k, u, y1) { const F = S.lados[k], a = em(F, u, 0, 0.055), b = 0.40, x = Math.abs(F.n[0]) > 0.5; K.bloco(x ? [a[0] - 0.055, 1.30, a[2] - b, a[0] + 0.055, 1.52, a[2] + b] : [a[0] - b, 1.30, a[2] - 0.055, a[0] + b, 1.52, a[2] + 0.055], { trim: 'moldura', topo: 'liso', base: 'liso', faces: (F.n[0] > 0.5 ? 'X' : F.n[0] < -0.5 ? 'x' : F.n[1] > 0 ? 'Z' : 'z') + (x ? 'zZ' : 'xX') + 'Yy', corte: 'olho' }); pilastra(S, K, k, u, y1, 1.52); }
  const escudo = (S, K, k, u, y, d) => K.tem('modelo', 'escudo') && K.modelo('escudo', { p: em(S.lados[k], u, y - d / 2, 0.035), ry: giro(S.lados[k]), k: y - d / 2 < 2.4 ? [d / 1.47, d / 1.47, Math.min(d / 1.47, 0.5)] : d / 1.47, corte: 'olho', lod: 0 }); // (flatter within a body's reach: law 1)
  // a painting on a wall: on a slab of marble that stands a hand's breadth round it
  function quadro(S, K, k, u0, u1, y0, y1, mural) { const m = 0.09; if (!K.tem('mural', mural)) return false; K.parede(k, { u0: u0 - m, u1: u1 + m, de: y0 - m, ate: y1 + m, tile: 'liso', sai: 0.05 }); return K.parede(k, { u0, u1, de: y0, ate: y1, mural, sai: 0.066 }); }
  // the frieze of the eight emblems: the red panels in relief between their blue triglyphs, on every free run of the walls, a triglyph at both ends
  function dorico(S, K, y, h) {
    if (!K.tem('modelo', 'metopa-1') || !K.tem('modelo', 'triglifo')) return; const e = h / 0.525, wT = 0.34 * e, wM = 0.46 * e; let j = Math.floor(S.dado(5) * 8);
    for (const k of LADOS) if (paredeDe(S, k)) for (const [a, b] of livres(S, K, k, y - 0.05, y + h + 0.05)) { const L = b - a, F = S.lados[k], ry = giro(F); if (L < wM) continue; const metopa = (u, s) => K.modelo('metopa-' + (j++ % 8 + 1), { p: em(F, u, y, 0.045), ry, k: [e * s, e, 1.1], corte: 'olho', lod: 0 });
      // (as many as fit with no panel out of its shape by more than a fifth; what is over is left to the wall at both ends)
      const n = Math.floor((L - wT) / (wT + wM * 0.82)); if (n < 1) { metopa((a + b) / 2, 1); continue; } const s = Math.min(1.2, ((L - wT) / n - wT) / wM), p = wT + wM * s, u0 = (a + b) / 2 - n * p / 2;
      for (let i = 0; i <= n; i++) { K.modelo('triglifo', { p: em(F, u0 + i * p, y, 0.045), ry, k: e, cor: AZUL, corte: 'olho', lod: 0 }); if (i < n) metopa(u0 + (i + 0.5) * p, s); } }
  }
  // an order of small half columns on the walls, from y0 to y1, between the openings: as far apart as passo lets them
  function galeria(S, K, y0, y1, passo) { const e = Math.min(0.5, (y1 - y0) / 7); for (const k of LADOS) if (paredeDe(S, k)) for (const [a, b] of livres(S, K, k, y0, y1)) { const L = b - a - 0.9 * e; if (L < 0) continue; const n = Math.round(L / passo); for (let i = 0; i <= n; i++) pilastra(S, K, k, n ? (a + b) / 2 - L / 2 + L * i / n : (a + b) / 2, y1, y0, e); } }

  // the coffers over the whole room — or, with the plan's columns, over the nave and over each aisle, the architrave on the columns between
  function teto(S, K, y) {
    const cs = S.colunas, fundo = S.H > 6 ? 0.28 : 0.2, t = (y || S.H) - 0.03, y1 = t - fundo; const xs = [...new Set(cs.map(c => Math.round(c.x * 10) / 10))].filter(x => Math.abs(x) > 1).sort((a, b) => a - b); const W = S.W / 2, D = S.D / 2;
    if (xs.length === 2) {
      const e = 0.42, hv = 0.5; for (const r of [[-W, -D, xs[0] - e, D], [xs[0] + e, -D, xs[1] - e, D], [xs[1] + e, -D, W, D]]) K.caixoes({ r, fundo, y: t, trim: 'ovos', outra: 'caixao-2', sombra: 0.45 });
      for (const x of xs) { K.bloco([x - e, y1 - hv, -D, x + e, y1 + 0.05, D], { trim: 'arquitrave', corte: 'olho', faces: 'xXy', teto: 1 }); for (const s of [-1, 1]) K.varre([[0, 0], [0.05, 0.005], [0.09, 0.06], [0.1, 0.12], [0, 0.12]], s > 0 ? [[x + e, y1 - 0.12, D], [x + e, y1 - 0.12, -D]] : [[x - e, y1 - 0.12, -D], [x - e, y1 - 0.12, D]], { trim: 'ovos', corte: 'olho' }); }
      for (const c of cs) K.coluna(c, { ate: y1 - hv + 0.01 });
    } else K.caixoes({ fundo, y: t, trim: 'ovos', outra: 'caixao-2', sombra: 0.45 });
    return y1;
  }
  // the pavement: marble slabs, and on them a carpet of pebbles in its two borders, the emblem in it (or, claro, the borders alone on the marble)
  function chao(S, K, r, emblema, claro) {
    const W = S.W / 2, D = S.D / 2; if (claro) K.piso({ tile: 'marmore' }); else for (const q of [[-W, -D, r[0], D], [r[2], -D, W, D], [r[0], -D, r[2], r[1]], [r[0], r[3], r[2], D]]) if (q[2] - q[0] > 0.02 && q[3] - q[1] > 0.02) K.piso({ tile: 'marmore', r: q });
    const a = 0.3, b = a + 0.6; K.cercadura('borda-ondas', { r, w: a, y: 0.018 }); const largo = Math.min(r[2] - r[0], r[3] - r[1]) > 4.4, c = largo ? b : a; if (largo) K.cercadura('borda-flores', { r: [r[0] + a, r[1] + a, r[2] - a, r[3] - a], w: 0.6, y: 0.018 });
    const m = [r[0] + c, r[1] + c, r[2] - c, r[3] - c]; if (!claro) K.piso({ tile: 'seixo', r: m });
    if (emblema) { const k = Math.min(1.25, (m[2] - m[0] - 0.12) / 3.2, (m[3] - m[1] - 0.12) / 3.2); if (k > 0.5) { const z = Math.max(m[1] + 1.6 * k + 0.06, Math.min(m[3] - 1.6 * k - 0.06, emblema[1])); K.medalhao('emblema', { x: emblema[0], z, k, y: 0.021 }); } }
  }
  // the plan's furniture of state in the people's own shapes
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta', banco: 'banco-corte' };
  const AJUSTA = { 'banco-corte': 1, banco: 1, 'mesa-conselho': 1 }, metal = S => (S.tem('bronze') || S.tem('ouro') ? '#9a6430' : '#b9694a'); // (a bowl, a table's leg: bronze where the people has it, else its red clay)
  // (and of their marble what the pack has no sculpture of: the benches of who comes to pray, the table with its key along the edge and its bronze legs)
  const pecas = (S, K) => { for (const it of S.itens) { if (PECAS[it.kind]) K.item(it, PECAS[it.kind], { ajusta: !!AJUSTA[it.kind] }); else if (it.kind === 'banco-fieis') laje(K, it, 0.07, 'ovos', 0); else if (it.kind === 'mesa') laje(K, it, 0.09, 'meandro', metal(S)); } };
  function laje(K, it, orla, trim, pernas) {
    const { x, y, z, w, d, h } = it, ry = it.ry || 0, c = Math.cos(ry), s = Math.sin(ry), t = 0.035, cx = (u0, u1, v0, v1, y0, y1, q) => { const um = (u0 + u1) / 2, vm = (v0 + v1) / 2, X = x + um * c + vm * s, Z = z - um * s + vm * c, a = (u1 - u0) / 2, b = (v1 - v0) / 2; K.bloco([X - a, y + y0, Z - b, X + a, y + y1, Z + b], Object.assign({ ry, corte: 'trama', tile: 'liso' }, q)); };
    K.toma(it); cx(-w / 2, w / 2, -d / 2, d / 2, h - t, h, { topo: pernas ? 'ortostato' : 'liso', base: 'liso', faces: 'xXzZyY' }); cx(-w / 2 + 0.03, w / 2 - 0.03, -d / 2 + 0.03, d / 2 - 0.03, h - t - orla, h - t, { tile: null, trim, base: 'liso', faces: 'xXzZy' });
    if (!pernas) { for (const e of [-1, 1]) cx(e * w * 0.36 - 0.06, e * w * 0.36 + 0.06, -d / 2 + 0.05, d / 2 - 0.05, 0.012, h - t - orla, { faces: 'xXzZ' }); return; }
    for (const e of [-1, 1]) for (const f of [-1, 1]) { const u = e * (w / 2 - 0.09), v = f * (d / 2 - 0.09), H = h - t - orla; K.torno([[0.045, 0], [0.045, 0.025], [0.022, 0.05], [0.030, H * 0.5], [0.022, H - 0.06], [0.042, H - 0.02], [0.042, H]], { p: [x + u * c + v * s, y + 0.012, z - u * s + v * c], tile: 'liso', cor: pernas, n: 14, corte: 'trama' }); }
  }
  // the dais: its steps' faces strips of marble, its treads and its top slabs — on the plan's own steps (three of fifteen centimetres,
  // their treads thirty)
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e);
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: 'marmore', faces: 'xXZY', corte: 'trama' }); }
    // (the sides under the steps behind: whole to the floor)
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'degrau', faces: 'xX', corte: 'trama' });
    return { x0, x1, z0, z1, h: e.h };
  }

  // the aedicule: a little temple front against the back wall — two slender columns from y0 up to y1 (their axes at ±u, e their scale against the
  // hall's own), the architrave, the dentils and the cornice over them, the painted gable, its palmettes. fora: how far its columns stand from the
  // wall (0: half columns pressed on it, where one may walk). → the height of the gable's tip
  function edicula(S, K, y0, y1, u, e, fora) {
    const D = S.D / 2, Z = -D + 0.02, hb = 0.45 * e, hc = 0.75 * e, L = u + 0.40 * e, f = (fora || 0.10) + 0.38 * e, hA = 0.40 * e + 0.08, ya = y1 + hA, yd = ya + 0.16, yg = yd + 0.15, Lg = L + 0.24, k = 0.36, hG = Lg * k;
    for (const s of [-1, 1]) if (fora) { const p = [s * u, y0, Z + fora]; K.modelo('coluna-base', { p, k: e, corte: 'olho' }); K.modelo('coluna-fuste', { p: [p[0], y0 + hb - 0.005, p[2]], k: [e, y1 - y0 - hb - hc + 0.01, e], corte: 'olho' }); K.modelo('coluna-capitel', { p: [p[0], y1 - hc, p[2]], k: e, corte: 'olho' }); } else pilastra(S, K, 'fundo', s * u, y1, y0, e);
    K.bloco([-L, y1 - 0.005, Z, L, ya, Z + f], { trim: 'arquitrave', base: 'liso', faces: 'xXZy', corte: 'olho', teto: 1 }); const volta = (a, y) => [[-L - a, y, Z], [-L - a, y, Z + f + a], [L + a, y, Z + f + a], [L + a, y, Z]];
    K.varre([[0, 0], [0.05, 0.002], [0.06, 0.15], [0, 0.16]], volta(0, ya), { trim: 'denticulo', corte: 'olho' }); K.varre([[0.04, 0], [0.08, 0.01], [0.11, 0.05], [0.20, 0.10], [0.23, 0.15], [0, 0.15]], volta(0, yd), { trim: 'gola', corte: 'olho' });
    const zt = Z + f, tri = (z, cor, y, w) => K.superficie({ tile: 'liso', cor, corte: 'olho', nu: 2, nv: 1, f: (a, c) => { const X = (a - 0.5) * 2 * w; return [X, y + c * Math.max(0.001, (w - Math.abs(X)) * k), z]; } }); tri(zt - 0.04, AZUL, yg, Lg - 0.06);
    const P = (x, z) => [x, yg + (Lg - Math.abs(x)) * k, z], sobe = z => [P(-Lg, z), P(0, z), P(Lg, z)]; K.varre([[-0.06, -0.10], [0.05, -0.10], [0.08, -0.06], [0.16, -0.02], [0.20, 0.06], [0.20, 0.09], [-0.10, 0.09]], sobe(zt), { trim: 'gola', corte: 'olho' }); K.varre([[0.18, 0.085], [-f, 0.085]], sobe(zt), { tile: 'liso', corte: 'olho' });
    if (K.tem('modelo', 'escudo')) K.modelo('escudo', { p: [0, yg + 0.03, zt - 0.03], k: [hG * 0.44, hG * 0.44, 0.4], corte: 'olho', lod: 1 }); for (const s of [-1, 1]) for (const [x, q] of [[0.36, 0.30], [0.58, 0.18]]) if (K.tem('modelo', 'antefixa')) K.modelo('antefixa', { p: [s * Lg * x, yg + 0.02, zt - 0.03], k: q * hG / 0.17, corte: 'olho', lod: 1 });
    if (K.tem('modelo', 'acroterio')) { K.modelo('acroterio', { p: [0, yg + hG + 0.06, zt + 0.02], k: 0.52 * e + 0.16, corte: 'olho', lod: 1 }); for (const s of [-1, 1]) K.modelo('acroterio', { p: [s * (Lg - 0.10), yg + 0.10, zt + 0.02], k: 0.36 * e + 0.10, corte: 'olho', lod: 1 }); }
    return yg + hG;
  }
  const altoEdicula = (u, e) => 0.40 * e + 0.08 + 0.31 + (u + 0.40 * e + 0.24) * 0.36 + 0.95 * (0.52 * e + 0.16); // (from the columns' heads to the palmette's tip)

  function trono(S, K) {
    const y1 = teto(S, K), A = paredes(S, K, y1), e = estrado(S, K), D = S.D / 2, F = S.lados.fundo; const t = S.itens.find(q => q.as === 'trono');
    // (behind the throne: the aedicule rising from the dais itself, its two columns between the throne and its lamps, the gable's palmette under the
    // procession; between them, over the throne's crest, the griffins; the wall there red up to the architrave, the throne whole and free against
    // it. Where a window breaks the wall, the painting alone, framed)
    const livre = a => !F.aberto && !F.vaos.some(v => v.u1 > -a && v.u0 < a && v.y0 < 6.3), xc = S.colunas.length ? Math.min(...S.colunas.map(c => Math.abs(c.x))) + 1.2 : S.W / 2;
    if (t && Math.abs(t.x) < 0.3 && livre(1.9) && K.tem('modelo', 'coluna-capitel')) {
      const T = G.Nobre3D.modelo(S.povo, 'trono'), crista = t.y + (T ? T.box[4] : 2), y0 = e ? e.h + 0.012 : 0.012, pe = 0.62, u = 1.2, y = Math.min(y0 + 5.2, A.yF - 0.04 - altoEdicula(u, pe)); const vaos = F.vaos.map(v => Math.min(Math.abs(v.u0), Math.abs(v.u1)) - MJ);
      if (A.alto) K.parede('fundo', { u0: -Math.min(xc, ...vaos), u1: Math.min(xc, ...vaos), de: A.yM + 0.3, ate: A.yF, tile: 'reboco', sai: 0.024 }); if (y - crista > 1.2) { edicula(S, K, y0, y, u, pe, e ? 0.36 : 0); const h = Math.min(y - 0.06 - crista - 0.10, 1.92 * 3.4 / 3) - 0.18, w = h * 3 / 3.4; quadro(S, K, 'fundo', -w / 2, w / 2, y - 0.15 - h, y - 0.15, 'painel-trono'); }
    }
    else if (t && livre(0.9)) quadro(S, K, 'fundo', -0.85, 0.85, 2.3, 4.2, 'painel-trono');
    // (the aisles' walls answer the columns: a half column before each, a shield in each bay)
    const ym = (A.yM + 0.32 + A.yA) / 2, d = Math.min(1.25, A.yA - A.yM - 0.8);
    for (const k of ['esq', 'dir']) { const L = S.lados[k]; if (L.aberto) continue; const s = k === 'esq' ? -1 : 1, us = S.colunas.filter(c => c.x * s > 1).map(c => c.z * L.u[1]).sort((a, b) => a - b); const pode = u => K.vaos(k).every(v => u + 0.37 < v.u0 - MP || u - 0.37 > v.u1 + MP);
      if (A.alto) for (const u of us) if (pode(u)) meiaColuna(S, K, k, u, A.yA + 0.01); if (d > 0.6) for (let i = 0; i + 1 < us.length; i++) escudo(S, K, k, (us[i] + us[i + 1]) / 2, ym, d); }
    pecas(S, K); if (t) { const z = t.z + t.d / 2 + 0.3; if (e) K.modelo('escabelo', { p: [t.x, t.y + 0.012, Math.min(z, e.z1 - 0.8)] }); }
    const xs = S.colunas.map(c => Math.abs(c.x)).filter(x => x > 1); const nx = xs.length ? Math.min(...xs) - 0.62 : 3.1; const z0 = e ? e.z1 + 0.12 : (t ? t.z + t.d / 2 + 0.7 : -D + 1); chao(S, K, [-nx, z0, nx, D - 0.35], [0, (z0 + D - 0.35) / 2]);
    K.fachos();
  }

  // the walls of the lesser rooms: the grey slabs lower, drafted marble or stucco up to a band (yM), marble over it; nothing but the cornice above
  function sereno(S, K, y1, o) {
    const yC = y1 - (o.hC || 0.36), yM = o.yM; molduras(S, K); K.linha('rodape', { y: 0, perfil: 'rodape', sai: 0.07 }); const sobe = o.sobe || {};
    for (const k of LADOS) if (paredeDe(S, k)) { K.parede(k, { de: 0.2, ate: 1.06, tile: 'ortostato', sai: 0.045 }); K.parede(k, { de: 1.06, ate: yM + 0.05, tile: o.meio, sai: 0.02, cor: o.cor }); K.parede(k, { de: yM + 0.05, ate: sobe[k] || yC + 0.1, tile: o.alto || 'liso', sai: 0.02, cor: o.corAlta || MARMORE }); }
    K.linha('moldura', { y: 0.98, sai: 0.075, perfil: [[0, 0], [0.05, 0.005], [0.075, 0.03, 0.12], [0.075, 0.13, 0.92], [0.06, 0.155], [0, 0.16]] });
    K.linha('cornija', { y: yC, h: o.hC || 0.36, perfil: Sa.perfil('gola', o.hC || 0.36, 0.30, 0.10) }); return yC;
  }
  // (the longest run of blank wall in a room between two heights, for its painting: { k, a, b })
  function pano(S, K, y0, y1, menos) { let m = null; for (const k of LADOS) if (paredeDe(S, k) && k !== menos) for (const [a, b] of livres(S, K, k, y0, y1)) if (!m || b - a > m.b - m.a + 0.01) m = { k, a, b }; return m; }
  // (the painted sea, twice as wide as high, in the middle of a run of wall)
  function mar(S, K, m, y0, h) { if (!m || !K.tem('mural', 'mar')) return null; const w = Math.min(h * 2, m.b - m.a - 0.7), c = (m.a + m.b) / 2; if (w < 1.6) return null; quadro(S, K, m.k, c - w / 2, c + w / 2, y0, y0 + w / 2, 'mar'); return { k: m.k, u: c, w, y1: y0 + w / 2 }; }

  // (the coffers across a vault, at the size their picture has)
  const nuA = (a, fl) => { const R = (a * a + fl * fl) / (2 * fl); return Math.max(1, Math.round(2 * R * Math.asin(Math.min(1, a / R)) / 1.36)); };
  // the council: the walls of yellow earth and ivory under a coffered vault, the sea along the wall the counsellors face
  function conselho(S, K) {
    const W = S.W / 2, D = S.D / 2; if (S.H < 6.5) return aposento(S, K); const tJ = Math.max(7, topo(S, K, S.H - 0.6)); let y = tJ + 0.32, fl = Math.min(W * 0.55, S.H - 0.24 - y); if (fl > 0.7) K.abobada({ r: [-W, -D, W, D], y, flecha: fl, fundo: 0.16, tile: 'caixao', trim: 'ovos', nu: nuA(W, fl), nv: Math.max(1, Math.round(S.D / 1.38)) }); else { y = teto(S, K); fl = 0; } // (windows up under the ceiling leave a vault no room)
    const yM = 4.72; sereno(S, K, y, { yM, meio: 'muro', alto: 'muro', cor: OCRE, corAlta: MARFIM, hC: 0.30, sobe: fl ? { fundo: S.H - 0.02, frente: S.H - 0.02 } : {} }); K.linha('meandro', { y: yM, sai: 0.04 });
    const q = mar(S, K, pano(S, K, 1.4, 4.6), 1.62, 2.86), ys = (yM + 0.32 + y - 0.3) / 2;
    for (const k of LADOS) if (paredeDe(S, k) && y - yM > 1.9) for (const [a, b] of livres(S, K, k, ys - 0.6, ys + 0.6)) { const n = Math.min(3, Math.floor((b - a) / 1.9)), c = q && q.k === k ? q.u : (a + b) / 2; for (let i = 0; i < n; i++) escudo(S, K, k, c + (i - (n - 1) / 2) * 1.85, ys, 1.2); }
    if (fl) for (const k of ['fundo', 'frente']) if (paredeDe(S, k)) escudo(S, K, k, 0, y + fl * 0.46, Math.min(1.2, fl * 0.72));
    if (S.W > 6 && livres(S, K, 'fundo', 1.6, 4).some(([a, b]) => a < -0.7 && b > 0.7)) quadro(S, K, 'fundo', -0.66, 0.66, 1.7, 1.7 + 1.32 * 3.4 / 3, 'painel-trono');
    pecas(S, K); chao(S, K, [-W + 0.35, -D + 0.35, W - 0.35, D - 0.35], null, true); K.fachos({ k: 0.8 });
  }
  // the audience: white marble and, over the doors, the eight emblems in relief all round; over them a loggia of half columns against the
  // sky's own blue; the hunt on the floor for who waits
  function audiencia(S, K) {
    const W = S.W / 2, D = S.D / 2; if (S.H < 6.5) return aposento(S, K); const y1 = teto(S, K); const yT = 3.72; sereno(S, K, y1, { yM: yT, meio: 'muro', cor: MARMORE, corAlta: CEU }); K.linha('ovos', { y: yT - 0.10, h: 0.12, sai: 0.08 }); const g = pano(S, K, 1.3, yT - 0.2); if (g && g.b - g.a > 2.6) { const c = (g.a + g.b) / 2; quadro(S, K, g.k, c - 0.86, c + 0.86, 1.36, 1.36 + 1.72 * 3.4 / 3, 'painel-trono'); if (g.b - g.a > 5) for (const e of [-1, 1]) escudo(S, K, g.k, c + e * 1.9, 2.33, 1.2); }
    dorico(S, K, yT + 0.02, 0.78); K.linha('moldura', { y: yT + 0.80, sai: 0.12 });
    K.linha('denticulo', { y: y1 - 0.61, h: 0.25, sai: 0.15 }); K.linha('arquitrave', { y: y1 - 1.05, h: 0.44, sai: 0.10 }); galeria(S, K, yT + 0.96, y1 - 1.04, 1.5); pecas(S, K); chao(S, K, [-W + 0.6, -D + 0.6, W - 0.6, D - 0.6], [0, 0]); K.fachos({ k: 0.8 });
  }
  // the banquet: walls of coral, the sea on one, the griffins between two shields on another, the procession close over the tables
  function banquete(S, K) {
    const W = S.W / 2, D = S.D / 2, y1 = teto(S, K), baixa = y1 < 6, hC = baixa ? 0.24 : 0.36, yJ = topo(S, K, y1 - 0.9) + 0.02, hF = Math.min(0.95, Math.max(0.58, y1 - hC - Math.max(yJ, 3.05) - 0.16)), yF = y1 - hC - hF, yM = yF - 0.14;
    sereno(S, K, y1, { yM, meio: 'muro', cor: CORAL, hC }); K.linha('moldura', { y: yM, h: 0.15, sai: 0.07 }); K.linha('friso', { y: yF, h: hF, sai: 0.05, mais: K.tem('trim', 'friso-2') ? ['friso-2'] : null });
    const h = Math.min(2.4, yM - 1.6), m = mar(S, K, pano(S, K, 1.3, yM - 0.1), 1.35, h), g = m && pano(S, K, 1.3, yM - 0.1, m.k); if (g) { const w = h * 3 / 3.4 / 2, c = (g.a + g.b) / 2; if (g.b - g.a > w * 2 + 0.5) quadro(S, K, g.k, c - w, c + w, 1.35, 1.35 + h, 'painel-trono'); if (g.b - g.a > w * 2 + 3) for (const e of [-1, 1]) escudo(S, K, g.k, c + e * (w + 0.95), 1.35 + h / 2, 0.95); }
    pecas(S, K); chao(S, K, [-W + 0.4, -D + 0.4, W - 0.4, D - 0.4], [0, 0]); K.fachos({ k: 0.8 });
  }
  // the entrance: the hall's walls without its procession, the emblems over the doors
  function vestibulo(S, K) { if (S.H < 6.5) return aposento(S, K); audiencia(S, K); }
  // the chambers: the sea's pale blue below, ivory above, one painting over the bed or the longest wall, low coffers
  function aposento(S, K) {
    const W = S.W / 2, D = S.D / 2, y1 = teto(S, K), alto = y1 > 6.2, yM = alto ? 4.5 : Math.min(y1 - 0.72, Math.max(2.95, topo(S, K, y1 - 0.7) + 0.01)); sereno(S, K, y1, { yM, meio: 'muro', cor: CEU, corAlta: MARFIM, hC: alto ? 0.36 : 0.26 }); K.linha('meandro', { y: yM, h: alto ? 0.32 : 0.24, sai: 0.04 });
    const m = pano(S, K, 1.3, Math.min(yM, 3.2)); mar(S, K, m, 1.35, Math.min(yM - 1.55, 2.4)); pecas(S, K); chao(S, K, [-W + 0.3, -D + 0.3, W - 0.3, D - 0.3], null, true); K.fachos({ k: 0.7 });
  }
  // the temple's inside: not the king's hall but the god's house — drafted marble over the grey slabs, a sea-blue band under the meander, the
  // procession, half columns down both sides with a shield between each two; against the back wall, in her aedicule, the goddess of the sea and
  // the olive, of ivory and gold, a ship in her hand, twice a man's height over her carved base; the altar before her with its four emblems
  function nave(S, K) {
    const W = S.W / 2, D = S.D / 2, y1 = teto(S, K), A = paredes(S, K, y1, { meio: 'muro', cor: MARMORE, corAlta: MARMORE }), n = Math.max(1, Math.round((S.D - 1.6) / 2.4)), F = S.lados.fundo, im = S.itens.find(q => q.kind === 'idolo'), al = S.itens.find(q => q.kind === 'altar'), M = G.Nobre3D.modelo(S.povo, 'deusa');
    const hB = Math.min(0.5, A.yM - 1.75); if (hB > 0.15) for (const k of LADOS) if (paredeDe(S, k)) K.parede(k, { de: A.yM - hB, ate: A.yM + 0.05, tile: 'liso', sai: 0.024, cor: AZUL }); // (the blue band)
    if (im && M) {
      K.toma(im); const a = im.w / 2, d = im.d / 2, hp = 0.62, topoE = A.alto ? A.yF - 0.05 : y1 - 0.45, cx = (s, y, t, q) => K.bloco([im.x - a + s, y, im.z - d + s, im.x + a - s, t, im.z + d - s], Object.assign({ corte: 'trama', faces: 'xXZ' }, q)), pe = 0.55, u = 1.02, yc = topoE - altoEdicula(u, pe), livre = !F.aberto && !F.vaos.length && yc > 2.6, k = Math.min(1, ((livre ? yc : topoE) - 0.10 - hp) / M.box[4]);
      cx(0, 0.01, 0.10, { tile: 'liso', topo: 'liso' }); cx(0.045, 0.10, hp - 0.14, { trim: K.tem('trim', 'friso-2') ? 'friso-2' : 'friso' }); cx(0.01, hp - 0.14, hp, { trim: 'moldura', topo: 'liso', base: 'liso', faces: 'xXZYy' }); K.modelo('deusa', { p: [im.x, hp, im.z], k });
      if (livre) { edicula(S, K, 1.52, yc, u, pe, 0); K.parede('fundo', { u0: -u + 0.14, u1: u - 0.14, de: 1.5, ate: yc, tile: 'liso', sai: 0.03, cor: AZUL }); }
    }
    if (al) {
      const { x, z } = al, a = al.w / 2, d = al.d / 2, h = al.h, cx = (s, y, t, q) => K.bloco([x - a + s, y, z - d + s, x + a - s, t, z + d - s], Object.assign({ corte: 'trama' }, q)); K.toma(al);
      cx(0, 0.01, 0.10, { tile: 'liso', topo: 'liso' }); cx(0.05, 0.10, h - 0.27, { tile: 'liso', faces: 'xXzZ' }); cx(0.045, h - 0.27, h - 0.16, { trim: 'meandro', faces: 'xXzZ' }); cx(0.02, h - 0.16, h - 0.08, { trim: 'ovos', base: 'liso', faces: 'xXzZy' }); cx(0, h - 0.08, h, { tile: 'liso', topo: 'liso', base: 'liso', faces: 'xXzZyY' });
      if (K.tem('modelo', 'metopa-1')) { const m = (h - 0.27 - 0.13) / 0.53, j = Math.floor(S.dado(5) * 8); [[-0.27, d - 0.05, 0], [0.27, d - 0.05, 0], [-0.27, 0.05 - d, Math.PI], [0.27, 0.05 - d, Math.PI]].forEach(([dx, dz, ry], i) => K.modelo('metopa-' + ((j + i) % 8 + 1), { p: [x + dx, 0.115, z + dz], ry, k: [m, m, 0.9], corte: 'trama', lod: 0 })); } // (whole panels: a procession cut at the corners is no procession)
      K.torno([[0.07, 0], [0.05, 0.02], [0.15, 0.07], [0.18, 0.10], [0.155, 0.10], [0.02, 0.05]], { p: [x, h, z], tile: 'liso', cor: metal(S), n: 24 });
    }
    const pode = (k, u) => K.vaos(k).every(v => u + 0.37 < v.u0 - MP || u - 0.37 > v.u1 + MP), d = A.alto ? Math.min(1.15, A.yA - A.yM - 0.8) : 0;
    for (const k of ['esq', 'dir']) if (paredeDe(S, k)) for (let i = 0; i <= n; i++) { const u = -D + 0.8 + (S.D - 1.6) * i / n, m = u + (S.D - 1.6) / n / 2; if (pode(k, u)) meiaColuna(S, K, k, u, A.yA + 0.01); if (i < n && d > 0.6 && pode(k, m)) escudo(S, K, k, m, (A.yM + 0.32 + A.yA) / 2, d); }
    pecas(S, K); chao(S, K, [-W + 0.4, -D + 0.6, W - 0.4, D - 0.4], null, true); K.fachos();
  }
  Sa.estilo('grego', { nave, trono, conselho, audiencia, banquete, vestibulo, aposento });
})(window.G);
