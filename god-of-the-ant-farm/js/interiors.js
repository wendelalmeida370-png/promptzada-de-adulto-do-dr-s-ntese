'use strict';
// ============================================================
//  Interiors: the space inside every building — storeys, rooms,
//  walls, doors, windows, stairs and the furniture with its uses —
//  one definition for the god's plan, the body and the people of
//  the world, in metres from the north-west corner of the lot.
//  A plan is a pure function of the building's id and of a small
//  record kept on it (b.ip): what its builders knew, the climate
//  and the place it was built in, the family of plan they chose,
//  and every fact of its life since (the works, the people moving
//  in, renovations, a new use, damage, abandonment, the ruin). It
//  draws from a chance of its own, seeded by the id — never the
//  world's (G.R) nor the eye's (G.VR) — so it is the same plan
//  entered, left, saved, seen from above or found a century
//  later, until a fact of its life changes the record.
//  The record is written in the world's step only (the life of
//  the buildings in village.js calls in here); the plan, its
//  inner grid, the state of its doors and who sleeps in which bed
//  are read from anywhere, and never change the world.
//
//  What the houses of the interiors 3 (the wave B, D-1490 to D-1497)
//  ask of it — besides P.quadro and P.noite, the kit's two tools
//  of int-quadro.js, whose head is their manual:
//   P.volta(lv0, lv1, [{ r, du, dv, mao }], top) → the stair | null
//     the stair that turns at the wall, up one lane and back by the
//     other, coming out over where it began: the first of the boxes
//     that takes it (r, the climb of its first lane, the hand it
//     turns to: 1 the right); top(room) → 1 where it may come out.
//     In a stacked house, the same box storey over storey.
//   In.viaOf(plan, stair, lv) → [[x, z, y]…] the points between its
//     two ends, from the storey lv ([] for a straight flight);
//   In.peDe(stair), In.topoDe(stair) → { r, dir } where one steps on
//     it below and off it above: every flight's, straight or not;
//   item.noite: a mat of the night, on the floor only while somebody
//     sleeps on it; item.mole: a soft mat one eats round, always
//     there. Neither stops anybody, and nothing stands on them;
//   In.esteiras(b) → [{ it, donos, deitados, ocupada }] the night's mats
//     of a house: whose each is tonight, who lies asleep on it now, and
//     whether it is anybody's place at all.
// ============================================================
(function (G) {
  let N = G.N; G.mapHooks.push(n => { N = n; });
  const In = G.Interiors = {};
  const TILE = 4;
  const CS = In.CS = 0.25; // (a cell of the inner grid, in metres)
  In.VERSION = 6; // (the engine's grammar, what every type's plans are made by: a newer one makes new plans of the same records of every type — 2: the body's places fitted, D-088; 3: the house's core — where the household eats together, by the fire — before its other beds, D-196; 4: what hangs on a wall stays under the floor above it, L-814; 5: the walk starts at the cells nearest the door and a flight's end, L-816; 6: the tavern of the interiors 2.0 — its zones, its corridor, its tables and stools, the hall up to the roof —, a piece in parts, the bench of two, D-720. Since the interiors 3 each type has its own besides — In.VERSION_T —, and this one goes up only where the plans of every type change: D-990)
  // each type's own grammar over the engine's (F13, D-990): a type whose plans change — its recipe, a piece only it lays, a change
  // of the engine that moves only its plans (qa/plantas-iguais.js says which) — raises its number here, and only its plans are
  // made again (the key), only its lines of the catalogue (node qa/catalogo.js gera TIPO) and only its records in a save made
  // before are judged on loading. A type not here: 0 — the grammar of In.VERSION as it was when there was only one
  In.VERSION_T = { palacio: 6, grande_palacio: 6, palacio_colossal: 5, hut: 1, house: 1, sobrado: 1, barraco: 1 }; // (the small homes — 1: the picture of their door, int-casas.js, the rich house among them, D-1510 —; the seats — 1: the throne hall and the council's, D-1220; 2: the high windows on the court, L-2540; 3: their night — the lamp stands of the council, the banquet, the chambers —, D-1302; 4 and 5: the rooms of the court, D-1080 — 5: with the stair out of the feast, the ways, the audience, D-1085; 6: the lamp of the Norse's two smaller treasuries, the study's by its tree, D-1094)
  // (a type's grammar as the key and the catalogue say it: the engine's, and the type's own over it where it has one — '6', '6.1')
  In.versionOf = t => { const n = In.VERSION_T[t] | 0; return n > 0 ? In.VERSION + '.' + n : String(In.VERSION); };
  const REC_V = In.REC_V = 4; // (the record's version: an older one has its door judged on loading — 4: the grammar of In.VERSION 2. A world saved under an older grammar has all its records judged so: the save keeps the grammar its plans were made by, intG — D-196)
  In.TRIES = 12; // (how many times a recipe is laid out, each with its own dice, before its family gives way)
  In.STEP = 0.3; // (along a wall, the places tried every so many metres — besides the corners and right beside each piece)
  In.CACHE = 900; // (plans kept made at once; the others are made again when asked — the same)
  In.DOOR_MIN = 1.75; // (the lowest a way through may be, from the floor one walks on to its lintel)
  // the body, one rule for all who read it (adendo 8): its rim, its height, the step it takes without climbing, the step up it
  // climbs, its feet (what of the floor a place of use asks), how far a place is moved for it to fit — read by the plan's own
  // places (fitBody), by the flights' landings, by the places given out, by the 3D's body (G.Space.BODY); the player's knob of
  // the body (Avatar.TUNE.radius) is the panel's, never the world's (L-207)
  const BODY = In.BODY = { r: 0.32, h: 1.75, step: 0.3, up: 0.6, feet: 0.2, fit: 0.4 };
  // (the thickness of a storey's floor under its height y, as the 3D draws it: a loft's boards on joists, a gallery's beams,
  // a storey carried by the walls below, a terrace over the roof's beams, a platform on stilts; a floor on the ground: none)
  const SLABS = In.SLABS = { jirau: 0.15, galeria: 0.2, andar: 0.2, terraco: 0.25, elevado: 0.2 };
  const ITEMS = In.ITEMS = {}, FAMS = In.FAMS = {}, TYPES = In.TYPES = {}, TRAD = In.TRAD = {};
  In.addItems = o => { for (const k in o) ITEMS[k] = Object.assign({ kind: k }, o[k]); };
  In.addFamilies = list => { for (const f of list) FAMS[f.id] = f; };
  In.addTypes = o => { for (const k in o) TYPES[k] = Object.assign({ type: k }, o[k]); };
  In.addTraditions = o => { for (const k in o) TRAD[k] = o[k]; };

  // ------------------------------ the canonical frame ------------------------------
  // A plan is laid out with its entrance at the front (v = L, the side the building opens to), u across it (the right hand
  // of one who stands outside looking in), then turned to the real side. Only turns, never a mirror.
  const toLoc = (s, L, u, v) => (s === 'S' ? [u, v] : s === 'N' ? [L - u, L - v] : s === 'E' ? [v, L - u] : [L - v, u]);
  const dirLoc = (s, du, dv) => (s === 'S' ? [du, dv] : s === 'N' ? [-du, -dv] : s === 'E' ? [dv, -du] : [-dv, du]);
  const toCan = (s, L, x, z) => (s === 'S' ? [x, z] : s === 'N' ? [L - x, L - z] : s === 'E' ? [L - z, x] : [z, L - x]);
  const rectLoc = (s, L, r) => { const a = toLoc(s, L, r[0], r[1]), b = toLoc(s, L, r[2], r[3]); return [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])]; };
  // (an angle turned to the lot, and the circle of a side of a ring wall: its middle, radius, the angles it spans)
  const angLocOf = (s, a) => { const d = dirLoc(s, Math.cos(a), Math.sin(a)); return Math.round(Math.atan2(d[1], d[0]) * 1e4) / 1e4; };
  const ringLoc = (s, L, R) => { const c = toLoc(s, L, R[0], R[1]); return [Math.round(c[0] * 100) / 100, Math.round(c[1] * 100) / 100, R[2], angLocOf(s, R[3]), angLocOf(s, R[4])]; };
  In.toLoc = toLoc; In.toCan = toCan;
  // the roof's height over a point of the plan (canonical metres): the slopes of a gable from its eaves to its ridge, the four
  // of a hip, the cone of a round hut; flat, the eaves themselves (what a loft's headroom is measured under)
  In.roofY = function (R, u, v) {
    if (!R || !R.rise) return R ? R.eave : 0;
    const r = R.R; const mu = (r[0] + r[2]) / 2, mv = (r[1] + r[3]) / 2, hu = (r[2] - r[0]) / 2, hv = (r[3] - r[1]) / 2;
    if (R.kind === 'palha-conica') return R.eave + R.rise * Math.max(0, 1 - Math.hypot(u - mu, v - mv) / Math.max(hu, 0.1));
    const across = R.along === 'u' ? Math.abs(v - mv) / hv : Math.abs(u - mu) / hu;
    if (R.kind === 'quatro-aguas') { const lenH = R.along === 'u' ? hu : hv, depH = R.along === 'u' ? hv : hu; const end = (Math.abs(R.along === 'u' ? u - mu : v - mv) - (lenH - depH)) / depH; return R.eave + R.rise * Math.max(0, 1 - Math.max(across, end)); }
    return R.eave + R.rise * Math.max(0, 1 - across);
  };
  // the underside of one wing's gable over a point (q: the wing's roof — r its rectangle, ao the way its ridge runs, y0 where it starts, h
  // its rise —; a hand under the slope the outside has, never under its start: a hall open to its rafters, D-1221)
  In.wingUnder = (q, u, v) => { const k = q.ao === 'u' || q.ao === 'x' ? 1 : 0, c = k ? v : u, m = (q.r[k] + q.r[k + 2]) / 2, w = (q.r[k + 2] - q.r[k]) / 2; return Math.max(q.y0, q.y0 + q.h * (1 - Math.abs(c - m) / w) - 0.25); };
  const r2 = x => Math.round(x * 100) / 100;
  const ov = (a, b, g) => a[0] < b[2] - (g || 0) && b[0] < a[2] - (g || 0) && a[1] < b[3] - (g || 0) && b[1] < a[3] - (g || 0);
  const inside = (a, R, e) => a[0] >= R[0] - (e || 1e-6) && a[1] >= R[1] - (e || 1e-6) && a[2] <= R[2] + (e || 1e-6) && a[3] <= R[3] + (e || 1e-6);
  const ptIn = (p, R, e) => p[0] >= R[0] - (e || 0) && p[0] <= R[2] + (e || 0) && p[1] >= R[1] - (e || 0) && p[1] <= R[3] + (e || 0);
  In.ov = ov;
  // how much of a piece's outline touches the walls of its room and the pieces already standing (m): what packs a small house
  function touch(rr, R, F) {
    const E = 0.04; const r = R.r; const wu = rr[2] - rr[0], wv = rr[3] - rr[1]; let c = 0;
    if (R.circ) c += Math.max(wu, wv) * 0.8; // (a round room: one side against the ring)
    else { if (Math.abs(rr[0] - r[0]) < E) c += wv; if (Math.abs(rr[2] - r[2]) < E) c += wv; if (Math.abs(rr[1] - r[1]) < E) c += wu; if (Math.abs(rr[3] - r[3]) < E) c += wu; }
    for (const it of F.solid) {
      const a = it.r; const ou = Math.min(rr[2], a[2]) - Math.max(rr[0], a[0]), ovv = Math.min(rr[3], a[3]) - Math.max(rr[1], a[1]);
      if (ovv > 0 && (Math.abs(rr[0] - a[2]) < E || Math.abs(rr[2] - a[0]) < E)) c += ovv;
      if (ou > 0 && (Math.abs(rr[1] - a[3]) < E || Math.abs(rr[3] - a[1]) < E)) c += ou;
    }
    return c;
  }
  const pt2 = (u, v, R, e) => u >= R[0] - e && u <= R[2] + e && v >= R[1] - e && v <= R[3] + e;
  // (a mat of straw or rushes bends where it meets a round wall: its corners may go that far past the ring — the round hut's
  // four sleepers about the fire, D-082)
  const FLEX = In.FLEX = 0.12;
  const ringE = kind => (ITEMS[kind] && ITEMS[kind].flex ? -FLEX : 0.02);
  // (what lies flat on the floor and stops nobody: a night piece — a sleeping mat P.noite laid, D-1491 — and the soft mat a composed
  // house eats round. No obstacle to the walk, the body or the pieces' ways; nothing that stands is ever laid over one)
  const flat = it => it.noite || it.mole;
  In.flat = flat;
  // (the rectangle one lies on by night: a mat's own; a bench's with the board drawn up to its front — it.abre; null, a bed that stands there all day)
  const leito = In.leito = it => { if (!it.abre) return it.noite ? it.r : null; const r = it.r.slice(), x = Math.round(Math.sin(it.ry)), z = Math.round(Math.cos(it.ry)); if (x) r[x > 0 ? 2 : 0] += x * it.abre; else r[z > 0 ? 3 : 1] += z * it.abre; return r; };
  // (how far a sleeping mat keeps from a fire: 0.28 m from one on the open floor, 0.05 from one of masonry with its own kerb)
  const fireGap = In.fireGap = kind => { const D = ITEMS[kind]; return !D || !D.fire ? 0 : D.chao || D.free ? 0.28 : 0.05; };
  // (one gets onto it from the floor under it — its middle, and along it —, not only from beside it)
  const onFlat = it => [0, 0.3, -0.3].map(k => (it.w > it.d ? { use: 'acesso', a: it.w * k, n: 0 } : { use: 'acesso', a: 0, n: it.d * k }));
  // the first refusals of fits, before the spots are worked out: out of the room, over another piece, in a way kept clear
  function quick(rr, R, F, kind) {
    if (!inside(rr, R.r)) return false; if (R.circ && !inCirc(rr, R.circ, ringE(kind))) return false;
    for (const it of F.solid) if (ov(rr, it.r, -0.02)) return false;
    for (const z of F.zones) if (ov(rr, z)) return false;
    return true;
  }
  // a rectangle inside a circle [cu, cv, rad] (its four corners), by a margin — and, in a ring between two circles
  // [cu, cv, rad, r0] (the crown about an arena: B4), all of it outside the inner one by the same margin
  const inCirc = (r, c, e) => [[r[0], r[1]], [r[2], r[1]], [r[0], r[3]], [r[2], r[3]]].every(p => Math.hypot(p[0] - c[0], p[1] - c[1]) <= c[2] - (e || 0))
    && !(c[3] > 0 && Math.hypot(Math.max(r[0] - c[0], 0, c[0] - r[2]), Math.max(r[1] - c[1], 0, c[1] - r[3])) < c[3] + (e || 0));
  // (a point in a room — its rectangle, or its circle, its ring —, by a margin; and a room's floor, m²)
  const inRoomPt = (m, x, z, e) => { e = e || 0; if (!m.circ) return ptIn([x, z], m.r, e); const d = Math.hypot(x - m.circ[0], z - m.circ[1]); return d <= m.circ[2] + e && !(m.circ[3] > 0 && d < m.circ[3] - e); };
  const roomArea = m => (m.circ ? Math.PI * (m.circ[2] * m.circ[2] - (m.circ[3] || 0) * (m.circ[3] || 0)) : (m.r[2] - m.r[0]) * (m.r[3] - m.r[1]));
  In.inRoomPt = inRoomPt; In.inCirc = inCirc; In.roomArea = roomArea;
  // (two rooms of a storey over each other: their rectangles cross — and, of a circle or a ring, their floors: two rings
  // about one middle cross where their radii do, a ring and a rectangle where the rectangle reaches into the ring)
  function roomsCross(a, b) {
    if (!ov(a.r, b.r, 0.01)) return false; if (!a.circ && !b.circ) return true;
    const ring = (c, r) => { const near = Math.hypot(Math.max(r[0] - c[0], 0, c[0] - r[2]), Math.max(r[1] - c[1], 0, c[1] - r[3])); const far = Math.max(...[[r[0], r[1]], [r[2], r[1]], [r[0], r[3]], [r[2], r[3]]].map(p => Math.hypot(p[0] - c[0], p[1] - c[1]))); return near < c[2] - 0.01 && far > (c[3] || 0) + 0.01; };
    if (a.circ && b.circ && Math.hypot(a.circ[0] - b.circ[0], a.circ[1] - b.circ[1]) < 0.01) return a.circ[2] > (b.circ[3] || 0) + 0.01 && b.circ[2] > (a.circ[3] || 0) + 0.01;
    if (a.circ && !b.circ) return ring(a.circ, b.r); if (b.circ && !a.circ) return ring(b.circ, a.r);
    return true; // (two circles about different middles: as their rectangles)
  }

  // ------------------------------ the record ------------------------------
  // what the builders knew and where they built, frozen the day the building was placed (the plan never reads today's world)
  const CLIMA = { 0: 't', 1: 'f', 2: 'f', 3: 'u', 4: 'u', 5: 'q', 6: 'q' }; // (Biome.ID: temperado, neve, taiga, pântano, selva, savana, deserto)
  const SIDES = ['S', 'E', 'W', 'N'];
  // the point before the middle of a side's k-th tile (tiles), and whether one can stand there — and come out onto the street:
  // the biggest ground round the building, as the map of reach has it. A tile of a pocket smaller than that (a ledge a tile
  // wide between cliffs, a gap boxed in by houses) is no way out: whoever came out there would be shut in — L-216, a hut whose
  // first side open was a tile between three cliffs, its other two on the street: its family starved two steps from the store
  const outside = (b, s, k) => s === 'S' ? [b.x + k + 0.5, b.y + b.h + 0.4] : s === 'N' ? [b.x + b.w - 1 - k + 0.5, b.y - 0.4] : s === 'E' ? [b.x + b.w + 0.4, b.y + b.h - 1 - k + 0.5] : [b.x - 0.4, b.y + k + 0.5];
  // (the map of reach: in the world's step as the step asks it; the proofs and the checker only peek at it, never rebuilding it
  // for the clock. The size of each region, counted once a build)
  const reachMap = () => G.W.reachIds(!G.inSim);
  let regN = null, regAt = -1;
  const regSize = (L, r) => { if (!regN || regAt !== G.W.reachBuilds) { regN = new Map(); regAt = G.W.reachBuilds; for (let i = 0; i < L.length; i++) { const k = L[i]; if (k >= 0) regN.set(k, (regN.get(k) || 0) + 1); } } return regN.get(r) || 0; };
  G.worldHooks.push(() => { regN = null; regAt = -1; });
  // (the ground before a side as the map of reach has it: with the gates open — a gate the alarm shuts opens again, and the map
  // counts it open. Read from the walk of the moment, a shut gate closed the side behind it: at the turn of a day of alarm the door
  // of Hedeby's temple, built across the neck of a spit of sand by its wall's gate, went off the street onto the spit the temple
  // itself cuts off, a pocket of 63 tiles, and the gate opened again — L-777)
  const groundAt = (L, x, y) => { if (!G.W.inb(x, y)) return -1; const r = L[G.W.idx(x, y)]; return r >= 0 ? regSize(L, r) : -1; };
  // (the biggest ground any side of a building opens onto: 0 where none is open)
  function bigGround(b, L) { let big = 0; for (const s of SIDES) { const n = s === 'S' || s === 'N' ? b.w : b.h; for (let k = 0; k < n; k++) { const p = outside(b, s, k); big = Math.max(big, groundAt(L, p[0], p[1])); } } return big; }
  const onStreet = (b, x, y, L, big) => { const g = groundAt(L, x, y); return g >= 0 && g >= big; };
  // (k counts along u, the canonical across: for S left to right is west to east; the others turn with it)
  function openTiles(b, s) { const L = reachMap(), big = bigGround(b, L); let m = 0; const n = s === 'S' || s === 'N' ? b.w : b.h; for (let k = 0; k < n; k++) { const p = outside(b, s, k); if (onStreet(b, p[0], p[1], L, big)) m |= 1 << k; } return m; }
  function blindSides(b) {
    // (a side against another building's wall at the founding: a party wall, no window in it)
    const S = G.S; let m = 0;
    const occ = (x, y) => { if (!G.W.inb(x, y)) return false; const o = S.occ[y * N + x]; if (!o || o === b.id) return false; const ob = S.buildings.get(o); return !!(ob && ob.blocks); };
    const any = (pts) => pts.some(([x, y]) => occ(x, y));
    const xs = [], ys = []; for (let k = 0; k < b.w; k++) xs.push(b.x + k); for (let k = 0; k < b.h; k++) ys.push(b.y + k);
    if (any(xs.map(x => [x, b.y - 1]))) m |= 1; if (any(ys.map(y => [b.x + b.w, y]))) m |= 2; if (any(xs.map(x => [x, b.y + b.h]))) m |= 4; if (any(ys.map(y => [b.x - 1, y]))) m |= 8;
    return m;
  }
  // the context of a building as it is today (only ever read into a record, never into a plan)
  In.contextOf = function (b) {
    const S = G.S; const fid = G.Village.facOfSet(b.set); const f = G.Fac.get(fid);
    const cx = Math.min(N - 1, Math.floor(b.x + b.w / 2)), cy = Math.min(N - 1, Math.floor(b.y + b.h / 2));
    const bio = G.Biome ? G.Biome.at(cx, cy) : 0;
    const set = S.settlements.get(b.set);
    let d = 0, w = 0, fl = 0;
    if (G.Urban && set) {
      const sn = G.Urban.peek(set.id); const c = sn && sn.cells.get(G.Urban.cellOf(b.x + b.w / 2, b.y + b.h / 2));
      if (c) { const dens = c.tiles / (G.Urban.C * G.Urban.C); d = dens > 0.5 ? 3 : dens > 0.32 ? 2 : dens > 0.16 ? 1 : 0; fl = c.flood ? 1 : 0; const v = c.value || 0; w = v >= 58 ? 2 : v >= 40 ? 1 : 0; }
    }
    let side = 'S', o = 0;
    for (const s of SIDES) { const m = openTiles(b, s); if (m) { side = s; o = m; break; } }
    const k = (f && G.Civ.has(f.id, 'alvenaria') ? 'a' : '') + (f && G.Civ.has(f.id, 'engenharia') ? 'e' : '');
    return { t: b.type, c: b.style || 'classico', e: f ? f.era || 0 : 0, k, cl: CLIMA[bio] || 't', fl, d, w, pw: blindSides(b), s: side, o, n: b.w };
  };
  function newRecord(b, ctx, migrated) {
    const T = TYPES[ctx.t];
    // (hh: who heads the house; nm: how many lived there at the last turn of the day; vz: the day the last of them left;
    // ab: the day the house was given up — the house left behind)
    const rec = { v: REC_V, f: '', r: 0, t: ctx.t, u: T ? T.use : '', s: ctx.s, o: ctx.o, c: ctx.c, e: ctx.e, k: ctx.k, cl: ctx.cl, fl: ctx.fl, d: ctx.d, w: ctx.w, pw: ctx.pw, n: ctx.n, h: [], m: migrated ? 1 : 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0 };
    rec.f = chooseFamily(b, rec);
    return rec;
  }
  In.newRecord = newRecord; // (for the proofs: a record from a context given by hand)

  // ------------------------------ the families valid for a combination ------------------------------
  // A combination is what the plan depends on besides the id: type, tradition, techniques, climate, flood, density, wealth.
  // Each family says by its own rules whether it can be built there (and why not) — read live, they are cheap. What passes
  // must also be laid out validly on the probe buildings: that is the work of the proofs, done once for each type, people,
  // hot land or not and wealth (all a home's plan reads of its context), and shipped in js/int-catalogo.js (made by
  // qa/catalogo.js, never by hand). A combination the table does not have is probed here, the slow way.
  const comboKey = rec => [rec.t, rec.c, rec.k, rec.cl, rec.fl, rec.d, rec.w, rec.e >= 2 ? 2 : rec.e].join('|') + nKey(rec);
  // (and, for a home, whether it stands out of the centre, its yard about it — In.yardKey, int-familias.js: D-082)
  const yk = rec => (In.yardKey ? In.yardKey(rec) : '');
  // (the lot's side of a record, in tiles: its step's — G.Escala, D-106 —; a record of before the ladders, its type's own)
  const nOf = In.nOf = rec => rec.n || (G.BDEF[rec.t] || {}).w || 1;
  const nKey = rec => (rec.n && rec.n !== ((G.BDEF[rec.t] || {}).w || 1) ? '|n' + rec.n : ''); // (the classic size: the keys of before)
  const probeKey = rec => [rec.t, rec.c, rec.cl === 'q' ? 1 : 0, rec.w >= 2 ? 2 : rec.w >= 1 ? 1 : 0].join('|') + yk(rec) + nKey(rec);
  In.probeKey = probeKey;
  // (a type its plans lay out at the lot's side n — a step of its ladder: the sizes its type says it has; the classic, always)
  In.sizeOk = (type, style, n) => { const T = TYPES[type]; return !!T && (n === ((G.BDEF[type] || {}).w || 1) || !!(T.sizes && T.sizes.includes(n))); };
  const CAT = new Map();
  G.worldHooks.push(() => { CAT.clear(); cache.clear(); }); // (a new world: nothing remembered from the one before)
  const PROBES = In.PROBES = [101, 2203, 30307, 404011];
  const PROBED = In.PROBED = {}; // (probe key → { family: 1 | why it cannot be laid out })
  // (the table, compact: for each key, one number for each family of the type in its own order — 1 it is laid out, n the
  // reason msgs[n - 2] it is not —, and for each type the fingerprint of its list of families: a list changed since the
  // table was made leaves that type to the slow way)
  // (and each type's own grammar its lines were made by, vers — a table of before the types had their own: none, 0 —: a type
  // whose number went up since is left to the slow way until its lines are made again, the other types' lines read as they are)
  In.famPrint = t => { const f = (TYPES[t] && TYPES[t].fams) || []; let h = 5381; const str = f.join(','); for (let i = 0; i < str.length; i++) h = (Math.imul(h, 33) + str.charCodeAt(i)) | 0; return f.length + ':' + (h >>> 0).toString(36); };
  In.addProbed = (ver, o) => {
    if (ver !== In.VERSION || !o || !o.keys) return;
    for (const k in o.keys) {
      const t = k.split('|')[0]; if (!TYPES[t] || !o.fams || o.fams[t] !== In.famPrint(t) || ((o.vers && o.vers[t]) | 0) !== (In.VERSION_T[t] | 0)) continue;
      const row = o.keys[k]; const fams = TYPES[t].fams; const tab = {};
      for (let q = 0; q < fams.length; q++) tab[fams[q]] = row[q] === 1 ? 1 : o.msgs[row[q] - 2];
      PROBED[k] = tab;
    }
  };
  // the probe of one family under one key: 1, or the first reason it fails (for the table and the slow way)
  // (a family that fails where its floor is too small for the household, on every attempt, fails by the architecture — the
  // reason begins 'arquitetura:'; any other failure is the grammar's)
  // (and how many of a household the family's plans lay on a floor kept for them, the most of the probes: In.SHORT, for the
  // catalogue's line — nobody sleeps standing, D-082 (6))
  In.SHORT = {};
  // (each probe on its own side of the lot: a family is offered where it goes in whatever way it faces the street — and the
  // answer is the same whichever building first asked for the combination: the catalogue's, made the same way)
  const PSIDES = ['S', 'E', 'W', 'N'];
  In.probe = function (rec, id) {
    const housing = (G.BDEF[rec.t] || {}).housing || 0; let short = 0;
    for (let k = 0; k < PROBES.length; k++) {
      const pid = PROBES[k]; const pb = { id: pid, type: rec.t, x: 8, y: 8, w: nOf(rec), h: nOf(rec) };
      // (as the plan is made: the attempts, and as many again)
      const r1 = Object.assign({}, rec, { f: id, s: PSIDES[k % 4] }); let p = make(pb, r1, id, true);
      if (!p.ok && !p.shellFailed && p.maxArea !== undefined) { const q = make(pb, r1, id, true, false, In.TRIES); q.maxArea = Math.max(q.maxArea || 0, p.maxArea); p = q; }
      if (p.ok) { short = Math.max(short, p.short || 0); In.SHORT[probeKey(rec) + '/' + id] = short; continue; }
      const need = In.floorNeed(housing);
      if (housing && p.maxArea !== undefined && p.maxArea < need) return `arquitetura: ${p.maxArea.toFixed(1)} m² de piso não dormem ${housing} pessoas (precisam de ${need.toFixed(1)})`;
      return p.errs[0] || 'inválida';
    }
    return 1;
  };
  // (two reasons a family is not offered, kept apart: the architecture does not allow it there — arch: the roof has no use,
  // the ground is soaked, the people does not dig, the lot is too small for it —, or it is allowed and the grammar could not
  // lay it out on the probes — gen: a defect of ours, counted by the proofs)
  In.familiesFor = function (rec) {
    const key = comboKey(rec); let c = CAT.get(key); if (c) return c;
    const T = TYPES[rec.t]; c = { ok: [], why: {}, arch: {}, gen: {} };
    // (its own key, else the plain one of the type and people — of the same size: a bigger step's never read from the classic
    // lot's line, L-510)
    const tab = PROBED[probeKey(rec)] || PROBED[[rec.t, rec.c, 0, 0].join('|') + yk(rec) + nKey(rec)] || null;
    if (T) for (const id of T.fams || []) {
      const F = FAMS[id]; if (!F) continue;
      const why = F.can ? F.can(rec, T, TRAD[rec.c] || TRAD.classico) : null;
      if (why) { c.why[id] = c.arch[id] = why; continue; }
      const pr = tab && tab[id] !== undefined ? tab[id] : In.probe(rec, id);
      if (pr === 1) c.ok.push(id); else if (String(pr).startsWith('arquitetura: ')) c.why[id] = c.arch[id] = String(pr).slice(13); else c.why[id] = c.gen[id] = 'não se arma: ' + pr;
    }
    CAT.set(key, c); return c;
  };
  // the family of a new building: by the tradition's taste, not the same as the two nearest of its kind when there is another
  function chooseFamily(b, rec) {
    const c = In.familiesFor(rec); if (!c.ok.length) return (TYPES[rec.t] && TYPES[rec.t].fams && TYPES[rec.t].fams[0]) || '';
    const tr = TRAD[rec.c] || TRAD.classico || {};
    let near = [];
    if (G.S && G.S.buildings && b.x !== undefined) {
      const list = [];
      for (const o of G.S.buildings.values()) { if (o === b || o.type !== b.type || !o.ip) continue; const d = Math.abs(o.x - b.x) + Math.abs(o.y - b.y); if (d <= 4) list.push([d, o.id, o.ip.f]); }
      list.sort((p, q) => p[0] - q[0] || p[1] - q[1]); near = list.slice(0, 2).map(q => q[2]);
    }
    // (of those, the ones the type prefers where any is laid out — the god's storeys of a home (D-082), the yard of a pottery
    // and a tavern (B2d): TYPES[t].prefer)
    const T = TYPES[rec.t]; const pool = T && T.prefer ? T.prefer(rec, c.ok) : c.ok;
    let opts = pool.filter(f => !near.includes(f)); if (!opts.length) opts = pool;
    const wt = f => Math.max(0.05, (tr.taste && tr.taste[f]) || 1);
    let tot = 0; for (const f of opts) tot += wt(f);
    let x = G.hash(Math.imul(b.id | 0, 7919) + 13) * tot;
    for (const f of opts) { x -= wt(f); if (x <= 0) return f; }
    return opts[opts.length - 1];
  }

  // ------------------------------ the plan under construction (canonical) ------------------------------
  // (the family in the seed: its place in the list of the families there were when the list was frozen (FAMSEED, Arquitetura
  // Monumental) — every plan of today the same —, and a family registered after it by its own name, a hash of its id: one family
  // added in a file loaded early moved every family after it in the list, and with them the plans of nearly every building of the
  // world, L-512. A family not registered at all: 7, as before. Never change the list — a family that leaves the game keeps its
  // place —; a new one needs no entry)
  const FAMSEED = new Map([
    "integrado.terreo", "integrado.esteios", "integrado.jirau", "integrado.terraco", "integrado.quarto", "integrado.funda",
    "integrado.porao-jirau", "integrado.porao-quarto", "redonda.terreo", "redonda.funda", "redonda.esteios",
    "setores.terreo", "setores.jirau", "setores.terraco", "setores.quarto", "setores.funda", "setores.esteios",
    "setores.porao-jirau", "setores.porao-quarto", "anexo.terreo", "anexo.jirau", "anexo.terraco", "anexo.quarto",
    "anexo.funda", "anexo.esteios", "anexo.porao-jirau", "anexo.porao-quarto", "integrado.andar", "integrado.andarq",
    "integrado.andar-jirau", "integrado.andar-terraco", "integrado.andar-quarto", "integrado.porao-andar", "setores.andar",
    "setores.andarq", "setores.andar-jirau", "setores.andar-terraco", "setores.andar-quarto", "setores.porao-andar",
    "anexo.andar", "anexo.andarq", "anexo.andar-jirau", "anexo.andar-terraco", "anexo.andar-quarto", "anexo.porao-andar",
    "produtiva.terreo", "produtiva.jirau", "produtiva.terraco", "produtiva.quarto", "produtiva.porao-jirau",
    "produtiva.porao-quarto", "produtiva.andar", "produtiva.andarq", "produtiva.andar-jirau", "produtiva.andar-terraco",
    "produtiva.andar-quarto", "produtiva.porao-andar", "integrado.andar3", "integrado.andar3q", "integrado.andar3-jirau",
    "integrado.andar3-terraco", "integrado.andar3-quarto", "integrado.porao-andar3", "setores.andar3", "setores.andar3q",
    "setores.andar3-jirau", "setores.andar3-terraco", "setores.andar3-quarto", "setores.porao-andar3", "anexo.andar3",
    "anexo.andar3q", "anexo.andar3-jirau", "anexo.andar3-terraco", "anexo.andar3-quarto", "anexo.porao-andar3",
    "produtiva.andar3", "produtiva.andar3q", "produtiva.andar3-jirau", "produtiva.andar3-terraco",
    "produtiva.andar3-quarto", "produtiva.porao-andar3", "integrado.andar4", "integrado.andar4q", "integrado.andar4-jirau",
    "integrado.andar4-terraco", "integrado.porao-andar4", "integrado.andar5", "integrado.andar5q",
    "integrado.andar5-jirau", "setores.andar4", "setores.andar4q", "setores.andar4-jirau", "setores.andar4-terraco",
    "setores.porao-andar4", "setores.andar5", "setores.andar5q", "setores.andar5-jirau", "produtiva.andar4",
    "produtiva.andar4q", "produtiva.andar4-jirau", "produtiva.andar4-terraco", "produtiva.porao-andar4",
    "produtiva.andar5", "produtiva.andar5q", "produtiva.andar5-jirau", "quadra-patio.andar3", "quadra-patio.andar4",
    "quadra-patio.andar3-terraco", "quadra-patio.andar4-terraco", "quadra-u.andar3", "quadra-u.andar4",
    "quadra-u.andar3-terraco", "quadra-u.andar4-terraco", "quadra-barras.andar3", "quadra-barras.andar4",
    "quadra-barras.andar3-terraco", "quadra-barras.andar4-terraco", "quadra-l.andar3", "quadra-l.andar4",
    "quadra-l.andar3-terraco", "quadra-l.andar4-terraco", "w-salao.terreo", "w-salao.galeria", "w-salao.porao",
    "w-salao.esteios", "w-salao.andar", "w-frente.terreo", "w-frente.galeria", "w-frente.porao", "w-frente.esteios",
    "w-frente.andar", "w-corredor.terreo", "w-corredor.galeria", "w-corredor.porao", "w-corredor.esteios",
    "w-corredor.andar", "w-patio.terreo", "w-patio.porao", "w-patio.andar", "w-naves.terreo", "w-naves.galeria",
    "w-naves.porao", "w-naves.esteios", "w-naves.andar", "w-anexo.terreo", "w-anexo.galeria", "w-anexo.porao",
    "w-anexo.andar", "w-terreiro.terreo", "w-terreiro.andar", "w-celas.terreo", "w-celas.andar", "w-celas.porao",
    "w-enfiada.terreo", "w-enfiada.andar", "forma.salao", "forma.templo", "praca-fonte.chao", "pal-peristilo.terreo",
    "pal-peristilo.andar", "pal-peristilo.terraco", "pal-honra.terreo", "pal-honra.andar", "pal-honra.terraco",
    "pal-ala.terreo", "pal-ala.andar", "pal-ala.terraco", "feira-ruas.chao", "feira-ruas.toldos", "feira-praca.chao",
    "feira-praca.toldos", "feira-bordas.chao", "feira-bordas.toldos", "forma.teatro", "forma.maravilha", "forma.monumento",
    "forma.palacio", "forma.banhos", "forma.paco", "forma.celeiro", "forma.mercado"
  ].map((id, k) => [id, k + 7]));
  const famSeed = id => { const k = FAMSEED.get(id); if (k !== undefined) return k; if (!FAMS[id]) return 7;
    let h = 0x811C9DC5; const s = String(id); for (let q = 0; q < s.length; q++) { h ^= s.charCodeAt(q); h = Math.imul(h, 0x01000193); } return h | 0; };
  // (In.SALT: a salt for the proofs only — the grammars proved on other dice, T-436 —, never set by the game: at 0 nothing
  // changes, the same dice as ever)
  In.SALT = 0;
  function seedOf(id, fam, attempt) { return (Math.imul(id | 0, 0x9E3779B1) ^ Math.imul(famSeed(fam), 0x85EBCA6B) ^ Math.imul(attempt + 3, 0xC2B2AE35) ^ In.SALT) | 0; }
  // (two sets of dice: the shell's — one for the building and its family, the same in every attempt: the shell, its roof, its
  // floors, its outside walls and what opens in them are what is seen from afar, and never change with how the inside went
  // — and each attempt's own for the inside, from P.inside() on)
  // (the shell's dice come from the shell a family raises, S: the families of one shell raise it the same on a building)
  const strHash = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 33) + s.charCodeAt(i)) | 0; return h; };
  const shellSeed = (id, F) => (Math.imul(id | 0, 0x9E3779B1) ^ Math.imul(strHash(F ? F.S || F.id : '') | 0, 0x85EBCA6B) ^ 0x2545F491) | 0;
  const shellOfFam = f => (FAMS[f] ? FAMS[f].S || f : f);
  function Plan(b, rec, fam, attempt) {
    const L = b.w * TILE;
    const P = {
      b, rec, fam: FAMS[fam], famId: fam, L, rnd: G.mulberry32(shellSeed(b.id, FAMS[fam])), phase: 'casca', T: TYPES[rec.t], tr: TRAD[rec.c] || TRAD.classico || {}, attempt,
      // (how far a place's score is shaken: little at first, more as the attempts on the same shell go on failing)
      jit: attempt < 4 ? 0.1 : attempt < In.TRIES ? 0.6 : 1.4,
      levels: [], rooms: [], walls: [], holes: [], doors: [], stairs: [], items: [], annex: [], yard: null, zones: [], errs: [], shell: null, roof: null, entrance: null, need: {}, notes: [], tierList: [], markList: [], groupList: [],
    };
    P.rr = (a, c) => a + P.rnd() * (c - a);
    P.pick = arr => arr[Math.floor(P.rnd() * arr.length)];
    P.chance = p => P.rnd() < p;
    Object.assign(P, KIT);
    return P;
  }
  // (the solid of a piece that is not its whole rectangle — the masonry counter in an L, its keeper inside it, D-720: the
  // catalogue's parts, [a0, n0, a1, n1] in the piece's own frame, as rectangles of the plan's frame; what the grid stamps, and
  // what the body keeps out of. What overlaps, what a place stands clear of, is still the whole rectangle)
  function partsOf(it, D) {
    const cu = (it.r[0] + it.r[2]) / 2, cv = (it.r[1] + it.r[3]) / 2; const [fu, fv] = it.face; const au = -fv, av = fu;
    return D.parts({ w: it.w, d: it.d, h: it.h, hand: it.hand }).map(([a0, n0, a1, n1]) => { const p = [cu + fu * n0 + au * a0, cv + fv * n0 + av * a0], q = [cu + fu * n1 + au * a1, cv + fv * n1 + av * a1];
      return [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])]; });
  }
  // (the rectangles a piece's solid is: its parts, or itself)
  const solidsOf = it => (it.parts && it.parts.length ? it.parts : [it.r]);
  // ------------------------------ the kit of the tavern, for every recipe (F1, D-991) ------------------------------
  // What the tavern of the interiors 2.0 laid out with (D-720 to D-726), the engine's now — any recipe lays out with it, the tavern
  // the first; the manual is planos/interiores-3-kit.md: the record's choices by the id (P.hashOf, P.choose), the frame and its
  // mirror (P.frame), the zones kept clear and the posts' (P.zone), the corridor of a metre (P.clearance, P.aisle), the fixed piece
  // and its other places (P.atAlong), the groups of a table and its seats (P.groups)
  // (a building's own draw k, [0, 1): the same in every attempt and every proof — the tavern's tavHash of before, D-722)
  const idHash = In.idHash = (id, k) => G.hash(Math.imul(id | 0, 7919) + Math.imul(k, 104729) + 977);
  // (what a recipe's choices may read — the building, its lot, its record, its people's ways, its type, the family laid: the record
  // alone, never the plan in the making — P.axes, In.axesOf, D-994)
  const bare = P => ({ b: P.b, L: P.L, rec: P.rec, tr: P.tr, T: P.T, famId: P.famId });
  // ---- the corridor (D-721): the clearance of each point of a room on a raster of 10 cm — its distance to the nearest solid
  // (the pieces, a flight, the room's walls), counted up to TCAP —, and where a body a metre wide walks from the door ----
  const CR = 0.1, TCAP = 0.6, FCAP = 2.0;
  // (and F: the same distance counted up to FCAP, to the walls and the pieces standing when it is made — where the corridor runs
  // best: along them, the floor between them left whole to the tables)
  function clearOf(P, lv, room, far) {
    const R = P.rooms[room].r; const nx = Math.ceil((R[2] - R[0]) / CR - 1e-6), nz = Math.ceil((R[3] - R[1]) / CR - 1e-6); const C = new Float32Array(nx * nz); const F = far ? new Float32Array(nx * nz) : null;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const u = R[0] + (i + 0.5) * CR, v = R[1] + (j + 0.5) * CR; const d = Math.min(u - R[0], R[2] - u, v - R[1], R[3] - v); C[j * nx + i] = Math.min(TCAP, d); if (F) F[j * nx + i] = Math.min(FCAP, d); }
    const K = { R, nx, nz, C, F, lv };
    for (const it of P.items) if (it.lv === lv && !it.niche && !flat(it) && !ITEMS[it.kind].piso) for (const q of it.parts && it.parts.length ? it.parts : [it.r]) stampK(K, q, F);
    for (const s of P.stairs) if (s.kind !== 'degraus' && s.lv0 === lv) stampK(K, s.r, F);
    return K;
  }
  // (a solid more: the clearance about it, within TCAP — and F, within FCAP, where asked)
  function stampK(K, q, F) {
    const { R, nx, nz, C } = K; const cap = F ? FCAP : TCAP;
    const i0 = Math.max(0, Math.floor((q[0] - cap - R[0]) / CR)), i1 = Math.min(nx - 1, Math.floor((q[2] + cap - R[0]) / CR)), j0 = Math.max(0, Math.floor((q[1] - cap - R[1]) / CR)), j1 = Math.min(nz - 1, Math.floor((q[3] + cap - R[1]) / CR));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const u = R[0] + (i + 0.5) * CR, v = R[1] + (j + 0.5) * CR; const e = Math.hypot(Math.max(q[0] - u, 0, u - q[2]), Math.max(q[1] - v, 0, v - q[3])); const k = j * nx + i; if (e < C[k]) C[k] = e; if (F && e < F[k]) F[k] = e; }
  }
  // (the points a body twice `half` wide reaches from the door — its middle `half` off every solid —, each with the cell it came
  // from: the way back)
  function floodK(K, start, half) {
    const { R, nx, nz, C } = K; const from = new Int32Array(nx * nz).fill(-2); const q = [];
    const si = Math.floor((start[0] - R[0]) / CR), sj = Math.floor((start[1] - R[1]) / CR);
    for (let dj = -6; dj <= 6; dj++) for (let di = -6; di <= 6; di++) { const i = si + di, j = sj + dj; if (i < 0 || j < 0 || i >= nx || j >= nz || Math.hypot(di, dj) * CR > 0.6) continue; const k = j * nx + i; if (C[k] >= half - 1e-6 && from[k] === -2) { from[k] = -1; q.push(k); } }
    for (let h = 0; h < q.length; h++) { const k = q[h], i = k % nx, j = (k - i) / nx;
      for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= nx || b >= nz) continue; const kk = b * nx + a; if (from[kk] !== -2 || C[kk] < half - 1e-6) continue; from[kk] = k; q.push(kk); } }
    return from;
  }
  // (the way from the corridor already kept — `on`, its cells, walked for nothing — to a target, each cell where a body twice `half`
  // wide walks: the cheapest, a new cell costing more the farther it is from the walls and the fixed pieces (F) — so the corridor
  // runs along the stair, before the bar, by the walls, not across the hall. → the cell reached near the target, its way back in
  // `from` (and the cost), or end -1)
  function growK(K, on, start, p, reach, half) {
    const { R, nx, nz, C, F } = K; const N = nx * nz; const dist = new Float64Array(N).fill(Infinity), from = new Int32Array(N).fill(-2);
    const H = []; const push = (k, d) => { H.push([d, k]); let i = H.length - 1; while (i > 0) { const pp = (i - 1) >> 1; if (H[pp][0] <= H[i][0]) break; [H[pp], H[i]] = [H[i], H[pp]]; i = pp; } };
    const pop = () => { const top = H[0], last = H.pop(); if (H.length) { H[0] = last; let i = 0; for (;;) { const a = 2 * i + 1, b = a + 1; let m = i; if (a < H.length && H[a][0] < H[m][0]) m = a; if (b < H.length && H[b][0] < H[m][0]) m = b; if (m === i) break; [H[m], H[i]] = [H[i], H[m]]; i = m; } } return top; };
    const si = Math.floor((start[0] - R[0]) / CR), sj = Math.floor((start[1] - R[1]) / CR);
    for (let dj = -6; dj <= 6; dj++) for (let di = -6; di <= 6; di++) { const i = si + di, j = sj + dj; if (i < 0 || j < 0 || i >= nx || j >= nz || Math.hypot(di, dj) * CR > 0.6) continue; const k = j * nx + i; if (C[k] >= half - 1e-6) { dist[k] = 0; from[k] = -1; push(k, 0); } }
    for (let k = 0; k < N; k++) if (on[k] && C[k] >= half - 1e-6 && dist[k] > 0) { dist[k] = 0; from[k] = -1; push(k, 0); }
    const ti = Math.floor((p[0] - R[0]) / CR), tj = Math.floor((p[1] - R[1]) / CR); const kr = Math.ceil(reach / CR) + 1;
    const near = k => { const i = k % nx, j = (k - i) / nx; return Math.abs(i - ti) <= kr && Math.abs(j - tj) <= kr && Math.hypot(R[0] + (i + 0.5) * CR - p[0], R[1] + (j + 0.5) * CR - p[1]) <= reach; };
    const cost = kk => (on[kk] ? 0 : 1 + (F ? 0.8 * Math.max(0, Math.min(1, (F[kk] - half) / (FCAP - half))) : 0));
    while (H.length) {
      const [d, k] = pop(); if (d > dist[k]) continue; if (near(k)) return { end: k, from, cost: d };
      const i = k % nx, j = (k - i) / nx;
      for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= nx || b >= nz) continue; const kk = b * nx + a; if (C[kk] < half - 1e-6) continue; const nd = d + cost(kk); if (nd >= dist[kk] - 1e-9) continue; dist[kk] = nd; from[kk] = k; push(kk, nd); }
    }
    return { end: -1, from };
  }
  // (the cell of the flood nearest a target point within its reach, or -1)
  const reachK = (K, from, p, reach) => { const { R, nx, nz } = K; let best = -1, bd = Infinity; const k0 = Math.ceil(reach / CR) + 1; const ci = Math.floor((p[0] - R[0]) / CR), cj = Math.floor((p[1] - R[1]) / CR);
    for (let dj = -k0; dj <= k0; dj++) for (let di = -k0; di <= k0; di++) { const i = ci + di, j = cj + dj; if (i < 0 || j < 0 || i >= nx || j >= nz) continue; const k = j * nx + i; if (from[k] === -2) continue; const d = Math.hypot(R[0] + (i + 0.5) * CR - p[0], R[1] + (j + 0.5) * CR - p[1]); if (d <= reach && d < bd) { bd = d; best = k; } }
    return best; };
  // the corridor's band, kept clear: the cells within `half` of the way from the door to each target, as rectangles (rows of the
  // raster joined), each one a zone of the way (P.zone, aisle: a seat may have the way onto it there, never a piece)
  function bandK(P, K, path, half) {
    const { R, nx, nz } = K; const on = new Uint8Array(nx * nz); const k1 = Math.ceil(half / CR);
    for (let k = 0; k < nx * nz; k++) { if (!path[k]) continue; const i = k % nx, j = (k - i) / nx; for (let dj = -k1; dj <= k1; dj++) for (let di = -k1; di <= k1; di++) { if (Math.hypot(di, dj) * CR > half + 1e-6) continue; const a = i + di, b = j + dj; if (a >= 0 && b >= 0 && a < nx && b < nz) on[b * nx + a] = 1; } }
    const rows = []; for (let j = 0; j < nz; j++) { let i = 0; while (i < nx) { if (!on[j * nx + i]) { i++; continue; } let e = i; while (e + 1 < nx && on[j * nx + e + 1]) e++; rows.push([i, j, e]); i = e + 1; } }
    const out = []; for (const [i, j, e] of rows) { const last = out.find(q => q.i === i && q.e === e && q.j1 === j - 1); if (last) last.j1 = j; else out.push({ i, e, j0: j, j1: j }); }
    for (const q of out) P.zone(K.lv, [r2(R[0] + q.i * CR), r2(R[1] + q.j0 * CR), r2(R[0] + (q.e + 1) * CR), r2(R[1] + (q.j1 + 1) * CR)], { aisle: 1 });
  }
  // (the raster and its ways, for the recipes that measure a room themselves and for the proofs: the same measure)
  In.CORR = { clear: clearOf, stamp: stampK, flood: floodK, grow: growK, reach: reachK, band: bandK, CR, TCAP, FCAP };
  // (who works at a post — the zone, the group, the mark, the piece the recipe gave one —: what of it goes into the plan, for the
  // posts to read, D-971)
  const POST = ['papel', 'oficio', 'faz'];
  const postOf = (o, to) => { if (o) for (const k of POST) if (o[k] !== undefined && o[k] !== null && o[k] !== '') to[k] = String(o[k]); return to; };
  // (the steps along its wall a fixed piece tries, either way, where its place is taken — the tavern's: D-722)
  const ALONG = [0, 0.2, -0.2, 0.4, -0.4, 0.6, -0.6, 0.9, -0.9, 1.2, -1.2];
  // (the measures of the groups' packer, the tavern's — D-722, T-1743: the lattice's margin off the room's walls, the reach of a
  // candidate's neighbours, a seat's way clear of the pieces, the room kept about a group, the passage between two groups)
  const GRP = { margin: 0.9, near: 2.7, free: 0.3, claim: 0.45, snug: 1.2, falloff: 0.6, deep: 0.55 };
  // (the places behind the seats of the pieces laid from the item n0 on, where one gets onto them)
  const accessOf = (P, n0) => { const out = []; for (let q = n0; q < P.items.length; q++) for (const sp of P.spotsOf(P.items[q])) if (!sp.on && sp.use === 'acesso') out.push([sp.u, sp.v]); return out; };
  // (a piece one sits on: one of its places of sitting on it — the root the 3D gives on its seat, In.rootY —; nobody seated in the
  // air, D-722, rule 271)
  const seatPiece = (kind, w, d) => { const D = ITEMS[kind]; return !!(D && D.spots && D.spots({ w, d, h: D.h }).some(s => s.use === 'sentar' && s.on)); };
  // the kit the recipes build with (all in canonical metres)
  const KIT = {
    level(lv, y, h, kind, area) { const o = { lv, y, h, kind, area: area.slice(), slab: SLABS[kind] || 0 }; this.levels.push(o); this.levels.sort((a, b) => a.lv - b.lv); return o; },
    lvl(lv) { return this.levels.find(l => l.lv === lv); },
    // the height over a level's floor of the lowest floor above it that covers r — its boards' underside —, Infinity with none:
    // what hangs on a wall stays under it (the Norse loft at 1,95 m, its boards from 1,8, and the ground floor's baskets hung from
    // 1,5 to 2 m came up through its floor: L-814)
    headOver(lv, r) { const me = this.lvl(lv); const y0 = me ? me.y : 0; let h = Infinity; for (const l of this.levels) if (l.lv > lv && l.area && ov(r, l.area)) h = Math.min(h, l.y - (l.slab || 0) - y0); return h; },
    room(lv, fn, r, open, circ) { const id = this.rooms.length; this.rooms.push({ id, lv, fn, r: r.slice(), open: open ? 1 : 0, circ: circ ? circ.slice() : null }); return id; },
    wall(lv, a, b, t, h, outer, kind, mat) { const id = this.walls.length; this.walls.push({ id, lv, a: a.slice(), b: b.slice(), t, h, outer: outer ? 1 : 0, kind: kind || 'parede', mat: mat || (this.shell && this.shell.mat) || '', shell: this.phase === 'casca' ? 1 : 0 }); return id; },
    // the turn from the shell to the inside: the shell is written down as it stands (the inside may not change it) and the
    // dice become this attempt's own; true when only the shell was asked for — the recipe stops there
    inside() {
      if (this.phase !== 'casca') return false;
      if (this.shellOnly) return true;
      this.shellPrint = JSON.stringify(shellOut(this));
      this.rnd = G.mulberry32(seedOf(this.b.id, this.famId, this.attempt)); this.phase = 'dentro'; return false;
    },
    // the doors the shell opened before there were rooms (-1): their rooms, by where they fall — the room on either side
    bindDoors() {
      for (const d of this.doors) {
        if (d.rooms[0] !== -1 && d.rooms[1] !== -1) continue;
        const w = this.walls[d.wall]; const p = this.ptOn(d.wall, d.at); const L = this.wlen(d.wall) || 1;
        const nx = -(w.b[1] - w.a[1]) / L, nz = (w.b[0] - w.a[0]) / L; const off = w.t / 2 + 0.12;
        const at = q => { const m = this.rooms.find(R => R.lv === w.lv && inRoomPt(R, q[0], q[1], 0.02)); return m ? m.id : -1; };
        const s1 = at([p[0] + nx * off, p[1] + nz * off]), s2 = at([p[0] - nx * off, p[1] - nz * off]);
        if (d.rooms[1] === 'rua') d.rooms[0] = s1 !== -1 ? s1 : s2; else { d.rooms[0] = s1; d.rooms[1] = s2; }
      }
    },
    // the four walls round a rectangle given by its centre lines: back, right, front, left (each a → b round it)
    walls4(lv, R, t, h, outer, kind, skip) {
      const ids = {}; const [u0, v0, u1, v1] = R;
      const W4 = { fundo: [[u0, v0], [u1, v0]], direita: [[u1, v0], [u1, v1]], frente: [[u1, v1], [u0, v1]], esquerda: [[u0, v1], [u0, v0]] };
      for (const k in W4) if (!(skip && skip[k])) ids[k] = this.wall(lv, W4[k][0], W4[k][1], t, h, outer, kind);
      return ids;
    },
    // a wall's own length, and how far along it (a → b) a point falls
    wlen(id) { const w = this.walls[id]; return Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); },
    atOf(id, p) { const w = this.walls[id]; const L = this.wlen(id) || 1; return ((p[0] - w.a[0]) * (w.b[0] - w.a[0]) + (p[1] - w.a[1]) * (w.b[1] - w.a[1])) / L; },
    ptOn(id, at) { const w = this.walls[id]; const L = this.wlen(id) || 1; return [w.a[0] + (w.b[0] - w.a[0]) * at / L, w.a[1] + (w.b[1] - w.a[1]) * at / L]; },
    hole(wall, at, w, h, sill, kind, door) { const o = { wall, at, w, h, sill, kind, door: door === undefined ? -1 : door }; this.holes.push(o); return o; },
    // a door in a wall between two rooms (or a room and the street: 'rua'); hinge and swing from the plan's chance
    // (sill: a way in whose threshold is above the storey's floor — the sunken house's, at the ground outside)
    // (kind 'arco': an opening with its arch — walked as a 'vao', drawn with the arch: arch 1 on the door and its hole, B4)
    door(wall, at, w, h, ra, rb, outer, kind, sill) {
      const arch = kind === 'arco'; if (arch) kind = 'vao';
      const id = this.doors.length; const d = { id, wall, at, w, h, sill: sill || 0, hinge: this.chance(0.5) ? 'a' : 'b', into: 1, outer: outer ? 1 : 0, rooms: [ra, rb], kind: kind || 'porta' };
      if (arch) d.arch = 1;
      this.doors.push(d); const ho = this.hole(wall, at, w, h, sill || 0, kind === 'vao' ? 'vao' : 'porta', id); if (arch) ho.arch = 1; return id;
    },
    // a wall round a circle, as straight walls: n of them (24 when not said, 8 to 32 — a multiple of four keeps four of them
    // square to the lot, the first across the front), their middle line through corners on the circle of radius rad, each a → b
    // round it; o.arcs: the walls with an arch through them (their numbers, or true: every one), aw wide and ah high — a way
    // through ('arco'), between the rooms either side of it (bindDoors); o.wins: the walls with an arched window (sill o.sill)
    // instead. → { walls: [ids], doors: [ids] }
    ringWall(lv, cu, cv, rad, t, h, o) {
      o = o || {}; const n = Math.max(8, Math.min(32, Math.round(o.n || 24))); const out = { walls: [], doors: [] };
      for (let k = 0; k < n; k++) {
        const a0 = Math.PI / 2 - Math.PI / n + k * 2 * Math.PI / n, a1 = a0 + 2 * Math.PI / n;
        const A = [r2(cu + rad * Math.cos(a0)), r2(cv + rad * Math.sin(a0))], B = [r2(cu + rad * Math.cos(a1)), r2(cv + rad * Math.sin(a1))];
        const id = this.wall(lv, A, B, t, h, o.outer ? 1 : 0, o.kind || 'parede', o.mat); this.walls[id].ring = [cu, cv, rad, a0, a1]; out.walls.push(id);
      }
      const each = (list, fn) => { for (const k of list === true ? out.walls.map((_, q) => q) : list || []) { const id = out.walls[k]; if (id !== undefined) fn(id, this.wlen(id)); } };
      each(o.arcs, (id, len) => out.doors.push(this.door(id, len / 2, Math.min(o.aw || 1.2, len - 0.2), o.ah || Math.min(h - 0.2, 2.6), -1, -1, o.outer ? 1 : 0, 'arco')));
      each(o.wins, (id, len) => { const ho = this.hole(id, len / 2, Math.min(o.aw || 1.0, len - 0.2), o.ah || Math.min(h - (o.sill || 0.9) - 0.2, 1.6), o.sill || 0.9, 'janela'); ho.arch = 1; });
      return out;
    },
    // rows to sit on and watch from — an arena's, a theatre's (B4) —, in a room of a storey: o.ring [cu, cv, r0, r1] (o.arc
    // [a0, a1]: the angles they span, radians from +u toward +v — all round when not said) rising 'out' from the middle or
    // 'in' toward it (o.dir); or o.r [u0, v0, u1, v1] rising toward a side ('n' the back, 's' the front, 'e', 'w'). o.rows of
    // them, each o.rise high (0.40) and o.tread deep (0.80), the first one's top o.first over the storey's floor (one rise);
    // the depth the rows leave at the top, a walk at the last one's height. o.aisles: the ways up through them, half a row at
    // a step (angles for a ring, u — or v, rising 'e' or 'w' — for a rectangle), o.aisleW wide (1 m); along each row a place
    // to watch every o.seat (0.5 m), clear of the aisles, facing down the rows ('assistir', seated on the row). Several of them
    // in one room, at heights of their own (the maeniana of an amphitheatre, their walls between: P.ringWall). Laid in the
    // shell — what is seen from afar —, they are the storey's floor where they are: the walk climbs a half step at a time,
    // never a row (plan.hgt). → the block
    tiers(lv, room, o) {
      o = o || {}; const T = { id: this.tierList.length, lv, room, rows: Math.max(1, Math.round(o.rows || 1)), rise: o.rise || 0.4, tread: o.tread || 0.8, aw: o.aisleW || 1.0, seat: o.seat || 0.5, aisles: (o.aisles || []).slice(), use: o.use || 'assistir' };
      T.first = o.first !== undefined ? o.first : T.rise; T.climb = Math.max(1, Math.round(o.climb || Math.ceil(T.rise / 0.25 - 1e-9)));
      if (o.ring) { const [cu, cv, r0, r1] = o.ring; Object.assign(T, { kind: 'ring', cu, cv, r0, r1, dir: o.dir === 'in' ? 'in' : 'out', arc: o.arc ? o.arc.slice() : null }); }
      else { Object.assign(T, { kind: 'rect', r: o.r.slice(), dir: { n: 'n', s: 's', e: 'e', w: 'w' }[o.dir] || 'n' }); }
      this.tierList.push(T); this._ver = (this._ver || 0) + 1; return T;
    },
    // a colonnade (B4): the columns standing along a line a → b of a storey — a wall of kind 'colunata', as thick as a column
    // (o.col, 0.5 m), as high as o.h —, the spaces between them its openings ('vao': walked through, o.n columns, the ends two of
    // them — or where o.at says, each column's middle along the line from a: a form's, each where the form stands it, the
    // spaces between them as wide as they come, D-093); o.outer one of the shell's sides, o.door the opening (its number; the
    // middle when true) that is a door — 'rua' for the street's, the way in — and with o.wall its rooms bound by where it falls;
    // the openings under a lintel 0.15 m deep, or o.dh high (a form's columns, the beam over them its own). → { wall, doors:
    // [ids], door }
    colonnade(lv, a, b, o) {
      o = o || {}; const col = o.col || 0.5, h = o.h || 3;
      const wid = this.wall(lv, a, b, col, h, o.outer ? 1 : 0, 'colunata', o.mat); const L = this.wlen(wid);
      const n = o.at ? o.at.length : Math.max(2, Math.round(o.n || 6)); const at = o.at ? o.at.slice() : Array.from({ length: n }, (_, k) => col / 2 + k * (L - col) / (n - 1));
      const dh = o.dh !== undefined ? Math.min(h, o.dh) : h - 0.15;
      const out = { wall: wid, doors: [], door: -1 }; const mid = o.door === true ? Math.floor((n - 1) / 2) : o.door;
      for (let k = 0; k < n - 1; k++) { const isDoor = k === mid; const d = this.door(wid, (at[k] + at[k + 1]) / 2, at[k + 1] - at[k] - col, dh, -1, isDoor && o.rua ? 'rua' : -1, o.outer ? 1 : 0, 'vao'); out.doors.push(d); if (isDoor) out.door = d; }
      return out;
    },
    // places of use at points of a room with no piece (B4): where one acts in an orchestra, fights on the sand, speaks or
    // listens in a square, stands on a top — pts [[u, v, ry], …] (ry the way one faces, as a piece's: 0 toward the front), on
    // the storey's floor (or its rows' height there); each fitted where the body stands, as a piece's place is (L-282). o.st:
    // the state the 3D shows there (the use's own when not said). → the marks
    // (o.papel, o.oficio, o.faz: who works there — a post's mark, as a zone's: P.zone, D-971)
    marks(lv, room, use, pts, o) { const M = postOf(o, { id: this.markList.length, lv, room, use, pts: pts.map(q => q.slice()), st: (o && o.st) || null }); this.markList.push(M); return M; },
    // a window as the recipe wants it (at, width, height, sill), kept clear of the floors that cross its wall there — a loft's,
    // a gallery's: under the slab, sunk to fit, else over it, else none — and, in an outside wall, of the ground outside
    window(id, at, w, h, sill) {
      const wl = this.walls[id]; const lw = this.lvl(wl.lv); const base = lw ? lw.y : 0;
      let spans = [[wl.outer && base < 0 ? 0.3 - base : 0.3, wl.h - 0.25]]; // (heights over the storey's floor)
      for (const [a, b] of slabsOn(this.levels, wl, at - w / 2, at + w / 2, this.shell && this.shell.court)) spans = spans.flatMap(([s0, s1]) => [[s0, Math.min(s1, a - base - 0.05)], [Math.max(s0, b - base + 0.05), s1]]);
      spans = spans.filter(([s0, s1]) => s1 - s0 >= 0.3 - 1e-9);
      const far = ([s0, s1]) => (sill < s0 ? s0 - sill : sill > s1 - 0.3 ? sill - (s1 - 0.3) : 0);
      const sp = spans.sort((p, q) => far(p) - far(q))[0]; if (!sp) return null;
      const sl = Math.max(sp[0], Math.min(sill, sp[1] - 0.3)); return this.hole(id, at, w, Math.min(h, sp[1] - sl), sl, 'janela');
    },
    // a room cut in two by a partition along v (front/back: at is a v) or u (left/right): [low side, high side, wall]
    split(id, axis, at, t, h, kind) {
      const R = this.rooms[id]; const r = R.r; const lv = R.lv; let a, b2, w;
      if (axis === 'v') { a = [r[0], r[1], r[2], at - t / 2]; b2 = [r[0], at + t / 2, r[2], r[3]]; w = this.wall(lv, [r[0], at], [r[2], at], t, h, 0, kind || 'divisoria'); }
      else { a = [r[0], r[1], at - t / 2, r[3]]; b2 = [at + t / 2, r[1], r[2], r[3]]; w = this.wall(lv, [at, r[1]], [at, r[3]], t, h, 0, kind || 'divisoria'); }
      R.r = a; const nb = this.room(lv, R.fn, b2, R.open);
      return [id, nb, w];
    },
    // a flight between storeys: its footprint on lv0, the way up (du, dv); foot and top are where one stands to take it
    // (o: what the recipe says of it — larga: the wide flight of a temple, steep as it may be: a choice, D-086; treads: the steps
    // an outside flight is made of, [{ r, y }] — each one's footprint and its top over the plinth —: the feet on them, D-093)
    stair(kind, lv0, lv1, r, du, dv, hole, o) {
      const id = this.stairs.length; const cu = (r[0] + r[2]) / 2, cv = (r[1] + r[3]) / 2;
      const len = du ? r[2] - r[0] : r[3] - r[1];
      const foot = [cu - du * (len / 2 + 0.4), cv - dv * (len / 2 + 0.4)], top = [cu + du * (len / 2 + 0.35), cv + dv * (len / 2 + 0.35)];
      const s = { id, kind, lv0, lv1, r: r.slice(), dir: [du, dv], w: du ? r[3] - r[1] : r[2] - r[0], foot, top, hole: hole ? hole.slice() : null, larga: o && o.larga ? 1 : 0 };
      if (o && o.treads) s.treads = o.treads.map(q => ({ r: q.r.slice(), y: q.y }));
      if (o && o.volta) voltaOf(s, o.volta);
      this.stairs.push(s); return s;
    },
    // a turning stair (D-1494): the flights of a stacked house in one box — up one lane, a landing across the back at half the height, up the
    // other lane beside it —, coming out over where it began. cands: [{ r, du, dv, mao }] — the box, the climb of its first lane, the hand it
    // turns to (1 the right). The first box whose floor is free, whose foot and top a body takes; the box of the stair that comes up
    // to this storey may be the same one (the well of a stacked house): the stair, or null
    volta(lv0, lv1, cands, top) {
      for (const c of cands) {
        const { r, du, dv } = c; const irma = this.stairs.find(s => s.volta && s.lv1 === lv0 && r.every((v, k) => Math.abs(v - s.r[k]) < 0.02));
        const livre = lv => { const S = this.stairs; if (irma) this.stairs = S.filter(s => s !== irma); const Z = this.keepClear(lv); this.stairs = S; return !Z.some(z => ov(r, z)); };
        if (!livre(lv0) || !livre(lv1) || this.items.some(it => (it.lv === lv0 || it.lv === lv1) && !it.niche && ov(r, it.r, -0.02))) continue;
        const hr = this.rooms.find(m => m.lv === lv0 && inside(r, m.r)); if (!hr) continue;
        const t = voltaOf({ r, dir: [du, dv], lv0, lv1 }, c.mao || 1); if (!this.rooms.some(m => m.lv === lv1 && ptIn(t.top, m.r, -0.15) && (!top || top(m)))) continue;
        if (!this.footFree(lv0, t.volta.l1, du, dv, r)) continue;
        const st = this.stair('escada', lv0, lv1, r, du, dv, r, { volta: c.mao || 1 }); this._ver = (this._ver || 0) + 1;
        if (this.walks(lv0) && this.walks(lv1)) return st; this.stairs.pop(); this._ver++;
      }
      return null;
    },
    // the inner rectangle of the main shell (the walls' insides)
    inner() { const s = this.shell; const t = s.t; return [s.r[0] + t, s.r[1] + t, s.r[2] - t, s.r[3] - t]; },
    // whether a body stands before the foot of a flight laid at r going up (du, dv) from storey lv, as the storey stands now:
    // where it takes the flight from (Avatar's atFoot: before its first step, up to 0.7 m, across its width), its rim on the
    // storey's open floor and off the flights (this one and the others of the storey) — the flights are laid with their foot
    // where the body can take them (L-391); the furniture keeps that place clear after (keepClear: the foot's)
    // (box: the whole stair r is one lane of)
    footFree(lv, r, du, dv, box) {
      const dr = draft(this, lv); if (!dr) return false; const { g, n } = dr; const cr = dr.crawl;
      const fl = this.stairs.filter(s => s.kind !== 'degraus' && s.lv0 === lv).map(s => s.r).concat([box || r]);
      const e0 = du ? (du > 0 ? r[0] : r[2]) : (dv > 0 ? r[1] : r[3]); const mid = du ? (r[1] + r[3]) / 2 : (r[0] + r[2]) / 2; const hw = (du ? r[3] - r[1] : r[2] - r[0]) / 2 + 0.05;
      const at = (x, z) => { const cx = Math.floor(x / CS), cz = Math.floor(z / CS); return cx < 0 || cz < 0 || cx >= n || cz >= n ? C.OUT : g[cz * n + cx]; };
      const rim = (x, z) => RIM9.every(([dx, dz]) => { const X = x + dx * BODY.r, Z = z + dz * BODY.r; const c = at(X, Z); return (c === C.FLOOR || c === C.DOOR || c === C.HATCH || c === C.STAIR || (cr && c === C.LOWROOF)) && !fl.some(f => X > f[0] && X < f[2] && Z > f[1] && Z < f[3]); });
      for (let e = BODY.r; e < 0.7 - 1e-9; e += 0.02) for (let l = -hw + 0.01; l <= hw - 0.01 + 1e-9; l += 0.05) if (rim(du ? e0 - du * e : mid + l, du ? mid + l : e0 - dv * e)) return true;
      return false;
    },
    // the clear zones a door and a stair keep (no furniture there) — not the space between two columns of a colonnade where the
    // street does not come in (a form's porch, its peristyle: the edge of its floor, no way in; the walk from the door proves what
    // must be open — the Norse gallery's, whose staves stand 0.70 m from the walls, kept the nave's back clear through its wall)
    keepClear(lv) {
      const out = [];
      for (const d of this.doors) {
        const w = this.walls[d.wall]; if (w.lv !== lv || (w.kind === 'colunata' && !d.rooms.includes('rua'))) continue;
        const p = this.ptOn(d.wall, d.at); const L = this.wlen(d.wall) || 1; const tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L; const nx = -tz, nz = tx;
        const half = d.w / 2 + 0.12, dep = 0.85 + w.t / 2;
        const pts = [[p[0] + tx * half + nx * dep, p[1] + tz * half + nz * dep], [p[0] - tx * half - nx * dep, p[1] - tz * half - nz * dep]];
        out.push([Math.min(pts[0][0], pts[1][0]), Math.min(pts[0][1], pts[1][1]), Math.max(pts[0][0], pts[1][0]), Math.max(pts[0][1], pts[1][1])]);
      }
      for (const s of this.stairs) {
        const pad = (p, r) => [p[0] - r, p[1] - r, p[0] + r, p[1] + r];
        if (s.lv0 === lv) { out.push(s.r.slice()); out.push(pad(s.foot, 0.4)); }
        if (s.lv1 === lv) { if (s.hole) out.push(s.hole.slice()); out.push(pad(s.top, 0.4)); }
      }
      for (const z of this.zones) if (z.lv === lv) out.push(z.r);
      return out;
    },
    // a piece of furniture at a rectangle, facing (fu, fv): where its users stand
    item(kind, lv, room, r, fu, fv, extra) {
      const D = ITEMS[kind]; if (!D) { this.errs.push('móvel desconhecido: ' + kind); return null; }
      const it = Object.assign({ k: this.items.length, kind, lv, room, r: r.slice(), face: [fu, fv], y: 0, h: D.h, opt: this.optNext ? 1 : 0 }, extra || {});
      it.w = fu ? r[3] - r[1] : r[2] - r[0]; it.d = fu ? r[2] - r[0] : r[3] - r[1];
      if (D.parts) it.parts = partsOf(it, D);
      if (D.piso) this._pisa = 1; // (a piece walked over: the storey's heights read it, hgtOf)
      this.items.push(it); this._ver = (this._ver || 0) + 1; return it;
    },
    // the spots of an item in the canonical frame (q: its number among the piece's own; the ones lost are left out)
    // (one standing by the piece faces it; one on it looks the way the piece does — the sleeper's feet to the bed's foot, the
    // sitter's face to the room, the faithful's to the altar —, or, lying along a bed turned against the wall, along it: L-284;
    // or the other way, on the far bench of a table: back — and across it, either way: along 'a', back)
    spotsAll(it) {
      const D = ITEMS[it.kind]; const cu = (it.r[0] + it.r[2]) / 2, cv = (it.r[1] + it.r[3]) / 2; const [fu, fv] = it.face;
      const au = -fv, av = fu; // (across: the right hand of one facing the item from its front)
      return (D.spots ? D.spots({ w: it.w, d: it.d, h: it.h, hand: it.hand, casa: it.casa, abre: it.abre }).concat(flat(it) ? onFlat(it) : []) : []).map((s, q) => ({ q, use: s.use, on: s.on ? 1 : 0, u: cu + fu * s.n + au * s.a, v: cv + fv * s.n + av * s.a, f: s.on ? (s.along === 'a' ? (s.back ? [-au, -av] : [au, av]) : s.back ? [-fu, -fv] : [fu, fv]) : Math.abs(s.a) > Math.abs(s.n) ? [-au * Math.sign(s.a), -av * Math.sign(s.a)] : [-fu * Math.sign(s.n || 1), -fv * Math.sign(s.n || 1)] }));
    },
    spotsOf(it) { const all = this.umAnel ? this._lugaresDe(it) : this.spotsAll(it); return it.drop && it.drop.length ? all.filter(sp => !it.drop.includes(sp.q)) : all; },
    // (in a house with a picture — P.quadro — they are kept while the piece stands where it stood: every piece laid asks them of all the others)
    _lugaresDe(it) { const M = this._lug || (this._lug = new WeakMap()), [a, b, c, d] = it.r, m = M.get(it); if (m && m.a === a && m.b === b && m.c === c && m.d === d && m.f === it.face && m.n === it.noite && m.e === it.mole && m.t === it.abre) return m.L; const L = this.spotsAll(it); M.set(it, { a, b, c, d, f: it.face, n: it.noite, e: it.mole, t: it.abre, L }); return L; },
    // what stands on a storey, for the placing of one piece (taken once per piece: the pieces, the places one stands to use
    // them, the ways the doors and the stairs keep, the windows)
    floorOf(lv) {
      const key = (this._ver || 0) + '|' + this.walls.length + '|' + this.holes.length + '|' + this.stairs.length + '|' + this.doors.length + '|' + this.zones.length + '|' + this.rooms.length;
      const fc = this._fl || (this._fl = {}); if (fc[lv] && fc[lv].key === key) return fc[lv].F;
      const F = this.floorOfNow(lv); fc[lv] = { key, F }; return F;
    },
    floorOfNow(lv) {
      const items = this.items.filter(it => it.lv === lv); const own = items.map(it => this.spotsOf(it).filter(sp => !sp.on));
      const solid = items.filter(it => !it.niche && !flat(it) && !ITEMS[it.kind].piso); // (a niche is in the wall: it takes no floor; a dais is floor)
      const mats = items.filter(flat); // (what lies flat: nothing that stands goes over it)
      const wins = []; for (const h of this.holes) { if (h.kind !== 'janela') continue; if (this.walls[h.wall].lv === lv) wins.push(this.ptOn(h.wall, h.at)); }
      return { lv, items, own, solid, mats, zones: this.keepClear(lv), wins };
    },
    // what of a storey stands near a room, for the pieces placed in it: the pieces, the ways kept clear and the windows within
    // a reach of its walls, and the pieces with a place of use in it or at its edge. Nothing farther can touch a piece in the
    // room nor the places one stands to use it (no place is that far from its piece), so the proofs see the same — on a big
    // storey, with far less to look at
    nearOf(F, R) {
      const memo = F.near || (F.near = new Map()); const key = R.join(','); let N = memo.get(key); if (N) return N;
      const M = 1.6; const near = r => r[0] < R[2] + M && R[0] - M < r[2] && r[1] < R[3] + M && R[1] - M < r[3];
      const items = [], own = [];
      for (let i = 0; i < F.items.length; i++) if (F.own[i].some(sp => pt2(sp.u, sp.v, R, 0.2))) { items.push(F.items[i]); own.push(F.own[i]); }
      N = { lv: F.lv, items, own, solid: F.solid.filter(it => near(it.r)), mats: F.mats.filter(it => near(it.r)), zones: F.zones.filter(near), wins: F.wins.filter(p => pt2(p[0], p[1], R, 0.4)) };
      memo.set(key, N); return N;
    },
    // can a rectangle take a piece here? (inside the room, off the other pieces, the doors' and stairs' ways, the windows if tall)
    // false, or what the piece costs: its own spots lost there (covered by another piece, out of the room) and the spots of
    // the pieces already standing that it covers — each piece keeps one place at least for each of its uses
    fits(r, lv, room, kind, spots, wallSide, F) {
      F = F || this.floorOf(lv);
      const R = this.rooms[room]; if (!inside(r, R.r)) return false;
      if (R.circ && !inCirc(r, R.circ, ringE(kind))) return false;
      const D = ITEMS[kind];
      for (const it of F.solid) if (ov(r, it.r, -0.02)) return false;
      for (const it of F.mats) if (ov(r, it.r)) return false;
      for (const z of F.zones) if (ov(r, z)) return false;
      const steal = [];
      for (let i = 0; i < F.items.length; i++) {
        const sps = F.own[i]; if (!sps.length) continue; let hit = null;
        for (const sp of sps) if (pt2(sp.u, sp.v, r, 0.12)) (hit || (hit = [])).push(sp);
        if (!hit) continue;
        const Dm = ITEMS[F.items[i].kind].min; // (each keeps one place at least for each use — its least, where it says one: min)
        for (const sp of hit) if (sps.filter(o => o.use === sp.use && !hit.includes(o)).length < Math.max(1, (Dm && Dm[sp.use]) || 1)) return false;
        for (const sp of hit) steal.push([F.items[i], sp.q]);
      }
      const drop = [], kept = {}, uses = {};
      for (const sp of spots || []) {
        if (sp.on) continue; uses[sp.use] = 1;
        let bad = !pt2(sp.u, sp.v, R.r, -0.1) || (R.circ && !inRoomPt(R, sp.u, sp.v, -0.2));
        // (the buyer of a stall or a counter stands across it, in the room beyond its opening: an aisle, a court)
        if (bad && D.across === sp.use && this.rooms.some(m => m.lv === lv && m.id !== room && pt2(sp.u, sp.v, m.r, -0.1))) bad = false;
        if (!bad) for (const it of F.solid) if (pt2(sp.u, sp.v, it.r, 0.12)) { bad = true; break; }
        if (bad) drop.push(sp.q); else kept[sp.use] = (kept[sp.use] || 0) + 1;
      }
      for (const u in uses) if ((kept[u] || 0) < Math.max(1, (D.min && D.min[u]) || 1)) return false;
      if (D.fire) for (const it of F.solid) if (ITEMS[it.kind].low && ov(r, it.r, -0.3)) return false;
      if (D.low) for (const it of F.solid) if (ITEMS[it.kind].fire && ov(r, it.r, -0.3)) return false;
      if (D.tall && wallSide) for (const p of F.wins) if (ptIn(p, r, 0.3)) return false;
      if (this.under && D.fire) for (const u of this.under(lv)) if (ov(r, u)) return false;
      if (this.headOK && !this.headOK(lv, r, kind)) return false;
      return { drop, steal };
    },
    // a piece placed where fits said: the spots it covers taken from the pieces around it — and taken back, the piece with
    // them, if with it there some piece of the storey, some room or the end of a stair is no longer reached on foot
    put(kind, lv, room, rr, fu, fv, f, extra) {
      if (!this.headRoom(kind, lv, rr, extra)) return null;
      const it = this.item(kind, lv, room, rr, fu, fv, Object.assign({ drop: f.drop }, extra || {})); if (!it) return null;
      const prev = f.steal.map(([o]) => [o, o.drop ? o.drop.slice() : null]);
      for (const [o, q] of f.steal) { if (!o.drop) o.drop = []; if (!o.drop.includes(q)) o.drop.push(q); } this._ver++;
      if ((this.L >= 12 ? this.walksIn(lv, room) : this.walks(lv)) && this.bodyFits(lv, it, f.steal)) return it;
      this.items.pop(); for (const [o, d] of prev) o.drop = d; this._ver++;
      return null;
    },
    // (and the body: the piece just put, and the ones standing by it, each with a place the body takes for every use — the
    // very test the plan made is given at its end (fitItem), on the cells the walk above left and in the lot's own frame, to
    // the centimetre: a piece whose places of use the feet do not stand at is refused here, when another place may still be
    // tried, never at the end, where the whole attempt went with it — T-446. On a big lot the walk is the room's: the places
    // of that room alone are judged)
    bodyFits(lv, it, steal) {
      const wk = this._walk; if (!wk || wk.lv !== lv || wk.ver !== this._ver) return true;
      const s = this.rec.s, L = this.L; const [g, seen] = viraDe(wk, s, L);
      const pp = { grid: { cs: CS, n: wk.n, lv: { [lv]: g } }, reach: { [lv]: seen }, levels: this.levels, side: s, quadro: this.umAnel ? { espelho: this.umAnel === 2 ? 1 : 0 } : undefined };
      for (const o of this.items) {
        if (o.lv !== lv) continue; const sps = this.spotsOf(o);
        // (the ones by it — and the ones it took a place from, wherever their other places are: the hearth's far end)
        if (o !== it && !(steal && steal.some(q => q[0] === o)) && !sps.some(sp => !sp.on && pt2(sp.u, sp.v, it.r, 1.6))) continue;
        const spots = sps.map(sp => { const p = toLoc(s, L, sp.u, sp.v); return { use: sp.use, on: sp.on, x: r2(p[0]), z: r2(p[1]), far: wk.R && !ptIn([sp.u, sp.v], wk.R, 0.05) ? 1 : 0 }; });
        if (fitItem(pp, { lv, kind: o.kind, niche: o.niche, noite: o.noite, mole: o.mole, r: rectLoc(s, L, o.r).map(r2), parts: o.parts ? o.parts.map(q => rectLoc(s, L, q).map(r2)) : null, spots })) return false;
      }
      return true;
    },
    // (and the foot of a flight, st: whether the body takes it from there, by the very test the plan made is given (fitLanding), on the same cells. The walk asks
    // only that the feet come near it: six tenths of a metre between the first step and the street's wall passed here, and at the end the whole house
    // was refused for them. P.quadro asks it — L-2904w)
    footFits(lv, st) {
      const wk = this._walk; if (!wk || wk.lv !== lv || wk.ver !== this._ver) return true;
      const s = this.rec.s, L = this.L, [g, seen] = viraDe(wk, s, L), R = r => rectLoc(s, L, r).map(r2);
      const lot = q => ({ kind: q.kind, lv0: q.lv0, lv1: q.lv1, r: R(q.r), dir: dirLoc(s, q.dir[0], q.dir[1]), w: r2(q.w), volta: q.volta ? { l1: R(q.volta.l1) } : undefined });
      const pp = { grid: { cs: CS, n: wk.n, lv: { [lv]: g } }, reach: { [lv]: seen }, levels: this.levels, shell: this.shell, entryLv: this.entryLv, type: this.rec.t, stairs: this.stairs.map(lot) };
      return !!fitLanding(pp, lot(st), lv, toLoc(s, L, st.foot[0], st.foot[1]).map(r2), -1);
    },
    // (a piece hung over the floor — a shelf on pegs, baskets from the beams — over a flight that comes up to its storey or goes
    // up from it: never in the head of whoever climbs, the body's height over the highest step under it; the baskets of the
    // Greek insula hung 5 cm to 1.4 m over the steps, L-584)
    headRoom(kind, lv, rr, extra) {
      const D = ITEMS[kind]; const y = extra && extra.y !== undefined ? extra.y : D && D.y; if (!(y > 0)) return true;
      const L = this.levels.find(q => q.lv === lv); if (!L) return true; const bot = L.y + y;
      for (const st of this.stairs) {
        if (st.kind === 'degraus' || (st.lv0 !== lv && st.lv1 !== lv)) continue;
        const I = [Math.max(rr[0], st.r[0]), Math.max(rr[1], st.r[1]), Math.min(rr[2], st.r[2]), Math.min(rr[3], st.r[3])]; if (I[2] - I[0] < 1e-6 || I[3] - I[1] < 1e-6) continue;
        const a = this.levels.find(q => q.lv === st.lv0), b = this.levels.find(q => q.lv === st.lv1); if (!a || !b) continue;
        if (st.volta) { if (bot - Math.max(...[[I[0], I[1]], [I[2], I[1]], [I[0], I[3]], [I[2], I[3]]].map(p => a.y + (b.y - a.y) * naVolta(st, p[0], p[1]))) < BODY.h) return false; continue; }
        const len = st.dir[0] ? st.r[2] - st.r[0] : st.r[3] - st.r[1];
        const t = st.dir[0] ? (st.dir[0] > 0 ? I[2] - st.r[0] : st.r[2] - I[0]) : (st.dir[1] > 0 ? I[3] - st.r[1] : st.r[3] - I[1]);
        if (bot - (a.y + (b.y - a.y) * G.clamp(t / (len || 1), 0, 1)) < BODY.h) return false; // (the highest step under it)
      }
      return true;
    },
    // is everything of a storey still reached on foot (the plan as it stands, in its own frame): every piece by one of its
    // places for each use, every room, the ends of its stairs — from the street door on the entrance storey, from the
    // stairs' ends on the others
    // (bare: the storey with no piece in it — and out, what is cut off: a flight's end, a room —, for the plan's reason, T-409)
    walks(lv, bare, out) {
      const dr = draft(this, lv, bare ? () => false : undefined); if (!dr) return true; const { g, n } = dr; const cr = dr.crawl; const H = dr.hgt;
      const seen = new Uint8Array(n * n); const q = []; const edge = openEdge(this, lv); const ups = upsFrom(this, lv);
      const pass = (x, z) => passCell(g, n, x, z, cr, edge, ups);
      const push = (x, z, from) => { if (x < 0 || z < 0 || x >= n || z >= n || seen[z * n + x] || !pass(x, z) || (from !== undefined ? !stepOK(H, from, z * n + x) : !floorStep(H, z * n + x))) return; seen[z * n + x] = 1; q.push(x, z); };
      // (a flight's foot, st: reached only from a cell the body takes it from, as the walk of the plan made has it — footCell)
      // (a place of use, walled: never by a cell beyond a wall — the room on the other side of it is no way to the place, T-446)
      const near = (p, rad, st, walled) => { const cx = Math.floor(p[0] / CS), cz = Math.floor(p[1] / CS); const k = Math.ceil(rad / CS); for (let dz = -k; dz <= k; dz++) for (let dx = -k; dx <= k; dx++) { const x = cx + dx, z = cz + dz; if (x >= 0 && z >= 0 && x < n && z < n && seen[z * n + x] && (!st || footCell(st, x, z)) && !(walled && wallBetween(g, n, p[0], p[1], (x + 0.5) * CS, (z + 0.5) * CS))) return true; } return false; };
      // (the ways in to this storey: from the street on the entrance one; elsewhere the end of the flight that comes from the
      // side of the entrance — the others, the flights going on, are ends to reach)
      const e0 = this.entryLv || 0; const ins = [], ends = [];
      for (const st of this.stairs) {
        if (st.kind === 'degraus') continue;
        if (st.lv1 === lv) (lv > e0 && st.lv0 < lv ? ins : ends).push(st.top);
        if (st.lv0 === lv) { if (lv < e0 && st.lv1 > lv) ins.push(st.foot); else { const f = st.foot.slice(); f.st = st; ends.push(f); } }
      }
      const entry = lv === (this.entryLv || 0) && this.entrance;
      // (the street's: every cell within 1.25 m of the door — or, in a house with a picture (this.umAnel: P.quadro), only the nearest ring of
      // them, a cell and a half deep, which is where the walk of the plan made starts from: startAt, L-816. With the two in disagreement a
      // recipe could shut its own door in a corner and learn it only at the end, the plan refused: L-2904b. In the recipes of before the ring
      // would change seven plans in 486 that stand in people's worlds: theirs stays as it was)
      if (entry) { const e = this.entrance, ex = Math.floor(e.u / CS), ez = Math.floor(e.v / CS), A = []; let nd = Infinity;
        for (let dz = -5; dz <= 5; dz++) for (let dx = -5; dx <= 5; dx++) { const x = ex + dx, z = ez + dz, d = Math.hypot(dx, dz) * CS; if (d > 1.25) continue; if (!this.umAnel) { push(x, z); continue; } if (x >= 0 && z >= 0 && x < n && z < n && pass(x, z) && floorStep(H, z * n + x)) { A.push([x, z, d]); nd = Math.min(nd, d); } }
        for (const [x, z, d] of A) if (d <= nd + CS * 1.5) push(x, z); }
      else for (const p of ins) { const cx = Math.floor(p[0] / CS), cz = Math.floor(p[1] / CS); for (let dz = -2; dz <= 2; dz++) for (let dx = -2; dx <= 2; dx++) push(cx + dx, cz + dz); }
      if (!q.length) { if (out && !entry && ins.length) out.top = 1; return !entry && !ins.length && !ends.length; }
      for (let k = 0; k < q.length; k += 2) { const x = q[k], z = q[k + 1], k0 = z * n + x; push(x + 1, z, k0); push(x - 1, z, k0); push(x, z + 1, k0); push(x, z - 1, k0); }
      for (const p of ends) if (!near(p, 0.45, p.st)) { if (out) out.end = p; return false; }
      for (const m of this.rooms) {
        if (m.lv !== lv) continue; let ok = false;
        const x0 = Math.max(0, Math.floor((m.r[0] + 0.01) / CS)), x1 = Math.min(n - 1, Math.floor((m.r[2] - 0.01) / CS)), z0 = Math.max(0, Math.floor((m.r[1] + 0.01) / CS)), z1 = Math.min(n - 1, Math.floor((m.r[3] - 0.01) / CS));
        // (a round room's own floor: not the corners of its rectangle — nor, in a ring, the arena inside it)
        for (let z = z0; z <= z1 && !ok; z++) for (let x = x0; x <= x1; x++) if (seen[z * n + x] && !(m.circ && !inRoomPt(m, (x + 0.5) * CS, (z + 0.5) * CS))) { ok = true; break; }
        if (!ok) { if (out) out.room = m; return false; }
      }
      if (bare) return true;
      for (const it of this.items) {
        if (it.lv !== lv) continue; const uses = {};
        for (const sp of this.spotsOf(it)) { if (sp.on) continue; uses[sp.use] = uses[sp.use] || near([sp.u, sp.v], 0.3, null, true) || (cr && near([sp.u, sp.v], 0.45, null, true)); }
        for (const u in uses) if (!uses[u]) return false;
      }
      this._walk = { lv, ver: this._ver, g, n, seen, R: null }; // (the walk as it went: P.bodyFits reads it)
      return true;
    },
    // the same on a big lot — a palace, a fair —, kept to the room the piece went into: the cells a piece changes are that
    // room's (and the doors on its walls), so with its ways in — its doors, its stairs' ends, the street door — still joined
    // inside it and every place of use in it reached, nothing else of the storey was cut off. The whole walk is proved at
    // the end, as on every lot
    walksIn(lv, room) {
      const dr = draft(this, lv); if (!dr) return true; const { g, n } = dr; const cr = dr.crawl; const H = dr.hgt; const R = this.rooms[room].r;
      const x0 = Math.max(0, Math.floor(R[0] / CS) - 1), x1 = Math.min(n - 1, Math.floor(R[2] / CS) + 1), z0 = Math.max(0, Math.floor(R[1] / CS) - 1), z1 = Math.min(n - 1, Math.floor(R[3] / CS) + 1);
      const edge = openEdge(this, lv), ups = upsFrom(this, lv);
      const pass = (x, z) => passCell(g, n, x, z, cr, edge, ups);
      const seen = new Uint8Array(n * n); const q = [];
      const push = (x, z, from) => { if (x < x0 || z < z0 || x > x1 || z > z1 || seen[z * n + x] || !pass(x, z) || (from !== undefined ? !stepOK(H, from, z * n + x) : !floorStep(H, z * n + x))) return; seen[z * n + x] = 1; q.push(x, z); };
      // (its ways in: the door cells on its walls, the stairs' ends in it, the street door's ground)
      const ports = [];
      for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) if (g[z * n + x] === C.DOOR && pass(x, z)) ports.push([[x, z]]);
      const near = (p, k) => { const cx = Math.floor(p[0] / CS), cz = Math.floor(p[1] / CS); const out = []; for (let dz = -k; dz <= k; dz++) for (let dx = -k; dx <= k; dx++) { const x = cx + dx, z = cz + dz; if (x >= x0 && z >= z0 && x <= x1 && z <= z1 && pass(x, z)) out.push([x, z]); } return out; };
      // (a flight's foot only by the cells the body takes it from — footCell —: a cell past the corner of the flight is no way to it)
      for (const st of this.stairs) { if (st.kind === 'degraus') continue; if (st.lv0 === lv && ptIn(st.foot, R, 0.3)) ports.push(near(st.foot, 2).filter(([x, z]) => footCell(st, x, z))); if (st.lv1 === lv && ptIn(st.top, R, 0.3)) ports.push(near(st.top, 2)); }
      if (lv === (this.entryLv || 0) && this.entrance && ptIn([this.entrance.u, this.entrance.v], R, 1.0)) ports.push(near([this.entrance.u, this.entrance.v - 0.3], 5));
      if (!ports.length) return this.walks(lv);
      if (ports.some(p => !p.length)) return false;
      for (const [x, z] of ports[0]) push(x, z);
      for (let k = 0; k < q.length; k += 2) { const x = q[k], z = q[k + 1], k0 = z * n + x; push(x + 1, z, k0); push(x - 1, z, k0); push(x, z + 1, k0); push(x, z - 1, k0); }
      for (const p of ports) if (!p.some(([x, z]) => seen[z * n + x])) return false;
      // (every place of use in the room reached — its own pieces', and the buyers' places of a stall beyond its opening)
      const reached = (p, rad) => { const cx = Math.floor(p[0] / CS), cz = Math.floor(p[1] / CS); const k = Math.ceil(rad / CS); for (let dz = -k; dz <= k; dz++) for (let dx = -k; dx <= k; dx++) { const x = cx + dx, z = cz + dz; if (x >= 0 && z >= 0 && x < n && z < n && seen[z * n + x] && !wallBetween(g, n, p[0], p[1], (x + 0.5) * CS, (z + 0.5) * CS)) return true; } return false; };
      for (const it of this.items) {
        if (it.lv !== lv) continue; const uses = {}; let mine = it.room === room;
        for (const sp of this.spotsOf(it)) { if (sp.on) continue; if (!mine && !ptIn([sp.u, sp.v], R, 0.05)) continue; uses[sp.use] = uses[sp.use] || reached([sp.u, sp.v], 0.3) || (cr && reached([sp.u, sp.v], 0.45)); }
        for (const u in uses) if (!uses[u] && (mine || !this.spotsOf(it).some(sp => sp.use === u && !ptIn([sp.u, sp.v], R, 0.05)))) return false;
      }
      this._walk = { lv, ver: this._ver, g, n, seen, R }; // (the room's walk: P.bodyFits judges the places of this room by it)
      return true;
    },
    // put a piece against a wall of the room or free in it; null when it does not go anywhere. Against a wall, of all the
    // places it fits the one that touches most of the walls and of the pieces already there — packed into the corners and one
    // beside the other, as people do in a small house —, the sides in order of taste breaking the ties; free, the nearest
    // the middle (by chance a little, unless it is the middle one wants), never closer to a wall than the margin; o.near: the
    // nearest that point of the room instead — where the household eats, by its fire —; o.in: only inside that rectangle of
    // the room (the hall's front, before its beds)
    place(kind, lv, room, o) {
      o = o || {}; const D = ITEMS[kind]; const R = this.rooms[room]; if (!R) return null; const r = R.r;
      const w = o.w || D.w, d = o.d || D.d; const F = this.nearOf(this.floorOf(lv), r);
      // (a free-standing piece stands away from the walls where there is room for it; where not, against one)
      const sides = o.sides || (D.free && !o.wall ? ['livre', 'fundo', 'esquerda', 'direita', 'frente'] : ['fundo', 'esquerda', 'direita', 'frente']);
      const all = []; let tries = 0;
      const tryAll = () => { all.sort((a, b) => b.sc - a.sc); for (const c of all) { if (++tries > 14) return null; const it = this.put(kind, lv, room, c.rr, c.fu, c.fv, c.f, Object.assign(c.s ? { side: c.s } : {}, o.extra || {})); if (it) return it; } all.length = 0; return null; };
      for (let si = 0; si < sides.length; si++) {
        const s = sides[si];
        if (s === 'livre' || s === 'centro') {
          const cands = []; const cu = (r[0] + r[2]) / 2, cv = (r[1] + r[3]) / 2; const n = 9; const mg = o.margin !== undefined ? o.margin : 0.4;
          for (const [fu, fv] of o.faces || (D.across ? [[0, 1], [1, 0], [0, -1], [-1, 0]] : [[0, 1], [1, 0]])) {
            const ww = fu ? d : w, dd = fu ? w : d; const su = r[2] - r[0] - 2 * mg - ww, sv = r[3] - r[1] - 2 * mg - dd; if (su < -1e-6 || sv < -1e-6) continue;
            for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const u = r[0] + mg + ww / 2 + su * i / (n - 1), v = r[1] + mg + dd / 2 + sv * j / (n - 1); cands.push([(o.near ? Math.hypot(u - o.near[0], v - o.near[1]) : Math.hypot(u - cu, v - cv)) + (s === 'centro' ? 0 : this.rnd() * (o.near ? 0.4 : 1.5)), u, v, fu, fv, ww, dd]); }
          }
          cands.sort((p, q) => p[0] - q[0]);
          for (const [dist, u, v, fu, fv, ww, dd] of cands) {
            const rr = [u - ww / 2, v - dd / 2, u + ww / 2, v + dd / 2]; if ((o.in && !inside(rr, o.in)) || !quick(rr, R, F, kind)) continue;
            const f = this.fits(rr, lv, room, kind, this.spotsAll({ r: rr, face: [fu, fv], kind, w, d, h: D.h }), null, F); if (f) all.push({ sc: -dist, rr, fu, fv, s: null, f });
          }
          const it = tryAll(); if (it) return it; continue;
        }
        // (a bed lies with its head to the wall or along it: both ways are tried)
        const turns = D.rot && !o.fixed ? [[w, d], [d, w]] : [[w, d]];
        for (const [W, Dp] of turns) {
          const across = s === 'fundo' || s === 'frente'; const along = across ? [r[0], r[2]] : [r[1], r[3]];
          const len = along[1] - along[0] - W; if (len < -1e-6) continue;
          const ps = new Set([0, Math.max(0, len)]); const nmid = Math.floor(len / In.STEP); for (let k = 1; k < nmid; k++) ps.add(k * In.STEP);
          if (o.center) ps.add(len / 2);
          else {
            // (right beside what stands by this wall already)
            const strip = s === 'fundo' ? [r[0], r[1], r[2], r[1] + Dp] : s === 'frente' ? [r[0], r[3] - Dp, r[2], r[3]] : s === 'esquerda' ? [r[0], r[1], r[0] + Dp, r[3]] : [r[2] - Dp, r[1], r[2], r[3]];
            for (const z of F.solid.map(q => q.r).concat(F.zones)) { if (!ov(z, strip, -0.05)) continue; const lo = across ? z[0] : z[1], hi = across ? z[2] : z[3]; for (const p of [hi + 0.03 - along[0], lo - 0.03 - W - along[0]]) if (p > 1e-6 && p < len - 1e-6) ps.add(p); }
          }
          for (const p of ps) {
            const a0 = along[0] + p; let rr, fu, fv;
            if (s === 'fundo') { rr = [a0, r[1], a0 + W, r[1] + Dp]; fu = 0; fv = 1; }
            else if (s === 'frente') { rr = [a0, r[3] - Dp, a0 + W, r[3]]; fu = 0; fv = -1; }
            else if (s === 'esquerda') { rr = [r[0], a0, r[0] + Dp, a0 + W]; fu = 1; fv = 0; }
            else { rr = [r[2] - Dp, a0, r[2], a0 + W]; fu = -1; fv = 0; }
            if (R.circ) {
              // (a round room: the piece pushed in from the square's side until its outer corners touch the ring)
              const [cu, cv] = R.circ; const rad = R.circ[2] + (D.flex ? FLEX : 0); const dm = across ? Math.max(Math.abs(rr[0] - cu), Math.abs(rr[2] - cu)) : Math.max(Math.abs(rr[1] - cv), Math.abs(rr[3] - cv)); if (dm >= rad - 0.05) continue;
              const e = Math.sqrt(rad * rad - dm * dm) - 0.03;
              if (s === 'fundo') rr = [rr[0], cv - e, rr[2], cv - e + Dp]; else if (s === 'frente') rr = [rr[0], cv + e - Dp, rr[2], cv + e];
              else if (s === 'esquerda') rr = [cu - e, rr[1], cu - e + Dp, rr[3]]; else rr = [cu + e - Dp, rr[1], cu + e, rr[3]];
            }
            if ((o.in && !inside(rr, o.in)) || !quick(rr, R, F, kind)) continue;
            const f = this.fits(rr, lv, room, kind, this.spotsAll({ r: rr, face: [fu, fv], kind, w: W, d: Dp, h: D.h }), s, F); if (!f) continue;
            const pl = D.places || 0; const spend = pl ? 1.0 * W / pl : 0; // (a bed: how much of the wall it takes for each sleeper)
            // (o.near: of the places along the walls, the nearest that point first — the table by the fire)
            const far = o.near ? Math.hypot((rr[0] + rr[2]) / 2 - o.near[0], (rr[1] + rr[3]) / 2 - o.near[1]) : 0;
            all.push({ sc: (o.center ? -Math.abs(p - len / 2) : touch(rr, R, F)) - spend - 0.25 * si - far + this.jit * this.rnd(), rr, fu, fv, s, f });
          }
        }
        // (the free sides come after the walls: the walls' places are tried first, all of them together)
        if (si === sides.length - 1 || sides[si + 1] === 'livre' || sides[si + 1] === 'centro') { const it = tryAll(); if (it) return it; }
      }
      return null;
    },
    // a piece at a rectangle chosen by the recipe, facing (fu, fv) — the rows of a temple, the altar before the image —, if
    // it fits there and leaves every way open; null if not (a piece of the form — extra.form: what the god draws there, a
    // tower, the jambs of a gate, a column, a fountain — stands where the form stands it, in the ways the doors keep for the
    // furniture too: the walk from the door, after it, says whether the way is open)
    at(kind, lv, room, rr, fu, fv, extra) {
      const D = ITEMS[kind]; if (!D || !this.rooms[room]) return null; let F = this.floorOf(lv); if (extra && (extra.form || extra.fixo)) F = Object.assign({}, F, { zones: [], near: null }); // (fixo: at its own measure — a hall's, D-1220 —, the ways laid round it after; drawn as any piece, unlike one the form draws)
      const w = fu ? rr[3] - rr[1] : rr[2] - rr[0], d = fu ? rr[2] - rr[0] : rr[3] - rr[1];
      const f = this.fits(rr, lv, room, kind, this.spotsAll({ r: rr, face: [fu, fv], kind, w, d, h: D.h, hand: extra && extra.hand, casa: extra && extra.casa, mole: extra && extra.mole }), null, F); if (!f) return null;
      return this.put(kind, lv, room, rr, fu, fv, f, extra);
    },
    // a niche cut into a thick outer wall of the room (where a house of adobe or stone keeps its things): it takes no floor,
    // only the wall — never by a door or a window, never in a party wall's way of another room
    // (or a piece hung on any wall of the room above head height — a shelf on pegs, baskets from the beams: mount 'parede' —,
    // over the beds if need be, never over a tall piece, a door or a window)
    niche(kind, lv, room, o) {
      o = o || {}; const D = ITEMS[kind]; const R = this.rooms[room]; if (!R) return null; const r = R.r; const F = this.floorOf(lv);
      const W = D.w, dep = D.d; const all = []; const hung = D.mount === 'parede';
      // (a round room has no wall to cut a niche in, but what hangs goes up by the ring, from the beams — over the beds if need
      // be, away from the door —: tried in a fixed order, so the dice stay as they were)
      if (R.circ) {
        if (!hung) return null;
        const [cu, cv, rad] = R.circ; const e = this.entrance;
        // (and, after those, farther along the ring toward the door's side — where the round hut's mats leave the ring free: T-161)
        for (const A of [[0, -0.55, 0.55], [-0.95, 0.95]]) for (const [fu, fv] of [[0, 1], [1, 0], [-1, 0], [0, -1]]) for (const a of A) {
          const half = Math.abs(a) + W / 2; if (half >= rad - 0.1) continue; const ex = Math.sqrt(rad * rad - half * half) - 0.03; // (its outer corners on the ring)
          const rr = fv ? [cu + a - W / 2, fv > 0 ? cv - ex : cv + ex - dep, cu + a + W / 2, fv > 0 ? cv - ex + dep : cv + ex] : [fu > 0 ? cu - ex : cu + ex - dep, cv + a - W / 2, fu > 0 ? cu - ex + dep : cu + ex, cv + a + W / 2];
          if (e && Math.hypot((rr[0] + rr[2]) / 2 - e.u, (rr[1] + rr[3]) / 2 - e.v) < W / 2 + 0.75) continue;
          if ((D.y || 1) + D.h > this.headOver(lv, rr) + 0.005) continue; // (under the floor above: L-814)
          if (F.items.some(it => it.niche && ov(rr, it.r, -0.3))) continue;
          if (F.solid.some(it => (it.h || 0) >= (D.y || 1.4) - 0.1 && ov(rr, it.r, -0.02))) continue;
          const sps = this.spotsAll({ r: rr, face: [fu, fv], kind, w: W, d: dep, h: D.h });
          if (sps.some(sp => !sp.on && (Math.hypot(sp.u - cu, sp.v - cv) > rad - 0.2 || F.solid.some(it => ptIn([sp.u, sp.v], it.r, 0.12))))) continue;
          const it = this.put(kind, lv, room, rr, fu, fv, { drop: [], steal: [] }, { side: fv > 0 ? 'fundo' : fv < 0 ? 'frente' : fu > 0 ? 'esquerda' : 'direita', niche: 1, y: D.y || 1 }); if (it) return it;
        }
        return null;
      }
      for (const s of this.shuffle(['fundo', 'esquerda', 'direita', 'frente'])) {
        const across = s === 'fundo' || s === 'frente'; const edge = s === 'fundo' ? r[1] : s === 'frente' ? r[3] : s === 'esquerda' ? r[0] : r[2];
        const wl = this.walls.find(w => {
          if (w.lv !== lv || (!hung && (!w.outer || w.t < dep + 0.06))) return false; const hz = Math.abs(w.a[1] - w.b[1]) < 1e-6; if (hz !== across) return false;
          const c = across ? w.a[1] : w.a[0]; const out = s === 'fundo' || s === 'esquerda' ? -1 : 1; return Math.abs(c - (edge + out * w.t / 2)) < 0.04;
        });
        if (!wl) continue;
        const lo = (across ? r[0] : r[1]) + 0.15, hi = (across ? r[2] : r[3]) - 0.15 - W;
        for (let a0 = lo; a0 <= hi + 1e-6; a0 += 0.15) {
          const mid = a0 + W / 2;
          if (this.holes.some(h => { if (h.wall !== wl.id) return false; const p = this.ptOn(h.wall, h.at); return Math.abs((across ? p[0] : p[1]) - mid) < (h.w + W) / 2 + 0.2; })) continue;
          let rr, fu, fv;
          const ind = hung ? dep : 0, out = hung ? 0 : dep; // (into the wall, or out of it into the room)
          if (s === 'fundo') { rr = [a0, r[1] - out, a0 + W, r[1] + ind]; fu = 0; fv = 1; } else if (s === 'frente') { rr = [a0, r[3] - ind, a0 + W, r[3] + out]; fu = 0; fv = -1; }
          else if (s === 'esquerda') { rr = [r[0] - out, a0, r[0] + ind, a0 + W]; fu = 1; fv = 0; } else { rr = [r[2] - ind, a0, r[2] + out, a0 + W]; fu = -1; fv = 0; }
          if (hung && (D.y || 1) + D.h > this.headOver(lv, rr) + 0.005) continue; // (under the floor above: L-814)
          if (F.items.some(it => it.niche && ov(rr, it.r, -0.3))) continue;
          if (hung && F.solid.some(it => (it.h || 0) >= (D.y || 1.4) - 0.1 && ov(rr, it.r, -0.02))) continue;
          const sps = this.spotsAll({ r: rr, face: [fu, fv], kind, w: W, d: dep, h: D.h });
          if (sps.some(sp => !sp.on && (!ptIn([sp.u, sp.v], r, -0.1) || F.solid.some(it => ptIn([sp.u, sp.v], it.r, 0.12))))) continue;
          all.push({ rr, fu, fv, s, sc: this.rnd() });
        }
      }
      all.sort((a, b) => b.sc - a.sc);
      for (const c of all.slice(0, 10)) { const it = this.put(kind, lv, room, c.rr, c.fu, c.fv, { drop: [], steal: [] }, { side: c.s, niche: 1, y: D.y || 1 }); if (it) return it; }
      return null;
    },
    // a sleeping bench as long as the wall leaves (between the corners and the doors), one sleeper every 0.7 m
    bench(lv, room, s, o) {
      o = o || {}; const R = this.rooms[room]; const r = R.r; const D = ITEMS['banco-cama']; const d = o.d || D.d; const F = this.floorOf(lv);
      const along = s === 'fundo' || s === 'frente' ? [r[0], r[2]] : [r[1], r[3]];
      const free = []; let a = along[0];
      const zones = F.zones.concat(F.solid.map(it => it.r));
      const strip = s === 'fundo' ? [r[0], r[1], r[2], r[1] + d] : s === 'frente' ? [r[0], r[3] - d, r[2], r[3]] : s === 'esquerda' ? [r[0], r[1], r[0] + d, r[3]] : [r[2] - d, r[1], r[2], r[3]];
      const cuts = zones.filter(z => ov(z, strip)).map(z => (s === 'fundo' || s === 'frente' ? [z[0], z[2]] : [z[1], z[3]])).sort((p, q) => p[0] - q[0]);
      for (const [c0, c1] of cuts) { if (c0 > a) free.push([a, c0]); a = Math.max(a, c1); }
      if (along[1] > a) free.push([a, along[1]]);
      free.sort((p, q) => (q[1] - q[0]) - (p[1] - p[0]));
      for (const [f0, f1] of free) {
        const len = Math.floor((f1 - f0 - 0.02) / 0.7) * 0.7; if (len < 0.7 * (o.min || 2)) continue;
        const a0 = f0 + 0.01; let rr, fu, fv;
        if (s === 'fundo') { rr = [a0, r[1], a0 + len, r[1] + d]; fu = 0; fv = 1; } else if (s === 'frente') { rr = [a0, r[3] - d, a0 + len, r[3]]; fu = 0; fv = -1; }
        else if (s === 'esquerda') { rr = [r[0], a0, r[0] + d, a0 + len]; fu = 1; fv = 0; } else { rr = [r[2] - d, a0, r[2], a0 + len]; fu = -1; fv = 0; }
        const it = { r: rr, face: [fu, fv], kind: 'banco-cama', w: len, d, h: D.h };
        const f = this.fits(rr, lv, room, 'banco-cama', this.spotsAll(it), s, F); if (f) { const b = this.put('banco-cama', lv, room, rr, fu, fv, f, { side: s, places: Math.round(len / 0.7) }); if (b) return b; }
      }
      return null;
    },
    ovr(a, b) { return ov(a, b); },
    places() { let n = 0; for (const it of this.items) n += it.places !== undefined ? it.places : (ITEMS[it.kind].places || 0); return n; },
    shuffle(a) { const o = a.slice(); for (let i = o.length - 1; i > 0; i--) { const j = Math.floor(this.rnd() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return o; },
    // (what is put in for comfort, and may go if it closes the way: P.opt(() => P.place(...)))
    opt(fn) { this.optNext = true; try { return fn(); } finally { this.optNext = false; } },
    // ---- the kit of the tavern, for every recipe (F1, D-991; the manual: planos/interiores-3-kit.md) ----
    // the record's choices (D-722): what a recipe chooses of a building — the size of a thing, its side, where a piece stands — by
    // the building's own draws, the same in every attempt (never the plan's dice, which only move the pieces, nor any chance of the
    // world's): hashOf(k), the draw k of this building, [0, 1); choose(k, list), one of the list by it
    hashOf(k) { return idHash(this.b.id, k); },
    choose(k, list) { return list[Math.floor(this.hashOf(k) * list.length) % list.length]; },
    // the record's choices in one place (D-994; the molde, the tavern's tavAxes): axes(fn) asks the recipe's fn — what it chooses of
    // a building: the size of a thing, its side, the mirror — on the record alone (In.kitOn of the building, its lot, its record,
    // its people's ways, its type and the family laid, with the kit's draws and frame), never on the plan in the making: a choice
    // cannot read the attempt's dice nor what was laid (it throws: the recipe's error, said), and it is the same in every attempt,
    // in the shell and in the inside, and in a proof that asks it with no plan (In.axesOf). Kept on the plan: asked again, the same
    axes(fn) { const m = this._axes || (this._axes = new Map()); if (!m.has(fn)) m.set(fn, fn(In.kitOn(bare(this))) || null); return m.get(fn); },
    // the frame and its mirror (D-722): a layout written once — the door left of the middle, the fire on the left wall — laid on
    // the plan as it is, or mirrored across it (u → L − u): U(u), R(rectangle), F(fu) — the plan's of the frame's; v the same
    frame(flip) { const L = this.L; return { flip: flip ? 1 : 0, U: u => (flip ? r2(L - u) : r2(u)), R: r => (flip ? [r2(L - r[2]), r2(r[1]), r2(L - r[0]), r2(r[3])] : r.map(r2)), F: fu => (flip ? -fu : fu) }; },
    // a zone of storey lv kept clear of every piece (keepClear): o.aisle — a way: a seat may have the way onto it there, never a
    // piece, and a group counts it as a way, not as a wall (D-721) —; o.papel (who works there: «guarda», «escriba»), o.oficio (the
    // trade the repartidor gives the post), o.faz (what is done there): a post's zone, which goes into the plan (plan.zones) for the
    // posts to read (D-971, In.postos) — the recipe's other zones are its own measure while it lays out, and stay out of the plan
    zone(lv, r, o) {
      o = o || {}; let z;
      if (o.aisle) { r.aisle = 1; z = { lv, r, aisle: 1 }; } else z = postOf(o, { lv, r: r.slice() });
      this.zones.push(z); return z;
    },
    // the clearance raster of a room (D-721): In.CORR's, made of the pieces and the flights standing now (far: with the distances
    // up to 2 m — where the corridor runs best)
    clearance(lv, room, far) { return clearOf(this, lv, room, far); },
    // the corridor (D-721): a tree of ways a body o.w wide (1 m, never less) walks, from start — just inside the room's door — to
    // each of the targets ([{ why, pts }]: the points from which one uses a piece, the nearest of each reached within o.reach, 0.35
    // m), each way grown from the ones kept before — the cheapest, along the walls and the fixed pieces, never across the floor —;
    // o.trunk [u, v]: first a straight run from start toward that point (the hall's spine); o.K: the room's raster (P.clearance),
    // made now if not given. The ways kept as aisle zones (P.zone). → { ok, why (the first target no way reaches), K, path }
    aisle(lv, room, start, targets, o) {
      o = o || {}; if (!this.rooms[room]) return { ok: false, why: 'o cômodo', K: null, path: null };
      const K = o.K || clearOf(this, lv, room, true); const half = Math.max(1.0, o.w || 1.0) / 2, reach = o.reach || 0.35; const R = K.R;
      const path = new Uint8Array(K.nx * K.nz);
      if (o.trunk) {
        const [u1, v1] = o.trunk; const i0 = Math.floor((start[0] - R[0]) / CR), j0 = Math.floor((start[1] - R[1]) / CR);
        if (Math.abs(v1 - start[1]) >= Math.abs(u1 - start[0])) { const dj = v1 <= start[1] ? -1 : 1;
          for (let j = j0; j >= 0 && j < K.nz && i0 >= 0 && i0 < K.nx; j += dj) { const m = R[1] + (j + 0.5) * CR; if (dj < 0 ? m < v1 : m > v1) break; const k = j * K.nx + i0; if (K.C[k] < half - 1e-6) break; path[k] = 1; } }
        else { const di = u1 <= start[0] ? -1 : 1;
          for (let i = i0; i >= 0 && i < K.nx && j0 >= 0 && j0 < K.nz; i += di) { const m = R[0] + (i + 0.5) * CR; if (di < 0 ? m < u1 : m > u1) break; const k = j0 * K.nx + i; if (K.C[k] < half - 1e-6) break; path[k] = 1; } }
      }
      for (const tg of targets) {
        let got = null; for (const p of tg.pts) { const g = growK(K, path, start, p, reach, half); if (g.end >= 0 && (!got || g.cost < got.cost)) got = g; }
        if (!got) return { ok: false, why: tg.why, K, path };
        for (let k = got.end; k >= 0; k = got.from[k]) path[k] = 1;
      }
      bandK(this, K, path, half);
      return { ok: true, K, path };
    },
    // a fixed piece where the recipe's layout puts it (r, facing fu, fv, in the frame o.frame — the plan's if not said) or a little
    // along its wall where a door, a window or a way kept takes its place (o.steps: the tavern's, up to 1.2 m either way; o.fixed:
    // only where it is), or at its other places (o.alt: the rectangles of its reserve — L-1841 —, each tried the same way, in
    // order). → { it, r } (r: the frame's rectangle it stands at), or null
    atAlong(kind, lv, room, r, fu, fv, o) {
      o = o || {}; const V = o.frame || this.frame(0); const along = fu ? 1 : 0;
      for (const b0 of [r].concat(o.alt || [])) for (const d of o.steps || ALONG) {
        const q = (along ? [b0[0], b0[1] + d, b0[2], b0[3] + d] : [b0[0] + d, b0[1], b0[2] + d, b0[3]]).map(r2);
        const it = this.at(kind, lv, room, V.R(q), V.F(fu), fv, o.extra); if (it) return { it, r: q };
        if (o.fixed) break;
      }
      return null;
    },
    // (the places behind the seats of the pieces laid from the item n0 on, where one gets onto them)
    accessFrom(n0) { return accessOf(this, n0); },
    // the groups of a table and its seats (D-722): laid where a group fits snug against the walls, the fixed pieces and the groups
    // laid before it, its seats got onto from behind, and kept only where the way from o.start — on the room's raster o.K, the
    // corridor's — still reaches the fixed targets (o.fixed, [{ pts }]) for a body twice o.half wide (0.5) and every group laid for
    // one twice o.thalf wide (0.55: a metre and a tenth, T-1743). o.models: { name: { t: the table's kind, w, d, seats: [[kind,
    // du, dv, w, d]] } } — each seat a piece one sits on (rule 271: a model with another is refused), its middle (du, dv) off the
    // table's along its long side and across, facing it; o.pre: the groups laid before by measure ({ box, claim, pieces, acc, got });
    // o.cap: the seats at which it stops; o.step: the lattice of the middles tried (0.25 m; 0.125 in a fine round); o.papel,
    // o.oficio, o.faz: who sits there to work (a council, the scribes) — its groups go into the plan (plan.groups) for the posts to
    // read, D-971. The ties by the building's draws (P.hashOf), the attempts' dice only between equals. → the packer: pack(mix,
    // more, wt, fine, ban) lays a round — of the kinds in mix, the first the most of them (wt: how much a kind's place in it
    // weighs); more: over the groups laid; fine: on the lattice's eighth; ban: the first groups (tp|rot|u|v) not laid again —;
    // reset() takes back every group it laid; seats, groups and first (the first group of the last round) say how it stands; packG, the
    // same round in steps — a hall's thousands of middles judged were a quarter of a second in one go, D-1070 —, for a recipe made in steps
    groups(lv, room, o) {
      const P = this; o = o || {}; const K = o.K, start = o.start, fixed = o.fixed || [], pre = o.pre || [];
      // (the way the groups keep open is the corridor's: with no raster of the room or no start of the way, nothing laid — said)
      if (!P.rooms[room] || !K || !start) { P.errs.push('os grupos de mesa sem o cômodo, o quadriculado do corredor (o.K) ou o começo do caminho (o.start)'); return { pack() {}, *packG() {}, reset() {}, seats: 0, groups: [], first: null }; }
      const R = P.rooms[room].r;
      const half = o.half || 0.5, thalf = o.thalf || 0.55, cap = o.cap || Infinity; const G0 = Object.assign({}, GRP, o.measure || {}); const nr = G0.near, sg = G0.snug, fo = G0.falloff; // (the measures the hot loops read, once — as the tavern's own numbers were —, and the seats of a shape by a plain loop: read at each turn, the kit's packer cost the tavern 7 % of its plan time, T-2133)
      // (the models whose seats are pieces one sits on: the others refused, said — nobody seated in the air)
      const M = {}; for (const name of Object.keys(o.models || {})) { const T = o.models[name]; const bad = T.seats.filter(([k, , , w, d]) => !seatPiece(k, w, d)).map(q => q[0]);
        if (bad.length) { P.errs.push(`o grupo ${name}: ${[...new Set(bad)].join(', ')} não é peça de sentar (ninguém sentado no ar — D-722)`); continue; }
        M[name] = Object.assign({}, T, { places: T.seats.map(([k, , , w, d]) => ITEMS[k].spots({ w, d, h: ITEMS[k].h }).filter(s => s.use === 'sentar' && s.on).length) }); }
      let groups = [], seats = 0, first = null; const n00 = P.items.length; const drops0 = P.items.map(it => (it.drop ? it.drop.slice() : null)); const C00 = K.C.slice();
      const own = []; // (the groups of a post this packer recorded in the plan's list: taken back with them)
      // (a group's own rectangles in the plan's frame at a middle and a turn: the table, each seat with the way behind it)
      const shape = (tp, cu, cv, rot) => {
        const T = M[tp]; const tw = rot ? T.d : T.w, td = rot ? T.w : T.d; const tab = [cu - tw / 2, cv - td / 2, cu + tw / 2, cv + td / 2];
        const out = []; for (let qi = 0; qi < T.seats.length; qi++) { const [k, a, b, w, d] = T.seats[qi]; const su = rot ? cu + b : cu + a, sv = rot ? cv + a : cv + b; const along = Math.abs(b) > Math.abs(a) ? !rot : rot; // (a seat on a long side lies along it)
          const ww = along ? w : d, dd = along ? d : w; const r = [su - ww / 2, sv - dd / 2, su + ww / 2, sv + dd / 2];
          // (it faces the table: its front toward the table's middle)
          const fu = Math.abs(su - cu) > Math.abs(sv - cv) ? (su > cu ? -1 : 1) : 0, fv = fu ? 0 : (sv > cv ? -1 : 1);
          // (the ways onto it: behind it, and at its ends)
          const hw = (fu ? dd : ww) / 2, hd = (fu ? ww : dd) / 2; const at = e => [[su - fu * (hd + e), sv - fv * (hd + e)], [su + fv * (hw + e), sv + fu * (hw + e)], [su - fv * (hw + e), sv - fu * (hw + e)]];
          // (and where the middle of one a metre and a tenth wide stands to get onto it: 0.6 m off it — the floor its own seats leave)
          out.push({ k, r, fu, fv, acc: at(0.35), deep: at(0.6), n: T.places[qi] }); }
        // (none where the group's own table or seats leave no room for that middle)
        const own2 = [tab].concat(out.map(q => q.r)); const off = (p, q) => Math.hypot(Math.max(q[0] - p[0], 0, p[0] - q[2]), Math.max(q[1] - p[1], 0, p[1] - q[3]));
        for (const se of out) se.deep = se.deep.filter(p => own2.every(q => off(p, q) >= G0.deep - 1e-6));
        return { tab, seats: out };
      };
      const ov2 = (a, b, g) => a[0] < b[2] - (g || 0) && b[0] < a[2] - (g || 0) && a[1] < b[3] - (g || 0) && b[1] < a[3] - (g || 0);
      const inR = (a, g) => a[0] >= R[0] + (g || 0) - 1e-6 && a[1] >= R[1] + (g || 0) - 1e-6 && a[2] <= R[2] - (g || 0) + 1e-6 && a[3] <= R[3] - (g || 0) + 1e-6;
      const solids = () => { const F = P.floorOf(lv); return F.solid.map(it => it.r).concat(F.zones); };
      const seats0 = pre.reduce((s, g) => s + g.got, 0);
      const packG = function* (mix, more, wt, fine, ban) { let judged = 0;
        if (!more) { groups = pre.slice(); seats = seats0; } first = null;
        mix = mix.filter(tp => M[tp]);
        // (the candidates: every middle on the lattice — a quarter metre, a big hall's coarser where its groups have room, the last
        // round's finer —, either turn, each kind of the mix; the lattice's origin and the turn first by the building's draws: two
        // rooms alike in all else lay their groups otherwise, D-662)
        let cands = []; let ci = 0;
        const step = fine ? 0.125 : o.step || 0.25; const ou = P.choose(31, [0, step / 2]), ov0 = P.choose(37, [0, step / 2]), rot1 = P.choose(41, [0, 1]);
        const mg = G0.margin; for (const tp of mix) for (const rot of [rot1, 1 - rot1]) for (let cv = R[1] + mg + ov0; cv <= R[3] - mg + 1e-6; cv += step) for (let cu = R[0] + mg + ou; cu <= R[2] - mg + 1e-6; cu += step) cands.push({ tp, rot, cu: r2(cu), cv: r2(cv), h: P.hashOf(500 + ci++) + (rot === rot1 ? 0.5 : 0), w: mix.indexOf(tp), dead: ban && ban.has(`${tp}|${rot}|${r2(cu)}|${r2(cv)}`) ? 1 : 0 });
        let tries = 0;
        while (seats < cap && tries < 150) {
          // (what stands now: the solids, the corridor, the groups laid with the way behind their seats — each rectangle in the cells
          // of a metre it touches: a candidate asks only the ones within its reach, all its seats, the ways onto them and the snug's)
          yield; const S0 = solids(); const claims = groups.map(g => g.claim); const cell = new Map(); const seen = new Uint32Array(S0.length); let stamp = 0;
          S0.forEach((q, i) => { for (let a = Math.floor(q[0]); a <= Math.floor(q[2]); a++) for (let b = Math.floor(q[1]); b <= Math.floor(q[3]); b++) { const l = cell.get(a * 1024 + b); if (l) l.push(i); else cell.set(a * 1024 + b, [i]); } });
          const nearOf = (u, v) => { stamp++; const out = []; const a1 = Math.floor(u + nr), b0 = Math.floor(v - nr), b1 = Math.floor(v + nr); for (let a = Math.floor(u - nr); a <= a1; a++) for (let b = b0; b <= b1; b++) { const l = cell.get(a * 1024 + b); if (l) for (const i of l) if (seen[i] !== stamp) { seen[i] = stamp; out.push(S0[i]); } } return out; };
          let best = null; cands = cands.filter(c => !c.dead); // (the dead ones out: the round goes on over the few left)
          const reach1 = floodK(K, start, thalf); // (where the groups' way goes now: a group none of whose ways onto it it reaches never will)
          for (const c of cands) {
            if (c.dead) continue;
            // (judged before, nothing laid near it since — but a group laid far may have cut the way to it)
            if (c.ev) { if (!c.ev.ok.some(se => se.deep.some(p => reachK(K, reach1, p, 0.12) >= 0))) { c.dead = 1; continue; } if (!best || c.ev.sc > best.sc) best = c.ev; continue; }
            // (the table first — cheap —, the seats only where it stands)
            const T0 = M[c.tp], tw0 = c.rot ? T0.d : T0.w, td0 = c.rot ? T0.w : T0.d; const tab0 = [c.cu - tw0 / 2, c.cv - td0 / 2, c.cu + tw0 / 2, c.cv + td0 / 2];
            if (!inR(tab0) || claims.some(q => ov2(tab0, q))) { c.dead = 1; continue; }
            if (++judged % 64 === 0) yield; const S = nearOf(c.cu, c.cv); if (S.some(q => ov2(tab0, q, -0.02))) { c.dead = 1; continue; }
            const sp = c.sp || (c.sp = shape(c.tp, c.cu, c.cv, c.rot));
            // (its seats that fit: in the room, off every solid and the corridor, one of the ways onto them open — behind, or at a
            // side — at least two)
            const fr = G0.free; const freePt = p => p[0] > R[0] + fr && p[0] < R[2] - fr && p[1] > R[1] + fr && p[1] < R[3] - fr && !S.some(q => !q.aisle && p[0] > q[0] - fr && p[0] < q[2] + fr && p[1] > q[1] - fr && p[1] < q[3] + fr) && !groups.some(g => g.pieces.some(q => p[0] > q[0] - fr && p[0] < q[2] + fr && p[1] > q[1] - fr && p[1] < q[3] + fr)) && !(p[0] > sp.tab[0] - fr && p[0] < sp.tab[2] + fr && p[1] > sp.tab[1] - fr && p[1] < sp.tab[3] + fr);
            const ok = sp.seats.filter(se => inR(se.r) && !S.some(q => ov2(se.r, q, -0.02)) && !claims.some(q => ov2(se.r, q)) && se.acc.some(freePt));
            if (ok.length < 2 || !ok.some(se => se.deep.some(p => reachK(K, reach1, p, 0.12) >= 0))) { c.dead = 1; continue; } // (the floor only fills in a round — an undone group leaves it as it was —: never again)
            // (how snug: each side of its outline against a wall, the corridor, a fixed piece, or a group with a passage between —
            // 1.2 m: the way and the grid's margin; at 0.95 nearly every snug group shut a way, T-1743 —; the room filled from its
            // edges — the nearer a wall the better —, the floor left in one piece; the more seats the better, the mix's first kind first)
            const box = [Math.min(sp.tab[0], ...ok.map(q => q.r[0])), Math.min(sp.tab[1], ...ok.map(q => q.r[1])), Math.max(sp.tab[2], ...ok.map(q => q.r[2])), Math.max(sp.tab[3], ...ok.map(q => q.r[3]))];
            const cl = G0.claim; if (claims.some(q => ov2([box[0] - cl, box[1] - cl, box[2] + cl, box[3] + cl], q))) { c.dead = 1; continue; }
            // (a side against the corridor counts less than one against a wall, a piece or a group: the floor filled from the walls in)
            const sideGap = (k) => { let g = k === 0 ? box[0] - R[0] : k === 1 ? box[1] - R[1] : k === 2 ? R[2] - box[2] : R[3] - box[3]; let ga = Infinity;
              for (const q of S) { const across = k % 2 === 0 ? q[1] < box[3] && box[1] < q[3] : q[0] < box[2] && box[0] < q[2]; if (!across) continue; const d = k === 0 ? box[0] - q[2] : k === 1 ? box[1] - q[3] : k === 2 ? q[0] - box[2] : q[1] - box[3]; if (d > -0.05) { if (q.aisle) ga = Math.min(ga, Math.max(0, d)); else g = Math.min(g, Math.max(0, d)); } }
              for (const g0 of groups) { const q = g0.box; const across = k % 2 === 0 ? q[1] < box[3] && box[1] < q[3] : q[0] < box[2] && box[0] < q[2]; if (!across) continue; const d = k === 0 ? box[0] - q[2] : k === 1 ? box[1] - q[3] : k === 2 ? q[0] - box[2] : q[1] - box[3]; if (d > -0.05) g = Math.min(g, Math.abs(Math.max(0, d) - sg)); }
              return Math.max(Math.max(0, 1 - g / fo), 0.4 * Math.max(0, 1 - ga / fo)); };
            let snug = 0; for (let k = 0; k < 4; k++) snug += sideGap(k);
            const sc = ok.reduce((s, se) => s + se.n, 0) * 1.0 + snug * 0.9 - 0.5 * Math.min(box[0] - R[0], box[1] - R[1], R[2] - box[2], R[3] - box[3]) - c.w * wt + c.h * 0.3 + (P.attempt ? P.rnd() * 0.5 : 0);
            c.ev = { c, sp, ok, box, sc }; if (!best || sc > best.sc) best = c.ev;
          }
          if (!best) break; tries++;
          // (laid: the table, then each seat; kept with two seats at least and the ways still open to everything)
          const n0 = P.items.length; const drops = P.items.map(it => (it.drop ? it.drop.slice() : null)); const C0 = K.C.slice();
          const undo = () => { P.items.length = n0; P.items.forEach((it, q) => { it.drop = drops[q]; }); P._ver = (P._ver || 0) + 1; K.C.set(C0); };
          const T = M[best.c.tp]; const tab = best.sp.tab;
          // (the ways first, on the room's raster — cheap —: still as wide as they were to the fixed targets, and open to every group
          // laid and to this one; only then the pieces, by the engine)
          for (const q of [tab].concat(best.ok.map(se => se.r))) stampK(K, q);
          const from = floodK(K, start, half); let from1 = null;
          const reachAll = fixed.every(tg => tg.pts.some(p => reachK(K, from, p, 0.35) >= 0)) && (from1 = thalf === half ? from : floodK(K, start, thalf)) && groups.every(g => g.acc.some(p => reachK(K, from1, p, 0.35) >= 0)) && best.ok.some(se => se.acc.some(p => reachK(K, from1, p, 0.35) >= 0));
          // (a group that shuts a way: the same group a step beside it would too — never again in this round)
          if (!reachAll) { K.C.set(C0); for (const c2 of cands) if (c2.tp === best.c.tp && c2.rot === best.c.rot && Math.abs(c2.cu - best.c.cu) < 0.3 && Math.abs(c2.cv - best.c.cv) < 0.3) c2.dead = 1; continue; }
          const ti = P.at(T.t, lv, room, tab, best.c.rot ? 1 : 0, best.c.rot ? 0 : 1); if (!ti) { undo(); best.c.dead = 1; for (const c2 of cands) if (c2.rot === best.c.rot && Math.abs(c2.cu - best.c.cu) < 0.3 && Math.abs(c2.cv - best.c.cv) < 0.3) c2.dead = 1; continue; }
          const pieces = [tab]; let got = 0;
          for (const se of best.ok) { const it = P.at(se.k, lv, room, se.r, se.fu, se.fv); if (it) { got += P.spotsOf(it).filter(q => q.on && q.use === 'sentar').length; pieces.push(se.r); } }
          if (got < 2 || !accessOf(P, n0).some(p => reachK(K, from1, p, 0.35) >= 0)) { undo(); best.c.dead = 1; continue; }
          // (the stamp again with the pieces that stood: a seat that did not stand leaves its floor)
          if (pieces.length < best.ok.length + 1) { K.C.set(C0); for (const q of pieces) stampK(K, q); }
          // (its outline, and the room kept about it: no group laid within twice G0.claim of another)
          const bx = [Math.min(...pieces.map(q => q[0])), Math.min(...pieces.map(q => q[1])), Math.max(...pieces.map(q => q[2])), Math.max(...pieces.map(q => q[3]))];
          groups.push({ box: bx, claim: [bx[0] - G0.claim, bx[1] - G0.claim, bx[2] + G0.claim, bx[3] + G0.claim], pieces, acc: accessOf(P, n0) }); seats += got; best.c.dead = 1;
          if (postOf(o, {}).papel) { const g = postOf(o, { lv, room, model: best.c.tp, its: P.items.slice(n0), box: bx }); P.groupList.push(g); own.push(g); }
          if (!first) first = `${best.c.tp}|${best.c.rot}|${best.c.cu}|${best.c.cv}`;
          // (the candidates whose judgement the group changes — the ones within the reach they ask of the floor —, judged again)
          for (const c2 of cands) if (c2.ev && c2.cu > bx[0] - 3.2 && c2.cu < bx[2] + 3.2 && c2.cv > bx[1] - 3.2 && c2.cv < bx[3] + 3.2) c2.ev = null;
        }
      };
      // (every group it laid taken back: the pieces, the places they took, the raster as it was)
      const reset = () => { P.items.length = n00; P.items.forEach((it, q) => { it.drop = drops0[q]; }); P._ver = (P._ver || 0) + 1; K.C.set(C00); groups = pre.slice(); seats = seats0; first = null; for (const g of own.splice(0)) { const i = P.groupList.indexOf(g); if (i >= 0) P.groupList.splice(i, 1); } };
      const pack = (...a) => run(packG(...a));
      return { pack, packG, reset, get seats() { return seats; }, get groups() { return groups; }, get first() { return first; } };
    },
  };
  // (the kit's choices and frame on an object that is not a plan in the making — { b, L, rec, tr }: a proof asking a recipe's
  // choices with no plan made)
  In.kitOn = o => Object.assign({}, KIT, o);
  In.KIT = KIT; // (for a file of the engine that adds a tool to it: int-quadro.js)
  // (a recipe's choices of a building — its record, its lot — or of a bare record ({ b, L, rec, tr }), by the same reckoning its
  // plan asks them (P.axes): for the proofs, and for whoever counts a type's arrangements without making its plans — D-994)
  In.axesOf = (fn, o) => fn(In.kitOn(bare(o && o.ip && !o.rec ? { b: o, L: o.w * TILE, rec: o.ip, tr: TRAD[o.ip.c] || TRAD.classico || {}, T: TYPES[o.ip.t], famId: o.ip.f } : o))) || null;

  // ------------------------------ making a plan ------------------------------
  // the family's recipe, tried a few times with its own dice; a family that cannot be laid out gives way to the next one
  // the type allows (always the same way: the plan stays a function of the record)
  const cache = new Map();
  // (made as a generator: between two attempts whoever makes plans a little at a time — the line below — may stop. And within one: a big
  // building's recipe is a generator too, which stops between its rooms — a palace of twenty rooms was one step of a hundred
  // milliseconds, a frame lost as one came to it —, and its finishing stops between the grid, the checks and the walk: D-1070)
  const steps = r => (r && typeof r.next === 'function' ? r : null);
  function* makeG(b, rec, famId, probe, relax, from, lastResort) {
    const F = FAMS[famId]; let last = null, best = null; from = from || 0;
    if (F) for (let a = from; a < from + In.TRIES; a++) {
      if (a > from) yield;
      const P = Plan(b, rec, famId, a); if (relax) P.relax = 1; if (lastResort) P.last = 1;
      try { const g = steps(F.build(P)); if (g) yield* g; } catch (e) { P.errs.push('receita: ' + (e && e.message)); }
      let plan = yield* finishG(P);
      // (a plan that fails only on the way through: what was put in for comfort — the table, the bench, the wood — goes
      // first, the last one in first, until the way is open or nothing of comfort is left)
      while (!plan.ok && P.errs.length === 0 && P.items.some(it => it.opt)) {
        // (somebody has no floor to sleep on: a board hung by a house's picture gives none back, so what stands goes before it — L-2929i)
        const chao = plan.errs.length === 1 && / dormiriam de pé /.test(plan.errs[0]), pende = it => chao && it.casa && In.ITEMS[it.kind].mount === 'parede', de = P.items.some(it => it.opt && !pende(it)) ? it => it.opt && !pende(it) : it => it.opt;
        let k = -1; for (let q = P.items.length - 1; q >= 0; q--) if (de(P.items[q])) { k = q; break; }
        P.items.splice(k, 1); P.items.forEach((it, q) => { it.k = q; }); P._ver = (P._ver || 0) + 1;
        plan = yield* finishG(P);
      }
      // (a plan that fails on a storey already cut off with no piece in it — a flight's end with no floor to stand on, a room
      // with no way in —: it says so first, for the piece that found no place, or the room not reached, is not to blame — T-409)
      if (!plan.ok && P.phase !== 'casca') { const why = cutOf(P); if (why) plan.errs = [why].concat(plan.errs.filter(e => e !== why)); }
      if (In.trace) In.trace(a, plan); // (for the proofs: what each attempt came to)
      // (the last resort keeps the attempt that leaves the fewest on the floor: its places give the room of a bed to the fire)
      if (plan.ok && lastResort && plan.short) { if (!best || plan.short < best.short) best = plan; continue; }
      if (plan.ok) return plan;
      if (probe) { const fa = floorArea(plan); plan.maxArea = Math.max(fa, last ? last.maxArea || 0 : 0); }
      last = plan;
      if (P.phase === 'casca') { plan.shellFailed = 1; break; } // (the shell itself does not stand: it is the same in every attempt)
    }
    return best || last || { id: b.id, ok: false, errs: ['família desconhecida: ' + famId] };
  }
  // (what cuts a storey off as it stands with no piece in it, the first storey first — or null)
  const cutOf = P => { for (const l of P.levels) { const o = {}; if (P.walks(l.lv, true, o)) continue; if (o.end) return `${o.end.st ? 'o pé' : 'o topo'} da escada sem chão (piso ${l.lv})`; if (o.top) return `o topo da escada sem chão (piso ${l.lv})`; if (o.room) return `um cômodo sem passagem (piso ${l.lv})`; } return null; };
  const run = g => { for (;;) { const r = g.next(); if (r.done) return r.value; } };
  // (from: the attempts from that one on — the probe's second round is the plan's own, attempts 12 to 23: the number was not
  // passed on, and the probe laid the first twelve out twice, so the catalogue refused families the game itself lays out in
  // its second round — L-890)
  function make(b, rec, famId, probe, relax, from) { return run(makeG(b, rec, famId, probe, relax, from)); }
  // the shell alone of a family on a building (the recipe up to P.inside())
  function shellPlan(b, rec, f) {
    const F = FAMS[f]; if (!F) return null; const P = Plan(b, rec.f === f ? rec : Object.assign({}, rec, { f }), f, 0); P.shellOnly = 1;
    try { const g = steps(F.build(P)); if (g) run(g); } catch (e) { P.errs.push('receita: ' + (e && e.message)); }
    return P;
  }
  // the family a building is laid out in: the record's, unless its shell does not stand on this lot — then the next one the
  // catalogue offers there whose shell does. Decided by the shells alone (cheap), so what is drawn from afar and the whole
  // plan are always of one family; an inside that does not go in never changes it
  function famOf(b, rec) {
    const P0 = shellPlan(b, rec, rec.f); if (P0 && !P0.errs.length) return { f: rec.f, P: P0 }; // (the record's: nearly always)
    let first = P0 ? { f: rec.f, P: P0 } : null;
    const T = TYPES[rec.t]; const ok = In.familiesFor(rec).ok; const order = T && T.prefer ? T.prefer(rec, ok).concat(ok.filter(f => !T.prefer(rec, ok).includes(f))) : ok;
    for (const f of order) { if (f === rec.f) continue; const P = shellPlan(b, rec, f); if (!P) continue; if (!first) first = { f, P }; if (!P.errs.length) return { f, P, why: first.P.errs }; }
    return first || { f: rec.f, P: null };
  }
  In.famOf = (b, rec) => famOf(b, rec || b.ip).f;
  // the floor a household can sleep on: the closed rooms (the hot lands' open roof at half), less the flights' feet
  function floorArea(plan) {
    if (!plan.rooms) return 0; let a = 0;
    for (const m of plan.rooms) a += roomArea(m) * (m.open ? (plan.hot ? 0.5 : 0) : 1);
    for (const st of plan.stairs || []) if (st.kind !== 'degraus') a -= (st.r[2] - st.r[0]) * (st.r[3] - st.r[1]);
    return a;
  }
  // the least floor where a household sleeps: mats and beds packed head to the wall with one aisle (1.38 m² each sleeper),
  // and the fire, the way in and what keeps the house's things (2.5 m²) — less than this, no arrangement holds them
  In.floorNeed = housing => housing * 1.38 + 2.5;
  // (and the grammar's version — its type's, In.versionOf: D-990 —: a plan of an older grammar is another plan — what a save kept
  // by this key, the piece the body sat on, is no longer the piece of that number: D-196)
  const planKey = (b, rec) => b.id + ':' + rec.r + ':' + rec.f + ':' + b.type + ':' + rec.s + ':' + (rec.fx || []).length + ':g' + In.versionOf(rec.t);
  // (the key of a building's plan, as the cache keeps it: the same key, the same plan — for whoever keeps a plan of its own)
  In.keyOf = b => (b && b.ip && TYPES[b.ip.t] ? planKey(b, b.ip) : null);
  const keep = (id, key, p) => { p.key = key; cache.set(id, p); if (cache.size > In.CACHE) cache.delete(cache.keys().next().value); return p; }; // (a plan is a function of its record: made again when asked)
  In.plan = function (b) {
    if (!b || !b.ip || !TYPES[b.ip.t]) return null;
    const rec = b.ip; const key = planKey(b, rec);
    let p = cache.get(b.id); if (p && p.key === key) { cache.delete(b.id); cache.set(b.id, p); return p; }
    // (the one being made a little at a time: finished now)
    if (job && job.id === b.id && job.key === key) { p = run(job.g); job = null; return keep(b.id, key, p); }
    return keep(b.id, key, build(b, rec));
  };
  // ---- the shell alone (what the 3D draws of every building, near or far): the same, always, as the whole plan's — the shell
  // with its roof, annex and court, the storeys' floors, the holes in the shell's walls, the way in — at a small part of its
  // cost; kept by the record like the plan ----
  const shells = new Map(); In.SHELLS = 6000;
  In.shellOf = function (b) {
    if (!b || !b.ip || !TYPES[b.ip.t]) return null;
    const rec = b.ip; const key = planKey(b, rec);
    const c = shells.get(b.id); if (c && c.key === key) return c;
    const p = cache.get(b.id); let s;
    if (p && p.key === key) s = In.shellOfPlan(p);
    else { const fo = famOf(b, rec); s = fo.P ? shellOut(fo.P) : null; if (s) { s.fam = fo.f; if (b.type === 'ruin') s = ruinShell(s, b); } }
    if (!s) return null;
    s.key = key; shells.set(b.id, s); if (shells.size > In.SHELLS) shells.delete(shells.keys().next().value);
    return s;
  };
  // the shell part of a plan already made (for the proofs, and the shell of one in the cache)
  In.shellOfPlan = function (p) {
    if (!p || !p.shell) return null; const walls = [], holes = [];
    for (const w of p.walls) if (w.shell) walls.push(Object.assign({ id: w.id, lv: w.lv, a: w.a, b: w.b, t: w.t, h: w.h, kind: w.kind, mat: w.mat, outer: w.outer }, w.ring ? { ring: w.ring } : {}));
    for (const h of p.holes) { const w = p.walls[h.wall]; if (!w || !w.shell) continue; holes.push(Object.assign({ wall: h.wall, at: h.at, w: h.w, h: h.h, sill: h.sill, kind: h.kind, door: h.door }, h.arch ? { arch: 1 } : {})); }
    const steps = p.stairs.filter(st => st.kind === 'degraus').map(st => ({ id: st.id, kind: st.kind, lv0: st.lv0, lv1: st.lv1, r: st.r, dir: st.dir, w: st.w }));
    // (in shellOut's own order — the shell alone and this one compared as written —, the family last, as In.shellOf adds it)
    const out = { shell: p.shell, levels: p.levels.map(l => ({ lv: l.lv, y: l.y, h: l.h, kind: l.kind, slab: l.slab || 0 })), walls, holes, steps, entrance: p.entrance || null, entryLv: p.entryLv || 0 };
    if (p.tiers) out.tiers = p.tiers.map(t => { const o = Object.assign({}, t); delete o.room; return o; });
    if (p.yard) out.yard = p.yard;
    out.fam = p.shellFam || p.fam; return out;
  };
  // ---- plans asked for without stopping the frame (the 3D, the god's view): a plan is made in one go (from a few ms to a
  // tenth of a second in a tall block), so whoever draws asks with want(b) — the plan if it is made, else null and the
  // building goes in line — and once a frame lets pump(ms) make the ones in line within its share of the frame. When a
  // plan is made changes nothing of what it is: the same record, the same plan ----
  const line = []; const inLine = new Set(); let job = null; // (job: the plan being made a little at a time — its building, its record's key, where it stands)
  // (and, after a big plan — rows of seats, a lot of 24 m or more —, its table of places in a line of its own, made the same
  // way, after the plans: so the step and the body asking for a place there find it made, T-432)
  const tline = []; const inT = new Set();
  G.worldHooks.push(() => { line.length = 0; inLine.clear(); job = null; shells.clear(); tline.length = 0; inT.clear(); });
  const bigTable = p => !!(p && p.ok && p.grid && (p.tiers || (p.lot && p.lot.w >= 24)));
  In.ready = b => { if (!b || !b.ip || !TYPES[b.ip.t]) return false; const p = cache.get(b.id); return !!(p && p.key === planKey(b, b.ip)); };
  In.want = function (b) {
    if (!b || !b.ip || !TYPES[b.ip.t]) return null;
    if (In.ready(b)) return In.plan(b);
    if (!inLine.has(b.id)) { inLine.add(b.id); line.push(b.id); }
    return null;
  };
  const clock = () => (typeof performance !== 'undefined' && performance.now ? performance.now() : Date.now());
  // (a step is one attempt of one plan — a few ms, at worst tens: the line goes on the next frame where it stopped)
  In.pump = function (ms) {
    const t0 = clock(); let made = 0;
    for (;;) {
      if (!job) {
        let b = null; while (line.length && !b) { const id = line.shift(); inLine.delete(id); const c = G.S && G.S.buildings.get(id); if (c && c.ip && TYPES[c.ip.t] && !In.ready(c)) b = c; }
        if (b) job = { id: b.id, key: planKey(b, b.ip), g: buildG(b, b.ip) };
        else {
          while (tline.length && !b) { const id = tline.shift(); inT.delete(id); const c = G.S && G.S.buildings.get(id); if (c && c.ip && TYPES[c.ip.t] && In.ready(c) && !tableReady(c)) b = c; }
          if (!b) break;
          job = { id: b.id, key: planKey(b, b.ip), g: makeTableG(In.plan(b)), table: 1 };
        }
      }
      const r = job.g.next();
      if (r.done) {
        const b = G.S && G.S.buildings.get(job.id); const same = b && b.ip && planKey(b, b.ip) === job.key;
        if (job.table) { if (same && !tableReady(b)) keepTable(b.id, job.key, r.value); }
        else if (same) { keep(b.id, job.key, r.value); if (bigTable(r.value) && !inT.has(b.id)) { inT.add(b.id); tline.push(b.id); } }
        made++; job = null;
      }
      if (clock() - t0 >= (ms || 4)) break; // (one step at least each frame: the line always moves)
    }
    return made;
  };
  In.waiting = () => line.length;
  In.waitingTables = () => tline.length + (job && job.table ? 1 : 0); // (for the proofs)
  function* buildG(b, rec) {
    // (the family by its shell; when the inside does not go in on this lot, the same shell laid out for fewer sleepers than
    // the house holds — the ones left over sleep on the floor, and the plan says so —, never another shell)
    const fo = famOf(b, rec); const f = fo.f; const r1 = f === rec.f ? rec : Object.assign({}, rec, { f }); if (fo.P && (fo.P.L >= 24 || fo.P.levels.length > 3)) yield;
    let p = yield* makeG(b, r1, f); const stands = fo.P && !fo.P.errs.length;
    // (the shell stands and the inside did not go in: as many attempts again; then the other families the catalogue offers
    // there that raise the same shell — the same outside, another inside —; then the fewer sleepers)
    if (!p.ok && stands) { yield; const q = yield* makeG(b, r1, f, false, false, In.TRIES); if (q.ok) { q.errsOf = p.errs; p = q; } }
    if (!p.ok && stands) for (const g of In.familiesFor(rec).ok) {
      if (g === f || shellOfFam(g) !== shellOfFam(f)) continue;
      yield; const q = yield* makeG(b, Object.assign({}, rec, { f: g }), g); if (q.ok) { q.errsOf = p.errs; p = q; break; }
    }
    if (!p.ok && stands) { yield; const q = yield* makeG(b, r1, f, false, true); if (q.ok) { q.errsOf = p.errs; p = q; } }
    // (and when all of that failed for want of room for a piece the building must have — the recipe says so, P.lack: the
    // work's stations, a temple's altar, a house's fire, a cellar's hatch —, one round more as the last resort, where each
    // recipe has its last places: the stations up on the gallery or free in the hall, the altar nearer the image, the brazier
    // in another room, the hatch anywhere in the cellar's corner —, as the round before it laid out for fewer sleepers (a
    // house's fire taking the room of a bed: someone sleeps on the floor, said). A plan valid today never comes here, so it
    // stays the same — L-182, L-192, L-193, L-194)
    // (and a home that still does not hold its household, the same last round: nobody sleeps standing — D-082)
    if (!p.ok && stands && p._P && (p._P.lack || (G.BDEF[rec.t] || {}).housing)) { yield; const q = yield* makeG(b, r1, f, false, true, 0, true); if (q.ok) { q.errsOf = p.errs; p = q; } }
    p.shellFam = f;
    if (p.fam !== rec.f) { p.fell = rec.f; if (!p.errsOf) p.errsOf = fo.why || []; }
    if (b.type === 'ruin') p = ruinOf(p, b);
    else if (rec.ab) p = leftOf(p, b);
    return p;
  }
  function build(b, rec) { return run(buildG(b, rec)); }
  In.make = (b, rec) => build(b, rec); // (for the proofs: a plan from a record given by hand, outside the cache)
  In.makeSteps = (b, rec) => buildG(b, rec); // (for the proofs: the same, step by step, as the pump makes it)
  In.steps1 = steps; // (for the recipes that call another's: the steps of what it gave, or null — D-1070)
  In.makeFam = (b, rec, f, relax) => make(b, Object.assign({}, rec, { f }), f, false, !!relax); // (for the proofs: that family only, no fallback — or its last resort, laid out for fewer)

  // ------------------------------ from the canonical plan to the lot (metres from its corner) ------------------------------
  // the shell of a plan as the lot has it: the shell (with its roof, annex and court), the storeys' floors, the holes in the
  // walls the shell raised (the outside walls; in a block, the court's too), the way in — what the shell alone gives, and
  // what the whole plan has, from this one function
  function shellOut(P) {
    const s = P.rec.s, L = P.L; const loc = (u, v) => toLoc(s, L, u, v).map(r2); const R = r => rectLoc(s, L, r).map(r2);
    const sh = P.shell; if (!sh) return null; let shell;
    if (sh.kind === 'round') { const c = loc(sh.cu, sh.cv); shell = { kind: 'round', cx: c[0], cz: c[1], r: r2(sh.rad), t: sh.t, mat: sh.mat, eave: r2(sh.eave), base: sh.base, floors: sh.floors, roof: P.roof ? Object.assign({}, P.roof) : null }; }
    else if (sh.kind === 'aberta') { const r = R(sh.r); shell = { kind: 'aberta', x: r2((r[0] + r[2]) / 2), z: r2((r[1] + r[3]) / 2), sx: r2(r[2] - r[0]), sz: r2(r[3] - r[1]), r, t: 0, mat: sh.mat, eave: r2(sh.eave), base: sh.base, floors: 1, roof: P.roof ? Object.assign({}, P.roof, { along: P.roof.along ? (dirLoc(s, P.roof.along === 'u' ? 1 : 0, P.roof.along === 'v' ? 1 : 0)[0] ? 'x' : 'z') : null }) : null }; }
    else { const r = R(sh.r); shell = { kind: 'rect', x: r2((r[0] + r[2]) / 2), z: r2((r[1] + r[3]) / 2), sx: r2(r[2] - r[0]), sz: r2(r[3] - r[1]), r, t: sh.t, mat: sh.mat, eave: r2(sh.eave), base: sh.base, floors: sh.floors, roof: P.roof ? Object.assign({}, P.roof, { along: P.roof.along ? (dirLoc(s, P.roof.along === 'u' ? 1 : 0, P.roof.along === 'v' ? 1 : 0)[0] ? 'x' : 'z') : null }, P.roof.room ? { room: Object.assign({}, P.roof.room, { r: R(P.roof.room.r) }) } : {}) : null }; }
    shell.annex = P.annex.map(a => Object.assign({}, a, { r: R(a.r) }));
    // (a solid base — shell.base 'macica' —: how high its top is, the floor of the ground storey; and the steps of a stepped one,
    // each a rectangle and its top over the ground: the crepidoma, the tiers of a pyramid — B4)
    if (sh.baseH) shell.baseH = r2(sh.baseH);
    if (sh.baseSteps) shell.baseSteps = sh.baseSteps.map(q => ({ r: R(q.r), h: r2(q.h) }));
    if (sh.court) { shell.court = R(sh.court); if (shell.roof) shell.roof = Object.assign({}, shell.roof, { court: R(sh.court) }); } // (a block: the court open to the sky in the middle)
    // (a yard before the roofed part — the pottery's, the tavern's (B2d) —: its fence's outer faces on the lot, how high it is)
    if (P.yard) shell.yard = { r: R(P.yard.r), h: r2(P.yard.h), lv: P.yard.lv || 0 };
    const levels = P.levels.map(l => ({ lv: l.lv, y: r2(l.y), h: r2(l.h), kind: l.kind, slab: l.slab || 0 }));
    // (the walls the shell raised — the outside ones of every storey, the annex's, the terrace's parapet and its room's; in a
    // block, all of its outside — with the plan's own ids, and what opens in them)
    const walls = [], holes = [];
    for (const w of P.walls) if (w.shell) walls.push(Object.assign({ id: w.id, lv: w.lv, a: loc(w.a[0], w.a[1]), b: loc(w.b[0], w.b[1]), t: w.t, h: r2(w.h), kind: w.kind, mat: w.mat, outer: w.outer }, w.ring ? { ring: ringLoc(s, L, w.ring) } : {}));
    for (const h of P.holes) { const w = P.walls[h.wall]; if (!w || !w.shell) continue; holes.push(Object.assign({ wall: h.wall, at: r2(h.at), w: r2(h.w), h: r2(h.h), sill: r2(h.sill), kind: h.kind, door: h.door }, h.arch ? { arch: 1 } : {})); }
    let entrance = null; if (P.entrance) { const e = P.entrance; const p = loc(e.u, e.v); entrance = { door: e.door, side: s, x: p[0], z: p[1], w: e.w, lv: e.lv, out: loc(e.u, L + 1.6) }; }
    // (the steps from the ground the shell has: up to the porch on stilts, down into a sunken floor)
    const steps = P.stairs.filter(st => st.kind === 'degraus').map(st => ({ id: st.id, kind: st.kind, lv0: st.lv0, lv1: st.lv1, r: R(st.r), dir: dirLoc(s, st.dir[0], st.dir[1]), w: r2(st.w) }));
    const out = { shell, levels, walls, holes, steps, entrance, entryLv: P.entryLv || 0 };
    if (P.tierList.length) out.tiers = tiersOut(P, false); // (the rows of seats: seen from afar, over an arena open to the sky)
    const yard = yardOut(P); if (yard.length) out.yard = yard;
    return out;
  }
  // the pieces that stand in a yard open to the sky (B2d): laid from the shell on (P.at with { yard: 1 }, before P.inside()),
  // so the god's view and the 3D from afar draw the kiln, the drying racks, the tables outside where the body and the people
  // use them — { id (the plan's own piece), kind, r (the lot's metres), h, rot (the way its front faces: the plan's ry), fire }
  function yardOut(P) {
    const s = P.rec.s, L = P.L; const out = [];
    for (const it of P.items) {
      if (!it.yard) continue; const f = dirLoc(s, it.face[0], it.face[1]);
      const o = { id: P.b.id + ':' + it.k, kind: it.kind, r: rectLoc(s, L, it.r).map(r2), h: r2(it.h), rot: r2(Math.atan2(f[0], f[1])) }; if (ITEMS[it.kind].fire) o.fire = 1; out.push(o);
    }
    return out;
  }
  // a flight's slope and its class (D-086), from what it climbs over its length — steps from the ground outside (lv0 -1) from
  // the ground, at 0: up to a house on stilts, down into a sunken floor —: 'degraus' to 45°, walked; 'escada' to 50°, walked;
  // 'ingreme' to 70°, climbed facing it, a hand on the steps (the miller's stair of a house); 'mao' beyond, a ladder
  const CLS = In.STAIR_CLS = [[45, 'degraus'], [50, 'escada'], [70, 'ingreme'], [91, 'mao']];
  function slopeOf(P, st) {
    // (the steps from outside start on the ground, at 0 — their lv0 -1 is the street, not a cellar; any other flight between two
    // storeys of the plan, a cellar's -1 among them)
    const yOf = lv => (lv === -1 && st.kind === 'degraus' ? 0 : (P.levels.find(l => l.lv === lv) || { y: 0 }).y);
    const len = st.volta ? 2 * st.volta.run : st.dir[0] ? st.r[2] - st.r[0] : st.r[3] - st.r[1]; const rise = Math.abs(yOf(st.lv1) - yOf(st.lv0));
    const a = Math.atan2(rise, Math.max(0.01, len)) * 180 / Math.PI; return { slope: Math.round(a * 10) / 10, cls: CLS.find(c => a <= c[0])[1], rise: r2(rise) };
  }
  In.slopeOf = slopeOf;
  // ---- the turning stair (P.volta, D-1494): its two lanes, its landing, and the way the feet take, [u, v, how far up it is there: 0 to 1] ----
  function voltaOf(s, mao) {
    const [du, dv] = s.dir, r = s.r, h = mao < 0 ? -1 : 1; const pu = -dv * h, pv = du * h; // (across, from the first lane to the second)
    const W = du ? r[3] - r[1] : r[2] - r[0], L = du ? r[2] - r[0] : r[3] - r[1], w = W / 2, run = L - w;
    const cu = (r[0] + r[2]) / 2, cv = (r[1] + r[3]) / 2; const at = (t, a) => [cu + du * (t - L / 2) + pu * a, cv + dv * (t - L / 2) + pv * a]; // (t along from the near edge, a across from the middle)
    const box = (t0, t1, a0, a1) => { const p = at(t0, a0), q = at(t1, a1); return [Math.min(p[0], q[0]), Math.min(p[1], q[1]), Math.max(p[0], q[0]), Math.max(p[1], q[1])]; };
    const a = w / 2; s.volta = { run, dt: [-du, -dv], l1: box(0, run, -w, 0), pat: box(run, L, -w, w), l2: box(0, run, 0, w), via: [at(0, -a).concat(0), at(run, -a).concat(0.5), at(run + w / 2, -a).concat(0.5), at(run + w / 2, a).concat(0.5), at(run, a).concat(0.5), at(0, a).concat(1)] };
    s.w = w; s.foot = at(-0.4, -a); s.top = at(-0.35, a); return s;
  }
  // (how far up a turning stair a point of its box is, 0 to 1: along the first lane, the landing, back along the second)
  function naVolta(s, x, z) {
    const V = s.volta, [du, dv] = s.dir; const e = 1e-6; const t = r => G.clamp((du ? (du > 0 ? x - r[0] : r[2] - x) : dv > 0 ? z - r[1] : r[3] - z) / V.run, 0, 1);
    return ptIn([x, z], V.pat, e) ? 0.5 : ptIn([x, z], V.l2, 0) ? 1 - t(V.l2) / 2 : t(V.l1) / 2;
  }
  // (a flight as its ends are taken: the lane its foot is on and the climb there; the lane it comes out of, and the way out — the whole
  // flight, one way, but in a turning stair)
  In.peDe = s => ({ r: s.volta ? s.volta.l1 : s.r, dir: s.dir });
  In.topoDe = s => ({ r: s.volta ? s.volta.l2 : s.r, dir: s.volta ? s.volta.dt : s.dir });
  // the points between the two ends of a flight that turns, from the end on the storey lv: [[x, z, the metres over the plan's ground], …] — none
  // for a straight one. For the drawing and the body: who climbs it goes round by its landing
  In.viaOf = function (p, s, lv) {
    if (!s || !s.volta) return []; const y = l => (p.levels.find(q => q.lv === l) || { y: 0 }).y; const y0 = y(s.lv0), y1 = y(s.lv1);
    const V = s.volta.via.map(q => [q[0], q[1], y0 + (y1 - y0) * q[2]]); return lv === s.lv1 ? V.reverse() : V;
  };
  // (a ruin's shell, as ruinOf makes a ruin of the plan: the ground storey, no roof, nothing open in walls broken low)
  const ruinWall = (b, w) => Object.assign({}, w, { h: r2(0.15 + G.hash(Math.imul(b.id, 31) + w.id) * 0.3), kind: 'ruina' });
  const ruinShell = (s, b) => Object.assign({}, s, { shell: Object.assign({}, s.shell, { roof: null, eave: 0.45, floors: 1 }), levels: s.levels.filter(l => l.lv === s.entryLv), walls: s.walls.filter(w => w.lv === s.entryLv).map(w => ruinWall(b, w)), holes: [], steps: [], yard: undefined });
  // (in steps where the building is big — a lot of 24 m or more, a tall block —: the same plan, in as many steps as it asks)
  function* finishG(P) {
    const big = P.L >= 24 || P.levels.length > 3;
    const s = P.rec.s, L = P.L; const loc = (u, v) => toLoc(s, L, u, v).map(r2); const R = r => rectLoc(s, L, r).map(r2);
    const plan = { id: P.b.id, hot: P.rec.cl === 'q' ? 1 : 0, ver: P.rec.r + '.' + P.rec.t, type: P.rec.t, use: P.rec.u, fam: P.famId, famName: P.fam ? P.fam.name : P.famId, style: P.rec.c, side: s, lot: { w: L, d: L }, errs: P.errs.slice(), notes: P.notes };
    if (!P.shell) { plan.ok = false; plan.errs.push('sem casca'); return plan; }
    P.bindDoors();
    const so = shellOut(P);
    // (the inside may not change the shell: what it was when the inside began, it still is — or the plan is refused)
    if (P.shellPrint && JSON.stringify(so) !== P.shellPrint) plan.errs.push('o interior mexeu na casca');
    plan.shell = so.shell; if (so.yard) plan.yard = so.yard;
    // (a storey whose floor is more than its rectangle — the gallery of the hospedaria round its hall, D-720 —: each of its
    // rectangles, areas; the walk's floor is its rooms', and the 3D lays the floor over each)
    plan.levels = so.levels.map((l, i) => Object.assign({}, l, { area: R(P.levels[i].area) }, P.levels[i].areas ? { areas: P.levels[i].areas.map(R) } : {}));
    plan.walls = P.walls.map(w => Object.assign({ id: w.id, lv: w.lv, a: loc(w.a[0], w.a[1]), b: loc(w.b[0], w.b[1]), t: w.t, h: r2(w.h), outer: w.outer, kind: w.kind, mat: w.mat, shell: w.shell ? 1 : 0 }, w.ring ? { ring: ringLoc(s, L, w.ring) } : {}));
    plan.holes = P.holes.map(h => Object.assign({ wall: h.wall, at: r2(h.at), w: r2(h.w), h: r2(h.h), sill: r2(h.sill), kind: h.kind, door: h.door }, h.arch ? { arch: 1 } : {}));
    plan.doors = P.doors.map(d => Object.assign({ id: d.id, wall: d.wall, at: r2(d.at), w: r2(d.w), h: r2(d.h), sill: r2(d.sill || 0), hinge: d.hinge, into: d.into, outer: d.outer, rooms: d.rooms.slice(), kind: d.kind }, d.arch ? { arch: 1 } : {}, d.chave ? { chave: d.chave } : {})); // (chave: the door that has a key of its own — a palace's treasury, D-1083)
    plan.rooms = P.rooms.map(m => {
      const r = R(m.r); const o = { id: m.id, lv: m.lv, fn: m.fn, r, poly: [[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]], open: m.open };
      // (a round room: its circle, and its outline as sixteen points)
      if (m.circ) { const c = loc(m.circ[0], m.circ[1]); o.circ = [c[0], c[1], r2(m.circ[2])]; o.poly = []; const ring = (rad, back) => { for (let q = 0; q <= 16; q++) { const a = (back ? 16 - q : q) / 16 * Math.PI * 2; o.poly.push([r2(c[0] + Math.cos(a) * rad), r2(c[1] + Math.sin(a) * rad)]); } };
        // (a ring: its outline round the outside and back round the inside — one outline with the arena left out of it)
        if (m.circ[3] > 0) { o.circ.push(r2(m.circ[3])); ring(m.circ[2], 0); ring(m.circ[3], 1); } else for (let q = 0; q < 16; q++) { const a = q / 16 * Math.PI * 2; o.poly.push([r2(c[0] + Math.cos(a) * m.circ[2]), r2(c[1] + Math.sin(a) * m.circ[2])]); } }
      return o;
    });
    plan.stairs = P.stairs.map(st => Object.assign({ id: st.id, kind: st.kind, lv0: st.lv0, lv1: st.lv1, r: R(st.r), a: loc(st.foot[0], st.foot[1]), b: loc(st.top[0], st.top[1]), dir: dirLoc(s, st.dir[0], st.dir[1]), w: r2(st.w), hole: st.hole ? R(st.hole) : null, larga: st.larga || 0 }, st.treads ? { treads: st.treads.map(q => ({ r: R(q.r), y: r2(q.y) })) } : {}, st.volta ? { volta: { run: r2(st.volta.run), dt: dirLoc(s, st.volta.dt[0], st.volta.dt[1]), l1: R(st.volta.l1), pat: R(st.volta.pat), l2: R(st.volta.l2), via: st.volta.via.map(q => { const c = loc(q[0], q[1]); return [r2(c[0]), r2(c[1]), q[2]]; }) } } : {}, slopeOf(P, st)));
    plan.items = P.items.map(it => {
      const r = R(it.r); const f = dirLoc(s, it.face[0], it.face[1]); const D = ITEMS[it.kind];
      const o = { id: P.b.id + ':' + it.k, k: it.k, kind: it.kind, name: D.name, room: it.room, lv: it.lv, x: r2((r[0] + r[2]) / 2), z: r2((r[1] + r[3]) / 2), y: r2(it.y || 0), ry: r2(Math.atan2(f[0], f[1])), w: r2(it.w), d: r2(it.d), h: r2(it.h), r, solid: D.low || D.piso || flat(it) ? 0 : 1, low: D.low && !flat(it) ? 1 : 0, places: it.places !== undefined ? it.places : (D.places || 0), job: D.job ? 1 : 0, fire: D.fire ? 1 : 0, niche: it.niche ? 1 : 0 };
      if (D.store) o.store = Object.assign({}, D.store, { cap: it.cap || D.store.cap });
      if (it.parts) { o.parts = it.parts.map(R); if (it.hand) o.hand = it.hand; } // (its solid, where it is not its whole rectangle: the L's arms, and which hand it is — the grid's, the body's, the P2's)
      if (it.noite) o.noite = 1; if (it.mole) o.mole = 1; // (flat on the floor: In.flat)
      if (it.abre) o.abre = r2(it.abre); if (it.banco) o.de = P.b.id + ':' + it.banco.k; // (a bench by night: how far the board drawn up to it reaches, and that board, of which bench it is)
      if (it.yard) o.yard = 1; // (one of the yard's, laid with the shell)
      if (D.piso) o.piso = 1; // (walked over: a dais — its steps are plan.estrados)
      if (it.sobre) o.sobre = 1; // (standing on one: its y the dais's top, who sits on it that much higher)
      if (it.form) o.form = 1; // (one the type's form draws — the god and the 3D —, the plan only using it: D-093)
      postOf(it, o); // (a piece of a post — the anvil, the scribe's table — with who works at it, where the recipe says: D-971)
      o.spots = P.spotsOf(it).map(sp => { const p = loc(sp.u, sp.v); const fd = dirLoc(s, sp.f[0], sp.f[1]); return { use: sp.use, on: sp.on, x: p[0], z: p[1], ry: r2(Math.atan2(fd[0], fd[1])), y: r2(it.y || 0) + (sp.on ? r2(D.h) : 0) }; });
      return o;
    });
    if (so.entrance) plan.entrance = so.entrance;
    // (a composed house, D-1493: whose picture it is, how it goes up, whether in a mirror; its hero, its sign, its people's wall and every
    // piece by its name in the picture — postos: the numbers of the pieces —, the side its street door's leaf hangs on — folha —, what of its
    // recipe the room did not hold — falta: the names —, the corner its mats are rolled up in, and what of the day the mats of the night lie over —
    // cobre: the mat one eats at, whose dishes nobody sleeps on —; fundo: the wall over against the door, the picture's own — the strip along it, the way it looks, from what height to what: nothing the house is
    // decorated with hangs there, L-2929f)
    if (P.quadroFeito) { const q = P.quadroFeito, k = it => (it && P.items.includes(it) ? P.b.id + ':' + it.k : null); plan.quadro = { povo: q.povo, subida: q.subida, nivel: q.nivel, espelho: q.espelho, room: q.room, lv: q.lv, heroi: k(q.postos.heroi), sinal: k(q.sinal), parede: k(q.parede), postos: Object.fromEntries(Object.entries(q.postos).map(([n, it]) => [n, k(it)])), folha: q.folha, falta: q.falta, aperto: q.aperto ? 1 : 0, fundo: q.fundo ? { r: R(q.fundo.r), face: dirLoc(s, q.fundo.face[0], q.fundo.face[1]), y: q.fundo.y, y1: q.fundo.y1 } : null, rolos: q.rolos ? { r: R(q.rolos.r), face: dirLoc(s, q.rolos.face[0], q.rolos.face[1]) } : null, cobre: P.items.filter(m => m.mole && P.items.some(n => n.noite && n.lv === m.lv && ov(n.r, m.r))).map(k) }; }
    plan.entryLv = so.entryLv;
    plan.cap = { places: P.places(), jobs: plan.items.filter(i => i.job).length, store: plan.items.reduce((n, i) => n + (i.store && i.store.dep === 'povo' ? i.store.cap : 0), 0), seats: plan.items.filter(i => i.spots.some(q => q.use === 'sentar' || q.use === 'comer')).length };
    plan.head = P.headAt ? P.headAt : null; void plan.head; delete plan.head;
    // (the rooms with no ceiling, open to the rafters of their wing: the room, the wing's roof in the lot's frame — In.wingUnder)
    if (P.abertos) plan.abertos = P.abertos.map(q => ({ room: q.room, r: R(q.r), ao: (q.ao === 'u') === (s === 'S' || s === 'N') ? 'x' : 'z', y0: r2(q.y0), h: r2(q.h) }));
    // (the openings to the sky over a hall's hearth, D-1245: the room, the opening in the lot's frame, its lower rim, its sill and the
    // underside of the cap over it — over the plinth, as the levels' y —, and how far the cap reaches out of the opening)
    if (P.lanternas) plan.lanternas = P.lanternas.map(q => ({ room: q.room, r: R(q.r), y: r2(q.y), y1: r2(q.y1), yc: r2(q.yc), aba: q.aba }));
    // (what a hall is on a night of feast, D-1084: the tables and the benches set up then, where each sits, the ways left free among them and
    // where the boards are kept on every other day; the hall's pieces that stand elsewhere that night, from where to where — data only: the pieces are not of the plan, which stands as if there were no feast)
    if (P.festa) { const F = P.festa, peca = q => { const r = R(q.r), f = dirLoc(s, q.f[0], q.f[1]); return { kind: q.kind, lv: F.lv, room: F.room, x: r2((r[0] + r[2]) / 2), z: r2((r[1] + r[3]) / 2), ry: r2(Math.atan2(f[0], f[1])), w: q.w, d: q.d, h: q.h, r }; };
      plan.festa = { room: F.room, lv: F.lv, caminhos: F.caminhos.map(R), pecas: F.pecas.map(peca), guardadas: F.guardadas.map(peca), mudadas: F.mudadas.map(q => Object.assign(peca(q), { de: R(q.de) })), lugares: F.lugares.map(q => { const c = loc(q.u, q.v), f = dirLoc(s, q.f[0], q.f[1]); return postOf(q, { x: c[0], z: c[1], ry: r2(Math.atan2(f[0], f[1])), use: q.use, peca: q.peca }); }), postos: F.postos.map(q => { const c = loc(q.u, q.v), f = dirLoc(s, q.f[0], q.f[1]); return postOf(q, { x: c[0], z: c[1], ry: r2(Math.atan2(f[0], f[1])), use: q.use }); }) }; }
    plan.roofGeo = P.roofGeo || null; // (canonical: what the loft's headroom is measured under)
    if (P.tierList.length) { plan.tiers = tiersOut(P, true); plan.cap.watch = 0; } // (the rows of seats: B4 — the places to watch, counted below)
    // (the places with no piece: their points and the way one faces turned to the lot — fitted to the body by the validator)
    if (P.markList.length) plan.marks = P.markList.map(M => postOf(M, { id: M.id, lv: M.lv, room: M.room, use: M.use, st: M.st, pts: M.pts.map(q => { const c = loc(q[0], q[1]); const f = dirLoc(s, Math.sin(q[2] || 0), Math.cos(q[2] || 0)); return { x: c[0], z: c[1], ry: r2(Math.atan2(f[0], f[1])) }; }) }));
    // (the places of a post — the zones and the groups of a table the recipe gave who works there, papel —, as the lot has them: for
    // the posts to read, D-971; a plan with none has none, as before)
    const zp = P.zones.filter(z => z.papel); if (zp.length) plan.zones = zp.map((z, id) => { const cu = (z.r[0] + z.r[2]) / 2, cv = (z.r[1] + z.r[3]) / 2; const m = P.rooms.find(q => q.lv === z.lv && inRoomPt(q, cu, cv)); return postOf(z, { id, lv: z.lv, room: m ? m.id : -1, r: R(z.r) }); });
    const gp = P.groupList.filter(g => g.papel); if (gp.length) plan.groups = gp.map((g, id) => postOf(g, { id, lv: g.lv, room: g.room, model: g.model, items: g.its.filter(it => P.items.includes(it)).map(it => P.b.id + ':' + it.k), r: R(g.box) }));
    plan._P = P; // (the canonical builder kept for the grid's headroom; not part of the contract)
    if (P._pisa) { const E = P.items.filter(it => ITEMS[it.kind].piso).flatMap(it => bandsOf(it).map(q => ({ lv: it.lv, r: R(q.r), y: r2(q.y) }))); if (E.length) plan.estrados = E; } // (the steps and the tops of the pieces walked over: In.hAt)
    if (big) yield; gridOf(plan, P); if (big) yield;
    yield* validateG(plan, big);
    // (the floor under each place where one stands at a piece, on a dais: In.rootY)
    if (plan.estrados) for (const it of plan.items) for (const sp of it.spots) if (!sp.on) { const y = r2(hAt(plan, it.lv, sp.x, sp.z)); if (y) sp.fy = y; if (it.sobre) sp.y = y; }
    plan.sig = signature(plan);
    Object.defineProperty(plan, '_P', { enumerable: false, value: P }); // (out of any JSON)
    return plan;
  }

  // ------------------------------ the inner grid (for the body, the people and the proofs) ------------------------------
  // one byte per 25 cm cell per storey: 0 outside · 1 floor · 2 wall · 3 solid furniture · 4 low furniture (lie or sit on it)
  // · 5 stair · 6 door or opening · 7 void (no floor here: one would fall) · 8 roof too low to stand · 9 a trapdoor over a
  // ladder (shut, it is floor: one walks over it; one opens it to go down)
  const C = In.CELL = { OUT: 0, FLOOR: 1, WALL: 2, SOLID: 3, LOW: 4, STAIR: 5, DOOR: 6, VOID: 7, LOWROOF: 8, HATCH: 9 };
  // (a grand stair — an 'escada' of 1.2 m or more with a hole on the storey it comes up to: the palace's, the Colosseum's —
  // has no lid: its well is open, a rail round it (the 3D's), so on that storey the hole is void, never a trapdoor one walks
  // over — the world walks round it, and a piece of furniture beside it may not close the way past it: L-562)
  const grandWell = In.grandWell = s => !!s.hole && s.kind === 'escada' && ((s.w || 0) >= 1.2 - 1e-6 || !!s.volta); // (and the well of a turning stair: D-1494)
  // ---- the rows of seats (P.tiers): the storey's height over its floor where they are, the places to watch from on them ----
  const TAU = Math.PI * 2;
  const angIn = (th, a0, a1) => { const span = ((a1 - a0) % TAU + TAU) % TAU || TAU; return ((th - a0) % TAU + TAU) % TAU <= span + 1e-9; };
  const angGap = (a, b) => { const d = ((a - b) % TAU + TAU) % TAU; return Math.min(d, TAU - d); };
  // (a point in a block: how far into it up the rows (s), how deep it is (D), and across it — the angle and the radius of a
  // ring, the coordinate along the rows of a rectangle (c); null out of it)
  // (a ring's by its edges as the 3D draws them — the polygon of each radius, G.Forma.ringEdge —, not by the round: by the round,
  // near a row's edge a point fell in one row in the plan and in the next in the drawing, L-494 (2). The radius: the point's
  // distance over the drawn edge's at its angle — the ring of that radius is drawn through it —, the aisles' edges by it too:
  // the 3D's stairways are cut half their width by the arc at each radius, their corners on that radius's polygon)
  function tierPos(T, x, z) {
    if (T.kind === 'ring') {
      const dx = x - T.cu, dz = z - T.cv; const th = Math.atan2(dz, dx); const d = Math.hypot(dx, dz) / G.Forma.ringEdge(1, th);
      const s = T.dir === 'out' ? d - T.r0 : T.r1 - d; const D = T.r1 - T.r0;
      if (s < 0 || s >= D) return null; if (T.arc && !angIn(th, T.arc[0], T.arc[1])) return null;
      return { s, D, th, d };
    }
    const [u0, v0, u1, v1] = T.r; if (x < u0 || x >= u1 || z < v0 || z >= v1) return null; const ns = T.dir === 'n' || T.dir === 's';
    return { s: T.dir === 'n' ? v1 - z : T.dir === 's' ? z - v0 : T.dir === 'e' ? x - u0 : u1 - x, D: ns ? v1 - v0 : u1 - u0, c: ns ? x : z };
  }
  // (in one of its aisles: within half their width of an aisle's line — for a ring, along the circle where the point is)
  const inAisle = (T, q, pad) => T.aisles.some(a => (T.kind === 'ring' ? angGap(q.th, a) * q.d : Math.abs(q.c - a)) <= T.aw / 2 + (pad || 0));
  // the height over the storey's floor at a point of a block, or null out of it: a row's top — past the last one, the walk at
  // its height —; in an aisle, the steps up the row (T.climb of them: two for a row of 0.40, a step of 0.25 at most — five up a
  // stage of 1.2)
  function tierH(T, x, z) {
    const q = tierPos(T, x, z); if (!q) return null; const k = Math.floor(q.s / T.tread);
    if (k >= T.rows) return T.first + (T.rows - 1) * T.rise; const top = T.first + k * T.rise;
    if (!inAisle(T, q)) return top; const m = T.climb || 2; const j = Math.min(m - 1, Math.floor((q.s - k * T.tread) / (T.tread / m)));
    return top - T.rise + (j + 1) * T.rise / m;
  }
  In.tierH = tierH;
  // (a storey's heights on the plan's cells in its own frame, from its blocks — null where it has none)
  function hgtOf(P, lv, n) {
    const L = P.tierList.filter(T => T.lv === lv), W = P._pisa ? P.items.filter(it => it.lv === lv && ITEMS[it.kind].piso) : NONE; if (!L.length && !W.length) return null;
    const key = P.tierList.length + W.map(it => ':' + it.k + ',' + it.r).join(''); const m = P._hg || (P._hg = {}); if (m[lv] && m[lv].key === key) return m[lv].h;
    const h = new Float32Array(n * n); const bands = W.flatMap(bandsOf);
    for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) for (const T of L) { const y = tierH(T, (x + 0.5) * CS, (z + 0.5) * CS); if (y !== null) { h[z * n + x] = y; break; } }
    for (const q of bands) { const [x0, z0, x1, z1] = cellsOfN(n, q.r, 1e-6); for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) h[z * n + x] = q.y; }
    m[lv] = { key, h }; return h;
  }
  // ---- the pieces walked over (the catalogue's piso: a dais, D-1220): no obstacle in the grid, only heights over the storey's floor —
  // its steps from its front, each { d: how deep, y: its top }, and past them its top at the piece's own height. The walk goes up a
  // step at a time (BODY.step), so a dais of 0.45 m is come up to by its three steps and by nowhere else ----
  const NONE = [];
  function bandsOf(it) {
    const D = ITEMS[it.kind], [fu, fv] = it.face, r = it.r, out = []; let a = 0; const deep = fu ? r[2] - r[0] : r[3] - r[1];
    const cut = (d0, d1) => (fv > 0 ? [r[0], r[3] - d1, r[2], r[3] - d0] : fv < 0 ? [r[0], r[1] + d0, r[2], r[1] + d1] : fu > 0 ? [r[2] - d1, r[1], r[2] - d0, r[3]] : [r[0] + d0, r[1], r[0] + d1, r[3]]);
    for (const q of D.piso) { out.push({ r: cut(a, a + q.d), y: q.y }); a += q.d; } out.push({ r: cut(a, deep), y: it.h }); return out;
  }
  // (does one step from a cell of a storey to the next: only a plan with a dais or with rows of seats asks it — In.steps(p, lv, X, Z, X1, Z1),
  // cells —: up a theatre one goes by the stairs between its wedges and along the row, as the world's walk is measured; the line pulled
  // straight went over four rows of seats and who sat there, D-1047)
  In.steps = (p, lv, x, z, X, Z) => { const H = p.hgt && p.hgt[lv]; if (!H) return true; const n = p.grid.n; return stepOK(H, z * n + x, Z * n + X); };
  // (and along a straight line of cells: from each to the next, u and w points of the lot)
  In.stepsLine = (p, lv, u, w) => { const H = p.hgt && p.hgt[lv]; if (!H) return true; const n = p.grid.n, d = Math.hypot(w[0] - u[0], w[1] - u[1]), m = Math.max(1, Math.ceil(d / 0.1)); let was = -1;
    for (let i = 0; i <= m; i++) { const k = Math.floor((u[1] + (w[1] - u[1]) * i / m) / CS) * n + Math.floor((u[0] + (w[0] - u[0]) * i / m) / CS); if (was >= 0 && k !== was && !stepOK(H, was, k)) return false; was = k; } return true; };
  // (two cells next to each other the walk goes between: within a step of each other — BODY.step —, where a storey has heights)
  const stepOK = (H, a, c) => !H || Math.abs(H[a] - H[c]) <= BODY.step + 1e-6;
  const floorStep = (H, c) => !H || H[c] <= BODY.step + 1e-6; // (a cell one comes onto from the storey's floor: a door, a flight)
  // the blocks as the lot has them (the plan's, the shell's): their middle, angles, rectangle and the way they rise turned to it;
  // the plan's with the room each is in (the recipe's, or the room of the storey its middle falls in — the rows are laid with
  // the shell, often before the rooms: the shell's own leave it out)
  function tierRoom(P, T) {
    if (T.room !== null && T.room !== undefined && T.room >= 0) return T.room;
    const mid = T.kind === 'ring' ? (() => { const a = T.arc ? T.arc[0] + ((((T.arc[1] - T.arc[0]) % TAU) + TAU) % TAU || TAU) / 2 : 0; const rm = (T.r0 + T.r1) / 2; return [T.cu + Math.cos(a) * rm, T.cv + Math.sin(a) * rm]; })() : [(T.r[0] + T.r[2]) / 2, (T.r[1] + T.r[3]) / 2];
    const m = P.rooms.find(q => q.lv === T.lv && inRoomPt(q, mid[0], mid[1])); return m ? m.id : -1;
  }
  function tiersOut(P, withRoom) {
    const s = P.rec.s, L = P.L; const angLoc = a => angLocOf(s, a);
    const SIDE = { n: [0, -1], s: [0, 1], e: [1, 0], w: [-1, 0] }; const sideOf = d => (d[1] < -0.5 ? 'n' : d[1] > 0.5 ? 's' : d[0] > 0.5 ? 'e' : 'w');
    return P.tierList.map(T => {
      const o = { id: T.id, lv: T.lv, kind: T.kind, rows: T.rows, rise: T.rise, tread: T.tread, first: T.first, aw: T.aw, seat: T.seat, dir: T.dir, use: T.use, climb: T.climb }; if (withRoom) o.room = tierRoom(P, T);
      if (T.kind === 'ring') { const c = toLoc(s, L, T.cu, T.cv); Object.assign(o, { cu: r2(c[0]), cv: r2(c[1]), r0: T.r0, r1: T.r1, arc: T.arc ? T.arc.map(angLoc) : null, aisles: T.aisles.map(angLoc) }); }
      else {
        const dl = sideOf(dirLoc(s, SIDE[T.dir][0], SIDE[T.dir][1])); const ns = T.dir === 'n' || T.dir === 's'; const mid = ns ? (T.r[1] + T.r[3]) / 2 : (T.r[0] + T.r[2]) / 2;
        Object.assign(o, { r: rectLoc(s, L, T.r).map(r2), dir: dl, aisles: T.aisles.map(a => { const p = ns ? toLoc(s, L, a, mid) : toLoc(s, L, mid, a); return r2(dl === 'n' || dl === 's' ? p[0] : p[1]); }) });
      }
      return o;
    });
  }
  // the places to watch from on the rows of a plan's blocks (metres of the lot): on each row a seat's depth in from its front,
  // every T.seat along it, a quarter metre clear of the aisles; facing down the rows, seated on the row's top
  function tierSeats(plan) {
    const out = [];
    for (const T of plan.tiers || []) for (let k = 0; k < T.rows; k++) {
      const s = k * T.tread + Math.min(0.3, T.tread / 2); const y = r2(T.first + k * T.rise);
      if (T.kind === 'ring') {
        const d = T.dir === 'out' ? T.r0 + s : T.r1 - s; if (d <= 0.3) continue;
        const a0 = T.arc ? T.arc[0] : 0; const span = T.arc ? ((T.arc[1] - a0) % TAU + TAU) % TAU || TAU : TAU; const m = Math.max(1, Math.floor(span * d / T.seat));
        for (let j = 0; j < m; j++) {
          const th = a0 + (j + 0.5) * span / m; if (inAisle(T, { th, d }, 0.25)) continue; const f = T.dir === 'out' ? [-Math.cos(th), -Math.sin(th)] : [Math.cos(th), Math.sin(th)];
          out.push({ T, k, lv: T.lv, x: r2(T.cu + Math.cos(th) * d), z: r2(T.cv + Math.sin(th) * d), ry: r2(Math.atan2(f[0], f[1])), y });
        }
      } else {
        const [u0, v0, u1, v1] = T.r; const ns = T.dir === 'n' || T.dir === 's'; const lo = ns ? u0 : v0, hi = ns ? u1 : v1;
        const f = T.dir === 'n' ? [0, 1] : T.dir === 's' ? [0, -1] : T.dir === 'e' ? [-1, 0] : [1, 0];
        for (let c = lo + 0.25; c <= hi - 0.25 + 1e-9; c += T.seat) {
          if (inAisle(T, { c }, 0.25)) continue;
          const x = ns ? c : T.dir === 'e' ? u0 + s : u1 - s, z = ns ? (T.dir === 'n' ? v1 - s : v0 + s) : c;
          out.push({ T, k, lv: T.lv, x: r2(x), z: r2(z), ry: r2(Math.atan2(f[0], f[1])), y });
        }
      }
    }
    return out;
  }
  In.tierSeats = tierSeats; // (for the proofs and the drawing)
  // (a place on a row the walk from the door reaches: a cell beside it it reached, at the row's height or a step from it — a
  // floor below the row's end is no way onto it)
  function seatReached(plan, se) {
    const n = plan.grid.n; const R = plan.reach && plan.reach[se.lv]; const H = plan.hgt && plan.hgt[se.lv]; if (!R) return false;
    const cx = Math.floor(se.x / CS), cz = Math.floor(se.z / CS);
    for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) { const x = cx + dx, z = cz + dz; if (x < 0 || z < 0 || x >= n || z >= n) continue; const k = z * n + x; if (R[k] && (!H || Math.abs(H[k] - se.y) <= BODY.step + 1e-6)) return true; }
    return false;
  }
  function grid(plan, only) {
    const L = plan.lot.w; const n = Math.round(L / CS);
    plan.grid = { cs: CS, n, lv: {} };
    for (const l of plan.levels) {
      if (only !== undefined && l.lv !== only) continue;
      const g = rasterStatic(plan, l, n); stampItems(plan, l.lv, g, n);
      plan.grid.lv[l.lv] = g;
    }
  }
  const cellsOfN = (n, r, pad) => { const x0 = Math.max(0, Math.ceil((r[0] - (pad || 0)) / CS - 0.5)), x1 = Math.min(n - 1, Math.floor((r[2] + (pad || 0)) / CS - 0.5)), z0 = Math.max(0, Math.ceil((r[1] - (pad || 0)) / CS - 0.5)), z1 = Math.min(n - 1, Math.floor((r[3] + (pad || 0)) / CS - 0.5)); return [x0, z0, x1, z1]; };
  // furniture: by the cells whose middle it covers (a niche, a hung shelf: none)
  // (a piece in parts — the masonry counter in an L —: its parts only, the floor inside the L open)
  function stampItems(plan, lv, g, n) {
    for (const it of plan.items) {
      if (it.lv !== lv || it.niche || flat(it)) continue; const code = it.low ? C.LOW : C.SOLID;
      for (const r of it.parts && it.parts.length ? it.parts : [it.r]) { const [x0, z0, x1, z1] = cellsOfN(n, r, -1e-3);
        for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) { const k = z * n + x; if (g[k] === C.FLOOR || g[k] === C.LOWROOF) g[k] = code; } }
    }
  }
  function rasterStatic(plan, l, n) {
    const L = plan.lot.w; const P = plan._P;
    const idx = (x, z) => z * n + x; const cellsOf = (r, pad) => cellsOfN(n, r, pad);
    {
      const g = new Uint8Array(n * n);
      // the storey's floor where it has floor (a loft: only over its area; beyond, the void over the room below)
      const shellR = plan.shell.kind === 'round' ? [plan.shell.cx - plan.shell.r, plan.shell.cz - plan.shell.r, plan.shell.cx + plan.shell.r, plan.shell.cz + plan.shell.r] : plan.shell.r;
      { const [x0, z0, x1, z1] = cellsOf(shellR); for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) g[idx(x, z)] = C.VOID; }
      for (const a of plan.shell.annex || []) if (l.lv === (a.lv || 0)) { const [x0, z0, x1, z1] = cellsOf(a.r); for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) g[idx(x, z)] = C.VOID; }
      { const y = plan.shell.yard; if (y && l.lv === (y.lv || 0)) { const [x0, z0, x1, z1] = cellsOf(y.r); for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) g[idx(x, z)] = C.VOID; } }
      // (a round room in a shell that is not round, or a ring about an arena: the cells whose middle is in its floor — the round
      // hut's own room, its rectangle: its shell's ring below makes the rest of it wall)
      for (const m of plan.rooms) {
        if (m.lv !== l.lv) continue; const [x0, z0, x1, z1] = cellsOf(m.r);
        const own = m.circ && (plan.shell.kind !== 'round' || m.circ[3] > 0);
        for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) if (!own || inRoomPt(m, (x + 0.5) * CS, (z + 0.5) * CS)) g[idx(x, z)] = C.FLOOR;
      }
      if (plan.shell.kind === 'round') { const cx = plan.shell.cx, cz = plan.shell.cz, rr = plan.shell.r - plan.shell.t; for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const px = (x + 0.5) * CS, pz = (z + 0.5) * CS; const d = Math.hypot(px - cx, pz - cz); if (d > rr && d <= plan.shell.r + CS * 0.5) g[idx(x, z)] = C.WALL; else if (d > plan.shell.r + CS * 0.5 && g[idx(x, z)] !== C.FLOOR) g[idx(x, z)] = C.OUT; else if (d > rr) g[idx(x, z)] = C.WALL; } }
      // walls (at least a cell thick), with their doors and openings
      for (const w of plan.walls) {
        if (w.lv !== l.lv) continue;
        const ht = Math.max(w.t / 2, CS / 2 + 1e-3); const ax = Math.min(w.a[0], w.b[0]), az = Math.min(w.a[1], w.b[1]), bx = Math.max(w.a[0], w.b[0]), bz = Math.max(w.a[1], w.b[1]);
        const vert = Math.abs(w.a[0] - w.b[0]) < 1e-6;
        // (a side of a wall round a circle — P.ringWall —: the band of the circle its middle line is on, half its thickness to
        // either side, over the side's angles — the rooms about it are circles too: they meet it with no cell between —, a
        // little past its corners so that the next side closes it; its openings, the cells of the band within their span)
        if (w.ring) {
          const [cu, cv, rad, a0, a1] = w.ring; const ex = ht / Math.max(rad, 0.1); const bulge = rad - rad * Math.cos(Math.min(Math.PI, ((a1 - a0) % TAU + TAU) % TAU) / 2) + ht;
          const [x0, z0, x1, z1] = cellsOf([ax - bulge, az - bulge, bx + bulge, bz + bulge]); const L2 = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1;
          const hs = plan.holes.filter(h => h.wall === w.id && h.kind !== 'janela').map(h => { const t = h.at / L2; const px = w.a[0] + (w.b[0] - w.a[0]) * t, pz = w.a[1] + (w.b[1] - w.a[1]) * t; return { th: Math.atan2(pz - cv, px - cu), half: h.w / 2 / rad }; });
          for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) {
            const px = (x + 0.5) * CS - cu, pz = (z + 0.5) * CS - cv; if (Math.abs(Math.hypot(px, pz) - rad) > ht) continue; const th = Math.atan2(pz, px); if (!angIn(th, a0 - ex, a1 + ex)) continue;
            g[idx(x, z)] = hs.some(q => angGap(th, q.th) <= q.half) ? C.DOOR : C.WALL;
          }
          continue;
        }
        // (a wall aslant: the cells whose middle is within its half thickness of its line, its ends run on by as much so that two
        // meeting at a corner close it; its openings the cells along their span)
        if (!vert && Math.abs(w.a[1] - w.b[1]) >= 1e-6) {
          const L2 = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); const tx = (w.b[0] - w.a[0]) / L2, tz = (w.b[1] - w.a[1]) / L2;
          const [x0, z0, x1, z1] = cellsOf([ax - ht, az - ht, bx + ht, bz + ht]); const hs = plan.holes.filter(h => h.wall === w.id && h.kind !== 'janela');
          for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) {
            const px = (x + 0.5) * CS - w.a[0], pz = (z + 0.5) * CS - w.a[1]; const s = px * tx + pz * tz, o = -px * tz + pz * tx;
            if (Math.abs(o) > ht || s < -ht || s > L2 + ht) continue;
            g[idx(x, z)] = hs.some(h => s >= h.at - h.w / 2 && s <= h.at + h.w / 2) ? C.DOOR : C.WALL;
          }
          continue;
        }
        const r = vert ? [ax - ht, az - w.t / 2, bx + ht, bz + w.t / 2] : [ax - w.t / 2, az - ht, bx + w.t / 2, bz + ht];
        const [x0, z0, x1, z1] = cellsOf(r); const code = w.kind === 'guarda-corpo' || w.kind === 'parapeito' ? C.WALL : C.WALL;
        for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) g[idx(x, z)] = code;
        for (const h of plan.holes) {
          if (h.wall !== w.id || h.kind === 'janela') continue;
          const L2 = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / L2, tz = (w.b[1] - w.a[1]) / L2;
          const c0 = [w.a[0] + tx * (h.at - h.w / 2), w.a[1] + tz * (h.at - h.w / 2)], c1 = [w.a[0] + tx * (h.at + h.w / 2), w.a[1] + tz * (h.at + h.w / 2)];
          const hr = vert ? [c0[0] - ht, Math.min(c0[1], c1[1]), c0[0] + ht, Math.max(c0[1], c1[1])] : [Math.min(c0[0], c1[0]), c0[1] - ht, Math.max(c0[0], c1[0]), c0[1] + ht];
          const [hx0, hz0, hx1, hz1] = cellsOf(hr); for (let z = hz0; z <= hz1; z++) for (let x = hx0; x <= hx1; x++) g[idx(x, z)] = C.DOOR;
        }
      }
      // stairs: the flight on its lower storey, the hole over it on the upper one
      for (const s of plan.stairs) {
        if (s.lv0 === l.lv && s.kind !== 'degraus') { const [x0, z0, x1, z1] = cellsOf(s.r); for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) g[idx(x, z)] = C.STAIR; }
        if (s.lv1 === l.lv && s.hole) { const [x0, z0, x1, z1] = cellsOf(s.hole); const code = grandWell(s) ? C.VOID : C.HATCH; for (let z = z0; z <= z1; z++) for (let x = x0; x <= x1; x++) g[idx(x, z)] = code; }
      }
      // the roof too low to stand under (a loft): lying still goes, standing does not
      if (P && P.headAt && l.kind === 'jirau') for (let z = 0; z < n; z++) for (let x = 0; x < n; x++) { const c = g[idx(x, z)]; if (c !== C.FLOOR) continue; const can = toCan(plan.side, L, (x + 0.5) * CS, (z + 0.5) * CS); if (P.headAt(l.lv, can[0], can[1]) < 1.3) g[idx(x, z)] = C.LOWROOF; }
      return g;
    }
  }
  // the plan as it stands while it is laid out, in its own frame (the entrance at the front): what the walk of a storey needs
  // (keep: the pieces stamped on it, all when not said — the house given up, without what its family took: leftOf)
  function draft(P, lv, keep) {
    const n = Math.round(P.L / CS); const key = P.walls.length + '|' + P.holes.length + '|' + P.stairs.length + '|' + P.rooms.length + '|' + P.levels.length + '|' + P.annex.length + '|' + (P.yard ? 1 : 0);
    const st = P._st || (P._st = {}); let base = st[lv];
    if (!base || base.key !== key) {
      const sh = P.shell; const shell = sh.kind === 'round' ? { kind: 'round', cx: sh.cu, cz: sh.cv, r: sh.rad, t: sh.t, annex: P.annex, yard: P.yard } : { kind: 'rect', r: sh.r, t: sh.t, annex: P.annex, yard: P.yard };
      const pp = { lot: { w: P.L }, side: 'S', shell, levels: P.levels, rooms: P.rooms, walls: P.walls, holes: P.holes, stairs: P.stairs, items: [], _P: P };
      const l = P.levels.find(q => q.lv === lv); base = st[lv] = { key, g: l ? rasterStatic(pp, l, n) : null, crawl: !!(l && l.kind === 'jirau') };
    }
    if (!base.g) return null;
    const g = base.g.slice(); const items = []; for (const it of P.items) if (it.lv === lv && !ITEMS[it.kind].piso && !flat(it) && (!keep || keep(it))) items.push({ lv, r: it.r, parts: it.parts || null, low: ITEMS[it.kind].low ? 1 : 0, niche: it.niche ? 1 : 0 });
    stampItems({ items }, lv, g, n);
    return { g, n, crawl: base.crawl, hgt: hgtOf(P, lv, n) };
  }
  // the grid of a plan made: the very one its pieces were laid out on (the canonical frame's), turned to the lot — never a
  // second rasterising of the plan in centimetres, whose rounding puts an edge now and then on the other side of a cell's
  // middle: a passage of three cells the arranging kept would be one of two for the walk that proves it
  const turns = new Map();
  function turnOf(s, L) {
    const key = s + L; let m = turns.get(key); if (m) return m; const n = Math.round(L / CS); m = new Int32Array(n * n);
    for (let Z = 0; Z < n; Z++) for (let X = 0; X < n; X++) { const c = toCan(s, L, (X + 0.5) * CS, (Z + 0.5) * CS); m[Z * n + X] = Math.floor(c[1] / CS) * n + Math.floor(c[0] / CS); }
    turns.set(key, m); return m;
  }
  const turn = (g, m) => { const o = new Uint8Array(m.length); for (let k = 0; k < m.length; k++) o[k] = g[m[k]]; return o; };
  const viraDe = (wk, s, L) => { if (!wk.lote) { const m = turnOf(s, L); wk.lote = [turn(wk.g, m), turn(wk.seen, m)]; } return wk.lote; }; // (a walk's cells and what it reached, in the lot's own frame: turned once a walk — P.bodyFits, P.footFits)
  function gridOf(plan, P, keep) {
    const L = plan.lot.w; const n = Math.round(L / CS); const m = turnOf(plan.side, L);
    plan.grid = { cs: CS, n, lv: {} };
    for (const l of P.levels) { const dr = draft(P, l.lv, keep); if (dr) plan.grid.lv[l.lv] = turn(dr.g, m); }
    // (and where a storey has rows of seats, its heights over its floor on the same cells: plan.hgt[lv], metres)
    for (const l of P.levels) { const h = hgtOf(P, l.lv, n); if (!h) continue; if (!plan.hgt) plan.hgt = {}; const o = new Float32Array(m.length); for (let k = 0; k < m.length; k++) o[k] = h[m[k]]; plan.hgt[l.lv] = o; }
  }
  // the walk from the entrance in the plan's own frame, on those same cells, from its own door and stairs (keep: the pieces
  // stamped on them, all when not said — the house given up, without what its family took: leftOf)
  function reachCan(P, keep) {
    const n = Math.round(P.L / CS); const grid = { n, lv: {} }; const hgt = {}; for (const l of P.levels) { const dr = draft(P, l.lv, keep); if (dr) { grid.lv[l.lv] = dr.g; if (dr.hgt) hgt[l.lv] = dr.hgt; } }
    const e = P.entrance; const pc = { grid, hgt, levels: P.levels, entrance: e ? { x: e.u, z: e.v, lv: e.lv || 0 } : null, stairs: P.stairs.map(st => ({ kind: st.kind, lv0: st.lv0, lv1: st.lv1, a: st.foot, b: st.top, r: st.r, dir: st.dir, volta: st.volta })), shell: P.shell, entryLv: P.entryLv, type: P.rec.t }; // (its shell, storey and type: an open ground's edge, openEdge)
    return { pc, seen: reach(pc) };
  }
  const PASS = c => c === C.FLOOR || c === C.DOOR || c === C.HATCH;
  // (and the cells round it, where the rim of the body is: open floor too — never the footprint of a flight on the storey it
  // goes up from, which the body takes whole, from its foot (Avatar's solidAt): a way beside a flight is one of floor, L-391)
  const NEAR = c => c === C.FLOOR || c === C.DOOR || c === C.HATCH;
  // (and the cells across its corners — where the rim of the body reaches too, 0.23 m each way —: never a flight's, so the walk
  // does not slip past a flight's corner where a body does not — the house#2940 of the metropole, a hearth's corner and the
  // flight's 0.46 m apart)
  // (asked of every cell the walk passes: no array made in it — it was a third of a tall block's plan, with the collector)
  const offFlight = (g, n, x, z) => {
    const S = C.STAIR, xa = x - 1, xb = x + 1;
    if (z > 0) { const k = (z - 1) * n; if ((xa >= 0 && g[k + xa] === S) || (xb < n && g[k + xb] === S)) return false; }
    if (z < n - 1) { const k = (z + 1) * n; if ((xa >= 0 && g[k + xa] === S) || (xb < n && g[k + xb] === S)) return false; }
    return true;
  };
  // (on the ground storey of an open ground the world walks across — the square, the fair —, out of its floor and out of its
  // lot is the street's, where the feet walk on, L-410: the foot of the rostra at the lot's edge is come to from there)
  const openEdge = (o, lv) => !!o.shell && o.shell.kind === 'aberta' && lv === (o.entryLv || 0) && !(G.BDEF[o.rec ? o.rec.t : o.type] && G.BDEF[o.rec ? o.rec.t : o.type].blocks);
  const nearAt = (g, n, X, Z, edge) => (X < 0 || Z < 0 || X >= n || Z >= n ? edge : NEAR(g[Z * n + X]) || (edge && g[Z * n + X] === C.OUT));
  // (whether a storey has a flight going up from it: only then its grid has a flight's cells, for offFlight to look at)
  const upsFrom = (o, lv) => o.stairs.some(s => s.kind !== 'degraus' && s.lv0 === lv);
  // the walk's rule on one cell of a storey's grid (cr: a loft, crawled; edge: an open ground's, openEdge; ups: upsFrom) — the
  // one the placing of each piece and the walk of the plan made ask, the same: the cell open, its four neighbours open too
  // (passages of 0.75 m and more), off a flight's corner
  function passCell(g, n, x, z, cr, edge, ups) {
    const k = z * n + x, c = g[k]; if (cr) return c === C.FLOOR || c === C.LOWROOF || c === C.DOOR || c === C.HATCH;
    if (!PASS(c)) return false;
    if (edge) { if (!(nearAt(g, n, x + 1, z, edge) && nearAt(g, n, x - 1, z, edge) && nearAt(g, n, x, z + 1, edge) && nearAt(g, n, x, z - 1, edge))) return false; }
    else if (x < 1 || z < 1 || x >= n - 1 || z >= n - 1 || !NEAR(g[k + 1]) || !NEAR(g[k - 1]) || !NEAR(g[k + n]) || !NEAR(g[k - n])) return false;
    return !ups || offFlight(g, n, x, z);
  }
  // a loft is crawled, not walked: there a cell is enough (under the low roof too)
  const crawl = (plan, lv) => { const l = plan.levels.find(q => q.lv === lv); return !!(l && l.kind === 'jirau'); };
  // a cell one can stand on with a body of 0.32 m: itself and its four neighbours open (passages of 0.75 m and more)
  function passable(plan, lv, x, z) {
    const n = plan.grid.n; const g = plan.grid.lv[lv]; if (!g || x < 0 || z < 0 || x >= n || z >= n) return false;
    return passCell(g, n, x, z, crawl(plan, lv), openEdge(plan, lv), true);
  }
  const cellAt = (plan, p) => [Math.floor(p[0] / CS), Math.floor(p[1] / CS)];
  // the walk from the entrance: every storey's cells one reaches on foot (by the stairs between them)
  function reach(plan) {
    const n = plan.grid.n; const seen = {}; for (const l of plan.levels) seen[l.lv] = new Uint8Array(n * n);
    // (from a cell to the next one: a step at most between their heights, where the storey has rows of seats)
    const HG = plan.hgt || {};
    // (and the cells the walk starts from — inside the door, at a flight's end — at the storey's floor, a step at most over it)
    const q = []; const push = (lv, x, z, from) => { if (!seen[lv] || !passable(plan, lv, x, z) || seen[lv][z * n + x]) return; if (from !== undefined ? !stepOK(HG[lv], from, z * n + x) : !floorStep(HG[lv], z * n + x)) return; seen[lv][z * n + x] = 1; q.push([lv, x, z]); };
    if (!plan.entrance) return seen;
    // (where the walk starts — just inside the door, at a flight's end: of the passable cells round the cell c, within win cells
    // and max metres of it, the nearest ring only, a cell and a half deep — one farther may lie beyond a squeeze the walk does not
    // pass, and what was «reached» from it was not. The Norse house#19493 of the metropole: its door into a corner the eating bench
    // and the brazier closed, 0.5 m between them, and the cell beyond them, 1.25 m from the door, started the walk — the rest of
    // the house, its partition's door and its ladder, «reached», and neither the body nor a step of the walk came there from the
    // door; and off a flight, the two cells each way of its end landed beside the flight, past the corner the walk does not turn:
    // L-816)
    const startAt = (lv, c, win, max) => {
      const fs = []; let near = Infinity;
      for (let dz = -win; dz <= win; dz++) for (let dx = -win; dx <= win; dx++) { const x = c[0] + dx, z = c[1] + dz, d = Math.hypot(dx, dz) * CS; if (d <= max && seen[lv] && passable(plan, lv, x, z) && floorStep(HG[lv], z * n + x)) { fs.push([x, z, d]); near = Math.min(near, d); } }
      for (const [x, z, d] of fs) if (d <= near + CS * 1.5) push(lv, x, z);
    };
    const e = plan.entrance; startAt(e.lv || 0, cellAt(plan, [e.x, e.z]), 5, 1.25); // (the door: within 1.25 m, on the entrance's storey)
    // (a flight's ends: two cells each way of them; the landing the same whichever cell near the end took the flight — once a walk)
    const links = plan.stairs.map(s => ({ s, f: cellAt(plan, s.a), t: cellAt(plan, s.b), up: 0, down: 0 }));
    for (let k = 0; k < q.length; k++) {
      const [lv, x, z] = q[k]; const k0 = z * n + x;
      push(lv, x + 1, z, k0); push(lv, x - 1, z, k0); push(lv, x, z + 1, k0); push(lv, x, z - 1, k0);
      for (const L of links) {
        if (L.s.kind === 'degraus') continue;
        if (!L.up && lv === L.s.lv0 && Math.abs(x - L.f[0]) <= 2 && Math.abs(z - L.f[1]) <= 2 && footCell(L.s, x, z)) { L.up = 1; startAt(L.s.lv1, L.t, 2, Infinity); }
        if (!L.down && lv === L.s.lv1 && Math.abs(x - L.t[0]) <= 2 && Math.abs(z - L.t[1]) <= 2) { L.down = 1; startAt(L.s.lv0, L.f, 2, Infinity); }
      }
    }
    return seen;
  }
  // (a cell the body takes a flight up from: its middle before the flight's first step, up to 0.7 m, across its width — Avatar's
  // atFoot —, half a cell more each way for the grid: a flight is not taken from beside it, L-391 — the sobrado#21167 of the
  // metropole, its ladder's foot behind a hearth, was reached by the walk from a cell off the ladder's side)
  const footCell = (s, x, z) => { if (!s.r || !s.dir) return true; const px = (x + 0.5) * CS, pz = (z + 0.5) * CS; const r = s.volta ? s.volta.l1 : s.r, dx = s.dir[0], dz = s.dir[1], h = CS / 2;
    if (dx) { const e = dx > 0 ? r[0] - px : px - r[2]; return e >= -0.05 - h && e < 0.7 + h && pz > r[1] - 0.05 - h && pz < r[3] + 0.05 + h; }
    const e = dz > 0 ? r[1] - pz : pz - r[3]; return e >= -0.05 - h && e < 0.7 + h && px > r[0] - 0.05 - h && px < r[2] + 0.05 + h; };
  // (a wall between a point and a cell's middle: sampled along the line every 6 cm — the cells of a wall's own line)
  const wallBetween = (g, n, ax, az, bx, bz) => { const d = Math.hypot(bx - ax, bz - az); const k = Math.max(1, Math.ceil(d / 0.06)); for (let q = 0; q <= k; q++) { const x = Math.floor((ax + (bx - ax) * q / k) / CS), z = Math.floor((az + (bz - az) * q / k) / CS); if (x >= 0 && z >= 0 && x < n && z < n && g[z * n + x] === C.WALL) return true; } return false; };
  // (walled: a place of use is never reached by a cell beyond a wall — a place against a thin partition was «reached» by the
  // floor of the room on its other side, and the body «stood» where no feet come: T-446)
  const reachedNear = (plan, seen, lv, p, r, walled) => { const n = plan.grid.n; const s = seen[lv]; if (!s) return false; const [cx, cz] = cellAt(plan, p); const k = Math.ceil((r || 0.3) / CS); const g = walled ? plan.grid.lv[lv] : null; for (let dz = -k; dz <= k; dz++) for (let dx = -k; dx <= k; dx++) { const x = cx + dx, z = cz + dz; if (x >= 0 && z >= 0 && x < n && z < n && s[z * n + x] && !(g && wallBetween(g, n, p[0], p[1], (x + 0.5) * CS, (z + 0.5) * CS))) return true; } return false; };

  // ------------------------------ validation ------------------------------
  // the floors that cross a wall over a span of it (at0..at1, metres from its start): each one's slab, [bottom, top] in
  // height — a loft or a gallery inside a tall storey; a floor carried on top of the wall is above it, one at its foot below
  // (a storey's area is the rectangle round all of it, an open court in its middle too: where the wall meets it only in the court there
  // is no floor — the tall windows of a throne hall onto its court were cut at the height of the wings' upper storey: L-2540)
  function slabsOn(levels, w, at0, at1, court) {
    const lw = levels.find(l => l.lv === w.lv); const base = lw ? lw.y : 0, top = base + w.h; const out = [];
    const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const pt = at => [w.a[0] + (w.b[0] - w.a[0]) * at / L, w.a[1] + (w.b[1] - w.a[1]) * at / L];
    const p0 = pt(Math.max(0, at0)), p1 = pt(Math.min(L, at1)); const seg = [Math.min(p0[0], p1[0]), Math.min(p0[1], p1[1]), Math.max(p0[0], p1[0]), Math.max(p0[1], p1[1])];
    const pad = (w.t || 0) / 2 + 0.06;
    for (const l of levels) {
      const t = l.slab || 0; if (!t || !l.area || l.y <= base + 0.05 || l.y - t >= top - 1e-6) continue;
      const A = l.area; if (seg[2] < A[0] - pad || seg[0] > A[2] + pad || seg[3] < A[1] - pad || seg[1] > A[3] + pad) continue;
      if (court && Math.max(seg[0] - pad, A[0]) > court[0] - pad && Math.min(seg[2] + pad, A[2]) < court[2] + pad && Math.max(seg[1] - pad, A[1]) > court[1] - pad && Math.min(seg[3] + pad, A[3]) < court[3] + pad) continue;
      out.push([l.y - t, l.y]);
    }
    return out;
  }
  In.slabsOn = slabsOn;
  const P0 = plan => plan._P || {};
  // where the outside of a rectangular shell is open between the ground storey's floor and the eaves: along each side, at
  // every quarter metre, the heights its outside walls (their outer face on the shell's edge) and the slabs between storeys
  // that reach it cover — over a court open to the street the building stops at its ground storey, and the sky is above it
  function facadeGap(plan) {
    const sh = plan.shell; if (sh.kind !== 'rect') return null; const R = sh.r; const C = sh.court;
    const L0 = plan.levels.find(l => l.lv === (plan.entryLv || 0)); if (!L0) return null; const base = L0.y, top = sh.eave;
    const yOf = lv => { const l = plan.levels.find(q => q.lv === lv); return l ? l.y : 0; };
    const sides = [['x', R[0], 0], ['x', R[2], 2], ['z', R[1], 1], ['z', R[3], 3]];
    for (const [ax, at, k] of sides) {
      const lo = ax === 'x' ? R[1] : R[0], hi = ax === 'x' ? R[3] : R[2]; const q = ax === 'x' ? 1 : 0;
      const ws = plan.walls.filter(w => w.outer && w.shell && w.kind !== 'parapeito' && w.kind !== 'guarda-corpo' && Math.abs(w.a[1 - q] - w.b[1 - q]) < 1e-3 && Math.abs(Math.abs(w.a[1 - q] - at) - w.t / 2) < 0.03);
      // (the court meets this side: open above the ground storey along it — to the corner, when it meets the side across that
      // end too)
      const open = C && Math.abs(C[k] - at) < 0.7; const o0 = open && (Math.abs(C[q] - R[q]) < 0.7 ? -1e9 : C[q]), o1 = open && (Math.abs(C[q + 2] - R[q + 2]) < 0.7 ? 1e9 : C[q + 2]);
      for (let p = lo + 0.3; p <= hi - 0.3 + 1e-6; p += CS) {
        if (open && p > o0 && p < o1) continue;
        const cov = [];
        for (const w of ws) if (p >= Math.min(w.a[q], w.b[q]) - 0.02 && p <= Math.max(w.a[q], w.b[q]) + 0.02) { const y = yOf(w.lv); cov.push([y, y + w.h]); }
        for (const l of plan.levels) { const A = l.area; if (!l.slab || !A) continue; if (Math.abs(A[k] - at) > 0.4 || p < A[q] - 0.4 || p > A[q + 2] + 0.4) continue; cov.push([l.y - l.slab, l.y]); }
        cov.sort((a, b) => a[0] - b[0]); let y = base;
        for (const [a, b] of cov) { if (a > y + 0.05) break; y = Math.max(y, b); }
        if (y < top - 0.05) return `a fachada aberta de ${y.toFixed(2)} a ${top.toFixed(2)} m (lado ${ax}=${at.toFixed(2)}, em ${p.toFixed(2)})`;
      }
    }
    return null;
  }
  In.facadeGap = facadeGap; // (for the proofs)
  function* validateG(plan, big) {
    const E = plan.errs; const T = TYPES[plan.type] || {}; const def = G.BDEF[plan.type] || {}; const L = plan.lot.w;
    const lotR = [0, 0, L, L]; const sh = plan.shell;
    const shR = sh.kind === 'round' ? [sh.cx - sh.r, sh.cz - sh.r, sh.cx + sh.r, sh.cz + sh.r] : sh.r;
    if (!inside(shR, lotR, 1e-3)) E.push('a casca sai do lote');
    for (const a of sh.annex || []) if (!inside(a.r, lotR, 1e-3)) E.push('um anexo sai do lote');
    if (sh.yard && !inside(sh.yard.r, lotR, 1e-3)) E.push('o terreiro sai do lote');
    if (!plan.entrance) E.push('sem entrada');
    // rooms inside the shell, not over each other on a storey
    for (const m of plan.rooms) { const host = [shR].concat((sh.annex || []).map(a => a.r), sh.yard ? [sh.yard.r] : []); if (!host.some(h => inside(m.r, h, 0.02))) E.push(`cômodo ${m.fn} fora da casca`); }
    for (let i = 0; i < plan.rooms.length; i++) for (let j = i + 1; j < plan.rooms.length; j++) { const a = plan.rooms[i], b = plan.rooms[j]; if (a.lv === b.lv && roomsCross(a, b)) E.push(`cômodos sobrepostos: ${a.fn} e ${b.fn}`); }
    // furniture with a size — a bench measured by its sleepers set down with none had 0 m and slept nobody, and only the 3D
    // saw it, inside out (L-585) —, inside its room, never over another piece
    // (a place — the stage's, the arena's, a row, a mark — is a point by its catalogue: only a piece the catalogue gives a size,
    // or measures by its sleepers, without one)
    for (const it of plan.items) { const D = ITEMS[it.kind]; if (D && ((D.per && !(it.w >= D.per - 1e-6)) || (D.w > 0 && !(it.w > 0.01)) || (D.d > 0 && !(it.d > 0.01)))) E.push(`${it.kind} sem tamanho (${it.w} × ${it.d} m)`); }
    for (const it of plan.items) { const m = plan.rooms[it.room]; if (!m || !inside(it.r, it.niche ? [m.r[0] - 0.5, m.r[1] - 0.5, m.r[2] + 0.5, m.r[3] + 0.5] : m.r, 0.02)) E.push(`${it.kind} fora do cômodo`); }
    for (let i = 0; i < plan.items.length; i++) for (let j = i + 1; j < plan.items.length; j++) { const a = plan.items[i], b = plan.items[j]; if (a.lv === b.lv && !a.piso && !b.piso && (!a.niche || b.niche) && (!b.niche || a.niche) && !(a.noite && b.mole) && !(a.mole && b.noite) && ov(a.r, b.r, 0.01)) E.push(`móveis sobrepostos: ${a.kind} e ${b.kind}`); }
    // (the night's pieces, D-1491: on the floor alone — never on a flight, a hatch, a void —, off a fire by its measure: a mat burns)
    for (const it of plan.items) if (it.noite) {
      for (const s of plan.stairs) if (s.kind !== 'degraus' && ((s.lv0 === it.lv && ov(it.r, s.r, 0.01)) || (s.lv1 === it.lv && s.hole && ov(it.r, s.hole, 0.01)))) E.push(`a esteira da noite num lance (piso ${it.lv})`);
      for (const f of plan.items) if (f.fire && f.lv === it.lv && ov(it.r, f.r, 0.01 - fireGap(f.kind))) E.push(`a esteira da noite junto do fogo (${f.kind})`);
    }
    // doors wide enough, stairs between storeys that exist
    for (const d of plan.doors) if (d.w < 0.8 - 1e-6) E.push('porta estreita demais');
    for (const s of plan.stairs) if (s.kind !== 'degraus' && (!plan.levels.some(l => l.lv === s.lv0) || !plan.levels.some(l => l.lv === s.lv1))) E.push('escada para um pavimento que não existe');
    // (the class against the kind, D-086: a stair steeper than 70° is a ladder — save the wide stair of a temple its recipe
    // declares —, a ladder gentler than 50° a stair laid out as one)
    for (const s of plan.stairs) { if (s.kind === 'escada' && s.cls === 'mao' && !s.larga) E.push(`escada de ${s.slope}°: é escada de mão`); if (s.kind === 'escada-de-mao' && (s.cls === 'degraus' || s.cls === 'escada')) E.push(`escada de mão de ${s.slope}°: é escada`); if (s.larga && s.w < 1.2 - 1e-6) E.push(`a escada larga com ${s.w.toFixed(2)} m (1,20 ao menos)`); }
    // the holes as the walls show them: a window clear of the floors that cross its wall (a loft's, a gallery's) and, in an
    // outside wall, above the ground; a way through tall enough, and the way in from the floor before it (the street, the
    // porch on stilts): its threshold on that floor, its lintel high enough over it
    for (const h of plan.holes) {
      const w = plan.walls[h.wall]; if (!w) continue; const lw = plan.levels.find(l => l.lv === w.lv); const base = lw ? lw.y : 0;
      const y0 = base + h.sill, y1 = y0 + h.h;
      if (h.kind === 'janela') {
        const cut = slabsOn(plan.levels, w, h.at - h.w / 2, h.at + h.w / 2, plan.shell.court).find(([a, b]) => y1 > a + 1e-3 && y0 < b - 1e-3);
        if (cut) E.push(`janela cortada pela laje de um piso (${y0.toFixed(2)}–${y1.toFixed(2)} m, a laje ${cut[0].toFixed(2)}–${cut[1].toFixed(2)} m)`);
        if (w.outer && y0 < 0.15 - 1e-3) E.push(`janela abaixo do chão de fora (${y0.toFixed(2)} m)`);
      } else if (h.door >= 0) {
        const d = plan.doors[h.door];
        if (h.h < In.DOOR_MIN - 1e-3) E.push(`porta baixa demais (${h.h.toFixed(2)} m)`);
        if (d && d.rooms.includes('rua')) { const yo = Math.max(0, base); if (y1 - yo < In.DOOR_MIN - 1e-3 || y0 < yo - 0.05 || y0 > yo + 0.35) E.push(`a entrada vista de fora: o vão de ${y0.toFixed(2)} a ${y1.toFixed(2)} m sobre o chão a ${yo.toFixed(2)} m`); }
      }
    }
    // the court open to the sky, as the shell has it: no floor over it on the storeys above; the outside closed from the
    // ground storey's floor to the eaves
    if (sh.court) { const m = plan.rooms.find(q => q.lv > (plan.entryLv || 0) && ov(q.r, sh.court, 0.02)); if (m) E.push(`um piso sobre o pátio aberto (${m.fn}, piso ${m.lv})`); }
    { const g = facadeGap(plan); if (g) E.push(g); }
    // what the building is for, in numbers the world uses
    // (a house holds its household — nobody sleeps standing, D-082 (6) —: in its beds, and where it is short of them — a home
    // out of the centre (P.kept: one at most), the last resort (relax: half of them) — on a floor kept for each one left, lying
    // (floorBeds, after the walk below))
    if (def.housing && plan.cap.places < def.housing) { const P = P0(plan); const allow = P.relax ? Math.floor(def.housing / 2) : P.kept ? 1 : 0; if (def.housing - plan.cap.places <= allow) plan.short = def.housing - plan.cap.places; else E.push(`só ${plan.cap.places} lugares para dormir (a casa abriga ${def.housing})`); }
    { const J = T.jobs === undefined ? def.jobs : T.jobs; if (J && plan.cap.jobs < J) E.push(`só ${plan.cap.jobs} postos de trabalho (o prédio emprega ${J})`); }
    if (def.storage && T.storeAll && plan.cap.store < def.storage) E.push(`depósitos para ${plan.cap.store} (o armazém guarda ${def.storage})`);
    // (the room a household lives in: its closed rooms, and half its roof terrace in the hot lands, where one lives on the roof)
    if (def.housing) { let a = 0; for (const m of plan.rooms) a += roomArea(m) * (m.open ? (plan.hot ? 0.5 : 0) : 1); if (a / def.housing < 1.5 && !plan.short) E.push(`${(a / def.housing).toFixed(2)} m² por pessoa (menos que 1,5)`); }
    // (a jail: the cells the world puts its prisoners in — each with its bed of straw, behind a grating)
    if (T.cells) {
      const cs = plan.rooms.filter(m => m.fn === 'cela'); if (cs.length < T.cells) E.push(`só ${cs.length} celas (a cadeia tem ${T.cells})`);
      for (const c of cs) { if (!plan.items.some(it => it.room === c.id && it.places > 0)) { E.push('uma cela sem onde dormir'); break; } if (!plan.doors.some(d => d.rooms.includes(c.id) && d.kind === 'grade')) { E.push('uma cela sem grade'); break; } }
    }
    if (T.need) for (const k in T.need) { const have = plan.items.filter(i => i.kind === k || (ITEMS[i.kind].as === k)).length; if (have < T.need[k]) E.push(`falta ${k}`); }
    // the walk: every room, every place of use, from the door
    // (in the plan's own frame, on the cells its pieces were laid out on: what is proved is what the arranging saw)
    if (!E.length) {
      if (big) yield;
      const P = P0(plan); const { pc, seen } = reachCan(P); const n = pc.grid.n; if (big) yield;
      for (const m of P.rooms) {
        let ok = false; const s = seen[m.lv];
        if (s) { const [x0, z0] = cellAt(pc, [m.r[0] + 0.01, m.r[1] + 0.01]), [x1, z1] = cellAt(pc, [m.r[2] - 0.01, m.r[3] - 0.01]); for (let z = Math.max(0, z0); z <= Math.min(n - 1, z1) && !ok; z++) for (let x = Math.max(0, x0); x <= Math.min(n - 1, x1); x++) if (s[z * n + x] && !(m.circ && !inRoomPt(m, (x + 0.5) * CS, (z + 0.5) * CS))) { ok = true; break; } }
        if (!ok) E.push(`não se chega ao cômodo ${m.fn} (piso ${m.lv})`);
      }
      // (every use of every piece: one of its places for that use is enough — a long bench is reached at one of its ends)
      for (const it of P.items) {
        const uses = new Map(); for (const sp of P.spotsOf(it)) { if (sp.on) continue; const ok = reachedNear(pc, seen, it.lv, [sp.u, sp.v], 0.3, true) || (crawl(pc, it.lv) && reachedNear(pc, seen, it.lv, [sp.u, sp.v], 0.45, true)); uses.set(sp.use, (uses.get(sp.use) || false) || ok); }
        for (const [use, ok] of uses) if (!ok) { E.push(`não se chega a ${ITEMS[it.kind].name.toLowerCase()} (${use}, piso ${it.lv})`); break; }
      }
      const m = turnOf(plan.side, plan.lot.w); plan.reach = {}; for (const lv in seen) plan.reach[lv] = turn(seen[lv], m);
      if (big) yield; yield* fitBodyG(plan, E, big);
      // (the rows of seats: each block in its room, with places to watch from, and the door reaching one of them — up its
      // aisles, half a row at a step)
      if (plan.tiers) { const seats = tierSeats(plan); plan.cap.watch = 0;
        for (const T of plan.tiers) { const mine = seats.filter(q => q.T === T); const m = plan.rooms[T.room]; const got = mine.filter(q => seatReached(plan, q)).length; if (T.use === 'assistir') plan.cap.watch += got;
          if (!mine.length) E.push(`fileiras sem lugar para assistir (piso ${T.lv})`); else if (!m || mine.some(q => !inRoomPt(m, q.x, q.z, 0.05))) E.push(`fileiras fora do cômodo (piso ${T.lv})`); else if (!got) E.push(`não se chega às fileiras (piso ${T.lv})`); } }
      if (!E.length && plan.short) { const fb = floorBedsOf(plan, plan.short, P0(plan).relax || plan.shell.kind === 'round'); if (fb.length < plan.short) E.push(`${plan.short - fb.length} dormiriam de pé (a casa abriga ${def.housing}: ${plan.cap.places} na cama, chão para ${fb.length})`); else plan.floorBeds = fb; }
    }
    plan.ok = !E.length;
  }
  // the body's own places in a plan made (L-281, L-282), on the lot's cells and the walk from the door: each place of use one
  // stands at moved to the nearest point within BODY.fit where the feet stand on open floor the door reaches — never in its
  // piece —, ok where the whole body takes it from, its rim on open floor at the point or round it (rimNear: In.standFor's
  // own reach — where only the feet fit, no place, L-430); a place on a piece ok where one of the piece's own standing places
  // is (the way onto it, the feet's); each flight's foot to where the
  // body takes it from, its rim off the flight (L-391), its top along the flight's line (and across it) to where the body's
  // rim stands (fitLanding). Every use of every piece needs a place ok, every flight both ends: else the plan is refused and
  // laid out again (D-088)
  // (one piece's places fitted to the body — the plan made asks it of every piece, the placing of each piece of the one put
  // and of those by it (P.bodyFits): the use the body has no place for — fewer than the piece's least of it, where it says
  // one (min) —, or null. far: a place the walk asked did not look at — a big lot's, out of the room walked —, taken as good)
  function fitItem(plan, it) {
    const own = new Map(); let any = 0; const D = ITEMS[it.kind] || {};
    for (const sp of it.spots) {
      if (sp.on) continue; if (sp.far) { sp.ok = 1; any = 1; own.set(sp.use, (own.get(sp.use) || 0) + 1); continue; }
      const pt = fitStand(plan, it.lv, sp.x, sp.z, it.niche || flat(it) ? null : it.parts && it.parts.length ? it.parts : it.r);
      // (a place of use one stands at — behind the counter, at the fire —: where the whole body takes it from; the way onto a
      // piece, where the feet stand — the body is laid in its bed, and sits on a bench from a stride off: interact.js)
      sp.ok = pt && (APPROACH[sp.use] || rimNear(plan, it.lv, pt[0], pt[1])) ? 1 : 0; if (pt) { sp.x = pt[0]; sp.z = pt[1]; any = 1; } own.set(sp.use, (own.get(sp.use) || 0) + sp.ok);
    }
    for (const sp of it.spots) if (sp.on) { sp.ok = any; own.set(sp.use, (own.get(sp.use) || 0) + any); }
    if (it.noite && !any) return 'acesso'; // (a mat of the night nobody gets to sleeps nobody)
    for (const [use, n] of own) if (!APPROACH[use] && n < Math.max(1, (D.min && D.min[use]) || 1)) return use;
    return null;
  }
  function* fitBodyG(plan, E, big) {
    for (const M of plan.marks || []) {
      let any = 0; for (const q of M.pts) { const pt = fitStand(plan, M.lv, q.x, q.z, null); q.ok = pt && rimNear(plan, M.lv, pt[0], pt[1]) ? 1 : 0; if (pt) { q.x = pt[0]; q.z = pt[1]; } if (q.ok) any = 1; }
      if (!any) E.push(`o corpo não fica nos lugares de ${M.use} (piso ${M.lv})`);
    }
    let n = 0; for (const it of plan.items) { if (big && ++n % 24 === 0) yield; const use = fitItem(plan, it); if (use) E.push(`o corpo não fica em ${ITEMS[it.kind].name.toLowerCase()} (${use}, piso ${it.lv})`); }
    for (const s of plan.stairs) {
      if (s.kind === 'degraus') continue;
      const a = fitLanding(plan, s, s.lv0, s.a, -1), b = fitLanding(plan, s, s.lv1, s.b, 1);
      if (a) s.a = a; else E.push(`o corpo não cabe no pé do lance (piso ${s.lv0})`);
      if (b) s.b = b; else E.push(`o corpo não cabe no topo do lance (piso ${s.lv1})`);
    }
  }
  // (where the rim of the body stands at a flight's end: on open floor — a flight's cells beyond its footprint too, the grid's
  // rounding, as the body walks them (Space.indoor) —, never in the footprint of a flight on the storey it goes up from, to the
  // centimetre as the body has it (Avatar's solidAt): the body takes a flight whole, from its foot — L-391)
  const LAND = c => c === C.FLOOR || c === C.DOOR || c === C.STAIR || c === C.HATCH;
  const inFlight = (plan, lv, x, z) => plan.stairs.some(s => s.kind !== 'degraus' && s.lv0 === lv && x > s.r[0] && x < s.r[2] && z > s.r[1] && z < s.r[3]);
  // (on the ground storey of an open ground the world walks across — the square, the fair —, out of its floor is the street's,
  // as the feet have it: L-410 — the foot of the rostra at the lot's edge)
  const streetOf = (plan, lv) => openEdge(plan, lv);
  const landsRim = (plan, lv, x, z) => { const cr = crawl(plan, lv), og = streetOf(plan, lv); return RIM9.every(([dx, dz]) => { const X = x + dx * BODY.r, Z = z + dz * BODY.r; const c = codeAt(plan, lv, X, Z); return (LAND(c) || (cr && c === C.LOWROOF) || (og && c === C.OUT)) && !inFlight(plan, lv, X, Z); }); };
  // (a flight's end where the body stands: the foot where the body takes the flight from — Avatar's atFoot: before its first
  // step, up to 0.7 m, across its width —, its rim off the flight; the top: its point, then along the flight's line away from
  // it and back onto its last steps, and across it — within its width, or a side step off it: where the floor beyond a
  // flight's top is shallower than the body, one steps off it sideways —; the nearest first, where the rim stands (landsRim)
  // and the door reaches)
  const VOLTA = {}, emVolta = half => { // (the points round such an end, the nearest first: the same for every flight so wide, made once)
    if (VOLTA[half]) return VOLTA[half]; const cands = [];
    for (let t = -0.35; t <= BODY.fit + 1e-9; t += 0.05) for (let l = -half; l <= half + 1e-9; l += 0.05) cands.push([Math.hypot(t, l), t, l]);
    return (VOLTA[half] = cands.sort((A, B2) => A[0] - B2[0] || A[1] - B2[1] || A[2] - B2[2]));
  };
  function fitLanding(plan, s, lv, p0, out) {
    const F = out > 0 ? In.topoDe(s) : In.peDe(s); const [du, dv] = F.dir; const cu = -dv, cv = du; const half = (s.w || 0.8) / 2 + BODY.r + 0.15;
    const ok = (x, z) => landsRim(plan, lv, x, z) && reachedNear(plan, plan.reach || {}, lv, [x, z], 0.3);
    // (the foot only where the body takes the flight from: before its first step, from a rim off it to 0.7 m, across its width)
    const r = F.r, e0 = du ? (du > 0 ? r[0] : r[2]) : (dv > 0 ? r[1] : r[3]), mid = du ? (r[1] + r[3]) / 2 : (r[0] + r[2]) / 2, hw = (s.w || 0.8) / 2 + 0.05;
    const win = (x, z) => { if (out > 0) return true; const e = du ? (du > 0 ? e0 - x : x - e0) : (dv > 0 ? e0 - z : z - e0); return e >= BODY.r - 1e-9 && e < 0.7 && Math.abs(du ? z - mid : x - mid) <= hw + 1e-9; };
    for (const [, t, l] of emVolta(half)) { const x = r2(p0[0] + out * du * t + cu * l), z = r2(p0[1] + out * dv * t + cv * l); if (win(x, z) && ok(x, z)) return [x, z]; } // (the point as the plan keeps it: to the centimetre)
    // (a foot whose place is narrower than those steps: every 2 cm along it and 5 cm across it, from its middle)
    if (out < 0) { const fc = [];
      for (let k = 0; BODY.r + k * 0.02 < 0.7 - 1e-9; k++) for (let q = -Math.floor(hw / 0.05); q * 0.05 <= hw + 1e-9; q++) { const e = BODY.r + k * 0.02, l = q * 0.05; const x = du ? e0 - du * e : mid + l, z = du ? mid + l : e0 - dv * e; fc.push([Math.hypot(x - p0[0], z - p0[1]), x, z]); }
      fc.sort((A, B2) => A[0] - B2[0] || A[1] - B2[1] || A[2] - B2[2]);
      for (const [, x0, z0] of fc) { const x = r2(x0), z = r2(z0); if (win(x, z) && ok(x, z)) return [x, z]; } }
    return null;
  }
  // (whether the body's rim stands at a flight's end of a plan made: for the proofs and the checker)
  In.landsAt = (plan, lv, x, z) => landsRim(plan, lv, x, z);
  // the geometric report of one building's plan (Parte 7.4, D-087): each finding a FALHA (a defect) or an ESCOLHA (legitimate,
  // said with its reason) — for qa/geometria.js and for the plan the god looks at in the dev mode (int-planta.js); it only
  // reads. o.world: the building stands in a world (its entrance against the ground, the door people leave by); o.rec: the
  // record asked for; o.holding: a house whose plan does not hold, told by the family the world founds it in
  const SLOPE_MAX = { escada: 50, degraus: 45 }; // (D-086: above these, the flight is of the next class — a class that says less is a defect)
  In.report = function (b, p, o) {
    o = o || {}; const rec = o.rec || b.ip; const out = []; const F = w => out.push({ k: 'FALHA', what: w }), E = w => out.push({ k: 'ESCOLHA', what: w });
    if (!p || !p.ok) {
      const g = o.holding && TYPES[rec.t] && TYPES[rec.t].use === 'casa' ? In.holdingFam(b, rec) : null;
      if (g) E(`a família ${rec.f} não abriga a casa neste lote: o mundo a funda em ${g}`); else F(`a planta não se arma (${(p && p.errs || []).slice(0, 2).join('; ') || 'sem planta'})`);
      return out;
    }
    // (the way in: an entrance, from the street to a room; an open ground has none — it is walked on from every side)
    if (!p.entrance) F('sem entrada');
    else if (p.entrance.door < 0) { if (p.shell.kind === 'aberta') E('chão aberto, sem porta: entra-se de todo lado'); else F('a entrada sem porta'); }
    // (a building no side of which opens onto a street the world walks — the town shut it in: a wall, a cliff, the buildings
    // round it — has no way in to fit anywhere: said as such, a defect of the world round it, not of the plan's door. o.sides:
    // the proofs ask the map of regions for it; the drawing never does — it would make the world's map anew from outside)
    // (the step's word on it — or, for the proofs with no word since the world opened (a load carries none, and any change
    // of the walk anywhere ends one), the turn's own rule asked now: a side open, and the way in fits before none of them —
    // the town shut it in —, what the turn says. A warehouse of Uppsala in the generation-12 metropole, shut on three sides and
    // its steps short of the ground on the fourth, was a defect on opening and the world's choice a turn later, T-376)
    if (o.world && b.built && b.blocks && G.Space && G.Space.entryFits) { const e = G.Space.entryFits(b, In.shellOf(b)); const said = In.entrySaid(b);
      const none = !e.ok && said === undefined && o.sides && SIDES.some(s => openTiles(b, s)) && !In.fitSide(b);
      if (!e.ok && said !== false && !none) F(o.sides && !SIDES.some(s => openTiles(b, s)) ? 'sem rua: nenhum lado do prédio dá para uma rua que o mundo anda (fechado pelo que está em volta)' : `a entrada não cabe diante da porta (${e.kind}, o pé a ${e.foot} m)`);
      else if (!e.ok) E(`a entrada não cabe em lado nenhum aberto à rua (${none ? 'pela regra da' : 'dito pela'} virada do dia)`); }
    if (o.world && b.built && b.blocks && G.Vg && G.Vg.planDoor === In.planDoor) { const pd = In.planDoor(b), d = G.Vg.door(b); if (pd && (Math.abs(pd[0] - d[0]) > 1e-6 || Math.abs(pd[1] - d[1]) > 1e-6)) F('quem sai não sai pela porta da planta'); }
    // (the flights: their ends where a body stands; their class by their slope — a ladder or a steep stair a choice, said)
    for (const s of p.stairs) {
      if (s.kind === 'degraus') continue;
      if (!In.landsAt(p, s.lv0, s.a[0], s.a[1]) || !In.landsAt(p, s.lv1, s.b[0], s.b[1])) F(`o corpo não cabe no ${In.landsAt(p, s.lv0, s.a[0], s.a[1]) ? 'topo' : 'pé'} do lance ${s.lv0}→${s.lv1}`);
      const cls = s.cls || (s.kind === 'escada-de-mao' ? 'mao' : 'escada'); const deg = s.slope !== undefined ? Math.round(s.slope) : null;
      if (cls === 'mao') E(`escada de mão ${s.lv0}→${s.lv1}${deg !== null ? ` (${deg}°)` : ''}`);
      else if (cls === 'ingreme') E(`escada íngreme ${s.lv0}→${s.lv1}${deg !== null ? ` (${deg}°)` : ''}`);
      else if (deg !== null && SLOPE_MAX[cls] && deg > SLOPE_MAX[cls] + 0.5 && !s.larga) F(`${cls} de ${deg}° (mais que ${SLOPE_MAX[cls]}°: a classe não diz o lance)`);
    }
    // (each storey and each room reached from the door — a room the recipe declares restricted, a choice)
    const n = p.grid ? p.grid.n : 0, cs = p.grid ? p.grid.cs : CS; const R = p.reach || {};
    const hit = (lv, r) => { const g = R[lv]; if (!g) return false; for (let z = Math.max(0, Math.floor(r[1] / cs)); z <= Math.min(n - 1, Math.floor(r[3] / cs)); z++) for (let x = Math.max(0, Math.floor(r[0] / cs)); x <= Math.min(n - 1, Math.floor(r[2] / cs)); x++) if (g[z * n + x]) return true; return false; };
    for (const l of p.levels) { const rooms = p.rooms.filter(m => m.lv === l.lv); if (!rooms.length) continue; if (!rooms.some(m => hit(l.lv, m.r))) { if (rooms.every(m => m.restrito)) E(`piso ${l.lv} restrito`); else F(`piso ${l.lv} (${l.kind}) que a porta não alcança`); } }
    for (const m of p.rooms) if (!hit(m.lv, m.r)) { if (m.restrito) E(`cômodo ${m.fn} restrito (piso ${m.lv})`); else if (p.levels.some(l => l.lv === m.lv)) F(`cômodo ${m.fn} (piso ${m.lv}) que a porta não alcança`); }
    // (a cellar: its headroom — 1.8 m at least where one walks in it)
    for (const l of p.levels) if (l.kind === 'porao' && l.h !== undefined && l.h < 1.8 - 1e-6) F(`porão com ${l.h.toFixed(2)} m de pé-direito`);
    // (the places of use: each use of each piece with a place where a body is)
    for (const it of p.items) { const uses = [...new Set(it.spots.map(q => q.use))].filter(u => u !== 'acesso' && u !== 'entrar'); for (const u of uses) if (!it.spots.some(q => q.use === u && q.ok)) F(`o corpo não fica em ${(ITEMS[it.kind] || {}).name || it.kind} (${u}, piso ${it.lv})`); }
    // (the shell inside the lot)
    const L = p.lot ? p.lot.w : 4; const sh = p.shell; const r = sh.kind === 'round' ? [sh.cu - sh.rad, sh.cv - sh.rad, sh.cu + sh.rad, sh.cv + sh.rad] : sh.r;
    if (r && (r[0] < -1e-3 || r[1] < -1e-3 || r[2] > L + 1e-3 || r[3] > L + 1e-3)) F(`a casca sai do lote (${JSON.stringify(r)} num lote de ${L} m)`);
    // (who sleeps on a floor kept for them: said by the plan)
    if (p.short) E(`${p.short} ${p.short > 1 ? 'dormem' : 'dorme'} no chão guardado da casa`);
    return out;
  };

  // ------------------------------ the signature: what makes two plans the same plan, and two families different ------------------------------
  // the graph of its spaces — storeys and their kind, rooms by what they are for, the ways between the rooms of a storey (a
  // door or an opening), the ways up between storeys (a stair or a ladder, from whichever room of the storey it rises: that
  // is a variation of the lot, like where the door falls), the steps outside, the open spaces, the room one enters — never
  // sizes, furniture, colours, nor whether a way through has a leaf or a way up is a ladder
  function signature(plan) {
    const lab = id => (id === 'rua' ? 'rua' : (() => { const m = plan.rooms[id]; return m ? m.lv + ':' + m.fn + (m.open ? '*' : '') : '?'; })());
    const lv = plan.levels.map(l => l.lv + ':' + l.kind).join(',');
    const rooms = plan.rooms.map(m => m.lv + ':' + m.fn + (m.open ? '*' : '')).sort().join(',');
    // (the arches of one arcade are one link: how many open in it is a measure of its length, not of the structure)
    const edges = []; const arcade = new Set();
    for (const d of plan.doors) {
      const a = lab(d.rooms[0]), b = lab(d.rooms[1]); const e = [a, b].sort().join('~');
      if (d.kind === 'vao') { const k = d.wall + '|' + e; if (arcade.has(k)) continue; arcade.add(k); }
      edges.push(e);
    }
    for (const s of plan.stairs) {
      if (s.kind === 'degraus') { edges.push('degraus:' + s.lv0 + '-' + s.lv1); continue; }
      edges.push(s.lv0 + '^' + s.lv1);
    }
    edges.sort();
    const ent = plan.entrance && plan.doors[plan.entrance.door] ? lab(plan.doors[plan.entrance.door].rooms[0]) : '-';
    return `V[${lv}] R[${rooms}] E[${edges.join(',')}] in[${ent}] a${(plan.shell.annex || []).length}${plan.shell.yard ? ' y' : ''}${plan.shell.kind === 'round' ? ' o' : ''}`; // (the round hut's ring is its own: not the hall's)
  }
  In.signature = signature;

  // ------------------------------ the house left behind ------------------------------
  // a house its household gave up (empty since In.LEFT days): the same walls and rooms, the same doors; what the family takes
  // with it gone (its mats, the cradle, the clay stove, the brazier: the pieces marked leva), what is built
  // in or too heavy to carry left where it stood — the beds' frames, the hearth, the shelves, the table. A family that moves
  // in brings its own things again: the plan is the house's own once more
  In.LEFT = 2;
  function leftOf(p, b) {
    if (!p || !p.shell || !p.ok) return p;
    const o = Object.assign({}, p); o.left = 1; o.ver = p.ver + '.abandonada';
    o.items = p.items.filter(it => !ITEMS[it.kind].leva);
    let places = 0; for (const it of o.items) places += it.places || 0;
    o.cap = Object.assign({}, p.cap, { places });
    o.ok = true; o.errs = [];
    Object.defineProperty(o, '_P', { enumerable: false, value: p._P });
    // (on the very cells of the plan it was, without what was taken: a second rasterising of it in centimetres put an edge of
    // a wall on the other side of a cell's middle now and then — the top of the stair of the sobrado#6003 of the metropole a
    // wall's cell from where the body stands, in the house given up and not in the one lived in)
    gridOf(o, p._P, it => !ITEMS[it.kind].leva);
    // (and the walk from the door on those cells: the floor the things taken leave free is walked — the map kept from the house
    // lived in left it out, the back of the hut#4209 of the metropole behind the ladder, where the body walks: L-423)
    const { seen } = reachCan(p._P, it => !ITEMS[it.kind].leva); const m = turnOf(o.side, o.lot.w); o.reach = {}; for (const lv in seen) o.reach[lv] = turn(seen[lv], m);
    return o;
  }
  // ------------------------------ the ruin of a plan ------------------------------
  // what stands of a house when it falls: the walls of its ground storey, broken low (stepped over), no roof, no storey
  // above, its things gone but the rubble; the way through it open, as the world has a ruin
  function ruinOf(p, b) {
    if (!p || !p.shell) return p;
    const o = Object.assign({}, p); o.ruin = 1; o.ver = p.ver + '.ruina';
    o.levels = p.levels.filter(l => l.lv === (p.entryLv || 0)).map(l => Object.assign({}, l));
    o.walls = p.walls.filter(w => w.lv === (p.entryLv || 0)).map(w => ruinWall(b, w));
    o.holes = []; o.doors = []; o.stairs = []; o.shell = Object.assign({}, p.shell, { roof: null, eave: 0.45, floors: 1 }); o.yard = undefined;
    o.items = p.items.filter(it => it.lv === (p.entryLv || 0) && G.hash(Math.imul(b.id, 17) + it.k) < 0.35).map(it => Object.assign({}, it, { id: it.id, kind: 'entulho', name: 'Entulho', solid: 0, low: 1, h: 0.4, spots: [], store: undefined, places: 0, job: 0, fire: 0 }));
    o.rooms = p.rooms.filter(m => m.lv === (p.entryLv || 0));
    o.cap = { places: 0, jobs: 0, store: 0, seats: 0 };
    o.sig = 'ruina:' + p.sig; o.ok = true; o.errs = [];
    Object.defineProperty(o, '_P', { enumerable: false, value: p._P });
    grid(o);
    return o;
  }

  // ------------------------------ readings (pure: from anywhere, never a change to the world) ------------------------------
  In.has = b => !!(b && TYPES[b.ip ? b.ip.t : b.type]);
  In.local = (b, X, Z) => [X - b.x * TILE, Z - b.y * TILE];
  // what is at a point of a storey (metres of the lot): one of In.CELL
  In.cell = function (b, lv, x, z) {
    const p = In.plan(b); if (!p || !p.grid) return C.OUT; const g = p.grid.lv[lv]; if (!g) return C.OUT;
    const cx = Math.floor(x / CS), cz = Math.floor(z / CS); if (cx < 0 || cz < 0 || cx >= p.grid.n || cz >= p.grid.n) return C.OUT;
    return g[cz * p.grid.n + cx];
  };
  // can a body of radius r stand at (x, z) of that storey
  In.walk = function (b, lv, x, z, r) {
    const p = In.plan(b); if (!p || !p.grid) return false; r = r || 0.32; const k = [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r], [r * 0.7, r * 0.7], [-r * 0.7, r * 0.7], [r * 0.7, -r * 0.7], [-r * 0.7, -r * 0.7]];
    for (const [dx, dz] of k) { const c = In.cell(b, lv, x + dx, z + dz); if (!(c === C.FLOOR || c === C.DOOR || c === C.STAIR || c === C.HATCH)) return false; }
    return true;
  };
  // the height of the floor under a point of a storey (on a flight, between its foot and its top) — on the flight where the
  // grid has it, the cells whose middle it covers (as In.cell and In.walk read them): beside it, the storey's floor
  In.floorY = function (b, lv, x, z) { return In.floorYOf(In.plan(b), lv, x, z); };
  const onFlight = (s, x, z) => ptIn([(Math.floor(x / CS) + 0.5) * CS, (Math.floor(z / CS) + 0.5) * CS], s.r, 0);
  // (the top of the highest tread of a flight under a point — the steps a flight is made of where the recipe says them: a
  // form's, D-093 —, or -1 where it has none there: the feet on each, as they are drawn, never a slope across them)
  In.treadY = function (s, x, z) { let top = -1; for (const q of s.treads || []) if (ptIn([x, z], q.r, 0) && q.y > top) top = q.y; return top; };
  In.floorYOf = function (p, lv, x, z) {
    if (!p) return 0; const l = p.levels.find(q => q.lv === lv); const y0 = l ? l.y : 0;
    for (const s of p.stairs) {
      // (steps: from the ground outside, at 0, to the storey they serve — down into a sunken floor, up to a house on stilts;
      // on their treads where they have them)
      if (s.kind === 'degraus') { if (s.lv1 !== lv || !onFlight(s, x, z)) continue; const ty = In.treadY(s, x, z); if (ty >= 0) return ty; const len = s.dir[0] ? s.r[2] - s.r[0] : s.r[3] - s.r[1]; const t = s.dir[0] ? (s.dir[0] > 0 ? x - s.r[0] : s.r[2] - x) : (s.dir[1] > 0 ? z - s.r[1] : s.r[3] - z); return y0 * G.clamp(t / (len || 1), 0, 1); }
      if (s.lv0 !== lv || !onFlight(s, x, z)) continue; const l1 = p.levels.find(q => q.lv === s.lv1); const y1 = l1 ? l1.y : y0;
      // (a flight between two storeys with its treads said — a form's steps, the Roman stage's — on them, as the 'degraus': L-506)
      if (s.treads) { const ty = In.treadY(s, x, z); if (ty >= 0) return ty; }
      if (s.volta) return y0 + (y1 - y0) * naVolta(s, x, z);
      const len = s.dir[0] ? s.r[2] - s.r[0] : s.r[3] - s.r[1]; const t = s.dir[0] ? (s.dir[0] > 0 ? x - s.r[0] : s.r[2] - x) : (s.dir[1] > 0 ? z - s.r[1] : s.r[3] - z);
      return y0 + (y1 - y0) * G.clamp(t / (len || 1), 0, 1);
    }
    return y0 + hAt(p, lv, x, z); // (on the rows of seats, their height)
  };
  // (the height over its storey's floor at a point of a plan made, where the storey has rows of seats: plan.hgt)
  // (on a dais by its steps as they are drawn, to the centimetre, never by the cells)
  function hAt(p, lv, x, z) { const H = p && p.hgt && p.hgt[lv]; if (!H) return 0; if (p.estrados) { let y = 0; for (const q of p.estrados) if (q.lv === lv && q.y > y && x >= q.r[0] && x <= q.r[2] && z >= q.r[1] && z <= q.r[3]) y = q.y; if (y || !p.tiers) return y; } const n = p.grid.n; const cx = Math.floor(x / CS), cz = Math.floor(z / CS); return cx < 0 || cz < 0 || cx >= n || cz >= n ? 0 : H[cz * n + cx]; }
  In.hAt = hAt;
  // the world's door of a building (tiles): the point before the plan's entrance — or, when that is not open ground now, the
  // first open corner (the old rule), until the turn of the day records that the door moved. Read from the shell: the same
  // way in as the whole plan's (the shell from afar is the plan's), at a small part of its cost — the door is asked by the
  // world's step and by every frame, for every building
  const doorOf = b => { const s = In.shellOf(b); const e = s && s.entrance; if (!e || !e.out) return null; return [b.x + e.out[0] / TILE, b.y + e.out[1] / TILE]; };
  In.door = function (b) {
    const d = doorOf(b); if (d && G.W.walkableXY(d[0], d[1])) return d;
    return oldDoor(b);
  };
  function oldDoor(b) {
    const cands = [[b.x + b.w - 0.5, b.y + b.h + 0.4], [b.x + b.w + 0.4, b.y + b.h - 0.5], [b.x - 0.4, b.y + 0.5], [b.x + 0.5, b.y - 0.4]];
    for (const c of cands) if (G.W.walkableXY(c[0], c[1])) return c;
    const n = G.W.nearestLand(b.x + b.w / 2, b.y + b.h / 2, 4); return n || cands[0];
  }
  // the furniture that keeps things, as C1's store reads it: [{ id, kind, keys: [goods] | '*', cap, slot, dep, sale }] — the
  // house's pantry (food), its chest and niches (goods; the coins have no limit), a building's shelves, a people's bays; cap
  // is the piece's whole room, shared by the goods it takes; sale: the selling piece's number, the one bizSpot(b, sale) reads
  const KEYS = { pantry: ['food'], inv: '*', stock: '*' };
  // (the pieces sold across — a stall, a shop's stall, a counter —, in the plan's order: the number is the merchant's slot)
  const sellsOf = p => p.items.filter(it => it.spots.some(sp => sp.use === 'vender') && it.spots.some(sp => sp.use === 'comprar'));
  // (kept by the record's key, like the shell: the plan may leave its cache — a city has more buildings than it holds —
  // without the world's step making it again at every delivery; read-only, the same list for the same record)
  const stores = new Map();
  G.worldHooks.push(() => stores.clear());
  In.depotStores = function (b) {
    if (!b || !b.ip || !TYPES[b.ip.t]) return null;
    const key = planKey(b, b.ip); const c = stores.get(b.id); if (c && c.key === key) return c.out;
    const p = In.plan(b); let out = null;
    if (p && p.ok) {
      const sells = sellsOf(p); out = [];
      for (const it of p.items) {
        if (!it.store) continue; const st = it.store; const keys = st.goods ? Object.freeze(st.goods.slice()) : KEYS[st.key] || '*'; const sale = sells.indexOf(it);
        out.push(Object.freeze({ id: it.id, kind: it.kind, keys, cap: st.cap, slot: it.k, dep: st.dep, sale: sale < 0 ? null : sale }));
      }
      Object.freeze(out);
    }
    stores.set(b.id, { key, out }); if (stores.size > In.SHELLS) stores.delete(stores.keys().next().value);
    return out;
  };
  // the door the world's people use (tiles, before the plan's own door, on open ground), or null — where the plan's own is
  // not on open ground (the people's door then the first old corner open, Vg.door). Never a door onto a pocket of ground shut
  // in between walls and buildings, smaller than the biggest ground round the building: whoever came out there would be shut
  // in (a court's door that faced a single tile between two buildings; a wall laid round the street before a door, until the
  // turn of the day moves it: L-216) — there the first of the old corners on that ground, never one the pocket took (the
  // door's own tile is one of them). Judged in the world's step by the map of reach; what is drawn reads the step's last
  // answer for the same record and the same ground — a drawing never rebuilds the map (the world is the same with or without
  // anyone looking)
  const doorSaid = new Map();
  G.worldHooks.push(() => doorSaid.clear());
  const CORNERS = b => [[b.x + b.w - 0.5, b.y + b.h + 0.4], [b.x + b.w + 0.4, b.y + b.h - 0.5], [b.x - 0.4, b.y + 0.5], [b.x + 0.5, b.y - 0.4]];
  // (a building with no plan of its own — a dock, a well, a field —: its people's door is the first of the old corners on the
  // biggest ground round it, never one a pocket took, as a plan's door off the street; with no corner on it, the first corner
  // open, as ever (Vg.door). The dock of Delfos, in the metrópole of the 12th generation, stands at the foot of a cliff, and its
  // first corner was a pocket of three tiles the cliff shuts in: whoever walked to its door found no way — L-478. Judged in the
  // world's step; out of it, the step's last answer for the same ground, or the same rule on the map of reach as the step last
  // built it — never a map built for a drawing)
  const cornerKey = b => 'n:' + b.type + ':' + b.x + ',' + b.y + ',' + b.w + ',' + b.h + ':' + (G.S.walkVer || 0) + ':' + (G.S.typeVer || 0);
  function openCorner(b) {
    const key = cornerKey(b); const m = doorSaid.get(b.id); if (m && m.key === key) return m.d;
    const L = G.inSim ? G.W.reachIds() : G.W.reachNow(); if (!L) return null;
    const big = bigGround(b, L); const out = CORNERS(b).find(c => onStreet(b, c[0], c[1], L, big)) || null;
    if (G.inSim) { doorSaid.set(b.id, { key, d: out }); if (doorSaid.size > In.SHELLS) doorSaid.delete(doorSaid.keys().next().value); }
    return out;
  }
  // (the step's last answer for a building with no plan, while the ground is the same — for the checker; undefined when the step
  // has not asked since)
  In.cornerSaid = function (b) { const m = b && !b.ip && doorSaid.get(b.id); return m && m.key === cornerKey(b) ? m.d : undefined; };
  In.planDoor = function (b) {
    if (!b.ip && !In.TYPES[b.type]) return openCorner(b);
    const d = doorOf(b); if (!d || !G.W.walkableXY(d[0], d[1])) return null;
    const S = G.S; const key = planKey(b, b.ip) + ':' + (S.walkVer || 0) + ':' + (S.typeVer || 0);
    if (!G.inSim) { const m = doorSaid.get(b.id); return m && m.key === key ? m.d : d; }
    const L = G.W.reachIds(), big = bigGround(b, L);
    const out = onStreet(b, d[0], d[1], L, big) ? d : CORNERS(b).find(c => onStreet(b, c[0], c[1], L, big)) || null;
    doorSaid.set(b.id, { key, d: out }); if (doorSaid.size > In.SHELLS) doorSaid.delete(doorSaid.keys().next().value);
    return out;
  };
  // (the step's last answer for a building, while its record and the ground are the same — for the checker; undefined when
  // the step has not asked since)
  In.doorSaid = function (b) { const m = b && b.ip && doorSaid.get(b.id); const S = G.S; return m && m.key === planKey(b, b.ip) + ':' + (S.walkVer || 0) + ':' + (S.typeVer || 0) ? m.d : undefined; };
  // where the one who sells and the one who buys stand at a building's slot-th selling piece (a stall, a shop's stall, a
  // counter): tiles of the world, the storey, the piece — for C1's G.Biz.spot; null when the building has no such piece
  // (a slot beyond the pieces the plan has gets none: that merchant keeps the place he has today, before the building)
  In.bizSpot = function (b, slot) {
    const p = In.plan(b); if (!p || !p.ok) return null;
    const sells = sellsOf(p); slot = slot | 0; if (slot < 0 || slot >= sells.length) return null;
    const it = sells[slot]; const at = use => { const sp = it.spots.find(q => q.use === use); return [b.x + sp.x / TILE, b.y + sp.z / TILE]; };
    return { seller: at('vender'), buyer: at('comprar'), inside: true, lv: it.lv, item: it.id, n: sells.length };
  };
  In.slots = function (b, use) { const p = In.plan(b); if (!p) return []; const out = []; for (const it of p.items) for (const sp of it.spots) if (!use || sp.use === use) out.push({ item: it, spot: sp }); return out; };
  In.stores = function (b) { const p = In.plan(b); return p ? p.items.filter(it => it.store) : []; };
  In.capacity = function (b) { const p = In.plan(b); return p ? p.cap : null; };

  // ------------------------------ the places: who is where inside (D-085) ------------------------------
  // Everyone the world has inside a building is at one place of its plan — in a bed, on a seat, at the bench of a trade, by the
  // fire, on the floor — and every place holds one person: only here are the places given out (rule 29). Derived from the
  // world as it stands — who is inside, asleep, at which task, what each household wants (the rules the owners of the life
  // inside register: In.placeRule, In.bedRule) — and from the plan: never stored, the same answer for the same world, asked by
  // the world's step and by the drawing alike. The plan's places are kept by the record (a city has more buildings than the
  // plans' cache holds: the step never makes a plan again only for this)
  In.SIT_H = 0.5; // (the hips of one seated over the feet, as the 3D seats people: people3d.js 'sit' — qa/lugares.js checks it)
  const APPROACH = { acesso: 1, entrar: 1 }; // (where one stands to get onto a piece: no place of its own)
  // the state the 3D shows at a place by its use (a household's rule may say another: In.placeRule's st)
  const USE_ST = In.USE_ST = { falar: 'talk', atuar: 'talk', lutar: 'fight', discursar: 'talk', conversar: 'talk', ouvir: 'idle', topo: 'idle', ler: 'sit', deitar: 'sleep', sentar: 'sit', trono: 'sit', corte: 'sit', cabeceira: 'sit', conselho: 'sit', comer: 'eat', cozinhar: 'cook', assar: 'cook', aquecer: 'rest', cuidar: 'low', tecer: 'sit', trabalhar: 'interact', forjar: 'swing', martelar: 'swing', temperar: 'low', tornear: 'sit', cozer: 'low', lavrar: 'sit', fundir: 'low', cortar: 'swing', pendurar: 'interact', escrever: 'sit', remendar: 'low', oficiar: 'interact', ofertar: 'pray', rezar: 'pray', armar: 'interact', treinar: 'fight', banhar: 'sit', alimentar: 'low', despir: 'interact', mexer: 'interact', audiencia: 'idle', beber: 'low', vender: 'talk', comprar: 'talk', conferir: 'interact', entregar: 'interact', guardar: 'interact', pegar: 'low', assistir: 'sit' };
  const LYING = { sleep: 1, sick: 1 }, SEATED = { sit: 1, eat: 1, rock: 1, sittalk: 1 }, LOW_SEAT = { rest: 1, pray: 1, eatg: 1, rockg: 1 };
  const ON_GROUND = { sit: 'rest', sittalk: 'rest', eat: 'eatg', rock: 'rockg' }; // (a seated state, where there is no seat)
  // (the words the drawing read before st — B3.openPlace's pose: one sitting on the ground is 'no chão', which it has not got,
  // never 'sentado' on a seat that is not there)
  const poseWord = (st, job) => (LYING[st] ? 'deitado' : SEATED[st] ? 'sentado' : LOW_SEAT[st] ? 'no chão' : job ? 'trabalhando' : 'de pé');
  // the height of the root of one at a place, over its storey's floor — the 3D's root, the body's feet: on the floor by a piece;
  // lying, on what one lies on; seated, the hips on the seat (In.SIT_H over the feet); kneeling or on the ground, on its top
  In.rootY = function (it, sp, st) {
    if (!sp) return 0; if (!sp.on) return sp.fy || 0; // (standing by a piece: on the floor — of a dais, its top or its step)
    if (it.sobre) { const o = In.rootY(Object.assign({}, it, { sobre: 0 }), sp, st); return r2(o + (it.y || 0)); } // (a piece on a dais: the same, that much higher)
    if (it.tier) return SEATED[st] ? Math.max(0, it.h - In.SIT_H) : it.h; // (on a row of seats: its top the seat)
    if (it.mark) return sp.y || 0; // (at a place with no piece: on its floor)
    const D = ITEMS[it.kind] || {};
    if (LYING[st]) return D.lie !== undefined ? D.lie : D.h || 0;
    if (SEATED[st]) return Math.max(0, (D.seat !== undefined ? D.seat : Math.min(D.h || 0, In.SIT_H)) - In.SIT_H);
    return D.h || 0;
  };
  // (what is at a point of a storey of a plan made — metres of the lot —, and whether one stands there: a body's rim of radius r
  // on open floor — a loft crawled under its low roof —, as In.walk asks it of a building)
  const codeAt = (p, lv, x, z) => { const g = p.grid && p.grid.lv[lv]; if (!g) return C.OUT; const n = p.grid.n; const cx = Math.floor(x / CS), cz = Math.floor(z / CS); return cx < 0 || cz < 0 || cx >= n || cz >= n ? C.OUT : g[cz * n + cx]; };
  const openCode = (c, cr) => c === C.FLOOR || c === C.DOOR || c === C.HATCH || (cr && c === C.LOWROOF);
  const RIM9 = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [0.7, 0.7], [-0.7, 0.7], [0.7, -0.7], [-0.7, -0.7]];
  const standsAt = (p, lv, x, z, r) => { const cr = crawl(p, lv); return RIM9.every(([dx, dz]) => openCode(codeAt(p, lv, x + dx * r, z + dz * r), cr)); };
  In.standsAt = standsAt; // (for the proofs)
  // (where the body takes a place from — In.standFor, the controller's own reach to a place —: its whole rim on open floor,
  // reached from the door, at the point or within 0.7 m round it, ring by ring, each point rounded as it is given — the point
  // given is the point judged. A place where the feet fit and the whole body does not is no place: the seller of the
  // tavern#258 behind its counter, 0.63 m between the counter and a table — L-430)
  // (the test of one storey, its lookups made once — the same answer as standsAt(…, BODY.r) and reachedNear(…, 0.3, walled) — for the
  // 312 points of a place's rings: made point by point, they were a third of the dearest attempt of qa/plantas.js)
  const rimOn = (p, lv, raio) => { // (raio: another rim than the body's — the feet's)
    const g = p.grid && p.grid.lv[lv], s = (p.reach || {})[lv]; if (!g || !s) return () => false;
    const n = p.grid.n, cr = crawl(p, lv), R = raio || BODY.r, K = Math.ceil(0.3 / CS);
    const open = (x, z) => { const cx = Math.floor(x / CS), cz = Math.floor(z / CS); return cx >= 0 && cz >= 0 && cx < n && cz < n && openCode(g[cz * n + cx], cr); };
    return (u, v) => {
      for (let i = 0; i < RIM9.length; i++) if (!open(u + RIM9[i][0] * R, v + RIM9[i][1] * R)) return false;
      const cx = Math.floor(u / CS), cz = Math.floor(v / CS);
      for (let dz = -K; dz <= K; dz++) for (let dx = -K; dx <= K; dx++) { const x = cx + dx, z = cz + dz; if (x >= 0 && z >= 0 && x < n && z < n && s[z * n + x] && !wallBetween(g, n, u, v, (x + 0.5) * CS, (z + 0.5) * CS)) return true; }
      return false;
    };
  };
  const RINGS = []; for (let r = 0.1; r <= 0.7 + 1e-6; r += 0.05) { const L = []; for (let k = 0; k < 24; k++) { const a = k / 24 * Math.PI * 2; L.push([Math.cos(a) * r, Math.sin(a) * r]); } RINGS.push(L); }
  const rimNear = (p, lv, x, z) => { const at = rimOn(p, lv); if (at(x, z)) return true; for (const L of RINGS) for (const d of L) if (at(r2(x + d[0]), r2(z + d[1]))) return true; return false; };
  In.passable = passable; // (for the proofs: the walk's own rule on a cell of a plan's grid — itself and its four neighbours open, off a flight's corner)
  // (the places of use by which one gets onto a piece: the ones within a stride and a bit of it — the one who asks the ruler stands before
  // the dais, two metres off the throne: no way onto it. All of them where none is that near)
  const ONTO = 1.2;
  const ontoOf = it => { const off = sp => Math.hypot(Math.max(it.r[0] - sp.x, 0, sp.x - it.r[2]), Math.max(it.r[1] - sp.z, 0, sp.z - it.r[3])); const L = it.spots.filter(sp => !sp.on); const N = it.r ? L.filter(sp => off(sp) <= ONTO) : L; return N.length ? N : L; };
  // (the points round a place that fitStand tries, ring by ring: one list for all places, made once — they were a cosine and a sine each, 312 a place —, and one more
  // for each side and hand of the houses with a picture)
  const VOLTAS = {}, voltasDe = (Q, lado) => {
    const de = Q ? lado + (Q.espelho ? 1 : 0) : ''; if (VOLTAS[de]) return VOLTAS[de]; const L = [];
    // (in a house with a picture, D-1493, the points round it are as many to each quarter of the turn, and gone through from the same side of the door whatever street it
    // gives on, in its mirror from the other: with 13 or 19 of them, all from the east, a jar one could reach in a house was out of reach in its mirror)
    for (let rad = 0.05; rad <= BODY.fit + 1e-9; rad += 0.05) {
      let n = Math.max(8, Math.round(2 * Math.PI * rad / 0.05)); if (Q) n = 4 * Math.ceil(n / 4);
      for (let k = 0; k < n; k++) { const a = k / n * 2 * Math.PI; let dx = Math.cos(a) * rad, dz = Math.sin(a) * rad; if (Q) [dx, dz] = dirLoc(lado, Q.espelho ? -dx : dx, dz); L.push(dx, dz); }
    }
    return (VOLTAS[de] = L);
  };
  // where one standing at a piece stands: its place of use, or — that point on a flight, a wall, another piece, as the plan's
  // walk lets it be (a reached cell within 0.3 m of it is all the walk asks) — the nearest point within 0.4 m where the feet
  // stand on open floor the door reaches, never in the piece; null where there is none (L-282)
  // (R: the piece's rectangle — or, a piece in parts, the list of them: the L's inside is where its keeper stands)
  function fitStand(p, lv, x, z, R) {
    const Rs = !R ? [] : Array.isArray(R[0]) ? R : [R], pisa = rimOn(p, lv, BODY.feet); const good = (X, Z) => !Rs.some(q => X > q[0] && X < q[2] && Z > q[1] && Z < q[3]) && pisa(X, Z);
    if (good(x, z)) return [x, z]; const V = voltasDe(p.quadro, p.side || 'S');
    for (let i = 0; i < V.length; i += 2) { const X = r2(x + V[i]), Z = r2(z + V[i + 1]); if (good(X, Z)) return [X, Z]; }
    return null;
  }
  In.fitStand = fitStand; // (for the proofs)
  // the walk from the way in, in metres, on the plan's own cells for a body (passable, the plan's walk): from the cells just
  // inside the door — as the plan's walk starts —, to the four neighbours a quarter metre away and the diagonal ones (never
  // across a corner), up and down the flights by their length. For each storey the metres to each cell (Infinity where the door
  // does not reach) and the cell it came from (the storey and the cell: the way back)
  // (from: a point of a storey to walk from — { lv, x, z, y, D }, where the body stands, y the height of the floor there: a dais, a row of
  // seats; D the metres from the way in, for the walk to begin on the floor the door reaches, not in a pocket behind the piece —, instead of
  // the way in: In.walkBetween)
  function* walkFieldG(p, from) {
    const n = p.grid.n; const D = {}, FL = {}, FC = {}; let nset = 0;
    // (the metres in doubles: in floats the heap's sums no longer equal what was kept and the cells would be passed over)
    for (const l of p.levels) { D[l.lv] = new Float64Array(n * n).fill(Infinity); FL[l.lv] = new Int8Array(n * n).fill(-99); FC[l.lv] = new Int32Array(n * n).fill(-1); }
    const e = from || p.entrance; if (!e) return { n, D, FL, FC };
    // (a heap of the cells to settle, the nearest on top)
    const hc = [], hl = [], hk = []; const up = i => { while (i) { const j = (i - 1) >> 1; if (hc[j] <= hc[i]) break; for (const A of [hc, hl, hk]) { const t = A[i]; A[i] = A[j]; A[j] = t; } i = j; } };
    const down = i => { for (;;) { const a = 2 * i + 1, c2 = a + 1; let m = i; if (a < hc.length && hc[a] < hc[m]) m = a; if (c2 < hc.length && hc[c2] < hc[m]) m = c2; if (m === i) return; for (const A of [hc, hl, hk]) { const t = A[i]; A[i] = A[m]; A[m] = t; } i = m; } };
    const push = (c, lv, k, fl, fc) => { if (!D[lv] || c >= D[lv][k]) return; D[lv][k] = c; FL[lv][k] = fl; FC[lv][k] = fc; hc.push(c); hl.push(lv); hk.push(k); up(hc.length - 1); };
    const pass = (lv, x, z) => passable(p, lv, x, z);
    const lv0 = e.lv || 0; const [ex, ez] = cellAt(p, [e.x, e.z]);
    const HG = p.hgt || {}; const onto = (lv, k) => floorStep(HG[lv], k), y0 = e.y || 0, D0 = from && from.D ? from.D[lv0] : null, ali = from ? k => (!D0 || D0[k] < Infinity) && (!HG[lv0] || Math.abs(HG[lv0][k] - y0) <= BODY.step + 1e-6) : k => onto(lv0, k);
    // (the first cells: those within 1.25 m the way in sees in a straight line — never round the corner of the doorway's wall: the
    // first leg of the way drawn from the door went through the jamb, L-1920)
    // (no cell in sight — a way in on the threshold's own line —: the cells within 1.25 m, as before)
    const ep = [e.x, e.z];
    for (const seen of [true, false]) {
      for (let dz = -5; dz <= 5; dz++) for (let dx = -5; dx <= 5; dx++) { const x = ex + dx, z = ez + dz; if (Math.hypot(dx, dz) * CS <= 1.25 && pass(lv0, x, z) && ali(z * n + x) && (!seen || dx * dx + dz * dz <= 2 || sight(p, lv0, ep, [(x + 0.5) * CS, (z + 0.5) * CS], In.THRESH))) push(Math.hypot((x + 0.5) * CS - e.x, (z + 0.5) * CS - e.z), lv0, z * n + x, -100, -1); }
      if (hc.length) break;
    }
    // (the flights: from a cell beside one end to the other end, the flight's length)
    const lvY = lv => { const l = p.levels.find(q => q.lv === lv); return l ? l.y : 0; };
    const links = p.stairs.filter(s => s.kind !== 'degraus').map(s => ({ s, f: cellAt(p, s.a), t: cellAt(p, s.b), len: Math.hypot(s.volta ? 2 * s.volta.run : s.dir[0] ? s.r[2] - s.r[0] : s.r[3] - s.r[1], lvY(s.lv1) - lvY(s.lv0)) + (s.volta ? 1.5 : 0.8) }));
    const N8 = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, Math.SQRT2], [-1, 1, Math.SQRT2], [1, -1, Math.SQRT2], [-1, -1, Math.SQRT2]];
    while (hc.length) {
      if ((++nset & 8191) === 0) yield; // (a big plan's walk made a little at a time by the pump: T-432)
      const c = hc[0], lv = hl[0], k = hk[0]; const lc = hc.pop(), ll = hl.pop(), lk = hk.pop(); if (hc.length) { hc[0] = lc; hl[0] = ll; hk[0] = lk; down(0); }
      if (c > D[lv][k]) continue; const x = k % n, z = (k - x) / n; const H = p.hgt && p.hgt[lv];
      for (const [dx, dz, w] of N8) { const X = x + dx, Z = z + dz; if (!pass(lv, X, Z) || (dx && dz && (!pass(lv, x + dx, z) || !pass(lv, x, z + dz))) || !stepOK(H, k, Z * n + X)) continue; push(c + w * CS, lv, Z * n + X, lv, k); }
      for (const L of links) {
        if (lv === L.s.lv0 && Math.abs(x - L.f[0]) <= 2 && Math.abs(z - L.f[1]) <= 2) for (let dz = -2; dz <= 2; dz++) for (let dx = -2; dx <= 2; dx++) { const X = L.t[0] + dx, Z = L.t[1] + dz; if (pass(L.s.lv1, X, Z) && onto(L.s.lv1, Z * n + X)) push(c + L.len + Math.hypot(dx, dz) * CS, L.s.lv1, Z * n + X, lv, k); }
        if (lv === L.s.lv1 && Math.abs(x - L.t[0]) <= 2 && Math.abs(z - L.t[1]) <= 2) for (let dz = -2; dz <= 2; dz++) for (let dx = -2; dx <= 2; dx++) { const X = L.f[0] + dx, Z = L.f[1] + dz; if (pass(L.s.lv0, X, Z) && onto(L.s.lv0, Z * n + X)) push(c + L.len + Math.hypot(dx, dz) * CS, L.s.lv0, Z * n + X, lv, k); }
      }
    }
    return { n, D, FL, FC };
  }
  function walkField(p) { return run(walkFieldG(p)); }
  // (the metres of the walk to a point of a storey: the best cell within reach of it, and the step from there)
  const walkTo = (W, lv, x, z, rad) => { const d = W.D[lv]; if (!d) return Infinity; const n = W.n; const cx = Math.floor(x / CS), cz = Math.floor(z / CS); const k = Math.ceil(rad / CS); let best = Infinity;
    for (let dz = -k; dz <= k; dz++) for (let dx = -k; dx <= k; dx++) { const X = cx + dx, Z = cz + dz; if (X < 0 || Z < 0 || X >= n || Z >= n) continue; const m = d[Z * n + X]; if (m === Infinity) continue; const s = Math.hypot((X + 0.5) * CS - x, (Z + 0.5) * CS - z); if (s <= rad + CS && m + s < best) best = m + s; }
    return best; };
  // (the cell a walk to a point ends at, and the metres to the point by it — [the cell, the metres, seen from the point], or null —: of the cells near the point that see
  // it — the next ones, or in a straight line but for the last steps, In.STAND: the last leg never goes round a corner, L-1920 — within a step of its
  // floor, the one the walk comes to first; then of those a little farther — a standing point wedged between two pieces —; then any. One rule for
  // the metres and for the line of the way, In.pathIn: measured to the nearest floor, a shelf against a thin wall was in the next room, three
  // metres short, and a row of a theatre in the row below, L-2289)
  function fimDe(p, W, lv, x, z) {
    const D = W.D[lv]; if (!D) return null; const n = W.n, gx = Math.floor(x / CS), gz = Math.floor(z / CS), at = [r2(x), r2(z)]; // (to the centimetre, as the line has them: by a hair more it went through a stool's corner)
    for (const [ve, R] of FIM) {
      let end = -1, eb = Infinity;
      for (let dz = -R; dz <= R; dz++) for (let dx = -R; dx <= R; dx++) { const X = gx + dx, Z = gz + dz; if (X < 0 || Z < 0 || X >= n || Z >= n) continue; const m = D[Z * n + X]; if (m === Infinity) continue; const s = m + Math.hypot((X + 0.5) * CS - x, (Z + 0.5) * CS - z);
        if (s < eb && (!ve || (dx * dx + dz * dz <= 2 && In.steps(p, lv, gx, gz, X, Z)) || sight(p, lv, at, [r2((X + 0.5) * CS), r2((Z + 0.5) * CS)], In.STAND))) { eb = s; end = Z * n + X; } }
      if (end >= 0) return [end, eb, ve];
    }
    return null;
  }
  // where one of the world stands to get onto a place on a piece, and off it (In.beside): one point of a place, for whoever comes and goes — the
  // metres of the walks, the line of the way and the drawing have the same. Of the piece's standing points, where the feet stand (fitItem), the ones
  // the walk from the door ends at in a straight line first; the nearest to the place — one gets onto a bench by one's seat, into a bed by one's
  // side —; of those as near, a hand's breadth, the one it comes to first: by the body's own rule (dePe: its whole rim) a stool at a table had only
  // the side away from it, and one walked round it, through its corner. None the walk comes to: the body's
  const chegadas = new WeakMap(); // (the walk's end at each standing point of a piece, once a piece)
  function aoLado(p, pl) {
    const it = pl.it; let L = chegadas.get(it); if (!L) { const W = fieldOf(p), way = ontoOf(it); L = it.spots.map(sp => (sp.on || !sp.ok || !way.includes(sp) ? null : fimDe(p, W, it.lv, sp.x, sp.z))); chegadas.set(it, L); }
    const longe = sp => Math.hypot(sp.x - pl.x, sp.z - pl.z), ve = L.some(q => q && q[2]); let lim = Infinity, best = Infinity, r = null;
    it.spots.forEach((sp, j) => { if (L[j] && (L[j][2] || !ve)) lim = Math.min(lim, longe(sp) + 0.1); });
    it.spots.forEach((sp, j) => { if (!L[j] || (ve && !L[j][2]) || longe(sp) > lim) return; const m = L[j][1] + longe(sp); if (m < best - 1e-6) { best = m; r = [sp.x, sp.z]; } });
    return r || dePe(p, pl, pl.x, pl.z);
  }
  const FIM = [[true, 2], [true, 3], [false, 2]], walkVe = (p, W, lv, x, z) => { const q = fimDe(p, W, lv, x, z); return q ? q[1] : Infinity; };
  // the places of a plan, made once a record — never the plan itself, which its cache lets go: every piece's places of use but
  // where one stands to get onto it (APPROACH), each usable (ok) where one stands at it (fitStand) — a place on the piece, where
  // one stands at one of its standing points —, with the metres of the walk to it from the way in; the floor where one stands,
  // the floor where one lies (the rooms where people sleep first), with no piece; the jail's cells
  const tables = new Map(); G.worldHooks.push(() => tables.clear());
  function tableOf(b) {
    if (!b || !b.ip || !TYPES[b.ip.t]) return null;
    const key = planKey(b, b.ip); const c = tables.get(b.id); if (c && c.key === key) return c.t;
    const p = In.plan(b); const t = p && p.ok && p.grid ? makeTable(p) : null;
    keepTable(b.id, key, t); return t;
  }
  function keepTable(id, key, t) { tables.set(id, { key, t }); if (tables.size > In.SHELLS) tables.delete(tables.keys().next().value); }
  function tableReady(b) { const c = tables.get(b.id); return !!(c && b.ip && c.key === planKey(b, b.ip)); }
  In.tableReady = tableReady; // (for the proofs)
  In.table = tableOf; // (for the proofs and the drawing of the plan)
  const SLEEP_FN = { leitos: 0, quarto: 0, sobrado: 0, cela: 0, lar: 1, salao: 1, anexo: 2, galeria: 2, frente: 3 };
  // the floors of a plan made where a body lies (lying on the floor): a body's length and width of open floor — not a
  // doorway, a hatch, a flight; a round room's ring keeps out of its circle —, its head to the nearer wall: where no one stands
  // to use a piece first (keep: the standing places, [lv, x, z] — a sleeper on the floor before the table or the bed's side
  // keeps it from who would use it), in the rooms where people sleep first, along a wall first; reached from the door. A body's
  // root a little toward the head, as the 3D lays a sleeper — the head 0.62 m behind it, the feet 0.86 before
  // (the body's own length — BODY.h, 1.75 m —: the 1.9 m of before asked a fifth of a metre past the head and the feet of the
  // one laid there, 1.48 m, and a floor of 1.85 held nobody — D-197)
  const EATS = it => { const D = ITEMS[it.kind]; return !!(D && D.min && D.min.comer); };
  function lieRects(p, keep) {
    const seen = p.reach || {}; const lie = [], mats = p.items.filter(it => it.noite);
    // (not the places before where the household eats — its catalogue's min of «comer» —: by night nobody eats, and who the
    // beds leave out lies there, at the feet of the bench — D-196)
    if (!keep) { keep = []; for (const it of p.items) { if (EATS(it)) continue; for (const sp of it.spots) if (!sp.on && sp.ok) keep.push([it.lv, sp.x, sp.z]); } }
    const inUse = (lv, R) => keep.some(([l, x, z]) => l === lv && x > R[0] - BODY.feet && x < R[2] + BODY.feet && z > R[1] - BODY.feet && z < R[3] + BODY.feet);
    // (open floor, flat: on rows of seats nobody lies)
    const allOpen = (lv, R) => { const cr = crawl(p, lv); for (let z = R[1] + CS / 2; z < R[3]; z += CS) for (let x = R[0] + CS / 2; x < R[2]; x += CS) { const c = codeAt(p, lv, x, z); if (!(c === C.FLOOR || (cr && c === C.LOWROOF)) || hAt(p, lv, x, z)) return false; } return true; };
    for (const m of p.rooms) {
      const r = m.r; const rank = SLEEP_FN[m.fn] !== undefined ? SLEEP_FN[m.fn] : 4;
      for (const [w, d] of [[0.7, BODY.h], [BODY.h, 0.7]]) for (let x = r[0] + 0.05; x + w <= r[2] - 0.05 + 1e-6; x += 0.25) for (let z = r[1] + 0.05; z + d <= r[3] - 0.05 + 1e-6; z += 0.25) {
        const R = [r2(x), r2(z), r2(x + w), r2(z + d)]; if (!allOpen(m.lv, R)) continue;
        if (mats.length && mats.some(it => it.lv === m.lv && ov(it.r, R, 0.05))) continue; // (the floor of a night's mat is the mat's: its own place to lie)
        const cx = (R[0] + R[2]) / 2, cz = (R[1] + R[3]) / 2; if (!reachedNear(p, seen, m.lv, [cx, cz], 1.0) || (m.circ && m.circ[3] > 0 && !inRoomPt(m, cx, cz))) continue;
        const along = d > w; const lo = along ? R[1] - r[1] : R[0] - r[0], hi = along ? r[3] - R[3] : r[2] - R[2]; const s = lo <= hi ? 1 : -1; const f = along ? [0, s] : [s, 0];
        lie.push({ lv: m.lv, room: m.id, R, x: r2(cx - f[0] * 0.12), z: r2(cz - f[1] * 0.12), ry: r2(Math.atan2(f[0], f[1])), rank, wall: Math.min(R[0] - r[0], r[2] - R[2], R[1] - r[1], r[3] - R[3]), use: inUse(m.lv, R) ? 1 : 0 });
      }
    }
    lie.sort((a, c) => a.use - c.use || a.rank - c.rank || a.wall - c.wall || a.lv - c.lv || a.room - c.room || a.R[0] - c.R[0] || a.R[1] - c.R[1] || a.R[2] - c.R[2]);
    return lie;
  }
  // (the floors kept for k sleepers the beds leave out: of the lying floors where no one stands to use a piece, the first k
  // that do not lie on each other — and, for a house laid out for fewer as the last resort (any: P.relax) and in the round
  // hut, its floor all round the fire, after them the ones before a piece, where nobody stands at night)
  function floorBedsOf(p, k, any) {
    const out = []; if (!(k > 0)) return out;
    for (const f of lieRects(p)) { if (f.use && !any) break; if (out.some(q => q.lv === f.lv && ov(q.R, f.R, 0.05))) continue; out.push({ lv: f.lv, room: f.room, R: f.R, x: f.x, z: f.z, ry: f.ry, rank: f.rank, wall: f.wall, use: f.use, kept: 1 }); if (out.length >= k) break; }
    return out;
  }
  function makeTable(p) { return run(makeTableG(p)); }
  // (made a little at a time when the pump makes it — a yield between its parts and every so many places, the same table:
  // the Colosseum's took 0.2 to 0.7 s in one go, in the frame that asked for it, T-432)
  function* makeTableG(p) {
    const W = yield* walkFieldG(p); fields.set(p, W); const seen = p.reach || {}; const spots = []; const byUse = new Map(); const keep = []; let nk = 0;
    for (const it of p.items) {
      if ((++nk & 15) === 0) yield;
      const at = it.spots.map(sp => (sp.on || !sp.ok ? null : [sp.x, sp.z])); // (fitted when the plan was made: fitBody)
      if (!EATS(it)) for (const pt of at) if (pt) keep.push([it.lv, pt[0], pt[1]]);
      const din = at.map(pt => (pt ? walkVe(p, W, it.lv, pt[0], pt[1]) : Infinity));
      it.spots.forEach((sp, q) => {
        if (APPROACH[sp.use]) return;
        // (a place on the piece: from where one gets onto it for that place — the seat's own side of a bench of seven metres, not its nearest
        // end, L-2289 —, and the step onto it; failing that, from the nearest of its standing points)
        let pt = at[q], d = din[q]; if (sp.on) { let bq = -1; const way = ontoOf(it); for (let j = 0; j < at.length; j++) if (at[j] && way.includes(it.spots[j]) && (bq < 0 || din[j] < din[bq])) bq = j; pt = bq >= 0 ? [sp.x, sp.z] : null; d = bq >= 0 ? ate(p, W, { lv: it.lv, x: sp.x, z: sp.z, it, q }) : Infinity; }
        const e = { k: spots.length, it, q, use: sp.use, on: sp.on ? 1 : 0, lv: it.lv, x: pt ? pt[0] : sp.x, z: pt ? pt[1] : sp.z, ry: sp.ry, ok: pt ? 1 : 0, din: r2(d) };
        spots.push(e); if (e.ok) { let L = byUse.get(sp.use); if (!L) byUse.set(sp.use, L = []); L.push(e); }
      });
    }
    // (the places to watch from on the rows of seats — P.tiers —: each row a thing of its own for whoever sits on it, its places
    // and its height; usable where the door reaches it, up the aisles)
    const rows = new Map();
    yield;
    for (const se of tierSeats(p)) {
      if ((++nk & 255) === 0) yield;
      const key = se.T.id + '.' + se.k; let it = rows.get(key);
      if (!it) { it = { id: p.id + ':t' + key, kind: 'fileira', lv: se.lv, room: se.T.room, tier: 1, h: se.y, y: 0, job: 0, places: 0, spots: [] }; rows.set(key, it); }
      const ok = seatReached(p, se) ? 1 : 0; const q = it.spots.length;
      const use = se.T.use || 'assistir'; it.spots.push({ use, on: 1, x: se.x, z: se.z, ry: se.ry, y: se.y, ok });
      const e = { k: spots.length, it, q, use, on: 1, lv: se.lv, x: se.x, z: se.z, ry: se.ry, ok, din: ok ? r2(walkVe(p, W, se.lv, se.x, se.z)) : Infinity };
      spots.push(e); if (ok) { let L = byUse.get(use); if (!L) byUse.set(use, L = []); L.push(e); }
    }
    // (the places with no piece — P.marks —: each set a thing of its own, its points; usable where the body was fitted there)
    for (const M of p.marks || []) {
      const it = { id: p.id + ':m' + M.id, kind: 'marca', lv: M.lv, room: M.room, mark: 1, h: 0, y: 0, job: 0, places: 0, st: M.st, spots: [] };
      M.pts.forEach((q, j) => { const y = r2(hAt(p, M.lv, q.x, q.z)); it.spots.push({ use: M.use, on: 1, x: q.x, z: q.z, ry: q.ry, y, ok: q.ok ? 1 : 0 });
        const e = { k: spots.length, it, q: j, use: M.use, on: 1, lv: M.lv, x: q.x, z: q.z, ry: q.ry, ok: q.ok ? 1 : 0, din: q.ok ? r2(walkVe(p, W, M.lv, q.x, q.z)) : Infinity };
        spots.push(e); if (e.ok) { let L = byUse.get(M.use); if (!L) byUse.set(M.use, L = []); L.push(e); } });
    }
    const e0 = p.entryLv || 0;
    // (standing on the floor: on a half-metre lattice in each room, where a body stands and the door reaches — the entrance's
    // storey first, room by room, the middle of each first, facing it)
    const floor = [];
    for (const m of p.rooms) {
      const r = m.r; const cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2;
      for (let x = r[0] + 0.3; x <= r[2] - 0.3 + 1e-6; x += 0.5) for (let z = r[1] + 0.3; z <= r[3] - 0.3 + 1e-6; z += 0.5) {
        if ((++nk & 511) === 0) yield;
        if (m.circ && !inRoomPt(m, x, z, -0.3)) continue;
        if (!standsAt(p, m.lv, x, z, 0.25) || !reachedNear(p, seen, m.lv, [x, z], 0.3)) continue;
        const fy = hAt(p, m.lv, x, z); const f = { lv: m.lv, room: m.id, x: r2(x), z: r2(z), ry: r2(Math.atan2(cx - x, cz - z)), d: Math.hypot(x - cx, z - cz), din: r2(walkVe(p, W, m.lv, x, z)) }; if (fy) f.y = r2(fy);
        floor.push(f);
      }
    }
    floor.sort((a, c) => (a.lv === e0 ? 0 : 1) - (c.lv === e0 ? 0 : 1) || a.lv - c.lv || a.room - c.room || a.d - c.d || a.x - c.x || a.z - c.z);
    // (lying on the floor: the floors the plan keeps for whoever its beds leave out first — floorBeds —, then the others)
    const lie = (p.floorBeds || []).map(f => Object.assign({}, f, { din: r2(walkTo(W, f.lv, (f.R[0] + f.R[2]) / 2, (f.R[1] + f.R[3]) / 2, 1.0)) }));
    // (the table keeps the first 240: a key per floor, and no more asked once they are in — searching the list for each of an
    // open arena's 25 000 floors took minutes: L-495)
    const had = new Set(lie.map(q => q.lv + ':' + q.R.join())); yield; const rects = lieRects(p, keep); yield;
    for (const f of rects) { if (lie.length >= 240) break; const key = f.lv + ':' + f.R.join(); if (had.has(key)) continue; const dw = walkTo(W, f.lv, (f.R[0] + f.R[2]) / 2, (f.R[1] + f.R[3]) / 2, 1.0); if (dw !== Infinity) { had.add(key); lie.push(Object.assign(f, { din: r2(dw) })); } }
    // (a jail's cells: each one's room, its bed of straw and the place on it, its grating)
    const cells = p.rooms.filter(m => m.fn === 'cela').map(m => { const bed = p.items.find(i => i.room === m.id && i.places > 0); const door = p.doors.find(d => d.rooms.includes(m.id)); return { room: m.id, lv: m.lv, r: m.r, bed: bed ? bed.id : null, spot: bed ? bed.spots.find(q => q.use === 'deitar') || null : null, door: door ? door.id : null }; });
    const e = p.entrance;
    return { items: p.items, rows: [...rows.values()], spots, byUse, floor, lie: lie.slice(0, 240), cells, entry: e ? { lv: e.lv || 0, x: e.x, z: e.z } : null, grp: groupsOf(p) };
  }
  // (the table each seat is at — the nearest table, the long fire, within GRP_R of the seat's place on its storey —: who sits on
  // two seats of one group sits at one table; a seat at none is a group of its own. Of the plan, never of the world: D-761)
  const GRP_R = 0.75;
  const TABLE_KIND = k => /^mes(a|inha)/.test(k) || k === 'fogo-comprido';
  function groupsOf(p) {
    const out = new Map(); const tabs = p.items.filter(it => TABLE_KIND(it.kind) && it.r);
    for (const it of p.items) {
      const sp = it.spots.find(q => q.on && (q.use === 'sentar' || q.use === 'comer' || q.use === 'reclinar')); if (!sp) continue;
      let best = null, bd = sp.use === 'reclinar' ? GRP_R + 0.9 : GRP_R; // (one who reclines is an arm's length farther from the low table: a couch is of the table it lies about)
      for (const tb of tabs) { if (tb.lv !== it.lv) continue; const R = tb.r; const dx = Math.max(R[0] - sp.x, 0, sp.x - R[2]), dz = Math.max(R[1] - sp.z, 0, sp.z - R[3]); const d = Math.hypot(dx, dz); if (d < bd) { bd = d; best = tb; } }
      out.set(it.id, best ? best.id : it.id);
    }
    return out;
  }
  In.groupOf = (b, item) => { const t = b && b.ip ? tableOf(b) : null; return t && t.grp ? t.grp.get(item) || item : item; };
  const floorPts = t => t.floor, liePts = t => t.lie;
  In.walkField = walkField; // (for the proofs)
  // who the world has inside a building, by id: counted fresh in the world's step (once a part during the skip, as the head
  // counts are: G.perPart); for the drawing, once a frame for all
  const insideFresh = bid => { const out = []; for (const v of G.S.villagers.values()) if (v.inside === bid) out.push(v); out.sort((a, c) => a.id - c.id); return out; };
  const insideStep = G.perPart(insideFresh);
  let idx = null, idxAt = ''; const pmemo = new Map(); let pmAt = ''; // (and the places given out, once a frame for the drawing)
  G.worldHooks.push(() => { idx = null; idxAt = ''; pmemo.clear(); pmAt = ''; });
  function insideOf(bid) {
    if (G.inSim) return insideStep(bid);
    const k = G.S.clock + ':' + G.S.villagers.size;
    if (!idx || idxAt !== k) { idx = new Map(); idxAt = k; for (const v of G.S.villagers.values()) if (v.inside > 0) { let L = idx.get(v.inside); if (!L) idx.set(v.inside, L = []); L.push(v); } for (const L of idx.values()) L.sort((a, c) => a.id - c.id); }
    return idx.get(bid) || [];
  }
  // the rules of the life inside, by the use of the building ('casa', 'templo', 'taverna'…): fn(b, v) → what v wants there —
  // { use: [uses, the first wanted first], item: the piece it would have, or null, st: the 3D's state } — or { with: id } (a
  // child held by someone: at that one's place, no place of its own), or null (the rule has nothing to say: the default). Pure:
  // asked by the step and by the drawing, for whoever the world has inside
  const RULES = {};
  In.placeRule = function (use, fn) { if (typeof fn === 'function') RULES[use] = fn; else delete RULES[use]; };
  // the places a kind of building keeps for someone who is away from them now (D-800): fn(b) → [[item, q, who], …] — the seat of the
  // god's body at a tavern's table while its order waits there (act-taverna.js). Nobody else is given them; the one they are kept
  // for may take them back (the body's own probe, In.freeNear, leaves them out). Pure: the share-out asks it at every look
  const KEEPS = {};
  In.keepRule = function (use, fn) { if (typeof fn === 'function') KEEPS[use] = fn; else delete KEEPS[use]; };
  // the household's rule for its beds: fn(b, people, plan) → { order: [ids], pair: Map(id → id), with: Map(id → id),
  // crib: Set(ids), floor: Set(ids) } — who chooses first, who shares a double bed with whom, who sleeps with whom (a child in
  // its mother's bed), who wants the cradle, who sleeps on the floor by choice; the beds are given out here
  let BEDRULE = null;
  In.bedRule = function (fn) { BEDRULE = typeof fn === 'function' ? fn : null; };
  // a household's whole share-out, where the order of choosing does not say enough — a house of several families, each in its rooms (act-lar.js,
  // D-1501) —: fn(b, people, places) → { by, floor, with }, the same form In.beds answers, or null, and the share-out below is the house's
  let BEDSHARE = null;
  In.bedShare = function (fn) { BEDSHARE = typeof fn === 'function' ? fn : null; };
  // who may not lie in half of a bed for two beside whom: the household's judge, the one its own share-out asks (act-lar.js; rule 942) — fn(v, o, b) → true when never.
  // Asked wherever such a half goes to one: a house of one family (In.beds), a bed of nobody's (In.places), the half of one away for the night (In.hold: L-2929b)
  let BESIDE = null;
  In.besideRule = function (fn) { BESIDE = typeof fn === 'function' ? fn : null; };
  // the beds of a house go to its people by a rule (derived from who lives there, never stored): the household's rule when one
  // is registered, else the couples first, in the widest beds, then the grown, then the children by age; who is left over
  // sleeps on the floor (said, not hidden). The cradle only to a child that wants it
  const BED_OF = { governante: 0, hospede: 3, pessoal: 4, guarda: 5 };
  function bedRanks(b, places) {
    const p = In.plan(b); const of = new Map(((p && p.items) || []).map(i => [i.id, i.papel])); if (!places.some(q => of.get(q.it.id) in BED_OF)) return null;
    return new Map(places.map(q => { const k = of.get(q.it.id); return [q, k in BED_OF ? BED_OF[k] : q.it.kind === 'banco-cama' ? 2 : 1]; }));
  }
  // (two mats side by side — the long sides together, or nearly —: a couple may lie on them as on one)
  const touching = In.touching = (a, c) => { if (a.lv !== c.lv || a.room !== c.room) return false; const A = a.r, B = c.r; const du = Math.max(A[0], B[0]) - Math.min(A[2], B[2]), dv = Math.max(A[1], B[1]) - Math.min(A[3], B[3]); return (Math.abs(du) < 0.08 && -dv > 1.4) || (Math.abs(dv) < 0.08 && -du > 1.4); };
  In.beds = function (b) {
    const t = tableOf(b); if (!t) return { by: new Map(), floor: [], with: new Map(), places: [] };
    const S = G.S; const res = []; for (const v of S.villagers.values()) if (v.home === b.id) res.push(v);
    const places = [];
    for (const it of t.items) {
      const n = it.places || 0; if (!n) continue; const lie = []; it.spots.forEach((sp, q) => { if (sp.use === 'deitar') lie.push(q); }); if (!lie.length) continue;
      for (let k = 0; k < n; k++) { const q = lie[Math.min(k, lie.length - 1)]; places.push({ it, spot: it.spots[q], q, k, n, double: n === 2, crib: ITEMS[it.kind] && ITEMS[it.kind].crib ? 1 : 0 }); }
    }
    places.sort((a, c) => c.n - a.n || a.it.lv - c.it.lv || a.it.k - c.it.k || a.k - c.k);
    // (a seat of power, whose beds say whose they are — the plan's papel —: the one of who governs first, the family's beds, its sleeping
    // bench, then the guests', the household's, the guard's; who governs has it alone or with their partner, and the grown of the family
    // leave the children's beds to the children: L-2326. A house with no such word: as always)
    const ppl = res.slice(); if (BEDRULE || BEDSHARE) for (const v of insideOf(b.id)) if (v.sleeping && v.home !== b.id) ppl.push(v);
    { const r = BEDSHARE && res.length > 1 && places.length ? BEDSHARE(b, ppl, places) : null; if (r) return { by: r.by, floor: r.floor, with: r.with, places }; }
    const fila = bedRanks(b, places);
    const want = BEDRULE ? BEDRULE(b, ppl, t) || null : null;
    const pick = id => S.villagers.get(id);
    const order = want && Array.isArray(want.order) ? want.order.map(pick).filter(Boolean) : res.slice().sort((x, y) => (y.age >= 16) - (x.age >= 16) || y.age - x.age || x.id - y.id);
    const pairOf = want && want.pair instanceof Map ? want.pair : null, withW = want && want.with instanceof Map ? want.with : null;
    const crib = want && want.crib instanceof Set ? want.crib : null, flo = want && want.floor instanceof Set ? want.floor : null;
    const by = new Map(); const used = new Set(); const floor = []; const withM = new Map();
    const take = (v, pl) => { by.set(v.id, pl); used.add(pl); };
    const lord = want && want.lord ? want.lord : 0;
    const nunca = (v, q) => !!BESIDE && q.n > 1 && [...by].some(([id, o]) => o.it === q.it && o !== q && BESIDE(v, pick(id), b)); // (the other half is of one they never lie beside: L-2929b)
    const free = v => { const l = places.filter(q => !used.has(q) && !q.crib && !nunca(v, q)); if (!fila || !l.length) return l[0]; const cama = v.id === lord ? 0 : v.age >= 16 ? 2 : 1; return l.sort((x, y) => (fila.get(x) !== cama) - (fila.get(y) !== cama) || fila.get(x) - fila.get(y))[0]; };
    // (two mats of one that touch along their sides are a couple's, brought together: only where the plan has mats of the night)
    const juntas = l => { const M = l.filter(q => q.it.noite && q.n === 1); for (const a of M) { const c = M.find(o => o !== a && touching(a.it, o.it)); if (c) return [a, c]; } return null; };
    const two = l => { const a = l.find(q => l.some(o => o !== q && o.it === q.it)); return a ? [a, l.find(o => o !== a && o.it === a.it)] : null; };
    for (const v of order) {
      if (by.has(v.id) || floor.includes(v.id) || withM.has(v.id)) continue;
      if (flo && flo.has(v.id)) { floor.push(v.id); continue; }
      if (crib && crib.has(v.id)) { const c = places.find(q => !used.has(q) && q.crib); if (c) { take(v, c); continue; } }
      if (withW && withW.has(v.id)) { withM.set(v.id, withW.get(v.id)); continue; }
      const mid = pairOf ? pairOf.get(v.id) : v.partner; const mate = mid && order.find(o => o.id === mid);
      if (mate && !by.has(mate.id) && !(flo && flo.has(mate.id))) { const l = places.filter(q => !used.has(q) && !q.crib), pair = l.filter(q => q.double);
        const ab = fila ? two(pair.filter(q => fila.get(q) < 2).sort((x, y) => fila.get(x) - fila.get(y))) || two(l.filter(q => fila.get(q) === 2)) || two(pair.sort((x, y) => fila.get(x) - fila.get(y))) : two(pair) || juntas(l); if (ab) { take(v, ab[0]); take(mate, ab[1]); continue; } }
      const pl = free(v); if (!pl) { floor.push(v.id); continue; } take(v, pl);
      if (fila && v.id === lord && !fila.get(pl)) for (const q of places) if (q.it === pl.it) used.add(q); // (the bed of who governs, alone in it: nobody's other half)
    }
    return { by, floor, with: withM, places };
  };
  In.bedOf = function (v) { const b = v && G.S.buildings.get(v.home); if (!b || !b.ip) return null; const r = In.beds(b); const pl = r.by.get(v.id); return pl ? { b, item: pl.it, spot: pl.spot, q: pl.q } : null; };
  // the mats of the night of a house and whose each is, by the share-out of the beds and nothing else (regra 930): [{ it, donos: [ids], deitados:
  // [ids] }], in the plan's order — nobody's, it stays rolled up in its corner; its owner's, it is open while they lie on it (D-1491). Who lies on
  // it is who the share-out of the places put there (In.places) — a guest, a brother whose own was taken —, not its owner: it was asked
  // of the owners, and 22 mats of 53 with somebody asleep on them were said rolled up (L-2904f)
  In.esteiras = function (b) {
    const p = b && b.ip && In.plan(b); const M = ((p && p.ok && p.items) || []).filter(i => i.noite); if (!M.length) return []; const by = In.beds(b).by, em = In.places(b).by, S = G.S;
    return M.map(it => { const cama = it.de || it.id, donos = [...by].filter(([, q]) => q.it.id === cama).map(([id]) => id).sort((x, y) => x - y); return { it, donos, deitados: [...em].filter(([id, q]) => q.item === cama && (S.villagers.get(id) || {}).sleeping).map(([id]) => id).sort((x, y) => x - y), ocupada: [...em].some(([, q]) => q.item === cama) }; });
  };
  // the cells of a jail, as the world fills them (crime.js puts the prisoners in: v.jail): each one's room, its bed of straw
  // and the place on it, its grating — [] for a building with no cells
  In.cells = function (b) { const t = tableOf(b); return t ? t.cells : []; };
  // the places given out: in a fixed order, the ties by id — (0) the body's own, the place its hands took (S.avatar.use); (1) the
  // prisoners, a cell each; (2) who sleeps in a house, in its beds (In.beds: a bed of one's own, the cradle, with one's mother,
  // or on the floor, lying); (3) who works, at the place the task names (t.item, t.use; t.pose the 3D's word where the gesture is
  // not its use's — t.st is the task's step, never a pose) or at a station of the trade; (4) what
  // the household wants (In.placeRule); (5) the rest, the old way — a seat coming home, the fire, a seat —; whoever is left,
  // on the floor: standing, or lying asleep. Never two at one point (half a metre), never on a point that is no place
  const EMPTY = { by: new Map(), with: new Map() };
  const NEAR_R = 1.6; // (metres: how far from the one served the one serving may stand)
  // (walking out: G.Vg.leave's walk from one's place to the door, the world's clock it ends at — the person still inside, D-765)
  const leaving = v => !!v && v.saiT > G.S.clock;
  In.places = function (b) {
    const t = b && b.ip ? tableOf(b) : null; if (!t) return EMPTY;
    if (G.inSim) return assign(b, t);
    const k = G.S.clock + ':' + G.S.villagers.size; if (pmAt !== k) { pmemo.clear(); pmAt = k; }
    let r = pmemo.get(b.id); if (!r) { r = assign(b, t); pmemo.set(b.id, r); } return r;
  };
  // (probe: the uses of one more, given out after everyone: what freePlace answers, by the very same rule — or a function,
  // given the rule's own test of a place free, for the body's places: In.freeNear. nobody: the body left out, its place and
  // the point it stands on — where it could be, once there)
  // (skip: one person left out — the share-out without them, for the place they would take: In.hold)
  // (fresh: who is inside now, not the step's memo of it — the place one takes is asked by each one who comes in, and two who come in
  // in the same part of a step of the skip took the same seat: the memo of the part did not have the first, L-1980, T-1903)
  const DUAS_VOLTAS = { hut: 1, house: 1, sobrado: 1, barraco: 1 }; // (the types whose beds go out in two rounds: L-2904g)
  function assign(b, t, probe, nobody, skip, fresh) {
    const S = G.S; const T = TYPES[b.ip.t] || {}; const inn = fresh ? insideFresh(b.id) : insideOf(b.id); const people = skip ? inn.filter(v => v.id !== skip) : inn;
    const by = new Map(), withM = new Map(); const used = new Set(); const discs = [], rects = [], deitados = [];
    // (a point taken: half a metre round it — but the places on one piece made for several, the double bed's two; and where the
    // body stands, of a piece's places only the one under its feet: walking by a bench, it never puts off who sits on it)
    // (and who lies on a mat of the night holds all of it: nobody stands on it, nor a quarter metre from its edge — one sits beside it,
    // on a bench, with the feet over it —; the other one of the same mat is no trespasser: D-1492)
    const naEsteira = (lv, x, z, it, on) => { const e = on ? -0.02 : 0.25; return deitados.some(q => q.lv === lv && q.it !== it && x > q.R[0] - e && x < q.R[2] + e && z > q.R[1] - e && z < q.R[3] + e); };
    const pisada = e => !!e.it.noite && discs.some(d => d.lv === e.lv && d.it !== e.it.id && d.x > e.it.r[0] + 0.02 && d.x < e.it.r[2] - 0.02 && d.z > e.it.r[1] + 0.02 && d.z < e.it.r[3] - 0.02); // (someone is on it, up: not a bed now — by the measure the proofs ask it by, 2 cm: qa/casa-inv.js)
    const clash = (lv, x, z, it, on) => (deitados.length > 0 && naEsteira(lv, x, z, it, on)) || discs.some(d => d.lv === lv && Math.hypot(d.x - x, d.z - z) < (d.body && it ? 0.25 : 0.5) && !(on && d.on && d.it && d.it === it)) || rects.some(q => q.lv === lv && x > q.R[0] - 0.25 && x < q.R[2] + 0.25 && z > q.R[1] - 0.25 && z < q.R[3] + 0.25);
    const free = e => e.ok && !used.has(e.k) && !clash(e.lv, e.x, e.z, e.it.id, e.on) && !pisada(e);
    // (a seated state at a place of a piece one sits on the ground at — by the fire on the ground, by the brazier, round the mat
    // the household eats at or on it: its catalogue's chao —: seated on the ground, as on the floor with no seat, never on a
    // seat that is not there — D-196)
    const give = (v, e, st) => { if (ON_GROUND[st] && (ITEMS[e.it.kind] || {}).chao) st = ON_GROUND[st]; used.add(e.k); discs.push({ lv: e.lv, x: e.x, z: e.z, it: e.it.id, on: e.on }); if (LYING[st] && leito(e.it)) deitados.push({ lv: e.lv, R: leito(e.it), it: e.it.id }); const sp = e.it.spots[e.q]; by.set(v.id, { b, lv: e.lv, x: e.x, z: e.z, y: In.rootY(e.it, sp, st), ry: e.ry, use: e.use, item: e.it.id, it: e.it, q: e.q, st, pose: poseWord(st, e.it.job) }); };
    let donas = []; // (the mats of the night that are somebody's, their owner in them or not yet)
    const onFloor = (v, lie, st) => {
      // (off the mats of who is still to come, while there is other floor: the owner comes in, and the one asleep across it was moved — L-2904z)
      if (lie) for (const vez of donas.length ? [0, 1] : [1]) for (const f of liePts(t)) { if ((!vez && donas.some(i => i.lv === f.lv && ov(leito(i), f.R))) || rects.some(q => q.lv === f.lv && ov(q.R, f.R)) || deitados.some(q => q.lv === f.lv && ov(q.R, f.R)) || discs.some(d => d.lv === f.lv && d.x > f.R[0] - 0.25 && d.x < f.R[2] + 0.25 && d.z > f.R[1] - 0.25 && d.z < f.R[3] + 0.25)) continue; rects.push({ lv: f.lv, R: f.R }); by.set(v.id, { b, lv: f.lv, x: f.x, z: f.z, y: 0, ry: f.ry, use: 'chao', item: null, it: null, q: -1, st: st || 'sleep', pose: 'deitado' }); return true; }
      // (standing — with no seat, sitting on the ground: eating with the bowl in the lap, rocking the child, keeping company;
      // praying, on one's knees —, or, with no floor to lie on left, lying where one stands)
      const fst = lie ? st || 'sleep' : ON_GROUND[st] || (st === 'pray' || st === 'rest' ? st : 'idle');
      for (const f of floorPts(t)) { if (clash(f.lv, f.x, f.z, null, 0)) continue; discs.push({ lv: f.lv, x: f.x, z: f.z, it: null, on: 0 }); by.set(v.id, { b, lv: f.lv, x: f.x, z: f.z, y: f.y || 0, ry: f.ry, use: 'de-pe', item: null, it: null, q: -1, st: fst, pose: poseWord(fst, 0) }); return true; }
      // (a house holding far more than it was built for — fifteen in a house of six —, every floor taken half a metre apart:
      // who still has to lie down lies close by the others, a third of a metre from the nearest and off the floors where they
      // lie — never left with no place, standing asleep at the door: L-891)
      if (lie) for (const f of floorPts(t)) {
        if (discs.some(d => d.lv === f.lv && Math.hypot(d.x - f.x, d.z - f.z) < 0.34) || rects.concat(deitados).some(q => q.lv === f.lv && f.x > q.R[0] && f.x < q.R[2] && f.z > q.R[1] && f.z < q.R[3])) continue;
        discs.push({ lv: f.lv, x: f.x, z: f.z, it: null, on: 0 }); by.set(v.id, { b, lv: f.lv, x: f.x, z: f.z, y: f.y || 0, ry: f.ry, use: 'de-pe', item: null, it: null, q: -1, st: fst, pose: poseWord(fst, 0) }); return true; }
      return false;
    };
    const firstFree = uses => { for (const u of uses) { const L = t.byUse.get(u); if (!L) continue; for (const e of L) if (free(e)) return e; } return null; };
    // (standing on the floor at the side of a place given out: the nearest point of the floor within NEAR_R of it, on its storey,
    // free of everyone — the floor's own points, as one stands with no piece)
    const standBy = (v, o, tk) => {
      let best = null, bd = NEAR_R;
      for (const f of floorPts(t)) { if (f.lv !== o.lv) continue; const d = Math.hypot(f.x - o.x, f.z - o.z); if (d < bd && d > 0.3 && !clash(f.lv, f.x, f.z, null, 0)) { bd = d; best = f; } }
      if (!best) return false;
      const st = (typeof tk.pose === 'string' && tk.pose) || 'idle';
      // (one passing by the tables: never puts off who would sit on a seat beside — the body's own measure, a quarter metre)
      discs.push({ lv: best.lv, x: best.x, z: best.z, it: null, on: 0, body: 1 }); by.set(v.id, { b, lv: best.lv, x: best.x, z: best.z, y: best.y || 0, ry: r2(Math.atan2(o.x - best.x, o.z - best.z)), use: 'de-pe', item: null, it: null, q: -1, st, pose: poseWord(st, 0), near: tk.near });
      return true;
    };
    const left = []; const mine = new Set(); const done = v => by.has(v.id) || withM.has(v.id) || mine.has(v.id);
    // (0) the body: the place its hands took holds it; standing in the house, its own point is taken — and awake it is at no
    // place the rules give: only its hands take one (L-286). Asleep, its bed is the household's (2), where its controller lays
    // it (Avatar.lieAt: In.bedOf)
    const A = S.avatar; const body = A ? S.villagers.get(A.id) : null;
    if (body && body.inside === b.id) {
      const u = A.use; const e = !nobody && u && u.b === b.id && u.key === planKey(b, b.ip) ? t.spots.find(s => s.it.id === u.it && s.q === u.q) : null;
      if (e) give(body, e, u.st || USE_ST[e.use] || 'idle');
      else if (!nobody && !body.sleeping) discs.push({ lv: Number.isFinite(A.lv) ? A.lv : t.entry ? t.entry.lv : 0, x: r2((body.x - b.x) * TILE), z: r2((body.y - b.y) * TILE), it: null, on: 0, body: 1 });
      if (!body.sleeping) mine.add(body.id);
    }
    // (0c) the places kept for someone away from them (In.keepRule, D-800): taken for nobody — but the one they are kept for, in its
    // own probe (nobody: the body's places)
    { const kr = KEEPS[T.use]; const L = kr ? kr(b) : null;
      if (L) for (const k of L) { if (nobody && body && k[2] === body.id) continue; const e = t.spots.find(s => s.it.id === k[0] && s.q === k[1] && s.ok); if (!e || used.has(e.k)) continue; used.add(e.k); discs.push({ lv: e.lv, x: e.x, z: e.z, it: e.it.id, on: e.on }); } }
    // (0b) who is walking out: from where they were to the way in — no place of the plan, nobody put off by them (D-765): In.placeOf
    // says the way in. The way in itself is no place given out: two going out at once are both there
    for (const v of people) if (!done(v) && leaving(v)) mine.add(v.id);
    // (1) the prisoners: a cell each, in the order of the cells; awake, sitting on its straw
    if (T.cells) { const cs = In.cells(b); let k = 0;
      // (the one who has a cell keeps it: another let go moves nobody through the bars — D-1042)
      for (const v of people) { const h = v.jail === b.id && !done(v) && v.task && v.task.lugar; const e = Array.isArray(h) && cs.some(c => c.bed === h[0]) ? t.spots.find(s => s.it.id === h[0] && s.q === h[1] && s.use === 'deitar') : null; if (e && free(e)) give(v, e, v.sleeping ? 'sleep' : 'rest'); }
      for (const v of people) { if (done(v) || v.jail !== b.id) continue;
        while (k < cs.length) { const c = cs[k++]; const e = c.bed ? t.spots.find(s => s.it.id === c.bed && s.use === 'deitar') : null; if (e && free(e)) { give(v, e, v.sleeping ? 'sleep' : 'rest'); break; } } } }
    // (1b) a baby in the arms of who carries it, in every building — never a place of its own at the stove (D-660, L-1921). A
    // baby asleep in its own house is the household's: in the cradle or the mother's bed (2); in another's — a visit, or the family moved while
    // they slept —, with who carries it still: it was given a bed of the house, apart from her arms, when she woke (L-2916b)
    for (const v of people) { if (done(v) || !(v.age < 2) || (T.use === 'casa' && v.sleeping && v.home === b.id)) continue; const c = v.carrier && S.villagers.get(v.carrier); if (c && skip && c.id === skip) mine.add(v.id); else if (c && c.inside === b.id && c.id !== v.id) withM.set(v.id, c.id); } // (with the one left out: left out too)
    // (1c) who holds a place — the seat one sat down on, the bed one lay down in (In.hold, D-762) —: it is theirs while they are at
    // it, whoever comes after; a place held for what one no longer does there (the drinker gone up to the stage to play) is kept
    // for them if they said so (hold[2]), else let go. Nobody is put off a place they are on: the share-out of before gave the
    // places again in the order of the ids at every look, and whoever came in took the seat of the one sitting on it (L-1922)
    const rule = RULES[T.use];
    const bedward = v => !v.sleeping && !!v.task && v.task.type === 'sleep' && v.task.st >= 2; // (on the way to bed, from the door or from the fire, and rising from it: the walk is to that bed and from it, L-2281)
    const usesOf = v => {
      if (v.sleeping || bedward(v)) return ['deitar'];
      const tk = v.task; if (tk && tk.use) return [tk.use];
      const w = rule ? rule(b, v) : null; return w && w.use ? (Array.isArray(w.use) ? w.use : [w.use]) : null;
    };
    const stOf = (v, e) => {
      if (v.sleeping || bedward(v)) return v.sick > 0 ? 'sick' : 'sleep';
      const tk = v.task; if (tk && tk.use) return (typeof tk.pose === 'string' && tk.pose) || e.it.st || USE_ST[e.use] || 'interact';
      const w = rule ? rule(b, v) : null; return (w && w.st) || e.it.st || USE_ST[e.use] || 'idle';
    };
    for (const v of people) {
      if (done(v)) continue; const h = v.task && v.task.lugar; if (!Array.isArray(h)) continue;
      const e = t.spots.find(s => s.it.id === h[0] && s.q === h[1] && s.ok); if (!e || used.has(e.k)) continue;
      const u = usesOf(v);
      if (!u || u.includes(e.use)) { if (free(e)) give(v, e, stOf(v, e)); }
      else if (h[2] && free(e)) { used.add(e.k); discs.push({ lv: e.lv, x: e.x, z: e.z, it: e.it.id, on: e.on }); } // (kept for them)
    }
    // (2) who sleeps in a house: in the beds the household gives out — and who is walking in to bed, to the bed they will lie in
    const so = skip ? S.villagers.get(skip) : null, soDeita = !!so && (so.sleeping || bedward(so));
    const beds = T.use === 'casa' && (soDeita || people.some(v => (v.sleeping || bedward(v)) && !done(v))) ? In.beds(b) : null;
    const deles = new Set(beds ? [...beds.by.values()].map(q => q.it.id + '/' + q.q) : []); if (beds) donas = [...new Set([...beds.by.values()].map(q => q.it))].filter(leito);
    // (the one left out of the question — which bed would they take: In.hold — is in their own while the others are given theirs, and out of it to be
    // answered: left out altogether, the seventh of a house of six lay down across their empty mat, they took the wife's half of the couple's, and she,
    // coming in later, another's: L-2904z)
    let sombra = null;
    { const pl = soDeita && beds ? beds.by.get(skip) : null; const e = pl ? t.spots.find(s => s.it.id === pl.it.id && s.q === pl.q) : null;
      if (e && free(e)) { sombra = { k: e.k, d: { lv: e.lv, x: e.x, z: e.z, it: e.it.id, on: e.on }, m: leito(e.it) ? { lv: e.lv, R: leito(e.it), it: e.it.id } : null }; used.add(e.k); discs.push(sombra.d); if (sombra.m) deitados.push(sombra.m); } }
    // (in a house with mats of the night, first each to their own bed, then whoever has none, or found it taken: in one round, by the ids, the seventh of
    // a house of six lay down on the floor across the mat of one who came after in the list, and its owner slept on the floor — in 185 nights of 435 with
    // more of them than mats: L-2904g. So in the four types made anew, mats of the night or not — a round hut, a rich house —; the ínsula and the block keep the one round until theirs)
    // (never in half of a bed for two beside one the household's judge refuses, lying there now or, in a bed that is not one's own, whose the other half is: BESIDE, L-2929b)
    const nunca = (v, e, donos) => !!BESIDE && e.it.places > 1 && ([...by].some(([id, q]) => q.item === e.it.id && q.q !== e.q && BESIDE(v, S.villagers.get(id), b)) || (!!donos && [...beds.by].some(([id, q]) => q.it.id === e.it.id && q.q !== e.q && BESIDE(v, S.villagers.get(id), b))));
    if (beds) for (const vez of t.spots.some(s => s.it.noite) || DUAS_VOLTAS[b.ip.t] ? [0, 1] : [1]) for (const v of people) {
      if (done(v) || !(v.sleeping || bedward(v))) continue;
      const w = beds.with.get(v.id); if (w && people.some(o => o.id === w)) { withM.set(v.id, w); continue; }
      const pl = beds.by.get(v.id); const e = pl ? t.spots.find(s => s.it.id === pl.it.id && s.q === pl.q) : null;
      if (e && free(e) && !nunca(v, e)) { give(v, e, v.sick > 0 ? 'sick' : 'sleep'); continue; } if (!vez) continue;
      // (its own bed held by one already in it, or someone up on its mat: another bed free, before the floor — L-1922 —, and one that is nobody's: the
      // empty bed of one still to come was hers, and she found a child in it — L-2904z; that of one away for the night is taken by the hold, Vg.bedChoice)
      const o = pl ? (t.byUse.get('deitar') || []).find(e => !(ITEMS[e.it.kind] || {}).crib && !deles.has(e.it.id + '/' + e.q) && free(e) && !nunca(v, e, 1)) : null; if (o) { give(v, o, v.sick > 0 ? 'sick' : 'sleep'); continue; }
      // (no bed of one's own free there — the household has fewer, its own cannot be got to, the floor by choice —: lying on it)
      onFloor(v, true, v.sick > 0 ? 'sick' : 'sleep');
    }
    // (3) who works: at the place the task names, else another of its use; at a station of the trade where one works — who stands at
    // someone's side after everyone else of this step, the one they stand by placed first
    const spotAt = a => (Array.isArray(a) ? t.spots.find(s => s.it.id === a[0] && s.q === a[1]) : null);
    const third = people.filter(v => !(v.task && v.task.near)).concat(people.filter(v => v.task && v.task.near));
    for (const v of third) {
      if (done(v) || v.sleeping) continue; const tk = v.task; let e = null;
      // (at someone's side: the one who serves at the table stands on the floor nearest the one served — D-763; the one served gone from
      // the place meanwhile — up, walking out —, by the seat they had, t.nearAt: never a jump back to the counter mid-walk)
      // (or by a place of the plan — [the piece, its place]: the seat the body's order is set down at, the stage the dancers keep to —
      // D-800)
      if (tk && tk.near) { const o = Array.isArray(tk.near) ? spotAt(tk.near) : by.get(tk.near) || spotAt(tk.nearAt); if (o && standBy(v, o, tk)) continue; }
      if (tk && (tk.item || tk.use)) {
        if (tk.item) e = t.spots.find(s => s.it.id === tk.item && (!tk.use || s.use === tk.use) && !APPROACH[s.use] && free(s)) || null;
        if (!e && tk.use) e = firstFree([tk.use]);
        if (e) { give(v, e, (typeof tk.pose === 'string' && tk.pose) || e.it.st || USE_ST[e.use] || 'interact'); continue; }
      }
      if (v.job === b.id) { e = t.spots.find(s => s.it.job && free(s)) || null; if (e) { give(v, e, USE_ST[e.use] || 'interact'); continue; } }
    }
    // (4) what the household wants — the more pressing first (pri, the rule's: the cook at the fire before who only sits), then
    // by id
    const wants = [];
    for (const v of people) if (!done(v)) wants.push([v, rule ? rule(b, v) : null]);
    wants.sort((a, c) => ((c[1] && c[1].pri) || 0) - ((a[1] && a[1].pri) || 0) || a[0].id - c[0].id);
    for (const [v, w] of wants) {
      if (done(v)) continue;
      if (w && w.with) { if (w.with !== v.id && people.some(o => o.id === w.with)) { withM.set(v.id, w.with); continue; } }
      if (w && w.use) {
        const uses = Array.isArray(w.use) ? w.use : [w.use]; let e = null;
        if (w.item) for (const u of uses) { e = t.spots.find(s => s.it.id === w.item && s.use === u && free(s)) || null; if (e) break; }
        if (!e) e = firstFree(uses);
        if (e) { give(v, e, w.st || e.it.st || USE_ST[e.use] || 'idle'); continue; }
        const lie = uses[0] === 'deitar' || LYING[w.st]; if (onFloor(v, lie, w.st || (lie ? 'sleep' : 'idle'))) continue;
      }
      left.push(v);
    }
    // (5) the rest: asleep, a bed free of its own or the floor; else a seat coming home, the fire, a seat; else the floor
    for (const v of left) {
      if (done(v)) continue;
      if (v.sleeping) { const e = firstFree(['deitar']); if (e) give(v, e, v.sick > 0 ? 'sick' : 'sleep'); else onFloor(v, true, v.sick > 0 ? 'sick' : 'sleep'); continue; }
      const home = v.task && v.task.type === 'goHome';
      const e = firstFree(home ? ['sentar', 'comer', 'aquecer', 'cozinhar'] : ['aquecer', 'cozinhar', 'sentar', 'comer']);
      if (e) give(v, e, USE_ST[e.use] || 'idle'); else onFloor(v, false, 'idle');
    }
    if (sombra) { used.delete(sombra.k); discs.splice(discs.indexOf(sombra.d), 1); if (sombra.m) deitados.splice(deitados.indexOf(sombra.m), 1); }
    return { by, with: withM, beds, probe: typeof probe === 'function' ? probe(free) : probe ? firstFree(probe) : null };
  }
  // where someone the world has inside a building is, inside it — the place given out (In.places); a child held, at the
  // place of the one who holds it (with); with no place left at all, at the way in
  In.placeOf = function (v) {
    if (!v || !(v.inside > 0)) return null; const b = G.S.buildings.get(v.inside); if (!b || !b.ip || !TYPES[b.ip.t]) return null;
    const P = In.places(b); const pl = P.by.get(v.id); if (pl) return pl;
    const t = tableOf(b); const e = (t && t.entry) || (In.plan(b) || {}).entrance;
    // (walking out: the way in, where the walk ends — D-765 —; a baby in the arms of one walking out, there with them)
    const out = e ? { b, lv: e.lv || 0, x: e.x, z: e.z, y: 0, ry: 0, use: 'saida', item: null, it: null, q: -1, st: 'idle', pose: 'de pé' } : null;
    const w = P.with.get(v.id); const o = w && (P.by.get(w) || (out && leaving(G.S.villagers.get(w)) ? out : null)); if (o) return Object.assign({}, o, { with: w });
    if (out && leaving(v)) return out;
    return e ? { b, lv: e.lv || 0, x: e.x, z: e.z, y: 0, ry: 0, use: '', item: null, it: null, q: -1, st: 'idle', pose: 'de pé' } : null;
  };
  // where someone is in the world, in tiles, and on which storey — [x, y, lv] (pure; the wave 4 I, D-917): one inside a building
  // with a plan at the place the share-out gives them there (the world keeps the door's point in v.x, v.y: a word, a gift, a look
  // across the room measured from there missed a table of the tavern by metres); the god's body where it stands; anyone else at
  // v.x, v.y
  In.posOf = function (v) {
    if (!v) return null; const S = G.S;
    if (v.inside > 0 && !(S.avatar && S.avatar.id === v.id)) { const pl = In.placeOf(v); if (pl && pl.b) return [pl.b.x + pl.x / TILE, pl.b.y + pl.z / TILE, pl.lv || 0]; }
    return [v.x, v.y, 0];
  };
  // the place one more wanting a use would have there now (a use or a list, the first wanted first): the step asks it before
  // sending someone to eat at home or to pray in the temple — null where none is free
  In.freePlace = function (b, use) {
    const t = b && b.ip ? tableOf(b) : null; if (!t) return null;
    const e = assign(b, t, Array.isArray(use) ? use : [use]).probe;
    return e ? { b, lv: e.lv, x: e.x, z: e.z, ry: e.ry, use: e.use, item: e.it.id, it: e.it, q: e.q, din: e.din } : null;
  };
  // the place one sits down on, kept for them (D-762): of the free places of these uses there now — the share-out without them, so
  // their own is among them —, the one choose picks (a list of { item, q, use, lv, x, z, grp, din, dono, ao }: grp the table the seat is at,
  // In.groupOf; dono whose bed it is, ao who has the other half of one for two) or the first; stamped on their errand (t.lugar: the piece and its place — keep, the place stays theirs while they
  // are at something else of the same errand). The share-out gives it to them while it is free and of what they do there, whoever
  // comes in after (assign 1c). b: the building they are going into (or the one they are in). In the world's step only; the place
  // or null — the errand's hold let go
  In.hold = function (v, b, uses, choose, keep) {
    if (!G.inSim || !v || !v.task) return null;
    b = b || G.S.buildings.get(v.inside); const t = b && b.ip && TYPES[b.ip.t] ? tableOf(b) : null; if (!t) return null;
    const U = [].concat(uses || []);
    const R = assign(b, t, free => { const out = []; for (const u of U) { const L = t.byUse.get(u); if (L) for (const e of L) if (free(e)) out.push(e); } return out; }, false, v.id, true), list = R.probe || [];
    const dono = R.beds ? new Map([...R.beds.by].map(([id, q]) => [q.it.id + '/' + q.q, id])) : null; // (a bed of a house, whose it is by the household's share-out)
    if (!list.length) { delete v.task.lugar; return null; }
    // (of half of a bed for two, who has the other: lying in it now, and whose it is — who chooses asks the judge about each, L-2929b)
    const aoLado = q => { if (!(q.it.places > 1)) return null; const L = [...R.by].filter(([, o]) => o.item === q.it.id && o.q !== q.q).map(([id]) => id); if (R.beds) for (const [id, o] of R.beds.by) if (o.it.id === q.it.id && o.q !== q.q && id !== v.id && !L.includes(id)) L.push(id); return L.length ? L : null; };
    let e = list[0];
    // (choose saying none: no place held — the floor is no place one keeps)
    if (choose) { const c = choose(list.map(q => ({ item: q.it.id, q: q.q, use: q.use, lv: q.lv, x: q.x, z: q.z, grp: (t.grp && t.grp.get(q.it.id)) || q.it.id, din: q.din, crib: (ITEMS[q.it.kind] || {}).crib ? 1 : 0, dono: (dono && dono.get(q.it.id + '/' + q.q)) || 0, ao: q.use === 'deitar' ? aoLado(q) : null }))); e = c ? list.find(q => q.it.id === c.item && q.q === c.q) : null; if (!e) { delete v.task.lugar; return null; } }
    v.task.lugar = keep ? [e.it.id, e.q, 1] : [e.it.id, e.q];
    return bodyPlace(b, e, 0);
  };
  // how many places of these uses are free there now, after the share-out of everyone inside (the places kept for one at
  // something else counted taken): what a door asks before letting one more in. Null for a building with no plan
  In.freeCount = function (b, uses) {
    const t = b && b.ip && TYPES[b.ip.t] ? tableOf(b) : null; if (!t) return null; const U = [].concat(uses || []);
    return assign(b, t, free => { let n = 0; for (const u of U) { const L = t.byUse.get(u); if (L) for (const e of L) if (free(e)) n++; } return n; }).probe;
  };
  // (the same place again — a save that sat one at a table: the piece and its place, when it is one of the plan's still; the
  // world's step and the load's own hooks)
  In.holdAt = function (v, b, item, q, keep) {
    if (!v || !v.task || !b) return false; const t = b.ip && TYPES[b.ip.t] ? tableOf(b) : null; const e = t && spotOf(t, item, q); if (!e) return false;
    v.task.lugar = keep ? [item, q, 1] : [item, q]; return true;
  };
  In.unhold = v => { if (G.inSim && v && v.task && v.task.lugar) delete v.task.lugar; };
  // the metres of the walk between two places of a building (two of In.places' or In.freePlace's — the standing point of each —),
  // the plan's walk for a body from the first (In.walkIn's own, from there instead of the way in); Infinity where it does not
  // reach. The fields kept a few for each plan: the counter's is asked at every round
  const bfields = new WeakMap();
  function fieldFrom(p, o) {
    let M = bfields.get(p); if (!M) { M = new Map(); bfields.set(p, M); }
    const key = o.lv + ':' + r2(o.x) + ':' + r2(o.z) + ':' + r2(o.y); let W = M.get(key);
    if (!W) { o.D = fieldOf(p).D; W = run(walkFieldG(p, o)); M.set(key, W); if (M.size > 24) M.delete(M.keys().next().value); }
    return W;
  }
  // (a place on a piece — a bed, a bench —: not a mark on the floor nor a row of seats, where one stands at the place itself)
  const noMovel = q => { const sp = q.it && !q.it.mark && !q.it.tier && q.it.spots[q.q]; return !!(sp && sp.on); };
  // (where a walk from a place begins: on a piece, where one stands up beside it (aoLado), d metres off it; at the height of the floor there. From
  // the place itself, the side of a double bed by the wall had no floor in reach — one was at the fire in the same step —, a throne high on its
  // dais none either, and through a thin wall or the back of a bench the floor behind was the nearest: L-2289)
  function deOnde(p, a) {
    const lv = a.lv || 0, s = noMovel(a) ? aoLado(p, a) : [a.x, a.z], row = a.it && a.it.tier && a.it.spots[a.q];
    return { lv, x: s[0], z: s[1], y: row ? row.y || 0 : hAt(p, lv, s[0], s[1]), d: Math.hypot(s[0] - a.x, s[1] - a.z) };
  }
  // (and the metres to one, by the same measure: on a piece, to where one gets onto it for that place and the step onto it; one that the walk does
  // not come to, by the nearest of the piece's standing points)
  function ate(p, W, c) {
    const lv = c.lv || 0; if (!noMovel(c)) return walkVe(p, W, lv, c.x, c.z); const s = aoLado(p, c), d = walkVe(p, W, lv, s[0], s[1]); if (d < Infinity) return d + Math.hypot(s[0] - c.x, s[1] - c.z);
    let m = Infinity; for (const q of ontoOf(c.it)) if (q.ok) m = Math.min(m, walkVe(p, W, lv, q.x, q.z)); return m + 0.6;
  }
  In.walkBetween = function (b, a, c) {
    const p = b && b.ip && TYPES[b.ip.t] ? In.plan(b) : null; if (!p || !p.ok || !p.grid || !a || !c) return Infinity;
    const o = deOnde(p, a), m = ate(p, fieldFrom(p, o), c); if (m < Infinity) return m + o.d; const w = In.pathIn(b, c, a); return w ? w.len : Infinity; // (as In.walkIn)
  };
  // who is passing the way in now (D-765): walking in from the door to their place (the errand's t.inW, the clock the walk ends
  // at) or out from their place to the door (v.saiT, G.Vg.leave) — { b, out, until } or null. The door opens for them; the
  // drawing walks them along In.pathIn
  In.passage = function (v) {
    if (!v || !(v.inside > 0)) return null; const S = G.S;
    if (v.saiT > S.clock) return { b: v.inside, out: 1, until: v.saiT };
    const t = v.task; if (t && t.inW > S.clock) return { b: v.inside, out: 0, until: t.inW };
    return null;
  };
  // the places the body could take about a point of a storey (metres of the lot), within R — usable where a body is, free of
  // everyone else the world has inside (the share-out's own test, the body left out: where it would be, once there) —, the
  // nearest first; of a use, a list of them, or any: { b, lv, x, z, y, ry, use, item, it, q, on, st, d }. For the body's verb
  // (Interact 'lugar'): never a place someone holds. The free ones kept for the moment of the world (asked every frame by the
  // prompt), made fresh in its step
  const fmemo = new Map(); let fmAt = ''; G.worldHooks.push(() => { fmemo.clear(); fmAt = ''; });
  In.freeNear = function (b, lv, x, z, R, uses) {
    const t = b && b.ip ? tableOf(b) : null; if (!t) return [];
    let free = null;
    if (!G.inSim) { const k = G.S.clock + ':' + G.S.villagers.size + ':' + (G.S.avatar && G.S.avatar.use ? 1 : 0); if (fmAt !== k) { fmemo.clear(); fmAt = k; } free = fmemo.get(b.id + ':' + planKey(b, b.ip)) || null; }
    if (!free) { free = assign(b, t, f => t.spots.filter(e => e.ok && f(e)), true).probe; if (!G.inSim) fmemo.set(b.id + ':' + planKey(b, b.ip), free); }
    const want = uses ? new Set([].concat(uses)) : null; const out = [];
    for (const e of free) { if (e.lv !== lv || (want && !want.has(e.use))) continue; const d = Math.hypot(e.x - x, e.z - z); if (d <= R) out.push([d, e]); }
    out.sort((a, c) => a[0] - c[0] || a[1].k - c[1].k);
    return out.map(([d, e]) => bodyPlace(b, e, d));
  };
  // (a place of a piece — its id, the place's index — as the body has it, or would: free of everyone else (freeFor: asked
  // again in the world's step, at the take — null when someone holds it, or it is no place of the plan any more), or held
  // (placeFor: the body's own, to sit on it again — a game loaded with the body seated); with where one gets onto it from
  // about the point given: at)
  const spotOf = (t, item, q) => t.spots.find(s => s.it.id === item && s.q === q && s.ok) || null;
  In.freeFor = function (b, item, q, x, z) {
    const t = b && b.ip ? tableOf(b) : null; const e = t && spotOf(t, item, q); if (!e) return null;
    const pl = assign(b, t, free => (free(e) ? bodyPlace(b, e, 0) : null), true).probe; if (pl) pl.at = In.standFor(b, pl, x === undefined ? e.x : x, z === undefined ? e.z : z); return pl;
  };
  In.placeFor = function (b, item, q, x, z) { const t = b && b.ip ? tableOf(b) : null; const e = t && spotOf(t, item, q); if (!e) return null; const pl = bodyPlace(b, e, 0); pl.at = In.standFor(b, pl, x === undefined ? e.x : x, z === undefined ? e.z : z); return pl; };
  function bodyPlace(b, e, d) {
    let st = e.it.st || USE_ST[e.use] || 'idle'; if (ON_GROUND[st] && (ITEMS[e.it.kind] || {}).chao) st = ON_GROUND[st]; // (on the ground, as the share-out has it)
    return { b, lv: e.lv, x: e.x, z: e.z, y: In.rootY(e.it, e.it.spots[e.q], st), ry: e.ry, use: e.use, item: e.it.id, it: e.it, q: e.q, on: e.on, st, d: r2(d) };
  }
  // where one stands to take a place, and stands up to — a point the body stands on with its whole rim (BODY.r, the
  // controller's own), reached from the door, the nearest the point asked from: by a piece, one of its standing points (its
  // own uses, where one gets onto it); failing those — or at a place where one stands that is too tight for the rim, between a
  // table and a wall —, the nearest such point round the place, up to 0.7 m; the place itself where there is none
  // (the world's: aoLado, and the drawing's; standFor, with the point one asks from, is the body's)
  In.beside = function (b, pl) { const p = b && pl ? In.plan(b) : null; return !p || !p.ok || !p.grid ? (pl ? [pl.x, pl.z] : null) : noMovel(pl) ? aoLado(p, pl) : dePe(p, pl, pl.x, pl.z); };
  In.standFor = function (b, pl, x, z) { const p = b && pl ? In.plan(b) : null; return !p || !p.ok || !p.grid ? (pl ? [pl.x, pl.z] : null) : dePe(p, pl, x, z); };
  function dePe(p, pl, x, z) {
    const lv = pl.lv; const okAt = rimOn(p, lv); // (the plan's own rule for it: rimNear, L-430)
    // (on a piece: as the place says, or as the piece's own spot does — In.placeOf's answer does not carry the word, and one got up from the
    // middle of the bed: L-2243, L-2487)
    const on = pl.on || !!(pl.it && (pl.it.spots[pl.q] || {}).on);
    const cand = []; if (on && !pl.it.mark && !pl.it.tier) { for (const sp of ontoOf(pl.it)) if (sp.ok) cand.push([sp.x, sp.z]); } else cand.push([pl.x, pl.z]);
    cand.sort((a, c) => Math.hypot(a[0] - x, a[1] - z) - Math.hypot(c[0] - x, c[1] - z));
    // (first where the floor goes on to the door: behind the mat of a low loft one stood in a pocket the walk does not come out of, L-2289)
    const D = cand.length > 1 && fieldOf(p).D[lv], n = p.grid.n, chega = c => { const i = Math.floor(c[0] / CS), j = Math.floor(c[1] / CS); for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) if (i + u >= 0 && j + v >= 0 && i + u < n && j + v < n && D[(j + v) * n + i + u] < Infinity) return true; return false; };
    if (D) for (const c of cand) if (okAt(c[0], c[1]) && chega(c)) return c;
    for (const c of cand) if (okAt(c[0], c[1])) return c;
    for (const L of RINGS) { let best = null, bd = Infinity; for (const [dx, dz] of L) { const u = r2(pl.x + dx), v = r2(pl.z + dz); if (!okAt(u, v)) continue; const d = Math.hypot(u - x, v - z); if (d < bd) { bd = d; best = [u, v]; } } if (best) return best; }
    return cand[0] || [pl.x, pl.z];
  }
  // the metres of the walk from the way in to a place (In.places' or In.freePlace's) — the plan's walk for a body, the flights
  // by their length —, kept with the places: the step times the way from the door to the place by it without the plan;
  // Infinity where the door does not reach it
  In.walkIn = function (b, pl) {
    const t = b && b.ip ? tableOf(b) : null; if (!t || !pl) return Infinity;
    const L = pl.use === 'chao' ? t.lie : t.floor; const e = pl.it ? t.spots.find(s => s.it.id === pl.item && s.q === pl.q) : L.find(q => q.lv === pl.lv && Math.abs(q.x - pl.x) < 1e-6 && Math.abs(q.z - pl.z) < 1e-6); if (!e) return Infinity;
    // (a place one leans over to — the hearth behind the eating mat —, out of the feet's reach of any floor the walk comes to: the way
    // the drawing takes there. With no metres, whoever was at it was in the street in the same step, L-2283)
    if (e.din === Infinity && e.ok !== 0) { if (e.away === undefined) { const w = In.pathIn(b, pl); e.away = w ? w.len : Infinity; } return e.away; }
    return e.din;
  };
  // the way itself (for the drawing — who goes in walks it, as the world times it: In.walkIn): from the door to the place, a few
  // points of the lot, each with its storey, [[x, z, lv], …], cut short where the floor between two of them is open (the walk
  // for a body), the flights from their foot to their top; and its metres. Null where the door does not reach it
  const fields = new WeakMap();
  const fieldOf = p => { let W = fields.get(p); if (!W) { W = walkField(p); fields.set(p, W); } return W; };
  // (skip: the metres from a not asked — the threshold the way in stands on, a doorway the body passes and does not stand in)
  function sight(p, lv, a, c, skip) { const d = Math.hypot(c[0] - a[0], c[1] - a[1]); const n = Math.max(1, Math.ceil(d / 0.1)); for (let k = 0; k <= n; k++) { if (skip && d * k / n < skip) continue; const x = a[0] + (c[0] - a[0]) * k / n, z = a[1] + (c[1] - a[1]) * k / n; if (!passable(p, lv, Math.floor(x / CS), Math.floor(z / CS))) return false; } return !p.hgt || In.stepsLine(p, lv, a, c); }
  In.sight = sight; // (for the proofs: the plan's straight walk between two points of a storey)
  In.THRESH = 0.4; // (the metres of the threshold from the way in: the first leg's own measure, L-1920)
  In.STAND = 0.35; // (and of the standing point at a piece, the last leg's: the feet's rule there, not the walk's)
  // (from: another place of the building the walk begins at, in the door's stead — the way between two places, In.walkBetween's)
  In.pathIn = function (b, pl, from) {
    const p = b && b.ip && TYPES[b.ip.t] ? In.plan(b) : null; if (!p || !p.ok || !p.grid || !pl || !p.entrance) return null;
    const o = from ? deOnde(p, from) : null, W = o ? fieldFrom(p, o) : fieldOf(p); const n = W.n;
    // (the point walked to: the place, standing; on a piece, where one gets onto it for that place — or, where the walk does not come to it, the
    // standing point of the piece it comes to first)
    let goal = [pl.x, pl.z]; const s0 = noMovel(pl) ? aoLado(p, pl) : null;
    if (s0 && walkVe(p, W, pl.lv, s0[0], s0[1]) < Infinity) goal = s0;
    else if (pl.it) { let best = Infinity, any = false; for (const sp of ontoOf(pl.it)) { const f = fitStand(p, pl.it.lv, sp.x, sp.z, pl.it.niche || flat(pl.it) ? null : pl.it.r); if (!f) continue; const d = walkVe(p, W, pl.it.lv, f[0], f[1]); if (d < best || !any) { best = d; goal = f; any = true; } } if (!(pl.it.spots[pl.q] || {}).on) goal = [pl.x, pl.z]; }
    // (the cell the walk ends at, near it; then back cell by cell to the door)
    const fim = fimDe(p, W, pl.lv, goal[0], goal[1]); if (!fim) return null; const end = fim[0];
    const back = []; let lv = pl.lv, k = end; for (let g = 0; g < n * n * 4 && k >= 0; g++) { back.push([lv, k]); const fl = W.FL[lv][k], fc = W.FC[lv][k]; if (fl === -100) break; lv = fl; k = fc; }
    back.reverse();
    const pt = ([l, c]) => [r2((c % n + 0.5) * CS), r2((Math.floor(c / n) + 0.5) * CS), l];
    const e = from || p.entrance; const out = [[r2(e.x), r2(e.z), e.lv || 0]]; if (o && o.d > 0.01) out.push([r2(o.x), r2(o.z), o.lv]); let run = []; // (off the piece first)
    // (a storey's run of cells pulled straight where the floor is open between its points)
    const flush = () => { if (!run.length) return; let i = 0; out.push(run[0]); while (i < run.length - 1) { let j = run.length - 1; while (j > i + 1 && !sight(p, run[i][2], run[i], run[j])) j--; out.push(run[j]); i = j; } run = []; };
    for (let i = 0; i < back.length; i++) {
      const q = pt(back[i]); if (run.length && run[run.length - 1][2] !== q[2]) {
        // (a flight between the two: its foot and its top, as the body takes it)
        const a = run[run.length - 1]; flush(); const s = p.stairs.find(st => st.kind !== 'degraus' && ((st.lv0 === a[2] && st.lv1 === q[2]) || (st.lv1 === a[2] && st.lv0 === q[2])) && Math.hypot(...(st.lv0 === a[2] ? st.a : st.b).map((u, j) => u - a[j])) < 0.8);
        if (s) { const up = s.lv0 === a[2]; out.push(up ? [s.a[0], s.a[1], s.lv0] : [s.b[0], s.b[1], s.lv1], up ? [s.b[0], s.b[1], s.lv1] : [s.a[0], s.a[1], s.lv0]); }
      }
      run.push(q);
    }
    flush(); out.push([r2(goal[0]), r2(goal[1]), pl.lv]); if (pl.it && (pl.it.spots[pl.q] || {}).on) out.push([r2(pl.x), r2(pl.z), pl.lv]);
    const pts = out.filter((q, i) => !i || Math.hypot(q[0] - out[i - 1][0], q[1] - out[i - 1][1]) > 1e-6 || q[2] !== out[i - 1][2]);
    let len = 0; const lvY = l => { const L = p.levels.find(x => x.lv === l); return L ? L.y : 0; };
    for (let i = 1; i < pts.length; i++) len += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], lvY(pts[i][2]) - lvY(pts[i - 1][2]));
    return { pts, len: r2(len) };
  };
  // the doors as the world has them now: a rule of the world (time and who is in), or what someone made of them today
  const DS = ['fechada', 'aberta', 'trancada', 'bloqueada'];
  // the rules of the outer doors of a use, beside the time's (D-766): fn(b, id) → a state ('aberta', 'fechada', 'trancada') or
  // null — the tavern's door open while its day is (act-taverna.js). Pure, as the rest of the door: asked by the step and the frame
  const DOOR_RULES = {};
  In.doorRule = function (use, fn) { if (typeof fn === 'function') DOOR_RULES[use] = fn; else delete DOOR_RULES[use]; };
  // (and what the world holds an outer door at, past anyone's hand (D-812): fn(b, id) → 'arrombada' — broken in, till it is mended:
  // before the passage, open to all as it is — or 'trancada' — barred against a danger: after the passage, the bar lifted for who
  // goes through —, or null. The tavern's (taverna-contexto.js). Pure, as the rest of the door)
  const DOOR_HOLD = {};
  In.doorHold = function (use, fn) { if (typeof fn === 'function') DOOR_HOLD[use] = fn; else delete DOOR_HOLD[use]; };
  // (the bar of a held door is on the inside (D-910): whoever is within lifts it, by the use's own door — o = { lift(b, id, v) → { ok, why },
  // in the world's step, the use's write; says(b, id) → { label, msg }: what lifting it means, in words (pure) }. The tavern's war bar,
  // taverna-contexto.js — b.tranca is its file's alone, rule 344)
  const DOOR_LIFT = {};
  In.doorLift = function (use, o) { if (o && typeof o.lift === 'function') DOOR_LIFT[use] = o; else delete DOOR_LIFT[use]; };
  const NO_LIFT = Object.freeze({ lift: () => ({ ok: false, why: 'a tranca não sai' }) }); // (a use that holds a bar with no door to lift it)
  function barOf(b, id) {
    const p = In.plan(b); const d = p && p.doors[id]; if (!d || !d.outer || !b.ip) return null; const use = (TYPES[b.ip.t] || {}).use;
    const HD = DOOR_HOLD[use]; if (!HD || HD(b, id) !== 'trancada') return null;
    return DOOR_LIFT[use] || NO_LIFT;
  }
  // (a door barred by what the world holds it at, and what lifting the bar from inside means — { label, msg, can: the use has its door
  // to lift it }, or null: for the hands and the verifier)
  In.barOf = function (b, id) { const L = b && barOf(b, id); if (!L) return null; const s = L.says ? L.says(b, id) : null; return { label: (s && s.label) || 'Tirar a tranca e abrir a porta', msg: (s && s.msg) || '', can: L !== NO_LIFT }; };
  // (who has the key of a building: who lives or works there, and its owner's household — a house let out is its landlord's too)
  const keyed = (v, b) => !!v && (v.home === b.id || v.job === b.id || (!!b.owner && !!G.S.buildings.get(b.owner) && v.home === b.owner));
  // (someone within it now with no key of it, not held there — the guest at a table, the god's body, a neighbour come in —: the time's rule
  // never locks them in, the bar is on the inside (D-910). The world's record of who is inside, v.inside: the body's by its controller, by
  // the side of the wall it is on. A prisoner is the jail's)
  function guestIn(b) { for (const v of insideOf(b.id)) if (!keyed(v, b) && !v.jail && !v.captive) return true; return false; }
  // (what a hand made of a door today that lets one through it: opened, or left as it is, shut and not locked)
  In.handAt = (b, id) => { const r = b.ip && b.ip.dr; return !!r && r[id] !== undefined && r[id] !== null && DS[r[id]] !== 'trancada' && DS[r[id]] !== 'bloqueada'; };
  In.guestIn = guestIn; In.keyed = keyed; In.insideOf = insideOf; // (for the doors to read: portas.js)
  const UMBRAL = { pronaos: 1, portico: 1, plataforma: 1, galeria: 1, patio: 1 }; // (what a temple's great door opens onto: its porch, its court)
  In.doorState = function (b, id) {
    const p = In.plan(b); if (!p) return null; const d = p.doors[id]; if (!d) return null;
    const S = G.S; const rec = b.ip;
    const PT = G.Portas;
    // (someone in the doorway — passing the way in, in from it or out to it, D-766; in an inner door's, D-1041: L-1923, L-2280)
    let quem; const passa = () => { if (quem === undefined) { quem = false; if (d.outer) { if (p.entrance && p.entrance.door === id) for (const v of insideOf(b.id)) if (In.passage(v)) { quem = true; break; } } else if (d.kind !== 'vao' && PT) quem = PT.passa(b, id).length > 0; } return quem; };
    // (a fire in the house: no way through — but for who is in the doorway: it is by it that one runs out of the fire, L-2289)
    if (S.fire && S.fire[b.y * N + b.x] > 0.2 && !passa()) return { state: 'bloqueada', by: 'fogo' };
    const HD = d.outer ? DOOR_HOLD[(TYPES[rec.t] || {}).use] : null; const held = HD ? HD(b, id) : null;
    // (and what a trade says of it — the porter, the gaoler, the thief: G.Portas.regra, portas.js —: a forced door before all, the rest below)
    const of = PT ? PT.diz(b, d) : null;
    if (held === 'arrombada') return { state: 'arrombada', by: 'regra' };
    if (of && of.state === 'arrombada') return { state: 'arrombada', by: 'oficio' };
    // (the door open for who passes, and shut behind them: it stayed shut, and the drawing walked them through the leaf)
    if (passa()) return { state: 'aberta', by: 'passagem' };
    if (held === 'trancada') return { state: 'trancada', by: 'regra' };
    if (rec.dr && rec.dr[id] !== undefined && rec.dr[id] !== null) return { state: DS[rec.dr[id]] || 'fechada', by: 'pessoa' };
    if (of) return { state: of.state, by: 'oficio' };
    const T = TYPES[rec.t] || {}; const night = G.isNight && G.isNight();
    if (!d.outer) { const RP = T.use === 'templo' && d.kind === 'porta' && d.rooms && d.rooms.some(i => p.rooms[i] && UMBRAL[p.rooms[i].fn]) ? DOOR_RULES.templo : null; return { state: d.kind === 'vao' || (RP && RP(b, id) === 'aberta') ? 'aberta' : 'fechada', by: 'regra' }; } // (a temple's great door is within its porch: open while its use's rule holds it so, D-1251)
    // (the time's rule locks a door only with nobody within who has no key of it — shut, not locked, while a guest is in: the tavern shut
    // for the night with the god's body still in it locked it in, and from inside its hands had only the knock, L-2160; the house locked
    // at night with the family home and a guest in it, the temple with one praying, the same, L-2161)
    const R = DOOR_RULES[T.use]; if (R) { const s = R(b, id); if (s && DS.includes(s)) return { state: s === 'trancada' && guestIn(b) ? 'fechada' : s, by: 'regra' }; }
    if (T.use === 'casa') { let home = 0, out = 0; for (const v of S.villagers.values()) if (v.home === b.id) { if (v.inside === b.id) home++; else out++; } return { state: night && home && !out && !guestIn(b) ? 'trancada' : 'fechada', by: 'regra' }; }
    if (T.open && !night) { for (const v of S.villagers.values()) if (v.job === b.id && v.inside === b.id) return { state: 'aberta', by: 'regra' }; return { state: 'fechada', by: 'regra' }; }
    return { state: night && T.lockNight && !guestIn(b) ? 'trancada' : 'fechada', by: 'regra' };
  };
  In.state = function (b) {
    const p = In.plan(b); if (!p) return null; const S = G.S; const doors = {};
    for (const d of p.doors) doors[d.id] = In.doorState(b, d.id);
    const items = {}; const inn = []; for (const v of S.villagers.values()) if (v.inside === b.id) inn.push(v.id);
    if (TYPES[b.ip.t] && TYPES[b.ip.t].use === 'casa') { const r = In.beds(b); for (const [vid, pl] of r.by) { const v = S.villagers.get(vid); if (v && v.sleeping && v.inside === b.id) (items[pl.it.id] = items[pl.it.id] || { occ: [] }).occ.push(vid); } }
    for (const it of p.items) if (it.store) { const f = fillOf(b, it); if (f !== null) (items[it.id] = items[it.id] || { occ: [] }).fill = f; }
    return { doors, items, inside: inn, dmg: b.maxHp ? r2(1 - G.clamp(b.hp / b.maxHp, 0, 1)) : 0, ruin: b.type === 'ruin' ? 1 : 0, left: b.ip.ab ? 1 : 0 };
  };
  // how full a keeping piece is: what it holds by the book over its room — G.Atmos.guardado, the depot's own split (the household's and
  // the building's pieces as G.Depot.slots puts their goods away, a stall's by its business, the people's bays and bins by the share of
  // the people's store the building keeps, G.Depot.share) — a view of the world's own numbers, never a number of its own; the one the
  // decoration reads too (L-2250: it was the share of the whole house, of the whole shelf, of the people's food, wood and stone)
  function fillOf(b, it) {
    const st = it.store; if (!st || !(st.cap > 0)) return null; const A = G.Atmos; if (!A || !A.guardado) return null;
    const g = A.guardado(b).find(q => q.it === it.id); return g ? r2(G.clamp(g.n / st.cap, 0, 1)) : 0;
  }

  // ------------------------------ the side of the door: where the way in fits (L-195) ------------------------------
  // A door is put only where the way in fits before it: steps the feet walk up, from ground the world walks a stride before
  // their foot (Space.entryFits — the same reckoning as the steps the 3D lays and the body climbs, made anew, pure), and the
  // tile of the street it opens onto one the world walks (L-209). Of the sides open to the street, in their order, the first
  // where it fits. Asked in the world's step only — the founding, the turn of the day, a renovation —, of the shell the
  // record makes there: the plan itself never reads the world
  // (the shell a record makes: the building's own, kept; another side's, made for the asking and never kept)
  const shellFor = (b, rec) => { if (rec === b.ip) return In.shellOf(b); const fo = famOf(b, rec); return fo.P ? shellOut(fo.P) : null; };
  // (and the tile of the street the door opens onto — the plan's way out, the people's door, In.door —, as the world walks it
  // now: a door before a closed tile is no way in, though its side has an open one — L-209 —, nor before a pocket smaller
  // than the biggest ground round the building — L-216)
  const frontOpen = (b, sh) => { const e = sh && sh.entrance; if (!e || !e.out) return true; const L = reachMap(); return onStreet(b, b.x + e.out[0] / TILE, b.y + e.out[1] / TILE, L, bigGround(b, L)); };
  const entryOk = (b, rec) => { const sh = shellFor(b, rec); return !sh || (frontOpen(b, sh) && G.Space.entryFits(b, sh).ok); };
  In.frontOpen = b => (b && b.ip && TYPES[b.ip.t] ? frontOpen(b, In.shellOf(b)) : true);
  // the side and the open tiles for the door of a record: the first side open to the street where the way in fits, or null
  function fitSide(b, rec) {
    for (const s of SIDES) {
      const m = openTiles(b, s); if (!m) continue;
      if (entryOk(b, s === rec.s && m === rec.o ? rec : Object.assign({}, rec, { s, o: m }))) return { s, o: m };
    }
    return null;
  }
  // (for the checker and the proofs: the side where the way in of a building would fit — with its record's tiles, as the
  // step asks —; and the way in before a side, as a record with that side and its open tiles would have it)
  In.fitSide = b => (b && b.ip && TYPES[b.ip.t] ? fitSide(b, b.ip) : null);
  In.entryOn = function (b, s) {
    if (!b || !b.ip || !TYPES[b.ip.t] || !SIDES.includes(s)) return null; const m = openTiles(b, s); if (!m) return null;
    const sh = shellFor(b, s === b.ip.s && m === b.ip.o ? b.ip : Object.assign({}, b.ip, { s, o: m })); if (!sh) return null;
    const e = G.Space.entryFits(b, sh), front = frontOpen(b, sh); return Object.assign({}, e, { ok: e.ok && front, front });
  };
  // (the step's last word on a building's way in, while its record and the ground are the same — for the checker; undefined
  // when the step has not said since. The ground: what the walk and the land are, and the grown trees about it — the steps
  // into the street go round their trunks, L-197 —, read from the world: L-206)
  const entrySaid = new Map(); G.worldHooks.push(() => entrySaid.clear());
  const groundKey = b => planKey(b, b.ip) + ':' + (G.S.walkVer || 0) + ':' + (G.S.typeVer || 0) + ':' + G.Space.treesAround(b);
  const sayEntry = (b, ok) => { entrySaid.set(b.id, { key: groundKey(b), ok }); if (entrySaid.size > In.SHELLS) entrySaid.delete(entrySaid.keys().next().value); };
  In.entrySaid = b => { const m = b && b.ip && entrySaid.get(b.id); return m && m.key === groundKey(b) ? m.ok : undefined; };
  In.entryKey = b => (b && b.ip ? groundKey(b) : null); // (the ground that word is for: the checker hears each word once)
  // (a record new or made again: its door on the first side open where the way in fits — where it fits on none, on the first
  // side open, as the context put it)
  function placeDoor(b) {
    const rec = b.ip; if (!rec.o) return; if (entryOk(b, rec)) { sayEntry(b, true); return; }
    const to = fitSide(b, rec); if (to) { rec.s = to.s; rec.o = to.o; } sayEntry(b, !!to);
  }

  // ------------------------------ the life of a building (only in the world's step) ------------------------------
  const H_MAX = 12;
  function fact(b, kind, what) { const h = b.ip.h; h.push(what === undefined ? [G.S.day, kind] : [G.S.day, kind, what]); if (h.length > H_MAX) h.splice(1, h.length - H_MAX); } // (the first fact, its building, always stays)
  In.found = function (b) {
    if (!b || !TYPES[b.type] || b.ip) return;
    b.ip = newRecord(b, In.contextOf(b), false); placeDoor(b);
    fact(b, b.built ? 'pronto' : 'obra');
    secure(b); besides(b);
  };
  // a home of the world always holds its household — nobody sleeps standing, D-082 —: its whole plan made here, in the world's
  // step (kept in the cache: whoever needs a plan in the step makes it there), and where the record's family does not lay the
  // household out on this building, the first family offered there that does, in the type's order of preference turned by the
  // building's id (the same world, the same choice), written in the record with the fact, and the door judged again by the
  // shell it has now. Asked wherever the step changes what the plan is made of: the founding, the door moved to another side,
  // the type changed, a renovation, a new use, the house given up or lived in again, an old record brought to this version
  // (the leader's (1) of 28/10)
  function holdingFam(b, rec) {
    const p0 = build(b, rec); if (p0.ok) return { f: rec.f, p: p0 };
    const T = TYPES[rec.t]; const ok = In.familiesFor(rec).ok; const pref = T && T.prefer ? T.prefer(rec, ok) : ok;
    const pool = pref.concat(ok.filter(f => !pref.includes(f))).filter(f => f !== rec.f); if (!pool.length) return null;
    const k = b.id % pool.length;
    for (const g of pool.slice(k).concat(pool.slice(0, k))) { const p = build(b, Object.assign({}, rec, { f: g })); if (p.ok) return { f: g, p }; }
    return null;
  }
  In.holdingFam = (b, rec) => { const h = holdingFam(b, rec || b.ip); return h ? h.f : null; }; // (for the proofs: the family the world founds)
  In.secure = b => { if (G.inSim && b && b.ip) secure(b); }; // (for the proofs: the founding's rule on a record, in the world's step)
  function secure(b) {
    const rec = b.ip; const T = rec && TYPES[rec.t]; if (!T || T.use !== 'casa' || b.type === 'ruin' || rec.t !== b.type) return;
    for (let k = 0; k < 3; k++) {
      const key = planKey(b, rec); const c = cache.get(b.id); if (c && c.key === key && c.ok) return;
      const h = holdingFam(b, rec); if (!h) return; // (none holds it: the record as it is — the verifier says so)
      if (h.f === rec.f) { keep(b.id, key, h.p); return; }
      const f0 = rec.f; rec.f = h.f; keep(b.id, planKey(b, rec), h.p); fact(b, 'reforma', 'família ' + f0 + '>' + h.f);
      const s0 = rec.s + '/' + rec.o; placeDoor(b); if (rec.s + '/' + rec.o === s0) return; // (the door where it was: this plan is the one)
    }
  }
  // the door of a building standing, as the step judges it — at the turn of the day, when the work on it is done, and when a
  // building is founded beside it, which may have taken the street before it (L-207) —: where the street the door opens to
  // is closed now (a wall, a building, the water — or a pocket of it shut in, smaller than the ground another side opens
  // onto: L-216 —), or the way in no longer fits before it (the ground fell away, something took the street its steps went
  // down, or the ground their treads stand on: L-195, L-207), the door moves to the first side open where the way in fits;
  // where it fits on none, a closed street — its side's, or the tile before the door itself — still moves it to the first
  // side open, as before, and an open one keeps it
  function doorRule(b) {
    const rec = b.ip; const m0 = openTiles(b, rec.s); const shut = !(m0 & (rec.o || m0)) || !m0 || !frontOpen(b, In.shellOf(b));
    if (!shut && entryOk(b, rec)) { sayEntry(b, true); return; }
    let to = fitSide(b, rec); const ok = !!to; let moved = false;
    // (where it fits on none: the first side whose door — the shell's for that side: a form's gate stands where the form has it,
    // not on any of the side's open tiles — opens onto the biggest ground; else the first side open, as before: L-514)
    if (!to && shut) for (const s of SIDES) { const m = openTiles(b, s); if (m && frontOpen(b, shellFor(b, s === rec.s && m === rec.o ? rec : Object.assign({}, rec, { s, o: m })))) { to = { s, o: m }; break; } }
    if (!to && shut) for (const s of SIDES) { const m = openTiles(b, s); if (m) { to = { s, o: m }; break; } }
    if (to && (to.s !== rec.s || to.o !== rec.o)) { rec.s = to.s; rec.o = to.o; rec.r++; fact(b, 'reforma', 'porta ' + to.s); moved = true; }
    // (said: fits, or fits on no side open; a door left on a street shut all round says nothing)
    if (to || !shut) sayEntry(b, ok); else entrySaid.delete(b.id);
    if (moved) secure(b); // (the plan of the door's new side: a home still holds its household)
  }
  // (a building founded: the doors standing round it, as far as a door's steps run on into the street — two tiles —, judged
  // again now, not at the next turn of the day: the street it took was theirs a moment ago — L-207)
  function besides(b) {
    for (const c of G.S.buildings.values()) {
      if (c === b || !c.ip || !c.built || c.type === 'ruin' || !TYPES[c.type] || c.ip.t !== c.type) continue;
      if (b.x < c.x + c.w + 2 && b.x + b.w > c.x - 2 && b.y < c.y + c.h + 2 && b.y + b.h > c.y - 2) doorRule(c);
    }
  }
  In.complete = function (b, from) {
    if (!b) return; if (!b.ip) { if (TYPES[b.type]) In.found(b); return; }
    if (b.ip.t !== b.type) retype(b, b.ip.t, 'reforma'); else fact(b, 'pronto');
    // (and its door judged now, as at the turn of the day: the turn and a founding beside it pass a building at work by — its
    // plan is not walked yet —, and the street before it may have been taken, or the ground under its steps changed, while
    // the work went on: done, it opens where the way in fits — L-207)
    if (TYPES[b.type]) doorRule(b);
  };
  // the type changed under the record (a hut rebuilt as a house, a shack made a hut): a renovation, with its own new plan —
  // the family kept if the new type still has it, the record's frozen context otherwise kept as it was
  function retype(b, from, why) {
    const rec = b.ip; if (!TYPES[b.type]) { rec.t = b.type; rec.r++; fact(b, why, from + '>' + b.type); return; }
    const ctx = In.contextOf(b); rec.t = b.type; rec.u = TYPES[b.type].use; rec.k = ctx.k; rec.e = ctx.e;
    const c = In.familiesFor(rec); if (!c.ok.includes(rec.f)) rec.f = chooseFamily(b, rec);
    rec.r++; rec.fx = []; fact(b, why, from + '>' + b.type);
    secure(b);
  }
  In.retype = (b, from) => { if (b && b.ip && b.ip.t !== b.type) retype(b, from || b.ip.t, 'reforma'); };
  // the lot grown in place — a town raising its monument a step up the type's ladder (village.js, D-106): the same building,
  // its record kept with its facts; its lot (rec.n) the new one, the family checked again, a fact of it, the door judged again
  // on the shell it has now, and the doors about it whose street the bigger lot may have taken
  In.resized = function (b, from) {
    if (!b || !b.ip || !TYPES[b.type] || b.ip.n === b.w) return; const rec = b.ip;
    rec.n = b.w; const c = In.familiesFor(rec); if (!c.ok.includes(rec.f)) rec.f = chooseFamily(b, rec);
    rec.r++; rec.fx = []; fact(b, 'ampliado', (from || '') + '>' + b.w); placeDoor(b); secure(b); besides(b);
  };
  In.ruin = function (b, cause) { if (!b || !b.ip) return; b.ip.r++; fact(b, 'ruina', cause || ''); };
  In.abandon = function (b) { if (!b || !b.ip) return; b.ip.r++; fact(b, 'abandono'); };
  In.damage = function (b, cause) { if (!b || !b.ip) return; const h = b.ip.h; const last = h[h.length - 1]; if (last && last[1] === 'dano' && last[0] === G.S.day) return; fact(b, 'dano', cause || ''); };
  // a renovation asked for by someone (the owner who rebuilds: C1's activity, after the real work and the real cost)
  In.renovate = function (b, o) {
    if (!b || !b.ip || !G.inSim) return { ok: false, why: 'fora do passo do mundo' };
    const rec = b.ip; o = o || {}; const to = Object.assign({}, rec);
    if (o.fam) { const c = In.familiesFor(Object.assign({}, rec)); if (!c.ok.includes(o.fam)) return { ok: false, why: c.why[o.fam] || 'essa planta não vale aqui' }; to.f = o.fam; }
    // (a side open to the street, where the way in fits — or where it fits on no side open: L-195)
    if (o.side && SIDES.includes(o.side)) { const m = openTiles(b, o.side); if (!m) return { ok: false, why: 'esse lado não dá para a rua' }; to.s = o.side; to.o = m; if (!entryOk(b, to) && fitSide(b, to)) return { ok: false, why: 'a entrada não cabe desse lado' }; }
    // (all asked first, then done: a renovation refused changes nothing)
    rec.f = to.f; rec.s = to.s; rec.o = to.o;
    rec.r++; fact(b, 'reforma', o.fam || o.side || ''); secure(b); return { ok: true };
  };
  // where a house grows when its household no longer fits in it: of the families its record can take there (the catalogue,
  // the record's own frozen context), those whose shell stands on the lot and is bigger than the one it has — a storey more, a
  // loft, a lean-to, a terrace —, the least of them whose plan beds the whole household (want: how many; the ones who live
  // there now, if not said), else the one of them that beds the most, if more than today; with what the work costs (by the
  // floor it adds: the building's own cost and work, in the share of floor that is new). Null where the house has nowhere to
  // grow. Asked by whoever does the work (C1's act-casa.js), who calls In.renovate(b, { fam }) once it is done
  const floorOfShell = P => { let a = 0; for (const l of P.levels) if (l.kind !== 'porao' && l.kind !== 'terraco' && l.area) a += (l.area[2] - l.area[0]) * (l.area[3] - l.area[1]); for (const x of P.annex) a += (x.r[2] - x.r[0]) * (x.r[3] - x.r[1]); return a; };
  const shape = P => ({ floors: P.levels.filter(l => l.kind !== 'porao' && l.kind !== 'terraco' && l.kind !== 'jirau').length, loft: P.levels.some(l => l.kind === 'jirau'), annex: P.annex.length, roof: P.levels.some(l => l.kind === 'terraco') });
  In.growFam = function (b, want) {
    if (!b || !b.ip || !TYPES[b.type] || TYPES[b.type].use !== 'casa' || b.type === 'ruin') return null;
    const rec = b.ip; const now = In.plan(b); if (!now || !now.ok) return null;
    if (!(want > 0)) { want = 0; for (const v of G.S.villagers.values()) if (v.home === b.id) want++; }
    const P0 = shellPlan(b, rec, now.shellFam || rec.f); if (!P0 || P0.errs.length) return null; const a0 = floorOfShell(P0), s0 = shape(P0);
    const cands = [];
    for (const g of In.familiesFor(rec).ok) {
      if (g === rec.f || shellOfFam(g) === shellOfFam(rec.f)) continue;
      const P = shellPlan(b, rec, g); if (!P || P.errs.length) continue; const a = floorOfShell(P); if (a <= a0 + 0.5) continue;
      cands.push({ g, a, sh: shape(P) });
    }
    cands.sort((x, y) => x.a - y.a || (x.g < y.g ? -1 : 1));
    let best = null;
    for (const c of cands.slice(0, 6)) {
      const p = build(b, Object.assign({}, rec, { f: c.g })); if (!p.ok || p.fam !== c.g || p.short || p.cap.places <= now.cap.places) continue;
      if (!best || p.cap.places > best.p.cap.places) best = { c, p };
      if (p.cap.places >= want) break;
    }
    if (best) {
      const { c, p } = best;
      const k = Math.max(0.25, (c.a - a0) / a0) * 0.6; const def = G.BDEF[b.type] || {}; const cost = {};
      for (const m in def.cost || {}) cost[m] = Math.ceil(def.cost[m] * k);
      const why = c.sh.floors > s0.floors ? (c.sh.floors - s0.floors > 1 ? (c.sh.floors - s0.floors) + ' andares' : 'um andar') : c.sh.annex > s0.annex ? 'um anexo' : c.sh.loft && !s0.loft ? 'um jirau' : c.sh.roof && !s0.roof ? 'um terraço' : 'mais chão';
      return { fam: c.g, from: rec.f, now: now.cap.places, places: p.cap.places, want, floor0: r2(a0), floor: r2(c.a), cost, work: Math.ceil((def.work || 20) * k), why };
    }
    return null;
  };
  // a new use for the same walls (a house become a shop, a hall become a temple): the shell stays, the inside follows the use
  In.reuse = function (b, use) {
    if (!b || !b.ip || !G.inSim) return { ok: false, why: 'fora do passo do mundo' };
    const rec = b.ip; if (rec.u === use) return { ok: true };
    rec.u = use; rec.r++; fact(b, 'uso', use); secure(b); return { ok: true };
  };
  // a door opened, shut, locked or unlocked by someone (the body and the people the same): forgotten at the turn of the day
  // (dentro: the hand is on the inside of the door — the body's hands say so by the side of the wall the body is on; the world's people are by
  // the world's record, v.inside. The bar is on the inside: whoever is within unlocks and lifts a bar — by the use's door, In.doorLift —, the
  // body and the people of the world alike; one held there does not. From outside a key opens the lock, never a bar — D-910, L-2160)
  In.useDoor = function (b, id, act, v, dentro) {
    if (!b || !b.ip || !G.inSim) return { ok: false, why: 'fora do passo do mundo' };
    const p = In.plan(b); const d = p && p.doors[id]; if (!d) return { ok: false, why: 'essa porta não existe' };
    const st = In.doorState(b, id); if (st.state === 'bloqueada') return { ok: false, why: 'a porta está bloqueada' };
    if (st.state === 'arrombada') return { ok: false, why: 'a porta foi arrombada: não fecha até ser consertada' };
    const own = keyed(v, b); const within = !!v && !v.jail && !v.captive && (dentro === true || v.inside === b.id);
    if (act === 'destrancar' && within) { const L = barOf(b, id); if (L) { const u = L.lift(b, id, v); if (!u || !u.ok) return u || { ok: false, why: 'a tranca não sai' }; } }
    else if ((act === 'trancar' || act === 'destrancar') && !own) return { ok: false, why: 'só quem mora ou trabalha aqui tem a chave' };
    else if (act === 'destrancar' && barOf(b, id)) return { ok: false, why: 'a tranca está do lado de dentro' };
    if (act === 'abrir' && st.state === 'trancada') return { ok: false, why: 'está trancada' };
    rec_dr(b)[id] = act === 'abrir' ? 1 : act === 'trancar' ? 2 : 0;
    return { ok: true, state: In.doorState(b, id).state };
  };
  const rec_dr = b => b.ip.dr || (b.ip.dr = {});
  // the turn of the day: the doors back to their rule; a door that no longer opens on open ground moves (a renovation);
  // a type changed by someone else becomes a renovation; the households that moved in, a fact
  // (who takes a house its head left by dying: the partner, a child, a grandchild — the heir; anyone else moved in)
  const kinOf = (dead, v) => !!(dead && v && (dead.partner === v.id || v.mother === dead.id || v.father === dead.id || (dead.kids || []).includes(v.id) || [v.mother, v.father].some(pid => { const pa = G.S.villagers.get(pid) || G.S.dead.get(pid); return pa && (pa.mother === dead.id || pa.father === dead.id); })));
  // the wealth of now (F6, D-992; the tavern's of D-661, D-724): the step a building's record keeps (rec.q, 0 to 2 — what the
  // plans of its type lay out by: the tavern's round tables and the owner's chair of the rich, the long ones with benches of the
  // poor) is its owner's now, said by a rule of its use: In.wealthRule(use, fn, o) — fn(b) → { up, keep, … what it read }, or null
  // where there is no owner to read. A rule reads through the doors of the world's owners — the coins of a house by the ledger
  // (G.Eco.purse), the merchant house's banner (h.elite), the people's treasury — and never writes; never a number of its own,
  // nor one frozen at the founding: up, the step the owner's wealth reaches now; keep, the step it still holds (a band: a purse
  // about a mark does not turn it back and forth). Only here is the step written (rule 273): judged at the turn of the day, up at
  // up, down only under keep, one change in o.days days at the most (the patience: 20) — a renovation of the record, with its
  // fact 'riqueza'
  const WEALTH = {};
  // (In.wealthNow(b, q): the step set now, with no wait and no fact — a record that was never judged, a house another household came to live in: its
  // walls are who lives there now, not a change of theirs, D-1506 —; q: the step the rule gives, from who owns the use and has just
  // counted who lives there, in the world's step: act-casa.js)
  In.wealthRule = function (use, fn, o) { if (typeof fn === 'function') WEALTH[use] = { fn, days: (o && o.days) || 20 }; else delete WEALTH[use]; };
  // the band of the steps (the tavern's, D-724), for any rule: an amount n its owner has now — read by the rule through the doors —
  // and the two marks m: up, the middle step from m[0] and the rich one from m[1]; keep, the rich step down to 0.6 of m[1] and the
  // middle one down to half m[0] — so a purse about a mark does not turn the step back and forth —; top: the rich step whatever the
  // amount (the merchant house's banner). Pure: it reads nothing of the world
  In.wealthBand = (n, m, top) => ({ up: top || n >= m[1] ? 2 : n >= m[0] ? 1 : 0, keep: top ? 2 : n >= m[1] * 0.6 ? 2 : n >= m[0] * 0.5 ? 1 : 0 });
  const ruleOf = b => (b && b.ip ? WEALTH[(TYPES[b.ip.t] || {}).use] : null);
  const stepQ = q => Math.max(0, Math.min(2, q | 0));
  // (the reading of a building's wealth now — pure: for the turn of the day, the drawing, the proofs: what the rule read, and up,
  // keep, now and to, the step the turn of the day would give it, the patience aside; null with no rule or no owner)
  In.wealthOf = function (b) {
    const W = ruleOf(b); const w = W ? W.fn(b) : null; if (!w) return null;
    const now = b.ip.q | 0, up = stepQ(w.up), keep = stepQ(w.keep);
    return Object.assign({}, w, { up, keep, now, to: up > now ? up : keep < now ? keep : now });
  };
  In.wealthDays = b => { const W = ruleOf(b); return W ? W.days : 0; };
  In.wealthNow = function (b, q) { if (!b || !b.built || !ruleOf(b)) return; const rec = b.ip, era = rec.q | 0; rec.q = stepQ(q); if (rec.q !== era) rec.r++; };
  function wealthStep(b) {
    const rec = b.ip; const w = In.wealthOf(b); if (!w || w.to === (rec.q | 0)) return;
    let last = -Infinity; for (const f of rec.h) if (f[1] === 'riqueza') last = f[0]; if (G.S.day - last < In.wealthDays(b)) return;
    rec.q = w.to; rec.r++; fact(b, 'riqueza', String(w.to));
  }
  In.onNewDay = function () {
    const S = G.S;
    const heads = new Map(), dwell = new Map();
    for (const v of S.villagers.values()) { if (!v.home) continue; dwell.set(v.home, (dwell.get(v.home) || 0) + 1); if (v.age < 16) continue; const h = heads.get(v.home); if (!h || v.age > h.age || (v.age === h.age && v.id < h.id)) heads.set(v.home, v); }
    for (const b of S.buildings.values()) {
      if (!TYPES[b.type] && !(b.ip && b.type === 'ruin')) continue;
      if (!b.ip) { In.found(b); continue; }
      const rec = b.ip;
      if (rec.dr && Object.keys(rec.dr).length) rec.dr = {};
      if (b.type === 'ruin') continue;
      if (rec.t !== b.type && b.built) { retype(b, rec.t, 'reforma'); continue; }
      if (!b.built) continue;
      // (the door: where its street is closed, or the way in no longer fits before it, it moves — doorRule)
      doorRule(b);
      // (its owner's wealth of now, where its use has a rule — the tavern's: D-661, F6)
      wealthStep(b);
      if (TYPES[b.type].use === 'casa') {
        const head = heads.get(b.id) || null; const hid = head ? head.id : 0; const n = dwell.get(b.id) || 0;
        // (the last of the household gone: empty from today — a house nobody lived in yet is only new —; given up after
        // In.LEFT days empty, and the plan shows the house left behind; lived in again, the house is its own once more)
        if (n) { rec.vz = 0; if (rec.ab) { rec.ab = 0; rec.r++; secure(b); } }
        else if (rec.nm) rec.vz = S.day;
        else if (rec.vz && !rec.ab && S.day - rec.vz >= In.LEFT) { rec.ab = S.day; rec.r++; fact(b, 'abandono'); secure(b); }
        rec.nm = n;
        // (a new head: the heir of the one who died there, or a household that moved in)
        if ((rec.hh || 0) !== hid) {
          const was = rec.hh ? S.dead.get(rec.hh) : null; rec.hh = hid;
          if (hid) { if (was && kinOf(was, head)) fact(b, 'heranca', head.name + ' de ' + was.name); else fact(b, 'morada', head.name); }
        }
      }
    }
  };
  // a record broken or lost (a damaged save, a building of an older world): made again from the building as it stands
  function repair(b) {
    const r = b.ip; const ok = r && typeof r === 'object' && typeof r.f === 'string' && FAMS[r.f] && Number.isInteger(r.r) && typeof r.t === 'string' && SIDES.includes(r.s) && Array.isArray(r.h);
    if (ok) { if (!Array.isArray(r.fx)) r.fx = []; if (!r.dr || typeof r.dr !== 'object') r.dr = {}; for (const k of ['hh', 'nm', 'vz', 'ab']) if (!Number.isFinite(r[k])) r[k] = 0; if (r.q !== undefined && !(Number.isInteger(r.q) && r.q >= 0 && r.q <= 2)) delete r.q; return false; } // (the wealth of now: a step, or none — D-724, F6)
    const t = TYPES[b.type] ? b.type : TYPES[b.origType] ? b.origType : null; if (!t) { delete b.ip; return false; }
    const ctx = In.contextOf(b); ctx.t = t; b.ip = newRecord(b, ctx, true); if (b.type !== 'ruin') placeDoor(b); b.ip.h.push([G.S.day, 'migrado']); secure(b); return true;
  }
  // (g: the grammar the save's plans were made by — the save's intG, the engine's; 0 for a save of before D-196 — and gt, each
  // type's own over it — the save's intGT; none in a save of before the types had their own: every type at 0, D-990 —: where a
  // type's is older than its grammar now, every record of that type is judged as one of an older version is — the door, and a
  // home's household still held by the plan it has now —, whatever its own version; the records of the other types, never)
  const olderG = (g, gt, t) => g !== undefined && (!(g >= In.VERSION) || (g === In.VERSION && ((gt && gt[t]) | 0) < (In.VERSION_T[t] | 0)));
  In.migrate = function (g, gt) {
    const oldG = t => olderG(g, gt, t); let n = 0; for (const b of G.S.buildings.values()) if ((TYPES[b.type] || (b.type === 'ruin' && TYPES[b.origType])) && repair(b)) n++;
    // (a record of an older version — v 1: before the door of a building of work went before an open tile of its street and
    // the way in asked for that tile, L-209; v 2: before a side open onto a pocket, smaller than the ground another side opens
    // onto, stopped being a side open to the street, L-216; v 3: before the grammar of In.VERSION 2, whose plans fit the body's
    // places and the flights' ends, D-088 —: its door judged now, as the turn of the day judges it, so a plan that changed
    // under an old save opens where the way in fits from its first frame — whoever was inside goes out by the new door, the
    // stalls stand by it, the town's streets are where its houses open; and its family, where the type no longer has it (the
    // list of a type changed: L-283), another, chosen as a new building's would be, with the fact. A record of this version, in a
    // save of this grammar, is never judged on loading: what a save and a load give back is the same)
    for (const b of G.S.buildings.values()) {
      const r = b.ip; if (!r || (!oldG(r.t) && (r.v | 0) >= REC_V)) continue; r.v = REC_V;
      // (and where the type has its form's family and it is laid out for the record's people — D-093: the temple —, that family,
      // the one the god and the 3D draw: an old temple there becomes the form's, not a hall the form does not have; chosen as a
      // new building's is, so only where the form's is laid out)
      // (and a home's family whose top no longer fits the roof its people builds — the Roman ínsula's flat roof became the god's
      // hip one (D-082), and an old record's terrace a floor under that roof, L-402 —: out too, as one the type no longer has.
      // Not the god's storeys of D-082: an old house of more storeys stands as it was built, its household in it)
      const T = TYPES[r.t]; const out = !!T && (!(T.fams || []).includes(r.f) || !!(In.HOME && In.HOME.roofFits && !In.HOME.roofFits(r)));
      const f1 = T && b.type !== 'ruin' && (out || (T.formFam && r.f !== T.formFam)) ? chooseFamily(b, r) : r.f;
      if (f1 !== r.f && (out || f1 === T.formFam)) { const f0 = r.f; r.f = f1; r.r++; r.fx = []; fact(b, 'reforma', 'família ' + f0 + '>' + r.f); }
      if (!b.built || b.type === 'ruin' || !TYPES[b.type] || r.t !== b.type) continue;
      const d0 = doorOf(b), s0 = r.s + '/' + r.o; doorRule(b); secure(b); if (d0 && r.s + '/' + r.o !== s0) outOfPocket(b, d0);
    }
    return n;
  };
  // (and whoever the save left in a pocket before the old door — a save keeps those inside at the door of then, outside: the
  // family of a hut whose door faced a tile between three cliffs, L-216 —, out at the new one, on the street: everyone on that
  // ground but the body the player lives, who walks out by the house, in and out at its new door)
  function outOfPocket(b, d0) {
    const S = G.S, W = G.W; if (!W.walkableXY(d0[0], d0[1])) return; const L = W.reachIds(); const ro = L[W.idx(d0[0], d0[1])];
    const d1 = In.planDoor(b); if (!d1 || ro < 0) return; const rn = L[W.idx(d1[0], d1[1])]; if (rn === ro || regSize(L, ro) >= regSize(L, rn)) return;
    for (const v of S.villagers.values()) {
      if (v.inside || v.aboard || v.captive || v.jail || v.air || v.held || v.ug || (S.avatar && S.avatar.id === v.id) || !W.inb(v.x, v.y) || L[W.idx(v.x, v.y)] !== ro) continue;
      v.x = d1[0]; v.y = d1[1]; v.path = null; v.moving = false;
    }
  }
  G.saveHooks = G.saveHooks || [];
  // (the record goes into the save with its building; loading a world without records — an older save, a ready-made world —
  // gives each building one from what it is on the day it is loaded, the same each time)
  // (and the grammar its plans were made by: the engine's, intG, and each type's own over it, intGT — written only where a type
  // has one: a save with none is the save of before, byte for byte — D-990)
  const ownG = () => { const o = {}; for (const t of Object.keys(In.VERSION_T).sort()) if ((In.VERSION_T[t] | 0) > 0) o[t] = In.VERSION_T[t] | 0; return o; };
  G.saveHooks.push({ save(out) { out.intG = In.VERSION; const gt = ownG(); if (Object.keys(gt).length) out.intGT = gt; }, load(o) { cache.clear(); In.migrate((o && o.intG) || 0, o && o.intGT); } });

  // ------------------------------ the catalogue (what the proofs and the god read) ------------------------------
  In.catalog = function (rec) {
    const c = In.familiesFor(rec); const of = (o, kind) => Object.keys(o).map(id => ({ id, name: FAMS[id].name, why: o[id], kind }));
    return { ok: c.ok.map(id => ({ id, name: FAMS[id].name })), arch: of(c.arch, 'arquitetura'), gen: of(c.gen, 'gerador'), no: of(c.arch, 'arquitetura').concat(of(c.gen, 'gerador')) };
  };
  In.famName = id => (FAMS[id] ? FAMS[id].name : id);
  In.uncache = () => { cache.clear(); shells.clear(); stores.clear(); job = null; }; // (for the proofs)
  In.untable = () => { tables.clear(); tline.length = 0; inT.clear(); if (job && job.table) job = null; }; // (for the proofs: the tables made again)

  // ------------------------------ the ports, on ------------------------------
  // the interiors are the gameplay's ground (§36): what a house, a shelf or a stall holds is what its furniture keeps (C1's
  // G.Depot asks In.depotStores), and the door the world's people come out by is the plan's (villagers.js asks In.planDoor)
  // — measured over twenty years in three worlds before they were turned on: they move little of the world, and nothing
  // for the worse (D-053). Only here are they turned on (guard, rule 22)
  if (G.Depot) G.Depot.stores = In.depotStores;
  if (G.Vg) G.Vg.planDoor = In.planDoor;
})(window.G);
