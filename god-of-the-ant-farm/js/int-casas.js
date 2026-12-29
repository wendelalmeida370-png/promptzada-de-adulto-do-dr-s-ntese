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
//     gets the clothes (roupa).
//   In.CASA.janelas(P, c)   with the shell: the windows, where the
//     picture leaves the walls, and those of the storeys above.
//   In.CASA.compor(P, c)    the inside, whole: the room of the day; the
//     flight and the storeys above — one room, or two with a thin
//     partition —, the loft, the roof, the cellar; the chest, the cradle;
//     the mats of the night last. Said in P.errs when it does not go:
//     the family's old way of laying it out is the last chance (home,
//     int-familias.js), in the same shell.
//   In.CASA.roupa(P, lar)   the clothes of a plan that stays: the
//     people's own thing on the wall before the door, the trade's sign.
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
      if (c[0] < -1e-6 || c[1] < -1e-6 || c[0] + c[2] > m.W + 1e-6 || c[1] + c[3] > m.D + 1e-6) continue; const rr = m.can(c), [fu, fv] = m.olha(c[4]), L = P._livre(kind, lv, rr, fu, fv, extra && extra.y, extra && extra.h); if (!L) continue;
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
    const sub = c.sub === 'barraco' ? 'terreo' : c.sub; P.outerR = c.I; c.jir = beira(P, P.outer, c.I[3] - c.I[1]); P.janelas(P.rec.c, sub, { lv: 0, area: c.I, jir: c.jir });
    const estreita = P.tr.win < 0.35, cega = k => In.HOME.cega(P, k), W = c.top[2] - c.top[0], D = c.top[3] - c.top[1], vira = P.entrance.u > (c.I[0] + c.I[2]) / 2 + 1e-6;
    for (let k = 1; k < c.floors; k++) {
      const O = P.outers[k], alto = estreita ? 1.55 : 0.95; const abre = (w, u, v, larg) => { if (O[w] === undefined || cega(w)) return; const at = P.atOf(O[w], [u, v]); P.window(O[w], at, larg, Math.max(0.3, Math.min(1.0, P.walls[O[w]].h - alto - 0.25)), alto); };
      const longe = vira ? 'esquerda' : 'direita', x = f => (vira ? c.top[2] - W * f : c.top[0] + W * f), y = f => c.top[3] - D * f, xl = vira ? c.top[0] : c.top[2];
      abre('frente', x(0.6), c.top[3], estreita ? 0.45 : 0.9); abre('fundo', x(0.55), c.top[1], estreita ? 0.45 : 0.65);
      for (const f of c.q ? [0.25, 0.74] : [0.5]) abre(longe, xl, y(f), estreita ? 0.45 : 0.65);
    }
  }

  // ------------------------------ the inside ------------------------------
  // the loft over the back of a storey: its room, the roof's height over it, its guard — the north hangs its trade's sign from it
  function jirau(P, lvB, I, jd) {
    const lv = lvB + 1, L = P.lvl(lv); if (!L) return null; const area = [I[0], I[1], I[2], I[3] - jd]; L.area = area.slice(); const id = P.room(lv, 'leitos', area), geo = P.roofGeo;
    P.headAt = (l, u, v) => (l === lv ? In.roofY(geo, u, v) - 0.25 - L.y : 9); P.under = l => (l === lvB ? [area] : []);
    P.headOK = (l, r, kind) => { if (l !== lv) return true; const hs = [[r[0], r[1]], [r[2], r[1]], [r[0], r[3]], [r[2], r[3]]].map(p => P.headAt(lv, p[0], p[1])); return IT[kind].low ? Math.max(...hs) >= 0.9 && Math.min(...hs) >= 0.3 : Math.min(...hs) >= (IT[kind].h || 0.5) + 0.15; };
    return { lv, id, area, guarda: P.wall(lv, [I[2], area[3]], [I[0], area[3]], 0.06, 0.9, 0, 'guarda-corpo') };
  }
  const boca = (P, J, st) => P.hole(J.guarda, P.atOf(J.guarda, [(st.r[0] + st.r[2]) / 2, J.area[3]]), 0.72, 0.9, 0, 'vao'); // (the opening of the guard at the ladder's head)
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
      if (P.walks(lv) && P.footFits(lv, st)) return st; P.stairs.pop(); P._ver++;
    }
    return null;
  }
  const lanco = m => [m.W - 0.73, 0.03].flatMap(x => [m.D - 2.0, m.D - 2.25, 0.85, 1.1].map(y => [x, y, 0.7, 1.45, 'N'])).concat([[m.W - 1.45 - 0.6, 0.03, 1.45, 0.7, 'E'], [m.W - 1.45 - 0.6, m.D - 0.73, 1.45, 0.7, 'E']]);
  const demao = m => [m.W - 0.66, m.W / 2 - 0.3, 0.06].flatMap(x => [1.05, m.D - 1.45, m.D - 1.75, 0.95, 1.4].map(y => [x, y, 0.6, 0.65, 'N'])).concat([[m.W - 0.65 - 0.55, 0.03, 0.65, 0.6, 'E'], [m.W - 0.65 - 0.55, m.D - 0.63, 0.65, 0.6, 'E'], [0.55, 0.03, 0.65, 0.6, 'W']]);

  // (the back one a mat's length deep and a hair: a child lies there beside the couple)
  // a storey cut in two by a thin partition: from the edge of the flight's well to the far wall, so who comes up steps out in the room at the back, the older couple's, and the door beside the well
  // gives on the one over the street — the younger's, with the cradle (S1)
  function divide(P, lv, room, h, st) {
    const m = medida(P, P.rooms[room].r), t = 0.08, corte = r3(cl(Math.min(m.D * 0.485, m.D - 1.8), 1.42, m.D - 1.42)), poco = st && st.hole ? st.hole : null; if (m.D < 2.84) return null;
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

  // the whole house but its cellar: null, or what it is short of — { falta: the pieces of the picture it did not hold, dorme: how many sleep in it } —
  function monta(P, c, lar) {
    const rec = P.rec, so = c.sub === 'terreo', J = c.sub === 'jirau' ? jirau(P, 0, c.I, c.jir) : null, T = c.sub === 'telhado' ? telhado(P, 1) : null, andares = []; for (let k = 1; k < c.floors; k++) andares.push(P.room(k, 'quarto', c.top));
    const Q = P.quadro(rec.c, c.sub, { lv: 0, room: lar, lv1: 1, jir: c.jir, topo: T && T.quarto !== null ? m => m.fn === 'terraco' : null, casais: so ? c.casais : 0, lugares: so ? c.quer : 0 });
    if (!Q) { c.porque = 'não cabe ' + P.naoCabe; return null; }
    const vem = k => P.stairs.find(s => s.lv1 === k && s.lv0 === k - 1); if (J) boca(P, J, vem(1));
    // the storeys above: cut in two where the family says so, and the way on up
    const fechados = [], abertos = T ? T.abertos.slice() : [], alto = []; if (T && T.quarto !== null) fechados.push(T.quarto); if (J) fechados.push(J.id);
    let ultimo = lar; for (let k = 1; k < c.floors; k++) {
      let frente = andares[k - 1], fundo = null; if (c.q) { const d = divide(P, k, frente, P.lvl(k).h, vem(k)); if (!d) { c.porque = 'o andar não se divide'; return null; } frente = d.frente; fundo = d.fundo; }
      if (k + 1 < c.floors) { const m = medida(P, P.rooms[frente].r); if (!(!c.q && sobeMais(P, k, frente, lanco(m), 'escada')) && !sobeMais(P, k, frente, demao(m), 'escada-de-mao')) { c.porque = `não cabe a escada do ${k + 1}º andar`; return null; } }
      alto.push(...(fundo === null ? [frente] : [fundo, frente])); ultimo = frente;
    }
    if (c.floors > 1 && c.topo === 'jirau') {
      const jd = c.jirT, S = jirau(P, c.lvT, c.top, jd), m = medida(P, c.top); const st = S && sobeMais(P, c.lvT, ultimo, [m.W - 0.66, m.W / 2 - 0.3, m.W / 2 + 0.1, 0.8, 0.06].map(x => [x, jd - 0.67, 0.6, 0.65, 'N']), 'escada-de-mao', null, 1);
      if (!st) { c.porque = 'não cabe a escada do sótão'; return null; } boca(P, S, st); fechados.push(S.id);
    } else if (c.floors > 1 && c.topo) {
      const S = telhado(P, c.lvT + 1); if (!S || !sobeMais(P, c.lvT, ultimo, demao(medida(P, P.rooms[ultimo].r)), 'escada-de-mao', m => m.fn === 'terraco')) { c.porque = 'não cabe o alçapão do terraço'; return null; } if (S.quarto !== null) fechados.push(S.quarto); abertos.push(...S.abertos);
    }
    // the night: the storeys above first, the loft and the room on the roof, then the room of the day; the open roof last — in dry lands —, for who has no floor under a roof. With all a house
    // may keep upstairs; where somebody who lives there would then lie on the bare floor, with less, till they do not
    const onde = alto.concat(fechados, [lar], P.tr.roofSleep && rec.cl !== 'f' ? abertos : []).map(id => [P.rooms[id].lv, id]), k0 = P._foto(); let bom = null, falta = null;
    const arma = n => { falta = mobilia(P, c, lar, alto, fechados, abertos, Q, n); P.noites(onde, { casais: c.casais, lugares: c.quer - P.places() }); return P.places(); };
    for (const n of alto.length || fechados.length ? (Q.falta.length ? [3, 2, 1, 0] : [2, 1, 0]) : [0]) { const dorme = arma(n); if (!bom || dorme > bom.dorme) bom = { n, dorme }; if (dorme >= c.need || (!n && bom.n === 0)) break; P._volta(k0); if (!n) arma(bom.n); }
    return { falta, dorme: bom.dorme };
  }

  // what a house keeps besides its picture, as much of it as n says: 0, where its money and its goods lie — with no chest, a niche in the thick wall or a board on pegs —; 1, a chest upstairs; 2, the
  // cradle; 3, what of the picture the room of the day did not hold — the Nile's mill, the north's second bench. → what is still missing, by its name in the picture
  function mobilia(P, c, lar, alto, fechados, abertos, Q, n) {
    const temArca = () => P.items.some(it => { const s = IT[it.kind].store; return s && s.key === 'inv'; }), falta = Q.falta.slice(), some = q => { const k = falta.indexOf(q); if (k >= 0) falta.splice(k, 1); };
    const quartos = alto.slice().reverse().concat(fechados), em = (ids, kind, cands, opt) => { for (const id of ids) { const lv = P.rooms[id].lv, L = cands(medida(P, P.rooms[id].r)), it = opt ? P.opt(() => poe(P, kind, lv, id, L)) : poe(P, kind, lv, id, L); if (it) return it; } return null; }; // (the one over the street first: the younger couple's)
    if (n >= 1) em(quartos, 'arca', m => paredes(m, 0.9, 0.5, 'DRFE').concat(paredes(m, 0.68, 0.45, 'RDFE')));
    if (!temArca()) guardado(P, lar);
    if (n >= 2) em(quartos, 'berco', bercos, 1);
    if (n >= 3 && falta.includes('mo') && em(alto.concat(fechados, abertos), 'mo-banco', m => paredes(m, 0.9, 0.5, 'DRE'), 1)) some('mo');
    return falta;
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

  // (in steps: the cellar's places one after the other)
  function* compor(P, c) {
    const rec = P.rec, need = c.need; [c.casais, c.quer] = DORMEM[rec.t]; c.porque = ''; c.jirT = c.topo !== 'jirau' ? 0 : c.floors > 1 ? beira(P, P.outers[c.lvT], c.top[3] - c.top[1]) : c.jir;
    if (P.errs.length) return; // (what the shell itself could not raise)
    const lar = P.room(0, 'lar', c.I); if (c.sub === 'barraco') return barraco(P, c, lar);
    // (fewer than live there, where the rooms have less than a metre and a half a head)
    const quarto = P.terr && P.terr.room ? (P.terr.room[2] - P.terr.room[0] - 0.2) * (P.terr.room[3] - P.terr.room[1] - 0.2) : 0, sob = (c.I[2] - c.I[0]) * (c.I[3] - c.I[1]), cima = (c.top[2] - c.top[0]) * (c.top[3] - c.top[1]);
    const area = sob + (c.floors - 1) * cima + quarto + (c.topo === 'jirau' ? (c.top[2] - c.top[0]) * (c.top[3] - c.top[1] - c.jirT) : 0) + (c.adega ? 1.95 * 2.2 : 0) + (rec.cl === 'q' && P.terr ? (P.terr.T[2] - P.terr.T[0]) * (P.terr.T[3] - P.terr.T[1]) / 2 : 0);
    if (area < M2 * need) c.quer = Math.min(c.quer, Math.floor(area / M2 + 1e-6));
    let melhor = null; const covas = c.adega ? ALCAPAO(medida(P, c.I)) : [null]; if (c.adega && c.sub === 'lanco' && c.I[2] - c.I[0] < 3.14) covas.splice(0, 2, covas[1], covas[0]); // (a room with a flight and no more than three metres: beside the flight first)
    const f0 = foto(P), nota = r => Math.min(r.dorme, need) * 10 - r.falta.length;
    for (const cova of covas) {
      const A = cova && adega(P, c.I, cova); if (cova && !A) { volta(P, f0); continue; } const r = monta(P, c, lar); yield;
      if (r && (!melhor || nota(r) > nota(melhor))) melhor = Object.assign(r, { cova }); if (r && nota(r) >= need * 10) { melhor.fica = 1; break; } volta(P, f0);
    }
    if (!melhor) { P.errs.push('sem composição: ' + (c.porque || 'não cabe o alçapão do porão')); return; }
    if (!melhor.fica) { if (melhor.cova) adega(P, c.I, melhor.cova); monta(P, c, lar); }
    if (c.adega) { const d = P.rooms.find(m => m.fn === 'despensa'); poe(P, 'jarros', -1, d.id, paredes(medida(P, d.r), 0.9, 0.5, 'FDER')); }
    if (P.places() < need) P.relax = 1; // (laid for fewer: who is left lies on the floor the mats leave — the engine asks that floor, or refuses the house)
  }

  // the shack of who has no house yet (T1): in the door's line, on a board, what they brought; before it a fire in a potsherd; a board to eat on. Nothing more, and no people's wall: they have none yet
  const perto = (u, w, W) => [0, 0.1, -0.1, 0.2, -0.2, 0.3, -0.3].map(k => r3(cl(u + k, w / 2, W - w / 2) - w / 2)); // (in the door's line, and a little to either side)
  const T1 = q => [
    { nome: 'heroi', k: 'tabua-trouxa', c: perto(q.u, 0.9, q.W).map(x => [x, q.D - 0.45, 0.9, 0.45, 'S']) },
    { nome: 'fogo', fogo: 1, k: 'fogo-canto', c: [1.2, 1.05, 1.35, 0.95].flatMap(y => perto(q.u, 0.5, q.W).map(x => [x, y, 0.5, 0.5, 'S'])) },
    { nome: 'banco', k: 'banco-comer', c: paredes(q, 1.1, 0.36, 'DE', 1) },
  ];
  function barraco(P, c, lar) {
    if (!P.quadro(P.rec.c, 'terreo', { lv: 0, room: lar, casais: c.casais, lugares: c.quer, receita: T1, parede: 0 })) { P.errs.push('sem composição: não cabe ' + P.naoCabe); return; }
    P.noites([[0, lar]], { casais: c.casais, lugares: c.quer }); if (P.places() < c.need) P.relax = 1;
  }

  // ------------------------------ the clothes of the plans that stay ------------------------------
  function roupa(P, lar) { void P; void lar; }

  In.CASA = { sobe, casca, janelas, compor, roupa, medida, paredes, poe, pendura };
})(window.G);
