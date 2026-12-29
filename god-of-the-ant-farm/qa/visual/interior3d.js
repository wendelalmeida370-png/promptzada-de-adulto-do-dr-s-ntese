// interior3d: the inside of the buildings drawn from G.Interiors' plans — in Node, without a graphics card (qa/visual/
// tres-node.js: the game's own 3D files, building the geometry the game builds — Build3D.interior):
//   node qa/visual/interior3d.js [mundo]       (default: the ready world «metropole»: houses, sobrados, insulas, huts — or a
//                                              save, a file .json: a world with what the ready ones have not yet)
// For every planned building of the world — and a round hut laid out in its own family, the round shell the world has none
// of — rays are cast at the geometry the 3D builds, against what the plan says:
//   1. every number a number; nothing out of the lot; what the inside costs to draw (triangles), by type
//   2. the walls: from inside each room, along each wall between its openings, a ray meets the wall's face where the plan
//      has it (±1.2 cm), a face turned to the room (one the renderer draws, not one it culls) — the edge of an open ground
//      (a 'borda', of no height) has none: only its openings (T-283). From a room out of the shell's body the face is the
//      outside's, with its dressing: the base course at the wall's foot, up to 5 cm out and half a metre high (D-129); from
//      the yard, a hand of it, and a mass of the form standing before the wall — the Roman's half columns —, its face (T-459)
//   3. the openings: through the middle of each door and window the ray goes out — nothing stands in an opening
//   4. the floors: from above, the floor is where Interiors.floorY says on every cell the grid has as floor (±1.5 cm; on a
//      flight of steps within a step); over a hole a stair comes up through, the lid is that floor, shut (under a piece of
//      furniture and a flower bed of the form, the piece: T-284)
//   5. the ceilings: over every cell where the grid lets one stand, a ceiling turned down to the room — the storey above's
//      or the roof's — high enough for a body of 1.75 m (on a loft, for one on hands and knees), never the sky. The closed part
//      of a ground open to the sky (D-131, the theater's skene): its ceiling at the foot of what the form lays over each room
//      (the roof, or a solid under it: the Acropolis's entablature, T-1111), no wall of its rooms over it, and one face over
//      it — never the inside's ceiling in the plane of the form's own underside (L-795)
//   6. the furniture: each piece with a size, within its own rectangle and on its floor, every kind of the catalogue drawn
//      (the pieces a building's form draws — marked form, D-093: the square's — are the form's, outside); a piece modelled
//      (Movel3D, D-712) by its instances' points — its model's, at the near level and the middle one, and what goes with it:
//      the flue of a hearth up to the ceiling, the amphorae of the rack — as the boxes by the storey's geometry
//   7. the doors' leaves: shut, in their opening; opened, into their first room. The lids: opened, up off their hole
//   8. pure: the same plan, the same picture; no draw on the world's chance nor on the eye's; the world untouched — the
//      outside's too
// The outside drawn from the same shell (Build3D.outside), and the two together as the game shows them when the inside is
// drawn — the outside's own door openings and court put aside (Build3D.cuts); of a building drawn by its risk (a palace of
// courts, a temple — Build3D.riskForm), its court (shell.court) and the Greek's porch (Build3D.pronaos) open, the form's (T-442):
//   9. the outside closes the building: from the street, at every side, between the openings, its face where the shell's
//      walls have their outer face (a hand of dressing before it at most; where a mass of the form stands before the side,
//      the form's face before it: T-285), turned out — and from its yard (2), never from within a mass of the form (T-282);
//      up to under the roof's overhang, as low as it hangs; an open shell, nothing over its eaves but its pieces and its form.
//      The form turned to the plan's side, as the 3D turns it (Build3D.formSide)
//  10. nothing of the outside in the rooms — under their ceilings, between their walls — but what the cut puts aside, and the
//      pieces of the form the plan keeps there (the mead hall's posts: drawn outside, D-093; T-459)
//  11. a court and a terrace see the sky (the room on the terrace aside; an open shell's form, where its masses stand; where
//      the form stands over it — its eaves, a roof over its columns, a statue on its pedestal —, the form: T-458)
//  12. the doors and arches of the outside: shut, from the street the leaf (an arch's dark) in the opening — a colonnade's
//      gaps have none, nor the gate in a wall of the form, the pylon's (T-282) —; with the inside drawn, the opening free
//      into the room, from a hand before its face (what stands further out is the street's: a temple's parapet, T-460)
//  13. a yard (B2d: the pottery's, the tavern's): its floor of beaten earth where the feet walk (the plan's: Interiors.walk),
//      from above; its fence's outer face from the street, between its gates — a fence the form draws, by its posts: each ray
//      meets the form, or a gap no body goes through —; each gate shut from the street (a gate the form paints, as far out of
//      the face as it paints it: Build3D.PAINT), free with the inside drawn; each of its pieces drawn outside, and put aside
//      by the cut where the inside draws them (T-458)
//  14. a window's opening whole: with the inside drawn, its sides from one face of the wall to the other (L-2604)
//  15. a wall under a storey goes up to its boards, which stand a hand over the joists' feet: no line of sky under the ceiling (L-2906)
const path = require('path');
const T = require(path.join(__dirname, 'tres-node.js'));
const { G, M, THREE } = T.load();
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | interior3d ${name} | ${info}`); if (!c) fails.push(name); };
const ARG = process.argv[2] || 'metropole'; if (/\.json$/.test(ARG)) M.abrir(JSON.parse(require('fs').readFileSync(ARG, 'utf8'))); else M.pronto(ARG);
const S = G.S, In = G.Interiors, B3 = G.Build3D, TL = G.Space.TILE, CELL = In.CELL;
const FLOOR_UP = 0.012;
const HAND = 0.17; // (the hand of dressing the outside may stand before a face — its cornice, its socle, its pilasters —: 9's)

// ------------------------------ the rays ------------------------------
// (the triangles of some geometries, in the world's metres, each with its box: for the nearest hit along a ray)
function tris(geos, x) {
  const out = [];
  for (const g of geos) { const P = g.p || g; for (let k = 0; k + 8 < P.length; k += 9) {
    const a = [P[k], P[k + 1], P[k + 2]], b = [P[k + 3], P[k + 4], P[k + 5]], c = [P[k + 6], P[k + 7], P[k + 8]];
    out.push({ a, b, c, x: !!x, lo: [Math.min(a[0], b[0], c[0]), Math.min(a[1], b[1], c[1]), Math.min(a[2], b[2], c[2])], hi: [Math.max(a[0], b[0], c[0]), Math.max(a[1], b[1], c[1]), Math.max(a[2], b[2], c[2])] }); } }
  return out;
}
// (what a building's form stands over, from above, in the lot's metres: the boxes of its masses — G.Forma.mass —, turned to
// the side the 3D turns it to (side: the plan's); each with how high it stands, from its foot to its top, and whether it is the
// box round a row of columns — sparse: the ground between them is open —: [x0, z0, x1, z1, y0, y1, sparse])
function formCover(F, side) {
  const L = F.L, out = [];
  const box = (u0, v0, u1, v1, y0, y1, ralo) => { const a = G.Forma.toLot(side, L, u0, v0), c = G.Forma.toLot(side, L, u1, v1); out.push([Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1]), y0, y1, !!ralo]); };
  for (const m of G.Forma.mass(F)) {
    if (m.k === 'box' || m.k === 'talude') box(m.r[0], m.r[1], m.r[2], m.r[3], m.y0, m.y1, m.ralo);
    else if (m.k === 'piramide') box(m.c[0] - m.e, m.c[1] - m.e, m.c[0] + m.e, m.c[1] + m.e, m.y0, m.y1);
    else if (m.k === 'anel') box(m.c[0] - m.r, m.c[1] - m.r, m.c[0] + m.r, m.c[1] + m.r, m.y0, m.y1);
    else if (m.k === 'telhado') { const ov = m.ov || 0; box(m.r[0] - ov, m.r[1] - ov, m.r[2] + ov, m.r[3] + ov, m.y0, m.y1); }
    else if (m.k === 'tronco') { const r = Math.max(m.r0, m.r1), up = Math.hypot(m.a[0] - m.b[0], m.a[1] - m.b[1]) < 1e-6 ? 0 : r; // (one lying: its round up and down)
      box(Math.min(m.a[0], m.b[0]) - r, Math.min(m.a[1], m.b[1]) - r, Math.max(m.a[0], m.b[0]) + r, Math.max(m.a[1], m.b[1]) + r, Math.min(m.a[2], m.b[2]) - up, Math.max(m.a[2], m.b[2]) + up); }
    else if (m.k === 'pano') { const us = m.p.map(q => q[0]), vs = m.p.map(q => q[1]), ys = m.p.map(q => q[2]); box(Math.min(...us), Math.min(...vs), Math.max(...us), Math.max(...vs), Math.min(...ys), Math.max(...ys)); }
  }
  return out;
}
const sub = (u, v) => [u[0] - v[0], u[1] - v[1], u[2] - v[2]], cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
// the nearest hit of a ray from o along d (unit), within len: { t, front } — front: the face is turned toward the ray's
// origin (its winding, as the renderer reads it); a face turned away at the same place as one turned toward it (a box's
// foot on the floor) is the one the renderer culls: the one seen is the other
function cast(T3, o, d, len, skip) {
  let f = null, bk = null;
  for (const h of hits(T3, o, d, len, skip)) { if (h.front) { if (!f || h.t < f.t) f = h; } else if (!bk || h.t < bk.t) bk = h; }
  return bk && (!f || bk.t < f.t - 0.002) ? bk : f;
}
function hits(T3, o, d, len, skip) {
  const all = [];
  const e = [o[0] + d[0] * len, o[1] + d[1] * len, o[2] + d[2] * len]; const lo = [Math.min(o[0], e[0]), Math.min(o[1], e[1]), Math.min(o[2], e[2])], hi = [Math.max(o[0], e[0]), Math.max(o[1], e[1]), Math.max(o[2], e[2])];
  for (const q of T3) {
    if (q.hi[0] < lo[0] - 1e-4 || q.lo[0] > hi[0] + 1e-4 || q.hi[1] < lo[1] - 1e-4 || q.lo[1] > hi[1] + 1e-4 || q.hi[2] < lo[2] - 1e-4 || q.lo[2] > hi[2] + 1e-4) continue;
    const e1 = sub(q.b, q.a), e2 = sub(q.c, q.a); const p = cross(d, e2); const det = dot(e1, p); if (Math.abs(det) < 1e-12) continue;
    const iv = 1 / det; const s = sub(o, q.a); const u = dot(s, p) * iv; if (u < -1e-6 || u > 1 + 1e-6) continue; const qq = cross(s, e1); const v = dot(d, qq) * iv; if (v < -1e-6 || u + v > 1 + 1e-6) continue;
    const t = dot(e2, qq) * iv; if (t < 1e-5 || t > len) continue;
    if (skip && q.x && skip([o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t])) continue;
    all.push({ t, front: dot(cross(e1, e2), d) < 0 });
  }
  return all;
}
// (a leaf or a lid placed: its own geometry turned by yaw — and pitch about its own X, a lid opened — and moved to at)
function placed(g, at, yaw, pitch) {
  const m = new THREE.Matrix4().makeRotationY(yaw); if (pitch) m.multiply(new THREE.Matrix4().makeRotationX(pitch)); m.setPosition(at[0], at[1], at[2]);
  const P = g.p; const out = new Float32Array(P.length); const v = new THREE.Vector3();
  for (let k = 0; k < P.length; k += 3) { v.set(P[k], P[k + 1], P[k + 2]).applyMatrix4(m); out[k] = v.x; out[k + 1] = v.y; out[k + 2] = v.z; }
  return out;
}

// ------------------------------ the buildings ------------------------------
// (a ruin keeps its old drawing: its plan's rubble is not drawn — Build3D.shellOf and the inside drawn round the body leave it)
const TIPOS = process.env.TIPOS ? process.env.TIPOS.split(',') : null; // (TIPOS=banhos,house: only these buildings, for a quick look)
const list = [...S.buildings.values()].filter(b => b.built && b.type !== 'ruin' && In.has(b) && (!TIPOS || TIPOS.includes(b.type))).sort((a, b) => a.id - b.id);
// (a round hut: the hut of a people that builds them round, laid out in that family — the world's huts are square)
const roundPlans = [];
// (the record of a lot of the world, as a hut of a people that builds round huts: the plan of that family on it)
// (its only complaint: fewer beds than a hut's household — the plan is whole, and drawn as it is)
for (const b of list) { if (b.w !== 1 || roundPlans.length >= 3) continue; const st = ['grego', 'classico', 'asteca'][roundPlans.length]; const p = In.makeFam(b, Object.assign({}, b.ip, { t: 'hut', c: st }), 'redonda.terreo');
  if (p && p.shell && p.shell.kind === 'round' && p.grid && (p.ok || p.errs.every(e => /lugares para dormir/.test(e)))) { p.ok = true; roundPlans.push([b, p]); } }
// (the readings of a plan of one's own, as Interiors reads the cached one — for a plan the cache does not hold)
const cellP = (p, lv, x, z) => { const g = p.grid.lv[lv]; if (!g) return 0; const cx = Math.floor(x / In.CS), cz = Math.floor(z / In.CS); return cx < 0 || cz < 0 || cx >= p.grid.n || cz >= p.grid.n ? 0 : g[cz * p.grid.n + cx]; };
const walkP = (p, lv, x, z) => { const r = 0.32; for (const [dx, dz] of [[0, 0], [r, 0], [-r, 0], [0, r], [0, -r], [r * 0.7, r * 0.7], [-r * 0.7, r * 0.7], [r * 0.7, -r * 0.7], [-r * 0.7, -r * 0.7]]) { const c = cellP(p, lv, x + dx, z + dz); if (!(c === CELL.FLOOR || c === CELL.DOOR || c === CELL.STAIR || c === CELL.HATCH)) return false; } return true; };
const floorYP = (p, lv, x, z) => { const l = p.levels.find(q => q.lv === lv); return l ? l.y : 0; }; // (a round hut: one storey, no stairs)
const jobs = list.map(b => [b, In.plan(b), 0]).filter(j => j[1] && j[1].ok && j[1].shell).concat(roundPlans.map(j => [j[0], j[1], 1]));
ok('há plantas de lares neste mundo, e uma cabana redonda', jobs.length > 10 && roundPlans.length > 0, `${jobs.length} plantas (${[...new Set(jobs.map(j => j[0].type))].join(', ')}); redondas: ${roundPlans.length}`);

const bad = { num: [], lot: [], wall: [], hole: [], floor: [], ceil: [], item: [], kind: new Set(), leaf: [], lid: [], pure: [], out: [], inside: [], sky: [], door: [], yard: [], vao: [], topo: [] }; let nYard = 0, nTopo = 0;
const cost = {}, costX = {}; const found = []; let edgeY = 0, nWall = 0, nHole = 0, nFloor = 0, nCeil = 0, nItem = 0, nLeaf = 0, nLid = 0, nOut = 0, nIn = 0, nSky = 0, nDoor = 0, nVao = 0;
const SIDE = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
const draws = [0, 0]; const watch0 = G.rngWatch;
for (const [b, plan, own] of jobs) {
  const Q = own ? { walk: (lv, x, z) => walkP(plan, lv, x, z), floorY: (lv, x, z) => floorYP(plan, lv, x, z) } : { walk: (lv, x, z) => In.walk(b, lv, x, z), floorY: (lv, x, z) => In.floorY(b, lv, x, z) };
  const tag = `${b.type}#${b.id}${plan.shell.kind === 'round' ? '(redonda)' : ''}`;
  const FMb = B3.formOf(b); // (its form, which draws its pieces of use marked form: D-093)
  // (the side its form is turned to: the plan's — its entrance's, as the 3D turns a form with a plan (Build3D.formSide) —, not
  // the world's door, which falls back to the old corner rule while the plan's way in is not open ground: the Norse library
  // of the «mega», its carved posts drawn before its front and measured on its side)
  const fside = plan.side || B3.doorSide(b);
  // (where its form's columns stand over the ground, in the lot's metres: each one's middle and its reach — its capital's, the
  // papyrus of Egypt wider than the shaft —, a hand more)
  const capR = FMb ? FMb.els.filter(e => e.k === 'colunata').flatMap(e => e.pts.map(p => { const q = G.Forma.toLot(fside, FMb.L, p[0], p[1]); return [q[0], q[1], (e.papiro ? e.papiro.r : e.r) + 0.1, e.y0, e.y1]; })) : [];
  const underCap = (x, z) => capR.some(([cx, cz, r]) => Math.hypot(x - cx, z - cz) < r);
  // (what its masses stand over — formCover —: a point on the form — on a mass, a hair round it, or on a column from its foot to
  // its top —, and a point the form stands over, higher, or at a hair from its edge — its eaves, a roof over its columns, a statue
  // on its pedestal, a parapet's face)
  const fcov = FMb ? formCover(FMb, fside) : [];
  const nearBox = (q, x, z) => x > q[0] - 0.01 && x < q[2] + 0.01 && z > q[1] - 0.01 && z < q[3] + 0.01;
  const onForm = (x, y, z) => fcov.some(q => !q[6] && nearBox(q, x, z) && y > q[4] - 0.01 && y < q[5] + 0.01) || capR.some(([cx, cz, r, y0, y1]) => Math.hypot(x - cx, z - cz) < r && y > y0 - 0.01 && y < y1 + 0.01);
  const underForm = (x, y, z) => fcov.some(q => !q[6] && nearBox(q, x, z) && q[5] > y);
  // (the gates its form paints shut — a 'porta' with portao: the pylon's, a palisade's —, in the lot's metres: middle and width;
  // a door of the plan is one where it stands within the gate's half width, a wall's thickness off its face)
  const gatesF = FMb ? FMb.els.filter(e => e.k === 'porta' && e.portao && e.v !== undefined).map(e => { const q = G.Forma.toLot(fside, FMb.L, e.u, e.v); return [q[0], q[1], e.w]; }) : [];
  const painted = (x, z, w) => gatesF.some(([gx, gz, gw]) => Math.hypot(x - gx, z - gz) < gw / 2 + w.t);
  // (a ground open to the sky with a closed part — D-131, the theater's skene —: the inside drawn is that part's alone)
  const CPb = B3.closedPart ? B3.closedPart(plan, b) : null;
  // (its form's flower beds, in the lot's metres: each bed's middle and its reach — how far round it the blooms are, and a
  // bloom's own round, a hand more): the blooms stand on the floor, the body walks among them
  const bedR = FMb ? FMb.els.filter(e => e.k === 'flores').flatMap(e => e.pts.map(p => { const q = G.Forma.toLot(fside, FMb.L, p[0], p[1]); return [q[0], q[1], (e.r || 0) + (e.b || 0.13) + 0.05]; })) : [];
  const inBed = (x, z) => bedR.some(([cx, cz, r]) => Math.hypot(x - cx, z - cz) < r);
  const rng0 = JSON.stringify(S.rng), bj0 = JSON.stringify(b, (k, v) => (k === '_dock' ? undefined : v));
  G.rngWatch = k => { draws[k ? 1 : 0]++; };
  const out = B3.interior(plan, b, { fine: true }); const again = B3.interior(plan, b, { fine: true }); const lean = B3.interior(plan, b, { fine: false });
  G.rngWatch = watch0;
  if (!out) { bad.pure.push(`${tag}: sem desenho`); continue; }
  // 8. pure
  // (the furniture modelled, D-712: each instance's model, frame and colours in the sum too)
  { const sum = o => { let s2 = 0, n = 0; for (const g of Object.values(o.lv).concat([o.roof], o.leaf.map(f => f.g), o.hatch.map(f => f.g))) for (let k = 0; k < g.p.length; k += 7) { s2 = (s2 + g.p[k] * (k % 13 + 1)) % 1e9; n++; }
      return n + ':' + s2.toFixed(3) + '|' + JSON.stringify((o.inst || []).map(q => [q.name, q.m.map(v => +v.toFixed(5)), q.parts])); };
    if (sum(out) !== sum(again)) bad.pure.push(`${tag}: duas vezes, dois desenhos`);
    if (JSON.stringify(S.rng) !== rng0) bad.pure.push(`${tag}: o acaso do mundo mudou`);
    if (JSON.stringify(b, (k, v) => (k === '_dock' ? undefined : v)) !== bj0) bad.pure.push(`${tag}: o prédio mudou`); }
  const [X0, Y0, Z0] = out.at; const W3 = p => [X0 + p[0], Y0 + p[1], Z0 + p[2]];
  const geos = Object.values(out.lv).concat([out.roof]);
  // 1. numbers, the lot, the cost
  // (from the lowest floor — or the ground, where the steps of a building raised on posts come down to it — to the roof; a shell
  // open to the sky has no eaves nor roof — its height is its form's, as the outside's is (openChecks) —: the Colosseum's top
  // storey of seats stands at 4,9 m with the parapet over its last row to 8,74 m, the form's own block there, under a form of
  // 25,6 m, and the bound of its storeys (8,1 m) called it out of the building, T-474; and a lantern over a hall's fire up to its own
  // little ridge, over the roof's: T-2499)
  { let nb = 0, far = 0; const lot = plan.lot.w; const ylo = Math.min(0, ...plan.levels.map(l => l.y)) - 0.4, yhi = Math.max(plan.shell.eave + ((plan.shell.roof && plan.shell.roof.h) || 0) + 0.6 + Math.max(0, ...plan.levels.map(l => l.y + l.h - plan.shell.eave)), plan.shell.kind === 'aberta' && FMb ? FMb.top + 0.5 : 0, ...(plan.lanternas || []).map(q => q.yc + 0.3));
    for (const g of geos.concat(out.leaf.map(f => f.g), out.hatch.map(f => f.g))) { for (const a of [g.p, g.n]) for (let k = 0; k < a.length; k++) if (!Number.isFinite(a[k])) nb++; }
    for (const g of geos) for (let k = 0; k < g.p.length; k += 3) { const x = g.p[k] - X0, y = g.p[k + 1] - Y0, z = g.p[k + 2] - Z0; if (x < -0.05 || z < -0.05 || x > lot + 0.05 || z > lot + 0.05 || y < ylo || y > yhi) far++; }
    if (nb) bad.num.push(`${tag}: ${nb}`); if (far) bad.lot.push(`${tag}: ${far} pontos`);
    const c = cost[b.type] = cost[b.type] || { n: 0, sum: 0, max: 0, lean: 0 }; c.n++; c.sum += out.tris; c.max = Math.max(c.max, out.tris); c.lean += lean.tris; }
  const T3 = tris(geos);
  const lids = out.hatch.map(f => placed(f.g, f.at, f.yaw, 0)); const T3L = T3.concat(tris(lids));
  // (the outside, from the same shell, and the cut that puts its own openings and court aside where the inside is drawn)
  const rng1 = JSON.stringify(S.rng); G.rngWatch = k => { draws[k ? 1 : 0]++; }; const ex = B3.outside(b, plan, { fine: true }), ex2 = B3.outside(b, plan, { fine: true }); G.rngWatch = watch0;
  if (!ex) { bad.out.push(`${tag}: sem lado de fora`); continue; }
  const cutAt = q => ex.cuts.some(c => q[0] > c[0] && q[0] < c[3] && q[1] > c[1] && q[1] < c[4] && q[2] > c[2] && q[2] < c[5]);
  const TX = tris([ex.solid], true); const TA = T3L.concat(TX), TA0 = T3.concat(TX);
  // (looked up at from the room, the smoke's mouth is open: there the game puts the town's copy of the roof aside — the boca.cuts of B3's open inside, the same box —, and what one sees is the shaft and its cap, a part of the inside's own)
  const bocas = out.boca && !out.boca.empty ? G.Luz3D.fumeiro(plan).map(m => [X0 + m.r[0], Y0 + m.y - 0.1, Z0 + m.r[1], X0 + m.r[2], Y0 + m.yc + 0.6, Z0 + m.r[3]]) : [], TB = bocas.length ? T3L.concat(tris([out.boca])) : null;
  const naBoca = q => cutAt(q) || bocas.some(c => q[0] > c[0] && q[0] < c[3] && q[1] > c[1] && q[1] < c[4] && q[2] > c[2] && q[2] < c[5]);
  const acima = O => { if (!bocas.some(c => O[0] > c[0] && O[0] < c[3] && O[2] > c[2] && O[2] < c[5])) return cast(TA, O, [0, 1, 0], 30, cutAt); const a = cast(TB, O, [0, 1, 0], 30), f = cast(TX, O, [0, 1, 0], 30, naBoca); return a && (!f || a.t <= f.t) ? a : f; };
  // (a court an upper storey covers — the plan's own: the shell opens it to the sky, the storey over it has floor there)
  const sh0 = plan.shell; const covered = sh0.court && plan.levels.some(l => l.lv > 0 && l.area && l.area[0] < sh0.court[2] && l.area[2] > sh0.court[0] && l.area[1] < sh0.court[3] && l.area[3] > sh0.court[1] && plan.grid.lv[l.lv] && (() => { const g = plan.grid.lv[l.lv], n2 = plan.grid.n, c2 = plan.grid.cs; for (let z = 0; z < n2; z++) for (let x = 0; x < n2; x++) { const px = (x + 0.5) * c2, pz = (z + 0.5) * c2; if (px > sh0.court[0] && px < sh0.court[2] && pz > sh0.court[1] && pz < sh0.court[3] && g[z * n2 + x] === CELL.FLOOR) return true; } return false; })());
  if (covered) found.push(`${tag} pátio coberto: a casca o abre ao céu (court), mas um piso de cima tem chão sobre ele`);
  const lvOf = lv => plan.levels.find(l => l.lv === lv);
  const inRoom = (lv, x, z, m) => plan.rooms.some(r => r.lv === lv && x > r.r[0] + (m || 0) && x < r.r[2] - (m || 0) && z > r.r[1] + (m || 0) && z < r.r[3] - (m || 0) && (!r.circ || Math.hypot(x - r.circ[0], z - r.circ[1]) < r.circ[2] - (m || 0)));
  // (does a segment at a storey's height cross a piece of furniture, a stair or a hole a stair comes through?)
  const blocked = (lv, A, B, Y, skip) => { for (let k = 0; k <= 8; k++) { const x = A[0] + (B[0] - A[0]) * k / 8, z = A[1] + (B[1] - A[1]) * k / 8;
    for (const it of plan.items) if (it.lv === lv && x > it.r[0] - 0.05 && x < it.r[2] + 0.05 && z > it.r[1] - 0.05 && z < it.r[3] + 0.05 && Y < (it.kind === 'fogao' || it.kind === 'forja-fogo' ? 99 : lvOf(it.lv).y + (it.y || 0) + it.h + 0.5) && Y > lvOf(it.lv).y + (it.y || 0) - 0.05) return true;
    for (const s of plan.stairs) for (const r of [s.r, s.hole]) if (r && x > r[0] - 0.08 && x < r[2] + 0.08 && z > r[1] - 0.08 && z < r[3] + 0.08) return true;
    // (a storey above, its slab and joists over the point: a loft low over a window's head)
    for (const q of plan.levels) if (q.y > lvOf(lv).y + 0.5 && Y > q.y - 0.32 && Y < q.y + 0.05 && x > q.area[0] && x < q.area[2] && z > q.area[1] && z < q.area[3]) return true;
    // (another wall of the storey between: the room on a terrace, back to back with its parapet)
    // (a wall of no length — 2 cm or less — is no obstacle: its direction is none, and it covered every point of its storey; the
    // plan's fault, accused below — T-491)
    for (const w2 of plan.walls) { if (w2.lv !== lv || w2.id === skip || k === 0 || k === 8) continue; const L2 = Math.hypot(w2.b[0] - w2.a[0], w2.b[1] - w2.a[1]); if (L2 <= 0.02) continue; const ux = (w2.b[0] - w2.a[0]) / L2, uz = (w2.b[1] - w2.a[1]) / L2;
      const s2 = (x - w2.a[0]) * ux + (z - w2.a[1]) * uz, o2 = (x - w2.a[0]) * -uz + (z - w2.a[1]) * ux; if (s2 > -0.02 && s2 < L2 + 0.02 && Math.abs(o2) < w2.t / 2 + 0.01 && Y < lvOf(lv).y + w2.h) return true; } }
    return false; };
  // (a wall of no length in the plan — 2 cm or less —: the plan's fault; it silenced the rays of a whole storey of the
  // Colosseum, its camarote's parapet 12 cm off unseen, T-491)
  for (const w of plan.walls) if (Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) <= 0.02) bad.wall.push(`${tag}: parede ${w.id} sem comprimento (piso ${w.lv})`);
  // (the plan's own: a window whose head goes past the floor of a storey above it — a loft low over a window)
  for (const h of plan.holes) { if (h.kind !== 'janela') continue; const w = plan.walls[h.wall]; const l = w && lvOf(w.lv); if (!l) continue;
    const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const px = w.a[0] + (w.b[0] - w.a[0]) * h.at / L, pz = w.a[1] + (w.b[1] - w.a[1]) * h.at / L;
    const q = plan.levels.find(q2 => q2.y > l.y + 0.5 && q2.y - 0.12 < l.y + h.sill + h.h && q2.y > l.y + h.sill && px > q2.area[0] - 0.5 && px < q2.area[2] + 0.5 && pz > q2.area[1] - 0.5 && pz < q2.area[3] + 0.5);
    if (q) found.push(`${tag} janela na parede ${w.id} (${(l.y + h.sill).toFixed(2)}–${(l.y + h.sill + h.h).toFixed(2)} m) sob o piso ${q.lv} (${q.kind}, a ${q.y} m)`); }
  // (the plan's own: two beds or mats on the same floor, one over the other)
  { const beds = plan.items.filter(it => it.places > 0 && !(it.y > 0.5));
    for (let i = 0; i < beds.length; i++) for (let j = i + 1; j < beds.length; j++) { const A = beds[i], B = beds[j]; if (A.lv !== B.lv) continue;
      const ox = Math.min(A.r[2], B.r[2]) - Math.max(A.r[0], B.r[0]), oz = Math.min(A.r[3], B.r[3]) - Math.max(A.r[1], B.r[1]);
      if (ox > 0.05 && oz > 0.05) found.push(`${tag} ${A.kind} #${A.id} e ${B.kind} #${B.id} um sobre o outro (piso ${A.lv}, ${(ox * 100).toFixed(0)} × ${(oz * 100).toFixed(0)} cm)`); } }
  // 2 and 3. the walls and their openings
  for (const w of plan.walls) {
    if (w.kind === 'guarda-corpo' || (B3.formWall && B3.formWall(b, plan, w))) continue; const l = lvOf(w.lv); if (!l) continue; // (the form's own: its columns, its gate)
    const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az); if (L < 0.5) continue; const tx = ax / L, tz = az / L, nx = -tz, nz = tx;
    const holes = plan.holes.filter(h => h.wall === w.id);
    const nich = plan.items.filter(it => it.niche && it.lv === w.lv).map(it => (it.x - w.a[0]) * tx + (it.z - w.a[1]) * tz);
    for (const sg of [1, -1]) {
      const fx = s => [w.a[0] + tx * s + nx * sg * (w.t / 2 + 0.35), w.a[1] + tz * s + nz * sg * (w.t / 2 + 0.35)];
      const into = (s, m) => { const p = fx(s); return inRoom(w.lv, p[0], p[1], m); };
      // (an outer wall seen from the yard — a room of the plan out of the shell's body —: its face is the outside's, with the
      // outside's hand of dressing before it, as from the street: 9)
      const sh1 = plan.shell, inBody = p => (sh1.kind === 'round' ? Math.hypot(p[0] - sh1.cx, p[1] - sh1.cz) < sh1.r : p[0] > sh1.r[0] && p[0] < sh1.r[2] && p[1] > sh1.r[1] && p[1] < sh1.r[3]);
      const yard = w.outer && (() => { const p = fx(L / 2); return !inBody(p) && !(sh1.annex || []).some(a => p[0] > a.r[0] && p[0] < a.r[2] && p[1] > a.r[1] && p[1] < a.r[3]); })();
      // (the edge of an open ground — a wall of kind 'borda', of no height, the 3D draws nothing of it —: no face to meet there,
      // only its openings, 3)
      for (let k = 1; k <= 5 && w.kind !== 'borda'; k++) {
        const s = 0.15 + (L - 0.3) * k / 6; if (!into(s, 0.02)) continue;
        if (holes.some(h => Math.abs(s - h.at) < h.w / 2 + 0.16) || nich.some(a => Math.abs(s - a) < 0.5)) continue;
        for (const y of [0.4, Math.min(w.h - 0.25, 1.8)]) {
          const A = fx(s), B = [w.a[0] + tx * s, w.a[1] + tz * s]; const Y = l.y + y; if (blocked(w.lv, A, B, Y, w.id)) continue;
          nWall++; const hit = cast(TA0, W3([A[0], Y, A[1]]), [-nx * sg, 0, -nz * sg], 1.2, cutAt);
          // (out of the shell's body the face is the outside's: the base course at the wall's foot before it (D-129); from the
          // yard, a hand of dressing — and the face of a mass of the form standing before the wall, as 9 has it)
          const before = !w.outer || inBody(A) ? 0.012 : yard ? HAND : y <= 0.5 ? 0.05 : 0.012;
          const fore = yard && !!hit && hit.t < 0.35 && onForm(A[0] - nx * sg * hit.t, Y, A[1] - nz * sg * hit.t);
          if (!hit || hit.t > 0.35 + (yard ? 0.015 : 0.012) || (hit.t < 0.35 - before && !fore) || !hit.front) bad.wall.push(`${tag} parede ${w.id} (${w.kind}, piso ${w.lv}) a ${s.toFixed(2)} m, ${y} m: ${hit ? (hit.t - 0.35 >= 0 ? '+' : '') + ((hit.t - 0.35) * 100).toFixed(1) + ' cm' + (hit.front ? '' : ' (face do avesso)') : 'nada'}`);
        }
      }
      // 15. from the room, up into the strip between the wall's top and the boards of the storey over it: a face before the wall's far side — a joist, the
      // wall gone on —, never the street or the sky (L-2906)
      const acima = w.kind === 'borda' ? [] : plan.levels.filter(q => q.y > l.y + 0.01 && Math.abs(q.y - (q.slab > 0 ? q.slab : G.clamp(q.y - l.y - l.h, 0.1, 0.3)) - l.y - w.h) < 0.03);
      for (let k = 1; k <= 5 && acima.length; k++) { const s = 0.15 + (L - 0.3) * k / 6, p = fx(s); if (!into(s, 0.02) || !acima.some(q => [q.area, ...(q.areas || [])].some(r => p[0] > r[0] && p[0] < r[2] && p[1] > r[1] && p[1] < r[3]))) continue; nTopo++;
        const up = 0.335, m = Math.hypot(0.35, up); if (!hits(TA0, W3([p[0], l.y + w.h - 0.3, p[1]]), [-nx * sg * 0.35 / m, up / m, -nz * sg * 0.35 / m], m * (1 + w.t / 0.35), cutAt).some(q => q.front)) bad.topo.push(`${tag} parede ${w.id} (${w.kind}, piso ${w.lv}) a ${s.toFixed(2)} m, lado ${sg}`); }
      for (const h of holes) {
        if (!into(h.at, 0.02)) continue; const A = fx(h.at), Y = l.y + h.sill + h.h / 2; if (blocked(w.lv, A, [w.a[0] + tx * h.at, w.a[1] + tz * h.at], Y, w.id)) continue;
        nHole++; const hit = cast(T3, W3([A[0], Y, A[1]]), [-nx * sg, 0, -nz * sg], 0.35 + w.t + 0.3);
        if (hit) bad.hole.push(`${tag} ${h.kind} na parede ${w.id} (piso ${w.lv}, a ${h.at} m, peitoril ${h.sill}, lado ${sg}): algo a ${(hit.t * 100).toFixed(0)} cm`);
      }
    }
  }
  // (a round hut's ring: from the middle out, at eight bearings off the door, its inner face — within the chord of its sides)
  if (plan.shell.kind === 'round') { const sh = plan.shell, l = plan.levels[0], ri = sh.r - sh.t; const seg = plan.walls.find(w => w.kind === 'anel'); const e = seg ? Math.atan2((seg.a[1] + seg.b[1]) / 2 - sh.cz, (seg.a[0] + seg.b[0]) / 2 - sh.cx) : 9;
    for (let k = 0; k < 8; k++) { const a = e + Math.PI / 8 + k * Math.PI / 4 * 0.85; if (Math.abs(Math.atan2(Math.sin(a - e), Math.cos(a - e))) < 0.7) continue;
      for (const y of [0.5, 1.5]) { const o = [sh.cx + Math.cos(a) * 0.3, l.y + y, sh.cz + Math.sin(a) * 0.3]; if (blocked(l.lv, [o[0], o[2]], [sh.cx + Math.cos(a) * ri, sh.cz + Math.sin(a) * ri], o[1])) continue;
        nWall++; const hit = cast(T3, W3(o), [Math.cos(a), 0, Math.sin(a)], 3); if (!hit || Math.abs(hit.t - (ri - 0.3)) > 0.02 || !hit.front) bad.wall.push(`${tag} anel a ${(a * 57.3).toFixed(0)}°, ${y} m: ${hit ? ((hit.t - ri + 0.3) * 100).toFixed(1) + ' cm' + (hit.front ? '' : ' (avesso)') : 'nada'}`); } } }
  // 4 and 5. the floors and the ceilings, cell by cell of the grid
  const n = plan.grid.n, cs = plan.grid.cs;
  // (a cell's middle on the face of a wall as the 3D draws it — the plan's walls kept in centimetres, the grid the very one its
  // pieces were laid out on (Interiors' gridOf), the face up to 5 mm on the other side of a cell's middle —: there the ray down
  // meets the edge of what stands flush with the wall as much as the floor — a door's threshold, 2 cm over it across the wall —;
  // the cell read 1.2 cm into its own side of the face. The hut#4002 of the sixth generation: its door's wall at z 3.75 and
  // 0.25 thick as stored (3.755 as laid out), the face at 3.625, the middles of the row of floor before the door — T-239)
  const offFace = (lv, x, z) => {
    for (const w of plan.walls) {
      if (w.lv !== lv) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]); if (L < 0.02) continue; const tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L;
      const s = (x - w.a[0]) * tx + (z - w.a[1]) * tz, o = (x - w.a[0]) * -tz + (z - w.a[1]) * tx; if (s < -w.t / 2 || s > L + w.t / 2 || Math.abs(Math.abs(o) - w.t / 2) >= 0.012) continue;
      const k = (Math.sign(o) || 1) * (w.t / 2 + 0.012 - Math.abs(o)); x += -tz * k; z += tx * k;
    }
    return [x, z];
  };
  for (const l of plan.levels) {
    const g = plan.grid.lv[l.lv]; if (!g) continue;
    for (let cz = 0; cz < n; cz++) for (let cx = 0; cx < n; cx++) {
      const c = g[cz * n + cx]; if (c !== CELL.FLOOR && c !== CELL.HATCH && c !== CELL.STAIR && c !== CELL.LOWROOF) continue;
      const [x, z] = offFace(l.lv, (cx + 0.5) * cs, (cz + 0.5) * cs);
      const st = plan.stairs.find(s => s.lv0 === l.lv && s.kind !== 'degraus' && x > s.r[0] && x < s.r[2] && z > s.r[1] && z < s.r[3]);
      if (st && st.kind === 'escada-de-mao') continue; // (a ladder's rungs stand over its cells)
      const deg = plan.stairs.find(s => s.kind === 'degraus' && s.lv1 === l.lv && x > s.r[0] && x < s.r[2] && z > s.r[1] && z < s.r[3]);
      // (where a body can stand the floor is floorY's — on a flight, within a step; by a wall, where one cannot, the storey's own)
      // (a cell by a flight's edge, just off it: Interiors.floorY reads it on the flight — its 1 cm of tolerance — and the grid as
      // floor; the plan's own ambiguity, counted apart)
      if (!st && !deg && plan.stairs.some(s => s.kind !== 'degraus' && s.lv0 === l.lv && x > s.r[0] - 0.02 && x < s.r[2] + 0.02 && z > s.r[1] - 0.02 && z < s.r[3] + 0.02) && Math.abs(Q.floorY(l.lv, x, z) - l.y) > 0.02) { edgeY++; continue; }
      const walk = Q.walk(l.lv, x, z); if ((st || deg) && !walk) continue; // (a flight by a wall: a window's frame may hang over its edge; the body walks its middle)
      // (the floor is seen where nothing stands on it: under a piece of furniture — a mat the grid has as floor — the piece is)
      // (every piece over the point: one on the floor hides it, whatever hangs over it — the first one found was a basket hung on
      // the wall at 1.5 m, its edge on the eating mat's, and the mat's top called 2.5 cm off the floor: the house#129596 of the
      // 500 years of the generation 21, T-1112)
      const overs = plan.items.filter(it => it.lv === l.lv && x > it.r[0] - 0.01 && x < it.r[2] + 0.01 && z > it.r[1] - 0.01 && z < it.r[3] + 0.01);
      if (overs.some(it => !(it.y > 0.5))) continue;
      if (inBed(x, z)) continue; // (nor under a flower bed of the form: there its blooms — the monument's square's, at its corners)
      const fy = walk || st || deg ? Q.floorY(l.lv, x, z) : l.y; const up = st || deg ? 0.3 : 0.05;
      nFloor++; const hit = cast(c === CELL.HATCH ? TA : TA0, W3([x, fy + up, z]), [0, -1, 0], up + 0.6, cutAt);
      const y = hit ? fy + up - hit.t : null; const step = st || deg ? Math.abs((st ? lvOf(st.lv1).y - l.y : l.y)) / Math.max(2, Math.round(Math.abs(st ? lvOf(st.lv1).y - l.y : l.y) / 0.19)) + 0.01 : 0;
      if (y === null || !hit.front || Math.abs(y - (fy + FLOOR_UP)) > (step || 0.015)) bad.floor.push(`${tag} piso ${l.lv} (${['', 'chão', '', '', '', 'escada', '', '', 'teto baixo', 'alçapão'][c]}) em ${x.toFixed(2)},${z.toFixed(2)}: ${y === null ? 'nada' : ((y - fy - FLOOR_UP) * 100).toFixed(1) + ' cm' + (hit.front ? '' : ' (avesso)')}`);
      // (the ceiling: not over a terrace nor a room open to the sky; every other cell, as the cells go)
      if ((cx + cz) % 2 || st || deg || l.kind === 'terraco' || plan.rooms.some(r => r.lv === l.lv && r.open && x > r.r[0] && x < r.r[2] && z > r.r[1] && z < r.r[3])) continue;
      if (!walk && l.kind !== 'jirau') continue; // (where a body can stand: not against a wall, under its sills)
      // (nor over a hole a stair comes up through, nor by it: the stair's top, a ladder's rails, stand up through it)
      if (plan.stairs.some(q => (q.lv1 === l.lv || q.lv0 === l.lv) && [q.hole, q.r].some(r => r && x > r[0] - 0.35 && x < r[2] + 0.35 && z > r[1] - 0.35 && z < r[3] + 0.35))) continue;
      // (a loft is crawled, under the slopes down to the eaves: there a ceiling, however low; elsewhere one stands)
      const low = l.kind === 'jirau' || c === CELL.LOWROOF, from = low ? 0.06 : 0.3;
      if (covered && x > sh0.court[0] - 0.3 && x < sh0.court[2] + 0.3 && z > sh0.court[1] - 0.3 && z < sh0.court[3] + 0.3) continue; // (the plan's: counted apart)
      if (overs.length) continue; // (under a piece hung on the wall — a shelf, the pegs, the keys —: the piece, not the ceiling)
      // (as high as a temple of 8 tiles goes: the Roman's ceiling 15.6 m over its nave, under its ridge — at 14 m it was the sky)
      nCeil++; const top = acima(W3([x, fy + from, z]));
      const need = low ? 0.1 : 1.75;
      if (!top || !top.front || top.t + from < need) bad.ceil.push(`${tag} piso ${l.lv} (${l.kind}) em ${x.toFixed(2)},${z.toFixed(2)}: ${top ? 'teto a ' + (top.t + 0.3).toFixed(2) + ' m' + (top.front ? '' : ' (avesso)') : 'céu aberto'}`);
    }
  }
  // (5, the closed part of a ground open to the sky — D-131 —: the ceiling of each of its rooms, its storey's top, at the foot of
  // what the form lays over it — one number, the plan's from the form's: the lowest of its solids over the room's middle, over
  // its floor — the roof, the skene's; or a solid under the roof wider than the room, the entablature on a temple's cella and
  // colonnade (T-1111); one no wider than the room is the head of the opening under it, the room's own: the lintel over the
  // door of the skene's hall, the room 'entrada' the opening through its wall —;
  // no wall a closed room stands against over it; and over it one face: where the form draws its own underside at the ceiling,
  // the inside lays none there — two faces in one plane, the wood and the marble, fought over every room of the Acropolis of
  // Argos of the mega of the generation 21, L-795)
  const overCeil = new Set();
  const lotOf = q => { const a = G.Forma.toLot(fside, FMb.L, q.r[0], q.r[1]), c = G.Forma.toLot(fside, FMb.L, q.r[2], q.r[3]); return [Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])]; };
  if (CPb) for (const m of CPb.rooms) { const l = lvOf(m.lv); if (!l) continue; const cx = (m.r[0] + m.r[2]) / 2, cz = (m.r[1] + m.r[3]) / 2;
    const wider = q => q.r[0] < m.r[0] - 0.05 || q.r[1] < m.r[1] - 0.05 || q.r[2] > m.r[2] + 0.05 || q.r[3] > m.r[3] + 0.05;
    const lid = FMb && G.Forma.mass(FMb).filter(q => (q.k === 'telhado' || (q.k === 'box' && !q.ralo)) && q.y0 > l.y + 0.5).map(q => ({ r: lotOf(q), y0: q.y0, k: q.k })).filter(q => cx > q.r[0] && cx < q.r[2] && cz > q.r[1] && cz < q.r[3] && (q.k === 'telhado' || wider(q))).sort((p, q) => p.y0 - q.y0)[0];
    nCeil++; if (lid && Math.abs(l.y + l.h - lid.y0) > 0.015) bad.ceil.push(`${tag} ${m.fn} (piso ${m.lv}): o teto a ${(l.y + l.h).toFixed(2)} m, o pé ${lid.k === 'telhado' ? 'do telhado' : 'do sólido'} da forma sobre ele a ${lid.y0.toFixed(2)} m`);
    let two = 0, ex2 = '';
    for (let x = m.r[0] + 0.25; x < m.r[2] - 0.1; x += 1) for (let z = m.r[1] + 0.25; z < m.r[3] - 0.1; z += 1) {
      if (plan.items.some(it => it.lv === m.lv && x > it.r[0] - 0.15 && x < it.r[2] + 0.15 && z > it.r[1] - 0.15 && z < it.r[3] + 0.15)) continue;
      const o = W3([x, l.y + 0.3, z]); const a = hits(T3, o, [0, 1, 0], 30).filter(h => h.front), c = hits(TX, o, [0, 1, 0], 30, cutAt).filter(h => h.front);
      const hit = a.find(h => c.some(q => Math.abs(q.t - h.t) < 0.004)); if (hit) { two++; if (!ex2) ex2 = ` (em ${x.toFixed(2)},${z.toFixed(2)}, a ${(hit.t + l.y + 0.3).toFixed(2)} m)`; } }
    nCeil++; if (two) bad.ceil.push(`${tag} ${m.fn} (piso ${m.lv}): o teto de dentro no plano de uma face de baixo da forma em ${two} pontos${ex2}`);
    for (const w of plan.walls) { if (w.lv !== m.lv || w.kind === 'borda' || w.h <= l.h + 0.01 || overCeil.has(w.id)) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const nx = -(w.b[1] - w.a[1]) / L, nz = (w.b[0] - w.a[0]) / L;
      const against = [0.25, 0.5, 0.75].some(f => [1, -1].some(sg => { const x = w.a[0] + (w.b[0] - w.a[0]) * f + nx * sg * (w.t / 2 + 0.05), z = w.a[1] + (w.b[1] - w.a[1]) * f + nz * sg * (w.t / 2 + 0.05); return x > m.r[0] && x < m.r[2] && z > m.r[1] && z < m.r[3]; }));
      if (against) { overCeil.add(w.id); bad.ceil.push(`${tag} parede ${w.id} do ${m.fn} (piso ${m.lv}): ${w.h} m, acima do teto (${l.h} m)`); } } }
  // 6. the furniture
  for (const it of plan.items) {
    if (it.form && FMb) continue; // (the form's own, drawn outside: the fidelity proof measures it)
    if (CPb && !CPb.at(it.lv, (it.r[0] + it.r[2]) / 2, (it.r[1] + it.r[3]) / 2)) continue; // (an open ground's, out of its closed part: the outside's — 9 to 11)
    nItem++; const R = out.item[it.id]; const inst = R && R[3] !== undefined; if (!B3.FURN[it.kind] && !inst) bad.kind.add(it.kind);
    // (a piece with a size: the plan's — one of no length was drawn as a sliver turned inside out, and its sleepers had no
    // place: the Norse inn's bench-bed, L-578)
    if (it.r[2] - it.r[0] < 0.01 || it.r[3] - it.r[1] < 0.01) bad.item.push(`${tag} ${it.kind} ${it.id}: sem tamanho (${(it.r[2] - it.r[0]).toFixed(2)} × ${(it.r[3] - it.r[1]).toFixed(2)} m, a planta)`);
    if (!R || (!inst && R[2] <= R[1])) { bad.item.push(`${tag} ${it.kind}: nada desenhado`); continue; }
    const l = lvOf(it.lv); const foot = l.y + (it.y || 0); const ceil = (CPb ? l.y + l.h : Math.min(l.y + l.h, plan.shell.eave)) + 0.01;
    // (what reaches up to the ceiling: a hood and its flue — the hearth modelled, its flue a piece of its own to the ceiling)
    const roof = it.kind === 'fogao' || it.kind === 'forja-fogo' || it.kind === 'lareira'; let worst = 0, wy = 0;
    // (its points: the storey's geometry's — the boxes —, or its model's through each of its instances: the piece's and what goes
    // with it, the flue, the amphorae; the near level and the middle one, both)
    const pts = [];
    if (inst) { const qs = out.inst.filter(q => q.id === it.id); if (!qs.length) { bad.item.push(`${tag} ${it.kind}: a instância sumiu`); continue; } for (const q of qs) for (const lod of [0, 1]) pts.push(B3.instPts(q, lod)); }
    else { const g = out.lv[R[0]]; pts.push(g.p.slice(R[1] * 3, R[2] * 3)); }
    for (const P of pts) for (let k = 0; k < P.length; k += 3) { const x = P[k] - X0, y = P[k + 1] - Y0, z = P[k + 2] - Z0;
      worst = Math.max(worst, it.r[0] - x, x - it.r[2], it.r[1] - z, z - it.r[3]); if (y < foot - 0.01 || y > (roof ? ceil : foot + it.h + 0.5)) wy++; }
    if (worst > 0.045 || wy) bad.item.push(`${tag} ${it.kind}: ${worst > 0.045 ? (worst * 100).toFixed(0) + ' cm fora do seu retângulo' : ''}${wy ? ' ' + wy + ' pontos fora da altura' : ''}`);
  }
  // 7. the leaves and the lids
  for (const f of out.leaf) {
    const d = plan.doors.find(q => q.id === f.id); const w = plan.walls[d.wall]; const l = lvOf(w.lv); nLeaf++;
    const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L = Math.hypot(ax, az); const tx = ax / L, tz = az / L, nx = -tz, nz = tx;
    // (its foot at the opening's sill: a sunken house's door is at the street, over the floor)
    const shut = placed(f.g, f.at, f.yaw, 0); let out1 = 0, s0 = 1e9, s1 = -1e9; const ys = l.y + ((plan.holes.find(h => h.door === d.id) || {}).sill || 0);
    for (let k = 0; k < shut.length; k += 3) { const x = shut[k] - X0, y = shut[k + 1] - Y0, z = shut[k + 2] - Z0; const s = (x - w.a[0]) * tx + (z - w.a[1]) * tz, o = (x - w.a[0]) * nx + (z - w.a[1]) * nz;
      s0 = Math.min(s0, s); s1 = Math.max(s1, s); if (s < d.at - d.w / 2 - 0.01 || s > d.at + d.w / 2 + 0.01 || Math.abs(o) > w.t / 2 + 0.07 || y < ys - 0.01 || y > ys + d.h + 0.02) out1++; }
    const m = plan.rooms.find(q => q.id === d.rooms[0]); const rn = m ? (((m.r[0] + m.r[2]) / 2 - (w.a[0] + w.b[0]) / 2) * nx + ((m.r[1] + m.r[3]) / 2 - (w.a[1] + w.b[1]) / 2) * nz >= 0 ? 1 : -1) : 1;
    const open = placed(f.g, f.at, f.yaw + f.swing * Math.PI / 2, 0); let into = -1e9; for (let k = 0; k < open.length; k += 3) { const x = open[k] - X0, z = open[k + 2] - Z0; into = Math.max(into, ((x - w.a[0]) * nx + (z - w.a[1]) * nz) * rn); }
    if (out1 || s1 - s0 < d.w - 0.08 || into < d.w * 0.7) bad.leaf.push(`${tag} porta ${d.id}: ${out1 ? out1 + ' pontos fora do vão; ' : ''}cobre ${(s1 - s0).toFixed(2)} de ${d.w}; aberta entra ${into.toFixed(2)} m no cômodo`);
  }
  for (const f of out.hatch) {
    const s = plan.stairs.find(q => q.id === f.id); const l = lvOf(s.lv1); nLid++;
    const shut = placed(f.g, f.at, f.yaw, 0); let top = -1e9, offR = 0;
    for (let k = 0; k < shut.length; k += 3) { const x = shut[k] - X0, y = shut[k + 1] - Y0, z = shut[k + 2] - Z0; top = Math.max(top, y); if (x < s.hole[0] - 0.02 || x > s.hole[2] + 0.02 || z < s.hole[1] - 0.02 || z > s.hole[3] + 0.02) offR++; }
    const open = placed(f.g, f.at, f.yaw, -1.5); let hi = -1e9; for (let k = 1; k < open.length; k += 3) hi = Math.max(hi, open[k] - Y0);
    if (offR || Math.abs(top - (l.y + FLOOR_UP + 0.008)) > 0.01 || hi < l.y + f.d * 0.8) bad.lid.push(`${tag} alçapão ${s.id}: ${offR ? offR + ' pontos fora do buraco; ' : ''}topo ${(top - l.y).toFixed(3)}; aberto sobe ${(hi - l.y).toFixed(2)} m`);
  }
  // 9–12. the outside, from the same shell, and the two together — the outside's openings and court put aside by the cut
  { const sumG = g => { let s2 = 0; for (let k = 0; k < g.p.length; k += 7) s2 = (s2 + g.p[k] * (k % 13 + 1)) % 1e9; return g.p.length + ':' + s2.toFixed(3); };
    if (sumG(ex.solid) !== sumG(ex2.solid) || sumG(ex.glass) !== sumG(ex2.glass)) bad.pure.push(`${tag}: o lado de fora, duas vezes, dois desenhos`);
    if (JSON.stringify(S.rng) !== rng1) bad.pure.push(`${tag}: o lado de fora mudou o acaso do mundo`);
    { const c = costX[b.type] = costX[b.type] || { n: 0, sum: 0 }; c.n++; c.sum += ex.solid.p.length / 9; }
    const sh = plan.shell, S2 = ex.S;
    // (the open parts of a building drawn by its risk — T-442 —: its court, open to the street at its front and to the sky, where the
    // form's pieces stand; a Greek temple's porch between the antae, under the entablature (Build3D.pronaos): what is seen there is
    // the form, not a face of the shell, and what stands in them is the outside's)
    const RFb = B3.riskForm(b), court = RFb && sh.court ? sh.court : null, porch = RFb ? B3.pronaos(b) : null;
    // (the court with its columns — their bases and capitals, the entablature on them — a hand into the walls round it, never
    // into the rooms behind them, 0.4 m off)
    const inOpen = (x, y, z) => (court && x > court[0] - 0.25 && x < court[2] + 0.25 && z > court[1] - 0.25 && z < court[3] + 0.25) || (porch && x > porch.r[0] - 0.02 && x < porch.r[2] + 0.02 && z > porch.r[1] - 0.02 && z < porch.r[3] + 0.02 && y < porch.y1 + 0.03);
    const body = plan.levels.filter(l => l.kind !== 'porao' && l.kind !== 'terraco' && l.kind !== 'jirau').sort((a, c) => a.y - c.y); const l0 = body[0] || plan.levels[0];
    // (a shell on a form's body: under its floor the form's base, standing out of the walls as the god's plinth does — the
    // fidelity proof's —: its sides from the floor up)
    const foot = l0.kind === 'elevado' || sh.base === 'esteios' ? l0.y - (l0.slab || 0.2) : FMb && sh.base === 'macica' ? l0.y : 0;
    // (the underside of the roof the inside draws over a point: what a room's top is there)
    const rf = sh.roof || {}; const under = (x, z) => { if (!rf.h || rf.kind === 'plano' || sh.kind === 'round') return sh.eave; const R = sh.r; const az = rf.along === 'z';
      const um = az ? (R[1] + R[3]) / 2 : (R[0] + R[2]) / 2, vm = az ? (R[0] + R[2]) / 2 : (R[1] + R[3]) / 2, hu = az ? (R[3] - R[1]) / 2 : (R[2] - R[0]) / 2, hv = az ? (R[2] - R[0]) / 2 : (R[3] - R[1]) / 2;
      const u = az ? z : x, v = az ? x : z; const across = Math.abs(v - vm) / hv, end = rf.kind === 'quatro-aguas' ? (Math.abs(u - um) - (hu - hv)) / hv : -1; return Math.max(sh.eave, sh.eave + rf.h * (1 - Math.max(across, end)) - 0.25); };
    // 9–11 for a shell open to the sky (a fair): no sides and no roof — nothing over the eaves but what stands there —; its pieces
    // drawn in the outside (there is no inside to it: what is seen is the outside); never opened — but its closed part, the
    // theater's skene (D-131): the inside drawn there alone, the outside's given way in its rooms —; over its lanes the sky, or —
    // under awnings — their cloth at the eaves
    const openChecks = () => {
      const P = ex.solid.p; let hi = -1e9; for (let k = 1; k < P.length; k += 3) hi = Math.max(hi, P[k] - Y0);
      const lim = Math.max(sh.eave || 0, ...plan.items.map(it => (it.y || 0) + it.h), FMb ? FMb.top : 0) + 0.5; nOut++;
      if (hi > lim) bad.out.push(`${tag}: algo a ${hi.toFixed(2)} m, acima do beiral e das peças (${lim.toFixed(2)} m)`);
      for (const it of plan.items) { if (it.form && FMb) continue; nOut++; let has = false; for (let k = 0; k < P.length && !has; k += 3) { const x = P[k] - X0, z = P[k + 2] - Z0; if (x > it.r[0] + 0.02 && x < it.r[2] - 0.02 && z > it.r[1] + 0.02 && z < it.r[3] - 0.02) has = true; } if (!has) bad.out.push(`${tag} ${it.kind}: não desenhada no lado de fora`); }
      nIn++; if (!B3.openShell(b.id)) bad.inside.push(`${tag}: casca aberta que o 3D abriria (desenharia o dentro por cima)`);
      // (its closed part — D-131, the theater's skene —, opened as a closed building: the inside drawn there alone — in its rooms,
      // and through their doors —, and where the body is in its rooms nothing of the outside but what the cut puts aside — over
      // its head, the ceiling's: 5)
      // (the form's own pieces there and what stands on them — the columns of a colonnade's walk, Athena on her pedestal —: the
      // outside's, as the inside does not draw them, D-093; the check knew only the skene, which has none, T-1111)
      const formPiece = (lv, x, z) => !!FMb && plan.items.some(it => it.form && it.lv === lv && x > it.r[0] - 0.03 && x < it.r[2] + 0.03 && z > it.r[1] - 0.03 && z < it.r[3] + 0.03);
      if (CPb) { let far = 0, n0 = 0; const ex0 = []; const near = (m, x, z, d) => x > m.r[0] - d && x < m.r[2] + d && z > m.r[1] - d && z < m.r[3] + d;
        const doors = plan.holes.filter(h => { const d = h.door >= 0 && plan.doors.find(q => q.id === h.door); return d && (d.rooms || []).some(id => CPb.ids.has(id)); }).map(h => [plan.walls[h.wall], h]);
        const inDoor = (x, z) => doors.some(([w, h]) => { const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L; const s = (x - w.a[0]) * tx + (z - w.a[1]) * tz, o = (x - w.a[0]) * -tz + (z - w.a[1]) * tx; return Math.abs(s - h.at) < h.w / 2 + 0.03 && Math.abs(o) < w.t / 2 + 0.03; });
        for (const g of geos) for (let k = 0; k < g.p.length; k += 3) { const x = g.p[k] - X0, z = g.p[k + 2] - Z0; if (!CPb.rooms.some(m => near(m, x, z, 0.03)) && !inDoor(x, z)) far++; }
        if (far) bad.inside.push(`${tag}: ${far} pontos do dentro fora do pedaço fechado`);
        for (let k = 0; k + 8 < P.length; k += 9) { const pts = [[P[k], P[k + 1], P[k + 2]], [P[k + 3], P[k + 4], P[k + 5]], [P[k + 6], P[k + 7], P[k + 8]]]; pts.push([(pts[0][0] + pts[1][0] + pts[2][0]) / 3, (pts[0][1] + pts[1][1] + pts[2][1]) / 3, (pts[0][2] + pts[1][2] + pts[2][2]) / 3]);
          for (const q of pts) { const x = q[0] - X0, y = q[1] - Y0, z = q[2] - Z0; const m = CPb.rooms.find(m2 => near(m2, x, z, -0.02)); const l = m && lvOf(m.lv);
            if (l && y > l.y + 0.03 && y < l.y + Math.min(l.h, In.BODY.h) && !cutAt(q) && !formPiece(m.lv, x, z)) { n0++; if (ex0.length < 2) ex0.push(`${m.fn} em ${x.toFixed(2)},${y.toFixed(2)},${z.toFixed(2)}`); break; } } }
        nIn++; if (n0) bad.inside.push(`${tag}: ${n0} triângulos de fora dentro do pedaço fechado (${ex0.join('; ')})`); }
      // (its lanes, every half metre: a lattice of 4 × 4 fell all on the stalls of the feira#17584 of the mega of the generation
      // 11 — its four rows of stalls under the four lines of the lattice —, and no lane was asked, T-352)
      const toldo = sh.roof && sh.roof.kind === 'toldo'; let hits = 0; const cover = fcov; const lane = [];
      for (let u = sh.r[0] + 0.25; u < sh.r[2] - 0.1; u += 0.5) lane.push(u);
      const laneZ = []; for (let u = sh.r[1] + 0.25; u < sh.r[3] - 0.1; u += 0.5) laneZ.push(u);
      for (const x of lane) for (const z of laneZ) {
        if (plan.items.some(it => x > it.r[0] - 0.15 && x < it.r[2] + 0.15 && z > it.r[1] - 0.15 && z < it.r[3] + 0.15)) continue;
        if (cover.some(r => x > r[0] - 0.15 && x < r[2] + 0.15 && z > r[1] - 0.15 && z < r[3] + 0.15)) continue; nSky++; // (under the form)
        const hit = cast(TX, W3([x, 0.3, z]), [0, 1, 0], 30); const y = hit ? hit.t + 0.3 : null; if (hit) hits++;
        if (hit && (!toldo || y > sh.eave + 0.05 || y < sh.eave - 0.4)) bad.sky.push(`${tag} em ${x.toFixed(2)},${z.toFixed(2)}: ${toldo ? 'algo fora do toldo' : 'algo'} a ${y.toFixed(2)} m${toldo ? ' (beiral ' + sh.eave + ')' : ''}`); }
      if (toldo && !hits) bad.sky.push(`${tag}: nenhum toldo sobre as ruas da feira`);
    };
    if (sh.kind === 'aberta') openChecks(); else {
    // 9. the faces of the sides, from the street, between the openings and the annexes
    if (sh.kind !== 'round') { const R = sh.r;
      for (const sd of ['N', 'E', 'S', 'W']) {
        const ax = sd === 'N' || sd === 'S', o = SIDE[sd], line = sd === 'N' ? R[1] : sd === 'S' ? R[3] : sd === 'W' ? R[0] : R[2]; const u0 = ax ? R[0] : R[1], u1 = ax ? R[2] : R[3];
        const gaps = [];
        for (const h of S2.holes) { const w = S2.byId.get(h.wall); const l = w && lvOf(w.lv); if (!w || !l) continue; const along = ax ? Math.abs(w.b[1] - w.a[1]) < 1e-3 : Math.abs(w.b[0] - w.a[0]) < 1e-3; if (!along) continue;
          if (Math.abs((ax ? w.a[1] : w.a[0]) + (ax ? o[1] : o[0]) * w.t / 2 - line) > 0.03) continue; const Lw = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1;
          const uc = ax ? w.a[0] + (w.b[0] - w.a[0]) / Lw * h.at : w.a[1] + (w.b[1] - w.a[1]) / Lw * h.at; const y0 = l.y + (h.sill || 0); const door = h.kind !== 'janela';
          gaps.push([uc - h.w - (door ? 0.5 : 0.2), y0 - (door ? 0.6 : 0.5), uc + h.w + (door ? 0.5 : 0.2), y0 + h.h + (door ? 1.0 : 0.3)]); }
        for (const a of sh.annex || []) { const r = a.r; const touch = sd === 'W' ? Math.abs(r[2] - R[0]) < 0.03 : sd === 'E' ? Math.abs(r[0] - R[2]) < 0.03 : sd === 'N' ? Math.abs(r[3] - R[1]) < 0.03 : Math.abs(r[1] - R[3]) < 0.03;
          if (touch) gaps.push([(ax ? r[0] : r[1]) - 0.35, -9, (ax ? r[2] : r[3]) + 0.35, a.h + 1.4]); }
        // (up to under the roof's overhang: its eaves drop as far out as it hangs, as steep as it is — the Aztec hut's thatch of
        // 60°, its edge at 1.6 m on a wall of 2.5 —, the thatch's thickness more)
        const hv0 = rf.along === 'z' ? (R[2] - R[0]) / 2 : (R[3] - R[1]) / 2, droop = rf.h > 0 && rf.kind !== 'plano' ? (rf.over || 0) * rf.h / Math.max(0.5, hv0) + 0.3 : 0;
        const yTop = sh.eave - (rf.h > 0 && rf.kind !== 'plano' ? Math.max(0.8, droop) : 0.2);
        // (where a mass of the form stands before the side at that height, between the street and it — the temazcal's dome round
        // its room (P3): what is seen there is the form —, its face is met first: closed and turned out all the same, never
        // behind the side)
        const sn = ax ? o[1] : o[0], a0 = line + Math.min(sn * 0.17, sn * 1.5), a1 = line + Math.max(sn * 0.17, sn * 1.5);
        const massFore = (u, y) => fcov.some(q => (ax ? q[0] < u && q[2] > u && q[1] < a1 && q[3] > a0 : q[1] < u && q[3] > u && q[0] < a1 && q[2] > a0) && q[4] < y && q[5] > y);
        const e = 1e-3; const inMass = p => fcov.some(q => p[0] > q[0] - e && p[0] < q[2] + e && p[2] > q[1] - e && p[2] < q[3] + e && p[1] > q[4] - e && p[1] < q[5] + e); // (on its face too: between the jamb and the lintel)
        // (a risk's court or porch open on this side — its edge on the side's line —: along it, the form's — T-442)
        const onSide = r => (sd === 'N' ? Math.abs(r[1] - R[1]) : sd === 'S' ? Math.abs(r[3] - R[3]) : sd === 'W' ? Math.abs(r[0] - R[0]) : Math.abs(r[2] - R[2])) < 0.05;
        const fronts = [court && onSide(court) ? [court, Infinity] : null, porch && onSide(porch.r) ? [porch.r, porch.y1 + 0.3] : null].filter(Boolean).map(([r, top]) => [ax ? r[0] : r[1], ax ? r[2] : r[3], top]);
        for (let u = u0 + 0.2; u < u1 - 0.19; u += 0.6) for (let y = foot + 0.25; y < yTop; y += 0.7) {
          if (gaps.some(gp => u > gp[0] && u < gp[2] && y > gp[1] && y < gp[3])) continue;
          if (fronts.some(f => u > f[0] - 0.05 && u < f[1] + 0.05 && y < f[2])) continue; nOut++;
          const P0 = ax ? [u, y, line + o[1] * 1.5] : [line + o[0] * 1.5, y, u];
          if (sh.yard && P0[0] > sh.yard.r[0] && P0[0] < sh.yard.r[2] && P0[2] > sh.yard.r[1] && P0[2] < sh.yard.r[3]) { nOut--; continue; } // (a side the yard faces: seen from it, 2)
          if (inMass(P0)) { nOut--; continue; } // (nor from within a mass of the form — the pylon's towers round the court, the Egyptian temple's —: no street there)
          const hit = cast(TX, W3(P0), [-o[0], 0, -o[1]], 1.6);
          if (!hit || !hit.front || hit.t > 1.515 || (hit.t < 1.5 - HAND && !massFore(u, y))) bad.out.push(`${tag} lado ${sd} em ${u.toFixed(2)}, ${y.toFixed(2)} m: ${hit ? ((1.5 - hit.t) * 100).toFixed(1) + ' cm para fora' + (hit.front ? '' : ' (avesso)') : 'nada'}`);
        } } }
    else { const l = plan.levels[0]; const seg = plan.walls.find(w => w.kind === 'anel'); const e = seg ? Math.atan2((seg.a[1] + seg.b[1]) / 2 - sh.cz, (seg.a[0] + seg.b[0]) / 2 - sh.cx) : 9;
      for (let k = 0; k < 8; k++) { const a = e + Math.PI / 8 + k * Math.PI / 4 * 0.85; if (Math.abs(Math.atan2(Math.sin(a - e), Math.cos(a - e))) < 0.8) continue;
        for (const y of [0.4, 1.4]) { if (y > sh.eave - 0.2) continue; nOut++; const P0 = [sh.cx + Math.cos(a) * (sh.r + 1.5), l.y + y, sh.cz + Math.sin(a) * (sh.r + 1.5)]; const hit = cast(TX, W3(P0), [-Math.cos(a), 0, -Math.sin(a)], 1.7);
          if (!hit || !hit.front || hit.t > 1.53 || hit.t < 1.5 - HAND) bad.out.push(`${tag} anel de fora a ${(a * 57.3).toFixed(0)}°, ${y} m: ${hit ? ((1.5 - hit.t) * 100).toFixed(1) + ' cm' : 'nada'}`); } } }
    // 10. nothing of the outside in the rooms (under their ceilings, between their walls) but what the cut puts aside
    { const P = ex.solid.p; let n0 = 0; const ex0 = [];
      const inRoomVol = (x, y, z) => { if (sh.kind === 'round' && Math.hypot(x - sh.cx, z - sh.cz) > sh.r - sh.t - 0.02) return null;
        for (const l of plan.levels) { if (l.kind === 'terraco') continue; const A = l.area; if (!A || x <= A[0] + 0.02 || x >= A[2] - 0.02 || z <= A[1] + 0.02 || z >= A[3] - 0.02) continue;
        if (y > l.y + 0.03 && y < Math.min(l.y + l.h, under(x, z)) - 0.03) return l; } return null; };
      // (a piece of the form the plan keeps in a room — marked form, D-093: the mead hall's posts —: the outside's, drawn there)
      const formPiece = (x, y, z) => !!FMb && plan.items.some(it => it.form && x > it.r[0] - 0.02 && x < it.r[2] + 0.02 && z > it.r[1] - 0.02 && z < it.r[3] + 0.02 && y < lvOf(it.lv).y + (it.y || 0) + it.h + 0.02);
      for (let k = 0; k + 8 < P.length; k += 9) { const pts = [[P[k], P[k + 1], P[k + 2]], [P[k + 3], P[k + 4], P[k + 5]], [P[k + 6], P[k + 7], P[k + 8]]]; pts.push([(pts[0][0] + pts[1][0] + pts[2][0]) / 3, (pts[0][1] + pts[1][1] + pts[2][1]) / 3, (pts[0][2] + pts[1][2] + pts[2][2]) / 3]);
        for (const q of pts) { const l = inRoomVol(q[0] - X0, q[1] - Y0, q[2] - Z0); if (l && !cutAt(q) && !inOpen(q[0] - X0, q[1] - Y0, q[2] - Z0) && !formPiece(q[0] - X0, q[1] - Y0, q[2] - Z0)) { n0++; if (ex0.length < 2) ex0.push(`piso ${l.lv} em ${(q[0] - X0).toFixed(2)},${(q[1] - Y0).toFixed(2)},${(q[2] - Z0).toFixed(2)}`); break; } } }
      nIn++; if (n0) bad.inside.push(`${tag}: ${n0} triângulos de fora dentro (${ex0.join('; ')})`); }
    // 11. a court and a terrace see the sky (the room on the terrace aside)
    { const rm = sh.roof && sh.roof.room;
      // (a porch — an open room under its annex's roof — is roofed, not open to the sky)
      const roofed = r => (sh.annex || []).some(a => a.roof && r.r[0] > a.r[0] - 0.02 && r.r[2] < a.r[2] + 0.02 && r.r[1] > a.r[1] - 0.02 && r.r[3] < a.r[3] + 0.02);
      for (const r of plan.rooms) { if (!r.open || (covered && r.lv === 0) || roofed(r)) continue; const l = lvOf(r.lv); if (!l) continue;
        for (const fx of [0.25, 0.5, 0.75]) for (const fz of [0.25, 0.5, 0.75]) { const x = r.r[0] + (r.r[2] - r.r[0]) * fx, z = r.r[1] + (r.r[3] - r.r[1]) * fz;
          if (rm && rm.r && x > rm.r[0] - 0.4 && x < rm.r[2] + 0.4 && z > rm.r[1] - 0.4 && z < rm.r[3] + 0.4) continue;
          if (plan.items.some(it => it.lv === r.lv && x > it.r[0] - 0.1 && x < it.r[2] + 0.1 && z > it.r[1] - 0.1 && z < it.r[3] + 0.1)) continue; // (a stall of the market in the court)
          // (under a column of the form and its capital; under what of the form stands over it — its eaves, a roof over its
          // columns, a statue on its pedestal: the form, as from above, T-458)
          if (underCap(x, z) || underForm(x, l.y + 0.3, z)) continue; nSky++;
          const hit = cast(TA, W3([x, l.y + 0.3, z]), [0, 1, 0], 30, cutAt); if (hit) bad.sky.push(`${tag} ${r.fn} (piso ${r.lv}) em ${x.toFixed(2)},${z.toFixed(2)}: algo a ${hit.t.toFixed(2)} m`); } } }
    }
    // 12. the doors and arches of the outside, from the street: shut, the leaf in the opening; with the inside drawn, free
    for (const h of S2.holes) {
      if (h.kind === 'janela') continue; const w = S2.byId.get(h.wall); const l = w && lvOf(w.lv); if (!w || !l || l.kind === 'terraco' || w.kind === 'borda') continue; // (the edge of an open ground: nothing stands there to shut)
      const Lw = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / Lw, tz = (w.b[1] - w.a[1]) / Lw, nx = -tz, nz = tx; const mx = w.a[0] + tx * h.at, mz = w.a[1] + tz * h.at;
      const inBody = (x, z) => (sh.kind === 'round' ? Math.hypot(x - sh.cx, z - sh.cz) < sh.r : x > sh.r[0] && x < sh.r[2] && z > sh.r[1] && z < sh.r[3]) || (sh.annex || []).some(a => x > a.r[0] && x < a.r[2] && z > a.r[1] && z < a.r[3]) || (sh.court && x > sh.court[0] && x < sh.court[2] && z > sh.court[1] && z < sh.court[3]);
      const q1 = inBody(mx + nx * (w.t / 2 + 0.3), mz + nz * (w.t / 2 + 0.3)), q2 = inBody(mx - nx * (w.t / 2 + 0.3), mz - nz * (w.t / 2 + 0.3)); if (q1 === q2) continue; const o = q1 ? -1 : 1;
      const Y = l.y + (h.sill || 0) + Math.min(1.0, h.h / 2); const O = W3([mx + nx * o * (w.t / 2 + 1.2), Y, mz + nz * o * (w.t / 2 + 1.2)]); const d = [-nx * o, 0, -nz * o]; nDoor++;
      // (free, with the inside drawn: the opening and the hand of dressing before it — what stands further out is the street's:
      // a temple's parapet, a metre high, between the street and its colonnade, T-460)
      const O2 = W3([mx + nx * o * (w.t / 2 + HAND), Y, mz + nz * o * (w.t / 2 + HAND)]);
      const shut = cast(TX, O, d, 1.2 + w.t + 0.4); const free = cast(TA, O2, d, HAND + w.t + 0.09, cutAt);
      // (a colonnade's gaps have no leaf; nor the gate in a wall of the form — the pylon's: the form draws it open onto its
      // passage, with no leaf, and the hall's door is the one that shuts —: there only the opening free with the inside; a gate
      // the form paints shut, its leaf as far out of the face as the form paints it — Build3D.PAINT, T-461)
      const formGate = h.kind === 'vao' && B3.formWall && B3.formWall(b, plan, w); const pg = painted(mx, mz, w) ? B3.PAINT : 0;
      if (w.kind !== 'colunata' && !formGate && (!shut || shut.t < 1.19 - pg || shut.t > 1.2 + w.t + 0.08)) bad.door.push(`${tag} ${h.kind} na parede ${w.id}: fechada, ${shut ? 'a ' + ((shut.t - 1.2) * 100).toFixed(0) + ' cm da face' : 'nada no vão'}`);
      if (free) bad.door.push(`${tag} ${h.kind} na parede ${w.id}: com o interior, algo no vão a ${((free.t - HAND) * 100).toFixed(0)} cm da face`);
    }
    // 14. a window's opening whole: with the inside drawn, its two sides — the inside's half and the outside's — from the wall's one
    // face to the other, close by the pane's place at its middle: no thread of sky between the two (L-2604)
    for (const h of S2.holes) { if (h.kind !== 'janela') continue; const w = S2.byId.get(h.wall), l = w && lvOf(w.lv); if (!w || !l || !w.outer || l.kind === 'terraco' || (B3.formWall && B3.formWall(b, plan, w))) continue;
      const Lw = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1, tx = (w.b[0] - w.a[0]) / Lw, tz = (w.b[1] - w.a[1]) / Lw, nx = -tz, nz = tx, mx = w.a[0] + tx * h.at, mz = w.a[1] + tz * h.at, Y = l.y + (h.sill || 0) + h.h * 0.55; let furo = [];
      for (const s of [-1, 1]) for (const o of [-w.t / 2 + 0.03, -0.06, -0.04, -0.025, -0.018, -0.012, -0.006, 0.006, 0.012, 0.018, 0.025, 0.04, 0.06, w.t / 2 - 0.03]) { if (Math.abs(o) > w.t / 2 - 0.02) continue; const u = s * (h.w / 2 - 0.08); nVao++;
        const hit = cast(TA, W3([mx + tx * u + nx * o, Y, mz + tz * u + nz * o]), [tx * s, 0, tz * s], 0.11, cutAt); if (!hit) furo.push((o * 100).toFixed(1)); }
      if (furo.length) bad.vao.push(`${tag} janela na parede ${w.id} (piso ${w.lv}): o céu a ${[...new Set(furo)].join(', ')} cm do meio da parede`); }
    // 13. a yard: its floor, its fence and gates, its pieces — outside, as the plan has them
    if (sh.yard) { const Yr = sh.yard.r, ly = lvOf(sh.yard.lv || 0), yy = ly ? ly.y : 0, R = sh.r, P = ex.solid.p, pieces = S2.yard || [];
      const near = (x, z, r, m) => x > r[0] - m && x < r[2] + m && z > r[1] - m && z < r[3] + m;
      // (from above, where the feet walk — the plan's: not on what of the form stands in the yard, a pedestal, a pylon's tower, a
      // rune stone, the foot of a post, cells the plan has solid —, where nothing stands over it — the house and its eaves, the
      // pieces, the fence —: the yard's top, a hair under the feet, T-458)
      for (let fx = 0.1; fx < 1; fx += 0.2) for (let fz = 0.1; fz < 1; fz += 0.2) { const x = Yr[0] + (Yr[2] - Yr[0]) * fx, z = Yr[1] + (Yr[3] - Yr[1]) * fz;
        if (near(x, z, R, 0.7) || pieces.some(it => near(x, z, it.r, 0.15)) || !near(x, z, [Yr[0] + 0.35, Yr[1] + 0.35, Yr[2] - 0.35, Yr[3] - 0.35], 0) || !Q.walk(ly ? ly.lv : 0, x, z)) continue; nYard++;
        const hit = cast(TX, W3([x, yy + 2.6, z]), [0, -1, 0], 4); const at = hit ? yy + 2.6 - hit.t : 0;
        if (!hit || !hit.front || Math.abs(at - yy) > 0.015) bad.yard.push(`${tag} terreiro em ${x.toFixed(2)},${z.toFixed(2)}: ${hit ? 'o chão a ' + at.toFixed(3) + ' m (o piso ' + yy + ')' + (hit.front ? '' : ' (avesso)') : 'nada'}`); }
      for (const w of S2.walls) {
        if (w.kind !== 'cerca') continue; const Lw = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / Lw, tz = (w.b[1] - w.a[1]) / Lw; let nx = -tz, nz = tx;
        if (((w.a[0] + w.b[0]) / 2 - (Yr[0] + Yr[2]) / 2) * nx + ((w.a[1] + w.b[1]) / 2 - (Yr[1] + Yr[3]) / 2) * nz < 0) { nx = -nx; nz = -nz; } // (out of the yard)
        const gates = S2.holes.filter(h => h.wall === w.id && h.kind !== 'janela');
        const at = s => [w.a[0] + tx * s, w.a[1] + tz * s]; const ray = (p, T) => cast(T, W3([p[0] + nx * (w.t / 2 + 1.5), yy + 0.5, p[1] + nz * (w.t / 2 + 1.5)]), [-nx, 0, -nz], 1.5 + w.t + 0.3);
        if (B3.formWall && B3.formWall(b, plan, w)) {
          // (a fence the form draws — a precinct's wall, a palisade of posts —: along it, each ray meets the form, or passes
          // through a gap between two of its pieces too narrow for a body (In.BODY: the plan's fence keeps the feet out as well),
          // never through one a body goes through; a gate's opening is the gate's)
          const lo = W3([Math.min(w.a[0], w.b[0]) - 2, yy + 0.4, Math.min(w.a[1], w.b[1]) - 2]), hi = W3([Math.max(w.a[0], w.b[0]) + 2, yy + 0.6, Math.max(w.a[1], w.b[1]) + 2]);
          const TF = TX.filter(q => q.hi[0] >= lo[0] && q.lo[0] <= hi[0] && q.hi[1] >= lo[1] && q.lo[1] <= hi[1] && q.hi[2] >= lo[2] && q.lo[2] <= hi[2]);
          const step = 0.1; let gap = 0, met = 0;
          const shut = s => { if (gap * step >= 2 * In.BODY.r) bad.yard.push(`${tag} cerca ${w.id} (da forma): uma fresta de ${(gap * step).toFixed(1)} m antes de ${s.toFixed(2)} m, por onde o corpo passa`); gap = 0; };
          for (let s = step / 2; s < Lw; s += step) {
            if (gates.some(h => Math.abs(s - h.at) < h.w / 2 + 0.4)) { shut(s); continue; } nYard++;
            const p = at(s), hit = ray(p, TF); if (!hit) { gap++; continue; } shut(s); met++; const o = w.t / 2 + 1.5 - hit.t;
            if (!hit.front || !onForm(p[0] + nx * o, yy + 0.5, p[1] + nz * o)) bad.yard.push(`${tag} cerca ${w.id} (da forma) a ${s.toFixed(2)} m: ${hit.front ? 'algo que não é da forma a ' + (o * 100).toFixed(1) + ' cm da linha' : 'avesso'}`);
          }
          shut(Lw); if (!met) bad.yard.push(`${tag} cerca ${w.id} (da forma): nada da forma em toda ela`);
        } else for (let k = 1; k <= 5; k++) { const s = Lw * k / 6; if (gates.some(h => Math.abs(s - h.at) < h.w / 2 + 0.4)) continue; nYard++;
          const hit = ray(at(s), TX);
          if (!hit || !hit.front || hit.t > 1.515 || hit.t < 1.5 - HAND) bad.yard.push(`${tag} cerca ${w.id} a ${s.toFixed(2)} m: ${hit ? ((1.5 - hit.t) * 100).toFixed(1) + ' cm para fora' + (hit.front ? '' : ' (avesso)') : 'nada'}`); }
        // (each gate: shut from the street — a gate the form paints, its leaf as far out of the face as the form paints it,
        // Build3D.PAINT —; with the inside drawn, its opening and the hand of dressing before it free)
        for (const h of gates) { const gx = w.a[0] + tx * h.at, gz = w.a[1] + tz * h.at; const Yg = yy + (h.sill || 0) + 1.0, d = [-nx, 0, -nz]; nYard++;
          const O = W3([gx + nx * (w.t / 2 + 1.2), Yg, gz + nz * (w.t / 2 + 1.2)]), O2 = W3([gx + nx * (w.t / 2 + HAND), Yg, gz + nz * (w.t / 2 + HAND)]); const pg = painted(gx, gz, w) ? B3.PAINT : 0;
          const shut = cast(TX, O, d, 1.2 + w.t + 0.4), free = cast(TA, O2, d, HAND + w.t + 0.09, cutAt);
          if (!shut || shut.t < 1.19 - pg || shut.t > 1.2 + w.t + 0.08) bad.yard.push(`${tag} ${h.kind} na cerca ${w.id}: fechado, ${shut ? 'a ' + ((shut.t - 1.2) * 100).toFixed(0) + ' cm da face' : 'nada no vão'}`);
          if (free) bad.yard.push(`${tag} ${h.kind} na cerca ${w.id}: com o interior, algo no vão a ${((free.t - HAND) * 100).toFixed(0)} cm da face`); }
      }
      for (const it of pieces) { nYard++; let has = 0, kept = 0;
        for (let k = 0; k < P.length; k += 3) { const x = P[k] - X0, y = P[k + 1] - Y0, z = P[k + 2] - Z0; if (x > it.r[0] + 0.02 && x < it.r[2] - 0.02 && z > it.r[1] + 0.02 && z < it.r[3] - 0.02 && y > yy + 0.03 && y < yy + it.h + 0.1) { has++; if (!cutAt([P[k], P[k + 1], P[k + 2]])) kept++; } }
        if (!has) bad.yard.push(`${tag} ${it.kind} do terreiro: não desenhada do lado de fora`); else if (kept) bad.yard.push(`${tag} ${it.kind} do terreiro: ${kept} pontos fora do recorte`); }
    }
  }
}
const few = a => (a.length ? ': ' + a.slice(0, 4).join(' · ') + (a.length > 4 ? ` … (${a.length})` : '') : '');
ok('1. todo número é número', !bad.num.length, `${jobs.length} prédios${few(bad.num)}`);
ok('1. nada fora do lote nem fora da altura do prédio', !bad.lot.length, `${jobs.length} prédios${few(bad.lot)}`);
ok('2. as paredes estão onde a planta diz, com a face virada para o cômodo', nWall > 100 && !bad.wall.length, `${nWall} raios${few(bad.wall)}`);
ok('3. portas e janelas abertas: nada no vão', nHole > 20 && !bad.hole.length, `${nHole} vãos${few(bad.hole)}`);
if (found.length) console.log(`achado da planta (Interiores): ${found.length} — ${found.slice(0, 4).join(' · ')}${found.length > 4 ? ' …' : ''}`);
if (edgeY) console.log(`achado da planta (Interiores): ${edgeY} casas de chão junto à borda de uma escada que Interiors.floorY lê na escada (tolerância de 1 cm)`);
ok('4. o chão é o de Interiors.floorY em cada casa do piso (os degraus dentro de um degrau; o alçapão fechado é chão)', nFloor > 500 && !bad.floor.length, `${nFloor} casas${few(bad.floor)}`);
ok('5. um teto virado para o cômodo, alto bastante para ficar de pé (no jirau, sob as águas até o beiral), nunca o céu', nCeil > 200 && !bad.ceil.length, `${nCeil} casas${few(bad.ceil)}`);
ok('6. cada móvel no seu retângulo e no seu piso; todo tipo do catálogo desenhado', nItem > 50 && !bad.item.length && !bad.kind.size, `${nItem} móveis${few(bad.item)}${bad.kind.size ? '; tipos sem desenho: ' + [...bad.kind].join(', ') : ''}`);
ok('7. as folhas das portas: fechadas no vão, abertas para o primeiro cômodo; os alçapões: fechados no buraco, abertos para cima', nLeaf > 10 && !bad.leaf.length && !bad.lid.length, `${nLeaf} portas, ${nLid} alçapões${few(bad.leaf.concat(bad.lid))}`);
ok('8. puro: o mesmo desenho duas vezes, nenhum sorteio, o prédio e o acaso do mundo como estavam (dentro e fora)', !bad.pure.length && !draws[0] && !draws[1], `sorteios do mundo ${draws[0]}, do olhar ${draws[1]}${few(bad.pure)}`);
ok('9. o lado de fora fecha o prédio: de toda a rua, entre os vãos, a face onde a casca tem a face de fora, virada para fora', nOut > 500 && !bad.out.length, `${nOut} raios${few(bad.out)}`);
ok('10. nada do lado de fora dentro dos cômodos (só o que o recorte põe de lado)', nIn > 10 && !bad.inside.length, `${nIn} prédios${few(bad.inside)}`);
ok('11. o pátio e o terraço veem o céu', !bad.sky.length, `${nSky} pontos${few(bad.sky)}`);
ok('12. as portas e os arcos de fora: fechada, a folha no vão; com o interior desenhado, o vão livre (o recorte)', nDoor > 10 && !bad.door.length, `${nDoor} portas${few(bad.door)}`);
ok('14. o vão de cada janela inteiro com o interior desenhado, de uma face à outra da parede: nenhuma fresta no meio', nVao > 100 && !bad.vao.length, `${nVao} raios${few(bad.vao)}`);
ok('15. a parede vai até as tábuas do piso de cima, entre as vigas: nenhum fio de céu debaixo do teto', nTopo > 200 && !bad.topo.length, `${nTopo} raios${few(bad.topo)}`);
ok('13. o terreiro por fora: o chão sob os pés, a cerca, o portão fechado e livre com o interior, as peças e o recorte delas', !bad.yard.length, `${nYard} medidas${few(bad.yard)}`);
console.log('custo (triângulos, com detalhe / sem):', Object.entries(cost).map(([t, c]) => `${t} ${c.n}: média ${Math.round(c.sum / c.n)}, máx ${c.max}, leve ${Math.round(c.lean / c.n)}`).join(' · '));
console.log('custo do lado de fora (triângulos, com detalhe):', Object.entries(costX).map(([t, c]) => `${t} ${c.n}: média ${Math.round(c.sum / c.n)}`).join(' · '));
ok('sem erros de módulo', JSON.stringify(G.modErr) === '{}', JSON.stringify(G.modErr));
console.log(fails.length ? `FALHOU: ${fails.length}` : 'TUDO PASSOU');
process.exit(fails.length ? 1 : 0);
