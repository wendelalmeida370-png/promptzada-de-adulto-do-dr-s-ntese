'use strict';
// ============================================================
//  The furniture of the interiors (data). Each piece is a thing
//  of the world, not a picture: its size in metres, whether it
//  blocks the way, how many sleep on it, where one stands to use
//  it (its spots) and, for what keeps things, which of the
//  world's own stores it shows — the house's pantry, coins and
//  goods, the building's inventory, the people's stock shared
//  among its stores, the crates of a quay. A piece never keeps
//  anything of its own: there is one store, and it is the
//  world's (C1's single store interface takes over dep/key).
//    w across its front, d deep, h high (m); low: one lies or
//    sits on it (not walked over); tall: not under a window;
//    wall: stands with its back to a wall; places: sleepers;
//    job: a work station of the building's trade; chao: one at a
//    place by it sits on the ground (the fire on the ground, the
//    mat one eats round); min: its least places of a use;
//    noite: may be laid as a piece of the night (P.noite);
//    mount 'parede': hangs on a wall, y its height, and takes no
//    floor; it.casa (given to spots): laid by a composed house
//    (P.quadro), where a piece has places it has not elsewhere.
//  The pieces of the houses of ordinary people are one block, at
//  the end: every name the wave B lays, with its measure.
// ============================================================
(function (G) {
  const In = G.Interiors;
  // spots in the piece's own frame: across (a, −w/2..w/2) and out from its front (n, + toward the user)
  const front = (use, n) => it => [{ use, a: 0, n: it.d / 2 + (n || 0.45) }];
  // (a bed is got into from its foot or from either long side — one of them free is enough; a sleeping bench from its front,
  // before any of its sleepers. Its sleepers lie along its length: from its head, against the wall, to its foot — or, a bed
  // turned along the wall, longer across its front than deep, along it, side by side across its depth: along says which —
  // L-284)
  const lie = (k, bench) => it => {
    const out = []; const turned = !bench && it.w > it.d + 1e-6;
    for (let q = 0; q < k; q++) out.push(turned ? { use: 'deitar', a: 0, n: -it.d / 2 + it.d * (q + 0.5) / k, on: 1, along: 'a' } : { use: 'deitar', a: -it.w / 2 + it.w * (q + 0.5) / k, n: 0, on: 1, along: 'n' });
    if (bench) for (let q = 0; q < k; q++) out.push({ use: 'acesso', a: -it.w / 2 + it.w * (q + 0.5) / k, n: it.d / 2 + 0.35 });
    else { out.push({ use: 'acesso', a: 0, n: it.d / 2 + 0.35 }); out.push({ use: 'acesso', a: -(it.w / 2 + 0.35), n: 0.25 }); out.push({ use: 'acesso', a: it.w / 2 + 0.35, n: 0.25 }); }
    return out;
  };
  In.SPOTS = { front, lie }; // (for the pieces other files add: int-civicos.js)
  In.addItems({
    // ---- sleeping ----
    // (lie: the height of what one lies on — a bed's mattress over its frame; seat: of what one sits on — a seat's height,
    // where the piece is taller than it, as a throne's back. Without them, the piece's own height)
    'cama-casal': { name: 'Cama de casal', w: 1.4, d: 1.95, h: 0.55, lie: 0.5, low: 1, wall: 1, rot: 1, places: 2, spots: lie(2) },
    cama: { name: 'Cama', w: 0.9, d: 1.95, h: 0.5, lie: 0.5, low: 1, wall: 1, rot: 1, places: 1, spots: lie(1) },
    // (leva: what a household takes with it when it leaves — its mats, the cradle, the stove and the brazier; the house left
    // behind keeps the rest, its chests, baskets and jars among them: what the world left in them is still there)
    esteira: { name: 'Esteira', w: 0.72, d: 1.8, h: 0.06, low: 1, wall: 1, rot: 1, places: 1, leva: 1, flex: 1, noite: 1, spots: lie(1) },
    // (noite: a piece of the night — laid as one, by P.noite, it is a place to lie and nothing else: no obstacle, nobody's way
    // stopped, the pieces of the day where they are; laid as before, by P.place, a piece as any — D-1491)
    // (the couple's mat, or the pallet two share where there are no beds)
    'esteira-casal': { name: 'Esteira de casal', w: 1.25, d: 1.85, h: 0.08, low: 1, wall: 1, rot: 1, places: 2, leva: 1, flex: 1, noite: 1, spots: lie(2) },
    // (the sleeping bench along the long wall of a northern house: one sleeper every 0.7 m of it — in a hall. In a house laid by the account of its door (casa) nobody lies across 0.85 m of bench, the legs in the
    // air over the floor, as in 113 houses of two cities (L-2929e): by night a board as high as it is drawn up to its front — abre, how far, and the floor before it kept: 'tabua-noite', P.noites —, and they lie across the
    // two; where no board goes one lies along it, a body's length of bench each (comprido), and a shorter one is only a seat)
    'banco-cama': { name: 'Banco-cama', w: 0, d: 0.85, h: 0.45, low: 1, wall: 1, per: 0.7, comprido: 1.75, spots: it => {
      const k = Math.max(1, Math.floor(it.w / 0.7 + 1e-6)); if (!it.casa) return lie(k, 1)(it); const T = it.abre || 0, n = T ? k : Math.floor(it.w / 1.75 + 1e-6), out = [], x = (q, m) => -it.w / 2 + it.w * (q + 0.5) / m;
      for (let q = 0; q < n; q++) out.push({ use: 'deitar', a: x(q, n), n: T / 2, on: 1, along: T ? 'n' : 'a' }); for (let q = 0; q < Math.max(1, n); q++) out.push({ use: 'acesso', a: x(q, Math.max(1, n)), n: it.d / 2 + T + 0.35 }); if (T) for (const e of [-1, 1]) out.push({ use: 'acesso', a: e * (it.w / 2 + 0.35), n: it.d / 2 + T / 2 });
      for (let q = 0; q < k; q++) out.push({ use: 'sentar', a: x(q, k), n: it.d / 2 - 0.2, on: 1 }); return out; } },
    // (the board of that bench, a piece of the night with no place of its own: the floor it takes while they sleep there)
    'tabua-noite': { name: 'Tábua que abre o banco', w: 0, d: 0.85, h: 0.45, low: 1, noite: 1, places: 0, spots: () => [] },
    berco: { name: 'Berço', w: 0.55, d: 0.95, h: 0.5, low: 1, wall: 1, places: 0, leva: 1, spots: front('cuidar') },
    // ---- fire and food ----
    // (the long hearth of the open hall: stone-lined, along the room; one cooks at either end of it)
    lar: { name: 'Lar', w: 0.8, d: 1.2, h: 0.25, solid: 1, fire: 1, free: 1, spots: it => [{ use: 'cozinhar', a: 0, n: it.d / 2 + 0.45 }, { use: 'cozinhar', a: 0, n: -(it.d / 2 + 0.45) }] },
    fogao: { name: 'Fogão de parede', w: 1.2, d: 0.6, h: 0.9, solid: 1, fire: 1, wall: 1, tall: 1, spots: front('cozinhar') },
    forno: { name: 'Forno de pão', w: 0.9, d: 0.9, h: 1.1, solid: 1, fire: 1, wall: 1, tall: 1, spots: front('assar') },
    // (the small clay stove of a poor house: a pot over the coals)
    fogareiro: { name: 'Fogareiro de barro', w: 0.6, d: 0.6, h: 0.5, solid: 1, fire: 1, wall: 1, leva: 1, spots: it => (it.casa ? beira(it) : front('cozinhar', 0.4)(it)) },
    // (chao: who warms himself by it sits on the ground before it — as round the fire on the ground: D-196)
    braseiro: { name: 'Braseiro', w: 0.5, d: 0.5, h: 0.6, solid: 1, fire: 1, wall: 1, leva: 1, chao: 1, spots: front('aquecer', 0.4) },
    // (the round hut's fire, on the ground in its middle: a ring of stones, the embers in it, the smoke out by the cone's top —
    // D-082 (6), T-161; one cooks before it, the others warm themselves about it)
    'fogo-chao': { name: 'Fogo de chão', w: 0.5, d: 0.5, h: 0.15, solid: 1, fire: 1, free: 1, chao: 1, spots: it => [{ use: 'cozinhar', a: 0, n: it.d / 2 + 0.4 }, { use: 'aquecer', a: 0, n: -(it.d / 2 + 0.4) }, { use: 'aquecer', a: it.w / 2 + 0.4, n: 0 }, { use: 'aquecer', a: -(it.w / 2 + 0.4), n: 0 }] },
    mesa: { name: 'Mesa', w: 1.1, d: 0.7, h: 0.75, solid: 1, free: 1, spots: it => [{ use: 'comer', a: 0, n: it.d / 2 + 0.4 }, { use: 'comer', a: 0, n: -(it.d / 2 + 0.4) }] },
    'mesa-baixa': { name: 'Mesa baixa', w: 0.9, d: 0.6, h: 0.35, solid: 1, free: 1, spots: it => [{ use: 'comer', a: 0, n: it.d / 2 + 0.4 }, { use: 'comer', a: 0, n: -(it.d / 2 + 0.4) }] },
    // (one sitter every 0.7 m of it — the bench of before, 1.1 m, one, as it was; the tavern's, 1.4 m, two, D-720 —, each facing
    // its front; the long one got onto from its front, from behind — it is stepped over, at a table — and from its ends)
    banco: { name: 'Banco', w: 1.1, d: 0.35, h: 0.45, low: 1, wall: 1, spots: it => {
      const k = Math.max(1, Math.floor((it.w + 0.02) / 0.7)); if (k < 2) return [{ use: 'sentar', a: 0, n: 0, on: 1 }, { use: 'acesso', a: 0, n: it.d / 2 + 0.35 }];
      const out = []; for (let q = 0; q < k; q++) { const a = -it.w / 2 + it.w * (q + 0.5) / k; out.push({ use: 'sentar', a, n: 0, on: 1 }, { use: 'acesso', a, n: it.d / 2 + 0.35 }, { use: 'acesso', a, n: -(it.d / 2 + 0.35) }); }
      for (const s of [-1, 1]) out.push({ use: 'acesso', a: s * (it.w / 2 + 0.35), n: 0 });
      return out;
    } },
    // (where a household eats together — D-196. The table of a house and its benches, one piece: the board between two benches
    // along its depth — one bench, the board against the wall, where it is narrow: under 1.05 m across —; who eats sits on a
    // bench, one every half metre, facing the board, and gets onto it from its ends or over it from its outer side)
    'mesa-casa': { name: 'Mesa com bancos', w: 1.25, d: 1.1, h: 0.75, seat: 0.45, solid: 1, free: 1, min: { comer: 2 }, spots: it => {
      const k = Math.max(1, Math.floor(it.d / 0.5 + 1e-6)); const ab = it.w / 2 - 0.16; const out = [];
      for (const e of it.w >= 1.05 ? [-1, 1] : [1]) {
        for (let q = 0; q < k; q++) out.push({ use: 'comer', a: e * ab, n: -it.d / 2 + it.d * (q + 0.5) / k, on: 1, along: 'a', back: e > 0 ? 1 : 0 });
        for (const s of [-1, 1]) out.push({ use: 'acesso', a: e * ab, n: s * (it.d / 2 + 0.35) });
        out.push({ use: 'acesso', a: e * (it.w / 2 + 0.35), n: 0 });
      }
      return out;
    } },
    // (and the least of them, in a house too small for a table: the bench two eat on side by side, the bowl in the lap)
    'banco-comer': { name: 'Banco de comer', w: 1.1, d: 0.36, h: 0.45, low: 1, wall: 1, min: { comer: 2 }, spots: it => { const k = Math.max(1, Math.floor(it.w / 0.5 + 1e-6)); const out = [];
      for (let q = 0; q < k; q++) { const a = -it.w / 2 + it.w * (q + 0.5) / k; out.push({ use: 'comer', a, n: 0, on: 1 }, { use: 'acesso', a, n: it.d / 2 + 0.35 }); } return out; } },
    // (the mat a household eats at, sitting on the ground — the Egyptian's and the Aztec's way —: the bowls and the bread on
    // it, one at each of its sides, facing it, two of them at the least; narrow — under half a metre deep, along a wall —, the
    // least of them: two sit on it side by side, their backs to the wall)
    'esteira-comer': { name: 'Esteira de comer', w: 0.8, d: 0.8, h: 0.05, low: 1, free: 1, leva: 1, chao: 1, min: { comer: 2 }, spots: it => {
      if (it.d > 0.5) return [{ use: 'comer', a: 0, n: it.d / 2 + 0.32 }, { use: 'comer', a: 0, n: -(it.d / 2 + 0.32) }, { use: 'comer', a: it.w / 2 + 0.32, n: 0 }, { use: 'comer', a: -(it.w / 2 + 0.32), n: 0 }];
      const k = Math.max(1, Math.floor(it.w / 0.5 + 1e-6)); const out = [];
      for (let q = 0; q < k; q++) { const a = -it.w / 2 + it.w * (q + 0.5) / k; out.push({ use: 'comer', a, n: -it.d / 2 + 0.16, on: 1 }, { use: 'acesso', a, n: it.d / 2 + 0.35 }); } return out;
    } },
    // (the trestle table of a tavern's yard and its two benches, one piece (B2d): those who eat sit along both benches, one
    // every 0.6 m, facing the table — the front bench's turned back to it —, and get onto them from their ends)
    'mesa-terreiro': { name: 'Mesa com bancos', w: 2.2, d: 1.7, h: 0.75, seat: 0.45, solid: 1, free: 1, spots: it => {
      const k = Math.max(1, Math.floor(it.w / 0.6 + 1e-6)); const nb = it.d / 2 - 0.175; const out = [];
      for (let q = 0; q < k; q++) { const a = -it.w / 2 + it.w * (q + 0.5) / k; out.push({ use: 'comer', a, n: -nb, on: 1 }, { use: 'comer', a, n: nb, on: 1, back: 1 }); }
      for (const n of [-nb, nb]) for (const s of [-1, 1]) out.push({ use: 'acesso', a: s * (it.w / 2 + 0.35), n });
      return out;
    } },
    // (a row of seats of an arena, a theatre — P.tiers lays them, never placed as a piece: its name, for the places on it)
    fileira: { name: 'Fileira', w: 0, d: 0, h: 0, low: 1, spots: () => [] },
    // (a place with no piece — P.marks: the orchestra, the sand, a square —: its name, for the places at it)
    marca: { name: 'Lugar', w: 0, d: 0, h: 0, low: 1, spots: () => [] },
    // ---- what keeps the house's things (the world's own: h.pantry, h.coin, h.inv) ----
    arca: { name: 'Arca', w: 0.9, d: 0.5, h: 0.55, solid: 1, wall: 1, rot: 1, store: { dep: 'casa', key: 'inv', cap: 12, coin: 1 }, spots: front('guardar') },
    despensa: { name: 'Prateleiras da despensa', w: 1.0, d: 0.4, h: 1.7, solid: 1, wall: 1, tall: 1, store: { dep: 'casa', key: 'pantry', cap: 30 }, spots: front('guardar') },
    // (a niche cut into a thick wall: a house of adobe or stone keeps there its box, its lamp, its few goods)
    nicho: { name: 'Nicho na parede', w: 0.6, d: 0.2, h: 0.5, y: 1.1, solid: 1, wall: 1, mount: 'nicho', store: { dep: 'casa', key: 'inv', cap: 6, coin: 1 }, spots: front('guardar', 0.35) },
    // (hung on a wall above head height: no floor taken — the shelf on pegs, the baskets of food from the beams)
    'prateleira-parede': { name: 'Prateleira na parede', w: 0.8, d: 0.25, h: 0.3, y: 1.45, solid: 1, wall: 1, mount: 'parede', store: { dep: 'casa', key: 'inv', cap: 6, coin: 1 }, spots: front('guardar', 0.35) },
    'cesto-pendurado': { name: 'Cestos pendurados', w: 0.7, d: 0.35, h: 0.5, y: 1.5, solid: 1, wall: 1, mount: 'parede', store: { dep: 'casa', key: 'pantry', cap: 8 }, spots: front('guardar', 0.35) },
    jarros: { name: 'Jarros', w: 0.9, d: 0.5, h: 0.75, solid: 1, wall: 1, rot: 1, store: { dep: 'casa', key: 'pantry', cap: 24 }, spots: front('guardar') },
    cesto: { name: 'Cestos', w: 0.7, d: 0.5, h: 0.5, solid: 1, wall: 1, rot: 1, store: { dep: 'casa', key: 'pantry', cap: 12 }, spots: front('guardar') },
    lenha: { name: 'Pilha de lenha', w: 1.0, d: 0.5, h: 0.9, solid: 1, wall: 1, spots: front('pegar') },
    tear: { name: 'Tear', w: 1.3, d: 0.8, h: 1.6, solid: 1, wall: 1, tall: 1, job: 1, spots: front('tecer', 0.5) },
    // ---- the storehouse: bays of the people's stock, shared among its stores ----
    baia: { name: 'Baia', w: 1.8, d: 1.4, h: 1.4, solid: 1, wall: 1, store: { dep: 'povo', key: 'stock', cap: 30 }, spots: front('guardar', 0.5) },
    prateleira: { name: 'Prateleira', w: 1.6, d: 0.6, h: 2.0, solid: 1, wall: 1, tall: 1, store: { dep: 'povo', key: 'stock', cap: 14 }, spots: front('guardar') },
    tulha: { name: 'Tulha de grão', w: 1.6, d: 1.2, h: 1.5, solid: 1, wall: 1, store: { dep: 'povo', key: 'stock', cap: 28, goods: ['food'] }, spots: front('guardar', 0.5) },
    pipas: { name: 'Pipas', w: 1.4, d: 0.8, h: 1.0, solid: 1, wall: 1, store: { dep: 'povo', key: 'stock', cap: 16 }, spots: front('guardar') },
    // (the harbour's loading floor by the big door: a low platform where the stevedore sets the crate down to be counted)
    estrado: { name: 'Estrado de carga', w: 1.2, d: 0.8, h: 0.2, solid: 1, low: 1, wall: 1, job: 1, spots: it => [{ use: 'entregar', a: 0, n: it.d / 2 + 0.45 }] },
    'mesa-conferencia': { name: 'Mesa de conferência', w: 1.2, d: 0.7, h: 0.8, solid: 1, free: 1, job: 1, spots: it => [{ use: 'conferir', a: 0, n: -(it.d / 2 + 0.4) }, { use: 'entregar', a: 0, n: it.d / 2 + 0.45 }] },
    // ---- the market: a stall shows the stock of its business (C1's), a counter between the seller and the buyer ----
    banca: { name: 'Banca', w: 1.6, d: 0.8, h: 0.9, solid: 1, free: 1, job: 1, show: 1, across: 'comprar', store: { dep: 'predio', key: 'inv', cap: 20 }, spots: it => [{ use: 'vender', a: 0, n: -(it.d / 2 + 0.45) }, { use: 'comprar', a: 0, n: it.d / 2 + 0.5 }] },
    // (the small stall of a shop cell: room behind it for the one who sells)
    banquinha: { name: 'Banca da loja', w: 1.1, d: 0.6, h: 0.9, solid: 1, free: 1, job: 1, show: 1, across: 'comprar', store: { dep: 'predio', key: 'inv', cap: 12 }, spots: it => [{ use: 'vender', a: 0, n: -(it.d / 2 + 0.45) }, { use: 'comprar', a: 0, n: it.d / 2 + 0.5 }] },
    balcao: { name: 'Balcão', w: 1.8, d: 0.6, h: 1.0, solid: 1, wall: 0, free: 1, job: 1, show: 1, across: 'comprar', store: { dep: 'predio', key: 'inv', cap: 16 }, spots: it => [{ use: 'vender', a: 0, n: -(it.d / 2 + 0.45) }, { use: 'comprar', a: 0, n: it.d / 2 + 0.5 }] },
    // ---- the tavern (interiores 2.0, D-720): the measures of the contract (§4), the P2 models them ----
    // (a seat at a table: who sits on it faces its front — the table —, the hips on its top (seat), and gets onto it from behind
    // or from either side — one of them free is enough; at a table its front is the table's)
    banquinho: { name: 'Banquinho', w: 0.4, d: 0.4, h: 0.45, seat: 0.45, low: 1, free: 1, spots: it => [{ use: 'sentar', a: 0, n: 0, on: 1 }, { use: 'acesso', a: 0, n: -(it.d / 2 + 0.35) }, { use: 'acesso', a: -(it.w / 2 + 0.35), n: 0 }, { use: 'acesso', a: it.w / 2 + 0.35, n: 0 }] },
    // (the rich one's chair: its back at 0.95, the seat at 0.45 — the Greek klismos, the Roman cathedra, the Egyptian's of lion feet)
    cadeira: { name: 'Cadeira', w: 0.5, d: 0.5, h: 0.95, seat: 0.45, low: 1, free: 1, spots: it => [{ use: 'sentar', a: 0, n: 0, on: 1 }, { use: 'acesso', a: 0, n: -(it.d / 2 + 0.35) }, { use: 'acesso', a: -(it.w / 2 + 0.35), n: 0 }, { use: 'acesso', a: it.w / 2 + 0.35, n: 0 }] },
    // (the tables of a tavern's hall: no place of their own — who sits at one sits on the stools and the benches about it)
    'mesa-redonda': { name: 'Mesa redonda', w: 0.9, d: 0.9, h: 0.74, solid: 1, free: 1, spots: () => [] },
    'mesa-taverna': { name: 'Mesa comprida', w: 1.6, d: 0.8, h: 0.74, solid: 1, free: 1, spots: () => [] },
    // (the shelf of the bar behind the counter, against the wall: what the keeper serves — the tavern's own shelf, b: —; three
    // boards; the jars and amphorae it shows are the decoration's, P5)
    'prateleira-bar': { name: 'Prateleira do bar', w: 1.8, d: 0.4, h: 1.9, solid: 1, wall: 1, tall: 1, store: { dep: 'predio', key: 'inv', cap: 12 }, spots: front('guardar', 0.4) },
    // (the rack of the pointed amphorae, the barrel of staves and hoops — of wicker where the people has no iron, the P2's)
    anforeira: { name: 'Anforeira', w: 1.2, d: 0.5, h: 1.1, solid: 1, wall: 1, store: { dep: 'predio', key: 'inv', cap: 10 }, spots: front('guardar', 0.4) },
    barril: { name: 'Barril', w: 0.6, d: 0.6, h: 0.9, solid: 1, wall: 1, store: { dep: 'predio', key: 'inv', cap: 4 }, spots: front('guardar', 0.4) },
    // (the masonry counter of the Roman and the classical taberna, in an L with its jars set in it, at the street's opening: its
    // two arms are the solid of it — the long one along its back, the short one at one end: hand 1 its right, −1 its left, an L
    // has two hands, and a plan mirrored takes the other —, the keeper inside the L, who is bought from across the short arm
    // (or across the long one, where that is a room); parts: the arms in the piece's own frame, [a0, n0, a1, n1] — the grid, the
    // walk and the body read them, the bounding rectangle the rest)
    'balcao-alvenaria': { name: 'Balcão de alvenaria', w: 2.4, d: 1.6, h: 1.0, solid: 1, job: 1, show: 1, across: 'comprar', as: 'balcao', store: { dep: 'predio', key: 'inv', cap: 16 },
      parts: it => { const h = it.hand === -1 ? -1 : 1; return [[-it.w / 2, -it.d / 2, it.w / 2, -it.d / 2 + 0.6], h > 0 ? [it.w / 2 - 0.6, -it.d / 2, it.w / 2, it.d / 2] : [-it.w / 2, -it.d / 2, -it.w / 2 + 0.6, it.d / 2]]; },
      spots: it => { const h = it.hand === -1 ? -1 : 1; return [{ use: 'vender', a: -0.35 * h, n: -it.d / 2 + 0.6 + 0.45 }, { use: 'comprar', a: h * (it.w / 2 + 0.5), n: 0.15 }, { use: 'comprar', a: 0, n: -(it.d / 2 + 0.5) }]; } },
    // (the fires of the peoples' taverns: the hearth with its hood up to the roof — the Roman's, the Greek's, the classical —, the
    // clay oven of the Egyptian, the Aztec's stove with the comal; the Norse long fire in the middle of the hall, the only piece
    // that stands free there on purpose, the benches about it: one cooks at either end of it)
    lareira: { name: 'Lareira', w: 1.4, d: 0.6, h: 1.2, solid: 1, fire: 1, wall: 1, tall: 1, spots: front('cozinhar', 0.45) },
    'forno-barro': { name: 'Forno de barro', w: 1.0, d: 1.0, h: 1.1, solid: 1, fire: 1, wall: 1, tall: 1, spots: front('cozinhar', 0.45) },
    'fogao-comal': { name: 'Fogão com comal', w: 1.2, d: 0.7, h: 0.6, solid: 1, fire: 1, wall: 1, spots: front('cozinhar', 0.45) },
    'fogo-comprido': { name: 'Fogo comprido', w: 3.0, d: 0.9, h: 0.3, solid: 1, fire: 1, free: 1, spots: it => (it.casa ? roda(it) : [{ use: 'cozinhar', a: it.w / 2 + 0.45, n: 0 }, { use: 'cozinhar', a: -(it.w / 2 + 0.45), n: 0 }]) },
    // (the musician's corner: a low stage one plays on — the musician on it, got onto from its front or its sides. Not the
    // harbour's loading floor, 'estrado': its own name)
    'estrado-musico': { name: 'Estrado do músico', w: 1.6, d: 1.2, h: 0.25, low: 1, wall: 1, spots: it => [{ use: 'tocar', a: 0, n: 0, on: 1 }, { use: 'acesso', a: 0, n: it.d / 2 + 0.35 }, { use: 'acesso', a: -(it.w / 2 + 0.35), n: 0 }, { use: 'acesso', a: it.w / 2 + 0.35, n: 0 }] },
    // ---- the trades ----
    bancada: { name: 'Bancada', w: 1.5, d: 0.7, h: 0.85, solid: 1, wall: 1, job: 1, store: { dep: 'predio', key: 'inv', cap: 8 }, spots: front('trabalhar', 0.5) },
    'forja-fogo': { name: 'Forja', w: 1.3, d: 1.0, h: 0.85, solid: 1, fire: 1, wall: 1, tall: 1, job: 1, spots: front('forjar', 0.55) },
    bigorna: { name: 'Bigorna', w: 0.5, d: 0.5, h: 0.75, solid: 1, free: 1, spots: front('martelar', 0.5) },
    tina: { name: 'Tina de têmpera', w: 0.7, d: 0.7, h: 0.6, solid: 1, free: 1, spots: front('temperar', 0.4) },
    'roda-oleiro': { name: 'Roda de oleiro', w: 0.8, d: 0.8, h: 0.7, solid: 1, free: 1, job: 1, spots: front('tornear', 0.45) },
    'forno-olaria': { name: 'Forno de olaria', w: 1.5, d: 1.5, h: 1.6, solid: 1, fire: 1, free: 1, tall: 1, spots: front('cozer', 0.6) },
    secador: { name: 'Estante de secar', w: 1.6, d: 0.5, h: 1.6, solid: 1, wall: 1, tall: 1, store: { dep: 'predio', key: 'inv', cap: 12 }, spots: front('guardar') },
    // (the pottery's brick work — P2's olaria: the clay kneaded in its pit, the bricks and the adobe moulded on the floor beside
    // it, the fired ones stacked by the kiln; keys: the goods the store holds)
    'tanque-barro': { name: 'Tanque de barro', w: 1.2, d: 0.9, h: 0.6, solid: 1, free: 1, store: { dep: 'predio', key: 'inv', cap: 8, keys: ['argila'] }, spots: it => [{ use: 'amassar', a: 0, n: it.d / 2 + 0.45 }, { use: 'amassar', a: 0, n: -(it.d / 2 + 0.45) }] },
    eira: { name: 'Eira de moldar', w: 2.0, d: 1.6, h: 0.05, low: 1, free: 1, spots: it => [{ use: 'moldar', a: 0, n: it.d / 2 + 0.4 }, { use: 'moldar', a: -(it.w / 2 + 0.4), n: 0 }, { use: 'moldar', a: it.w / 2 + 0.4, n: 0 }] },
    'pilha-tijolos': { name: 'Pilha de tijolos', w: 1.4, d: 0.8, h: 1.0, solid: 1, wall: 1, store: { dep: 'predio', key: 'inv', cap: 24, keys: ['tijolo', 'adobe', 'ceramica'] }, spots: front('guardar') },
    // (the big jar of a Greek or Roman tavern's yard, the wine in it: B2d)
    talha: { name: 'Talha', w: 0.6, d: 0.6, h: 1.2, solid: 1, free: 1, store: { dep: 'predio', key: 'inv', cap: 8 }, spots: front('guardar', 0.4) },
    'bancada-ourives': { name: 'Bancada de ourives', w: 1.1, d: 0.6, h: 0.8, solid: 1, wall: 1, job: 1, spots: front('lavrar', 0.45) },
    fornalha: { name: 'Fornalha', w: 0.6, d: 0.6, h: 0.9, solid: 1, fire: 1, wall: 1, spots: front('fundir', 0.45) },
    cepo: { name: 'Cepo', w: 0.7, d: 0.7, h: 0.8, solid: 1, free: 1, job: 1, spots: front('cortar', 0.45) },
    ganchos: { name: 'Ganchos da carne', w: 1.4, d: 0.4, h: 2.0, solid: 1, wall: 1, tall: 1, store: { dep: 'predio', key: 'inv', cap: 10 }, spots: front('pendurar') },
    // ---- the hall of state (vitrine §6, D-1220) ----
    // (the dais: walked over — piso: its steps from its front, each how deep and how high, its top at h —, no obstacle to the walk, only
    // its heights: Interiors.hAt; what stands on it says so, `sobre`)
    'estrado-trono': { name: 'Estrado do trono', w: 4.0, d: 2.7, h: 0.45, wall: 1, piso: [{ d: 0.3, y: 0.15 }, { d: 0.3, y: 0.3 }], spots: () => [] },
    // (the throne of state: a throne to whoever asks for one — as —; its way onto it before it, on the dais; the one who asks the ruler
    // stands on the floor, before the dais's steps)
    'trono-estado': { name: 'Trono de Estado', w: 1.2, d: 1.0, h: 2.0, seat: 0.5, solid: 1, wall: 1, as: 'trono', spots: it => [{ use: 'sentar', a: 0, n: 0, on: 1 }, { use: 'acesso', a: 0, n: it.d / 2 + 0.45 }, { use: 'audiencia', a: 0, n: it.d / 2 + 2.2 }] },
    coluna: { name: 'Coluna', w: 0.9, d: 0.9, h: 4.2, solid: 1, free: 1, spots: () => [] },
    estatua: { name: 'Estátua', w: 0.9, d: 1.8, h: 1.9, solid: 1, free: 1, spots: () => [] },
    // (a fire of state: lit as the lamp stands are — by who is awake inside, with what its people burns: G.Atmos.luzPeca)
    'braseiro-estado': { name: 'Braseiro de Estado', w: 0.7, d: 0.7, h: 1.1, solid: 1, free: 1, spots: () => [] },
    // (the round hearth of the first cities in the middle of the hall: who warms himself by it at its two sides, off the way to the throne)
    'lar-redondo': { name: 'Lar redondo', w: 2.4, d: 2.4, h: 0.35, solid: 1, fire: 1, free: 1, chao: 1, spots: it => [{ use: 'aquecer', a: it.w / 2 + 0.45, n: 0 }, { use: 'aquecer', a: -(it.w / 2 + 0.45), n: 0 }] },
    // (the council's table, long down its hall, and its high seats: the ruler's at its head — cabeceira, by hand 1 —, the counsellors'
    // along it; who works in the palace confers standing at its foot, at the door's end)
    'mesa-conselho': { name: 'Mesa do conselho', w: 4.0, d: 1.1, h: 0.76, solid: 1, free: 1, job: 1, spots: it => [{ use: 'conferir', a: it.w / 2 + 0.45, n: 0 }] },
    'cadeira-alta': { name: 'Cadeira de espaldar alto', w: 0.6, d: 0.6, h: 1.4, seat: 0.48, low: 1, free: 1, spots: it => [{ use: it.hand ? 'cabeceira' : 'conselho', a: 0, n: 0, on: 1 }, { use: 'acesso', a: 0, n: -(it.d / 2 + 0.35) }, { use: 'acesso', a: -(it.w / 2 + 0.35), n: 0 }, { use: 'acesso', a: it.w / 2 + 0.35, n: 0 }] },
    'mesa-escriba': { name: 'Mesa do escriba', w: 1.0, d: 0.6, h: 0.75, solid: 1, wall: 1, job: 1, spots: front('escrever', 0.45) },
    cofre: { name: 'Cofre', w: 0.7, d: 0.6, h: 0.7, solid: 1, wall: 1, store: { dep: 'predio', key: 'inv', cap: 6 }, spots: front('guardar') },
    redes: { name: 'Redes e cestos', w: 1.2, d: 0.5, h: 1.4, solid: 1, wall: 1, tall: 1, job: 1, store: { dep: 'predio', key: 'inv', cap: 6 }, spots: front('remendar', 0.45) },
    // ---- what a ruin keeps of a house ----
    entulho: { name: 'Entulho', w: 1.0, d: 0.8, h: 0.4, low: 1, free: 1, spots: () => [] },
  });

  // ============================================================
  //  The houses of ordinary people (the interiors 3, wave B, D-1490; the measures: planos/interiores-3-onda-b.md §5.1, §5.2,
  //  §11). Every name the wave lays, here once, so nobody else writes in this file: what a piece is — its box, where one
  //  stands to use it, what it keeps —; how each people makes it is the model's (arte/blender, arte/nobre), what lies on it
  //  the decoration's. A piece of the list above laid by a composed house (P.quadro) says so — it.casa, in what spots() is
  //  given —: the places of use it has there and has not elsewhere, so no plan of before changes by a line of this one.
  // ============================================================
  // (the fire of a small house: one cooks before it, the others warm themselves about it, on the ground — round an open
  // hearth at its other three sides, before a wall's at either side of who cooks)
  const roda = it => [{ use: 'cozinhar', a: 0, n: it.d / 2 + 0.4 }, { use: 'aquecer', a: it.w / 2 + 0.4, n: 0 }, { use: 'aquecer', a: -(it.w / 2 + 0.4), n: 0 }, { use: 'aquecer', a: 0, n: -(it.d / 2 + 0.4) }];
  const beira = it => [{ use: 'cozinhar', a: 0, n: it.d / 2 + 0.4 }, { use: 'aquecer', a: 0.66, n: it.d / 2 + 0.4 }, { use: 'aquecer', a: -0.66, n: it.d / 2 + 0.4 }];
  // (side by side on a low seat along its front, one every step of it)
  const sentados = (use, passo) => it => { const k = Math.max(1, Math.floor(it.w / passo + 1e-6)); const out = []; for (let q = 0; q < k; q++) { const a = -it.w / 2 + it.w * (q + 0.5) / k; out.push({ use, a, n: 0, on: 1 }, { use: 'acesso', a, n: it.d / 2 + 0.35 }); } return out; };
  const nada = () => [], reza = it => [{ use: 'rezar', a: 0, n: it.d / 2 + Math.max(0.45, (it.frente || 0) + 0.4) }];
  In.addItems({
    // ---- the fire of each people (the front of a fire is where one cooks) ----
    'lareira-redonda': { name: 'Lareira redonda', w: 0.7, d: 0.7, h: 0.27, solid: 1, fire: 1, free: 1, chao: 1, spots: roda },
    'tres-pedras': { name: 'Três pedras e a chapa', w: 0.7, d: 0.7, h: 0.3, solid: 1, fire: 1, free: 1, chao: 1, spots: it => [{ use: 'cozinhar', a: 0, n: it.d / 2 + 0.4 }, { use: 'cozinhar', a: it.w / 2 + 0.4, n: 0 }, { use: 'cozinhar', a: -(it.w / 2 + 0.4), n: 0 }] },
    'forno-cupula': { name: 'Forno de cúpula', w: 0.9, d: 0.9, h: 0.85, solid: 1, fire: 1, wall: 1, spots: front('cozinhar') },
    'lareira-baixa': { name: 'Lareira baixa', w: 0.7, d: 0.55, h: 0.2, solid: 1, fire: 1, free: 1, chao: 1, spots: roda },
    // (the fire of a room with no space for one: the tight hut, the room of an insula, the shack — a niche of clay by the wall)
    'fogo-canto': { name: 'Fogo de canto', w: 0.5, d: 0.5, h: 0.3, solid: 1, fire: 1, wall: 1, chao: 1, spots: beira },
    // ---- where a household eats, sits and grinds ----
    // (the Roman's narrow table against the wall and its bench: two sit on the bench along its front, facing the board, one at
    // the board's end — hand −1: the end on the other side)
    'mesa-parede': { name: 'Mesa de parede', w: 1.1, d: 0.85, h: 0.73, seat: 0.45, solid: 1, wall: 1, min: { comer: 2 }, spots: it => { const s = it.hand === -1 ? -1 : 1, nb = it.d / 2 - 0.18; return [
      { use: 'comer', a: -0.32 * s, n: nb, on: 1, back: 1 }, { use: 'comer', a: 0.17 * s, n: nb, on: 1, back: 1 }, { use: 'comer', a: (it.w / 2 - 0.18) * s, n: -it.d / 2 + 0.25, on: 1, along: 'a', back: s > 0 ? 1 : 0 },
      { use: 'acesso', a: -0.32 * s, n: it.d / 2 + 0.35 }, { use: 'acesso', a: 0.17 * s, n: it.d / 2 + 0.35 }, { use: 'acesso', a: (it.w / 2 + 0.35) * s, n: 0 }]; } },
    // (the Greek's bench at the back, in the door's line: the master's place, the loom's in a house that weaves)
    'banco-fundo': { name: 'Banco do fundo', w: 1.3, d: 0.5, h: 0.45, seat: 0.45, low: 1, wall: 1, spots: sentados('sentar', 0.65) },
    'mo-banco': { name: 'Mó no seu banco', w: 0.9, d: 0.5, h: 0.55, solid: 1, wall: 1, spots: front('moer', 0.4) },
    metate: { name: 'Metate', w: 0.6, d: 0.4, h: 0.3, solid: 1, wall: 1, chao: 1, spots: front('moer', 0.4) },
    // (what a family that lost its house brought with it, on a board over two stones: the shack's)
    'tabua-trouxa': { name: 'Tábua com a trouxa', w: 0.9, d: 0.45, h: 0.4, solid: 1, wall: 1, store: { dep: 'casa', key: 'pantry', cap: 12 }, spots: front('guardar') },
    // ---- the piece of each people, in the door's line (§5.2) ----
    // (the box-bed of the Nile: one sleeps on it, up its two steps; one prays before it, and a woman gives birth on it)
    'cama-altar': { name: 'Cama-altar', w: 1.7, d: 0.85, h: 0.67, lie: 0.67, low: 1, wall: 1, places: 1, spots: it => [{ use: 'deitar', a: 0, n: 0, on: 1, along: 'a' }, { use: 'parir', a: 0, n: 0, on: 1 }, { use: 'acesso', a: 0, n: it.d / 2 + 0.35 }, { use: 'acesso', a: it.w / 2 + 0.35, n: 0 }, { use: 'acesso', a: -(it.w / 2 + 0.35), n: 0 }, { use: 'rezar', a: -0.45, n: it.d / 2 + 0.45 }, { use: 'rezar', a: 0.45, n: it.d / 2 + 0.45 }] },
    'altar-miniaturas': { name: 'Altar das miniaturas', w: 1.1, d: 0.45, h: 0.62, solid: 1, wall: 1, spots: front('rezar', 0.4) },
    // (the white platform of the first cities: the couple sleeps on it, by day one sits on its edge)
    plataforma: { name: 'Plataforma', w: 1.9, d: 0.95, h: 0.3, low: 1, wall: 1, places: 2, chao: 1, spots: it => [{ use: 'deitar', a: 0, n: -it.d / 4, on: 1, along: 'a' }, { use: 'deitar', a: 0, n: it.d / 4, on: 1, along: 'a' }, { use: 'sentar', a: -it.w / 4, n: it.d / 2 - 0.2, on: 1 }, { use: 'sentar', a: it.w / 4, n: it.d / 2 - 0.2, on: 1 }, { use: 'acesso', a: -it.w / 4, n: it.d / 2 + 0.35 }, { use: 'acesso', a: it.w / 4, n: it.d / 2 + 0.35 }] },
    'poste-entalhado': { name: 'Poste entalhado', w: 0.15, d: 0.15, h: 1.85, solid: 1, free: 1, spots: nada },
    // (the painted trunk that carries the beam of an Egyptian's room)
    tronco: { name: 'Tronco pintado', w: 0.18, d: 0.18, h: 2.4, solid: 1, free: 1, spots: nada },
    // ---- on a wall, taking no floor: the plan keeps the wall for them (mount 'parede') ----
    'parede-oficio': { name: 'Parede do ofício', w: 1.1, d: 0.08, h: 1.0, y: 1.0, solid: 1, wall: 1, mount: 'parede', spots: nada },
    // (the house's spirits: one prays before them — before what stands under them, the stove, the brazier: frente, how deep that is —; where the body does not stand there, nobody: P.quadro)
    'quadro-larario': { name: 'Larário pintado', w: 1.1, d: 0.12, h: 1.0, y: 1.0, solid: 1, wall: 1, mount: 'parede', spots: reza },
    edicula: { name: 'Edícula', w: 1.1, d: 0.19, h: 1.1, y: 1.0, solid: 1, wall: 1, mount: 'parede', spots: reza },
    'regua-tacas': { name: 'Régua das taças', w: 1.4, d: 0.07, h: 0.3, y: 1.45, solid: 1, wall: 1, mount: 'parede', spots: nada },
    'nicho-bustos': { name: 'Nicho dos que foram', w: 1.25, d: 0.08, h: 0.8, y: 1.0, solid: 1, wall: 1, mount: 'parede', spots: nada },
    'parede-maos': { name: 'As mãos da casa', w: 1.8, d: 0.07, h: 1.3, y: 0.6, solid: 1, wall: 1, mount: 'parede', spots: nada },
    varal: { name: 'Varal', w: 1.2, d: 0.08, h: 0.1, y: 1.8, solid: 1, wall: 1, mount: 'parede', spots: nada },
    // ---- the court and the gallery of a tall block ----
    parapeito: { name: 'Parapeito', w: 1.0, d: 0.1, h: 0.95, solid: 1, free: 1, spots: nada },
    poco: { name: 'Poço', w: 0.8, d: 0.8, h: 0.66, solid: 1, free: 1, spots: it => [[0, 1], [0, -1], [1, 0], [-1, 0]].map(([a, n]) => ({ use: 'tirar', a: a * (it.w / 2 + 0.4), n: n * (it.d / 2 + 0.4) })) },
  });
  // (what who uses them does, for whoever draws them: the quern and the well worked standing or kneeling over them)
  Object.assign(In.USE_ST, { moer: 'low', tirar: 'low', parir: 'rest' });
  // (and whose work it is, for the posts of int-postos.js: the household's — a mill's own rule says its miller)
  for (const use of ['moer', 'tirar', 'parir']) In.postoUso(use, { papel: 'morador' });
})(window.G);
