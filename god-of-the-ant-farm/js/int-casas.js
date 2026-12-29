'use strict';
// ============================================================
//  GOD OF THE ANT FARM - int-casas.js
//  The houses of ordinary people (the interiors 3, wave B —
//  planos/interiores-3-onda-b.md §2, §6, §11): the plans of the hut,
//  the house, the sobrado and the shack, each people's, laid by the
//  account of the door. One look from the threshold, and you know who
//  lives there. The picture itself is the engine's (P.quadro,
//  int-quadro.js); here is what a whole house asks round it:
//
//   In.CASA.sobe(rec, H, V) → how the picture of a home goes up, by its
//     family — 'terreo' | 'lanco' | 'telhado' | 'jirau', or 'barraco',
//     the shack's own —; null: a plan that stays as it was (the round
//     hut, the low annex, the sunken one, the one on stilts), which only
//     gets the clothes (veste).
//   In.CASA.janelas(P, c)   with the shell: the windows, where the
//     picture leaves the walls, and those of the storeys above.
//   In.CASA.compor(P, c)    the inside, whole: the room of the day; the
//     flight and the storeys above — one room, or two with a thin
//     partition —, the loft, the roof, the cellar; the chest, the cradle;
//     the mats of the night last. Said in P.errs when it does not go:
//     the family's old way of laying it out is the last chance (home,
//     int-familias.js), in the same shell.
//   In.CASA.veste(P, lar)   a plan that stays, laid: its clothes — the
//     people's own thing over against the door, the trade's sign —, and
//     the places of the trades to come, which every home has (lugares).
//
//   In.CASA.PAPEL { role: what is done there }: the eight roles of the
//     contract (§6), and the guest's — 'parede-oficio', soleira,
//     cabeceira, parto, esconderijo, mestre and aprendiz, cozinha,
//     devocao, hospede. Where one stands for each is asked as any post:
//     In.postosDe(b, { papel: 'soleira' }), In.postosJaDe from the
//     drawing; no post, the house had no floor for it.
//   In.CASA.esconderijo(plan) → { onde, lv, x, z, item } | null: where
//     the house hides what it hides, and in what.
//   In.CASA.rolos(plan) → [{ lv, room, r, face, n }]: the corner of each
//     room where its mats are rolled up by day.
//   In.CASA.boca(plan) → [{ room, r, y, y1, yc, aba }]: where the roof
//     opens over the fire, in the words of a hall's lantern
//     (plan.lanternas) — the north's, the first cities'; [] where the
//     fire has a storey, a loft or a terrace over it.
//   In.CASA.relento(plan) → [the pieces]: the beds with only the sky over
//     them — the mats of an open roof —, for whoever says what a wet
//     night, or a cold one, does to those who lie there.
//
//  c: { sub, I (the ground storey's inside), top (the inside of the storey
//  under the roof), lvT (that storey), floors, q (two rooms on each storey
//  above), topo ('jirau' | 'terraco' | 'quarto' | null: what is over the
//  last storey), adega (a cellar), need (how many the house holds) }.
//
//  No dice in the inside: the same shell, the same house. A measure is the
//  picture's: x from the door's own side, y from the street inward.
// ============================================================
(function (G) {
  const In = G.Interiors, IT = In.ITEMS;
  const cl = (v, a, b) => Math.max(a, Math.min(b, v)), r3 = v => Math.round(v * 1000) / 1000;
  const over = (a, b, e) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > (e || 0) + 1e-9 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > (e || 0) + 1e-9;
  const FACE = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }, VIRA = { S: 'S', N: 'N', E: 'W', W: 'E' };

  // ------------------------------ which homes, and how each goes up ------------------------------
  const TIPOS = { hut: 1, house: 1, sobrado: 1, barraco: 1 };
  const SOBE = { terreo: 'terreo', jirau: 'jirau', 'porao-jirau': 'jirau', terraco: 'telhado', quarto: 'telhado', 'porao-quarto': 'telhado' };
  const sobe = (rec, H, V) => {
    if (!TIPOS[rec.t] || H === 'redonda' || H === 'anexo' || V === 'funda' || V === 'esteios') return null;
    return rec.t === 'barraco' ? 'barraco' : In.parseV(V) ? 'lanco' : SOBE[V] || null;
  };
  // how many a night's mats are laid for, and how many of them a couple's: as the houses of the two great worlds hold them (§2.10) — never fewer than live there
  const DORMEM = { barraco: [1, 3], hut: [2, 6], house: [3, 8], sobrado: [4, 12] };
  const M2 = 1.5; // (metres of room a head: the engine's law of a home)

  // the measures of a room as the picture has them: x from the door's side, y from the street; can([x, y, w, d]) the rectangle in the recipe's frame, olha(face) the way it looks
  const medida = (P, r) => {
    const W = r3(r[2] - r[0]), D = r3(r[3] - r[1]), vira = P.umAnel ? P.umAnel === 2 : P.entrance.u - P.outerR[0] > (P.outerR[2] - P.outerR[0]) / 2 + 1e-6;
    // (a hair off its place, each piece its own, to the far side: in the mirror the same house falls the same side of the engine's whole centimetres — as P.quadro's)
    const can = (c, i) => { const k = !c[2] ? 0 : (0.0002 + 0.00007 * (i || 0)) * (c[0] + c[2] > W - 0.001 ? -1 : 1), a = c[0] + k, x = vira ? W - a - c[2] : a; return [r[0] + x, r[3] - c[1] - c[3], r[0] + x + c[2], r[3] - c[1]]; };
    return { r, W, D, vira, can, olha: f => FACE[vira ? VIRA[f] : f] };
  };
  const seq = (a, b, s) => { const out = []; for (let v = a; s > 0 ? v <= b + 1e-6 : v >= b - 1e-6; v += s) out.push(r3(v)); return out; };
  // a piece w wide and d deep along the walls of a room, wall by wall as ordem says — E the door's own side, D the far one, R the street's, F the back —, from the
  // street inward (or from the back: fundo), the corners first
  const paredes = (m, w, d, ordem, fundo) => {
    const out = []; for (const s of ordem) {
      const lado = s === 'E' || s === 'D', fim = r3((lado ? m.D : m.W) - w); if (fim < -1e-6) continue; const L = lado && fundo ? seq(fim, 0, -0.15) : seq(0, fim, 0.15); L.splice(1, 0, lado && fundo ? 0 : fim);
      for (const v of L) out.push(s === 'D' ? [m.W - d, v, d, w, 'W'] : s === 'E' ? [0, v, d, w, 'E'] : s === 'F' ? [v, m.D - d, w, d, 'S'] : [v, 0, w, d, 'N']);
    }
    return out;
  };
  // the first of those places that takes a piece: its floor, its places of use, every way left open
  const poe = (P, kind, lv, room, cands, extra) => {
    const m = medida(P, P.rooms[room].r); let i = P.items.length;
    for (const c of cands) { if (c[0] < -1e-6 || c[1] < -1e-6 || c[0] + c[2] > m.W + 1e-6 || c[1] + c[3] > m.D + 1e-6) continue; const [fu, fv] = m.olha(c[4]); const it = P.at(kind, lv, room, m.can(c, i), fu, fv, Object.assign({}, extra || {}, c[5] || {})); if (it) return it; }
    return null;
  };
  // the first place on the walls of a room for what hangs: off the doors, the windows and what stands as high before it, under the ceiling, out of the head of who climbs
  const pendura = (P, kind, lv, room, cands, extra) => {
    const m = medida(P, P.rooms[room].r), D = IT[kind];
    for (const c of cands) {
      if (c[0] < -1e-6 || c[1] < -1e-6 || c[0] + c[2] > m.W + 1e-6 || c[1] + c[3] > m.D + 1e-6) continue; const rr = m.can(c), [fu, fv] = m.olha(c[4]); if (P.items.some(it => it.lv === lv && it.niche && over(rr, it.r))) continue; // (nothing over or under another thing that hangs: the engine's law of a wall)
      const L = P._livre(kind, lv, rr, fu, fv, extra && extra.y, extra && extra.h); if (!L) continue;
      if (D.h > 0.5 && L.h < D.h * 0.8) continue; const it = P.put(kind, lv, room, rr, fu, fv, { drop: [], steal: [] }, Object.assign({ niche: 1, casa: 1 }, extra || {}, { y: L.y, h: L.h })); if (it) return it;
    }
    return null;
  };

  // ------------------------------ the shell: its walls, the loft's edge, the windows ------------------------------
  // the outside of a house, r, in whole centimetres: the picture reckons in thousandths of a metre, and a wall that fell between two of them put the people's piece half a millimetre into it
  // — one house in three had no picture: L-2920 —; and no wall with its middle line on the border of two of the engine's cells, whose floor it would take on both sides, a quarter of a metre
  // of the room: that side goes a centimetre out, ts the walls' thickness, storey by storey
  const casca = (r, ts) => r.map((v, i) => { const s = i < 2 ? 1 : -1, fio = x => ts.some(t => { const c = (x + s * t / 2) / In.CS; return Math.abs(c - Math.round(c)) * In.CS < 0.0015; }); let x = Math.round(v * 100) / 100; for (let k = 0; k < 4 && fio(x); k++) x = r3(x - s * 0.01); return x; });
  // (how far the cells of a front wall come into the room it closes: a wall is a cell thick there at the least)
  const entra = w => { const c = Math.max(w.a[1], w.b[1]), ht = Math.max(w.t / 2, In.CS / 2 + 1e-3); return Math.max(0, c - w.t / 2 - Math.ceil((c - ht) / In.CS - 0.5 - 1e-9) * In.CS); };
  // where the loft over a storey begins, metres from its front wall: the engine's own place, or so much farther in as the body needs to stand before the ladder's foot — never past
  // the least a loft sleeps on
  const beira = (P, O, D) => r3(Math.max(In.jirauDe(D), Math.min(D - 1.55, 0.67 + 2 * In.BODY.r + entra(P.walls[O.frente]) + 0.005)));
  // the room of the day's by the picture's own account (P.janelas); on a storey above, one over the street off the flight's well, one at the back, one at the far side — one for each
  // room where the storey is cut in two —, none in a wall a neighbour shuts, each as wide as the people opens. Asked before the inside: seen from afar
  function janelas(P, c) {
    const sub = c.sub === 'barraco' ? 'terreo' : c.sub; P.outerR = c.I; c.jir = beira(P, P.outer, c.I[3] - c.I[1]); P.janelas(P.rec.c, sub, { lv: 0, area: c.I, jir: c.jir, varia: varia(P) });
    const estreita = P.tr.win < 0.35, cega = k => In.HOME.cega(P, k), W = c.top[2] - c.top[0], D = c.top[3] - c.top[1], vira = P.entrance.u > (c.I[0] + c.I[2]) / 2 + 1e-6;
    for (let k = 1; k < c.floors; k++) {
      const O = P.outers[k], alto = estreita ? 1.55 : 0.95; const abre = (w, u, v, larg) => { if (O[w] === undefined || cega(w)) return; const at = P.atOf(O[w], [u, v]); P.window(O[w], at, larg, Math.max(0.3, Math.min(1.0, P.walls[O[w]].h - alto - 0.25)), alto); };
      const longe = vira ? 'esquerda' : 'direita', x = f => (vira ? c.top[2] - W * f : c.top[0] + W * f), y = f => c.top[3] - D * f, xl = vira ? c.top[0] : c.top[2];
      abre('frente', x(0.6), c.top[3], estreita ? 0.45 : 0.9); abre('fundo', x(0.55), c.top[1], estreita ? 0.45 : 0.65);
      for (const f of c.q ? [0.25, 0.74] : [0.5]) abre(longe, xl, y(f), estreita ? 0.45 : 0.65);
    }
  }

  // ------------------------------ the pictures that are not the people's whole one ------------------------------
  const perto = (u, w, W) => [0, 0.1, -0.1, 0.2, -0.2, 0.3, -0.3].map(k => r3(cl(u + k, w / 2, W - w / 2) - w / 2)); // (in the door's line, and a little to either side)
  // the tight room (K1), narrower than the people's picture asks: their fire at the back, in the door's line; over it what is theirs on the wall — the Aztec's miniatures on a board, where the altar
  // has no floor; the north's, its two carved posts —; a basket. One look still says whose house it is
  const NA_PAREDE = { romano: ['quadro-larario', 1.1], grego: ['regua-tacas', 1.2], egipcio: ['nicho-bustos', 1.2], classico: ['parede-maos', 1.2], asteca: ['prateleira-parede', 0.8], nordico: ['', 0] };
  const K1 = {
    receita: (q, n, sobe) => {
      const F = perto(q.u, 0.5, q.W).map(x => [x, r3((q.sub === 'jirau' ? q.jir : q.D) - 0.5), 0.5, 0.5, 'S']), post = (nome, e) => ({ nome, k: 'poste-entalhado', x: { h: q.pe }, c: ([{ c }]) => [[r3(e < 0 ? c[0] - 0.18 : c[0] + 0.53), r3(c[1] + 0.35), 0.15, 0.15, 'S']] });
      return [{ nome: 'heroi', fogo: 1, k: 'fogo-canto', c: F }, sobe].concat(q.povo === 'nordico' ? [post('riscos', -1), post('ganchos', 1)] : [], [{ nome: 'jarros', k: 'cesto', c: [[r3(q.W - 0.7), r3(q.D - 0.5), 0.7, 0.5, 'S']].concat(paredes(q, 0.7, 0.5, 'FDER', 1)) }]);
    },
    parede: (q, h) => { const [k, w0] = NA_PAREDE[q.povo], w = Math.min(w0, q.W), d = k && IT[k].d; return [k, k ? [0, -0.1, 0.1, -0.2, 0.2].map(e => [r3(cl(h[0] + h[2] / 2 - w / 2 + e, 0, q.W - w)), r3(q.D - d), w, d, 'S']) : []]; },
  };
  // the shack of who has no house yet (T1): in the door's line, on a board, what they brought; before it a fire in a potsherd; a board to eat on — in the narrowest ones a mat, that the night's lie over —.
  // Nothing more, and no people's wall: they have none yet
  const T1 = (chao, lado) => q => [
    { nome: 'heroi', k: 'tabua-trouxa', c: perto(q.u + lado, 0.9, q.W).map(x => [x, q.D - 0.45, 0.9, 0.45, 'S']) },
    { nome: 'fogo', fogo: 1, k: 'fogo-canto', c: [1.2, 1.05, 1.35, 0.95].flatMap(y => perto(q.u + lado, 0.5, q.W).map(x => [x, y, 0.5, 0.5, 'S'])) },
    chao ? { nome: 'mesa', mesa: 1, k: 'esteira-comer', x: { mole: 1 }, c: paredes(q, 0.75, 0.75, 'DE', 1) } : { nome: 'banco', k: 'banco-comer', c: paredes(q, 1.1, 0.36, 'DE', 1) },
  ];

  // ------------------------------ the inside ------------------------------
  // the loft over the back of a storey: its room, the roof's height over it, its guard — the north hangs its trade's sign from it
  function jirau(P, lvB, I, jd) {
    const lv = lvB + 1, L = P.lvl(lv); if (!L) return null; const area = [I[0], I[1], I[2], I[3] - jd]; L.area = area.slice(); const id = P.room(lv, 'leitos', area), geo = P.roofGeo;
    P.headAt = (l, u, v) => (l === lv ? In.roofY(geo, u, v) - 0.25 - L.y : 9); P.under = l => (l === lvB ? [area] : []);
    P.headOK = (l, r, kind) => { if (l !== lv) return true; const hs = [[r[0], r[1]], [r[2], r[1]], [r[0], r[3]], [r[2], r[3]]].map(p => P.headAt(lv, p[0], p[1])); return IT[kind].low ? Math.max(...hs) >= 0.9 && Math.min(...hs) >= 0.3 : Math.min(...hs) >= (IT[kind].h || 0.5) + 0.15; };
    return { lv, id, area, guarda: P.wall(lv, [I[2], area[3]], [I[0], area[3]], 0.06, 0.9, 0, 'guarda-corpo') };
  }
  const passagem = (P, J, st) => P.hole(J.guarda, P.atOf(J.guarda, [(st.r[0] + st.r[2]) / 2, J.area[3]]), 0.72, 0.9, 0, 'vao'); // (the opening of the guard at the ladder's head)
  // the roof made a terrace: its open floor — and the room on it, the strip beside it and the front before it
  function telhado(P, lv) {
    const Z = P.terr; if (!Z) return null; const T = Z.T, rr = Z.room, c = 0.1; if (!rr) return { abertos: [P.room(lv, 'terraco', T, 1)], quarto: null };
    const a = P.room(lv, 'terraco', Z.left ? [T[0], T[1], rr[0], T[3]] : [rr[2], T[1], T[2], T[3]], 1), b = P.room(lv, 'terraco', [rr[0], rr[3], rr[2], T[3]], 1);
    return { abertos: [a, b], quarto: P.room(lv, 'quarto', [rr[0] + c, rr[1] + c, rr[2] - c, rr[3] - c]) };
  }
  // a flight or a ladder from a storey over the first, at the first of its places whose foot and whose top a body takes: by the far wall — the one that comes up from below has the
  // near one —, then by the near, then the middle. cands in the measures of the room it leaves
  function sobeMais(P, lv, room, cands, kind, topo, semVao) {
    const m = medida(P, P.rooms[room].r);
    for (const c of cands) {
      if (c[0] < -1e-6 || c[1] < -1e-6 || c[0] + c[2] > m.W + 1e-6 || c[1] + c[3] > m.D + 1e-6) continue; const r = m.can(c), [du, dv] = m.olha(c[4]); if (P.floorOf(lv).solid.some(it => over(r, it.r))) continue;
      const st = In.HOME.ladderAt(P, lv, lv + 1, [{ r, du, dv, hole: semVao ? null : r }], topo || null, kind); if (!st) continue; P._ver = (P._ver || 0) + 1;
      if (P.walks(lv) && P.footFits(lv, st)) return st; P.stairs.pop(); P._st = {}; P._ver++; // (_st: L-2921)
    }
    return null;
  }
  const lanco = m => [m.W - 0.73, 0.03].flatMap(x => [m.D - 2.0, m.D - 2.25, 0.85, 1.1].map(y => [x, y, 0.7, 1.45, 'N'])).concat([[m.W - 1.45 - 0.6, 0.03, 1.45, 0.7, 'E'], [m.W - 1.45 - 0.6, m.D - 0.73, 1.45, 0.7, 'E']]);
  const demao = m => [m.W - 0.66, m.W / 2 - 0.3, 0.06].flatMap(x => [1.05, m.D - 1.45, m.D - 1.75, 0.95, 1.4].map(y => [x, y, 0.6, 0.65, 'N'])).concat([[m.W - 0.65 - 0.55, 0.03, 0.65, 0.6, 'E'], [m.W - 0.65 - 0.55, m.D - 0.63, 0.65, 0.6, 'E'], [0.55, 0.03, 0.65, 0.6, 'W']]);

  // (the back one a mat's length deep and a hair: a child lies there beside the couple)
  // a storey cut in two by a thin partition: from the edge of the flight's well to the far wall, so who comes up steps out in the room at the back, the older couple's, and the door beside the well
  // gives on the one over the street — the younger's, with the cradle (S1). fundo: how deep the back one is asked, 0 the book's own measure
  function divide(P, lv, room, h, st, fundo) {
    const m = medida(P, P.rooms[room].r), t = 0.08, corte = r3(cl(fundo ? m.D - fundo : Math.min(m.D * 0.485, m.D - 1.8), 1.42, m.D - 1.42)), poco = st && st.hole ? st.hole : null; if (m.D < 2.84) return null;
    const x0 = poco ? r3((m.vira ? m.r[2] - poco[0] : poco[2] - m.r[0]) + 0.02) : 0, x = poco && x0 > m.W / 2 ? [0, r3((m.vira ? m.r[2] - poco[2] : poco[0] - m.r[0]) - 0.02)] : [x0, m.W]; // (the well by the near wall, or by the far one)
    const v = m.r[3] - corte, u = f => (m.vira ? m.r[2] - f : m.r[0] + f), R = P.rooms[room], r = R.r; R.r = [r[0], r[1], r[2], v - t / 2]; const frente = P.room(lv, 'quarto', [r[0], v + t / 2, r[2], r[3]]);
    const w = P.wall(lv, [u(x[0]), v], [u(x[1]), v], t, h, 0, 'divisoria'), px = x[0] > 0.01 || !poco ? x[0] + 0.05 + 0.4 : x[1] - 0.05 - 0.4;
    P.door(w, P.atOf(w, [u(px), v]), 0.8, Math.min(1.95, h - 0.15), room, frente, 0, 'porta'); P._ver = (P._ver || 0) + 1; return { fundo: room, frente };
  }

  // the cellar: under a part of the house, its hatch in the floor of the room of the day — laid before the picture, which keeps off it —; the jars and the barrels go down there. cova: the hatch
  // [x, y, the way its ladder climbs]: by the far wall over the street; beside a flight that goes up by the near one, before the back wall's corner; and so on, as rooms of every people were seen to take it
  const ALCAPAO = m => [[m.W - 0.62, 0.95, 'S'], [0.77, 0.95, 'S'], [m.W - 1.24, m.D - 1.39, 'N'], [0.02, m.D - 1.35, 'N'], [m.W - 0.62, m.D - 1.35, 'N'], [m.W - 1.24, 0.95, 'S'], [m.W / 2 - 0.3, m.D - 1.39, 'N']];
  function adega(P, I, cova) {
    const m = medida(P, I), [x, y, para] = cova, h = m.can([x, y, 0.6, 0.7]), dv = para === 'N' ? -1 : 1, L = P.lvl(-1); if (!L) return null;
    const cw = Math.min(m.W - 0.3, 1.95), cd = Math.min(m.D - 0.6, 2.2), pe = dv > 0 ? [h[1] - 0.65, h[3] + 0.1] : [h[1] - 0.1, h[3] + 0.65]; if (pe[0] < I[1] - 1e-6 || pe[1] > I[3] + 1e-6 || h[0] < I[0] - 1e-6 || h[2] > I[2] + 1e-6) return null;
    const u0 = r3(cl((h[0] + h[2] - cw) / 2, I[0], I[2] - cw)), v0 = r3(cl(dv > 0 ? pe[1] - cd : pe[0], I[1], I[3] - cd)), r = [u0, v0, r3(u0 + cw), r3(v0 + cd)];
    L.area = r.slice(); const room = P.room(-1, 'despensa', r); P.walls4(-1, [r[0] - 0.12, r[1] - 0.12, r[2] + 0.12, r[3] + 0.12], 0.24, 1.9, 1, 'parede');
    const st = In.HOME.ladderAt(P, -1, 0, [{ r: h, du: 0, dv, hole: h }]); if (!st) return null; P._ver = (P._ver || 0) + 1; return { room, st };
  }

  // (a picture of the whole house to go back to — the engine's own, P._foto, keeps the storey's things only —: the rooms, the walls, the ways between them)
  const foto = P => ({ f: P._foto(), r: P.rooms.map(m => m.r.slice()), d: P.doors.length, lv: P.levels.map(l => l.area.slice()) });
  const volta = (P, k) => {
    P.rooms.length = k.r.length; k.r.forEach((r, i) => { P.rooms[i].r = r.slice(); }); P.walls.length = k.f.w; P.holes.length = k.f.h; P.doors.length = k.d; k.lv.forEach((a, i) => { P.levels[i].area = a.slice(); });
    P._volta(k.f); P._st = {}; P.quadroFeito = null; P.headAt = P.under = P.headOK = undefined;
  };

  // the whole house but its cellar, by the people's own picture or, ap, the tight room's: null, or what it is short of — { falta: the pieces of the picture it did not hold, dorme: how many sleep in it } —
  function monta(P, c, lar, ap, sem) {
    const rec = P.rec, so = c.sub === 'terreo', J = c.sub === 'jirau' ? jirau(P, 0, c.I, c.jir) : null, T = c.sub === 'telhado' ? telhado(P, 1) : null, andares = []; for (let k = 1; k < c.floors; k++) andares.push(P.room(k, 'quarto', c.top));
    // (how many the picture is to leave floor for: all of them where there is no other; a couple under the house that sleeps on its roof, for the night of rain)
    const o = { lv: 0, room: lar, lv1: 1, jir: c.jir, topo: T && T.quarto !== null ? m => m.fn === 'terraco' : null, casais: so ? c.casais : T ? 1 : 0, lugares: so ? c.quer : T ? 2 : 0, varia: varia(P) };
    if (sem) o.sem = sem; const Q = P.quadro(rec.c, c.sub, ap ? Object.assign(o, K1) : o);
    c.tem = !!Q; if (!Q) { c.porque = 'não cabe ' + P.naoCabe; return null; }
    const vem = k => P.stairs.find(s => s.lv1 === k && s.lv0 === k - 1); if (J) passagem(P, J, vem(1));
    // the storeys above: cut in two where the family says so, and the way on up
    const fechados = [], abertos = T ? T.abertos.slice() : [], alto = []; if (T && T.quarto !== null) fechados.push(T.quarto); if (J) fechados.push(J.id);
    let ultimo = lar; for (let k = 1; k < c.floors; k++) {
      let frente = andares[k - 1], fundo = null; if (c.q) { const d = divide(P, k, frente, P.lvl(k).h, vem(k), c.fundo); if (!d) { c.porque = 'o andar não se divide'; return null; } frente = d.frente; fundo = d.fundo; }
      if (k + 1 < c.floors) { const m = medida(P, P.rooms[frente].r); if (!(!c.q && sobeMais(P, k, frente, lanco(m), 'escada')) && !sobeMais(P, k, frente, demao(m), 'escada-de-mao')) { c.porque = `não cabe a escada do ${k + 1}º andar`; return null; } }
      alto.push(...(fundo === null ? [frente] : [fundo, frente])); ultimo = frente;
    }
    if (c.floors > 1 && c.topo === 'jirau') {
      const jd = c.jirT, S = jirau(P, c.lvT, c.top, jd), m = medida(P, c.top); const st = S && sobeMais(P, c.lvT, ultimo, [m.W - 0.66, m.W / 2 - 0.3, m.W / 2 + 0.1, 0.8, 0.06].map(x => [x, jd - 0.67, 0.6, 0.65, 'N']), 'escada-de-mao', null, 1);
      if (!st) { c.porque = 'não cabe a escada do sótão'; return null; } passagem(P, S, st); fechados.push(S.id);
    } else if (c.floors > 1 && c.topo) {
      const S = telhado(P, c.lvT + 1); if (!S || !sobeMais(P, c.lvT, ultimo, demao(medida(P, P.rooms[ultimo].r)), 'escada-de-mao', m => m.fn === 'terraco')) { c.porque = 'não cabe o alçapão do terraço'; return null; } if (S.quarto !== null) fechados.push(S.quarto); abertos.push(...S.abertos);
    }
    // the night: the storeys above first, the loft and the room on the roof, then the room of the day; the open roof last — in dry lands —, for who has no floor under a roof (aoRelento). With all a
    // house may keep upstairs; where somebody who lives there would then lie on the bare floor, with less, till they do not
    const onde = L => L.map(id => [P.rooms[id].lv, id]), dentro = onde(alto.concat(fechados, [lar])), fora = P.tr.roofSleep && rec.cl !== 'f' ? onde(abertos) : [], k0 = P._foto(); let bom = null, falta = null;
    const arma = n => { falta = mobilia(P, c, lar, alto, fechados, abertos, Q, n); P.noites(dentro, { casais: c.casais, lugares: c.quer - P.places() }); aoRelento(P, c, fora); return P.places(); };
    for (const n of alto.length || fechados.length ? (Q.falta.length ? [3, 2, 1, 0] : [2, 1, 0]) : abertos.length && Q.falta.length ? [3, 0] : [0]) { const dorme = arma(n); if (!bom || dorme > bom.dorme) bom = { n, dorme }; if (dorme >= c.need || (!n && bom.n === 0)) break; P._volta(k0); if (!n) arma(bom.n); }
    return { falta, dorme: bom.dorme, perde: Q.perde || 0, quanto: Q.quanto || 0 };
  }

  // on the open roof a mat each: the wide ones are the first a house gives out, and in 48 houses of a rainy land nine in ten of who lay on one slept in the rain with a mat free under the roof (D-1512). A wide
  // one there only where a mat each leaves somebody who lives in the house with none
  function aoRelento(P, c, fora) {
    const n0 = P.items.length; for (const juntos of fora.length ? [0, 2] : []) { for (const [lv, id] of fora) P.noite(lv, id, { lugares: c.quer - P.places(), juntos }); if (juntos || P.places() >= c.need) return; P.items.length = n0; P._ver = (P._ver || 0) + 1; }
  }

  // what a house keeps besides its picture, as much of it as n says: 0, where its money and its goods lie — with no chest, a niche in the thick wall or a board on pegs —; 1, a chest upstairs; 2, the
  // cradle; 3, what of the picture the room of the day did not hold — the Nile's mill, the north's second bench. → what is still missing, by its name in the picture
  function mobilia(P, c, lar, alto, fechados, abertos, Q, n) {
    const temArca = () => P.items.some(it => { const s = IT[it.kind].store; return s && s.key === 'inv'; }), falta = Q.falta.slice(), some = q => { const k = falta.indexOf(q); if (k >= 0) falta.splice(k, 1); };
    const quartos = alto.slice().reverse().concat(fechados), em = (ids, kind, cands, opt) => { for (const id of ids) { const lv = P.rooms[id].lv, L = cands(medida(P, P.rooms[id].r)), it = opt ? P.opt(() => poe(P, kind, lv, id, L)) : poe(P, kind, lv, id, L); if (it) return it; } return null; }; // (the one over the street first: the younger couple's)
    if (n >= 1) em(quartos, 'arca', m => paredes(m, 0.9, 0.5, 'DRFE').concat(paredes(m, 0.68, 0.45, 'RDFE')));
    if (!temArca()) guardado(P, lar);
    const berco = n >= 2 && em(quartos, 'berco', bercos, 1); if (berco) P.opt(() => pendura(P, 'varal', berco.lv, berco.room, bercos(medida(P, P.rooms[berco.room].r)).flatMap(c => [[c[4] === 'E' ? 0 : r3(c[0] + 0.87), r3(cl(c[1] - 0.2, 0.05, 99)), 0.08, 1.2, c[4]]]))); // (the baby's swaddling dries by it)
    if (n >= 3 && falta.includes('banco2') && em([lar], 'banco', m => paredes(m, IT.banco.w, IT.banco.d, 'REDF'), 1)) some('banco2');
    if (n >= 3 && falta.includes('mo') && em(alto.concat(fechados, abertos), 'mo-banco', m => paredes(m, 0.9, 0.5, 'DRE'), 1)) some('mo');
    P.opt(() => cheia(P, lar)); return falta;
  }
  // the longest stretch of a side wall of a room (s: 0 the wall of the least measure, 1 the other) with nothing by it between the knee and a hand over the head — 0.40 to 2.00 m —: no piece that stands or hangs there, nothing
  // that goes up by it, no window. → [from, to] along the wall. Asked of a house being laid, whose door is to the south, or of a finished plan: one account for who fills the wall and for who proves it
  function nua(p, id, s) {
    const m = p.rooms[id], k = /[EW]/.test(p.side || 'S') ? 1 : 0, u = m.r[k + s * 2], a0 = m.r[1 - k], a1 = m.r[3 - k], rente = r => Math.min(Math.abs(r[k] - u), Math.abs(r[k + 2] - u)) < 0.13, L = [];
    for (const it of p.items) if (it.lv === m.lv && it.room === id && !it.noite && !it.mole && (it.y || 0) < 2 && (it.y || 0) + it.h > 0.4 && rente(it.r)) L.push([it.r[1 - k], it.r[3 - k]]);
    for (const q of p.stairs) if (q.lv0 === m.lv && q.kind !== 'degraus' && rente(q.r)) L.push([q.r[1 - k], q.r[3 - k]]);
    for (const h of p.holes) { const w = p.walls[h.wall]; if (h.kind !== 'janela' || w.lv !== m.lv || Math.abs(w.a[k] - w.b[k]) > 1e-6 || Math.abs(w.a[k] - u) > w.t / 2 + 0.06) continue; const c = w.a[1 - k] + Math.sign(w.b[1 - k] - w.a[1 - k]) * h.at; L.push([c - h.w / 2, c + h.w / 2]); }
    let de = a0, melhor = [a0, a0]; for (const [x, y] of L.sort((x, y) => x[0] - y[0]).concat([[a1, a1]])) { if (x - de > melhor[1] - melhor[0]) melhor = [de, x]; de = Math.max(de, y); } return melhor;
  }
  // a small house is full, and each of its walls works: wherever a side wall of the room of the day is bare for more than a metre and a half — a wall of the first cities with its ladder in one corner passed for full, 2.7 m of
  // smooth mud (L-2929i) —, it gets what its people hang there, over what stands by it: a niche where the wall is thick, a board on pegs, a basket, and not twice the same while there is another (the director's note 3, D-1511). A
  // basket hangs at the back, never in the first metre and a half: in the north the biggest and palest thing of the picture hung at the head of who came in. Never the wall before the door
  const NUA = 1.5, PENDE = { asteca: ['cesto-pendurado', 'prateleira-parede'] };
  function cheia(P, lar) {
    const m = medida(P, P.rooms[lar].r), lv = P.rooms[lar].lv, grosso = P.shell.t >= IT.nicho.d + 0.06 - 1e-9;
    for (const s of ['E', 'D']) for (let v = 0; v < 3; v++) {
      const g = nua(P, lar, (s === 'E') !== m.vira ? 0 : 1); if (g[1] - g[0] <= NUA) break; const y0 = m.r[3] - g[1], y1 = m.r[3] - g[0], meio = (y0 + y1) / 2, ja = k => P.items.some(it => it.lv === lv && it.room === lar && it.kind === k) ? 1 : 0;
      // (first where who reaches it stands on open floor: hung over against the fire and its post, the engine took the board away again and the wall was bare)
      const preso = c => { const z = c[1] + c[3] / 2 - 0.17, r = m.can(c[4] === 'W' ? [c[0] - 0.52, z, 0.34, 0.34] : [c[2] + 0.18, z, 0.34, 0.34]); return P.items.some(it => it.lv === lv && !it.niche && !it.noite && !it.mole && over(it.r, r)) ? 1 : 0; };
      const faixa = k => { const D = IT[k], w = D.w, d = D.d, L = []; for (let e = 0; e <= (y1 - y0 - w) / 2 + 1e-6; e += 0.15) for (const y of e ? [meio - w / 2 + e, meio - w / 2 - e] : [meio - w / 2]) if (y >= (k === 'cesto-pendurado' ? 1.5 : 0.3) && y <= m.D - w - 0.1) L.push(s === 'D' ? [r3(m.W - d), r3(y), d, w, 'W'] : [0, r3(y), d, w, 'E']); return L.map(c => [preso(c), c]).sort((a, b) => a[0] - b[0]).map(q => q[1]); };
      const L = (grosso ? ['nicho'] : []).concat(PENDE[P.rec.c] || ['prateleira-parede', 'cesto-pendurado']); L.sort((a, b) => ja(a) - ja(b)); // (what the house does not have yet first)
      if (!L.some(k => (k === 'nicho' ? faixa(k).some(c => nicho(P, lar, m, c)) : pendura(P, k, lv, lar, faixa(k))))) break;
    }
  }
  // (the cradle in a corner by the street, its foot to the room)
  const bercos = m => [[0, 0, 0.95, 0.55, 'E'], [m.W - 0.95, 0, 0.95, 0.55, 'W'], [0, 0.55, 0.95, 0.55, 'E'], [m.W - 0.95, m.D - 0.55, 0.95, 0.55, 'W'], [0, m.D - 0.55, 0.95, 0.55, 'E']];
  // where a house with no chest keeps its few coins: over what stands by a side wall, or on the wall that is bare, by the back first — never on the wall before the door, which is the people's
  function guardado(P, lar) {
    const m = medida(P, P.rooms[lar].r), grosso = P.shell.t >= IT.nicho.d + 0.06 - 1e-9;
    const faixa = (w, d) => ['D', 'E'].flatMap(s => seq(m.D - w - 0.1, 0.2, -0.15).map(y => (s === 'D' ? [m.W - d, y, d, w, 'W'] : [0, y, d, w, 'E']))).concat(seq(0.1, m.W - w - 0.1, 0.15).map(x => [x, 0, w, d, 'N']));
    if (grosso) for (const c of faixa(IT.nicho.w, IT.nicho.d)) { const it = nicho(P, lar, m, c); if (it) return it; }
    return pendura(P, 'prateleira-parede', 0, lar, faixa(IT['prateleira-parede'].w, IT['prateleira-parede'].d));
  }
  // (a niche is cut into its wall: its box out of the room)
  function nicho(P, lar, m, c) {
    const D = IT.nicho, fora = c[4] === 'W' ? [m.W, c[1], D.d, D.w] : c[4] === 'E' ? [-D.d, c[1], D.d, D.w] : [c[0], -D.d, D.w, D.d], rr = m.can(fora), [fu, fv] = m.olha(c[4]);
    const L = P._livre('nicho', 0, m.can(c), fu, fv); if (!L) return null; return P.put('nicho', 0, lar, rr, fu, fv, { drop: [], steal: [] }, { niche: 1, casa: 1, y: L.y });
  }

  // (a room as wide as this is a whole one, and holds its people's picture; what a whole one refused for its beds lays without, people by people, the least first)
  const INTEIRA = 2.8, MENOS = { romano: [['arca'], ['arca', 'mesa']], grego: [['arca'], ['arca', 'banco']], egipcio: [['mo']], asteca: [['mo']], nordico: [['arca'], ['banco2']], classico: [['jarros']] };
  // (in steps: the cellar's places one after the other)
  function* compor(P, c) {
    const rec = P.rec, need = c.need; [c.casais, c.quer] = DORMEM[rec.t]; c.porque = ''; c.jirT = c.topo !== 'jirau' ? 0 : c.floors > 1 ? beira(P, P.outers[c.lvT], c.top[3] - c.top[1]) : c.jir;
    if (P.errs.length) return; // (what the shell itself could not raise)
    const lar = P.room(0, 'lar', c.I); if (c.sub === 'barraco') return yield* barraco(P, c, lar);
    // (fewer than live there, where the rooms have less than a metre and a half a head)
    const quarto = P.terr && P.terr.room ? (P.terr.room[2] - P.terr.room[0] - 0.2) * (P.terr.room[3] - P.terr.room[1] - 0.2) : 0, sob = (c.I[2] - c.I[0]) * (c.I[3] - c.I[1]), cima = (c.top[2] - c.top[0]) * (c.top[3] - c.top[1]);
    const area = sob + (c.floors - 1) * cima + quarto + (c.topo === 'jirau' ? (c.top[2] - c.top[0]) * (c.top[3] - c.top[1] - c.jirT) : 0) + (c.adega ? 1.95 * 2.2 : 0) + (rec.cl === 'q' && P.terr ? (P.terr.T[2] - P.terr.T[0]) * (P.terr.T[3] - P.terr.T[1]) / 2 : 0);
    if (area < M2 * need) c.quer = Math.min(c.quer, Math.floor(area / M2 + 1e-6));
    let melhor = null; const covas = c.adega ? ALCAPAO(medida(P, c.I)) : [null]; if (c.adega && c.sub === 'lanco' && c.I[2] - c.I[0] < 3.14) covas.splice(0, 2, covas[1], covas[0]); // (a room with a flight and no more than three metres: beside the flight first)
    // (a big house parted in two rooms above: with the partition where the book puts it one door in two left no floor for its nine — the flight's well takes a mat's from one room or the other —; a hand
    // nearer the back or nearer the street, three in four have it: L-2926)
    // (what the eye loses of the picture — the people's piece, the sign: the law of §2.1 — weighs more than a bed: at the first hatch that slept its four, a Roman hut's brazier stood with 0 to 7 of its 100 in sight
    // behind the ladder, one new hut in four, and at the next hatch with 84: L-2929d)
    const f0 = foto(P), nota = r => Math.min(r.dorme, need) * 10 - r.falta.length - 15 * r.quanto, cortes = c.q && rec.t === 'sobrado' ? [0, 1.6, 1.45] : [0], inteira = c.I[2] - c.I[0] >= INTEIRA - 1e-6;
    // the people's own picture, at each place of the hatch; the tight room's in a tight room only — never for one bed more in a whole one: refused for two who would have slept standing, a new Greek tall house
    // lost its round hearth for a corner fire in 32 lots of 40 (L-2929c). A whole room it goes in nowhere, or refused (the second attempt: home, int-familias.js), lays the same picture with less by its walls
    // — the chest goes up, where there is one already —, and where that does not hold them either the family is offered to no new lot; a house that stands there whose people would not all lie down keeps the corner fire, and says so (quadro.aperto)
    const menos = (MENOS[rec.c] || []).map(sem => [0, sem]), voltas = !inteira ? (P.attempt ? [[1]] : [[0], [1]]) : P.attempt ? (P.b.ip ? menos.concat([[1]]) : menos) : [[0]].concat(menos);
    for (const [i, [ap, sem]] of voltas.entries()) {
      if (melhor && (ap ? !inteira || melhor.dorme >= need : !P.attempt && !melhor.perde)) break; for (const [k, cova] of covas.entries()) {
        if (k > 4 && melhor && !melhor.perde) break; // (the last two only where the first five hold no picture: they never held a better one, D-1519)
        for (const fundo of cortes) {
          const A = cova && adega(P, c.I, cova); if (cova && !A) { volta(P, f0); break; } c.fundo = fundo; const r = monta(P, c, lar, ap, sem); yield;
          if (r && (!melhor || nota(r) > nota(melhor))) melhor = Object.assign(r, { cova, ap, fundo, sem }); if (r && r === melhor && (nota(r) >= need * 10 || (covas.length * cortes.length < 2 && (!P.attempt || i === voltas.length - 1)))) { melhor.fica = 1; break; } volta(P, f0); if (!c.tem) break;
        }
        if (melhor && melhor.fica) break;
      }
      if (melhor && melhor.fica) break;
    }
    if (!melhor) { P.errs.push('sem composição: ' + (c.porque || 'não cabe o alçapão do porão')); return; }
    if (melhor.perde && !P.b.ip) { P.errs.push('sem composição: a peça do povo não se vê da porta'); return; } // (a new lot; a house that stands keeps the best there is)
    if (!melhor.fica) { if (melhor.cova) adega(P, c.I, melhor.cova); c.fundo = melhor.fundo; monta(P, c, lar, melhor.ap, melhor.sem); }
    if (melhor.ap && inteira && P.quadroFeito) P.quadroFeito.aperto = 1;
    if (c.adega) { const d = P.rooms.find(m => m.fn === 'despensa'); poe(P, 'jarros', -1, d.id, paredes(medida(P, d.r), 0.9, 0.5, 'FDER')); }
    folga(P, need); lugares(P, lar);
  }

  // (what they brought and the fire, both in the door's line, leave one shack in four — no two of its walls alike — floor for two of its three, and no lot was offered one: then the mat to eat on in the
  // bench's place, that the night's lie over, and board and fire a hand or two to a side — what sleeps the most of them: L-2929)
  const BARRACOS = [0, -0.1, 0.1, -0.2, 0.2, -0.35, 0.35].flatMap(lado => [[false, lado], [true, lado]]);
  function* barraco(P, c, lar) {
    const f0 = foto(P), arma = ([chao, lado]) => { if (!P.quadro(P.rec.c, 'terreo', { lv: 0, room: lar, casais: c.casais, lugares: c.quer, receita: T1(chao, lado), parede: 0 })) return -1; P.noites([[0, lar]], { casais: c.casais, lugares: c.quer }); return P.places(); };
    let melhor = null, bn = -1, fica = 0; for (const v of P.attempt ? BARRACOS.slice(1) : BARRACOS) { const n = arma(v); yield; if (n > bn) { bn = n; melhor = v; } if (n >= c.need) { fica = 1; break; } volta(P, f0); }
    if (!melhor) { P.errs.push('sem composição: não cabe ' + P.naoCabe); return; } if (!fica) arma(melhor); folga(P, c.need); lugares(P, lar);
  }
  // (a house that stands is laid for fewer where it holds fewer — who is left lies on the floor the mats leave: the engine asks that floor, or refuses the house —; a lot with no record is only asked whether
  // a family holds its people, and a new home never takes one that does not: the catalogue's probe)
  const folga = (P, need) => { if (P.b.ip && P.places() < need) P.relax = 1; };

  // ------------------------------ the clothes of the plans that stay ------------------------------
  // the round hut, the low annex, the sunken house, the one on stilts keep the inside they had, and any house the account of its door did not go in: what says whose it is hangs in it too — the people's own
  // piece over against the door, the Aztec's altar by a wall, the north's carved post by its fire — and the sign of the trade beside it. Laid last, where a wall is left; found by their kinds, for there is no picture (plan.quadro)
  const VESTE = { romano: [['quadro-larario', 1.1]], grego: [['regua-tacas', 1.4], ['regua-tacas', 1.0]], egipcio: [['nicho-bustos', 1.25], ['nicho-bustos', 0.9]], classico: [['parede-maos', 1.8], ['parede-maos', 1.2]], asteca: [['altar-miniaturas', 1.1], ['altar-miniaturas', 0.8]], nordico: [] };
  // (the walls of a room for a piece w wide and d deep: the one before the door from the door's line outward, then the far one and the near one, from the back; a round room's, its ring, the
  // piece's outer corners on it)
  const muros = (P, m, w, d) => {
    const R = m.R, u = m.vira ? m.r[2] - P.entrance.u : P.entrance.u - m.r[0], ao = L => [0, 0.15, -0.15, 0.3, -0.3, 0.5, -0.5, 0.7, -0.7, 0.9, -0.9, 1.2, -1.2, 1.5, -1.5].map(k => r3(L + k));
    if (R.circ) { const ri = R.circ[2], e = a => { const h = Math.abs(a) + w / 2; return h >= ri - 0.1 ? 0 : Math.sqrt(ri * ri - h * h) - 0.03; }; const L = [0, 0.3, -0.3, 0.55, -0.55, 0.8, -0.8].filter(a => e(a) > 0.7).map(a => [a, e(a)]);
      return L.map(([a, x]) => [ri + a - w / 2, ri + x - d, w, d, 'S']).concat(L.map(([a, x]) => [ri + x - d, ri + a - w / 2, d, w, 'W']), L.map(([a, x]) => [ri - x, ri + a - w / 2, d, w, 'E'])).map(c => c.map(v => (typeof v === 'number' ? r3(v) : v))); }
    const meio = ao(u - w / 2).filter(x => x >= 0 && x <= m.W - w + 1e-6).map(x => [x, r3(m.D - d), w, d, 'S']); return meio.concat(paredes(m, w, d, 'DE', 1));
  };
  function roupa(P, lar) {
    const R = P.rooms[lar]; if (!R || !P.entrance || P.quadroFeito) return; if (!P.outerR) P.outerR = R.r; const m = Object.assign(medida(P, R.r), { R }), lv = R.lv, povo = VESTE[P.rec.c] ? P.rec.c : 'classico', tem = k => P.items.some(it => it.kind === k);
    if (P.rec.t !== 'barraco') P.opt(() => {
      for (const [k, w] of VESTE[povo]) { if (tem(k)) break; const C = muros(P, m, w, IT[k].d); if (IT[k].solid ? poe(P, k, lv, lar, C) : pendura(P, k, lv, lar, C)) break; }
      if (povo === 'asteca' && !tem('altar-miniaturas') && !tem('prateleira-parede')) pendura(P, 'prateleira-parede', lv, lar, muros(P, m, 0.8, IT['prateleira-parede'].d)); // (no floor for the altar: its miniatures on a board)
      if (povo === 'nordico') { const f = P.items.find(it => it.lv === lv && it.room === lar && IT[it.kind].fire), L = P.lvl(lv); if (f) for (const e of [-1, 1]) { const x = e < 0 ? f.r[0] - 0.2 : f.r[2] + 0.05; for (const v of [f.r[1] - 0.2, f.r[1], (f.r[1] + f.r[3]) / 2]) { const r = [x, v, x + 0.15, v + 0.15]; if (P.at('poste-entalhado', lv, lar, r, 0, 1, { h: r3(Math.min(L.h, P.headOver(lv, r))), casa: 1 })) break; } } } // (up to the boards of the loft it stands under: L-2928)
    });
    P.opt(() => { for (const w of [1.1, 0.9, 0.8]) if (pendura(P, 'parede-oficio', lv, lar, muros(P, m, w, IT['parede-oficio'].d))) return; });
  }

  // ------------------------------ the places of the trades to come (§6) ------------------------------
  // one of each role, said in the plan once, so that no patch lays the houses again: a mark on the floor where one stands for it, and that floor kept from what the drawing adds. Its use is 'lugar' — no
  // errand of a household asks for it —, the role its papel, what is done there its faz: In.postosDe(b, { papel: 'soleira' }). What has no floor is not there: no house falls for one
  const PAPEL = { 'parede-oficio': 'guardar', soleira: 'receber', cabeceira: 'cuidar', parto: 'parir', esconderijo: 'esconder', mestre: 'trabalhar', aprendiz: 'trabalhar', cozinha: 'cozinhar', devocao: 'rezar', hospede: 'pousar' };
  In.postoPapel('parede-oficio', 'a parede do ofício'); In.postoPapel('soleira', 'a soleira, onde se recebe quem vem'); In.postoPapel('cabeceira', 'a cabeceira de quem está de cama'); In.postoPapel('parto', 'o lugar do parto'); In.postoPapel('esconderijo', 'o esconderijo da casa');
  In.postoPapel('mestre', 'o mestre'); In.postoPapel('aprendiz', 'o aprendiz'); In.postoPapel('cozinha', 'quem ajuda ao fogo'); In.postoPapel('devocao', 'quem reza à peça da casa');
  // (and those that stand at a piece: who grinds, who gives birth on the Nile's bed of the altar, the second and the third at the three stones)
  In.postoRule('casa', K => K.nas(['mo-banco', 'metate'], 'moer', { papel: 'cozinha', faz: 'moer' }).concat(K.nas('cama-altar', 'parir', { papel: 'parto', faz: 'parir' }), K.pecas('tres-pedras', '*').flatMap(it => K.na(it, 'cozinhar', { papel: 'cozinha', faz: 'cozinhar' }).slice(1))));
  // (what a house chooses by its own number, on its record alone — P.axes, In.axesOf —: where it hides what it hides, how its pieces stand)
  const escolhas = K => ({ esconde: K.hashOf(950), varia: K.hashOf(951) }), varia = P => Math.floor(P.axes(escolhas).varia * 8) % 8; // (varia: which side its pieces ask for first, a bit each: L-2929k — the same in the shell, whose windows leave the way up its wall, and inside)
  const RODA = [[1, 0], [-1, 0], [0, 1], [0, -1], [0.7, 0.7], [-0.7, 0.7], [0.7, -0.7], [-0.7, -0.7]];
  // whether a body stands at a point of a storey as it now is: its rim, and a hair more, on open floor the walk from the door came to
  const pisavel = (P, lv) => {
    if (!P.walks(lv)) return null; const w = P._walk, L = P.lvl(lv), C = In.CELL, cs = In.CS, raio = In.BODY.r + 0.012, baixo = !!L && L.kind === 'jirau'; if (!w || w.lv !== lv || w.ver !== P._ver) return null;
    const cel = (u, v) => { const x = Math.floor(u / cs), z = Math.floor(v / cs); return x < 0 || z < 0 || x >= w.n || z >= w.n ? -1 : z * w.n + x; }, livre = k => { const c = k < 0 ? C.OUT : w.g[k]; return c === C.FLOOR || c === C.DOOR || c === C.HATCH || (baixo && c === C.LOWROOF); };
    return (u, v) => { const k = cel(u, v); return k >= 0 && !!w.seen[k] && RODA.every(([a, b]) => livre(cel(u + a * raio, v + b * raio))); };
  };
  function lugares(P, lar) {
    const R0 = P.rooms[lar]; if (!R0 || !P.entrance) return; if (!P.outerR) P.outerR = R0.r; const pisos = {}, pisa = lv => (pisos[lv] === undefined ? (pisos[lv] = pisavel(P, lv)) : pisos[lv]), feitas = [];
    const M = id => medida(P, P.rooms[id].r), em = (m, u, v) => [m.vira ? m.r[2] - u : u - m.r[0], m.r[3] - v], dist = (a, b) => Math.hypot(a.u - b.u, a.v - b.v);
    const quarto = (lv, u, v) => P.rooms.find(r => r.lv === lv && u > r.r[0] && u < r.r[2] && v > r.r[1] && v < r.r[3] && (!r.circ || Math.hypot(u - r.circ[0], v - r.circ[1]) < r.circ[2])), longe = (p, d) => !feitas.some(f => f.lv === p.lv && dist(f, p) < (d || 0.5));
    // (the nearest standing place to a point t, the picture's measures, of a room, within raio of it: ring by ring, from the same side in a house and in its mirror)
    const acha = (id, t, raio, ok) => {
      const r = P.rooms[id], f = pisa(r.lv), m = M(id); if (!f) return null;
      for (let e = 0; e <= raio + 1e-9; e += 0.1) { const n = e ? 4 * Math.ceil(Math.PI * e / 0.2) : 1; for (let k = 0; k < n; k++) { const a = k / n * 2 * Math.PI, x = t[0] + e * Math.cos(a), y = t[1] + e * Math.sin(a); if (x < 0.3 || y < 0.3 || x > m.W - 0.3 || y > m.D - 0.3) continue; const q = m.can([x, y, 0, 0]), p = { lv: r.lv, id, x, y, u: r3(q[0]), v: r3(q[1]) }; if (f(p.u, p.v) && (!ok || ok(p))) return p; } }
      return null;
    };
    const diz = (papel, p, olha) => { P.marks(p.lv, p.id, 'lugar', [[p.u, p.v, r3(Math.atan2(olha[0], olha[1]))]], { papel, faz: PAPEL[papel] }); feitas.push(p); return p; }, para = (p, u, v) => [u - p.u, v - p.v];
    const ate = (it, p) => Math.hypot(Math.max(it.r[0] - p.u, 0, p.u - it.r[2]), Math.max(it.r[1] - p.v, 0, p.v - it.r[3])); // (how far from a piece)
    // (before a piece: at arm's length of the middle of its face)
    const diante = (it, folga, raio, ok) => { const [fu, fv] = it.face, u = (it.r[0] + it.r[2]) / 2 + fu * (it.d / 2 + folga), v = (it.r[1] + it.r[3]) / 2 + fv * (it.d / 2 + folga); return acha(it.room, em(M(it.room), u, v), raio, ok); }, meio = it => [(it.r[0] + it.r[2]) / 2, (it.r[1] + it.r[3]) / 2];
    const e = P.entrance, Q = P.quadroFeito, no0 = k => P.items.find(it => it.lv === R0.lv && it.kind === k), marca = (papel, p, it) => p && diz(papel, p, para(p, ...meio(it)));
    // 1. the threshold: who comes in stops there, and is received — a step to the side where the fire of a tight room stands before the door —; and the wall of the trade
    const sala = quarto(e.lv || 0, e.u, P.walls[P.doors[e.door].wall].a[1] - P.walls[P.doors[e.door].wall].t / 2 - 0.4) || R0, mS = M(sala.id), uS = em(mS, e.u, 0)[0], sol = acha(sala.id, [uS, 0.7], 1, p => p.y >= 0.45 && p.y <= 0.95); if (sol) diz('soleira', sol, [0, -1]);
    const sinal = Q ? Q.sinal : no0('parede-oficio'); if (sinal) marca('parede-oficio', diante(sinal, 0.42, 0.9), sinal);
    // 2. the house's own piece: who prays stands before it
    const peca = Q ? Q.postos.altar || Q.postos.heroi : P.items.find(it => it.lv === R0.lv && /^(altar-miniaturas|quadro-larario|regua-tacas|nicho-bustos|parede-maos|poste-entalhado)$/.test(it.kind)); if (peca && P.rec.t !== 'barraco') { const p = marca('devocao', diante(peca, 0.42, 0.7), peca); if (p) p.reza = peca.face; }
    // 3. the light of the door: the one who knows and the one who learns, two hands and a half apart — the Greek's before the bench at the back, where the loom goes
    { const b = Q && Q.postos.banco && Q.povo === 'grego' ? Q.postos.banco : null, t = b ? em(mS, meio(b)[0], b.r[3] + 0.6) : [uS + 0.35, 1.3]; let um = null, outro = null;
      um = acha(b ? b.room : sala.id, t, 1.2, p => longe(p) && [[0.7, 0], [-0.7, 0], [0, 0.7], [0, -0.7]].some(([a, c]) => { const q = acha(p.id, [p.x + a, p.y + c], 0); if (q && longe(q)) { outro = q; return true; } return false; }));
      if (um && outro) { diz('mestre', um, b ? [0, -1] : [0, 1]); diz('aprendiz', outro, b ? [0, -1] : [0, 1]); } }
    // 4. a bed downstairs — the couple's, else the one farthest from the street —: who tends the sick at its head, who catches the child at its foot, with the fire and the water at hand
    const fogo = Q ? Q.postos.fogo || (IT[Q.postos.heroi.kind].fire ? Q.postos.heroi : null) : null, lume = fogo || P.items.find(it => it.lv === R0.lv && IT[it.kind].fire && P.spotsOf(it).some(q => q.use === 'cozinhar'));
    const cama = P.items.filter(it => it.lv === R0.lv && (it.places === undefined ? IT[it.kind].places || 0 : it.places) > 0 && !IT[it.kind].crib).sort((a, b) => (IT[b.kind].places || 0) - (IT[a.kind].places || 0) || a.r[1] - b.r[1] || a.k - b.k)[0];
    if (cama) {
      const d = P.spotsOf(cama).find(q => q.use === 'deitar'), f = d ? d.f : cama.face, comp = Math.abs(f[0]) > 0.5 ? cama.r[2] - cama.r[0] : cama.r[3] - cama.r[1], larg = Math.abs(f[0]) > 0.5 ? cama.r[3] - cama.r[1] : cama.r[2] - cama.r[0], c = meio(cama), m = M(cama.room);
      const fora = p => !P.items.some(it => it.noite && it.lv === p.lv && p.u > it.r[0] - 0.02 && p.u < it.r[2] + 0.02 && p.v > it.r[1] - 0.02 && p.v < it.r[3] + 0.02), sua = p => !(p.u > cama.r[0] - 0.02 && p.u < cama.r[2] + 0.02 && p.v > cama.r[1] - 0.02 && p.v < cama.r[3] + 0.02);
      const lado = (k, raio) => { for (const ok of [fora, sua]) for (const s of [1, -1]) { const g = larg / 2 + 0.36, p = acha(cama.room, em(m, c[0] + f[0] * k - f[1] * s * g, c[1] + f[1] * k + f[0] * s * g), raio, ok); if (p) return p; } return acha(cama.room, em(m, c[0], c[1]), 1.6, sua); };
      const cab = lado(0.4 - comp / 2, 0.35); if (cab) diz('cabeceira', cab, para(cab, c[0] + f[0] * (0.4 - comp / 2), c[1] + f[1] * (0.4 - comp / 2)));
      if (cama.kind !== 'cama-altar') { const pt = lado(comp / 2 - 0.3, 0.35), agua = P.items.find(it => it.lv === R0.lv && /^(jarros|cesto|tabua-trouxa)$/.test(it.kind)), perto = (p, it) => !it || Math.hypot(meio(it)[0] - p.u, meio(it)[1] - p.v) <= 3; if (pt && perto(pt, lume) && perto(pt, agua)) diz('parto', pt, para(pt, ...c)); }
    } else if (lume) { const p = acha(lume.room, em(M(lume.room), ...meio(lume)), 1.4, p => p.y > 1); if (p) { diz('cabeceira', p, para(p, ...meio(lume))); diz('parto', p, para(p, ...meio(lume))); } } // (all the beds upstairs: a mat brought down by the fire)
    // 5. who helps at a fire with one place to cook at, in a house with no mill: at its side, or no more than a metre and a half from it — in a small room shoulder to shoulder with whoever else has a place there
    if (lume && P.spotsOf(lume).filter(q => q.use === 'cozinhar').length < 2) { const c0 = P.spotsOf(lume).find(q => q.use === 'cozinhar'), ao = (d, e) => acha(lume.room, em(M(lume.room), c0.u, c0.v), 1.5, p => longe(p, e) && Math.hypot(p.u - c0.u, p.v - c0.v) >= 0.5 && ate(lume, p) <= d), p = ao(0.75) || ao(1.5) || ao(1.5, 0.38); if (p) marca('cozinha', p, lume); }
    // 6. where the house hides what it hides, one of those it has, by the house's own number: under the chest, in the jar that holds nothing, behind a loose brick low in a wall of brick or mud, over the beam of a loft;
    // in a shack, whose walls are boards and whose goods are a bundle, in the floor under the board it lies on
    { const L = [], arca = no0('arca') || P.items.find(it => it.kind === 'arca'), pote = no0('jarros') || no0('cesto'), trouxa = no0('tabua-trouxa'), m0 = M(lar), alv = !/tabua|pau-a-pique/.test(P.shell.mat || ''), J = P.levels.find(l => l.kind === 'jirau' && l.lv === R0.lv + 1);
      for (const it of [arca, pote, trouxa]) if (it) L.push(() => marca('esconderijo', diante(it, 0.4, 0.9, p => ate(it, p) <= 0.65), it)); // (within an arm of it, before it or by its corner)
      if (alv && !R0.circ) L.push(() => { for (const s of [1, -1]) for (let y = m0.D - 0.4; y > 0.9; y -= 0.15) { const p = acha(lar, [s > 0 ? m0.W - 0.36 : 0.36, y], 0.1, q => (s > 0 ? m0.W - q.x : q.x) < 0.48); if (p) return diz('esconderijo', p, m0.olha(s > 0 ? 'E' : 'W')); } return null; });
      if (J && !P.items.some(it => it.lv === J.lv && IT[it.kind].fire)) L.push(() => { const p = acha(lar, em(m0, (J.area[0] + J.area[2]) / 2, J.area[3] + 0.36), 0.9); return p && diz('esconderijo', p, [0, -1]); });
      let ha = null; if (L.length) { const k0 = Math.floor(P.axes(escolhas).esconde * L.length) % L.length; for (let k = 0; k < L.length && !ha; k++) ha = L[(k0 + k) % L.length](); }
      // (a hut of wattle has no brick to loosen, a round one no chest and no jar either, and a small one's jar may stand where nobody kneels, between the oven and the platform: in the floor, under a mat, L-2927; or, in the smallest northern hall, behind the board under the bench)
      if (!ha) for (const it of P.items) if (it.lv === R0.lv && !it.noite && /^(esteira(-casal|-comer)?|banco-cama)$/.test(it.kind) && marca('esconderijo', acha(it.room, em(M(it.room), ...meio(it)), 1.6, p => ate(it, p) > 0.05 && ate(it, p) <= 0.65), it)) break; }
    // 7. where a traveller lays his bundle and lies on it, everybody of the house in bed: a mat's length of floor by a wall with nothing on it by night either, downstairs first
    { const dorme = P.rooms.filter(r => !r.open && !r.circ && r.fn !== 'despensa').sort((a, b) => (a.id !== lar) - (b.id !== lar) || a.lv - b.lv || a.id - b.id);
      busca: for (const r of dorme) { const m = M(r.id), F = P.floorOf(r.lv), f = pisa(r.lv); if (!f) continue; for (const c of paredes(m, 1.75, 0.7, 'EDRF').concat(paredes(m, 0.7, 1.75, 'EDRF'))) { const q = m.can(c), cu = r3((q[0] + q[2]) / 2), cv = r3((q[1] + q[3]) / 2); if (F.solid.some(it => over(q, it.r)) || F.mats.some(it => over(q, it.r)) || F.zones.some(z => over(q, z)) || (P.headOK && !P.headOK(r.lv, q, 'esteira')) || !f(cu, cv)) continue; diz('hospede', { lv: r.lv, id: r.id, u: cu, v: cv }, m.olha(c[4])); break busca; } } }
    // (the floor of each kept from what the drawing sets down: of who kneels before the house's piece, 0.60 m wide by 0.64 toward it)
    for (const p of feitas) { const u = p.reza ? (p.reza[0] ? 0.32 : 0.3) : 0.24, v = p.reza ? (p.reza[0] ? 0.3 : 0.32) : 0.24; P.zone(p.lv, [p.u - u, p.v - v, p.u + u, p.v + v]); }
  }

  // ------------------------------ what is read of a finished plan (pure: from anywhere, never a change to the world) ------------------------------
  // the corner where each room somebody sleeps in rolls its mats up by day: the picture's own in the room of the day, and anywhere else 0.75 × 0.22 m of floor by a wall, the street's first, off what stands
  // there, the ways up, the doors and where one stands. → [{ lv, room, r, face, n }], n the mats; a room with no such strip: not there, its mats rolled where they lay
  const RUA = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }, rolosDe = new WeakMap(), bercoDe = new WeakMap();
  // (what of a room's floor is taken by day — what stands there, the ways up, the doors and where one stands —: whether a rectangle is free of it all)
  function chaoDe(p, m) {
    const duro = p.items.filter(it => it.lv === m.lv && !it.noite && !it.mole && !it.piso && (it.y || 0) < 0.3).map(it => it.r), pe = [];
    for (const s of p.stairs) { if (s.lv0 === m.lv) duro.push(s.r); if (s.lv1 === m.lv && s.hole) duro.push(s.hole); for (const [l, q] of [[s.lv0, s.a], [s.lv1, s.b]]) if (l === m.lv) pe.push([q[0], q[1], 0.45]); }
    for (const d of p.doors) { const w = p.walls[d.wall]; if (!w || w.lv !== m.lv) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; pe.push([w.a[0] + (w.b[0] - w.a[0]) * d.at / L, w.a[1] + (w.b[1] - w.a[1]) * d.at / L, 0.65]); }
    for (const it of p.items) if (it.lv === m.lv && !it.noite) for (const q of it.spots) if (!q.on) pe.push([q.x, q.z, 0.25]); for (const M of p.marks || []) if (M.lv === m.lv) for (const q of M.pts) pe.push([q.x, q.z, 0.25]);
    return r => !duro.some(q => over(q, r)) && !pe.some(e => Math.hypot(Math.max(r[0] - e[0], 0, e[0] - r[2]), Math.max(r[1] - e[1], 0, e[1] - r[3])) < e[2]);
  }
  // (the places of a thing w long and d deep along the walls of a room: the street's first, then the side ones, then the back)
  const aoMuro = (p, m, w, d) => { const R = m.r, [nx, nz] = RUA[p.side] || RUA.S, lado = (dx, dz) => { const L = []; if (dz) for (let x = R[0]; x <= R[2] - w + 1e-6; x += 0.15) L.push({ r: dz > 0 ? [x, R[3] - d, x + w, R[3]] : [x, R[1], x + w, R[1] + d], face: [0, -dz] }); else for (let z = R[1]; z <= R[3] - w + 1e-6; z += 0.15) L.push({ r: dx > 0 ? [R[2] - d, z, R[2], z + w] : [R[0], z, R[0] + d, z + w], face: [-dx, 0] }); return L; }; return [[nx, nz], [nz, nx], [-nz, -nx], [-nx, -nz]].flatMap(q => lado(q[0], q[1])); };
  function rolos(p) {
    if (!p || !p.ok || p.ruin) return []; let out = rolosDe.get(p); if (out) return out; rolosDe.set(p, out = []);
    for (const m of p.rooms) {
      const n = p.items.filter(it => it.noite && it.places > 0 && it.room === m.id).length; if (!n) continue; const Q = p.quadro; if (Q && Q.room === m.id && Q.rolos) { out.push({ lv: m.lv, room: m.id, r: Q.rolos.r, face: Q.rolos.face, n }); continue; }
      const livre = chaoDe(p, m), c = aoMuro(p, m, 0.75, 0.22).find(q => livre(q.r)); if (c) out.push({ lv: m.lv, room: m.id, r: c.r.map(r3), face: c.face, n });
    }
    return out;
  }
  // where a house's cradle stands, or would: a hut of one room has no floor for one a whole year round, and 51 of 109 babies were in a house that had one (L-2929j). Its own, where the plan has it (item); else a corner by the
  // couple's bed, 0.95 × 0.55 m off all that stands and off the mats of the night (sobre: null); else over one of the mats of one, the nearest to theirs — the baby's own, that it would have lain on: sobre, its id —; else hung
  // from the beam over their feet (viga: how high its bottom hangs). → { item, lv, room, r, face, sobre, viga } | null, a house nobody sleeps in. Nothing of it is in the plan, and it takes no floor: who draws it asks
  // first whether there is a child for it — an empty cradle has no cause
  function berco(p) {
    if (!p || !p.ok || p.ruin || !p.items) return null; if (bercoDe.has(p)) return bercoDe.get(p); const diz = q => { bercoDe.set(p, q); return q; }, W = 0.95, D = 0.55;
    const tem = p.items.find(it => (IT[it.kind] || {}).crib || it.kind === 'berco'); if (tem) return diz({ item: tem.id, lv: tem.lv, room: tem.room, r: tem.r, face: tem.face || null, sobre: null, viga: 0 });
    const ceu = new Set(p.rooms.filter(m => m.open).map(m => m.id)), camas = p.items.filter(it => it.places > 0 && !ceu.has(it.room)), par = camas.find(it => it.places > 1) || camas[0]; if (!par) return diz(null);
    const m = p.rooms[par.room], livre = chaoDe(p, m), ao = r => Math.hypot(Math.max(0, par.r[0] - r[2], r[0] - par.r[2]), Math.max(0, par.r[1] - r[3], r[1] - par.r[3])), noite = p.items.filter(it => it.noite && it.lv === m.lv), fogo = p.items.filter(it => it.lv === m.lv && (IT[it.kind] || {}).fire);
    const c = aoMuro(p, m, W, D).concat(aoMuro(p, m, D, W)).filter(q => livre(q.r) && !noite.some(it => over(it.r, q.r)) && !fogo.some(it => over(it.r, [q.r[0] - 0.3, q.r[1] - 0.3, q.r[2] + 0.3, q.r[3] + 0.3]))).sort((a, b) => ao(a.r) - ao(b.r))[0];
    if (c) return diz({ item: null, lv: m.lv, room: m.id, r: c.r.map(r3), face: c.face, sobre: null, viga: 0 });
    const so = camas.filter(it => it !== par && it.places === 1 && it.lv === m.lv).sort((a, b) => ao(a.r) - ao(b.r))[0], no = (r, w, d) => { const x = cl((par.r[0] + par.r[2]) / 2, r[0] + w / 2, r[2] - w / 2), z = cl((par.r[1] + par.r[3]) / 2, r[1] + d / 2, r[3] - d / 2); return [x - w / 2, z - d / 2, x + w / 2, z + d / 2].map(r3); };
    if (so) { const z = so.r[3] - so.r[1] > so.r[2] - so.r[0]; return diz({ item: null, lv: so.lv, room: so.room, r: no(so.r, z ? D : W, z ? W : D), face: null, sobre: so.id, viga: 0 }); }
    const z = par.r[3] - par.r[1] > par.r[2] - par.r[0], s = par.spots.find(q => q.use === 'deitar'), f = s ? [Math.sin(s.ry), Math.cos(s.ry)] : [0, 1], pe = [Math.max(-1, Math.min(1, Math.round(f[0]))), Math.max(-1, Math.min(1, Math.round(f[1])))], w = z ? W : D, d = z ? D : W;
    const x = z ? (par.r[0] + par.r[2]) / 2 : pe[0] > 0 ? par.r[2] - w / 2 : par.r[0] + w / 2, v = z ? (pe[1] > 0 ? par.r[3] - d / 2 : par.r[1] + d / 2) : (par.r[1] + par.r[3]) / 2; const X = cl(x, m.r[0] + w / 2, m.r[2] - w / 2), Z = cl(v, m.r[1] + d / 2, m.r[3] - d / 2); return diz({ item: null, lv: m.lv, room: m.id, r: [X - w / 2, Z - d / 2, X + w / 2, Z + d / 2].map(r3), face: null, sobre: par.id, viga: 1.05 }); // (a bench or a mat narrower than the cradle: never into the wall)
  }
  // where a house hides what it hides, and in what — onde: 'arca', the floor under the chest; 'pote', the jar that holds nothing; 'tijolo', a loose one low in the wall; 'viga', over the beam of the loft;
  // 'trouxa', the floor under the board of a shack's bundle; 'esteira', the floor under a mat, in a hut with none of these; 'banco', under the northern bench —: one a house (the building's own number chose it), where one kneels to it the
  // post 'esconderijo'. → { onde, lv, x, z, item } (x, z: the hiding place; item: the piece's id) | null
  const ESCONDE = { arca: 'arca', jarros: 'pote', cesto: 'pote', 'tabua-trouxa': 'trouxa' }, NO_CHAO = { esteira: 'esteira', 'esteira-casal': 'esteira', 'esteira-comer': 'esteira', 'banco-cama': 'banco' };
  function esconderijo(p) {
    const M = p && !p.ruin && (p.marks || []).find(m => m.papel === 'esconderijo'); if (!M) return null; const q = M.pts[0], dx = Math.sin(q.ry), dz = Math.cos(q.ry), [nx, nz] = RUA[p.side] || RUA.S;
    // (the piece of those kinds one kneels before, facing its middle)
    const em = K => { const c = p.items.filter(i => i.lv === M.lv && !i.noite && K[i.kind]).map(i => ({ i, e: Math.hypot(cl(q.x, i.r[0], i.r[2]) - q.x, cl(q.z, i.r[1], i.r[3]) - q.z), c: (i.x - q.x) * dx + (i.z - q.z) * dz })).filter(k => k.e < 0.8 && k.c > 0).sort((a, b) => a.e - b.e)[0];
      return c && Math.abs(Math.atan2((c.i.x - q.x) * dz - (c.i.z - q.z) * dx, c.c)) < 0.35 ? { onde: K[c.i.kind], lv: M.lv, x: c.i.x, z: c.i.z, item: c.i.id } : null; };
    const viga = dx * nx + dz * nz < -0.99 && p.levels.some(l => l.kind === 'jirau' && l.lv === M.lv + 1) ? { onde: 'viga', lv: M.lv, x: r3(q.x + dx * 0.36), z: r3(q.z + dz * 0.36), item: null } : null, R = p.rooms.find(m => m.id === M.room).r, x = Math.abs(dx) > Math.abs(dz);
    return em(ESCONDE) || viga || em(NO_CHAO) || { onde: 'tijolo', lv: M.lv, x: r3(x ? (dx > 0 ? R[2] : R[0]) : q.x), z: r3(x ? q.z : dz > 0 ? R[3] : R[1]), item: null };
  }
  // where the roof of a house opens over its fire, for the smoke to go out and the sky to come in — the north's, on the ridge, and the first cities' (§2.6, §2.7) —: in the words of a hall's lantern (r the opening, y the
  // under side of the roof there, y1 its sill, yc the under side of its little cap, aba how far that stands out), for who draws it outside, who lights the room by it and who looks up: one and the same, and no part of the
  // plan. Only where the fire has the roof itself over it
  const BOCA = { nordico: 1, classico: 1 };
  function boca(p) {
    const g = p && p.roofGeo; if (!g || !p.ok || p.ruin || !BOCA[p.style]) return []; const lv = p.entryLv || 0, Q = p.quadro, id = Q && (Q.postos.fogo || Q.postos.heroi), arde = it => it.lv === lv && !!(IT[it.kind] || {}).fire;
    const f = p.items.find(it => it.id === id && arde(it)) || p.items.find(arde); if (!f || p.rooms.some(m => m.lv > lv && f.x > m.r[0] && f.x < m.r[2] && f.z > m.r[1] && f.z < m.r[3])) return [];
    const c = In.toCan(p.side, p.lot.w, f.x, f.z), R = g.R, meio = [(R[0] + R[2]) / 2, (R[1] + R[3]) / 2], perto = k => cl(c[k], R[k] + 0.6, R[k + 2] - 0.6), cone = g.kind === 'palha-conica';
    const u = !cone && (!g.rise || g.along === 'u') ? perto(0) : meio[0], v = !cone && (!g.rise || g.along !== 'u') ? perto(1) : meio[1], e = 0.25, alto = In.roofY(g, u, v), beira = Math.min(...[[-e, -e], [e, -e], [e, e], [-e, e]].map(([a, b]) => In.roofY(g, u + a, v + b)));
    const [x, z] = In.toLoc(p.side, p.lot.w, u, v), m = p.rooms[f.room].r; if (x < m[0] || x > m[2] || z < m[1] || z > m[3]) return []; // (a fire in the annex: not under that roof)
    return [{ room: f.room, r: [x - e, z - e, x + e, z + e].map(r3), y: r3(beira - 0.25), y1: r3(alto + 0.2), yc: r3(alto + 0.32), aba: 0.08 }];
  }

  // the beds with only the sky over them
  const relento = p => (p && p.items ? p.items.filter(it => it.places && p.rooms.some(m => m.id === it.room && m.open)) : []);

  // (a home laid the old way — one that keeps its plan, or one the account of its door did not go in —: its clothes, and the same places)
  const veste = (P, lar) => { if (!TIPOS[P.rec.t] || P.errs.length) return; roupa(P, lar); lugares(P, lar); };

  In.CASA = { sobe, casca, janelas, compor, veste, medida, paredes, poe, pendura, nua, NUA, INTEIRA, PAPEL, escolhas, rolos, berco, esconderijo, boca, relento };
})(window.G);
