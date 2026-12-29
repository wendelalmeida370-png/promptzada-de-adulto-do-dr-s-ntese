'use strict';
// ============================================================
//  Feras3D: the beasts around the body, drawn in three
//  dimensions — the house of what was the second half of
//  people3d.js (D-1486). Which ones are drawn (the nearest, and
//  who was drawn keeps its place), the view's memory of each
//  (bvis: where it was, the way it faces, its gait), its gesture
//  and its holds, and then its body: one skin (G.Fauna3D, posed
//  by G.FaunaAnim), or the pieces of old for a kind without one.
//  People3D.update calls it once a frame, after the people. What
//  the two of them use — the matrices to work in, the colours,
//  the ground under a foot, the eye's field — is People3D's,
//  behind one door, G.People3D.comum: never copied here.
//  Nothing here is saved, nothing here changes the world: it is
//  only seen.
// ============================================================
(function (G) {
  const W = G.W, P3 = G.People3D, TAU = Math.PI * 2;
  const { M, mats, color, groundY, inField, seenAt, scan } = P3.comum;
  // (a door's steps under a beast, asked again only when it has moved a hand's breadth, or once a second or so: the plan is slow to ask)
  function degrauDe(s, X, Z) { if (s.dg === undefined || --s.dgN < 0 || Math.abs(X - s.dgX) + Math.abs(Z - s.dgZ) > 0.08) { s.dg = G.Space.stepTop(X, Z); s.dgX = X; s.dgZ = Z; s.dgN = 60; } return s.dg; }
  // (count: the beasts drawn in the last frame; peles: those of them drawn as one skin; cortadas: those left out, outside the eye's field)
  const Fe = G.Feras3D = { count: 0, peles: 0, cortadas: 0 };
  // (the names they had in the old house, for whoever asks People3D: the counts are read here, never kept twice)
  Object.defineProperties(P3, { beasts: { get: () => Fe.count }, beastSkins: { get: () => Fe.peles }, bculled: { get: () => Fe.cortadas } });
  let THREE = null, R3 = null, beastMesh = null, fauna = false;
  const darker = (hex, f) => { const r = G.hex2rgb(hex); return '#' + r.map(v => Math.max(0, Math.min(255, Math.round(v * f))).toString(16).padStart(2, '0')).join(''); };
  const MAXA = G.Niveis.HOJE.cabem.bichos, beastLod = G.Niveis.bicho; // (how many beasts, in the pieces and as skins; a beast's level of detail: the ladder's, D-1410)
  // the pieces of old, made between the people's own and the crowd's, of the same shapes and the same light
  Fe.pecas = function (three, realm, geo, mat) {
    THREE = three; R3 = realm; const scene = realm.scene();
    // a round body, a neck, a head with its snout and ears and eyes, four legs (or two), a tail, wings, horns, a mane — each part
    // one instanced mesh (BP names them)
    const cone = new THREE.ConeGeometry(0.5, 1, 6); cone.translate(0, 0.5, 0);
    beastMesh = BP.map(p => { const m = new THREE.InstancedMesh(p[1] === 'cone' ? cone : geo[p[1]], mat, MAXA); m.count = 0; m.castShadow = p[0] !== 'eye0' && p[0] !== 'eye1'; m.frustumCulled = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.setColorAt(0, new THREE.Color(1, 1, 1)); scene.add(m); return m; });
  };
  // the beasts as one skin each, if it starts; a kind without its mesh — and every kind, if it does not — in the pieces of old
  Fe.liga = function () { fauna = !!(G.Fauna3D && G.Fauna3D.init(THREE, R3)); };
  Fe.limpa = function () { if (G.Fauna3D && G.Fauna3D.clear) G.Fauna3D.clear(); if (beastMesh) for (const m of beastMesh) { m.count = 0; } };
  // (for the verifier, through People3D.check: every matrix made of numbers, every skin at the level its distance gives it)
  Fe.confere = function (out) {
    scan(out, beastMesh, Fe.count, 'bichos');
    if (fauna) for (const e of G.Fauna3D.check()) out.push(e);
    // (each beast drawn as a skin at the level its distance from the eye and its size give it — D-322: none of the near level far
    // off, none of the far level close by; a metre of margin each side, as the edges have)
    // (only the ones drawn as a skin this frame: past the skin's rows the farthest go as the pieces, their level the last skin's — L-1777)
    if (fauna) for (const id of P3.bdrawn) { const s = bvis.get(id), a = G.S.animals.get(id); if (!s || !a || s.fl === undefined || s.f !== bframe || s.fs !== bframe || !G.Fauna3D.has(a.kind)) continue;
      const F3 = G.Fauna3D, size = F3.sizeOf(a.kind) * (a.big || 1) * (a.age !== undefined && a.age < 1 ? 0.55 + 0.45 * Math.max(0, a.age) : 1); const d2 = (s.X - seenAt[0]) ** 2 + (s.Z - seenAt[1]) ** 2;
      if (s.fl !== beastLod(0, d2, size) && s.fl !== beastLod(1, d2, size) && s.fl !== beastLod(2, d2, size)) { out.push(`bicho ${id}: desenhado no nível ${s.fl} a ${Math.sqrt(d2).toFixed(1)} m do olho (D-322)`); break; } }
  };

  // (each kind's build, in the god's units — the same numbers its picture is drawn with (Animals.DEF[kind].q) where it
  // has them; the others here: length, height, legs, neck, colours, ears, tail, snout, horns; biped for the birds afoot)
  const ART3 = {
    quad: { len: 4, h: 4, leg: 3, neck: 1.5, col: '#8a7a5a', ear: 0.8, tail: 'thin' },
    wolf: { len: 4.2, h: 3.8, leg: 3, neck: 1.4, col: '#7e7a72', belly: '#b8b2a6', ear: 1.1, tail: 'bushy' },
    dog: { len: 3.4, h: 3.2, leg: 2.6, neck: 1.4, col: '#a87a4a', belly: '#d8c0a0', ear: 0.9, tail: 'wag' },
    cat: { len: 2.6, h: 2.4, leg: 1.9, neck: 0.9, col: '#c88a4a', belly: '#e8d0b0', ear: 1.1, tail: 'long' },
    boar: { len: 3.8, h: 3.2, leg: 1.8, neck: 0.5, col: '#5a4636', ear: 0.8, tail: 'thin', stout: 1, snout: 1.4, tusk: 1 },
    rabbit: { len: 1.6, h: 2, leg: 1, neck: 0.3, col: '#b89a7a', ear: 2.6, tail: 'puff', hop: 1 },
    monkey: { len: 2.2, h: 2.6, leg: 2.6, neck: 0.6, col: '#7a5230', belly: '#e8c8a0', ear: 0.7, tail: 'long' },
    giraffe: { len: 4.2, h: 6, leg: 6, neck: 9, col: '#d8a85a', belly: '#f0dcae', ear: 0.8, tail: 'tuft', horn: 'ossicone' },
    elephant: { len: 5, h: 5, leg: 3.8, neck: 0.4, col: '#8a8884', ear: 3.2, tail: 'thin', stout: 1.4, trunk: 1, tusk: 1 },
    rhino: { len: 5, h: 4, leg: 2.4, neck: 0.5, col: '#8a8680', ear: 0.7, tail: 'thin', stout: 1.5, snout: 0.8, horn: 'nose' },
    croc: { len: 5, h: 1.2, leg: 0.9, neck: 0.2, col: '#4a5a2a', belly: '#8a8a5a', ear: 0, tail: 'croc', snout: 3, low: 1 },
    lizard: { len: 2, h: 0.8, leg: 0.5, neck: 0.2, col: '#9a8a4a', ear: 0, tail: 'croc', snout: 1, low: 1 },
    snake: { len: 4, h: 0.5, leg: 0, neck: 0.1, col: '#4a6a2a', ear: 0, tail: 'croc', snout: 0.6, low: 1 },
    frog: { len: 1.4, h: 1, leg: 0.8, neck: 0, col: '#4a8a3a', ear: 0, tail: null, hop: 1 },
    beaver: { len: 2.6, h: 1.8, leg: 0.8, neck: 0.3, col: '#6a4a30', ear: 0.4, tail: 'flat', stout: 1 },
    otter: { len: 2.8, h: 1.4, leg: 0.7, neck: 0.6, col: '#5a4030', belly: '#a08a6a', ear: 0.3, tail: 'long' },
    sloth: { len: 2.2, h: 2, leg: 1.4, neck: 0.6, col: '#8a7a5a', ear: 0.2, tail: null },
    seal: { len: 3.6, h: 1.6, leg: 0, neck: 0.8, col: '#7a7a78', ear: 0, tail: 'flipper' },
    walrus: { len: 4.6, h: 2.4, leg: 0, neck: 0.4, col: '#8a6a58', ear: 0, tail: 'flipper', stout: 1.5, tusk: 1 },
    hen: { biped: 1, len: 1.6, h: 1.8, leg: 1, neck: 0.8, col: '#e8dcc8', beak: '#e8b83a', legc: '#e8b83a', comb: '#d23a2a', tail: 'fan' },
    pigeon: { biped: 1, len: 1.4, h: 1.4, leg: 0.6, neck: 0.6, col: '#8a8c98', beak: '#3a3a3a', legc: '#c86a6a', tail: 'fan', nod: 1 },
    turkey: { biped: 1, len: 2.2, h: 2.4, leg: 1.4, neck: 1.2, col: '#4a3a2e', beak: '#c8b08a', legc: '#c8a08a', comb: '#c8303a', tail: 'fan' },
    ostrich: { biped: 1, len: 2.6, h: 4, leg: 4.4, neck: 4.4, col: '#2a2622', beak: '#d8b88a', legc: '#d8b0a0', tail: 'fan' },
    penguin: { biped: 1, upright: 1, len: 1.4, h: 2.4, leg: 0.4, neck: 0.3, col: '#1c1c22', belly: '#f2f2ee', beak: '#e8a83a', legc: '#e8a83a', tail: null },
    wader: { biped: 1, len: 1.8, h: 2, leg: 3.4, neck: 2.6, col: '#f6f6f2', beak: '#e8c83a', legc: '#3a3a3a', tail: 'fan' },
    turtle: { len: 2.4, h: 1, leg: 0.4, neck: 0.4, col: '#5a6a3a', ear: 0, tail: null, shell: '#6a5a3a', low: 1 },
  };
  const BP = [['body', 'ball'], ['neck', 'limb'], ['head', 'ball'], ['snout', 'limb'], ['ear0', 'cone'], ['ear1', 'cone'], ['leg0', 'limb'], ['leg1', 'limb'], ['leg2', 'limb'], ['leg3', 'limb'], ['tail', 'limb'], ['wing0', 'box'], ['wing1', 'box'], ['horn0', 'cone'], ['horn1', 'cone'], ['mane', 'ball'], ['eye0', 'sph'], ['eye1', 'sph'], ['shin0', 'limb'], ['shin1', 'limb'], ['shin2', 'limb'], ['shin3', 'limb'], ['hoof0', 'ball'], ['hoof1', 'ball'], ['hoof2', 'ball'], ['hoof3', 'ball']];
  const BI = {}; BP.forEach((p, k) => { BI[p[0]] = k; });
  const formCache = new Map(); G.worldHooks.push(() => formCache.clear());
  function formOf(sp, kind) {
    let F = formCache.get(kind); if (F) return F;
    const q = sp.q; const art = sp.art === 'bird' || sp.cls === 'air' ? 'bird' : sp.art;
    if (q) F = { len: q.len, h: q.h, leg: q.leg, neck: q.neck, col: q.col, belly: q.belly, ear: q.ear === undefined ? 0.8 : q.ear, tail: q.noTail ? null : q.tail || 'thin', stout: q.stout || 0, snout: q.snout || 0, horn: q.antler ? 'antler' : q.horn || null, mane: q.mane || null, hump: q.hump || 0 };
    else if (art === 'bird') { const b = sp.b || {}; F = { bird: 1, len: 1.6, h: 1.4, leg: 0.6, neck: 0.4, col: b.col || '#6a6a6a', wingc: b.wing || b.col || '#5a5a5a', head: b.head, beak: b.beak || '#e8b83a', span: (b.span || 8) / 8, tail: 'fan', biped: 1 }; }
    else F = Object.assign({}, ART3[art] || ART3.quad, sp.col ? { col: sp.col[0], belly: sp.col[1] } : {});
    formCache.set(kind, F); return F;
  }
  const bvis = new Map(); G.worldHooks.push(() => bvis.clear());
  let bframe = 0; P3.bdrawn = []; // (the frames of the beasts' drawing, and the ids drawn in the last one — for the proofs)
  P3.memSize = () => bvis.size; // (how many beasts the view remembers — for the proofs)
  // (a part of a beast: in the frame m, at (x, y, z), turned by (rx, ry, rz) about its own base, sized (sx, sy, sz))
  function bput(name, idx, m, x, y, z, sx, sy, sz, col, rx, ry, rz) {
    M.a.copy(m); M.b.makeTranslation(x, y, z); M.a.multiply(M.b);
    if (rx || ry || rz) { M.eu.set(rx || 0, ry || 0, rz || 0, 'YXZ'); M.c.makeRotationFromEuler(M.eu); M.a.multiply(M.c); }
    M.c.makeScale(sx, sy, sz); M.a.multiply(M.c); const im = beastMesh[BI[name]]; im.setMatrixAt(idx, M.a); im.setColorAt(idx, color(col));
  }
  const bhide = (name, idx) => beastMesh[BI[name]].setMatrixAt(idx, M.z);
  // (a limb hanging from a joint: its base at the joint, swung by `a` about Z — forward and back — of length len)
  function limb(name, idx, m, x, y, z, len, r, a, col, rx) { M.a.copy(m); M.b.makeTranslation(x, y, z); M.a.multiply(M.b); M.eu.set(rx || 0, 0, a, 'XYZ'); M.c.makeRotationFromEuler(M.eu); M.a.multiply(M.c); M.b.makeTranslation(0, -len / 2, 0); M.a.multiply(M.b); M.c.makeScale(r, len, r); M.a.multiply(M.c); const im = beastMesh[BI[name]]; im.setMatrixAt(idx, M.a); im.setColorAt(idx, color(col)); }
  // (a leg of two bones: the upper from the shoulder or the hip, swung by a1; the lower from the knee or the hock, bent by
  // a2 back from it; a hoof or a paw at its end)
  function limb2(k, idx, m, x, y, z, l1, l2, r, a1, a2, col, foot) {
    M.a.copy(m); M.b.makeTranslation(x, y, z); M.a.multiply(M.b); M.eu.set(0, 0, a1, 'XYZ'); M.c.makeRotationFromEuler(M.eu); M.a.multiply(M.c);
    M.v.set(0, 0, 0); const j = M.k || (M.k = new THREE.Matrix4()); j.copy(M.a); M.b.makeTranslation(0, -l1, 0); j.multiply(M.b); M.eu.set(0, 0, a2, 'XYZ'); M.c.makeRotationFromEuler(M.eu); j.multiply(M.c);
    M.b.makeTranslation(0, -l1 / 2, 0); M.a.multiply(M.b); M.c.makeScale(r * 1.35, l1 * 1.12, r * 1.25); M.a.multiply(M.c); let im = beastMesh[BI['leg' + k]]; im.setMatrixAt(idx, M.a); im.setColorAt(idx, color(col));
    M.a.copy(j); M.b.makeTranslation(0, -l2 / 2, 0); M.a.multiply(M.b); M.c.makeScale(r * 0.72, l2 * 1.06, r * 0.72); M.a.multiply(M.c); im = beastMesh[BI['shin' + k]]; im.setMatrixAt(idx, M.a); im.setColorAt(idx, color(col));
    M.a.copy(j); M.b.makeTranslation(0.012, -l2, 0); M.a.multiply(M.b); M.c.makeScale(r * 1.1, r * 0.7, r * 1.0); M.a.multiply(M.c); im = beastMesh[BI['hoof' + k]]; im.setMatrixAt(idx, M.a); im.setColorAt(idx, color(foot));
  }
  // the gaits of a beast on four legs, by its speed: a walk of four beats (each foot alone: hind, fore, other hind, other
  // fore), a trot in diagonal pairs, a gallop (the hind feet together, the fore feet together, a beat apart). Each leg's
  // offset in the stride, and how far it swings
  const GAIT = { walk: [0, 0.5, 0.75, 0.25], trot: [0, 0.5, 0.5, 0], gallop: [0, 0.08, 0.55, 0.62] };
  const BFAR = new Set(['eye0', 'eye1', 'hoof0', 'hoof1', 'hoof2', 'hoof3']); // (the parts a far beast goes without)
  // a beast as one skin: its frame (its +Z forward, its size), its pose from how fast it goes and what it does, its coat
  const FMR = { m: null, r: null };
  const SITTERS = { cao: 1, gato: 1, wolf: 0.4, fox: 0.5, arcticfox: 0.5, fennec: 0.5, lion: 0.5, hyena: 0.3, tiger: 0.4, jaguar: 0.4, leopard: 0.45, snowleopard: 0.45 };
  P3.beastVis = id => bvis.get(id); P3.SITTERS = SITTERS; // (for the studio: the view's memory of a beast, read — and who sits)
  const OPENJAW = { chase: 0.5, lunge: 1, strike: 1, pounce: 1, stalk: 0.15 };
  let FEET = null; // (the feet's bones: left fore, right fore, left hind, right hind)
  // ------------------------------ the gesture on the body (D-280) ------------------------------
  // the gesture the old states mean when the world gives none (the kill eaten, the death roll, the coils, the held one)
  function impliedGest(a) {
    const Ge = G.Gestos; if (!Ge || a.dead) return null; const k = a.kind; const can = n => (Ge.can(k, n) ? n : null);
    if (a.down > 0 || a.caught) return can('struggle');
    switch (a.state) {
      case 'roll': return can('deathroll');
      case 'drown': return can('drag');
      case 'eat': case 'feedman': return can('tear') || can('chew');
      case 'cache': return can('carry') || can('drag');
      case 'mourn': return can('mourn');
      case 'lunge': return can('bite') || can('strike');
      case 'strike': return can('strike') || can('bite');
      case 'fish': return can('fish');
      case 'lurk': return can('hide');
    }
    if (a.grip > 0) return can('coil') || can('grip');
    if (a.bite > 0) return can('bite');
    if (a.swim) return can('swim');
    return null;
  }
  // (the other of a gesture: the world's a.gestO, or the one the old states point at)
  const otherOf = (a, n) => (a.gest ? a.gestO : n === 'struggle' ? a.caught : a.target) || 0;
  // which point of the other a gesture goes for ('auto': the throat from in front, the flank from the side, the rump from behind)
  const AIMAT = { throat: 'throat', nape: 'nape', grip: 'auto', bite: 'auto', tear: 'flank', nuzzle: 'head', allogroom: 'back', suckle: 'udder', clash: 'brow', spar: 'throat', gore: 'flank', toss: 'flank',
    pin: 'nape', maul: 'back', talons: 'back', mantle: 'back', coil: 'throat', deathroll: 'throat', drag: 'throat', carry: 'back', carryyoung: 'nape', shakekill: 'back', swallow: 'head', mourn: 'body',
    dominate: 'back', alert: 'head', stare: 'head', curious: 'head', threat: 'head', display: 'head', mate: 'nape', strike: 'throat', swipe: 'flank', stomp: 'back', court: 'rump', kick: 'body', buck: 'body' };
  // the holds that place the holder's body (its facing, how near it stands): the mouth at the point, the feet on the back, the coils round the body
  const HOLDGEO = { throat: 1, nape: 1, grip: 1, pin: 1, maul: 0.8, tear: 0.7, talons: 1, mantle: 0.8, coil: 1, deathroll: 1, suckle: 1, allogroom: 0.6, nuzzle: 0.6, mate: 1, clash: 1, spar: 0.7, mourn: 0.5, drag: 0.8, shakekill: 0.6, bite: 0.5 };
  // the small held one carried in the jaws (or under the feet in the air): drawn where the holder holds it
  const SNAP = { carry: 1, carryyoung: 1, shakekill: 1, swallow: 1, drag: 1, talons: 0.8 };
  // (small enough to be carried: to the jaws a part of the holder's size; to an eagle's talons more — its size is the bird standing,
  // not its wings)
  const snaps = (a, h, gn) => !!SNAP[gn] && G.Fauna3D.sizeOf(a.kind) < G.Fauna3D.sizeOf(h.kind) * (SNAP[gn] < 1 ? SNAP[gn] : 0.7);
  // (the bones whose frames a beast leaves in the view's memory, for the others to reach: the throat, the nape, the head, the
  // rump, the back, the withers, the hock)
  const KB = ['neck1', 'neck2', 'head', 'root', 'spine', 'chest', 'hlL2'];
  const KPB = { throat: 1, nape: 0, head: 2, brow: 2, rump: 3, haunch: 3, udder: 3, body: 4, flank: 4, back: 5, hock: 6 };
  const KPD = { throat: 3, nape: 2, brow: 2, rump: 2, udder: 3, back: 2, flank: 0, haunch: 9 }; // (the support direction of the skin there: −y, +y, +x; the haunch the low back corner of the rump, on the side of the one at it)
  const KQ = { m: null, v: null, w: null, inv: null };
  // a point of a beast as modelled (its form's joints and skin) — which: one of KPB; side: the flank's side (+ its left)
  function kpBind(form, which, side, out) {
    const B = G.FaunaAnim.B, J = form.J, b = B[KB[KPB[which]]]; const h = form.hull, dir = KPD[which];
    out[0] = J[b * 3]; out[1] = J[b * 3 + 1]; out[2] = J[b * 3 + 2];
    if (h && dir !== undefined && h.has[b]) { const o = (b * h.nd + (which === 'flank' && side < 0 ? 1 : which === 'haunch' && side < 0 ? 13 : dir)) * 3; out[0] = h.p[o]; out[1] = h.p[o + 1]; out[2] = which === 'flank' ? J[b * 3 + 2] : h.p[o + 2]; }
    if (which === 'udder') out[2] = J[b * 3 + 2] + Math.abs(J[B.spine * 3 + 2] - J[b * 3 + 2]) * 0.35;
    if (which === 'brow') G.FaunaAnim.Gest.browOf(form, out); // (over the eyes — not the tips of the horns)
    return out;
  }
  // where a point of the other is in the world: by the frames its last pose left in the view's memory, or — not drawn yet — by
  // where the world has it and the way it faces
  const KP = new Float32Array(3), SIDES = [1, -1], ONE = [1];
  function keyPoint(o, s2, which, fromX, fromZ, out) {
    const F3 = G.Fauna3D; const form = s2 && s2.kf ? s2.kf : F3.form(o.kind); if (!form) return null;
    if (s2 && s2.kb) { // (by the frames the last pose left: of a flank or a haunch, the side nearer the one coming at it)
      const bi = KPB[which] * 16, e = s2.kb, J = form.J, b = G.FaunaAnim.B[KB[KPB[which]]]; let best = 1e9;
      for (const side of (which === 'flank' || which === 'haunch' ? SIDES : ONE)) { kpBind(form, which, side, KP); const x = KP[0] - J[b * 3], y = KP[1] - J[b * 3 + 1], z = KP[2] - J[b * 3 + 2];
        const X = e[bi] * x + e[bi + 4] * y + e[bi + 8] * z + e[bi + 12], Y = e[bi + 1] * x + e[bi + 5] * y + e[bi + 9] * z + e[bi + 13], Z = e[bi + 2] * x + e[bi + 6] * y + e[bi + 10] * z + e[bi + 14];
        const d = (X - fromX) * (X - fromX) + (Z - fromZ) * (Z - fromZ); if (d < best) { best = d; out[0] = X; out[1] = Y; out[2] = Z; } }
      return out; }
    kpBind(form, which, 1, KP);
    const TL = G.Space.TILE, yaw = s2 ? s2.yaw : 0, sc = s2 && s2.ksc ? s2.ksc : F3.scaleOf(o.kind); const c = Math.cos(yaw), n = Math.sin(yaw);
    // (the frame: +Z of the form along the facing; X the form's left)
    out[0] = o.x * TL + (KP[2] * c + KP[0] * n) * sc; out[2] = o.y * TL + (KP[2] * n - KP[0] * c) * sc; out[1] = (s2 && s2.Y !== null && s2.Y !== undefined ? s2.Y : 0) + KP[1] * sc;
    return out;
  }
  // (which point the gesture goes for: 'auto' by where the attacker stands — in front the throat, beside the flank, behind the rump; a
  // much bigger prey by the rump or the hock)
  function aimWhich(n, a, o, s2) {
    let w = AIMAT[n]; if (w !== 'auto') return w;
    const yaw = s2 ? s2.yaw : 0; const dx = a.x - o.x, dz = a.y - o.y; const f = (dx * Math.cos(yaw) + dz * Math.sin(yaw)) / (Math.hypot(dx, dz) || 1);
    const fo = G.Fauna3D.form(o.kind), fa = G.Fauna3D.form(a.kind); const big = !!(fo && fa && fo.meta.H > fa.meta.H * 1.5); // (much taller: a wolf at a moose)
    return f > 0.5 ? (big ? 'flank' : 'throat') : f < -0.4 ? (big ? 'haunch' : 'rump') : 'flank'; // (a wolf on a moose: hanging from the haunch)
  }
  // the marks of a beast's body on its coat — the blood on the muzzle, the wounds by zone, what is eaten of a carcass and its bones,
  // the eyes shut, the water, the mud and the dust on it (Fauna3D's texels after the coat, D-283)
  function marksOf(a, sp, s, eye) {
    const mk = s.mk || (s.mk = new Float32Array(16)); mk.fill(0);
    mk[0] = G.clamp(a.blood || 0, 0, 1);
    if (a.dead) { const meat = sp.meat || 1; const e = G.clamp(1 - (a.meat === undefined ? meat : a.meat) / meat, 0, 1); mk[1] = Math.max(e, a.gore > 0 ? 0.15 : 0); mk[2] = a.meat !== undefined && a.meat <= 0 ? 1 : 0; }
    // (the eyes: shut asleep, dull dead — and a blink now and then, by the beast's own beat)
    const bl = Math.sin(s.t * 0.9 + a.id * 1.7) > 0.985 ? 1 : 0; mk[3] = a.dead ? 2 : Math.max(eye, bl);
    const w = a.wnd; if (w && w.z) for (let k = 0; k < 6; k++) mk[4 + k] = G.clamp(w.z[k] || 0, 0, 1);
    const me = a.meio; if (me) { mk[10] = G.clamp(me.wet || 0, 0, 1); mk[11] = G.clamp(me.mud || 0, 0, 1); mk[12] = G.clamp(me.dust || 0, 0, 1); mk[13] = G.clamp(me.cold || 0, 0, 1); }
    if (a.swim || a.sub > 0) mk[10] = Math.max(mk[10], 0.85);
    mk[14] = G.hash(a.id * 7919 + 11); // (its own: the pattern and the shade of this beast, not of its kind — D-324)
    return mk;
  }
  // the mind's numbers the body reads (a.mind of G.Mente; none yet: calm and fresh, the sex by the hash — the contract's rule)
  function moodOf(a, s) {
    const md = s.md || (s.md = new Float32Array(6)); const m = a.mind;
    if (m) { md[0] = m.f || 0; md[1] = m.g || 0; md[2] = m.en === undefined ? 1 : m.en; md[3] = m.st === undefined ? 1 : m.st; md[4] = m.sx === undefined ? (G.hash(a.id * 7 + 3) < 0.5 ? 0 : 1) : m.sx; md[5] = m.rk === undefined ? 0.5 : m.rk; }
    else { md[0] = 0; md[1] = 0; md[2] = 1; md[3] = 1; md[4] = G.hash(a.id * 7 + 3) < 0.5 ? 0 : 1; md[5] = 0.5; }
    if (a.angry > 0) md[1] = Math.max(md[1], 0.6);
    if (a.state === 'flee') md[0] = Math.max(md[0], 0.7);
    return md;
  }
  const BST = {}; // (the pose's input, one object for every beast: nothing made each frame)
  P3.keyPoint = (o, which, fromX, fromZ, out) => keyPoint(o, bvis.get(o.id), which, fromX, fromZ, out || new Float32Array(3)); P3.aimWhich = aimWhich; P3.AIMAT = AIMAT; // (for the tests: read only)
  const AIMV = new Float32Array(3), WP = new Float32Array(3);
  function beastSkin(a, sp, s, m, sc, d2, dt, row, X, Y, Z, air, ctx) {
    if (!FMR.m) { FMR.m = new THREE.Matrix4(); FMR.r = new THREE.Matrix4(); FMR.inv = new THREE.Matrix4(); FMR.v = new THREE.Vector3(); }
    const FA = G.FaunaAnim, fly = !!air; const form = fly ? G.Fauna3D.formFly(a.kind) : G.Fauna3D.form(a.kind); const J = form.J; const B = FA.B; const fam = form.meta.fam;
    if (!FEET) FEET = [B.flL3, B.flR3, B.hlL3, B.hlR3];
    const LL = (J[B.flL0 * 3 + 1] + J[B.hlL0 * 3 + 1]) * 0.5 * sc;
    // (the cycle: the phase goes as far as the body went, a stride's length a cycle — so a planted foot does not slide)
    let cyc;
    // (by the leg it has: a foal steps by its own; the gait kept from frame to frame — js/fauna-anim.js gaitInto)
    const yg = a.age !== undefined && a.age < 1 ? G.clamp(1 - a.age, 0, 1) : 0; let gt = null;
    if (fam === 'quad') { if (s.v < 0.04) { s.stp = null; cyc = LL; } else { gt = FA.gaitInto(s.stp || (s.stp = { name: '' }), a.kind, form.meta, s.v / sc, LL / sc * FA.youngLeg(form.meta, yg), dt); cyc = gt.S * sc; } }
    else if (fam === 'bird') cyc = FA.birdStride(form) * sc;
    else if (fam === 'frog') cyc = form.meta.L * 2.2 * sc;
    else cyc = Math.max(0.1, form.meta.L * 0.5 * sc);
    s.fph = (s.fph === undefined ? (a.id % 7) / 7 : s.fph) + dt * s.v / cyc;
    const idle = s.v < 0.08;
    // (looking about while it stands; sitting down now and then, the dogs and the cats; the ears back and the tail up in flight)
    const lookT = idle ? Math.sin(s.t * 0.21 + a.id * 1.3) * 0.7 + Math.sin(s.t * 0.53 + a.id) * 0.25 : 0; s.look = (s.look || 0) + (lookT - (s.look || 0)) * (1 - Math.exp(-1.5 * dt));
    const busy = !!(s.gn && s.gk > 0.2) || a.dead; // (a gesture or death holds the body: no sitting about, no idle look)
    const sitW = SITTERS[a.kind] && idle && !s.graze && !busy && Math.sin(s.t * 0.045 + a.id * 2.3) > 1 - SITTERS[a.kind] * 0.9 ? 1 : 0; s.sit = (s.sit || 0) + (sitW - (s.sit || 0)) * (1 - Math.exp(-2.2 * dt));
    const flee = a.state === 'flee' || s.v > LL * 3.2; s.ears = (s.ears || 0) + ((flee ? 1 : 0) - (s.ears || 0)) * (1 - Math.exp(-4 * dt));
    // (the breath after a run: the exertion rises with the pace, falls slowly at rest — the flanks heave, the mouth opens)
    s.ex = G.clamp((s.ex || 0) + (s.v > LL * 2.4 ? dt * 0.12 : -dt * 0.04), 0, 1);
    // (in the air: the climb and the bank from how the bird moves; a big bird glides between its strokes)
    if (fly) { const dz = (a.z || 0) - (s.pz === undefined ? (a.z || 0) : s.pz); s.pz = a.z || 0; const pitch = G.clamp(dz / Math.max(dt, 1e-3) * 0.08, -0.5, 0.5); s.fp = (s.fp || 0) + (pitch - (s.fp || 0)) * (1 - Math.exp(-3 * dt));
      const dy = s.yaw - (s.py === undefined ? s.yaw : s.py); s.py = s.yaw; const bank = G.clamp(dy / Math.max(dt, 1e-3) * 0.25, -0.7, 0.7); s.fb = (s.fb || 0) + (bank - (s.fb || 0)) * (1 - Math.exp(-3 * dt)); }
    const glide = fly && form.meta.H > 0.6 && Math.sin(s.t * 0.4 + a.id) > -0.2 && (s.fp || 0) < 0.15;
    const st = BST; st.v = a.dead ? 0 : s.v / sc; st.ph = s.fph; st.t = s.t; st.graze = busy ? 0 : s.graze; st.look = busy ? 0 : s.look; st.id = a.id; st.ears = s.ears; st.tail = flee ? 0.6 : 0; st.jaw = OPENJAW[a.state] || 0;
    st.sit = s.sit; st.glide = glide; st.pitch = s.fp || 0; st.bank = s.fb || 0; st.young = yg; st.gt = gt; st.kind = a.kind; st.fy = null;
    // (the gesture: the view's clock of it, the mind, the breath, death, the one that holds it, the side it falls to; the reach)
    st.gx = s; st.kind = a.kind; st.mood = moodOf(a, s); st.exert = s.ex; st.dead = s.dk || 0; st.dt = dt; st.crouch = a.dead ? 0 : (a.crouch || (a.state === 'stalk' ? 1 : 0)); st.pounce = a.dead ? 0 : (a.pounce > 0 ? Math.min(1, a.pounce) : 0);
    const wd = a.wnd; st.limp = wd && wd.l > 0 ? Math.min(1, wd.l) : 0; st.limpLeg = wd && wd.z && (wd.z[2] || 0) > (wd.z[4] || 0) ? (a.id & 1) : 2 + (a.id & 1); // (lame: the leg of the worse quarters)
    st.held = ctx.held; st.side = ctx.side; st.down = a.down || 0; st.rollWith = ctx.rollWith || 0; st.tree = ctx.tree; st.ground = ctx.ground; st.hang = ctx.hang; st.coilR = ctx.coilR; st.coilY = ctx.coilY; st.rollA = undefined; st.aim = null;
    FMR.m.copy(m); FMR.r.makeRotationY(Math.PI / 2); FMR.m.multiply(FMR.r); FMR.r.makeScale(sc, sc, sc); FMR.m.multiply(FMR.r);
    if (ctx.aim) { FMR.inv.copy(FMR.m).invert(); FMR.v.set(ctx.aim[0], ctx.aim[1], ctx.aim[2]).applyMatrix4(FMR.inv); AIMV[0] = FMR.v.x; AIMV[1] = FMR.v.y; AIMV[2] = FMR.v.z; st.aim = AIMV; }
    if (s.gn === 'deathroll' && fam === 'sprawl') { s.rollA = (s.rollA || 0) + dt * Math.PI * 2 * 1.25 * (ctx.side || 1); st.rollA = s.rollA; } else s.rollA = 0; // (the turn of the death roll, in the view's memory: the held one rolls with it)
    // (each foot on the ground under it: the frame lies along the slope's plane; how far the real ground under each foot is from
    // that plane, in the beast's measure — the legs reach for it. Not for a beast in the water)
    if (fam === 'quad' && !air && !a.swim && Y > groundY(a.x, a.y) - 0.05) {
      const fy = FMR.fy || (FMR.fy = new Float32Array(4)), e = FMR.m.elements, TL = G.Space.TILE, lim = LL / sc * 0.3; st.fy = fy;
      for (let k = 0; k < 4; k++) { const b = FEET[k] * 3, x = J[b], z = J[b + 2]; const fX = e[0] * x + e[8] * z + e[12], fY = e[1] * x + e[9] * z + e[13], fZ = e[2] * x + e[10] * z + e[14];
        fy[k] = G.clamp((Math.max(groundY(fX / TL, fZ / TL), G.Space.stoneTop(fX, fZ), Y > groundY(a.x, a.y) + 0.04 ? G.Space.stepTop(fX, fZ) : -Infinity) - fY) / sc, -lim, lim); }
    }
    const spx = SPX; SPX.browse = sp.diet === 'browse'; SPX.swish = sp.diet === 'herb' || sp.diet === 'browse' ? 1 : 0.6;
    const R = (FA[fam] || FA.quad)(THREE, FMR.m, form, spx, st);
    // (what the others reach for: the frames of the throat, the nape, the head, the rump, the back — in the view's memory)
    const kb = s.kb || (s.kb = new Float32Array(KB.length * 16)); for (let k = 0; k < KB.length; k++) kb.set(R[B[KB[k]]].elements, k * 16);
    s.kf = form; s.ksc = sc; s.kfr = G.Fauna3D.frame;
    const GX = FA.Gest; const eye = GX ? GX.P[GX.I.EYE] : 0;
    s.fl = beastLod(s.fl || 0, (X - seenAt[0]) ** 2 + (Z - seenAt[1]) ** 2, G.Fauna3D.sizeOf(a.kind) * sc / G.Fauna3D.scaleOf(a.kind)); s.fs = bframe; // (drawn as a skin this frame: the verifier's, L-1777)
    G.Fauna3D.put(row, R, a.kind, FA.coat(THREE, a), s.fl, X, Y, Z, fly, marksOf(a, sp, s, G.clamp(eye, 0, 1)));
  }
  P3.beastLod = beastLod; // (for the tests)
  const SPX = { browse: false, swish: 1 };
  // the gesture of a beast before it is drawn (D-280): the view's clock of it (FaunaAnim.Gest.track — in the view's memory s, never
  // in the beast), death eased in from the last pose, the other it is made to and the point of it it goes for, the holder's body
  // placed (facing the point, near enough for the mouth — the coils round the body, the feet on the back), the small held one
  // drawn in the jaws; returns the context of the pose (ctx) and moves the frame (s.hx, s.hz, the yaw) by as much
  const CTX = { aim: null, held: null, side: 0, rollWith: 0, tree: false, ground: false, hang: false, coilR: undefined, coilY: undefined, snap: null };
  const AIMW = new Float32Array(3), SNP = new Float32Array(4);
  function gestureOf(a, sp, s, dt, X, Z, heldBy, air) {
    const ctx = CTX; ctx.aim = null; ctx.held = null; ctx.side = 0; ctx.rollWith = 0; ctx.tree = false; ctx.ground = false; ctx.hang = false; ctx.coilR = undefined; ctx.coilY = undefined; ctx.snap = null;
    const GX = G.FaunaAnim && G.FaunaAnim.Gest; if (!GX) return ctx;
    const n = GX.track(s, a, dt, impliedGest(a));
    // death: from the last pose to lying dead (first seen dead: dead already)
    if (a.dead) { s.dk = s.alive ? Math.min(1, (s.dk || 0) + dt / 0.85) : 1; s.alive = false; } else { s.dk = 0; s.alive = true; }
    if (a.dead && (a.z || 0) > 3) ctx.tree = true;
    if (s.side === undefined) s.side = GX.sideOf(a.id);
    if ((n === 'fall' || n === 'stagger') && a.gestV) s.side = a.gestV > 0 ? 1 : -1; // (the side a blow throws it to, when the world says it)
    ctx.side = s.side;
    // held: the holder's gesture, the side it lies to (its back to the holder), the turn of the death roll it rolls with
    const h = heldBy.get(a.id);
    if (h) { const hs = bvis.get(h.id); ctx.held = hs && hs.gn ? hs.gn : (h.state === 'roll' ? 'deathroll' : h.grip > 0 ? 'coil' : null); ctx.rollWith = hs && hs.rollA ? hs.rollA : 0;
      const yaw = s.yaw, dx = h.x - a.x, dz = h.y - a.y; ctx.side = (dz * Math.cos(yaw) - dx * Math.sin(yaw)) > 0 ? 1 : -1; if (!s.alive || a.dead) s.side = ctx.side;
      // (small, in the jaws or the talons: drawn where it is held, hanging)
      if (hs && hs.kb && snaps(a, h, hs.gn) && (hs.gn !== 'talons' || (h.z || 0) > 0.3)) {
        const ho = hs.gn === 'talons' ? 'feet' : 'mouth'; const hf = hs.kf; const J = hf.J, B = G.FaunaAnim.B;
        let bi, px, py, pz; if (ho === 'mouth') { GX.mouthOf(hf, AIMW); bi = 2; px = AIMW[0]; py = AIMW[1]; pz = AIMW[2]; } else { bi = 3; px = 0; py = J[B.hlL3 * 3 + 1]; pz = J[B.hlL3 * 3 + 2]; }
        const b = B[KB[bi]], e = hs.kb, o = bi * 16; const x = px - J[b * 3], y = py - J[b * 3 + 1], z = pz - J[b * 3 + 2];
        SNP[0] = e[o] * x + e[o + 4] * y + e[o + 8] * z + e[o + 12]; SNP[1] = e[o + 1] * x + e[o + 5] * y + e[o + 9] * z + e[o + 13]; SNP[2] = e[o + 2] * x + e[o + 6] * y + e[o + 10] * z + e[o + 14]; SNP[3] = hs.yaw + Math.PI / 2;
        ctx.snap = SNP; ctx.hang = true;
      }
    }
    // the other this gesture is made to, and the point of it
    const oid = n ? otherOf(a, n) : 0; const o = oid ? (G.S.animals.get(oid) || null) : null;
    if (o && o !== a && AIMAT[n]) {
      const s2 = bvis.get(o.id); const which = aimWhich(n, a, o, s2);
      if (keyPoint(o, s2, which, X, Z, AIMW)) {
        ctx.aim = AIMW;
        const hg = HOLDGEO[n] || 0;
        if (n === 'coil') { const pf = s2 && s2.kf ? s2.kf : G.Fauna3D.form(o.kind); if (pf && pf.hull) { const b = G.FaunaAnim.B.spine, h0 = pf.hull; const r0 = (h0.p[(b * h0.nd + 2) * 3 + 1] - h0.p[(b * h0.nd + 3) * 3 + 1]) * 0.5 * (s2 && s2.ksc ? s2.ksc : 1); ctx.coilR = r0 / Math.max(0.2, G.Fauna3D.scaleOf(a.kind)); } }
        if (hg > 0) holdBody(a, s, o, s2, n, hg, dt, X, Z);
      }
    } else if (oid && !o && AIMAT[n] && n !== 'coil' && P3.manAim(n, a, oid, X, Z, AIMW)) { ctx.aim = AIMW; const hg = HOLDGEO[n] || 0; if (hg > 0) holdBody(a, s, null, null, n, hg, dt, X, Z); } // (at a person: their point, D-332)
    if (!(ctx.aim && HOLDGEO[n])) { s.hx = (s.hx || 0) * Math.exp(-3 * dt); s.hz = (s.hz || 0) * Math.exp(-3 * dt); s.hon = 0; } // (the body back where the world has it)
    ctx.ground = !!(air === false && G.Animals.DEF[a.kind].cls === 'air' && n && GX.REC[n] && GX.REC[n].wing);
    return ctx;
  }
  // (the holder's body placed for the hold: turned toward the point, moved — at most a part of its size — so that what it holds
  // with reaches it: the mouth; for the coils the snake's middle at the prey's middle, across it; for the talons the feet on its back)
  const HB = new Float32Array(3);
  function holdBody(a, s, o, s2, n, hg, dt, X, Z) {
    const F3 = G.Fauna3D, form = F3.form(a.kind); if (!form) return; const sc = F3.scaleOf(a.kind) * (a.big || 1), TL = G.Space.TILE;
    let wantYaw, reach;
    if (n === 'coil') { // (across the prey's body, the loop round its middle)
      const oy = s2 ? s2.yaw : 0; wantYaw = oy + Math.PI / 2; keyPoint(o, s2, 'body', X, Z, HB); reach = form.J[G.FaunaAnim.B.root * 3 + 2] * sc;
      const pY = s2 && s2.Y !== null && s2.Y !== undefined ? s2.Y : 0; CTX.coilY = Math.max(0.05, (HB[1] - pY) / sc);
    } else if (n === 'talons' || n === 'mantle') { HB[0] = AIMW[0]; HB[1] = AIMW[1]; HB[2] = AIMW[2]; wantYaw = Math.atan2(HB[2] - Z, HB[0] - X); reach = 0; }
    else { HB[0] = AIMW[0]; HB[1] = AIMW[1]; HB[2] = AIMW[2]; wantYaw = Math.atan2(HB[2] - Z, HB[0] - X); const G0 = G.FaunaAnim.Gest; G0.mouthOf(form, KP); reach = KP[2] * sc * (n === 'nape' || n === 'pin' || n === 'maul' ? 0.55 : 0.82); }
    if (Math.hypot(HB[0] - X, HB[2] - Z) < 1e-3 && n !== 'coil') return;
    // (the hold turns the body on its own clock: the way the world drags the holder along does not turn it back each frame)
    if (!s.hon) s.hy = s.yaw; s.hon = 1;
    let da = wantYaw - s.hy; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; s.hy += da * (1 - Math.exp(-6 * dt));
    da = s.hy - s.yaw; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; s.yaw += da * hg;
    const c = Math.cos(s.yaw), sn = Math.sin(s.yaw); let wx = HB[0] - c * reach - X, wz = HB[2] - sn * reach - Z;
    const lim = F3.sizeOf(a.kind) * sc * 0.6, l = Math.hypot(wx, wz); if (l > lim) { wx *= lim / l; wz *= lim / l; }
    const e = 1 - Math.exp(-4 * dt); s.hx = (s.hx || 0) + (wx * hg - (s.hx || 0)) * e; s.hz = (s.hz || 0) + (wz * hg - (s.hz || 0)) * e;
  }
  // (a carcass is drawn where it fell — as a skin; one the sea took, or of the sea, is not: D-282)
  const carcass = a => { const sp = G.Animals.DEF[a.kind]; return !!sp && sp.cls !== 'water' && !a.sink; };
  // (who holds whom this frame — the world's a.caught, the holds of the gestures, the old states' prey — and the held put after
  // their holders in the list, so the holder's pose is there to be reached)
  const BHOLDS = { throat: 1, nape: 1, grip: 1, pin: 1, maul: 1, talons: 1, mantle: 1, coil: 1, deathroll: 1, drag: 1, carry: 1, carryyoung: 1, shakekill: 1, swallow: 1 };
  const HELD = new Map(), TAILB = [], HOLDR = new Set();
  function heldMap(list) {
    HELD.clear(); HOLDR.clear(); const S = G.S;
    // (every holder is ranked after the held — a pack on one prey: each wolf reaches for the moose as drawn this frame, L-996)
    for (let i = 0; i < list.length; i++) { const a = list[i][1];
      if (a.caught) { const h = S.animals.get(a.caught); if (h) { HELD.set(a.id, h); HOLDR.add(h.id); } }
      if (a.gest && a.gestO && BHOLDS[a.gest]) { HELD.set(a.gestO, a); HOLDR.add(a.id); }
      else if (!a.gest && a.target && (a.state === 'roll' || a.state === 'drown' || a.grip > 0)) { HELD.set(a.target, a); HOLDR.add(a.id); } }
    // (the order: the held first — their pose is there for the holder to reach this very frame; then the holders; last the small ones
    // carried in the jaws, drawn where the holder's mouth now is)
    if (HELD.size) {
      const rank = a => { const h = HELD.get(a.id); if (h && snaps(a, h, h.gest)) return 3; return HOLDR.has(a.id) ? 2 : h ? 1 : 0; };
      TAILB.length = 0; for (let g = 1; g <= 3; g++) for (let i = 0; i < list.length; i++) if (rank(list[i][1]) === g) TAILB.push(list[i]);
      let w = 0; for (let i = 0; i < list.length; i++) if (rank(list[i][1]) === 0) list[w++] = list[i]; for (let i = 0; i < TAILB.length; i++) list[w++] = TAILB[i]; }
    return HELD;
  }
  // (where a beast's frame stands: moved for a hold; the small held one with its middle where it is held, across the jaws)
  const FP = new Float32Array(3);
  function framePos(a, s, gc, X, Y, Z, fsc) {
    if (gc.snap) { const form = G.Fauna3D.form(a.kind), J = form.J, B = G.FaunaAnim.B; s.yaw = gc.snap[3]; const c = Math.cos(s.yaw), n = Math.sin(s.yaw), zz = J[B.spine * 3 + 2] * fsc;
      FP[0] = gc.snap[0] - c * zz; FP[2] = gc.snap[2] - n * zz; FP[1] = gc.snap[1] - J[B.spine * 3 + 1] * fsc * 0.95; return FP; }
    FP[0] = X + (s.hx || 0); FP[1] = Y; FP[2] = Z + (s.hz || 0); return FP;
  }
  // where a beast's gesture at a person goes (D-332): the point of them its kind goes for — the throat and the shoulder for the
  // cats and the bears, the waist for a hippo, the thigh for the wolves and the crocodile, the ankle for the viper; a head-high
  // threat at the head —, on the side of them it comes from, as they are drawn this frame (the body, where its controller has it;
  // anyone else, where the view has them); down on the ground, the body lying there. False: nobody to aim at
  const MANH = { lion: 1.3, tiger: 1.25, jaguar: 1.15, leopard: 1.15, snowleopard: 1.1, bear: 1.25, polarbear: 1.3, wolf: 0.8, hyena: 0.85, cao: 0.65, fox: 0.4,
    croc: 0.5, viper: 0.12, python: 0.5, anaconda: 0.6, hippo: 0.95, elephant: 1.15, rhino: 0.95, buffalo: 1, bison: 1, boar: 0.6, monkey: 1.1 };
  const MANUP = { threat: 1.55, display: 1.55, stare: 1.6, alert: 1.6, curious: 1.6, roar: 1.6 };
  P3.manAim = function (n, a, id, X, Z, out) {
    const S = G.S; const v = S.villagers.get(id); if (!v) return false; const av = P3.avatar;
    let pX, pY, pZ, down = false;
    if (av && av.id === id) { pX = av.X; pY = av.Y; pZ = av.Z; down = !!(av.pose && av.pose.lie > 0.5); }
    else { const s = P3.visOf(id); if (s) { pX = s.X; pY = s.Y; pZ = s.Z; down = s.st === 'sleep'; } else { const TL = G.Space.TILE; pX = v.x * TL; pZ = v.y * TL; pY = groundY(v.x, v.y); down = !!v.sleeping; } }
    const k = P3.look(v).s; const h = down ? 0.25 : (MANUP[n] || MANH[a.kind] || 0.9) * k;
    const dx = X - pX, dz = Z - pZ, l = Math.hypot(dx, dz) || 1; const r = down ? 0.3 : 0.17 * k;
    out[0] = pX + dx / l * r; out[1] = pY + h; out[2] = pZ + dz / l * r; return true;
  };
  // the beasts of a frame, called by People3D.update after the people (R2: how far, in metres squared)
  Fe.desenha = function (focus, R2, dt) {
    const S = G.S; const TL = G.Space.TILE, HM = G.Space.HM; let idx = 0, frow = 0; mats(); Fe.cortadas = 0;
    if (fauna && G.Fauna3D.broken(R3.renderer && R3.renderer())) { fauna = false; G.Fauna3D.clear(); }
    if (fauna) G.Fauna3D.begin();
    // (who is drawn: the nearest first — but one drawn last frame keeps its place against a newcomer only a little nearer, and
    // keeps being looked for a little past the edge of the sight: with more beasts in sight than rows, the farthest no longer
    // take each other's place every frame — they blinked, L-988; the dead lie drawn as skins too, D-282)
    const list = []; const bf = ++bframe;
    for (const a of S.animals.values()) {
      if ((a.dead && !(fauna && carcass(a))) || a.held) continue; const X = a.x * TL, Z = a.y * TL; const d2 = (X - focus.X) ** 2 + (Z - focus.Z) ** 2;
      const s0 = bvis.get(a.id); const was = !!s0 && s0.f === bf - 1;
      if (d2 < R2 * (was ? 0.77 : 0.7)) list.push([was ? d2 * 0.72 : d2, a, d2]);
    }
    list.sort((p, q) => p[0] - q[0]);
    const heldBy = heldMap(list); // (who holds whom: the held drawn after their holders — D-280)
    let nNear = 0; // (the beasts near enough to the eye for their eyes and hooves: the nearest first, so the first rows)
    const drawn = P3.bdrawn; drawn.length = 0;
    for (const [, a, d2] of list) {
      if (idx >= MAXA && frow >= MAXA) break;
      const sp = G.Animals.DEF[a.kind]; if (!sp || sp.cls === 'water') continue;
      const X = a.x * TL, Z = a.y * TL; let s = bvis.get(a.id); if (!s) { s = { X, Z, Y: null, yaw: 0, ph: a.id % 5, t: 0, graze: 0, v: 0, f: 0, u: 0 }; bvis.set(a.id, s); }
      s.u = bf; // (in sight's reach this frame: its memory is kept)
      const dx = X - s.X, dz = Z - s.Z; const dist = Math.hypot(dx, dz); if (dist > 0.002 && dist < 6) { const want = Math.atan2(dz, dx); let da = want - s.yaw; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; s.yaw += da * (1 - Math.exp(-8 * dt)); }
      else if (dist <= 0.002 && !a.dead && (a.fx || a.fy) && !s.hon) { let da = Math.atan2(a.fy, a.fx) - s.yaw; while (da > Math.PI) da -= TAU; while (da < -Math.PI) da += TAU; s.yaw += da * (1 - Math.exp(-4 * dt)); } // (standing, it turns as the world has it face — its body is the world's footprint, D-330)
      const v = dt > 0 && dist < 6 ? dist / dt : 0; s.v += (v - s.v) * (1 - Math.exp(-6 * dt)); s.t += dt; s.X = X; s.Z = Z;
      const F = formOf(sp, a.kind); const air = sp.cls === 'air' && (a.z || 0) > 0.3;
      // (drawn as one skin: G.Fauna3D, posed by G.FaunaAnim — while there are rows; past them, the farthest in sight as the pieces,
      // not left out: L-988; a dead one only as a skin)
      const fz = fauna && frow < MAXA && G.Fauna3D.has(a.kind) && (!air || G.Fauna3D.hasFly(a.kind));
      if (!fz && idx >= MAXA) continue;
      if (a.dead && !fz) continue; const gc = fz ? gestureOf(a, sp, s, dt, X, Z, heldBy, air) : null; // (the gesture, death, the hold: D-280)
      const u = (0.5 + (sp.size || 1) * 0.9) / 4 * (a.big || 1) * (a.age !== undefined && a.age < 1 ? 0.6 : 1); // (metres to the god's unit)
      const run = G.clamp(s.v / 3, 0, 1.4); s.ph += dt * (F.biped ? (s.v * 6 / Math.max(0.4, F.leg * u * 2) + 0.4) : (s.v * 0.55 / Math.max(0.4, F.leg * u * 2) + 0.06)); // (four legs: strides; two: radians)
      const col = F.col, dark = darker(col, 0.78), bel = F.belly || darker(col, 1.12);
      // (over a boulder's tile the feet go up onto the stone, as the people's do)
      const Yf = sp.cls === 'water' || air || a.swim ? W.groundH(a.x, a.y) * HM : Math.max(groundY(a.x, a.y), G.Space.stoneTop(X, Z), degrauDe(s, X, Z)); // (and onto a door's steps: L-2964)
      // (a beast first seen stands where the ground is — not rising to it from the height 0, out of the ground, as before)
      s.Y = s.Y === null || Math.abs(Yf - s.Y) > 3 ? Yf : s.Y + (Yf - s.Y) * (1 - Math.exp(-14 * dt));
      const Y = s.Y + (air ? Math.max(0.5, (a.z || 0) * 0.22) : !air && (a.z || 0) > 3 ? (G.Arvore3D ? G.Arvore3D.perchY(a) : Math.min(4, a.z * 0.22)) : 0) + (sp.cls === 'amph' && W.waterH && S.type[W.idx(Math.floor(a.x), Math.floor(a.y))] <= G.T.RIVER ? -0.3 : 0);
      const fsc = fz ? G.Fauna3D.scaleOf(a.kind) * (a.big || 1) * (a.age !== undefined && a.age < 1 ? 0.55 + 0.45 * Math.max(0, a.age) : 1) : 1;
      const fsize = fz ? G.Fauna3D.sizeOf(a.kind) * fsc / G.Fauna3D.scaleOf(a.kind) : 0;
      if (!inField(X, Y, Z, Math.max(0.6, fz ? fsize * 0.6 : F.len * u))) { Fe.cortadas++; continue; } // (outside the eye's field: not drawn)
      s.f = bf; drawn.push(a.id);
      if (d2 < 576 && !fz) nNear = idx + 1;
      const fp = gc ? framePos(a, s, gc, X, Y, Z, fsc) : null;
      const m = fp ? M.root.makeTranslation(fp[0], fp[1], fp[2]) : M.root.makeTranslation(X, Y, Z); M.b.makeRotationY(-s.yaw); m.multiply(M.b);
      // (on a slope a beast of four legs lies along it: pitched by the ground under its fore and hind feet, rolled by the ground
      // at its sides — its feet neither in the air nor in the ground; eased, so it never snaps)
      if (!air && !a.swim && !(gc && gc.snap) && (fz ? G.Fauna3D.form(a.kind).meta.fam !== 'bird' : !F.biped)) {
        const hl = (fz ? fsize * 0.4 : F.len * u * 0.42), hw = hl * 0.45, c = Math.cos(s.yaw), n = Math.sin(s.yaw), k = 1 / TL;
        const gf = groundY(a.x + c * hl * k, a.y + n * hl * k), gb = groundY(a.x - c * hl * k, a.y - n * hl * k), gl = groundY(a.x - n * hw * k, a.y + c * hw * k), gr = groundY(a.x + n * hw * k, a.y - c * hw * k);
        const wp = G.clamp(Math.atan2(gf - gb, 2 * hl), -0.5, 0.5), wr = G.clamp(Math.atan2(gl - gr, 2 * hw), -0.4, 0.4), e = 1 - Math.exp(-8 * dt);
        s.tp = s.tp === undefined || dt <= 0 ? wp : s.tp + (wp - s.tp) * e; s.tr = s.tr === undefined || dt <= 0 ? wr : s.tr + (wr - s.tr) * e;
        M.c.makeRotationZ(s.tp); m.multiply(M.c); M.c.makeRotationX(-s.tr); m.multiply(M.c);
      }
      // (grazing: a beast that eats grass lowers its head now and then while it stands)
      const grazer = sp.diet === 'herb' || sp.diet === 'browse' || (sp.diet === 'insect' && (sp.town || sp.dom)); const wantG = grazer && s.v < 0.15 && Math.sin(s.t * 0.35 + a.id) > 0.1 ? 1 : 0; s.graze += (wantG - s.graze) * (1 - Math.exp(-2 * dt));
      if (fz) { beastSkin(a, sp, s, m, fsc, d2, dt, frow, X, Y, Z, air || gc.ground, gc); frow++; continue; }
      for (const n of BP) bhide(n[0], idx);
      if (F.bird && air) {
        // a bird in the air: a body, wings beating (slower while it glides), a tail
        const L = F.len * u * 0.6, sw = F.span * u * 1.4; const fl = Math.sin(s.t * (sp.size > 1 ? 5 : 11) + a.id) * 0.7;
        bput('body', idx, m, 0, 0, 0, L, L * 0.45, L * 0.5, col); bput('head', idx, m, L * 0.5, L * 0.12, 0, L * 0.4, L * 0.38, L * 0.36, F.head || col); bput('snout', idx, m, L * 0.72, L * 0.1, 0, L * 0.09, L * 0.3, L * 0.09, F.beak, 0, 0, -Math.PI / 2);
        for (const sd of [-1, 1]) bput(sd < 0 ? 'wing0' : 'wing1', idx, m, 0, L * 0.05, sd * sw * 0.5 * Math.cos(fl), L * 0.55, 0.03, sw, F.wingc, sd * fl);
        bput('tail', idx, m, -L * 0.6, 0, 0, L * 0.35, L * 0.08, L * 0.3, F.wingc);
        idx++; continue;
      }
      if (F.biped) {
        // a bird afoot (a hen, a pigeon, an ostrich, a heron): two legs stepping, the head nodding with the steps
        const L = F.len * u * 0.7, legL = F.leg * u * 0.45, nk = F.neck * u * 0.45, H = F.h * u * 0.35; const bodyY = legL + H * 0.5;
        const step = Math.sin(s.ph) * 0.6 * G.clamp(s.v, 0, 1); const nod = (F.nod || s.v > 0.1 ? Math.sin(s.ph * 2) * 0.06 : 0) - s.graze * 0.0;
        if (F.upright) { bput('body', idx, m, 0, legL + H * 0.6, 0, H * 0.55, H * 1.1, H * 0.55, col); bput('mane', idx, m, H * 0.12, legL + H * 0.55, 0, H * 0.35, H * 0.9, H * 0.45, F.belly || col); }
        else bput('body', idx, m, 0, bodyY, 0, L, H, L * 0.62, col);
        const hx = (F.upright ? 0.05 : L * 0.42) + nod, hy = F.upright ? legL + H * 1.25 : bodyY + H * 0.3 + nk;
        if (!F.upright && nk > 0.05) bput('neck', idx, m, L * 0.35 + nod * 0.5, bodyY + H * 0.2 + nk * 0.5, 0, H * 0.28, nk + H * 0.2, H * 0.28, col, 0, 0, -0.25);
        const hr = Math.max(0.05, H * 0.42); bput('head', idx, m, hx, hy, 0, hr, hr, hr * 0.9, F.head || col);
        bput('snout', idx, m, hx + hr * 0.55, hy - hr * 0.08, 0, hr * 0.28, hr * 0.7, hr * 0.28, F.beak || '#e8b83a', 0, 0, -Math.PI / 2);
        if (F.comb) bput('mane', idx, m, hx, hy + hr * 0.5, 0, hr * 0.5, hr * 0.5, hr * 0.15, F.comb);
        for (const [n, sd] of [['eye0', -1], ['eye1', 1]]) bput(n, idx, m, hx + hr * 0.3, hy + hr * 0.15, sd * hr * 0.38, hr * 0.16, hr * 0.16, hr * 0.12, '#141210');
        for (const [n, sd] of [['leg0', -1], ['leg1', 1]]) limb(n, idx, m, 0, legL + 0.02, sd * L * 0.16, legL, Math.max(0.025, legL * 0.12), sd * step, F.legc || dark);
        if (F.tail === 'fan') bput('tail', idx, m, -L * 0.48, bodyY + H * 0.25, 0, L * 0.18, H * 0.75, L * 0.42, F.wingc || dark, 0, 0, 0.6);
        idx++; continue;
      }
      // a beast on four legs (or none: a seal, a snake): its body, neck and head; legs trotting in diagonal pairs
      const L = F.len * u, H = F.len * u * 0.36 * (1 + (F.stout || 0) * 0.22) * (F.low ? 0.45 : 1), Wd = H * (F.stout ? 0.95 : 0.78);
      const legL = F.leg * u * 0.62, nk = F.neck * u * 0.5; const bodyY = (F.low ? H * 0.55 : legL + H * 0.42) + (F.hop ? Math.abs(Math.sin(s.ph * TAU)) * 0.12 * run : (run > 0.95 ? Math.sin(s.ph * TAU) * 0.05 : Math.abs(Math.sin(s.ph * TAU * 2)) * 0.022 * G.clamp(run * 2, 0, 1)));
      // (the body breathes when it stands, rocks nose up and down in a gallop)
      const pitch = run > 0.95 ? Math.sin(s.ph * TAU + 1.2) * 0.09 : 0; const brb = 1 + Math.sin(s.t * 2.1 + a.id) * 0.012 * (1 - G.clamp(run * 3, 0, 1));
      bput('body', idx, m, 0, bodyY, 0, L, H * brb, Wd * brb, col, 0, 0, pitch);
      if (F.hump) bput('mane', idx, m, -L * 0.05, bodyY + H * 0.45, 0, L * 0.38, H * 0.55, Wd * 0.7, col);
      if (F.shell) bput('mane', idx, m, 0, bodyY + H * 0.2, 0, L * 0.9, H * 1.1, Wd * 1.05, F.shell);
      // (neck up and forward, lower while grazing; the head at its end)
      const na = (F.neck > 3 ? 0.35 : 0.9) + s.graze * 1.6 + Math.sin(s.ph * TAU * 2) * 0.07 * G.clamp(run * 2.5, 0, 1) * (run > 0.95 ? 0.4 : 1); const nx = L * 0.38, ny = bodyY + H * 0.2; // (the head nods with the steps)
      const hx = nx + Math.sin(na) * (nk + H * 0.2), hy = ny + Math.cos(na) * (nk + H * 0.2) - (F.low ? H * 0.3 : 0);
      if (nk > 0.04) bput('neck', idx, m, (nx + hx) / 2, (ny + hy) / 2 - nk * 0.15, 0, H * 0.42, nk + H * 0.35, Wd * 0.5, col, 0, 0, -na);
      const hr = H * (F.low ? 0.9 : 0.62) * (F.trunk ? 1.3 : 1); bput('head', idx, m, hx, hy, 0, hr * 1.05, hr * 0.85, hr * 0.8, col);
      const sn = (0.45 + (F.snout || 0) * 0.35) * hr; bput('snout', idx, m, hx + hr * 0.35 + sn * 0.4, hy - hr * 0.12 - s.graze * hr * 0.2, 0, hr * 0.5, sn, hr * 0.42, F.snout >= 2 || F.low ? col : darker(col, 0.92), 0, 0, -Math.PI / 2 - 0.25 * (1 - (F.low ? 1 : 0)));
      if (F.trunk) limb('tail', idx, m, hx + hr * 0.6, hy - hr * 0.1, 0, hr * 1.7, hr * 0.3, 0.25 + Math.sin(s.t * 1.3) * 0.15, col);
      for (const [n, sd] of [['eye0', -1], ['eye1', 1]]) bput(n, idx, m, hx + hr * 0.42, hy + hr * 0.18, sd * hr * 0.36, hr * 0.12, hr * 0.12, hr * 0.1, '#141210');
      if (F.ear) for (const [n, sd] of [['ear0', -1], ['ear1', 1]]) { const big = F.trunk ? 1 : 0; bput(n, idx, m, hx - hr * 0.15, hy + hr * (big ? 0 : 0.35), sd * hr * (big ? 0.6 : 0.3), hr * 0.32 * F.ear * (big ? 0.5 : 1), hr * 0.5 * Math.min(2.6, F.ear), hr * (big ? 0.9 : 0.16) * Math.min(1.5, F.ear), big ? darker(col, 0.9) : dark, sd * (big ? 1.3 : 0.25), 0, F.hop ? 0.1 : -0.2); }
      if (F.horn === 'antler') for (const [n, sd] of [['horn0', -1], ['horn1', 1]]) bput(n, idx, m, hx - hr * 0.1, hy + hr * 0.5, sd * hr * 0.25, hr * 0.12, hr * 1.6, hr * 0.12, '#d8c8a8', sd * 0.5, 0, -0.35);
      else if (F.horn === 'nose') bput('horn0', idx, m, hx + hr * 0.5, hy + hr * 0.15, 0, hr * 0.3, hr * 0.9, hr * 0.3, '#c8c0b0', 0, 0, -0.5);
      else if (F.horn === 'ossicone') for (const [n, sd] of [['horn0', -1], ['horn1', 1]]) bput(n, idx, m, hx - hr * 0.1, hy + hr * 0.5, sd * hr * 0.2, hr * 0.12, hr * 0.5, hr * 0.12, darker(col, 0.6));
      else if (F.horn) for (const [n, sd] of [['horn0', -1], ['horn1', 1]]) bput(n, idx, m, hx - hr * 0.05, hy + hr * 0.45, sd * hr * 0.3, hr * 0.1, hr * (F.horn === 'curl' ? 0.7 : 1.1), hr * 0.1, '#3a3028', sd * (F.horn === 'curl' ? 1.2 : 0.25), 0, 0.6);
      if (F.tusk) for (const [n, sd] of [['horn0', -1], ['horn1', 1]]) bput(n, idx, m, hx + hr * 0.55, hy - hr * 0.45, sd * hr * 0.25, hr * 0.1, hr * 0.7, hr * 0.1, '#f2ecd8', 0, 0, -1.1);
      if (F.mane) bput('mane', idx, m, hx - hr * 0.35, hy - hr * 0.1, 0, hr * 1.5, hr * 1.5, hr * 1.4, F.mane);
      // (legs: front and back, left and right, each of two bones; the gait by the speed — a walk, a trot, a gallop — each foot
      // lifted and folded as it swings forward, set down straight; a hopper's hind legs together)
      if (legL > 0.02) {
        const gait = run > 0.95 ? 'gallop' : run > 0.45 ? 'trot' : 'walk'; const OFF = GAIT[gait];
        const amp = (gait === 'gallop' ? 0.66 : gait === 'trot' ? 0.42 : 0.3) * G.clamp(run * 2.2, 0, 1); const lift = gait === 'gallop' ? 1.15 : gait === 'trot' ? 0.95 : 0.8;
        const l1 = (legL + H * 0.15) * 0.52, l2 = (legL + H * 0.15) * 0.5, rr = Math.max(0.03, Wd * 0.22);
        for (let k = 0; k < 4; k++) {
          const front = k < 2, sd = k % 2 ? 1 : -1; const th = (s.ph + (F.hop ? (front ? 0 : 0.5) : OFF[(front ? 0 : 2) + (sd > 0 ? 1 : 0)]) * TAU);
          const sw = Math.sin(th) * amp, fold = Math.max(0, Math.cos(th)) * amp * lift; // (forward swing while cos > 0: the foot in the air)
          const hs = Math.sin(s.ph * TAU); const a1 = F.hop ? (front ? 0.3 : -0.4) * hs * run : sw, a2 = F.hop ? (front ? -0.3 : 0.5) * Math.max(0, hs) * run : (front ? -fold * 1.1 : fold * 0.9);
          limb2(k, idx, m, (front ? 1 : -1) * L * 0.32, bodyY - H * 0.15, sd * Wd * 0.3, l1, l2, rr, a1 - (front ? 0 : a2 * 0.35), a2, front ? darker(col, 0.9) : dark, darker(col, 0.45));
        } }
      else if (F.tail === 'flipper') { for (const [n, sd] of [['leg0', -1], ['leg1', 1]]) bput(n, idx, m, L * 0.2, bodyY - H * 0.35, sd * Wd * 0.55, L * 0.3, 0.04, L * 0.15, dark, 0, sd * 0.4, 0); }
      // (the tail: wagging for a dog, hanging for most, flat for a beaver, long and low for a crocodile)
      if (F.tail && !F.trunk) {
        const tL = F.tail === 'croc' ? L * 0.8 : F.tail === 'long' ? L * 0.7 : F.tail === 'bushy' ? L * 0.55 : F.tail === 'puff' ? H * 0.4 : F.tail === 'flat' ? L * 0.35 : L * 0.4;
        const tr = F.tail === 'bushy' ? H * 0.3 : F.tail === 'puff' ? H * 0.4 : F.tail === 'croc' ? H * 0.5 : F.tail === 'flat' ? H * 0.35 : H * 0.12;
        const wag = F.tail === 'wag' ? Math.sin(s.t * 9) * 0.6 : F.tail === 'croc' ? Math.sin(s.ph * TAU) * 0.25 : Math.sin(s.t * 1.7 + a.id) * 0.15 + Math.sin(s.ph * TAU) * 0.12 * G.clamp(run, 0, 1);
        const ta = F.tail === 'croc' || F.tail === 'flat' ? -Math.PI / 2 - 0.05 : F.tail === 'wag' || F.tail === 'bushy' ? -2.2 : -0.35;
        limb('tail', idx, m, -L * 0.45, bodyY + (F.tail === 'croc' ? -H * 0.1 : H * 0.15), 0, tL, tr, ta, F.tail === 'puff' ? '#f4f0ea' : dark, wag);
      }
      idx++;
    }
    // (beyond 24 m the eyes and the hooves are a pixel: not drawn — a sixth of a beast's triangles)
    beastMesh.forEach((m, k) => { m.count = BFAR.has(BP[k][0]) ? Math.min(nNear, idx) : idx; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; });
    if (fauna) G.Fauna3D.end();
    Fe.count = idx + frow; Fe.peles = frow;
    // (the view's memory of the beasts out of sight's reach for a while is let go — not all of it at once: the standing beasts lost
    // which way they faced and turned all together to the east, L-989)
    if (bvis.size > 400) { for (const [id, s] of bvis) if (bf - (s.u || 0) > 90) bvis.delete(id); if (bvis.size > 1200) bvis.clear(); }
  };
})(window.G);
