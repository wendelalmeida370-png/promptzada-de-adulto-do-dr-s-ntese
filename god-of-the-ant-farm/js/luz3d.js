'use strict';
// ============================================================
//  Luz3D: the light inside a building, baked from its plan (the
//  interiors 2.0, D-650; the front P1 — planos/interiores-2-contrato.md,
//  D-700 to D-709). For each open inside, a volume of light: the sky
//  that comes in through its openings, the fire and the lamps — each
//  with its cause (G.Atmos.fire / lit, G.Dentro3D.fontes) —, the
//  walls in between; read where the sky's light is read (ceu3d.js,
//  gxVolAt beside gxLightAt), so the walls, the furniture, the people
//  and what they hold take the same light: the dark corner, the
//  bright window, the warm fire. Only seen: pure — the same plan and
//  the same sources, the same volume —; nothing here touches the
//  world, nor draws on any chance (the flicker of a flame is the
//  view's clock: performance.now).
//   · the sources: L.sources(b, plan) — what lights the inside now
//     and why (pure: it reads the world, writes nothing of it);
//   · the bake: L.bake(plan, src) — a volume of voxels in the lot's
//     frame (x, z from the lot's corner, y from the plinth's top, as
//     the plan's metres): two pictures of RGBA bytes — R the sky that
//     comes in (the root of its share of the open sky), G the fire
//     (the root of its light), B the light the sky throws back off
//     the floor and the walls, A in a room (1) or out of one (0); and
//     where the fire's light comes from (RGB) and how much from one
//     side (A). Done in pieces (L.job: a few milliseconds a frame), so
//     a palace never costs one frame what it costs in all;
//   · the sight: L.vista(plan, source, open) — the share of one flame
//     each cell of its storey sees, a wall and a shut leaf in its way
//     (the real lights have no walls of their own: D-1197);
//   · the drawing: L.frame(open) — the volumes of the insides the 3D
//     has open, in three slots of one picture (the atlas), and the
//     uniforms every lit material reads (R3.GX: gxVol, gxVolD, gxVolA,
//     gxVolB, gxVolF, gxVolK), L.vistaDe the sight of each real light
//     in rows of the same atlas; L.of(b) the volume drawn for a building,
//     L.at(X, Y, Z) the light at a point of the world (the eye that
//     gets used to the dark: ceu3d.js).
// ============================================================
(function (G) {
  const L = G.Luz3D = {};
  // the qualities' fields of the light inside (D-706, D-707): shine — the material of the insides with its sheen (the Alta and the
  // Ultra; the Lambert's in the Média and the Leve); lshadow — how many of the real lights of the flames have their picture of the
  // shadows (one in the Alta, two in the Ultra: fixed by the quality, or every material is made again)
  G.Realm.qualAdd('shine', { baixa: 0, media: 0, alta: 1, ultra: 1 });
  G.Realm.qualAdd('lshadow', { baixa: 0, media: 0, alta: 1, ultra: 2 });
  // (and lshmap, how many points a side that picture has: the edge of a horn's shadow on a wall was a staircase — L-2691g)
  G.Realm.qualAdd('lshmap', { baixa: 512, media: 512, alta: 1024, ultra: 1024 });
  // the atlas: three slots of 64 × 32 × 64 voxels one after the other along Z (one sampler for all, D-700)
  const AX = 64, AY = 32, AZ = 64, SLOTS = 3;
  const AV = AY + 8; // (and, in the first picture, eight rows over the voxels': the sight of each of the scene's real lights, D-1197)
  L.DIM = [AX, AY, AZ]; L.SLOTS = SLOTS;
  L.LAYER = 6; // (the layer of the insides' meshes: the flames' lights' pictures of the shadows read only it, D-707)
  // (the scales of the bake: the sky is a share of the open sky; the fire's light at a pace from a hearth is about 1)
  const VS0 = 0.5; // (the side of a voxel, where the lot allows: 0.5 m)
  const FIRE_REF = 3; // (the fire stored as the root of its light over this)
  const R0 = 0.85; // (how a flame's light falls: half at 0.85 m)
  const BOUNCE = 0.5; // (the share of the sky that comes in thrown back off the floor and the walls — a pale floor in the sun)
  // (a room is lit by its own walls: what comes in goes from face to face until it is spent, and that light is the same all over the room — it
  // grows with the openings and falls with the faces that drink it. CLARO: what a face gives back, a plastered wall, a painted one, a pale
  // floor; SALA: the most of it, in the open sky's share — the bright halls keep their shades —. A council's room of the Nile, three windows
  // under its ceiling at seven metres, had by noon a tenth of the light its own white walls give it: L-2634)
  const CLARO = 0.6; L.SALA = 0.1;
  // (and by night its flames the same way: a candle lights the wall it stands by, and that wall the room. FOGO_SALA: the most of it, in the fire's
  // measure. Without it the face of a doorway turned from every flame was a black hole, and a bedchamber black two paces from its candle: L-2539)
  L.FOGO_SALA = 0.06;
  // (and up to four times that where the walls are near — all that they do give back, L-2699i —: the one room of a common house gives back two to four times the measure of a bedchamber of a palace, and held to the hall's own ceiling its ladder and its benches
  // were as black as ink beside a fire, their dark wood turned from it: L-2946c. A: the faces of the room, in square metres — a house's room has fifty, the smallest of a palace over eighty)
  L.pequena = A => G.clamp((75 - A) / 20, 0, 1); // (1: a common house's one room; 0: a palace's smallest)
  L.fogoTeto = A => L.FOGO_SALA * (1 + 1.8 * L.pequena(A));
  // (and by day as the fire's: what comes in at a small window crosses three paces of floor and is on the wall across, and the wall gives it back — held to a hall's own ceiling, with its share of the sky read as a hall's, a poor
  // house at half past ten was a grey cave, darker than itself by night beside its fire: L-2946h. CEU_CASA: how much more of the sky a small room has than the bare opening lets in — its deep pale reveals, the street's wall lit across the way)
  // (FRESTA: what comes in with every opening shut — at the eaves, through the straw, between the boards of the door)
  L.FRESTA = 0.12; L.CEU_CASA = 1.6; L.ceuTeto = A => L.SALA * (1 + 4 * L.pequena(A));
  // ------------------------------ the sources, with their causes ------------------------------
  // (the colour of each light: the hearth's embers and flame, the oil lamp's, a candle's)
  const HEARTH = [1, 0.6, 0.3], LAMP = [1, 0.74, 0.44], CANDLE = [1, 0.8, 0.52];
  // the lights a building has burning now, in its plan's frame — each with its cause (why) and what it is (kind, the piece):
  // the fires of its hearths, kitchens, forges and kilns while the world has it burning (G.Atmos.fire: the family asleep, the
  // hearth is out), the lamps on their stands and the altar's flame with someone awake inside (G.Atmos.lit), and the lamps and
  // candles the decoration puts (G.Dentro3D.fontes, P5: each with its own cause). Pure: reads the world, writes nothing
  const FIRE_K = { lar: 1, 'fogo-chao': 0.9, fogao: 0.7, forno: 0.5, fogareiro: 0.45, braseiro: 0.6, 'forja-fogo': 1, 'forno-olaria': 0.6, fornalha: 0.5, 'fornalha-banho': 0.55,
    lareira: 0.9, 'forno-barro': 0.55, 'fogao-comal': 0.6, 'fogo-comprido': 1.2, 'lar-redondo': 1.3 };
  L.FIRE_K = FIRE_K;
  // the lamps: the light of each — its strength (forca), its reach (raio), its colour (cor), its flicker (tremor) — and the flame drawn
  // (chama: its size; kind: the flame the 3D draws, a candle's, a lamp's, a torch's, a brazier's — Build3D draws a candle's and a lamp's
  // at their own size: L-1882). Two kinds of entry:
  //   · a piece of the plan that is a lamp (peca: 1; y: its flame over the piece's top): the altar's flame, lit with someone awake inside
  //     (G.Atmos.lit); the lamp stand, lit with someone awake and with what its people burns in it — the stand of each people, its light
  //     the entry G.Atmos.luzPeca names (nada vem do nada: L-2252);
  //   · the light of a thing of the decoration (the thing's `luz` — G.Dentro3D, by what it burns —, else its model's name): the lamp of
  //     olive oil; the seal's and the whale's, which smokes and flickers; the oil with salt of the Nile, which burns clear and steady; the
  //     candle; the lantern of horn, a candle behind its panes; the torch of ocote; the brazier's embers (the light of each people, D-1012).
  // A wave's new lamp — the palace's candelabrum, the hanging lucerna — is a line here, with its model and its cause (G.Atmos)
  const LAMPS = {
    // (the stand of oil — the candelabrum's lucerna of clay, the bowl on the papyrus of the Nile —: a lamp's flame, L-1882; the altar's, a fire's)
    lampadario: { peca: 1, y: 0.02, forca: 0.55, raio: 8, cor: LAMP, tremor: 0.05, chama: 0.15, kind: 'lamparina' }, altar: { peca: 1, y: 0.1, forca: 0.4, raio: 7, cor: HEARTH, tremor: 0.09 },
    // (the stands that are not an oil lamp's: the candle of the north's post, the brazier on the column of the lake)
    'lampadario-vela': { y: 0.045, forca: 0.36, raio: 6, cor: CANDLE, tremor: 0.07, chama: 0.12, kind: 'vela' },
    // (alto: how high over the foot of its flame its real light stands. In a bowl the flame begins under the rim: its light at the height of a lamp's was four fingers over the clay,
    // and the bowl's own shade cut the room in two, the arms on the wall in the dark — L-2349b. brasa: the radius of the live coals in the bowl of the furniture's own)
    'lampadario-brasa': { y: -0.06, alto: 0.34, brasa: 0.135, forca: 0.6, raio: 8, cor: [1, 0.52, 0.24], tremor: 0.1, chama: 0.3, kind: 'braseira' },
    // (the brazier of state of a throne hall, a basin of burning wood: D-1220)
    'braseiro-estado': { peca: 1, y: 0.02, forca: 1.0, raio: 10, cor: [1, 0.56, 0.27], tremor: 0.12, chama: 0.5, kind: 'braseira' },
    // (the decoration's: oleo — its light goes down as the oil does, D-749)
    lamparina: { forca: 0.3, raio: 4.5, cor: LAMP, tremor: 0.05, chama: 0.15, kind: 'lamparina', oleo: 1 },
    'lamparina-foca': { forca: 0.32, raio: 4.5, cor: [1, 0.66, 0.36], tremor: 0.08, chama: 0.17, kind: 'lamparina', oleo: 1 },
    'lamparina-sal': { forca: 0.3, raio: 4.5, cor: [1, 0.78, 0.5], tremor: 0.035, chama: 0.15, kind: 'lamparina', oleo: 1 },
    vela: { forca: 0.2, raio: 3.5, cor: CANDLE, tremor: 0.07, chama: 0.12, kind: 'vela' },
    lanterna: { forca: 0.15, raio: 3.5, cor: [1, 0.72, 0.42], tremor: 0.02, chama: 0.1, kind: 'vela' },
    // (queda and real: how the torch's real light falls and how strong it is, as a wide fire's — D-1187)
    tocha: { forca: 0.62, raio: 8.5, cor: [1, 0.57, 0.27], tremor: 0.12, chama: 0.3, kind: 'tocha', queda: 1.25, real: 3 },
    braseira: { forca: 0.34, raio: 4, cor: [1, 0.44, 0.19], tremor: 0.05, chama: 0.2, kind: 'braseira' },
  };
  L.LAMPS = LAMPS;
  // (how high over the foot of a flame its real light stands: its own kind's, or a lamp's — lower in a noble house, whose lamps stand by the walls)
  L.lume = (s, nobre) => (s && s.alto) || (nobre ? 0.1 : 0.35);
  // (the wide fires — the brazier of state, the round hearth of the first cities, the long one of the north —: not a point but a bed of
  // embers with its tongues over it. r: its radius (a round one), or w and d its sides, as shares of the piece's; y: the embers' top, a share
  // of its height; n and alto: how many tongues and how tall (m); queda and real: how its real light falls and how strong it is — a wide
  // fire's light grows slowly near it and carries far: the marble at arm's length of a basin of fire is lit, never burnt white — D-1247)
  const LEITO = L.LEITO = { 'braseiro-estado': { r: 0.34, y: 0.97, n: 7, alto: 0.62, queda: 1.35, real: 3.4 }, 'lar-redondo': { r: 0.32, y: 0.46, n: 12, alto: 0.9, queda: 1.3, real: 5 },
    'fogo-comprido': { w: 0.86, d: 0.5, y: 0.5, n: 11, alto: 0.7, queda: 1.3, real: 4.6 } };
  const leito = (it, dy) => { const q = LEITO[it.kind]; if (!q) return null; const r = q.r ? q.r * Math.min(it.w, it.d) : 0; return { r, w: r ? r * 2 : q.w * it.w, d: r ? r * 2 : q.d * it.d, ry: it.ry || 0, y: it.h * q.y - dy, n: q.n, alto: q.alto, queda: q.queda, real: q.real }; };
  // (where the fire of a kitchen or of a house's hearth burns in its piece: the bed of its coals and, born of the coals or of the log on them, its tongues — in the piece's own frame, by the model that draws it (the
  // numbers of its workshop, arte/blender/moveis_fogo.py and moveis_casa.py) or by its kind. leito: the middle of the bed, how broad, how deep; sobe: how far it leans up out of a mouth that has no depth;
  // chamas: the foot of each tongue and how tall it may be, the pot's bottom over it; luz: where its real light stands, before the mouth, and forca how much of the fire comes out by it. The stove's flame burnt at the middle of its block, unseen, its mouth
  // a flat orange patch by day and by night, and the hearth's went through the pot: L-2349g. A fire with no line here burns as it did, at the middle of its piece)
  const BOCA = {
    fogao: it => { const z = it.d / 2; return { leito: [0, 0.195, z + 0.002, 0.38, 0.16], sobe: 1.2, chamas: [[-0.08, 0.17, z + 0.035, 0.18], [0.07, 0.16, z + 0.035, 0.13]], luz: [0, 0.34, z + 0.24], forca: 0.3 }; },
    forno: it => { const z = it.d / 2, y = it.h * 0.45; return { leito: [0, y + 0.056, z - 0.024, 0.25, 0.13], sobe: 1.05, chamas: [[0.03, y + 0.05, z + 0.005, 0.15]], luz: [0, y + 0.18, z + 0.24], forca: 0.3 }; },
    'forno-barro': it => { const z = it.d / 2; return { leito: [0, 0.332, z - 0.22, 0.29, 0.26], chamas: [[-0.05, 0.345, z - 0.27, 0.22], [0.06, 0.34, z - 0.2, 0.15]], luz: [0, 0.52, z + 0.2], forca: 0.4 }; },
    'fogao-comal': it => { const x = 0.336 - it.w / 2, y = it.h - 0.18; return { leito: [x, y + 0.012, 0, 0.36, 0.36], r: 0.18, chamas: [1.35, 3.44, 5.53].map((a, i) => [x + Math.cos(a) * 0.12, y + 0.03, Math.sin(a) * 0.12, 0.1 - i * 0.012]), luz: [x, y + 0.2, it.d / 2 + 0.15], forca: 0.5 }; },
  }, BOCA_DE = { // (and by the model that draws the piece, where its people's has its own)
    // (the brazier on its legs, a home's light where no wall has room for a torch: it burned in one small tongue at the middle of its height, over no coals at all — L-2946d)
    braseiro: it => { const k = Math.min(it.w, it.d) / 0.6; return { leito: [0, 0.35, 0, 0.36 * k, 0.34 * k], r: 0.18 * k, chamas: [[0.52, 0.13], [2.62, 0.15], [4.71, 0.13]].map(([t, h]) => [Math.cos(t) * 0.1 * k, 0.355, Math.sin(t) * 0.1 * k, h]), luz: [0, it.h + 0.3, 0] }; },
    'lareira-classico': () => ({ leito: [0, 0.15, 0, 0.98, 0.35], chamas: [[-0.29, 0.24, 0, 0.32], [-0.05, 0.24, 0.02, 0.13], [0.09, 0.23, 0.07, 0.12], [0.24, 0.24, -0.01, 0.36]], luz: [0, 0.5, 0.5] }),
    'lareira-grego': () => ({ leito: [0, 0.53, 0, 1.16, 0.37], chamas: [[-0.17, 0.59, 0, 0.3], [0.07, 0.59, 0.02, 0.37], [0.23, 0.57, -0.03, 0.22]], luz: [0, 0.86, 0.5] }),
    'lareira-romano': () => ({ leito: [0, 0.902, 0, 1.12, 0.37], chamas: [[-0.34, 0.9, 0, 0.27], [-0.14, 0.9, 0.03, 0.33], [0.04, 0.9, -0.02, 0.2]], luz: [0, 1.2, 0.5] }),
    'lar-romano-400': () => ({ leito: [0, 0.1, 0, 1.56, 0.62], chamas: [[-0.45, 0.13, 0.02, 0.42], [-0.02, 0.13, -0.03, 0.52], [0.38, 0.13, 0.03, 0.4]], luz: [0, 0.6, 0] }),
    'lar-romano-80': () => ({ leito: [0, 0.068, 0, 0.46, 0.74], chamas: [[-0.06, 0.11, 0, 0.42], [0.09, 0.1, 0.04, 0.3]], luz: [0, 0.5, 0] }),
  };
  // (the hearths of the houses, D-1542, say themselves where they burn: the anchor `fogo` of the model that draws the piece — the middle of its embers, how wide, how deep (rule 980); it speaks before
  // the numbers of the older workshop. Here, what a model cannot say — alto: its tallest tongue, the pot or the griddle over it; sobre: how far over the embers its real light stands, and luz, where from
  // the middle of the piece toward the room, a step off the wall it leans on; forca: how much of the fire comes out)
  // (largo: an open hearth — a bowl, a ring of stones, a corner of the floor — is no point, as a wide fire is not (LEITO): parte, how much of the piece's width its bed takes with the evening's wood in it, to the
  // foot of its rim; n and alto, its tongues; fino, how many more of them than a hall's fire has in the same room; queda and real, how its light falls and how strong it is. Three small tongues in the middle of a
  // bowl of two feet, and the light of one point a span over the lime, which it burnt white: L-2959c)
  const DA_CASA = { fogao: { alto: 0.13, roda: 0.11, sobre: 0.4, luz: 0.5, forca: 0.8 }, forno: { alto: 0.16, sobre: 0.2, luz: 0.7, forca: 0.35 }, 'forno-cupula': { alto: 0.13, sobre: 0.2, luz: 0.7, forca: 0.35 },
    'lareira-redonda': { alto: 0.46, sobre: 0.5, largo: { parte: 0.7, n: 9, alto: 0.54, fino: 1.3, queda: 1.3, real: 4 } }, 'tres-pedras': { alto: 0.22, sobre: 0.44, largo: { parte: 0.46, n: 8, alto: 0.16, fino: 1.2, queda: 1.3, real: 4 } },
    'fogo-chao': { alto: 0.26, sobre: 0.44, largo: { parte: 0.5, n: 7, alto: 0.42, fino: 1.3, queda: 1.3, real: 3.4 } }, 'lareira-baixa': { alto: 0.32, sobre: 0.48, luz: 0.3, largo: { parte: 0.66, n: 9, alto: 0.48, fino: 1.3, queda: 1.3, real: 4.4 } },
    'fogo-canto': { alto: 0.26, sobre: 0.44, luz: 0.35, forca: 0.9, largo: { parte: 0.56, n: 6, alto: 0.34, fino: 1.3, queda: 1.3, real: 3.4 } }, fogareiro: { alto: 0.18, sobre: 0.38, luz: 0.45, forca: 0.7 } };
  const daCasa = (it, anc) => { const q = DA_CASA[it.kind], a = q && anc ? anc.find(e => e.k === 'fogo') : null; if (!a) return null; const { x, y, z, w, d } = a, h = q.alto, g = q.largo, W = g ? it.w * g.parte : w, D = g ? it.d * g.parte : d;
    return { leito: [x, y + 0.012, z, W, D], r: g || Math.abs(w - d) < 0.02 ? Math.min(W, D) / 2 : 0, chamas: q.roda ? [1.35, 3.44, 5.53].map((t, i) => [x + Math.cos(t) * q.roda, y + 0.01, z + Math.sin(t) * q.roda, h * (1 - i * 0.12)])
      : [[x + w * 0.04, y + 0.01, z - d * 0.1, h], [x - w * 0.24, y + 0.005, z + d * 0.06, h * 0.78], [x + w * 0.26, y + 0.005, z + d * 0.14, h * 0.6]], luz: [x, y + q.sobre, q.luz || z], forca: q.forca || 1, largo: g || null }; };
  L.boca = (it, modelo, anc) => { const c = daCasa(it, anc); if (c) return c; const m = (modelo || '').replace(/^movel-/, ''), k = m && Object.keys(BOCA_DE).find(q => m.startsWith(q)), f = k ? BOCA_DE[k] : BOCA[it.kind]; return f ? f(it) : null; };
  L.sources = function (b, p) {
    const out = []; if (!b || !p || !p.items) return out;
    const At = G.Atmos; const fire = At && At.fire ? At.fire(b) : null; const lit = At && At.lit ? At.lit(b) : false; const salas = lit && At.salas ? At.salas(b) : null, na = it => !salas || salas.has(it.room); // (in a seat, only the rooms somebody is up in, and the hall while it is kept: L-2349h)
    const lvY = lv => { const l = p.levels.find(q => q.lv === lv); return l ? l.y : 0; };
    for (const it of p.items) {
      // (the fire of a seat's hall — the long one, the round hearth — burns its wood while someone is up in it, whoever cooks: G.Atmos.luzPeca, L-2587, L-2671)
      if (it.fire) { const fr = fire || (lit && na(it) && At.luzPeca && LEITO[it.kind] && At.luzPeca(b, it.kind)) || null; if (!fr) continue; const k = (FIRE_K[it.kind] || 0.5) * (fr.k || (fire ? 1 : 0.75));
        out.push({ x: it.x, y: lvY(it.lv) + (it.y || 0) + Math.min(it.h, 0.6), z: it.z, lv: it.lv, forca: k, raio: 7 + 3 * k, cor: HEARTH, tremor: 0.12, why: fr.why, kind: it.kind, id: it.id, sala: it.room, fire: 1, leito: leito(it, Math.min(it.h, 0.6)) }); continue; }
      const lp = LAMPS[it.kind]; if (!lp || !lp.peca || !lit || !na(it)) continue;
      // (the stand burns what its people burns in it — its oil, its candle, its embers —, or it is dark: L-2252; the altar's flame as before)
      const q = At && At.luzPeca ? At.luzPeca(b, it.kind) : undefined; if (q === null) continue; const lm = (q && LAMPS[q.luz]) || lp; const sobe = Number.isFinite(lm.y) ? lm.y : lp.y;
      out.push({ x: it.x, y: lvY(it.lv) + (it.y || 0) + it.h + sobe, z: it.z, lv: it.lv, forca: lm.forca, raio: lm.raio, cor: lm.cor, tremor: lm.tremor, why: q ? q.why : 'acordado', kind: lm.kind || it.kind, id: it.id, sala: it.room, fire: 0, chama: lm.chama || 0, alto: lm.alto || 0, brasa: lm.brasa || 0, luz: q ? q.luz : it.kind, leito: leito(it, it.h + sobe) });
    }
    // (the decoration's lamps and candles, P5: in the lot's frame, each with its cause; on the storey whose floor is under it — the flame
    // it is (kind, chama) and its light (luz) the G.Luz3D.LAMPS's, D-1012)
    const D = G.Dentro3D && G.Dentro3D.fontes ? G.Dentro3D.fontes(b) : null;
    if (D) for (const f of D) { let lv = p.levels[0].lv, ly = -1e9; for (const l of p.levels) if (l.y <= f.y + 0.05 && l.y > ly) { ly = l.y; lv = l.lv; }
      out.push({ x: f.x, y: f.y, z: f.z, lv, forca: f.forca, raio: f.raio || 5, cor: f.cor || LAMP, tremor: f.tremor || 0.05, why: f.why || 'decoracao', kind: f.kind || 'lamparina', id: f.id !== undefined ? f.id : 'd' + out.length, fire: 0, chama: f.chama || 0, luz: f.luz || f.kind || 'lamparina', modelo: f.modelo || '', queda: (LAMPS[f.luz] || {}).queda || 0, real: (LAMPS[f.luz] || {}).real || 0, fora: f.fora || null, alto: f.alto || 0 }); }
    return out;
  };
  // (what the volume depends on: the sources lit — each with all the bake reads of it: where it is, its strength, its reach, its colour and
  // its flicker; the lamp of the Nile that loses its salt keeps its strength and changes its colour, the lamp put at another free point of
  // its table keeps its id: L-2256 —, and which of the plan's doors stand open — the sky comes in through them)
  const sig1 = s => `${s.id}:${s.forca.toFixed(2)}:${s.raio.toFixed(1)}:${s.cor.map(c => c.toFixed(2)).join('/')}:${s.tremor.toFixed(3)}:${s.x.toFixed(2)}/${s.y.toFixed(2)}/${s.z.toFixed(2)}`;
  L.sig = (src, open) => src.map(sig1).join(',') + '|' + (open || '');
  // ------------------------------ the bake ------------------------------
  const C = () => G.Interiors.CELL;
  // (the cells one stands in or over: inside a room)
  const INSIDE = c => { const K = C(); return c === K.FLOOR || c === K.SOLID || c === K.LOW || c === K.STAIR || c === K.DOOR || c === K.VOID || c === K.LOWROOF || c === K.HATCH; };
  // (a court open to the sky: no storey over it has a floor there)
  function courtOpen(p) {
    const c = p.shell && (p.shell.court || (p.shell.roof && p.shell.roof.court)); if (!c) return null; const g = p.grid, F = C().FLOOR;
    for (const l of p.levels) { if (l.lv <= 0) continue; const lg = g.lv[l.lv]; if (!lg) continue;
      for (let z = Math.max(0, Math.floor(c[1] / g.cs)); z < Math.min(g.n, Math.ceil(c[3] / g.cs)); z++) for (let x = Math.max(0, Math.floor(c[0] / g.cs)); x < Math.min(g.n, Math.ceil(c[2] / g.cs)); x++) if (lg[z * g.n + x] === F) return null; }
    return c;
  }
  // (everywhere a plan stands open to the sky: that court; every room the plan itself marks open — a temple's court, the yard round a
  // cella, a garth — with no floor of a storey above over it; and the depth of a wall at a way between two such places, a pylon's gate.
  // Read as rooms, they had no window to be lit by: a temple's court went black the moment its inside opened — L-2566)
  function openAir(p) {
    const g = p.grid, K = C(), cs = g.cs, out = []; const c0 = courtOpen(p); if (c0) out.push(c0);
    const over = r => p.levels.some(l => { const lg = l.lv > 0 && g.lv[l.lv]; if (!lg) return false; for (let z = Math.max(0, Math.floor(r[1] / cs)); z < Math.min(g.n, Math.ceil(r[3] / cs)); z++) for (let x = Math.max(0, Math.floor(r[0] / cs)); x < Math.min(g.n, Math.ceil(r[2] / cs)); x++) if (lg[z * g.n + x] === K.FLOOR) return true; return false; });
    for (const m of p.rooms) if (m.open && m.lv === 0 && !m.circ && !over(m.r)) out.push(m.r);
    if (!out.length) return out; const lg = g.lv[0], rooms = out.slice();
    const sky = (x, z) => { const i = Math.floor(x / cs), j = Math.floor(z / cs); return i < 0 || j < 0 || i >= g.n || j >= g.n || lg[j * g.n + i] === K.OUT || rooms.some(r => x > r[0] && x < r[2] && z > r[1] && z < r[3]); };
    for (const h of p.holes) { const w = p.walls[h.wall]; if (!w || w.lv !== 0 || !(h.door >= 0)) continue; const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len;
      const cx = w.a[0] + tx * h.at, cz = w.a[1] + tz * h.at, o = w.t / 2 + 0.2; if (!sky(cx - tz * o, cz + tx * o) || !sky(cx + tz * o, cz - tx * o)) continue;
      const X = Math.abs(tx) * h.w / 2 + Math.abs(tz) * w.t / 2, Z = Math.abs(tz) * h.w / 2 + Math.abs(tx) * w.t / 2; out.push([cx - X - 0.05, cz - Z - 0.05, cx + X + 0.05, cz + Z + 0.05]); }
    return out;
  }
  const under = (air, x, z) => { for (const r of air) if (x > r[0] && x < r[2] && z > r[1] && z < r[3]) return true; return false; };
  // ------------------------------ the smoke's mouth ------------------------------
  // where the roof of a house is open to the sky over its fire (In.CASA.boca: the north's, the first cities' — §2.6, §2.7), in the words of a hall's lantern (r, y, y1, yc, aba): asked here by who
  // draws it from under, who lights the room by it, the rain, the eye that looks up. Only in the roofs the shell can open — two slopes, a round hut's cone —; a hall with a lantern has the lantern.
  // It is on the ridge; where a loft reaches under the ridge and the fire burns by its edge, it slides down the fire's own slope till the light clears the boards: the ray falls on the hearth, not on the bedding.
  // Its sill stands over the roof as thick as the street has it (GROSSO: Build3D's gableRoof, its shellRound), and base is the floor its light falls to; luz: its little patch of sky counts so many
  // times, for the eye to find the hearth lit by it (a lantern's does too: L.LANTERN)
  const BOCAS = new WeakMap(), GROSSO = { turfa: 0.26, palha: 0.4, 'palha-conica': 0.35 };
  L.FUMEIRO = { sobra: 0.2, vao: 0.16, luz: 6 };
  L.fumeiro = function (p) {
    if (!p || !p.shell) return []; let F = BOCAS.get(p); if (F) return F; F = [];
    const sh = p.shell, R = sh.roof || {}, In = G.Interiors, CS = In && In.CASA, cone = sh.kind === 'round', h = R.h || 0;
    if (CS && CS.boca && !(p.lanternas && p.lanternas.length) && !sh.court && !R.court && h > 0.3 && (cone || (sh.r && R.kind !== 'quatro-aguas' && R.kind !== 'plano'))) for (const q of CS.boca(p)) {
      const i = R.along === 'z' ? 0 : 1, m = cone ? 0 : (sh.r[i] + sh.r[i + 2]) / 2, meia = cone ? sh.r : (sh.r[i + 2] - sh.r[i]) / 2, a = (q.r[2] - q.r[0]) / 2, c = [(q.r[0] + q.r[2]) / 2, (q.r[1] + q.r[3]) / 2], T = (GROSSO[R.kind] || 0.16) * Math.hypot(h, meia) / meia;
      const chao = () => { let b = null; for (const l of p.levels) if (l.kind !== 'terraco' && l.kind !== 'porao' && l.y < q.y - 0.5 && (!b || l.y > b.l.y)) { const A = [l.area, ...(l.areas || [])].find(r => r && c[0] > r[0] - a && c[0] < r[2] + a && c[1] > r[1] - a && c[1] < r[3] + a); if (A) b = { l, A }; } return b; };
      let b = chao(); if (!b) continue; const f = p.items.filter(it => it.lv === (p.entryLv || 0) && (In.ITEMS[it.kind] || {}).fire).sort((x, z) => Math.hypot(x.x - c[0], x.z - c[1]) - Math.hypot(z.x - c[0], z.z - c[1]))[0], fv = f && (i ? f.z : f.x);
      // (across the ridge, toward the fire, as far as the loft's edge — and never past the fire)
      if (!cone && f && b.l.lv !== f.lv && Math.abs(fv - m) > 0.05) { const lado = fv > m ? 1 : -1, alvo = (lado > 0 ? b.A[i + 2] : b.A[i]) + lado * (a + 0.02), S = p.rooms[f.room].r; if (lado * (alvo - m) > 0 && lado * (fv - alvo) > -0.4 && alvo - a > S[i] + 0.1 && alvo + a < S[i + 2] - 0.1) { c[i] = alvo; b = chao() || b; } }
      const d = cone ? 0 : Math.abs(c[i] - m), em = v => sh.eave + h * Math.max(0, 1 - v / meia), y1 = em(Math.max(0, d - a)) + T + L.FUMEIRO.sobra, sala = p.rooms.findIndex(k => k.lv === b.l.lv && c[0] > k.r[0] && c[0] < k.r[2] && c[1] > k.r[1] && c[1] < k.r[3]); // (over the boards of a loft all the same, the light is the loft's: none of it goes through them)
      F.push({ room: sala < 0 ? q.room : sala, r: [c[0] - a, c[1] - a, c[0] + a, c[1] + a], y: em(d + a) - 0.25, y1, yc: y1 + L.FUMEIRO.vao, aba: q.aba, base: b.l.y, luz: L.FUMEIRO.luz, cone });
    }
    BOCAS.set(p, F); return F;
  };
  // the openings of a plan the sky comes in through: every window, arch and open way of a wall with the open air on one side
  // (the street, a court open to the sky), and every door of one standing open (open: the doors' ids, a set) — each cut in
  // patches of half a metre or so, on the room's face of the wall: [x, y, z, area, nx, nz (into the room), lv]
  L.LANTERN = 1.8; // (a lantern's sky: 0.7 of it past the cap and the posts — and drawn 2.6 times stronger than the sum gives, for the eye to find the hall lit by it)
  L.PORCH = 1.1; // (what a door under a porch gives of its sky: the roof takes half, the sunlit court throws as much back)
  const PORCH = { portico: 1, pronaos: 1, peristilo: 1, plataforma: 1, galeria: 1 };
  function skyPatches(p, open, air) {
    const por = p.rooms.filter(m => PORCH[m.fn]), varanda = (lv, x, z) => por.some(m => m.lv === lv && x > m.r[0] - 0.05 && x < m.r[2] + 0.05 && z > m.r[1] - 0.05 && z < m.r[3] + 0.05);
    const g = p.grid, n = g.n, cs = g.cs, K = C(); const out = [];
    const at = (lv, x, z) => { const lg = g.lv[lv]; const i = Math.floor(x / cs), j = Math.floor(z / cs); if (!lg || i < 0 || j < 0 || i >= n || j >= n) return K.OUT; return lg[j * n + i]; };
    const outside = (lv, x, z) => { const c = at(lv, x, z); return c === K.OUT || under(air, x, z); };
    const lvY = lv => { const l = p.levels.find(q => q.lv === lv); return l ? l.y : 0; };
    for (const h of p.holes) {
      const w = p.walls[h.wall]; if (!w) continue; const d = h.door >= 0 ? p.doors[h.door] : null;
      if (d && d.kind !== 'vao' && d.kind !== 'grade' && !(open && open.has(d.id))) continue; // (a shut leaf: no sky through it)
      const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len; let nx = -tz, nz = tx;
      const cx = w.a[0] + tx * h.at, cz = w.a[1] + tz * h.at; const o = w.t / 2 + 0.2;
      let oA = outside(w.lv, cx + nx * o, cz + nz * o), oB = outside(w.lv, cx - nx * o, cz - nz * o), k = 1; if (oA && oB) continue;
      if (oA === oB) { oA = varanda(w.lv, cx + nx * o, cz + nz * o); oB = varanda(w.lv, cx - nx * o, cz - nz * o); if (oA === oB) continue; k = L.PORCH; } // (between two rooms: only a porch, all columns and air, lends its sky to the hall behind it — L-2552)
      if (oA) { nx = -nx; nz = -nz; } // (into the room)
      const nu = Math.max(1, Math.round(h.w / 0.55)), nv = Math.max(1, Math.round(h.h / 0.6)); const a = k * h.w * h.h / (nu * nv); const y0 = lvY(w.lv) + (h.sill || 0);
      // (a window as tall as two storeys with a room on each of them behind it — the palaces' study and the chamber over it, D-1082: its part
      // over the upper floor is the upper room's; all of it lit the lower one, and the chamber was as dark as a cellar at noon: L-2321)
      const up = p.levels.find(q => q.lv === w.lv + 1 && q.y < y0 + h.h), uc = up ? at(up.lv, cx + nx * o, cz + nz * o) : K.OUT, alto = up && uc !== K.OUT && uc !== K.VOID && uc !== K.WALL;
      for (let u = 0; u < nu; u++) { const s = -h.w / 2 + h.w * (u + 0.5) / nu; const x = cx + tx * s + nx * w.t / 2, z = cz + tz * s + nz * w.t / 2;
        for (let v = 0; v < nv; v++) { const y = y0 + h.h * (v + 0.5) / nv; out.push([x, y, z, a, nx, nz, alto && y > up.y ? up.lv : w.lv, u]); } }
    }
    // (the lantern over a hall's hearth — p.lanternas, D-1245: the opening in patches at its lower rim, looking down (the ninth number, the
    // normal's y). What comes in at the lantern's open sides goes down its shaft, less the deeper it is; the plan is the volume's key, so
    // the lantern needs no word in its signature)
    const doTeto = q => { const m = p.rooms[q.room], W0 = q.r[2] - q.r[0], D0 = q.r[3] - q.r[1], A0 = W0 * D0; if (!m) return;
      const k = (q.luz || 1) * Math.min(1, (W0 + D0) * (q.yc - q.y1) / A0) * L.LANTERN / (1 + 0.25 * (q.y1 - q.y) / Math.min(W0, D0)); const n0 = 3;
      for (let i = 0; i < n0; i++) for (let j = 0; j < n0; j++) out.push([q.r[0] + W0 * (i + 0.5) / n0, q.y, q.r[1] + D0 * (j + 0.5) / n0, A0 * k / (n0 * n0), 0, 0, m.lv, i, -1]); };
    for (const q of p.lanternas || []) doTeto(q); for (const q of L.fumeiro(p)) doTeto(q); // (and the smoke's mouth of a house: the same words, in small)
    return out;
  }
  // the light each room of a plan throws from wall to wall (its share of the open sky's, the same all over it): what its openings let in —
  // and what it is lent through the ways standing open, by the room beyond — over what its faces drink and its openings let out again. The
  // same of its flames' light (src), in the fire's measure: kf.
  // → [{ r, lv, k, kf }], the rooms closed to the sky only. Pure
  const largo = m => Math.max(0.1, (m.r[2] - m.r[0]) * (m.r[3] - m.r[1]));
  L.salas = function (p, patches, open, src) {
    patches = patches || skyPatches(p, open || new Set(), openAir(p));
    const R = p.rooms.filter(m => !m.open).map(m => { const l = p.levels.find(q => q.lv === m.lv); const w = m.r[2] - m.r[0], d = m.r[3] - m.r[1], h = m.h || (l && l.h) || 2.6; return { r: m.r, lv: m.lv, A: Math.max(1, 2 * w * d + 2 * (w + d) * h), f: 0, E: 0, k: 0, g: 0, G: 0, kf: 0, v: [] }; });
    // (the smallest room a point is in: a passage marked inside a hall is itself)
    const de = (lv, x, z) => { let b = null; for (const q of R) if (q.lv === lv && x > q.r[0] - 0.05 && x < q.r[2] + 0.05 && z > q.r[1] - 0.05 && z < q.r[3] + 0.05 && (!b || largo(q) < largo(b))) b = q; return b; };
    const cs = p.grid.cs; for (const P of patches) { const q = de(P[6], P[0] + P[4] * cs, P[2] + P[5] * cs); if (q) q.f += P[3]; }
    for (const s of src || []) { const q = de(s.lv, s.x, s.z) || [[0.4, 0], [-0.4, 0], [0, 0.4], [0, -0.4]].map(d => de(s.lv, s.x + d[0], s.z + d[1])).find(Boolean); if (q) q.g += 4 * Math.PI * R0 * R0 * s.forca; } // (all a flame gives, every way: its fall is forca · R0² / d²; one on a bracket at a wall's face, the room's beside it)
    for (const h of p.holes) { const w = p.walls[h.wall], d = h.door >= 0 ? p.doors[h.door] : null; if (!w || (d && d.kind !== 'vao' && d.kind !== 'grade' && !(open && open.has(d.id)))) continue;
      const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len, o = w.t / 2 + 0.2, x = w.a[0] + tx * h.at, z = w.a[1] + tz * h.at; const a = de(w.lv, x - tz * o, z + tx * o), c = de(w.lv, x + tz * o, z - tx * o); if (a && c && a !== c) { const s = h.w * h.h; a.v.push([c, s]); c.v.push([a, s]); } }
    // (a loft is open to the room under it over its edge — the rail —: what the one has the other shares. Without it every loft of the north and of the first cities was a black hole over the hearth, at noon as by night: L-2946b)
    for (const w of p.walls) { const l = w.kind === 'guarda-corpo' && p.levels.find(q => q.lv === w.lv && q.kind === 'jirau'); if (!l) continue; const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, nx = -(w.b[1] - w.a[1]) / len * 0.3, nz = (w.b[0] - w.a[0]) / len * 0.3, x = (w.a[0] + w.b[0]) / 2, z = (w.a[1] + w.b[1]) / 2;
      const i = de(w.lv, x + nx, z + nz) ? 1 : -1, a = de(w.lv, x + nx * i, z + nz * i), c = de(w.lv - 1, x - nx * i, z - nz * i); if (a && c && a !== c) { const s = len * l.h; a.v.push([c, s]); c.v.push([a, s]); } }
    for (let n = 0; n < 12; n++) for (const q of R) { let e = q.f, g = q.g, m = q.A * (1 - CLARO) + q.f; for (const [c, s] of q.v) { e += c.E * s; g += c.G * s; m += s; } q.E = e / m; q.G = g / m; }
    for (const q of R) { q.k = q.E * CLARO; q.kf = q.G * CLARO; } return R;
  };
  // (how light a room is by its own openings, its doors shut: the share of the open sky's its walls give each other at noon — a hall of tall
  // windows near a half, one lit from under its ceiling a tenth or less —; kept by plan. Pure)
  const claras = new WeakMap();
  L.clara = function (p, m) { let R = claras.get(p); if (!R) claras.set(p, R = L.salas(p, null, null)); const q = R.find(r => r.lv === m.lv && r.r === m.r); return q ? Math.min(1, q.k * L.SKY_GAIN) : 1; };
  // ------------------------------ what each flame sees (D-1197) ------------------------------
  // (what stops the light on a storey, cell by cell: 1 the masonry and the open air; 2 and 3 the two halves of a doorway whose leaf is shut — the leaf
  // hangs in the middle of its wall, and the near half of the opening is still its room's —; 4 a tall piece, a column. A window on the open air is no
  // wall: its reveal is its room's, and what goes through it is gone; one between two rooms is, as no height is told here)
  function tapa(p, lv, open) {
    const g = p.grid, K = C(), n = g.n, cs = g.cs, lg = g.lv[lv], T = new Uint8Array(n * n); for (let q = 0; q < n * n; q++) if (lg[q] === K.WALL || lg[q] === K.OUT) T[q] = 1;
    // (the flight's cells, written over the wall it climbs beside, opened that wall from the kitchen to the guards' room)
    const cada = (x0, z0, x1, z1, f) => { for (let j = Math.max(0, Math.floor(z0 / cs)); j <= Math.min(n - 1, Math.floor(z1 / cs)); j++) for (let i = Math.max(0, Math.floor(x0 / cs)); i <= Math.min(n - 1, Math.floor(x1 / cs)); i++) f(j * n + i, (i + 0.5) * cs, (j + 0.5) * cs); };
    for (const it of p.items) if (it.lv === lv && it.h >= 2.4 && !it.low && !it.niche) for (const r of it.parts && it.parts.length ? it.parts : [it.r]) cada(r[0], r[1], r[2], r[3], (q, x, z) => { if (!T[q] && x > r[0] && x < r[2] && z > r[1] && z < r[3]) T[q] = 4; });
    for (const w of p.walls) { if (w.lv !== lv || w.ring) continue; const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len, c = Math.max(w.t / 2, cs / 2 + 1e-3); cada(Math.min(w.a[0], w.b[0]) - c, Math.min(w.a[1], w.b[1]) - c, Math.max(w.a[0], w.b[0]) + c, Math.max(w.a[1], w.b[1]) + c, (q, x, z) => {
      if (T[q] || (lg[q] !== K.STAIR && lg[q] !== K.HATCH && lg[q] !== K.VOID)) return; const u = (x - w.a[0]) * tx + (z - w.a[1]) * tz; if (u < 0 || u > len || Math.abs((z - w.a[1]) * tx - (x - w.a[0]) * tz) > c || p.holes.some(h => h.wall === w.id && Math.abs(u - h.at) <= h.w / 2)) return; T[q] = 1; }); }
    // (the walls of a hall as high as two storeys are of the storey its floor is on: this one's cells know nothing of them, and the lamp of the chamber
    // upstairs lit the upper half of the council's room through them, a band as sharp as a rule along its walls)
    const chao = p.levels.find(q => q.lv === lv).y; for (const w of p.walls) { const b = w.lv !== lv && p.levels.find(q => q.lv === w.lv); if (!b || b.y > chao || b.y + w.h < chao + 0.8 || !g.lv[w.lv]) continue; const lo = g.lv[w.lv], len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len, c = Math.max(w.t / 2, cs / 2 + 1e-3) + cs * 0.5;
      cada(Math.min(w.a[0], w.b[0]) - c, Math.min(w.a[1], w.b[1]) - c, Math.max(w.a[0], w.b[0]) + c, Math.max(w.a[1], w.b[1]) + c, (q, x, z) => { if ((lo[q] === K.WALL || lo[q] === K.DOOR) && Math.abs((z - w.a[1]) * tx - (x - w.a[0]) * tz) <= c) T[q] = 1; }); }
    const fora = (x, z) => { const i = Math.floor(x / cs), j = Math.floor(z / cs); return i < 0 || j < 0 || i >= n || j >= n || lg[j * n + i] === K.OUT; };
    for (const h of p.holes) { const w = p.walls[h.wall]; if (!w || w.lv !== lv) continue; const d = h.door >= 0 ? p.doors[h.door] : null, jan = h.kind === 'janela', shut = !!d && d.kind !== 'vao' && d.kind !== 'grade' && !(open && open.has(d.id)); if (!jan && !shut) continue;
      const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / len, tz = (w.b[1] - w.a[1]) / len, cx = w.a[0] + tx * h.at, cz = w.a[1] + tz * h.at, ht = Math.max(w.t / 2, cs / 2 + 1e-3), o = ht + 0.2;
      if (jan && !fora(cx - tz * o, cz + tx * o) && !fora(cx + tz * o, cz - tx * o)) continue;
      const a = h.w / 2 + (jan ? 0 : cs * 0.75), c = ht + (jan ? 0 : cs * 0.75), X = Math.abs(tx) * a + Math.abs(tz) * c, Z = Math.abs(tz) * a + Math.abs(tx) * c, reto = Math.abs(tx) < 1e-6 || Math.abs(tz) < 1e-6, vao = [];
      cada(cx - X, cz - Z, cx + X, cz + Z, (q, x, z) => { const u = (x - cx) * tx + (z - cz) * tz, v = (z - cz) * tx - (x - cx) * tz; if (Math.abs(u) > a || Math.abs(v) > c) return; if (jan) { if (lg[q] === K.WALL) T[q] = 0; } else if (lg[q] === K.DOOR) { T[q] = v < 0 ? 2 : 3; vao.push(q); } });
      // (an opening a cell deep, or aslant to the plan's cells, has no halves: all of it is wall)
      const m = Math.abs(tx) > 0.5 ? n : 1, porta = q => T[q] === 2 || T[q] === 3; for (const q of vao) if (!reto || !(porta(q + m) || porta(q - m))) T[q] = 1; }
    return T;
  }
  // (the storey over a storey, and how high its floor is: past it only a place open to the ceiling is still the lower one's — storeyAt)
  const porCima = (p, l) => p.levels.reduce((a, q) => (q.y > l.y + 0.5 && (!a || q.y < a.y) ? q : a), null);
  // the sight of a flame: a real light has no walls of its own. Only the first of them, in the Alta and the Ultra, have a picture of the shadows;
  // the others asked the volume «is any fire here?», and in a room with a lamp of its own the lamp of the room next door came whole through the
  // wall, in long bands over the floor and the bed (L-2586). So each has the share of itself that every cell of its storey sees — a cell is a quarter
  // of a metre, the plan's own —, over a window of VN cells a side round it. Each cell takes it from the two a step nearer the flame, by where its line
  // to it goes between them, ring after ring outward: one pass over the plan; and its shades grow softer the farther they go, as a flame's do. The
  // columns throw theirs, whether the light has its picture or not. A byte a cell: 0 the masonry (no one looks from there), else 1 to 127, and 128
  // more where the place is open past the next storey's floor. Pure
  const VN = 128, VR = 18; L.VN = VN; // (thirty-two metres; how far a flame's light goes: FX3D's reach, the wide fires')
  // (T: what stops the light there, when it is already known — a building's lamps ask for the same storey and the same doors one after the other)
  L.tapa = tapa;
  L.vista = function (p, s, open, T) {
    const g = p.grid, K = C(), n = g.n, cs = g.cs, l = p.levels.find(q => q.lv === s.lv); if (!l || !g.lv[s.lv]) return null;
    T = T || tapa(p, s.lv, open); const at = (i, j) => (i < 0 || j < 0 || i >= n || j >= n ? 1 : T[j * n + i]), cego = c => c === 1 || c === 4;
    // (the flame on its bracket, or in a niche, is in a wall's cell: it is seen from the nearest place out of the masonry)
    let x0 = s.x, z0 = s.z; if (at(Math.floor(x0 / cs), Math.floor(z0 / cs))) { let best = 1e9; const ci = Math.floor(s.x / cs), cj = Math.floor(s.z / cs); for (let j = cj - 4; j <= cj + 4; j++) for (let i = ci - 4; i <= ci + 4; i++) { if (at(i, j)) continue; const X = (i + 0.5) * cs, Z = (j + 0.5) * cs, d = (X - s.x) ** 2 + (Z - s.z) ** 2; if (d < best) { best = d; x0 = X; z0 = Z; } } if (best > 1e8) return null; }
    const lx = x0 / cs, lz = z0 / cs, ci = Math.floor(lx), cj = Math.floor(lz), i0 = n <= VN ? 0 : G.clamp(ci - VN / 2, 0, n - VN), k0 = n <= VN ? 0 : G.clamp(cj - VN / 2, 0, n - VN), i1 = Math.min(n, i0 + VN) - 1, k1 = Math.min(n, k0 + VN) - 1;
    const V = new Float32Array(VN * VN); V[(cj - k0) * VN + ci - i0] = 1;
    // (what comes to a cell of the kind c from the cell (i, j): nothing out of the masonry, nor from one side of a leaf to the other)
    const vem = (i, j, c) => { const q = at(i, j); return cego(q) || (q && c && q !== c) ? 0 : V[(j - k0) * VN + i - i0]; };
    const casa = (i, j) => { if (i < i0 || j < k0 || i > i1 || j > k1) return; const c = at(i, j); if (cego(c)) return; const di = i - ci, dj = j - cj, ai = Math.abs(di), aj = Math.abs(dj), si = Math.sign(di), sj = Math.sign(dj); let v;
      // (never between two cells of masonry that meet at a corner)
      if (ai === aj) v = cego(at(i - si, j)) && cego(at(i, j - sj)) ? 0 : vem(i - si, j - sj, c);
      else if (ai + aj === 1) v = vem(ci, cj, c);
      else if (ai > aj) { const t = (j + 0.5 - lz) / (i + 0.5 - lx) * si, st = t < 0 ? -1 : 1, f = Math.min(1, Math.abs(t)); v = (1 - f) * vem(i - si, j, c) + (cego(at(i - si, j)) && cego(at(i, j - st)) ? 0 : f * vem(i - si, j - st, c)); }
      else { const t = (i + 0.5 - lx) / (j + 0.5 - lz) * sj, st = t < 0 ? -1 : 1, f = Math.min(1, Math.abs(t)); v = (1 - f) * vem(i, j - sj, c) + (cego(at(i, j - sj)) && cego(at(i - st, j)) ? 0 : f * vem(i - st, j - sj, c)); }
      V[(j - k0) * VN + i - i0] = v; };
    for (let r = 1, R = Math.ceil(VR / cs); r <= R; r++) { for (let k = -r; k <= r; k++) { casa(ci + k, cj - r); casa(ci + k, cj + r); } for (let k = 1 - r; k < r; k++) { casa(ci - r, cj + k); casa(ci + r, cj + k); } }
    const up = porCima(p, l), ug = up && g.lv[up.lv], d = new Uint8Array(VN * VN);
    for (let j = k0; j <= k1; j++) for (let i = i0; i <= i1; i++) { const c = at(i, j), q = (j - k0) * VN + i - i0, v = V[q]; if (cego(c) || (c && !v)) continue; const u = ug ? ug[j * n + i] : K.VOID; d[q] = 1 + Math.round(Math.min(1, v) * 126) + (u === K.VOID || u === K.OUT ? 128 : 0); }
    // (a cell of masonry whose middle is past the face of a wall, inside a room: its strip there is the room's, and sees what the room's own next cell does — left as
    // masonry, the strip took the sight of the room beyond the wall, and a thread as black as ink ran down the corner: L-2691f)
    for (const m of p.rooms) { if (m.lv !== s.lv) continue; const [x0, y0, x1, y1] = m.r, da = q => Math.floor(q / cs), beira = (i, j) => { if (i < i0 || j < k0 || i > i1 || j > k1 || at(i, j) !== 1) return; const x = (i + 0.5) * cs, z = (j + 0.5) * cs; if (x < x0 || x > x1 || z < y0 || z > y1) return;
        const a = x - x0 < cs / 2 ? 1 : x1 - x < cs / 2 ? -1 : 0, c = z - y0 < cs / 2 ? 1 : y1 - z < cs / 2 ? -1 : 0; if (!a && !c) return; const u = i + a, w = j + c; if (u >= i0 && w >= k0 && u <= i1 && w <= k1 && !at(u, w)) d[(j - k0) * VN + i - i0] = d[(w - k0) * VN + u - i0]; };
      for (let j = da(y0); j <= da(y1); j++) { beira(da(x0), j); beira(da(x1), j); } for (let i = da(x0) + 1; i < da(x1); i++) { beira(i, da(y0)); beira(i, da(y1)); } }
    const chao = p.levels.some(q => q.y < l.y - 0.5); // (the lowest storey's light goes down its steps and its pools)
    return { d, i0, k0, cs, lv: s.lv, y0: l.y - (chao ? 0.05 : 3), y1: up ? up.y - 0.02 : 1e4 };
  };
  // (what a point of the plan's lot sees of it, as the shader reads it: the cell it is in and the three round it, the masonry left out; null
  // where all of them are masonry. For the proofs and the verifier)
  L.viu = function (v, x, y, z) {
    if (y < v.y0) return 0; const alto = y > v.y1, px = x / v.cs - v.i0 - 0.5, pz = z / v.cs - v.k0 - 0.5, bx = Math.floor(px), bz = Math.floor(pz), fx = px - bx, fz = pz - bz; let s = 0, w = 0;
    for (let k = 0; k < 4; k++) { const i = bx + (k & 1), j = bz + (k >> 1); if (i < 0 || j < 0 || i >= VN || j >= VN) continue; let t = v.d[j * VN + i]; if (!t) continue; const a = t > 127; if (a) t -= 128; const q = (k & 1 ? fx : 1 - fx) * (k >> 1 ? fz : 1 - fz) + 1e-3; w += q; if (!alto || a) s += q * (t - 1) / 126; }
    return w > 0.02 ? s / w : null;
  };
  // the wells of a plan's stairs that open in the floor of a room: [the storey they come up to, x0, z0, x1, z1], a cell wider on every side. Pure
  L.pocos = p => (p.stairs || []).filter(q => q.hole && p.rooms.some(m => m.lv === q.lv1 && (q.hole[0] + q.hole[2]) / 2 > m.r[0] && (q.hole[0] + q.hole[2]) / 2 < m.r[2] && (q.hole[1] + q.hole[3]) / 2 > m.r[1] && (q.hole[1] + q.hole[3]) / 2 < m.r[3])).map(q => [q.lv1, q.hole[0] - p.grid.cs, q.hole[1] - p.grid.cs, q.hole[2] + p.grid.cs, q.hole[3] + p.grid.cs]);
  // a job baking a plan's volume a piece at a time: step(ms) works its columns until the time is up — true once done — and its
  // volume is then .vol. Pure: the plan and the sources in, the bytes out
  L.job = function (p, src, open) {
    const g = p.grid; if (!g || !g.lv || !p.levels || !p.levels.length || !p.shell || p.shell.kind === 'aberta') return null;
    const K = C(), n = g.n, cs = g.cs, Lot = n * cs; const sh = p.shell;
    const lvs = p.levels.slice().sort((a, c) => a.y - c.y); const air = openAir(p);
    let ylo = Infinity, yhi = -Infinity; for (const l of lvs) { ylo = Math.min(ylo, l.y); yhi = Math.max(yhi, l.y + l.h); } yhi = Math.max(yhi, (sh.eave || 0) + ((sh.roof && sh.roof.h) || 0));
    ylo -= 0.25; yhi += 0.25;
    const vs = Math.max(VS0, Math.ceil(Lot / AX / 0.125) * 0.125); const nx = Math.min(AX, Math.ceil(Lot / vs)), nz = nx;
    const vy = Math.max(vs * 0.6, (yhi - ylo) / AY); const ny = Math.min(AY, Math.ceil((yhi - ylo) / vy));
    const N3 = nx * ny * nz; const sky = new Float32Array(N3), fir = new Float32Array(N3), fdx = new Float32Array(N3), fdy = new Float32Array(N3), fdz = new Float32Array(N3); const kind = new Uint8Array(N3); // (0 out, 1 in, 2 wall, 3 slab)
    const idx = (i, j, k) => (k * ny + j) * nx + i;
    const cell = (lv, x, z) => { const lg = g.lv[lv]; const i = Math.floor(x / cs), j = Math.floor(z / cs); if (!lg || i < 0 || j < 0 || i >= n || j >= n) return K.OUT; return lg[j * n + i]; };
    // (the storey a height is on, and whether it is within its room's height — the top one up under the roof)
    const top = lvs[lvs.length - 1];
    // (the highest storey under the height — but where it has no floor of its own at that place, open to the one below, and the one below's
    // ceiling is higher still, that one: the throne hall of a palace, as high as the eaves between wings of two storeys, is one room from
    // its floor to its ceiling, lit by its own windows — its upper half read the storey over it, which has none, and stood black: L-2491)
    // (a stair's well has no floor either, and the room it comes up in is still that room over it: the storey below counts as high as the hall that shares it, and the wall
    // over the flight — the family's, in every palace — read the guards' room under it, and stood black at noon before its own windows: L-2691q)
    const POCOS = L.pocos(p), poco = (lv, x, z) => { for (const q of POCOS) if (q[0] === lv && x > q[1] && x < q[3] && z > q[2] && z < q[4]) return true; return false; };
    // (a loft — a jirau, half a floor open to the room under it —: where it has no boards the room goes on up to its roof; and over its edge the light of the room below comes in to it — pelaBorda: straight from there, not through its boards —)
    const jirau = l => l.kind === 'jirau' && l !== lvs[0], semTabua = (l, x, z) => { const c = cell(l.lv, x, z); return c === K.VOID || c === K.OUT; }, sobre = new Map(); for (const l of lvs) if (jirau(l)) sobre.set(l.lv - 1, l);
    const pelaBorda = (l, x, y, z, X, Y, Z) => { const f = l.y + 0.02; if (Y < f) { if (y <= f) return false; const t = (f - Y) / (y - Y); if (!semTabua(l, X + (x - X) * t, Z + (z - Z) * t)) return false; } return seen(l.lv - 1, x, z, X, Z, 0.35); };
    const storeyAt = (y, x, z) => { let s = null; for (const l of lvs) { if (y < l.y - 0.02) break; const c = s && (y < s.y + s.h || jirau(l)) && !poco(l.lv, x, z) ? cell(l.lv, x, z) : K.FLOOR; if (c !== K.VOID && c !== K.OUT) s = l; } return s; };
    const capOf = (l, x, z) => (l === top || (sobre.has(l.lv) && semTabua(sobre.get(l.lv), x, z)) ? yhi : l.y + l.h);
    const patches = skyPatches(p, open, air); const salas = L.salas(p, patches, open, src).sort((a, c) => largo(a) - largo(c)), sal = new Uint8Array(N3); // (the room of each voxel, by its place in the list; the smallest first)
    // (the shaft of a lantern, from its rim to its cap: its own light, the sky's, stronger the nearer the sill — what a face of it, read a
    // little into the shaft, shows; and what it throws back goes down into the hall with the rest)
    const SH = (p.lanternas || []).concat(L.fumeiro(p)).map(q => [q.r[0] - vs * 0.5, q.r[1] - vs * 0.5, q.r[2] + vs * 0.5, q.r[3] + vs * 0.5, q.y, q.y1, q.yc]);
    const shaft = (x, y, z) => { for (const q of SH) if (x > q[0] && x < q[2] && z > q[1] && z < q[3] && y > q[4] && y < q[6]) return 0.09 + 0.2 * Math.min(1, (y - q[4]) / (q[5] - q[4])); return 0; };
    // (the line of sight over a storey's plan, from (x0, z0) to (x1, z1): no wall, no outside cell between — the last cells at
    // the far end forgiven, where the opening or the hearth itself stands)
    const seen = (lv, x0, z0, x1, z1, slack) => { const lg = g.lv[lv]; if (!lg) return false; const d = Math.hypot(x1 - x0, z1 - z0); const m = Math.max(1, Math.ceil(d / (cs * 0.6)));
      const end = m - Math.ceil((slack || 0) / (cs * 0.6));
      for (let s = 1; s < end; s++) { const x = x0 + (x1 - x0) * s / m, z = z0 + (z1 - z0) * s / m; const i = Math.floor(x / cs), j = Math.floor(z / cs); if (i < 0 || j < 0 || i >= n || j >= n) return false; const c = lg[j * n + i]; if (c === K.WALL || c === K.OUT) return false; } return true; };
    // (the same for a flame: a shut leaf stops it as a wall does — the bedroom's lamp lit the hall through its planks: L-2586. The opening itself, a
    // voxel deep, has the light of the side its middle is on; of a thin wall, half of each side's: a door's lining in a lit room is no black hole)
    const TP = new Map(), luzDe = (lv, x0, z0, x1, z1, slack) => { let T = TP.get(lv); if (!T) TP.set(lv, T = tapa(p, lv, open)); const lg = g.lv[lv], d = Math.hypot(x1 - x0, z1 - z0), m = Math.max(1, Math.ceil(d / (cs * 0.6))), end = m - Math.ceil(slack / (cs * 0.6)), q0 = Math.floor(z0 / cs) * n + Math.floor(x0 / cs), fino = T[q0] === 1;
      let h = T[q0] === 2 || T[q0] === 3 ? T[q0] : 0, vao = fino; for (let s = 1; s < end; s++) { const i = Math.floor((x0 + (x1 - x0) * s / m) / cs), j = Math.floor((z0 + (z1 - z0) * s / m) / cs), q = j * n + i; if (i < 0 || j < 0 || i >= n || j >= n) return 0; const c = T[q]; if (c === 1) { if (vao && lg[q] === K.DOOR) continue; return 0; } vao = false; if ((c === 2 || c === 3) && h && h !== c) return 0; h = c === 2 || c === 3 ? c : 0; } return fino ? 0.5 : 1; };
    const job = { p, nx, ny, nz, vs, vy, org: [0, ylo, 0], col: 0, done: false, vol: null, ms: 0, src, open: new Set(open || []) };
    // (the colour and the flicker of the volume's fire: the sources', by their strength)
    let fw = 0; const fc = [0, 0, 0]; let tr = 0; for (const s of src) { fw += s.forca; for (let q = 0; q < 3; q++) fc[q] += s.cor[q] * s.forca; tr += s.tremor * s.forca; }
    job.fireCol = fw > 0 ? fc.map(c => c / fw) : [1, 0.6, 0.3]; job.tremor = fw > 0 ? tr / fw : 0; job.fireW = fw;
    // one column of voxels (i, k): what each is, the sky through every opening of its storey, the fire of every source on it
    const column = (i, k) => {
      const x = (i + 0.5) * vs, z = (k + 0.5) * vs; if (x >= Lot || z >= Lot) return;
      const inCourt = under(air, x, z);
      // (the lines of sight from this column to each opening's place and each source, once per storey: the same at every height)
      const losP = new Map(), losF = new Map(), qual = new Map(); const salaDe = lv => { let q = qual.get(lv); if (q === undefined) { const acha = g => salas.findIndex(m => m.lv === lv && x > m.r[0] - g && x < m.r[2] + g && z > m.r[1] - g && z < m.r[3] + g) + 1; q = acha(0.02) || acha(vs); qual.set(lv, q = q > 255 ? 0 : q); } return q; }; // (its own room, a blind one too; a doorway's: the room beside it)
      for (let j = 0; j < ny; j++) {
        const y = ylo + (j + 0.5) * vy; const v = idx(i, j, k); const l = storeyAt(y, x, z);
        const po = SH.length ? shaft(x, y, z) : 0; if (po) { kind[v] = 1; sky[v] = po; continue; }
        // (just under a room's floor: the masonry, read as its room — the feet of a table, their faces turned down, took the light of the street there: L-2564)
        if (!l) { const c0 = y < lvs[0].y && !inCourt ? cell(lvs[0].lv, x, z) : K.OUT; kind[v] = c0 !== K.OUT && c0 !== K.WALL && INSIDE(c0) ? 3 : 0; continue; }
        const c = cell(l.lv, x, z);
        if (inCourt && !(l.lv > 0 && INSIDE(c))) { kind[v] = 0; continue; }
        if (c === K.OUT) { kind[v] = 0; continue; }
        if (c === K.WALL) { kind[v] = 2; continue; }
        if (y > capOf(l, x, z)) { kind[v] = 3; continue; } // (in the slab between two storeys)
        if (!INSIDE(c)) { kind[v] = 0; continue; }
        kind[v] = 1; sal[v] = salaDe(l.lv);
        let E = 0; for (let q = 0; q < patches.length; q++) { const P = patches[q], debaixo = P[6] !== l.lv; if (debaixo && !(jirau(l) && P[6] === l.lv - 1)) continue;
          const dx = x - P[0], dy = y - P[1], dz = z - P[2]; const dd = dx * dx + dy * dy + dz * dz + 0.04; const cos = (dx * P[4] + dz * P[5] + (P[8] ? dy * P[8] : 0)) / Math.sqrt(dd); if (cos <= 0.02) continue;
          const e = P[3] * cos / (Math.PI * dd); if (e < 2e-5) continue;
          // (seen from a cell into the room, not from the wall's face: a face that does not fall on the plan's grid stands inside a wall's cell,
          // and its window gave no light at all — L-2555)
          if (debaixo) { if (pelaBorda(l, x, y, z, P[0] + P[4] * cs, P[1], P[2] + P[5] * cs)) E += e; continue; }
          const key = l.lv * 4096 + q; let s = losP.get(key); if (s === undefined) { s = seen(l.lv, x, z, P[0] + P[4] * cs, P[2] + P[5] * cs, 0); losP.set(key, s); } if (s) E += e; }
        sky[v] = E;
        let F = 0, ax = 0, ay = 0, az = 0;
        for (let q = 0; q < src.length; q++) { const s = src[q], debaixo = s.lv !== l.lv; if (debaixo && !(jirau(l) && s.lv === l.lv - 1)) continue; const dx = s.x - x, dy = s.y - y, dz = s.z - z; const d2 = dx * dx + dy * dy + dz * dz; if (d2 > s.raio * s.raio) continue;
          const key = q; let ok = debaixo ? (pelaBorda(l, x, y, z, s.x, s.y, s.z) ? 1 : 0) : losF.get(key); if (ok === undefined) { ok = luzDe(l.lv, x, z, s.x, s.z, 0.35); losF.set(key, ok); } if (!ok) continue;
          const dl = Math.sqrt(d2) || 1e-3; const win = 1 - (dl / s.raio) ** 4; const f = s.forca / (1 + d2 / (R0 * R0)) * win * ok; F += f; ax += f * dx / dl; ay += f * dy / dl; az += f * dz / dl; }
        fir[v] = F; fdx[v] = ax; fdy[v] = ay; fdz[v] = az;
      }
    };
    // (the end: the light thrown back off the floor and walls — the sky that came in, spread through the rooms —, the walls and
    // slabs given the light of the rooms beside them, so a face sampled at its own place reads its room's; the bytes)
    // (the end, in phases a step each — a palace's is a few frames' work: the light thrown back off the floor and walls — the sky that
    // came in, spread through the rooms —, the bytes, the slabs and the walls given the light of the rooms beside them, so a face
    // sampled at its own place reads its own room's — a slab the storey's it is nearer, never the other's: no light through a floor)
    let bnc = null, tmp = null, d1 = null, d2 = null, mean = 0, nowIn = null;
    // (each phase over a run of the volume's slices along z — sixteen at most —: a palace's end is many small steps, never one long one)
    const KS = 16;
    const blur = (k0, k1) => { for (let k = k0; k < k1; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const v = idx(i, j, k); if (kind[v] !== 1) { tmp[v] = 0; continue; } let s = bnc[v] * 2, w = 2;
        if (i > 0 && kind[v - 1] === 1) { s += bnc[v - 1]; w++; } if (i < nx - 1 && kind[v + 1] === 1) { s += bnc[v + 1]; w++; }
        if (j > 0 && kind[v - nx] === 1) { s += bnc[v - nx]; w++; } if (j < ny - 1 && kind[v + nx] === 1) { s += bnc[v + nx]; w++; }
        if (k > 0 && kind[v - nx * ny] === 1) { s += bnc[v - nx * ny]; w++; } if (k < nz - 1 && kind[v + nx * ny] === 1) { s += bnc[v + nx * ny]; w++; }
        tmp[v] = s / w; } };
    const OUTV = (o) => { d1[o] = 255; d1[o + 1] = 0; d1[o + 2] = 0; d1[o + 3] = 0; d2[o] = d2[o + 1] = d2[o + 2] = 128; d2[o + 3] = 0; };
    const copy = (o, q) => { for (let c = 0; c < 4; c++) { d1[o + c] = d1[q + c]; d2[o + c] = d2[q + c]; } };
    const enc = x => Math.round(Math.sqrt(G.clamp(x, 0, 1)) * 255);
    // (the bytes of a run of slices: the rooms' own; then a slab's voxel the nearest room's above or below it, in its column — the lower
    // one where both are as near)
    const bytes = (k0, k1) => { for (let k = k0; k < k1; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const v = idx(i, j, k); const o = v * 4;
        if (kind[v] === 0) { OUTV(o); continue; }
        if (kind[v] >= 2) continue; // (filled below, from its rooms)
        const b = Math.max(bnc[v] * BOUNCE + mean * BOUNCE * 0.25, sal[v] ? Math.max(L.FRESTA * L.pequena(salas[sal[v] - 1].A), Math.min(L.ceuTeto(salas[sal[v] - 1].A), salas[sal[v] - 1].k * L.SKY_GAIN * (1 + L.CEU_CASA * L.pequena(salas[sal[v] - 1].A)))) : 0);
        const fg = fir[v] + (sal[v] ? Math.min(L.fogoTeto(salas[sal[v] - 1].A), salas[sal[v] - 1].kf) : 0);
        d1[o] = enc(sky[v] * (sal[v] ? 1 + L.CEU_CASA * L.pequena(salas[sal[v] - 1].A) : 1)); d1[o + 1] = enc(fg / FIRE_REF); d1[o + 2] = enc(b); d1[o + 3] = 255;
        const fl = Math.hypot(fdx[v], fdy[v], fdz[v]); if (fl > 1e-6) { d2[o] = Math.round((fdx[v] / fl * 0.5 + 0.5) * 255); d2[o + 1] = Math.round((fdy[v] / fl * 0.5 + 0.5) * 255); d2[o + 2] = Math.round((fdz[v] / fl * 0.5 + 0.5) * 255); d2[o + 3] = Math.round(G.clamp(fl / Math.max(1e-6, fg), 0, 1) * 255); } else { d2[o] = d2[o + 1] = d2[o + 2] = 128; d2[o + 3] = 0; } }
      for (let k = k0; k < k1; k++) for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const v = idx(i, j, k); if (kind[v] !== 3) continue; let q = -1;
        for (let dj = 1; dj < ny && q < 0; dj++) { if (j - dj >= 0 && kind[idx(i, j - dj, k)] === 1) q = idx(i, j - dj, k); else if (j + dj < ny && kind[idx(i, j + dj, k)] === 1) q = idx(i, j + dj, k); }
        if (q < 0) OUTV(v * 4); else copy(v * 4, q * 4); } };
    // (a wall's voxel: the mean of the rooms round it on its own level — two passes, so a thick wall is filled through; what is in at
    // the start of a pass read once for it)
    const inNow = pass => { nowIn = new Uint8Array(N3); for (let v = 0; v < N3; v++) nowIn[v] = d1[v * 4 + 3] === 255 && (kind[v] === 1 || kind[v] === 3 || (kind[v] === 2 && pass)) ? 1 : 0; };
    const fillWalls = (pass, k0, k1) => {
      for (let k = k0; k < k1; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const v = idx(i, j, k); if (kind[v] !== 2 || nowIn[v]) continue;
        const sm = [0, 0, 0, 0], s2 = [0, 0, 0, 0]; let w = 0;
        for (const [di, dk] of NB2) { const I = i + di, Kk = k + dk; if (I < 0 || Kk < 0 || I >= nx || Kk >= nz) continue; const q = idx(I, j, Kk); if (!nowIn[q]) continue; w++; for (let c = 0; c < 4; c++) { sm[c] += d1[q * 4 + c]; s2[c] += d2[q * 4 + c]; } }
        const o = v * 4; if (!w) { if (pass === 1) OUTV(o); continue; }
        for (let c = 0; c < 4; c++) { d1[o + c] = Math.round(sm[c] / w); d2[o + c] = Math.round(s2[c] / w); } d1[o + 3] = 255; } };
    const runs = fn => { const out = []; for (let k0 = 0; k0 < nz; k0 += KS) { const a = k0, b = Math.min(nz, k0 + KS); out.push(() => fn(a, b)); } return out; };
    const PHASES = [() => { bnc = new Float32Array(N3); tmp = new Float32Array(N3); for (let v = 0; v < N3; v++) bnc[v] = kind[v] === 1 ? Math.min(sky[v], 0.5) : 0; }];
    for (let it = 0; it < 4; it++) PHASES.push(...runs(blur), () => { const t = bnc; bnc = tmp; tmp = t; });
    // (the mean of the rooms' light, for the corners no window sees: a room is never all black by day)
    PHASES.push(() => { let ms = 0, mn = 0; for (let v = 0; v < N3; v++) if (kind[v] === 1) { ms += sky[v]; mn++; } mean = mn ? ms / mn : 0; d1 = new Uint8Array(N3 * 4); d2 = new Uint8Array(N3 * 4); });
    PHASES.push(...runs(bytes));
    for (const pass of [0, 1]) PHASES.push(() => inNow(pass), ...runs((a, b) => fillWalls(pass, a, b)));
    let phase = 0;
    job.step = function (budget) {
      if (job.done) return true; const t0 = now(); const M = nx * nz;
      while (job.col < M) { const i = job.col % nx, k = (job.col / nx) | 0; column(i, k); job.col++; if (budget !== undefined && now() - t0 > budget) break; }
      // (the phases of the end, as many as the time left allows — the first one in a step of its own when the columns took it)
      while (job.col >= M && phase < PHASES.length && (budget === undefined || now() - t0 < budget)) PHASES[phase++]();
      job.ms += now() - t0;
      if (phase >= PHASES.length) { job.vol = { nx, ny, nz, vs, vy, org: job.org, d1, d2, fireCol: job.fireCol, tremor: job.tremor, fireW: job.fireW, ms: job.ms, mean, n: src.length }; job.done = true; }
      return job.done;
    };
    return job;
  };
  const NB2 = [[1, 0], [-1, 0], [0, 1], [0, -1]];
  const now = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
  // the whole volume at once (for the proofs)
  L.bake = function (p, src, open) { const j = L.job(p, src || [], open); if (!j) return null; j.step(); return j.vol; };
  // the light at a point of a volume (the plan's metres): { ceu, fogo, rebate, dentro } as the shader reads them — the nearest voxel
  L.sample = function (vol, x, y, z) {
    if (!vol) return null; const i = Math.floor(x / vol.vs), j = Math.floor((y - vol.org[1]) / vol.vy), k = Math.floor(z / vol.vs);
    if (i < 0 || j < 0 || k < 0 || i >= vol.nx || j >= vol.ny || k >= vol.nz) return null; const o = ((k * vol.ny + j) * vol.nx + i) * 4; const d = vol.d1; const dec = c => (c / 255) ** 2;
    return { ceu: dec(d[o]), fogo: dec(d[o + 1]) * FIRE_REF, rebate: dec(d[o + 2]), dentro: d[o + 3] / 255 };
  };
  // ------------------------------ the drawing: the atlas and the uniforms ------------------------------
  // (the volumes kept by building: the plan they are of, its signature, the job baking the next one; a few — the ones open)
  let THREE = null, tex = null, texD = null; const kept = new Map(); let slots = [null, null, null]; const linhas = new Array(8).fill(null); let vistas = 0;
  G.worldHooks.push(() => { kept.clear(); slots = [null, null, null]; linhas.fill(null); L.drawn = []; if (G.Realm && G.Realm.GX && G.Realm.GX.gxVolK) G.Realm.GX.gxVolK.value.x = 0; });
  L.init = function (three) {
    THREE = three; const R3 = G.Realm; const GX = R3.GX; if (!GX || !GX.gxVol) return;
    const mk = H => { const t = new THREE.Data3DTexture(new Uint8Array(AX * H * AZ * SLOTS * 4), AX, H, AZ * SLOTS); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType;
      t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.unpackAlignment = 1; t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping; t.needsUpdate = true; t.clone = function () { return this; }; return t; };
    tex = mk(AV); texD = mk(AY); linhas.fill(null); GX.gxVol.value = tex; GX.gxVolD.value = texD;
  };
  // (a volume into its slot of the atlas)
  function upload(s, vol) {
    const A = tex.image.data, B = texD.image.data; const z0 = s * AZ;
    for (let k = 0; k < AZ; k++) for (let j = 0; j < AY; j++) { const o = (((z0 + k) * AY + j) * AX) * 4, u = (((z0 + k) * AV + j) * AX) * 4;
      if (!vol || k >= vol.nz || j >= vol.ny) { A.fill(0, u, u + AX * 4); B.fill(128, o, o + AX * 4); continue; }
      const so = ((k * vol.ny + j) * vol.nx) * 4; A.set(vol.d1.subarray(so, so + vol.nx * 4), u); B.set(vol.d2.subarray(so, so + vol.nx * 4), o); if (vol.nx < AX) { A.fill(0, u + vol.nx * 4, u + AX * 4); B.fill(128, o + vol.nx * 4, o + AX * 4); } }
    tex.needsUpdate = true; texD.needsUpdate = true;
  }
  // the sight of a real light in its row of the atlas — k: its place among the scene's lights, in three.js's order; bid, key: the building and the
  // flame it burns on, as the FX3D keeps them (a texel is four cells: two along x, two along z) —: what the shader reads it by, the world's x and z
  // of its window's corner and the heights of its storey; or null: no volume yet, or a flame the volume was not baked with. One sight is made a
  // frame, no more, and only when the flame's place or a door changed: a new flame eases in from nothing, a door that turns has the last one's meanwhile
  // (a lamp's second place — the key with «~», FX3D: D-1095h — sees what its stand does: they are of one room)
  function visao(e, bid, key) { const id = String(key).slice(String(bid).length + 2).replace(/~$/, ''), s = e.src.find(q => String(q.id) === id); if (!s) return null;
    let v = e.vistas.get(id); const ch = `${s.x.toFixed(2)}/${s.z.toFixed(2)}/${s.lv}|${e.portas}`; if ((!v || v.ch !== ch) && vistas < 1) { vistas++; const kt = s.lv + '|' + e.portas; if (e.tapaK !== kt) { e.tapaK = kt; e.tapa = tapa(e.p, s.lv, e.aberto); } const w = L.vista(e.p, s, e.aberto, e.tapa); if (w) { w.ch = ch; e.vistas.set(id, v = w); } } return v || null; }
  L.vistaDe = function (k, bid, key) {
    const e = kept.get(bid), b = G.S.buildings.get(bid); if (!tex || !e || !e.vol || !b || k >= 8) return null; const v = visao(e, bid, key); if (!v) return null;
    if (linhas[k] !== v) { linhas[k] = v; const A = tex.image.data; for (let z = 0; z < VN / 2; z++) { let o = ((z * AV + AY + k) * AX) * 4; for (let x = 0; x < VN / 2; x++, o += 4) { const q = z * 2 * VN + x * 2; A[o] = v.d[q]; A[o + 1] = v.d[q + 1]; A[o + 2] = v.d[q + VN]; A[o + 3] = v.d[q + VN + 1]; } } tex.needsUpdate = true; }
    const TL = G.Space.TILE, y0 = G.Space.plinth(b).y0; return [b.x * TL + v.i0 * v.cs, b.y * TL + v.k0 * v.cs, y0 + v.y0, y0 + v.y1];
  };
  // (how much of a flame a point of the world sees: 0 to 1; null where it is not known — no sight made yet, or a point in the masonry. The few real
  // lights go first to the flames in sight: FX3D)
  L.ve = function (bid, key, X, Y, Z) { const e = kept.get(bid), b = G.S.buildings.get(bid); if (!e || !e.vol || !b) return null; const v = visao(e, bid, key); return v ? L.viu(v, X - b.x * G.Space.TILE, Y - G.Space.plinth(b).y0, Z - b.y * G.Space.TILE) : null; };
  // (for the verifier and the proofs: the sight in a light's row now)
  L.vistaEm = k => linhas[k] || null;
  L.BUDGET = 3; // (the milliseconds a frame the bakes may take)
  // each frame, from the 3D's open insides: [{ b, p, open (the ids of its doors standing open, a set), main (the one the body is in) }]
  // — their sources read, a volume baked a piece at a time where they changed (the old one drawn until the new is done), the
  // volumes into the slots, the uniforms set. lampOf: which slot each building's lights are in (for FX3D)
  L.frame = function (list, opt) {
    if (G.Nobre3D && G.Nobre3D.frame) G.Nobre3D.frame(); // (the noble things of the halls: a picture to the card, a face of the hall's reflection — D-1191)
    const R3 = G.Realm; const GX = R3.GX; if (!tex || !GX || !GX.gxVol) return;
    opt = opt || {}; const t = now() / 1000; let budget = L.BUDGET * ((G.Realm && G.Realm.folga) || 1); vistas = 0;
    // (the ones open, and the ones about to open — baked ahead with the time left, so an inside never shows a frame of the open sky
    // before its light is ready: opt.pre, their doors as the plan has them shut)
    const want = list.slice(0, SLOTS); const pre = (opt.pre || []).filter(o => !want.some(q => q.b.id === o.b.id)).slice(0, 2);
    const ids = new Set(want.concat(pre).map(o => o.b.id));
    for (const id of [...kept.keys()]) if (!ids.has(id)) kept.delete(id);
    for (const o of want.concat(pre)) {
      const src = L.sources(o.b, o.p); const op = o.open ? [...o.open].sort((a, c) => a - c).join('.') : ''; const sig = L.sig(src, op);
      let e = kept.get(o.b.id); if (!e || e.p !== o.p) { e = { p: o.p, vol: null, sig: null, job: null, jsig: null, src, aberto: null, portas: '', vistas: new Map() }; kept.set(o.b.id, e); }
      if (sig === e.sig) { e.job = null; e.jsig = null; } // (the light went back to what is drawn before the other was baked — a door shut again, the evening after the noon: that one is dropped, or it would be drawn when it was done)
      else if (sig !== e.jsig) { e.job = L.job(o.p, src, o.open); e.jsig = e.job ? sig : null; e.at = G.S.clock; }
      if (e.job && budget > 0) { const t0 = now(); if (e.job.step(budget)) { e.vol = e.job.vol; e.sig = e.jsig; e.src = e.job.src; e.aberto = e.job.open; e.portas = [...e.aberto].sort((a, c) => a - c).join('.'); e.job = null; e.jsig = null; e.dirty = true; } budget -= now() - t0; }
    }
    // (each building keeps its slot while it is open: a volume new to its slot is uploaded)
    const next = [null, null, null];
    for (let s = 0; s < SLOTS; s++) { const id = slots[s]; if (id && ids.has(id) && kept.get(id) && kept.get(id).vol) next[s] = id; }
    for (const o of want) { const e = kept.get(o.b.id); if (!e || !e.vol || next.includes(o.b.id)) continue; const s = next.indexOf(null); if (s < 0) break; next[s] = o.b.id; e.dirty = true; }
    for (let s = 0; s < SLOTS; s++) { const id = next[s]; const e = id ? kept.get(id) : null; if (id !== slots[s] && !id) upload(s, null); if (e && e.dirty) { upload(s, e.vol); e.dirty = false; } }
    slots = next;
    const A = GX.gxVolA.value, B = GX.gxVolB.value, F = GX.gxVolF.value, H = GX.gxTeto.value; let any = 0; L.drawn = [];
    // (which of them is a noble hall now: its people are lit by its flames as its marble is, L-2673)
    // (and a house of the people: L.TETO_CASA)
    const casa = s => { const b = slots[s] && G.Sala3D && G.Sala3D.MORADAS ? G.S.buildings.get(slots[s]) : null; return b && G.Sala3D.MORADAS.has(b.type) ? L.TETO_CASA : 0; };
    const nobre = s => (slots[s] && G.Sala3D && G.Sala3D.vestida && G.Sala3D.vestida(slots[s]) ? 1 : casa(s)); H.x = nobre(0); H.y = nobre(1); H.z = nobre(2);
    // (by day a house's fire is a small thing beside the light of its door — to an eye that has shut to the day —, and by night it is the house: the baked flames' and the real lights' share in a home, H.w what is left of it. Every hour of the day
    // was the same orange: L-2946h)
    // (as much less as the day is in the house: a hut with its door shut and no window has its fire alone at noon. The real lights take the most that is left in any)
    const sol = G.Ceu && G.Ceu.L ? G.clamp(G.Ceu.L.dayL, 0, 1) : 0; H.w = 0;
    const claro = (v, p) => { if (v.claro === undefined) { v.claro = 0; for (const m of p.rooms) { const l = !m.open && m.lv === (p.entryLv || 0) && p.levels.find(q => q.lv === m.lv), q = l && L.sample(v, (m.r[0] + m.r[2]) / 2, l.y + 1.2, (m.r[1] + m.r[3]) / 2); if (q) v.claro = Math.max(v.claro, Math.min(1, q.ceu * L.SKY_GAIN + q.rebate)); } } return v.claro; };
    const resta = (v, p) => { const r = (1 - L.FOGO_DIA * sol * G.clamp(claro(v, p) / 0.6, 0, 1)) * L.FOGO_CASA; H.w = Math.max(H.w, r); return r; };
    for (let s = 0; s < SLOTS; s++) {
      const id = slots[s]; const e = id ? kept.get(id) : null; const o = id ? want.find(q => q.b.id === id) : null;
      if (!e || !o) { A[s * 4] = A[s * 4 + 1] = A[s * 4 + 2] = 0; A[s * 4 + 3] = 0; B[s * 4] = B[s * 4 + 1] = B[s * 4 + 2] = 0; B[s * 4 + 3] = 0; F[s * 4] = F[s * 4 + 1] = F[s * 4 + 2] = F[s * 4 + 3] = 0; continue; }
      const v = e.vol, TL = G.Space.TILE, y0 = G.Space.plinth(o.b).y0; any = 1;
      A[s * 4] = o.b.x * TL + v.org[0]; A[s * 4 + 1] = y0 + v.org[1]; A[s * 4 + 2] = o.b.y * TL + v.org[2]; A[s * 4 + 3] = 1 / v.vs;
      B[s * 4] = v.nx; B[s * 4 + 1] = v.ny; B[s * 4 + 2] = v.nz; B[s * 4 + 3] = 1 / v.vy;
      // (the fire's colour and strength now — its flicker by the view's clock, each slot its own —, and how much of it the baked fill
      // carries: less where a real light carries its strongest flame)
      const fl = 1 + v.tremor * (Math.sin(t * 7.3 + s * 1.7) * 0.55 + Math.sin(t * 12.9 + s) * 0.3 + Math.sin(t * 23.1 + s * 3) * 0.15);
      // (as much less as a real light is in sight, FX3D's litIn; from one to the other in a third of a second: a door crossed is no switch)
      const luz = opt.lit && opt.lit.has(id) ? opt.lit.get(id) : 0; e.lit = e.lit === undefined ? luz : luz + (e.lit - luz) * Math.exp(-9 * G.clamp(t - e.litT, 0, 1)); e.litT = t;
      const I = L.FIRE_I * fl * (casa(s) ? resta(v, o.p) : 1); const fill = 1 - (1 - L.FILL_LIT) * e.lit;
      F[s * 4] = v.fireCol[0] * I; F[s * 4 + 1] = v.fireCol[1] * I; F[s * 4 + 2] = v.fireCol[2] * I; F[s * 4 + 3] = fill;
      L.drawn.push({ id, slot: s, sig: e.sig, ms: +v.ms.toFixed(2), n: [v.nx, v.ny, v.nz], vs: v.vs, src: e.src.length });
    }
    const K = GX.gxVolK.value; K.x = any; K.y = opt.shadows ? 1 : 0; K.z = 0.22; K.w = L.SKY_GAIN;
    L.frameClock = G.S.clock; // (the world's clock of the frame these volumes and their sources are of: the verifier compares only then)
  };
  // (the dials of the light inside, for the photos that compare: the sky's gain, the fire's strength, the baked fill under a real light)
  L.SKY_GAIN = 4.0; L.FIRE_I = 3.4; L.FILL_LIT = 0.55; L.FOGO_DIA = 0.55; L.FOGO_CASA = 0.55; // (how much of a home's fire the day puts out of sight)
  // (how much of a noble hall's ceiling on the light (1) a house of the people has: a wall a step from the fire takes the light of a bed, not of a point — its white lime went over the picture's edge, 4 % of a night of the
  // first cities —, and what is far from it takes as much as before: the room is no darker. L-2959c, qa/luz.js)
  L.TETO_CASA = 0.12;
  // (for the verifier: the signature of the volume drawn for a building, and of the one baking)
  L.state = id => { const e = kept.get(id); return e ? { sig: e.sig, jsig: e.jsig, src: e.src, at: e.at } : null; };
  // which slot a building's volume is drawn in (-1 none)
  L.slotOf = id => slots.indexOf(id);
  // the volume drawn for a building (or null)
  L.of = b => { const e = b && kept.get(b.id); return e && e.vol ? Object.assign({ slot: slots.indexOf(b.id) }, e.vol) : null; };
  // the light at a point of the world, for the eye that gets used to the dark: { ceu, fogo, rebate, dentro }, or null out of every volume
  L.at = function (X, Y, Z) {
    const TL = G.Space.TILE;
    for (const id of slots) { if (!id) continue; const e = kept.get(id); const b = G.S.buildings.get(id); if (!e || !e.vol || !b) continue;
      const y0 = G.Space.plinth(b).y0; const r = L.sample(e.vol, X - b.x * TL, Y - y0, Z - b.y * TL); if (r) return r; }
    return null;
  };
  // the light a common house shows the eye of who is in it: the room it looks at, not the bright doorway it stands in — the mean of what lies from one to four paces ahead of it —, the body in the house; the eye itself may be past the wall
  // that gives way behind it. → { ceu, rebate, fogo, k: how much of its look is in the house }, or null: the body is in no home, or it looks out (L-2946h)
  L.olhada = function (X, Y, Z, dx, dz, corpo) {
    if (!corpo || !slots.some(Boolean) || !G.Sala3D || !G.Sala3D.MORADAS) return null; const TL = G.Space.TILE;
    for (const id of slots) { if (!id) continue; const e = kept.get(id), b = G.S.buildings.get(id); if (!e || !e.vol || !b || !G.Sala3D.MORADAS.has(b.type)) continue; const y0 = G.Space.plinth(b).y0, ox = b.x * TL, oz = b.y * TL, em = L.sample(e.vol, corpo.X - ox, (corpo.Y || 0) + 1.2 - y0, corpo.Z - oz); if (!em || em.dentro < 0.5) continue;
      const r = { ceu: 0, rebate: 0, fogo: 0, k: 0 }; for (const s of [1.2, 2, 2.8, 3.6]) { const q = L.sample(e.vol, X + dx * s - ox, Y - y0, Z + dz * s - oz); if (!q || q.dentro < 0.5) continue; r.k++; r.ceu += q.ceu; r.rebate += q.rebate; r.fogo += q.fogo; }
      if (!r.k) return null; r.ceu /= r.k; r.rebate /= r.k; r.fogo /= r.k; r.k = r.k > 2 ? 1 : r.k / 4; return r; } // (three of the four in the house: the last fell past the wall it looks at, not out at a door)
    return null;
  };
  L.drawn = [];
})(window.G = window.G || {});
