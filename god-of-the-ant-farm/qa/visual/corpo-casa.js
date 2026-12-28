// corpo-casa: the body goes into a house for real — in Node, without a browser (the simulation of qa/nodemundo.js, with the body's
// files after it; the plans are G.Interiors', the walking the body's own controller, frame by frame as the game's main.js):
//   node qa/visual/corpo-casa.js [mundo]       (default: the ready world «metropole»)
// The proofs (Etapa 2: "entrar e sair de prédios de verdade"):
//   1. from the street to the door of the plan (Interiors.planDoor): shut, it stops the body; the hands open it — the world
//      does it in its step (Interiors.useDoor, the door's state the world's) —, and the body walks in
//   2. indoors: the world has it inside (v.inside, set in the world's step), its storey kept with it (S.avatar.lv); it walks
//      only where the plan lets one stand (Interiors.walk) and its feet are on the plan's floor (Interiors.floorY)
//   3. up the stairs to the storey above and down again (the flight's ramp; the storey changing at its top), never through a
//      wall, a piece of furniture, a floor or a ceiling
//   4. to bed: its own bed, the world's sleep, lying on it; awake, beside it
//   5. out by the door: the world has it outside again, no storey kept
//   6. the bad cases: saved and loaded indoors (indoors still, the same storey and place), the god takes the house away with the
//      body in it (the body is put out by the world, never left in the air), the body dies indoors (the god takes over, the
//      house as it was), a door the world locks (someone else's house: knocking only)
const path = require('path');
const M = require(path.join(__dirname, '..', 'nodemundo.js'));
const G = M.load({ qa: true, extra: ['js/space.js', 'js/people3d.js', 'js/possess.js', 'js/interact.js', 'js/avatar.js', 'qa/visual/corpo-qa.js'] });
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | corpo-casa ${name} | ${info}`); if (!c) fails.push(name); };
M.pronto(process.argv[2] || 'metropole');
let S = G.S; const W = G.W, TL = G.Space.TILE, In = G.Interiors, Sp = G.Space;
const RDT = 1 / 30;
const frame = () => { G.debug.step(RDT * G.Space.TIME); G.Avatar.frame(RDT); };
const IN = G.Avatar.input;
const stop = () => { IN.mx = 0; IN.mz = 0; IN.run = false; };
// (the verifier — what weighs, S0 to S2; the old rule of qa.js for the body indoors, which the plan's rooms replace, counted apart)
let oldRule = 0;
const vbad = () => QA.check().filter(q => q.sev <= 2).filter(q => { if (/sem estar dormindo em casa/.test(q.msg) && G.Possess.indoorOK && G.Possess.body() && G.Possess.indoorOK(G.Possess.body())) { oldRule++; return false; } return true; });
const vtxt = l => (l.length ? l.slice(0, 3).map(q => `S${q.sev} ${q.sys}: ${q.msg}`).join(' · ') : 'verificador limpo');
// the body walked toward a point of the world (metres), as a player holds the stick: until there, or stuck
function walkTo(X, Z, max, near) {
  const st = G.Avatar.state(); let k = 0, still = 0, last = [st.X, st.Z];
  for (; k < (max || 600); k++) {
    const dx = X - st.X, dz = Z - st.Z; if (Math.hypot(dx, dz) < (near || 0.15)) break;
    IN.camYaw = Math.atan2(dz, dx); IN.mz = 1; IN.mx = 0; frame(); check();
    // (a flight taken goes by itself to its end — a ladder hand over hand, slow and nearly straight up: its 4 mm a frame along
    // the ground were taken for the body stuck, and the walk ended half way up the ladder of the house#23766 of the
    // generation-15 metropole, the feet at 0,61 m, T-514)
    if (st.loco === 'stair') { still = 0; last = [st.X, st.Z]; continue; }
    if (Math.hypot(st.X - last[0], st.Z - last[1]) < 0.004) { if (++still > 25) break; } else still = 0; last = [st.X, st.Z];
  }
  stop(); for (let q = 0; q < 6; q++) { frame(); check(); }
  return { k, d: Math.hypot(X - st.X, Z - st.Z) };
}
// (every frame: the body indoors stands only where its plan lets one stand, on the plan's floor — and never anywhere the world's
// ground does not hold it outdoors)
let bad = [];
function check() {
  const v = G.Possess.body(), st = G.Avatar.state(); if (!v || !st || st.loco === 'sleep' || st.loco === 'stair' || st.loco === 'seat') return; // (seated: on the piece, Interiors' place)
  const ins = Sp.indoor(st.X, st.Z, st.lv, st.inB ? st.inB.id : 0);
  if (ins) { if (st.ground && Math.abs(st.Y - ins.y) > 0.03 && !st.stair) bad.push(`pés a ${(st.Y - ins.y).toFixed(2)} m do chão da planta em ${ins.x.toFixed(2)},${ins.z.toFixed(2)} (piso ${ins.lv})`);
    if (!ins.walk) bad.push(`num lugar que a planta não deixa (${ins.code}) em ${ins.x.toFixed(2)},${ins.z.toFixed(2)} piso ${ins.lv}`); }
  else if (!W.walkableXY(v.x, v.y) && !G.Possess.afloat(v)) bad.push(`fora, num lugar onde o mundo não anda (${v.x.toFixed(2)},${v.y.toFixed(2)})`);
}
// a path over a storey of a plan (cells of 25 cm where the body fits), from a point to another (metres of the lot) — through the
// doors of its rooms too, as one goes: square through a door's middle, the hands opening it on the way (follow). The ladder of
// the house#2924 of the new metropole stood behind its bedroom's door, shut by the house's rule: no path to it — T-155
function pathIn(b, p, lv, from, to) {
  // (round a shut hatch, not over it: from its landing, straight over it is the way down; and round a flight that goes up from
  // this storey — a ladder along the wall too —: it is taken from its foot, never walked across, Avatar's takeFlight)
  const ups = p.stairs.filter(s => s.kind !== 'degraus' && s.lv0 === lv); const onUp = (x, z) => ups.some(s => x > s.r[0] - 0.02 && x < s.r[2] + 0.02 && z > s.r[1] - 0.02 && z < s.r[3] + 0.02);
  // (a door of the rooms — the plan's, shut or open; not one to the street —: the way square through it, from a stride before
  // its middle to a stride past it, is a corridor the body takes whole)
  const doors = p.doors.map((d, id) => { const w = p.walls[d.wall]; if (!w || w.lv !== lv || d.outer) return null; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const ux = (w.b[0] - w.a[0]) / L, uz = (w.b[1] - w.a[1]) / L;
    return { id, M: [w.a[0] + ux * d.at, w.a[1] + uz * d.at], u: [ux, uz], n: [-uz, ux], half: Math.max(0.1, d.w / 2 - 0.25) }; }).filter(Boolean);
  const doorOf = (x, z) => { for (const d of doors) { const dx = x - d.M[0], dz = z - d.M[1]; if (Math.abs(dx * d.u[0] + dz * d.u[1]) <= d.half && Math.abs(dx * d.n[0] + dz * d.n[1]) <= 0.7) return d; } return null; };
  // (a point the body stands on with r of its rim round it, all ways — a door's corridor taken whole)
  const fits = (x, z, r) => { const d = doorOf(x, z); if (d) { const q = Sp.indoor(b.x * TL + x, b.y * TL + z, lv, b.id); return !!q && (q.walk || q.door === d.id); }
    for (const [dx, dz] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r], [r * 0.7, r * 0.7], [-r * 0.7, r * 0.7], [r * 0.7, -r * 0.7], [-r * 0.7, -r * 0.7]]) { const q = Sp.indoor(b.x * TL + x + dx, b.y * TL + z + dz, lv, b.id); if (!q || !q.walk || onUp(x + dx, z + dz)) return false; } return true; };
  // (straight there where the body goes all along it — a hand's breadth to spare on each side, as a player walks to what is in
  // sight —; else by the cells of the plan, the body's rim and a little more round each; else by cells of half that, the rim
  // brushing what is beside it, as the body slides along it: in the house#15806 of the old metropole the foot of the ladder was
  // between two mats, with no cell's middle that had room for more)
  const line = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0); for (let t = 0; t <= L + 1e-9; t += 0.1) { const f = L ? t / L : 0; if (!fits(x0 + (x1 - x0) * f, z0 + (z1 - z0) * f, 0.3)) return false; } return true; };
  if (line(from[0], from[1], to[0], to[1])) return [to.slice()];
  const cells = (cs, r) => { const n = Math.round(p.grid.n * p.grid.cs / cs); const c = (x, z) => [Math.floor(x / cs), Math.floor(z / cs)]; const [sx, sz] = c(from[0], from[1]), [tx, tz] = c(to[0], to[1]);
    const prev = new Map(); const key = (x, z) => z * n + x; const q = [[sx, sz]]; prev.set(key(sx, sz), null);
    for (let i = 0; i < q.length; i++) { const [x, z] = q[i]; if (x === tx && z === tz) break;
      for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + dx, Z = z + dz; if (X < 0 || Z < 0 || X >= n || Z >= n || prev.has(key(X, Z))) continue; if (!(X === tx && Z === tz) && !fits((X + 0.5) * cs, (Z + 0.5) * cs, r)) continue; prev.set(key(X, Z), [x, z]); q.push([X, Z]); } }
    if (!prev.has(key(tx, tz))) return null; const out = []; let cur = [tx, tz]; while (cur) { out.unshift([(cur[0] + 0.5) * cs, (cur[1] + 0.5) * cs]); cur = prev.get(key(cur[0], cur[1])); } return out; };
  const out = cells(p.grid.cs, 0.34) || cells(p.grid.cs / 2, 0.26); if (!out) return null;
  // (through a door's corridor: a stride before its middle — where the hands open it —, its middle, a stride past it)
  const res = [];
  for (let k = 0; k < out.length; k++) {
    const d = doorOf(out[k][0], out[k][1]); if (!d || k === out.length - 1) { res.push(out[k]); continue; }
    const k0 = k; while (k + 1 < out.length - 1 && doorOf(out[k + 1][0], out[k + 1][1]) === d) k++;
    const sd = (P, s0) => ((P[0] - d.M[0]) * d.n[0] + (P[1] - d.M[1]) * d.n[1] >= 0 ? s0 : -s0);
    const a = sd(k0 ? out[k0 - 1] : from, 0.45), e = sd(out[k + 1], 0.45); if (Math.sign(a) === Math.sign(e)) { for (let j = k0; j <= k; j++) res.push(out[j]); continue; } // (by it, not through it)
    const A = [d.M[0] + d.n[0] * a, d.M[1] + d.n[1] * a]; A.door = d.id; res.push(A, d.M.slice(), [d.M[0] + d.n[0] * e, d.M[1] + d.n[1] * e]);
  }
  return res;
}
let followAt = ''; // (where the last follow stopped short: the body's point, the one it did not reach, what blocked it)
let waited7 = 0; // (the seconds the body waited at the place of part 7 for the house's people to let it go)
const follow = (b, pts) => { followAt = ''; for (const pt of pts) { const r = walkTo(b.x * TL + pt[0], b.y * TL + pt[1], 200, 0.12);
  // (before a door of the rooms: open, or opened by the hands — the world doing it in its step)
  const ds = pt.door !== undefined && In.doorState(b, pt.door); if (ds && ds.state !== 'aberta') { G.Possess.apply(w => In.useDoor(b, pt.door, 'abrir', w)); frame(); }
  if (r.d > 0.3) { const st = G.Avatar.state();
  const q = Sp.indoor(st.X, st.Z, G.Possess.level(), b.id); followAt = `parado em ${(st.X - b.x * TL).toFixed(2)},${(st.Z - b.y * TL).toFixed(2)} (célula ${q ? q.code : '-'}), a ${r.d.toFixed(2)} m de ${pt[0].toFixed(2)},${pt[1].toFixed(2)}; barrado por ${st.block || 'nada'}`; return false; } } return true; };
// to a point of a storey of the house, by its stairs, storey by storey (up or down the flight between each two)
// (why the last goTo stopped short, for the proof's line)
let goWhy = '';
function goTo(b, p, lv, to) {
  const st = G.Avatar.state(); goWhy = '';
  for (let k = 0; k < 8 && G.Possess.level() !== lv; k++) {
    const cur = G.Possess.level(); const up = lv > cur; const s = p.stairs.find(q => q.kind !== 'degraus' && (up ? q.lv0 === cur : q.lv1 === cur));
    if (!s) { goWhy = `nenhuma escada do piso ${cur}`; return false; } const from = up ? s.a : s.b, dest = up ? s.b : s.a;
    const pa = pathIn(b, p, cur, [st.X - b.x * TL, st.Z - b.y * TL], from); if (!pa || !follow(b, pa)) { goWhy = `${pa ? 'não chegou' : 'nenhum caminho'} à escada ${s.kind} do piso ${cur}${followAt ? ': ' + followAt : ''}`; return false; }
    if (up) walkTo(b.x * TL + dest[0], b.y * TL + dest[1], 600, 0.2);
    else { // (down: E at its landing — the hatch opened by hand)
      // (turned to the hatch, as one goes to it — the body, not only the eye: the house#15806 of the old metropole has the bed
      // beside the landing, and the body come up from it faced the bed — T-155)
      let best = null; for (let k = 0; k < 20 && !(best && best.id === 'escada' && !best.t.up); k++) { const r = s.r; IN.camYaw = st.yaw = Math.atan2(b.y * TL + (r[1] + r[3]) / 2 - st.Z, b.x * TL + (r[0] + r[2]) / 2 - st.X); best = G.Interact.best(); frame(); }
      if (best && best.id === 'escada') G.Interact.run(best); else goWhy = `no alto da escada ${s.kind}, o E oferece ${best ? `«${best.label}»` : 'nada'}`;
      for (let k = 0; k < 600 && st.loco === 'stair'; k++) { frame(); check(); } }
    if (G.Possess.level() === cur) { goWhy = goWhy || `a escada ${s.kind} não levou ao piso seguinte`; return false; }
  }
  const pa = pathIn(b, p, lv, [st.X - b.x * TL, st.Z - b.y * TL], to); if (!pa) goWhy = `nenhum caminho no piso ${lv}`; return !!pa && follow(b, pa);
}
// a house of the world with a plan, its door on a street, a grown-up living in it who can be lived; and the body by its door.
// One the city will not rebuild while the proof runs: it densifies from its heart out (City.upgradeHomes: the house nearest
// the town's middle becomes a sobrado), so the farthest from it — the house#2924 of the new metropole, the nearest, was made a
// sobrado in the middle of the proof, the body put out: T-155 —; of those, one with stairs up from its entrance's storey and
// a seat or a table the walk from the door reaches, away from where the house offers its own activities (part 7 sits on it)
// (where the body's own house offers its activities — act-lar.js offers: the meal at the first place to eat of the storey, the
// supper at its first fire —, metres of the lot: there E offers the activity before the place, the activity's word over the
// place's at the same spot (interact.js). A place more than a metre from both is the place's: T-322, and T-348 — the sobrado#17374
// of the metrópole of the generation 11 has only the table, where the meal is offered, and the brazier, its fire)
const MEAL = ['comer', 'sentar', 'aquecer'], FIRE = ['cozinhar', 'assar', 'aquecer'];
const offerAt = (b, lv, uses) => { for (const u of uses) for (const q of In.slots(b, u)) if (q.item.lv === lv) return [q.spot.x, q.spot.z]; return null; };
const awayOf = (b, lv, x, z) => [offerAt(b, lv, MEAL), offerAt(b, lv, FIRE)].every(m => !m || Math.hypot(x - m[0], z - m[1]) > 1);
// (and a place the plan's own walk for a body comes to from the door — its metres, In.walkIn, kept with the places —: the body
// came in by the door. The place at the north of the low table of the house#14898 of the same metrópole is shut in a nook by the
// stair, the table and the jars, a gap of 0,24 m — the plan has it usable, its reach a cell ±2 away; the walk has no way to it,
// T-348)
const walked = e => e.din < Infinity;
// (a seat of a house E offers as a place to whoever is in it — walked from the door, and, for one of the house, away from where
// the house offers its own activities)
const seatFor = (b, own) => { const t = In.table(b); return !!t && t.spots.some(e => e.ok && walked(e) && (e.use === 'sentar' || e.use === 'comer') && !e.it.mark && !e.it.tier && (!own || awayOf(b, e.lv, e.x, e.z))); };
// (a house whose plan has no table, seat nor hearth on any storey — most huts —: the meal of the body's own is offered where it
// stands, on the floor, L-398; by the bed, the bed is what the body faces — part 4 there, L-467)
const bare = b => !MEAL.some(u => In.slots(b, u).length);
function houseAndBody() {
  const far = b => { const t = S.settlements.get(b.set); return t ? G.dist(b.x + 0.5, b.y + 0.5, t.cx, t.cy) : 0; };
  const homes = [...S.buildings.values()].filter(b => b.built && In.has(b) && (b.type === 'house' || b.type === 'sobrado') && In.planDoor(b)).sort((a, b) => far(b) - far(a) || a.id - b.id);
  const order = [];
  for (const b of homes) {
    const p = Sp.planNow(b); if (!p || !p.entrance) continue;
    const v = [...S.villagers.values()].filter(o => o.home === b.id && o.age >= 18 && o.age < 55 && !o.sleeping && G.Possess.can(o).ok).sort((a, c) => a.id - c.id)[0]; if (!v) continue;
    const up = p.stairs.some(s => s.kind !== 'degraus' && s.lv0 === (p.entryLv || 0)), se = seatFor(b, true); order.push({ b, p, v, up, se, bare: bare(b) }); if (up && se) break;
  }
  // (the one with stairs and a seat first — part 7 in the body's own house —, then stairs and no table, seat nor hearth — part 4
  // where the meal is offered at the feet —, then stairs, then a seat, then the farther ones; part 7 goes to a house of another
  // family where the body's own has no seat E offers as a place: in the metrópole of the generation 11 none has, T-348)
  const rank = o => (o.up ? 4 : 0) + (o.se ? 2 : 0) + (o.bare ? 1 : 0); order.sort((a, c) => rank(c) - rank(a));
  for (const { b, p, v } of order) {
    const d = In.planDoor(b); if (G.Possess.body()) G.Possess.release('deus'); G.Avatar.detach();
    G.Vg.endTask(v); v.inside = 0; v.x = d[0]; v.y = d[1]; v.path = null; if (!G.Possess.take(v).ok) continue;
    G.Avatar.attach(v, 0); for (let k = 0; k < 4; k++) frame(); return { b, p, v };
  }
  return null;
}
// (for part 7 where the body's own house has no seat E offers as a place: the nearest house of another family with a plan, its
// door on a street and not locked now, with a seat free on the storey of its entrance that the walk from its door reaches — a
// guest: its house offers no meal nor fire to the body, and E offers the place)
function guestHouse(home, v) {
  const at = q => G.dist(q.x + q.w / 2, q.y + q.h / 2, home.x + home.w / 2, home.y + home.h / 2);
  const homes = [...S.buildings.values()].filter(q => q.id !== home.id && q.id !== v.home && q.built && In.has(q) && (q.type === 'house' || q.type === 'sobrado' || q.type === 'hut' || q.type === 'insula') && In.planDoor(q)).sort((a, c) => at(a) - at(c) || a.id - c.id);
  for (const q of homes) {
    const p = Sp.planNow(q); if (!p || !p.entrance || In.doorState(q, p.entrance.door).state === 'trancada' || !seatFor(q, false)) continue;
    const lv = p.entryLv || 0; if (!In.freeNear(q, lv, 0, 0, 60).some(e => (e.use === 'sentar' || e.use === 'comer') && !e.it.mark && !e.it.tier && In.walkIn(q, e) < Infinity)) continue;
    return { b: q, p };
  }
  return null;
}
// (those about the house and not in it sent a few strides off, to ground the world walks they reach: someone standing by its wall,
// outside it, is whom «E» means there, through the wall — the daughter of the house#25346 by its wall, on the tip of the v37 line:
// «Conversar com sua filha» beside the bed — T-155; as the porta proof does, T-089)
const aside = b => { const cx = b.x + b.w / 2, cy = b.y + b.h / 2, me = G.Possess.body();
  for (const o of S.villagers.values()) { if (o === me || o.inside || Math.hypot(o.x - cx, o.y - cy) * TL > 9) continue; let to = null;
    for (let r = 12; r <= 20 && !to; r += 2) for (let k = 0; k < 16 && !to; k++) { const a = k / 16 * Math.PI * 2, x = cx + Math.cos(a) * r / TL, y = cy + Math.sin(a) * r / TL; if (W.walkableXY(x, y) && W.reaches(o, x, y)) to = [x, y]; }
    if (to) { G.inSim++; G.Vg.endTask(o); o.x = to[0]; o.y = to[1]; o.path = null; G.inSim--; } } };
// (and the beasts by its door, for the walk out of it: the house's dog lay before the sill, and the body stopped at it, as it should —
// T-2189; as the porta proof does, T-2062)
const asideBeasts = b => { const d = In.planDoor(b); if (!d) return; for (const a of S.animals.values()) { if (Math.hypot(a.x - d[0], a.y - d[1]) * TL > 6) continue; let to = null;
  for (let r = 10; r <= 16 && !to; r += 2) for (let k = 0; k < 16 && !to; k++) { const q = k / 16 * Math.PI * 2, x = d[0] + Math.cos(q) * r / TL, y = d[1] + Math.sin(q) * r / TL; if (W.walkableXY(x, y)) to = [x, y]; }
  if (to) { G.inSim++; a.x = to[0]; a.y = to[1]; a.path = null; G.inSim--; } } };
const doorPt = (b, p) => { const e = p.entrance; return [b.x * TL + e.x, b.y * TL + e.z]; };
// (a point straight in from the entrance, k metres past its door — square to the door's wall, as one walks through a door)
const inward = (p, k) => { const e = p.entrance; const d = p.doors[e.door]; const w = p.walls[d.wall]; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; let nx = -(w.b[1] - w.a[1]) / L, nz = (w.b[0] - w.a[0]) / L;
  if ((p.lot.w / 2 - e.x) * nx + (p.lot.w / 2 - e.z) * nz < 0) { nx = -nx; nz = -nz; } return [e.x + nx * k, e.z + nz * k]; };
const walkIn = (b, p, k) => { const o = inward(p, -0.6); walkTo(b.x * TL + o[0], b.y * TL + o[1], 300, 0.08); const i = inward(p, k); return walkTo(b.x * TL + i[0], b.y * TL + i[1], 300); };

// ------------------------------ 1. the door: shut, it stops; opened by the hands, the body walks in ------------------------------
const H = houseAndBody();
if (!H) { ok('há uma casa com planta, porta na rua e um morador que se pode viver', false, 'nenhuma'); }
else {
  const { b, p } = H; let v = H.v; const st = () => G.Avatar.state();
  ok('há uma casa com planta, porta na rua e um morador que se pode viver', true, `${b.type}#${b.id} (${p.fam}, ${p.levels.length} pisos), ${v.name}`);
  // (shut, by the house's own rule or by hand: the world's door)
  G.Possess.apply(w => { In.useDoor(b, p.entrance.door, 'fechar', w); return { ok: true }; }); frame();
  const D = doorPt(b, p); const I1 = inward(p, 1.0);
  const r0 = walkTo(b.x * TL + I1[0], b.y * TL + I1[1], 300);
  const shutIn = v.inside === b.id; const at0 = Math.hypot(st().X - D[0], st().Z - D[1]);
  ok('1. a porta fechada barra o corpo na soleira', !shutIn && In.doorState(b, p.entrance.door).state !== 'aberta', `estado ${In.doorState(b, p.entrance.door).state}; dentro: ${shutIn}; a ${at0.toFixed(2)} m da porta`);
  // (E: the hands open it — the world in its step)
  let best = null; for (let k = 0; k < 20 && !(best && best.id === 'portaPlanta'); k++) { IN.camYaw = Math.atan2(D[1] - st().Z, D[0] - st().X); best = G.Interact.best(); frame(); }
  const r1 = best && best.id === 'portaPlanta' ? G.Interact.run(best) : null; for (let k = 0; k < 60 && G.Avatar.busy(); k++) frame();
  const ds = In.doorState(b, p.entrance.door);
  ok('1. as mãos abrem a porta: o mundo a abre no seu passo (Interiors.useDoor)', !!r1 && ds.state === 'aberta' && ds.by === 'pessoa', `${best ? best.label : 'nada à frente'} → ${ds.state} (por ${ds.by})`);
  bad = []; const r2 = walkIn(b, p, 1.0); frame(); frame();
  ok('2. o corpo entra pela porta: o mundo o tem dentro, o piso guardado com ele', v.inside === b.id && G.Possess.level() === (p.entryLv || 0) && r2.d < 0.3, `dentro de ${v.inside}; piso ${G.Possess.level()}; a ${r2.d.toFixed(2)} m do ponto`);
  ok('2. por dentro só onde a planta deixa ficar, os pés no chão da planta', !bad.length, bad.length ? bad.slice(0, 3).join(' · ') : 'cada quadro na planta');
  // ------------------------------ 3. up the stairs and down ------------------------------
  const s0 = p.stairs.find(s => s.kind !== 'degraus' && s.lv0 === (p.entryLv || 0));
  if (!s0) ok('3. sobe a escada ao piso de cima e desce', true, 'a casa não tem escada (nada a provar)');
  else {
    bad = []; const here = [st().X - b.x * TL, st().Z - b.y * TL]; const foot = s0.a; const path0 = pathIn(b, p, p.entryLv || 0, here, foot);
    const got = path0 && follow(b, path0);
    // (up the flight: along its climb, past its top)
    const top = s0.b;
    const r3 = got ? walkTo(b.x * TL + top[0], b.y * TL + top[1], 600, 0.2) : { d: 9 };
    const l1 = p.levels.find(q => q.lv === s0.lv1); const up = G.Possess.level() === s0.lv1 && Math.abs(st().Y - (Sp.planEntry(b.id).y0 + l1.y + Sp.FLOOR_UP)) < 0.05;
    ok('3. sobe a escada: no topo, o piso de cima (o seu chão)', up && !bad.length, `caminho até o pé: ${path0 ? path0.length + ' passos' : 'nenhum'}; no topo a ${r3.d.toFixed(2)} m; piso ${G.Possess.level()} (quer ${s0.lv1}); pés a ${(st().Y - Sp.planEntry(b.id).y0).toFixed(2)} m (o piso a ${l1.y})${bad.length ? '; ' + bad.slice(0, 2).join(' · ') : ''}`);
    // (and down: E at the landing — the hatch opened by hand —, the flight to its foot)
    { let best = null; for (let k = 0; k < 20 && !(best && best.id === 'escada' && !best.t.up); k++) { const r = s0.r; IN.camYaw = st().yaw = Math.atan2(b.y * TL + (r[1] + r[3]) / 2 - st().Z, b.x * TL + (r[0] + r[2]) / 2 - st().X); best = G.Interact.best(); frame(); }
      if (best && best.id === 'escada') G.Interact.run(best); for (let k = 0; k < 600 && st().loco === 'stair'; k++) frame(); }
    bad = []; const r4 = walkTo(b.x * TL + foot[0], b.y * TL + foot[1], 600, 0.2);
    ok('3. desce a escada: ao pé dela, o piso de baixo', G.Possess.level() === s0.lv0 && r4.d < 0.35 && !bad.length, `ao pé a ${r4.d.toFixed(2)} m; piso ${G.Possess.level()}${bad.length ? '; ' + bad.slice(0, 2).join(' · ') : ''}`);
  }
  // ------------------------------ 4. to bed ------------------------------
  { v.energy = 40; const bd = In.bedOf(v);
    if (!bd) ok('4. dorme na sua cama', true, 'sem cama própria nesta casa (nada a provar)');
    else {
      // (beside the bed, where a body fits: the nearest such point round its sleeping place)
      const fitsAt = (x, z) => { const r = 0.34; for (const [dx, dz] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r], [r * 0.7, r * 0.7], [-r * 0.7, r * 0.7], [r * 0.7, -r * 0.7], [-r * 0.7, -r * 0.7]]) { const q = Sp.indoor(b.x * TL + x + dx, b.y * TL + z + dz, bd.item.lv, b.id); if (!q || !q.walk) return false; } return true; };
      // (one the door reaches on foot: Interiors' own walk from the entrance)
      const R = p.reach && p.reach[bd.item.lv]; const reachedAt = (x, z) => !R || !!R[Math.floor(z / p.grid.cs) * p.grid.n + Math.floor(x / p.grid.cs)];
      // (in the bed's own room, off the flights, and one the way from where the body is — or comes up onto that storey — goes to:
      // the nearest point round the sleeping place had been in the next room, through its wall, on the foot of the ladder — T-155)
      const L = bd.item.lv, inR = (r, x, z) => x > r[0] && x < r[2] && z > r[1] && z < r[3]; const room = p.rooms.find(r => r.lv === L && r.r && inR(r.r, bd.item.x, bd.item.z));
      const onFlight = (x, z) => p.stairs.some(q => q.kind !== 'degraus' && q.lv0 === L && x > q.r[0] - 0.02 && x < q.r[2] + 0.02 && z > q.r[1] - 0.02 && z < q.r[3] + 0.02);
      const arrive = p.stairs.find(q => q.kind !== 'degraus' && (q.lv1 === L || q.lv0 === L)); const from = G.Possess.level() === L ? [st().X - b.x * TL, st().Z - b.y * TL] : arrive ? (arrive.lv1 === L ? arrive.b : arrive.a) : null;
      // (the cells of the room by their distance from the sleeping place: the nearest such)
      const cells = []; for (let j = 0; j < p.grid.n; j++) for (let i = 0; i < p.grid.n; i++) { const x = (i + 0.5) * p.grid.cs, z = (j + 0.5) * p.grid.cs, d = Math.hypot(x - bd.spot.x, z - bd.spot.z); if (d >= 0.4 && d < 2 && (!room || inR(room.r, x, z))) cells.push([d, x, z]); }
      let acc = null; for (const [, x, z] of cells.sort((q, r) => q[0] - r[0])) if (fitsAt(x, z) && reachedAt(x, z) && !onFlight(x, z) && (!from || pathIn(b, p, L, from, [x, z]))) { acc = [x, z]; break; }
      const there = !!acc && goTo(b, p, bd.item.lv, acc);
      // (turned to the bed, as one goes to it — none of the street at its wall)
      aside(b);
      let best2 = null; for (let k = 0; k < 20 && !(best2 && best2.id === 'cama'); k++) { const ya = Math.atan2(b.y * TL + bd.item.z - st().Z, b.x * TL + bd.item.x - st().X); IN.camYaw = ya; st().yaw = ya; best2 = G.Interact.best(); frame(); }
      const r5 = best2 && best2.id === 'cama' ? G.Interact.run(best2) : null; for (let k = 0; k < 90 && !v.sleeping; k++) frame(); for (let k = 0; k < 10; k++) frame();
      const lying = st().loco === 'sleep' && !!st().bed; const onIt = Math.hypot(st().X - (b.x * TL + bd.spot.x), st().Z - (b.y * TL + bd.spot.z)) < 0.05;
      ok('4. deita na sua cama: o sono do mundo, o corpo deitado nela', !!r5 && v.sleeping && lying && onIt && v.inside === b.id, `${bd.item.kind} no piso ${bd.item.lv} (chegou: ${there}${there ? '' : acc ? ', ' + goWhy : ', nenhum lugar ao lado dela'}); ${best2 ? best2.label : 'nada'}; dormindo ${v.sleeping}; deitado ${lying}; na cama ${onIt}; dentro ${v.inside === b.id}`);
      // (awake: up beside the bed, in the room)
      G.Possess.apply(w => { G.Possess.wake(w); return { ok: true }; }); for (let k = 0; k < 8; k++) frame(); bad = []; check();
      ok('4. acordado, levanta ao lado da cama, dentro de casa', !v.sleeping && v.inside === b.id && st().loco === 'ground' && !bad.length, `dormindo ${v.sleeping}; dentro ${v.inside === b.id}; ${st().loco}${bad.length ? '; ' + bad[0] : ''}`);
    }
  }
  // ------------------------------ 7. at a place of the plan: sat down by the hands, up as the player walks ------------------------------
  // (the verb 'lugar': a step to where one gets onto it, the world marks it — S.avatar.use, the place the share-out gives the
  // body —, the body on it, turned as the place is; a gesture of the hands there keeps it seated; walking, up where it got on,
  // the place let go. And seated again, for the save below: loaded, seated on it again)
  // (in the body's own house where it has a seat E offers as a place; else, after the rest, in a house of another family — the
  // body a guest, its house offering no meal nor fire —, saved and loaded seated there: T-348)
  const atPlace = (b, p, own) => {
    let seatedAt = null;
    // (a place free on any storey of the house — the one the body is on first —, a seat or the table first)
    const lv0 = G.Possess.level(); const pl0 = [];
    for (const l of p.levels.slice().sort((a, c) => (a.lv === lv0 ? 0 : 1) - (c.lv === lv0 ? 0 : 1) || a.lv - c.lv)) pl0.push(...In.freeNear(b, l.lv, st().X - b.x * TL, st().Z - b.y * TL, 30).filter(q => G.Interact.PURE.has(q.use) && !q.it.mark && !q.it.tier && In.walkIn(b, q) < Infinity));
    // (not the place of the house's meal nor of its fire: in the body's own house the meal is offered at the first place to eat
    // of the storey and the supper at its first fire — act-lar.js —, and there E offers them before the place, the activity's
    // word over the place's at the same spot (interact.js); the case is the place, so a seat or the table away from those spots
    // first — else as before. In the metrópole of the generation 10 the first was the seat of Penélope's own table where the
    // meal is offered, T-322; in the generation 11, the brazier of the sobrado#17374, where the supper is cooked, T-348)
    const away = q => !own || awayOf(b, q.lv, q.x, q.z);
    const pl = pl0.find(q => q.use === 'sentar' && away(q)) || pl0.find(q => q.use === 'comer' && away(q)) || (own ? pl0.find(away) : null) || pl0.find(q => q.use === 'sentar' || q.use === 'comer') || (own ? pl0[0] : null);
    if (pl) pl.at = In.standFor(b, pl, st().X - b.x * TL, st().Z - b.y * TL); // (where one gets onto it: the body's whole rim stands there)
    // (the feet walk up to where one gets onto it — the player's stick: to a point near it where the body's rim fits, the
    // verb takes the last step itself)
    const fitsAt = (lv, x, z) => { const r = 0.34; for (const [dx, dz] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r], [r * 0.7, r * 0.7], [-r * 0.7, r * 0.7], [r * 0.7, -r * 0.7], [-r * 0.7, -r * 0.7]]) { const q = Sp.indoor(b.x * TL + x + dx, b.y * TL + z + dz, lv, b.id); if (!q || !q.walk) return false; } return true; };
    const near = q => { if (fitsAt(q.lv, q.at[0], q.at[1])) return q.at; for (let rr = 0.1; rr <= 0.6; rr += 0.05) for (let k = 0; k < 16; k++) { const a = k / 16 * Math.PI * 2; const x = q.at[0] + Math.cos(a) * rr, z = q.at[1] + Math.sin(a) * rr; if (fitsAt(q.lv, x, z)) return [x, z]; } return q.at; };
    const sitDown = () => {
      if (!goTo(b, p, pl.lv, near(pl))) return { why: goWhy };
      // (turned to it, until E offers it — a minute of the world at most: the house's own people take its places as they live, and
      // one taken is not offered (Interiors.freeNear: never a place someone holds) until it is let go, as a player waits for it
      // (T-304). In the house#18346 of the generation-17 metropole two of the children sat down to talk at home, at the table
      // and by the brazier, while the body came down the stairs; the place at the table was let go 12 s after — T-581)
      let best = null, k = 0; for (; k < 1800 && !(best && best.id === 'lugar' && best.t.pl.item === pl.item); k++) { const ya = Math.atan2(b.y * TL + pl.z - st().Z, b.x * TL + pl.x - st().X); IN.camYaw = ya; st().yaw = ya; best = G.Interact.best(); frame(); }
      if (k > 30) waited7 = +(k / 30).toFixed(1);
      if (!(best && best.id === 'lugar')) return { why: `o E oferece ${best ? `«${best.label}»` : 'nada'}${k >= 1800 ? ' (o lugar tomado, um minuto esperando)' : ''}` };
      const r = G.Interact.run(best); for (let k = 0; k < 150 && !(G.Avatar.seatNow() && G.Avatar.seatNow().k >= 1); k++) frame();
      return { r, best };
    };
    if (!pl) return { tried: false };
    {
      console.log(`(a parte 7 em ${b.type}#${b.id}, ${own ? 'a casa do corpo' : 'de outra família — o corpo de visita'}: ${pl.use} em ${pl.it.kind}, piso ${pl.lv})`);
      bad = []; const s1 = sitDown(); const u = G.Possess.useOf(); const sn = G.Avatar.seatNow(); const tp = s1.best ? s1.best.t.pl : pl;
      const onIt = Math.hypot(st().X - (b.x * TL + tp.x), st().Z - (b.y * TL + tp.z)) < 0.05; let dy = st().yaw - (Math.PI / 2 - tp.ry); while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI;
      const mine = In.places(b).by.get(v.id);
      ok('7. senta: o mundo marca o lugar, o corpo nele, virado como o lugar', !!u && u.it === tp.item && u.q === tp.q && !!sn && st().loco === 'seat' && onIt && Math.abs(dy) < 0.05 && !!mine && mine.item === tp.item, `${s1.best ? s1.best.label : s1.why} (${tp.use} em ${tp.it.kind}${waited7 ? `, depois de ${waited7} s esperando a casa soltar o lugar` : ''}); o mundo: ${u ? u.use + ' ' + u.it : 'nada'}; ${st().loco}, no ponto ${onIt}, virado a ${dy.toFixed(2)} rad; o repartidor: ${mine ? mine.use : 'nada'}`);
      // (the hands at the place: a gesture with no walk keeps the body seated, in the seated state of a seated gesture)
      G.Avatar.act({ anim: 'eat', dur: 0.8, lock: true }); for (let k = 0; k < 8; k++) frame(); const kept = st().loco === 'seat', anim = st().anim; for (let k = 0; k < 30; k++) frame();
      // (seated on the ground — round the mat one eats at, by the fire on the ground: the catalogue's `chao`, D-196 —, the gesture
      // is the one of the ground, `eatg`; on a seat, `eat` — T-894)
      const gnd = !!(G.Interiors.ITEMS[tp.it.kind] || {}).chao;
      ok('7. as mãos no lugar: o corpo segue nele', kept && anim === (gnd ? 'eatg' : 'eat') && st().loco === 'seat' && !!G.Possess.useOf(), `durante: ${kept ? 'sentado' : 'de pé'} (${anim}${gnd ? ', no chão: ' + tp.it.kind : ''}); depois: ${st().loco}`);
      // (up: the player walks — eased back to where it got on, on its feet, the place let go in the world's step)
      const at = [b.x * TL + tp.at[0], b.y * TL + tp.at[1]]; IN.camYaw = st().yaw + Math.PI; IN.mz = 1; frame(); stop(); for (let k = 0; k < 30; k++) frame(); check();
      const upAt = Math.hypot(st().X - at[0], st().Z - at[1]);
      ok('7. anda e levanta: de pé onde subiu, o lugar solto', st().loco === 'ground' && !G.Possess.useOf() && !G.Avatar.seatNow() && upAt < 0.6 && !bad.length && v.inside === b.id, `${st().loco}; o mundo: ${G.Possess.useOf() ? 'ainda o lugar' : 'solto'}; a ${upAt.toFixed(2)} m de onde subiu${bad.length ? '; ' + bad[0] : ''}`);
      const s2 = sitDown(); seatedAt = G.Possess.useOf() ? { it: G.Possess.useOf().it, q: G.Possess.useOf().q } : null; if (!seatedAt) ok('7. senta de novo (para o salvar)', false, s2.why || 'não sentou');
    }
    return { tried: true, seatedAt };
  };
  // (saved seated: seated again on the same place — Possess's load holds it, the controller sits on it —, and up)
  const seatedAgain = seatedAt => { const u = G.Possess.useOf(); ok('6. salvo sentado, senta de novo no mesmo lugar', !!u && u.it === seatedAt.it && u.q === seatedAt.q && st().loco === 'seat', `o mundo: ${u ? u.use + ' ' + u.it : 'nada'}; ${st().loco}`);
    IN.mz = 1; IN.camYaw = st().yaw + Math.PI; frame(); stop(); for (let k = 0; k < 30; k++) frame(); };
  const in7 = seatFor(b, true) ? atPlace(b, p, true) : { tried: false }; const seatedAt = in7.seatedAt || null;
  // ------------------------------ 6. save and load indoors ------------------------------
  { const x0 = v.x, y0 = v.y, lv0 = G.Possess.level(); M.salvarCarregar(); S = G.S; v = G.Possess.body();
    if (v) { G.Avatar.attach(v, 0); for (let k = 0; k < 6; k++) frame(); }
    ok('6. salvar e carregar dentro de casa: dentro ainda, no mesmo piso e lugar', !!v && v.inside === b.id && G.Possess.level() === lv0 && Math.hypot(v.x - x0, v.y - y0) < 0.02, v ? `dentro ${v.inside === b.id}; piso ${G.Possess.level()} (era ${lv0}); a ${(Math.hypot(v.x - x0, v.y - y0) * TL).toFixed(2)} m` : 'sem corpo');
    if (seatedAt) seatedAgain(seatedAt);
  }
  // ------------------------------ 5. out by the door ------------------------------
  { const b2 = S.buildings.get(b.id), p2 = Sp.planNow(b2); v = G.Possess.body();
    if (p2 && v) {
      // (down to the entrance's storey first, by the stairs, and to the door)
      const went = goTo(b2, p2, p2.entryLv || 0, inward(p2, 0.7)); const why5 = went ? '' : goWhy;
      // (the door: open, or opened)
      if (In.doorState(b2, p2.entrance.door).state !== 'aberta') { G.Possess.apply(w => In.useDoor(b2, p2.entrance.door, 'abrir', w)); frame(); }
      asideBeasts(b2); const o2 = inward(p2, -0.6); bad = []; walkTo(b2.x * TL + o2[0], b2.y * TL + o2[1], 300, 0.08); const out = In.planDoor(b2); const r6 = walkTo(out[0] * TL, out[1] * TL, 300); frame(); frame();
      ok('5. sai pela porta: o mundo o tem fora, sem piso guardado', v.inside === 0 && G.Possess.level() === undefined && r6.d < 0.4 && !bad.length, `dentro ${v.inside}; piso ${G.Possess.level()}; na rua a ${r6.d.toFixed(2)} m${why5 ? ` (${why5})` : ''}${bad.length ? '; ' + bad[0] : ''}`);
    } else ok('5. sai pela porta', false, 'a casa ou o corpo sumiram');
  }
  ok('verificador (S0 a S2) durante tudo isso', !vbad().length, vtxt(vbad()));
  // ------------------------------ 6. the god takes the house away with the body in it ------------------------------
  { const b3 = S.buildings.get(b.id), p3 = Sp.planNow(b3); v = G.Possess.body();
    if (b3 && p3 && v) {
      if (In.doorState(b3, p3.entrance.door).state !== 'aberta') { G.Possess.apply(w => In.useDoor(b3, p3.entrance.door, 'abrir', w)); frame(); }
      walkIn(b3, p3, 1.0); frame(); frame(); const was = v.inside === b3.id;
      // (and a while after — the queue of plans has made the ruin's by then, if it were the feet's: a ruin has none, D-050)
      G.Village.destroyBuilding(b3, 'deus'); for (let k = 0; k < 120; k++) frame(); bad = []; check();
      const left = S.buildings.get(b3.id);
      ok('6. o deus tira a casa com o corpo dentro: o mundo o põe fora, em chão firme', was && v.inside === 0 && G.Possess.level() === undefined && !bad.length && (!left || left.type === 'ruin'), `estava dentro ${was}; dentro agora ${v.inside}; piso ${G.Possess.level()}; o prédio: ${left ? left.type : 'sumiu'}${bad.length ? '; ' + bad[0] : ''}`);
    } else ok('6. o deus tira a casa com o corpo dentro', false, 'sem casa ou sem corpo');
  }
  // ------------------------------ 7. at a place of a house of another family ------------------------------
  // (where the body's own house had no seat E offers as a place: the body put by the god's hand on the doorstep of the nearest
  // house that has one, the door opened by its hands, in, seated, the hands, up, seated again — and saved and loaded seated)
  if (!in7.tried) {
    v = G.Possess.body(); const gh = v && guestHouse(b, v);
    if (!gh) ok('7. senta num lugar da planta', false, 'nenhuma casa de outra família com um lugar de sentar livre que o caminho da porta alcance, de porta não trancada');
    else {
      const { b: gb, p: gp } = gh; const d = In.planDoor(gb); if (G.Possess.body()) G.Possess.release('deus'); G.Avatar.detach();
      G.Vg.endTask(v); v.inside = 0; v.x = d[0]; v.y = d[1]; v.path = null; G.Possess.take(v); G.Avatar.attach(v, 0); for (let k = 0; k < 4; k++) frame();
      if (In.doorState(gb, gp.entrance.door).state !== 'aberta') { G.Possess.apply(w => In.useDoor(gb, gp.entrance.door, 'abrir', w)); frame(); }
      walkIn(gb, gp, 1.0); frame(); frame();
      if (v.inside !== gb.id) ok('7. entra na casa de outra família pela porta', false, `dentro de ${v.inside} (quer ${gb.id})`);
      else {
        const r7 = atPlace(gb, gp, false);
        if (!r7.tried) ok('7. senta num lugar da planta', false, `${gb.type}#${gb.id}: nenhum lugar de sentar livre agora`);
        else if (r7.seatedAt) { M.salvarCarregar(); S = G.S; v = G.Possess.body(); if (v) { G.Avatar.attach(v, 0); for (let k = 0; k < 6; k++) frame(); } seatedAgain(r7.seatedAt); }
      }
    }
  }
  ok('verificador no fim (S0 a S2)', !vbad().length, vtxt(vbad()));
}
console.log(`(a regra antiga do qa.js — o corpo dentro só dormindo em casa — acusou ${oldRule} vezes o corpo num cômodo da planta: o texto novo vai ao líder)`);
const E = M.erros(); ok('sem erros de módulo nem do console', JSON.stringify(E.mod) === '{}' && !E.console.length, `${JSON.stringify(E.mod)} ${E.console.slice(0, 2).join(' · ')}`);
console.log(fails.length ? `FALHOU: ${fails.length}` : 'TUDO PASSOU');
process.exit(fails.length ? 1 : 0);
