'use strict';
// ============================================================
//  Cam3D: the eye behind the body. An orbit around a point at
//  the shoulders: turned by the mouse (left and right, up and
//  down, within limits), pulled in and out by the wheel, eased
//  so it never trembles. It turns only when the player turns it
//  (20b, D-368): no swing behind the back that would make a body
//  walked sideways go round in circles, no pitch pulled back —
//  only, if the player wants it, a gentle swing behind a body
//  walked straight ahead with the mouse left alone.
//  It never goes through what is solid — the ground, a house,
//  a wall: it slides in front of it at once, by the exact
//  distance (a sweep of a few rays, refined, not steps of 20 cm),
//  and drifts back out slowly when the way is clear again. Below
//  the sea it does not go. Under a roof, the walls, ceilings and
//  roof of the body's own building are no wall to it — the fourth
//  wall: what of them stands between is cut, C3.cutBoxes —, and
//  the room can be seen from over its ceiling when the player asks
//  (the «Vista da sala»); the lens is never narrower than 50°
//  across, whatever the screen (the interiors 2.0, D-730 to D-736).
//  Over the right shoulder or the left;
//  wider at a sprint. It holds a target (lock-on: the eye keeps
//  it in front, and the body steps round it — lockOn/unlock) and
//  aims over the shoulder (aim) for the bow of the second wave,
//  and it hands its pose to the transitions, which fly from the
//  god's eye to this one. Only the view: nothing here touches
//  the world.
// ============================================================
(function (G) {
  const W = G.W;
  const TAU = Math.PI * 2;
  const C3 = G.Cam3D = { yaw: 0, pitch: 0.26, dist: 4.8, cur: 4.8, fov: 58, lock: null, inside: false };
  // the player's choices (kept in this browser only)
  // (follow: the gentle swing behind a body walked straight ahead; padSens the stick's look; side the shoulder, 1 the right)
  const OPT = C3.OPT = { sens: 1, invertY: false, follow: true, fov: 58, dist: 4.8, smooth: 1, padSens: 1, touchSens: 1, side: 1 };
  try { const o = JSON.parse(localStorage.getItem('gotaf-cam3d') || 'null'); if (o && typeof o === 'object') for (const k in OPT) if (k in o && typeof o[k] === typeof OPT[k]) OPT[k] = o[k]; } catch (e) { }
  C3.saveOpt = () => { try { localStorage.setItem('gotaf-cam3d', JSON.stringify(OPT)); } catch (e) { } };
  // (out to 16 m: before a monument's front of 20 m and more, and in an arena of 20, the eye stands back to see it — it was 11)
  const PMIN = -1.05, PMAX = 1.2, DMIN = 1.4, DMAX = 16;
  C3.DMAX = DMAX;
  let piv = null, lookT = -1e9, zoomT = -1e9, fovNow = 58, clock = 0, poCap = 2; // (poCap: the orbit's highest tilt under a ceiling, eased)
  // (the target held, the aim, the shoulder as it is now, the time the eye last came in, a turn asked of it — recentre)
  let lockGet = null, lockPt = null, aiming = false, aimK = 0, shNow = 0.32, inT = -1e9, turnAsk = null;
  let talkK = 0, talkPt = null, talkVeto = 0; // (22a wave 2, D-644: the conversation's framing — how far in, the other's face; a talk the player took the eye from)
  G.worldHooks.push(() => { piv = null; C3.lock = null; C3.inside = false; trauma = 0; attend = null; lockGet = null; lockPt = null; aiming = false; aimK = 0; turnAsk = null; talkK = 0; talkPt = null; talkVeto = 0; talkS = { id: 0, s: 1 }; ladoK = 0; });
  // a blow taken (D-333): the eye shakes — the more the bigger the blow, fading in half a second — and, if what struck is out of
  // the picture and the mouse is left alone, it turns a while to bring it in beside the body. Only the eye: by the view's own
  // clock, no chance drawn (OPT.shake turns the shaking off)
  let trauma = 0, attend = null;
  OPT.shake = OPT.shake === undefined ? 1 : OPT.shake;
  C3.shake = function (k, src) {
    trauma = Math.min(1, Math.max(trauma, 0) + (k || 0.5));
    if (src && Number.isFinite(src.X)) attend = { X: src.X, Z: src.Z, t: 1.1 };
  };
  C3.trauma = () => trauma; // (for the proofs)

  C3.attach = function (pos, yaw) { C3.yaw = yaw; C3.pitch = 0.26; C3.dist = G.clamp(OPT.dist, DMIN, DMAX); C3.cur = C3.dist; piv = { X: pos.X, Y: pos.Y + 1.5, Z: pos.Z }; lookT = -1e9; fovNow = OPT.fov; lockGet = null; lockPt = null; C3.lock = null; aiming = false; aimK = 0; turnAsk = null; ladoK = 0; shNow = 0.32 * (OPT.side < 0 ? -1 : 1); freshIn(); };
  // the mouse turns it (pixels of movement) — not while a target is held: the eye keeps it in front
  C3.look = function (dx, dy) {
    lookT = clock; if (lockPt) { flick += dx; return; } // (held: the mouse's sideways push is kept for the fight's change of target — 20f, C3.flick)
    const k = 0.0028 * OPT.sens * (aiming ? 0.6 : 1); // (aiming, finer)
    C3.yaw += dx * k; C3.pitch = G.clamp(C3.pitch + dy * k * (OPT.invertY ? -1 : 1), PMIN, PMAX); turnAsk = null;
  };
  // the stick turns it (each axis -1 to 1 after its dead zone and curve; the frame's seconds): radians a second
  C3.lookPad = function (x, y, rdt) {
    if (!x && !y) return; lookT = clock; if (lockPt) { flick += x * 900 * rdt; return; }
    const k = 3.3 * OPT.padSens * (aiming ? 0.55 : 1) * rdt;
    C3.yaw += x * k; C3.pitch = G.clamp(C3.pitch + y * k * 0.62 * (OPT.invertY ? -1 : 1), PMIN, PMAX); turnAsk = null;
  };
  C3.zoom = function (dy) { C3.dist = G.clamp(C3.dist * Math.exp(dy * 0.0012), DMIN, DMAX); OPT.dist = C3.dist; zoomT = clock; };
  // the other shoulder (the eye goes over to it in a moment)
  C3.swap = function () { OPT.side = OPT.side < 0 ? 1 : -1; C3.saveOpt(); return OPT.side; };
  // back behind the body, quickly (the lock-on's key with nothing to hold, as in a game of swords)
  C3.recenter = function (yaw) { if (Number.isFinite(yaw)) turnAsk = yaw; };
  // a target held (lock-on, D-369): a person or a beast of the world (the eye follows it as the world has it; it is let go when
  // it is gone, dead, indoors or too far), a point { X, Y, Z } in metres, or a function giving one (or null: let go). The body
  // strafes round it (the controller is told by Modes: Avatar.input.lock); unlock lets it go
  C3.LOCK_FAR = 26; // (metres: past this from the body, a target held is let go)
  C3.lockOn = function (t) {
    const L = G.Space.TILE; let get = null;
    if (typeof t === 'function') get = t;
    else if (t && Number.isFinite(t.X) && Number.isFinite(t.Z)) { const p = { X: t.X, Y: Number.isFinite(t.Y) ? t.Y : G.Space.groundY(t.X, t.Z) + 1.2, Z: t.Z }; get = () => p; }
    else if (t && t.id && Number.isFinite(t.x)) {
      const id = t.id, beast = !!(G.S.animals && G.S.animals.get(id) === t);
      get = () => { const o = beast ? G.S.animals.get(id) : G.S.villagers.get(id); if (!o || o.dead || o.hp <= 0 || (o.inside && o.inside !== ((G.Possess && G.Possess.body()) || {}).inside) || o.aboard || o.ug || o.held) return null; // (indoors only in the body's own building: a fight in the tavern)
        const s = beast ? 0.7 : (G.People3D && G.People3D.look ? G.People3D.look(o).s : 1) * 1.15; const X = o.x * L, Z = o.y * L;
        return { X, Y: (o.inside && G.Avatar && G.Avatar.floorAt ? G.Avatar.floorAt(X, Z) : G.W.groundH(o.x, o.y) * G.Space.HM) + s, Z, id, beast }; }; // (one indoors over the floor of its storey)
    }
    if (!get) return false;
    const p = get(); if (!p) return false;
    lockGet = get; lockPt = p; C3.lock = () => lockPt; return true;
  };
  C3.unlock = function () { lockGet = null; lockPt = null; C3.lock = null; flick = 0; };
  // (the sideways push of the mouse or the right stick while a target is held, in the mouse's pixels, since the last asking — the
  // fight's change of target, 20f; read, it starts again from nothing)
  let flick = 0; C3.flick = () => { const f = flick; flick = 0; return f; };
  C3.locked = () => lockPt; // (the target held now, as this frame has it: { X, Y, Z, id? }, or null)
  // the aim over the shoulder (the bow of the second wave): closer, over the shoulder, a narrower lens; the body faces where the
  // eye looks. aimRay: the ray through the middle of the picture, where the reticle is
  C3.aim = function (on) { aiming = !!on; return aiming; };
  // the conversation (22a wave 2, D-644; SOCIEDADE §3.9): someone talking with the body, the body standing, the player's hands off
  // the eye — it comes in to the faces, a little over a metre off, the lens narrower, the look between the two; it never turns (the
  // yaw and the tilt stay the player's: the rule of D-368) and gives the eye back as soon as the body moves, the player looks or
  // zooms, or the talk ends. Only seen: it reads who talks with whom in the world, writes nothing of it
  C3.TALK_NEAR = 3.5; // (metres: the other this near the body)
  C3.talking = () => (talkK > 0.05 ? talkPt : null); // (the other's face while the eye is in for a talk, for the tests and the screen)
  // (who talks with the body: a word answered — the line of the hands' «talk», the society's verbs' «resposta» — never the hug's
  // arms nor a dance round it; the height of their face read once a talker, from the 3D's portrait of them)
  let talkS = { id: 0, s: 1 };
  function talkOf(body) {
    const S = G.S, av = S && S.avatar, id = av && (av.id || av.vid); if (!id || !S.villagers) return null; const L = G.Space.TILE;
    let best = null, bd = C3.TALK_NEAR;
    for (const o of S.villagers.values()) { const t = o.task; if (!t || t.kind !== 'talk' || t.id !== id || o.inside || o.aboard) continue;
      const X = o.x * L, Z = o.y * L, d = Math.hypot(X - body.X, Z - body.Z); if (d < bd) { bd = d; best = o; } }
    if (!best) return null; if (talkS.id !== best.id) talkS = { id: best.id, s: G.People3D && G.People3D.look ? G.People3D.look(best).s : 1 };
    return { X: best.x * L, Y: G.W.groundH(best.x, best.y) * G.Space.HM + 1.6 * talkS.s, Z: best.y * L, id: best.id };
  }
  // ------------------------------ the eye of the doorway (the wave B, B4 — D-1538; planos/interiores-3-onda-b.md §2.1) ------------------------------
  // Who stopped in the doorway of a home, facing in, saw the body's back: the eye 3,4 m behind it, in a room of 3,2. There the eye comes to the shoulder — C3.SOL: 0,95 m behind
  // the body, 0,60 m to the side the room is wider on, 1,50 m over the floor —, at the lens the game has out of doors, in half a second: the look one gives a room from its door,
  // and the eye the houses were composed for (qa/casa-olho.js). It never turns: the yaw and the tilt stay the player's (rule 974). A step, a hand on the eye, an aim, a target, a talk give it
  // back, and it does not come again until the body has left the doorway (as the talk's, talkOf). Only seen
  C3.SOL = { tras: 0.95, lado: 0.6, alto: 1.5, perto: 0.5, vem: 0.5, vai: 0.35 };
  const LARES = { hut: 1, house: 1, sobrado: 1, insula: 1, quarteirao: 1, barraco: 1 }, NFORA = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  let solK = 0, solE = null, solVeto = 0;
  C3.soleira = () => (solK > 0 && solE ? { k: solK, b: solE.id, E: solE.E.slice(), lado: solE.lado } : null); // (how far it has come, 0 to 1; where it stands; +1 the wide side at the look's right)
  // (the doorway the body is in — or null —: where the eye would stand; dentro: the body and the look both face in)
  function soleiraOf(o, body) {
    const p = o.p, e = p.entrance, n = e && NFORA[p.side || 'S']; if (!n || !LARES[o.b.type]) return null; const d = p.doors[e.door], w = d && p.walls[d.wall]; if (!w || (w.lv || 0) !== (o.lv || 0)) return null;
    const x = body.X - o.X0 - e.x, z = body.Z - o.Z0 - e.z; if (Math.abs(x * n[0] + z * n[1]) > C3.SOL.perto || Math.abs(x * n[1] - z * n[0]) > (e.w || 1) / 2 + 0.1) return null;
    const m = p.quadro && p.rooms[p.quadro.room] ? p.rooms[p.quadro.room] : roomAt(p, w.lv || 0, e.x - n[0] * 0.7, e.z - n[1] * 0.7, true), k = n[1] ? 0 : 1, c = k ? e.z : e.x; // (the look's right is (n1, −n0): along x for a door to the south or the north)
    const s = k ? -n[0] : n[1], dir = m ? (s > 0 ? m.r[k + 2] - c : c - m.r[k]) : 1, esq = m ? (s > 0 ? c - m.r[k] : m.r[k + 2] - c) : 0, lado = p.quadro ? (p.quadro.espelho ? -1 : 1) : dir >= esq ? 1 : -1;
    const Y = Math.max(body.Y, o.piso) + C3.SOL.alto, em = g => [body.X + n[0] * C3.SOL.tras + n[1] * g * lado, Y, body.Z + n[1] * C3.SOL.tras - n[0] * g * lado]; const olha = a => -Math.cos(a) * n[0] - Math.sin(a) * n[1];
    for (const f of [1, 0.6, 0.25]) { const E = em(C3.SOL.lado * f); if (!solid(E[0], E[1], E[2], true)) return { id: o.b.id, E, lado, dentro: olha(C3.yaw) > 0.75 && olha(body.yaw === undefined ? C3.yaw : body.yaw) > 0.6 }; } return null; // (in a lane with a wall at the shoulder, less aside; asked of what stands there, not of the room's box, whose slack shrinks with the glide in: the eye came, and left by itself a second later)
  }
  // (and who stopped a step before it, the door open: not in the building yet to the eye — L-179 —, its home is opened to this eye alone, from the plan there is, never one made)
  function limiar(body) {
    const S = G.S, L = G.Space.TILE, c = Math.cos(C3.yaw), s = Math.sin(C3.yaw); if ((body.speed || 0) >= 0.3 || !S) return null;
    for (const k of [0, 0.55]) { const x = (body.X + c * k) / L, z = (body.Z + s * k) / L; if (!W.inb(x, z)) continue; const b = S.buildings.get(S.occ[W.idx(x, z)]); if (!b || !b.built || !LARES[b.type] || !G.Interiors.has(b)) continue;
      const p = G.Space.planMade(b), e = p && p.ok && p.entrance; if (!e) continue; const d = p.doors[e.door], w = d && p.walls[d.wall]; if (!w) continue; const st = G.Interiors.doorState(b, d.id); if (!st || (st.state !== 'aberta' && st.state !== 'arrombada')) return null;
      return openTo({ b, p, lv: w.lv || 0 }, body, null); }
    return null;
  }
  // the arrival out of a photograph of the opening (js/passeio.js, D-1079): the body beside what it came to see, not before it — the eye m metres to its right, so that it
  // stands at a third of the picture and the throne is free beside its head —, until it takes a step or the player looks round; then the eye goes over to its own place, in LADO_S
  let lado = 0, ladoK = 0; C3.LADO_S = 2.2; C3.deLado = m => { lado = m; ladoK = m ? 1 : 0; };
  // (how far aside of what is d metres before it the eye stands to have it k of the half picture from the middle: under a roof, on a screen asp)
  C3.aoLado = (k, d, asp) => k * d * asp * Math.tan(Math.min(C3.FOV_MAX, lenteDe(asp) + C3.IN_FOV) * Math.PI / 360);
  C3.aiming = () => aiming;
  // (where the aim's ray meets what is drawn — the first point of it that is solid and not cut away (a wall the fourth wall takes
  // away is no target: what the reticle shows is past it), or the ground —, within d metres: { X, Y, Z, d } or null)
  C3.aimHit = function (d) {
    const r = C3.aimRay(); if (!r) return null; const L = G.Space.TILE;
    for (let s = 0.15; s <= (d || 80); s += 0.1) { const X = r.from[0] + r.dir[0] * s, Y = r.from[1] + r.dir[1] * s, Z = r.from[2] + r.dir[2] * s;
      if (!W.inb(X / L, Z / L)) return null; if ((solid(X, Y, Z, true) && !C3.inCut(X, Y, Z)) || Y <= G.Space.groundY(X, Z)) return { X, Y, Z, d: s }; }
    return null;
  };
  C3.aimRay = function () { const l = C3.last; if (!l) return null; const d = [l.at[0] - l.pos[0], l.at[1] - l.pos[1], l.at[2] - l.pos[2]]; const n = Math.hypot(d[0], d[1], d[2]) || 1; return { from: l.pos.slice(), dir: [d[0] / n, d[1] / n, d[2] / n] }; };
  // the look direction from yaw and pitch (pitch above 0 looks down)
  const fwd = (yaw, pitch) => [Math.cos(pitch) * Math.cos(yaw), -Math.sin(pitch), Math.cos(pitch) * Math.sin(yaw)];
  C3.fwd = () => fwd(C3.yaw, C3.pitch);

  // (the building the body is in. Not while the body is in an outer door's opening or a stride from it, its back to the street: it
  // is coming in or going out, and the building stays a building to the eye — L-179)
  const byOuterDoor = (inn, body) => { const p = inn.p, b = inn.b, L = G.Space.TILE;
    for (const h of p.holes) { const d = h.door >= 0 ? p.doors[h.door] : null; if (!d || !d.outer || h.kind === 'janela') continue; const w = p.walls[h.wall]; if (!w) continue;
      const len = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const X = b.x * L + w.a[0] + (w.b[0] - w.a[0]) * h.at / len, Z = b.y * L + w.a[1] + (w.b[1] - w.a[1]) * h.at / len;
      if (Math.hypot(body.X - X, body.Z - Z) < Math.max(0.7, h.w / 2 + 0.2)) return true; }
    return false; };
  // ------------------------------ the fourth wall (the interiors 2.0, D-655, D-730) ------------------------------
  // With the body under the roof of a building — its shell, an annex —, the eye keeps to the room's own volume (D-738): under its
  // ceiling — the slab of the storey over it, or the roof's underside where the room goes up to it — by C3.CEIL_GAP, and past its
  // walls by no more than C3.BEYOND (the thickness of the wall between it and the body, and a hand); over its storey's floor. The
  // wall it backs into is not drawn: the cut (C3.cutBoxes — the boxes the town's material, and the inside's, give way in:
  // Build3D.insideTick puts them first in its list), up to a little over the eye — the far walls and the ceiling drawn whole, the
  // outside seen only by the windows and the doors. Out over the roof, the sky, the sea and the hill's town stood over the far wall
  // and the room was a box seen from above (the owner's phone, an Egyptian tavern); shut in the room before the fourth wall, the eye
  // stood a hand from the back wall, the head half the picture (the agent D: a median of 0,88 m from the shoulder in a tavern's hall).
  // The ceiling a little over the body lowers the eye's tilt instead of bringing it in (the orbit's tilt under the ceiling, eased);
  // the player's tilt down is the look's, from where the eye is. The other buildings stop it — their rooms too —, the ground, the water.
  // · the yard is open sky: a body in it has the eye of out of doors, and the building is a building to it (L-1860);
  // · a storey under the ground — a cellar — keeps the room of before: the eye in its rooms, under the earth (its walls are earth);
  // · the building just left stays open to the eye while the eye is still through it (the line from the body to the eye crosses
  //   its lot): the eye comes out with the body, never thrown in to a wall in one frame.
  let room = null, eb = null, kept = null;
  // (the room of before, for a cellar: the building's own body as the feet have it — the shell, an annex, the yard on their storey:
  // Space.inBody, the one rule. The yard left out, the whole yard of a tavern or a pottery was wall to the eye, L-1860)
  function outRoom(X, Z) {
    const b = room.b, L = G.Space.TILE;
    return !G.Space.inBody(room.p.shell, room.lv || 0, X - b.x * L, Z - b.y * L);
  }
  // (a point of the lot under the roof: the shell, or an annex of the storey — not the yard, nor an annex that is open air between its
  // columns: a temple's portico, a peristyle. Taken for a room, the portico had no walls of its own and the eye was kept to those of the
  // nave behind: the body two strides out of it, the eye was thrown 2,9 m into its head — L-2636)
  function roofed(p, lv, x, z) {
    const sh = p.shell; if (sh.kind === 'round' ? Math.hypot(x - sh.cx, z - sh.cz) < sh.r : x > sh.r[0] && x < sh.r[2] && z > sh.r[1] && z < sh.r[3]) return true;
    return !!annexAt(p, lv, x, z, 0) && !roomAt(p, lv, x, z, true);
  }
  const annexAt = (p, lv, x, z, m) => (p.shell.annex || []).find(a => (a.lv || 0) === (lv || 0) && x > a.r[0] - m && x < a.r[2] + m && z > a.r[1] - m && z < a.r[3] + m);
  const roomAt = (p, lv, x, z, open) => p.rooms.find(m => (m.lv || 0) === (lv || 0) && !!m.open === !!open && x >= m.r[0] - 0.05 && x <= m.r[2] + 0.05 && z >= m.r[1] - 0.05 && z <= m.r[3] + 0.05);
  C3.EYE_FLOOR = 0.3; // (metres: the eye keeps over the floor of the body's storey, all over its building's lot)
  // (the storey of the eye while the body is on a flight — the plan's —: the one above from when the head comes to the slab it goes up through
  // — a hand under where the eye must stop under it —, whichever storey the feet are on. The world changes the storey at the top (Avatar's
  // flight): the head went through the slab a second and more before, up a stair as up a ladder, and down it a second and more after; the boom
  // started out of the room's volume, or was stopped by the edge of the hatch, and the eye sat in the head all that while — L-2529. null: off a flight)
  function andarDoOlho(inn, head) {
    const f = G.Avatar && G.Avatar.flight ? G.Avatar.flight() : null, p = inn.p; if (!f || f.b !== inn.b.id) return null;
    const s = p.stairs.find(q => q.id === f.s), up = s ? p.levels.find(q => q.lv === s.lv1) : null; if (!up) return null;
    return head > G.Space.plinth(inn.b).y0 + up.y - (up.slab || 0.2) - 0.02 - C3.CEIL_GAP - 0.12 ? s.lv1 : s.lv0;
  }
  // (a point of a storey that is the roof, under the sky: a terrace, but for the room built on it)
  const aoCeu = (p, lv, x, z) => { const l = p.levels.find(q => q.lv === lv); return !!l && l.kind === 'terraco' && !roomAt(p, lv, x, z); };
  // (a storey open to the hall below — a gallery, a loft with no floor before it —: its room to the eye is the whole hall's, over the rail —
  // kept to the strip of the gallery, the eye came in to 1,9 m —: the room of the foot of its flight with it)
  function vao(p, lv, r) {
    const l = p.levels.find(q => q.lv === lv); if (!l || (l.kind !== 'galeria' && l.kind !== 'jirau')) return r; const s = p.stairs.find(q => q.lv1 === lv && q.kind !== 'degraus'); if (!s || G.Space.cellIn(p, lv, s.a[0], s.a[1]) !== G.Interiors.CELL.VOID) return r; // (open height over the foot of its flight, whichever way it comes up: a hatch in the loft's own boards had the eye kept to the strip, half a metre from the head on the ladder)
    const m = roomAt(p, s.lv0, s.a[0], s.a[1]); return m ? [Math.min(r[0], m.r[0]), Math.min(r[1], m.r[1]), Math.max(r[2], m.r[2]), Math.max(r[3], m.r[3])] : r;
  }
  // (the building open to the eye, with what the cut needs of it: its storey's floor and ceiling in the world's metres, the room the
  // body is in — the plan's —, the lot)
  function openTo(inn, body, was) {
    const b = inn.b, p = inn.p, L = G.Space.TILE; const l = p.levels.find(q => q.lv === inn.lv) || p.levels[0] || { y: 0, h: 2.6 };
    const y0 = G.Space.plinth(b).y0; const x = body.X - b.x * L, z = body.Z - b.y * L;
    // (a court inside the shell — open to the sky, its rooms round it —: its own walls keep the eye, not those of the room just left)
    // (a terrace, come up to on its flight: no ceiling and no walls — the sky —, but the line to the body)
    const ceu = aoCeu(p, inn.lv, x, z); const rm = ceu ? null : roomAt(p, inn.lv, x, z) || roomAt(p, inn.lv, x, z, true), rr = rm ? vao(p, inn.lv, rm.r) : null;
    // (the floor: the storey's — or where the feet are, if lower: on the steps up through a podium inside the walls, the body stood
    // over a metre under its storey's floor, and the whole lot was floor over its head — the temple#5087 of the metropole)
    // (the ceiling: the storey's height, or the slab of the storey over it, or — the top one — under the roof's lowest band, as the
    // eye's own solid has it (planSolid: the roof from a hand under its underside): in the paço#7815 the roof hung 0,8 m under the
    // throne room's height, and over the room it was a lid the cut left)
    const up = p.levels.filter(q => q.y > l.y + 0.05).sort((a, c) => a.y - c.y)[0]; let top = l.y + (l.h || 2.6);
    if (up) top = Math.min(top, up.y - (up.slab || 0.2) - 0.02); else if (p.shell.kind !== 'aberta' && p.shell.eave > 0) top = Math.min(top, p.shell.eave - 0.6);
    // (the room's box the eye keeps to — the plan's room the body is in, else inside the shell's walls —, and the ceiling of the slab
    // over the storey, where there is one: as the eye's own solid has it, planSolid)
    const sh = p.shell; const t = sh.t || 0.3; const box = ceu ? [-1e4, -1e4, 1e4, 1e4] : rr ? rr : (was && was.b === b && was.rm) ? was.rm : sh.kind === 'round' ? [sh.cx - sh.r + t, sh.cz - sh.r + t, sh.cx + sh.r - t, sh.cz + sh.r - t] : sh.r ? [sh.r[0] + t, sh.r[1] + t, sh.r[2] - t, sh.r[3] - t] : [0, 0, b.w * L, b.h * L];
    // (and over the hatch of that slab — the hole a flight comes up through; an open height keeps the slab's, its gallery round it —, the storey over it: its own slab
    // over, or its height — the body on the flight had its head over the slab, and the eye was inside its own pivot)
    const up2 = up && p.levels.filter(q => q.y > up.y + 0.05).sort((a, c) => a.y - c.y)[0];
    // (the room's own ceiling, as G.Sala3D has it — its storey's height, less a slab over all of it —: a hall two storeys high goes on over the
    // ceiling the eye keeps under, and its walls with it)
    let alto = l.h || 2.6; if (rm) { const r = rm.r; for (const q of p.levels) if (q.y > l.y + 0.5 && q.area) for (const a of q.areas || [q.area]) if (a[0] < r[0] + 0.15 && a[1] < r[1] + 0.15 && a[2] > r[2] - 0.15 && a[3] > r[3] - 0.15) alto = Math.min(alto, q.y - (q.slab || 0) - l.y); }
    return { b, p, alto: rm || !(was && was.b === b) ? y0 + l.y + alto : was.alto, lv: inn.lv, y0, piso: y0 + l.y, fy: Math.min(y0 + l.y, body.Y), fc: ceu ? 1e4 : y0 + Math.max(l.y + 1.9, top), ceu, lance: !!inn.lance, ceilUp: up ? y0 + up.y - (up.slab || 0.2) - 0.02 : null, lyMin: y0 + l.y + 1.9,
      upLv: up ? up.lv : null, upTop: up ? (up2 ? y0 + up2.y - (up2.slab || 0.2) - 0.02 : null) : null, upMin: up ? y0 + up.y + 1.9 : null,
      rm: rr || (!ceu && was && was.b === b ? was.rm : null), box, X0: b.x * L, Z0: b.y * L, X1: (b.x + b.w) * L, Z1: (b.y + b.h) * L };
  }
  // (does the line from the body to the eye cross a building's lot — the eye still through it)
  function through(o, A, P) {
    let t0 = 0, t1 = 1; const d = [P[0] - A.X, P[2] - A.Z]; const lo = [o.X0 - 0.3, o.Z0 - 0.3], hi = [o.X1 + 0.3, o.Z1 + 0.3], a = [A.X, A.Z];
    for (let k = 0; k < 2; k++) { if (Math.abs(d[k]) < 1e-9) { if (a[k] < lo[k] || a[k] > hi[k]) return false; continue; }
      let u = (lo[k] - a[k]) / d[k], v = (hi[k] - a[k]) / d[k]; if (u > v) { const w = u; u = v; v = w; } t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) return false; }
    return true;
  }
  C3.CEIL_GAP = 0.2; C3.BEYOND = 0.65; // (metres: the eye a hand under the ceiling; past the room's walls no further than this)
  // (the ceiling over a point of the open building, world metres: the slab of the storey over it; the top storey's, the roof's
  // underside — the band the eye's solid has under the roof (planSolid) —; out of the shell, the shell's edge's nearest — the eaves:
  // the storey's lowest there dropped the eye backing out past a wall by a metre in a frame)
  // (of the building just left, as much higher as the body has climbed since its floor — a slope at the door —: held under the ceiling of a
  // room two metres below the feet, the boom ran down into the lintel and the eye came in 1,4 m in a frame, the armazém#23631 — L-2636)
  const ceilAt = (o, X, Z, noHole) => ceilOf(o, X, Z, noHole) + (o === kept ? o.sobe || 0 : 0);
  const inShell = (sh, x, z, m) => (sh.kind === 'round' ? Math.hypot(x - sh.cx, z - sh.cz) < sh.r + m : !!sh.r && x > sh.r[0] - m && x < sh.r[2] + m && z > sh.r[1] - m && z < sh.r[3] + m);
  function ceilOf(o, X, Z, noHole) {
    const p = o.p, sh = p.shell; let x = X - o.X0, z = Z - o.Z0;
    if (sh.kind === 'round') { const dx = x - sh.cx, dz = z - sh.cz, d = Math.hypot(dx, dz), m = sh.r - 0.01; if (d > m) { x = sh.cx + dx * m / d; z = sh.cz + dz * m / d; } }
    else if (sh.r) { x = G.clamp(x, sh.r[0] + 0.01, sh.r[2] - 0.01); z = G.clamp(z, sh.r[1] + 0.01, sh.r[3] - 0.01); }
    if (o.ceilUp !== null) { const c = G.Space.cellIn(p, o.upLv, x, z), C = G.Interiors.CELL;
      if (noHole || c !== C.HATCH) return Math.max(o.lyMin, o.ceilUp); // (an open height under a gallery: the eye over the gallery's floor had its slab between it and the body, L-1872)
      return Math.max(o.upMin, o.upTop !== null ? o.upTop : o.y0 + roofIn(p, x, z) - 0.3); } // (over the slab's hole)
    return Math.max(o.fc, o.y0 + roofIn(p, x, z) - 0.3);
  }
  // (a point under the shell's roof or its eaves — m past its walls —, not over the yard: the open sky)
  const underRoof = (o, X, Z, m) => inShell(o.p.shell, X - o.X0, Z - o.Z0, m);
  // (how far a point stands out of the room's box, along the ground, metres)
  const outOfBox = (o, X, Z) => { const r = o.box, x = X - o.X0, z = Z - o.Z0; return Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3])); };
  // (the room's volume to the eye: over the floor of its storey (all over the lot), under its ceiling, never further out of its walls
  // than C3.BEYOND — the building just left, only under its ceiling: the eye comes out with the body. allowH, allowV: what a body
  // come into a room gives the eye that was out of it, shrinking — it glides in, never thrown in a frame)
  let allowH = 0, allowV = 0, boxKey = '', distNow = 0;
  // (how high the boom of the frame before went, drawn out to the distance asked — the tilt under a new ceiling is taken there, not where a wall
  // stopped the eye: looked down on from over a hatch, the eye two metres off fell 0,64 m in the frame its storey changed — L-2529)
  const fimDe = l => (l.cur > 0.3 ? Math.max(l.pos[1], l.piv[1] + Math.max(0, l.pos[1] - l.piv[1]) / l.cur * Math.max(l.cur, distNow)) : l.pos[1]);
  function openSolid(X, Y, Z) {
    const o = eb, S = G.S, L = G.Space.TILE; const x = X / L, y = Z / L; const lot = W.inb(x, y) && S.occ[W.idx(x, y)] === o.b.id;
    if (o !== kept) { if (outOfBox(o, X, Z) > C3.BEYOND + allowH) return true; if (Y > ceilAt(o, X, Z) - C3.CEIL_GAP + allowV) return true; }
    else if (lot && underRoof(o, X, Z, 0.5) && Y > ceilAt(o, X, Z) - C3.CEIL_GAP + allowV) return true; // (the building just left: its ceiling only under its roof — over its yard, the sky: the eye was brought in 0,6 m in a frame there)
    if (!lot) return null;
    return Y < o.fy + C3.EYE_FLOOR;
  }
  // (for the proofs and the verifier: the eye's highest at a point — the ceiling less the gap, and what is left of a glide in —, or
  // null with no building open to it)
  C3.ceilAt = (X, Z) => (eb ? ceilAt(eb, X, Z) - C3.CEIL_GAP + allowV : null);
  C3.roomBox = () => (eb ? { box: eb.box, X0: eb.X0, Z0: eb.Z0, out: (X, Z) => outOfBox(eb, X, Z), allow: solE ? Math.max(allowH, outOfBox(eb, solE.E[0], solE.E[2]) - C3.BEYOND) : allowH, glide: allowV, kept: eb === kept } : null); // (and as far out as the eye of the doorway stands, while it is there: no further)
  // what stops the eye: the ground (and the water's face), the bodies of buildings, walls — and, with the body indoors, only the
  // floor of its storey there (the fourth wall), or, in a cellar, the outside of its rooms. all: nothing open to the eye — what is
  // drawn before the cut (C3.solidAll: who is seen through a wall, the proofs of the eye)
  function solid(X, Y, Z, all) {
    if (!all && eb) { const r = openSolid(X, Y, Z); if (r !== null) return r; }
    if (room && outRoom(X, Z)) return true;
    const S = G.S; const L = G.Space.TILE, H = G.Space.HM; const x = X / L, y = Z / L;
    if (!W.inb(x, y)) return Y < G.SEA * H + 0.3;
    if (Y < W.hAt(x, y) * H + 0.3) return true;
    if (Y < G.Space.stoneTop(X, Z) + 0.2) return true; // (a boulder)
    const i = W.idx(x, y);
    if ((S.type[i] <= G.T.SEA || S.type[i] === G.T.RIVER) && !(S.dry && S.dry[i]) && Y < W.waterH(x, y) * H + 0.25) return true;
    // (a wall is its own stones, a gate has its passage: the shape the drawing puts there)
    if (S.wall[i] && S.wall[i] !== 3 && G.Build3D) return G.Build3D.wallSolid(X, Y, Z, 0.2);
    // (a building whose plan is made: its walls, floors, roof and shut doors as the plan has them — the eye comes in by an
    // open door and stands in its rooms)
    { const b = S.occ[i] && S.buildings.get(S.occ[i]); const r = b ? planSolid(b, X, Y, Z) : null; if (r !== null) return r; }
    const top = G.Build3D ? G.Build3D.heightAt(i) : 0;
    if (top > 0 && Y < W.maxH(Math.floor(x), Math.floor(y), 1, 1) * H + top + 0.6) {
      const b = S.occ[i] && S.buildings.get(S.occ[i]);
      // (a house is a box a little inside its tile: the eye may stand in the street right next to it)
      if (b) { const m = 0.08; const lx = x - b.x, ly = y - b.y; if (lx < m || ly < m || lx > b.w - m || ly > b.h - m) return false; } // (the walls stand 0.35 m inside the lot)
      return true;
    }
    return false;
  }
  C3.solid = solid;
  C3.solidAll = (X, Y, Z) => solid(X, Y, Z, true);
  // (the building open to the eye now — { b, lv, kept: the one just left, fy, fc: its storey's floor and ceiling } — or null)
  C3.open = () => (eb ? { b: eb.b, lv: eb.lv, kept: eb === kept, fy: eb.fy, fc: eb.fc } : null);
  // a point in a building with a plan made: null (no plan: the old box), else solid or not — in the walls, a piece of
  // furniture, a shut door, a storey's slab, the roof, under a floor (the rows of seats on it too), over the ground inside a
  // cellar, in the stone of its form where the plan has no room; free in its rooms, its open doors, the hall's height where no
  // storey is, the sky over its roof — over an open ground, the sky
  function planSolid(b, X, Y, Z) {
    const Sp = G.Space; const p = Sp.planMade ? Sp.planMade(b) : null; if (!p || !p.ok || !p.grid) return null;
    const L = Sp.TILE, x = X - b.x * L, z = Z - b.y * L, y = Y - Sp.plinth(b).y0; const sh = p.shell;
    // (the stone of a building drawn by its form where the plan has no room — the rows of a cávea, the drum, the substructure:
    // the plan of a monument lays only what is walked in it (D-093), and the eye went through the rows of the Colosseum)
    const stone = () => !!(G.Build3D && G.Build3D.stoneAt && G.Build3D.stoneAt(b, X, Y, Z));
    const inShell = sh.kind === 'round' ? Math.hypot(x - sh.cx, z - sh.cz) < sh.r : x > sh.r[0] && x < sh.r[2] && z > sh.r[1] && z < sh.r[3];
    const annex = !inShell && (sh.annex || []).find(a => x > a.r[0] && x < a.r[2] && z > a.r[1] && z < a.r[3]);
    if (!inShell && !annex) return stone(); // (the yard, the street: open — but for the form's stone there)
    // (another building's rooms, while the body is in one: closed — the eye stops at its walls; only the body's own is open to it)
    if (eb && b !== eb.b) return annex ? y < floorOf(p, annex.lv) + (annex.h || 2.2) + 0.6 : y < roofIn(p, x, z) + 0.7;
    if (annex) { const h = floorOf(p, annex.lv) + (annex.h || 2.2); return y > h - 0.05 && y < h + 0.6; } // (an annex's room under its lean-to: its height from its storey's floor, up on a temple's podium)
    const lv = p.levels.slice().sort((a, c) => a.y - c.y); let l = null; for (const q of lv) if (y >= q.y - 0.02) l = q;
    const C = G.Interiors.CELL;
    // (the hole a flight comes up through, in a storey's floor — its hatch, an open height —: where the head of one climbing it
    // passes, and the eye with it — L-180; a flight that goes up from a storey stands on its floor)
    const hole = q => { const hc = Sp.cellIn(p, q.lv, x, z); return hc === C.HATCH || hc === C.VOID; };
    const fy = l ? l.y + (G.Interiors.hAt ? G.Interiors.hAt(p, l.lv, x, z) : 0) : 0; // (on the rows of seats, their top)
    if (!l || (y < fy + 0.06 && !(l !== lv[0] && hole(l)))) return true; // (in a floor, under the lowest)
    // (over a cellar's ground the earth: the eye stays under it)
    if (l.y < 0 && y < 0 && Y > W.hAt(X / L, Z / L) * G.Space.HM - 0.05) return true;
    const up = lv.find(q => q.y > l.y + 0.05);
    const roofed = sh.kind !== 'aberta'; // (an open ground has no roof to keep under: the sky — it had a band of roof at its eave, 0)
    // (over the storey's rooms: a storey above — its slab, but for its hole —, or the roof)
    if (y > l.y + l.h + 0.02) { if (up && y > up.y - (up.slab || 0.2) - 0.02) return !hole(up); if (!up) { if (!roofed) return stone(); const r = roofIn(p, x, z); return y > r - 0.3 && y < r + 0.7; } }
    const c = Sp.cellIn(p, l.lv, x, z);
    if (c === C.WALL) { const t = wallTop(p, l.lv, x, z); return !t || y < l.y + t + 0.1; } // (to its own top: a parapet of 0.9 m is no wall of the storey's height)
    if (c === C.SOLID) return y < l.y + 1.0;
    if (c === C.LOW) return y < l.y + 0.5;
    if (c === C.DOOR) { const e = Sp.planEntry && Sp.planEntry(b.id); const n = p.grid.n, cs = p.grid.cs; const a = e && e.doors && e.doors[l.lv]; const k = a ? a[Math.floor(z / cs) * n + Math.floor(x / cs)] : 0;
      return k > 0 && !(G.Interiors.doorState(b, k - 1) && G.Interiors.doorState(b, k - 1).state === 'aberta') && y < l.y + 2.1; }
    if (!up && roofed) { const r = roofIn(p, x, z); if (y > r - 0.3) return y < r + 0.7; }
    if (c === C.OUT || c === C.VOID) return stone();
    return false;
  }
  const floorOf = (p, lv) => { const l = p.levels.find(q => q.lv === (lv || 0)); return l ? l.y : 0; };
  // (the top of the walls of a storey on its cells, over its floor — 0 where none of its walls is: the plan's walls laid on its
  // grid, once a plan; a cell a wall marks gets its height, the parapet's 0.9 m, the storey's wall its own)
  const tops = new WeakMap();
  function wallTop(p, lv, x, z) {
    let m = tops.get(p); if (!m) tops.set(p, m = {});
    let g = m[lv]; const n = p.grid.n, cs = p.grid.cs;
    if (!g) { g = m[lv] = new Float32Array(n * n);
      for (const w of p.walls) { if (w.lv !== lv || !(w.h > 0)) continue; const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1]; const k1 = Math.max(1, Math.ceil(Math.hypot(dx, dz) / (cs / 2))); const r = (w.t || 0.2) / 2 + cs;
        for (let k = 0; k <= k1; k++) { const px = w.a[0] + dx * k / k1, pz = w.a[1] + dz * k / k1;
          for (let cz = Math.max(0, Math.floor((pz - r) / cs)); cz <= Math.min(n - 1, Math.floor((pz + r) / cs)); cz++) for (let cx = Math.max(0, Math.floor((px - r) / cs)); cx <= Math.min(n - 1, Math.floor((px + r) / cs)); cx++) { const i = cz * n + cx; if (w.h > g[i]) g[i] = w.h; } } } }
    const cx = Math.floor(x / cs), cz = Math.floor(z / cs); return cx < 0 || cz < 0 || cx >= n || cz >= n ? 0 : g[cz * n + cx];
  }
  // (the roof's underside over a point of a plan — Interiors' roofY in the lot's frame, a hand under the outside's slopes)
  function roofIn(p, x, z) {
    const sh = p.shell, R = sh.roof || {}; if (!R.h || R.kind === 'plano') return sh.eave;
    if (sh.kind === 'round') return sh.eave + R.h * Math.max(0, 1 - Math.hypot(x - sh.cx, z - sh.cz) / sh.r) - 0.25;
    const O = sh.r; const az = R.along === 'z'; const um = az ? (O[1] + O[3]) / 2 : (O[0] + O[2]) / 2, vm = az ? (O[0] + O[2]) / 2 : (O[1] + O[3]) / 2, hu = az ? (O[3] - O[1]) / 2 : (O[2] - O[0]) / 2, hv = az ? (O[2] - O[0]) / 2 : (O[3] - O[1]) / 2;
    const u = az ? z : x, v = az ? x : z; const across = Math.abs(v - vm) / hv, end = R.kind === 'quatro-aguas' ? (Math.abs(u - um) - (hu - hv)) / hv : -1;
    return Math.max(sh.eave, sh.eave + R.h * (1 - Math.max(across, end)) - 0.25);
  }
  // how far the eye can go from a point along a direction before something solid: marched in steps of 25 cm and, at the first
  // solid one, refined between it and the last clear one to a few millimetres — the distance is the world's, not a step's (L-1140)
  function cast(X, Y, Z, d, want, ox, oy, oz) {
    const st = 0.25; let s = 0.12, last = 0;
    const hit = q => solid(X + ox - d[0] * q, Y + oy - d[1] * q, Z + oz - d[2] * q);
    for (; ; s += st) {
      const q = Math.min(s, want);
      if (hit(q)) { let lo = last, hi = q; for (let k = 0; k < 7; k++) { const m = (lo + hi) / 2; if (hit(m)) hi = m; else lo = m; } return lo; }
      last = q; if (q >= want) return want;
    }
  }
  // the eye's sweep: the boom and four rays round it, a hand to each side and up and down — a sphere of the eye's size, as the
  // games of a camera behind the shoulder sweep it —, the nearest of them less a margin
  const PROBE = [[0, 0], [0.16, 0], [-0.16, 0], [0, 0.11], [0, -0.11]];
  function reach(p, d, want) {
    const rx = -Math.sin(C3.yaw), rz = Math.cos(C3.yaw); let m = want;
    for (const [a, u] of PROBE) { const r = cast(p.X, p.Y, p.Z, d, m + 0.2, rx * a, u, rz * a); if (r - 0.2 < m) m = r - 0.2; if (m <= 0.35) return 0.35; }
    return Math.max(0.35, Math.min(want, m));
  }
  C3.reach = (p, d, want) => reach(p, d, want); // (for the proofs: the free length along a direction)
  // (the shoulder's own way out from the pivot, sideways: never into a wall beside the head)
  function sideFree(p, s) {
    if (!s) return 0; const rx = -Math.sin(C3.yaw), rz = Math.cos(C3.yaw); const sg = Math.sign(s); const d = [-rx * sg, 0, -rz * sg];
    return sg * Math.max(0, Math.min(Math.abs(s), cast(p.X, p.Y, p.Z, d, Math.abs(s) + 0.15, 0, 0, 0) - 0.15));
  }
  // ------------------------------ the lens, the «Vista da sala», the cut, the weave ------------------------------
  C3.SIDE_FOV = 50; C3.FOV_MAX = 100; C3.IN_FOV = 10; // (degrees: the least across, the most up and down, the more under a roof)
  C3.IN_DIST = 3.4; // (metres: under a roof the eye no farther than this from the shoulder — the player's nearer, kept)
  let inK = 0;
  // the «Vista da sala» (D-655, D-731, D-739): asked by the player — the action 'vista', its key and its button —, the eye goes to a
  // corner of the room, a hand under its ceiling — the free corner that sees the most of the room's floor (the plan's, with what stands
  // on it), the farther from the body of two that see as much —, and looks at the room's middle with the lens as wide as the room's
  // four corners need (up to C3.FOV_MAX); asked again, back to the shoulder. Never over the ceiling, never by itself, only under a roof
  // (out of it, it ends); it writes neither the yaw nor the player's tilt (the rule 124). Over the roof, the room was a box seen from
  // above with the sky, the sea and the town over its far wall
  C3.VISTA = { inset: 0.35, k: 3.5 };
  let vistaOn = false, vistaK = 0, vistaMemo = null;
  C3.vista = function (on) { vistaOn = on === undefined ? !vistaOn : !!on; if (vistaOn && !(eb && eb !== kept)) vistaOn = false;
    if (vistaOn) { vistaMemo = null; const q = C3.last ? C3.last.body : null; if (q && vistaPoseOf(eb, { X: q[0], Z: q[2] }).none) vistaOn = false; } return vistaOn; }; // (a room with no free corner: none)
  C3.vistaOn = () => vistaOn; C3.vistaK = () => vistaK; C3.vistaPose = () => vistaMemo; // (for the proofs: { E, A, fov, seen } of the corner)
  C3.under = () => !!(eb && eb !== kept); // (the body under a roof the eye is open to: the screen by the place, the vista's button)
  let aspNow = 16 / 9; // (the screen's proportion, as the last frame had it)
  const lenteDe = asp => Math.max(OPT.fov, Math.min(C3.FOV_MAX, 2 * Math.atan(Math.tan(C3.SIDE_FOV * Math.PI / 360) / asp) * 180 / Math.PI)); // (the lens at rest, out of doors, on a screen of that proportion)
  // (the corner of the vista, for the room the body is in: of the room's four, a hand in from its walls, a hand under its ceiling, the
  // one whose line to the most of the room's floor — points 0,4 m apart, a hand over it — crosses nothing drawn; the look at the
  // room's middle; the lens up and down as wide as the three far corners of its floor need, across as the screen is)
  const clear = (E, T) => { const d = [T[0] - E[0], T[1] - E[1], T[2] - E[2]]; const n = Math.hypot(d[0], d[1], d[2]); for (let s = 0.15; s < n - 0.25; s += 0.2) if (solid(E[0] + d[0] * s / n, E[1] + d[1] * s / n, E[2] + d[2] * s / n, true)) return false; return true; };
  function vistaPoseOf(o, body) {
    const r = o.box; const key = o.b.id + ':' + o.lv + ':' + r.join(',') + ':' + aspNow.toFixed(2);
    if (vistaMemo && vistaMemo.key === key) return vistaMemo; if (o.ceu) return (vistaMemo = { key, none: true });
    let best = null; const sx = Math.max(0.4, (r[2] - r[0]) / 9), sz = Math.max(0.4, (r[3] - r[1]) / 9);
    // (the doors of the storey, along their openings — a corner by one has its leaf in the picture: the solid of the plan has an open
    // door free, and the leaf swung into the corner of the Egyptian tavern filled half the picture)
    const dp = []; for (const d of o.p.doors) { const w = o.p.walls[d.wall]; if (!w || (w.lv || 0) !== (o.lv || 0)) continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1;
      for (const t of [d.at - d.w / 2, d.at, d.at + d.w / 2, d.at + d.w]) { const u = G.clamp(t, 0, L) / L; dp.push([w.a[0] + (w.b[0] - w.a[0]) * u, w.a[1] + (w.b[1] - w.a[1]) * u]); } }
    for (const [i, j] of [[0, 1], [2, 1], [0, 3], [2, 3]]) for (const IN of [C3.VISTA.inset, 2 * C3.VISTA.inset]) {
      const X = o.X0 + r[i] + (i === 0 ? IN : -IN), Z = o.Z0 + r[j] + (j === 1 ? IN : -IN); const E = [X, ceilAt(o, X, Z, true) - C3.CEIL_GAP - 0.05, Z]; // (under its storey's own ceiling: over an open height, the way there crossed the slab)
      if (solid(E[0], E[1], E[2], true) || E[1] < o.fy + 1.6) continue; // (a corner in a wall, a piece, a flight; a ceiling too low)
      let n = 0, m = 0; for (let x = r[0] + sx / 2; x < r[2]; x += sx) for (let z = r[1] + sz / 2; z < r[3]; z += sz) { m++; if (clear(E, [o.X0 + x, o.fy + 0.15, o.Z0 + z])) n++; }
      const byDoor = dp.some(q => Math.hypot(q[0] - (X - o.X0), q[1] - (Z - o.Z0)) < 1.3);
      const sc = n / Math.max(1, m) + 0.004 * Math.hypot(X - body.X, Z - body.Z) - (byDoor ? 0.6 : 0);
      if (!best || sc > best.sc) best = { sc, E, seen: n / Math.max(1, m) };
      break; // (the nearer the corner the better: the inset twice only where the first is not clear)
    }
    if (!best) { vistaMemo = { key, none: true }; return vistaMemo; }
    const A = [o.X0 + (r[0] + r[2]) / 2, o.fy + 0.7, o.Z0 + (r[1] + r[3]) / 2], E = best.E;
    let f = [A[0] - E[0], A[1] - E[1], A[2] - E[2]]; const fl = Math.hypot(f[0], f[1], f[2]) || 1; f = f.map(q => q / fl);
    let rt = [-f[2], 0, f[0]]; const rl = Math.hypot(rt[0], rt[2]) || 1; rt = rt.map(q => q / rl); const up = [rt[1] * f[2] - rt[2] * f[1], rt[2] * f[0] - rt[0] * f[2], rt[0] * f[1] - rt[1] * f[0]];
    let need = 0; for (const [i, j] of [[0, 1], [2, 1], [0, 3], [2, 3]]) { const d = [o.X0 + r[i] - E[0], o.fy - E[1], o.Z0 + r[j] - E[2]]; if (Math.hypot(d[0], d[2]) < 1.2) continue; const df = Math.max(0.2, d[0] * f[0] + d[1] * f[1] + d[2] * f[2]);
      need = Math.max(need, Math.abs(d[0] * up[0] + d[1] * up[1] + d[2] * up[2]) / df, Math.abs(d[0] * rt[0] + d[2] * rt[2]) / df / aspNow); }
    const fov = G.clamp(2 * Math.atan(need * 1.06) * 180 / Math.PI, 40, C3.FOV_MAX);
    vistaMemo = { key, E, A, fov, seen: best.seen }; return vistaMemo;
  }
  // the cut (D-655, D-730, D-738): the boxes of the open building that give way to the eye — [x0, y0, z0, x1, y1, z1], world metres —,
  // from its storey's floor up to a little over the eye and the head (the wall over them drawn: no sky over the cut), inside its lot
  // (and its eaves): the walls of the body's room and of the shell that the eye stands past, a slab each; what stands on the line
  // from the eye to a little short of the body (C3.CUT_NEAR), as wide as the shoulder and a hand — not in the vista, whose corner is
  // inside the room. Build3D.insideTick puts them first in its list (the town's material and the inside's give way there); the
  // furniture by the body and beyond it is never in them
  C3.CUT_MAX = 6; C3.CUT_NEAR = 0.45; C3.CUT_W = 0.75; C3.CUT_SPAN = 1.3; // (metres: the shell's wall cut so far each way of the eye)
  const NONE = []; let cuts = NONE, keeps = NONE;
  C3.cutBoxes = () => cuts;
  // (another hand places the camera a while — the film of the tour, js/passeio.js —: nothing is cut for an eye that is not there, the body whole)
  C3.solta = function () { cuts = keeps = NONE; fade = 0; vistaOn = false; };
  // (the pieces the body sits on and uses — the one it is seated on, and every piece of its storey a stride from it: the stool, the
  // table at it, the bench —, as boxes over their tops by a hand and a little more for what stands on them: the furniture's and the
  // decoration's material is never cut by the eye, and in its boxes these never go into the weave either — L-1872, Build3D's M3FADE)
  C3.KEEP_NEAR = 0.6; C3.keepBoxes = () => keeps;
  function keepFor(o, body) {
    const p = o.p, l = p.levels.find(q => q.lv === o.lv) || { y: 0 }, y = o.y0 + l.y, x = body.X - o.X0, z = body.Z - o.Z0;
    const sn = G.Avatar && G.Avatar.seatNow ? G.Avatar.seatNow() : null; const on = sn && sn.b === o.b.id ? sn.it : null; const out = [];
    for (const it of p.items) { if ((it.lv || 0) !== (o.lv || 0) || !it.r) continue; const r = it.r;
      const d = Math.hypot(Math.max(r[0] - x, 0, x - r[2]), Math.max(r[1] - z, 0, z - r[3])); if (it.id !== on && d > C3.KEEP_NEAR) continue;
      out.push({ d: it.id === on ? -1 : d, c: [o.X0 + r[0] - 0.05, y - 0.05, o.Z0 + r[1] - 0.05, o.X0 + r[2] + 0.05, y + (it.h || 1) + 0.35, o.Z0 + r[3] + 0.05] }); }
    return out.sort((a, c) => a.d - c.d).slice(0, 4).map(q => q.c);
  }
  C3.cutBox = () => (cuts.length ? cuts[0] : null); // (the contract's port: the first — the line from the eye to the body —, or null)
  C3.inCut = (X, Y, Z) => cuts.some(c => X > c[0] && Y > c[1] && Z > c[2] && X < c[3] && Y < c[4] && Z < c[5]);
  // (a noble hall's walls stand a hand out into it — the wainscot, the mouldings, the painted band: up to 12 cm, js/sala3d.js. And with the eye in
  // a wall's own thickness both its faces turn their backs to it, not drawn at all: what was left of the wall were the reveals of its doorways
  // and the edges of its mouldings over the cut, planks and gilt hanging in the air — L-2635. There the wall the eye is past goes whole, with
  // what is on it: from corner to corner — less the hand the side walls' own mouldings stand in — and up to the ceiling. Of the shell only
  // (casca): the furniture along it stands whole but near the eye — Build3D's weave)
  // And down to its pavement, which runs on under it (js/sala3d.js, sola: at 16 or 17 mm): cut a hand's breadth over the floor as the others are,
  // it left the stubs of its frames and its plinths and the door's sill lying there, a blue slab among shards — L-2676. The height is one that
  // nothing is laid at (a pavement's border is at 18 mm, or at 19 and over): cut at the very height of a face, it was a noise of dots
  C3.CUT_NOBRE = 0.17; C3.CUT_CHAO = 0.0185;
  const nobre = b => !!(G.Sala3D && G.Sala3D.vestida && G.Sala3D.vestida(b.id));
  // (how thick the wall on a side of the body's room is: k 0 the sides across x, 1 across z; f the face to the room, s the way into it; 0: none)
  function grossura(o, k, f, s) { let t = 0; for (const w of o.p.walls) { if ((w.lv || 0) !== (o.lv || 0) || Math.abs(w.a[k] - w.b[k]) > 0.02 || Math.abs(w.a[k] + s * w.t / 2 - f) > 0.12) continue; const r = o.rm, i = 1 - k; if (Math.max(w.a[i], w.b[i]) < r[i] + 0.1 || Math.min(w.a[i], w.b[i]) > r[i + 2] - 0.1) continue; t = Math.max(t, w.t); } return t; }
  function cutFor(o, P, body, piv) {
    // (up to a little over the eye and the head, never into the ceiling drawn over them — the slab's underside, the roof's: over the
    // body and where the eye came into the room, the box's nearest point)
    const nb = [G.clamp(P.X, o.X0 + o.box[0], o.X0 + o.box[2]), G.clamp(P.Z, o.Z0 + o.box[1], o.Z0 + o.box[3])]; const dc = (X, Z) => ceilAt(o, X, Z) + (o.ceilUp !== null ? 0.02 : 0.3);
    const out = []; const pad = 0.3; const y0 = o.fy + 0.035, top = Math.min(Math.max(P.Y, piv.Y) + 0.3, Math.min(dc(piv.X, piv.Z), dc(nb[0], nb[1])) - 0.03 + allowV); const lot = [o.X0 - pad, o.Z0 - pad, o.X1 + pad, o.Z1 + pad];
    // (each box from over the boards of a doorway — its threshold's top is 3 cm up: cut at that very height it was half there, a noise of dots —,
    // in the lot, and under the ceiling drawn over all of it: its corners' and its middle's; a noble wall's, its own room's)
    const push = c => { if (out.length >= C3.CUT_MAX) return; c[0] = Math.max(c[0], lot[0]); c[2] = Math.max(c[2], lot[1]); c[3] = Math.min(c[3], lot[2]); c[5] = Math.min(c[5], lot[3]); if (!c.casca) c[4] = Math.min(c[4], Math.min(dc(c[0], c[2]), dc(c[3], c[2]), dc(c[0], c[5]), dc(c[3], c[5]), dc((c[0] + c[3]) / 2, (c[2] + c[5]) / 2)) - 0.03 + allowV); if (c[0] < c[3] - 0.01 && c[2] < c[5] - 0.01 && c[1] < c[4]) out.push(c); };
    // (a rectangle's sides that face the eye — the eye past its inner face —: a slab from the wall's outer face — out — to a hair
    // inside the inner one; along the side, only so far each way of the eye (sp: C3.CUT_SPAN) — the shell's wall cut whole
    // along a side the eye grazed showed the street beside a body walked along it)
    const sides = (r, ins, outw, sp) => { const X0 = o.X0 + r[0], Z0 = o.Z0 + r[1], X1 = o.X0 + r[2], Z1 = o.Z0 + r[3]; const m = outw + 0.1;
      const za = Math.max(Z0 - m, P.Z - sp), zb = Math.min(Z1 + m, P.Z + sp), xa = Math.max(X0 - m, P.X - sp), xb = Math.min(X1 + m, P.X + sp);
      const muro = q => { q.parede = 1; push(q); }; // (a wall, whole: what hangs on it goes with it — B3.vaiComParede)
      if (P.X < X0 + ins) muro([X0 - outw, y0, za, X0 + ins + 0.04, top, zb]);
      if (P.X > X1 - ins) muro([X1 - ins - 0.04, y0, za, X1 + outw, top, zb]);
      if (P.Z < Z0 + ins) muro([xa, y0, Z0 - outw, xb, top, Z0 + ins + 0.04]);
      if (P.Z > Z1 - ins) muro([xa, y0, Z1 - ins - 0.04, xb, top, Z1 + outw]); };
    // (the body and the eye both out of the building just left, the eye clear of its wall: no wall of it is behind them — turned to look at it
    // from its own portico, a temple's front had a hole where its door was, L-2636 —, only what stands on the line between them)
    const fora = o.ceu || (o === kept && !inShell(o.p.shell, P.X - o.X0, P.Z - o.Z0, 0.3) && !inShell(o.p.shell, body.X - o.X0, body.Z - o.Z0, 0));
    if (fora) { /* (nothing) */ } else if (o.rm && !nobre(o.b)) sides(o.rm, 0, 0.6, C3.CUT_SPAN);
    else if (o.rm) { const r = o.rm, O = [o.X0, o.Z0], E = [P.X, P.Z], g = C3.CUT_NOBRE, sp = C3.CUT_SPAN;
      for (const [k, i, s] of [[0, 0, 1], [0, 2, -1], [1, 1, 1], [1, 3, -1]]) { const f = O[k] + r[i]; if ((f - E[k]) * s <= 0) continue; // (the eye past this wall's face)
        // (along it: past the corner only with the eye past the wall beside it too)
        const j = 1 - k, u0 = O[j] + r[j], u1 = O[j] + r[j + 2], t = grossura(o, k, r[i], s); let a = E[j] < u0 ? u0 - 0.7 : u0 + g, b = E[j] > u1 ? u1 + 0.7 : u1 - g; const c = [0, y0, 0, 0, top, 0];
        if (t > 0) { c.casca = 1; c[1] = o.fy + C3.CUT_CHAO; c[4] = o.alto - 0.03; } else { a = Math.max(a, E[j] - sp); b = Math.min(b, E[j] + sp); }
        const d = f - s * (t > 0 ? t + g : 0.6), e = f + s * g; c[k * 2] = Math.min(d, e); c[k * 2 + 3] = Math.max(d, e); c[j * 2] = a; c[j * 2 + 3] = b; push(c); } }
    // (the line from the eye to the body: one box, or two hugging it when it runs aslant — kept inside a wall of the shell, or of the body's room, that
    // neither the eye nor the body stands past (the one past it is the slab's below, round the eye; the body's, its door's): the box of a line run near
    // a wall cut it metres away from the eye, and the street was seen beside the body. Short of the face of that wall, by the depth of what is on it — the
    // studs, the frames, a noble room's mouldings —, as far as the eye and the body leave room for: kept 4 cm behind the face, the face itself went, L-2535)
    const sh = o.p.shell, st = sh.t || 0.3, gi = nobre(o.b) ? C3.CUT_NOBRE : 0.07; const inner = sh.kind !== 'round' && sh.r ? [o.X0 + sh.r[0] + st, o.Z0 + sh.r[1] + st, o.X0 + sh.r[2] - st, o.Z0 + sh.r[3] - st] : null;
    const quarto = o.rm && !o.ceu ? [o.X0 + o.rm[0], o.Z0 + o.rm[1], o.X0 + o.rm[2], o.Z0 + o.rm[3]] : null;
    const pushIn = c => { for (const f of [inner, quarto]) if (f) for (const [k, i, s] of [['X', 0, 1], ['Z', 1, 1], ['X', 2, -1], ['Z', 3, -1]]) { const d = Math.min((P[k] - f[i]) * s, (body[k] - f[i]) * s); if (d <= 0) continue; // (one of the two is past this wall)
      const e = f[i] + s * Math.max(-0.04, Math.min(gi, d - 0.1)), n = (k === 'X' ? 0 : 2) + (s > 0 ? 0 : 3); c[n] = s > 0 ? Math.max(c[n], e) : Math.min(c[n], e); } push(c); };
    // (on a flight, the line's box from the feet up, never the steps under them — cut from the storey's floor, the body climbed on nothing —; and
    // with the eye and the head both over the floor of the storey it comes up to, from over that floor: its slab whole — L-2529)
    const yl = !o.lance ? y0 : Math.min(P.Y, piv.Y) > o.piso + 0.05 && o.piso > body.Y ? o.piso + 0.035 : Math.min(body.Y + 0.035, P.Y - 0.45);
    const ex = P.X - body.X, ez = P.Z - body.Z, eh = Math.hypot(ex, ez);
    // (in a noble room, whose walls have a cut of their own, it begins over what lies under the line from the eye to the knees, s metres from the body: that hides its shins at
    // most, and the low border of the north's long fire was a chequer of holes beside who had just come in — L-2319ac)
    const sob = s => (nobre(o.b) && o.rm && !o.ceu && !o.lance ? Math.max(yl, G.lerp(body.Y + 0.45, P.Y, s / eh)) : yl);
    if (eh > C3.CUT_NEAR + 0.1 && vistaK < 0.5) { const ux = ex / eh, uz = ez / eh, nx = -uz, nz = ux, w = C3.CUT_W;
      const E = [body.X + ux * C3.CUT_NEAR, body.Z + uz * C3.CUT_NEAR], A = [P.X + ux * 0.3, P.Z + uz * 0.3]; const parts = Math.min(ux * ux, uz * uz) > 0.12 ? 2 : 1;
      for (let k = 0; k < parts; k++) { const a = [G.lerp(E[0], A[0], k / parts), G.lerp(E[1], A[1], k / parts)], b = [G.lerp(E[0], A[0], (k + 1) / parts), G.lerp(E[1], A[1], (k + 1) / parts)];
        const xs = [a[0] + nx * w, a[0] - nx * w, b[0] + nx * w, b[0] - nx * w], zs = [a[1] + nz * w, a[1] - nz * w, b[1] + nz * w, b[1] - nz * w];
        pushIn([Math.min(xs[0], xs[1], xs[2], xs[3]), sob(G.lerp(C3.CUT_NEAR, eh + 0.3, k / parts)), Math.min(zs[0], zs[1], zs[2], zs[3]), Math.max(xs[0], xs[1], xs[2], xs[3]), top, Math.max(zs[0], zs[1], zs[2], zs[3])]); } }
    // (the shell's sides that face the eye; a round one, the part of its ring on the eye's side)
    if (fora) { /* (nothing) */ } else if (sh.kind === 'round') { const cx = o.X0 + sh.cx, cz = o.Z0 + sh.cz, r = sh.r; if (Math.hypot(P.X - cx, P.Z - cz) > r - (sh.t || 0.3)) { const ax = Math.abs(P.X - cx) >= Math.abs(P.Z - cz);
      const sp = C3.CUT_SPAN; if (ax) { const s = Math.sign(P.X - cx); push([s > 0 ? cx + r * 0.35 : cx - r - 40, y0, Math.max(cz - r - 0.6, P.Z - sp), s > 0 ? cx + r + 40 : cx - r * 0.35, top, Math.min(cz + r + 0.6, P.Z + sp)]); }
      else { const s = Math.sign(P.Z - cz); push([Math.max(cx - r - 0.6, P.X - sp), y0, s > 0 ? cz + r * 0.35 : cz - r - 40, Math.min(cx + r + 0.6, P.X + sp), top, s > 0 ? cz + r + 40 : cz - r * 0.35]); } } }
    else if (sh.r) sides(sh.r, sh.t || 0.3, 40, C3.CUT_SPAN); // (out to the lot's edge, the eaves': what hangs on the cut wall goes with it — a tavern's sign, L-1867)
    // (and the eye itself in what is drawn, with no cut round it — the slab it goes up through, the look straight down —: a hand and a half round it)
    if (o.lance && out.length < C3.CUT_MAX && solid(P.X, P.Y, P.Z, true) && !out.some(c => P.X > c[0] && P.Y > c[1] && P.Z > c[2] && P.X < c[3] && P.Y < c[4] && P.Z < c[5])) out.push([P.X - 0.4, P.Y - 0.4, P.Z - 0.4, P.X + 0.4, P.Y + 0.4, P.Z + 0.4]);
    return out.some(c => c.casca) ? out.sort((a, c) => (a.casca || 0) - (c.casca || 0)) : out; // (the noble walls last: Build3D's weave counts the ones before them)
  }
  // the body in a weave of holes when the eye comes this near its head — a stair, a loft, a gap —: 0 whole, 1 the most (the people's
  // drawing reads it: People3D, the body's own line)
  C3.FADE_NEAR = 0.8; C3.FADE_SPAN = 0.45;
  let fade = 0; C3.bodyFade = () => fade;
  // (a body attached, a world made or opened: no building open to the eye from before — the one just left of another body held the
  // eye under its ceiling a frame, then let it fly up 0,55 m a frame)
  // (lastOk: the eye of the frame before is this body's — after another body's, put in a room, the eye glided in from the last
  // building of the other body, metres away, for a minute: the photos of the house#3582)
  function freshIn() { eb = null; kept = null; room = null; vistaOn = false; vistaK = 0; vistaMemo = null; allowH = allowV = 0; boxKey = ''; poCap = 2; lastOk = false; solK = 0; solE = null; solVeto = 0; }
  let lastOk = false;
  G.worldHooks.push(() => { freshIn(); inK = 0; fade = 0; cuts = keeps = NONE; });
  // every frame: follow the body, keep clear of the world, place the camera
  C3.update = function (rdt, body, cam) {
    clock += rdt; let inn = G.Avatar && G.Avatar.indoors ? G.Avatar.indoors() : null;
    // (an open shell — a square, a yard — has no walls between the eye and the body: its pieces stop the eye where they stand,
    // the air past its edge does not. Kept as a room, the edge was a wall: a body against the high rim of a square in Mênfis,
    // on the way to the port, had the eye pushed into its own head and still out of the shell, L-449)
    if (inn && inn.p.shell && inn.p.shell.kind === 'aberta') inn = null;
    // (up and down a flight the eye goes with the head, not with the feet: L-2529. On a roof terrace, off its flight, it is out of doors)
    if (inn) { const lv = andarDoOlho(inn, piv ? piv.Y : body.Y + (body.h || 1.75) * 0.86); if (lv !== null) { inn.lv = lv; inn.lance = 1; } else if (aoCeu(inn.p, inn.lv, body.X - inn.b.x * G.Space.TILE, body.Z - inn.b.y * G.Space.TILE)) { inn = null; eb = null; kept = null; } }
    // (under the roof: the fourth wall; a cellar: the room of before; the yard: out of doors)
    room = null; let open = null, alp = null; // (alp: the open portico or gallery the body stands in — its roof's underside and its rectangle, world metres)
    if (inn) { const L = G.Space.TILE; const l = inn.p.levels.find(q => q.lv === inn.lv);
      if (!roofed(inn.p, inn.lv, body.X - inn.b.x * L, body.Z - inn.b.y * L)) { const X0 = inn.b.x * L, Z0 = inn.b.y * L, a = annexAt(inn.p, inn.lv, body.X - X0, body.Z - Z0, 0);
        if (a) alp = { y: G.Space.plinth(inn.b).y0 + floorOf(inn.p, a.lv) + (a.h || 2.2), r: [X0 + a.r[0], Z0 + a.r[1], X0 + a.r[2], Z0 + a.r[3]] }; inn = null; } else if (l && l.y < -0.05) room = byOuterDoor(inn, body) ? null : inn; else open = inn; }
    // (the fourth wall opens with the body in the door's opening: shut to the eye while the body crossed it, the boom met the jambs —
    // the walk turning through a door swept it across the front wall — and the eye was thrown in to them, 3,5 to 4,5 m in a frame)
    if (open) { eb = openTo(open, body, eb); kept = null; }
    else if (room) { eb = null; kept = null; }
    else { if (eb && eb !== kept && G.S.buildings.get(eb.b.id) === eb.b) kept = eb;
      if (kept && !(G.S.buildings.get(kept.b.id) === kept.b && C3.last && !kept.livre && through(kept, body, C3.last.pos))) kept = null;
      // (its floor follows the feet down — the steps of a podium out of its walls: the eye thrown in to the shoulder, the temple#5087)
      if (kept) { kept.fy = Math.min(kept.fy, body.Y); kept.sobe = Math.max(0, body.Y - kept.piso); }
      eb = kept; }
    // (a new room for the eye — come in, gone from one to another —: what the eye had out of its box glides in)
    { const key = eb ? eb.b.id + ':' + eb.lv + ':' + (eb === kept ? 'k' : eb.box.join(',')) : '';
      if (key !== boxKey) { boxKey = key; allowH = allowV = 0; if (eb && C3.last && lastOk) { const q = C3.last.pos; allowH = Math.max(0, outOfBox(eb, q[0], q[2]) - C3.BEYOND) + 0.4; allowV = Math.max(0, fimDe(C3.last) - (ceilAt(eb, q[0], q[2]) - C3.CEIL_GAP)) + 0.2; } } // (and the eye's sphere round it)
      else { allowH = Math.max(0, allowH - 3 * rdt); allowV = Math.max(0, allowV - 4 * rdt); }
      // (in the opening of a door through a thick wall the body itself is further out of the room than the eye may go: the eye goes with it —
      // the great palace's street door, a wall of 0,8 m, threw it 3,2 m into the head, L-2636)
      if (eb && eb !== kept) allowH = Math.max(allowH, outOfBox(eb, body.X, body.Z) + 0.4 - C3.BEYOND); }
    // (the «Vista da sala» ends out of the roof it was asked under; the lens opens a little under a roof, slowly)
    if (!open) vistaOn = false;
    vistaK += ((vistaOn ? 1 : 0) - vistaK) * (1 - Math.exp(-C3.VISTA.k * rdt)); if (vistaK < 1e-3) vistaK = 0;
    inK += ((open ? 1 : 0) - inK) * (1 - Math.exp(-1.6 * rdt)); if (inK < 1e-3) inK = 0;
    const pit = C3.pitch; // (the player's tilt)
    const head = body.head !== undefined ? body.head : (body.h || 1.75) * 0.86;
    // (the world moved the body — a building rose where it stood, a scene, a load: the eye goes with it at once;
    // easing after it would fly through the houses on the way, and a pivot inside a house leaves the eye there — L-106)
    if (!piv || Math.hypot(body.X - piv.X, body.Z - piv.Z) > 2.5 || solid(piv.X, piv.Y, piv.Z)) piv = { X: body.X, Y: body.Y + head, Z: body.Z };
    // (the pivot follows quickly on the ground, more softly up and down: a jump does not jerk the view; the step up the body
    // takes is eased already, Avatar's drawn height)
    const kxz = 1 - Math.exp(-16 * rdt / OPT.smooth), ky = 1 - Math.exp(-(body.ground ? 12 : 5) * rdt / OPT.smooth);
    piv.X += (body.X - piv.X) * kxz; piv.Z += (body.Z - piv.Z) * kxz; piv.Y += (body.Y + head - piv.Y) * ky;
    // the target held: let go when it is gone or too far; the eye keeps it in front, looking a little down at it
    if (lockGet) { const t = lockGet(); lockPt = t && Math.hypot(t.X - body.X, t.Z - body.Z) < C3.LOCK_FAR ? t : null; if (!lockPt) { lockGet = null; C3.lock = null; } }
    aimK += ((aiming ? 1 : 0) - aimK) * (1 - Math.exp(-10 * rdt));
    { const t0 = talkOf(body); if (!t0) talkVeto = 0; // (the talk over: the next one may come in again)
      // (the player's hands on the eye or the body during a talk give that talk's eye back for good — it does not come in again)
      if (t0 && (aiming || lockPt || (body.speed || 0) >= 0.3 || clock - lookT < 0.8 || clock - zoomT < 0.8)) talkVeto = t0.id;
      const t = t0 && t0.id !== talkVeto ? t0 : null; if (t) talkPt = t;
      talkK += ((t ? 1 : 0) - talkK) * (1 - Math.exp(-(t ? 2.2 : 6) * rdt)); if (talkK < 0.01) talkPt = null; }
    // (what struck the body, out of the picture: the eye turns to bring it in beside the body — the player's mouse first)
    if (attend && !lockPt) { attend.t -= rdt; const want0 = Math.atan2(attend.Z - piv.Z, attend.X - piv.X); let off = want0 - C3.yaw; while (off > Math.PI) off -= TAU; while (off < -Math.PI) off += TAU;
      if (attend.t <= 0 || clock - lookT < 0.4) attend = null;
      else if (Math.abs(off) > 0.62) { const want = want0 - Math.sign(off) * 0.5; let da = want - C3.yaw; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; C3.yaw += da * (1 - Math.exp(-4.5 * rdt)); } }
    if (lockPt) {
      const t = lockPt; const want = Math.atan2(t.Z - piv.Z, t.X - piv.X); let da = want - C3.yaw; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; C3.yaw += da * (1 - Math.exp(-7 * rdt));
      const hd = Math.max(1, Math.hypot(t.X - piv.X, t.Z - piv.Z)); const pw = G.clamp(0.16 + Math.atan2(piv.Y - t.Y, hd) * 0.6, -0.15, 0.55); C3.pitch += (pw - C3.pitch) * (1 - Math.exp(-4 * rdt)); turnAsk = null;
    } else if (turnAsk !== null) {
      // (asked back behind the body: a quick turn, then the player's again)
      let da = turnAsk - C3.yaw; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; C3.yaw += da * (1 - Math.exp(-12 * rdt)); if (Math.abs(da) < 0.01) turnAsk = null;
    } else if (OPT.follow && !aiming && clock - lookT > 2.2 && body.speed > 0.8 && body.ground && (body.inFwd || 0) > 0.92 && !body.strafe) {
      // left alone, the eye swings gently behind a body walked straight ahead — only then: a body walked sideways or toward the eye
      // keeps the eye where the player put it (it went round in circles, D-368), and the pitch is the player's
      let da = body.yaw - C3.yaw; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU;
      if (Math.abs(da) < 1.6) C3.yaw += da * (1 - Math.exp(-0.9 * rdt * Math.min(1.5, body.speed / 2.5)));
    }
    // (looking up — at a front, a drum, a tower —: the eye goes down its orbit only to a hand over the feet, and from there it
    // tilts up as asked (below); down the orbit it met the ground and came in to a metre behind the head, and the top of a front of
    // 21 m stayed out of the picture 9 m before it)
    let dist = G.lerp(G.lerp(C3.dist, Math.min(C3.dist, 1.9), aimK), Math.min(C3.dist, 1.25), talkK * (1 - aimK));
    dist = G.lerp(dist, Math.min(dist, C3.IN_DIST), inK); distNow = dist; // (under a roof, nearer: the room is small to the eye — D-738)
    // (under a ceiling the orbit's tilt goes no higher than the boom's end a hand under it at the distance asked — the eye stays as far,
    // lower, the look less steep —, eased in and out; the player's tilt down is then the look's, below)
    // (the ceiling over the boom — at a third, two thirds, its end and the sweep's margin past it, and a hand to each side of the end
    // as the eye's sphere has them; the building just left, only near its roof: the end alone, swept under the eaves, brought the eye
    // in 0,6 m at once), a little under the eye's highest: its sphere — the probes over the boom, 0,11 m — keeps clear of it
    { let want = PMAX + 0.4; if (eb) { const ch = Math.cos(Math.min(poCap, pit)) * dist, T = G.Space.TILE, cy = Math.cos(C3.yaw), sy = Math.sin(C3.yaw);
        if (eb !== kept) want = Math.asin(G.clamp((ceilAt(eb, piv.X, piv.Z) - C3.CEIL_GAP + allowV - 0.18 - piv.Y) / Math.max(0.6, dist), -0.35, 1));
        for (const [f, sd] of [[0.35, 0], [0.7, 0], [1, 0], [1, 0.2], [1, -0.2], [1.06, 0]]) { const ex = piv.X - cy * ch * f - sy * sd, ez = piv.Z - sy * ch * f + cy * sd;
          if (eb === kept && !(W.inb(ex / T, ez / T) && G.S.occ[W.idx(ex / T, ez / T)] === eb.b.id && underRoof(eb, ex, ez, 0.8))) continue;
          want = Math.min(want, Math.asin(G.clamp((ceilAt(eb, ex, ez) - C3.CEIL_GAP + allowV - 0.18 - piv.Y) / Math.max(0.6, dist * f), -0.35, 1))); } }
      // (in an open gallery, the boom goes out under the edge of its roof: a low one — 1,8 m, the gallery round a temple of the north — had the
      // eye against its boards, at the head)
      if (alp && (!eb || eb === kept)) { const cy = -Math.cos(C3.yaw), sy = -Math.sin(C3.yaw), q = (k, u) => (u > 1e-6 ? (alp.r[k + 2] - [piv.X, piv.Z][k]) / u : u < -1e-6 ? (alp.r[k] - [piv.X, piv.Z][k]) / u : 1e9);
        const sai = Math.max(0.05, Math.min(q(0, cy), q(1, sy), dist)); want = Math.min(want, Math.max(-0.35, Math.atan2(alp.y - 0.19 - piv.Y, sai))); }
      // (down at once — the glide in is the allowance's —; up eased, toward the tilt the player has, and free from there: eased toward all the
      // orbit has, the eye flew up 0,4 m a frame on coming out of a door — L-2636)
      const alvo = Math.min(want, pit); poCap = want < poCap ? want : poCap > alvo - 0.01 ? want : poCap + (alvo - poCap) * (1 - Math.exp(-4 * rdt)); }
    const poAt = dd => Math.min(poCap, Math.max(pit, -Math.asin(Math.min(1, Math.max(0.2, piv.Y - (body.Y + 0.45)) / Math.max(0.5, dd)))));
    // over the shoulder — the right or the left, crossing over in a moment —, closer in, nearer the middle; aiming, farther out
    const shW = (OPT.side < 0 ? -1 : 1) * G.lerp(0.32 * G.clamp(C3.cur / 4, 0.3, 1), 0.58, aimK); shNow += (shW - shNow) * (1 - Math.exp(-7 * rdt));
    // (the arrival's framing: held while nothing is asked of the eye; let go once, it does not come back)
    if (ladoK > 0) { if (ladoK < 1 || (body.speed || 0) > 0.3 || clock - lookT < 0.3 || aiming || lockPt) ladoK = Math.max(0, ladoK - rdt / C3.LADO_S); shNow = G.lerp(shW, lado, ladoK * ladoK * (3 - 2 * ladoK)); }
    const rx = -Math.sin(C3.yaw), rz = Math.cos(C3.yaw); const sh = sideFree(piv, shNow);
    const Q = { X: piv.X + rx * sh, Y: piv.Y + 0.08 * aimK, Z: piv.Z + rz * sh }; // (the shoulder: the boom starts there)
    let po = poAt(dist), d = fwd(C3.yaw, po), free = reach(Q, d, dist);
    // (and with something behind the body before the orbit's end — a house, a market —, down to a hand over the feet at the
    // distance the eye has, not the one asked: held up the orbit of the 11 m asked, 0.95 m over the feet at the 5.8 m a market left
    // it, the look up was the weaker, and the top of the colossal's front, 26 m, stayed out of the picture — L-755)
    if (free < dist - 0.05 && po > Math.min(pit, poCap) + 1e-6) { po = poAt(free); d = fwd(C3.yaw, po); free = reach(Q, d, free); }
    // (in at once to the exact distance when something comes in the way; out again gently, a moment after the last time it came
    // in — no step of 20 cm, no shrinking by a quarter each frame: L-1140)
    if (free < C3.cur) { C3.cur = free; inT = clock; } else if (clock - inT > 0.25) C3.cur += Math.min((free - C3.cur) * (1 - Math.exp(-2.6 * rdt)), 2.4 * rdt); // (at most 2,4 m a second)
    const L = G.Space.TILE, H = G.Space.HM;
    const at = (q) => {
      const P = { X: Q.X - d[0] * q, Y: Q.Y - d[1] * q, Z: Q.Z - d[2] * q };
      // (never under the sea's face, never in the ground)
      const gx = P.X / L, gy = P.Z / L; if (W.inb(gx, gy)) { const g = Math.max(W.hAt(gx, gy) * H, W.waterH(gx, gy) * H) + 0.3; if (P.Y < g) P.Y = g; }
      return P;
    };
    let P = at(C3.cur);
    // (the point itself must be clear too — the ground under it can lift it into an eave —: then in along the boom to where it
    // is, by the same refined search; still inside — a wall a hand behind the head —, the eye goes to the head for this frame)
    if (solid(P.X, P.Y, P.Z)) { let lo = 0.05, hi = C3.cur; for (let k = 0; k < 9; k++) { const m = (lo + hi) / 2; const q = at(m); if (solid(q.X, q.Y, q.Z)) hi = m; else lo = m; } C3.cur = lo; inT = clock; P = at(C3.cur); }
    let shD = sh;
    if (solid(P.X, P.Y, P.Z)) { shD = 0; C3.cur = 0.05; P = { X: piv.X - d[0] * 0.05, Y: piv.Y - d[1] * 0.05, Z: piv.Z - d[2] * 0.05 }; }
    C3.inside = solid(P.X, P.Y, P.Z);
    // the running body: the lens opens a little (a sense of speed); aiming, it narrows
    const spK = body.sprintK !== undefined ? body.sprintK : body.speed > 4.6 ? 1 : 0; // (the sprint's own share — not a dodge's burst)
    // (the lens by the screen, D-732: never narrower than C3.SIDE_FOV degrees across — a phone held upright opens up and down, it was
    // a spyglass of 29° across —, a few degrees more under a roof, coming in slowly; the talk narrows it only out of doors: D-644)
    const base = lenteDe(aspNow = cam.aspect > 0 ? cam.aspect : 16 / 9);
    fovNow += (Math.min(C3.FOV_MAX, base + 7 * spK + C3.IN_FOV * inK) - 12 * aimK - 10 * talkK * (1 - inK) - fovNow) * (1 - Math.exp(-3.5 * rdt));
    // (the far end of the view where the haze of the quality has already hidden everything: nothing past it is drawn)
    cam.fov = fovNow; cam.near = 0.12; cam.far = G.Realm && G.Realm.viewFar ? G.Realm.viewFar() : 1600; cam.updateProjectionMatrix();
    cam.position.set(P.X, P.Y, P.Z);
    // (the tilt up the orbit could not give: the look raised over the head, as far as asked, the head kept in the lower part of the
    // picture — four fifths of the way down from its middle at most —, never past 77° up)
    const aim = [piv.X + rx * shD, piv.Y + 0.08 * aimK, piv.Z + rz * shD];
    // (and the tilt down the orbit could not give under a ceiling: the look lowered from where the eye is, as far as asked, the head
    // kept in the upper part of the picture)
    { const hd = Math.hypot(aim[0] - P.X, aim[2] - P.Z), e0 = Math.atan2(aim[1] - P.Y, hd), want = -pit;
      if (want > e0 + 0.02 && hd > 0.05) aim[1] = P.Y + hd * Math.tan(Math.min(want, e0 + 0.8 * fovNow * Math.PI / 360, 1.35));
      else if (want < e0 - 0.02 && hd > 0.05 && eb) aim[1] = P.Y + hd * Math.tan(Math.max(want, e0 - 0.8 * fovNow * Math.PI / 360, -1.35)); }
    // (a target held: the look between the body and it, so both are in the picture)
    if (lockPt) { const k = 0.35; aim[0] += (lockPt.X - aim[0]) * k * 0.4; aim[2] += (lockPt.Z - aim[2]) * k * 0.4; aim[1] += (lockPt.Y - aim[1]) * k * 0.25; }
    // (a talk: the look between the body's face and the other's, so both are in the picture — the eye does not turn for it)
    if (talkPt && talkK > 0.01) { const k = 0.4 * talkK; aim[0] += (talkPt.X - aim[0]) * k; aim[2] += (talkPt.Z - aim[2]) * k; aim[1] += (talkPt.Y - aim[1]) * k * 0.5; }
    // (aiming: the look runs far out along the eye's own way, so the middle of the picture is where the shot goes)
    if (aimK > 0.01) { const f = fwd(C3.yaw, C3.pitch); for (let i = 0; i < 3; i++) aim[i] = G.lerp(aim[i], [P.X, P.Y, P.Z][i] + f[i] * 30, aimK); }
    // (the shake: the eye and its aim thrown about a little, by the square of the trauma — a small blow a tremor, a big one a jolt)
    if (trauma > 0) { const k = OPT.shake ? trauma * trauma : 0; const t = clock * 31;
      const sx = (Math.sin(t) + Math.sin(t * 2.3 + 1.7) * 0.5) * 0.11 * k, sy = (Math.sin(t * 1.7 + 0.6) + Math.sin(t * 3.1) * 0.4) * 0.09 * k, sz = Math.sin(t * 1.3 + 2.4) * 0.1 * k;
      if (!solid(P.X + sx, P.Y + sy, P.Z + sz)) { P.X += sx; P.Y += sy; P.Z += sz; cam.position.set(P.X, P.Y, P.Z); } // (never into a wall for it)
      aim[0] += sx * 0.5; aim[1] += sy * 0.6; aim[2] += sz * 0.5; trauma = Math.max(0, trauma - rdt * 1.8); }
    // (the «Vista da sala»: to the corner's eye and look and lens, as far as it has come)
    const vp = vistaK > 0 && eb ? vistaPoseOf(eb, body) : null; if (vp && vp.none) vistaOn = false; // (no clear corner: no vista)
    if (vp && !vp.none) { for (let i = 0; i < 3; i++) aim[i] = G.lerp(aim[i], vp.A[i], vistaK);
      P.X = G.lerp(P.X, vp.E[0], vistaK); P.Y = G.lerp(P.Y, vp.E[1], vistaK); P.Z = G.lerp(P.Z, vp.E[2], vistaK); cam.position.set(P.X, P.Y, P.Z); cam.fov = G.lerp(fovNow, vp.fov, vistaK); cam.updateProjectionMatrix(); }
    // (the eye of the doorway: the place and the lens of the shoulder; the look keeps its way, never turned)
    { const o = talkK > 0.05 || vistaOn ? null : eb && eb !== kept ? eb : !eb ? limiar(body) : null, t = o ? soleiraOf(o, body) : null; if (t) t.o = eb ? null : o; if (!t) solVeto = 0; else if (t.id !== solVeto && solK > 0.25 && (clock - lookT < 0.2 || clock - zoomT < 0.2 || aiming || lockPt)) solVeto = t.id;
      const vem = !!t && t.dentro && t.id !== solVeto && (body.speed || 0) < 0.3 && !aiming && !lockPt && clock - lookT > 0.3 && clock - zoomT > 0.3; if (vem) solE = t;
      solK = G.clamp(solK + (vem ? rdt / C3.SOL.vem : -rdt / C3.SOL.vai), 0, 1); if (solK <= 0) solE = null;
      if (solE) { const k = solK * solK * (3 - 2 * solK), v = [aim[0] - P.X, aim[1] - P.Y, aim[2] - P.Z], E = solE.E; P.X = G.lerp(P.X, E[0], k); P.Y = G.lerp(P.Y, E[1], k); P.Z = G.lerp(P.Z, E[2], k);
        aim[0] = P.X + v[0]; aim[1] = P.Y + v[1]; aim[2] = P.Z + v[2]; cam.position.set(P.X, P.Y, P.Z); cam.fov = G.lerp(cam.fov, base, k); cam.updateProjectionMatrix(); } }
    // (the drink in the body's eyes: the look thrown about and the picture leaning a little — over the player's own eye, which it never
    // turns: G.EbrioCorpo, T2 D-837)
    const dk = G.EbrioCorpo ? G.EbrioCorpo.olho(rdt) : null; if (dk) { aim[0] += dk.x; aim[1] += dk.y; aim[2] += dk.z; }
    cam.lookAt(aim[0], aim[1], aim[2]);
    if (dk && dk.roll) cam.rotateZ(dk.roll);
    // (the cut of the fourth wall, and the body in a weave when the eye is at its head)
    cuts = eb ? cutFor(eb, P, body, piv) : NONE; if (!eb && solE && solE.o && solK > 0.3) cuts = cutFor(solE.o, P, body, piv); keeps = eb && eb !== kept ? keepFor(eb, body) : NONE;
    // (in its open portico, where the line to the eye crosses the lot whichever way one looks, the building just left is a building again to
    // the eye as soon as the eye is out of its walls and nothing of it would stop the boom: the front whole, and the eye never thrown in when it
    // closes. Without a portico it stays open while the eye is through it, as before: closed sooner, the front wall swept the eye in 1,9 m)
    if (eb && eb === kept && alp) { eb = null; kept.livre = !inShell(kept.p.shell, P.X - kept.X0, P.Z - kept.Z0, 0.3) && reach(Q, d, C3.cur + 0.05) >= C3.cur + 0.04; eb = kept; }
    { const dH = Math.hypot(P.X - piv.X, P.Y - piv.Y, P.Z - piv.Z); fade = G.clamp((C3.FADE_NEAR - dH) / C3.FADE_SPAN, 0, 1); }
    C3.last = { pos: [P.X, P.Y, P.Z], at: aim, fov: cam.fov, cur: C3.cur, sh: shD, piv: [piv.X, piv.Y, piv.Z], body: [body.X, body.Y, body.Z] }; lastOk = true;
  };
  // the pose the camera has right now (for the flight back up to the god)
  C3.pose = () => C3.last || null;
})(window.G);
