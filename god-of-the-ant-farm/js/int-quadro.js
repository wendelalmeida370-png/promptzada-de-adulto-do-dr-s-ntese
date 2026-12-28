// ============================================================
//  GOD OF THE ANT FARM - int-quadro.js
//  The picture seen from the door of a small house (the interiors
//  3, wave B — planos/interiores-3-onda-b.md §2, §11): where each
//  people's pieces stand, as a reckoning of the door (D-1493), and
//  where its mats of the night open (D-1491). Two tools of the
//  engine's kit, for any recipe of a home:
//
//   P.quadro(povo, subida, o) → the account below, or null
//     povo: the people's style (In.QUADRO: the ones it knows; any
//     other lives as the first cities do); subida: how the house
//     goes up — 'terreo' (nothing over it), 'lanco' (a flight to a
//     storey), 'telhado' (a ladder to the roof terrace), 'jirau' (a
//     ladder to the loft over the back); o: { lv, room } where (0,
//     the storey's first room), lv1 the storey the way up comes to
//     (lv + 1), topo what is asked of its top (In.HOME.ladderAt),
//     jir where the loft begins (In.jirauDe(depth)).
//     The first piece is the people's own, in the door's line; then
//     the way up, then the others by the walls, each at the first
//     place that takes it — its floor, its places of use, the ways
//     kept —, stepping back over the ones before when none does. A
//     door right of the middle has the same house in a mirror. No
//     dice, no hour, no household: the same door, the same picture.
//     First the whole recipe is tried, its pieces in the corners and
//     snug side by side; where the room does not hold it, without
//     what may be left out (falta says what). None: null, the floor
//     as it was, P.naoCabe the piece none of whose places would do.
//
//     { povo, subida, lv, room, espelho: 1 in the mirror, nivel: 1
//       the Roman's second try, a bench where the table had no wall,
//       heroi: the people's piece; sinal: the trade's sign; parede:
//       the people's own wall — the niche of the house's spirits,
//       the cups, the busts, the hands —; postos: every piece by its
//       name here; folha: 'perto' | 'longe', the side of the street
//       door its leaf hangs on (D-1496); falta: [names] the room did
//       not hold; rolos: { r, face } the corner the mats are rolled
//       up in by day, or null }
//     The names: heroi, fogo (where the hero is no fire), mesa,
//     banco, banco2, jarros, arca, mo (the mill), altar, tronco (the
//     Nile's painted trunk), riscos and ganchos (the north's carved
//     posts, the one by the way up — the children's heights are cut
//     on it — and the other, that things hang from).
//     The plan keeps the account (plan.quadro), the pieces by their
//     ids: who draws the house reads it there, and only there.
//
//   P.noite(lv, room, o) → [items]
//     the mats of the night (item.noite) on the floor the standing
//     pieces leave: o.casais of the couple's, then of one up to
//     o.lugares sleepers in all (6). Asked last, after every piece.
//
//  In what follows a measure of the picture is (x, y): x from the
//  left hand of who comes in, y from the street inward, inside the
//  walls; a piece faces S (the street), N, E (the right) or W.
//  qa/casa-planta.js proves it; qa/casa-prova.js draws such houses.
// ============================================================
(function (G) {
  const In = G.Interiors, KIT = In.KIT, IT = In.ITEMS;
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const over = (a, b, e) => Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > (e || 0) + 1e-9 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > (e || 0) + 1e-9;
  const r3 = v => Math.round(v * 1000) / 1000;
  const FACE = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }, ESPELHO = { S: 'S', N: 'N', E: 'W', W: 'E' };
  const seq = (a, b, s) => { const out = []; if (s > 0) for (let v = a; v <= b + 1e-6; v += s) out.push(r3(v)); else for (let v = a; v >= b - 1e-6; v += s) out.push(r3(v)); return out; };
  // (the middle first, then a little to either side of it, never past what holds it)
  const desliza = (c, lo, hi, t) => { const out = []; for (const k of [0, 0.1, -0.1, 0.2, -0.2, 0.3, -0.3, t || 0.35, -(t || 0.35)]) { const v = r3(cl(c + k, lo, hi)); if (!out.includes(v)) out.push(v); } return out; };

  // where the loft of a small house begins, metres from the street: its depth 1.60 m or the room's less 1.50, the front never
  // less than 1.35 (the fire, the door and the ladder stand before it)
  In.jirauDe = D => D - Math.min(D - 1.35, Math.max(1.6, D - 1.5));

  // the ways up, tried in this order — the foot toward the street, the way up toward the back —: [x, y, w, d]
  const SOBE = {
    lanco: q => [0.03, q.W - 0.73].flatMap(x => [q.D - 2.0, q.D - 2.25, 0.6, q.D - 2.55].map(y => [x, y, 0.7, 1.45])),
    telhado: q => [0.06, q.W - 0.66].flatMap(x => [1.05, q.D - 1.45, q.D - 2.05, q.D - 0.95, 1.2, 0.95].map(y => [x, y, 0.6, 0.65])),
    jirau: q => [0.06, q.W - 0.66, q.W / 2 - 0.3, q.u + q.dw / 2 + 0.14, q.u + q.dw / 2 + 0.2].map(x => [x, q.jir - 0.67, 0.6, 0.65]),
  };
  // a piece along the walls: ordem says which first — D the right, E the left, F the back, R the street's —, from the back
  // toward the street (or the other way: rua), every 15 cm and, between those, snug beside what stands by that wall already
  // (ja: what is laid; the engine keeps 2 cm between two pieces) and beside the threshold: side by side they are one wall of
  // things, with a hand's breadth between them they were odds and ends — and the last of them found no wall left. In the try that
  // asks for the whole recipe (q.justo) only those and the corners: few places, and among them the closest wall there is
  const PAR = 0.025;
  const paredes = (q, ja, w, d, ordem, rua) => {
    const out = [];
    for (const s of ordem) {
      const lado = s === 'D' || s === 'E', m = r3((lado ? q.D : q.W) - w), volta = lado && !rua; if (m < 0) continue;
      const faixa = s === 'D' ? [q.W - d, 0, q.W, q.D] : s === 'E' ? [0, 0, d, q.D] : s === 'F' ? [0, q.D - d, q.W, q.D] : [0, 0, q.W, d];
      const L = new Set(q.justo ? [0, m] : volta ? seq(m, 0, -0.15) : seq(0, m, 0.15)); const junto = v => { if (v >= 0 && v <= m) L.add(r3(v)); };
      for (const { c } of ja) if (over([c[0], c[1], c[0] + c[2], c[1] + c[3]], faixa)) { const a = lado ? c[1] : c[0]; junto(a + (lado ? c[3] : c[2]) + PAR); junto(a - w - PAR); }
      if (s === 'R') { junto(q.u + q.dw / 2 + 0.13); junto(q.u - q.dw / 2 - 0.13 - w); }
      for (const v of [...L].sort((a, b) => (volta ? b - a : a - b))) out.push(s === 'D' ? [q.W - d, v, d, w, 'W'] : s === 'E' ? [0, v, d, w, 'E'] : s === 'F' ? [v, q.D - d, w, d, 'S'] : [v, 0, w, d, 'N']);
    }
    return out;
  };
  // (a piece w wide at x by the back wall: a strip beside it a little short of a piece's depth is made one — the 50 cm of the jars and the
  // breadth the engine keeps —, the piece moved those few centimetres: the wall runs then to the back, and holds one piece more)
  const FAIXA = 0.5 + PAR, faixa = (x, w, W) => { const quase = v => v > FAIXA - 0.1 && v < FAIXA - 1e-6, d = W - x - w; return r3(quase(x) ? FAIXA : quase(d) ? W - w - FAIXA : x); };
  // (the north's carved posts, one at each end of the fire, a — −1 the one by the way up, 1 the other —, under the beam of the
  // loft they carry; with no loft over the fire, at its far corners)
  const poste = (q, ja, a) => {
    const [x, y, w, d] = ja[0].c, fora = a < 0 ? x - 0.15 - PAR : x + w + PAR, dentro = a < 0 ? x : x + w - 0.15;
    return (q.sub === 'jirau' ? [[dentro, q.jir + PAR], [fora, q.jir], [fora, q.jir - 0.1]] : [[dentro, y + d + PAR], [fora, y + d - 0.15], [fora, y + d / 2 - 0.08], [fora, y]]).map(([u, v]) => [r3(u), r3(v), 0.15, 0.15, 'S']);
  };
  // (what stands in a house of each people, in the order it is laid: { k: the piece, c: where — [x, y, w, d, face, more], or how
  // to know it from what is laid already, ja —, op: it may be left out, x: what is said of the piece, nome: what the picture calls
  // it (plan.quadro.postos). The hero first, where the door has nothing before it: the first cities' fire stands by the wall)
  const sobe = q => ({ subida: 1, c: (SOBE[q.sub] || (() => []))(q) });
  const RECEITA = {
    romano: (q, nivel) => [
      q.sub === 'jirau' ? { nome: 'heroi', fogo: 1, k: 'fogareiro', c: ['D', 'E'].flatMap(s => seq(q.jir - 0.6, 0, -0.1).map(y => (s === 'D' ? [q.W - 0.6, y, 0.6, 0.6, 'W'] : [0, y, 0.6, 0.6, 'E']))) }
        : { nome: 'heroi', fogo: 1, k: 'fogao', x: { h: 0.81 }, c: desliza(q.u, 0.6, q.W - 0.6).map(x => [x - 0.6, q.D - 0.6, 1.2, 0.6, 'S']) },
      sobe(q),
      nivel === 0 ? { nome: 'mesa', k: 'mesa-parede', c: ja => paredes(q, ja, 1.1, 0.85, 'DEF').flatMap(c => [c.concat([{ hand: 1 }]), c.concat([{ hand: -1 }])]) } : { nome: 'mesa', k: 'banco-comer', c: ja => paredes(q, ja, 1.1, 0.36, 'DERF') },
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'EDRF') },
      { nome: 'arca', k: 'arca', c: ja => paredes(q, ja, 0.9, 0.5, 'REDF', 1) },
    ],
    grego: q => [
      q.sub === 'jirau' ? { nome: 'heroi', fogo: 1, k: 'lareira-redonda', c: desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, q.jir - 0.55, 0.7, 0.55, 'S']) }
        : { nome: 'heroi', fogo: 1, k: 'lareira-redonda', c: [1.35, 1.25, 1.15, 1.45, 1.0].flatMap(y => desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, y, 0.7, 0.7, 'S'])) },
      { nome: 'banco', k: 'banco-fundo', c: ja => desliza(q.u, 0.65, q.W - 0.65, 0.6).map(x => [x - 0.65, q.D - 0.5, 1.3, 0.5, 'S']).concat(paredes(q, ja, 1.3, 0.5, 'EDF')) },
      sobe(q),
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'EDFR') },
      { nome: 'arca', k: 'arca', c: ja => paredes(q, ja, 0.9, 0.5, 'REDF', 1) },
    ],
    egipcio: q => [
      { nome: 'heroi', k: 'cama-altar', c: desliza(q.u, 0.85, q.W - 0.85, 0.5).map(x => [faixa(x - 0.85, 1.7, q.W), q.D - 0.85, 1.7, 0.85, 'S']) },
      sobe(q),
      { nome: 'fogo', fogo: 1, k: 'fogareiro', c: ja => paredes(q, ja, 0.6, 0.6, 'EDR', 1) },
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'DER') },
      { nome: 'mo', op: 1, k: 'mo-banco', c: ja => paredes(q, ja, 0.9, 0.5, 'DER', 1) },
      { nome: 'tronco', op: 1, k: 'tronco', x: { h: q.pe }, c: ([{ c: h }]) => [[h[0] + h[2] - 0.18, h[1] - 0.2, 0.18, 0.18, 'S'], [h[0] + h[2] + PAR, h[1] - 0.1, 0.18, 0.18, 'S'], [h[0], h[1] - 0.2, 0.18, 0.18, 'S']] },
      { nome: 'mesa', mesa: 1, k: 'esteira-comer', x: { mole: 1 }, c: [0.95, 1.05, 0.85].flatMap(y => seq(cl(q.u - 0.45, 0, q.W - 0.9), q.W - 0.9, 0.1).map(x => [x, y, 0.9, 0.9, 'S'])) },
    ],
    asteca: q => [
      { nome: 'heroi', fogo: 1, k: 'tres-pedras', c: (q.sub === 'jirau' ? [q.jir - 0.55] : [1.0, 1.1, 1.2, 0.95]).flatMap(y => desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, y, 0.7, q.sub === 'jirau' ? 0.55 : 0.7, 'S'])) },
      { nome: 'altar', k: 'altar-miniaturas', c: desliza(q.u, 0.55, q.W - 0.55).map(x => [x - 0.55, q.D - 0.45, 1.1, 0.45, 'S']) },
      sobe(q),
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'DEFR') },
      { nome: 'mo', k: 'metate', c: ja => paredes(q, ja, 0.6, 0.4, 'DER', 1) },
      { nome: 'mesa', mesa: 1, k: 'esteira-comer', x: { mole: 1 }, c: [0.95, 1.2, 1.4].flatMap(y => seq(0, q.W - 0.75, 0.1).map(x => [x, y, 0.75, 0.9, 'S'])).concat([0.95, 1.05, 1.2].flatMap(y => seq(0, q.W - 0.75, 0.1).map(x => [x, y, 0.75, 0.75, 'S']))) },
    ],
    nordico: q => (q.sub === 'jirau' ? [
      { nome: 'heroi', fogo: 1, k: 'fogo-comprido', c: [[1.0, 0.55], [0.8, 0.55], [1.0, 0.5], [0.8, 0.48]].flatMap(([w, d]) => desliza(q.u, w / 2, q.W - w / 2).map(x => [x - w / 2, q.jir - d, w, d, 'S'])) },
      sobe(q),
      { nome: 'banco', k: 'banco-cama', c: [[q.W - 0.85, q.D - 1.45, 0.85, 1.45, 'W'], [q.W - 0.85, q.D - 1.4, 0.85, 1.4, 'W'], [0, q.D - 1.45, 0.85, 1.45, 'E']] },
      { nome: 'banco2', op: 1, k: 'banco-cama', c: [1.45, 1.4].flatMap(l => [[0, q.D - l, 0.85, l, 'E'], [q.W - 0.85, q.D - l, 0.85, l, 'W']]) },
      { nome: 'riscos', k: 'poste-entalhado', x: { h: q.viga }, c: ja => poste(q, ja, -1) },
      { nome: 'ganchos', k: 'poste-entalhado', x: { h: q.viga }, c: ja => poste(q, ja, 1) },
      { nome: 'arca', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'FRDE', 1) },
    ] : [
      { nome: 'heroi', fogo: 1, k: 'fogo-comprido', c: [1.05, 0.95, 1.2, 1.3].flatMap(y => desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, y, 0.7, 1.0, 'S'])) },
      sobe(q),
      { nome: 'banco', k: 'banco-cama', c: [0, 0.3, 0.6].map(y => [q.W - 0.85, q.D - 2.1 - y, 0.85, 2.1, 'W']).concat([0, 0.3, 0.6, 0.9, q.W - 2.1].map(x => [q.W - 2.1 - x, q.D - 0.85, 2.1, 0.85, 'S']), [[0, q.D - 2.1, 0.85, 2.1, 'E']]) },
      { nome: 'riscos', k: 'poste-entalhado', x: { h: q.pe }, c: ja => poste(q, ja, -1) },
      { nome: 'ganchos', k: 'poste-entalhado', x: { h: q.pe }, c: ja => poste(q, ja, 1) },
      { nome: 'arca', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'FRED', 1) },
    ]),
    classico: q => [
      q.sub === 'jirau' ? { nome: 'fogo', fogo: 1, k: 'lareira-baixa', c: desliza(q.u, 0.32, q.W - 0.32).map(x => [x - 0.35, q.jir - 0.55, 0.7, 0.55, 'S']) }
        : { nome: 'fogo', fogo: 1, k: 'forno-cupula', c: ['D', 'E'].flatMap(s => [1.0, 0.95, 1.2, q.D - 1.9].map(y => (s === 'D' ? [q.W - 0.9, y, 0.9, 0.9, 'W'] : [0, y, 0.9, 0.9, 'E']))) },
      { nome: 'heroi', k: 'plataforma', c: [1.9, 1.7].flatMap(w => desliza(q.u, w / 2, q.W - w / 2, 0.6).map(x => [x - w / 2, q.D - 0.95, w, 0.95, 'S'])) },
      sobe(q),
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'EDFR') },
      { nome: 'mesa', mesa: 1, k: 'esteira-comer', x: { mole: 1 }, c: [0.95, 1.1, 1.3].flatMap(y => seq(cl(q.u - 0.45, 0, q.W - 0.9), q.W - 0.9, 0.15).map(x => [x, y, 0.9, 0.9, 'S'])).concat(seq(0, q.W - 0.75, 0.15).map(x => [x, 0.95, 0.75, 0.75, 'S'])) },
    ],
  };
  In.QUADRO = Object.keys(RECEITA); // (the peoples it knows)
  const NIVEIS = { romano: 2 }; // (the Roman's second try: a bench to eat on where the table by the wall does not go)
  // the tries, in order, till one holds — tudo: the whole recipe, the pieces that may be left out (op) too, each in the corners and
  // snug beside the others only; mesa: the mat of the meal laid last, after the walls, or right after the way up; largo: the places a
  // piece takes before the one laid before it is moved; teto, cada: the pieces asked of the engine in all, and for each way up. The
  // last one asks everywhere: past it the house has no such picture
  const TENTATIVAS = [{ tudo: 1, mesa: 1, largo: 3, teto: 240, cada: 40 }, { tudo: 1, mesa: 0, largo: 3, teto: 240, cada: 40 }, { tudo: 0, mesa: 0, largo: 4, teto: 900, cada: 300 }, { tudo: 0, mesa: 0, largo: 99, teto: 4000, cada: 4000 }];

  // (the orders the mats fill a floor in: the side of a mat — 0 its left, 1 its back, 2 its right, 3 its front, 4 how wide it lies —, and
  // whether the least or the most comes first)
  const ORDENS = [[[1, 1], [2, -1]], [[1, 1], [0, 1]], [[2, -1], [1, 1]], [[0, 1], [1, 1]], [[4, 1], [1, 1], [2, -1]], [[4, -1], [1, 1], [2, -1]], [[3, -1], [0, 1]], [[0, 1], [3, -1]]];

  Object.assign(KIT, {
    // (a picture of the floor to go back to: the pieces, the places they took from each other, the flights, the zones)
    _foto() { return { n: this.items.length, drops: this.items.map(it => (it.drop ? it.drop.slice() : null)), st: this.stairs.length, z: this.zones.length, w: this.walls.length, h: this.holes.length }; },
    _volta(f) { this.items.length = f.n; this.items.forEach((it, q) => { it.drop = f.drops[q]; }); this.stairs.length = f.st; this.zones.length = f.z; this._ver = (this._ver || 0) + 1; },

    quadro(povo, subida, o) {
      o = o || {}; const lv = o.lv || 0, room = o.room !== undefined ? o.room : (this.rooms.find(m => m.lv === lv) || {}).id; const R = this.rooms[room], e = this.entrance;
      const faz = RECEITA[povo] || RECEITA.classico; if (!R || R.circ || !e) return null;
      const r = R.r, W = r3(r[2] - r[0]), D = r3(r[3] - r[1]); const u0 = r3(e.u - r[0]), flip = u0 > W / 2 + 1e-6; const L0 = this.lvl(lv);
      const q = { povo, W, D, u: flip ? r3(W - u0) : u0, dw: e.w, sub: SOBE[subida] ? subida : 'terreo', jir: o.jir !== undefined ? o.jir : In.jirauDe(D), pe: Math.min(IT.tronco.h, (L0 && L0.h) || 2.4) };
      const can = c => { const x = flip ? W - c[0] - c[2] : c[0]; return [r[0] + x, r[3] - c[1] - c[3], r[0] + x + c[2], r[3] - c[1]]; };
      const olha = f => FACE[flip ? ESPELHO[f] : f];
      q.viga = q.sub === 'jirau' ? r3(Math.min(this.headOver(lv, can([0, q.jir + 0.01, W, 0.1])), (L0 && L0.h) || Infinity)) : q.pe; // (the underside of the loft's front beam: what its posts carry)
      for (let nivel = 0; nivel < (NIVEIS[povo] || 1); nivel++) for (const [vez, { tudo, mesa, largo, teto: tt, cada }] of TENTATIVAS.entries()) {
        q.justo = tudo; const T = faz(q, nivel); const mm = T.findIndex(t => t.mesa); if (!mesa && mm > 0) T.splice(T.findIndex(t => t.subida) + 1, 0, T.splice(mm, 1)[0]); if (tudo && mm < 0 && mesa === 0) continue;
        const f0 = this._foto(); const postos = []; let passos = 0, pedidos = 0, fundo = -1, teto = tt;
        const vai = i => {
          passos++; if (pedidos > teto) return false; if (i === T.length) return true; const t = T[i]; if (i > fundo) { fundo = i; this.naoCabe = t.nome || 'subida'; }
          if (t.subida) {
            if (!t.c.length) return vai(i + 1);
            for (const c of t.c) { const f = this._foto(); if (!this._sobe(c, can(c), q.sub, lv, o)) continue; postos.push({ nome: 'subida', c }); const t0 = teto; teto = Math.min(t0, pedidos + cada); if (vai(i + 1)) return true; teto = t0; postos.pop(); this._volta(f); }
            return false;
          }
          let vez = 0; for (const c of typeof t.c === 'function' ? t.c(postos) : t.c) {
            const rr = can(c); if (c[0] < -1e-6 || c[1] < -1e-6 || c[0] + c[2] > W + 1e-6 || c[1] + c[3] > D + 1e-6) continue;
            if (t.fogo && q.sub === 'jirau' && c[1] + c[3] > q.jir + 0.01) continue; // (no fire under a loft)
            const F = this.floorOf(lv); if (F.solid.some(it => over(rr, it.r)) || F.mats.some(it => over(rr, it.r)) || F.zones.some(z => over(rr, z))) continue;
            if (++pedidos > teto) return false; const f = this._foto(); const [fu, fv] = olha(c[4]); const mais = c[5] || {}; const hand = mais.hand ? (flip ? -mais.hand : mais.hand) : undefined;
            const x = Object.assign({ casa: 1 }, t.x || {}, hand ? { hand } : {}); if (IT[t.k].per) x.places = Math.floor((fu ? rr[3] - rr[1] : rr[2] - rr[0]) / IT[t.k].per + 1e-6);
            const it = this.at(t.k, lv, room, rr, fu, fv, x); if (!it) continue;
            postos.push({ nome: t.nome, c, it }); if (vai(i + 1)) return true; postos.pop(); this._volta(f); if (++vez >= largo && i > 0) break;
          }
          return t.op && !tudo ? vai(i + 1) : false;
        };
        if (!vai(0)) { this._volta(f0); continue; }
        return this._assina(povo, q, { lv, room, nivel, vez, flip, postos, can, olha, passos, falta: T.filter(t => !t.subida && !postos.some(p => p.nome === t.nome)).map(t => t.nome) });
      }
      return null; // (P.naoCabe: the piece none of whose places would do — the recipe says it)
    },
    // the way up of a picture at rr, on the storey lv: its foot free, its top on the storey over it (o.lv1), as any recipe's ladder is asked (In.HOME.ladderAt)
    _sobe(c, rr, sub, lv, o) {
      const F = this.floorOf(lv); if (c[0] < -1e-6 || c[1] < -1e-6 || F.solid.some(it => over(rr, it.r)) || F.mats.some(it => over(rr, it.r))) return null;
      const cu = (rr[0] + rr[2]) / 2, foot = [cu - 0.4, rr[3], cu + 0.4, rr[3] + 0.8]; if (F.solid.some(it => over(foot, it.r))) return null;
      const lv1 = o.lv1 !== undefined ? o.lv1 : lv + 1; const frente = sub === 'jirau';
      const st = In.HOME.ladderAt(this, lv, lv1, [{ r: rr, du: 0, dv: -1, hole: frente ? null : rr }], o.topo || null, sub === 'lanco' ? 'escada' : 'escada-de-mao'); if (!st) return null;
      this._ver = (this._ver || 0) + 1; if (this.walks(lv)) return st; this.stairs.pop(); this._ver++; return null;
    },
    // what hangs on the walls of a picture — the sign of the trade, the people's own wall over its fire, the hands, the busts — and
    // the corner the mats are rolled up in; then the account of it all, for the drawing (plan.quadro)
    _assina(povo, q, Q) {
      const { lv, room, postos, can, olha } = Q; const he = postos.find(p => p.nome === 'heroi').c, es = postos.filter(p => p.nome === 'subida').map(p => p.c); const W = q.W, D = q.D;
      const rolos = this._rolos(q, Q); const x = he[0] + he[2] / 2;
      const pende = (k, c, y, h) => { const rr = can(c); const [fu, fv] = olha(c[4]); return this._pende(k, lv, room, rr, fu, fv, y, h); };
      let parede = null;
      if (povo === 'romano') parede = q.sub === 'jirau' ? pende('quadro-larario', he[4] === 'W' ? [W - 0.08, Math.max(0, he[1] - 0.15), 0.08, 0.9, 'W'] : [0, Math.max(0, he[1] - 0.15), 0.08, 0.9, 'E']) : pende('quadro-larario', [cl(x - 0.55, 0, W - 1.1), D - 0.08, 1.1, 0.08, 'S']);
      if (povo === 'grego') parede = pende('regua-tacas', [cl(x - 0.7, 0, W - 1.4), D - 0.07, 1.4, 0.07, 'S']);
      if (povo === 'egipcio') parede = pende('nicho-bustos', [cl(x - 0.62, 0, W - 1.25), D - 0.08, 1.25, 0.08, 'S']);
      if (povo === 'classico') parede = pende('parede-maos', [cl(x - 0.9, 0, W - 1.8), D - 0.07, 1.8, 0.07, 'S']);
      // (the sign of the trade, §2.1: 0.80 to 1.10 m of the back wall on the wide side of the hero; else beyond it; else a side wall;
      // in the north, under the loft's beam)
      let sinal = null; const A = [];
      if (q.sub === 'jirau' && povo === 'nordico') A.push([Math.min(he[0] + he[2] + 0.25, W - 1.0), q.jir - 0.08, 0.9, 0.08, 'S', 1]);
      const y = D - 0.08, a = Math.max(he[1] > D - 1.3 ? he[0] + he[2] + 0.1 : he[0] + he[2] + 0.35, 0); const livre = (x0, x1) => es.every(c => !(Math.min(x1, c[0] + c[2]) - Math.max(x0, c[0]) > 0.1 && c[1] + c[3] > D - 0.9));
      for (const [x0, x1] of [[a, W - 0.05], [0.05, he[0] - 0.1]]) if (x1 - x0 >= 0.8 && livre(x0, x1)) for (const w of [Math.min(1.1, x1 - x0), 0.8]) for (const s of [x0 + (x1 - x0 - w) / 2, x1 - w, x0]) A.push([s, y, w, 0.08, 'S']);
      for (const y0 of [1.55, 1.2, 0.95, q.D - 1.15]) for (const c of [[W - 0.08, y0, 0.08, 1.0, 'W'], [0, y0, 0.08, 1.0, 'E']]) if (es.every(k => !over([c[0], c[1], c[0] + c[2], c[1] + c[3]], [k[0], k[1], k[0] + k[2], k[1] + k[3]], 0.015))) A.push(c);
      let cs = null; for (const c of A) { sinal = pende('parede-oficio', c, c[5] ? 'viga' : undefined); if (sinal) { cs = c; break; } }
      const folha = this._folha(q, Q, he, cs);
      const nota = { povo, subida: q.sub, heroi: postos.find(p => p.nome === 'heroi').it, nivel: Q.nivel, vez: Q.vez, falta: Q.falta, espelho: Q.flip ? 1 : 0, passos: Q.passos, lv, room, rolos, sinal, parede, folha, postos: Object.fromEntries(postos.filter(p => p.it).map(p => [p.nome, p.it])) };
      this.quadroFeito = nota; return nota;
    },
    // the street door's leaf, hung on the jamb where, open, it hides the least of the picture — of the people's piece first, then of
    // the sign — from who stands on the sill: the near one, for it folds then into the dark corner, out of the way of who comes in (on the
    // other it stood across nine ways in ten into the room); the far one only where the sign hangs on the near wall. It was a coin's
    // (P.door), and with one side in two it was the first thing one saw (D-1496)
    _folha(q, Q, he, cs) {
      const d = this.doors[this.entrance.door], w = d && this.walls[d.wall]; if (!d) return null; const R = this.rooms[Q.room].r;
      // (from the eye, over the sill, everything on the leaf's side past its free end: 83° open, hung in the wall's middle)
      const ab = 1.45, t = (q.dw / 2 - q.dw * Math.cos(ab)) / (q.dw * Math.sin(ab) - w.t / 2 + 0.12);
      const tapa = (c, lado) => { let n = 0; for (let k = 0; k <= 20; k++) { const x = c[0] + c[2] * k / 20, y = c[4] === 'E' || c[4] === 'W' ? c[1] + c[3] * k / 20 : c[1]; if (lado * ((c[4] === 'E' ? c[0] + c[2] : c[4] === 'W' ? c[0] : x) - q.u) > t * (y + 0.12)) n++; } return n / 21; };
      const custo = lado => 2 * tapa(he, lado) + (cs ? tapa(cs, lado) : 0); const perto = !(custo(-1) > custo(1) + 0.1);
      const xa = this.ptOn(d.wall, d.at - d.w / 2)[0] - R[0], esq = (Q.flip ? q.W - xa : xa) < q.u; d.hinge = esq === perto ? 'a' : 'b'; return perto ? 'perto' : 'longe';
    },
    // (the corner where the mats are rolled up by day: 0.75 × 0.22 m of floor by a wall, off everything — a zone kept, no piece)
    _rolos(q, Q) {
      if (q.povo === 'nordico') return null; const F = this.floorOf(Q.lv);
      for (const c of paredes(q, Q.postos.filter(p => p.it), 0.75, 0.22, 'REDF', 1)) { const rr = Q.can(c); if (F.solid.some(it => over(rr, it.r)) || F.mats.some(it => over(rr, it.r)) || F.zones.some(z => over(rr, z))) continue; const [fu, fv] = Q.olha(c[4]); this.zone(Q.lv, rr); return { r: rr, face: [fu, fv] }; }
      return null;
    },
    // a piece hung where the picture has it — y over the floor, or under the beam ('viga') —: off the openings of its wall, off what
    // stands as high before it, under the ceiling, never in the head of who climbs; or null
    _pende(kind, lv, room, rr, fu, fv, y, h) {
      const D = IT[kind]; const eu = this.lvl(lv); const teto = Math.min(this.headOver(lv, rr), (eu && eu.h) || Infinity); let H = h || D.h, Y = y === undefined ? D.y : y; if (Y === 'viga') { H = 0.4; Y = r3(teto - H); if (Y < 1.75) return null; }
      if (Y + H > teto + 0.005) { H = r3(teto - Y); if (H < 0.5) return null; }
      const across = fv !== 0; const F = this.floorOf(lv);
      for (const ho of this.holes) { const w = this.walls[ho.wall]; if (w.lv !== lv) continue; const hz = Math.abs(w.a[1] - w.b[1]) < 1e-6; if (hz !== across) continue; const edge = across ? (fv > 0 ? rr[1] : rr[3]) : fu > 0 ? rr[0] : rr[2]; if (Math.abs((across ? w.a[1] : w.a[0]) - edge) > w.t / 2 + 0.06) continue;
        const p = this.ptOn(ho.wall, ho.at), m = across ? p[0] : p[1]; const a0 = across ? rr[0] : rr[1], a1 = across ? rr[2] : rr[3]; if (m + ho.w / 2 + 0.06 > a0 && m - ho.w / 2 - 0.06 < a1 && ho.sill < Y + H && ho.sill + ho.h > Y) return null; }
      if (F.solid.some(it => (it.h || 0) + (it.y || 0) > Y + 0.02 && over(rr, it.r, 0.01)) || F.items.some(it => it.niche && over(rr, it.r) && (it.y || 0) < Y + H && (it.y || 0) + it.h > Y)) return null;
      for (const s of this.stairs) if (s.kind !== 'degraus' && s.lv0 === lv && over(rr, s.r, 0.1)) return null;
      if (!this.headRoom(kind, lv, rr, { y: Y })) return null;
      return this.item(kind, lv, room, rr, fu, fv, { niche: 1, y: Y, h: H, casa: 1 });
    },

    // the mats of the night in a room of a storey: over the floor the standing pieces leave — by their own measure from a fire, on a
    // hatch, a flight or the threshold never; over the mat one eats at and the ways, for by night nobody sets one up nor walks the room
    // but who comes late, and they pass —, first the couples' (o.casais), then of one, till o.lugares sleep. Eight ways of filling
    // the floor, the one that sleeps the most. The pieces laid
    noite(lv, room, o) {
      o = o || {}; const R = this.rooms[room]; if (!R) return []; const r = R.r; const quer = o.lugares === undefined ? 6 : o.lugares; if (!(quer > 0)) return [];
      const F = this.floorOf(lv); const duro = F.solid.map(it => { const g = Math.max(In.fireGap(it.kind), 0); return [it.r[0] - g, it.r[1] - g, it.r[2] + g, it.r[3] + g]; });
      for (const s of this.stairs) { if (s.kind === 'degraus') continue; if (s.lv0 === lv) duro.push(s.r); if (s.lv1 === lv && s.hole) duro.push(s.hole); }
      for (const m of F.items) if (m.noite) duro.push(m.r);
      for (const d of this.doors) { const w = this.walls[d.wall]; if (w.lv !== lv) continue; const p = this.ptOn(d.wall, d.at), hz = Math.abs(w.a[1] - w.b[1]) < 1e-6, e = w.t / 2 + 0.3; duro.push(hz ? [p[0] - d.w / 2, p[1] - e, p[0] + d.w / 2, p[1] + e] : [p[0] - e, p[1] - d.w / 2, p[0] + e, p[1] + d.w / 2]); }
      // (where one gets to on foot: a mat in a pocket nobody comes to is no bed)
      this.walks(lv); const wk = this._walk && this._walk.lv === lv && this._walk.ver === this._ver ? this._walk : null; const CS = wk ? this.L / wk.n : 0;
      const pisa = (u, v) => { const a = Math.floor(u / CS), b = Math.floor(v / CS); for (let Z = b - 1; Z <= b + 1; Z++) for (let X = a - 1; X <= a + 1; X++) if (X >= 0 && Z >= 0 && X < wk.n && Z < wk.n && wk.seen[Z * wk.n + X] && Math.hypot((X + 0.5) * CS - u, (Z + 0.5) * CS - v) < 0.3) return true; return false; };
      const chega = c => { if (!wk) return true; const cu = (c[0] + c[2]) / 2, cv = (c[1] + c[3]) / 2, a = 0.3 * (c[2] - c[0]), b = 0.3 * (c[3] - c[1]); return pisa(cu, cv) || (a > b ? pisa(cu + a, cv) || pisa(cu - a, cv) : pisa(cu, cv + b) || pisa(cu, cv - b)); };
      // (every place a mat could be opened at, a hand apart, in whole millimetres, four numbers each: a thousand of them and more, of which
      // six are taken — no list is sorted, each filling looks once through them for each mat, and the plan costs a tenth of what it did. Off
      // a piece to the millimetre: a mat's edges are whole centimetres, and the plan's rounding never lays it over what it was off)
      const mm = v => Math.round(v * 1000), H = duro.map(z => z.map(mm)), A = r.map(mm);
      const lugares = (kind, [mw, md]) => {
        const out = []; for (const [w, d] of [[mm(mw), mm(md)], [mm(md), mm(mw)]]) for (let u = A[0]; u <= A[2] - w; u += 50) um: for (let v = A[1]; v <= A[3] - d; v += 50) {
          const x = u + w, y = v + d; for (const z of H) if (Math.min(x, z[2]) > Math.max(u, z[0]) && Math.min(y, z[3]) > Math.max(v, z[1])) continue um;
          const c = [u / 1000, v / 1000, x / 1000, y / 1000]; if (R.circ && !In.inCirc(c, R.circ, -In.FLEX)) continue; if (this.headOK && !this.headOK(lv, c, kind)) continue; if (chega(c)) out.push(u, v, x, y);
        }
        return out;
      };
      // (the place a filling takes next: the first in its order — from the back, from a side, from the street, the long ones first or last
      // — off the mats laid already, pos)
      const antes = (L, i, b, f) => { for (const [k, s] of f) { const v = k < 4 ? L[i + k] - L[b + k] : L[i + 2] - L[i] - L[b + 2] + L[b]; if (v) return v * s < 0; } return L[i] !== L[b] ? L[i] < L[b] : L[i + 1] !== L[b + 1] ? L[i + 1] < L[b + 1] : L[i + 2] < L[b + 2]; };
      const acha = (L, f, pos) => { let b = -1; um: for (let i = 0; i < L.length; i += 4) { if (b >= 0 && !antes(L, i, b, f)) continue; for (const { c } of pos) if (Math.min(L[i + 2], c[2]) > Math.max(L[i], c[0]) && Math.min(L[i + 3], c[3]) > Math.max(L[i + 1], c[1])) continue um; b = i; } return b < 0 ? null : L.slice(b, b + 4); };
      let best = [], bn = -1;
      // (the mats as they are woven, or — where they do not go — a hand shorter: beside a turning stair, in the narrowest houses)
      for (const [m2, m1] of [[[1.25, 1.85], [0.72, 1.8]], [[1.25, 1.76], [0.7, 1.75]]]) { if (bn >= quer) break; const C2 = (o.casais || 0) > 0 && quer >= 2 ? lugares('esteira-casal', m2) : [], C1 = lugares('esteira', m1); for (const f of ORDENS) {
        const pos = []; let n = 0; const poe = (L, k, pl) => { const c = acha(L, f, pos); if (!c) return false; pos.push({ k, c }); n += pl; return true; };
        for (let k = 0; k < (o.casais || 0) && n + 2 <= quer; k++) if (!poe(C2, 'esteira-casal', 2)) break;
        while (n < quer && poe(C1, 'esteira', 1)) { /* one more */ }
        if (n > bn) { bn = n; best = pos; if (n >= quer) break; }
      } }
      const out = [];
      for (const { k, c: q } of best) {
        // (the head to the nearer wall, as people lie)
        const c = q.map(v => v / 1000), along = c[3] - c[1] > c[2] - c[0]; const a = along ? c[1] - r[1] : c[0] - r[0], b = along ? r[3] - c[3] : r[2] - c[2]; const s = a <= b ? 1 : -1;
        const it = this.item(k, lv, room, c, along ? 0 : s, along ? s : 0, { noite: 1 }); if (it) out.push(it);
      }
      return out;
    },
  });
})(window.G);
