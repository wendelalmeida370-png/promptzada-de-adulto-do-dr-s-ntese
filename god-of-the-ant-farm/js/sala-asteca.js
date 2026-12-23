'use strict';
// ============================================================
//  The noble rooms, the Aztec's: the recipe of its halls of
//  power — G.Sala3D (js/sala3d.js) runs it, with the pieces of
//  its pack js/nobre-asteca.js (made by arte/nobre/povos/asteca.py).
//  The contract and the art direction: planos/vitrine.md.
//   · the throne hall: the procession that comes in at the door and
//     goes both ways to the throne, the painted book over it, the
//     fan of plumes on its red wall, the cedar beams on the heads
//     of the feathered serpent;
//   · the council: the house of mats, the four trees of the four
//     quarters on its walls; the audience: the herald; the banquet:
//     the garden; the bedchamber: a smaller garden by the bed.
//  Only seen.
// ============================================================
(function (G) {
  const Sa = G.Sala3D; if (!Sa) return;
  const POVO = 'asteca', LADOS = ['fundo', 'dir', 'frente', 'esq'];
  // the cut of the walls of the great storey [m]: the black foot, the procession, the serpents' cornice, the book, the discs, the fret, white plaster over it
  const Y = { foot: 0.25, marcha: 1.25, codice: 1.61, discos: 5.2, greca: 5.6, alto: 6.38 };
  const CAL = [1.12, 1.1, 1.06]; // (the white of the plaster: lime fresh on a wall that has only the high windows)
  // the places between two people of the procession, in shares of its picture (measured on it: arte/nobre/povos/asteca_plano.py `marcha`)
  const ENTRE = [0.0081, 0.0964, 0.1738, 0.2578, 0.3323, 0.5032, 0.5852, 0.667, 0.76, 0.8367];
  const livre = (S, K, k, u0, u1, y0, y1) => !K.vaos(k).some(v => v.u1 > u0 && v.u0 < u1 && v.y1 > y0 && v.y0 < y1);
  const dobro = (F, u, y, s) => [F.o[0] + F.u[0] * u + F.n[0] * s, y, F.o[1] + F.u[1] * u + F.n[1] * s];
  const ryDe = F => Math.atan2(F.n[0], F.n[1]);

  // a run of the procession on a side from u0 to u1, walking to dir (+1 the right of who looks at it): it begins and ends between two people, never through one
  function marcha(S, K, k, u0, u1, dir, y, h, sai) {
    const F = S.lados[k], T = G.Nobre3D.trim(POVO, 'marcha'); if (!T || !F || F.aberto || u1 - u0 < 0.3) return; const L = u1 - u0, m = T.len * h / T.h, n = ENTRE.length; let b = null; const s0 = Math.floor(S.dado(LADOS.indexOf(k) * 3 + (dir > 0 ? 1 : 2)) * n);
    for (let i = 0; i < n; i++) for (let j = 1; j <= n * 3; j++) { const a = ENTRE[(i + s0) % n], c = ENTRE[(i + s0 + j) % n] + Math.floor(((i + s0) % n + j) / n), e = Math.abs(Math.log((c - a) * m / L)); if (!b || e < b.e - 0.012) b = { e, a, c }; }
    if (b.e > 0.12) b.c = b.a + L / m; // (too short a run for anyone whole: the picture at its own size)
    K.superficie({ trim: 'marcha', nu: Math.max(2, Math.ceil(L)), nv: 1, f: (u, v) => dobro(F, u0 + u * L, y + v * h, sai), uv: (u, v) => [b.a + (b.c - b.a) * (dir > 0 ? u : 1 - u), T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * v)], sh: (u, v) => (1 - 0.3 * Math.exp(-(F.len / 2 - Math.abs(u0 + u * L)) / 0.2)) * (0.86 + 0.14 * (1 - v)) });
  }
  // the procession all round a room: it comes in at the middle of the front and both its arms go to the middle of the back
  function cortejo(S, K, y, h, sai, meio) {
    for (const k of LADOS) { const F = S.lados[k]; if (F.aberto) continue; const c = F.len / 2; const T = K.vaos(k).filter(v => v.y0 < y + h && v.y1 > y).map(v => [v.u0 - 0.3, v.u1 + 0.3]); if (k === 'fundo' && meio) T.push([-meio, meio]); T.sort((a, b) => a[0] - b[0]);
      let a = -c; const R = []; for (const [p, q] of T) { if (p > a + 0.05) R.push([a, p]); a = Math.max(a, q); } if (c > a + 0.05) R.push([a, c]);
      for (const [p, q] of R) { const dir = k === 'esq' ? 1 : k === 'dir' ? -1 : k === 'fundo' ? ((p + q) / 2 < 0 ? 1 : -1) : (p + q) / 2 < 0 ? -1 : 1; if ((k === 'fundo' || k === 'frente') && p < -0.6 && q > 0.6) { const f = k === 'fundo' ? 1 : -1; marcha(S, K, k, p, 0, f, y, h, sai); marcha(S, K, k, 0, q, -f, y, h, sai); } else marcha(S, K, k, p, q, dir, y, h, sai); } }
  }
  // a mural that runs on along a side, panel after panel, one of them beginning at ini [m from the side's middle]: its foot at y0, never stretched
  function corrido(S, K, k, nome, y0, y1, ini, u0, u1, q) {
    const F = S.lados[k], M = G.Nobre3D.mural(POVO, nome); if (!F || F.aberto || !M) return; const L = M.m[0], a = u0 === undefined ? -F.len / 2 : u0, b = u1 === undefined ? F.len / 2 : u1;
    for (let p = ini - Math.ceil((ini - a) / L) * L; p < b - 0.01; p += L) { const c = Math.max(a, p), d = Math.min(b, p + L), w = d - c; if (w < 0.01) continue; K.parede(k, Object.assign({ sai: 0.02 }, q, { de: y0, ate: y1, u0: c, u1: d, mural: nome, ax: L - w > 1e-3 ? (c - p) / (L - w) : 0.5, ay: 0 })); }
  }
  // a strip laid upright at (u, y0..y1) of a side, w wide: its pictures' right end down (desce) or up
  function emPe(S, K, k, nome, u, w, y0, y1, sai, desce) {
    const F = S.lados[k], T = G.Nobre3D.trim(POVO, nome); if (!T || !F) return; const L = y1 - y0, r = L / (T.len * w / T.h); const n = Math.max(1, Math.round(r * 3)) / 3, m = Math.abs(n / r - 1) < 0.12 ? n : r;
    K.superficie({ trim: nome, nu: 2, nv: 6, f: (a, b) => dobro(F, u + (a - 0.5) * w, y0 + b * L, sai), uv: (a, b) => [desce ? (1 - b) * m : b * m, T.v[0] + (T.v[1] - T.v[0]) * (0.004 + 0.992 * (desce ? a : 1 - a))] });
    for (const s of [-1, 1]) K.superficie({ trim: nome, nu: 1, nv: 4, f: (a, b) => dobro(F, u + s * w / 2, y0 + b * L, s > 0 ? sai * (1 - a) : sai * a), uv: (a, b) => [desce ? (1 - b) * m : b * m, T.v[0] + (T.v[1] - T.v[0]) * (s > 0 ? 0.99 : 0.01)] });
  }
  // the frames: ribbons and jewels round every door and window, their thickness in white plaster whatever the wall wears
  const vaos = (S, K) => { K.pedra({ tile: 'reboco-branco', cor: CAL }); for (const k of LADOS) if (!S.lados[k].aberto) for (const v of K.vaos(k)) K.moldura(k, v, v.tipo === 'janela' ? { trim: 'batente', w: 0.2, sai: 0.07 } : { trim: 'batente', w: 0.3, sai: 0.12 }); };
  // the painted boards, a board's way across the beams
  const tabuas = (S, K, r, y, x) => K.superficie({ tile: 'tabuas', nu: 6, nv: 6, vira: 0, f: (u, v) => [r[0] + (r[2] - r[0]) * u, y, r[1] + (r[3] - r[1]) * v], uv: (u, v) => { const a = (r[2] - r[0]) * u / 2.4, b = (r[3] - r[1]) * v / 2.4; return x ? [b, a] : [a, b]; }, sh: () => 0.92, cor: [0.95, 0.78, 0.64] });
  // a ceiling of heavy cedar beams across the room, their ends on the serpents' heads; y the boards', sec the beams'
  function cedro(S, K, y, sec, n, o) {
    const W = S.W / 2, D = S.D / 2, x = !o || o.x === undefined ? true : o.x, L = x ? S.D : S.W; tabuas(S, K, [-W, -D, W, D], y, x); K.vigas({ trim: 'viga', base: { trim: 'viga' }, eixo: x ? 'x' : 'z', sec, n, y: y + 0.01, cor: [1.2, 1.15, 1.1] });
    if (o && o.mensulas === false) return; const h = 0.726, k = (o && o.k) || 1; for (let i = 0; i < n; i++) { const c = (i + 0.5) * L / n - L / 2; for (const s of [-1, 1]) K.modelo('mensula', { p: x ? [s * W, y - sec[1] - h * k, c] : [c, y - sec[1] - h * k, s * D], ry: x ? -s * Math.PI / 2 : s > 0 ? Math.PI : 0, k }); }
  }
  // discs of gold on a side at y, one at each place us, where nothing is cut
  const discos = (S, K, k, y, us, e) => { const F = S.lados[k]; if (!F || F.aberto) return; for (const u of us) if (Math.abs(u) < F.len / 2 - 0.3 && livre(S, K, k, u - 0.3 * (e || 1) - 0.24, u + 0.3 * (e || 1) + 0.24, y - 0.5, y + 0.5)) K.modelo('disco', { p: dobro(F, u, y, 0.021), ry: ryDe(F), k: e || 1 }); };

  // the plan's furniture of state in the people's own shapes; what the pack has no shape for, built of its strips and its mats
  const PECAS = { trono: 'trono', 'trono-estado': 'trono', estatua: 'estatua', 'braseiro-estado': 'braseiro', braseiro: 'braseiro', lampadario: 'lampadario', 'banco-corte': 'banco-corte', 'mesa-conselho': 'mesa-conselho', 'cadeira-alta': 'cadeira-alta' };
  const caixa = (K, it, y0, y1, f, q) => { const w = it.w / 2 - (f || 0), d = it.d / 2 - (f || 0); K.bloco([it.x - w, it.y + 0.012 + y0, it.z - d, it.x + w, it.y + 0.012 + y1, it.z + d], Object.assign({ faces: 'xXzZY', ry: it.ry }, q)); };
  function pecas(S, K) {
    for (const it of S.itens) { const nome = PECAS[it.kind];
      if (nome) { if (nome === 'mesa-conselho') { const M = G.Nobre3D.modelo(POVO, nome), n = M ? Math.max(1, Math.round(it.w / (M.box[3] - M.box[0]) / 1.05)) : 1; if (n > 1) { const c = Math.cos(it.ry), s = Math.sin(it.ry), l = it.w / n, k = l / (M.box[3] - M.box[0]); for (let i = 0; i < n; i++) { const e = (i + 0.5) * l - it.w / 2; K.modelo(nome, { p: [it.x + e * c, it.y + 0.012, it.z - e * s], ry: it.ry, k: [k, 1, it.d / (M.box[5] - M.box[2])] }); } K.toma(it); } else K.item(it, nome, { ajusta: 1 }); }
        else K.item(it, nome, nome === 'trono' ? { cor: [1.3, 1.24, 1.15] } : nome === 'cadeira-alta' ? { k: 0.95 } : nome === 'banco-corte' ? { ajusta: 1 } : {}); continue; }
      if (/^cama/.test(it.kind)) { caixa(K, it, 0, 0.3, 0.02, { trim: 'serpentes', topo: 'esteira' }); caixa(K, it, 0.3, 0.42, 0.06, { tile: 'esteira', topo: 'esteira' }); caixa(K, it, 0.42, 0.45, 0.05, { tile: 'tabuas', topo: 'tabuas' }); K.toma(it); }
      else if (/^(arca|cofre|bau)/.test(it.kind)) { caixa(K, it, 0, it.h * 0.8, 0.03, { trim: 'discos', topo: 'tabuas' }); caixa(K, it, it.h * 0.8, it.h, 0, { trim: 'degrau', topo: 'esteira' }); K.toma(it); }
      else if (/^mesa/.test(it.kind)) { const h = it.h || 0.74, c = Math.cos(it.ry), t = Math.sin(it.ry), l = Math.min(0.24, it.w * 0.2); for (const e of [-1, 1]) { const d = e * (it.w / 2 - l / 2 - 0.05); caixa(K, Object.assign({}, it, { x: it.x + d * c, z: it.z - d * t, w: l }), 0, h - 0.12, 0, { trim: 'serpentes' }); } caixa(K, it, h - 0.13, h, 0, { trim: 'degrau', topo: 'tabuas', base: 'tabuas', faces: 'xXzZYy' }); K.toma(it); }
      else if (/^banco/.test(it.kind) && it.w > 0.7) K.item(it, 'banco-corte', { ajusta: 1 });
    }
  }
  // the dais of white plaster on the plan's own steps, the fret on each riser, the serpents' heads at the foot of its two walls, the mat of who governs on it
  function estrado(S, K) {
    const e = S.itens.find(q => q.kind === 'estrado-trono'); if (!e) return null; const n = 3, h = e.h / n, p = 0.3, x0 = e.x - e.w / 2, x1 = e.x + e.w / 2, z0 = e.z - e.d / 2, z1 = e.z + e.d / 2; K.toma(e); const b = 0.4;
    for (let k = 0; k < n; k++) { const zf = z1 - p * k; K.bloco([x0, h * k + 0.01, k === n - 1 ? z0 : zf - p - 0.02, x1, h * (k + 1) + 0.012, zf], { trim: 'degrau', topo: { tile: 'reboco-branco' }, faces: 'xXZY', corte: 'trama' }); }
    K.bloco([x0 + 0.002, 0.01, z0, x1 - 0.002, h * (n - 1) + 0.02, z1 - p * (n - 1)], { trim: 'serpentes', faces: 'xX', corte: 'trama' });
    for (const s of [-1, 1]) { const a = s < 0 ? x0 : x1 - b; K.bloco([a, 0.01, z1 - 1.1, a + b, e.h + 0.11, z1 - 0.27], { trim: 'greca', topo: { tile: 'reboco-polido' }, faces: 'xXzZY', corte: 'trama' }); K.modelo('alfarda', { p: [a + b / 2, h + 0.008, z1 - 0.28], k: 0.92 }); }
    K.bloco([e.x - 1.15, e.h + 0.012, z0 + 0.06, e.x + 1.15, e.h + 0.026, z1 - 2 * p - 0.12], { tile: 'esteira', topo: 'esteira', faces: 'xXZY', corte: 'trama' });
    return { x0, x1, z0, z1, h: e.h };
  }

  // the pillar that is a serpent, its mouth to the door: the head no wider than the plan's own column lets a body by, the plumed coils one on the
  // other at the same measure — a coil more or less for the height, never a long one —, the rattle over them
  function serpente(S, K, c, y1) {
    const N = G.Nobre3D, B = N.modelo(POVO, 'coluna-base'), F = N.modelo(POVO, 'coluna-fuste'), C = N.modelo(POVO, 'coluna-capitel'); if (!B || !F || !C) return K.coluna(c, { ate: y1 }); const k = Math.min(1, (c.w / 2 + 0.125) / Math.max(B.box[3], B.box[5])), kc = 0.86, y0 = c.y + 0.012;
    const a = y0 + B.box[4] * k - 0.004, b = y1 - C.box[4] * kc, tem = 3, m = F.box[4] / tem, n = Math.max(tem, Math.round((b - a) / (m * k))), e = (b - a) / (n * m); K.modelo('coluna-base', { p: [c.x, y0, c.z], k });
    for (let i = 0; i < n; i += tem) K.modelo('coluna-fuste', { p: [c.x, a + Math.min(i, n - tem) * m * e, c.z], k: [k, e, k] }); K.modelo('coluna-capitel', { p: [c.x, b - 0.004, c.z], k: kc }); K.toma(c);
  }
  const TAU = Math.PI * 2, SOL = 0.4945; // (the disc's radius in its picture, in shares of its side)
  // the disc of the sun let into the floor: only the disc, so that its ground is the floor's own red (r [m] its radius)
  const sol = (S, K, x, z, r) => K.superficie({ mural: 'sol', nu: 48, nv: 3, f: (u, v) => [x + Math.cos(u * TAU) * r * (1 - v), 0.024, z - Math.sin(u * TAU) * r * (1 - v)], uv: (u, v) => [0.5 + Math.cos(u * TAU) * SOL * (1 - v), 0.5 + Math.sin(u * TAU) * SOL * (1 - v)] });
  // the hall of a small seat, the height of a house: the procession, the red wall, the fan of plumes no wider than its place
  function tronoBaixo(S, K) {
    const D = S.D / 2, yT = teto(S, K, {}), yd = yT - 0.26 - 0.62; K.linha('rodape', { y: 0, sai: 0.08 }); cortejo(S, K, Y.foot, 1, 0.07, 0); K.linha('batente', { y: Y.marcha - 0.02, h: 0.26, sai: 0.09 }); for (const k of LADOS) K.parede(k, { de: Y.marcha + 0.2, ate: yd + 0.02, tile: 'reboco-polido', cor: [1.25, 1.2, 1.2] });
    K.linha('discos', { y: yd, h: 0.42, sai: 0.05 }); for (const k of LADOS) K.parede(k, { de: yd + 0.4, ate: yT + 0.02, tile: 'reboco-branco', cor: CAL }); vaos(S, K); const t = S.itens.find(q => q.as === 'trono'), F = S.lados.fundo; estrado(S, K);
    if (t && Math.abs(t.z + D) < 1.6) { const k = Math.min(0.62, (F.len - 0.4) / 4.1), y = yT - 0.3 - 3.12 * k; if (livre(S, K, 'fundo', t.x - 2.05 * k, t.x + 2.05 * k, y + 0.2, y + 3.12 * k)) K.modelo('penacho-relevo', { p: [Math.max(2.1 * k - S.W / 2, Math.min(S.W / 2 - 2.1 * k, t.x)), y, -D + 0.05], k }); }
    pecas(S, K); chao(S, K, 0.4, 0.3); K.fachos({ k: 0.8 });
  }
  function trono(S, K) {
    if (S.H < 8) return tronoBaixo(S, K); const W = S.W / 2, D = S.D / 2, cs = S.colunas, xs = [...new Set(cs.map(c => Math.round(c.x * 10) / 10))].filter(x => Math.abs(x) > 1).sort((a, b) => a - b), zs = [...new Set(cs.map(c => Math.round(c.z * 10) / 10))].sort((a, b) => a - b); const duas = xs.length === 2;
    // the ceiling: beams across the hall on two great ones along the nave, over the windows' heads
    const yT = S.H - 0.2, sec = [0.56, 0.46], yV = 8.24, n = Math.max(3, Math.round(S.D / 1.34)); cedro(S, K, yT, sec, n);
    for (const x of duas ? xs : []) K.bloco([x - 0.34, yV, -D, x + 0.34, yT - sec[1] + 0.02, D], { trim: 'viga', base: { trim: 'viga' }, corte: 'olho', faces: 'xXy', teto: 1, cor: [1.2, 1.15, 1.1] });
    // the columns: the feathered serpents in the middle, their mouths to who comes in; by the door and by the dais the eagle and the jaguar
    for (const c of cs) { const i = zs.findIndex(z => Math.abs(z - c.z) < 0.2), ponta = i === 0 || i === zs.length - 1; const y1 = 7.62;
      if (ponta && zs.length > 2) { K.modelo('pilar', { p: [c.x, c.y + 0.012, c.z], k: [0.97, 1, 0.97], ry: (c.x < 0 ? 1 : -1) * Math.PI / 2 * (i ? 1 : 0) }); K.toma(c); } else serpente(S, K, c, y1);
      K.bloco([c.x - 0.52, y1 - 0.01, c.z - 0.6, c.x + 0.52, y1 + 0.31, Math.min(D - 0.52, c.z + 0.6)], { trim: 'batente', base: { trim: 'batente' }, faces: 'xXzZy', corte: 'trama', teto: 1 }); K.bloco([c.x - 0.42, y1 + 0.3, Math.max(-D + 0.03, c.z - 0.85), c.x + 0.42, yV + 0.02, Math.min(D - 0.52, c.z + 0.85)], { trim: 'batente', base: { trim: 'batente' }, faces: 'xXzZy', corte: 'trama', teto: 1 }); }
    // the walls
    const F = S.lados.fundo, t = S.itens.find(q => q.as === 'trono'); const pl = t && Math.abs(t.x) < 0.3 && livre(S, K, 'fundo', -2.6, 2.6, 0, Y.discos) ? 2.56 : 0;
    K.linha('rodape', { y: 0, sai: 0.09 }); cortejo(S, K, Y.foot, Y.marcha - Y.foot, 0.075, pl); K.linha('serpentes', { y: Y.marcha, sai: 0.115 });
    for (const k of ['esq', 'dir']) { const v = K.vaos(k, 'porta')[0]; let ini = -3.5; if (v) ini = v.u0 + v.u1 < 0 ? v.u1 + 0.3 - 0.35 : v.u0 - 0.3 - 6.65; corrido(S, K, k, 'codice', Y.codice, Y.discos, ini); }
    // (on the back wall the serpent looks to the throne from the left, the jaguar with his shell from the right)
    if (pl) { corrido(S, K, 'fundo', 'codice', Y.codice, Y.discos, -pl - 3.25, -W, -pl); corrido(S, K, 'fundo', 'codice', Y.codice, Y.discos, pl - 4.3, pl, W); } else corrido(S, K, 'fundo', 'codice', Y.codice, Y.discos, -3.5);
    { const v = K.vaos('frente', 'porta')[0], c = v ? (v.u0 + v.u1) / 2 : 0; corrido(S, K, 'frente', 'codice', Y.codice, Y.discos, c - 8.5, -W, c); corrido(S, K, 'frente', 'codice', Y.codice, Y.discos, c + 0.15, c, W); }
    K.linha('discos', { y: Y.discos, h: Y.greca - Y.discos, sai: 0.06 }); K.linha('greca', { y: Y.greca, h: Y.alto - Y.greca, sai: 0.035 }); for (const k of LADOS) if (K.vaos(k, 'janela').some(v => v.y0 < Y.alto)) K.parede(k, { de: Y.discos - 0.02, ate: Y.alto, tile: 'reboco-branco', sai: 0.006 }); for (const k of LADOS) K.parede(k, { de: Y.alto, ate: yT + 0.02, tile: 'reboco-branco', cor: CAL });
    const passo = S.D / n, entre = Array.from({ length: n - 1 }, (_, i) => (i + 1) * passo - S.D / 2); for (const k of ['esq', 'dir']) discos(S, K, k, 7.5, entre, 1.25); discos(S, K, 'fundo', 7.35, [-1.9, 0, 1.9], 2);
    vaos(S, K);
    // behind the throne: a red wall, the serpents of fire coming down its two sides, the great fan of plumes whose sun rises over the throne
    const es = estrado(S, K);
    if (pl) { const y0 = es ? es.h : 0; K.parede('fundo', { u0: -pl, u1: pl, de: 0, ate: Y.discos, tile: 'reboco-polido', sai: 0.05 }); for (const s of [-1, 1]) emPe(S, K, 'fundo', 'serpentes', s * (pl - 0.18), 0.36, y0, Y.discos, 0.08, true); K.modelo('penacho-relevo', { p: [t.x, y0 + 1.5, -D + 0.012] }); }
    pecas(S, K);
    // the floor: red plaster polished with a stone, the sun before the dais in a border of flowers
    const z0 = (es ? es.z1 : -D + 1) + 0.5, xc = (duas ? Math.min(-xs[0], xs[1]) : 3.4) - 0.85, z1 = D - 0.3; K.piso({ tile: 'reboco-polido', cor: [1.3, 1.25, 1.2] }); K.cercadura('borda-piso', { r: [-xc, z0, xc, z1], w: 0.4, y: 0.022 }); sol(S, K, 0, z0 + 0.45 + 1.76, 1.72);
    K.fachos();
  }

  // ---- the lesser rooms
  // their ceiling: high, over the windows' heads; low, under the storey's own. → the boards' height
  function teto(S, K, o) { const alto = S.H > 8, x = S.W <= S.D, L = x ? S.D : S.W, y = S.H - (alto ? 0.3 : 0.05), sec = alto ? [0.46, 0.42] : [0.3, 0.26]; cedro(S, K, y, sec, Math.max(2, Math.round(L / (alto ? 1.34 : 1.2))), { x, mensulas: alto && !(o && o.mensulas === false), k: Math.min(S.W, S.D) < 4 ? 0.8 : 1 }); return y; }
  const centros = (n, passo) => Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * passo);
  // the white wall over a height, a line of discs at yd
  function branca(S, K, y0, y1, yd, passo, cor) { for (const k of LADOS) { if (S.lados[k].aberto) continue; K.parede(k, { de: y0, ate: y1, tile: 'reboco-branco', cor: cor || CAL }); if (yd) discos(S, K, k, yd, centros(Math.max(1, Math.floor((S.lados[k].len - 0.4) / passo)), passo), 1); } }
  function chao(S, K, folga, w) { const W = S.W / 2 - folga, D = S.D / 2 - folga; K.piso({ tile: 'reboco-polido', cor: [1.4, 1.35, 1.3] }); K.cercadura('borda-piso', { r: [-W, -D, W, D], w: w || 0.3, y: 0.02 }); }
  // the upper wall of a great storey: discs, fret, white — the same three as the hall's
  function topo(S, K, y) { K.linha('discos', { y, h: 0.44, sai: 0.06 }); K.linha('greca', { y: y + 0.44, h: 0.8, sai: 0.035 }); return y + 1.24; }

  // the posts of the house: a ribbon upright between every two of the n fields of a side, from y0 to y1, none across an opening
  const postes = (S, K, k, n, y0, y1) => { const L = S.lados[k].len; for (let i = 1; i < n; i++) { const u = i * L / n - L / 2; if (livre(S, K, k, u - 0.42, u + 0.42, y0 + 0.02, y1 - 0.02)) emPe(S, K, k, 'batente', u, 0.24, y0, y1, 0.065, i % 2 > 0); } };
  // the council: the house of mats — woven reed to the height of a man, over it the four trees of the four quarters in gilded relief, the fan of plumes behind the head seat
  function conselho(S, K) {
    const alto = S.H > 8, yT = teto(S, K), ym = alto ? 2.0 : 1.2; K.linha('rodape', { y: 0, sai: 0.06 }); for (const k of LADOS) K.parede(k, { de: Y.foot, ate: ym + 0.02, tile: 'esteira', sai: 0.03, cor: [1.15, 1.1, 1.05] }); for (const k of LADOS) { const F = S.lados[k]; if (!F.aberto) postes(S, K, k, Math.max(1, Math.floor((F.len - 0.3) / 2.25)), Y.foot, ym + 0.02); } K.linha('serpentes', { y: ym, sai: 0.08 }); let y = ym + 0.36;
    if (alto) { for (const k of LADOS) K.parede(k, { de: y, ate: 5.12, tile: 'reboco-polido', cor: [1.25, 1.2, 1.2] });
      const B = G.Nobre3D.modelo(POVO, 'biombo'); for (const k of LADOS) { const F = S.lados[k]; if (F.aberto || !B) continue; const n = Math.max(1, Math.floor((F.len - 0.3) / 2.25)), l = F.len / n; postes(S, K, k, n, y, 5.12); if (n === 1 && k === 'fundo') continue; for (let i = 0; i < n; i++) { const u = (i + 0.5) * l - F.len / 2; if (livre(S, K, k, u - 1, u + 1, y, 4.75)) K.modelo('biombo', { p: dobro(F, u, y + 0.3, 0.075), ry: ryDe(F), k: 1.08 }); } }
      const Fd = S.lados.fundo, w = Math.min(4.4, Fd.len - 0.24), h = w * 3 / 4.4; if (livre(S, K, 'fundo', -w / 2, w / 2, y, y + h)) { K.parede('fundo', { u0: -w / 2, u1: w / 2, de: y + (2.46 - h) / 2, ate: y + (2.46 - h) / 2 + h, mural: 'penacho', sai: 0.045 }); }
      const z = topo(S, K, 5.1); branca(S, K, z, yT + 0.02, 0); }
    else { branca(S, K, y, yT + 0.02, 0); K.linha('discos', { y: yT - 0.26 - 0.56, h: 0.5, sai: 0.05 }); const w = Math.min(3.6, S.lados.fundo.len - 0.3), h = w * 3 / 4.4; if (y + h < yT - 0.9 && livre(S, K, 'fundo', -w / 2, w / 2, y, y + h)) K.parede('fundo', { u0: -w / 2, u1: w / 2, de: y + 0.04, ate: y + 0.04 + h, mural: 'penacho', sai: 0.045 }); }
    vaos(S, K); pecas(S, K); chao(S, K, S.W < 5 ? 0.12 : 0.45, 0.3); K.fachos({ k: 0.8 });
  }
  // the audience: who waits walks with the procession, white walls over it, the herald with his shell on the wall
  function audiencia(S, K) {
    const alto = S.H > 8, yT = teto(S, K); K.linha('rodape', { y: 0, sai: 0.09 }); cortejo(S, K, Y.foot, 1, 0.075, 0); K.linha('serpentes', { y: Y.marcha, sai: 0.115 });
    if (alto) { branca(S, K, Y.codice, 5.12, 0); const z = topo(S, K, 5.1); branca(S, K, z, yT + 0.02, z + 1, 1.5); arauto(S, K, 'fundo', 1.75, 2.9); for (const k of ['esq', 'dir']) arauto(S, K, k, 1.75, 2.9); leque(S, K, 'frente', 1.9, 3.6); } else { branca(S, K, Y.codice, yT + 0.02, 0); K.linha('greca', { y: yT - 0.26 - 0.86, h: 0.8, sai: 0.035 }); }
    vaos(S, K); pecas(S, K); chao(S, K, 0.45); sala(S, K, 1.5); K.fachos({ k: 0.8 });
  }
  // (the painted fan in its frame, on a wall with the room for it)
  function leque(S, K, k, y, w) { const F = S.lados[k], h = w * 3 / 4.4; if (F.aberto || F.len < w + 0.8 || !livre(S, K, k, -w / 2 - 0.3, w / 2 + 0.3, y - 0.2, y + h + 0.2)) return; K.parede(k, { u0: -w / 2, u1: w / 2, de: y, ate: y + h, mural: 'penacho', sai: 0.045 }); }
  // (the sun in the floor where who is received stands: on the room's middle line, the free place nearest its middle)
  function sala(S, K, r) { const L = S.D / 2 - 0.9 - r; for (let d = 0; d <= L; d += 0.1) for (const z of [-d, d]) if (!S.itens.some(q => Math.abs(q.x) < r + 0.3 && Math.abs(q.z - z) < r + 0.3)) return sol(S, K, 0, z, r); }
  // (the jaguar who blows the shell, alone, out of the painted book: a panel in a frame of ribbons)
  function arauto(S, K, k, y, h) { const M = G.Nobre3D.mural(POVO, 'codice'), F = S.lados[k]; if (!M || F.aberto) return; const w = 2.75; if (!livre(S, K, k, -w / 2 - 0.3, w / 2 + 0.3, y - 0.1, y + h + 0.1) || F.len < w + 0.8) return; const a = 4.28 / 7, b = (4.28 + w) / 7, v0 = 0.16, v1 = v0 + h / 3.6;
    K.superficie({ mural: 'codice', nu: 4, nv: 4, f: (u, v) => dobro(F, (u - 0.5) * w, y + v * h, 0.05), uv: (u, v) => [a + (b - a) * u, v0 + (Math.min(1, v1) - v0) * v] }); for (const s of [-1, 1]) emPe(S, K, k, 'batente', s * (w / 2 + 0.1), 0.24, y - 0.12, y + h + 0.12, 0.08, s > 0); for (const q of [y - 0.24, y + h]) K.linha('batente', { lados: [k], de: -w / 2 - 0.22, ate: w / 2 + 0.22, y: q, h: 0.24, sai: 0.085 }); }
  // the banquet: the garden all round, as high as the people who eat before it
  function banquete(S, K) {
    const alto = S.H > 8, yT = teto(S, K), hj = alto ? 2.3 : 1.7, y0 = alto ? 1.15 : 0.85; K.linha('rodape', { y: 0, sai: 0.07 }); for (const k of LADOS) K.parede(k, { de: Y.foot, ate: y0 - 0.28, tile: 'reboco-polido', cor: [1.25, 1.2, 1.2], sai: 0.03 }); K.linha('batente', { y: y0 - 0.3, sai: 0.07 }); K.linha('jardim', { y: y0, h: hj, sai: 0.03 });
    let y = y0 + hj; K.linha('serpentes', { y, sai: 0.07 }); y += 0.36; if (alto) { branca(S, K, y, 5.12, y + 0.62, 1.4); const z = topo(S, K, 5.1); branca(S, K, z, yT + 0.02, 0); } else { branca(S, K, y, yT + 0.02, 0); if (yT - 1.12 > y + 0.3) K.linha('greca', { y: yT - 0.26 - 0.86, h: 0.8, sai: 0.035 }); }
    vaos(S, K); pecas(S, K); chao(S, K, 0.4); K.fachos({ k: 0.8 });
  }
  // the bedchamber: white and quiet, the garden at the height of who lies down, the four trees at the head of the great bed
  const ALVA = [1.4, 1.37, 1.3]; // (a white that needs no sun: this room has one high window)
  function aposento(S, K) {
    const alto = S.H > 8, yT = teto(S, K, { mensulas: S.W > 3 }); K.linha('rodape', { y: 0, sai: 0.05 }); for (const k of LADOS) K.parede(k, { de: Y.foot, ate: 0.92, tile: 'esteira', sai: 0.025, cor: [1.35, 1.28, 1.2] }); K.linha('batente', { y: 0.9, h: 0.24, sai: 0.05 }); K.linha('jardim', { y: 1.14, sai: 0.03, cor: [1.25, 1.22, 1.18] }); K.linha('batente', { y: 2.49, h: 0.24, sai: 0.05 });
    if (alto) { branca(S, K, 2.73, 5.12, 3.8, 1.5, ALVA); const z = topo(S, K, 5.1); branca(S, K, z, yT + 0.02, 0, 0, ALVA); } else { branca(S, K, 2.73, yT + 0.02, 0, 0, ALVA); K.linha('discos', { y: yT - 0.26 - 0.56, sai: 0.05 }); }
    vaos(S, K); pecas(S, K); chao(S, K, 0.15, 0.26); K.fachos({ k: 0.7 });
  }
  Sa.estilo('asteca', { trono, conselho, audiencia, banquete, vestibulo: audiencia, aposento });
})(window.G);
