// ============ int-poder.js — the rooms of a court: their pieces and how each is furnished (planos/interiores-3-onda-a.md §4, §9) ============
// The three palaces' plan (int-palacio.js, by the risk of forma-poder.js) asks this file for every room where a court lives besides the
// throne hall, the audience and the council: the study and its archive, the treasury, the kitchen, the banquet of each people, the guard at
// the family's stair, the servants' dormitory, the guests' rooms, the family's hall, the children's room, the chamber of who governs (D-1080).
// Every piece at its own measure from its room's walls (fixo), never by the dice: the same room in every palace of a people and a size.
// A room is written once, in its own frame — a from the wall of the court toward the outer wall, b along the wing from one end — and laid
// at either side of the court. Pure, as every recipe
(function (G) {
  'use strict';
  const In = G.Interiors; const r2 = v => Math.round(v * 100) / 100; const { front } = In.SPOTS;
  // (one who dines, on a couch: on its front edge, the low table before him; the couch got onto from its front, its ends or its back — the body
  // lies on its left side, the head to its right hand's end: `along`, for the pose; until the gesture has one it is the eating seated there)
  const diners = k => it => { const out = []; for (let q = 0; q < k; q++) { const a = -it.w / 2 + it.w * (q + 0.5) / k; out.push({ use: 'reclinar', a, n: it.d / 2 - 0.28, on: 1 }, { use: 'acesso', a, n: it.d / 2 + 0.35 }, { use: 'acesso', a, n: -(it.d / 2 + 0.35) }); }
    for (const s of [-1, 1]) out.push({ use: 'acesso', a: s * (it.w / 2 + 0.35), n: 0 }); return out; };
  const chair = (use, o) => it => [Object.assign({ use, a: 0, n: 0, on: 1 }, o || {}), { use: 'acesso', a: 0, n: -(it.d / 2 + 0.35) }, { use: 'acesso', a: -(it.w / 2 + 0.35), n: 0 }, { use: 'acesso', a: it.w / 2 + 0.35, n: 0 }, { use: 'acesso', a: 0, n: it.d / 2 + 0.35 }];
  In.addItems({
    // ---- the banquet ----
    'leito-banquete': { name: 'Leito de banquete', w: 2.2, d: 0.9, h: 0.65, seat: 0.5, lie: 0.5, low: 1, free: 1, spots: diners(3) },
    'mesa-banquete': { name: 'Mesa de banquete', w: 1.0, d: 0.7, h: 0.5, solid: 1, free: 1, spots: () => [] },
    'mesinha-banquete': { name: 'Mesinha de banquete', w: 0.8, d: 0.45, h: 0.45, solid: 1, free: 1, spots: () => [] },
    // (the Norse's trestles and boards: only while a feast is on — plan.festa —, else leaning on the hall's front wall)
    'mesa-cavalete': { name: 'Mesa de cavalete', w: 3.0, d: 0.8, h: 0.75, solid: 1, free: 1, spots: () => [] },
    'cadeira-leao': { name: 'Cadeira de pés de leão', w: 0.55, d: 0.55, h: 0.95, seat: 0.45, low: 1, free: 1, spots: chair('comer') },
    // (the Aztec's: the mat a guest sits on, his dish on its own small brazier before him; the reed seat of who governs, the screen behind it)
    'esteira-banquete': { name: 'Esteira do conviva', w: 0.8, d: 0.8, h: 0.05, low: 1, free: 1, chao: 1, spots: chair('comer') },
    braseirinho: { name: 'Braseirinho do prato', w: 0.3, d: 0.3, h: 0.2, solid: 1, free: 1, spots: () => [] },
    'assento-junco': { name: 'Assento de junco', w: 0.7, d: 0.6, h: 1.0, seat: 0.3, low: 1, free: 1, spots: chair('comer') },
    biombo: { name: 'Biombo', w: 1.6, d: 0.1, h: 1.6, solid: 1, free: 1, spots: () => [] },
    // (the wine: the great bowl on its stand, the sideboard of the cups, the wall of cups of the first cities — hundreds of them, as at Pylos —,
    // the tall jars on their stand; who serves fills them there)
    'cratera-suporte': { name: 'Cratera no suporte', w: 0.6, d: 0.6, h: 1.1, solid: 1, free: 1, spots: it => [{ use: 'servir', a: 0, n: it.d / 2 + 0.4 }, { use: 'servir', a: 0, n: -(it.d / 2 + 0.4) }, { use: 'servir', a: it.w / 2 + 0.4, n: 0 }, { use: 'servir', a: -(it.w / 2 + 0.4), n: 0 }] },
    'aparador-tacas': { name: 'Aparador das taças', w: 1.4, d: 0.45, h: 1.1, solid: 1, wall: 1, spots: front('servir', 0.45) },
    'parede-tacas': { name: 'Parede das taças', w: 2.4, d: 0.35, h: 2.1, solid: 1, wall: 1, tall: 1, spots: front('servir', 0.45) },
    'jarros-pe': { name: 'Jarros de pé', w: 1.2, d: 0.5, h: 1.0, solid: 1, wall: 1, spots: front('servir', 0.45) },
    harpa: { name: 'Harpa', w: 0.5, d: 0.9, h: 1.7, solid: 1, free: 1, spots: it => [{ use: 'tocar', a: 0, n: -(it.d / 2 + 0.4) }] },
    // ---- the study ----
    'mesa-gabinete': { name: 'Mesa de quem governa', w: 1.6, d: 0.8, h: 0.76, solid: 1, free: 1, spots: () => [] },
    'mesa-mapa': { name: 'Mesa do mapa', w: 1.8, d: 1.2, h: 0.85, solid: 1, free: 1, spots: it => [{ use: 'consultar', a: 0, n: it.d / 2 + 0.4 }, { use: 'consultar', a: 0, n: -(it.d / 2 + 0.4) }, { use: 'consultar', a: it.w / 2 + 0.4, n: 0 }, { use: 'consultar', a: -(it.w / 2 + 0.4), n: 0 }] },
    'estante-arquivo': { name: 'Estante do arquivo', w: 1.6, d: 0.45, h: 2.1, solid: 1, wall: 1, tall: 1, spots: front('arquivar', 0.45) },
    // ---- the treasury ----
    'arca-ferro': { name: 'Arca de ferro', w: 1.0, d: 0.6, h: 0.7, solid: 1, wall: 1, store: { dep: 'predio', key: 'inv', cap: 10 }, spots: front('guardar') },
    'estante-tesouro': { name: 'Prateleiras do tesouro', w: 1.6, d: 0.5, h: 1.9, solid: 1, wall: 1, tall: 1, spots: front('guardar', 0.45) },
    // ---- where the court sleeps ----
    // (the Norse's bed shut in its boards, a couple in it: got into by its open front)
    'cama-fechada': { name: 'Cama fechada', w: 1.5, d: 2.05, h: 1.9, lie: 0.5, low: 1, wall: 1, places: 2, spots: it => [-0.37, 0.37].map(a => ({ use: 'deitar', a, n: 0, on: 1, along: 'n' })).concat([{ use: 'acesso', a: 0, n: it.d / 2 + 0.35 }]) },
    armario: { name: 'Armário', w: 1.1, d: 0.5, h: 1.8, solid: 1, wall: 1, tall: 1, store: { dep: 'casa', key: 'inv', cap: 12 }, spots: front('guardar', 0.45) },
    oratorio: { name: 'Oratório', w: 0.9, d: 0.45, h: 1.5, solid: 1, wall: 1, spots: front('rezar', 0.6) },
    // ---- the audience ----
    // (the low dais of who hears the petitions — the steward, the judge —: one step, walked over; what stands on it says so, `sobre`)
    'estrado-audiencia': { name: 'Estrado da audiência', w: 2.4, d: 1.6, h: 0.15, wall: 1, piso: [], spots: () => [] },
  });
  Object.assign(In.USE_ST || {}, { reclinar: 'eat', servir: 'interact', arquivar: 'interact', consultar: 'interact', arauto: 'talk', fila: 'idle', depor: 'talk', 'posto-guarda': 'idle' });

  // ------------------------------ a room in its own frame ------------------------------
  // a: from the wall of the court (0) to the outer one (W); b: along the wing (0 to N) — from the back, or from the front (tras) —; the front wing's
  // rooms: a from the court too, b away from the vestibule. at: a piece by its middle, its size along a and along b, and the side it faces ('a+', 'a-', 'b+', 'b-')
  function quadro(P, R, ids, nome, o) {
    const k = R.salas[nome]; if (k === undefined) return null; const m = R.rooms[k], r = m.r, id = ids[k], lv = m.lv; o = o || {};
    const fr = m.wing === 'frente', esq = fr ? r[0] < R.L / 2 : m.wing === 'esquerda' || (m.wing === 'fundo' && r[0] < R.L / 2); // (the study, beside the hall: a from the hall's wall)
    const W = r2(fr ? r[3] - r[1] : r[2] - r[0]), N = r2(fr ? r[2] - r[0] : r[3] - r[1]);
    const uv = (a, b) => (fr ? [esq !== !!o.tras ? r[2] - b : r[0] + b, r[1] + a] : [esq ? r[2] - a : r[0] + a, o.tras ? r[3] - b : r[1] + b]);
    const vec = f => { const s = f[1] === '-' ? -1 : 1; const [u0, v0] = uv(0, 0), [u1, v1] = f[0] === 'a' ? uv(s, 0) : uv(0, s); return [Math.round(u1 - u0), Math.round(v1 - v0)]; };
    const Q = { P, R, m, id, lv, W, N, nome, povo: P.rec.c, uv, vec };
    // (where a line of the lot falls in the frame: a door's middle, a stair's end)
    Q.bOf = q => r2(fr ? (esq !== !!o.tras ? r[2] - q : q - r[0]) : o.tras ? r[3] - q : q - r[1]); Q.aOf = q => r2(fr ? q - r[1] : esq ? r[2] - q : q - r[0]);
    Q.at = (kind, a, b, sa, sb, f, e) => {
      const p = uv(a - sa / 2, b - sb / 2), q = uv(a + sa / 2, b + sb / 2); const rr = [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])].map(r2); const [fu, fv] = vec(f);
      const it = P.at(kind, lv, id, rr, fu, fv, Object.assign({ fixo: 1 }, e || {})); if (!it) P.errs.push(`sem lugar para: ${In.ITEMS[kind].name} (${nome}, ${r2(a)}, ${r2(b)})`); return it; };
    // (a piece by its catalogue size, facing f: its front across it)
    Q.pc = (kind, a, b, f, e, w, d) => { const D = In.ITEMS[kind]; w = w || D.w; d = d || D.d; return f[0] === 'a' ? Q.at(kind, a, b, d, w, f, e) : Q.at(kind, a, b, w, d, f, e); };
    // (against a wall: its back on it — 'fora' the outer, 'patio' the court's, 'b0' and 'bN' the ends —, its middle at p along it)
    Q.en = (kind, wall, p, e, w, d) => { const D = In.ITEMS[kind]; w = w || D.w; d = d || D.d; return wall === 'fora' ? Q.pc(kind, W - d / 2, p, 'a-', e, w, d) : wall === 'patio' ? Q.pc(kind, d / 2, p, 'a+', e, w, d) : wall === 'b0' ? Q.pc(kind, p, d / 2, 'b+', e, w, d) : Q.pc(kind, p, N - d / 2, 'b-', e, w, d); };
    Q.luz = (a, b) => Q.at('lampadario', a, b, 0.45, 0.45, 'a+');
    // (places with no piece: who stands there, the way he looks; laid at the end, on what floor the pieces leave: `depois`)
    Q.posto = (use, pts, e) => { Q.R.depois.push(() => P.marks(lv, id, use, pts.map(([a, b, f]) => { const [u, v] = uv(a, b), [fu, fv] = vec(f); return [r2(u), r2(v), Math.atan2(fu, fv)]; }), Object.assign({ st: 'idle' }, e || {}))); };
    return Q;
  }
  const GUARDA = { papel: 'guarda', oficio: 'guerreiro', faz: 'vigiar' }, HONRA = { papel: 'honra', faz: 'presidir' }, SERVE = { papel: 'criado', faz: 'servir' }, MUSICO = { papel: 'musico', oficio: 'musico', faz: 'tocar' }, ESCRIBA = { papel: 'escriba', oficio: 'escriba', faz: 'escrever' }, PESSOAL = { papel: 'pessoal', faz: 'dormir' }, COZ = { papel: 'cozinheiro', oficio: 'cozinheiro', faz: 'cozinhar' };

  // ------------------------------ the banquet of each people ------------------------------
  // X: the hall as the three palaces have it — the middles of its two doors to the court along it (d1, the honour's; d2), the end its guests come in by
  // (ponta: the colossal's, from the vestibule); in the palace of six its lower end, past the wide opening (B: a room's frame of its own — the
  // sideboard, the musicians, the servants' door at X.d2 of it —, narrower by the servants' stair in its box). From the door of honour one sees the place
  // of honour, or the painted screen before it: no brazier stands in that line
  const BQ = {};
  // (the lamps of a feast stand where one looks: one by the piece that reigns — the bowl, the wall of cups, the screen —, the others between the
  // couches and the chairs, never in the ways nor against a wall where a cloth hangs; by the hall: the palace of six and its lower end, the great, the colossal)
  const LUZ = (Q, X, seis, baixo, grande, colossal) => Q.R.depois.push(() => { for (const [a, b] of X.B ? seis : X.ponta ? colossal : grande) Q.luz(a, b); if (X.B) for (const [a, b] of baixo) X.B.luz(a, b); });
  // the Roman's: triclinia in line — three couches in a U about a low table, the middle one's the honour's, across from the door —, the sideboard of
  // the cups, the musicians' corner
  BQ.romano = (Q, X) => {
    const { W, N } = Q; LUZ(Q, X, [[1.58, 1.18], [0.5, 3.05]], [[1.38, 4.08], [0.5, 1.4]], [[3.38, 5.68], [2.38, 2.28], [2.38, 9.58]], [[0.68, 14.4], [4.48, 14.6], [0.5, 6.3], [0.5, 9], [4.6, 0.5]]); const tri = (b, honra) => { Q.en('leito-banquete', 'fora', b, honra ? HONRA : null); for (const s of [-1, 1]) Q.pc('leito-banquete', r2(W - 1.1), r2(b + s * 1.57), s < 0 ? 'b+' : 'b-'); Q.at('mesa-banquete', r2(W - 2.04), b, 1.0, 0.7, 'a-'); };
    if (X.B) { const B = X.B; tri(2.05, 1); B.en('aparador-tacas', 'fora', X.b2, SERVE); B.en('jarros-pe', 'fora', r2(X.b2 - 1.5), SERVE); B.en('estrado-musico', 'bN', 0.95, MUSICO); B.posto('servir', [[0.45, r2(X.b2 + 1.05), 'a+']], SERVE); return; }
    if (!X.ponta) { const m = r2((X.d1 + X.d2) / 2); tri(X.d1, 1); tri(X.d2, 0); Q.en('aparador-tacas', 'fora', m, SERVE); Q.en('estrado-musico', 'patio', m, MUSICO); Q.at('braseiro-estado', 2.7, m, 0.7, 0.7, 'a+'); Q.posto('servir', [[0.45, r2(X.d2 + 1.4), 'a+'], [0.45, r2(X.d1 + 1.3), 'a+']], SERVE); return; }
    tri(3.35, 0); tri(7.65, 1); tri(11.95, 0); Q.en('parede-tacas', 'bN', 2.55, SERVE); Q.en('estrado-musico', 'patio', 7.65, MUSICO); Q.at('braseiro-estado', 0.55, 10.2, 0.7, 0.7, 'a+'); Q.posto('servir', [[0.45, 5.9, 'a+'], [0.45, 13.5, 'a+']], SERVE);
  };
  // the Greek's: the couches along the walls, all round, a small table before each; the door off the middle; in the free middle the great bowl of the wine
  BQ.grego = (Q, X) => {
    const { W, N } = Q; LUZ(Q, X, [[0.5, 3.08], [3.38, 0.68], [0.5, 0.5]], [[0.36, 1.4]], [[3.28, 4.58], [3.28, 9.88], [4.08, 1.38]], [[3.88, 6.18], [1.18, 3.58], [3.88, 8.88], [3.88, 11.58], [1.68, 9.58], [3.38, 13.28]]); const kl = (wall, p, e) => { Q.en('leito-banquete', wall, p, e); const t = 0.9 + 0.08 + 0.225; const T = (a, b, f) => Q.pc('mesinha-banquete', r2(a), r2(b), f); if (wall === 'fora') T(W - t, p, 'a-'); else if (wall === 'patio') T(t, p, 'a+'); else if (wall === 'b0') T(p, t, 'b+'); else T(p, N - t, 'b-'); };
    if (X.B) { const B = X.B; kl('fora', 2.05, HONRA); kl('b0', 1.95); Q.en('aparador-tacas', 'bN', 3.2, SERVE); Q.pc('cratera-suporte', 1.75, 3.2, 'a+', SERVE);
      for (const b of [1.1, 3.35]) { B.en('leito-banquete', 'fora', b); B.pc('mesinha-banquete', r2(B.W - 1.2), b < 2 ? 1.32 : b, 'a-'); } B.posto('tocar', [[0.95, r2(B.N - 0.9), 'b-']], MUSICO); return; }
    if (!X.ponta) { const c = [0, 1, 2, 3].map(q => r2(X.d1 + q * 2.25)); c.forEach((b, q) => kl('fora', b, q ? null : HONRA)); kl('b0', r2(W - 0.95 - 1.1)); kl('bN', r2(W - 0.95 - 1.1)); const m = r2((X.d1 + X.d2) / 2); kl('patio', r2(m - 1.12)); kl('patio', r2(m + 1.12)); Q.pc('cratera-suporte', 2.5, m, 'a+', SERVE); Q.posto('tocar', [[2.5, r2(m + 1.9), 'b-']], MUSICO); return; }
    for (let q = 0; q < 5; q++) kl('fora', r2(2.3 + q * 2.7)); kl('bN', 2.55, HONRA); kl('patio', 2.35); kl('patio', 6.4); kl('patio', 10.35); Q.en('estrado-musico', 'patio', 8.35, MUSICO); Q.pc('cratera-suporte', 2.5, 5.2, 'a+', SERVE);
  };
  // the Egyptian's: the lion-footed chairs in two rows face to face, each pair with its small table; the couple of honour across from the door or at the
  // end of the room, the jars on their stands under their garlands — no brazier: it is the heat of the Nile —, the harp; the floor between the rows is
  // the dancers'
  BQ.egipcio = (Q, X) => {
    const { W, N } = Q; LUZ(Q, X, [[1.78, 0.88], [3.08, 3.78]], [[1.68, 2.78]], [[3.88, 10.28], [0.88, 4.98], [4.08, 4.08], [4.08, 8.18], [2.38, 0.88]], [[1.48, 14.38], [0.88, 11.48], [0.88, 6.18], [4.18, 1.78], [4.18, 6.08], [4.18, 10.38]]); const par = (wall, p, e) => { const c = 0.33; for (const s of [-1, 1]) Q.en('cadeira-leao', wall, r2(p + s * 0.61), e, 0.55, 0.55); const T = (a, b, f) => Q.pc('mesinha-banquete', a, b, f, null, 0.45, 0.6); if (wall === 'fora') T(r2(W - c), p, 'a-'); else if (wall === 'patio') T(c, p, 'a+'); else if (wall === 'b0') T(p, c, 'b+'); else T(p, r2(N - c), 'b-'); };
    if (X.B) { const B = X.B; par('fora', X.d1, HONRA); par('b0', 1.9); par('fora', r2(N - 1.05)); par('patio', r2(N - 0.95));
      for (const b of [1.0, 2.9]) { for (const s of [-1, 1]) B.en('cadeira-leao', 'fora', r2(b + s * 0.61), null, 0.55, 0.55); B.pc('mesinha-banquete', r2(B.W - 0.33), b, 'a-', null, 0.45, 0.6); } B.en('jarros-pe', 'patio', 0.75, SERVE); B.pc('harpa', 0.8, r2(B.N - 1.35), 'b-', MUSICO); return; }
    if (!X.ponta) { const m = r2((X.d1 + X.d2) / 2); par('b0', 2.5, HONRA); for (let q = 0; q < 4; q++) par('fora', r2(2.2 + q * 2.05)); par('patio', r2(m - 1.0)); par('patio', r2(m + 1.0)); Q.en('jarros-pe', 'bN', 2.85, SERVE); Q.pc('harpa', r2(W - 0.6), r2(N - 1.35), 'b-', MUSICO); Q.en('jarros-pe', 'patio', r2(X.d2 + 1.5), SERVE); return; }
    par('bN', 2.55, HONRA); for (let q = 0; q < 6; q++) par('fora', r2(1.9 + q * 2.15)); par('patio', 2.4); par('patio', 6.3); par('patio', 10.4); Q.en('jarros-pe', 'patio', r2(N - 1.55), SERVE); Q.pc('harpa', 1.0, 8.35, 'b+', MUSICO); Q.posto('servir', [[0.45, 11.65, 'b-']], SERVE);
  };
  // the Aztec's: the mats along the walls, each guest's dish on its own small brazier; the reed seat of who governs across from the door, its low table
  // before it, one painted screen at his side and another before him — no one sees him eat —, the window behind him free; the mats look to him; the drums
  BQ.asteca = (Q, X) => {
    const { W, N } = Q; LUZ(Q, X, [[2.68, 2.68], [3.5, 0.5]], [[1.58, 2.78]], [[2.48, 1.08], [3.98, 5.18], [0.88, 6.28]], [[3.58, 11.78], [4.3, 13.4], [4.08, 8.28], [4.08, 5.28], [4.08, 2.28]]); const es = (wall, p) => { Q.en('esteira-banquete', wall, p); const t = 1.12; if (wall === 'fora') Q.at('braseirinho', r2(W - t), p, 0.3, 0.3, 'a-'); else if (wall === 'patio') Q.at('braseirinho', t, p, 0.3, 0.3, 'a+'); else if (wall === 'b0') Q.at('braseirinho', p, t, 0.3, 0.3, 'b+'); else Q.at('braseirinho', p, r2(N - t), 0.3, 0.3, 'b-'); };
    const rei = (wall, p, lado) => { const D = (d, e) => (wall === 'fora' ? [r2(W - d), r2(p + (e || 0)), 'a-'] : [r2(p + (e || 0)), r2(N - d), 'b-']); const s = D(0.42), t = D(1.12), v = D(0.85, (lado || -1) * 1.0), f = D(2.05); Q.pc('assento-junco', s[0], s[1], s[2], HONRA); Q.pc('mesinha-banquete', t[0], t[1], t[2]);
      Q.pc('biombo', v[0], v[1], wall === 'fora' ? (lado > 0 ? 'b-' : 'b+') : lado > 0 ? 'a-' : 'a+'); Q.pc('biombo', f[0], f[1], f[2]); };
    const fila = (wall, b0, b1) => { const n = Math.floor((b1 - b0 - 0.8) / 1.5 + 1e-6) + 1, p = n > 1 ? (b1 - b0 - 0.8) / (n - 1) : 0; for (let q = 0; q < n; q++) es(wall, r2(b0 + 0.4 + q * p)); };
    if (X.B) { const B = X.B; rei('fora', X.d1, -1); es('b0', 1.25); es('patio', r2(N - 0.55));
      for (const b of [0.65, 2.17, 3.69]) { B.en('esteira-banquete', 'fora', b); B.at('braseirinho', r2(B.W - (b < 1 ? 1.0 : 1.05)), b, 0.3, 0.3, 'a-'); } B.en('jarros-pe', 'patio', 0.75, SERVE); B.posto('tocar', [[0.95, r2(B.N - 0.8), 'b-']], MUSICO); return; }
    if (!X.ponta) { rei('fora', X.d1, -1); fila('b0', 0.6, r2(W - 1.7)); fila('fora', r2(X.d1 + 1.35), r2(N - 1.6)); fila('patio', r2(X.d1 + 0.75), r2(X.d2 - 0.75)); Q.en('jarros-pe', 'bN', 2.4, SERVE); Q.en('estrado-musico', 'bN', 4.0, MUSICO); Q.at('braseiro-estado', 2.5, r2((X.d1 + X.d2) / 2), 0.7, 0.7, 'a+'); Q.posto('servir', [[0.45, r2(X.d2 + 1.0), 'a+']], SERVE); return; }
    rei('bN', 2.55); fila('fora', 1.2, r2(N - 2.7)); fila('patio', 0.9, 3.6); fila('patio', 5.4, 7.4); fila('patio', 9.4, 11.4); Q.en('estrado-musico', 'patio', 8.4, MUSICO); Q.en('jarros-pe', 'patio', r2(N - 1.55), SERVE); Q.posto('servir', [[0.45, 11.5, 'b-']], SERVE);
  };
  // the first cities': two rows of low tables along the long walls, their stools on the wall's side only — nobody's back to the way —, the axis free with
  // the brazier in it, the wall of cups; the high seat of who governs across from the door, or at the end of the hall it looks down
  BQ.classico = (Q, X) => {
    const { W, N } = Q; LUZ(Q, X, [[3.38, 0.78]], [[0.3, 1.25]], [[3.48, 9.88], [3.28, 2.58], [1.78, 4.2]], [[1.6, 12.5], [4.0, 14.4], [3.58, 5.4], [3.58, 10.88], [0.68, 0.8]]); // (never before the way in between two tables)
    const par = (q, wall, b) => { for (const s of [-1, 1]) q.en('banquinho', wall, r2(b + s * 0.3)); q.at('mesa-banquete', wall === 'fora' ? r2(q.W - 0.9) : 0.9, b, 0.7, 1.0, wall === 'fora' ? 'a-' : 'a+'); };
    const fila = (q, wall, b0, b1) => { const n = Math.floor((b1 - b0) / 1.6 + 1e-6) + 1, p = n > 1 ? (b1 - b0) / (n - 1) : 0; for (let k = 0; k < n; k++) par(q, wall, r2(b0 + k * p)); }; // (the first's middle, the last's: 1.6 m apart at the least, a way in between two pairs)
    const alto = (wall, p) => { if (wall === 'fora') { Q.pc('cadeira-alta', r2(W - 0.35), p, 'a-', Object.assign({ hand: 3 }, HONRA)); Q.at('mesa-banquete', r2(W - 1.1), p, 0.7, 1.0, 'a-'); for (const s of [-1, 1]) Q.at('banquinho', r2(W - 1.1), r2(p + s * 0.75), 0.4, 0.4, s < 0 ? 'b+' : 'b-'); } else { Q.pc('cadeira-alta', p, r2(N - 0.35), 'b-', Object.assign({ hand: 3 }, HONRA)); Q.at('mesa-banquete', p, r2(N - 1.1), 1.0, 0.7, 'b-'); } };
    if (X.B) { const B = X.B; alto('fora', X.d1); Q.en('parede-tacas', 'b0', 1.35, SERVE); par(Q, 'patio', r2(N - 1.3)); fila(B, 'fora', 1.42, 3.2); B.en('estrado-musico', 'bN', 0.95, MUSICO); return; }
    if (!X.ponta) { const m = r2((X.d1 + X.d2) / 2); alto('fora', X.d1); fila(Q, 'fora', r2(X.d1 + 2.1), r2(N - 1.6)); fila(Q, 'patio', r2(X.d1 + 1.3), r2(X.d2 - 1.2)); Q.en('parede-tacas', 'bN', 2.95, SERVE); Q.en('estrado-musico', 'b0', 1.6, MUSICO); Q.at('braseiro-estado', 2.5, m, 0.7, 0.7, 'a+'); return; }
    alto('bN', 2.55); fila(Q, 'fora', 1.75, r2(N - 2.5)); par(Q, 'patio', 2.45); par(Q, 'patio', 6.1); par(Q, 'patio', 10.4); Q.en('parede-tacas', 'patio', r2(N - 1.35), SERVE); Q.en('estrado-musico', 'patio', 8.3, MUSICO);
  };

  // ------------------------------ the other rooms ------------------------------
  const FOGO = { asteca: ['fogao-comal', 1.2, 0.7], nordico: ['lareira', 1.4, 0.6], egipcio: ['forno-barro', 1.0, 1.0] }, fogoDe = p => FOGO[p] || ['fogao', 1.2, 0.6];
  // the kitchen: the fire on the wall across from the door's side — the back one —, the bread's oven by it, the table in the middle, the food on its shelves and in its jars; the
  // cook, who tastes each dish before it goes (the taster), the servant who waits at the table with the platter
  function cozinha(Q, X) {
    const { W, N } = Q, [fk, fw, fd] = fogoDe(Q.povo), m = X.porta, k2 = Q.povo === 'egipcio' ? 'fogao' : Q.povo === 'asteca' ? 'fogao-comal' : 'forno', w2 = In.ITEMS[k2].w; const PROVA = { papel: 'provador', faz: 'provar' };
    if (Q.povo !== 'nordico') { // (beside it the servants' stair in its box — X.caixa — or the wall outside: the fires on the back wall, off the leaf of every door)
      if (!X.caixa) { // (the palace of six: at the end of the wing, the court's door by the back wall: the fires past its leaf)
        Q.en(fk, 'b0', r2(1.4 + fw / 2), COZ, fw, fd); Q.en(k2, 'b0', r2(W - w2 / 2 - 0.02), COZ); const b = r2(Math.min(N < 3.6 ? 2.32 : N - 1.3, 2.35)); Q.pc('mesa', 2.15, b, 'a+', PROVA); Q.en('jarros', 'bN', r2(W - 0.5)); Q.en('despensa', 'bN', 0.75); if (N > 3.6) { Q.en('lenha', 'fora', 2.1); Q.en('anforeira', 'patio', r2(N - 1.1)); }
        Q.posto('servir', [[0.5, r2(m + 0.95), 'a+']], SERVE); return; }
      const g = N > 7, u = r2(W / 2 + (g ? 0.3 : 0.12)), a0 = g ? 0.9 : 0.02; Q.en(fk, 'b0', r2(a0 + fw / 2), COZ, fw, fd); Q.en(k2, 'b0', r2(a0 + fw + (g ? 0.1 : 0.02) + w2 / 2), COZ); Q.pc('mesa', u, r2(g ? 2.9 : m + 1.75), 'a+', PROVA, 1.6, 0.8); if (g) Q.pc('mesa', u, 5.0, 'a+', null, 1.6, 0.8);
      Q.en('despensa', 'fora', 2.1); Q.en('anforeira', 'fora', 3.4); Q.en('jarros', 'fora', 4.7); Q.en('lenha', 'patio', r2(m + 1.35)); if (g) { Q.en('despensa', 'fora', 5.7); Q.en('despensa', 'fora', 6.8); }
      Q.posto('servir', [[0.5, r2(m - 0.95), 'a+']], SERVE); return; }
    const U = X.livre || Q.W, big = Q.W > 5.5; // (the Norse's, no stair)
    Q.en(fk, 'b0', r2(0.25 + fw / 2), COZ, fw, fd); Q.en(Q.povo === 'egipcio' ? 'fogao' : Q.povo === 'asteca' ? 'fogao-comal' : 'forno', 'b0', X.livre ? r2(0.55 + fw + 0.6) : r2(0.6 + fw + 0.6), COZ);
    if (big) { const b = r2(Math.min(N - 1.6, 2.9)); Q.pc('mesa', 2.3, b, 'a+', { papel: 'provador', faz: 'provar' }, 1.6, 0.8); if (N > 6) Q.pc('mesa', 2.3, r2(b + 2.4), 'a+', null, 1.6, 0.8); Q.en('despensa', 'patio', r2(N > 6 ? N / 2 : N - 0.75)); if (N > 6) { Q.en('anforeira', 'patio', r2(N - 0.75)); Q.en('jarros', 'bN', r2(U - 0.6)); } else { Q.en('jarros', 'bN', 5.4); Q.en('anforeira', 'bN', 4.2); Q.en('lenha', 'fora', 0.75); } }
    else { const tr = !X.livre && N > 3.8; Q.pc('mesa', tr ? 2.2 : r2(X.livre ? U - 1.35 : 2.35), tr ? 2.25 : r2(Math.min(m + 0.35, N - 1.35)), tr ? 'b+' : 'a+', { papel: 'provador', faz: 'provar' }); Q.en('despensa', 'bN', X.livre ? 2.4 : N > 3.8 ? 2.7 : 3.4); if (!X.livre) { Q.en('jarros', 'bN', 1.5); if (N > 3.8) Q.en('lenha', 'fora', r2(N - 0.6)); } else Q.en('jarros', 'patio', r2(N - 1.2)); }
    Q.posto('servir', [[0.5, r2(m + 1.0), 'a+']], SERVE);
  }
  // the guard at the foot of the family's stair: the arms on their rack across from the door, a cot on each side of it, the bench; the post at the stair
  function guarda(Q, X) {
    const { W, N } = Q, m = X.porta;
    if (Q.m.wing === 'frente') { // (the colossal's: along the front wing)
      const U = X.escada ? r2(W - 1.45) : W; Q.en('armeiro', 'bN', 1.45); Q.en('armeiro', 'bN', 3.1); Q.pc('catre', r2(0.95), r2(m + 1.35), 'a+', { papel: 'guarda', faz: 'dormir' }); Q.pc('catre', r2(0.95), r2(m + 2.4), 'a+', { papel: 'guarda', faz: 'dormir' }); Q.en('banco', 'patio', 2.0); Q.at('mesa', 2.0, 2.1, 0.7, 1.1, 'a+'); Q.luz(0.35, 0.35); Q.luz(0.35, r2(N - 0.35)); Q.posto('posto-guarda', [[X.escada ? r2(U - 0.45) : r2(W - 0.5), 0.45, 'b+']], GUARDA); return; }
    const U = X.escada ? r2(W - 1.45) : W; const arma = X.escada ? r2(U - 0.25) : r2(W - 0.25);
    Q.pc('armeiro', arma, m, 'a-'); const CATRE = { papel: 'guarda', faz: 'dormir' }; if (X.escritorio) for (const b of [r2(m + 1.85), r2(Math.min(m + 3.35, N - 0.53))]) Q.pc('catre', 0.95, b, 'a+', CATRE); // (the door to the study by the court's wall: the cots past the court's door, a hand off the kitchen's hearth behind the end wall)
    else { Q.pc('catre', r2(0.95), 0.4, 'b+', CATRE, 1.9, 0.8); Q.pc('catre', 0.4, r2(N - 0.97), 'a+', CATRE, 1.9, 0.8); }
    if (!X.escada) { Q.en('banco', 'fora', r2(N - 0.75)); Q.en('armeiro', 'fora', r2(Math.max(1.0, m - 1.75))); Q.luz(r2(W - 0.35), r2(N - 0.3 - 1.3)); } else if (X.escritorio) Q.luz(0.3, r2(m + 0.92)); else Q.luz(r2(U - 0.3), r2(X.pe - 0.35));
    Q.posto('posto-guarda', X.escada ? [[r2(U - 0.45), r2(X.pe + 0.4), 'a-']] : [[r2(W / 2), r2(N - 0.5), 'b-']], GUARDA);
  }
  // the study of who governs: the table with the seal across from its door, the ruler behind it, his back to the outer wall, facing who comes in; the
  // table of the map before the other door; the shelves of the archive on the end walls — the Norse's none: its law is memory —; the scribes in the
  // greater ones; the guard at the treasury's door (frame: b from the treasury's end). X.mesa: the desk's middle along the wing
  function gabinete(Q, X) {
    const { W, N } = Q, NO = Q.povo === 'nordico', ta = X.tesouro, d = X.mesa; const ARQ = { papel: 'arquivista', faz: 'arquivar' };
    if (X.eixo) { // (the great Norse's: the desk by the treasury's wall)
      Q.pc('cadeira-alta', X.eixo, 0.42, 'b+', { hand: 2, papel: 'governante', faz: 'governar' }); Q.at('mesa-gabinete', X.eixo, 1.24, 1.6, 0.8, 'b+'); Q.at('mesa-mapa', 2.75, r2(N - 0.75), 1.8, 1.2, 'b-'); Q.en('arca', 'patio', r2(N - 0.55)); Q.luz(r2(W - 0.35), r2(N - 0.35)); Q.posto('posto-guarda', [[r2(ta + (ta > W / 2 ? -0.75 : 0.75)), 0.42, 'b+']], GUARDA); return; }
    Q.pc('cadeira-alta', r2(W - 0.4), d, 'a-', { hand: 2, papel: 'governante', faz: 'governar' }); Q.at('mesa-gabinete', r2(W - 1.24), d, 0.8, 1.6, 'a-');
    if (X.mapa) Q.at('mesa-mapa', X.mapa[0], X.mapa[1], 1.2, 1.8, 'a+'); if (!NO) for (const [w, p] of X.estantes) Q.en('estante-arquivo', w, p, ARQ);
    (X.escribas || []).forEach(([w, p], q) => Q.en('mesa-escriba', w, p, q ? ESCRIBA : { papel: 'secretario', oficio: 'escriba', faz: 'escrever' })); for (const [k, w, p] of X.outros || []) Q.en(k, w, p); for (const [a, b] of X.luz) Q.luz(r2(a), r2(b));
    if (X.guarda) Q.posto('posto-guarda', [X.guarda], GUARDA);
  }
  // the treasurer's room before the great palace's treasury: his desk at its end, the way to its locked door and to the study past it
  function tesoureiro(Q) { Q.en('mesa-escriba', 'b0', r2(Q.W / 2), { papel: 'tesoureiro', oficio: 'escriba', faz: 'conferir' }); }
  // the treasury: the chest of iron — the people's strongboxes — against the wall across from its door, the shelves along the sides, the way free down the
  // middle (frame: b from its door's wall)
  function tesouro(Q, X) {
    const { W, N } = Q, RO = Q.povo === 'romano', ck = RO ? 'arca-ferro' : 'cofre', cw = RO ? 1.0 : 0.7; const n = X.n || 2, da = X.porta; const M = { papel: 'mordomo', faz: 'guardar' };
    if (X.raso) { Q.en(ck, 'bN', r2(Math.min(W - cw / 2 - 0.05, da)), M, cw, 0.6); let a = r2(da - Math.max(0.6, cw / 2 + 0.1)); const s = 1.6; const lado = da > W / 2 ? 1 : -1; a = lado > 0 ? a - s / 2 : r2(da + Math.max(0.6, cw / 2 + 0.1) + s / 2); for (let q = 0; q < 3 && a - s / 2 > 0 && a + s / 2 < W; q++, a = r2(a - lado * (s + 0.05))) Q.en('estante-tesouro', 'bN', r2(a)); if (X.luz) Q.luz(...X.luz); else Q.luz(Math.max(0.3, Math.min(W - 0.3, r2(da + lado * (cw / 2 + 0.55)))), r2(Q.N - 0.32)); return; } // (no window: a lamp stand by the chest, on its free side — D-1094)
    if (X.sala) { // (the great palace's: a room one goes into — the chests across from its door, the shelves at both ends, the window's light on them)
      for (let q = 0; q < 2; q++) Q.en(ck, 'fora', r2(X.sala - 0.4 + q * (cw + 0.1)), q ? null : M, cw, 0.6); Q.en('estante-tesouro', 'b0', r2(W - 1.65)); for (const a of [0.85, 2.5]) Q.en('estante-tesouro', 'bN', a); Q.luz(0.3, 0.3); return; }
    const t = (n * cw + (n - 1) * 0.12); for (let q = 0; q < n; q++) Q.en(ck, 'bN', r2(Math.max(0.55 + t / 2, Math.min(W - 0.55 - t / 2, da)) - t / 2 + cw / 2 + q * (cw + 0.12)), q ? null : M, cw, 0.6);
    for (const [w, p] of X.estantes) Q.en('estante-tesouro', w, p); for (const [a, b] of X.luz || []) Q.luz(a, b); if (X.mesa) Q.at('mesa', X.mesa[0], X.mesa[1], 1.1, 0.7, 'b+', { papel: 'mordomo', faz: 'conferir' });
  }
  // the servants' dormitory: the cots with their heads to the court's wall, the cupboard, the bench, the table where they eat; who keeps the house
  // (b from the front: the stair's well and its landing at the outer side)
  function servico(Q, X) {
    const { W, N } = Q; const cama = (a, b, f) => Q.pc('catre', a, b, f, PESSOAL);
    for (const [a, b, f] of X.camas) cama(r2(a), r2(b), f); for (const [k, w, p] of X.outros) Q.en(k, w, p); for (const [a, b] of X.luz) Q.luz(r2(a), r2(b)); if (X.mesa) Q.pc('mesa-casa', X.mesa[0], X.mesa[1], 'b+', { papel: 'mordomo', faz: 'mandar' }); void W; void N;
  }
  // a guests' room: the bed for two and one more, the chest, the lamp (the door at b = N, or at a = 0)
  function hospedes(Q, X) {
    const { W, N } = Q; X = X || {}; const e = { papel: 'hospede', faz: 'dormir' };
    Q.pc('cama-casal', r2(W - 0.75), 0.98, 'b+', e); if (W >= 3.5) Q.pc('cama', r2(W - 1.5 - 0.6 - 0.45), 0.98, 'b+', e); Q.luz(r2(W - 1.78), 0.28); if (N > 3) Q.en('arca', 'fora', r2(N - (N > 4.6 ? 0.6 : N >= 3.5 ? 0.8 : 0.55))); if (N > 4.6) Q.at('mesa', r2(W - 0.4), 3.1, 0.7, 1.1, 'a-');
  }
  // the family's hall: the bench along the court's wall that is also the bed of the elder sons, the table under the front windows, the loom, the fire
  function familia(Q, X) {
    const comer = Q.povo === 'egipcio' || Q.povo === 'asteca'; for (const [w, p, k] of X.bancos) Q.en('banco-cama', w, p, { places: k }, r2(k * 0.7), 0.85);
    const T = X.mesa; if (comer) Q.at('esteira-comer', T[0], T[1], 0.8, 0.8, 'b+'); else Q.at('mesa-casa', T[0], T[1], T[2] ? 1.0 : 1.25, T[2] ? 1.25 : 1.0, T[2] ? 'a+' : 'b+');
    if (X.tear) Q.en('tear', X.tear[0], X.tear[1]); for (const [k, w, p] of X.outros || []) Q.en(k, w, p); for (const [a, b] of X.luz || []) Q.luz(r2(a), r2(b));
  }
  // the chamber of who governs, a couple's: the great bed with its head against the far wall, on the axis of who comes in, nothing within a metre of its sides
  // but the lamps in the corners; the cradle, the family's altar, the chests, the table — the grown children sleep in their own room
  function camara(Q, X) {
    const { W, N } = Q, NO = Q.povo === 'nordico', c = X.eixo || r2(W / 2), lado = X.cama || 'b0'; // ('b0' or 'bN': the bed's wall)
    const B = d => (lado === 'b0' ? d : r2(N - d)), f = lado === 'b0' ? 'b+' : 'b-', REI = { papel: 'governante', faz: 'dormir' };
    if (NO) { Q.pc('cama-fechada', c, B(1.03), f, REI); if (X.luz) Q.luz(X.luz[0], B(X.luz[1])); } else { Q.pc('cama-casal', c, B(0.98), f, REI); for (const s of [-1, 1]) Q.luz(r2(c + s * Math.min(W / 2 - 0.27, 2.0)), B(0.3)); }
    for (const [k, w, p, e, l, d] of X.outros) Q.en(k, w, w === 'patio' || w === 'fora' ? B(p) : p, e, l, d);
    if (X.comer) Q.at('mesa-casa', X.comer[0], B(X.comer[1]), 1.0, 1.25, 'a+');
    if (X.mesa) { Q.at('mesa-banquete', X.mesa[0], B(X.mesa[1]), 0.7, 1.0, 'a+'); for (const s of [-1, 1]) Q.at('cadeira', X.mesa[0], r2(B(X.mesa[1]) + s * 0.85), 0.5, 0.5, s < 0 ? 'b+' : 'b-'); }
    for (const [a, b] of X.luz2 || []) Q.luz(a, B(b)); // (a second light in the half of the door)
    if (X.camareiro) Q.posto('servir', [[r2(X.camareiro[0]), B(X.camareiro[1]), X.camareiro[2]]], { papel: 'camareiro', faz: 'servir' });
  }
  // the dressing room before it: the cupboard, the chests of the clothes, the chair; who waits on the ruler
  function vestir(Q, X) { for (const [k, w, p] of X.outros) Q.en(k, w, r2(p)); for (const [a, b] of X.luz) Q.luz(r2(a), r2(b)); Q.posto('servir', [X.camareiro], { papel: 'camareiro', faz: 'servir' }); }
  // ------------------------------ every room of the court, in the three sizes ------------------------------
  // (the middles of a room's doors by the wall they are in: 'patio', 'fora', 'b0', 'bN'; and of the flight that stands in it)
  function portas(Q) {
    const { R, m, lv } = Q, r = m.r, out = { patio: [], fora: [], b0: [], bN: [] };
    for (const w of R.walls) { if (w.lv !== lv) continue; for (const o of w.ops) { if (o.k === 'janela') continue; const vert = Math.abs(w.a[0] - w.b[0]) < 0.01, x = vert ? w.a[0] : o.p[0], z = vert ? o.p[1] : w.a[1]; if (x < r[0] - 0.5 || x > r[2] + 0.5 || z < r[1] - 0.5 || z > r[3] + 0.5) continue;
      const fr = m.wing === 'frente', A = Q.aOf(fr ? z : x), B = Q.bOf(fr ? x : z); const noA = vert !== fr; if (noA ? A > 0 && A < Q.W : B > 0 && B < Q.N) continue; if (noA) { if (B > 0 && B < Q.N) out[A <= 0 ? 'patio' : 'fora'].push(B); } else if (A > 0 && A < Q.W) out[B <= 0 ? 'b0' : 'bN'].push(A); } }
    for (const k in out) out[k].sort((x, y) => x - y); return out;
  }
  // the furniture of every room but the hall of state's three: true, or the plan's errors say what found no place — a room at a time, a pause
  // between two (D-1070)
  In.corte = function* (P, R, ids) {
    const NO = R.NO, S = R.salas, n0 = P.errs.length; R.depois = [];
    const sala = (nome, fn, o) => { const Q = quadro(P, R, ids, nome, o); if (Q) { Q.pt = portas(Q); fn(Q); } };
    const lanceDe = Q => R.stairs.find(s => { const r = Q.m.r, h = s.r; return h[0] >= r[0] - 0.01 && h[2] <= r[2] + 0.01 && h[1] >= r[1] - 0.01 && h[3] <= r[3] + 0.01; });
    const REI = { papel: 'governante', faz: 'dormir' };
    // ---- the family: first of all its chamber, its beds, its table — the places of a plan are given out in the order of its pieces, and who lives here
    // sleeps and eats among its own before a guest's bed, a guard's cot or a seat of the banquet ----
    yield; sala('camara', Q => { const { W, N } = Q;
      if (NO && !R.mid && !R.big) Q.pc('cama-fechada', r2(W - 0.8), r2(N - 1.07), 'b-'); // (a hand off the wall: the kitchen's hearth is behind it)
      if (NO && !R.big) return camara(Q, { outros: [['arca', 'patio', 2.75], ['berco', 'patio', 5.85], ['banco-cama', 'fora', 4.25, { places: 6 }, 4.2, 0.85]], comer: [0.7, 4.2], luz2: [[0.5, 1.2], [0.38, 5.25]], camareiro: [0.5, 8.6, 'b+'] });
      if (NO) return camara(Q, { cama: 'bN', eixo: 1.35, outros: [['cama-fechada', 'bN', 3.75], ['banco-cama', 'fora', 4.3, { places: 3 }, 2.1, 0.85], ['berco', 'patio', 2.75], ['arca', 'patio', 4.2]], luz: [2.55, 0.3], camareiro: [0.6, 5.4, 'a+'] });
      if (R.big) return camara(Q, { outros: [['berco', 'fora', 2.6], ['oratorio', 'fora', 3.9], ['arca', 'patio', 0.95], ['arca', 'patio', 2.0]], mesa: [0.8, r2(N - 1.35)], luz2: [[1.55, 3.9]] });
      if (R.mid) return camara(Q, { outros: [['berco', 'fora', 1.3], ['oratorio', 'fora', r2(N - 0.6)], ['arca', 'patio', 1.2], ['arca', 'patio', 2.35]], luz2: [[0.5, r2(Math.min(3.2, N - 0.24))]] });
      return camara(Q, { outros: [['berco', 'fora', 2.55], ['arca', 'patio', 2.55], ['oratorio', 'patio', r2(N - 0.55)]], luz2: [[3.05, r2(N - 0.9)]] }); });
    yield; sala('vestir', Q => { const { W, N } = Q;
      if (R.big) return vestir(Q, { outros: [['armario', 'bN', 1.0], ['armario', 'bN', r2(W - 1.0)], ['arca', 'b0', 1.0], ['arca', 'b0', r2(W - 1.0)], ['cadeira', 'fora', r2(N / 2)]], luz: [[0.3, r2(N / 2 + 0.6)]], camareiro: [0.45, r2(N / 2), 'a+'] });
      if (R.mid) return vestir(Q, { outros: [['armario', 'fora', 0.7], ['arca', 'bN', 2.3], ['arca', 'bN', 3.35], ['cadeira', 'patio', 0.35]], luz: [[r2(W - 0.3), r2(N - 0.3)]], camareiro: [1.35, 0.4, 'b+'] });
      return vestir(Q, { outros: [['armario', 'patio', 0.75], ['arca', 'patio', 1.95], ['arca', 'fora', 0.75], ['cadeira', 'fora', 1.75]], luz: [[0.3, r2(N - 0.3)], [r2(W - 0.3), r2(N - 0.3)]], camareiro: [r2(W - 0.45), 2.45, 'a-'] }); });
    yield; sala('familia', Q => { const { W, N } = Q;
      if (NO && R.mid) { for (const w of ['b0', 'bN']) Q.en('cama-fechada', w, r2(W - 1.8), w === 'b0' ? REI : null); Q.en('berco', 'b0', r2(W - 2.95)); Q.luz(r2(W - 0.3), 0.3); Q.at('mesa-casa', 2.55, 6.4, 1.0, 1.25, 'a+'); Q.en('braseiro', 'patio', r2((Q.pt.patio[0] + Q.pt.patio[1]) / 2 + 1.6)); Q.posto('servir', [[1.7, 1.2, 'a+']], { papel: 'camareiro', faz: 'servir' });
        return familia(Q, { bancos: [['fora', 4.7, 7], ['fora', 9.7, 3]], mesa: [2.55, 4.6, 1], tear: ['patio', r2((Q.pt.patio[0] + Q.pt.patio[1]) / 2 - 1.0)], outros: [['arca', 'bN', 1.9], ['arca', 'bN', 0.9]], luz: [[r2(W - 0.3), 7.9]] }); }
      if (NO) return familia(Q, { bancos: [['fora', 5.6, 9], ['patio', 7.6, 3]], mesa: [2.5, 3.6], tear: ['b0', 4.15], outros: [['arca', 'bN', 3.65], ['braseiro', 'patio', 2.9]], luz: [[0.35, 0.45], [0.35, r2(N - 0.35)]] });
      if (R.big) return familia(Q, { bancos: [['patio', 4.55, 7]], mesa: [2.0, 4.6], tear: ['bN', 2.0], outros: [['arca', 'patio', 1.6]], luz: [[0.35, 0.35]] });
      if (R.mid) return familia(Q, { bancos: [['patio', 3.0, 6]], mesa: [2.2, r2(N - 1.25)], outros: [['arca', 'bN', 0.75]], luz: [[3.2, r2(N - 0.6)]] });
      const k = N > 6 ? 6 : 5, s = R.stairs.find(q => q.quem === 'familia'), pe = Q.bOf(s.hole[3]); // (the bench along the court, the table past the stair's well; where the wing is the Aztec's shorter one, the mat between them)
      return familia(Q, { bancos: [['patio', r2(Math.min(0.9, N - 0.95 - k * 0.7) + k * 0.35), k]], mesa: N > 6 ? [2.55, r2(Math.max(pe + 0.95, N - 0.95))] : [2.0, 4.2], luz: [N > 6 ? [r2(W - 0.3), r2(N - 0.3)] : [1.42, r2(N - 0.37)]] }); });
    yield; sala('jantar', Q => { const { W, N } = Q; Q.at('mesa-casa', r2(W / 2 + 0.2), r2(N / 2), 1.3, 2.8, 'b+'); for (const s of [-1, 1]) Q.luz(r2(W - 0.35), r2(N / 2 + s * (N / 2 - 0.35))); Q.en('aparador-tacas', 'fora', r2(N / 2), SERVE); Q.en('jarros', 'patio', r2(N / 2)); });
    yield; sala('filhos', Q => { const { W, N } = Q; const c = (a, b, f) => Q.pc('cama', a, b, f);
      const n = R.big ? 6 : 5; if (R.big || R.mid) { const p = Math.min(1.1, (N - 1.0) / (n - 1)); for (let q = 0; q < n; q++) c(r2(W - 0.98), r2(0.5 + q * p), 'a-'); if (R.big) { Q.en('arca', 'patio', 0.8); Q.luz(0.35, r2(N - 0.5)); } return; }
      for (const a of [1.62, 2.6, 3.54]) c(a, r2(N - 0.98), 'b-'); if (N > 3.2) { Q.en('arca', 'fora', 0.55); Q.luz(0.35, r2(N - 0.35)); } });
    // ---- the banquet ----
    yield; sala('banquete', Q => {
      const p = Q.pt; if (R.big) return BQ[Q.povo](Q, { ponta: 1, d2: p.patio[0] });
      if (R.mid) return BQ[Q.povo](Q, { d1: p.patio[0], d2: p.patio[1] });
      const B = quadro(P, R, ids, 'banquete2'); BQ[Q.povo](Q, { d1: p.patio[0], B, b2: portas(B).patio[0] });
    }, { tras: !!R.mid });
    // ---- the kitchen, the guard ----
    yield; sala('cozinha', Q => cozinha(Q, { porta: Q.pt.patio[0], caixa: !NO && (R.mid || R.big) }));
    yield; sala('guarda', Q => { const s = lanceDe(Q); guarda(Q, { porta: Q.pt.patio[0], escritorio: !NO && !R.mid && !R.big, escada: !!s, pe: s && Q.m.wing !== 'frente' ? Q.bOf(s.dv > 0 ? s.r[1] : s.r[3]) : 0 }); });
    // ---- the study and the treasury ----
    yield; sala('gabinete', Q => { const { W, N } = Q, ta = Q.pt.b0[0], d = Q.pt.patio;
      if (NO && R.mid) return gabinete(Q, { tesouro: ta, eixo: 2.3 });
      if (NO && !R.big) return gabinete(Q, { tesouro: ta, mesa: d[0], outros: [['banco', 'b0', 0.65], ['arca', 'patio', r2(N - 0.6)]], luz: [[W - 0.26, r2(N - 0.26)]], guarda: [r2(ta - 0.75), 0.42, 'b+'] }); // (its light by the wall of the great tree, D-1094: in the corner — past the desk's end it stood in the way to the ruler's chair, 35 cm left of it, L-2508)
      if (R.big) return gabinete(Q, { tesouro: ta, mesa: d[0], mapa: [3.0, d[1]], estantes: [['b0', 1.39], ['b0', 3.02], ['bN', 1.0], ['bN', 2.65]], escribas: NO ? [] : [['patio', 4.0], ['fora', 4.2]], outros: NO ? [['arca', 'b0', 1.39], ['arca', 'bN', 1.0]] : [], luz: [[W - 0.3, 3.2], [0.3, 0.75], [W - 0.3, 5.3], [0.3, N - 0.75]], guarda: [r2(ta - 0.8), 0.42, 'b+'] });
      if (R.mid) return gabinete(Q, { tesouro: ta, mesa: d[0], mapa: [1.05, 2.6], estantes: [['b0', 2.55], ['b0', 4.17], ['bN', 0.85], ['bN', 4.17]], escribas: [['fora', 2.35], ['patio', r2(d[0] + 1.75)]], luz: [[3.0, d[0] - 1.1], [W - 0.3, d[0] + 1.35], [0.3, d[0] - 0.85]] });
      return gabinete(Q, { tesouro: ta, mesa: d[0], mapa: [0.65, 1.05], estantes: [['bN', 2.6]], outros: [['arca', 'fora', 1.65]], luz: [[W - 0.3, 2.35], [0.28, 2.3]], guarda: [r2(ta - 0.85), 0.42, 'b+'] }); }, { tras: R.big || (NO && !R.mid) });
    yield; sala('tesoureiro', tesoureiro);
    yield; sala('tesouro', Q => { const d = Q.pt.b0[0];
      if (R.big) { const [w, c] = Q.povo === 'romano' ? [1.0, 'arca-ferro'] : [0.7, 'cofre']; const n = 4, m = Q.pt.patio[0], M = { papel: 'mordomo', faz: 'guardar' }; // (the vault: its door in the wall of the court, the chests in a row across from it, the shelves at both ends)
        const p0 = r2(Math.min(Q.N - 0.7 - n * (w + 0.1) + 0.1, Math.max(0.7, m - n * (w + 0.1) / 2))); for (let q = 0; q < n; q++) Q.en(c, 'fora', r2(p0 + w / 2 + q * (w + 0.1)), q ? null : M, w, 0.6);
        for (const e of ['b0', 'bN']) for (const a of [2.3, 3.95]) Q.en('estante-tesouro', e, a); Q.at('mesa', 2.4, 3.0, 0.7, 1.1, 'a+', { papel: 'mordomo', faz: 'conferir' }); Q.luz(0.4, r2(m > 3 ? 1.0 : Q.N - 1.0)); return; }
      if (NO) return tesouro(Q, { porta: d, raso: 1, luz: R.mid ? [0.3, 0.3] : null });
      if (R.mid) return tesouro(Q, { sala: Q.pt.patio[0] });
      return tesouro(Q, { porta: d, n: 2, estantes: [['patio', 2.6], ['patio', 0.95]], luz: [[r2(Q.W - 0.27), r2(Q.N - 0.3)]] }); }, { tras: !(NO && !R.mid) && !(R.mid && !NO) });
    // ---- the servants ----
    yield; sala('servico', Q => { const { W, N } = Q; const cs = (n, b0, dp, a) => Array.from({ length: n }, (_, q) => [a || 0.95, b0 + q * dp, 'a+']);
      if (NO) { const n = Math.min(4, Math.floor((N - 0.3) / 0.95)); return servico(Q, { camas: cs(n, 0.5, 0.95, W - 0.95).map(c => [c[0], c[1], 'a-']), outros: [['armario', 'bN', 0.65]], luz: [[0.35, 0.35]], mesa: null }); }
      const cf = (n, b0, dp) => cs(n, b0, dp, W - 0.95).map(c => [c[0], c[1], 'a-']); // (their heads to the wall of the stair's box: the way along the court's wall)
      if (R.big) return servico(Q, { camas: cf(6, 0.5, 0.95), outros: [['armario', 'b0', 0.65], ['banco', 'patio', 4.0]], luz: [[0.35, r2(N - 1.5)]], mesa: [1.05, 2.9] });
      if (R.mid) return servico(Q, { camas: cf(5, 0.42, 0.9), outros: [['armario', 'patio', 0.7], ['banco', 'patio', 2.9]], luz: [[0.3, 1.7]], mesa: null });
      const n = Math.floor((N - 0.98) / 0.9); return servico(Q, { camas: cs(n, 1.42, 0.9), outros: [], luz: [[0.3, 0.3]], mesa: null }); }); // (the first cot past the door's square)
    // ---- the guests ----
    for (const k of ['hospedes', 'hospedes2', 'hospedes3']) { yield; sala(k, Q => hospedes(Q), { tras: R.big || k === 'hospedes2' }); }
    void REI; return P.errs.length === n0;
  };
  In.sala = { quadro, banquete: BQ, cozinha, guarda, gabinete, tesouro, tesoureiro, servico, hospedes, familia, camara, vestir, GUARDA };
})(window.G);
