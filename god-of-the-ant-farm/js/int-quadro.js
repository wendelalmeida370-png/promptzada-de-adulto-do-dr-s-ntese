// ============================================================
//  GOD OF THE ANT FARM - int-quadro.js
//  The picture seen from the door of a small house (the interiors
//  3, wave B — planos/interiores-3-onda-b.md §2, §11): where each
//  people's pieces stand, as a reckoning of the door (D-1493),
//  where its windows open (D-1499) and where its mats of the night
//  do (D-1491). Four tools of the engine's kit, for any recipe of
//  a home, in the order a recipe calls them:
//
//   P.janelas(povo, subida, o) → [holes]
//     with the shell, before P.inside(): the windows of the room of
//     the day, where its picture leaves the walls — beside the door,
//     at a side nothing goes up by, by the ceiling over the people's
//     own wall —, never a party wall nor one with an annex against
//     it. o: { lv (0), area (the room, the storey's area if not
//     said), paredes (P.outer), jir, cega (k => 1 for a wall that
//     opens nowhere, by its name in paredes: In.HOME.cega's word if
//     not said) }. In.shellOf runs the shell of every house seen
//     from afar: no piece is laid to know it.
//
//   P.quadro(povo, subida, o) → the account below, or null
//     povo: the people's style (In.QUADRO: the ones it knows; any
//     other lives as the first cities do); subida: how the house
//     goes up — 'terreo' (nothing over it), 'lanco' (a flight to a
//     storey), 'telhado' (a ladder to the roof terrace), 'jirau' (a
//     ladder to the loft over the back); o: { lv, room } where (0,
//     the storey's first room), lv1 the storey the way up comes to
//     (lv + 1), topo what is asked of its top (In.HOME.ladderAt),
//     jir where the loft begins (In.jirauDe(depth)): the same jir
//     and subida P.janelas was asked with; lugares, casais: how many
//     sleep in this very room by night, where it is the only one;
//     receita(q, 0, sobe) a list of pieces of the recipe's own in
//     place of the people's, in the same words (RECEITA below) — the
//     tight hut's, the shack's: int-casas.js —, sobe the way up as
//     the people's lists have it; parede the wall over its piece, as
//     PAREDE has them, or 0: none.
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
//     What judges it is the eye of the book: the lens of who plays,
//     0.95 m behind who stopped in the doorway, a pace to the far
//     side. The way up goes by the side the door says (subidaDe:
//     the windows stand off it, and it never hides more than a
//     tenth of the people's piece); only where from there that
//     eye loses that piece, their wall or the sign does it go by
//     the other.
//
//     { povo, subida, lv, room, espelho: 1 in the mirror, nivel: 1
//       a people's second try — the Roman's bench where the table had
//       no wall, the Nile's smaller mat —, heroi: the people's piece;
//       sinal: the trade's sign; parede: the people's own wall — the
//       niche of the house's spirits, the cups, the busts, the hands
//       —; postos: every piece by its name here; folha: 'perto' |
//       'longe', the side of the street door its leaf hangs on
//       (D-1496); falta: [names] the room did not hold, 'parede' and
//       'sinal' among them; rolos: { r, face } the corner the mats
//       are rolled up in by day, or null }
//     The names: heroi, fogo (where the hero is no fire), mesa,
//     banco, banco2, jarros, arca, mo (the mill), altar, tronco (the
//     Nile's painted trunk), riscos and ganchos (the north's carved
//     posts, the one by the way up — the children's heights are cut
//     on it — and the other, that things hang from).
//     The plan keeps the account (plan.quadro), the pieces by their
//     ids, and one thing more: cobre, the soft pieces of the day a
//     mat of the night is opened over — nobody sleeps on the bowls.
//     Who draws the house reads it there, and only there.
//
//   P.noite(lv, room, o) → [items]
//     the mats of the night (item.noite) on the floor the standing
//     pieces leave: o.casais of the couple's, then of one up to
//     o.lugares sleepers in all (6); where one each does not go, up
//     to o.juntos (2) wide ones more, shared. Asked last, after
//     every piece.
//   P.noites([[lv, room], …], o) → [items]
//     the night of a whole house, its rooms in the order they fill:
//     the upstairs first, the room of the day last.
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
  const r3 = v => Math.round(v * 1000) / 1000, FIO = 0.001; // (two pieces side by side in a recipe touch: the hair of a shift each has — q.can — is no overlap)
  const CABECA = In.BODY.h + 0.15; // (what hangs over a way, over a head: L-2904v)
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
  const caixa = c => [c[0], c[1], c[0] + c[2], c[1] + c[3]], lado = (c, q) => (c[0] < 0.1 ? 'E' : c[0] + c[2] > q.W - 0.1 ? 'D' : 'M'); // (by which wall: E the near one, D the far one, M the middle of the room)
  // the side a way up takes: the near one — the door's own dark corner, §2.1 —, wherever the people's piece, moved no farther than it moves,
  // leaves that corner and its foot free; else the far one. And only where the eye still has the people's piece past what goes up, all but a tenth: with the
  // door in the corner a flight stood across the Roman's stove (the book's R2 — the same house, the flight by the far wall: L-2904u —, and the Nile's ladder across the bed of its altar, L-2904y). Told by the door alone, for the windows are opened with the
  // shell, before a piece is laid (P.janelas); P.quadro tries that side first, so what goes up stands off the windows: before, it stood before one in 353 of 451 (L-2904c)
  const degraus = (c, H) => { const [x, y, w, d] = c, out = [], n = Math.max(2, Math.round(H / 0.19)), T = 0.055, nariz = f => H / n + H * f - 0.005; for (let k = 0; k < n; k++) out.push([x + T, y + d * k / n, H * (k + 1) / n - 0.045, x + w - T, y + d * (k + 1) / n, H * (k + 1) / n]);
    for (const a of [x, x + w - T]) for (let k = 0; k < 14; k++) out.push([a, y + d * k / 14, Math.max(0, nariz(k / 14) - 0.26), a + T, y + d * (k + 1) / 14, Math.min(H, nariz((k + 1) / 14))]); return out; }; // (a flight of so high, step by step and its two strings: one sees between them)
  // (a ladder of so high, by its two rails and its rungs; and what goes up in a house, either of them: H from this floor to the one it comes to — a loft's ladder stands 0.9 m over its edge)
  const demao = (c, H) => { const [x, y, w, d] = c, out = [], n = Math.max(2, Math.round(H / 0.28)), a = f => y + 0.08 + (d - 0.16) * f; for (let k = 0; k < 14; k++) for (const e of [x + 0.03, x + w - 0.09]) out.push([e, a(k / 14) - 0.02, H * k / 14, e + 0.06, a((k + 1) / 14) + 0.02, H * (k + 1) / 14]);
    for (let k = 1; k < n; k++) out.push([x + 0.06, a(k / n) - 0.02, H * k / n - 0.02, x + w - 0.06, a(k / n) + 0.02, H * k / n + 0.02]); return out; };
  const sobida = (q, c, H) => { const topo = q.sub === 'jirau' ? H + 0.9 : q.sub === 'telhado' ? H - 0.02 : H; return { b: [c[0], c[1], 0, c[0] + c[2], c[1] + c[3], topo], partes: q.sub === 'lanco' ? degraus(c, H) : demao(c, topo) }; };
  // (how much of the people's piece it takes from the eye)
  const risca = (q, c, H, he) => {
    const k = [c[0], c[1], H].concat(he.c.slice(0, 4), he.it.h).join(); if (q.riscas[k] !== undefined) return q.riscas[k]; // (the same place is asked at every try)
    const E = q.olho, w = sobida(q, c, H), P = raios(q, solido(he), 32, 12); return (q.riscas[k] = P.length ? P.filter(p => { const d = [p[0] - E[0], p[1] - E[1], p[2] - E[2]]; return corta(E, d, w.b) && w.partes.some(b => corta(E, d, b)); }).length / P.length : 0);
  };
  const RISCO = 0.093, sobeH = q => (q.sub === 'jirau' ? q.viga : q.pe) + 0.2; // (the law is a tenth, and this account may be a hundredth off the judge's; how high a house's way up goes, before there is a storey to ask)
  const subidaDe = q => {
    const S = SOBE[q.sub] ? SOBE[q.sub](q) : []; if (!S.length) return ''; const H = RECEITA[q.povo](q, 0).map((t, k) => (Array.isArray(t.c) && (t.nome === 'heroi' || t.nome === 'fogo') ? { h: (t.x && t.x.h) || IT[t.k].h || 0.5, c: k ? t.c.slice(0, 3) : t.c } : null)).filter(Boolean), so = [q.u - q.dw / 2 - 0.12, 0, q.u + q.dw / 2 + 0.12, 0.85];
    for (const l of ['E', 'D']) for (const c of S) { const b = caixa(c), pe = [(b[0] + b[2]) / 2 - 0.4, c[1] - 0.8, (b[0] + b[2]) / 2 + 0.4, c[1]]; if (lado(c, q) !== l || c[1] < 0.66 || (l === 'E' && q.sub === 'telhado' && c[1] > 1.3) || over(b, so) || !H.every(t => { const h = t.c.find(h => !over(caixa(h), b) && !over(caixa(h), pe)); return h && !(l === 'E' && risca(q, c, sobeH(q), { c: h, it: { h: t.h } }) > RISCO); })) continue; return l; } // (a ladder farther in, past the fire, is no first place: the walls there are the jars' and the altar's)
    return 'D';
  };
  // how each people opens its room to the day — vao: [width, height, sill] of a window by the street and at a side; alta: [width, sill] of the one in the wall
  // over against the door, where the people's own wall and the sign hang: over them, by the ceiling, or none —; dois: it opens both sides; rua: the side one at the
  // street's end of the far wall — the Nile's, whose way up takes either side as its many pieces leave it
  const ABRE = {
    romano: { vao: [0.65, 1.0, 1.0], alta: [0.9, 2.12], dois: 1 }, grego: { vao: [0.65, 1.0, 1.0], alta: [0.9, 2.02], dois: 1 }, egipcio: { vao: [0.45, 0.8, 1.55], alta: [0.6, 2.02], rua: 1 },
    asteca: { vao: [0.6, 1.0, 1.0] }, nordico: { vao: [0.45, 0.4, 1.5] }, classico: { vao: [0.55, 0.9, 1.0] },
  };
  // a piece along the walls: ordem says which first — D the right, E the left, F the back, R the street's —, from the back
  // toward the street (or the other way: rua), every 15 cm and, between those, snug beside what stands by that wall already
  // (ja: what is laid; the engine keeps 2 cm between two pieces) and beside the threshold: side by side they are one wall of
  // things, with a hand's breadth between them they were odds and ends — and the last of them found no wall left. In the try that
  // asks for the whole recipe (q.justo) only those and the corners: few places, and among them the closest wall there is
  const PAR = 0.025, menor = (q, ja, w, d, ordem, rua) => (q.justo ? [] : paredes(q, ja, w, d, ordem, rua));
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
  // (which side of the room a piece asks for first, near or far, by the house's own number — o.varia, a bit a piece —: with one order for all, 114 Greek houses of a city had the same six things at the same places, and
  // two on the Nile's street were one house twice: L-2929k. Only the order: what goes where is still what the eye, the body and the beds take)
  const troca = (q, bit, s) => ((q.varia >> bit) & 1 ? s.replace(/[DE]/g, k => (k === 'D' ? 'E' : 'D')) : s), vira2 = (q, bit, L) => ((q.varia >> bit) & 1 ? L.slice().reverse() : L);
  // (what stands in a house of each people, in the order it is laid: { k: the piece, c: where — [x, y, w, d, face, more], or how
  // to know it from what is laid already, ja —, op: it may be left out, x: what is said of the piece, nome: what the picture calls
  // it (plan.quadro.postos). The hero first, where the door has nothing before it: the first cities' fire stands by the wall)
  const sobe = q => ({ subida: 1, c: (SOBE[q.sub] || (() => []))(q) });
  const RECEITA = {
    romano: (q, nivel) => [
      q.sub === 'jirau' ? { nome: 'heroi', fogo: 1, k: 'fogareiro', c: ['D', 'd', 'E'].flatMap(s => seq(q.jir - 0.6, 0, -0.1).map(y => (s === 'E' ? [0, y, 0.6, 0.6, 'E'] : [r3(Math.min(q.W - 0.6, q.u + 2.3) - (s === 'd' ? 0.3 : 0)), y, 0.6, 0.6, 'W']))) } // (by the wall; in a room past 3.6 m off it, no farther than the eye at the door still holds; and a foot off it where a cellar's hatch pushes it so near the street that the eye loses it: L-2929d)
        : { nome: 'heroi', fogo: 1, k: 'fogao', x: { h: 0.81 }, c: desliza(q.u, 0.6, q.W - 0.6).map(x => [x - 0.6, q.D - 0.6, 1.2, 0.6, 'S']) },
      sobe(q),
      ...(mesa => (q.sub === 'lanco' ? [{ nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, 'DEF').concat(menor(q, ja, 0.7, 0.5, 'DEF'), paredes(q, ja, 0.9, 0.5, 'R')) }, mesa] // (the jars in the back corner and the table before them: the other way round they hid it, half of it seen in the middle house: L-2929h)
        : [mesa, { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 0, 'EDRF')).concat(menor(q, ja, 0.7, 0.5, troca(q, 0, 'EDRF'))) }]))(nivel === 0 ? { nome: 'mesa', k: 'mesa-parede', c: ja => paredes(q, ja, 1.1, 0.85, q.sub === 'lanco' ? 'DEF' : troca(q, 0, 'DEF')).flatMap(c => [c.concat([{ hand: 1 }]), c.concat([{ hand: -1 }])]) } : { nome: 'mesa', k: 'banco-comer', c: ja => paredes(q, ja, 1.1, 0.36, 'DERF') }),
      { nome: 'arca', k: 'arca', c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 1, 'REDF'), 1).concat(menor(q, ja, 0.68, 0.45, troca(q, 1, 'REDF'), 1)) },
    ],
    grego: q => [
      q.sub === 'jirau' ? { nome: 'heroi', fogo: 1, k: 'lareira-redonda', c: desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, q.jir - 0.55, 0.7, 0.55, 'S']) }
        : { nome: 'heroi', fogo: 1, k: 'lareira-redonda', c: [1.35, 1.25, 1.15, 1.45, 1.0].flatMap(y => desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, y, 0.7, 0.7, 'S'])) },
      { nome: 'banco', k: 'banco-fundo', c: ja => desliza(q.u, 0.65, q.W - 0.65, 0.6).map(x => [x - 0.65, q.D - 0.5, 1.3, 0.5, 'S']).concat(paredes(q, ja, 1.3, 0.5, 'EDF')) },
      sobe(q),
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 0, 'EDFR')).concat(menor(q, ja, 0.7, 0.5, troca(q, 0, 'EDFR'))) },
      { nome: 'arca', k: 'arca', c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 1, 'REDF'), 1).concat(menor(q, ja, 0.68, 0.45, troca(q, 1, 'REDF'), 1)) },
    ],
    egipcio: (q, nivel) => [
      { nome: 'heroi', k: 'cama-altar', c: desliza(q.u, 0.85, q.W - 0.85, 0.5).map(x => [faixa(x - 0.85, 1.7, q.W), q.D - 0.85, 1.7, 0.85, 'S']) },
      sobe(q),
      { nome: 'fogo', fogo: 1, k: 'fogareiro', c: ja => paredes(q, ja, 0.6, 0.6, troca(q, 0, 'EDR'), 1) },
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 1, 'DER')).concat(menor(q, ja, 0.7, 0.5, troca(q, 1, 'DER'))) },
      { nome: 'mo', op: 1, k: 'mo-banco', c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 1, 'DER'), 1) },
      { nome: 'tronco', op: 1, k: 'tronco', x: { h: q.pe }, c: ([{ c: h }]) => [[h[0] + h[2] - 0.18, h[1] - 0.2, 0.18, 0.18, 'S'], [h[0] + h[2] + PAR, h[1] - 0.1, 0.18, 0.18, 'S'], [h[0], h[1] - 0.2, 0.18, 0.18, 'S']] },
      { nome: 'mesa', mesa: 1, k: 'esteira-comer', x: { mole: 1 }, c: [0.95, 1.05, 0.85].flatMap(y => vira2(q, 2, seq(cl(q.u - 0.45, 0, q.W - 0.9), q.W - 0.9, 0.1)).map(x => (nivel ? [x, y, 0.75, 0.75, 'S'] : [x, y, 0.9, 0.9, 'S']))) },
    ],
    asteca: q => [
      { nome: 'heroi', fogo: 1, k: 'tres-pedras', c: (q.sub === 'jirau' ? [q.jir - 0.55] : [1.0, 1.1, 1.2, 0.95]).flatMap(y => desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, y, 0.7, q.sub === 'jirau' ? 0.55 : 0.7, 'S'])) },
      { nome: 'altar', k: 'altar-miniaturas', c: desliza(q.u, 0.55, q.W - 0.55).map(x => [x - 0.55, q.D - 0.45, 1.1, 0.45, 'S']) },
      sobe(q),
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 0, 'DEFR')).concat(menor(q, ja, 0.7, 0.5, troca(q, 0, 'DEFR'))) },
      { nome: 'mo', k: 'metate', c: ja => paredes(q, ja, 0.6, 0.4, troca(q, 1, 'DER'), 1) },
      { nome: 'mesa', mesa: 1, k: 'esteira-comer', x: { mole: 1 }, c: [0.95, 1.2, 1.4].flatMap(y => vira2(q, 2, seq(0, q.W - 0.75, 0.1)).map(x => [x, y, 0.75, 0.9, 'S'])).concat([0.95, 1.05, 1.2].flatMap(y => vira2(q, 2, seq(0, q.W - 0.75, 0.1)).map(x => [x, y, 0.75, 0.75, 'S']))) },
    ],
    nordico: q => (q.sub === 'jirau' ? [
      { nome: 'heroi', fogo: 1, k: 'fogo-comprido', c: [Math.min(q.jir, q.D - 1.69), q.jir].flatMap(y => (q.D < 3.09 ? [[1.0, 0.48], [0.8, 0.48]] : [[1.0, 0.55], [0.8, 0.55], [1.0, 0.5], [0.8, 0.48]]).flatMap(([w, d]) => desliza(q.u + 0.15, w / 2, Math.min(q.W - w / 2, q.u + 0.35)).map(x => [x - w / 2, y - d, w, d, 'S']))) }, // (long and near: a little to the far side of the door's line, or who stands in the doorway hid its near end from the eye — L-2904c; and off the feet of who sleeps on the benches opened by night: 1.69 m from the far wall, and narrower in a house of three metres, whose sill hid its near side — L-2929e)
      sobe(q),
      // (1.40 m, two bodies side by side when the board of the night opens it, and a hand's breadth and more off the fire: L-2929e)
      { nome: 'banco', k: 'banco-cama', c: [[q.W - 0.85, q.D - 1.4, 0.85, 1.4, 'W'], [0, q.D - 1.4, 0.85, 1.4, 'E']] },
      { nome: 'banco2', op: 1, k: 'banco-cama', c: [[0, q.D - 1.4, 0.85, 1.4, 'E'], [q.W - 0.85, q.D - 1.4, 0.85, 1.4, 'W']] },
      { nome: 'riscos', k: 'poste-entalhado', x: { h: q.viga }, c: ja => poste(q, ja, -1) },
      { nome: 'ganchos', k: 'poste-entalhado', x: { h: q.viga }, c: ja => poste(q, ja, 1) },
      // (between two benches the back wall is their floor by night — both open, the whole back of the room is the bed —, and there the jars go by the street: L-2929e)
      { nome: 'arca', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 1, ja.some(p => p.nome === 'banco2') ? 'RDE' : 'FRDE'), 1) },
    ] : [
      { nome: 'heroi', fogo: 1, k: 'fogo-comprido', c: [1.05, 0.95, 1.2, 1.3].flatMap(y => desliza(q.u, 0.35, q.W - 0.35).map(x => [x - 0.35, y, 0.7, 1.0, 'S'])) },
      sobe(q),
      { nome: 'banco', k: 'banco-cama', c: vira2(q, 0, [[0, 0.3, 0.6].map(y => [q.W - 0.85, q.D - 2.1 - y, 0.85, 2.1, 'W']), [0, 0.3, 0.6, 0.9, q.W - 2.1].map(x => [q.W - 2.1 - x, q.D - 0.85, 2.1, 0.85, 'S'])]).flat().concat([[0, q.D - 2.1, 0.85, 2.1, 'E']]) },
      { nome: 'riscos', k: 'poste-entalhado', x: { h: q.pe }, c: ja => poste(q, ja, -1) },
      { nome: 'ganchos', k: 'poste-entalhado', x: { h: q.pe }, c: ja => poste(q, ja, 1) },
      { nome: 'arca', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 1, 'FRED'), 1) },
    ]),
    classico: q => [
      q.sub === 'jirau' ? { nome: 'fogo', fogo: 1, k: 'lareira-baixa', c: desliza(q.u, 0.32, q.W - 0.32).map(x => [x - 0.35, q.jir - 0.55, 0.7, 0.55, 'S']) }
        : { nome: 'fogo', fogo: 1, k: 'forno-cupula', c: vira2(q, 1, ['D', 'E']).flatMap(s => [1.0, 0.95, 1.2, q.D - 1.9].map(y => (s === 'D' ? [q.W - 0.9, y, 0.9, 0.9, 'W'] : [0, y, 0.9, 0.9, 'E']))) },
      { nome: 'heroi', k: 'plataforma', c: [1.9, 1.7].flatMap(w => desliza(q.u + 0.3, w / 2, q.W - w / 2, 0.6).map(x => [x - w / 2, q.D - 0.95, w, 0.95, 'S'])) },
      sobe(q),
      { nome: 'jarros', k: 'jarros', x: { h: 0.85 }, c: ja => paredes(q, ja, 0.9, 0.5, troca(q, 0, 'EDFR')).concat(menor(q, ja, 0.7, 0.5, troca(q, 0, 'EDFR'))) },
      { nome: 'mesa', mesa: 1, k: 'esteira-comer', x: { mole: 1 }, c: [0.95, 1.1, 1.3].flatMap(y => vira2(q, 2, seq(cl(q.u - 0.45, 0, q.W - 0.9), q.W - 0.9, 0.15)).map(x => [x, y, 0.9, 0.9, 'S'])).concat(vira2(q, 2, seq(0, q.W - 0.75, 0.15)).map(x => [x, 0.95, 0.75, 0.75, 'S'])) },
    ],
  };
  In.QUADRO = Object.keys(RECEITA); // (the peoples it knows)
  // (along the back wall, w wide: over the middle of the people's piece h, then a little to either side of it, no more than m)
  const aoFundo = (q, h, w, d, m) => [...new Set([0, -0.1, 0.1, -0.2, 0.2, -0.3, 0.3].filter(k => Math.abs(k) <= m).map(k => r3(cl(h[0] + h[2] / 2 - w / 2 + k, 0, q.W - w))))].map(x => [x, q.D - d, w, d, 'S']);
  // the people's own wall, over its piece h: what hangs there and where — the Roman's under a loft by the brazier, at its side —
  const PAREDE = {
    romano: (q, h) => ['quadro-larario', q.sub === 'jirau' ? [[h[4] === 'W' ? q.W - 0.08 : 0, Math.max(0, h[1] - 0.15), 0.08, 0.9, h[4]]] : aoFundo(q, h, 1.1, 0.08, 0)],
    grego: (q, h) => ['regua-tacas', aoFundo(q, h, 1.4, 0.07, 0.3)], egipcio: (q, h) => ['nicho-bustos', aoFundo(q, h, 1.25, 0.08, 0.2)], classico: (q, h) => ['parede-maos', aoFundo(q, h, 1.8, 0.07, 0.1)],
  };
  // (does a way up at c stand before a window of a side wall?)
  const diantede = (c, q, vaos) => vaos.some(v => (v.f === 'E' ? c[0] < 0.3 : v.f === 'W' && c[0] + c[2] > q.W - 0.3) && Math.min(v.b, c[1] + c[3]) - Math.max(v.a, c[1]) > 0.02);
  // what the eye of the book sees of a thing (q.olho, the game's own lens, 58°, aimed 1.19 m high 3 m on), by rays to points of its face, P, against the boxes T: 0 to
  // 1 — whose own box is nothing in its way (eu). The proofs have their own account, ray by ray over the whole frame (qa/casa-olho.js): this one is for choosing
  const corta = (E, d, b, ate) => { let t0 = 1e-4, t1 = ate || 0.995; for (let k = 0; k < 3; k++) { if (Math.abs(d[k]) < 1e-9) { if (E[k] < b[k] || E[k] > b[k + 3]) return 0; continue; } let a = (b[k] - E[k]) / d[k], c = (b[k + 3] - E[k]) / d[k]; if (a > c) { const t = a; a = c; c = t; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) return 0; } return t0; };
  // (mira: the rays that fall in the frame, d, of n points in all)
  const mira = (q, P) => { const E = q.olho, out = []; for (const p of P) { const d = [p[0] - E[0], p[1] - E[1], p[2] - E[2]], z = d[1] * 0.9947 - d[2] * 0.1028; if (z < 0.05 || Math.abs(d[0]) > 0.985 * z || Math.abs(d[1] * 0.1028 + d[2] * 0.9947) > 0.554 * z) continue; out.push(d); } return { d: out, n: P.length }; };
  const ve = (q, T, P, eu) => { const E = q.olho, V = mira(q, P); let n = 0; for (const d of V.d) if (!T.some(o => (!eu || o.p !== eu) && corta(E, d, o.b) && (!o.partes || o.partes.some(b => corta(E, d, b))))) n++; return V.n ? n / V.n : 0; };
  const face = (c, z0, z1, n, m) => { n = n || 4; m = m || 3; const out = []; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const a = (i + 0.5) / n, z = z0 + (z1 - z0) * (j + 0.5) / m; out.push(c[4] === 'W' ? [c[0], c[1] + c[3] * a, z] : c[4] === 'E' ? [c[0] + c[2], c[1] + c[3] * a, z] : [c[0] + c[2] * a, c[1], z]); } return out; };
  const rosto = (p, n) => { n = n || 4; const c = p.c, h = p.it.h, out = []; for (let i = 0; i < n; i++) { const x = c[0] + c[2] * (i + 0.5) / n; for (const k of [0.3, 0.8]) out.push([x, c[1], h * k]); out.push([x, c[1] + c[3] / 2, h]); } return out; }; // (a piece on the floor: its side to the street, which is the eye's, and its top)
  // (the last word on a picture, and what goes up before it, asked of more: where the rays spread over all the eye sees of a box come to it — each row and each column of them a little off
  // the one before, for a ladder's rail is no wider than they stand apart, and in a plain grid it hid a whole column or none: 6 in a hundred where the judge said 9, L-2904y. The thirty points of a face, two thirds of them on
  // its side, said sixteen in a hundred too much of the north's long fire, which is nearly all top, and a picture of 55 was taken for one of 60: L-2904x)
  const raios = (q, b, nx, ny) => {
    const E = q.olho, out = [], meio = v => (0.5 + v * 0.618034) % 1; let a0 = 9, a1 = -9, u0 = 9, u1 = -9;
    for (let k = 0; k < 8; k++) { const x = b[k & 1 ? 3 : 0] - E[0], y = b[k & 2 ? 4 : 1] - E[1], z = b[k & 4 ? 5 : 2] - E[2], f = y * 0.9947 - z * 0.1028; if (f < 0.05) return out; const a = x / f, u = (y * 0.1028 + z * 0.9947) / f; a0 = Math.min(a0, a); a1 = Math.max(a1, a); u0 = Math.min(u0, u); u1 = Math.max(u1, u); }
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const a = a0 + (a1 - a0) * (i + meio(j)) / nx, u = u0 + (u1 - u0) * (j + meio(i)) / ny, d = [a, 0.9947 + 0.1028 * u, 0.9947 * u - 0.1028], t = corta(E, d, b, 99); if (t) out.push([E[0] + a * t, E[1] + d[1] * t, E[2] + d[2] * t]); }
    return out;
  };
  const solido = (p, z0, z1) => { const c = p.c || p; return [c[0], c[1], z0 || 0, c[0] + c[2], c[1] + c[3], z1 || p.it.h]; };
  // (the leaf of the street door, open 83° on its jamb, the near or the far one, hung in the wall's middle)
  const folhaDe = (q, f) => { const s = f === 'perto' ? 1 : -1, x0 = q.u - s * q.dw / 2, out = []; for (let k = 0; k < 6; k++) { const a = x0 + s * q.dw * 0.1219 * k / 6, b = x0 + s * q.dw * 0.1219 * (k + 1) / 6; out.push({ p: null, b: [Math.min(a, b) - 0.02, -q.fora / 2 + q.dw * 0.9925 * k / 6, 0, Math.max(a, b) + 0.02, -q.fora / 2 + q.dw * 0.9925 * (k + 1) / 6, 2.0] }); } return out; };
  const NIVEIS = { romano: 2, egipcio: 2 }; // (the second try: the Roman's, a bench to eat on where the table by the wall does not go; the Nile's, the small mat — L-2904w)
  // the tries, in order, till one holds — tudo: the whole recipe, the pieces that may be left out (op) too; justo: each in the corners and snug beside
  // the others only, else all along the walls, and a smaller chest, fewer jars where those do not go (menor); mesa: the mat of the meal laid last, after
  // the walls, or right after the way up; largo: the places a piece takes before the one laid before it is moved; teto, cada: the pieces asked of the
  // engine in all, and for each way up. Past the last one the house has no such picture
  const TENTATIVAS = [{ tudo: 1, justo: 1, mesa: 1, largo: 3, teto: 110, cada: 40 }, { tudo: 1, justo: 1, mesa: 0, largo: 3, teto: 110, cada: 40 }, { tudo: 0, justo: 1, mesa: 1, largo: 3, teto: 110, cada: 40 }, { tudo: 0, justo: 0, mesa: 1, largo: 4, teto: 260, cada: 130 }, { tudo: 0, justo: 0, mesa: 0, largo: 4, teto: 400, cada: 200 }, { tudo: 0, justo: 0, mesa: 0, largo: 99, teto: 2400, cada: 2400 }];

  // (the orders the mats fill a floor in: the side of a mat — 0 its left, 1 its back, 2 its right, 3 its front, 4 how wide it lies —, and
  // whether the least or the most comes first)
  // (how far a mat lies from any fire: by the engine's own measure — five centimetres from a closed stove — a head lay at the mouth of the Roman's in 11 houses of 20: L-2929g. Nearer, never less than the second,
  // only where a place is lost for it: o.perto)
  const LONGE = 0.3, PERTO = 0.2;
  const ORDENS = [[1, 1, 2, -1], [1, 1, 0, 1], [2, -1, 1, 1], [0, 1, 1, 1], [4, 1, 1, 1, 2, -1], [4, -1, 1, 1, 2, -1], [3, -1, 0, 1], [0, 1, 3, -1]]; // (side, least or most; side, …)

  Object.assign(KIT, {
    // (a picture of the floor to go back to: the pieces, the places they took from each other, the flights, the zones)
    _foto() { return { n: this.items.length, drops: this.items.map(it => (it.drop ? it.drop.slice() : null)), st: this.stairs.length, z: this.zones.length, w: this.walls.length, h: this.holes.length }; },
    // (_st: the cells of the storeys with nothing on them, which the engine keeps by how many flights and walls there are, not by where: with the flight tried at another place it asked the walk of
    // the last one's — a good place refused, a bad one taken, and the house then had no way to its bedroom: L-2921)
    _volta(f) { if (this.stairs.length !== f.st) this._st = {}; this.items.length = f.n; this.items.forEach((it, q) => { it.drop = f.drops[q]; }); this.stairs.length = f.st; this.zones.length = f.z; this._fecha(); this._ver = (this._ver || 0) + 1; },
    // (the benches of a northern house whose board of the night is no longer there: shut, and who lies on one lies along it)
    _fecha() { for (const it of this.items) if (it.abre && !this.items.some(t => t.banco === it)) { it.abre = 0; it.places = Math.floor(Math.max(it.w, it.d) / IT[it.kind].comprido + 1e-6); } },
    // (and opened: a board as high as the bench is drawn up to its front, where the floor before it is free by night, and they lie across the two, the head at the wall — L-2929e —, till quer more
    // sleep: the boards laid)
    _abre(lv, room, quer, perto) {
      const out = [], r = this.rooms[room].r, folga = perto ? PERTO : LONGE, B = this._bancos(lv, room); let n = 0;
      for (const it of B) {
        if (n >= quer) break; if (it.abre) continue;
        const [fu, fv] = it.face, k = Math.floor((fu ? it.r[3] - it.r[1] : it.r[2] - it.r[0]) / IT[it.kind].per + 1e-6), mais = k - (it.places || 0); if (mais <= 0) continue;
        // (two that face each other share the floor between them, half each, while a body still lies on bench and board: the feet of the ones by the feet of the others)
        const op = B.find(b => b.face[0] === -fu && b.face[1] === -fv), vao = op ? (fu ? Math.max(it.r[0], op.r[0]) - Math.min(it.r[2], op.r[2]) : Math.max(it.r[1], op.r[1]) - Math.min(it.r[3], op.r[3])) : 9, meio = Math.floor(vao * 50 + 1e-6) / 100;
        for (const d of [meio >= 0.76 ? Math.min(0.8, meio) : 0.8]) { // (0.80: with the bench a body's length, and beside it the 1.75 m of one mat more in the houses of 3.40)
          const c = fu ? [fu > 0 ? it.r[2] : it.r[0] - d, it.r[1], fu > 0 ? it.r[2] + d : it.r[0], it.r[3]] : [it.r[0], fv > 0 ? it.r[3] : it.r[1] - d, it.r[2], fv > 0 ? it.r[3] + d : it.r[1]];
          if (c[0] < r[0] - 1e-3 || c[1] < r[1] - 1e-3 || c[2] > r[2] + 1e-3 || c[3] > r[3] + 1e-3) continue;
          if (this.items.some(o => { if (o === it || o.lv !== lv || o.niche || o.mole || IT[o.kind].piso) return false; const g = IT[o.kind].fire ? Math.max(In.fireGap(o.kind), folga) : 0; return over(c, [o.r[0] - g, o.r[1] - g, o.r[2] + g, o.r[3] + g], 0.002); })) continue;
          if (this.stairs.some(e => e.kind !== 'degraus' && ((e.lv0 === lv && over(c, e.r)) || (e.lv1 === lv && e.hole && over(c, e.hole))))) continue;
          if (this.doors.some(q => { const w = this.walls[q.wall]; if (w.lv !== lv) return false; const p = this.ptOn(q.wall, q.at), hz = Math.abs(w.a[1] - w.b[1]) < 1e-6, e = w.t / 2 + 0.3; return over(c, hz ? [p[0] - q.w / 2, p[1] - e, p[0] + q.w / 2, p[1] + e] : [p[0] - e, p[1] - q.w / 2, p[0] + e, p[1] + q.w / 2]); })) continue;
          const t = this.item('tabua-noite', lv, room, c, fu, fv, { noite: 1, places: 0, banco: it, cabem: k, mais }); if (!t) continue; it.abre = d; it.places = k; n += mais; out.push(t); break;
        }
      }
      if (out.length) this._ver = (this._ver || 0) + 1; return out;
    },
    _bancos(lv, room) { return this.items.filter(b => b.kind === 'banco-cama' && b.casa && b.lv === lv && b.room === room); },
    // (the night of one room: the benches opened, all but the floor the couples' wide mats ask; the mats; and the benches that can still open. Or — so 0 — with the benches shut, the floor before them for the mats)
    _deita(lv, room, o) {
      const L = []; let n = 0; const soma = it => { n += it.banco ? it.mais : IT[it.kind].places; L.push(it); }, abre = q => { if (o.abre !== 0) this._abre(lv, room, q, o.perto).forEach(soma); };
      abre(o.lugares - 2 * (o.casais || 0)); this.noite(lv, room, Object.assign({}, o, { lugares: o.lugares - n })).forEach(soma); abre(o.lugares - n); return { L, n };
    },

    // (a picture laid, to come back to when the other side shows no more)
    _guarda(nota, v) { return { nota, v, itens: this.items.slice(), drops: this.items.map(it => (it.drop ? it.drop.slice() : null)), st: this.stairs.slice(), z: this.zones.slice(), folha: this.doors[this.entrance.door].hinge }; },
    _repoe(g) { this.items.splice(0, Infinity, ...g.itens); g.itens.forEach((it, k) => { it.drop = g.drops[k]; }); this.stairs.splice(0, Infinity, ...g.st); this._st = {}; this.zones.splice(0, Infinity, ...g.z); this.doors[this.entrance.door].hinge = g.folha; this._ver = (this._ver || 0) + 1; },

    // the frame a picture is reckoned in, in the room r of a storey: which side is the far one (flip: the mirror), where the loft begins, the beam the posts
    // carry, the eye that judges it (§2.1: 0.95 m behind who stops in the doorway, 0.60 m to the far side, 1.50 m high)
    _conta(povo, subida, o, lv, r) {
      const e = this.entrance, L0 = this.lvl(lv), W = r3(r[2] - r[0]), D = r3(r[3] - r[1]), u0 = r3(e.u - r[0]), flip = u0 > W / 2 + 1e-6, alto = (L0 && L0.h) || 2.4;
      const q = { povo: RECEITA[povo] ? povo : 'classico', W, D, u: flip ? r3(W - u0) : u0, dw: e.w, sub: SOBE[subida] ? subida : 'terreo', varia: o.varia | 0, jir: o.jir !== undefined ? o.jir : In.jirauDe(D), pe: alto, fora: r3(e.v - r[3]), flip, riscas: {} };
      // (a piece, the i-th of its recipe, stands a hair to the far side of its place, or off the far wall, each its own — a fifth of a millimetre and up —: the engine
      // asks its distances in whole centimetres, and one that is just so many fell to one side of the line in a house and to the other in its mirror: two in 150 were not each other's)
      q.can = (c, i) => { const k = !c[2] ? 0 : (0.0002 + 0.00007 * (i || 0)) * (c[0] + c[2] > W - 0.001 ? -1 : 1), a = c[0] + k, x = flip ? W - a - c[2] : a; return [r[0] + x, r[3] - c[1] - c[3], r[0] + x + c[2], r[3] - c[1]]; }; q.olha = f => FACE[flip ? ESPELHO[f] : f];
      q.viga = q.sub === 'jirau' ? r3(Math.min(this.headOver(lv, q.can([0, q.jir + 0.01, W, 0.1])), alto)) : alto; // (the underside of the loft's front beam)
      q.olho = [r3(q.u + 0.6), r3(-q.fora - 0.95), 1.5]; return q;
    },
    // (the windows on the walls of a room, in the picture's measures: the way the wall faces, from where to where along it, the sill)
    _vaos(q, lv, r) {
      const out = []; for (const h of this.holes) { const w = this.walls[h.wall]; if (h.kind !== 'janela' || w.lv !== lv) continue; const p = this.ptOn(h.wall, h.at), hz = Math.abs(w.a[1] - w.b[1]) < 1e-6, c = hz ? w.a[1] : w.a[0], m = w.t / 2 + 0.06;
        const f = hz ? (Math.abs(c - r[1]) < m ? 'S' : Math.abs(c - r[3]) < m ? 'N' : '') : Math.abs(c - r[0]) < m ? 'E' : Math.abs(c - r[2]) < m ? 'W' : ''; if (!f) continue;
        const s = hz ? (q.flip ? r[2] - p[0] : p[0] - r[0]) : r[3] - p[1]; out.push({ f: q.flip ? ESPELHO[f] : f, a: s - h.w / 2, b: s + h.w / 2, sill: h.sill }); }
      return out;
    },

    janelas(povo, subida, o) {
      o = o || {}; const lv = o.lv || 0, L0 = this.lvl(lv), O = o.paredes || this.outer; if (!L0 || !O || !this.entrance) return [];
      const q = this._conta(povo, subida, o, lv, o.area || L0.area), A = ABRE[q.povo], [w, h, sill] = A.vao, J = q.sub === 'jirau', l = subidaDe(q), out = [], cega = o.cega || (k => In.HOME.cega(this, k));
      // (a wall of the picture — F the back, R the street's, E the near one, D the far one — opened at s along it; never a party wall, nor one with an annex against it)
      const abre = (f, s, w, h, sill) => { const k = { F: 'fundo', R: 'frente', E: q.flip ? 'direita' : 'esquerda', D: q.flip ? 'esquerda' : 'direita' }[f], id = O[k]; if (id === undefined || cega(k)) return 0;
        const ho = this.window(id, this.atOf(id, q.can(f === 'F' ? [s, q.D, 0, 0] : f === 'R' ? [s, 0, 0, 0] : [f === 'E' ? 0 : q.W, s, 0, 0])), w, h, sill); if (!ho) return 0; out.push(ho); return 1; };
      // over the people's piece, by the ceiling — no lower, where the people's wall and the sign hang; under a loft, none —
      const F = this.walls[O.fundo]; if (A.alta && !J && F && F.h - 0.25 - A.alta[1] >= 0.3 - 1e-9) { const c = RECEITA[q.povo](q, 0).find(t => t.nome === 'heroi').c[0], m = 0.3 + A.alta[0] / 2; abre('F', cl(c[0] + c[2] / 2, m, q.W - m), A.alta[0], 1, A.alta[1]); }
      // on the street, on the far side of the door
      { const a = q.u + q.dw / 2 + 0.35, b = q.W - 0.3; if (b - a >= 0.45) abre('R', (a + b) / 2, Math.min(w, b - a), h, sill); }
      // at a side: the wall nothing goes up by, at half its depth — under the loft, where there is one: its ladder stands before it —, the other one too where the
      // people opens both and nothing goes up by it. The first of them blind: the street's end of the other, before the foot of what goes up
      let n = 0; for (const f of l === 'D' && !J && !A.rua ? ['E', 'D'] : ['D', 'E']) { if (n && !A.dois) break; if ((f !== l || J) && !(A.rua && l)) n += abre(f, J ? (q.jir + q.D) / 2 : q.D / 2, w, h, sill); else if (!n) n += abre(f, 0.32 + w / 2, w, h, sill); }
      return out;
    },

    quadro(povo, subida, o) {
      o = o || {}; const lv = o.lv || 0, room = o.room !== undefined ? o.room : (this.rooms.find(m => m.lv === lv) || {}).id, R = this.rooms[room]; if (!R || R.circ || !this.entrance) return null;
      const q = this._conta(povo, subida, o, lv, R.r), sua = o.receita, faz = sua ? (q, n) => sua(q, n, sobe(q)) : RECEITA[q.povo], vaos = this._vaos(q, lv, R.r), l = subidaDe(q), lados = l ? [l, l === 'E' ? 'D' : 'E'].concat(q.sub === 'jirau' ? ['M'] : []) : [''], era = this.umAnel, f0 = this._foto(); this.naoCabe = ''; this._longe = -1; this._nua = new Map();
      this.umAnel = q.flip ? 2 : 1; let melhor = null, sabe = 0; // (the walk from the street, and the body's places, asked as of the plan made — walks, bodyFits —; 2: in the mirror)
      q.parede = o.parede;
      fora: for (let nivel = 0; nivel < (sua ? 1 : NIVEIS[q.povo] || 1); nivel++) for (const [vez, t] of TENTATIVAS.entries()) {
        q.justo = t.justo; const T = faz(q, nivel).filter(p => !o.sem || !o.sem.includes(p.nome)), mm = T.findIndex(p => p.mesa); if (mm < 0 ? t.mesa === 0 && (t.tudo || t.largo < 99) : false) continue; if (!t.tudo && t.justo && !T.some(p => p.op)) continue; // (the same try as one before it)
        if (!t.mesa && mm > 0) T.splice(T.findIndex(p => p.subida) + 1, 0, T.splice(mm, 1)[0]);
        // (by the side the door says, and — where from there the eye loses the people's piece or the sign, a window stands behind what goes up, or fewer than asked sleep in
        // the room (o.lugares) — by the other, then with the Nile's trunk and the people's piece at their other places, by the side that showed more: the picture that has the most of it all)
        let bom = null; const tenta = (T, s) => {
          const Q = this._poe(q, T, t, s, vaos, lv, room, o); if (!Q) return null; Q.nivel = nivel; Q.vez = vez; const nota = this._assina(q, Q, vaos), sono = o.lugares ? Math.max(0, o.lugares - this._dormem(lv, room, o)) : 0, n = Q.falta.length, v = Q.visto - 0.06 * sono;
          if (v >= 1 && (!bom || n <= bom.n)) return nota; if (!bom || v - 0.1 * n > bom.v + (s === bom.s ? 0.01 : 0.05)) { bom = this._guarda(nota, v - 0.1 * n); bom.n = n; // (the other side only for clearly more; and never a piece less for a hand's breadth more of the sign: a house by the Nile lost its trunk so)
            bom.s = s; bom.sono = sono; bom.falha = Q.falha + Q.perde; bom.he = Q.postos.find(p => p.nome === 'heroi').c; } this._volta(f0); return null;
        };
        for (const s of lados) { const nota = tenta(T, s); if (nota) return (this.quadroFeito = nota); }
        if (!bom && !sabe) { sabe = 1; if (this._semSubida(q, faz, lv, room, o)) { this.naoCabe = 'subida'; break fora; } }
        if (bom) {
          const { s, he: ja } = bom, so = (nome, c) => T.map(p => (p.nome === nome ? Object.assign({}, p, { c }) : p)), tr = T.find(p => p.nome === 'tronco');
          // (fewer asleep on the floor than asked, in a house of one room: a piece by the walls farther along them, where the floor it leaves is in one piece — the moves that gave a
          // mat more in the sweep of the doors, L-2904h —, before the rest)
          const cama = !bom.sono ? [] : [['arca', 9], ['arca', 2], ['banco', 8], ['jarros', 2], ['fogo', 3]].map(([n, k]) => { const p = T.find(p => p.nome === n); return p && so(n, typeof p.c === 'function' ? ja => p.c(ja).slice(k) : p.c.slice(k)); }).filter(Boolean);
          for (const U of cama.concat(tr ? [1, 2].map(k => so('tronco', ja => tr.c(ja).slice(k))) : [], T.find(p => p.nome === 'heroi').c.slice(0, 8).filter(c => c !== ja).map(c => so('heroi', [c])))) { const nota = tenta(U, s); if (nota) return (this.quadroFeito = nota); }
          // (where what goes up stands before a window, or across the people's piece, or the eye loses that piece or the sign, the picture waits for what a looser try gives — a chest a hand shorter, by the side the door says: L-2904u)
          if (bom.falha) { if (!melhor || bom.v > melhor.v + 0.05) melhor = bom; continue; }
          this._repoe(bom); return (this.quadroFeito = bom.nota);
        }
      }
      if (melhor) { this._repoe(melhor); return (this.quadroFeito = melhor.nota); }
      this.umAnel = era; return null; // (P.naoCabe: the piece none of whose places would do — the recipe says it)
    },
    // (does the way up go in beside the first piece at none of the places of either? Then no picture goes in, whatever else is left out: asked once, when the first try held nothing (D-1519)
    _semSubida(q, faz, lv, room, o) {
      const era = q.justo; q.justo = 0; const T = faz(q, 0), p = T[0], c0 = (T.find(p => p.subida) || { c: [] }).c, i = T.findIndex(p => p.subida); q.justo = era; if (!c0.length || typeof p.c === 'function' || p.op) return false;
      for (const c of p.c) {
        const rr = q.can(c, 0), F = this.floorOf(lv); if (c[0] < -1e-6 || c[1] < -1e-6 || c[0] + c[2] > q.W + 1e-6 || c[1] + c[3] > q.D + 1e-6 || F.solid.some(it => over(rr, it.r, FIO)) || F.zones.some(z => over(rr, z, FIO))) continue;
        const f = this._foto(), [fu, fv] = q.olha(c[4]); if (!this.at(p.k, lv, room, rr, fu, fv, Object.assign({ casa: 1 }, p.x || {}))) continue;
        const f1 = this._foto(), sim = c0.some(k => { if (!this._sobe(k, q.can(k, i), q.sub, lv, o)) return false; this._volta(f1); return true; }); this._volta(f); if (sim) return false;
      }
      return true;
    },
    // (how many sleep in a room as it is laid: the beds of its pieces, and the mats its floor takes — opened and folded again)
    _dormem(lv, room, o) {
      const n0 = this.items.length, fixas = this.items.reduce((a, it) => a + (it.lv === lv && it.room === room && !it.noite ? (it.places !== undefined ? it.places : IT[it.kind].places || 0) : 0), 0); let n = fixas;
      for (const perto of [0, 1]) for (const abre of this._bancos(lv, room).length ? [1, 0] : [0]) { if (n >= o.lugares && (perto || !abre)) break; n = Math.max(n, fixas + this._deita(lv, room, { casais: o.casais, lugares: Math.max(0, o.lugares - fixas), perto, abre }).n); this.items.length = n0; this._fecha(); this._ver = (this._ver || 0) + 1; }
      return n;
    },
    // the pieces of a try, one after the other, each at the first place that takes it, the way up by the side s; where they stand, or null
    _poe(q, T, t, s, vaos, lv, room, o) {
      const { W, D } = q, f0 = this._foto(), postos = []; let passos = 0, pedidos = 0, teto = t.teto; const diante = c => (diantede(c, q, vaos) ? 1 : 0);
      // (a place the way up does not take in the bare room — the cellar's hatch lies at its foot — it takes with no piece laid: asked of it once a picture, _nua; and in the last of the tries, which looks at
      // everything, a piece laid before the way up that leaves it no place at all is not looked past. The picture is the same; the search went on through every place of what comes before the way up, a third
      // of a second for one hatch and a second and a half for a tall house with a cellar: D-1519)
      const iS = T.findIndex(p => p.subida), chave = c => c.join(), sobem = iS < 0 ? [] : T[iS].c.filter(c => lado(c, q) === s), viva = c => this._nua.get(chave(c)) !== false, semSubida = () => sobem.length > 0 && !sobem.some(viva); if (semSubida()) return null;
      const nua = c => { if (this._nua.has(chave(c))) return; const f = this._foto(), I = this.items; this.items = I.slice(0, f0.n); this._ver = (this._ver || 0) + 1; const st = this._sobe(c, q.can(c, iS), q.sub, lv, o); this._nua.set(chave(c), !!st); this.items = I; this._volta(f); };
      const aindaSobe = i => t.largo < 99 || i > iS || !sobem.length || sobem.some(c => { if (!viva(c)) return false; const f = this._foto(); if (!this._sobe(c, q.can(c, iS), q.sub, lv, o)) { nua(c); return false; } this._volta(f); return true; });
      const vai = i => {
        passos++; if (pedidos > teto) return false; if (i === T.length) return this._peLivre(lv); const p = T[i]; if (i > this._longe) { this._longe = i; this.naoCabe = p.nome || 'subida'; }
        if (p.subida) {
          if (!p.c.length) return vai(i + 1);
          // (first where it stands neither before a window nor across the people's piece: farther from the wall or nearer the street, by the same side)
          const he = postos.find(k => k.nome === 'heroi'), mau = c => diante(c) + (he && risca(q, c, this._sobeA(lv, o), he) > RISCO ? 1 : 0);
          for (const [, c] of p.c.filter(c => lado(c, q) === s).map(c => [mau(c), c]).sort((a, b) => a[0] - b[0])) { if (!viva(c)) continue; const f = this._foto(); if (!this._sobe(c, q.can(c, i), q.sub, lv, o)) { nua(c); continue; } postos.push({ nome: 'subida', c }); const t0 = teto; teto = Math.min(t0, pedidos + t.cada); if (vai(i + 1)) return true; teto = t0; postos.pop(); this._volta(f); }
          if (semSubida()) teto = -1; return false;
        }
        // (its places in order, those where it would stand between the eye and the people's piece the last — depois —: a chest by the street hid the lower half of the brazier
        // behind it. Asked only of a place with the floor for it: most have not)
        let vez = 0; const C = typeof p.c === 'function' ? p.c(postos) : p.c, depois = [], he = postos.find(k => k.nome === 'heroi'), hp = (p.x && p.x.h) || IT[p.k].h || 0, E = q.olho, V = he && hp > 0.3 ? he.raios || (he.raios = mira(q, rosto(he))) : null;
        const tapa = c => { const b = [c[0], c[1], 0, c[0] + c[2], c[1] + c[3], hp]; let n = 0; for (const d of V.d) if (!corta(E, d, b)) n++; return n / V.n < 0.8; };
        for (let k = 0; k < C.length + depois.length; k++) {
          const c = k < C.length ? C[k] : depois[k - C.length], rr = q.can(c, i); if (c[0] < -1e-6 || c[1] < -1e-6 || c[0] + c[2] > W + 1e-6 || c[1] + c[3] > D + 1e-6) continue;
          if (p.fogo && q.sub === 'jirau' && c[1] + c[3] > q.jir + 0.01) continue; // (no fire under a loft)
          const F = this.floorOf(lv); if (F.solid.some(it => over(rr, it.r, FIO)) || F.mats.some(it => over(rr, it.r, FIO)) || F.zones.some(z => over(rr, z, FIO))) continue;
          if (V && k < C.length && tapa(c)) { depois.push(c); continue; }
          if (++pedidos > teto) return false; const f = this._foto(); const [fu, fv] = q.olha(c[4]); const mais = c[5] || {}; const hand = mais.hand ? (q.flip ? -mais.hand : mais.hand) : undefined;
          const x = Object.assign({ casa: 1 }, p.x || {}, hand ? { hand } : {}); if (IT[p.k].per) x.places = Math.floor((fu ? rr[3] - rr[1] : rr[2] - rr[0]) / (IT[p.k].comprido || IT[p.k].per) + 1e-6);
          const it = this.at(p.k, lv, room, rr, fu, fv, x); if (!it) continue;
          postos.push({ nome: p.nome, c, it }); if (aindaSobe(i) && vai(i + 1)) return true; postos.pop(); this._volta(f); if (++vez >= t.largo && i > 0) break;
        }
        return p.op && !t.tudo ? vai(i + 1) : false;
      };
      if (!vai(0)) { this._volta(f0); return null; }
      return { lv, room, postos, passos, pedidos, falta: T.filter(p => !p.subida && !postos.some(q => q.nome === p.nome)).map(p => p.nome) };
    },
    // the way up of a picture at rr, on the storey lv: its foot free, its top on the storey over it (o.lv1), as any recipe's ladder is asked (In.HOME.ladderAt)
    _sobe(c, rr, sub, lv, o) {
      const F = this.floorOf(lv); if (c[0] < -1e-6 || c[1] < -1e-6 || F.solid.some(it => over(rr, it.r, FIO)) || F.mats.some(it => over(rr, it.r, FIO))) return null;
      const cu = (rr[0] + rr[2]) / 2, foot = [cu - 0.4, rr[3], cu + 0.4, rr[3] + 0.8]; if (F.solid.some(it => over(foot, it.r, FIO))) return null;
      const lv1 = o.lv1 !== undefined ? o.lv1 : lv + 1; const frente = sub === 'jirau';
      const st = In.HOME.ladderAt(this, lv, lv1, [{ r: rr, du: 0, dv: -1, hole: frente ? null : rr }], o.topo || null, sub === 'lanco' ? 'escada' : 'escada-de-mao'); if (!st) return null;
      // (and the pieces laid before it keep the places a body stands at, as every piece put is asked — P.put: the stove the flight stood by had its cook's place taken, and only the plan made said so)
      this._ver = (this._ver || 0) + 1; if (this.walks(lv) && this.bodyFits(lv, { r: rr }) && this.footFits(lv, st)) return st; this.stairs.pop(); this._st = {}; this._ver++; return null;
    },
    // (nothing laid after it in the place of who goes up: P.footFits, on the storey as it now stands)
    _peLivre(lv) { const st = this.stairs.find(k => k.lv0 === lv && k.kind !== 'degraus'); if (!st) return true; const w = this._walk; if (!w || w.lv !== lv || w.ver !== this._ver) this.walks(lv); return this.footFits(lv, st); },
    // what hangs on the walls of a picture — the people's own wall over its piece, the sign of the trade —, the side the street door's leaf hangs on, the
    // corner the mats are rolled up in; then the account of it all, for the drawing (plan.quadro), and what of it the eye sees (Q.visto: 1, all it should)
    _assina(q, Q, vaos) {
      const { lv, room, postos } = Q, { W, D, can, olha } = q, he = postos.find(p => p.nome === 'heroi'), h = he.c, sobe = postos.find(p => p.nome === 'subida'); const rolos = this._rolos(q, Q), T0 = this._tapam(q, Q, lv); let T = T0.concat(folhaDe(q, 'perto'));
      const livre = (k, c, y, a, alto) => { const [fu, fv] = olha(c[4]); return this._livre(k, lv, can(c), fu, fv, y, a, alto); }, pende = (k, c, L, x) => { const [fu, fv] = olha(c[4]); return this.item(k, lv, room, can(c), fu, fv, Object.assign({ niche: 1, y: L.y, h: L.h, casa: 1 }, x || {})); };
      // the sign, §2.1: before the eye, on the wall over against the door — on the far side of the people's own wall (P) first, as wide as goes —; in the north
      // from the loft: under its beam where a head passes below it, and under a low one — the north's own houses, their eaves at 2.20 — on its guard, over the beam (hung at
      // the height of a face over the way to the bench, whoever passed went through it: L-2904v); else at any depth of the far wall; on the near one, behind who comes in,
      // last of all: in 87 doors of 449 it hung there (L-2904d)
      const sinalDe = P => {
        let m = null; const E = q.olho, largo = (c, L) => { if (c[4] === 'S') return 1; const f0 = c[1] - E[1], x = c[4] === 'W' ? c[0] : c[0] + c[2]; return Math.min(1, Math.abs(x - E[0]) * (1 - f0 / (f0 + c[3])) / L.h / 0.7); }; // (on a side wall, how broad it looks beside its height, seen edge on: under seven tenths, the less of a sign — L-2929l)
        const tenta = (c, peso, y, a, alto) => { const L = livre('parede-oficio', c, y, a, alto); if (!L) return false; const n = ve(q, T, face(c, L.y, L.y + L.h)) * peso * largo(c, L); if (!m || n > m.n + 1e-9) m = { c, L, n }; return n >= 0.9 * peso; };
        if (q.sub === 'jirau' && q.povo === 'nordico') { const J = this.levels.find(l => l.kind === 'jirau'), leito = J ? r3(J.y - this.lvl(lv).y) : 0, baixo = q.viga - 0.4 < CABECA - 1e-6;
          for (const x of seq(W - 0.95, h[0] + h[2] + 0.2, -0.1)) if (baixo ? tenta([x, q.jir - 0.11, 0.9, 0.08, 'S'], 1, r3(leito + 0.02), 0.55, leito + 0.9) : tenta([x, q.jir - 0.08, 0.9, 0.08, 'S'], 1, r3(q.viga - 0.4), 0.4)) return m; }
        const cheio = (P && P[4] === 'S' ? [P] : []).concat(postos.filter(p => p.it && p.c[1] + p.c[3] > D - 0.06 && (p.nome === 'altar' || p.it.h > 1)).map(p => p.c)).map(c => [c[0] - 0.05, c[0] + c[2] + 0.05]).sort((a, b) => a[0] - b[0]);
        const L = []; let a = 0.05; for (const [x0, x1] of cheio.concat([[W - 0.05, 99]])) { if (x0 - a >= 0.55 - 1e-6) L.push([a, x0]); a = Math.max(a, x1); }
        for (const [x0, x1] of L.reverse().filter(([x0, x1]) => x1 - x0 >= 0.8 - 1e-6)) for (const w of [...new Set([1.1, 1.0, 0.9, 0.8].map(w => r3(Math.min(w, x1 - x0))))]) for (const x of [r3((x0 + x1 - w) / 2), r3(x1 - w), x0, ...seq(r3(x1 - w - 0.1), x0, -0.1)]) if (tenta([x, D - 0.08, w, 0.08, 'S'], 1)) return m;
        if (m && m.n >= 0.6) return m;
        // (a narrow one there before one on a side wall, seen edge on behind what goes up: 0.55 to 0.75 m wide and not so high, or it would be a post — L-2929l)
        for (const [x0, x1] of L) for (const w of [...new Set([0.75, 0.65, 0.55].map(w => r3(Math.min(w, x1 - x0))))]) for (const x of [r3((x0 + x1 - w) / 2), r3(x1 - w), x0]) if (tenta([x, D - 0.08, w, 0.08, 'S'], 0.95, undefined, r3(Math.min(1, w / 0.72)))) return m;
        if (m && m.n >= 0.57) return m;
        for (const [x, f, peso] of [[W - 0.08, 'W', 0.8], [0, 'E', 0.3]]) { for (const w of [1.0, 0.9, 0.8]) for (const y of seq(r3(D - w - 0.05), 0.5, -0.1)) if (tenta([x, y, 0.08, w, f], peso)) return m; if (m && m.n >= 0.4) return m; }
        return m;
      };
      const pq = q.parede === undefined ? PAREDE[q.povo] : q.parede, [kp, C] = pq ? pq(q, h) : ['', []]; let a = null;
      for (const c of C) { const L = livre(kp, c); if (!L) continue; const s = sinalDe(c), n = s ? s.n : 0; if (!a || n > a.n + 0.1) a = { c, L, s, n }; if (n >= 0.75) break; }
      if (!a) { const s = sinalDe(null); a = { c: null, s, n: s ? s.n : 0 }; }
      const parede = a.c ? pende(kp, a.c, a.L, kp === 'quadro-larario' ? { frente: h[4] === 'S' ? h[3] : h[2] } : null) : null, sinal = a.s ? pende('parede-oficio', a.s.c, a.s.L) : null;
      // (one prays before the house's spirits, where the body stands: else that place is no place, and the painting hangs there all the same)
      if (parede && this.spotsOf(parede).length && !(this.walks(lv) && this.bodyFits(lv, parede))) { parede.drop = [0]; this._ver++; }
      const falta = Q.falta.concat(kp && !parede ? ['parede'] : [], sinal ? [] : ['sinal']);
      // the street door's leaf on the jamb where, open, it hides the least — of the people's piece first, then of the sign —: the near one, folded into the dark corner out of
      // the way of who comes in (on the other it stood across nine ways in ten into the room), unless the far one hides clearly less. It was a coin's (P.door): D-1496
      const R = raios(q, solido(he), 18, 8), S = a.s ? raios(q, solido(a.s.c, a.s.L.y, a.s.L.y + a.s.L.h), 12, 8) : null, visto = f => { T = T0.concat(folhaDe(q, f)); return [ve(q, T, R, he), S ? ve(q, T, S) : 0]; }; let v = visto('perto'), folha = 'perto'; if (2 * v[0] + v[1] < 2.7) { const l = visto('longe'); if (2 * l[0] + l[1] > 2 * v[0] + v[1] + 0.1) { v = l; folha = 'longe'; } }
      const d = this.doors[this.entrance.door], r = this.rooms[room].r, xa = this.ptOn(d.wall, d.at - d.w / 2)[0] - r[0], esq = (q.flip ? W - xa : xa) < q.u; d.hinge = esq === (folha === 'perto') ? 'a' : 'b';
      const cruza = sobe ? risca(q, sobe.c, this._sobeA(lv), he) : 0;
      Q.falha = (sobe && diantede(sobe.c, q, vaos) ? 1 : 0) + (cruza > RISCO ? 1 : 0); // (what goes up before a window, across the people's piece, or both)
      Q.perde = (v[0] < 0.615 ? 1 : 0) + (v[1] < 0.5 ? 1 : 0); Q.quanto = (v[0] < 0.615 ? 1.5 - v[0] : 0) + (v[1] < 0.5 ? 1 - v[1] : 0); // (0.60 is the law of the people's piece; this account says at most one and a half in a hundred more than the judge)
      Q.visto = (Math.min(1, v[0] / 0.66) + Math.min(1, v[1] / 0.75)) / 2 - 0.3 * Q.perde - 0.2 * Q.falha - (kp && !parede ? 0.3 : 0);
      // (perde: how much of the law of the eye it does not keep, and quanto, how far from it, for who chooses between two houses — the hatch of a cellar: L-2929d —; fundo: the wall over against the door, which is the picture's whole: nothing the
      // house is decorated with hangs there, a banner or a torch goes to a side wall: L-2929f)
      return { povo: q.povo, subida: q.sub, heroi: he.it, nivel: Q.nivel, vez: Q.vez, perde: Q.perde, quanto: Q.quanto, fundo: { r: can([0, D - 0.12, W, 0.12]), face: olha('S'), y: 0.4, y1: r3(q.sub === 'jirau' ? Math.min(q.viga, q.pe) : q.pe) }, falta, espelho: q.flip ? 1 : 0, passos: Q.passos, lv, room, rolos, sinal, parede, folha, postos: Object.fromEntries(postos.filter(p => p.it).map(p => [p.nome, p.it])) };
    },
    // (what stands between the eye and the walls of a picture, in boxes [x0, y0, z0, x1, y1, z1] with whose they are: the pieces, the way up — step by step, rung by
    // rung: one sees between them —, who stopped in the doorway)
    _tapam(q, Q, lv) {
      const out = []; for (const p of Q.postos) { const [x, y, w, d] = p.c; if (p.it) { if (p.it.h > 0.05) out.push({ p, b: [x, y, 0, x + w, y + d, p.it.h] }); continue; }
        out.push(Object.assign({ p }, sobida(q, p.c, this._sobeA(lv)))); }
      if (q.sub === 'jirau') { const J = this._sobeA(lv); out.push({ p: null, b: [0, q.jir, J - 0.2, q.W, q.D, J] }); } // (the loft's floor, over the back)
      const cx = (l, f, z0, z1) => out.push({ p: null, b: [q.u - l / 2, -q.fora - f / 2, z0, q.u + l / 2, -q.fora + f / 2, z1] }); cx(0.46, 0.24, 0.85, 1.45); cx(0.36, 0.22, 0, 0.85); cx(0.17, 0.2, 1.45, 1.72);
      return out;
    },
    // (how high the way up of a storey goes, from its floor to the one it comes to — the one it is to come to, o.lv1, before it stands)
    _sobeA(lv, o) { const s = this.stairs.find(s => s.lv0 === lv && s.kind !== 'degraus'), a = this.lvl(lv), b = this.lvl(s ? s.lv1 : o && o.lv1 !== undefined ? o.lv1 : lv + 1); return a && b ? b.y - a.y : 2.5; },
    // (the corner where the mats are rolled up by day: 0.75 × 0.22 m of floor by a wall, off everything — a zone kept, no piece)
    _rolos(q, Q) {
      if (q.povo === 'nordico') return null; const F = this.floorOf(Q.lv);
      for (const c of paredes(q, Q.postos.filter(p => p.it), 0.75, 0.22, 'REDF', 1)) { const rr = q.can(c); if (F.solid.some(it => over(rr, it.r)) || F.mats.some(it => over(rr, it.r)) || F.zones.some(z => over(rr, z))) continue; const [fu, fv] = q.olha(c[4]); this.zone(Q.lv, rr); return { r: rr, face: [fu, fv] }; }
      return null;
    },
    // where a piece hangs on a wall at rr — y over the floor, the catalogue's or the one asked —: { y, h }, as high as goes under the ceiling (alto: one of its own, the top of a loft's guard); or null — on an
    // opening of its wall, behind what stands as high before it, in the head of who climbs
    _livre(kind, lv, rr, fu, fv, y, h, alto) {
      const D = IT[kind], eu = this.lvl(lv), teto = alto || Math.min(this.headOver(lv, rr), (eu && eu.h) || Infinity), Y = y === undefined ? D.y : y; let H = h || D.h; if (Y + H > teto + 0.005) { H = r3(teto - Y); if (H < 0.5) return null; }
      const across = fv !== 0; const F = this.floorOf(lv);
      for (const ho of this.holes) { const w = this.walls[ho.wall]; if (w.lv !== lv) continue; const hz = Math.abs(w.a[1] - w.b[1]) < 1e-6; if (hz !== across) continue; const edge = across ? (fv > 0 ? rr[1] : rr[3]) : fu > 0 ? rr[0] : rr[2]; if (Math.abs((across ? w.a[1] : w.a[0]) - edge) > w.t / 2 + 0.06) continue;
        const p = this.ptOn(ho.wall, ho.at), m = across ? p[0] : p[1]; const a0 = across ? rr[0] : rr[1], a1 = across ? rr[2] : rr[3]; if (m + ho.w / 2 + 0.06 > a0 && m - ho.w / 2 - 0.06 < a1 && ho.sill < Y + H && ho.sill + ho.h > Y) return null; }
      if (F.solid.some(it => (it.h || 0) + (it.y || 0) > Y + 0.02 && over(rr, it.r, 0.01)) || F.items.some(it => it.niche && over(rr, it.r) && (it.y || 0) < Y + H && (it.y || 0) + it.h > Y)) return null;
      for (const s of this.stairs) if (s.kind !== 'degraus' && s.lv0 === lv && over(rr, s.r, 0.1)) return null;
      return this.headRoom(kind, lv, rr, { y: Y }) ? { y: Y, h: H } : null;
    },

    // the mats of the night in a room of a storey: over the floor the standing pieces leave — by their own measure from a fire, on a
    // hatch, a flight or the threshold never; over the mat one eats at and the ways, for by night nobody sets one up nor walks the room
    // but who comes late, and they pass —, first the couples' (o.casais), then of one, till o.lugares sleep. Eight ways of filling
    // the floor, the one that sleeps the most. The pieces laid
    noite(lv, room, o) {
      o = o || {}; const R = this.rooms[room]; if (!R) return []; const r = R.r; const quer = o.lugares === undefined ? 6 : o.lugares; if (!(quer > 0)) return [];
      const F = this.floorOf(lv), fogos = F.solid.filter(it => IT[it.kind].fire), folga = o.perto ? PERTO : LONGE; const duro = F.solid.map(it => { const g = Math.max(In.fireGap(it.kind), IT[it.kind].fire ? folga : 0); return [it.r[0] - g, it.r[1] - g, it.r[2] + g, it.r[3] + g]; });
      for (const s of this.stairs) { if (s.kind === 'degraus') continue; if (s.lv0 === lv) duro.push(s.r); if (s.lv1 === lv && s.hole) duro.push(s.hole); }
      for (const m of F.items) if (m.noite) duro.push(m.r);
      for (const d of this.doors) { const w = this.walls[d.wall]; if (w.lv !== lv) continue; const p = this.ptOn(d.wall, d.at), hz = Math.abs(w.a[1] - w.b[1]) < 1e-6, e = w.t / 2 + 0.3; duro.push(hz ? [p[0] - d.w / 2, p[1] - e, p[0] + d.w / 2, p[1] + e] : [p[0] - e, p[1] - d.w / 2, p[0] + e, p[1] + d.w / 2]); }
      // (where one gets to on foot: a mat in a pocket nobody comes to is no bed)
      this.walks(lv); const wk = this._walk && this._walk.lv === lv && this._walk.ver === this._ver ? this._walk : null; const CS = wk ? this.L / wk.n : 0;
      const pisa = (u, v) => { const a = Math.floor(u / CS), b = Math.floor(v / CS); for (let Z = b - 1; Z <= b + 1; Z++) for (let X = a - 1; X <= a + 1; X++) { if (X < 0 || Z < 0 || X >= wk.n || Z >= wk.n || !wk.seen[Z * wk.n + X]) continue; const x = (X + 0.5) * CS - u, y = (Z + 0.5) * CS - v, e = x * x + y * y; if (e < 0.0899 || (e < 0.0901 && Math.hypot(x, y) < 0.3)) return true; } return false; }; // (the root only where it is a tie: it was a tenth of a plan's time)
      const chega = (c0, c1, c2, c3) => { if (!wk) return true; const cu = (c0 + c2) / 2, cv = (c1 + c3) / 2, a = 0.3 * (c2 - c0), b = 0.3 * (c3 - c1); return pisa(cu, cv) || (a > b ? pisa(cu + a, cv) || pisa(cu - a, cv) : pisa(cu, cv + b) || pisa(cu, cv - b)); };
      // (every place a mat could be opened at, a hand apart, in whole millimetres, four numbers each: a thousand of them and more, of which
      // six are taken — no list is sorted, each filling looks once through them for each mat, and the plan costs a tenth of what it did. Off
      // a piece to the millimetre: a mat's edges are whole centimetres, and the plan's rounding never lays it over what it was off)
      // (reckoned from the near wall, like the picture: in its mirror the same mats, across)
      const mm = v => Math.round(v * 1000), A = r.map(mm), vira = this.umAnel === 2, esp = z => (vira ? [A[0] + A[2] - z[2], z[1], A[0] + A[2] - z[0], z[3]] : z), H = duro.map(z => esp(z.map(mm)));
      const lugares = (kind, [mw, md]) => {
        const out = []; for (const [w, d] of [[mm(mw), mm(md)], [mm(md), mm(mw)]]) for (let u = A[0]; u <= A[2] - w; u += 50) um: for (let v = A[1]; v <= A[3] - d; v += 50) {
          const x = u + w, y = v + d; for (const z of H) if (Math.min(x, z[2]) > Math.max(u, z[0]) && Math.min(y, z[3]) > Math.max(v, z[1])) { v = A[1] + Math.ceil((z[3] - A[1]) / 50) * 50 - 50; continue um; } // (on past the piece it is on, not a hand at a time)
          const c0 = (vira ? A[0] + A[2] - x : u) / 1000, c1 = v / 1000, c2 = (vira ? A[0] + A[2] - u : x) / 1000, c3 = y / 1000; if (!chega(c0, c1, c2, c3)) continue;
          if (R.circ || this.headOK) { const c = [c0, c1, c2, c3]; if (R.circ && !In.inCirc(c, R.circ, -In.FLEX)) continue; if (this.headOK && !this.headOK(lv, c, kind)) continue; } out.push(u, v, x, y);
        }
        return { L: out, V: new Int32Array(out.length / 4), de: null };
      };
      // (the place a filling takes next: the first in its order — from the back, from a side, from the street, the long ones first or last
      // — off the mats laid already, pos)
      const antes = (L, i, b, f) => { for (let j = 0; j < f.length; j += 2) { const k = f[j], v = k < 4 ? L[i + k] - L[b + k] : L[i + 2] - L[i] - L[b + 2] + L[b]; if (v) return v * f[j + 1] < 0; } return L[i] !== L[b] ? L[i] < L[b] : L[i + 1] !== L[b + 1] ? L[i + 1] < L[b + 1] : L[i + 2] < L[b + 2]; };
      // (P: { L, the places; de, the filling it is at; V, the ones left to it, by where they are in L, n of them; k, the mats taken off them }: a place under a mat laid is looked at once more, and no more)
      const acha = (P, f, pos) => {
        const L = P.L, V = P.V; if (P.de !== pos) { P.de = pos; P.k = 0; P.n = V.length; for (let a = 0; a < P.n; a++) V[a] = 4 * a; }
        for (; P.k < pos.length; P.k++) { const c = pos[P.k].c; let n = 0; for (let a = 0; a < P.n; a++) { const i = V[a]; if (L[i] >= c[2] || L[i + 2] <= c[0] || L[i + 1] >= c[3] || L[i + 3] <= c[1]) V[n++] = i; } P.n = n; }
        let b = -1; for (let a = 0; a < P.n; a++) if (b < 0 || antes(L, V[a], b, f)) b = V[a]; return b < 0 ? null : L.slice(b, b + 4);
      };
      let best = [], bn = -1;
      // (the mats as they are woven, or — where they do not go — a hand shorter: beside a turning stair, in the narrowest houses; and where they do not
      // go one each, one wide one more, then two — two brothers under one blanket: five slept where six could, in 14 homes of 362, L-2904h)
      const M = [[[1.25, 1.85], [0.72, 1.8]], [[1.25, 1.76], [0.7, 1.75]]].map(m => ({ m })), casais = o.casais || 0;
      for (let mais = 0; mais <= (o.juntos === undefined ? 2 : o.juntos) && bn < quer && (!mais || 2 * (casais + mais) <= quer); mais++) for (const t of M) {
        if (bn >= quer) break; const nc = casais + mais; if (nc && quer >= 2 && !t.C2) t.C2 = lugares('esteira-casal', t.m[0]); if (!t.C1) t.C1 = lugares('esteira', t.m[1]);
        for (const f of ORDENS) {
          const pos = []; let n = 0; const poe = (L, k, pl) => { const c = L && acha(L, f, pos); if (!c) return false; pos.push({ k, c }); n += pl; return true; };
          for (let k = 0; k < nc && n + 2 <= quer; k++) if (!poe(t.C2, 'esteira-casal', 2)) break;
          while (n < quer && poe(t.C1, 'esteira', 1)) { /* one more */ }
          if (n > bn) { bn = n; best = pos; if (n >= quer) break; }
        }
      }
      const out = [];
      for (const { k, c: q } of best) {
        // (the head to the nearer wall, as people lie)
        const c = esp(q).map(v => v / 1000), along = c[3] - c[1] > c[2] - c[0]; const a = along ? c[1] - r[1] : c[0] - r[0], b = along ? r[3] - c[3] : r[2] - c[2]; let s = !along && vira ? (b <= a ? -1 : 1) : a <= b ? 1 : -1;
        // (but the feet to a fire that is nearer than half a metre to where the head would lie)
        if (fogos.length) { const lume = k => Math.min(...fogos.map(it => { const h = along ? (k > 0 ? [c[0], c[1], c[2], c[1] + 0.4] : [c[0], c[3] - 0.4, c[2], c[3]]) : k > 0 ? [c[0], c[1], c[0] + 0.4, c[3]] : [c[2] - 0.4, c[1], c[2], c[3]]; return Math.hypot(Math.max(0, it.r[0] - h[2], h[0] - it.r[2]), Math.max(0, it.r[1] - h[3], h[1] - it.r[3])); })), sua = lume(s); if (sua < 0.5 && lume(-s) > sua + 0.05) s = -s; }
        const it = this.item(k, lv, room, c, along ? 0 : s, along ? s : 0, { noite: 1 }); if (it) out.push(it);
      }
      return out;
    },
    // the night of a whole house: the mats of each of its rooms, onde: [[lv, room], …], in the order they are filled — the room upstairs first, the one of
    // the day last —, till o.lugares sleep (o.casais of the mats a couple's); short of them, all of it again with one wide mat more to share, then two
    noites(onde, o) {
      o = o || {}; const quer = o.lugares === undefined ? 6 : o.lugares, n0 = this.items.length, casais = o.casais || 0; let melhor = [], bn = -1;
      const desfaz = () => { this.items.length = n0; this._fecha(); this._ver = (this._ver || 0) + 1; }, lume = onde.some(([lv, room]) => this.items.some(it => it.lv === lv && it.room === room && IT[it.kind].fire));
      for (const perto of lume ? [0, 1] : [0]) for (const abre of onde.some(([lv, room]) => this._bancos(lv, room).length) ? [1, 0] : [0]) for (let mais = 0; mais <= 2 && bn < quer && (!mais || 2 * (casais + mais) <= quer); mais++) {
        let n = 0, nc = casais + mais; const L = []; for (const [lv, room] of onde) { if (n >= quer) break; const N = this._deita(lv, room, { casais: nc, lugares: quer - n, juntos: 0, perto, abre }); n += N.n; for (const it of N.L) { if (it.kind === 'esteira-casal') nc--; L.push(it); } }
        if (n > bn) { bn = n; melhor = L; } desfaz();
      }
      for (const it of melhor) { it.k = this.items.length; this.items.push(it); if (it.banco) { it.banco.abre = it.d; it.banco.places = it.cabem; } } this._ver++; return melhor;
    },
  });
})(window.G);
