'use strict';
// ============================================================
//  Naval: docks, fishing boats and fish shoals, explorers that
//  find other peoples, merchant fleets on sea routes, warships
//  and naval battles, sea raids, and colonists sailing to new
//  islands. Ships are real: they cost wood, carry people and
//  goods, and sink.
// ============================================================
(function (G) {
  let N = G.N; const T = G.T, W = G.W;
  const Nv = G.Naval = {};
  const log = (t, ic, x, y) => G.Village.log(t, ic, x, y);
  const TAU = Math.PI * 2;
  const DX = [1, -1, 0, 0, 1, 1, -1, -1], DY = [0, 0, 1, -1, 1, -1, 1, -1];
  let comp = null, compSize = [], compKey = null;
  let gS, came, seen, closed, gen = 1; const heap = new G.Heap();
  function alloc() { gS = new Float32Array(N * N); came = new Int32Array(N * N); seen = new Uint32Array(N * N); closed = new Uint32Array(N * N); comp = null; }
  alloc();
  G.mapHooks.push(n => { N = n; alloc(); });
  // (a sea parted by the god is no sea while the walls of water stand: no ship sails the dry bed)
  const water = i => G.S.type[i] <= T.SEA && !(G.S.dry && G.S.dry[i]);

  // crew: the hands it takes to sail it (rowers, a helmsman, the ones who haul the nets)
  Nv.SHIP = {
    canoa: { hp: 22, sp: 1.2, cost: 5, crew: 2, small: 1, build: 0.12 },
    jangada: { hp: 16, sp: 0.75, cost: 0, crew: 4, small: 1, build: 0 },
    pesca: { hp: 40, sp: 1.5, cost: 12, crew: 3, small: 1, build: 0.25 },
    explorador: { hp: 70, sp: 1.85, cost: 22, crew: 8, build: 0.45 },
    mercante: { hp: 70, sp: 1.3, cost: 28, crew: 2, build: 0.5 }, // (two sailors of the town, D-155: one alone sails it slower)
    guerra: { hp: 130, sp: 1.8, cost: 34, dmg: 11, crew: 12, build: 0.6 },
    transporte: { hp: 95, sp: 1.55, cost: 22, dmg: 5, crew: 16, build: 0.45 },
  };
  Nv.small = s => !!(Nv.SHIP[s.kind] && Nv.SHIP[s.kind].small);
  const MOORED = { idle: 1, board: 1, unload: 1, build: 1, embark: 1, load: 1, repair: 1, prep: 1 };
  Nv.atSea = s => !MOORED[s.st];
  // who is aboard: v.aboard is the one truth (s.crew is only the ship's roster: who belongs to it, aboard or ashore)
  // everyone gets on and off through Nv.board / Nv.unboard; the index of who is on which ship follows from v.aboard
  Nv.abVer = 0; Nv.abBuilds = 0;
  let abIdx = null, abKey = null, abV = -1, abT = -1e9;
  Nv.aboardIndex = function (peek) {
    const S = G.S;
    if (abIdx && abKey === S && abV === Nv.abVer && (peek || (S.clock >= abT && S.clock - abT < 5))) return abIdx;
    abIdx = new Map(); abKey = S; abV = Nv.abVer; abT = S.clock; Nv.abBuilds++;
    for (const v of S.villagers.values()) if (v.aboard) { let a = abIdx.get(v.aboard); if (!a) abIdx.set(v.aboard, a = []); a.push(v); }
    return abIdx;
  };
  // the people really aboard a ship, in the order of its roster (the dead and those who stepped off drop out)
  Nv.aboardOf = s => {
    const S = G.S; const a = Nv.aboardIndex().get(s.id); if (!a) return [];
    const out = a.filter(v => v.aboard === s.id && S.villagers.get(v.id) === v);
    if (out.length > 1 && s.crew && s.crew.length) { const r = new Map(s.crew.map((id, k) => [id, k])); out.sort((p, q) => (r.has(p.id) ? r.get(p.id) : 1e9) - (r.has(q.id) ? r.get(q.id) : 1e9)); }
    return out;
  };
  // on board: the task becomes riding the ship, and the ship's roster has them (off the roster of a ship they left)
  Nv.board = function (v, s) {
    // (off every other roster: the ship one was on, and the fishing boat one was waiting for ashore — L-087)
    for (const o of G.S.ships) if (o !== s && o.crew && o.crew.includes(v.id)) o.crew = o.crew.filter(id => id !== v.id);
    G.Vg.endTask(v, { now: 'navio' });
    v.aboard = s.id; v.task = { type: 'aboard', ship: s.id, pri: 9, st: 0, age: 0 }; v.path = null;
    if (!s.crew) s.crew = []; if (!s.crew.includes(v.id)) s.crew.push(v.id);
    Nv.abVer++;
  };
  // ashore (at p, or where they stand); keepTask for whoever goes over the side into the water or to their death
  Nv.unboard = function (v, p, keepTask) {
    v.aboard = 0; if (!keepTask) { v.task = null; v.path = null; }
    if (p) { v.x = p[0]; v.y = p[1]; }
    Nv.abVer++;
  };
  let tFleet = 0, tShoal = 0, tRoute = 0, tScan = 0, tCrew = 5;
  G.worldHooks.push(() => { Nv.reset(); }); // (a new world, or a save loaded: it starts over)
  Nv.reset = function () { comp = null; tFleet = 2; tShoal = 0; tRoute = 5; tScan = 0; tCrew = 5; };

  // ------------------------------ seas ------------------------------
  function comps() {
    const S = G.S;
    if (comp && compKey === S) return;
    comp = new Int32Array(N * N).fill(-1); compSize = []; compKey = S;
    for (let i = 0; i < N * N; i++) {
      if (!water(i) || comp[i] >= 0) continue;
      const id = compSize.length; let n = 0; const st = [i]; comp[i] = id;
      while (st.length) {
        const a = st.pop(); n++; const x = a % N, y = (a / N) | 0;
        for (let k = 0; k < 4; k++) { const nx = x + DX[k], ny = y + DY[k]; if (nx < 0 || ny < 0 || nx >= N || ny >= N) continue; const j = ny * N + nx; if (comp[j] < 0 && water(j)) { comp[j] = id; st.push(j); } }
      }
      compSize.push(n);
    }
  }
  Nv.invalidate = () => { comp = null; };
  Nv.compAt = (x, y) => { comps(); return W.inb(x, y) ? comp[W.idx(x, y)] : -1; };
  Nv.openSea = function (x, y) {
    comps();
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) { const nx = Math.floor(x) + dx, ny = Math.floor(y) + dy; if (!W.inb(nx, ny)) continue; const c = comp[ny * N + nx]; if (c >= 0 && compSize[c] >= 80) return true; }
    return false;
  };
  // every tile the straight line crosses is water (a walk along the grid: points every 0.3 of a tile missed the corner of a
  // rock the line only grazed, and the ship sailed over it — L-075); a line through a corner counts both tiles beside it
  function losWater(ax, ay, bx, by) {
    let x = Math.floor(ax), y = Math.floor(ay); const ex = Math.floor(bx), ey = Math.floor(by);
    const dx = bx - ax, dy = by - ay, sx = dx > 0 ? 1 : -1, sy = dy > 0 ? 1 : -1;
    const tdx = dx ? Math.abs(1 / dx) : Infinity, tdy = dy ? Math.abs(1 / dy) : Infinity;
    let tx = dx ? (dx > 0 ? x + 1 - ax : ax - x) * tdx : Infinity, ty = dy ? (dy > 0 ? y + 1 - ay : ay - y) * tdy : Infinity;
    for (let n = 0; n < 4 * N; n++) {
      if (!W.inb(x, y) || !water(y * N + x)) return false;
      if (x === ex && y === ey) return true;
      if (Math.abs(tx - ty) < 1e-9) { if (!W.inb(x + sx, y) || !water(y * N + x + sx) || !W.inb(x, y + sy) || !water((y + sy) * N + x)) return false; x += sx; y += sy; tx += tdx; ty += tdy; }
      else if (tx < ty) { x += sx; tx += tdx; } else { y += sy; ty += tdy; }
    }
    return false;
  }
  // (the one test of a straight line of water for every ship — the fleets ask it too: L-477)
  Nv.losWater = losWater;
  // the course ahead of a ship is water all the way, leg by leg — the same walk over the grid its sea path was drawn with (the
  // ground that changes under a course asks this: L-454)
  Nv.courseClear = function (s) {
    if (!s.path) return true;
    let ax = s.x, ay = s.y;
    for (let k = s.pi; k < s.path.length; k++) { const p = s.path[k]; if (!losWater(ax, ay, p[0], p[1])) return false; ax = p[0]; ay = p[1]; }
    return true;
  };
  function smooth(pts) {
    if (pts.length <= 2) return pts.slice(1);
    const out = []; let a = 0;
    while (a < pts.length - 1) { let b = Math.min(pts.length - 1, a + 30); while (b > a + 1 && !losWater(pts[a][0], pts[a][1], pts[b][0], pts[b][1])) b--; out.push(pts[b]); a = b; }
    return out;
  }
  Nv.seaPath = function (sx, sy, tx, ty, maxNodes) {
    if (!W.inb(sx, sy) || !W.inb(tx, ty)) return null;
    const s = W.idx(sx, sy), t = W.idx(tx, ty);
    if (!water(s) || !water(t)) return null;
    comps(); if (comp[s] !== comp[t]) return null;
    maxNodes = maxNodes || N * N;
    const tX = t % N, tY = (t / N) | 0;
    gen++; heap.clear(); gS[s] = 0; seen[s] = gen; came[s] = -1; heap.push(s, 0);
    let found = -1, nodes = 0;
    while (heap.size) {
      const a = heap.pop(); if (closed[a] === gen) continue; closed[a] = gen;
      if (a === t) { found = a; break; }
      if (++nodes > maxNodes) break;
      const ax = a % N, ay = (a / N) | 0;
      for (let k = 0; k < 8; k++) {
        const nx = ax + DX[k], ny = ay + DY[k]; if (nx < 0 || ny < 0 || nx >= N || ny >= N) continue;
        const j = ny * N + nx; if (closed[j] === gen || !water(j)) continue;
        if (k >= 4 && (!water(ay * N + nx) || !water(ny * N + ax))) continue;
        const g = gS[a] + (k >= 4 ? 1.4142 : 1) * (G.S.type[j] === T.SEA ? 1.12 : 1);
        if (seen[j] !== gen || g < gS[j]) { seen[j] = gen; gS[j] = g; came[j] = a; const hx = Math.abs(nx - tX), hy = Math.abs(ny - tY); heap.push(j, g + Math.max(hx, hy) + 0.4142 * Math.min(hx, hy)); }
      }
    }
    if (found < 0) return null;
    const tiles = []; for (let c = found; c !== -1; c = came[c]) tiles.push(c); tiles.reverse();
    const pts = tiles.map(i => [(i % N) + 0.5, ((i / N) | 0) + 0.5]);
    pts[0] = [sx, sy]; pts[pts.length - 1] = [tx, ty];
    return smooth(pts);
  };
  function nearestWater(x, y, r) {
    let best = null, bd = 1e9;
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) { const nx = Math.floor(x) + dx, ny = Math.floor(y) + dy; if (!W.inb(nx, ny) || !water(ny * N + nx)) continue; const d = Math.hypot(dx, dy); if (d < bd) { bd = d; best = [nx + 0.5, ny + 0.5]; } }
    return best;
  }

  // ------------------------------ docks ------------------------------
  Nv.docksOf = fid => { const out = []; for (const b of G.S.buildings.values()) if (b.type === 'doca' && b.built && G.Village.facOfSet(b.set) === fid) out.push(b); return out; };
  Nv.dockInfo = function (b) {
    if (b._dock && b._dockV === G.S.day) return b._dock;
    let best = [1, 0], bw = -1;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      let n = 0;
      for (let k = 0; k < b.w; k++) { const x = dx > 0 ? b.x + b.w : dx < 0 ? b.x - 1 : b.x + k, y = dy > 0 ? b.y + b.h : dy < 0 ? b.y - 1 : b.y + k; if (W.inb(x, y) && water(W.idx(x, y))) n++; }
      if (n > bw) { bw = n; best = [dx, dy]; }
    }
    b.wd = best;
    const cx = b.x + b.w / 2, cy = b.y + b.h / 2;
    let moor = null;
    for (let r = 2.2; r < 5 && !moor; r += 0.4) { const x = cx + best[0] * r, y = cy + best[1] * r; if (W.inb(x, y) && water(W.idx(x, y))) moor = [Math.floor(x) + 0.5, Math.floor(y) + 0.5]; }
    if (!moor) moor = nearestWater(cx, cy, 5);
    const quay = moor ? (W.nearestLand(moor[0], moor[1], 4) || G.Vg.door(b)) : G.Vg.door(b);
    b._dock = { moor, quay }; b._dockV = G.S.day;
    return b._dock;
  };
  Nv.canSail = function (fac) { return G.Civ.has(fac.id, 'navegacao') && Nv.docksOf(fac.id).some(d => { const i = Nv.dockInfo(d); return i.moor && Nv.openSea(i.moor[0], i.moor[1]); }); };
  function homeDock(fac, near) {
    let best = null, bd = 1e9;
    for (const d of Nv.docksOf(fac.id)) { const i = Nv.dockInfo(d); if (!i.moor) continue; const dd = near ? G.dist(d.x, d.y, near.cx, near.cy) : 0; if (dd < bd) { bd = dd; best = d; } }
    return best;
  }
  // a beach near a settlement, reachable from the given sea region
  Nv.landing = function (set, seaComp) {
    comps(); const S = G.S; let best = null, bd = 1e9;
    const cx = Math.floor(set.cx), cy = Math.floor(set.cy);
    for (let dy = -20; dy <= 20; dy++) for (let dx = -20; dx <= 20; dx++) {
      const x = cx + dx, y = cy + dy; if (!W.inb(x, y)) continue; const i = y * N + x;
      if (S.type[i] < T.SAND || !W.walkable(i) || S.type[i] === T.RIVER) continue;
      let wt = null;
      for (const [ax, ay] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = x + ax, ny = y + ay; if (W.inb(nx, ny) && water(ny * N + nx) && (seaComp === undefined || comp[ny * N + nx] === seaComp)) { wt = [nx + 0.5, ny + 0.5]; break; } }
      if (!wt) continue;
      const d = Math.hypot(dx, dy); if (d < bd) { bd = d; best = { land: [x + 0.5, y + 0.5], water: wt }; }
    }
    return best;
  };

  // ------------------------------ ships ------------------------------
  function spawn(kind, fac, dock, o) {
    const d = Nv.dockInfo(dock); if (!d.moor) return null;
    const def = Nv.SHIP[kind];
    if (fac.stock.wood < def.cost + (kind === 'pesca' ? 0 : 6)) return null;
    fac.stock.wood -= def.cost;
    const s = Object.assign({ id: G.S.nextId++, kind, fac: fac.id, civ: fac.civ || null, dock: dock.id, x: d.moor[0], y: d.moor[1], path: null, pi: 0, st: 'idle', t: 0, hp: def.hp, maxHp: def.hp, face: 1, crew: [], hands: null, cd: 0, born: G.S.day, sail: 100, mast: 1, flood: 0 }, o || {});
    // a ship is built before it sails: the hull goes up on the slip, plank by plank
    if (o && o.build && def.build && G.Fishers) { s.st = 'build'; s.prog = 0; s.need = def.build; }
    Nv.baptize(s);
    G.S.ships.push(s);
    return s;
  }
  Nv.shipsOf = (fid, kind) => G.S.ships.filter(s => s.fac === fid && (!kind || s.kind === kind));
  Nv.spawn = spawn;
  function sailTo(s, x, y) { const p = Nv.seaPath(s.x, s.y, x, y); if (!p) return false; s.path = p; s.pi = 0; return true; }
  function moveShip(s, dt) {
    s.moving = false;
    if (!s.path || s.pi >= s.path.length) return true;
    const p = s.path[s.pi]; const dx = p[0] - s.x, dy = p[1] - s.y; const d = Math.hypot(dx, dy);
    const sp = Nv.SHIP[s.kind].sp * G.Civ.t(s.fac, 'naval') * (G.S.weather.storm > 0 ? 0.7 : 1) * (s.hp < s.maxHp * 0.4 ? 0.7 : 1) * (s.wind || 1) * Nv.spMul(s) * dt;
    if (d <= sp) { s.x = p[0]; s.y = p[1]; s.pi++; } else { s.x += dx / d * sp; s.y += dy / d * sp; }
    if (Math.abs(dx - dy) > 0.02) G.faceTo(s, dx, dy);
    s.moving = true;
    if (G.VR() < dt * 2.2) G.FX && G.FX.spawn({ x: s.x - dx / (d || 1) * 0.5, y: s.y - dy / (d || 1) * 0.5, h: G.SEA, z: 0, vz: 0, life: 1.4, s0: 1.5, s1: 4, c: 'rgba(255,255,255,0.45)', k: 2 });
    return s.pi >= s.path.length;
  }
  function home(s) { const d = G.S.buildings.get(s.dock); return d && d.type === 'doca' ? Nv.dockInfo(d) : null; }
  // what slows a ship: a torn sail, a broken mast, water in the hold, too few hands at the oars
  Nv.spMul = function (s) {
    let m = 1;
    if (s.mast === 0) m *= 0.45; else if (s.sail !== undefined) m *= 0.55 + 0.45 * G.clamp(s.sail, 0, 100) / 100;
    if (s.flood > 0) m *= 1 - Math.min(0.5, s.flood / 200);
    const need = Nv.SHIP[s.kind] && Nv.SHIP[s.kind].crew; if (need && s.crew && s.kind !== 'jangada' && !s.ghost) { const n = s._nAb !== undefined ? s._nAb : need; if (n < need) m *= 0.45 + 0.55 * n / need; }
    return m;
  };
  // home: whatever the crew saw becomes the people's
  Nv.arrived = function (s) { if (G.Know && (s.news || s.cells)) { const out = G.Know.bring(s, s.fac, { via: s.kind }); G.Expe && G.Expe.newsHome(s, out); } };
  function removeShip(s) {
    const S = G.S; const k = S.ships.indexOf(s); if (k >= 0) S.ships.splice(k, 1);
    // nobody is left floating: whoever is still aboard steps ashore
    for (const v of Nv.aboardOf(s)) Nv.unboard(v, W.nearestLand(s.x, s.y, 8));
  }
  // who of those aboard fights: the grown (one not grown — the children of a colony, a young hand of a save from before the rule — is
  // aboard, and never of the crew that fights: D-2140)
  Nv.bracosOf = s => Nv.aboardOf(s).filter(G.Vg.grown);
  // (a small boat with nobody grown in it — two young hands at their nets — is nobody's enemy: no warship goes after it)
  Nv.deixa = s => { if (!Nv.small(s)) return false; const ab = Nv.aboardOf(s); return ab.length > 0 && !ab.some(G.Vg.grown); };
  // a ship taken with someone not grown aboard is nobody's warship: out of every line, straight to its port, whoever sails it, and there
  // all step ashore — the young free, guests of that town (D-2140)
  Nv.aoPorto = function (s) { s.fleet = 0; s.grapple = 0; s.target = 0; s.prize = 0; s.post = null; s.army = 0; s.exp = 0; s.path = null; s.st = 'porto'; s.t = 0; };
  // (the town of the port they are bound for takes them in: a free guest of it — G.War.acolhe —, and from there the town's day sends the
  // child back to a parent within reach, or gives it to who raises it — G.Tutela)
  Nv.recebe = function (vs, s, from) { const d = G.S.buildings.get(s.dock); const set = (d && G.S.settlements.get(d.set)) || G.Fac.capitalOf(s.fac); for (const v of vs) G.War.acolhe(v, set, from); return set; };
  function runPorto(s, dt) {
    const h = home(s);
    if (!h || !h.moor) { Nv.clearCrew(s); s.st = 'idle'; s.t = 0; return; }
    if ((!s.path || s.pi >= s.path.length) && G.dist(s.x, s.y, h.moor[0], h.moor[1]) > 1.2 && !sailTo(s, h.moor[0], h.moor[1])) { Nv.clearCrew(s, W.nearestLand(s.x, s.y, 60)); s.st = 'idle'; s.t = 0; return; } // (no water leads there: the nearest beach)
    const at = moveShip(s, dt); for (const v of Nv.aboardOf(s)) { v.x = s.x; v.y = s.y; }
    if (at) { Nv.arrived(s); Nv.clearCrew(s, h.quay); s.st = 'idle'; s.t = 0; }
  }
  // the crew list starts over: whoever is still aboard steps ashore first (on the quay of the ship's port, or the nearest land)
  Nv.clearCrew = function (s, at) {
    const S = G.S; const h = home(s); const q = at || (h && h.quay) || null;
    for (const v of Nv.aboardOf(s)) Nv.unboard(v, q ? (W.randomNear(q[0], q[1], 1.2) || q) : W.nearestLand(s.x, s.y, 8));
    s.crew = [];
  };
  // (and the list and the people agree: someone aboard is always on the list of the ship they are on)
  Nv.repairs = 0;
  function reconcileCrews() {
    const S = G.S; let byId = null;
    for (const s of S.ships) if (s.crew && s.crew.length) { const k = s.crew.filter(id => { const v = S.villagers.get(id); return v && (!v.aboard || v.aboard === s.id); }); if (k.length !== s.crew.length) s.crew = k; }
    for (const v of S.villagers.values()) {
      if (!v.aboard) continue;
      if (!byId) { byId = new Map(); for (const s of S.ships) byId.set(s.id, s); }
      const s = byId.get(v.aboard);
      if (!s) { Nv.unboard(v); const p = W.nearestLand(v.x, v.y, 8); if (p) { v.x = p[0]; v.y = p[1]; } Nv.repairs++; continue; }
      if (!s.crew) s.crew = [];
      if (!s.crew.includes(v.id)) { s.crew.push(v.id); Nv.repairs++; }
    }
  }
  function reconcileOwners() {
    const S = G.S;
    for (const s of [...S.ships]) {
      if (s.exp || s.fleet || s.army || s.ghost || (s.st !== 'build' && Nv.atSea(s))) continue;
      const d = S.buildings.get(s.dock); const set = d && S.settlements.get(d.set); const owner = set && G.Fac.get(set.fac);
      if (owner && owner.alive) { if (owner.id !== s.fac) { s.fac = owner.id; s.civ = owner.civ; s.crew = Nv.aboardOf(s).map(v => v.id); } continue; }
      const f = G.Fac.get(s.fac); if (!(f && f.alive)) removeShip(s);
    }
  }
  // (the people that ends takes its ships with it at once, as it takes its armies, fleets and voyages — the ships' own pass, run
  // at the hour of the end, not at its next look: a warship of the República de Texcoco, ended on the last day of the mundial
  // of the generation 25, lay at its quay of a people gone and sailed out on patrol before the next look gave it to the town's
  // new people, L-808. At sea, each keeps its own way: it is given at its quay; an empty hull adrift is the sea's)
  Nv.onExtinct = () => reconcileOwners();
  // (who dies leaves the ships' rosters at the hour: Izel, a hunter called to a warship of the metropole of the generation 25 as a
  // hand, was killed by an arrow on the way to the quay and stayed on the roster until the next look — the year's save kept a dead
  // hand on it, L-810)
  Nv.onGone = function (v) { for (const s of G.S.ships) if (s.crew && s.crew.includes(v.id)) s.crew = s.crew.filter(id => id !== v.id); };
  // (no people's weapon sends to the bottom a hull with someone not grown in it: beaten, the ship strikes its colours before it goes down,
  // and who beat it takes it as it is — D-2143. The storm, the reef, the fire and the god are of the world)
  function rende(o, s) { if (!G.Fleets || Nv.aboardOf(o).every(v => G.Vg.grown(v))) return false; o.hp = Math.max(o.hp, o.maxHp * 0.3); o.flood = 0; G.Fleets.capture(s, o, true); return true; }
  Nv.sink = function (s, by, why) {
    const S = G.S; const f = G.Fac.get(s.fac);
    if (s.sunk || (by && !why && rende(s, by))) return; s.sunk = true;
    const nm = Nv.title(s); const ppl = Nv.aboardOf(s);
    const land = W.nearestLand(s.x, s.y, 26); const dl = land ? G.dist(land[0], land[1], s.x, s.y) : 99;
    let drowned = 0, swam = 0; const swimmers = [];
    for (const v of ppl) {
      Nv.unboard(v, null, true);
      // the sea takes most; the strong, the lucky and the ones near a shore swim for it
      const p = (why === 'god' ? 0.05 : why === 'storm' ? 0.3 : why === 'fire' ? 0.45 : why === 'reef' ? 0.6 : 0.5) * (dl < 6 ? 1.6 : dl < 14 ? 1 : dl < 22 ? 0.45 : 0.06) * G.clamp(v.hp / 90, 0.2, 1.1) * (v.age < 12 || v.age > 60 ? 0.45 : 1) * ((v.traits || []).includes('Resistente') ? 1.3 : 1) * (v.role === 'pescador' ? 1.25 : 1);
      if (G.R() < p) {
        v.x = s.x + G.rr(-0.6, 0.6); v.y = s.y + G.rr(-0.6, 0.6); v.task = null; v.path = null;
        G.Vg.setTask(v, { type: 'swim', pri: 6 }); v.energy = Math.max(v.energy, 55);
        G.Know && G.Know.share(s, v);
        v.wrecked = { ship: s.id, name: nm, d: S.day, fac: s.fac, exp: s.exp || 0, x: s.x, y: s.y };
        swimmers.push(v); swam++;
      } else { G.Village.kill(v, 'drown', why === 'god'); drowned++; }
    }
    const lost = drowned + (s.lostAtSea || 0);
    const wk = Nv.addWreck(s, why, by, lost, swam);
    const quiet = Nv.small(s) && !lost && !swam && !s.exp && G.R() < 0.6;
    if (!quiet) log(`${G.cap(nm)}${f ? ' de ' + f.name : ''} ${Nv.small(s) ? 'virou' : 'afundou'}${by ? ', atacad' + (Nv.fem(s) ? 'a' : 'o') + ' por ' + (G.Fac.get(by.fac) || {}).name : why === 'storm' ? ' na tempestade' : why === 'fire' ? ' em chamas' : why === 'god' ? ' pela fúria do mar' : why === 'reef' ? ' num recife' : why === 'flood' ? ', com o casco aberto' : ''}${lost ? ` — ${lost} ${lost > 1 ? 'afogados' : 'afogado'}` : ''}${swam ? `${lost ? ', ' : ' — '}${swam} ${swam > 1 ? 'nadam' : 'nada'} para a vida` : ''}.`, 'naval', s.x, s.y);
    G.FX && G.FX.splash(s.x, s.y, 1.4);
    for (let k = 0; k < 8; k++) G.FX && G.FX.spawn({ x: s.x + G.vrr(-0.5, 0.5), y: s.y + G.vrr(-0.5, 0.5), h: G.SEA, z: G.vrr(2, 8), vz: G.vrr(10, 30), vx: G.vrr(-0.6, 0.6), vy: G.vrr(-0.6, 0.6), g: 60, life: G.vrr(1, 2), s0: 1.6, s1: 1, c: '#6e4a2c', k: 0 });
    G.Audio && G.Audio.at(s.x, s.y, 'collapse', true);
    if (by) { const bf = G.Fac.get(by.fac); if (bf) bf.st.kills += drowned; }
    G.Stories && G.Stories.signal('shipSunk', { ship: s.id, name: nm, fac: s.fac, by: by ? by.fac : 0, why, lost, swam, ids: swimmers.map(v => v.id), exp: s.exp || 0, fleet: s.fleet || 0, x: s.x, y: s.y, wreck: wk ? wk.id : 0 });
    G.Expe && G.Expe.onSink(s, why, by, lost, swimmers);
    G.Fleets && G.Fleets.onSink(s, by, lost, swimmers);
    removeShip(s);
  };
  // ------------------------------ wrecks ------------------------------
  // what is left of a ship stays: a landmark, timber, a story, a rumour on the next beach
  Nv.addWreck = function (s, why, by, lost, swam) {
    const S = G.S; const L = S.wrecks || (S.wrecks = []);
    const i = W.idx(s.x, s.y); const shallow = W.inb(s.x, s.y) && S.type[i] === T.SEA;
    const wk = { id: S.nextId++, x: +s.x.toFixed(2), y: +s.y.toFixed(2), kind: s.kind, civ: s.civ, fac: s.fac, name: s.name || '', title: Nv.title(s), d: S.day, why: why || '', by: by ? by.fac : 0, lost: lost || 0, saved: swam || 0, exp: s.exp || 0, shallow, wood: Math.round((Nv.SHIP[s.kind] ? Nv.SHIP[s.kind].cost : 10) * 0.5), face: s.face || 1, found: {} };
    if (s.kind === 'jangada' || (Nv.small(s) && !lost && G.R() < 0.5)) return null;
    L.push(wk); if (L.length > 70) L.splice(0, L.length - 70);
    // timber and a painted plank drift to some beach: the people there wonder whose it was
    if (G.Know && !Nv.small(s) && G.R() < 0.7) {
      const wa = S.weather.windA || 0; const tx = s.x + Math.cos(wa) * G.rr(8, 22), ty = s.y + Math.sin(wa) * G.rr(8, 22);
      let best = null, bd = 30 * 30;
      for (const set of S.settlements.values()) { if (set.fac === s.fac || !G.City || !G.City.coastal(set)) continue; const d = G.dist2(set.cx, set.cy, tx, ty); if (d < bd) { bd = d; best = set; } }
      if (best) {
        const f = G.Fac.get(s.fac); const known = f && G.Fac.rel(best.fac, f.id) && G.Fac.rel(best.fac, f.id).met;
        const sail = G.Know.SAIL[s.civ] || 'de vela clara';
        G.Know.rumor({ kind: known ? 'naufragio' : 'povo', fac: s.fac, x: s.x, y: s.y, key: null, conf: known ? 0.8 : 0.45, claim: known ? `${Nv.title(s)}, de ${f.name}, se perdeu no mar` : `um povo que faz barcos ${sail.replace(/^(de|uma) /, m => m)} vive além do mar`, origin: { what: 'destroços', set: best.id, fac: best.fac, wreck: wk.id }, first: best.fac, text: known ? `Destroços pintados com as cores de ${f.name} deram na praia de ${best.name}: tábuas, um remo, ${G.pick(['um cesto de vime', 'um pedaço de vela', 'uma ânfora rachada', 'um escudo de madeira'])}.` : `Na praia de ${best.name}, a maré trouxe tábuas de um barco que ninguém de lá sabe fazer — ${G.pick(['madeira pintada com olhos', 'pregos de um metal estranho', 'um pedaço de vela listrada', 'uma figura de proa entalhada'])}. Quem fez isso vive em algum lugar do mar.`, lx: best.cx, ly: best.cy });
      }
    }
    return wk;
  };
  Nv.wreckById = id => (G.S.wrecks || []).find(w => w.id === id) || null;
  // the ship's own name, given at the launch
  const NAMES = {
    nordico: ['Serpente do Mar', 'Corvo das Ondas', 'Lobo Cinzento', 'Garra de Gelo', 'Filha de Ran', 'Asa de Tempestade', 'Dragão Vermelho', 'Javali do Fiorde'],
    grego: ['Nike', 'Thalassa', 'Galateia', 'Pégaso', 'Estrela da Manhã', 'Coruja de Prata', 'Tritão', 'Anfitrite'],
    romano: ['Fortuna', 'Concórdia', 'Vitória', 'Águia de Ouro', 'Netuno', 'Aurora', 'Lua Crescente', 'Loba'],
    egipcio: ['Olho de Hórus', 'Barca do Sol', 'Flor de Lótus', 'Íbis', 'Escaravelho Dourado', 'Filha do Nilo'],
    asteca: ['Serpente Emplumada', 'Jaguar das Águas', 'Flor de Jade', 'Colibri', 'Espelho Fumegante', 'Águia do Lago'],
    classico: ['Aurora', 'Gaivota', 'Estrela do Mar', 'Vento Bom', 'Esperança', 'Andorinha', 'Filha do Vento', 'Três Irmãs'],
  };
  const SMALL_NAMES = ['Gaivota', 'Sardinha', 'Três Irmãos', 'Boa Sorte', 'Maré Alta', 'Mãe das Águas', 'Cardume', 'Andorinha', 'Peixe-Voador', 'Estrelinha', 'Concha', 'Vento Leste'];
  Nv.baptize = function (s, nm) {
    if (s.name) return s.name; const S = G.S; const taken = new Set(S.ships.filter(o => o !== s && o.fac === s.fac).map(o => o.name));
    const L = nm ? [nm] : Nv.small(s) ? SMALL_NAMES : (NAMES[s.civ] || NAMES.classico).concat(NAMES.classico);
    let n = L.find(x => !taken.has(x) && G.R() < 0.45) || L.find(x => !taken.has(x)) || L[0];
    if (taken.has(n)) { let k = 2; while (taken.has(n + ' ' + ['II', 'III', 'IV', 'V', 'VI'][k - 2]) && k < 6) k++; n = n + ' ' + ['II', 'III', 'IV', 'V', 'VI'][k - 2]; }
    s.name = n; return n;
  };
  const NOUN = { canoa: 'canoa', jangada: 'jangada', pesca: 'barco', explorador: 'navio' };
  Nv.noun = function (s) {
    const c = G.CIVS[s.civ];
    if (NOUN[s.kind] && !(s.kind === 'explorador' && c && s.civ === 'nordico')) return s.kind === 'pesca' && s.civ === 'asteca' ? 'canoa' : NOUN[s.kind];
    if (s.kind === 'mercante') return c ? c.units.trader.toLowerCase() : 'navio mercante';
    if (s.kind === 'explorador') return 'knarr';
    return c ? c.units.ship.toLowerCase() : 'navio';
  };
  Nv.fem = s => G.gen(Nv.noun(s)) === 'a';
  // "a trirreme Nike", "o barco Gaivota"
  Nv.title = function (s) { const n = Nv.noun(s); return (G.gen(n) === 'a' ? 'a ' : 'o ') + n + (s.name ? ' ' + s.name : ''); };
  function shipName(s) {
    const c = G.CIVS[s.civ];
    if (s.kind === 'pesca') return 'um barco de pesca';
    if (s.kind === 'explorador') return 'um barco explorador';
    if (s.kind === 'mercante') return c ? (G.gen(c.units.trader) === 'a' ? 'uma ' : 'um ') + c.units.trader.toLowerCase() : 'um navio mercante';
    return c ? (G.gen(c.units.ship) === 'a' ? 'uma ' : 'um ') + c.units.ship.toLowerCase() : 'um navio de guerra';
  }
  Nv.shipName = shipName;
  Nv.aboard = id => G.S.ships.find(s => s.id === id);
  // away on a voyage: aboard a ship that is not a boat of the shore, or of the crew of an expedition — from the day it is
  // made ready on the quay to the day it ends (the post of a workplace is not held from there: another covers it — L-683)
  Nv.away = v => { if (G.Expe && G.Expe.memberOf(v.id)) return true; if (!v.aboard) return false; const s = Nv.aboard(v.aboard); return !!(s && !Nv.small(s)); };

  // ------------------------------ fishing ------------------------------
  function fishingSpot(s) {
    const S = G.S; comps(); const c = comp[W.idx(s.x, s.y)];
    let best = null, bd = 1e9;
    for (const f of S.fish) { if (comp[W.idx(f.x, f.y)] !== c) continue; const d = G.dist(s.x, s.y, f.x, f.y); if (d < 18 && d < bd) { bd = d; best = [f.x, f.y, f]; } }
    if (best) return best;
    for (let k = 0; k < 14; k++) {
      const a = G.R() * TAU, r = G.rr(3, 9); const x = s.x + Math.cos(a) * r, y = s.y + Math.sin(a) * r;
      if (!W.inb(x, y)) continue; const i = W.idx(x, y); if (!water(i) || comp[i] !== c) continue;
      let coast = false; for (let dy = -1; dy <= 1 && !coast; dy++) for (let dx = -1; dx <= 1; dx++) { const nx = Math.floor(x) + dx, ny = Math.floor(y) + dy; if (W.inb(nx, ny) && !water(ny * N + nx)) { coast = true; break; } }
      if (!coast) return [Math.floor(x) + 0.5, Math.floor(y) + 0.5, null];
    }
    return null;
  }
  function runFishing(s, dt) {
    const S = G.S; const h = home(s); if (!h) return removeShip(s);
    s.t += dt;
    if (s.st !== 'back' && s.st !== 'idle' && threat(s, 6)) { if (sailTo(s, h.moor[0], h.moor[1])) s.st = 'back'; }
    switch (s.st) {
      case 'idle': if (s.t > 5 && !G.isNight() && !Nv.blockaded(G.S.buildings.get(s.dock))) { const sp = fishingSpot(s); if (sp && sailTo(s, sp[0], sp[1])) { s.st = 'out'; s.shoal = sp[2] ? sp[2].id : 0; } s.t = 0; } break;
      case 'out': if (moveShip(s, dt)) { s.st = 'fish'; s.t = 0; s.dur = G.rr(16, 26); } break;
      case 'fish': {
        if (G.VR() < dt * 0.4) G.FX && G.FX.splash(s.x + G.vrr(-0.4, 0.4), s.y + G.vrr(-0.4, 0.4), 0.3);
        if (s.t > s.dur) {
          const sh = S.fish.find(f => f.id === s.shoal && G.dist(f.x, f.y, s.x, s.y) < 3);
          let n = G.rr(4, 8) * G.Civ.t(s.fac, 'fish') * (sh ? 1.8 : 1);
          if (sh) { sh.n -= n; if (sh.n <= 0) S.fish.splice(S.fish.indexOf(sh), 1); }
          s.cargo = Math.round(n); s.catchKind = G.Waters ? G.Waters.fishAt(s.x, s.y, true) : null;
          if (sailTo(s, h.moor[0], h.moor[1])) s.st = 'back'; else removeShip(s);
        }
        break;
      }
      case 'back': if (moveShip(s, dt)) { if (s.cargo) { if (G.Waters) G.Waters.landBoat(s); else G.Village.addStock('food', s.cargo, s.fac, 'peixe'); G.FX && G.FX.floater(s.x, s.y, '+' + s.cargo, '#b8e070', 1.4); s.cargo = 0; } s.st = 'idle'; s.t = 0; if (s.hp < s.maxHp) s.hp = Math.min(s.maxHp, s.hp + 20); } break;
    }
  }
  function updateShoals(dt) {
    const S = G.S;
    for (const f of S.fish) f.t = (f.t || 0) + dt;
    S.fish = S.fish.filter(f => f.n > 0 && f.t < G.DAY_LEN * 6);
    if (S.fish.length >= Math.round(N / 14)) return;
    for (let k = 0; k < 20; k++) {
      const x = G.ri(3, N - 4), y = G.ri(3, N - 4); const i = y * N + x; if (!water(i)) continue;
      let land = 0, near = false;
      for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) { const nx = x + dx, ny = y + dy; if (!W.inb(nx, ny) || water(ny * N + nx)) continue; land++; if (Math.abs(dx) <= 1 && Math.abs(dy) <= 1) near = true; }
      if (!land || near) continue;
      Nv.addShoal(x + 0.5, y + 0.5, G.rr(30, 50));
      return;
    }
  }
  Nv.addShoal = function (x, y, n) { const s = { id: G.S.nextId++, x, y, n, t: 0 }; G.S.fish.push(s); return s; };

  // ------------------------------ threats & combat ------------------------------
  function enemiesNear(s, r) {
    const out = [];
    for (const o of G.S.ships) if (o !== s && o.fac !== s.fac && G.Fac.atWar(s.fac, o.fac) && G.dist2(s.x, s.y, o.x, o.y) < r * r && !Nv.deixa(o)) out.push(o);
    return out;
  }
  function threat(s, r) { for (const o of enemiesNear(s, r)) if (o.kind === 'guerra') return o; return null; }
  function fire(s, o) {
    const def = Nv.SHIP[s.kind];
    let dmg = (def.dmg || 4) * G.rr(0.7, 1.3) * Math.min(1.4, G.Civ.t(s.fac, 'naval')) * (G.Origem.forged(s.fac, 'bronze') ? 1.1 : 1) * (G.Origem.forged(s.fac, 'ferro') ? 1.1 : 1); // (the art and the metal had: 20h)
    if (G.R() < 0.3) dmg *= 0; // miss
    o.hp -= dmg; o.hurt = 0.3;
    // arrows / fire arrows arc across the water
    G.FX && G.FX.spawn({ x: s.x, y: s.y, h: G.SEA, z: 6, vz: 30, vx: (o.x - s.x) * 1.1, vy: (o.y - s.y) * 1.1, g: 60, life: 0.9, s0: 1.2, s1: 1.2, c: '#ffcf6a', k: 4, layer: 1 });
    if (dmg > 0 && G.VR() < 0.3) G.FX && G.FX.spawn({ x: o.x, y: o.y, h: G.SEA, z: 5, vz: 12, life: 1.2, s0: 2, s1: 6, c: 'rgba(80,70,65,0.5)', k: 2 });
    if (!s.announced && G.R() < 0.3) { s.announced = true; const a = G.Fac.get(s.fac), b = G.Fac.get(o.fac); if (a && b && (!G.S._navalLog || G.S.day - G.S._navalLog > 2)) { G.S._navalLog = G.S.day; log(`Batalha naval: navios de ${a.name} e ${b.name} trocam flechas no mar.`, 'naval', o.x, o.y); } }
    if (o.hp <= 0) Nv.sink(o, s);
  }
  function runWarship(s, dt) {
    const S = G.S; const h = home(s); if (!h) return removeShip(s);
    s.t += dt; s.cd -= dt;
    if (s.st === 'repair') { if (moveShip(s, dt)) { if (!s._home) { s._home = 1; Nv.arrived(s); } s.hp = Math.min(s.maxHp, s.hp + dt * 4); s.sail = Math.min(100, (s.sail || 0) + dt * 5); if (s.hp >= s.maxHp * 0.95) { s.mast = 1; s.flood = 0; } if (s.hp >= s.maxHp) { s.st = 'idle'; s.t = 0; s._home = 0; } } return; }
    if (s.hp < s.maxHp * 0.35) { if (sailTo(s, h.moor[0], h.moor[1])) { s.st = 'repair'; return; } }
    // hunt the nearest enemy ship; transports first
    s.scan = (s.scan || 0) - dt;
    if (s.scan <= 0) {
      s.scan = 0.6;
      const es = enemiesNear(s, 13);
      es.sort((a, b) => (a.kind === 'transporte' ? -5 : 0) + G.dist(s.x, s.y, a.x, a.y) - ((b.kind === 'transporte' ? -5 : 0) + G.dist(s.x, s.y, b.x, b.y)));
      s.target = es.length ? es[0].id : 0;
    }
    const tg = s.target && S.ships.find(o => o.id === s.target);
    if (tg) {
      const d = G.dist(s.x, s.y, tg.x, tg.y);
      s.ramCd = (s.ramCd || 0) - dt;
      const hull = HULL[s.civ] || HULL.classico;
      // the bronze ram: row hard, straight at the enemy's side
      if (hull.ram && d < 3.2 && s.ramCd <= 0 && tg.kind !== 'pesca') {
        const sp = Nv.SHIP[s.kind].sp * 1.6 * dt; const k = Math.min(1, sp / Math.max(0.01, d));
        const nx = s.x + (tg.x - s.x) * k, ny = s.y + (tg.y - s.y) * k;
        if (W.inb(nx, ny) && water(W.idx(nx, ny))) { s.x = nx; s.y = ny; s.moving = true; s.path = null; }
        G.faceTo(s, tg.x - s.x, tg.y - s.y);
        if (d < 0.95) { s.ramCd = 7; ram(s, tg); }
        s.st = 'hunt'; return;
      }
      // boarding: hooks and the corvus bridge, and the enemy ship changes hands
      if (d < 1.3 && tg.hp < tg.maxHp * 0.45 && BOARD[s.civ] && tg.kind !== 'pesca' && s.cd <= 0) { s.cd = 2; if (board2(s, tg)) { s.target = 0; return; } }
      if (d > 2.4) { if (!s.path || s.pi >= s.path.length || (s.rt = (s.rt || 0) - dt) <= 0) { s.rt = 1.5; const w = nearestWater(tg.x, tg.y, 1) || [tg.x, tg.y]; sailTo(s, w[0], w[1]); } moveShip(s, dt); }
      else { s.moving = false; G.faceTo(s, tg.x - s.x, tg.y - s.y); if (s.cd <= 0) { s.cd = 1.3; fire(s, tg); } }
      s.st = 'hunt'; return;
    }
    if (s.st === 'hunt') { s.st = s.post ? 'blockade' : 'idle'; s.t = 0; s.path = null; }
    if (s.st === 'blockade') {
      const f = G.Fac.get(s.fac); if (!f || !f.fleet || !f.fleet.blockade || !s.post) { s.post = null; s.st = 'idle'; return; }
      if (!s.path || s.pi >= s.path.length) { if (G.dist(s.x, s.y, s.post[0], s.post[1]) > 1) sailTo(s, s.post[0], s.post[1]); }
      moveShip(s, dt); return;
    }
    // escort the people's own transports, otherwise patrol the home waters
    if (s.st === 'idle' && s.t > 3) {
      const tr = S.ships.find(o => o.fac === s.fac && o.kind === 'transporte' && (o.st === 'sail' || o.st === 'wait'));
      let p = null;
      if (tr) p = nearestWater(tr.x + G.rr(-1.5, 1.5), tr.y + G.rr(-1.5, 1.5), 2);
      else for (let k = 0; k < 8 && !p; k++) { const a = G.R() * TAU, r = G.rr(3, 11); const q = [h.moor[0] + Math.cos(a) * r, h.moor[1] + Math.sin(a) * r]; if (W.inb(q[0], q[1]) && water(W.idx(q[0], q[1]))) p = q; }
      if (p && sailTo(s, p[0], p[1])) s.st = 'patrol';
      s.t = 0;
    } else if (s.st === 'patrol') { if (moveShip(s, dt)) { s.st = 'idle'; s.t = 0; } }
  }

  // ------------------------------ naval tactics ------------------------------
  const BOARD = { romano: 'o corvo, a ponte de abordagem', nordico: 'ganchos e machados', grego: 'fuzileiros', egipcio: 'ganchos', asteca: null, classico: 'ganchos' };
  function ram(s, o) {
    const S = G.S;
    const dmg = G.rr(34, 52) * (G.Origem.forged(s.fac, 'bronze') ? 1.15 : 1); // (the ram of a metal had: 20h)
    o.hp -= dmg; o.hurt = 0.5; s.hp -= dmg * 0.15;
    for (let k = 0; k < 10; k++) G.FX && G.FX.spawn({ x: o.x + G.vrr(-0.4, 0.4), y: o.y + G.vrr(-0.4, 0.4), h: G.SEA, z: G.vrr(2, 5), vz: G.vrr(15, 35), vx: G.vrr(-0.6, 0.6), vy: G.vrr(-0.6, 0.6), g: 60, life: G.vrr(0.8, 1.4), s0: 1.2, s1: 0.8, c: '#6e4a2c', k: 0 });
    G.FX && G.FX.splash(o.x, o.y, 1); G.Audio && G.Audio.at(o.x, o.y, 'collapse');
    const a = G.Fac.get(s.fac), b = G.Fac.get(o.fac);
    if (a && b && (!a._ramLog || S.day - a._ramLog > 1)) { a._ramLog = S.day; log(`${G.cap(shipName(s))} de ${a.name} abalroou ${shipName(o)} de ${b.name} com o esporão de bronze!`, 'naval', o.x, o.y); }
    if (o.hp <= 0) Nv.sink(o, s);
  }
  function board2(s, o) {
    const S = G.S; const a = G.Fac.get(s.fac), b = G.Fac.get(o.fac); if (!a || !b) return false;
    // the side with more fighting spirit takes the deck
    const win = G.R() < 0.55 + (G.Civ.t(s.fac, 'war') - G.Civ.t(o.fac, 'war')) * 0.4 + (s.civ === 'romano' ? 0.1 : 0) + (s.civ === 'nordico' ? 0.08 : 0);
    if (!win) { s.hp -= 18; o.hp -= 8; return false; }
    // (who is not grown — a young hand, the children of a family on the way — is nobody's to strike: they stay aboard, free, and the ship
    // goes straight to its new port with some of the winners at the oars, D-2140)
    const jovens = []; for (const v of Nv.aboardOf(o)) { if (!G.Vg.grown(v)) { jovens.push(v); continue; } Nv.unboard(v, null, true); G.Village.kill(v, 'war', false); }
    o.crew = jovens.map(v => v.id); o.fac = s.fac; o.civ = s.civ; o.dock = s.dock; o.st = 'idle'; o.path = null; o.target = 0; o.hp = Math.max(o.hp, o.maxHp * 0.3); o.burn = 0;
    if (o.kind === 'transporte') o.kind = 'guerra';
    if (jovens.length) { Nv.recebe(jovens, o, b.id); const ours = Nv.bracosOf(s); if (ours.length > 1) for (const v of ours.slice(0, Math.max(1, Math.floor(ours.length / 3)))) Nv.board(v, o); Nv.aoPorto(o); }
    a.st.prizes = (a.st.prizes || 0) + 1;
    log(`Abordagem! Com ${BOARD[s.civ]}, marinheiros de ${a.name} tomaram ${shipName(o)} de ${b.name}.`, 'naval', o.x, o.y);
    return true;
  }
  // the admiral and the fleet: gathered when a war is fought at sea
  const ADM = { grego: 'navarco', romano: 'prefeito da frota', egipcio: 'comandante da frota do rei', asteca: 'senhor das canoas', nordico: 'jarl do mar', classico: 'almirante' };
  function fleetCouncil() {
    const S = G.S;
    for (const f of G.Fac.all()) {
      const war = Nv.shipsOf(f.id, 'guerra').filter(s => s.st !== 'porto'); const enemies = G.Fac.enemiesOf(f.id);
      if (war.length < 2 || !enemies.length) { f.fleet = null; continue; }
      if (!f.fleet) {
        const cand = [...S.villagers.values()].filter(v => G.Fac.idOfV(v) === f.id && !v.captive && v.age >= 25 && v.age < 60).sort((a, b) => (b.kills || 0) + b.courage - (a.kills || 0) - a.courage)[0];
        f.fleet = { adm: cand ? cand.name : null, since: S.day, tactic: null };
        if (cand) log(`${f.name} reúne uma frota de ${war.length} navios de guerra sob o ${ADM[f.civ || 'classico']} ${cand.name}.`, 'naval', war[0].x, war[0].y);
      }
      // the plan at sea: blockade their ports when our ships outnumber theirs, fire ships when they outnumber ours
      const their = enemies.reduce((n, e) => n + Nv.shipsOf(e.id, 'guerra').length, 0);
      const fl = f.fleet;
      if ((war.length > their || (war.length === their && G.Politics.leaderPe(f).agg > 0.35)) && !fl.blockade) {
        const en = enemies.find(e => Nv.docksOf(e.id).length);
        const dock = en && Nv.docksOf(en.id).sort((a, b) => G.Village.pop(b.set) - G.Village.pop(a.set))[0];
        const di = dock && Nv.dockInfo(dock);
        if (di && di.moor) {
          fl.blockade = { dock: dock.id, fac: en.id, x: di.moor[0], y: di.moor[1] }; fl.tactic = 'bloqueio';
          const set = S.settlements.get(dock.set);
          if (!(f._blockLog && f._blockLog[dock.id] > S.day - 2)) { (f._blockLog = f._blockLog || {})[dock.id] = S.day; log(`A frota de ${f.name} bloqueia o porto de ${set ? set.name : en.name}: nenhum barco de pesca ou mercante sai nem entra.`, 'naval', di.moor[0], di.moor[1]); }
          war.slice(0, Math.max(1, Math.ceil(war.length * 0.6))).forEach((sh, k) => { const a = k / 3 * TAU; const p = nearestWater(di.moor[0] + Math.cos(a) * 3.5, di.moor[1] + Math.sin(a) * 3.5, 2); if (p) { sh.post = p; sh.st = 'blockade'; sailTo(sh, p[0], p[1]); } });
        }
      }
      if (fl.blockade) {
        const d = S.buildings.get(fl.blockade.dock);
        if (!d || !G.Fac.atWar(f.id, fl.blockade.fac) || !war.some(sh => sh.st === 'blockade')) { fl.blockade = null; fl.tactic = null; }
        else d.blockT = S.clock + 6;
      }
      // fire ships: an old boat full of pitch and brushwood, set alight and sent at the enemy line
      if (their >= war.length + 1 && f.stock.wood > 30 && !(fl.fireCd > S.clock)) {
        const enemyShips = S.ships.filter(o => o.kind === 'guerra' && G.Fac.atWar(f.id, o.fac));
        const boat = Nv.shipsOf(f.id, 'pesca').find(b => enemyShips.some(o => G.dist(o.x, o.y, b.x, b.y) < 14));
        if (boat) {
          const tgt = enemyShips.sort((a, b) => G.dist(a.x, a.y, boat.x, boat.y) - G.dist(b.x, b.y, boat.x, boat.y))[0];
          boat.fireship = tgt.id; boat.st = 'fireship'; f.stock.wood -= 10; fl.fireCd = S.clock + 60; fl.tactic = 'brulote';
          log(`Desesperada no mar, ${f.name} acende um brulote — um barco em chamas lançado contra a frota inimiga.`, 'naval', boat.x, boat.y);
        }
      }
    }
  }
  function runFireship(s, dt) {
    const S = G.S; const tg = S.ships.find(o => o.id === s.fireship);
    if (!tg) { Nv.sink(s, null, 'fire'); return; }
    if (G.VR() < dt * 8) G.FX && G.FX.spawn({ x: s.x + G.vrr(-0.3, 0.3), y: s.y + G.vrr(-0.3, 0.3), h: G.SEA, z: G.vrr(2, 6), vz: G.vrr(12, 25), life: G.vrr(0.6, 1.2), s0: 1.6, s1: 0.4, c: G.VR() < 0.5 ? '#ffb040' : '#ff6a20', k: 4, layer: 1 });
    const d = G.dist(s.x, s.y, tg.x, tg.y);
    if (d < 1) {
      for (const o of S.ships) if (o !== s && G.Fac.atWar(s.fac, o.fac) && G.dist(o.x, o.y, s.x, s.y) < 1.8) { o.hp -= 30; o.burn = 10; o.hurt = 0.5; }
      G.FX && G.FX.ring(s.x, s.y, 0.2, 2, 1, 'rgba(255,150,50,0.9)', 2, true);
      removeShip(s); return;
    }
    const sp = 2.1 * dt; const nx = s.x + (tg.x - s.x) / d * sp, ny = s.y + (tg.y - s.y) / d * sp;
    if (W.inb(nx, ny) && water(W.idx(nx, ny))) { s.x = nx; s.y = ny; s.moving = true; G.faceTo(s, tg.x - s.x, tg.y - s.y); }
    else { if (!s.path || s.pi >= s.path.length) sailTo(s, tg.x, tg.y); moveShip(s, dt); }
  }
  Nv.blockaded = function (dock) { return dock && dock.blockT > G.S.clock; };
  Object.assign(Nv, { _sailTo: (s, x, y) => sailTo(s, x, y), _move: (s, dt) => moveShip(s, dt), _home: s => home(s), _remove: s => removeShip(s), _nearestWater: (x, y, r) => nearestWater(x, y, r), _threat: (s, r) => threat(s, r), _enemiesNear: (s, r) => enemiesNear(s, r), _fire: (s, o) => fire(s, o), _ram: (s, o) => ram(s, o), _board: (s, crew) => board(s, crew), _disembark: (s, at) => disembark(s, at), _fishingSpot: s => fishingSpot(s), _pickCrew: (f, from, n, w) => pickCrew(f, from, n, w), _homeDock: (f, near) => homeDock(f, near) });

  // ------------------------------ exploration & contact ------------------------------
  function runExplorer(s, dt) {
    const S = G.S; const h = home(s); if (!h) return removeShip(s);
    s.t += dt;
    if (s.st === 'idle' || (s.st === 'out' && moveShip(s, dt))) {
      s.legs = (s.legs || 0) + (s.st === 'out' ? 1 : 0);
      if (s.legs >= 4 || s.t > 260) { if (sailTo(s, h.moor[0], h.moor[1])) { s.st = 'back'; return; } return removeShip(s); }
      // aim at far waters, away from home and from where we have been
      comps(); const c = comp[W.idx(s.x, s.y)];
      let best = null, bs = -1e9;
      for (let k = 0; k < 16; k++) {
        const x = G.rr(3, N - 3), y = G.rr(3, N - 3); const i = W.idx(x, y); if (!water(i) || comp[i] !== c) continue;
        const sc = G.dist(x, y, h.moor[0], h.moor[1]) * 0.6 - (s.lx !== undefined ? Math.max(0, 12 - G.dist(x, y, s.lx, s.ly)) * 2 : 0) + G.dist(x, y, s.x, s.y) * 0.2 + G.R() * 6;
        if (sc > bs) { bs = sc; best = [Math.floor(x) + 0.5, Math.floor(y) + 0.5]; }
      }
      s.lx = s.x; s.ly = s.y;
      if (best && sailTo(s, best[0], best[1])) s.st = 'out'; else if (sailTo(s, h.moor[0], h.moor[1])) s.st = 'back'; else removeShip(s);
      return;
    }
    if (s.st === 'back' && moveShip(s, dt)) removeShip(s);
  }
  function scanContacts() {
    const S = G.S;
    for (const s of S.ships) {
      const a = G.Fac.get(s.fac); if (!a || !a.alive) continue;
      for (const set of S.settlements.values()) {
        if (set.fac === s.fac) continue;
        const b = G.Fac.get(set.fac); if (!b || !b.alive) continue;
        const r = G.Fac.rel(a.id, b.id); if (!r || r.met) continue;
        if (G.dist(s.x, s.y, set.cx, set.cy) < (set.radius || 8) + 8) {
          G.Politics.meet(a, b);
          log(`${G.cap(shipName(s))} de ${a.name} avistou ${set.name}, terra de ${b.name}.`, 'ship', set.cx, set.cy);
        }
      }
    }
  }

  // ------------------------------ sea trade ------------------------------
  const PEACE = { paz: 1, alianca: 1, vassalo: 1 };
  const RES = ['food', 'wood', 'stone'];
  function updateSeaRoutes() {
    const S = G.S;
    for (const r of S.seaRoutes) {
      const da = S.buildings.get(r.a), db = S.buildings.get(r.b);
      if (!da || !db || da.type !== 'doca' || db.type !== 'doca' || !da.built || !db.built) { r.dead = true; continue; }
      const fa = G.Village.facOfSet(da.set), fb = G.Village.facOfSet(db.set);
      if (fa === fb) { r.ok = true; continue; }
      const rel = G.Fac.rel(fa, fb); r.ok = !!rel && !!PEACE[rel.st];
    }
    S.seaRoutes = S.seaRoutes.filter(r => !r.dead);
    for (const f of G.Fac.all()) {
      if (!Nv.canSail(f) || !(G.Civ.has(f.id, 'moeda') || G.Civ.has(f.id, 'roda') || G.Civ.t(f.id, 'trade') > 1.1)) continue;
      const mine = Nv.docksOf(f.id);
      if (S.seaRoutes.filter(r => mine.some(d => d.id === r.a)).length >= 1 + (G.Civ.has(f.id, 'moeda') ? 1 : 0)) continue;
      for (const o of G.Fac.all()) {
        if (o.id === f.id) continue;
        const rel = G.Fac.rel(f.id, o.id); if (!rel || !rel.met || !PEACE[rel.st] || rel.op < -5) continue;
        const theirs = Nv.docksOf(o.id); if (!theirs.length) continue;
        let pair = null;
        for (const a of mine) for (const b of theirs) { const ia = Nv.dockInfo(a), ib = Nv.dockInfo(b); if (ia.moor && ib.moor && Nv.compAt(ia.moor[0], ia.moor[1]) === Nv.compAt(ib.moor[0], ib.moor[1])) pair = [a, b]; }
        if (!pair) continue;
        if (S.seaRoutes.some(r => (r.a === pair[0].id && r.b === pair[1].id) || (r.a === pair[1].id && r.b === pair[0].id))) continue;
        S.seaRoutes.push({ id: S.nextId++, a: pair[0].id, b: pair[1].id, ok: true, t: G.rr(5, 20), trips: 0 });
        const sa = S.settlements.get(pair[0].set), sb = S.settlements.get(pair[1].set);
        log(`Abre-se uma rota marítima entre ${sa ? sa.name : f.name} e ${sb ? sb.name : o.name}.`, 'ship', sb ? sb.cx : undefined, sb ? sb.cy : undefined);
        G.Lore && G.Lore.note('route', { a: f.id, b: o.id, sea: true });
        return;
      }
    }
  }
  function runMerchant(s, dt) {
    const S = G.S; const r = S.seaRoutes.find(q => q.id === s.route);
    const hb = S.buildings.get(s.dock), ob = r ? S.buildings.get(r.a === s.dock ? r.b : r.a) : null;
    // (a crewed merchant at sea with nobody left aboard — the sailors died, or were taken — is a hull adrift, as any other:
    // the wind has it until it breaks on a coast or someone finds it; the route is free for another ship)
    if (s.tr && Nv.atSea(s) && !Nv.aboardOf(s).length) { s.ghost = 1; s.st = 'deriva'; s.driftT = G.DAY_LEN * G.rr(0.4, 1); s.route = 0; s.crew = []; s.path = null; return; }
    if (!r || !r.ok || !hb || !ob) {
      // (the route ended with the ship still at its quay, calling its crew: the voyage is off, as when nobody comes — the call
      // is over, the cargo back on the quay, the hull's wood back too. Sent «back» with nobody aboard yet, it was a hull adrift
      // at its own quay the next instant, the cargo lost with it: L-727)
      if (s.st === 'embark') { ashoreAgain(s); const f = G.Fac.get(s.fac); if (hb) { homeAgain(s, hb); if (f) f.stock.wood += Nv.SHIP.mercante.cost; } return removeShip(s); }
      const h = home(s);
      if (h && s.st !== 'back2' && sailTo(s, h.moor[0], h.moor[1])) { s.st = 'back2'; return; }
      if (s.st === 'back2' && !moveShip(s, dt)) return;
      if (s.st === 'back2' && hb) homeAgain(s, hb);
      return removeShip(s);
    }
    if (s.st === 'back2') { if (moveShip(s, dt)) { homeAgain(s, hb); Nv.arrived(s); removeShip(s); } return; }
    if (s.st === 'embark') {
      // (the crew comes down to the quay: the ship sails when all who were called are aboard, or after a while with who came;
      // with nobody, the voyage is off — the cargo back in the store, the hull's wood too)
      s.t += dt;
      const walking = s.crew.filter(id => { const v = S.villagers.get(id); return v && !v.aboard && v.task && v.task.type === 'embark' && v.task.ship === s.id; }).length;
      const n = Nv.aboardOf(s).length;
      if ((walking || !n) && s.t <= 45) return;
      ashoreAgain(s);
      if (!n) { const f = G.Fac.get(s.fac); homeAgain(s, hb); if (f) f.stock.wood += Nv.SHIP.mercante.cost; return removeShip(s); }
      // (who sails the voyage: the crew aboard as she leaves her quay — the pay and the voyage at home are theirs (harbor.js); a
      // castaway a passing ship pulls from the water comes home aboard her and is no hand of hers, L-824)
      s.hands = s.crew.slice();
      s.st = 'idle'; return;
    }
    if (threat(s, 5) && s.st === 'go') { const h = home(s); if (h && sailTo(s, h.moor[0], h.moor[1])) s.st = 'back'; }
    if (s.st === 'idle') { const oi = Nv.dockInfo(ob); if (oi.moor && sailTo(s, oi.moor[0], oi.moor[1])) s.st = 'go'; else removeShip(s); return; }
    if (s.st === 'go' && moveShip(s, dt)) {
      const fa = G.Fac.get(s.fac), fb = G.Fac.get(G.Village.facOfSet(ob.set));
      if (fa && fb) {
        if (s.goods) { if (G.Harbor) G.Harbor.land(ob, s.goods, s); else G.Village.addStock(s.goods.k, s.goods.n, fb.id); }
        if (s.lux && G.Trade) G.Trade.shipArrive(s, fa, fb);
        if (fa !== fb) {
          const deal = 1.1 * G.Civ.t(fa.id, 'trade') * (G.Civ.has(fa.id, 'moeda') ? 1.15 : 1);
          const want = RES.filter(k => !s.goods || k !== s.goods.k).sort((x, y) => (fb.stock[y] - fa.stock[y]) - (fb.stock[x] - fa.stock[x]))[0];
          const m = Math.min(Math.round((s.goods ? s.goods.n : 6) * deal), Math.floor(fb.stock[want] * 0.12));
          if (m > 0) { fb.stock[want] -= m; s.ret = { k: want, n: m }; if (G.Origem) G.Origem.carried('f:' + fb.id, 'r:' + s.id, want, m); }
          const rel = G.Fac.rel(fa.id, fb.id); if (rel) { rel.op = Math.min(100, rel.op + 2); rel.trade = (rel.trade || 0) + 1; }
          r.trips++;
          if (r.trips === 1) { const st = S.settlements.get(ob.set); log(`${G.cap(shipName(s))} de ${fa.name} atracou em ${st ? st.name : fb.name}, carregad${G.gen(shipName(s).replace(/^(um|uma) /, ''))} de ${({ food: 'comida', wood: 'madeira', stone: 'pedra' })[s.goods ? s.goods.k : 'food']}.`, 'ship', s.x, s.y); }
        }
      }
      s.goods = null;
      { const st = S.settlements.get(ob.set); s.port = st ? st.name : fb ? fb.name : ''; } // (where it has been: the crew's tale, and its pay)
      if (G.Boatos && ob.set) G.Boatos.porto(s, ob.set); // (and the port's talk: the crew brings theirs, and hears its — 22b D-622)
      const h = home(s); if (h && sailTo(s, h.moor[0], h.moor[1])) s.st = 'back'; else removeShip(s);
      return;
    }
    if (s.st === 'back' && moveShip(s, dt)) { homeAgain(s, hb); Nv.arrived(s); removeShip(s); }
  }
  // home again, at the quay of its port: what the hold has comes ashore — what it brought back, and what it never delivered (a
  // ship that turned back from a threat, or whose route ended on the way, lost its cargo with the hull, L-702) —, and the crew
  // steps ashore and is paid for the voyage (harbor.js)
  function homeAgain(s, hb) {
    for (const g of [s.goods, s.ret]) if (g && g.n > 0) { if (G.Harbor && hb) G.Harbor.land(hb, g, s); else G.Village.addStock(g.k, g.n, s.fac); }
    s.goods = null; s.ret = null;
    G.Trade && G.Trade.shipHome(s);
    if (Nv.crewHome) Nv.crewHome(s, hb, s.port || '');
  }
  // (the call to the quay is over: who had not come aboard yet is let go, and the roster is who is aboard)
  function ashoreAgain(s) {
    const S = G.S;
    for (const id of s.crew) { const v = S.villagers.get(id); if (v && !v.aboard && v.task && v.task.type === 'embark' && v.task.ship === s.id) G.Vg.endTask(v); }
    s.crew = s.crew.filter(id => { const v = S.villagers.get(id); return v && v.aboard === s.id; });
  }

  // ------------------------------ expeditions: raids & colonies ------------------------------
  function pickCrew(fac, from, n, warriors) {
    const S = G.S; const cands = [];
    for (const v of S.villagers.values()) {
      if (v.captive || v.aboard || !G.Vg.grown(v) || v.age >= 58 || v.hp < 55 || v.preg > 0 || v.held || v.air) continue;
      if (G.Fac.idOfV(v) !== fac.id || v.id === fac.leader) continue;
      if (v.task && (v.task.type === 'band' || v.task.type === 'combat' || v.task.type === 'embark' || v.task.pri >= 4)) continue;
      // (nor whoever has the hands busy, D-094: a purchase for home went aboard a raid, L-461)
      if (G.Vg.handsBusy(v)) continue;
      if (G.dist(v.x, v.y, from.cx, from.cy) > 30) continue;
      cands.push([warriors ? (v.role === 'guerreiro' ? 3 : v.role === 'cacador' ? 1.5 : 0) + v.courage + (v.fury > 0 ? 3 : 0) : G.R(), v]);
    }
    cands.sort((a, b) => b[0] - a[0]);
    return cands.slice(0, n).map(c => c[1]);
  }
  Nv.launchRaid = function (f, enemy, opts) {
    const S = G.S; opts = opts || {};
    if (!Nv.canSail(f)) return null;
    if (Nv.shipsOf(f.id, 'transporte').length >= 2) return null;
    const docks = Nv.docksOf(f.id).filter(d => Nv.dockInfo(d).moor);
    let best = null, bd = 1e9;
    for (const d of docks) {
      const di = Nv.dockInfo(d); const c = Nv.compAt(di.moor[0], di.moor[1]);
      for (const s of G.Fac.settlementsOf(enemy.id)) {
        const l = Nv.landing(s, c); if (!l) continue;
        const dd = G.dist(di.moor[0], di.moor[1], l.water[0], l.water[1]); if (dd < bd) { bd = dd; best = { dock: d, set: s, l }; }
      }
    }
    if (!best) return null;
    const from = S.settlements.get(best.dock.set); if (!from) return null;
    const pe = G.Politics.leaderPe(f);
    const cap = f.civ === 'nordico' ? 12 : 9;
    const crew = pickCrew(f, from, Math.min(cap, Math.max(4, Math.round(G.Fac.pop(f.id) * (0.14 + pe.agg * 0.12)))), true);
    if (crew.length < 4) return null;
    let defenders = 0; for (const v of S.villagers.values()) if (v.set === best.set.id && !v.captive && G.Vg.grown(v) && v.age < 62) defenders++;
    if (!opts.fury && crew.length < defenders * (0.5 - pe.agg * 0.2)) return null;
    const ship = spawn('transporte', f, best.dock, { st: 'embark', purpose: 'raid', enemy: enemy.id, target: best.set.id, land: best.l.land, water: best.l.water, goal: opts.goal || G.War.chooseGoal(f, enemy, best.set, crew.length), fury: !!opts.fury });
    if (!ship) return null;
    board(ship, crew);
    f.attackCD = G.rr(140, 220) * (1.2 - pe.agg * 0.5);
    const c = G.CIVS[f.civ];
    log(`${f.name} prepara ${c ? (G.gen(c.units.ship) === 'a' ? 'uma ' : 'um ') + c.units.ship.toLowerCase() : 'um navio'} para atacar ${best.set.name} pelo mar.`, 'naval', from.cx, from.cy);
    return ship;
  };
  Nv.colonize = function (set, fac) {
    const S = G.S;
    if (!Nv.canSail(fac) || Nv.shipsOf(fac.id, 'transporte').length) return false;
    const dock = homeDock(fac, set); if (!dock) return false;
    const di = Nv.dockInfo(dock); const c = Nv.compAt(di.moor[0], di.moor[1]);
    // a fertile shore far from every town, across the water
    let best = null, bs = -1e9;
    for (let k = 0; k < 500; k++) {
      const x = G.ri(4, N - 5), y = G.ri(4, N - 5); const i = y * N + x;
      if (S.type[i] !== T.GRASS && S.type[i] !== T.MEADOW) continue;
      if (S.occ[i] || S.objAt[i]) continue;
      let md = 1e9; for (const o of S.settlements.values()) md = Math.min(md, G.dist(x, y, o.cx, o.cy));
      if (md < 16 || (G.Village.keptNear && G.Village.keptNear(x, y))) continue; // (off a capital that keeps a lot for a great work: D-232)
      const fake = { cx: x + 0.5, cy: y + 0.5 };
      const l = Nv.landing(fake, c); if (!l || G.dist(l.land[0], l.land[1], x, y) > 7) continue;
      const land = !!W.findPath(set.cx, set.cy, x + 0.5, y + 0.5, true, 2500);
      const sc = S.fert[i] * 4 - (land ? 6 : 0) + Math.min(md, 30) * 0.1 - G.dist(di.moor[0], di.moor[1], x, y) * 0.04 + G.R();
      if (sc > bs) { bs = sc; best = { x: x + 0.5, y: y + 0.5, l }; }
    }
    if (!best) return false;
    const crew = [];
    // (only who the town can send, and a family only whole: G.Vg.canSend, L-440)
    const town = [...S.villagers.values()].filter(v => v.set === set.id);
    const members = town.filter(v => !v.captive && !v.aboard);
    for (const m of G.shuffle(members.filter(v => v.g === 'f' && v.partner && v.age < 42))) {
      if (crew.length >= 10) break;
      const p = S.villagers.get(m.partner); if (!p || p.set !== set.id || p.aboard || p.id === fac.leader) continue;
      const kids = town.filter(k => (k.mother === m.id || k.father === p.id) && !G.Vg.grown(k) && k.age >= 2);
      if (!G.Vg.canSend(m) || !G.Vg.canSend(p) || !kids.every(k => G.Vg.canSend(k))) continue;
      if (town.some(k => (k.mother === m.id || k.father === p.id) && k.age < 2)) continue; // (nor a baby left behind: L-442)
      crew.push(m, p);
      for (const k of kids) if (crew.length < 12) crew.push(k);
    }
    for (const v of members.filter(v => !v.partner && G.Vg.grown(v) && v.age < 35 && v.id !== fac.leader)) { if (crew.length >= 10) break; if (!crew.includes(v) && G.Vg.canSend(v)) crew.push(v); }
    if (crew.length < 5) return false;
    const ship = spawn('transporte', fac, dock, { st: 'embark', purpose: 'colony', site: [best.x, best.y], land: best.l.land, water: best.l.water });
    if (!ship) return false;
    board(ship, crew);
    log(`Em ${set.name}, ${crew.length} colonos embarcam rumo a uma terra do outro lado do mar.`, 'ship', set.cx, set.cy);
    return true;
  };
  function board(ship, crew) {
    ship.crew = crew.map(v => v.id); ship.t = 0;
    const h = home(ship);
    for (const v of crew) { G.Vg.endTask(v); G.Vg.setTask(v, { type: 'embark', ship: ship.id, pri: 3.3, kind: 'embark', x: h.quay[0], y: h.quay[1] }); }
  }
  // the villager side: walk to the quay and step aboard
  function runEmbark(v, t, dt, H) {
    const s = G.S.ships.find(o => o.id === t.ship);
    if (!s || s.st !== 'embark') return H.end(v);
    if (t.st === 0) { if (!H.goto(v, t.x, t.y, false, N * N) && !H.goto(v, t.x, t.y, true, N * N)) { t.st = 9; return; } t.st = 1; return; }
    if (t.st === 1) { if (H.move(v, dt, 1.1) || G.dist(v.x, v.y, t.x, t.y) < 1.4) { Nv.board(v, s); } return; }
    if (t.age > 60) H.end(v);
  }
  function runBoardBack(v, t, dt, H) {
    const s = G.S.ships.find(o => o.id === t.ship);
    if (!s || s.st !== 'wait') return H.end(v);
    if (t.st === 0) { if (!H.goto(v, s.land[0], s.land[1], false, N * N) && !H.goto(v, s.land[0], s.land[1], true, N * N)) return H.end(v); t.st = 1; return; }
    H.move(v, dt, 1.1);
    if (t.age > 120) H.end(v);
  }
  Nv.run = function (v, t, dt, H) {
    if (t.type === 'embark') { runEmbark(v, t, dt, H); return true; }
    if (t.type === 'boardBack') { runBoardBack(v, t, dt, H); return true; }
    if (t.type === 'aboard') return true;
    return false;
  };
  Nv.taskText = function (v, t) {
    if (t.type === 'embark') { const s = G.S.ships.find(o => o.id === t.ship); return t.army ? 'Subindo no transporte para a guerra do outro lado do mar' : s && s.fleet ? `Embarcando n${Nv.fem(s) ? 'a' : 'o'} ${Nv.title(s).replace(/^(a|o) /, '')}, para a frota` : s && s.purpose === 'colony' ? 'Embarcando para colonizar novas terras' : s && s.kind === 'mercante' ? `Descendo ao cais para embarcar n${Nv.fem(s) ? 'a' : 'o'} ${Nv.title(s).replace(/^(a|o) /, '')}` : 'Embarcando para uma expedição'; }
    if (t.type === 'aboard' || v.aboard) {
      const s = G.S.ships.find(o => o.id === v.aboard); if (!s) return 'No mar';
      const x = (G.Expe && G.Expe.aboardText(v, s)) || (G.Fleets && G.Fleets.aboardText(v, s)); if (x) return x;
      const nm = Nv.title(s);
      if (s.st === 'porto') { const d = G.S.buildings.get(s.dock), q = d && G.S.settlements.get(d.set); return `No mar, a caminho do porto${q ? ' de ' + q.name : ''}`; }
      if (s.kind === 'pesca') return ({ board: `No ${Nv.noun(s)}, esperando os companheiros`, out: 'Remando para o pesqueiro', fish: 'Puxando a rede', adrift: 'Arrastado pela tempestade, longe da costa', back: 'Voltando para o porto com o peixe', unload: 'Descendo para o cais' })[s.st] || `A bordo d${Nv.fem(s) ? 'a' : 'o'} ${nm.replace(/^(a|o) /, '')}`;
      if (s.kind === 'jangada') return 'Numa jangada, tentando voltar para casa';
      // (the crew of a merchant ship: where it is taking the cargo, where it comes from)
      if (s.kind === 'mercante' && s.tr) {
        const tn = nm.replace(/^(a|o) /, ''), dn = Nv.fem(s) ? 'a' : 'o'; const r = (G.S.seaRoutes || []).find(q => q.id === s.route); const ob = r && G.S.buildings.get(r.a === s.dock ? r.b : r.a); const to = ob && G.S.settlements.get(ob.set);
        return s.st === 'embark' ? `A bordo d${dn} ${tn}, esperando a partida` : s.st === 'go' ? `No mar n${dn} ${tn}, levando a carga${to ? ' a ' + to.name : ''}` : s.port ? `No mar n${dn} ${tn}, de volta de ${s.port}` : `No mar n${dn} ${tn}, de volta para casa`;
      }
      return s.purpose === 'colony' ? 'No mar, rumo a uma nova terra' : s.st === 'return' ? 'Voltando para casa pelo mar' : s.kind === 'mercante' ? 'A bordo de um navio mercante' : s.purpose === 'raid' ? 'No mar, rumo à batalha' : `A bordo d${Nv.fem(s) ? 'a' : 'o'} ${nm.replace(/^(a|o) /, '')}`;
    }
    return null;
  };
  function disembark(s, at) {
    const S = G.S; const out = [];
    for (const v of Nv.aboardOf(s)) { Nv.unboard(v, W.randomNear(at[0], at[1], 1.2) || at); out.push(v); }
    s.crew = s.crew.filter(id => { const v = S.villagers.get(id); return v && v.aboard === s.id; });
    return out;
  }
  function runTransport(s, dt) {
    const S = G.S; const h = home(s);
    s.t += dt;
    const aboard = () => Nv.aboardOf(s).length;
    switch (s.st) {
      case 'embark': {
        const walking = s.crew.filter(id => { const v = S.villagers.get(id); return v && !v.aboard && v.task && v.task.type === 'embark' && v.task.ship === s.id; }).length;
        const n = aboard();
        if ((!walking && n) || s.t > 45) {
          for (const id of s.crew) { const v = S.villagers.get(id); if (v && !v.aboard && v.task && v.task.type === 'embark') G.Vg.endTask(v); }
          s.crew = s.crew.filter(id => { const v = S.villagers.get(id); return v && v.aboard === s.id; });
          if (n < (s.purpose === 'colony' ? 3 : 3) || !sailTo(s, s.water[0], s.water[1])) { disembark(s, h ? h.quay : [s.x, s.y]); const f = G.Fac.get(s.fac); if (f) f.stock.wood += Nv.SHIP.transporte.cost; removeShip(s); return; }
          s.st = 'sail'; s.t = 0;
          const f = G.Fac.get(s.fac); const tg = S.settlements.get(s.target);
          if (s.purpose === 'raid' && tg && G.UI && (G.UI.viewFac === tg.fac || G.UI.viewFac === s.fac)) G.UI.notice(`${f.name} zarpou para atacar ${tg.name}!`, 'naval');
        }
        break;
      }
      case 'sail':
        if (s.purpose === 'raid' && !G.Fac.atWar(s.fac, s.enemy)) { if (h && sailTo(s, h.moor[0], h.moor[1])) { s.st = 'return'; } break; }
        if (moveShip(s, dt)) { s.st = 'land'; s.t = 0; }
        break;
      case 'land': {
        const people = disembark(s, s.land);
        if (s.purpose === 'raid') {
          const f = G.Fac.get(s.fac), en = G.Fac.get(s.enemy), set = S.settlements.get(s.target);
          if (f && en && set && people.length && set.fac === en.id) {
            const b = G.War.makeBand(f, en, set, people, s.goal || 'saque', { ship: s.id, landed: true, fury: s.fury, from: h ? S.buildings.get(s.dock).set : 0 });
            s.band = b ? b.id : 0;
            log(`${people.length} guerreiros de ${f.name} desembarcaram perto de ${set.name}!`, 'naval', s.land[0], s.land[1]);
            if (G.UI && (G.UI.viewFac === en.id || G.UI.viewFac === f.id)) G.UI.notice(`Invasão pelo mar em ${set.name}!`, 'naval');
            set.alarmT = Math.max(set.alarmT || 0, 20);
          }
          s.st = 'wait'; s.t = 0;
        } else {
          const f = G.Fac.get(s.fac);
          if (f && people.length) {
            const name = G.Village.newSettlementName(f.id);
            const ns = G.Village.addSettlement(name, s.site[0], s.site[1], f.id);
            for (const v of people) { v.set = ns.id; v.home = 0; G.Vg.setTask(v, { type: 'migrate', pri: 1.6, kind: 'migrate' }); }
            log(`Colonos de ${f.name} desembarcaram e fundaram ${name} numa nova terra.`, 'settle', s.site[0], s.site[1]);
            G.Village.milestone('colony', 'Colônia além-mar', `${name} nasceu do outro lado da água.`, 'ship');
            G.Lore && G.Lore.note('colony', { fac: f.id, name });
          }
          if (h && sailTo(s, h.moor[0], h.moor[1])) s.st = 'return'; else removeShip(s);
        }
        break;
      }
      case 'wait': {
        const b = s.band && G.War.bands.get(s.band);
        if (!b || b.st === 'retorno' || s.t > 240) {
          // gather the survivors on the beach
          for (const v of S.villagers.values()) {
            if (v.aboard || G.Fac.idOfV(v) !== s.fac || v.captive) continue;
            const on = (v.task && v.task.type === 'band' && v.task.band === s.band) || (v.task && v.task.type === 'boardBack' && v.task.ship === s.id);
            if (on && G.dist(v.x, v.y, s.land[0], s.land[1]) < 2.2) { Nv.board(v, s); }
          }
          // captives walk aboard with their captors
          for (const v of S.villagers.values()) if (v.captive && v.task && v.task.type === 'escorted' && G.dist(v.x, v.y, s.land[0], s.land[1]) < 2.5) { const c = S.villagers.get(v.task.by); if (c && c.aboard === s.id) { Nv.board(v, s); } }
          let still = 0; if (b) for (const id of b.members) { const v = S.villagers.get(id); if (v && !v.aboard) still++; }
          for (const v of S.villagers.values()) if (v.task && v.task.type === 'boardBack' && v.task.ship === s.id && !v.aboard) still++;
          if (!still || s.t > (b ? 300 : 260)) {
            if (b) G.War.disband(b);
            if (h && sailTo(s, h.moor[0], h.moor[1])) { s.st = 'return'; s.t = 0; } else removeShip(s);
          }
        }
        break;
      }
      case 'return':
        if (moveShip(s, dt)) {
          Nv.arrived(s);
          const people = disembark(s, h ? h.quay : [s.x, s.y]);
          const f = G.Fac.get(s.fac);
          for (const v of people) if (v.carry && f) G.Vg.spoils(v, f.id);
          removeShip(s);
        }
        break;
    }
  }
  // band members walk back to their ship instead of home
  Nv.bandReturn = function (v, b, t, dt, H) {
    const s = G.S.ships.find(o => o.id === b.ship);
    if (!s || s.st !== 'wait') return false;
    if (!t.shipGo) { t.shipGo = true; if (!H.goto(v, s.land[0], s.land[1], false, N * N) && !H.goto(v, s.land[0], s.land[1], true, N * N)) return false; }
    H.move(v, dt, 1.05);
    return true;
  };

  // ------------------------------ fleets ------------------------------
  function manageFleets() {
    const S = G.S;
    for (const f of G.Fac.all()) {
      f._rsv = 0;
      if (!G.Civ.has(f.id, 'navegacao')) continue;
      // no timber on the island: the quay is finished in stone, block by block
      if (f.stock.wood < 4 && f.stock.stone >= 12) for (const b of S.buildings.values()) {
        if (b.type !== 'doca' || b.built || G.Village.facOfSet(b.set) !== f.id) continue;
        const r = Math.min(4, Math.floor(b.need.wood - (b.incoming.wood || 0)));
        // (the work's bill and its need together, by the village: the need alone traded made wood come into the quay with
        // no line in the ledger, and stone vanish in it, L-416)
        if (r >= 1) G.Village.swapBill(b, 'wood', r, 'stone', Math.ceil(r * 1.5));
        break;
      }
      const docks = Nv.docksOf(f.id); if (!docks.length) continue;
      const pop = G.Fac.pop(f.id);
      // fishing boats
      const fishers = Nv.shipsOf(f.id, 'pesca').length;
      // hunger sends more boats out: the sea is the biggest pantry there is
      const hungry = f.stock.food < pop * 1.6;
      // (a people of the sea keeps more boats in the water than one that only fishes when it must)
      const aff = G.Expe ? G.Expe.prof(f).aff : 0.3; const seaW = S.mapType === 'mar' || S.mapType === 'arquipelago';
      const per = hungry ? 12 : aff > 0.5 || seaW ? 14 : 22;
      const wantF = Math.min(docks.length * (hungry ? 4 : aff > 0.5 || seaW ? 3 : 2), 1 + Math.floor(pop / per) + (hungry ? 1 : 0) + (seaW ? 1 : 0));
      // the first boats are worth more than another hut: the builders leave their wood alone
      if (fishers < Math.min(wantF, docks.length * (hungry ? 2 : 1)) || (fishers < wantF && (seaW || aff > 0.55))) f._rsv = Nv.SHIP.pesca.cost + 2;
      // timber set aside for a voyage the people has decided on
      const sv = G.Expe && G.Expe.prof(f).saveWood; if (sv && sv.until > S.day) f._rsv = Math.max(f._rsv, sv.need); else if (sv) G.Expe.prof(f).saveWood = null;
      // (one hull at a time on each slip)
      const slip = () => { const free = docks.filter(d => !S.ships.some(o => o.dock === d.id && o.st === 'build')); return free.length ? G.pick(free) : null; };
      if (fishers < wantF && f.stock.wood - (sv && sv.until > S.day ? sv.need : 0) >= (hungry || fishers < docks.length || seaW ? Nv.SHIP.pesca.cost : 26)) { const d = slip(); if (d && Nv.dockInfo(d).moor && !Nv.blockaded(d)) spawn('pesca', f, d, { build: 1 }); }
      // explorers look for peoples we have not met yet
      const unmet = G.Fac.all().some(o => o.id !== f.id && G.Fac.rel(f.id, o.id) && !G.Fac.rel(f.id, o.id).met);
      if (!G.Expe && unmet && !Nv.shipsOf(f.id, 'explorador').length && G.R() < 0.25) { const d = G.pick(docks); const di = Nv.dockInfo(d); if (di.moor && Nv.openSea(di.moor[0], di.moor[1])) { const s = spawn('explorador', f, d); if (s && !f._explored) { f._explored = 1; const st = S.settlements.get(d.set); log(`Um barco de ${f.name} parte de ${st ? st.name : 'seu porto'} para explorar o horizonte.`, 'ship', s.x, s.y); } } }
      // warships when there is a war to fight at sea
      const enemies = G.Fac.enemiesOf(f.id);
      const want = G.Fleets ? G.Fleets.wantWarships(f, pop, enemies) : enemies.length ? Math.min(1 + Math.floor(pop / 40) + (f.civ === 'nordico' || f.civ === 'grego' ? 1 : 0), 4) : (G.Politics.leaderPe(f).agg > 0.6 && pop > 40 ? 1 : 0);
      const war = Nv.shipsOf(f.id, 'guerra').length;
      if (war < want && f.stock.wood > (G.Fleets ? 44 : 60)) { const d = G.Fishers ? slip() : G.pick(docks); if (d && Nv.dockInfo(d).moor) { const s = spawn('guerra', f, d, { build: 1 }); if (s && s.st !== 'build' && G.R() < 0.5) { const st = S.settlements.get(d.set); log(`${st ? st.name : f.name} lançou ao mar ${Nv.title(s)}.`, 'naval', s.x, s.y); } } }
      // merchant ships on the sea routes
      for (const r of S.seaRoutes) {
        if (!r.ok || !docks.some(d => d.id === r.a || d.id === r.b)) continue;
        r.t = (r.t || 0) - 4; if (r.t > 0) continue;
        r.t = G.rr(50, 80);
        if (S.ships.filter(s => s.route === r.id).length >= 2) continue;
        const mine = docks.find(d => d.id === r.a || d.id === r.b);
        if (Nv.blockaded(S.buildings.get(r.a)) || Nv.blockaded(S.buildings.get(r.b))) continue;
        const give = RES.slice().sort((x, y) => f.stock[y] - f.stock[x])[0];
        const n = Math.min(16, Math.floor(f.stock[give] * 0.08)); if (n < 4) continue;
        // (a merchant ship sails with a crew of the town's sailors — harbor.js, D-155 —: with none free, it waits)
        // (the cargo waits on the quay for the first of them to be free — the morning, if it is night —, not for the route's next turn)
        const crew = Nv.crewFor ? Nv.crewFor(f, mine) : null; if (Nv.crewFor && !(crew && crew.length)) { r.t = 6; continue; }
        const s = spawn('mercante', f, mine, { route: r.id }); if (!s) continue;
        f.stock[give] -= n; s.goods = { k: give, n }; if (G.Origem) G.Origem.carried('f:' + f.id, 's:' + s.id, give, n); // (the cargo keeps where it came from: 20h)
        if (G.Urban) G.Urban.noteB(mine, 'cais', n); // (the life of the quarter: cargo aboard at the quay)
        G.Trade && G.Trade.loadShip(f, s, r);
        if (crew) { s.st = 'embark'; s.t = 0; s.tr = 1; board(s, crew); }
      }
    }
  }

  // ------------------------------ update ------------------------------
  // (each kind of ship has a runner; the newer modules replace them: Nv.RUN[kind] = fn)
  const RUN0 = { pesca: (s, dt) => runFishing(s, dt), explorador: (s, dt) => runExplorer(s, dt), mercante: (s, dt) => runMerchant(s, dt), guerra: (s, dt) => runWarship(s, dt), transporte: (s, dt) => runTransport(s, dt) };
  Nv.RUN = {};
  Nv.RUN0 = RUN0;
  Nv.update = function (dt) {
    const S = G.S;
    tFleet -= dt; tShoal -= dt; tRoute -= dt; tScan -= dt;
    if (tFleet <= 0) { tFleet = 4; manageFleets(); if (!G.Fleets) fleetCouncil(); }
    if (tShoal <= 0) { tShoal = 30; updateShoals(30); }
    if (tRoute <= 0) { tRoute = 20; updateSeaRoutes(); }
    if (tScan <= 0) { tScan = 1; if (!G.Know) scanContacts(); }
    tCrew -= dt; if (tCrew <= 0) { tCrew = 5; reconcileOwners(); reconcileCrews(); }
    for (const s of [...S.ships]) {
      if (!S.ships.includes(s)) continue;
      if (s.hurt > 0) s.hurt -= dt;
      // storms can sink small boats
      if (S.weather.storm > 0 && Nv.atSea(s) && (Nv.small(s) || s.kind === 'explorador') && G.R() < dt * (s.kind === 'explorador' ? 0.0006 : 0.002) * (s.stormMul || 1)) { Nv.sink(s, null, 'storm'); continue; }
      if (s.dead) { removeShip(s); continue; }
      if (s.burn > 0) { s.burn -= dt; s.hp -= dt * 4; if (G.VR() < dt * 6) G.FX && G.FX.spawn({ x: s.x + G.vrr(-0.4, 0.4), y: s.y + G.vrr(-0.4, 0.4), h: G.SEA, z: G.vrr(3, 8), vz: G.vrr(10, 22), life: G.vrr(0.6, 1.1), s0: 1.4, s1: 0.3, c: '#ff8a30', k: 4, layer: 1 }); if (s.hp <= 0) { Nv.sink(s, null, 'fire'); continue; } }
      if (s.st === 'fireship') { runFireship(s, dt); continue; }
      if (s.st === 'build') { G.Fishers && G.Fishers.slip(s, dt); continue; }
      s._nAb = s.crew && s.crew.length ? Nv.aboardOf(s).length : undefined;
      // water in the hold: the crew bails, a ship without hands goes down
      if (s.hp < s.maxHp * 0.3 || s.flood > 0) { s.flood = G.clamp((s.flood || 0) + dt * ((s.hp < s.maxHp * 0.3 ? (1 - s.hp / (s.maxHp * 0.3)) * 6 : 0) - Math.min(3, (s._nAb || 0) * 0.4)), 0, 100); if (s.flood >= 100) { Nv.sink(s, null, 'flood'); continue; } }
      const run = Nv.RUN[s.kind] || RUN0[s.kind];
      if (s.st === 'porto') runPorto(s, dt); else if (run) run(s, dt);
      if (!S.ships.includes(s)) continue;
      // people aboard ride with the ship
      if (s.kind === 'transporte') for (const v of Nv.aboardOf(s)) { v.x = s.x; v.y = s.y; }
      if (s.kind === 'transporte' && (s.st === 'sail' || s.st === 'return' || s.st === 'wait')) { const e = threat(s, 3); if (e && s.cd <= 0) { s.cd = 1.8; fire(s, e); } s.cd -= dt; }
    }
    G.Know && G.Know.update(dt);
    G.Fishers && G.Fishers.update(dt);
    G.Expe && G.Expe.update(dt);
    G.Fleets && G.Fleets.update(dt);
  };

  // ------------------------------ drawing ------------------------------
  const HULL = {
    nordico: { col: '#6e4a2c', dark: '#4e321c', len: 11, h: 2.6, bow: 6, stern: 5, sail: ['#b33a2a', '#f1e6d0'], stripes: true, shields: true, head: 'dragon', oars: 6 },
    grego: { col: '#2a2a30', dark: '#1a1a20', len: 12, h: 2.4, bow: 1.5, stern: 5, sail: ['#f1ead6', '#f1ead6'], eye: true, ram: true, oars: 9, rows: 2 },
    romano: { col: '#7a3a24', dark: '#5a2a18', len: 12, h: 2.8, bow: 2, stern: 4.5, sail: ['#a8322a', '#a8322a'], ram: true, oars: 8, rows: 2 },
    egipcio: { col: '#c9b060', dark: '#a08a44', len: 11, h: 2.2, bow: 5, stern: 6, sail: ['#f4efe0', '#f4efe0'], tall: true, reed: true, oars: 5 },
    asteca: { col: '#8a5a34', dark: '#6a4424', len: 9, h: 1.8, bow: 1, stern: 1, sail: null, paddlers: true, paint: '#2fae8f' },
    classico: { col: '#6e4a2c', dark: '#4e321c', len: 10, h: 2.4, bow: 2, stern: 2, sail: ['#f4ecd8', '#f4ecd8'], oars: 0 },
  };
  Nv.HULL = HULL;
  Nv.drawShip = function (ctx, s, sx, sy, t, nightF, light, emisTorch) {
    const st = HULL[s.civ] || HULL.classico; const vela = c => (G.Origem && G.Origem.velaCor ? G.Origem.velaCor(s.fac, c) : c); // (the sail is of the cloth its people has — V, D-1063)
    const cls = s.kind === 'pesca' ? s.cls || 'barco' : null;
    const raft = s.kind === 'jangada';
    const canoe = cls === 'canoa' || s.kind === 'canoa';
    const small = Nv.small(s);
    const sc = raft ? 0.48 : canoe ? 0.52 : small ? (cls === 'traineira' ? 0.8 : 0.62) : s.kind === 'mercante' ? 0.9 : s.kind === 'explorador' ? 0.95 : 1.05;
    const build = s.st === 'build' ? G.clamp(s.prog || 0, 0, 1) : 1;
    const bob = build < 1 ? 0 : Math.sin(t * 2 + s.id) * (G.S.weather.storm > 0 ? 1.6 : 0.7);
    const flood = s.flood || 0; const tilt = flood > 0 ? Math.min(0.28, flood / 260) * (s.id % 2 ? 1 : -1) : 0;
    const face = G.Render.sface(s);
    // the crew, read once in a while (real people: their clothes, their skin)
    if (!s._abT || Math.abs(t - s._abT) > 0.6) { s._abT = t; s._ab = Nv.aboardOf(s).slice(0, 12).map(v => ({ c: G.Art ? G.Art.clothOf(v) : '#c9763a', sk: G.Art ? G.Art.skinOf(v) : v.skin, id: v.id, w: v.role === 'guerreiro' || (v.task && v.task.type === 'aboard' && s.kind === 'guerra'), f: v.g === 'f' })); }
    const ppl = s._ab || [];
    // the sail goes up at sea, comes down at the quay
    const want = build >= 1 && s.moving && s.mast !== 0 ? 1 : 0.12; s._sf = s._sf === undefined ? want : s._sf + (want - s._sf) * 0.05;
    ctx.save(); ctx.translate(sx, sy + bob + flood * 0.03); if (tilt) ctx.rotate(tilt); ctx.scale(face * sc, sc);
    const L = raft ? 7 : canoe ? 9 : st.len, Hh = raft ? 1 : canoe ? 1.4 : st.h;
    // shadow & wake on the water
    ctx.fillStyle = 'rgba(20,50,70,0.25)'; ctx.beginPath(); ctx.ellipse(0, 1.5, L + 2, 2.6, 0, 0, TAU); ctx.fill();
    if (s.moving) { ctx.strokeStyle = 'rgba(255,255,255,0.55)'; ctx.lineWidth = 0.7; ctx.beginPath(); ctx.moveTo(-L - 1, 0.8); ctx.quadraticCurveTo(-L - 6, 2.5, -L - 11, 1.5); ctx.moveTo(-L - 1, -0.2); ctx.quadraticCurveTo(-L - 6, -1.5, -L - 10, -1); ctx.stroke(); }
    const fc = G.Fac.hex(s.fac);
    if (raft) {
      // logs lashed together, a shirt for a sail
      for (let k = 0; k < 5; k++) { ctx.fillStyle = k % 2 ? '#7a5a34' : '#8a6a3c'; ctx.fillRect(-L, -1.6 + k * 0.7, L * 2, 0.75); }
      ctx.strokeStyle = '#5a3a20'; ctx.lineWidth = 0.6; ctx.beginPath(); ctx.moveTo(0, -1.6); ctx.lineTo(0, -10); ctx.stroke();
      ctx.fillStyle = vela('#d8ccb0'); ctx.beginPath(); ctx.moveTo(0, -9.6); ctx.lineTo(4.4, -8.6); ctx.lineTo(3.6, -4); ctx.lineTo(0, -4.2); ctx.fill();
    } else {
      // oars (they move with the stroke: the crew rows)
      const rowing = s.moving && (st.oars || canoe || !st.sail || s.mast === 0);
      if ((st.oars && !small) || (small && !canoe && rowing && !st.sail)) {
        const sw = s.moving ? Math.sin(t * 6 + s.id) : 0;
        ctx.strokeStyle = st.dark; ctx.lineWidth = 0.55;
        const oars = small ? 2 : st.oars; const n0 = s.kind === 'guerra' || s.kind === 'transporte' ? Math.max(2, Math.round(oars * Math.min(1, (ppl.length || 1) / 6))) : oars;
        for (let r = 0; r < (small ? 1 : st.rows || 1); r++) for (let k = 0; k < n0; k++) { const x = -L * 0.7 + k * (L * 1.4 / n0); ctx.beginPath(); ctx.moveTo(x, -Hh * 0.2 - r * 0.8); ctx.lineTo(x - 1.2 - sw * 1.4, 3.2 + r * 0.6); ctx.stroke(); }
      }
      // hull (on the slip: the keel and the ribs first, then the planks rise)
      if (build < 1) {
        ctx.strokeStyle = '#4a3220'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(-L, 1.4); ctx.lineTo(L, 1.4); ctx.stroke();
        const ribs = Math.min(9, Math.ceil(build / 0.4 * 9));
        ctx.strokeStyle = '#8a6438'; ctx.lineWidth = 0.6;
        for (let k = 0; k < ribs; k++) { const x = -L * 0.8 + k * (L * 1.6 / 8); ctx.beginPath(); ctx.moveTo(x, 1.4); ctx.quadraticCurveTo(x - 0.6, -Hh * 0.5, x - 0.2, -Hh - 1); ctx.stroke(); }
        // scaffolding poles and a ladder
        ctx.strokeStyle = '#6a4a2c'; ctx.lineWidth = 0.5; for (const x of [-L - 1.5, L + 1.5]) { ctx.beginPath(); ctx.moveTo(x, 2); ctx.lineTo(x, -Hh - 7); ctx.stroke(); }
        ctx.beginPath(); ctx.moveTo(-L - 1.5, -Hh - 4); ctx.lineTo(L + 1.5, -Hh - 4); ctx.stroke();
      }
      const planks = build < 0.4 ? 0 : build >= 0.85 ? 1 : (build - 0.4) / 0.45;
      if (planks > 0) {
        ctx.save(); if (planks < 1) { ctx.beginPath(); ctx.rect(-L - 3, 1.6 - (Hh + 1.6 + st.bow) * planks, L * 2 + 6, (Hh + 1.6 + st.bow) * planks + 1); ctx.clip(); }
        ctx.fillStyle = st.col; ctx.beginPath();
        if (canoe) { ctx.moveTo(-L, -Hh); ctx.quadraticCurveTo(-L - 1.2, 0.6, -L * 0.4, 1.4); ctx.lineTo(L * 0.4, 1.4); ctx.quadraticCurveTo(L + 1.2, 0.6, L, -Hh); ctx.closePath(); }
        else { ctx.moveTo(-L, -Hh); ctx.quadraticCurveTo(-L - 1.5, -Hh - st.stern * 0.5, -L - 0.5, -Hh - st.stern); ctx.quadraticCurveTo(-L + 1, 1.2, -L * 0.3, 1.6); ctx.lineTo(L * 0.4, 1.6); ctx.quadraticCurveTo(L + 0.5, 1.2, L + 0.5, -Hh - st.bow); ctx.quadraticCurveTo(L - 1, -Hh * 0.9, L - 1.5, -Hh); ctx.closePath(); }
        ctx.fill();
        ctx.fillStyle = st.dark; ctx.fillRect(-L + 0.4, -Hh, L * 2 - 1.8, 0.9);
        if (canoe && st.paint) { ctx.fillStyle = st.paint; ctx.fillRect(-L * 0.6, -Hh * 0.4, L * 1.2, 0.5); }
        if (!canoe) {
          if (st.reed) { ctx.strokeStyle = 'rgba(120,90,40,0.6)'; ctx.lineWidth = 0.4; for (let k = -3; k <= 3; k++) { ctx.beginPath(); ctx.moveTo(k * 2.6 - 1, -Hh + 0.4); ctx.lineTo(k * 2.6 + 1, 1.4); ctx.stroke(); } }
          if (st.paint) { ctx.fillStyle = st.paint; ctx.fillRect(-L * 0.6, -Hh * 0.4, L * 1.2, 0.6); }
          if (st.eye) { ctx.fillStyle = '#f4efe0'; ctx.beginPath(); ctx.ellipse(L - 2.5, -Hh * 0.45, 1, 0.6, 0, 0, TAU); ctx.fill(); ctx.fillStyle = '#b33a2a'; ctx.beginPath(); ctx.arc(L - 2.4, -Hh * 0.45, 0.35, 0, TAU); ctx.fill(); }
          if (st.ram && !small) { ctx.fillStyle = '#b08a3a'; ctx.beginPath(); ctx.moveTo(L, 0.6); ctx.lineTo(L + 3, 0.9); ctx.lineTo(L, 1.5); ctx.fill(); }
          if (st.head === 'dragon' && !small) { ctx.strokeStyle = st.dark; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(L + 0.4, -Hh - st.bow); ctx.quadraticCurveTo(L + 2.5, -Hh - st.bow - 1.5, L + 2, -Hh - st.bow - 3); ctx.stroke(); ctx.fillStyle = st.dark; ctx.beginPath(); ctx.arc(L + 2.2, -Hh - st.bow - 3, 1, 0, TAU); ctx.fill(); }
          if (st.shields && !small && build >= 1) for (let k = 0; k < 6; k++) { ctx.fillStyle = k % 2 ? fc : '#e8c24a'; ctx.beginPath(); ctx.arc(-L * 0.6 + k * (L * 1.2 / 5), -Hh - 0.3, 1, 0, TAU); ctx.fill(); }
        }
        ctx.restore();
      }
    }
    // cargo
    if (s.kind === 'mercante' || (s.kind === 'transporte' && s.cargoK)) { for (let k = 0; k < 3; k++) { ctx.fillStyle = k % 2 ? '#b8683a' : '#7a5230'; ctx.fillRect(-4 + k * 3, -Hh - 2.4, 2.2, 2.4); } }
    if (s.kind === 'pesca' && (s.cargo || 0) > 0) { ctx.fillStyle = '#8a6a44'; ctx.fillRect(-L * 0.5, -Hh - 1.6, 2.2, 1.6); ctx.fillRect(-L * 0.5 + 2.6, -Hh - 1.4, 2, 1.4); }
    if (s.exp && s.st === 'prep') { for (let k = 0; k < 4; k++) { ctx.fillStyle = k % 2 ? '#9a7a4a' : '#7a5a34'; ctx.fillRect(-5 + k * 2.6, -Hh - 2.2, 2, 2.2); } }
    // the people aboard, as they are: rowing, hauling the net, standing to arms
    if (build >= 1) {
      const n = Math.min(raft ? 4 : canoe ? 3 : small ? 5 : 8, ppl.length);
      const fishing = s.kind === 'pesca' && s.st === 'fish';
      for (let k = 0; k < n; k++) {
        const p = ppl[k]; const x = n === 1 ? 0 : -L * 0.55 + k * (L * 1.1 / Math.max(1, n - 1));
        const row = s.moving && (canoe || st.paddlers || (!st.sail && !raft) || s.mast === 0);
        const haul = fishing && k === 0; const lean = fishing && k === 1;
        const by = -Hh - (canoe || raft ? 2.2 : 3) + (row ? Math.abs(Math.sin(t * 5 + k)) * 0.4 : 0);
        ctx.save(); ctx.translate(x, by); if (haul) ctx.rotate(-0.25 + Math.sin(t * 3.2 + s.id) * 0.18); else if (lean) ctx.rotate(0.35);
        ctx.fillStyle = p.c; ctx.fillRect(-0.8, 0, 1.6, 2.6);
        ctx.fillStyle = p.sk || '#c99569'; ctx.beginPath(); ctx.arc(0, -0.8, 0.9, 0, TAU); ctx.fill();
        if (p.w && !small) { ctx.fillStyle = fc; ctx.beginPath(); ctx.arc(1.1, 1.1, 0.9, 0, TAU); ctx.fill(); ctx.strokeStyle = '#b8bcc4'; ctx.lineWidth = 0.3; ctx.beginPath(); ctx.moveTo(-0.9, 2); ctx.lineTo(-0.6, -3.4); ctx.stroke(); }
        ctx.restore();
        if (row) { ctx.strokeStyle = '#5a3a20'; ctx.lineWidth = 0.5; const sw = Math.sin(t * 5 + k) * 1.2; ctx.beginPath(); ctx.moveTo(x + 0.6, by + 1); ctx.lineTo(x + 1.5 + sw, 2.4); ctx.stroke(); }
        if (haul) { ctx.strokeStyle = 'rgba(232,224,200,0.8)'; ctx.lineWidth = 0.35; ctx.beginPath(); ctx.moveTo(x + 0.8, by + 1); ctx.quadraticCurveTo(L + 2, -1 + Math.sin(t * 3.2 + s.id), L + 5, 2.4); ctx.stroke(); }
      }
    }
    // mast & sail
    if (!raft && st.sail && !canoe && build >= 0.85) {
      const mh = (st.tall ? 18 : 15) * (small ? 0.85 : 1);
      if (s.mast === 0) {
        // broken: a stump, and the mast across the deck with the sail in the water
        ctx.strokeStyle = st.dark; ctx.lineWidth = 0.9; ctx.beginPath(); ctx.moveTo(0, -Hh); ctx.lineTo(0, -Hh - mh * 0.28); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(0.4, -Hh - mh * 0.25); ctx.lineTo(L * 0.9, -Hh + 2.2); ctx.stroke();
        ctx.fillStyle = 'rgba(240,232,214,0.7)'; ctx.beginPath(); ctx.moveTo(L * 0.3, -Hh - 0.4); ctx.lineTo(L * 0.9, -Hh + 2.2); ctx.lineTo(L * 0.6, 2.6); ctx.closePath(); ctx.fill();
      } else {
        ctx.strokeStyle = st.dark; ctx.lineWidth = 0.8; ctx.beginPath(); ctx.moveTo(0, -Hh); ctx.lineTo(0, -Hh - mh); ctx.stroke();
        const billow = s.moving ? 1.5 : 0.4;
        const sw2 = st.tall ? 8 : 6.5; const sf = build < 1 ? 0 : G.clamp(s._sf, 0.12, 1);
        const top = -Hh - mh + 1, bot = top + (mh - 4.5) * sf;
        if (sf > 0.14) {
          ctx.fillStyle = vela(st.sail[0]);
          ctx.beginPath(); ctx.moveTo(-sw2, top); ctx.lineTo(sw2, top); ctx.quadraticCurveTo(sw2 + billow, (top + bot) / 2, sw2 - 0.5, bot); ctx.lineTo(-sw2 + 0.5, bot); ctx.quadraticCurveTo(-sw2 + billow, (top + bot) / 2, -sw2, top); ctx.fill();
          if (st.stripes) { ctx.fillStyle = vela(st.sail[1]); for (let k = 0; k < 3; k++) { const x0 = -sw2 + 1.2 + k * (sw2 * 2 / 3); ctx.fillRect(x0, top + 0.2, sw2 * 0.34, Math.max(0, bot - top - 0.4)); } }
          else if (!small) { ctx.fillStyle = fc; ctx.beginPath(); ctx.arc(0.3, (top + bot) / 2, 1.8 * sf, 0, TAU); ctx.fill(); }
          // torn: holes, a ragged hem
          if ((s.sail === undefined ? 100 : s.sail) < 70) { ctx.fillStyle = 'rgba(30,24,20,0.75)'; const nh = s.sail < 30 ? 4 : s.sail < 50 ? 3 : 2; for (let k = 0; k < nh; k++) { ctx.beginPath(); ctx.ellipse(-sw2 * 0.6 + k * sw2 * 0.45, top + (bot - top) * (0.3 + (k % 2) * 0.35), 1.1, 0.8, 0.4, 0, TAU); ctx.fill(); } }
        } else { ctx.fillStyle = vela(st.sail[0]); ctx.fillRect(-sw2, top - 0.3, sw2 * 2, 1.3); }
        ctx.strokeStyle = 'rgba(40,30,20,0.5)'; ctx.lineWidth = 0.35; ctx.beginPath(); ctx.moveTo(-sw2, top); ctx.lineTo(sw2, top); ctx.moveTo(0, -Hh - mh); ctx.lineTo(L - 1, -Hh); ctx.moveTo(0, -Hh - mh); ctx.lineTo(-L + 1, -Hh); ctx.stroke();
        ctx.fillStyle = fc; ctx.beginPath(); ctx.moveTo(0, -Hh - mh); ctx.lineTo(3 + Math.sin(t * 4 + s.id) * 0.5, -Hh - mh + 0.8); ctx.lineTo(0, -Hh - mh + 1.6); ctx.fill();
      }
    }
    // fishing net over the side, its floats bobbing
    if (s.kind === 'pesca' && s.st === 'fish') { ctx.fillStyle = '#e8b83a'; for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.arc(L + 2 + k * 1.6, 2 + Math.sin(t * 2 + k) * 0.3, 0.45, 0, TAU); ctx.fill(); } }
    // moored: the line to the bollard
    if (!s.moving && (s.st === 'idle' || s.st === 'board' || s.st === 'unload' || s.st === 'prep')) { ctx.strokeStyle = 'rgba(200,184,144,0.7)'; ctx.lineWidth = 0.35; ctx.beginPath(); ctx.moveTo(-L + 0.5, -Hh); ctx.quadraticCurveTo(-L - 2, 0, -L - 4, -1); ctx.stroke(); }
    // damage: charred planks, water over the gunwale
    if (s.hp < s.maxHp * 0.5 && build >= 1) { ctx.fillStyle = 'rgba(30,20,15,0.35)'; ctx.fillRect(-L * 0.5, -Hh, L * 0.6, Hh); }
    if (s.burn > 0) { for (let k = 0; k < 3; k++) { const fx = -L * 0.4 + k * L * 0.4, fh = 3 + Math.sin(t * 9 + k * 2) * 1.2; ctx.fillStyle = k % 2 ? 'rgba(255,170,60,0.85)' : 'rgba(255,110,40,0.85)'; ctx.beginPath(); ctx.moveTo(fx - 1.2, -Hh); ctx.quadraticCurveTo(fx, -Hh - fh * 1.6, fx + 1.2, -Hh); ctx.fill(); } }
    if (flood > 30) { ctx.fillStyle = 'rgba(60,120,150,0.5)'; ctx.fillRect(-L, -Hh * 0.2, L * 2, Hh * 0.6 + 1); }
    ctx.restore();
    if (s.hurt > 0) { ctx.fillStyle = 'rgba(255,120,60,0.5)'; ctx.beginPath(); ctx.arc(sx, sy - 6, 5, 0, TAU); ctx.fill(); }
    if (nightF > 0.4 && build >= 1 && !raft) { const lx = sx + face * 6 * sc, ly = sy - 6 * sc; light(lx, ly, 26, 'warm', 0.6 * nightF); emisTorch.push(lx, ly); }
    if (raft && nightF > 0.4) { light(sx, sy - 3, 14, 'warm', 0.3 * nightF); }
    G.Fleets && G.Fleets.drawOver && G.Fleets.drawOver(ctx, s, sx, sy, t, sc, face);
  };
  // fish shoals glint under the waves
  Nv.drawWater = function (ctx, proj, t, view) {
    const S = G.S; if (!S.fish || !S.fish.length) return;
    for (const f of S.fish) {
      const p = proj(f.x, f.y, G.SEA); if (p[0] < view[0] || p[0] > view[2] || p[1] < view[1] || p[1] > view[3]) continue;
      const a = Math.min(1, f.n / 30);
      ctx.strokeStyle = `rgba(255,255,255,${0.25 * a})`; ctx.lineWidth = 0.6;
      for (let k = 0; k < 2; k++) { const r = ((t * 0.5 + k * 0.5 + f.id * 0.13) % 1); ctx.globalAlpha = (1 - r) * a; ctx.beginPath(); ctx.ellipse(p[0], p[1], 6 + r * 14, 3 + r * 7, 0, 0, TAU); ctx.stroke(); }
      ctx.globalAlpha = 1;
      for (let k = 0; k < 5; k++) {
        const ang = t * 0.8 + k * 1.3 + f.id; const x = p[0] + Math.cos(ang) * 7, y = p[1] + Math.sin(ang) * 3.5;
        if (Math.sin(t * 5 + k * 2 + f.id) > 0.75) { ctx.fillStyle = `rgba(230,245,255,${0.8 * a})`; ctx.fillRect(x - 1, y - 0.3, 2, 0.6); }
        else { ctx.fillStyle = `rgba(30,60,90,${0.35 * a})`; ctx.beginPath(); ctx.ellipse(x, y, 1.4, 0.6, ang, 0, TAU); ctx.fill(); }
      }
    }
  };

  // ------------------------------ save ------------------------------
  (G.saveHooks = G.saveHooks || []).push({
    save(out, r) {
      const S = G.S;
      out.ships = S.ships.map(s => Object.assign({}, s, { x: r(s.x, 2), y: r(s.y, 2), path: null, pi: 0, _ab: undefined, _abT: undefined, _sf: undefined })); // (the crew and the sail its picture keeps: the drawing's)
      out.fish = S.fish; out.seaRoutes = S.seaRoutes;
    },
    load(o) {
      const S = G.S;
      S.ships = o.ships || []; S.fish = o.fish || []; S.seaRoutes = o.seaRoutes || [];
      // ships reloaded mid-voyage recompute their course
      for (const s of S.ships) {
        s.path = null;
        // (a merchant of a save of before has no list of who sailed her voyage: it is who is aboard, as the game was saved — L-824)
        if (s.kind === 'mercante' && !Array.isArray(s.hands)) s.hands = s.tr ? (s.crew || []).filter(id => { const v = S.villagers.get(id); return v && v.aboard === s.id; }) : null;
        if (s.st === 'sail' && s.water) sailTo(s, s.water[0], s.water[1]);
        else if (s.st === 'return' || s.st === 'back' || s.st === 'back2') { const h = home(s); if (h && h.moor) sailTo(s, h.moor[0], h.moor[1]); }
        // (a hull adrift without the mark of the empty hull — a save of before L-807: the voyage that met it and left it cleared the
        // mark — drifts again; with nobody aboard and no voyage or fleet, it is the empty hull it was)
        if (s.st === 'deriva' && !s.ghost && !s.exp && !s.fleet && !(s.crew || []).some(id => { const v = S.villagers.get(id); return v && v.aboard === s.id; })) { s.ghost = 1; if (s.driftT === undefined) s.driftT = G.DAY_LEN * 0.5; }
        // (a ship of a voyage or a fleet is put back on course by its expedition or its admiral)
        else if (((s.st === 'out' && s.kind !== 'pesca') || s.st === 'go' || s.st === 'patrol') && !s.exp && !s.fleet) { s.st = 'idle'; }
        // (a ship waiting at the quay for its crew: who was on the way down when the game was saved is on the way down
        // again — the people's tasks are not in the save, and a load called the voyage off; L-190's rule)
        if (s.st === 'embark' && (s.tr || s.purpose) && !s.exp && !s.fleet && !s.army) {
          const h = home(s);
          for (const id of s.crew || []) { const v = S.villagers.get(id); if (h && h.quay && v && !v.captive && !v.aboard) G.Vg.setTask(v, { type: 'embark', ship: s.id, pri: 3.3, kind: 'embark', x: h.quay[0], y: h.quay[1] }); }
        }
      }
      Nv.reset();
    },
  });
})(window.G);
