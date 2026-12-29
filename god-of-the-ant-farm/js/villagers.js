'use strict';
// ============================================================
//  Villagers: data, needs, utility-AI decisions, task machines
// ============================================================
(function (G) {
  let N = G.N; const T = G.T, W = G.W;
  G.mapHooks.push(n => { N = n; });
  const Vg = G.Vg = {};
  const SKIN = ['#f3cfae', '#e6b48f', '#cf9669', '#a8744c', '#7d5236', '#5e3c26'];
  const HAIR = ['#2b1d14', '#4a3020', '#6e4a2c', '#a8793a', '#d6b26a', '#8c3a1d', '#151515', '#5a2f1c'];
  const KID_CLOTH = ['#4fa0d8', '#e36d8a', '#6cc27a', '#f0b340', '#9a7fd6', '#ef8a4a'];
  const TRAITS = ['Corajoso', 'Medroso', 'Trabalhador', 'Preguiçoso', 'Curioso', 'Sociável', 'Devoto', 'Cético', 'Romântico', 'Glutão', 'Resistente'];
  const CONFLICT = { Corajoso: 'Medroso', Medroso: 'Corajoso', Trabalhador: 'Preguiçoso', Preguiçoso: 'Trabalhador', Devoto: 'Cético', Cético: 'Devoto' };
  G.TRAIT_F = { Corajoso: 'Corajosa', Medroso: 'Medrosa', Trabalhador: 'Trabalhadora', Preguiçoso: 'Preguiçosa', Curioso: 'Curiosa', Devoto: 'Devota', Cético: 'Cética', Romântico: 'Romântica', Glutão: 'Glutona' };
  G.traitName = (v, t) => (v.g === 'f' && G.TRAIT_F[t]) ? G.TRAIT_F[t] : t;

  function uniqueName(g, civ) {
    const used = new Set(); for (const v of G.S.villagers.values()) used.add(v.name);
    return G.Civ.personName(civ, g, used);
  }
  function rollTraits(parents) {
    const tr = [];
    for (const p of parents) if (p && p.traits && p.traits.length && G.R() < 0.4) { const t = G.pick(p.traits); if (!tr.includes(t)) tr.push(t); }
    const n = G.R() < 0.55 ? 2 : 1;
    let guard = 0;
    while (tr.length < n && guard++ < 20) {
      const t = G.pick(TRAITS);
      if (tr.includes(t) || tr.includes(CONFLICT[t])) continue;
      tr.push(t);
    }
    return tr.slice(0, 2);
  }

  // A person is always laid out with the same keys in the same order. The browser's engine reads a field of objects that
  // share a layout in one go; a thousand people, each with a layout of its own (fields come and go over a life), made every
  // step a third slower. Keys this list does not know join it at the end (they only cost their own person a little).
  const SHAPE = [
    'id', 'name', 'age', 'born', 'civ', 'hp', 'hunger', 'energy', 'role', 'x', 'y', 'z', 'vx', 'vy', 'vz', 'air',
    'held', 'path', 'pi', 'task', 'act', 'actT', 'carry', 'home', 'set', 'partner', 'mother', 'father', 'kids',
    'widow', 'devotion', 'fear', 'sick', 'preg', 'lastBirth', 'conceiveDay', 'mourn', 'courtCD', 'emo', 'face',
    'walkPh', 'moving', 'think', 'scan', 'sleeping', 'inside', 'hurt', 'speed', 'work', 'skin', 'hair', 'kidCloth',
    'st', 'lastCause', 'lastGod', '_armed', '_bow', '_civ', '_decap', '_fc', '_ford', '_levy', '_noStore', '_ok',
    '_paveCD', '_pfI', '_pfN', '_pfT', '_pool', '_q', '_ruler', '_saw', '_stray', '_tide', '_vetWar', '_wave',
    '_wax', '_wd', '_whale', 'aboard', 'arm', 'arrowT', 'arrows', 'babyOn', 'bio', 'boat', 'captive', 'carried',
    'carrier', 'caught', 'cells', 'chosen', 'coup', 'courage', 'deserter', 'downT', 'drinkDay', 'drinks', 'drunk',
    'dz', 'elite', 'ep', 'expCD', 'fishXp', 'fury', 'fx', 'fy', 'g', 'gear', 'grp', 'guestOf', 'hang', 'heavyN',
    'hero', 'hh', 'hhType', 'holdTorch', 'hood', 'hunt', 'immune', 'jail', 'jailUntil', 'job', 'kills', 'lantern',
    'lastBeast', 'lastBeastId', 'lastBy', 'learn', 'lost', 'lostT', 'merchant', 'mob', 'moves', 'navXp', 'news',
    'ord', 'palace', 'pe', 'prophet', 'purse', 'rebel', 'reigned', 'revolt', 'rioted', 'robe', 'robeMark', 'rua',
    'ruaEnd', 'ruaWhy', 'saw', 'sceneHold', 'secret', 'seekT', 'seen', 'shackTry', 'skill', 'stagT', 'thefts',
    'torch', 'traits', 'ug', 'unit', 'unmask', 'unpaid', 'vet', 'voyages', 'wound', 'wrecked',
    'diary', '_hungerT',
    // (the day of a thing done once a day: the bath, the drill, the show, the reading, the speech at the plaza — P2)
    'bathDay', 'trainDay', 'showDay', 'readDay', 'speakDay',
    // (the roof lost — the house that burnt, fell, was pulled down: social.js —, apart from the limbs lost: L-712)
    'roofLost',
    // (what the person lived in the god's hands: whom they met face to face, the quarters their feet were in — only possess.js
    // writes it, G.Possess.knows reads it: D-170)
    'ken',
    // (the trade that stays — D-210: the day the person took the trade they have, and the trade an emergency pulled them from,
    // to go back to — only the dealing of the trades writes them, village.js)
    'roleDay', 'roleBack',
    // (the gameplay base, D-336: the bag — { key: n }, the Depot's holder 'm:' — and the equipment — where the bag's things sit
    // on the body —; only inventario.js writes them, guard rule 111)
    'mochila', 'equip',
  // (the society, SOCIEDADE.md, D-541, D-542: the look's genome — only genoma.js writes it, 22a; who the person is, the ties, the
  // marks of who did what, the name in each community, the rumours known by name — only the soc-*.js files write them, 22b)
  'genoma', 'indole', 'lacos', 'marcas', 'fama', 'sabe',
  // (22b, D-632: the one who raises a child whose parents are gone — only soc-tutela.js writes it)
  'tutor',
  // (the interiors 2.0, P7: the clock the walk out of a building ends at — still inside till then, Vg.leave, D-765 —; the day of
  // the last evening at the tavern, which act-taverna.js writes — one a day, D-760)
  'saiT', 'tavDay',
  // (the drink in the body, T2 — D-830: the blood and the stomach, the night's top, the clock of the faint, the hangover, wet from a drink
  // thrown over one — only embriaguez.js writes them, guard rule 360)
  'ebrio', 'ebrioG', 'ebrioP', 'ebrioD', 'ressaca', 'molhado',
  ];
  const SHAPED = new Set(SHAPE);
  Vg.shape = function (o) {
    for (const k in o) if (!SHAPED.has(k)) { SHAPED.add(k); SHAPE.push(k); }
    const v = {}; for (let i = 0; i < SHAPE.length; i++) { const k = SHAPE[i]; v[k] = o[k]; }
    return v;
  };

  Vg.create = function (o) {
    const S = G.S;
    const m = o.mother ? G.person(o.mother) : null, f = o.father ? G.person(o.father) : null;
    const g = o.g || (G.R() < 0.5 ? 'f' : 'm');
    const traits = o.traits || rollTraits([m, f]);
    const home = S.settlements.get(o.set); const civId = o.civ || (home ? G.Civ.idOfFac(home.fac) : null); const civ = G.CIVS[civId];
    // (the courage is the person's, never the people's — 22b D-572: the culture's boldness stays in the people's institutions, the
    // risk of its expeditions and the weight of its levies, civs.js traits)
    let courage = G.clamp(0.45 + (G.R() - 0.5) * 0.5 + (traits.includes('Corajoso') ? 0.35 : 0) - (traits.includes('Medroso') ? 0.35 : 0), 0, 1);
    // (a child comes with the role its age gives — 'bebe' under 2, 'crianca' under 16, the dealing's own rule (assignJobs) —, not
    // with none until the next dealing, four seconds on: the load gave it at once, and a newborn's role changed across a save,
    // L-630. A grown one waits for the dealing, where the elder's comes with its story, G.Life.onRole)
    const role0 = o.age < 2 ? 'bebe' : o.age < 16 ? 'crianca' : null;
    const v = Vg.shape({
      id: o.id || S.nextId++, name: o.name || uniqueName(g, civId), g, age: o.age, born: S.day - o.age, civ: civId || null,
      hp: 100, hunger: G.rr(5, 35), energy: G.rr(65, 100),
      role: role0, x: o.x, y: o.y, z: 0, vx: 0, vy: 0, vz: 0, air: false, held: false,
      path: null, pi: 0, task: null, act: '', actT: 0, carry: null,
      home: 0, set: o.set, partner: 0, mother: o.mother || 0, father: o.father || 0, kids: [], widow: 0,
      courage, traits, devotion: traits.includes('Devoto') ? G.rr(10, 20) : G.rr(1, 7), fear: 0,
      sick: 0, preg: 0, lastBirth: -99, conceiveDay: -1, mourn: 0, courtCD: G.rr(5, 25),
      emo: null, face: G.R() < 0.5 ? 1 : -1, walkPh: G.R() * 10, moving: false,
      think: G.R(), scan: G.R() * 0.3, sleeping: false, inside: 0, hurt: 0,
      speed: G.rr(1.25, 1.5), work: traits.includes('Trabalhador') ? 1.25 : traits.includes('Preguiçoso') ? 0.8 : 1,
      skin: o.skin || (m && f ? (G.R() < 0.5 ? m.skin : f.skin) : G.pick(civ ? civ.skin : SKIN)),
      hair: o.hair || (m && f ? (G.R() < 0.5 ? m.hair : f.hair) : G.pick(civ ? civ.hair : HAIR)),
      kidCloth: G.pick(KID_CLOTH), st: { wood: 0, food: 0, stone: 0, built: 0 }, lastCause: 'unknown', lastGod: false,
      genoma: o.genoma, indole: o.indole, // (one brought back from the dead, or come from elsewhere, keeps what was theirs)
    });
    if (!v.skin) v.skin = G.pick(SKIN); if (!v.hair) v.hair = G.pick(HAIR);
    S.villagers.set(v.id, v);
    // (whoever is born or comes into the world: the look's genome (22a) and who the person is (22b) — each a pure account of the
    // id, the world's seed and the parents, never a draw of the world's chance, in the order registered; a hook fills only what
    // the person has not got: one brought back from the dead keeps theirs — SOCIEDADE.md, D-541)
    for (let i = 0; i < Vg.born.length; i++) Vg.born[i](v, m, f, o);
    // (one brought back from the dead keeps the life already written: nobody is born twice)
    if (!o.back) G.Life && G.Life.onCreate(v);
    return v;
  };
  Vg.born = [];

  // ------------------------------ helpers ------------------------------
  const cap = v => (v.age < 12 ? 1 : v.age < 16 ? 2 : v.age >= 62 ? 2 : 4);
  // (the room left in the hands for more of the plain good they hold: a work's yield goes on top of it, never over another thing — L-583)
  const room = v => Math.max(0, cap(v) - (v.carry && v.carry.n > 1e-6 ? v.carry.n : 0));
  Vg.cap = cap;
  Vg.workMul = v => workMul(v);
  const isAdult = v => v.age >= 16 && v.age < 62;
  function workMul(v) {
    let m = v.work * (v.sick > 0 ? 0.5 : 1) * (v.mourn > 0 ? 0.85 : 1) * (v.fear > 70 ? 0.85 : 1);
    const fid = G.Fac.idOfV(v);
    if (Vg.workshopFac.has(fid)) m *= 1.15;
    if (v.captive) m *= 0.8;
    else { const f = G.Fac.get(fid); if (f && G.Politics.tyr(f)) m *= 1.08; }
    // the trade learned as a child goes faster; a lost arm makes everything slower
    if (v.skill && v.skill === v.role) m *= 1.15;
    if (v.lost) m *= v.lost.armL || v.lost.armR ? 0.72 : v.lost.leg ? 0.85 : 1;
    if (G.S.blessed) m *= 1.5; // years of plenty: everything gets done faster
    return m;
  }
  // a place that could not be reached is not searched for again at once: a failed search is the most
  // expensive kind (it spends the whole budget), and behind the cliffs of the highlands they are common
  Vg.goto = function (v, x, y, adj, maxNodes) {
    const ti = W.inb(x, y) ? W.idx(x, y) * 2 + (adj ? 1 : 0) : -1; const now = G.S.clock;
    if (ti === v._pfI && now - v._pfT < 12) { v.path = null; return false; }
    // (a long way the map of regions says is open, its budget spent before it was found — out of a walled town, round a lake:
    // the exact search floods the ground all round —: searched once more, greedier, as the skip searches every way; a trader
    // home from a caravan stood two minutes inside the walls of the town she had traded with, every search of her way home
    // spent, and then stayed there, L-343. A short way that fails is a shut gate, not the budget: no second search)
    const p = W.findPath(v.x, v.y, x, y, adj, maxNodes) || (ti >= 0 && G.dist(v.x, v.y, x, y) >= 24 && W.canWalk(v.x, v.y, x, y, !!adj || !W.walkable(W.idx(x, y))) ? W.findPath(v.x, v.y, x, y, adj, Math.max(maxNodes || 0, 12000), W.PATH_GREEDY) : null);
    if (!p) { v.path = null; v._pfI = ti; v._pfT = now; v._pfN = (v._pfN || 0) + 1; return false; }
    // (where the way was asked to go, for a way found again on the road: L-352)
    p.to = [x, y, !!adj];
    v.path = p; v.pi = 0; v._pfN = 0; return true;
  };
  // a way found again on the road goes where the way was asked to go — beside it only if that is blocked now —, never beside
  // the end of the way it had: each new way ended one tile nearer (L-352), and the step that would enter a tile a building
  // came up on found its way to beside the end of the old one — the woman sent twelve tiles up a lane, a well risen in it,
  // stood a tile and a half short, told she was there (L-431)
  function wayAgain(v) {
    const to = v.path.to, last = v.path[v.path.length - 1];
    return to ? Vg.goto(v, to[0], to[1], to[2] || !W.walkableXY(to[0], to[1])) : Vg.goto(v, last[0], last[1], true);
  }
  // the reach of the blow that kills a beast — and of the arm that takes its body up from where feet don't go
  const HIT = 1.2;
  // where the feet stand to take up what lies where they don't go: the point of the ground beside it nearest to it that the
  // walker reaches (the eight tiles round its own); none: it lies out in the water, or walled in
  function edgeBy(v, x, y) {
    const tx = Math.floor(x), ty = Math.floor(y); let best = null, bd = 1e9;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
      const nx = tx + dx, ny = ty + dy; if ((!dx && !dy) || !W.walkableXY(nx, ny)) continue;
      const px = G.clamp(x, nx + 0.12, nx + 0.88), py = G.clamp(y, ny + 0.12, ny + 0.88), d = G.dist(px, py, x, y);
      if (d < bd && W.reaches(v, px, py)) { bd = d; best = [px, py]; }
    }
    return best;
  }
  // a tree, bush or boulder up on a ledge nobody from this town can climb to: for a day they go for another one
  const cantReach = (o, v) => !!o.noPath && G.S.clock - (o.noPath[v.set] || -1e9) < G.DAY_LEN;
  const noReach = (o, v) => { (o.noPath || (o.noPath = {}))[v.set] = G.S.clock; };
  // approach a small object (tree/bush/rock) standing just beside it
  function approach(v, ox, oy) {
    const dx = v.x - ox, dy = v.y - oy; const d = Math.hypot(dx, dy) || 1;
    const tx = ox + dx / d * 0.42, ty = oy + dy / d * 0.42;
    if (W.walkableXY(tx, ty)) { if (Vg.goto(v, tx, ty, false)) return true; }
    return Vg.goto(v, ox, oy, true);
  }
  function claimedByOther(obj, v) {
    if (!obj.claim || obj.claim === v.id) return false;
    const o = G.S.villagers.get(obj.claim);
    if (!o || !o.task || o.task.id !== obj.id) { obj.claim = 0; return false; }
    return true;
  }
  const arrived = v => !v.path || v.pi >= v.path.length;
  function setTask(v, t) {
    if (v.jail && G.Crime) { const kept = G.Crime.keeps(v, t); if (kept) return kept; }
    // (a body the player lives: the world asks first — a request becomes a call, a force of the world takes the body back)
    if (G.S.avatar && G.S.avatar.id === v.id && G.Possess) { const kept = G.Possess.ask(v, t); if (kept) return kept; }
    // (the water in the hands lives inside its errand — the house's jar on its way home, the bucket for a fire —: another
    // task cuts the errand and the water is set down, poured out in the ledger; a scene only lends the person for a moment.
    // It stayed in the hands, and the work that came next began over it — L-300. At home, or at its door, the next errand
    // that goes on at home — to bed, the evening by the fire: t.stay — takes the house's jar in first, by the same door)
    if (v.carry && v.carry.k === 'water' && t.type !== 'water' && t.type !== 'fire' && t.type !== 'scene' && G.Life && G.Life.jarHome) {
      const h = v.carry.jar && v.home && t.stay === v.home ? G.S.buildings.get(v.home) : null;
      G.Life.jarHome(v, G.Village.livable(h) && (v.inside === h.id || atDoor(v, h)) ? h : null); // (L-371)
    }
    // (an errand that goes on in the building one is in — t.stay: from the fire to the table, to bed — keeps one there: the
    // door is for going out. And the mark of the god's body leaves it where it was taken, in the room: the errand had ended
    // before the mark, and the mark — an errand like any other to «one left in a building with no errand» — put the body
    // out at the door, its inner floor still written, L-741)
    // (and the next errand of one inside: the way out first, on foot — walked, or run from what cannot wait, D-765, D-1044)
    const fica = !!v.inside && (t.stay === v.inside || t.type === 'avatar'); if (fica && t.type !== 'avatar') atPlace(v);
    Vg.endTask(v, fica ? { stay: v.inside } : v.inside && !Vg.waits(t) ? { run: 1 } : undefined);
    t.age = 0; if (t.st === undefined) t.st = 0;
    v.task = t; v.act = ''; v.actT = 0;
    if (fica && t.type !== 'avatar') goBack(v, t);
    return t;
  }
  function emote(v, k, t) { v.emo = { k, t: t || 2.5 }; }
  // who is let go — by the law, by an order, by a crowd that is no place for them — goes home, on foot, and nothing of the day stops them
  // on the way (a child's bedtime did, childDecide): the one errand of it. Inside a building, out by its doors first, as any errand
  Vg.paraCasa = function (v, por) { const t = { type: 'acasa', pri: 3.2, kind: 'acasa', st: 0 }; if (por) t.por = por; return setTask(v, t); };
  Vg.give = function (v, t) {
    // (the body the player lives: a request is a call it may answer; a force of the world goes through setTask and takes it)
    if (G.S.avatar && G.S.avatar.id === v.id && G.Possess) { if (!G.Possess.FORCE[t.type]) { G.Possess.ask(v, t); return false; } setTask(v, t); return true; }
    if (v.sleeping || v.inside || v.air || v.held || v.age < 3) return false;
    if (Vg.busy(v, t)) return false;
    setTask(v, t); return true; };
  // (the hands busy, D-094: an errand from outside — Vg.give, and the calls of the square other modules give by setTask, who
  // ask this first — takes one only from a task of less priority than its own, never from a load that has somewhere to go,
  // nor from the leg of an operation under way (G.Act.leg: the crate kept for one until it is delivered, the material
  // fetched for a work until it is there, a sale at the counter — not the work of days, not the day at the stall); what
  // cannot wait — 3 or more: fire, panic, war, a dragon — passes, and an operation's own next step for one of its people.
  // The body the player lives is never asked: what the world sends it is a call (Vg.give, above). A funeral (1,1) took a
  // docker on his way to the crate kept for him (1,1), a cave (1,25) another, an execution (1,95) one with a purchase in his
  // hands on his way home)
  Vg.busy = function (v, t) {
    const p = t.pri || 0; if (p >= 3 || (G.S.avatar && G.S.avatar.id === v.id)) return false;
    const own = !!(t.op && v.task && v.task.op === t.op);
    if (v.task && !own && (v.task.pri || 0) >= p) return true;
    if (busyHands(v, t)) return true;
    return !own && !!(G.Act && G.Act.leg && G.Act.leg(v));
  };
  // (the hands alone: a load that has somewhere to go, or a leg under way — for a call above 3 that still waits for them, the
  // feast's)
  const HANDS = { type: '', pri: 0 };
  Vg.handsBusy = v => !(G.S.avatar && G.S.avatar.id === v.id) && (busyHands(v, HANDS) || !!(G.Act && G.Act.leg && G.Act.leg(v)));
  // who a town can send away for good — the founders of a new village, the colonists of a ship —: one here and at liberty, not
  // in the middle of something. Never the god's body (the player takes it where it goes, D-098), one in the cell (only
  // crime.js opens it), aboard, in the god's hand, in the air or under the ground, a captive, one of a voyage, nor one on an
  // errand that cannot wait — a soldier, an envoy, a caravan, a load on its way. The founders took them all: the body walked
  // off and the god was put out of it, the prisoner walked out of the cell, the peace went unsaid (L-440)
  Vg.canSend = function (v) {
    if (!v || v.captive || v.jail || v.aboard || v.held || v.air || v.ug || (G.S.avatar && G.S.avatar.id === v.id)) return false;
    if (v.task && ((v.task.pri || 0) >= 3 || (G.War && G.War.busyDiplomat(v)))) return false;
    if (G.Expe && G.Expe.memberOf(v.id)) return false;
    // (nor one whose day is at home — in bed with a fever or a bad wound, the old one minding the little ones, the widowed in the
    // first half day of grief —, as the caravan and a voyage's farewell ask (G.Trade.homeBound, L-773, L-799): the founders, the
    // colonists, a merchant ship's crew and the court that moves are sent another day; and a voyage's crew asks the same, L-819)
    if (G.Trade && G.Trade.homeBound(v)) return false;
    return !Vg.handsBusy(v);
  };
  // a family goes whole (L-440, L-823): who is not yet grown (Vg.grown: until then one lives with who raises them, D-2141, L-3557) of
  // who goes — of any of them — goes with them, and only with every parent of theirs alive in the town; null when one of them cannot go (can: the door of who may), so who goes
  // goes with all of theirs or stays. The colony took a widowed father alone and left his children in the cave's refuge, and a
  // couple's last children stayed on the quay when the ship was full (L-823)
  Vg.familyOf = function (adults, setId, can) {
    const S = G.S; const ids = new Set(adults.map(v => v.id)); const kids = [];
    for (const k of S.villagers.values()) {
      // (and the ones they raise: the orphan goes with who took it in — G.Tutela, 22b D-632)
      if (k.set !== setId || Vg.grown(k) || !(ids.has(k.mother) || ids.has(k.father) || (k.tutor && ids.has(k.tutor))) || ids.has(k.id)) continue;
      if (!can(k)) return null;
      for (const pid of [k.mother, k.father]) { if (!pid || ids.has(pid)) continue; const o = S.villagers.get(pid); if (o && o.set === setId && !o.captive) return null; }
      kids.push(k);
    }
    return kids;
  };
  // (hands busy with a load that has somewhere to go — an operation's crate, a purchase on its way home, goods for a stall:
  // an errand from outside waits until it is there, unless it is about that load or cannot wait; an errand that takes the
  // hands — a cave, a whale, a theft — would put its own things in them over it, and the load would be gone unwritten)
  function busyHands(v, t) {
    let c = v.carry;
    // (the second pair of hands under a heavy crate are as busy as the first: the crate the one who leads holds is theirs too —
    // G.Act.pair; a cave took the helper from under one and the lead went on alone with the helper's name on it, L-330)
    if (!(c && c.n > 1e-6) && v.task && v.task.st === 2 && G.Act && G.Act.pair) { const p = G.Act.pair(v); const l = p && p.side === 'tras' && G.S.villagers.get(p.lead); if (l) c = l.carry; }
    if (!c || !(c.n > 1e-6) || !(c.op || c.to || c.cid)) return false;
    if ((t.pri || 0) >= 3 || t.type === 'carga' || t.type === 'deliver') return false;
    return !(c.op && t.op === c.op);
  }
  Vg.emote = emote;

  // (o.keepLoad: the errand ends but the hands keep what they carry — the god taking the body goes on carrying it; o.stay:
  // the next errand goes on in the building one is in — nobody is let out at the door; o.run: out by the door at a run; o.now: at
  // once, with its reason, one of Vg.PORQUE)
  Vg.endTask = function (v, o) {
    const S = G.S; const t = v.task;
    // (the body the player lives: the world's orders reach it through setTask — a call it may answer, or a force of the world
    // that gives the body back (Possess.ask) —; an order that ends its errand first, from outside, would wake it in its bed and
    // put it out at the door before asking: the secret society's call to a hunter did, L-232)
    if (t && t.type === 'avatar' && S.avatar && S.avatar.id === v.id) return;
    // (one left in a building with no errand — the body given back in a room — goes out by its door with the next errand too,
    // and one left asleep with none wakes for it: never walking about «inside», nor asleep on their feet)
    if (!t) { if (v.age >= 2) { if (v.inside && !v.ug && !(o && o.stay === v.inside)) leave(v, o); v.sleeping = false; } return; }
    // (lent to a scene with the errand put aside to be given back — scene.js, take with keep —, and the scene's hold ended from
    // outside, by an errand of higher order or by death: the errand put aside ends too, with its own cleanup. It was dropped
    // in silence: a builder taken to «A Convocação» with four of wood counted on their way to a house went to eat, and the
    // work waited for ever for wood nobody brought — L-722. The scene that gives the errand back itself does not pass here)
    if (t.type === 'scene' && G.Scene && G.Scene.dropPrev) { const p = G.Scene.dropPrev(v); if (p) { v.task = p; Vg.endTask(v, o); v.task = t; } }
    G.Life && G.Life.onEndTask(v);
    G.Carnage && G.Carnage.onEndTask(v);
    if (t.type === 'chop') { const o = S.trees.get(t.id); if (o && o.claim === v.id) o.claim = 0; }
    else if (t.type === 'gather') { const o = S.bushes.get(t.id); if (o && o.claim === v.id) o.claim = 0; }
    else if (t.type === 'mine') { const o = S.rocks.get(t.id); if (o && o.claim === v.id) o.claim = 0; }
    else if (t.type === 'hunt' || t.type === 'fight') { const o = S.animals.get(t.id); if (o && o.claim === v.id) o.claim = 0; }
    // (a tending left before it was done — the herder called to the well, to a meal — frees the beast for the next one of the
    // pen: the mark of «being tended» stayed its twenty seconds on a turkey nobody was tending, and the other herder, finding
    // nothing to tend, turned to the pen's chores until the evening, L-709)
    else if (t.type === 'tend' && t.a && !t.did) { const o = S.animals.get(t.a); if (o && o.tended > S.clock) o.tended = 0; }
    else if (t.type === 'farm') { const b = S.buildings.get(t.id); if (b && b.crops && b.crops[t.k] && b.crops[t.k].c === v.id) b.crops[t.k].c = 0; }
    else if (t.type === 'fish' || t.type === 'quarry') { Vg.fishSpots.delete(t.spot); }
    else if ((t.type === 'mariscar' || t.type === 'pocas') && t.bx !== undefined && t.k > 0) { v.x = t.bx; v.y = t.by; } // (called away from the flats: back on the beach)
    else if (t.type === 'build') {
      // (the load counted on its way to the work, by what was counted — not by the hands: a builder who dies carrying has
      // given the load to the store before the task ends, and the work waited for it for ever; an errand given back later
      // counts its load again)
      const b = S.buildings.get(t.id);
      if (b && t.counted && t.mat && b.incoming && b.incoming[t.mat] !== undefined) b.incoming[t.mat] = Math.max(0, b.incoming[t.mat] - (t.cn || 0));
      t.counted = false;
    }
    if (v.inside && !(o && o.stay === v.inside)) leave(v, o); // (an errand let go while it waited at the door: the walk out goes on)
    v.sleeping = false;
    v.task = null; v.path = null; v.act = '';
  };
  // (by a building's door: at its front, where one goes in from — within r tiles of the door or of the tile before it)
  function atDoor(v, b, r) { r = r || 1.6; const d = V_door(b); const f = G.Village.frontTile(b); return G.dist(v.x, v.y, d[0], d[1]) <= r || G.dist(v.x, v.y, f[0], f[1]) <= r; }
  Vg.atDoor = atDoor;
  // (a way in that ended away from the door — a way dropped on the street: move() takes no way for arrived — is no way in:
  // nobody goes into a building from across the street, L-231)
  const IN_R = 3;
  Vg.IN_R = IN_R;
  // ------------------------------ the world through the door (D-1040 to D-1045) ------------------------------
  // THE DOORS TO USE. Nobody writes v.inside by hand (guard, rules 530 and 531): the world puts one in a building, moves one in
  // it and lets one out of it through these, and only here. For an errand of any file — a trade that comes later too, from its
  // own file:
  //   G.Vg.goIn(v, b, t, uses, o)   one at the door of b (walked there: G.Vg.gotoB, H.move) goes in for the errand t: by the way
  //        in, and the walk to a place of the plan for these uses ('oficiar', ['sentar', 'comer']…; none: the place the share-out
  //        gives), kept for them while they are at it (In.hold; o.choose and o.keep are In.hold's; o.passo: the share of one's
  //        own pace, for a load). One already in b walks from the place they are at to the new one. Gives the seconds of the walk
  //        (0: no plan, or there already). A door a trade has locked against this one (G.Portas.pode) lets nobody in: the errand
  //        ends there, and G.Portas.recusado(v) says which door and whose rule
  //   G.Vg.onWay(v)   still walking inside b to that place: the errand waits — if (G.Vg.onWay(v)) { v.act = ''; v.actT = 0; return; }
  //   G.Vg.endTask(v), the H.end(v) of an errand, G.Vg.setTask(v, another one): out by the door on foot, always; the next errand
  //        waits at the door (G.Vg.leaving(v) till then). Nothing to say and no list to be on. What cannot wait — an errand of 3
  //        and more that is no call (G.Vg.CALLS: a feast, a muster, a ship) — is run to (G.Vg.RUN), by the same way; t.anda on the
  //        new errand: walked whatever it weighs (the arrested one comes out of the house on foot)
  //   stay: b.id on the next errand   it goes on in the building one is in: nobody goes out for it, and one already walking to
  //        the door turns back from where they are
  //   G.Vg.pauseIn(v)   one step of a day's work over, and maybe another at the same post: the errand ends and one stays where
  //        one is; the next errand says stay: b.id when it goes on in there, else one walks out to it
  //   G.Vg.endTask(v, { now: why }) / G.Vg.putIn(v, b, why) / G.Vg.putOut(v, why)   the said exceptions, with no walk; why is one of
  //        G.Vg.PORQUE. Every other call is a person appearing in a room, and the checker says so (G.Vg.saltos, porta-inv.js)
  // To read who is at which door, what a door is, and to say what it is: G.Portas (portas.js, the manual at its head)
  // (out of a building by its door — the people's door, the plan's; the god's body stays where its own feet are)
  const isBodyId = v => !!(G.S.avatar && G.S.avatar.id === v.id);
  function fora(v, ali) { const b = G.S.buildings.get(v.inside); if (b && !ali && !isBodyId(v)) { const [dx, dy] = V_door(b); v.x = dx; v.y = dy; } v.inside = 0; v.saiT = 0; ways.delete(v.id); saidas.delete(v.id); }
  // (the reasons there are to be put in or out with no walk. Said by who does it: the save that gives back who was inside; a force of the world
  // with no floor left to walk on, or no way on foot — a building that falls, the prisoner of an island —; the god's hand; a scene that
  // begins with one on the spot; death; a ship's deck. Found here, of who has no walk to make: a building with no plan, or none of
  // its places reached from its door; a baby in arms; the god's own body, which has its feet; one at the door already)
  const PORQUE = { save: 1, 'força': 1, deus: 1, cena: 1, morte: 1, navio: 1, 'sem planta': 1, 'sem caminho': 1, colo: 1, 'o corpo do deus': 1, 'à porta': 1 }; Vg.PORQUE = PORQUE;
  // (each of them, for the checker and the proofs: who, the building, out or in, the reason, the world's clock; and how many of each)
  const saltos = { L: [], n: {} }; G.worldHooks.push(() => { saltos.L.length = 0; saltos.n = {}; }); Vg.saltos = () => saltos;
  function salto(v, b, out, why) { why = why || 'sem porquê'; saltos.n[why] = (saltos.n[why] || 0) + 1; saltos.L.push({ id: v.id, b, out, why, t: G.S.clock }); if (saltos.L.length > 120) saltos.L.splice(0, 40); }
  function outNow(v, why) { salto(v, v.inside, 1, why); fora(v); }
  // (which errands one walks out to — all under 3, and the calls: a muster, a feast, a ship, an embassy: hours and days of the world, a few
  // steps to the door are nothing to them —; the others, a danger, a fight, a force of the world, are run to)
  const CALLS = { fest: 1, band: 1, muster: 1, embark: 1, cais: 1, adeus: 1, envoy: 1, escort: 1, expl: 1, contato: 1, levar: 1, reembarque: 1, boardBack: 1, jail: 1, condemned: 1, justice: 1 }; Vg.CALLS = CALLS;
  Vg.waits = t => !!t && (!!t.anda || !!CALLS[t.type] || ((t.pri || 0) < 3 && !(G.Possess && G.Possess.FORCE && G.Possess.FORCE[t.type])));
  Vg.WALK_MAX = 8; // (the seconds of the longest walk out: a palace's hall)
  Vg.RUN = 1.4; // (a run inside, of one's walk: the street's own — flee, hide)
  // (each one's walk inside now — in from the door, out to it, from a place to another: the building, the places it goes between,
  // the seconds it takes and the world's clock it ends at —: read by In.passage and the doors of the way; once over, where one is. A walk
  // is not in the save, as the errands are not: one saved on the way in is back at the place, on the way out at the door)
  const ways = new Map(); G.worldHooks.push(() => ways.clear());
  Vg.wayIn = v => { const w = v ? ways.get(v.id) : null; return w && w.b === v.inside && w.until > G.S.clock ? w : null; };
  // (where one is on a walk now — a point of the plan's way, G.Portas.em — as a place of the plan to walk from; null: not on one)
  function midWay(v) { const q = Vg.wayIn(v) && G.Portas ? G.Portas.em(v) : null; return q ? { b: q.b, lv: q.lv, x: q.x, z: q.z, y: 0, use: 'caminho', item: null, it: null, q: -1 } : null; }
  // (the walk out is over at this step, and one's own turn in it has not come yet: one is at the door, whoever speaks first — the fire read in the needs, the enemy
  // earlier in the list of the people. The errand they gave began the walk again from the bed, at every arrival, for as long as the danger lasted: who
  // fled a burning house never came out of it, L-2548)
  const acabou = v => { const w = v.saiT && v.saiT <= G.S.clock ? ways.get(v.id) : null; return !!w && !!w.out && w.b === v.inside; };
  // the way out, on foot: from one's place in the plan to its door, in the seconds of one's walk, still inside till then — the next errand
  // waits at the door, D-765; at a run, from what cannot wait. One in the middle of a walk goes from where they are; one already on the
  // way out goes on, faster when they are to run (D-1044: the arrest, the coup, the refuge and the fire took one from the bed to the
  // street in the same step). o.now: at once, and why
  function leave(v, o) {
    if (Vg.posto(v)) return; if (acabou(v)) return fora(v);
    const S = G.S, run = !!(o && o.run); const w0 = Vg.wayIn(v); if (o && o.now) return outNow(v, o.now);
    if (w0 && w0.out && v.saiT > S.clock) { if (run && !w0.run) out(v, w0.from, (w0.until - S.clock) / Vg.RUN, w0.pace * Vg.RUN, 1, w0.m); return; }
    const In = G.Interiors, b = S.buildings.get(v.inside);
    if (!In || !In.walkIn || !b || !b.ip) return outNow(v, 'sem planta'); if (v.age < 2) return outNow(v, 'colo'); if (isBodyId(v)) return outNow(v, 'o corpo do deus');
    const mid = midWay(v), from = mid || (o && o.from) || In.placeOf(v); const c = mid ? In.pathIn(b, mid) : null;
    const m = mid ? (c ? c.len : Infinity) : metros(b, from); const w = walkOf(v, m);
    if (!w) return outNow(v, m > 0.05 ? 'sem caminho' : 'à porta');
    if (run) out(v, from, w.s / Vg.RUN, w.pace * Vg.RUN, 1); else out(v, from, w.s, w.pace, 0);
  }
  // (m: the metres of the whole walk, by the world's measure — what is left of them at its pace is where along the way one is, portas.js —; more than
  // this clock's, of one made to run half way)
  // (and how many walks out one has begun, one after another, without having come to the street — for the checker: two at the most, a walk that turns into a run. One
  // that begins again at each arrival has no end, L-2548, L-2549)
  const saidas = new Map(); G.worldHooks.push(() => saidas.clear()); Vg.saidas = v => { const q = saidas.get(v.id); return q && q.b === v.inside && G.S.clock - q.t < 10 ? q.n : 0; };
  const contaSaida = v => { const q = saidas.get(v.id), k = G.S.clock; if (q && q.b === v.inside && k >= q.t && k - q.t < 10) { q.n++; q.t = k; } else saidas.set(v.id, { b: v.inside, n: 1, t: k }); };
  function out(v, from, s, pace, run, m) { v.saiT = G.S.clock + s; ways.set(v.id, { b: v.inside, out: 1, from, to: null, s, pace, m: m || s * pace, until: v.saiT, run, x: v.x, y: v.y }); v.moving = false; v.path = null; contaSaida(v); }
  // (put down somewhere else by a hand in the middle of the walk out — the god's, a proof's —: there they are, and out of the building; put
  // down inside its own lot, in it still, with no walk. The walk's end would have brought them back to the door)
  Vg.posto = function (v) {
    const w = v.saiT ? ways.get(v.id) : null; if (!w || !w.out || w.b !== v.inside || (v.x === w.x && v.y === w.y)) return false;
    const b = G.S.buildings.get(w.b); v.saiT = 0; ways.delete(v.id); if (b && v.x >= b.x && v.x <= b.x + b.w && v.y >= b.y && v.y <= b.y + b.h) return false; salto(v, w.b, 1, 'deus'); fora(v, 1); return true;
  };
  // (running out from a danger already: nothing more to decide till the door)
  const fugindo = v => Vg.leaving(v) && !!v.task && v.task.type === 'flee';
  // (an errand that goes on in the building, to one on the way to its door — the war at it, when one had just got up to leave —: turned back,
  // on foot, to the place the errand gives them; to one still coming in: the walk goes on. Before, the clock of the way out ran on and
  // put them in the street with the enemy, L-2289)
  function goBack(v, t) {
    const In = G.Interiors, b = G.S.buildings.get(v.inside);
    // (at the door already: in again from there, on foot)
    if (acabou(v)) { v.saiT = 0; const to = In.placeOf(v), w = walkOf(v, metros(b, to)); if (w) return walkTo(v, t, 'inW', null, to, w); return isAt(v, to); }
    const w0 = Vg.wayIn(v); if (!w0) { v.saiT = 0; return; } if (!w0.out) { t.ww = w0.until; return; }
    const mid = midWay(v); v.saiT = 0; const to = In.placeOf(v);
    if (mid && to) { const c = In.pathIn(b, to, mid), w = c && walkOf(v, c.len); if (w) return walkTo(v, t, 'ww', mid, to, w); } isAt(v, to);
  }
  function walkTo(v, t, k, from, to, w) { t[k] = G.S.clock + w.s; ways.set(v.id, { b: v.inside, out: 0, from, to, s: w.s, pace: w.pace, m: w.s * w.pace, until: t[k] }); return w.s; }
  // (where one is with no walk: written beside the walks, for the next one to begin there)
  function isAt(v, to) { ways.set(v.id, { b: v.inside, out: 0, from: null, to: to || null, s: 0, pace: 1, until: G.S.clock }); }
  // (one inside of whom no walk is known — given back there by a save, put there —: their place read before the errand is another. Without it
  // the first change of place after a load took no time, L-2289)
  function atPlace(v) { const w = ways.get(v.id); if (w && w.b === v.inside && (w.to || w.out)) return; const b = G.S.buildings.get(v.inside); if (b && b.ip && G.Interiors && G.Interiors.placeOf && v.age >= 2) isAt(v, G.Interiors.placeOf(v)); }
  // (the metres from the door to a place the share-out gives; with no place left to give, one is at the way in: none)
  const metros = (b, pl) => (!pl || pl.use === '' || pl.use === 'saida' ? 0 : G.Interiors.walkIn(b, pl));
  // (a walk of m metres: its seconds — WALK_MAX at the most — and the metres of each one; null for none)
  function walkOf(v, m, k) { if (!Number.isFinite(m) || !(m > 0.05)) return null; const s = Math.min(Vg.WALK_MAX, m / (Vg.walkMS(v) * (k || 1))); return { s, pace: m / s }; }
  // the pace of one's walk inside, in metres of the world's second: the walk on the street's own measure (move: the speed, the
  // age, the illness, a leg lost), on a floor with no road
  Vg.walkMS = v => 4 * (v.speed || 1.3) * (v.sick > 0 ? 0.75 : 1) * (v.age < 8 ? 0.8 : v.age >= 62 ? 0.72 : 1) * (v.lost && v.lost.leg ? 0.6 : 1);
  // a door a trade has locked against this one (G.Portas.pode, D-1045): of the building, or — the place known — of the way inside to it.
  // The refusal is written for the trades to read (negados), and the errand is its caller's to end
  const negados = new Map(); G.worldHooks.push(() => negados.clear()); Vg.negados = negados;
  function barrado(v, b, to, from) {
    const P = G.Portas; if (!P || !P.regras().length || v.inside === b.id && !to) return false; const q = to ? P.barra(v, b, to, from) : P.pode(v, b) ? null : { id: null, nome: P.dona(v, b) }; if (!q) return false;
    negados.set(v.id, { b: b.id, id: q.id, nome: q.nome, t: G.S.clock, afazer: v.task ? v.task.type : '' }); if (negados.size > 300) negados.delete(negados.keys().next().value); return true;
  }
  function recusa(v, was) { Vg.endTask(v, was ? { from: was } : undefined); // (from where they were, not from the place behind the door)
    v.think = Math.max(v.think || 0, 2); emote(v, 'sad', 2); return 0; }
  // in through the door (D-765): one at the door of a building goes in — inside, at its door — and walks from there to the place
  // the interiors give them, in the seconds of their walk (In.walkIn): the errand's t.inW, the world's clock the walk ends at;
  // the errand waits for it (Vg.entering). The place is the one given now (a seat taken, In.hold, is given first)
  Vg.enter = function (v, b, t, k) {
    Vg.posto(v); if (barrado(v, b)) return recusa(v);
    const [dx, dy] = V_door(b); v.x = dx; v.y = dy; v.inside = b.id; v.moving = false; v.path = null; v.saiT = 0; ways.delete(v.id);
    const In = G.Interiors; if (!t) { salto(v, b.id, 0, ''); return 0; } if (!In || !In.walkIn || !b.ip) { salto(v, b.id, 0, 'sem planta'); return 0; }
    const pl = In.placeOf(v); const m = metros(b, pl); const w = walkOf(v, m, k);
    if (pl && barrado(v, b, pl)) { fora(v); return recusa(v); }
    if (!w) { delete t.inW; salto(v, b.id, 0, m > 0.05 ? 'sem caminho' : 'à porta'); isAt(v, pl); return 0; }
    return walkTo(v, t, 'inW', null, pl, w);
  };
  Vg.goIn = function (v, b, t, uses, o) {
    // (where one is: on the walk they are at the middle of; else the place one last walked to in there — the share-out already answers for
    // the new errand —; one of whom no walk is known, the place the errand holds, or the one given before it asks for another)
    Vg.posto(v); const In = G.Interiors, inn = v.inside === b.id; const w0 = inn ? ways.get(v.id) : null; const last = w0 && !w0.out && w0.b === b.id ? w0.to : null;
    const was = !inn || !In || !b.ip || !In.placeOf ? null : midWay(v) || last || (t.lugar && In.placeFor ? In.placeFor(b, t.lugar[0], t.lugar[1]) : null) || In.placeOf(v); const keep = last || was;
    if (!inn && barrado(v, b)) return recusa(v);
    // (going on at a use one is at already: the same place, while it is free)
    if (uses && In && In.hold && b.ip) In.hold(v, b, uses, (o && o.choose) || (keep && keep.item ? L => L.find(p => p.item === keep.item && p.q === keep.q) || L[0] : null), o && o.keep);
    if (v.inside !== b.id) return Vg.enter(v, b, t, o && o.passo);
    v.saiT = 0; v.path = null; v.moving = false; delete t.inW;
    // (inside already: from the place one was at to the new one, by the plan)
    const pl = In && In.walkBetween && b.ip ? In.placeOf(v) : null; if (pl && was && barrado(v, b, pl, was)) return recusa(v, was);
    const c = pl && was && was.use === 'caminho' ? In.pathIn(b, pl, was) : null; const m = !pl || !was ? Infinity : was.use === 'caminho' ? (c ? c.len : Infinity) : In.walkBetween(b, was, pl);
    const w = pl && was && (pl.item !== was.item || pl.q !== was.q || !pl.item) && m > 0.3 ? walkOf(v, m, o && o.passo) : null;
    // (no way of the plan between the two places: said — it was a jump inside the room nobody knew of, L-2289)
    if (!w) { delete t.ww; if (pl && was && m === Infinity && (pl.item !== was.item || pl.q !== was.q)) salto(v, b.id, 0, 'sem caminho'); if (pl) isAt(v, pl); return 0; }
    return walkTo(v, t, 'ww', was, pl, w);
  };
  // the seconds of a walk inside b from a place to another one, for an errand that keeps its own clock of it (the round at the
  // tables: t.ww, t.mw): counted here, so that the doors of the way open for it too
  Vg.within = function (v, b, from, to) {
    const m = from && to && G.Interiors && G.Interiors.walkBetween ? G.Interiors.walkBetween(b, from, to) : Infinity; if (!Number.isFinite(m)) { if (from && to) salto(v, b.id, 0, 'sem caminho'); return 0; }
    const pace = Vg.walkMS(v); const s = m / pace; ways.set(v.id, { b: b.id, out: 0, from, to, s, pace, m, until: G.S.clock + s }); return s;
  };
  Vg.entering = v => !!(v && v.task && v.task.inW > G.S.clock && v.inside > 0);
  Vg.leaving = v => !!(v && v.saiT > G.S.clock && v.inside > 0);
  Vg.onWay = v => Vg.entering(v) || !!(v && v.task && v.task.ww > G.S.clock && v.inside > 0);
  Vg.pauseIn = function (v) { Vg.endTask(v, { stay: v.inside }); v.think = 0; };
  // (the body the god takes: no walk of the world's left on it — its own feet from here, possess.js)
  Vg.still = function (v) { v.saiT = 0; ways.delete(v.id); };
  Vg.putIn = function (v, b, why) { const [dx, dy] = V_door(b); v.x = dx; v.y = dy; v.inside = b.id; v.moving = false; v.path = null; v.saiT = 0; ways.delete(v.id); salto(v, b.id, 0, why); };
  Vg.putOut = function (v, why) { if (v.inside > 0) outNow(v, why); };
  // the door of a building's plan, when the interiors give one (G.Vg.planDoor = b => [x, y] | null, in tiles, outside the
  // door): where people stand to go in is where the plan has its door; with no plan, the first walkable side of the front
  Vg.planDoor = null;
  function V_door(b) {
    if (Vg.planDoor) { const d = Vg.planDoor(b); if (d && W.walkableXY(d[0], d[1])) return d; }
    // find a walkable tile next to the building front
    const cands = [[b.x + b.w - 0.5, b.y + b.h + 0.4], [b.x + b.w + 0.4, b.y + b.h - 0.5], [b.x - 0.4, b.y + 0.5], [b.x + 0.5, b.y - 0.4]];
    for (const c of cands) if (W.walkableXY(c[0], c[1])) return c;
    const n = W.nearestLand(b.x + b.w / 2, b.y + b.h / 2, 4); return n || cands[0];
  }
  Vg.door = V_door;

  // ------------------------------ a delivery: one door for everyone ------------------------------
  // what is in the hands into a people's store, as the world has always counted it (up to the store's room; what does not
  // fit is lost, now with its cause) — through the depot, in the ledger: the caravans, the robbers, the deliveries
  Vg.toStore = function (v, fid, code) {
    const c = v.carry; if (!c || !(c.n > 0)) { v.carry = null; return 0; }
    const add = G.Depot.store('v:' + v.id, fid, c.k, c.n, { op: c.op || 0, code: code || 'entrega', by: v.id });
    v.carry = null; return add;
  };
  // the hands at the end of an errand of war (a band let go, raiders home, a soldier routed home, a ship back from a raid):
  // what was taken — the loot, a plain load — goes into the people's store, in the ledger ('saque'); a load that belongs
  // somewhere (a purchase on its way home, an operation's crate, goods for a stall) is nobody's loot: it stays in the arms,
  // and the next errand takes it on to its place (start → G.Act.resumeCarry; with the way cut, holdCarry)
  Vg.spoils = function (v, fid) {
    const c = v.carry; if (!c) return 0;
    if (c.n > 0 && (c.op || c.to || c.cid)) return 0;
    return fid ? Vg.toStore(v, fid, 'saque') : 0;
  };
  // what a gathering puts in the hands — berries, fruit, honey, the flats' shellfish —: added to the same plain good already
  // there; hands with another thing, or with a load that belongs somewhere, are never filled over it — what was in them would
  // be gone with no line in the ledger (L-186) —: nothing goes in, and the gathering leaves it where it was. → how much went in
  Vg.plainLoad = v => { const c = v.carry; return !!(c && c.n > 1e-6 && c.k !== 'water' && !c.op && !c.to && !c.cid); };
  Vg.handsFor = (v, k) => { const c = v.carry; return !c || !(c.n > 1e-6) || (c.k === k && !c.op && !c.to && !c.cid); };
  Vg.fillHands = function (v, k, n, look) {
    if (!(n > 0) || !Vg.handsFor(v, k)) return 0;
    const c = v.carry; if (c && c.n > 1e-6) { c.n += n; return n; }
    v.carry = Object.assign({ k, n }, look); return n;
  };
  // a plain load brought to a store (the world's delivery, villagers' and the god's body's alike): into the people's store;
  // a year of plenty doubles the stone and the wood (born of the world, with its cause), what came along with the load goes
  // in too, and the person's tally counts it
  function deliverPlain(v, fid) {
    const S = G.S; const c = Object.assign({}, v.carry); const k = c.k, n = c.n;
    let add = Vg.toStore(v, fid, 'entrega');
    if (S.blessed && (k === 'stone' || k === 'wood') && add > 0) { const r = G.Depot.make('f:' + fid, k, n, { code: 'fartura', by: v.id, part: true }); if (r.ok) { add += r.n; if (k === 'wood') S.stats.woodProduced += r.n; else S.stats.stoneProduced += r.n; } }
    v.st[k] = (v.st[k] || 0) + n;
    if (add > 0) G.FX && G.FX.deposit(v.x, v.y, k, add);
    // what came along with it: the hide off the deer's back, the tusks, a second sack
    if (c.extra) G.Riches && G.Riches.unload(v, c.extra);
    G.Riches && G.Riches.delivered && G.Riches.delivered(v, c, add);
    return { ok: true, k, n, add };
  }
  // the door of a delivery at a store (the god's body calls it too: interact.js): a load that belongs somewhere goes only
  // there (G.Act.boundOf: an operation's crate, a purchase), and what does not fit stays in the arms; a plain load as above.
  // → { ok, k, n } or { ok: false, why }
  Vg.deliver = function (v, b) {
    const S = G.S; const c = v.carry; if (!c || !(c.n > 0)) return { ok: false, why: 'Suas mãos estão vazias.' };
    if (!b || !S.buildings.has(b.id) || !b.built) return { ok: false, why: 'Não existe mais.' };
    const fid = G.Fac.idOfV(v); if (G.Village.facOfSet(b.set) !== fid) return { ok: false, why: 'Isto é de outro povo: o estoque daqui não é do seu.' };
    const bound = G.Act ? G.Act.boundOf(c) : null;
    if (bound) {
      if (bound !== 'f:' + fid) return { ok: false, why: G.Act.whyBound(bound) };
      const k = c.k; const r = G.Depot.move('v:' + v.id, bound, k, c.n, { op: c.op || 0, code: 'entrega', by: v.id, part: true });
      if (!r.ok) return { ok: false, why: 'Não cabe mais nada no estoque do seu povo.' };
      G.FX && G.FX.deposit(v.x, v.y, k, r.n); return { ok: true, k, n: r.n };
    }
    const r = deliverPlain(v, fid); return { ok: true, k: r.k, n: r.n };
  };

  // (what people do to people: the weapon, the blade, the sentence, the altar, the fist)
  const DE_GENTE = { war: 1, arrow: 1, massacre: 1, coup: 1, riot: 1, execution: 1, sacrifice: 1, homicidio: 1, brawl: 1, vinganca: 1, oil: 1 };
  // (counted for the verifier, qa/dezoito-inv.js — not of the world, not in the save —: the hands stopped here, at the last door, and the
  // deaths that got past it, which are none; desde: the clock of the first step of the world open, before which an old save is itself)
  Vg.dezoito = { parou: 0, mortes: 0, goles: 0 };
  G.worldHooks.push(() => { Vg.dezoito = { parou: 0, mortes: 0, goles: 0 }; });
  Vg.deGente = (cause, by) => !!DE_GENTE[cause] || !!by;
  Vg.damage = function (v, amt, cause, byGod, by) {
    if (!G.S.villagers.has(v.id)) return;
    // (nobody not grown is hurt by people: whoever chose, the hand stops here — D-2140. The beast, the fire, the fall, the god are the world's)
    if (!byGod && Vg.deGente(cause, by) && !Vg.grown(v)) { Vg.dezoito.parou++; return; }
    v.hp -= amt; v.lastCause = cause; v.lastGod = !!byGod; v.hurt = 0.3; v.lastBy = by || 0;
    if (cause === 'arrow' && G.Carnage) G.Carnage.onArrow(v);
    if (v.hp <= 0) G.Village.kill(v, cause, byGod);
  };

  // ------------------------------ movement ------------------------------
  function move(v, dt, mul) {
    const S = G.S;
    if (v.downT > S.clock) { v.moving = false; return false; } // knocked down (a beast on top of them)
    if (!v.path || v.pi >= v.path.length) { v.moving = false; return true; }
    const p = v.path[v.pi];
    const dx = p[0] - v.x, dy = p[1] - v.y; const d = Math.hypot(dx, dy);
    const i = W.idx(v.x, v.y);
    const ty = S.type[i];
    const sp = v.speed * (mul || 1) * (ty === T.RIVER ? (S.road[i] ? 1 : 0.5) : 1) * (S.road[i] ? (S.road[i] >= 3 ? 1.4 : 1.3) : S.wear[i] > 28 ? 1.15 : 1) * (v.sick > 0 ? 0.75 : 1)
      * (v.age < 8 ? 0.8 : v.age >= 62 ? 0.72 : 1) * (v.carry && v.carry.n >= 4 ? 0.9 : 1) * (v.lost && v.lost.leg ? 0.6 : 1) * (v.elite === 'carro' ? 1.45 : 1) * (v.ebrio > 0.3 && G.Ebrio ? G.Ebrio.lento(v) : 1) * (ty >= T.SAND && !S.road[i] ? 1 / (1 + S.slope[i] * 0.16) : 1);
    const step = sp * dt;
    // (never a step from ground one walks into a tile one does not: a way found before a building came up across it, the
    // straight run of one fleeing with no route — the way is found again from here, before the step, not from inside the
    // building after it: L-354)
    const reach = d <= step || d < 0.001; const nx = reach ? p[0] : v.x + dx / d * step, ny = reach ? p[1] : v.y + dy / d * step;
    if (W.walkable(i) && !W.walkableXY(nx, ny)) {
      if (!wayAgain(v)) v.path = null;
      v.moving = false; return v.pi >= (v.path ? v.path.length : 0);
    }
    if (reach) { v.x = p[0]; v.y = p[1]; v.pi++; }
    else { v.x = nx; v.y = ny; }
    if (Math.abs(dx) + Math.abs(dy) > 0.02) G.faceTo(v, dx, dy);
    v.walkPh += step * 8.5;
    v.moving = true;
    // wading: counted, so that a town knows where it needs a bridge (once per tile stepped into)
    if (ty === T.RIVER && !S.road[i] && v._ford !== i && G.City) { v._ford = i; G.City.ford(i); }
    if (ty >= T.SAND) {
      const lv = G.pathLevel(S.wear[i]);
      S.wear[i] = Math.min(G.WEAR_MAX, S.wear[i] + step * 1.3);
      if (G.pathLevel(S.wear[i]) !== lv) G.Nature.markDirty(i);
    }
    // path got blocked (new building): replan next think — to where the way was asked to go, beside it only if that is
    // blocked now: beside the end of the way it had, each new way ended one tile nearer, and a woman sent to the middle of
    // the ice, her way clipping the corner of her house, stood on the shore three tiles short of it, L-352
    const ni = W.idx(v.x, v.y);
    if (!W.walkable(ni) && v.pi < v.path.length && !wayAgain(v)) v.path = null;
    return v.pi >= (v.path ? v.path.length : 0);
  }

  // ------------------------------ rest (D-240) ------------------------------
  // Who rests tires less than who works. Awake, the energy falls by what the body does: still and at leisure — seated at the
  // tavern's table, in the rows of a show, in the water of the baths, over a scroll, at prayer, at the talk of the plaza or
  // of a friend, by the fire or at one's door, at home by the hearth — it falls Vg.REST of what it falls at work or on the
  // way (the walk there tires as a walk: nobody on the move rests). The work's own tiredness and the thresholds of the bed
  // stay where they were: the working day is the same, and the evening lasts to each one's hour of bed (G.Lar.clock) — the
  // people were up before the light and worn out before dark, 236 of 390 grown ones of the ready metropolis in bed or on
  // their way to it by 0,70, the town dark at dusk and the tavern empty by 0,75 (T-921). One table, read by needs() alone;
  // it only reads — no field of the person, nothing in the save, no chance drawn. The god's body by the same rule: the
  // place its hands hold (S.avatar.use)
  Vg.REST = 0.2;
  // (the errands of rest, and the state of each in which the body is at it — the walk there is not)
  const REST_TASK = {
    tavern: t => t.st >= 2 && t.st < 7 && !(t.st === 6 && t.mw > G.S.clock), // (seated: waiting, drinking, at the talk, at the stage — act-taverna.js; the walk to the counter or the stage is a walk)
    teatro: t => t.st >= 1,                      // (in the rows — act-lazer.js)
    ler: t => t.st >= 1,                         // (at the table, over the scroll)
    termas: t => t.st === 2,                     // (in the water — act-servicos.js; the pegs are not)
    praca: t => t.st === 2,                      // (at the talk of the plaza)
    rest: t => t.st === 2,                       // (seated by the fire, or at one's door)
    talk: t => !t.dance,                         // (a chat, an embrace; the dance is no rest)
    pray: t => t.st === 2,                       // (kneeling, before the temple or inside it)
    family: t => t.st >= 2 && !t.lift,           // (with the family at the door — life.js; the child lifted in the arms is no rest)
    shelter: t => t.st === 2,                    // (at home, out of the storm)
    lar: t => t.st === 2 && !LAR_WORK[t.what],   // (at home, awake: at the supper, by the hearth, in bed hurt, in mourning)
  };
  const LAR_WORK = { cozinhar: 1, cuidar: 1 };   // (cooking the supper and minding the little ones are the house's work)
  // (the places of rest of a plan, for the body the player lives: the use of the place its hands hold)
  const REST_USE = { sentar: 1, comer: 1, beber: 1, ler: 1, banhar: 1, rezar: 1, assistir: 1, deitar: 1, aquecer: 1 };
  Vg.resting = function (v) {
    if (!v || v.sleeping || v.moving) return false;
    const a = G.S.avatar; if (a && a.id === v.id) return !!(a.use && REST_USE[a.use.use]);
    // (the work of the day tires as work, whatever the gesture: the priest who leads the prayers is at his trade; and the walk
    // through a door — in to one's place, out to the door, D-765 — is a walk)
    if (v.saiT > G.S.clock) return false;
    const t = v.task; if (!t || t.kind === 'work' || t.inW > G.S.clock) return false;
    const f = REST_TASK[t.type]; return !!f && f(t);
  };

  // ------------------------------ needs ------------------------------
  function needs(v, dt) {
    const S = G.S; const day = G.DAY_LEN;
    const awake = !v.sleeping;
    // meals and sleep keep the rhythm of the day, however long the day is — and however long the sun lingers over a scene:
    // the hunger and the tiredness go by the day's pace of this step (G.pace, world.js: L-915); the rest in seconds, as ever
    const dd = dt / G.DAY_K; const dn = dd * G.pace;
    v.age += dt / day;
    // (the drink in the body this step — the stomach, the blood, the faint — and the hangover of the morning after, which weighs on
    // the hunger and the tiredness while it lasts: G.Ebrio, embriaguez.js, D-833)
    const rk = G.Ebrio ? G.Ebrio.passo(v, dt) : 0;
    v.hunger = Math.min(100, v.hunger + dn * (awake ? 0.95 : 0.45) * (v.age < 12 ? 0.6 : 1) * (v.traits.includes('Glutão') ? 1.2 : 1) * (rk > 0 ? 1 + G.Ebrio.FOME * rk : 1));
    // (awake, the energy falls by what the body does: at rest a share of what it falls at work or on the way — Vg.resting, D-240)
    if (v.age >= 2) v.energy = G.clamp(v.energy + (awake ? -dn * (100 / 80) * (v.age >= 62 ? 1.12 : 1) * (v.task && v.task.type === 'flee' ? 1.6 : 1) * (Vg.resting(v) ? Vg.REST : 1) * (rk > 0 ? 1 + G.Ebrio.CANSA * rk : 1) : dn * (100 / 22)), 0, 100);
    if (v.hurt > 0) v.hurt -= dt;
    // babies are fed from the common stock
    if (v.age < 2 && v.hunger > 60) { const st = G.Fac.stockV(v); if (st.food >= 1) { st.food -= 0.5; v.hunger -= 50; } }
    // on campaign, on a mission or under siege there is no time for a meal: they eat provisions — and so do the children, the old
    // and the mothers hidden in the cave while their town is attacked, as those who flee a war to another town ('refugio'): the
    // refuge goes over eating, and in the cave hunger calls no one out; Kamose of Tebas, taken to it on his way to eat, died two
    // tiles from a store — L-605
    if (v.hunger > 80 && v.task && (FIELD[v.task.type] || v.task.type === 'escorted' || (v.task.type === 'caverna' && v.task.kind === 'refuge')) && (!v.captive || v.task.type === 'escorted') && v.age >= 2) { const pv = G.Wars ? G.Wars.provision(v) : null; if (pv === true) v.hunger = Math.max(0, v.hunger - 50); else if (pv === null) { const st = G.Fac.stockV(v); if (st.food >= 1) { st.food -= 1; v.hunger = Math.max(0, v.hunger - 50); } } }
    if (v.hunger >= 100) { v.hp -= 0.45 * dd; v.lastCause = 'hunger'; v.lastGod = false; if (G.R() < dt * 0.3) emote(v, 'food'); }
    if (v.immune > 0) v.immune -= dt;
    if (v.sick > 0) {
      v.sick -= dt; v.hp -= 0.08 * dd * (v.age < 6 || v.age > 60 ? 1.7 : 1); v.lastCause = 'sick'; v.lastGod = false;
      if (v.sick <= 0) v.immune = G.DAY_LEN * 3;
      if (G.R() < dt * 0.08) emote(v, 'sick');
    }
    const i = W.idx(v.x, v.y);
    if (!v.inside && S.fire[i] > 0.1) { Vg.damage(v, S.fire[i] * 22 * dt, 'fire', !!S.fireGod); if (!S.villagers.has(v.id)) return; }
    if (v.inside) { const b = S.buildings.get(v.inside); if (b) { const fi = W.idx(b.x, b.y); if (S.fire[fi] > 0.2 && !fugindo(v)) fleeFrom(v, b.x + 0.5, b.y + 0.5, 6, 'fire'); } }
    // (asleep, or in bed at home — the wounded's rest —, the body mends three times as fast)
    if (v.hunger < 75 && v.sick <= 0 && v.hp < 100) v.hp = Math.min(100, v.hp + dt * (v.sleeping || (v.task && v.task.type === 'lar' && v.task.what === 'acamado') ? 0.9 : 0.3) * (v.traits.includes('Resistente') ? 1.5 : 1));
    if (v.mourn > 0) v.mourn -= dt;
    if (v.courtCD > 0) v.courtCD -= dt;
    if (v.fear > 0) v.fear = Math.max(0, v.fear - dt * 0.12);
    if (v.devotion > 6) v.devotion -= dd * 0.012;
    // pregnancy
    if (v.preg > 0) { v.preg -= dt; if (v.preg <= 0) { v.preg = 0; G.Village.birth(v); } }
    // old age
    if (v.age > 55 && G.R() < dt / day * Math.pow((v.age - 55) / 30, 2.2) * 0.75) { v.lastCause = 'old'; v.hp = 0; }
    if (v.hp <= 0) G.Village.kill(v, v.lastCause, v.lastGod);
  }

  // (the crew waiting on the quay for its voyage — 'cais', an errand of 3,25 that the hunger cannot outweigh — is in the field
  // too: a voyage made ready for a day and more kept them from every meal, and Solveig of Birka starved on the quay with the
  // store seven steps away, L-201). The square in a riot too — the crowd (3,4) and the guard sent to it (4,3), two minutes and
  // more that the hunger cannot outweigh: a soldier of Mênfis, hungry when the guard took him, starved in the square with the
  // store in reach, L-455
  const FIELD = { praia: 1, reembarque: 1, expl: 1, naufrago: 1, saga: 1, scene: 1, band: 1, muster: 1, refugio: 1, combat: 1, envoy: 1, trade: 1, escort: 1, hide: 1, assembly: 1, migrate: 1, aboard: 1, embark: 1, boardBack: 1, pave: 1, cais: 1, riot: 1, riotguard: 1 };
  // ------------------------------ the beasts people dread (D-310) ------------------------------
  // what a person knows of a beast: how far its kind is a danger to people (0 none .. 1 a lion, a tiger, a bear). A beast coming
  // for someone right now (Animals.threat) is dreaded whatever its kind; a cub half as much; a crocodile under the water is not
  // seen. The ones that hunt people (HUNTS) are fled and gone out against by the armed; the giants (the hippo, the elephant, the
  // rhino, the buffalo) are given room. Before, people looked only at a beast coming for someone that moment: a lion walking
  // through a town went between the houses beside the villagers, and nobody so much as stepped aside (the owner saw it)
  const DREAD = Vg.DREAD = { lion: 1, tiger: 1, leopard: 0.9, jaguar: 0.9, bear: 0.9, polarbear: 1, snowleopard: 0.6, croc: 0.9, anaconda: 0.6, wolf: 0.7, hyena: 0.7, hippo: 0.8, rhino: 0.7, buffalo: 0.6, elephant: 0.6, viper: 0.6, python: 0.5, boar: 0.35, moose: 0.4, bison: 0.4 };
  const HUNTS = Vg.DREAD_HUNTS = { lion: 1, tiger: 1, leopard: 1, jaguar: 1, bear: 1, polarbear: 1, snowleopard: 1, croc: 1, anaconda: 1, wolf: 1, hyena: 1 };
  // (the snakes: nobody walks up to one; inside a village the armed kill it with a stick, as people do — out in the wild it is
  // only left alone, D-311)
  const SNAKE = Vg.DREAD_SNAKE = { viper: 1, python: 1 };
  Vg.dread = function (a) {
    if (!a || a.dead || a.tamed || a.dom || a.pen || a.held || a.air) return 0;
    if (G.Animals.threat(a)) return 1;
    const k = DREAD[a.kind]; if (!k || a.sub > 0) return 0;
    if (!HUNTS[a.kind] && a.state === 'flee') return 0; // (a giant running off is no danger; a hunter of people may turn)
    return a.grown < 1 ? k * 0.5 : k;
  };
  // (who has to be thought of as a danger — the kinds of DREAD and whoever is coming for someone —, by cells of 8 tiles, made
  // again in each half second of the world's clock; the field on the ground and the chronicle, in each two: a cache of the
  // world, never in the save — the halves and the twos are the clock's own, so a save opened in the middle of one keeps the
  // beat of the world that went on)
  const DC = 8; const dreadG = new Map(); let dreadT = -1, fieldT = -1;
  G.worldHooks.push(() => { dreadG.clear(); dreadT = -1; fieldT = -1; if (W.danger) W.danger.fill(0); });
  // the field of the fear on the ground (W.danger, read by the walkers' ways in W.cost): round each beast people dread, a tile
  // costs more the nearer it is — a lion's ring of seven tiles, up to six times a tile's going at its feet —, so a way is
  // made about it as about a fire, and nobody walks up to it on the way somewhere (D-311). Made again in each two seconds
  function dreadField(list) {
    const S = G.S, NN = S.type.length; if (!W.danger || W.danger.length !== NN) W.danger = new Float32Array(NN); const D = W.danger; D.fill(0);
    for (const a of list) {
      const k = Vg.dread(a); if (k < 0.35) continue; const r = Vg.dreadReach(k, false) * 0.8, r2 = r * r, top = 6 * k;
      const x0 = Math.max(0, Math.floor(a.x - r)), x1 = Math.min(N - 1, Math.ceil(a.x + r)), y0 = Math.max(0, Math.floor(a.y - r)), y1 = Math.min(N - 1, Math.ceil(a.y + r));
      for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const dx = x + 0.5 - a.x, dy = y + 0.5 - a.y, d2 = dx * dx + dy * dy; if (d2 >= r2) continue; const c = top * (1 - Math.sqrt(d2) / r), i = y * N + x; if (c > D[i]) D[i] = c; }
    }
  }
  const fieldList = [];
  function dreadGrid() {
    const S = G.S, e = Math.floor(S.clock * 2); if (e === dreadT) return dreadG;
    dreadT = e; dreadG.clear(); fieldList.length = 0;
    for (const a of S.animals.values()) {
      if (!DREAD[a.kind] && !(a.summoned || a.raid || a.legend || a.angry > 0 || a.state === 'chase' || a.state === 'lunge')) continue;
      if (Vg.dread(a) <= 0) continue;
      const k = ((a.x / DC) | 0) + ((a.y / DC) | 0) * 4096; let l = dreadG.get(k); if (!l) dreadG.set(k, l = []); l.push(a); fieldList.push(a);
    }
    // (the field and the chronicle in each two seconds: a way is made once and walked for a while, and the chronicle speaks
    // once a day — the flight from a beast in sight reads the cells, made each half second)
    const e2 = Math.floor(S.clock / 2); if (e2 !== fieldT) { fieldT = e2; dreadField(fieldList); for (const a of fieldList) if (HUNTS[a.kind] && !a.raid && !a.summoned) beastInTown(a); }
    return dreadG;
  }
  // (the field is made with the cells: a walker's way asked before anyone looked this half second asks for them first)
  Vg.dreadNow = () => { dreadGrid(); };
  // a hunter of people inside a town: the chronicle says it, once a day for each kind in each town (the world's clock, G.mod)
  function beastInTown(a) {
    const S = G.S;
    for (const s of S.settlements.values()) {
      const r = (s.radius || 8); if (G.dist2(a.x, a.y, s.cx, s.cy) > r * r) continue;
      const key = 'fera.' + s.id + '.' + a.kind; if (G.mod(key) === S.day) return;
      G.mod(key, S.day); const sp = G.Animals.DEF[a.kind];
      G.Village.log(`${sp.nameA.replace(/^u/, 'U')} entrou em ${s.name}! O povo fugiu para longe d${sp.g === 'f' ? 'ela' : 'ele'}${G.isNight() ? ' na escuridão' : ''}, e quem tinha armas foi juntar os outros.`, 'wolf', a.x, a.y);
      return;
    }
  }
  // (inside a town's ring — and m tiles past it: where the armed kill a snake, where they go out against a hunter of people)
  function inVillage(a, m) { for (const s of G.S.settlements.values()) { const r = (s.radius || 8) + (m || 0); if (G.dist2(a.x, a.y, s.cx, s.cy) <= r * r) return true; } return false; }
  function eachDread(x, y, r, fn) {
    const g = dreadGrid(); const x0 = ((x - r) / DC) | 0, x1 = ((x + r) / DC) | 0, y0 = ((y - r) / DC) | 0, y1 = ((y + r) / DC) | 0;
    // (a beast that left the world since the cells were made — eaten, gone into a cave, taken by the god's hand — is not fled)
    const A = G.S.animals; for (let cy = y0; cy <= y1; cy++) for (let cx = x0; cx <= x1; cx++) { const l = g.get(cx + cy * 4096); if (l) for (let k = 0; k < l.length; k++) if (A.get(l[k].id) === l[k]) fn(l[k]); }
  }
  // how far a person keeps from a beast it dreads (in tiles): a lion is fled at nine, a hippo stepped round at five — less in the
  // dark, when it is seen later
  Vg.dreadReach = (k, night) => (2.5 + 6.5 * k) * (night ? 0.7 : 1);
  // (how many beasts people dread live — a.hx, a.hy: the ground each keeps to — as near there as it is fled by day, wherever each is now: whoever
  // chooses where people go to work, day after day, asks it — economy.js, E.veins; L-2415e)
  Vg.haunts = (x, y) => {
    let n = 0; for (const a of G.S.animals.values()) { const k = a.dead || a.tamed || a.dom || a.pen || a.held || a.hx === undefined ? 0 : DREAD[a.kind] || 0; if (k >= 0.35 && G.dist(x, y, a.hx, a.hy) < (HUNTS[a.kind] ? Vg.dreadReach(k, false) : 2 + 3 * k)) n++; }
    return n;
  };
  // can this one go out against a beast? (a fighter or a hunter, or a brave grown body — never a child, an elder, the wounded)
  const armedFor = v => Vg.grown(v) && v.age < 62 && v.hp > 45 && (v.role === 'guerreiro' || v.role === 'arqueiro' || v.role === 'cacador' || !!v.unit || v.courage > 0.62);
  Vg.armedFor = armedFor;
  // ------------------------------ emergencies ------------------------------
  Vg.alarms = new Map(); // settlement id -> [tile indices]
  Vg.fireFighters = new Map();
  Vg.fishSpots = new Map();
  function emergency(v) {
    const S = G.S;
    if (v.ug) return; // underground: the cave errand decides (the hidden stay hidden)
    const t = v.task;
    if (t && t.type === 'flee' && (t.age < 3.5 || fugindo(v))) return;
    if (t && (t.type === 'swim' || t.type === 'condemned' || t.type === 'escorted' || t.type === 'jail')) return;
    if (t && (t.type === 'desmaio' || t.type === 'arrastado')) return; // (out of drink: one cannot run — G.Ebrio, D-835)
    const child = v.age < 16;
    // meteors
    for (const m of S.meteors) {
      if (m.t < 0.8) continue;
      const d = G.dist(v.x, v.y, m.x, m.y);
      if (d < m.r + 4) { fleeFrom(v, m.x, m.y, m.r + 6 - d, 'meteor'); emote(v, 'fear', 3); return; }
    }
    // panic zones (lightning, explosions)
    for (const p of S.panic || []) {
      const d = G.dist(v.x, v.y, p.x, p.y);
      // (the storm's own bolt frightens who is out in it: one under a roof stays there — a bolt on the building itself is the fire's,
      // which takes everyone out; L-1990)
      if (p.fora && v.inside) continue;
      if (d < p.r && !(t && (t.type === 'fire' || t.type === 'fight' || t.type === 'dragao'))) { fleeFrom(v, p.x, p.y, p.r + 3 - d, p.why || 'panic'); emote(v, 'fear', 2.5); return; }
    }
    if (G.War.emergency(v, H)) return;
    if (t && (t.type === 'riot' || t.type === 'riotguard')) return;
    const inScene = !!(t && t.type === 'scene');
    if (inScene && t.calm) return; // (a scene that needs them steady: the one who lit the fire does not run from it)
    if (v.inside || v.sleeping && !t) return;
    // the beasts (D-310): one coming for someone, and one whose kind is a danger to people, in sight. Who can fight it, with others
    // to fight beside, goes out against a hunter of people (never alone against a lion: the armed near enough, or the ones already
    // at it); everyone else gives it room — a hunter of people fled, a giant stepped round
    if (!(t && ((t.type === 'fight' && t.id) || t.type === 'combat' || t.type === 'band'))) {
      const night = G.isNight(); let worst = null, wk = 0, wd = 0;
      // (not the beast one is out hunting or fighting; not the wolves at the herd for its shepherd and its groom, who drive them off
      // below)
      const herder = !child && v.hp > 45 && (v.role === 'pastor' || v.role === 'cavalarico');
      // (where the walker is heading: one walking up to a beast stops further off than one it only comes upon — nobody walks
      // towards a lion, a crocodile, a snake, D-311)
      // (the leg of the way it walks now: it heads at a beast when that leg passes nearer it than six tenths of the ring — a way
      // made round the ring, along its edge, does not: the walker goes on round)
      const pp = v.moving && v.path && v.pi < v.path.length ? v.path[v.pi] : null; const hx = pp ? pp[0] - v.x : 0, hy = pp ? pp[1] - v.y : 0, hl = hx * hx + hy * hy;
      let wTo = false;
      eachDread(v.x, v.y, 14, a => {
        if (t && t.id === a.id && (t.type === 'hunt' || t.type === 'fight')) return; if (herder && G.Animals.raider(a)) return;
        const k = Vg.dread(a); if (k <= 0) return; const d = G.dist(v.x, v.y, a.x, a.y); const r0 = Vg.dreadReach(k, night);
        let to = false; if (hl > 0.01) { const u = ((a.x - v.x) * hx + (a.y - v.y) * hy) / hl; if (u > 0) { const q = Math.min(1, u); to = G.dist(v.x + hx * q, v.y + hy * q, a.x, a.y) < r0 * 0.6; } }
        const r = r0 * (to ? 1.4 : 1); if (d > r) return;
        const w = k * (1.2 - d / r); if (w > wk) { wk = w; worst = a; wd = d; wTo = to; }
      });
      if (worst) {
        const a = worst, k = Vg.dread(a), now = G.Animals.threat(a), hunter = !!HUNTS[a.kind] || now;
        // (a snake inside a village: the armed kill it with a stick, as people do; out in the wild it is left alone, D-311)
        if (SNAKE[a.kind] && !child && armedFor(v) && !now && inVillage(a)) {
          let at = 0; for (const o of S.villagers.values()) if (o.task && o.task.type === 'fight' && o.task.id === a.id) at++;
          if (at < 2) { setTask(v, { type: 'fight', id: a.id, pri: 4, rt: 0 }); emote(v, 'angry', 2); return; }
        }
        // (who is gone out against: a hunter of people, or a beast set on the town — the god's, a raid, a legend. A giant that charges
        // someone, a bear's bluff, is run from, never speared: nobody stands against a charging hippo with a stick, and the brave of
        // the town who did speared the giants that only warned — the beasts provoked by the people's own coming, L-1033)
        const foe = !!HUNTS[a.kind] || !!(a.summoned || a.raid || a.legend), atk = now && a.state !== 'bluff';
        if (foe && !child && armedFor(v)) {
          let fighters = 0; for (const o of S.villagers.values()) if (o.task && o.task.type === 'fight' && o.task.id === a.id) fighters++;
          // (a beast at someone now is answered at once, as before; one only seen waits for the party: two more of the armed near it)
          let mates = fighters;
          if (!mates && !atk) for (const o of S.villagers.values()) { if (o === v || o.inside || !armedFor(o) || (S.avatar && S.avatar.id === o.id) || (o.task && o.task.pri >= 4)) continue; if (G.dist2(o.x, o.y, a.x, a.y) < 144 && ++mates >= 2) break; }
          // (and only at the people's own ground: a bear in the woods, a lion out on the plain, is given room by the armed as by
          // everyone — a party does not go hunting a lion it only saw, it drives off the one that came to the houses; L-1031)
          if (fighters < (atk ? 3 : 4) && (atk || fighters > 0 || (mates >= 2 && inVillage(a, 4)))) { setTask(v, { type: 'fight', id: a.id, pri: 4, rt: 0 }); emote(v, 'angry', 2); return; }
        }
        // (who is starving and at the meal goes on with it while the beast is not upon them: the meal of need weighs 2.5, and a
        // lion lying by the store would starve the town — L-725, L-779)
        if (v.hunger > 85 && t && (t.type === 'eat' || t.type === 'forage' || (t.type === 'lar' && t.meal)) && wd > 2.5 && !G.Animals.threat(a)) return;
        // (a hunter of people is fled; a giant, a snake, is given room when near — or when the way goes straight at it)
        if (hunter || wd < 2 + 3 * k || wTo) { fleeFrom(v, a.x, a.y, hunter ? Vg.dreadReach(k, night) + 2 - wd : 4, hunter ? 'wolf' : 'bicho'); emote(v, 'fear', 2.5); return; }
      }
    }
    // wolves at the herd: shepherds, soldiers and hunters run to drive them off
    if (!child && !inScene && (v.role === 'pastor' || v.role === 'guerreiro' || v.role === 'cacador' || v.role === 'cavalarico') && v.hp > 45 && !(t && (t.type === 'fight' || t.type === 'combat' || t.type === 'band' || t.type === 'army'))) {
      let raider = null; G.Animals.nearThreat(v.x, v.y, 9, a => { if (!raider && G.Animals.raider(a)) raider = a; });
      if (raider) { let fighters = 0; for (const o of S.villagers.values()) if (o.task && o.task.type === 'fight' && o.task.id === raider.id) fighters++; if (fighters < 3) { setTask(v, { type: 'fight', id: raider.id, pri: 4, rt: 0 }); emote(v, 'angry', 2); return; } }
    }
    // fire close by (the ones on their way to a dragon's lair do not turn round for a burning bush)
    if (t && (t.type === 'fire' || t.type === 'dragao')) return;
    const xi = v.x | 0, yi = v.y | 0;
    let fx = -1, fy = -1, fmax = 0;
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
      const nx = xi + dx, ny = yi + dy; if (!W.inb(nx, ny)) continue;
      const f = S.fire[ny * N + nx]; if (f > fmax) { fmax = f; fx = nx + 0.5; fy = ny + 0.5; }
    }
    // (who is starving does not answer the fire: the fire weighs 4 and the meal of need 2.5 — one who fought a fire of a night,
    // or of the days a forest burns beside the town, never ate: L-725)
    const canFight = !child && v.age < 62 && v.courage > 0.3 && v.hp > 40 && !(v.hunger > 85);
    if (fmax > 0.12) {
      if (canFight && (Vg.fireFighters.get(v.set) || 0) < 10) { setTask(v, { type: 'fire', pri: 4, st: 0 }); emote(v, 'fire', 2.5); return; }
      // (and the one on the way to the meal of need — over 85, the meal weighs 2.5 — goes on by a fire that is not under the feet:
      // the fire burns only who stands on its tile, and the way already goes round the burning ones (W.cost). Xântipe, two, of
      // Argos, astray in Hedeby, her way to the store and home by the side of the great temple burning for days, fled at two tiles
      // from it, came back to her way, fled again — eighty times in a day and a half — and starved with 1800 in the store, in the
      // mega of the generation 21: L-779)
      if (v.hunger > 85 && t && (t.type === 'eat' || t.type === 'forage' || (t.type === 'lar' && t.meal)) && !(S.fire[yi * N + xi] > 0.1)) return;
      fleeFrom(v, fx, fy, 6, 'fire'); emote(v, 'fear', 2.5); return;
    }
    // settlement alarm
    const al = Vg.alarms.get(v.set);
    if (al && al.length && canFight && !inScene && (!t || t.pri < 3) && (Vg.fireFighters.get(v.set) || 0) < 9) {
      const i = al[0]; const ax = (i % N) + 0.5, ay = ((i / N) | 0) + 0.5;
      if (G.dist2(v.x, v.y, ax, ay) < 18 * 18) { setTask(v, { type: 'fire', pri: 4, st: 0 }); emote(v, 'fire', 2.5); Vg.fireFighters.set(v.set, (Vg.fireFighters.get(v.set) || 0) + 1); }
    }
  }
  function fleeFrom(v, fx, fy, dist, why) {
    const S = G.S;
    let dx = v.x - fx, dy = v.y - fy; const d = Math.hypot(dx, dy);
    if (d < 0.01) { const a = G.R() * 6.28; dx = Math.cos(a); dy = Math.sin(a); } else { dx /= d; dy /= d; }
    dist = Math.max(3, dist);
    const t = setTask(v, { type: 'flee', pri: 5, why, fx, fy });
    for (const ang of [0, 0.45, -0.45, 0.9, -0.9, 1.5, -1.5, 2.4, -2.4]) {
      const ca = Math.cos(ang), sa = Math.sin(ang);
      const ex = dx * ca - dy * sa, ey = dx * sa + dy * ca;
      const tx = v.x + ex * dist, ty = v.y + ey * dist;
      if (!W.inb(tx, ty)) continue;
      const i = W.idx(tx, ty);
      if (!W.walkable(i) || S.fire[i] > 0 || S.type[i] === T.RIVER) continue;
      if (Vg.goto(v, tx, ty, false)) return t;
    }
    // no route: run straight away
    v.path = [[G.clamp(v.x + dx * 2, 0.5, N - 0.5), G.clamp(v.y + dy * 2, 0.5, N - 0.5)]]; v.pi = 0;
    return t;
  }
  Vg.fleeFrom = fleeFrom;

  // ------------------------------ decisions ------------------------------
  Vg.relatedClose = (a, b) => relatedClose(a, b);
  function relatedClose(a, b) {
    if (a.mother && (a.mother === b.id || a.mother === b.mother)) return true;
    if (a.father && (a.father === b.id || a.father === b.father)) return true;
    if (b.mother === a.id || b.father === a.id) return true;
    if ((a.tutor && a.tutor === b.id) || (b.tutor && b.tutor === a.id)) return true; // (who raised the other: 22b D-632)
    return overOne(a, b) || overOne(b, a);
  }
  // (b a parent, or a brother or sister, of one of a's parents: the grandparents and the grandchildren, the aunts, the uncles, the nieces
  // and the nephews — by the one between, alive or dead (G.person: the parents of the living and theirs are never forgotten). The world
  // had wed a ruler to her sister's son, L-3551. Cousins may: two between)
  function overOne(a, b) {
    for (let k = 0; k < 2; k++) {
      const id = k ? a.father : a.mother; const p = id ? G.person(id) : null; if (!p) continue;
      if (p.mother && (p.mother === b.id || p.mother === b.mother)) return true;
      if (p.father && (p.father === b.id || p.father === b.father)) return true;
    }
    return false;
  }
  // ------------------------------ the couple's door (22b, D-565) ------------------------------
  // (every writer of partner passes here — the courtship, the royal match, the love across borders, the Divine Love, the death,
  // the one back from the dead, the first families, the newcomers —, so the society hears every couple made and undone in one
  // place: Vg.pairHooks, in the order registered; guard rule 207. The door does what each writer did: both partners, the
  // widowhood over; and the death leaves the survivor a widow of the dead)
  // (love is of grown people alone — D-1196: the courtship, the kiss, the match, the children, whoever asks and whoever is asked;
  // the door itself opens to nobody younger, and every module asks Vg.grown; guard rule 745)
  Vg.LOVE_AGE = 18; Vg.grown = v => !!v && v.age >= Vg.LOVE_AGE;
  Vg.pairHooks = [];
  Vg.pair = function (a, b, como) {
    if (!a || !b || a === b || !Vg.grown(a) || !Vg.grown(b)) return false;
    a.partner = b.id; b.partner = a.id; a.widow = 0; b.widow = 0;
    for (let i = 0; i < Vg.pairHooks.length; i++) Vg.pairHooks[i](a, b, como || '', true);
    return true;
  };
  Vg.unpair = function (v, como, de) {
    if (!v) return 0; const was = v.partner;
    v.partner = 0; if (como === 'morte') v.widow = de || was;
    if (was) for (let i = 0; i < Vg.pairHooks.length; i++) Vg.pairHooks[i](v, was, como || '', false);
    return was;
  };
  // ------------------------------ the society's registries (22b, D-566) ------------------------------
  // (the weight of who one is on a choice of the free time: Vg.weigh(kind, fn(v, kind) → multiplier), multiplied into that
  // choice's score; and a wish of one's own, Vg.want(name, { urge(v, cur) → score, pri, go(v, H) → task }), offered as a choice
  // like the services' — both in the order registered, both pure in their asking, and neither draws a chance: the same draws
  // of the world, whatever is registered)
  const WEIGH = Object.create(null), WANTS = [];
  Vg.weigh = function (kind, fn) { (WEIGH[kind] || (WEIGH[kind] = [])).push(fn); };
  Vg.want = function (name, o) { if (WANTS.some(w => w.name === name)) return; WANTS.push({ name, kind: 'want:' + name, urge: o.urge, pri: o.pri || 0, go: o.go }); };
  Vg.wants = () => WANTS.map(w => w.name);
  const weighOf = (v, kind, s) => { const ws = WEIGH[kind]; if (ws) for (let i = 0; i < ws.length; i++) s *= ws[i](v, kind); return s; };
  // (the courtship goes to the one the person knows and is drawn to — G.Lacos.peso —; a stranger only near, to meet: 22b D-573)
  function courtTarget(v) {
    let best = null, bs = -Infinity; const L = G.Lacos;
    for (const o of L.roster(v.set)) {
      if (o === v || o.g === v.g || o.partner || o.set !== v.set || !Vg.grown(o) || o.age > 55 || o.mourn > 0 || o.sleeping || o.inside || !o.captive !== !v.captive) continue;
      if (Math.abs(o.age - v.age) > 16 || relatedClose(v, o)) continue;
      if (o.task && o.task.pri > 1) continue;
      const d = G.dist2(v.x, v.y, o.x, o.y); if (d >= 400) continue;
      const s = L.peso(v, o, 'corte', d); if (s > bs) { bs = s; best = o; }
    }
    return best;
  }
  const canCourt = v => !v.partner && Vg.grown(v) && v.age <= 50 && v.mourn <= 0 && v.courtCD <= 0;
  // (a talk goes to whom one is fond of, the nearest still counting — a friend ten houses off before a stranger three; whoever one
  // hates is not sought: G.Lacos.peso, the town's own people only, 22b D-573)
  function socialTarget(v) {
    let best = null, bs = -Infinity; const L = G.Lacos;
    for (const o of L.roster(v.set)) {
      if (o === v || o.age < 10 || o.set !== v.set || o.sleeping || o.inside || o.held || o.air || !o.captive !== !v.captive) continue;
      if (o.task && o.task.pri >= 1) continue;
      const d = G.dist2(v.x, v.y, o.x, o.y); if (d >= 400) continue;
      const s = L.peso(v, o, 'conversa', d); if (s > bs) { bs = s; best = o; }
    }
    return best;
  }
  // (a visit to one of the family, or to a dear friend, of the same town — the dearer and the older, the likelier: one draw)
  function relativeTarget(v) {
    const S = G.S; const ids = [v.mother, v.father, v.partner, ...v.kids];
    for (const t of v.lacos || []) if (!ids.includes(t[0])) ids.push(t[0]);
    const list = [], w = [];
    for (const id of ids) {
      const o = S.villagers.get(id); if (!o || o.age < 2 || o.set !== v.set || o.inside || o.sleeping || o.air || o.held) continue;
      const s = G.Lacos.peso(v, o, 'visita', G.dist2(v.x, v.y, o.x, o.y)); if (!(s > 0)) continue;
      list.push(o); w.push(s);
    }
    if (!list.length) return null;
    let r = G.R() * w.reduce((a, b) => a + b, 0); for (let i = 0; i < list.length; i++) { r -= w[i]; if (r <= 0) return list[i]; }
    return list[list.length - 1];
  }

  function decide(v) {
    const S = G.S; const cur = v.task;
    if (v.ug) return;
    if (cur && cur.pri >= 3) return;
    // (at a game with the god's body: held at the table to its end — a save opened in the middle gives the errand back at its own
    // weight, and the tavern raises it at the next look: G.Taverna.segura, D-962)
    if (cur && cur.type === 'tavern' && G.Taverna && G.Taverna.segura && G.Taverna.segura(v)) return;
    if (cur && cur.type === 'tell' && S.time < 0.8) return;
    if (v.captive) return G.War.captiveDecide(v, H);
    if (v.age < 16) return childDecide(v);
    const night = G.isNight(), eve = G.isEvening();
    // (bed at one's own hour — the clock of each one, G.Lar.clock —, not all at the fall of night: L-225, D-071)
    const sleepy = G.Lar ? G.Lar.sleepy(v) : night;
    let best = null, bs = -1, bp = 0;
    const opt = (score, pri, kind) => { score = weighOf(v, kind, score); if (score > bs) { bs = score; best = kind; bp = pri; } };
    // (the stoker at his post — the fire of his baths not yet fed to their closing: G.Termas.onDuty — leaves it for a meal
    // only starving; his meal is before the doors open: G.Termas.mealFirst, D-227)
    const post = !!(G.Termas && G.Termas.onDuty && G.Termas.onDuty(v));
    if (v.hunger > 50 && !(post && v.hunger <= 85)) opt((v.hunger - 40) / 60 * 1.3 + (v.hunger > 88 ? 1 : 0), v.hunger > 85 ? 2.5 : 1.2, 'eat');
    else if (!post && G.Termas && G.Termas.mealFirst && G.Termas.mealFirst(v)) opt(0.9, 1.2, 'eat');
    // (at the tavern: on the way there and at the table, while the tavern keeps one — its hours, one's own hour to go home, the
    // strength left: act-taverna.js G.Taverna.stays, D-760)
    const atTav = !!(cur && cur.type === 'tavern' && G.Taverna && G.Taverna.stays && G.Taverna.stays(v, cur));
    if (sleepy) opt(0.95 + (100 - v.energy) / 250, atTav ? 0.3 : 1.5, 'sleep');
    else if (v.energy < 22) opt(0.6 + (22 - v.energy) / 30, v.energy < 8 ? 2.5 : 1.2, 'sleep');
    // (at home: ill in bed by day, and after dark awake before one's bed time — the tavern keeps its own until it shuts)
    if (G.Lar && !atTav) { const u = G.Lar.urge(v, night); if (u) opt(u.u, u.pri, 'lar'); }
    const elder = v.age >= 62;
    // a night watch keeps a torch lit when the village is big enough
    const watch = night && v.role === 'cacador' && v.energy > 45 && Vg.nightWatch.get(v.set) === v.id;
    // (and the smuggler is up at night when a theft waits for him — room on the market's shelf, a store of the town to go to
    // and something worth taking from it — or when he goes back to the market with what he took: G.Eco.prowls, the
    // conditions of his errand. His work, as the watch's, comes before his bed while he is not worn out; a theft under way,
    // of the kind 'work', goes on — the bed of the night cut it at the first look: L-386)
    // (by day only the loot already in his hands: the theft under way goes on to the shelf past the night's end, L-830)
    const prowl = !watch && v.role === 'contrabandista' && v.energy > 45 && !!(G.Eco && G.Eco.prowls && G.Eco.prowls(v));
    // (the tavern's keeper at his post, its hours on: his counter before the evening's choices — G.Taverna.onDuty, D-763)
    const duty = !watch && !prowl && !!(G.Taverna && G.Taverna.onDuty && G.Taverna.onDuty(v));
    let wU = duty ? 1.1 : night ? (watch || prowl ? 1.4 : 0.05) : prowl ? 1.4 : 0.55 * v.work;
    // (what weighs the day's work down — the years, the grief, the fear, the evening — does not weigh the night's duty: it comes
    // before the bed while one is not worn out. In mourning it fell under the bed — 0,98 against 0,95 and up —, and the bed
    // cut the theft under way, of priority 1,2, with the loot in the hands: Xântipe of Argos, the last hour of her grief
    // still on her, L-821)
    if (!(watch || prowl || duty)) {
      if (elder) wU *= 0.55;
      if (v.mourn > 0) wU *= 0.7;
      if (v.fear > 60) wU *= 0.8;
      if (eve) wU *= 0.7;
    }
    // (the night's little work of one awake with nothing to do never over an evening at the tavern table: of priority 1, it
    // took everyone at the tables at the fall of night, long before the closing and their bed — the tavern keeps its own
    // until it shuts. The watch's torch and the smuggler's errand still call: L-591)
    if (!(night && atTav) || watch || prowl || duty) opt(wU, watch || prowl ? 1.6 : 1, watch ? 'watch' : 'work');
    // (the storm: home for shelter — but not the one the tavern keeps at its tables: under its roof, one is sheltered already, D-816, L-1990)
    if (S.weather.storm > 0 && !night && S.weather.rain > 0.3 && !atTav) { const h = S.buildings.get(v.home); if (G.Village.livable(h)) opt(0.8 + G.R() * 0.3, 1.05, 'shelter'); }
    if (!night) {
      opt((v.traits.includes('Sociável') ? 0.3 : 0.15) * (eve ? 2.3 : 1) * (elder ? 1.8 : 1) * G.R() * 1.6, 0, 'social');
      if (canCourt(v)) opt((v.traits.includes('Romântico') ? 0.95 : 0.72) * (0.55 + G.R() * 0.8), 0.5, 'court');
      if (v.devotion + v.fear * 0.7 > 28 || (S.awareness && v.traits.includes('Devoto'))) opt((0.1 + (v.devotion + v.fear * 0.8) / 320) * G.R() * 1.6, 0.5, 'pray');
      if (S.prayer && S.prayer.set === v.set) opt(0.3 + G.R() * 0.35, 0.6, 'pray');
      if (v.traits.includes('Curioso') && !elder) opt(0.22 * G.R(), 0, 'explore');
      // a story this person carries takes a little of the free time (training, a vigil, a journey)
      // (a wish, not a duty: at a free moment, now and then — about one free choice in ten)
      if (G.Stories) { const u = G.Stories.urge(v); if (u > 0 && G.R() < u * (eve ? 0.7 : 1.2)) opt(0.9 + u * 0.8, 0.5, 'saga'); }
      opt(0.14 * G.R(), 0, 'visit');
      if (eve || elder) opt(0.3 * G.R() * (elder ? 2 : 1), 0, 'rest');
      // the working day ends: home, or a cup at the tavern
      if (eve && v.home) opt(0.55 + G.R() * 0.4, 0.45, 'home');
      // (the theatre's show of the day, its doors open: an evening out — act-lazer.js)
      if (G.Teatro) { const u = G.Teatro.urge(v, cur); if (u > 0) opt(u, 0.45, 'teatro'); }
      // (the baths in their hours and the library's tables: a pause of one's day, by each one's own wish — act-servicos.js,
      // act-lazer.js; D-200, D-201)
      if (G.Termas) { const u = G.Termas.urge(v, cur); if (u > 0) opt(u, G.Termas.PRI, 'banho'); }
      if (G.Biblioteca) { const u = G.Biblioteca.urge(v, cur); if (u > 0) opt(u, G.Biblioteca.PRI, 'ler'); }
      // (the plaza of one's streets as the working day ends, from an hour of one's own — a plain task of the day is put
      // down for it; the working day over, one stops there on the way home — 'home', below: act-lazer.js, D-225)
      if (G.Praca && G.Praca.urge) { const u = G.Praca.urge(v, cur); if (u > 0) opt(u, G.Praca.CUT, 'praca'); }
      if (G.Eco && !eve) opt(0.16 * G.R() * 1.6, 0.35, 'shop');
      // (the house lacks something it uses up, and can pay: one of the family goes to buy it — act-compras.js)
      if (G.Compras) { const u = G.Compras.urge(v); if (u > 0) opt(u, 0.6, 'compras'); }
      if (G.Urban && v.home && G.Urban.gardenDue(v)) opt(((elder ? 0.6 : 0.3) + G.R() * 0.4) * (eve ? 1.4 : S.time < 0.16 ? 1.25 : 0.8), 0.4, 'garden');
    }
    // (the tavern of one's streets, from the end of one's working day into the night, on the evenings one's wish says so — the
    // friends there, the coin, the strength left, who one is: act-taverna.js G.Taverna.urge, D-760. It was a choice of the
    // evening alone, below going home at a draw, and nobody came after dark: the taverns emptied at 0,75, L-1925. The stoker
    // of baths still open keeps the furnace: G.Termas.onDuty, D-204)
    if (G.Taverna && G.Taverna.urge && !post) { const u = G.Taverna.urge(v, cur); if (u > 0) opt(u, G.Taverna.priOf(v, cur), 'tavern'); }
    opt(0.04, 0, 'wander');
    // (the wishes of one's own the society registers — Vg.want, D-566 —, asked in the order registered)
    for (let i = 0; i < WANTS.length; i++) { const w = WANTS[i]; const u = w.urge(v, cur, night); if (u > 0) opt(u, w.pri, w.kind); }
    // (the one minding the little ones at home by day — G.Lar.minder — has no working day, as a child has none: a plain load in
    // the hands goes to the store before the day at home, as a child's does (L-186) — eating, sleep and a storm first. Under the
    // minding it stayed in the hands for days: Nefertari, the shepherd of Mênfis, 58, minded the little ones of her house with
    // the trough's hay in her arms, ate from it, and was never one for the tavern, which seats no one with a load, L-471)
    // (and so whoever's day is at home under the errand's weight — the choice 'lar' by day: the first hours of grief, 0,95 —, with
    // no working day to take it there either: Harald, a miner of Hedeby, 59, widowed that morning, came up the shaft with the wood
    // he had gone down with and sat half a day by his fire with it in his arms, L-728. The bed of the ill, 1,3, goes first)
    if (!night && best !== 'eat' && best !== 'sleep' && best !== 'shelter' && Vg.plainLoad(v) && (!cur || (cur.pri < 1 && cur.type !== 'deliver')) && !(v._noStore > S.clock) && G.Lar && ((best === 'lar' && bp < 1) || G.Lar.minder(v))) { const t = deliverTask(v); if (t) { t.kind = 'deliver'; return; } }
    if (cur) {
      // (the work — or the bed — given for a meal there was not keeps the meal's kind, so the choice does not undo it every
      // turn; but a meal back in reach takes the hungry one to it, and each look that finds none is stamped on the shift — the
      // checker leaves the store to the next look for a while, never for good: Tezcatl of Tenochtitlan, on guard at the gate
      // for want of a meal, kept her post while the store filled again, and died of hunger at it — L-649)
      if (cur.kind === best) { if (!cur.noMeal) return; if (!mealBack(v)) { cur.noMealT = S.clock; return; } }
      if (cur.pri >= bp) return;
    }
    start(v, best, bp);
  }

  function start(v, kind, pri) {
    const S = G.S;
    let t = null;
    // (a load that knows where it goes — a purchase for the house, a crate of an unloading, goods for a stall — goes there
    // before the free time; hunger, sleep and a storm come first)
    if (v.carry && (v.carry.to || v.carry.op) && G.Act && kind !== 'eat' && kind !== 'sleep' && kind !== 'shelter' && kind !== 'watch') { t = G.Act.resumeCarry(v, H); if (t) { t.kind = kind; return; } }
    switch (kind) {
      // (nothing to eat in reach — no store, the store out of the way or empty, no berries —: at night back to sleep, the
      // hunger waking one again in a while (runSleep); by day the work, which may be what brings food or a store — the fire
      // of a town just founded, the field, the hunt —, not a day of wandering. L-165, L-171)
      case 'eat': t = eatTask(v); if (!t) { t = (G.Lar ? G.Lar.sleepy(v) : G.isNight()) ? setTask(v, { type: 'sleep', pri: 1.5, stay: v.home }) : workTask(v); if (t) { t.noMeal = 1; t.noMealT = S.clock; } } break;
      case 'sleep': t = setTask(v, { type: 'sleep', pri: Math.max(pri, 1.2), stay: v.home }); break;
      case 'lar': { const u = G.Lar && G.Lar.urge(v, G.isNight()); t = u && G.Lar.task(v, H, u.why); break; }
      case 'work': t = workTask(v); break;
      case 'watch': t = setTask(v, { type: 'patrol', pri: 1.6, torch: true }); break;
      case 'social': { const o = socialTarget(v); if (o) t = setTask(v, { type: 'social', id: o.id, pri: 0.3 }); break; }
      case 'court': { const o = courtTarget(v); if (o) t = setTask(v, { type: 'court', id: o.id, pri: 0.6 }); else v.courtCD = G.rr(12, 30); break; }
      case 'pray': t = setTask(v, { type: 'pray', pri: 0.6 }); break;
      case 'explore': t = exploreTask(v); break;
      case 'visit': { const o = relativeTarget(v); if (o) t = setTask(v, { type: 'visit', id: o.id, pri: 0.3 }); break; }
      case 'rest': t = setTask(v, { type: 'rest', pri: 0.2 }); break;
      case 'shelter': t = setTask(v, { type: 'shelter', pri: 1.05, stay: v.home }); emote(v, 'fear', 1.5); break;
      // (the end of the working day: the supper at home first — the house's cook to the fire, the hungry to the table —, then
      // the garden, the family at the door, an evening in the house; act-lar.js — and, the supper and the garden seen to, the
      // plaza of one's streets on the way home, on the days one's wish says so: G.Praca.go, D-225)
      case 'home': t = (G.Lar && G.Lar.task(v, H, 'tarde', true)) || (G.Urban && G.R() < (G.Urban.gardenDue(v) ? 0.75 : 0) && G.Urban.gardenTask(v, H)) || (G.Praca && G.Praca.go && G.Praca.go(v, H)) || (G.Life && G.Life.familyTask(v, H)) || (G.Lar && G.Lar.task(v, H, 'tarde')) || (G.Eco && G.Eco.goHomeTask(v, H)); break;
      case 'praca': t = G.Praca && G.Praca.go && G.Praca.go(v, H); break;
      case 'tavern': t = G.Eco && G.Eco.tavernTask(v, H); break;
      case 'shop': t = G.Eco && G.Eco.shopTask(v, H); break;
      case 'teatro': t = G.Teatro && G.Teatro.go(v, H); break;
      case 'banho': t = G.Termas && G.Termas.go(v, H); break;
      case 'ler': t = G.Biblioteca && G.Biblioteca.go(v, H); break;
      case 'compras': t = G.Compras && G.Compras.task(v, H); break;
      case 'garden': t = G.Urban && G.Urban.gardenTask(v, H); break;
      case 'saga': t = G.Stories && G.Stories.task(v, H); break;
      default: if (kind && kind.startsWith('want:')) { const w = WANTS.find(q => q.kind === kind); t = w && w.go(v, H); }
    }
    if (!t) { if (!v.task) wander(v, 4); }
    else t.kind = kind;
  }
  // the rest at the door of home: a town of two quarters or more, a home of one's own, more than REST_FAR houses from the fire
  Vg.REST_FAR = 9;
  Vg.restAtDoor = function (v, set, cf) {
    const hm = v.home && G.S.buildings.get(v.home); if (!hm || !hm.built || !set || !cf || !G.Urban) return null;
    if (G.Urban.districtsOf(set).length < 2 || G.dist(hm.x, hm.y, cf.x, cf.y) <= Vg.REST_FAR) return null;
    return hm;
  };
  function wander(v, r) {
    const set = G.S.settlements.get(v.set);
    const cx = set ? set.cx : v.x, cy = set ? set.cy : v.y;
    const lim = Math.max(16, set ? (set.radius || 0) + 4 : 0); const hm = v.home && G.S.buildings.get(v.home); const byHome = !!hm && G.dist(v.x, v.y, hm.x + 0.5, hm.y + 0.5) < 7;
    if (set && !byHome && G.dist(v.x, v.y, cx, cy) > lim && (!v.task || v.task.type !== 'migrate')) { setTask(v, { type: 'migrate', pri: 1.5, kind: 'migrate' }); return; }
    const base = !byHome && G.dist(v.x, v.y, cx, cy) > lim - 6 ? [cx, cy] : [v.x, v.y];
    const p = W.randomNear(base[0], base[1], r || 4);
    setTask(v, { type: 'wander', pri: 0, kind: 'wander' });
    if (p) Vg.goto(v, p[0], p[1], false);
    v.task.wait = G.rr(1, 3);
  }

  function childDecide(v) {
    const S = G.S; const cur = v.task;
    if (v.age < 2) return;
    if (cur && cur.pri >= 3) return;
    const night = G.isNight();
    // (to bed at one's own hour — the little ones early, the older ones later: G.Lar.clock, L-225)
    const sleepy = G.Lar ? G.Lar.sleepy(v) : night;
    // a story by the fire, or the family at the door, keeps them up a little longer
    if (sleepy && cur && (cur.type === 'listen' || cur.type === 'family') && S.time > 0.5 && S.time < 0.8) return;
    // (to bed — but a child the hunger woke goes to bed after the meal, not before: L-171)
    if (sleepy) { if (!cur || (cur.type !== 'sleep' && cur.kind !== 'eat')) setTask(v, { type: 'sleep', pri: 1.5, kind: 'sleep', stay: v.home }); return; }
    // (and at the top of hunger over anything below the meal's own urgency — the bed of the wounded, 1,3, too —, as a grown one's
    // choice puts the meal of more than 85 at 2,5: Ahuízotl, 7, of Tenochtitlan, hurt on his way to the store, was put to bed over
    // his meal of 1,2, the pantry empty, and died of hunger in bed with the store in reach — L-659)
    if (v.hunger > 60 && (!cur || cur.pri < 1.2 || (v.hunger > 85 && cur.pri < 2.5 && cur.kind !== 'eat'))) { const t = eatTask(v); if (t) { t.kind = 'eat'; return; } }
    if (v.energy < 15 && (!cur || cur.pri < 1.2)) { setTask(v, { type: 'sleep', pri: 1.2, kind: 'sleep', stay: v.home }); return; }
    // (ill or badly hurt: in bed at home while the fever or the wound lasts — L-227)
    if (G.Lar && G.Lar.bedrest(v) && (!cur || cur.pri < 1.3)) { const t = G.Lar.task(v, H, 'acamado'); if (t) return; }
    // (awake after dark, before one's bed time: at home with the family — a story or the family at the door keep their own)
    if (night && G.Lar) { if (cur && (cur.type === 'lar' || cur.type === 'listen' || cur.type === 'family' || cur.pri >= 1)) return; const t = G.Lar.task(v, H, 'noite'); if (t) return; }
    if (S.weather.storm > 0 && S.weather.rain > 0.3 && (!cur || cur.pri < 1.05)) { const h = S.buildings.get(v.home); if (G.Village.livable(h)) { setTask(v, { type: 'shelter', pri: 1.05, kind: 'shelter' }); return; } }
    // (by day, a load in the hands goes to its place first — the people's store, or where a load that belongs somewhere
    // goes —, as the grown-ups' work does: the night's sleep cut the errand that was taking it there, and play, an
    // apprenticeship or a gathering would keep it in the hands for days, or fill them over it — L-186)
    const c = v.carry;
    if (c && c.n > 1e-6 && c.k !== 'water' && (!cur || (cur.pri < 1 && cur.type !== 'deliver')) && !(v._noStore > S.clock)) {
      const t = (c.op || c.to) && G.Act ? G.Act.resumeCarry(v, H) || G.Act.holdCarry(v, H) : deliverTask(v);
      if (t) { t.kind = 'deliver'; return; }
    }
    if (cur && cur.type !== 'wander') return;
    const m = S.villagers.get(v.mother);
    const r = G.R();
    // while the years are skipped nobody sees their games: the children stay put between meals,
    // lessons and errands, and the world runs lighter
    if (G.Skip && G.Skip.on && r >= 0.4) { setTask(v, { type: 'idle', pri: 0.1, wait: 5 + G.R() * 5, kind: 'play' }); return; }
    // (the evening: the supper at home when the house has one, then the family at the door)
    if (G.isEvening() && G.Lar && r < 0.7) { const t = G.Lar.task(v, H, 'tarde', true); if (t) return; }
    if (G.isEvening() && G.Life && r < 0.7) { const t = G.Life.familyTask(v, H); if (t) { t.kind = 'family'; return; } }
    // (a little one of a house where the old mind the little ones at home by day: at home with them — act-lar.js)
    if (v.age < 7 && G.Lar && !night) { const t = G.Lar.task(v, H, 'cuidado'); if (t) return; }
    if (v.age < 7 && m && !m.inside && !m.sleeping && !m.aboard && !m.ug && !m.held && !m.air && m.set === v.set && r < 0.5) { setTask(v, { type: 'follow', id: m.id, pri: 0.2, kind: 'follow' }); return; }
    // from nine on, a child often goes along to learn a parent's trade
    if (v.age >= 9 && G.Life && !G.isEvening() && r < 0.4) { const t = G.Life.apprenticeTask(v, H); if (t) return; }
    if (v.age >= 10 && r < 0.22) { const t = gatherTask(v); if (t) { t.kind = 'help'; return; } }
    // low water: the pools left among the rocks and the sand are full of things to catch
    if (v.age >= 5 && G.Sea && G.Sea.lowTide() && G.R() < 0.4) { const sp = G.Sea.shellSpot(v.x, v.y, 11); if (sp) { setTask(v, { type: 'pocas', x: sp.x, y: sp.y, wx: sp.wx, wy: sp.wy, rock: sp.rock, pri: 0.1, kind: 'play' }); return; } }
    setTask(v, { type: 'play', pri: 0.1, kind: 'play' });
  }

  // ------------------------------ task factories ------------------------------
  // a meal at the store in reach again — eatTask's store, asked without giving anything (the choice, L-649)
  function mealBack(v) { return ((G.Army && G.Army.larder(v)) || G.Fac.stockV(v)).food >= 1 && !(v._noStore > G.S.clock) && !!G.Village.nearestDropoff(v.x, v.y, v.set); }
  function eatTask(v) {
    const S = G.S;
    if (v.carry && v.carry.k === 'food' && !v.carry.op && !v.carry.to && !v.carry.cid) { // eat what you carry (not a load that is someone's errand, not a crate)
      // (out of the hands by the ledger, and the hunger falls by what was eaten — less than one in the hands is less of a
      // meal: the meal wrote the carry itself, and a farmer's food left the hands with no line in the ledger, L-385)
      const r = G.Depot.use('v:' + v.id, 'food', 1, { code: 'refeicao', by: v.id, mine: true, part: true });
      if (r.ok && r.n > 0) { v.hunger = Math.max(0, v.hunger - 55 * r.n); emote(v, 'food', 1.5); return setTask(v, { type: 'idle', pri: 0, wait: 1 }); }
    }
    // (at home, with something in the house's pantry: the meal there, in the ledger — act-lar.js)
    if (G.Lar && v.inside && v.inside === v.home) { const t = G.Lar.task(v, H, 'fome', true); if (t) return t; }
    // (a meal at the store needs a store: a people with food in its stock and no store anywhere — a town just founded, its
    // fire not lit — looks for something to eat around it, L-165)
    if (((G.Army && G.Army.larder(v)) || G.Fac.stockV(v)).food >= 1 && !(v._noStore > S.clock) && G.Village.nearestDropoff(v.x, v.y, v.set)) return setTask(v, { type: 'eat', pri: v.hunger > 85 ? 2.5 : 1.2 });
    // (no store to eat at, and something in the house's pantry: home to the supper there, as the meal at the store weighs, before a
    // bush — a town whose fire and stores the lava took, Hedeby in the chaos of seed 13 of the generation 21: Ragnhild and Arne
    // starved in the street with 6 at home; act-lar.js, L-774)
    if (G.Lar && v.home && v.inside !== v.home) { const t = G.Lar.task(v, H, 'fome', true, v.hunger > 85 ? 2.5 : 1.2); if (t) return t; }
    const b = nearestBush(v, 20); if (b) return setTask(v, { type: 'forage', id: b.id, pri: 1.4 });
    emote(v, 'food', 2);
    return null;
  }
  // (about: a point past the town's bounds about which one may look too — the lot of a great work, for its gang: aboutWork;
  // from: the point the look goes out from, when it is not where one stands)
  function nearestInGrid(v, maxR, test, about, from) {
    const S = G.S; const set = S.settlements.get(v.set);
    const x0 = (from ? from[0] : v.x) | 0, y0 = (from ? from[1] : v.y) | 0;
    for (let r = 0; r <= maxR; r++) {
      let best = null, bd = 1e9;
      for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        const x = x0 + dx, y = y0 + dy; if (x < 0 || y < 0 || x >= N || y >= N) continue;
        const o = test(y * N + x); if (!o) continue;
        if (set && G.dist2(o.x, o.y, set.cx, set.cy) > 28 * 28 && !(about && G.dist2(o.x, o.y, about[0], about[1]) <= 24 * 24)) continue;
        if (!W.reaches(v, o.x, o.y)) continue;
        const d = from ? G.dist2(from[0], from[1], o.x, o.y) : G.dist2(v.x, v.y, o.x, o.y); if (d < bd) { bd = d; best = o; }
      }
      if (best) return best;
    }
    return null;
  }
  function nearestTree(v, maxR) {
    const S = G.S;
    return nearestInGrid(v, maxR || 22, i => {
      const id = S.treeAt[i]; if (!id) return null; const t = S.trees.get(id);
      if (!t || !G.Nature.isChoppable(t) || (t.stage === 'grow' && t.size < 0.7) || claimedByOther(t, v) || S.fire[i] > 0 || cantReach(t, v)) return null;
      return t;
    });
  }
  function nearestBush(v, maxR) {
    const S = G.S;
    return nearestInGrid(v, maxR || 18, i => {
      const id = S.objAt[i]; if (!id) return null; const b = S.bushes.get(id);
      if (!b || b.berries < 1 || claimedByOther(b, v) || S.fire[i] > 0 || cantReach(b, v)) return null; return b;
    });
  }
  function nearestRock(v, maxR, about, from) {
    const S = G.S;
    return nearestInGrid(v, maxR || 24, i => {
      const id = S.objAt[i]; if (!id) return null; const r = S.rocks.get(id);
      if (!r || r.stone < 1 || claimedByOther(r, v) || cantReach(r, v)) return null; return r;
    }, about, from);
  }
  function chopTask(v) { const t = nearestTree(v); if (!t) return null; t.claim = v.id; return setTask(v, { type: 'chop', id: t.id, pri: 1 }); }
  // an island without forest still has its beaches: the sea brings planks, branches, whole trunks
  function driftTask(v) {
    const S = G.S;
    const spot = nearestInGrid(v, 22, i => {
      if (S.type[i] !== T.SAND || !W.walkable(i) || S.occ[i] || G.R() < 0.5) return null;
      const x = i % N, y = (i / N) | 0;
      for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) { const nx = x + dx, ny = y + dy; if (W.inb(nx, ny) && S.type[ny * N + nx] <= T.SEA) return { x: x + 0.5 + dx * 0.2, y: y + 0.5 + dy * 0.2, wx: dx, wy: dy }; }
      return null;
    });
    if (!spot) return null;
    return setTask(v, { type: 'drift', x: spot.x, y: spot.y, wx: spot.wx, wy: spot.wy, pri: 1 });
  }
  function gatherTask(v) {
    // the fruit trees and the wild bees, now and then, if they are not much further than the bushes
    if (G.Flora && v.age >= 12 && G.R() < 0.45) { const t = G.Flora.pickTask(v, H); if (t) return t; }
    if (G.Flora && v.age >= 16 && G.R() < 0.12) { const t = G.Flora.honeyTask(v, H); if (t) return t; }
    const b = nearestBush(v); if (!b) return (G.Flora && v.age >= 12 && G.Flora.pickTask(v, H)) || null; b.claim = v.id; return setTask(v, { type: 'gather', id: b.id, pri: 1 });
  }
  // at low water the beaches give food too: clams and cockles in the wet sand, crabs in the pools
  function shellTask(v) {
    if (!G.Sea || !G.Sea.lowTide()) return null;
    const sp = G.Sea.shellSpot(v.x, v.y, 18); if (!sp) return null;
    return setTask(v, { type: 'mariscar', x: sp.x, y: sp.y, wx: sp.wx, wy: sp.wy, rock: sp.rock, pri: 1 });
  }
  // (the quarry about a great work: the builders of its gang break the rock about its lot too, past the town's own bounds — the
  // lot of a bigger step may lie as far as the town's radius and twenty, and a load walked forty tiles from the heart of the
  // town is one trip a day: the theatre of Mênfis, 39 tiles off, got 14 of stone in a year from ten builders. D-174)
  function aboutWork(v) {
    if (v.role !== 'construtor') return null; const s = G.S.settlements.get(v.set); if (!s || !(G.Village.keeps(s) > 0)) return null;
    const b = G.S.buildings.get(s.gw); return b ? G.Village.center(b) : null;
  }
  function mineTask(v) {
    const about = aboutWork(v);
    // (the rock nearest the work first — what is broken there is a short way from it —, then the nearest to where one stands)
    const r = (about && nearestRock(v, 20, about, about)) || nearestRock(v, undefined, about);
    if (r) { r.claim = v.id; return setTask(v, { type: 'mine', id: r.id, pri: 1 }); }
    // no loose boulders left: quarry the rocky highlands (slow but endless)
    const S = G.S;
    const q = nearestInGrid(v, 26, i => (S.type[i] === T.ROCKY && W.walkable(i) && !S.objAt[i] && !S.treeAt[i] && S.fire[i] <= 0 && G.R() < 0.6) ? { x: (i % N) + 0.5, y: ((i / N) | 0) + 0.5, i } : null, about);
    if (!q) return null;
    return setTask(v, { type: 'quarry', spot: -1, x: q.x, y: q.y, pri: 1 });
  }
  Vg.canQuarry = function (set) {
    if (set._quarry !== undefined && set._qday === G.S.day) return set._quarry;
    const S = G.S; let ok = false;
    for (let dy = -24; dy <= 24 && !ok; dy++) for (let dx = -24; dx <= 24; dx++) {
      const x = Math.floor(set.cx) + dx, y = Math.floor(set.cy) + dy; if (!W.inb(x, y)) continue;
      if (S.type[y * N + x] === T.ROCKY) { ok = true; break; }
    }
    set._quarry = ok; set._qday = S.day; return ok;
  };
  function fishTask(v) {
    const S = G.S; const set = S.settlements.get(v.set);
    // (the people's way of fishing — act-pesca.js —, and only a water that still has fish worth the walk: a water fished out
    // is left alone until it comes back; in a storm, nobody goes)
    const Pe = G.Pesca; const how = Pe ? Pe.how(G.Fac.idOfV(v)) : null;
    if (Pe && S.weather.storm > 0) return null;
    const spot = nearestInGrid(v, 16, i => {
      if (Vg.fishSpots.has(i)) return null;
      if (!W.walkable(i) || S.type[i] === T.RIVER || S.type[i] < T.SAND) return null;
      const x = i % N, y = (i / N) | 0;
      for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) {
        const nx = x + dx, ny = y + dy; if (!W.inb(nx, ny)) continue;
        if (S.type[ny * N + nx] > T.RIVER) continue;
        if (Pe && (Pe.abundance(nx + 0.5, ny + 0.5) < Pe.WORTH || !Pe.can(v, nx + 0.5, ny + 0.5, how).ok)) continue;
        return { x: x + 0.5 + dx * 0.3, y: y + 0.5 + dy * 0.3, i, wx: dx, wy: dy };
      }
      return null;
    });
    if (!spot) return null;
    Vg.fishSpots.set(spot.i, v.id);
    return setTask(v, { type: 'fish', spot: spot.i, x: spot.x, y: spot.y, wx: spot.wx, wy: spot.wy, how, pri: 1 });
  }
  // (a cast lasts the gesture of the people's way, by the fisher's work — G.Pesca.castDur, the god's body's too —, give or take a
  // fifth; after a miss as at first: L-212)
  const castT = (v, t) => G.Pesca.castDur(v, t.how) * G.rr(0.8, 1.2);
  function huntTask(v, maxD) {
    const S = G.S; const set = S.settlements.get(v.set);
    let best = null, bd = 1e9;
    for (const a of S.animals.values()) {
      if (a.dead || !G.Animals.huntable(a)) continue;
      if (a.claim && a.claim !== v.id && S.villagers.has(a.claim)) continue;
      if (set && G.dist2(a.x, a.y, set.cx, set.cy) > (maxD || 24) * (maxD || 24)) continue;
      if (!W.reaches(v, a.x, a.y)) continue;
      // when tusks and hides sell abroad, the hunters go for the beasts that carry them
      const d = G.dist2(v.x, v.y, a.x, a.y) - (G.Riches ? G.Riches.huntPull(v, a) : 0); if (d < bd) { bd = d; best = a; }
    }
    if (!best) return null;
    best.claim = v.id;
    return setTask(v, { type: 'hunt', id: best.id, pri: 1, rt: 0 });
  }
  function farmTask(v) {
    const S = G.S; let best = null, bk = -1, bd = 1e9, harvest = false;
    for (const b of S.buildings.values()) {
      if (b.type !== 'farm' || !b.built || b.set !== v.set) continue;
      for (let k = 0; k < 9; k++) {
        const c = b.crops[k];
        if (c.c && c.c !== v.id) { const o = S.villagers.get(c.c); if (o && o.task && o.task.type === 'farm' && o.task.id === b.id && o.task.k === k) continue; c.c = 0; }
        const [px, py] = G.Village.cropPos(b, k);
        if (S.fire[W.idx(px, py)] > 0 || S.burnt[W.idx(px, py)] > G.DAY_LEN * 0.5) continue;
        const isH = c.s === 3;
        if (!(isH || c.s === 0)) continue;
        const d = G.dist2(v.x, v.y, px, py) - (isH ? 30 : 0);
        if (d < bd) { bd = d; best = b; bk = k; harvest = isH; }
      }
    }
    if (!best) return null;
    best.crops[bk].c = v.id;
    return setTask(v, { type: 'farm', id: best.id, k: bk, harvest, pri: 1 });
  }
  // reach a building from its front, or from any free side (a coast, a wall, a crowded block)
  // (a building one goes into by a door of its plan: to that very door, by its own tile — D-1040. The front of a building was its corner:
  // whoever came to a palace stopped at it and was at the door, eighteen metres along the wall, in the same step, L-2281)
  function toPlanDoor(v, b, j) {
    if (!b.ip || !Vg.planDoor) return false; const d = Vg.planDoor(b); if (!d || !W.walkableXY(d[0], d[1]) || !W.reaches(v, d[0], d[1])) return false;
    const tx = Math.floor(d[0]), ty = Math.floor(d[1]), q = c => (j ? c + G.rr(-0.2, 0.2) : c);
    return Vg.goto(v, G.clamp(q(d[0]), tx + 0.05, tx + 0.95), G.clamp(q(d[1]), ty + 0.05, ty + 0.95), false);
  }
  // on foot to the door one goes in by; where the ground does not reach it, to the front as ever — for an errand that goes in (home
  // to bed, from the storm, to pray), which then asks Vg.atDoor
  // (and not to a door a trade has locked against this one: the way in is refused before the walk, D-1045)
  Vg.gotoDoor = function (v, b) { if (barrado(v, b)) return false; if (toPlanDoor(v, b, 0)) return true; const [fx, fy] = G.Village.frontTile(b); return Vg.goto(v, fx, fy, true); };
  function gotoB(v, b, jit) {
    const S = G.S; const j = jit || 0;
    if (toPlanDoor(v, b, j)) return true;
    const [fx, fy] = G.Village.frontTile(b);
    // (a building where the map says this one cannot walk — its front and every tile round it in another region —: no search
    // at all; it counts as a try, as the failed searches would, and a site is let go after six — a builder of Ribe was sent each
    // minute to a site across the water, four searches failing each time, L-349)
    if (!W.reaches(v, fx, fy) && !ringReached(v, b)) { b.unreach = (b.unreach || 0) + 1; b.unreachT = S.clock; return false; }
    if (Vg.goto(v, fx + (j ? G.rr(-j, j) : 0), fy + (j ? G.rr(-j, j) : 0), true)) return true;
    if (b.unreachT && S.clock - b.unreachT < 8) return false; // failed a moment ago: don't flood the pathfinder
    const ring = [];
    for (let y = b.y - 1; y <= b.y + b.h; y++) for (let x = b.x - 1; x <= b.x + b.w; x++) {
      if (y >= b.y && y < b.y + b.h && x >= b.x && x < b.x + b.w) continue;
      if (!W.inb(x, y) || !W.walkable(y * N + x)) continue;
      ring.push([x + 0.5, y + 0.5, G.dist2(v.x, v.y, x + 0.5, y + 0.5)]);
    }
    ring.sort((a, c) => a[2] - c[2]);
    for (let k = 0; k < Math.min(3, ring.length); k++) if (Vg.goto(v, ring[k][0], ring[k][1], false)) { b.unreach = 0; return true; }
    b.unreach = (b.unreach || 0) + 1; b.unreachT = S.clock;
    return false;
  }
  function ringReached(v, b) {
    for (let y = b.y - 1; y <= b.y + b.h; y++) for (let x = b.x - 1; x <= b.x + b.w; x++) {
      if (y >= b.y && y < b.y + b.h && x >= b.x && x < b.x + b.w) continue;
      if (W.inb(x, y) && W.walkable(y * N + x) && W.reaches(v, x + 0.5, y + 0.5)) return true;
    }
    return false;
  }
  Vg.gotoB = gotoB;
  // a site nobody can reach (walled in, cut off by the sea) is given up and its materials go back to the store — what was
  // delivered, by the work's own bill (the brick that took the place of stone counted as brick: D-075), in the ledger; a
  // reform given up too: the house stands as it was, and what came for the new one goes back (it was lost: L-246)
  function abandonSite(b) {
    // (an enlargement let go is undone — the building of before stands again, D-116 —, never the whole building taken off the
    // map: the builders may give up before the planner does, L-560)
    if (b.amp && !b.amp.fim && G.Village.ungrow) { G.Village.ungrow(b); return; }
    if (b.upgradeFrom) {
      const od = G.BDEF[b.upgradeFrom]; if (!od || od.w !== b.w || od.h !== b.h) return;
      G.Village.siteBack(b, 'obra-largada');
      b.type = b.upgradeFrom; b.upgradeFrom = null; b.built = true; b.progress = 1; b.need = { wood: 0, stone: 0 }; b.incoming = { wood: 0, stone: 0 }; b.unreach = 0;
    } else {
      G.Village.siteBack(b, 'obra-largada');
      G.Village.removeBuilding(b);
    }
    for (const o of G.S.villagers.values()) if (o.task && o.task.type === 'build' && o.task.id === b.id) end(o);
  }
  // (the works of a town wait for stone its people's store has not, and for more of it than of wood: its builders, with nothing
  // to lay, break stone before they fell wood for the store — they felled wood while the wood was short of the store's wish,
  // which it nearly always is, and the works stood for decades with their timber in and no stone, D-174)
  function worksWaitStone(setId) {
    const S = G.S; let w = 0, st = 0;
    for (const b of S.buildings.values()) {
      if (b.set !== setId || b.built || b.type === 'ruin' || !b.need) continue;
      w += Math.max(0, (b.need.wood || 0) - ((b.incoming && b.incoming.wood) || 0)); st += Math.max(0, (b.need.stone || 0) - ((b.incoming && b.incoming.stone) || 0));
    }
    if (st <= 0) return false; const k = G.Fac.stockOfSet(setId);
    st -= k.stone || 0; w -= G.Fac.free(setId, 'wood');
    return st > 0 && st >= w;
  }
  // (what is on its way to a work, of a material: its builders' loads — b.incoming — and what the carts of a great work far
  // from the stores bring, city.js: nobody walks to the store for what a cart has on the road, D-215)
  const coming = (b, k) => (b.incoming[k] || 0) + (G.City && G.City.carted ? G.City.carted(b, k) : 0);
  Vg.coming = coming; // (read only: for who asks what a work still has to be brought — and the proofs)
  // (what the people's store has for a work, of a material: its free stock — and of stone, past the last stones a great work
  // of the people keeps for itself, village.js: D-233)
  const freeFor = (b, k) => (k === 'stone' && G.Village.stoneFor ? G.Village.stoneFor(b) : G.Fac.free(b.set, k));
  function buildTask(v) {
    const S = G.S; let best = null, bd = 1e9;
    // (a house a family paid for keeps the turn it had beside the town's great work — L-313, D-117: two hundred against four
    // hundred —, however far the great work's turn reaches: what the great work that keeps the stone is brought nearer for
    // this builder today, past its four hundred, the paid house is brought nearer too. Without it a rich house paid for stood
    // at 13% in three years beside a palace 34 tiles off; with the whole of the great work's turn, the great work never got a
    // stone while any family's house was going up — D-174)
    const town = S.settlements.get(v.set); const gw = town && town.vez && town.gw ? S.buildings.get(town.gw) : null;
    const ahead = gw && G.Village.workPri ? Math.min(0, G.Village.workPri(gw, v) + G.Village.GREAT_PRI) : 0;
    for (const b of S.buildings.values()) {
      if (b.built || b.set !== v.set || b.type === 'ruin') continue;
      // (a hut a family raises with its own hands is the family's to raise, never the people's builders': its grown ones come
      // to it by their own door — G.Casa.handsTask, act-casa.js, D-222)
      if (b.encomenda && b.encomenda.maos) continue;
      if (b.unreach) { if (b.unreach >= 6) { abandonSite(b); continue; } if (S.clock - b.unreachT < 30) continue; }
      const st = G.Fac.stockOfSet(b.set);
      let needMat = false; for (const k in b.need) if (b.need[k] - coming(b, k) > 0 && freeFor(b, k) >= 1) { needMat = true; break; }
      const work = canWork(b);
      const carryFits = Vg.plainLoad(v) && b.need[v.carry.k] > 0;
      if (!needMat && !work && !carryFits) continue;
      let builders = 0; for (const o of S.villagers.values()) if (o.task && o.task.type === 'build' && o.task.id === b.id) builders++;
      const [cx, cy] = G.Village.center(b);
      // (a family's house paid for — its materials paid at the town's prices, act-casa.js — has its turn before the city's
      // own works: the stone of the store went to a palace, and the house stood at 92% for years, L-313)
      const d = G.dist2(v.x, v.y, cx, cy) + builders * 40 + (b.type === 'campfire' ? -500 : 0) + (b.type === 'hut' || b.type === 'house' ? -30 : 0) + (b.type === 'doca' ? -40 : 0) + (b.encomenda ? -200 + ahead : 0) + (G.Village.workPri ? G.Village.workPri(b, v) : 0); // (a great work's turn, with the town fed and housed: D-120)
      if (d < bd) { bd = d; best = b; }
    }
    if (!best) return null;
    return setTask(v, { type: 'build', id: best.id, pri: 1, st: 0 });
  }
  // the progress the materials allow: all of it with every material in — a hair left by the sum of the loads (three of 3.3
  // for 10 leave 4e-16) is nothing missing, or the ratio would stop the last stroke at 0.9999999999999999
  function allowedProgress(b) {
    const tot = G.Village.totalCost(G.Escala.billOf(b)); // (its step's bill, D-106)
    if (!tot) return 1;
    let left = 0; for (const k in b.need) left += b.need[k];
    return left < 1e-9 ? 1 : 1 - left / tot;
  }
  Vg.allowedProgress = allowedProgress;
  // work left on a site: with every material in, until it stands — the very opposite of runBuild's "progress >= 1" —;
  // short of materials, what they allow, within a thousandth. (L-164: a work its builder left in the last thousandth, or
  // whose strokes add up to 0.9999999999999999 — six sixths, a fire of work 3 in the skip —, was no one's work any more)
  function canWork(b) { const al = allowedProgress(b); return al >= 1 ? b.progress < 1 : b.progress < al - 0.001; }
  Vg.canWork = canWork;
  function deliverTask(v) { return setTask(v, { type: 'deliver', pri: 1 }); }
  // (the stone a builder of the gang of a great work breaks goes straight to a work that waits for it — the builders' own choice,
  // the great work first on its days —, never round by the store: D-174. Anyone else's, to the store, as it always went)
  function haulStone(v) {
    if (v.role === 'construtor' && v.carry && Vg.plainLoad(v) && (G.Village.keeps(G.S.settlements.get(v.set)) > 0 || G.Village.cashWork(v.set))) { const t = buildTask(v); if (t) return t; }
    return deliverTask(v);
  }
  // (the stone the mine of the awaited money still lacks and the store has none of — village.js, V.cashWork: four at the most, and one trip
  // brings the four; or the roof it is made under —: one builder of its town at a time breaks it before he lays or paves anything. The idle
  // ones pave, the streets are never finished, and the silver mine of a Hedeby stood five years for its four, with four builders and
  // forty-nine rocks about it: L-2415c)
  function cashStone(v) {
    const b = G.Village.cashWork(v.set); if (!b || !((b.need.stone || 0) - coming(b, 'stone') - freeFor(b, 'stone') > 1e-6)) return null;
    for (const o of G.S.villagers.values()) if (o !== v && o.set === v.set && o.role === 'construtor' && ((o.task && (o.task.type === 'mine' || o.task.type === 'quarry')) || (o.carry && o.carry.k === 'stone'))) return null;
    return mineTask(v);
  }
  function exploreTask(v) {
    const S = G.S; const set = S.settlements.get(v.set);
    const cx = set ? set.cx : v.x, cy = set ? set.cy : v.y;
    for (let k = 0; k < 10; k++) {
      const a = G.R() * 6.28, d = G.rr(10, 24);
      const x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d;
      if (!W.inb(x, y)) continue;
      const i = W.idx(x, y); if (!W.walkable(i) || S.type[i] === T.RIVER) continue;
      const t = setTask(v, { type: 'explore', pri: 0.4, tx: x, ty: y });
      if (Vg.goto(v, x, y, false)) return t;
    }
    return null;
  }

  function leisureTask(v) {
    const S = G.S; const r = G.R();
    let t = null;
    // a nest on a roof or in a tree: people stop and look
    if (G.Nests && G.R() < 0.1) { t = G.Nests.watchTask(v, H); if (t) { t.leisure = true; return t; } }
    // city life: the market, the plaza, the baths, the theatre
    if (G.Eco && G.R() < 0.3) { t = G.Eco.shopTask(v, H); if (t) { t.leisure = true; return t; } }
    if (G.City && G.R() < 0.4) { t = G.City.leisureTask(v, H); if (t) { t.leisure = true; return t; } }
    if (r < 0.3) { const o = socialTarget(v); if (o) t = setTask(v, { type: 'social', id: o.id, pri: 0.3 }); }
    else if (r < 0.5 && (v.devotion > 15 || S.awareness)) t = setTask(v, { type: 'pray', pri: 0.4 });
    else if (r < 0.65) { const o = relativeTarget(v); if (o) t = setTask(v, { type: 'visit', id: o.id, pri: 0.3 }); }
    else if (r < 0.85) t = setTask(v, { type: 'rest', pri: 0.2 });
    if (!t) { wander(v, 5); t = v.task; }
    if (t) t.leisure = true;
    return t;
  }
  let preyN = 0, preyT = -1;
  G.worldHooks.push(() => { preyN = 0; preyT = -1; }); // (a new world, or a save loaded: it starts over)
  function preyCount() { const S = G.S; if (preyT !== S.clock) { preyT = S.clock; preyN = 0; for (const a of S.animals.values()) if (!a.dead && G.Animals.huntable(a)) preyN++; } return preyN; }
  // a plain load of the people on the ground — set down with no store within reach (L-169, L-406), or left there by an
  // operation that ended —: whoever goes to work with empty hands, reaching it and a store of his town, picks it up first
  // and takes it to the store as any load; the nearest within a work's walk, then the first set down — no chance drawn —, and
  // not one another is on his way to. Only what has no operation: the porters' crates ('pegarChao') and the workshops' input
  // ('chao') are their operations' to pick up. Nothing picked it up before: it lay there for ever, L-408
  const PICK_R = 30; Vg.PICK_R = PICK_R;
  const picking = (gid, v) => { for (const o of G.S.villagers.values()) if (o !== v && o.task && o.task.type === 'apanhar' && o.task.g === gid) return true; return false; };
  Vg.groundLoad = o => !!(o && !o.op && o.k !== 'water' && o.fac && o.n > 1e-6);
  function pickupTask(v) {
    const L = G.S.loose; if (!L || !L.length || (v.carry && v.carry.n > 1e-6)) return null;
    const fid = G.Fac.idOfV(v); let best = null, bd = PICK_R * PICK_R;
    for (const o of L) {
      if (!Vg.groundLoad(o) || o.fac !== fid) continue;
      // (not the one whose way this person has just failed to find — the map of regions says it is reached, the search of a
      // short way round a flooded store spent its budget —: in the cidade-cortada's c6 one chose it again at every look, and
      // did nothing else, 74 times in 13 s)
      if (v._pfI === W.idx(o.x, o.y) * 2 + 1 && G.S.clock - v._pfT < 12) continue;
      const d = G.dist2(v.x, v.y, o.x, o.y); if (d >= bd || !W.reaches(v, o.x, o.y) || picking(o.id, v)) continue;
      best = o; bd = d;
    }
    if (!best) return null;
    const st = G.Village.nearestDropoff(v.x, v.y, v.set, v); if (!st || !W.reaches(v, ...G.Village.frontTile(st))) return null;
    return setTask(v, { type: 'apanhar', g: best.id, pri: 1, st: 0 });
  }
  function workTask(v) {
    const S = G.S; const fac = G.Fac.ofV(v); if (!fac) return null;
    const st = fac.stock; const capS = G.Village.cap(fac.id);
    // (a crate of an operation, a purchase on its way home: it goes where it belongs, never into the common store — and
    // with the way there cut, as its rule says: G.Act.holdCarry)
    if (v.carry && v.carry.k !== 'water' && (v.carry.op || v.carry.to) && G.Act) { const t = G.Act.resumeCarry(v, H) || G.Act.holdCarry(v, H); if (t) return t; }
    // (a family raising its own hut with its hands works on it before the trade of the day — a load in the hands to its
    // place first: act-casa.js, D-222)
    if (!v.captive && G.Casa && G.Casa.handsTask) { const t = G.Casa.handsTask(v); if (t) return t; }
    if (v.carry && v.carry.k !== 'water') {
      if (v.role === 'construtor') { const t = buildTask(v); if (t) return t; }
      return deliverTask(v);
    }
    // (a plain load of the people on the ground first, L-408)
    if (!v.captive) { const t = pickupTask(v); if (t) return t; }
    const tg = fac.targets || { food: 60, wood: 60, stone: 30 };
    const need = k => st[k] < Math.min(capS - 1, tg[k]);
    let t = null;
    if (v.captive) {
      // forced labour: whatever the masters need most
      t = (G.Estates && G.R() < 0.45 && G.Estates.captiveTask(v, H)) || (G.R() < 0.35 && buildTask(v)) || (need('stone') && mineTask(v)) || (need('wood') && chopTask(v)) || farmTask(v) || (need('food') && gatherTask(v)) || chopTask(v);
      return t || setTask(v, { type: 'rest', pri: 0.2 });
    }
    if (G.Eco && (G.Eco.isJobRole(v.role) || (v.role === 'mineiro' && v.job))) {
      t = G.Eco.jobTask(v, H) || (need('food') && (farmTask(v) || gatherTask(v))) || (need('wood') && chopTask(v));
      return t || leisureTask(v);
    }
    switch (v.role) {
      case 'guerreiro': {
        const r = G.R();
        const hungry = st.food < G.Fac.pop(fac.id) * 1.5;
        // soldiers in peacetime: drill, then a shift on the walls, the towers and the gates
        t = (need('food') && r < (hungry ? 0.8 : 0.2) && ((preyCount() > 6 && huntTask(v)) || gatherTask(v) || fishTask(v))) || (r < 0.35 ? setTask(v, { type: 'drill', pri: 1 }) : (G.Eco && G.Eco.guardTask(v, H)) || setTask(v, { type: 'patrol', pri: 1 }));
        break;
      }
      case 'lenhador': t = (need('wood') && (chopTask(v) || driftTask(v))) || (need('food') && gatherTask(v)); break;
      case 'coletor': t = need('food') ? ((G.R() < 0.5 && shellTask(v)) || gatherTask(v) || (G.R() < 0.7 ? fishTask(v) : (preyCount() > 8 && huntTask(v, 14))) || fishTask(v)) : (need('wood') && chopTask(v)); break;
      case 'agricultor': t = farmTask(v) || (need('food') && gatherTask(v)); break;
      // (a builder with nothing to lay: of the gang of a great work that keeps its stone — the town's, or its people's:
      // G.Village.quarries —, half of them, by the day, break stone before any street; the others pave, and with no street to
      // pave any builder breaks the stone his town's works wait for before he fells wood for the store. The streets are never finished, and the great work stood for
      // decades; but a street is a third faster under every foot, and with every idle builder at the quarry two worlds from
      // scratch had a fifth fewer people at the year 50: only the great work takes hands from the streets. D-174)
      case 'construtor': {
        t = cashStone(v) || buildTask(v); if (t) break;
        const gang = G.hash(v.id * 13 + G.S.day) < 0.5 && G.Village.quarries(G.S.settlements.get(v.set));
        t = (gang && mineTask(v)) || (G.City && G.City.paveTask(v, H)) || (worksWaitStone(v.set) && mineTask(v)) || (need('wood') && chopTask(v)) || (need('stone') && mineTask(v)); break;
      }
      case 'mineiro': t = (need('stone') && mineTask(v)) || (need('wood') && chopTask(v)); break;
      case 'cacador': t = ((need('food') || G.R() < 0.2) && preyCount() > 6 && huntTask(v)) || setTask(v, { type: 'patrol', pri: 1 }); break;
      case 'sacerdote': t = setTask(v, { type: 'pray', pri: 1, priest: true }); break;
      case 'anciao': t = G.R() < 0.35 && need('food') ? (shellTask(v) || gatherTask(v)) : setTask(v, { type: 'rest', pri: 0.5, stories: true }); break;
      default: t = (G.R() < 0.3 && shellTask(v)) || gatherTask(v) || chopTask(v);
    }
    return t || leisureTask(v);
  }

  // ------------------------------ task runner ------------------------------
  // (an errand that ends of itself — its own run says so —: one inside walks out to the door, D-765)
  function end(v) { Vg.endTask(v); v.think = Math.min(v.think, 0.2); }
  function runTask(v, dt) {
    const S = G.S; const t = v.task;
    t.age += dt;
    if (t.age > 70 && !LONG[t.type]) return end(v);
    v.actT += dt;
    switch (t.type) {
      case 'idle': v.act = ''; t.wait = (t.wait || 1.5) - dt; if (t.wait <= 0) end(v); break;
      case 'wander':
        if (move(v, dt, 0.8)) { v.act = ''; t.wait = (t.wait || 1) - dt; if (t.wait <= 0) end(v); }
        break;
      case 'deliver': {
        if (!v.carry) return end(v);
        if (t.st === 0 && (v.carry.op || v.carry.to) && G.Act) { if (G.Act.resumeCarry(v, H) || G.Act.holdCarry(v, H)) return; if (!v.carry) return end(v); }
        if (t.st === 0) {
          const d = G.Village.nearestDropoff(v.x, v.y, v.set, v);
          // (no store of the people anywhere — a town whose only fire fell, one just founded —, or none within reach by the
          // map of regions — the town cut from all its stores by the water, a wall or the god —: a plain load is set down
          // where one stands, for a hand later — water is poured out —, and the hands are free for the work that brings a
          // store back — L-169. With the stores out of reach, a builder with wood in the hands never built the fire of the
          // streets: the work sent him to deliver first, and the delivery had nowhere to go, L-406. Plain is a load of no
          // operation and no destination: the id of the thing it was on the ground, which a load taken up from it keeps (cid),
          // does not bind it — Óstia's three builders, with what they had taken up from the ground (L-408) in the hands, never
          // set it down when the god pulled the fire down, and nobody raised it again, L-433)
          if (!d || !W.reaches(v, ...G.Village.frontTile(d))) { const c = v.carry; if (c && c.n > 0 && !c.op && !c.to) { if (c.k === 'water') G.Depot.use('v:' + v.id, 'water', c.n, { code: 'agua', by: v.id, mine: true }); else G.Depot.drop('v:' + v.id, c.k, c.n, v.x, v.y, { code: 'pousou', by: v.id, fac: G.Fac.idOfV(v) }); } return end(v); }
          t.drop = d.id; const [fx, fy] = G.Village.frontTile(d);
          // (the store out of reach: not asked again at once — a child would ask at each look, L-186 —, as the meal does)
          if (!Vg.goto(v, fx, fy, true)) { v._noStore = S.clock + 12; return end(v); }
          t.st = 1;
        } else if (move(v, dt)) { deliverPlain(v, G.Fac.idOfV(v)); end(v); }
        break;
      }
      case 'apanhar': {
        // (the plain load on the ground: to it, and up into the hands by the depot — 'apanhou' —; the next look takes it to
        // the store as any load. Gone, or taken by an operation, or the hands full meanwhile: the errand is over — L-408)
        const o = (S.loose || []).find(x => x.id === t.g);
        if (!Vg.groundLoad(o) || (v.carry && v.carry.n > 1e-6)) return end(v);
        if (t.st === 0) { if (!Vg.goto(v, o.x, o.y, true)) return end(v); t.st = 1; break; }
        if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; } break; }
        v.act = 'gather'; if (v.actT < 0.8) break;
        const n = Math.min(o.n, Math.floor(G.Depot.room('v:' + v.id, o.k) + 1e-9));
        if (n > 0) G.Depot.move('g:' + o.id, 'v:' + v.id, o.k, n, { code: 'apanhou', by: v.id });
        end(v); break;
      }
      case 'chop': {
        const tr = S.trees.get(t.id);
        if (!tr || (tr.stage !== 'fall' && !G.Nature.isChoppable(tr))) return end(v);
        if (t.st === 0) { if (!approach(v, tr.x, tr.y)) { noReach(tr, v); return end(v); } t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.act = 'chop'; v.actT = 0; } }
        else {
          G.faceTo(v, tr.x - v.x, tr.y - v.y);
          if (tr.stage === 'grow' || tr.stage === 'burnt') {
            v.act = 'chop';
            tr.chop += dt * workMul(v);
            if (v.actT > 0.55) { v.actT = 0; G.Audio && G.Audio.at(tr.x, tr.y, 'chop'); G.FX && G.FX.chips(tr.x, tr.y, '#c9a26b'); }
            if (tr.chop >= 3 * Math.max(0.5, tr.size)) G.Nature.fellTree(tr, v.face);
          } else if (tr.stage === 'fall') { v.act = ''; }
          else if (tr.stage === 'log') {
            // (the hands first: with another thing in them — a load taken up from the ground, an errand's — it goes to its place,
            // and the log waits for a hand; what a work brings in never takes the place of what the hands held — L-583)
            if (!Vg.handsFor(v, 'wood')) { tr.claim = 0; deliverTask(v); break; }
            const n = Math.min(room(v), tr.wood); tr.wood -= n;
            if (tr.wood <= 0) { tr.stage = 'stump'; tr.t = 0; tr.claim = 0; }
            Vg.fillHands(v, 'wood', n); emote(v, 'wood', 1.5);
            deliverTask(v);
          }
        }
        break;
      }
      case 'gather': case 'forage': {
        const b = S.bushes.get(t.id);
        if (!b || b.berries < 1) return end(v);
        if (t.st === 0) { if (!approach(v, b.x, b.y)) { noReach(b, v); return end(v); } t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; } }
        else {
          v.act = 'gather';
          if (v.actT > 2.2 / workMul(v)) {
            if (t.type === 'forage') {
              const n = Math.min(b.berries, 2); b.berries -= n; v.hunger = Math.max(0, v.hunger - 32 * n); emote(v, 'food', 1.5); end(v);
            } else {
              // (into the hands, on top of what they hold of the same; what they cannot take stays on the bush — L-186)
              const held = v.carry && v.carry.n > 1e-6 ? v.carry.n : 0;
              const n = Vg.fillHands(v, 'food', Math.min(Math.max(0, cap(v) - held), b.berries), { berries: 1 }); b.berries -= n; b.claim = 0;
              deliverTask(v);
            }
          }
        }
        break;
      }
      case 'mine': {
        const r = S.rocks.get(t.id);
        if (!r || r.stone < 1) return end(v);
        if (t.st === 0) { if (!approach(v, r.x, r.y)) { noReach(r, v); return end(v); } t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; t.w = 0; } }
        else {
          v.act = 'mine'; G.faceTo(v, r.x - v.x, r.y - v.y);
          t.w += dt * workMul(v);
          if (v.actT > 0.6) { v.actT = 0; G.Audio && G.Audio.at(r.x, r.y, 'mine'); G.FX && G.FX.chips(r.x, r.y, '#a9a9a9'); }
          if (t.w > 3.8) {
            if (!Vg.handsFor(v, 'stone')) { deliverTask(v); break; } // (the hands first: L-583)
            const n = Math.min(room(v), r.stone); r.stone -= n;
            if (r.stone <= 0) G.Nature.removeRock(r);
            Vg.fillHands(v, 'stone', n); haulStone(v);
          }
        }
        break;
      }
      case 'baleia': {
        // cutting up the whale on the beach, and carrying the meat home
        const c = G.Sea && G.Sea.whaleAt(); if (!c || c.meat <= 0) return end(v);
        if (t.st === 0) { if (!Vg.goto(v, t.x, t.y, false) && !Vg.goto(v, t.x, t.y, true)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; t.w = 0; v.actT = 0; } }
        else {
          v.act = 'butcher'; G.faceTo(v, t.fx - v.x, t.fy - v.y); t.w += dt * workMul(v);
          if (v.actT > 0.8) { v.actT = 0; G.FX && G.FX.blood && G.FX.blood(t.fx, t.fy, 0.3); }
          if (t.w > 6) { if (!Vg.handsFor(v, 'food')) { deliverTask(v); break; } const n = G.Sea.cutWhale(v); if (n) { Vg.fillHands(v, 'food', Math.min(room(v), n), { meat: 'whale', extra: G.R() < 0.5 ? { oleo: 1 } : undefined }); emote(v, 'food', 1.2); deliverTask(v); } else end(v); }
        }
        break;
      }
      case 'olhar': {
        // going to watch something happen (the little turtles running for the sea...)
        if (G.S.clock > t.until) return end(v);
        if (t.st === 0) { if (!Vg.goto(v, t.x, t.y, false)) { if (!Vg.goto(v, t.x, t.y, true)) return end(v); } t.st = 1; }
        else if (t.st === 1) { if (move(v, dt, 1.2)) { t.st = 2; v.actT = 0; if (t.ev) v._saw = t.ev; } }
        else { v.moving = false; v.act = v.age < 10 && Math.sin(G.S.clock * 2 + v.id) > 0.55 ? 'act' : ''; G.faceTo(v, t.fx - v.x, t.fy - v.y); if (G.R() < dt * 0.25) emote(v, 'happy', 1.2); }
        break;
      }
      case 'mariscar': case 'pocas': {
        const kid = t.type === 'pocas';
        if (t.st === 0) { if (!Vg.goto(v, t.x, t.y, false)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt, kid ? 1.15 : 1)) { t.st = 2; t.w = 0; t.k = 0; t.bx = v.x; t.by = v.y; v.actT = 0; } }
        else if (t.st === 2) {
          // out onto the wet sand, following the water down
          const sh = G.Sea.shift();
          if (sh < 0.14) { t.st = 3; if (t.k > 0.2 && !v._tide) { v._tide = 1; emote(v, 'fear', 1.6); G.Life && G.Life.bio(v, 'note', kid ? 'A maré subiu de repente na poça onde brincava e voltou correndo, molhado até o peito' : 'A maré voltou de repente enquanto catava mariscos e saiu da água correndo, com o cesto na cabeça'); } break; }
          const want = Math.min(sh - 0.1, kid ? 0.32 : 0.36);
          t.k = Math.min(want, t.k + dt * 0.22); v.moving = t.k < want - 0.01;
          v.x = t.bx + t.wx * t.k; v.y = t.by + t.wy * t.k;
          if (!v.moving) {
            v.act = 'gather'; G.faceTo(v, t.wx, t.wy);
            t.w += dt * (kid ? 1 : workMul(v));
            if (v.actT > 1.6) { v.actT = 0; G.FX && G.FX.splash && G.FX.splash(v.x + t.wx * 0.15, v.y + t.wy * 0.15, 0.1); if (kid && G.R() < 0.35) emote(v, 'happy', 1); }
          }
          if (kid && t.w > 10) {
            if (!v._pool) { v._pool = 1; G.Life && G.Life.bio(v, 'note', t.rock ? ['Achou um polvinho numa poça entre as pedras da maré baixa', 'Pegou um caranguejo numa poça da maré baixa e saiu correndo com ele na mão', 'Achou uma estrela-do-mar numa poça da maré baixa'][Math.floor(G.R() * 3)] : 'Cavou a areia molhada da maré baixa atrás dos mariscos que esguicham água'); }
            t.st = 3;
          } else if (!kid && t.w > 9) { t.got = Math.min(cap(v), G.ri(2, 4)); t.st = 3; }
        } else {
          // back up the beach (in a hurry if the water is coming back)
          const hurry = G.Sea.shift() < 0.14;
          t.k = Math.max(0, t.k - dt * (hurry ? 0.75 : 0.35)); v.moving = t.k > 0;
          v.x = t.bx + t.wx * t.k; v.y = t.by + t.wy * t.k;
          if (t.k <= 0) {
            v.moving = false;
            if (t.got) {
              // (on top of what the hands hold of the same; with another thing in them, the catch goes back to the water — L-186)
              if (Vg.fillHands(v, 'food', t.got, { shell: 1 })) emote(v, 'food', 1.2);
              const f = G.Fac.ofV(v); if (f && !f.shell) { f.shell = 1; const set = S.settlements.get(v.set); G.Village.log(`Na maré baixa, ${v.name}, de ${set ? set.name : f.name}, descobriu que a areia molhada esconde mariscos: agora a praia também dá de comer.`, 'sea', v.x, v.y); }
              deliverTask(v);
            } else end(v);
          }
        }
        break;
      }
      case 'drift': {
        if (t.st === 0) { if (!Vg.goto(v, t.x, t.y, false)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; t.w = 0; } }
        else {
          v.act = 'gather'; G.faceTo(v, t.wx, t.wy);
          t.w += dt * workMul(v);
          if (t.w > 6) { if (Vg.handsFor(v, 'wood') && Vg.fillHands(v, 'wood', Math.min(room(v), G.ri(2, 4)))) emote(v, 'wood', 1.2); deliverTask(v); } // (the hands first: L-583)
        }
        break;
      }
      case 'quarry': {
        if (t.st === 0) { if (!Vg.goto(v, t.x + G.rr(-0.2, 0.2), t.y + G.rr(-0.2, 0.2), false)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; t.w = 0; } }
        else {
          v.act = 'mine';
          t.w += dt * workMul(v);
          if (v.actT > 0.6) { v.actT = 0; G.Audio && G.Audio.at(t.x, t.y, 'mine'); G.FX && G.FX.chips(t.x + 0.2, t.y + 0.2, '#b0aca4'); }
          if (t.w > 5) { if (Vg.handsFor(v, 'stone')) Vg.fillHands(v, 'stone', Math.min(room(v), 3)); haulStone(v); } // (the hands first: L-583)
        }
        break;
      }
      case 'fish': {
        if (t.st === 0) { if (!Vg.goto(v, t.x, t.y, false)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; t.dur = G.Pesca ? castT(v, t) : G.rr(5, 9) / workMul(v); } }
        else {
          v.act = 'fish'; G.faceTo(v, t.wx, t.wy);
          if (G.Pesca && !v.gear) v.gear = G.Pesca.gearOf(t.how || G.Pesca.how(G.Fac.idOfV(v)));
          if (v.actT > t.dur) {
            // (one cast through the fishing's door — the same as the god's body: that water's fish, out of its ground, into the
            // hands through the ledger; a water with no fish, ice or a storm ends it)
            const wx = t.x + t.wx * 0.8, wy = t.y + t.wy * 0.8;
            if (G.Pesca) {
              const r = G.Pesca.cast(v, wx, wy, { how: t.how });
              if (r.ok) { v.gear = null; emote(v, 'fish', 1.8); G.FX && G.FX.splash(wx, wy, 0.5); deliverTask(v); }
              else if (r.miss) { v.actT = 0; t.dur = castT(v, t); t.miss = (t.miss || 0) + 1; if (t.miss > 6) { v.gear = null; end(v); } }
              else { v.gear = null; end(v); }
            } else if (G.R() < 0.8 * Math.min(1.2, G.Civ.tV(v, 'fish'))) { const n = Math.min(cap(v), Math.round(G.ri(1, 3) * G.Civ.tV(v, 'fish'))); v.carry = G.Waters ? G.Waters.catchCarry(v, wx, wy, n) : { k: 'food', n, fish: 1 }; emote(v, 'fish', 1.8); G.FX && G.FX.splash(wx, wy, 0.5); deliverTask(v); }
            else { v.actT = 0; t.dur = G.rr(4, 7); }
          }
        }
        break;
      }
      case 'hunt': case 'fight': {
        const a = S.animals.get(t.id);
        if (!a || a.held) return end(v);
        if (a.dead) {
          if (t.type === 'fight') { emote(v, 'happy', 2); if (G.Riches && G.Riches.spoils(v, a, t)) return; return end(v); }
          // (the kill down, the hunter takes it up before the house's chores, as a porter finishes the trip with a crate: the
          // hunt's own 1 let the jar of water of the house — 1,05 — take a hunter of Hedeby from the capybara he had killed at the
          // water's edge, and the meat lay there with nobody's claim, L-813)
          if ((t.pri || 0) < 1.1) t.pri = 1.1;
          // collect the meat
          // (a beast that fell where feet don't go — an anaconda in the shallows, a goat under a ledge —: the hunter stands on
          // the ground beside it nearest to the body and takes it from there, at the reach that killed it; a body out of that
          // reach is left where it lies, and so is one the way to is cut. The fetch asked its way once and stood at the end of
          // it until the general limit of a task (70 s), above the hunger and the bed — a defender's kill is a 4 —: a woman of
          // Mênfis, starving with the barn full (hunger 100, her life at 40 and falling), stood beside an anaconda dead in
          // the water 0.93 from her, L-706)
          const dc = G.dist(v.x, v.y, a.x, a.y), wet = !W.walkableXY(a.x, a.y);
          if (dc > 0.8 && !(wet && t.carc && arrived(v) && dc <= HIT)) {
            if (!t.carc) { const p = wet ? edgeBy(v, a.x, a.y) : [a.x, a.y]; if (!p || !Vg.goto(v, p[0], p[1], false)) return end(v); t.carc = true; }
            else if (arrived(v)) return end(v);
            move(v, dt);
          }
          // (the meat and the hide only into free hands: what is in them — wood taken up from the ground, an errand's — goes to its
          // place first, and the carcass waits; the meat was written over the load, and four of wood went with no line in the
          // ledger, L-583)
          else if (v.carry && v.carry.n > 1e-6) { a.claim = 0; deliverTask(v); }
          else if (G.Riches && G.Riches.carcass(v, a, t, dt, H)) { /* skinned at the kill, then home with meat and hide */ }
          else { const take = Math.min(8, Math.max(1, a.meat)); v.carry = { k: 'food', n: Math.max(1, Math.round(take * G.Civ.tV(v, 'hunt'))), meat: a.kind }; a.meat -= take; if (a.meat <= 0.5) G.Animals.remove(a); else a.claim = 0; emote(v, 'food', 1.5); deliverTask(v); }
          break;
        }
        if (t.type === 'fight' && v.hp < 30) { fleeFrom(v, a.x, a.y, 7, 'wolf'); return; }
        const d = G.dist(v.x, v.y, a.x, a.y);
        if (t.age > (t.type === 'fight' ? 40 : 28) || d > 30) return end(v);
        t.rt -= dt;
        if (d > HIT) {
          if (t.rt <= 0 || arrived(v)) { t.rt = 0.7; if (!Vg.goto(v, a.x, a.y, false)) { if (t.age > 3) return end(v); } }
          move(v, dt, 1.25); v.act = '';
        } else {
          v.act = 'fight'; G.faceTo(v, a.x - v.x, a.y - v.y); v.path = null;
          t.cd = (t.cd || 0) - dt;
          if (t.cd <= 0) {
            t.cd = 0.9; v.actT = 0;
            const dmg = (v.role === 'cacador' ? 20 : 11) * (0.8 + v.courage * 0.4);
            if (G.R() < 0.75) G.Animals.damage(a, dmg, v);
            G.Audio && G.Audio.at(a.x, a.y, 'hit');
          }
        }
        break;
      }
      case 'patrol': {
        if (t.st === 0) {
          const set = S.settlements.get(v.set); if (!set) return end(v);
          const a = G.R() * 6.28, r = G.rr(4, 11);
          const p = W.randomNear(set.cx + Math.cos(a) * r, set.cy + Math.sin(a) * r, 2);
          if (!p || !Vg.goto(v, p[0], p[1], false)) return end(v);
          t.st = 1;
        } else if (move(v, dt, 0.75)) { t.n = (t.n || 0) + 1; t.st = 0; if (t.n > 3 || (!G.isNight() && t.torch)) end(v); }
        break;
      }
      case 'farm': {
        const b = S.buildings.get(t.id); if (!b || !b.built || b.type !== 'farm') return end(v);
        const c = b.crops[t.k]; if (!c) return end(v);
        if (t.harvest ? c.s !== 3 : c.s !== 0) { // crop changed: look for next
          if (v.carry && v.carry.n >= 5) return deliverTask(v);
          const nt = farmTask(v); if (!nt) { if (v.carry) deliverTask(v); else end(v); } return;
        }
        const [px, py] = G.Village.cropPos(b, t.k);
        if (t.st === 0) { if (!Vg.goto(v, px + G.rr(-0.15, 0.15), py + G.rr(-0.15, 0.15), false)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; } }
        else {
          v.act = t.harvest ? 'harvest' : 'plant';
          if (v.actT > 1.5 / workMul(v)) {
            // (the harvest goes on top of plain food, never over another thing or an errand's food: those go to their place first — L-583)
            if (t.harvest && !Vg.handsFor(v, 'food')) { c.c = 0; return deliverTask(v); }
            c.c = 0;
            if (t.harvest) {
              // Egyptian river floods, Aztec maize... each people farms differently
              let yf = (3 + (S.fert[W.idx(px, py)] > 0.7 ? 1 : 0)) * G.Civ.tV(v, 'farm');
              if (G.Civ.tV(v, 'riverFarm') > 1 && G.Civ.nearRiver(px, py, 5)) yf *= G.Civ.tV(v, 'riverFarm');
              if (b.aqua) yf *= 1.2;
              const y = Math.floor(yf) + (G.R() < yf % 1 ? 1 : 0);
              c.s = 0; c.g = 0;
              if (v.carry && v.carry.k === 'food') v.carry.n += y; else v.carry = { k: 'food', n: y, grain: 1 };
              if (G.Origem && y > 0) G.Origem.came('v:' + v.id, 'food', y, G.Estates ? (G.Estates.grainOf(b), b.grain) : null, 'colheita'); // (the grain of this field, in the load's parts: 20h)
              G.FX && G.FX.chips(px, py, '#e8c24a');
              if (G.Urban) G.Urban.note(px, py, 'campo', 1); // (the life of the quarter: a harvest)
            } else { c.s = 1; c.g = 0.02; G.FX && G.FX.chips(px, py, '#7a5a36'); }
            if (v.carry && v.carry.n >= 6) return deliverTask(v);
            const nt = farmTask(v); if (!nt) { if (v.carry) deliverTask(v); else end(v); }
          }
        }
        break;
      }
      case 'build': runBuild(v, t, dt); break;
      case 'eat': {
        if (t.st === 0) {
          // (no store at all — gone since the choice —: a while of looking elsewhere for food, as when the store is out of reach)
          const d = G.Village.nearestDropoff(v.x, v.y, v.set, v); if (!d) { v._noStore = S.clock + 12; return end(v); }
          const alt = G.Village.dropoffs(v.set).filter(o => o !== d).sort((p, q) => G.dist2(p.x, p.y, v.x, v.y) - G.dist2(q.x, q.y, v.x, v.y)).slice(0, 3);
          const n0 = v._pfN || 0; let ok = false; for (const b of [d].concat(alt)) { const [fx, fy] = G.Village.frontTile(b); if (Vg.goto(v, fx, fy, true, b === d ? 8000 : 0)) { ok = true; break; } }
          if (!ok) { v._pfN = n0 + 1; v._noStore = S.clock + 12; unstick(v); return end(v); } t.st = 1;
        } else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; } }
        else {
          v.act = 'eat';
          if (v.actT > 1.6) {
            const units = v.hunger > 80 ? 2 : 1;
            const stk = (G.Army && G.Army.larder(v)) || G.Fac.stockV(v);
            const got = Math.min(units, Math.floor(stk.food));
            if (got <= 0) { emote(v, 'food', 2); const nt = eatTask(v); if (!nt) end(v); return; }
            stk.food -= got; v.hunger = Math.max(0, v.hunger - 58 * got);
            end(v);
          }
        }
        break;
      }
      case 'sleep': runSleep(v, t, dt); break;
      case 'flee':
        v.act = 'run';
        if (move(v, dt, 1.75)) { t.wait = (t.wait === undefined ? G.rr(0.8, 2) : t.wait) - dt; v.act = ''; if (t.wait <= 0) end(v); }
        break;
      case 'fire': runFire(v, t, dt); break;
      case 'social': case 'court': case 'visit': {
        const o = S.villagers.get(t.id);
        if (!o || o.sleeping || o.inside || o.held || o.air) return end(v);
        if (t.st === 0) {
          if (G.dist(v.x, v.y, o.x, o.y) < 1.1) { t.st = 2; v.actT = 0; }
          else { t.rt = (t.rt || 0) - dt; if (t.rt <= 0 || arrived(v)) { t.rt = 1.2; if (!Vg.goto(v, o.x, o.y, false)) return end(v); } move(v, dt); }
          if (t.age > 25) return end(v);
        } else {
          if (t.st === 2) {
            t.st = 3;
            // (the one spoken to stops a moment to talk — from the day's work too, for a courtship —, never from the leg of an
            // operation under way nor from a load that has somewhere to go (Vg.handsBusy, D-094): a courtship took Ivar, a
            // builder of Hedeby, on his walk to the store for the stone of a work, and its load never came, L-508)
            if ((!o.task || o.task.pri <= (t.type === 'court' ? 1 : 0.9)) && !Vg.handsBusy(o)) setTask(o, { type: 'talk', id: v.id, pri: 0.9, wait: 4, kind: 'talk', court: t.type === 'court' });
          }
          v.act = 'talk'; G.faceTo(v, o.x - v.x, o.y - v.y);
          if (v.actT > 0.9 && (!v.emo || v.emo.t < 0.2)) emote(v, t.type === 'court' ? 'heart' : t.type === 'visit' ? 'heart' : 'chat', 1.2);
          if (v.actT > (t.type === 'visit' ? 2.5 : 4)) {
            // (what the two lived ends here, and stays in what each feels — G.Lacos.ato; the courtship asks the yes of both, 22b D-573)
            if (t.type !== 'court') G.Lacos.ato(v, o, t.type === 'visit' ? 'visita' : 'conversa');
            if (t.type === 'court') {
              v.courtCD = G.rr(20, 50);
              if (!o.partner && !v.partner && G.Lacos.corte(v, o) === 'sim') {
                Vg.pair(v, o, 'corte');
                S.stats.couples++;
                if (G.Life) { G.Life.bio(v, 'couple', o.id); G.Life.bio(o, 'couple', v.id); }
                G.FX && G.FX.hearts((v.x + o.x) / 2, (v.y + o.y) / 2);
                const [a, b] = v.g === 'f' ? [v, o] : [o, v];
                if (S.villagers.size < 35) G.Village.log(`${a.name} e ${b.name} formaram um casal.`, 'heart', v.x, v.y); else if (G.UI.selected === v || G.UI.selected === o) G.UI.notice(`${a.name} e ${b.name} formaram um casal.`, 'heart');
                if (!S.milestones.firstCouple) S.milestones.firstCouple = S.day;
              }
            } else if (v.age >= 62 && o.age < 16) { o.devotion += 1; }
            end(v);
          }
        }
        break;
      }
      case 'talk': {
        const o = S.villagers.get(t.id);
        if (!o) return end(v);
        // (a talk, or the body's hug or dance answered: arms round it, dancing with it)
        v.act = t.hug ? 'hug' : t.dance ? 'dance' : 'talk'; v.path = null; G.faceTo(v, o.x - v.x, o.y - v.y);
        if (v.actT > 1.4 && (!v.emo || v.emo.t < 0.2)) emote(v, t.court || t.hug ? 'heart' : t.dance ? 'happy' : 'chat', 1.2);
        // (dancing with someone who has stopped dancing: a last turn, and back to one's life)
        if (t.dance && o.act !== 'dance' && v.actT > 0.4) t.wait = Math.min(t.wait, 0.3);
        t.wait -= dt; if (t.wait <= 0) end(v);
        break;
      }
      case 'pray': {
        if (t.st === 0) {
          let target = null, bd = 1e9;
          for (const b of S.buildings.values()) if (b.built && (b.type === 'temple' || b.type === 'monument') && b.set === v.set) { const d = G.dist2(v.x, v.y, b.x, b.y); if (d < bd) { bd = d; target = b; } }
          if (!target) { const set = S.settlements.get(v.set); target = set && S.buildings.get(set.campfire); }
          if (!target) return end(v);
          t.b = target.id; const [fx, fy] = G.Village.frontTile(target);
          // (inside the temple, at a place of its plan — the mats, the benches, the altar for the priest —, while there is one
          // free: in by the door, before the image; L-224)
          if (G.Lar && G.Lar.prayIn(v, target, t.priest) && Vg.gotoDoor(v, target)) { t.inT = target.id; t.st = 1; break; }
          // the faithful kneel in rows before the temple; the priest leads from the front
          const row = (target.type === 'temple' || target.type === 'monument') && G.Life && G.Life.rowSpot(target, v, 4, 0.62, t.priest ? 0.2 : 0.95);
          if (row) { t.row = target.id; if (!Vg.goto(v, row[0], row[1], false)) { G.Life.rowRelease(v); t.row = 0; if (!Vg.goto(v, fx + G.rr(-0.4, 0.4), fy + G.rr(-0.4, 0.4), true)) return end(v); } }
          else if (!Vg.goto(v, fx + G.rr(-0.4, 0.4), fy + G.rr(-0.4, 0.4), true)) return end(v);
          t.st = 1;
        } else if (t.st === 1) {
          // (in by the door, to a place of prayer kept for one, and the walk to it before kneeling: D-762, D-765)
          if (move(v, dt)) { t.st = 2; v.actT = 0; const b = t.inT && S.buildings.get(t.inT); if (b && b.built && atDoor(v, b, IN_R)) { if (G.Interiors && G.Interiors.hold) G.Interiors.hold(v, b, t.priest ? ['oficiar', 'rezar', 'sentar'] : ['rezar', 'sentar']); Vg.enter(v, b, t); } else t.inT = 0; if (G.Urban) G.Urban.note(v.x, v.y, 'fe', 1); }
        } // (away from the door: the prayer where one is)
        else if (Vg.entering(v)) { v.act = ''; v.actT = 0; }
        else {
          v.act = 'pray';
          const b = S.buildings.get(t.b);
          if (b) G.faceTo(v, b.x - v.x, b.y - v.y);
          if (G.VR() < dt * 1.5) G.FX && G.FX.prayer(v.x, v.y);
          const dur = t.priest ? 12 : 5;
          if (v.actT > dur) {
            const temple = b && (b.type === 'temple' || b.type === 'monument');
            const gain = (t.priest ? 3 : 0.8) * (temple ? 1 : 0.4) * (0.5 + v.devotion / 60);
            S.faith = Math.min(999, S.faith + gain);
            v.devotion = Math.min(100, v.devotion + (temple ? 1.2 : 0.6));
            G.FX && G.FX.faithText(v.x, v.y, gain);
            end(v);
          }
        }
        break;
      }
      case 'explore':
        if (move(v, dt)) {
          v.act = 'look'; if (!t.looked) { t.looked = true; v.actT = 0; emote(v, 'question', 2); }
          if (v.actT > 2.2) { G.Events && G.Events.onExplore(v); end(v); }
        }
        break;
      case 'rest': {
        if (t.st === 0) {
          const set = S.settlements.get(v.set); const cf = set && S.buildings.get(set.campfire);
          if (!cf) return end(v);
          // (in a town of quarters, who lives far from the fire of the square rests at the door of home — a seat in one's own
          // street, the neighbours passing: the free time is the quarter's, not only the centre's, Bairros Vivos, D-157 —; the
          // fire stays the rest of who lives by it, and of every village)
          const hm = Vg.restAtDoor(v, set, cf);
          if (hm) {
            const dr = Vg.door(hm); const p = W.randomNear(dr[0], dr[1], 1.2) || dr;
            if (!W.walkableXY(p[0], p[1]) || !Vg.goto(v, p[0], p[1], false)) return end(v);
            // (facing the street: away from the house)
            t.st = 1; t.door = hm.id; t.cx = 2 * p[0] - (hm.x + 0.5); t.cy = 2 * p[1] - (hm.y + 0.5);
            break;
          }
          const a = G.R() * 6.28; const tx = cf.x + 0.5 + Math.cos(a) * 1.25, ty = cf.y + 0.5 + Math.sin(a) * 1.25;
          if (!W.walkableXY(tx, ty) || !Vg.goto(v, tx, ty, false)) return end(v);
          t.st = 1; t.cx = cf.x + 0.5; t.cy = cf.y + 0.5;
        } else if (t.st === 1) { if (move(v, dt)) { t.st = 2; v.actT = 0; } }
        else {
          v.act = 'sit'; G.faceTo(v, t.cx - v.x, t.cy - v.y);
          if (G.R() < dt * 0.25) emote(v, t.stories ? 'chat' : 'happy', 1.5);
          if (v.actT > (t.stories ? 14 : 8)) end(v);
        }
        break;
      }
      case 'play': {
        if (t.st === 0) {
          const home = S.buildings.get(v.home); const set = S.settlements.get(v.set);
          // (in the afternoon, the children of the streets about a plaza play at it, on the days their lot says: D-226)
          const pz = G.Praca && G.Praca.playAt ? G.Praca.playAt(v) : null;
          const bx = pz ? pz[0] : home ? home.x + 0.5 : set ? set.cx : v.x, by = pz ? pz[1] : home ? home.y + 0.5 : set ? set.cy : v.y;
          // chase another child sometimes
          if (G.R() < 0.4) {
            let other = null; for (const o of S.villagers.values()) if (o !== v && o.age >= 3 && o.age < 13 && o.set === v.set && !o.inside && !o.sleeping && G.dist2(o.x, o.y, v.x, v.y) < 64) { other = o; break; }
            if (other) { t.chase = other.id; t.st = 2; t.rt = 0; break; }
          }
          const p = W.randomNear(bx, by, pz ? 1.5 : 4.5); if (!p || !Vg.goto(v, p[0], p[1], false)) return end(v);
          t.st = 1;
        } else if (t.st === 1) { if (move(v, dt, 1.15)) { t.n = (t.n || 0) + 1; t.st = 0; if (t.n > 2) end(v); } }
        else {
          const o = S.villagers.get(t.chase); if (!o || t.age > 10) return end(v);
          t.rt -= dt; if (t.rt <= 0) { t.rt = 0.8; Vg.goto(v, o.x, o.y, false); }
          move(v, dt, 1.3);
          if (G.R() < dt * 0.4) emote(v, 'happy', 1);
        }
        break;
      }
      case 'follow': {
        const m = S.villagers.get(t.id);
        if (!m || m.inside || m.sleeping || m.aboard || m.ug || m.held || m.air || t.age > 20) return end(v);
        if (G.dist(v.x, v.y, m.x, m.y) > 1.8) { t.rt = (t.rt || 0) - dt; if (t.rt <= 0 || arrived(v)) { t.rt = 1; const a = G.R() * 6.28; if (!Vg.goto(v, m.x + Math.cos(a) * 0.7, m.y + Math.sin(a) * 0.7, false)) return end(v); } move(v, dt, 1.1); }
        else v.act = '';
        break;
      }
      case 'migrate': {
        const set = S.settlements.get(v.set); if (!set) return end(v);
        if (t.st === 0) {
          if (!Vg.goto(v, set.cx + G.rr(-1.5, 1.5), set.cy + G.rr(-1.5, 1.5), true, N * N)) {
            // no way there: settle with the nearest village of the same people instead
            let best = null, bd = 1e9;
            for (const o of S.settlements.values()) if (o.fac === set.fac && o !== set && W.reachesTown(v, o)) { const d = G.dist2(v.x, v.y, o.cx, o.cy); if (d < bd) { bd = d; best = o; } }
            if (!best && !W.reachesTown(v, set)) for (const o of S.settlements.values()) if (o !== set && W.reachesTown(v, o)) { const d = G.dist2(v.x, v.y, o.cx, o.cy); if (d < bd) { bd = d; best = o; } }
            if (best && !v.captive) { v.set = best.id; v.home = 0; }
            t.st = 9; return end(v);
          }
          t.st = 1;
        }
        else if (move(v, dt)) end(v);
        break;
      }
      case 'acasa': { // (home on foot, to one's own door — or to the middle of one's town, with no house —: Vg.paraCasa)
        const h = S.buildings.get(v.home), set = S.settlements.get(v.set);
        if (t.st === 0) { if (!(G.Village.livable(h) && Vg.gotoDoor(v, h)) && !(set && Vg.goto(v, set.cx + G.rr(-1, 1), set.cy + G.rr(-1, 1), true, N * N))) return end(v); t.st = 1; }
        else if (move(v, dt)) end(v);
        break;
      }
      case 'shelter': {
        const h = S.buildings.get(v.home);
        if (!G.Village.livable(h)) return end(v); // (a house standing or under the works: L-371)
        if (t.st === 0 && v.inside === h.id) { t.st = 2; break; } // (already at home)
        if (t.st === 0) { if (!Vg.gotoDoor(v, h)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt, 1.25)) { if (atDoor(v, h, IN_R)) { t.st = 2; Vg.enter(v, h, t); } else if ((t.re = (t.re || 0) + 1) <= 2) t.st = 0; else return end(v); } }
        else if (S.weather.storm <= 0 || S.weather.rain < 0.2 || t.age > 45) end(v);
        break;
      }
      case 'funeral': {
        const b = S.buildings.get(t.id); if (!b || b.type !== 'cemetery') return end(v);
        if (t.st === 0) { const [fx, fy] = G.Village.frontTile(b); if (!Vg.goto(v, fx + G.rr(-0.6, 0.6), fy + G.rr(-0.6, 0.6), true)) return end(v); t.st = 1; }
        else if (t.st === 1) { if (move(v, dt, 0.8)) { t.st = 2; v.actT = 0; } if (t.age > 40) return end(v); }
        else {
          v.act = 'mourn'; G.faceTo(v, b.x - v.x, b.y - v.y);
          if (!v.emo || v.emo.t < 0.2) emote(v, 'sad', 2);
          if (v.actT > 7) end(v);
        }
        break;
      }
      case 'celebrate': {
        const set = S.settlements.get(v.set); const cf = set && S.buildings.get(set.campfire);
        if (!cf) return end(v);
        if (t.st === 0) {
          const a = G.R() * 6.28, r = G.rr(1.3, 2.6);
          const tx = cf.x + 0.5 + Math.cos(a) * r, ty = cf.y + 0.5 + Math.sin(a) * r;
          if (!W.walkableXY(tx, ty) || !Vg.goto(v, tx, ty, false)) return end(v);
          t.st = 1;
        } else if (t.st === 1) { if (move(v, dt, 1.1)) { t.st = 2; v.actT = 0; } if (t.age > 30) return end(v); }
        else {
          v.act = 'dance';
          if (G.R() < dt * 0.6) emote(v, G.R() < 0.5 ? 'happy' : 'heart', 1.4);
          if (G.VR() < dt * 0.8) G.FX && G.FX.sparkle(cf.x + 0.5 + G.vrr(-0.5, 0.5), cf.y + 0.5 + G.vrr(-0.5, 0.5));
          if (v.actT > 14) end(v);
        }
        break;
      }
      case 'swim': {
        v.act = 'swim';
        // (for the nearest land; when home is not reached from it — a pocket of sand the sea and the houses close in, where one
        // would stand with every way failing: L-306 —, a shore that reaches home a few strokes farther, if there is one)
        if (!t.to) {
          const n0 = W.nearestLand(v.x, v.y, 30) || W.nearestLand(v.x, v.y, 90); const home = G.S.settlements.get(v.set); let to = n0;
          if (n0 && home && !W.reachesTownXY(n0[0], n0[1], home)) { const d0 = Math.ceil(Math.max(Math.abs(n0[0] - v.x), Math.abs(n0[1] - v.y))); to = W.nearestLand(v.x, v.y, d0 + 6, (x, y) => W.reachesTownXY(x, y, home)) || n0; }
          t.to = to;
        }
        const tgt = t.to;
        if (!tgt) { Vg.damage(v, 999, 'drown', true); return; }
        const dx = tgt[0] - v.x, dy = tgt[1] - v.y; const d = Math.hypot(dx, dy);
        const sp = 0.7 * dt;
        if (d < sp + 0.05) { v.x = tgt[0]; v.y = tgt[1]; end(v); }
        else { v.x += dx / d * sp; v.y += dy / d * sp; G.faceTo(v, dx, dy); v.walkPh += sp * 6; }
        v.energy -= dt * 3;
        if (v.energy <= 0) Vg.damage(v, dt * 6, 'drown', true);
        if (G.VR() < dt * 2) G.FX && G.FX.splash(v.x, v.y, 0.25);
        break;
      }
      case 'saga': if (G.Stories) G.Stories.run(v, t, dt, H); else end(v); break;
      default: if (!(G.Scene && G.Scene.run(v, t, dt, H)) && !(G.Caves && G.Caves.run(v, t, dt, H)) && !G.War.run(v, t, dt, H) && !(G.Wars && G.Wars.run(v, t, dt, H)) && !(G.City && G.City.run(v, t, dt, H)) && !(G.Urban && G.Urban.run(v, t, dt, H)) && !(G.Naval && G.Naval.run(v, t, dt, H)) && !(G.Eco && G.Eco.run(v, t, dt, H)) && !(G.Army && G.Army.run(v, t, dt, H)) && !(G.Fest && G.Fest.run(v, t, dt, H)) && !(G.Life && G.Life.run(v, t, dt, H)) && !(G.Lar && G.Lar.run(v, t, dt, H)) && !(G.Carnage && G.Carnage.run(v, t, dt, H)) && !(G.Flora && G.Flora.run(v, t, dt, H)) && !(G.Nests && G.Nests.run(v, t, dt, H)) && !(G.Polity && G.Polity.run(v, t, dt, H)) && !(G.Justice && G.Justice.run(v, t, dt, H)) && !(G.Riots && G.Riots.run(v, t, dt, H)) && !(G.Secrets && G.Secrets.run(v, t, dt, H)) && !(G.Stories && G.Stories.party && G.Stories.party.run(v, t, dt, H)) && !(G.Riches && G.Riches.run(v, t, dt, H))) end(v);
    }
  }
  // (the cell is not an errand of 70 s: the prisoner's task ended every 70 s and was given back at his next choice — half a
  // step of a prisoner with no task, every 70 s of every sentence; and the walk to the jail has its own 80 s, L-723)
  const LONG = { acasa: 1, acompanha: 1, praia: 1, muster: 1, reembarque: 1, contato: 1, adeus: 1, barco: 1, descarga: 1, expl: 1, naufrago: 1, estaleiro: 1, cais: 1, redes: 1, embark: 1, boardBack: 1, scene: 1, saga: 1, caverna: 1, corpse: 1, water: 1, sleep: 1, migrate: 1, swim: 1, pray: 1, band: 1, escorted: 1, condemned: 1, envoy: 1, trade: 1, escape: 1, hide: 1, assembly: 1, escort: 1, combat: 1, pave: 1, sail: 1, siege: 1, sacrifice: 1, herd: 1, taxes: 1, army: 1, fest: 1, slaughter: 1, carga: 1, ajudar: 1, banca: 1, compra: 1, atacado: 1, devolver: 1, shop: 1, lar: 1, cela: 1, levado: 1, levar: 1, tavern: 1 };

  function runBuild(v, t, dt) {
    const S = G.S;
    // (the task's 70 s count a leg at a time — the walk to the store, the walk with the load, the work —, not the whole
    // task: after a while of work, the walk to a store 18 tiles off died in the middle, and the stone never reached the
    // house a family had paid for, L-358. A leg that stalls still dies at 70 s)
    if (t.leg !== t.st) { t.leg = t.st; t.age = 0; }
    const b = S.buildings.get(t.id);
    if (!b || b.built || b.type === 'ruin') return end(v);
    const def = G.BDEF[b.type];
    if (t.st === 0) {
      // (only a plain load goes into a work: an operation's crate, a purchase for a house, are not the builder's to use)
      if (v.carry && Vg.plainLoad(v) && b.need[v.carry.k] !== undefined && v.carry.k !== 'food') {
        // (the stone in the hands is the people's: a work takes of it what the last stones of a great work leave — L-826)
        if (b.need[v.carry.k] > 0 && (v.carry.k !== 'stone' || G.Village.handStone(b, v.carry.n) > 1e-9)) {
          t.mat = v.carry.k;
          if (!t.counted) { t.cn = v.carry.n; b.incoming[t.mat] = (b.incoming[t.mat] || 0) + t.cn; t.counted = true; }
          if (!gotoB(v, b)) { b.incoming[t.mat] = Math.max(0, b.incoming[t.mat] - t.cn); t.counted = false; end(v); return deliverTask(v); }
          t.st = 2; return;
        }
        return deliverTask(v);
      }
      if (v.carry) return deliverTask(v);
      const stk = G.Fac.stockOfSet(b.set);
      const mat = Object.keys(b.need).find(k => b.need[k] - coming(b, k) > 0 && freeFor(b, k) >= 1);
      if (mat) {
        const d = G.Village.nearestDropoff(v.x, v.y, v.set); if (!d) return end(v);
        const [dx, dy] = G.Village.frontTile(d);
        if (!Vg.goto(v, dx, dy, true)) return end(v);
        t.mat = mat; t.st = 1; return;
      }
      if (canWork(b)) { if (!gotoB(v, b, 0.3)) return end(v); t.st = 3; return; }
      return end(v);
    }
    if (t.st === 1) {
      if (!move(v, dt)) return;
      const n = Math.min(cap(v), Math.ceil(b.need[t.mat] - coming(b, t.mat)), Math.floor(freeFor(b, t.mat)));
      if (n <= 0) { t.st = 0; return; }
      // (out of the store into the hands, in the ledger — the builder's load by its own measure, cap(v), as it always was)
      const r = G.Depot.move('f:' + G.Village.facOfSet(b.set), 'v:' + v.id, t.mat, n, { code: 'obra', by: v.id, pack: true, part: true });
      if (!r.ok) return end(v);
      t.cn = r.n; b.incoming[t.mat] = (b.incoming[t.mat] || 0) + t.cn; t.counted = true;
      if (!gotoB(v, b)) { b.incoming[t.mat] = Math.max(0, b.incoming[t.mat] - t.cn); t.counted = false; end(v); return deliverTask(v); }
      t.st = 2; return;
    }
    if (t.st === 2) {
      if (!move(v, dt)) return;
      if (v.carry) {
        const k = v.carry.k;
        if (t.counted) { b.incoming[t.mat] = Math.max(0, (b.incoming[t.mat] || 0) - (t.cn || 0)); t.counted = false; }
        // (the load into the work, and what it no longer needs back to the store at once, as it always went — in the ledger)
        const used = Math.min(v.carry.n, Math.max(0, b.need[k] || 0), k === 'stone' ? G.Village.handStone(b, v.carry.n) : Infinity);
        if (used > 0 && Vg.plainLoad(v)) G.Depot.move('v:' + v.id, 'o:' + b.id, k, used, { code: 'obra', by: v.id });
        if (v.carry && Vg.plainLoad(v)) Vg.toStore(v, G.Village.facOfSet(b.set), 'sobra-obra');
        G.FX && G.FX.chips((b.x + b.w / 2), (b.y + b.h / 2), k === 'wood' ? '#a67c4e' : '#9a9a9a');
      }
      t.st = canWork(b) ? 4 : 0;
      v.actT = 0;
      return;
    }
    if (t.st === 3) { if (move(v, dt)) { t.st = 4; v.actT = 0; } return; }
    if (t.st === 4) {
      const allowed = allowedProgress(b);
      const [cx, cy] = G.Village.center(b);
      G.faceTo(v, cx - v.x, cy - v.y);
      if (b.progress < allowed) {
        v.act = 'build';
        b.progress = Math.min(allowed, b.progress + dt * workMul(v) * G.Civ.tV(v, 'build') / Math.max(1, G.Village.workOf(b)));
        if (v.actT > 0.5) { v.actT = 0; G.Audio && G.Audio.at(cx, cy, 'hammer'); G.FX && G.FX.dust(cx + G.vrr(-0.5, 0.5), cy + G.vrr(-0.5, 0.5)); }
        if (b.progress >= 1) { G.Village.completeBuilding(b); v.st.built++; emote(v, 'happy', 2.5); return end(v); }
      } else { t.st = 0; v.act = ''; }
    }
  }

  // (the bed one lies down in is one's own while one sleeps — whoever comes to bed after: In.hold, D-762. Of a house, the bed the
  // household gives one (In.bedOf); elsewhere, a free one — never a cradle)
  // (nor the bed of one of the house who comes home to it tonight: a brother with no bed of his own took the wife's half of the couple's, and she lay on the
  // floor. That of one at sea, at war, in a cell, asleep elsewhere, is empty the whole night: L-2904z)
  const LONGE = { mar: 1, guerra: 1, preso: 1, cativo: 1, caverna: 1, relento: 1 };
  const vemDormir = (id, b) => { const o = G.S.villagers.get(id); return !!o && !(o.sleeping && o.inside !== b.id) && !(G.Lar && G.Lar.why && LONGE[G.Lar.why(o).code]); };
  // (nor the half of a bed for two beside one the household never lays them by — the boy by a married man not of his blood, whose wife is at sea —, lying there
  // or coming home to it: the judge is the share-out's own, G.Lar.naoAoLado; rather the floor: L-2929b)
  function bedChoice(v, b) {
    const In = G.Interiors; const own = In && In.bedOf ? In.bedOf(v) : null; const mine = own && own.b.id === b.id ? own : null;
    const cabe = p => !(p.ao && G.Lar && G.Lar.naoAoLado && p.ao.some(id => vemDormir(id, b) && G.Lar.naoAoLado(v, G.S.villagers.get(id), b)));
    return L => (mine && L.find(p => p.item === mine.item.id && p.q === mine.q && cabe(p))) || L.find(p => !p.crib && !(p.dono && p.dono !== v.id && vemDormir(p.dono, b)) && cabe(p)) || null;
  }
  function holdBed(v, t) {
    const In = G.Interiors; const b = G.S.buildings.get(v.inside); if (!In || !In.hold || !b || t.hb) return; t.hb = 1; // (once a night: one on the floor is not asked again)
    In.hold(v, null, ['deitar'], bedChoice(v, b));
  }
  // (the bed is taken before the walk to it: taken after, one whom the share-out had put by the door was in bed in the same step, L-2281)
  Vg.bedChoice = bedChoice;
  function toBed(v, b, t) { t.hb = 1; return Vg.goIn(v, b, t, ['deitar'], { choose: bedChoice(v, b) }); }
  function runSleep(v, t, dt) {
    const S = G.S;
    const night = G.isNight();
    if (t.st === 0) {
      const pen = v.captive && G.War.penOf(v.set);
      if (pen) {
        const a = G.R() * 6.28, r = G.rr(0.2, 0.7);
        if (Vg.goto(v, pen.x + 1 + Math.cos(a) * r, pen.y + 1 + Math.sin(a) * r, false)) { t.st = 1; t.home = 0; return; }
      }
      const home = S.buildings.get(v.home);
      // (home to bed: a house standing, or one the city is raising further over the family — under the works they slept
      // outdoors, L-371)
      if (G.Village.livable(home)) {
        // (already at home — from the fire to bed —: no going out and in again)
        // (from the fire to one's bed, on foot, before lying down: D-1040)
        if (v.inside === home.id) { t.st = 2; t.home = home.id; toBed(v, home, t); v.sleeping = !Vg.onWay(v); if (v.g === 'f') tryConceive(v); return; }
        if (Vg.gotoDoor(v, home)) { t.st = 1; t.home = home.id; return; }
      }
      const set = S.settlements.get(v.set); const cf = set && S.buildings.get(set.campfire);
      const cx = cf ? cf.x + 0.5 : v.x, cy = cf ? cf.y + 0.5 : v.y;
      // under the stars, but on dry ground: never in a river or a lake
      let tx = 0, ty = 0, ok = false;
      for (let k = 0; k < 6 && !ok; k++) { const a = G.R() * 6.28, r = G.rr(1.2, 2.3); tx = cx + Math.cos(a) * r; ty = cy + Math.sin(a) * r; ok = W.dryXY(tx, ty); }
      if (!ok) { const p = W.dryXY(v.x, v.y) ? [v.x, v.y] : W.nearestLand(v.x, v.y, 6); if (p) { tx = p[0]; ty = p[1]; } else { tx = v.x; ty = v.y; } }
      if (!Vg.goto(v, tx, ty, false)) v.path = null;
      t.st = 1; t.home = 0;
      return;
    }
    if (t.st === 1) {
      if (hungerWakes(v)) return; // (on the way to bed as in it)
      if (!move(v, dt)) return;
      // (the way home ended away from its door: the way again, twice; then the night outdoors, where one is — L-231)
      if (t.home) { const h = S.buildings.get(t.home); if (G.Village.livable(h) && !atDoor(v, h, IN_R)) { if ((t.re = (t.re || 0) + 1) <= 2) { t.st = 0; return; } t.home = 0; } }
      // a path that never came: they climb out of the water before lying down
      if (!t.home && !W.dryXY(v.x, v.y)) { const p = W.nearestLand(v.x, v.y, 3); if (p) { v.x = p[0]; v.y = p[1]; } }
      // (in by the door, and the walk to one's bed before lying down in it: D-765)
      t.st = 2;
      if (t.home) { const h = S.buildings.get(t.home); if (G.Village.livable(h)) toBed(v, h, t); }
      if (!Vg.entering(v)) v.sleeping = true;
      // conception happens at night when partners share a bed
      if (v.g === 'f') tryConceive(v);
      return;
    }
    if (Vg.onWay(v)) { v.sleeping = false; v.act = ''; return; }
    if (v.inside) holdBed(v, t);
    v.sleeping = true; v.act = 'sleep';
    if (!v.inside && G.R() < dt * 0.3) emote(v, 'zzz', 1.6);
    // (up at one's own hour, rested — the old before the light, the idle later: G.Lar.clock)
    const up = G.Lar ? !G.Lar.sleepy(v) : !night;
    // (and, hungry at home with something in the pantry, a bite there before going out)
    if (up && v.energy >= 96) { if (!(G.Lar && v.inside && v.inside === v.home && v.hunger > 40 && G.Lar.task(v, H, 'fome', true))) end(v); }
    else if (up && v.energy > 60 && v.hunger > 80) end(v);
    else hungerWakes(v);
  }
  // (the hunger at the top and the life going — a wound, a long road —: up to eat, at night too, by the same choice of a
  // meal as awake, on the way to bed as in it; with nothing to eat in reach, sleep on, not woken again for a while. The
  // body the player lives is never woken by the world — L-171)
  function hungerWakes(v) {
    const S = G.S;
    if (!(v.hunger >= 99.9 && v.hp < 60) || v._hungerT > S.clock || (S.avatar && S.avatar.id === v.id)) return false;
    v._hungerT = S.clock + G.DAY_LEN * 0.1;
    const e = eatTask(v); if (e) e.kind = 'eat';
    return !!e;
  }

  function tryConceive(v) {
    const S = G.S;
    if (v.conceiveDay === S.day) return; v.conceiveDay = S.day;
    if (v.preg > 0 || !Vg.grown(v) || v.age > 46 || !v.partner || v.sick > 0) return;
    const p = S.villagers.get(v.partner); if (!p || p.set !== v.set) return;
    if (S.day - v.lastBirth < 1.5) return;
    const kids = v.kids.length; if (kids >= 6) return;
    const pop = S.villagers.size;
    const fpop = G.Fac.pop(G.Fac.idOfV(v)); const fst = G.Fac.stockV(v);
    const foodOk = fst.food > fpop * 0.9 || fst.food > 60;
    // the land feeds a limited number of people: bigger maps hold more
    const capPop = 90 * (N / 64) * (N / 64) * (N >= 128 ? 1.4 : 1);
    const crowd = G.Village.pop(v.set) > (G.City ? G.City.crowdCap(v.set) : 48) ? 0.5 : 1;
    let chance = 0.55 * G.Civ.tV(v, 'growth') * (foodOk ? 1 : 0.2) * crowd * (v.home ? 1 : 0.6) * (v.fear > 60 ? 0.5 : 1) * (kids >= 4 ? 0.6 : 1) * G.clamp(1 - (pop - capPop) / (capPop * 1.4), 0.06, 1);
    chance *= G.Nature.zoneMul(v.x, v.y, 'fertility');
    if (G.Nests && v.home && G.Nests.storkOn(v.home)) chance *= 1.25; // the stork on the roof
    if (S.weather.fertility > 0) chance *= 2;
    chance *= G.dv('births');
    if (G.R() < chance) { v.preg = G.DAY_LEN * 0.55; }
  }

  function runFire(v, t, dt) {
    const S = G.S;
    const set = S.settlements.get(v.set);
    // nearest burning tile to me
    const nearestFire = () => {
      let best = -1, bd = 1e9;
      for (const i of G.Nature.fireSet) { const x = (i % N) + 0.5, y = ((i / N) | 0) + 0.5; const d = G.dist2(v.x, v.y, x, y); if (d < bd) { bd = d; best = i; } }
      return bd < 22 * 22 ? best : -1;
    };
    if (t.st === 0) {
      if (nearestFire() < 0) return end(v);
      // (between two buckets the starving leave the line to eat, and come back fed while it burns — the alarm calls again: the
      // one builder of Hedeby, in the chaos of seed 13, fought five days at the top of hunger while the town's new fire, its
      // one place to eat, waited for him unbuilt; four of the metropolis came out of a night of fire at 5 to 13 of life, L-725)
      if (v.hunger > 85) return end(v);
      // (hands that carry something — a crate, a purchase, wood — keep it and beat the flames: the bucket would take its place)
      if (v.carry && v.carry.n > 0 && v.carry.k !== 'water') { t.beat = true; t.st = 3; t.target = -1; return; }
      // water source: well of the settlement, or any water tile nearby
      let src = null, bd = 1e9;
      for (const b of S.buildings.values()) if (b.type === 'well' && b.built) { const d = G.dist2(v.x, v.y, b.x, b.y); if (d < bd && d < 200) { bd = d; src = { well: b }; } }
      if (!src) {
        const spot = nearestInGrid(v, 9, i => {
          if (!W.walkable(i) || S.fire[i] > 0) return null;
          const x = i % N, y = (i / N) | 0;
          for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) { const nx = x + dx, ny = y + dy; if (W.inb(nx, ny) && S.type[ny * N + nx] <= T.RIVER) return { x: x + 0.5, y: y + 0.5 }; }
          return null;
        });
        if (spot) src = { x: spot.x, y: spot.y };
      }
      if (src) {
        const ok = src.well ? Vg.goto(v, ...G.Village.frontTile(src.well), true) : Vg.goto(v, src.x, src.y, false);
        if (ok) { t.st = 1; return; }
      }
      t.beat = true; t.st = 3; t.target = -1; return;
    }
    if (t.st === 1) { if (move(v, dt, 1.3)) { t.st = 2; v.actT = 0; } return; }
    if (t.st === 2) { v.act = 'fill'; if (v.actT > 0.8) { v.carry = { k: 'water', n: 1 }; t.st = 3; t.target = -1; } return; }
    if (t.st === 3) {
      // (the bucket is poured out or set down; a load that was in the hands stays in them)
      const i = nearestFire(); if (i < 0) { if (v.carry && v.carry.k === 'water') v.carry = null; return end(v); }
      t.target = i; const x = (i % N) + 0.5, y = ((i / N) | 0) + 0.5;
      if (!Vg.goto(v, x, y, true)) { if (v.carry && v.carry.k === 'water') v.carry = null; return end(v); }
      t.st = 4; return;
    }
    if (t.st === 4) {
      if (S.fire[t.target] <= 0) { t.st = 3; return; }
      if (move(v, dt, 1.3)) { t.st = 5; v.actT = 0; }
      return;
    }
    if (t.st === 5) {
      const i = t.target; const x = (i % N) + 0.5, y = ((i / N) | 0) + 0.5;
      G.faceTo(v, x - v.x, y - v.y);
      if (t.beat) {
        v.act = 'beat'; G.Nature.extinguish(i, 0.22 * dt * workMul(v));
        if (v.actT > 0.5) { v.actT = 0; G.FX && G.FX.smokePuff(x, y); }
        if (S.fire[i] <= 0) t.st = 3;
        if (t.age > 30 || v.hunger > 85) return end(v); // (and the starving one who beats the flames, as between two buckets: L-725)
      } else {
        v.act = 'throw';
        if (v.actT > 0.45) {
          G.Nature.extinguish(i, 0.65);
          const xi = i % N, yi = (i / N) | 0;
          for (const [dx, dy] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) if (W.inb(xi + dx, yi + dy)) G.Nature.extinguish((yi + dy) * N + xi + dx, 0.15);
          G.FX && G.FX.splash(x, y, 1); G.Audio && G.Audio.at(x, y, 'splash');
          v.carry = null; t.st = 0;
          v.devotion = v.devotion; // no-op, keeps shape
        }
      }
    }
  }

  // ------------------------------ physics (divine hand) ------------------------------
  G.airUpdate = function (e, dt, onLand) {
    e.z += e.vz * dt; e.vz -= 520 * dt;
    e.x = G.clamp(e.x + e.vx * dt, 0.3, N - 0.3); e.y = G.clamp(e.y + e.vy * dt, 0.3, N - 0.3);
    if (e.z <= 0) { const impact = -e.vz; e.z = 0; e.vz = 0; e.air = false; const sp = Math.hypot(e.vx, e.vy); e.vx = 0; e.vy = 0; onLand(impact + sp * 25); }
  };
  function land(v, impact) {
    const S = G.S; const i = W.idx(v.x, v.y);
    if ((S.type[i] <= T.SEA && !(S.dry && S.dry[i])) || (S.type[i] === T.RIVER)) {
      G.FX && G.FX.splash(v.x, v.y, 1.2); G.Audio && G.Audio.at(v.x, v.y, 'splash', true);
      if (S.type[i] <= T.SEA) { setTask(v, { type: 'swim', pri: 6 }); emote(v, 'fear', 3); return; }
    } else {
      G.FX && G.FX.dust(v.x, v.y, 6); G.Audio && G.Audio.at(v.x, v.y, 'thud', true);
      const dmg = Math.max(0, (impact - 230) * 0.4);
      if (dmg > 0) Vg.damage(v, dmg, 'fall', true);
      if (!S.villagers.has(v.id)) return;
      if (!W.walkable(i)) { const n = W.nearestLand(v.x, v.y, 6); if (n) { v.x = n[0]; v.y = n[1]; } }
    }
    v.fear = Math.min(100, v.fear + 18);
    emote(v, 'fear', 3);
    Vg.endTask(v);
    fleeFrom(v, v.x + G.rr(-1, 1), v.y + G.rr(-1, 1), 3, 'panic');
  }

  // ------------------------------ babies ------------------------------
  // nobody takes a baby to a battlefield: soldiers, hunters and guards leave it with someone at home
  const ROUGH = { band: 1, fight: 1, patrol: 1, drill: 1, guard: 1, hunt: 1, flee: 0 };
  const rough = c => !!(c.task && (ROUGH[c.task.type] || c.task.kind === 'band' || (c.task.type === 'caverna' && c.task.kind === 'raid')));
  const unfitCarrier = c => !c || c.dead || c.captive || c.role === 'guerreiro' || rough(c) || c.fury > 0 || atSea(c);
  // (nor out to sea: a baby stays ashore with someone while the boat fishes or the ship explores — only colonists take the whole family)
  function atSea(c) { if (!c.aboard) return false; const e = G.Expe && G.Expe.memberOf(c.id); return !(e && e.kind === 'colonia'); }
  // (who cannot hold the baby a moment longer — gone, taken, dead, at sea, off to fight, hunt or keep watch, in a fury, of
  // another town —; a warrior between fights holds it until one of its house is within reach: D-074)
  const dropNow = (c, v) => !c || c.dead || c.captive || c.set !== v.set || c.age < 14 || rough(c) || c.fury > 0 || atSea(c);
  // (within reach of the baby: in the same house, or a few steps away outdoors or in the same cave — a baby changes arms
  // where it is, never across the town: D-074)
  const REACH = 3;
  const nearBaby = (v, o) => (v.inside > 0 ? o.inside === v.inside : (o.ug || 0) === (v.ug || 0) && (v.ug ? true : !o.inside) && G.dist2(o.x, o.y, v.x, v.y) <= REACH * REACH);
  // (the arms within reach: one of its house, a grandmother of any age — and, for who must let go now, anyone grown under
  // seventy, a woman before a man)
  function reachOf(v, ok, anyone) {
    let best = null, bd = 1e9;
    for (const o of G.S.villagers.values()) {
      if (!ok(o) || o.age < 16 || !nearBaby(v, o)) continue;
      const kin = !!v.home && o.home === v.home; if (!kin && (!anyone || o.age >= 70)) continue;
      const d = G.dist2(o.x, o.y, v.x, v.y) + (kin ? 0 : 40) + (o.g === 'f' ? 0 : 20);
      if (d < bd) { bd = d; best = o; }
    }
    return best;
  }
  // (the god's body takes a baby of its house within reach, or gives one it holds to arms within reach — the offers of the
  // house, act-lar.js; the only hands on a baby's arms besides babyUpdate's)
  Vg.canHold = c => !!c && c.age >= 14 && !unfitCarrier(c);
  Vg.babyReach = (b, o) => !!b && !!o && b.age < 2 && nearBaby(b, o);
  // (the baby in someone's arms — for whoever needs to know the hands are taken: an offer of two hands to the body; reads only)
  Vg.holdsBaby = v => { if (!v) return null; for (const b of G.S.villagers.values()) if (b.age < 2 && b.carrier === v.id) return b; return null; };
  Vg.handBaby = function (b, c) { if (!b || b.age >= 2 || !Vg.canHold(c) || c.set !== b.set || !nearBaby(b, c)) return false; b.carrier = c.id; b.seekT = 0; return true; };
  // (the babies in the arms of one who leaves the world: at that moment, where the baby's own rule puts it — the arms just
  // lost, new ones at once: the mother or the father within reach, one of its house or anyone grown within reach, else the
  // mother or the father, a woman of the village, wherever they are, else home (babyUpdate). Between the death and its next
  // step it lay with no arms in the house of the dead, not its own: Tiye died with a neighbour's baby at home, and the checker
  // saw it there, L-504)
  const kill0 = G.Village.kill;
  G.Village.kill = function (v) {
    const S = G.S; const held = [];
    if (v && S.villagers.has(v.id)) for (const b of S.villagers.values()) if (b.age < 2 && b.carrier === v.id) held.push(b);
    const r = kill0.apply(this, arguments);
    if (held.length && !S.villagers.has(v.id)) for (const b of held) if (S.villagers.has(b.id) && b.carrier === v.id) { b.seekT = 0; babyUpdate(b, 0); }
    return r;
  };
  // (in arms: a hair behind them, on the arms' own tile — a hair across its edge was the next tile, the water by the beach, and
  // what judges people by the tile they stand on judged the baby there and not its arms: Gunnar's twins «na água» after the
  // sea's close, and the close takes whoever stands on its bed, L-640)
  const inArms = (v, c) => { const x = c.x + c.face * -0.08, y = c.y + 0.02; v.x = Math.floor(x) === Math.floor(c.x) ? x : c.x; v.y = Math.floor(y) === Math.floor(c.y) ? y : c.y; };
  function babyUpdate(v, dt) {
    const S = G.S;
    v.task = null;
    let c = S.villagers.get(v.carrier) || null;
    // (the body the player lives: the world never puts a baby in its arms, nor takes one from them unless it must)
    const body = S.avatar ? S.avatar.id : 0;
    const drop = dropNow(c, v), held = !drop && !unfitCarrier(c);
    if (!drop && (c.id === body || (held && (c.id === v.mother || c.id === v.father)))) v.seekT = 0; // (in a parent's arms, or the body's: a loss looks for new arms at once)
    else {
      if (drop && c) v.seekT = 0; // (the arms just lost: new ones at once)
      if ((v.seekT = (v.seekT || 0) - dt) <= 0) {
        v.seekT = 1;
        const ok = o => o && o !== v && o.id !== body && o.set === v.set && o.age >= 14 && !unfitCarrier(o);
        // (the mother or the father within reach takes it back; else one of the house within reach; who must let go now with
        // nobody near gives it to the mother or the father, or a grandmother, an aunt, a neighbour — the women of the village,
        // then anyone grown —, wherever they are)
        const p = [S.villagers.get(v.mother), S.villagers.get(v.father)].find(o => ok(o) && nearBaby(v, o));
        if (p) c = p;
        else if (!held) {
          let n = reachOf(v, ok, drop);
          if (!n && drop) {
            n = [S.villagers.get(v.mother), S.villagers.get(v.father)].find(ok) || null;
            if (!n) { let bd = 1e9; for (const o of S.villagers.values()) if (ok(o) && o.age >= 16 && o.age < 70) { const d = G.dist2(o.x, o.y, v.x, v.y) + (o.g === 'f' ? 0 : 400); if (d < bd) { bd = d; n = o; } } }
          }
          if (n) c = n; else if (drop) c = null;
        }
      } else if (drop) c = null;
      v.carrier = c ? c.id : 0;
    }
    if (c) {
      inArms(v, c); v.inside = c.inside; v.sleeping = c.sleeping; G.faceAs(v, c);
      v.carried = !c.inside && !c.sleeping;
    } else {
      // no one free to hold it: the baby sleeps at home
      v.carried = false; v.sleeping = G.isNight();
      const h = !v.ug && (S.buildings.get(v.home) || S.buildings.get((S.villagers.get(v.mother) || {}).home));
      if (G.Village.livable(h)) { const [hx, hy] = G.Village.center(h); v.x = hx; v.y = hy; v.inside = h.id; } // (L-371)
    }
  }
  // (the babies follow their arms at the end of the world's step: arms a later module moved — a secret society's conclave calls
  // its members out of bed and out of the house after the villagers' turn, secrets.js — left the baby a step alone in a house
  // not its own, and the checker saw it there: Pompeia, called from her bed at 0,81 with Júlia in her arms, in the «cidade» of
  // the generation 14, L-594. Arms that can no longer hold it: the baby's own rule at once, babyUpdate)
  Vg.babiesFollow = function () {
    const S = G.S;
    for (const v of S.villagers.values()) {
      if (v.age >= 2 || !v.carrier) continue;
      const c = S.villagers.get(v.carrier);
      if (!c || dropNow(c, v)) { babyUpdate(v, 0); continue; }
      if (v.inside !== c.inside || !!v.sleeping !== !!c.sleeping) { inArms(v, c); v.inside = c.inside; v.sleeping = c.sleeping; G.faceAs(v, c); v.carried = !c.inside && !c.sleeping; }
    }
  };

  // ------------------------------ per-frame update ------------------------------
  let tAlarm = 0, tPush = 0;
  G.worldHooks.push(() => { tAlarm = 0; tPush = 0; });
  Vg.nightWatch = new Map();
  Vg.workshopFac = new Set();
  const roster = [], sleepAcc = new Map(); let sleepTick = 0;
  G.worldHooks.push(() => { sleepAcc.clear(); sleepTick = 0; });
  G.worldHooks.push(() => { Vg.alarms.clear(); Vg.fireFighters.clear(); Vg.fishSpots.clear(); Vg.nightWatch.clear(); Vg.workshopFac.clear(); roster.length = 0; }); // (a new world, or a save loaded: it starts over)
  Vg.updateAll = function (dt) {
    const S = G.S; if (!(Vg.dezoito.desde <= S.clock)) Vg.dezoito.desde = S.clock;
    tAlarm -= dt; tPush -= dt;
    if (tAlarm <= 0) {
      tAlarm = 1;
      Vg.alarms.clear(); Vg.fireFighters.clear();
      Vg.workshopFac.clear();
      for (const b of S.buildings.values()) if (b.type === 'workshop' && b.built) Vg.workshopFac.add(G.Village.facOfSet(b.set));
      if (G.Nature.fireSet.size) {
        for (const i of G.Nature.fireSet) {
          if (S.fire[i] < 0.08) continue;
          const x = (i % N) + 0.5, y = ((i / N) | 0) + 0.5;
          for (const s of S.settlements.values()) {
            if (G.dist2(x, y, s.cx, s.cy) < 15 * 15) { if (!Vg.alarms.has(s.id)) Vg.alarms.set(s.id, []); Vg.alarms.get(s.id).push(i); }
          }
        }
        for (const v of S.villagers.values()) if (v.task && v.task.type === 'fire') Vg.fireFighters.set(v.set, (Vg.fireFighters.get(v.set) || 0) + 1);
      }
      // choose a night watch per settlement (only for bigger villages)
      Vg.nightWatch.clear();
      for (const s of S.settlements.values()) {
        if (G.Village.pop(s.id) < 14) continue;
        let w = null; for (const v of S.villagers.values()) if (v.set === s.id && v.role === 'cacador' && v.energy > 40) { w = v; break; }
        if (w) Vg.nightWatch.set(s.id, w.id);
      }
      // spread sickness (neighbours only: a coarse grid of the sick)
      const sickGrid = new Map(); let anySick = false;
      for (const v of S.villagers.values()) if (v.sick > 0) { anySick = true; const k = ((v.x >> 2) << 12) | (v.y >> 2); let l = sickGrid.get(k); if (!l) sickGrid.set(k, l = []); l.push(v); }
      if (anySick) {
        const R2 = S.plague ? 4 : 1.5;
        for (const o of S.villagers.values()) {
          if (o.sick > 0 || o.immune > 0) continue;
          const cx = o.x >> 2, cy = o.y >> 2; let hit = false;
          for (let dy = -1; dy <= 1 && !hit; dy++) for (let dx = -1; dx <= 1 && !hit; dx++) {
            const l = sickGrid.get(((cx + dx) << 12) | (cy + dy)); if (!l) continue;
            for (const v of l) if (G.dist2(v.x, v.y, o.x, o.y) < R2 && G.R() < (S.plague ? 0.05 : 0.012) * (Vg.hasWell(o.set) ? 0.4 : 1) * (o.traits.includes('Resistente') ? 0.4 : 1) * (G.Life ? G.Life.dirtMul(o) : 1)) { o.sick = G.DAY_LEN * G.rr(0.4, 0.8); hit = true; break; }
          }
        }
      }
    }
    if (tPush <= 0) {
      tPush = 1;
      // unstick villagers standing inside blocking footprints
      for (const v of S.villagers.values()) {
        if (v.inside || v.air || v.held || v.age < 2 || v.aboard || (v.task && (v.task.perch || (v.task.type === 'barco' && v.task.st === 4)))) continue;
        if (G.Possess && G.Possess.afloat(v)) continue; // (the body swimming by the player's will: not pulled out — it swims or drowns)
        if (G.Possess && G.Possess.onPlan && G.Possess.onPlan(v)) continue; // (the body where a plan lets it stand: a doorstep the map has blocked)
        const i = W.idx(v.x, v.y);
        if (!W.walkable(i) && S.type[i] !== T.SEA && S.type[i] !== T.DEEP) {
          const n = W.nearestLand(v.x, v.y, 5); if (n) { const e = v.path && v.pi < v.path.length ? v.path[v.path.length - 1] : null; v.x = n[0]; v.y = n[1]; v.path = null; if (v.task && e && !Vg.goto(v, e[0], e[1], false)) v.task.st = 0; }
        } else if (watch(v)) { /* (moved somewhere it can get out of) */
        } else if (S.type[i] <= T.SEA && !(S.dry && S.dry[i]) && (!v.task || v.task.type !== 'swim') && !(v.task && (v.task.type === 'mariscar' || v.task.type === 'pocas') && v.task.st >= 2) && !(v.task && v.task.type === 'dive' && v.task.st >= 1)) { setTask(v, { type: 'swim', pri: 6 }); }
      }
    }
    // (a list of its own: people die and are born while the loop runs)
    roster.length = 0; for (const v of S.villagers.values()) roster.push(v);
    const lod = !!(G.Skip && G.Skip.on); if (lod) sleepTick++; else if (sleepAcc.size) sleepAcc.clear();
    for (let k = 0; k < roster.length; k++) {
      const v = roster[k];
      if (v.saiT && (v.held || v.air || v.aboard)) { v.saiT = 0; ways.delete(v.id); } // (taken off the floor in the middle of the walk out: no clock of it left behind)
      if (v.held) continue;
      if (v.air) { G.airUpdate(v, dt, imp => land(v, imp)); continue; }
      let vdt = dt;
      // (the skip: one asleep in bed lives every other half-step, the time added up — nothing that happens to a sleeper
      // turns on half a second; a fire in the house still wakes them, in the needs)
      if (lod && v.sleeping && v.task && v.task.type === 'sleep') {
        if ((v.id + sleepTick) & 1) { sleepAcc.set(v.id, (sleepAcc.get(v.id) || 0) + dt); continue; }
        const w = sleepAcc.get(v.id); if (w) { vdt += w; sleepAcc.delete(v.id); }
      }
      // at sea: only the body's needs go on (provisions come from the stores)
      if (v.aboard) {
        if (!G.Naval || !G.Naval.aboard(v.aboard)) { if (G.Naval) G.Naval.unboard(v); else { v.aboard = 0; v.task = null; } const p = W.nearestLand(v.x, v.y, 8); if (p) { v.x = p[0]; v.y = p[1]; } }
        else { if (!v.task || v.task.type !== 'aboard') v.task = { type: 'aboard', ship: v.aboard, pri: 9, st: 0, age: 0 }; needs(v, vdt); v.moving = false; if (v.emo) { v.emo.t -= vdt; if (v.emo.t <= 0) v.emo = null; } continue; }
      }
      needs(v, vdt);
      if (!S.villagers.has(v.id)) continue;
      // nobody stays up in the air once the ladder or the pyramid steps are behind them
      if (v.z && !v.air && !(v.task && (v.task.perch || v.task.ladder || v.task.type === 'fest'))) v.z = 0;
      if (v.age < 2) { babyUpdate(v, vdt); if (v.emo) { v.emo.t -= vdt; if (v.emo.t <= 0) v.emo = null; } continue; }
      if (v.carried) { v.carried = false; v.carrier = 0; }
      // (the body the player lives: its needs went on above; its will is the player's — no deciding of its own)
      if (S.avatar && S.avatar.id === v.id) { G.Possess.live(v, vdt); if (v.emo) { v.emo.t -= vdt; if (v.emo.t <= 0) v.emo = null; } continue; }
      // (walking out of a building: the next errand waits at the door till the walk is done — what cannot wait still finds
      // one, emergency; a building gone, or one put somewhere else meanwhile, ends the walk there: D-765)
      if (v.saiT) {
        Vg.posto(v); const w = ways.get(v.id);
        if (!v.inside || !w || !w.out || w.b !== v.inside) { v.saiT = 0; if (w && w.out) ways.delete(v.id); }
        else if (S.clock >= v.saiT || !S.buildings.has(v.inside)) fora(v);
      }
      if (v.saiT) {
        v.moving = false; v.scan -= vdt; if (v.scan <= 0) { v.scan = 0.3 + G.R() * 0.15; emergency(v); }
        if (v.emo) { v.emo.t -= vdt; if (v.emo.t <= 0) v.emo = null; }
        continue;
      }
      v.scan -= vdt;
      if (v.scan <= 0) { v.scan = 0.3 + G.R() * 0.15; emergency(v); }
      v.think -= vdt;
      if (!v.task || v.think <= 0) { v.think = 1.4 + G.R() * 1.6; decide(v); }
      if (v.task) runTask(v, vdt); else v.moving = false;
      if (!v.task || !v.path || v.pi >= v.path.length) v.moving = false;
      if (v.emo) { v.emo.t -= vdt; if (v.emo.t <= 0) v.emo = null; }
      if (v.preg > 0 && G.R() < vdt * 0.02) emote(v, 'heart', 1.5);
    }
    // (the operations of the world: each looks at its people, its places and its goods, and hands out the next steps)
    if (G.Act) G.tryRun('Atividades', d => G.Act.update(d), dt);
  };
  // ------------------------------ the stuck: someone who has not moved for a long while ------------------------------
  // (a pocket between cliffs, a ledge, a gap between houses and a fence: every errand fails, or the feet keep walking
  // in place. Twenty seconds of that and they are set down on the nearest spot from which home can be reached)
  const STILL = { praia: 1, reembarque: 1, contato: 1, adeus: 1, barco: 1, descarga: 1, expl: 1, naufrago: 1, estaleiro: 1, cais: 1, redes: 1, scene: 1, jail: 1, condemned: 1, escorted: 1, hide: 1, sleep: 1, pray: 1, aboard: 1, swim: 1, dive: 1, mariscar: 1, pocas: 1, fest: 1, assembly: 1, avatar: 1, ajudar: 1, conferir: 1, banca: 1 };
  function watch(v) {
    if (v.sleeping || v.captive && !(v.task && v.task.type === 'escape')) { v._wd = null; return false; }
    const wd = v._wd || (v._wd = { x: v.x, y: v.y, t: 0, mv: 0 });
    wd.t += 1; if (v.moving) wd.mv += 1;
    if (wd.t < 20) return false;
    const moved = G.dist(v.x, v.y, wd.x, wd.y); const mv = wd.mv;
    wd.x = v.x; wd.y = v.y; wd.t = 0; wd.mv = 0;
    if (v.task && STILL[v.task.type]) return false;
    if (moved > 0.6) return (v._pfN || 0) >= 8 ? unstick(v) : false;
    const failing = (v._pfN || 0) >= 4, treading = mv >= 15 && moved < 0.4;
    if (!failing && !treading) return false;
    return unstick(v);
  }
  const KEEP_TASK = { band: 1, muster: 1, refugio: 1 };
  function unstick(v) {
    const S = G.S; const set = S.settlements.get(v.set);
    const home = set ? [set.cx, set.cy] : null;
    const ok = (x, y) => W.walkableXY(x, y) && (!home || W.reachesTownXY(x, y, set));
    if (home && ok(v.x, v.y)) { v._pfN = 0; v._pfI = -1; if (v.task && !v.task.pri) G.Vg.endTask(v); return false; }
    for (const r of [1, 1.5, 2.2, 3, 4.5, 6, 8]) for (let k = 0; k < 8; k++) {
      const a = k / 8 * Math.PI * 2; const x = Math.floor(v.x + Math.cos(a) * r) + 0.5, y = Math.floor(v.y + Math.sin(a) * r) + 0.5;
      if (!ok(x, y)) continue;
      v.x = x; v.y = y; v.path = null; v._pfN = 0; v._pfI = -1; v.moving = false;
      // (a soldier stays in the army, a refugee on the road: only the errand that kept failing is given up)
      if (v.task && v.task.pri < 4 && !KEEP_TASK[v.task.type]) G.Vg.endTask(v);
      v.think = 0;
      return true;
    }
    v._pfN = 0;
    return false;
  }
  Vg.unstick = unstick;
  // (the round of every second for one person, at once — for whoever the ground just changed under (miracles.js): off ground
  // that no longer bears them — a ford gone deep, a slope gone steep — to the nearest that does, on the way they were going;
  // in the sea with no boat, swimming for the shore. Before the panic sends them looking for a way from where there is no
  // ground, a failed way each step — L-306). True when it did
  Vg.reground = function (v) {
    const S = G.S; const t = v.task;
    if (v.inside || v.air || v.held || v.age < 2 || v.aboard || v.ug || (t && (t.perch || (t.type === 'barco' && t.st === 4)))) return false;
    if (G.Possess && (G.Possess.afloat(v) || (G.Possess.onPlan && G.Possess.onPlan(v)))) return false;
    const i = W.idx(v.x, v.y);
    if (!W.walkable(i) && S.type[i] !== T.SEA && S.type[i] !== T.DEEP) {
      const n = W.nearestLand(v.x, v.y, 5); if (!n) return false; const e = v.path && v.pi < v.path.length ? v.path[v.path.length - 1] : null;
      v.x = n[0]; v.y = n[1]; v.path = null; v._pfN = 0; v._pfI = -1; if (v.task && e && !Vg.goto(v, e[0], e[1], false)) v.task.st = 0; return true;
    }
    if (!(S.type[i] <= T.SEA) || (S.dry && S.dry[i])) return false;
    if (t && (t.type === 'swim' || ((t.type === 'mariscar' || t.type === 'pocas') && t.st >= 2) || (t.type === 'dive' && t.st >= 1))) return false;
    v.path = null; v._pfN = 0; v._pfI = -1; setTask(v, { type: 'swim', pri: 6 }); return true;
  };
  Vg.hasWell = G.perPart(function (setId) { for (const b of G.S.buildings.values()) if (b.type === 'well' && b.built && b.set === setId) return true; return false; });

  // helpers shared with the war & politics modules
  const H = Vg.H = { setTask, end, move, goto: (v, x, y, adj, max) => Vg.goto(v, x, y, adj, max), arrived, flee: fleeFrom, eatTask, workTask, childDecide };
  Vg.setTask = setTask;

  // ------------------------------ descriptions ------------------------------
  const MAT = new Proxy({ wood: 'madeira', food: 'comida', stone: 'pedra', water: 'água' }, { get: (o, k) => o[k] || (G.Eco ? G.Eco.name(k) : k) });
  const ANIMAL = new Proxy({}, { get: (o, k) => (G.Animals.DEF[k] ? G.Animals.DEF[k].nameA : 'um animal') });
  Vg.taskText = function (v) {
    const S = G.S; const t = v.task;
    if (v.held) return 'Nas mãos de deus!';
    if (v.air) return 'Voando pelos ares!';
    if (v.age < 2) { const c = S.villagers.get(v.carrier); return c ? (v.sleeping ? 'Dormindo' : `No colo de ${c.name}`) : 'Chorando sozinho'; }
    if (!t) return v.sleeping ? 'Dormindo' : 'Pensando no que fazer';
    const wt = (G.Scene && G.Scene.taskText(v, t)) || (G.Justice && G.Justice.taskText(v, t)) || (G.Riots && G.Riots.taskText(v, t)) || (G.Secrets && G.Secrets.taskText(v, t)) || (G.Stories && G.Stories.party && G.Stories.party.taskText(v, t)) || (G.Polity && G.Polity.taskText(v, t)) || (G.Flora && G.Flora.taskText(v, t)) || (G.Nests && G.Nests.taskText(v, t)) || (G.Riches && G.Riches.taskText && G.Riches.taskText(v, t)) || (G.Caves && G.Caves.taskText(v, t)) || (G.Army && G.Army.taskText(v, t)) || G.War.taskText(v, t) || (G.Wars && G.Wars.taskText(v, t)) || (G.City && G.City.taskText(v, t)) || (G.Urban && G.Urban.taskText(v, t)) || (G.Naval && G.Naval.taskText(v, t)) || (G.Eco && G.Eco.taskText(v, t)) || (G.Army && G.Army.taskText(v, t)) || (G.Fest && G.Fest.taskText(v, t)) || (G.Life && G.Life.taskText(v, t)) || (G.Lar && G.Lar.taskText(v, t)) || (G.Carnage && G.Carnage.taskText(v, t)); if (wt) return wt;
    const bname = id => { const b = S.buildings.get(id); return b ? G.Village.buildName(b) : 'construção'; };
    const pname = id => { const o = S.villagers.get(id); return o ? o.name : 'alguém'; };
    switch (t.type) {
      case 'idle': return 'Descansando';
      case 'wander': return 'Passeando';
      case 'deliver': { const d = S.buildings.get(t.drop); return v.carry ? `Levando ${MAT[v.carry.k]} ${d && d.type === 'storehouse' ? 'ao armazém' : 'à fogueira'}` : 'Guardando recursos'; }
      case 'apanhar': { const o = (S.loose || []).find(x => x.id === t.g); return o ? `Apanhando ${MAT[o.k]} do chão` : 'Apanhando o que ficou no chão'; }
      case 'chop': return t.st < 2 ? 'Indo cortar uma árvore' : 'Cortando lenha';
      case 'gather': return t.kind === 'help' ? 'Ajudando a colher frutas' : 'Colhendo frutas silvestres';
      case 'forage': return 'Procurando algo para comer';
      case 'mine': return t.st < 2 ? 'Indo quebrar pedras' : 'Quebrando pedras';
      case 'quarry': return t.st < 2 ? 'Indo à pedreira' : 'Extraindo pedra da encosta';
      case 'drift': return t.st < 2 ? 'Indo à praia' : 'Catando madeira que o mar trouxe';
      case 'saga': return G.Stories ? G.Stories.taskText(v, t) : 'Pensando na vida';
      case 'mariscar': return t.st < 2 ? 'Indo à praia na maré baixa' : t.st === 3 ? (G.Sea.shift() < 0.14 ? 'Fugindo da maré que volta!' : 'Voltando com o cesto de mariscos') : t.rock ? 'Catando mariscos e caranguejos nas pedras da maré baixa' : 'Cavando mariscos na areia molhada da maré baixa';
      case 'baleia': return t.st < 2 ? 'Correndo para a praia: uma baleia encalhou!' : 'Cortando a carne da baleia encalhada';
      case 'olhar': return t.what === 'tartarugas' ? (t.st < 2 ? 'Correndo para a praia: as tartaruguinhas estão nascendo!' : 'Vendo as tartaruguinhas correrem para o mar') : 'Olhando';
      case 'pocas': return t.st < 2 ? 'Correndo para a praia: a maré baixou!' : t.st === 3 ? 'Voltando da praia' : 'Brincando nas poças da maré baixa';
      case 'fish': return t.st < 2 ? 'Indo pescar' : 'Pescando';
      case 'hunt': { const a = S.animals.get(t.id); return a && a.dead ? 'Recolhendo a caça' : `Caçando ${a ? ANIMAL[a.kind] : 'um animal'}`; }
      case 'fight': { const a = S.animals.get(t.id); return `Lutando contra ${a ? ANIMAL[a.kind] : 'uma fera'}!`; }
      case 'patrol': return t.torch ? 'Vigiando a vila durante a noite' : v.role === 'guerreiro' ? 'Montando guarda' : 'Patrulhando os arredores';
      case 'farm': return t.harvest ? 'Colhendo trigo' : 'Plantando trigo';
      case 'build': {
        const n = bname(t.id);
        if (t.st === 1) return `Buscando ${MAT[t.mat]} para ${n}`;
        if (t.st === 2 && v.carry) return `Levando ${MAT[v.carry.k]} para a construção de ${n}`;
        if (t.st >= 3) return `Construindo ${n}`;
        return `Trabalhando em ${n}`;
      }
      case 'eat': return t.st < 2 ? 'Indo comer' : 'Comendo';
      case 'sleep': return v.sleeping ? (v.inside ? 'Dormindo em casa' : 'Dormindo ao relento') : 'Indo dormir';
      case 'flee': return t.why === 'play' ? 'Correndo do eco da caverna, rindo' : t.why === 'meteor' ? 'Fugindo do céu em chamas!' : t.why === 'fire' ? 'Fugindo do incêndio!' : t.why === 'wolf' ? 'Fugindo de uma fera!' : t.why === 'bicho' ? 'Afastando-se de um bicho perigoso' : t.why === 'war' ? 'Fugindo dos invasores!' : t.why === 'ghost' ? 'Fugindo de um fantasma!' : t.why === 'dragon' ? 'Fugindo do dragão!' : 'Correndo em pânico!';
      case 'fire': return t.st === 2 ? 'Enchendo o balde' : t.beat ? 'Abafando as chamas' : 'Combatendo o incêndio!';
      case 'social': return `Conversando com ${pname(t.id)}`;
      case 'talk': return t.hug ? `Abraçando ${pname(t.id)}` : t.dance ? `Dançando com ${pname(t.id)}` : t.court ? `Flertando com ${pname(t.id)}` : `Conversando com ${pname(t.id)}`;
      case 'court': return `Cortejando ${pname(t.id)}`;
      case 'visit': { const o = S.villagers.get(t.id); if (!o) return 'Visitando a família'; const rel = o.id === v.mother ? 'a mãe' : o.id === v.father ? 'o pai' : o.id === v.partner ? (o.g === 'f' ? 'a parceira' : 'o parceiro') : (o.g === 'f' ? 'a filha' : 'o filho'); return `Visitando ${rel}, ${o.name}`; }
      case 'pray': return t.priest ? 'Conduzindo orações' : v.captive ? 'Rezando por liberdade' : 'Rezando para você';
      case 'explore': return 'Explorando a ilha';
      case 'rest': return t.door ? (t.stories ? 'Contando histórias à porta de casa' : 'Descansando à porta de casa') : t.stories ? 'Contando histórias junto à fogueira' : 'Descansando junto à fogueira';
      case 'play': return 'Brincando';
      case 'follow': return 'Seguindo a mãe';
      case 'acasa': return 'Voltando para casa';
      case 'migrate': { const s = S.settlements.get(v.set); return `Migrando para ${s ? s.name : 'novas terras'}`; }
      case 'swim': return 'Nadando desesperadamente até a margem!';
      case 'funeral': return 'De luto, visitando um túmulo';
      case 'shelter': return v.inside ? 'Abrigado da tempestade' : 'Correndo para casa, fugindo da tempestade';
      case 'celebrate': return 'Celebrando com a vila!';
    }
    return '…';
  };
})(window.G);
