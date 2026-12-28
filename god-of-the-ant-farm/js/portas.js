// God of the Ant Farm — the doors as the world's people pass them, and what a trade reads of a door and says to it (G.Portas).
//
// THE MANUAL, for the trades to come (the porter, the gaoler, the guard, the thief — and any other): plug in from your own file,
// without touching this one, interiors.js or villagers.js. Everything here only reads the world (pure: no write, none of its
// chance), asked by the step and by the frame alike; what changes a door goes by In.useDoor, by your own operation of the step.
//
// To read:
//   P.lista(b)          every door of a building: [{ id, b, fora, kind, folha, salas, entrada, lv, x, z, X, Y, state, by, cela }] — fora:
//                       of its outer walls; folha: it has a leaf (a 'vao' has none); salas: the rooms on its two sides, 'rua' for the
//                       street; entrada: the way in of the building; x, z: metres of the lot; X, Y: tiles of the world; state, by:
//                       In.doorState's; cela: the room it shuts, when that is a cell
//   P.passa(b, id)      who is going through that door this moment (a list of people): the porter who bows, the guard who looks up
//   P.caminho(v)        the walk v is on inside a building, or null: { b, out, until, portas: [{ id, d, t }] } — the doors of the way
//                       in the order they are passed, the metres from its start, the world's clock at which v is in each doorway
//   P.sala(v)           the room v is in now (the plan's room): on a walk, the room of the point of the way they are at; at their
//                       place, the place's; the god's body, its own feet's; or null
//   P.destino(v)        the room v is walking to ('rua' for one going out by the door), or the one they are in when they are on no walk
//   P.em(v)             the point of the way v is at on a walk inside: { b, lv, x, z } — metres of the lot —, or null: on none
//   P.sozinha(b, sala)  nobody awake in that room (with no room: in the whole building) — what the thief asks
//   P.chave(v, b)       has v the key of b: who lives or works there, the landlord's household
//   P.pode(v, b, id)    may v go in by that door (with no id: the way in of the building) as the trades hold the doors now: yes, but
//                       where a trade's rule has it locked — and v has no key, no hand opened it today, and v is not the prisoner
//                       it is locked on. With no rule of a trade, always yes: the locks of the hour are the family's own, and the
//                       world's people keep the hours by their own day. G.Vg.gotoDoor and G.Vg.goIn ask it: refused, the errand
//                       ends at the door. Out, everyone may always go
//   P.recusado(v)       the last door v was refused at, within a quarter of a minute: { b, id, nome, t, afazer } — whose rule (nome), and
//                       what they came for —, or null: the porter who answers, the guard who comes to see, the one who waits and tries again
//   P.soleira(b)        who stands at the way in outside, near enough to go in: the porter's and the guard's; the nearest first
//   P.cela(v)           the prisoner's cell: { sala, porta, leito } — or null: held in no cell, or not a prisoner
//   P.presos(b)         the prisoners behind its bars now, each with their cell: [{ v, sala, porta, leito }] — the gaoler's round
//
// To say what a door is, as a trade's rule — the porter holds the door open in the hours of the audience, the gaoler locks a
// grating, the thief's work leaves a door forced till it is mended:
//   P.regra('nome-da-regra', fn)   fn(b, d, v) → 'aberta' | 'fechada' | 'trancada' | 'arrombada' | null (nothing to say) — d is one of
//                       P.lista's plan doors { id, outer, kind, rooms }; v, when it is asked for someone who would go through
//                       (P.pode), that one: the porter's 'aberta' to who was called, 'trancada' to the others —, and nobody when
//                       the door itself is asked. Pure: read what your own operation wrote in the world's step (your field, in
//                       your save hook), never a chance. One name, one rule; the first with something to say is heard, in the
//                       order they were registered — one that throws says nothing, counts in G.modErr, and the others are heard.
//                       'arrombada' comes before everything but the fire; the others, after who is passing, the bar of the war,
//                       and what a hand did to that door today (In.useDoor). Whoever is on the inner side is never locked in: 'trancada' is heard as 'fechada' while one with no key,
//                       not a prisoner, is behind that door (rule 440's own)
//
// To walk through them: G.Vg.goIn, G.Vg.endTask (villagers.js, «the world through the door»): the doors of the way open for who
// walks and shut behind them, in the view and for the body, with nothing asked here.
(function (G) {
  'use strict';
  const P = G.Portas = {}; const In = G.Interiors, Vg = G.Vg; const TILE = 4; // (the metres of a tile: G.Space.TILE, which the world's files do not wait for)
  P.TILE = TILE;
  P.ANTES = 1.1; P.DEPOIS = 0.9; // (metres before and after the doorway at which a leaf is open for who walks through: an arm's reach, and clear of its swing)

  // ------------------------------ the doors of a walk ------------------------------
  // (a door's middle on its wall and the wall's own line, metres of the lot)
  P.ponto = function (p, d) { const w = p.walls[d.wall]; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; const tx = (w.b[0] - w.a[0]) / L, tz = (w.b[1] - w.a[1]) / L; return { x: w.a[0] + tx * d.at, z: w.a[1] + tz * d.at, tx, tz, lv: w.lv }; };
  // the doors a way crosses, in its order: pts are [x, z, lv] in the metres of the lot — [{ id, d }], the metres along it. One of
  // the outer walls counts too (the way in itself is where a way begins)
  P.cruza = function (p, pts) {
    const out = []; let m = 0;
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], c = pts[i]; const dx = c[0] - a[0], dz = c[1] - a[1], len = Math.hypot(dx, dz);
      if (len > 1e-6 && (a[2] || 0) === (c[2] || 0)) for (const d of p.doors) {
        if (d.kind === 'vao') continue; const q = P.ponto(p, d); if ((q.lv || 0) !== (a[2] || 0)) continue;
        const nx = -q.tz, nz = q.tx; const s0 = (a[0] - q.x) * nx + (a[1] - q.z) * nz, s1 = (c[0] - q.x) * nx + (c[1] - q.z) * nz; if ((s0 > 0) === (s1 > 0)) continue;
        const k = s0 / (s0 - s1); const u = (a[0] + dx * k - q.x) * q.tx + (a[1] + dz * k - q.z) * q.tz; if (Math.abs(u) > d.w / 2 + 0.2) continue;
        if (!out.some(o => o.id === d.id && Math.abs(o.d - m - len * k) < 0.5)) out.push({ id: d.id, d: m + len * k });
      }
      m += len;
    }
    out.sort((a, c) => a.d - c.d); return out;
  };
  // (each walk's own doors, found once: the plan's way of it — to the door of the building or from it, or between two places)
  const feitos = new WeakMap();
  function portasDe(w, b) {
    let r = feitos.get(w); if (r) return r;
    const p = In.plan(b); const way = !p || !p.ok || !p.doors.some(d => !d.outer && d.kind !== 'vao') ? null : w.out ? In.pathIn(b, w.from) : In.pathIn(b, w.to, w.from || null);
    r = { len: way ? way.len : 0, L: way ? P.cruza(p, way.pts) : [] };
    if (w.out && way) { r.L = r.L.map(q => ({ id: q.id, d: way.len - q.d })).reverse(); } // (out: the same way, from its other end)
    feitos.set(w, r); return r;
  }
  // (what is left of the way, in its own metres: the share of the walk's time that is left — of the whole walk, w.m, one made to run half way too. The
  // line of a way is pulled straight and the world's metres go by the floor's squares: taken for the same, a door of the first steps was
  // behind one before they began, and never opened for them, L-2289)
  const resta = (w, len, s) => len * G.clamp((s === undefined ? w.until - G.S.clock : s) * w.pace / (w.m || len || 1), 0, 1);
  const onde = (w, r) => r.len - resta(w, r.len);
  // (the point of the way one is at now: the plan's way of the walk, kept with it — of any building, a door inside or none —, cut at the
  // metres walked)
  const linhas = new WeakMap();
  P.em = function (v) {
    const w = Vg.wayIn(v); const b = w && G.S.buildings.get(w.b); if (!b || !(w.out ? w.from : w.to)) return null;
    let q = linhas.get(w); if (!q) { const way = w.out ? In.pathIn(b, w.from) : In.pathIn(b, w.to, w.from || null); linhas.set(w, q = { way }); } if (!q.way) return null;
    const P0 = q.way.pts, left = resta(w, q.way.len); let m = w.out ? left : q.way.len - left; // (out: the same way, from its other end)
    for (let i = 1; i < P0.length; i++) {
      const a = P0[i - 1], c = P0[i], up = a[2] !== c[2], d = Math.hypot(c[0] - a[0], c[1] - a[1], up ? In.plan(b).levels.reduce((h, l) => h + (l.lv === c[2] ? l.y : l.lv === a[2] ? -l.y : 0), 0) : 0);
      if (m > d) { m -= d; continue; } const k = d > 0 ? m / d : 0; if (up) return { b, lv: k < 0.5 ? a[2] : c[2], x: k < 0.5 ? a[0] : c[0], z: k < 0.5 ? a[1] : c[1] }; // (on a flight: the nearer end of it)
      return { b, lv: a[2] || 0, x: r2(a[0] + (c[0] - a[0]) * k), z: r2(a[1] + (c[1] - a[1]) * k) };
    }
    const e = P0[P0.length - 1]; return { b, lv: e[2] || 0, x: e[0], z: e[1] };
  };
  const r2 = x => Math.round(x * 100) / 100;
  P.caminho = function (v) {
    const w = Vg.wayIn(v); const b = w && G.S.buildings.get(w.b); if (!b) return null; const r = portasDe(w, b); const k = (w.m || r.len) / (r.len || 1), x0 = r.len - resta(w, r.len, w.s); // (k: the world's metres in one of the line's)
    return { b: w.b, out: w.out, until: w.until, portas: r.L.filter(q => q.d >= x0 - 0.01).map(q => ({ id: q.id, d: (q.d - x0) * k, t: w.until - (r.len - q.d) * k / w.pace })) };
  };
  // who goes through a door this moment: from ANTES metres before it to DEPOIS past it. The way in is one's from the first step to the
  // last (In.passage: the door of the street stays open for the whole walk, D-766)
  P.passa = function (b, id) {
    const out = []; const p = In.plan(b); const e = p && p.entrance;
    for (const v of In.insideOf(b.id)) {
      const w = Vg.wayIn(v); if (!w) continue; if (e && e.door === id) { if (In.passage(v)) out.push(v); continue; }
      const r = portasDe(w, b); if (!r.L.length) continue; const x = onde(w, r);
      if (r.L.some(q => q.id === id && x > q.d - P.ANTES && x < q.d + P.DEPOIS)) out.push(v);
    }
    return out;
  };

  // ------------------------------ what a trade says of a door ------------------------------
  const REGRAS = []; const PODE = { aberta: 1, fechada: 1, trancada: 1, arrombada: 1 };
  P.regraErr = []; // (what was refused: the same name twice, a word that is no state — the guard of the proofs)
  P.regra = function (nome, fn) {
    if (typeof nome !== 'string' || !nome || typeof fn !== 'function' || REGRAS.some(r => r.nome === nome)) { P.regraErr.push(String(nome)); return false; }
    REGRAS.push({ nome, fn }); return true;
  };
  P.semRegra = nome => { const i = REGRAS.findIndex(r => r.nome === nome); if (i >= 0) REGRAS.splice(i, 1); }; // (the proofs': the rule goes)
  P.regras = () => REGRAS.map(r => r.nome);
  // (what the trades say of this door now, for In.doorState — or of it for someone, v: { state, nome } or null. A rule that throws is one
  // trade's error, not every door's: it counts in G.modErr, and the others are heard — as G.linger's, D-1035)
  P.diz = function (b, d, v) {
    for (const r of REGRAS) { let s = null; G.tryRun('Porta: ' + r.nome, () => { s = r.fn(b, d, v || null); }); if (!s) continue; if (!PODE[s]) { if (!P.regraErr.includes(r.nome)) P.regraErr.push(r.nome); continue; }
      return { state: s === 'trancada' && !v && atras(b, d) ? 'fechada' : s, nome: r.nome }; } // (of the door; to one who would come in, the rule's own word)
    return null;
  };
  // may one go in by a door (D-1045)
  P.pode = function (v, b, id) {
    if (!REGRAS.length || !v || !b || !b.ip) return true; const p = In.plan(b); if (!p || !p.ok) return true;
    if (id === undefined || id === null) { if (!p.entrance) return true; id = p.entrance.door; } const d = p.doors[id]; if (!d || d.kind === 'vao') return true;
    if (v.jail === b.id || In.keyed(v, b) || In.handAt(b, id)) return true; const s = P.diz(b, d, v); return !s || s.state !== 'trancada';
  };
  P.dona = (v, b, id) => { const p = In.plan(b); const d = p && p.doors[id === undefined || id === null ? (p.entrance || {}).door : id]; const s = d && P.diz(b, d, v); return s ? s.nome : ''; };
  // (the first door locked against one on the way inside to a place, from another or from the way in: { id, nome } or null)
  P.barra = function (v, b, to, from) {
    if (!REGRAS.length) return null; const p = In.plan(b); if (!p || !p.ok || !p.doors.some(d => !d.outer && d.kind !== 'vao')) return null; const w = In.pathIn(b, to, from || null); if (!w) return null;
    for (const q of P.cruza(p, w.pts)) if (!p.doors[q.id].outer && !P.pode(v, b, q.id)) return { id: q.id, nome: P.dona(v, b, q.id) }; return null;
  };
  P.recusado = v => { const r = v ? Vg.negados.get(v.id) : null; return r && G.S.clock - r.t < 15 && G.S.clock >= r.t ? r : null; };
  // (one who would be locked in: free, with no key, on the inner side — of an outer door, the building; of an inner one, a room it is the only door of)
  function atras(b, d) {
    if (d.outer) return In.guestIn(b); const p = In.plan(b); if (!p) return false;
    const fundo = d.rooms.filter(r => typeof r === 'number' && p.doors.filter(o => o.rooms.includes(r)).length === 1); if (!fundo.length) return false;
    for (const v of In.insideOf(b.id)) { if (v.jail || v.captive || In.keyed(v, b)) continue; const s = P.sala(v); if (s && fundo.includes(s.id)) return true; }
    return false;
  }

  // ------------------------------ to read ------------------------------
  P.lista = function (b) {
    const p = b && b.ip ? In.plan(b) : null; if (!p || !p.ok) return [];
    return p.doors.map(d => { const q = P.ponto(p, d); const st = In.doorState(b, d.id) || { state: 'fechada', by: 'regra' }; const cel = d.rooms.find(r => typeof r === 'number' && p.rooms[r] && p.rooms[r].fn === 'cela');
      return { id: d.id, b: b.id, fora: !!d.outer, kind: d.kind, folha: d.kind !== 'vao', salas: d.rooms.slice(), entrada: !!p.entrance && p.entrance.door === d.id, lv: q.lv || 0, x: q.x, z: q.z, X: b.x + q.x / TILE, Y: b.y + q.z / TILE, state: st.state, by: st.by, cela: cel === undefined ? null : cel }; });
  };
  const salaEm = (p, lv, x, z) => p.rooms.find(m => !m.open && (m.lv || 0) === lv && x >= m.r[0] - 0.05 && x <= m.r[2] + 0.05 && z >= m.r[1] - 0.05 && z <= m.r[3] + 0.05) || p.rooms.find(m => (m.lv || 0) === lv && x >= m.r[0] - 0.05 && x <= m.r[2] + 0.05 && z >= m.r[1] - 0.05 && z <= m.r[3] + 0.05) || null;
  P.sala = function (v) {
    if (!v || !(v.inside > 0)) return null; const S = G.S; const b = S.buildings.get(v.inside); const p = b && b.ip ? In.plan(b) : null; if (!p || !p.ok) return null;
    if (S.avatar && S.avatar.id === v.id && !S.avatar.use) return salaEm(p, S.avatar.lv || 0, (v.x - b.x) * TILE, (v.y - b.y) * TILE);
    const m = P.em(v); if (m) return salaEm(p, m.lv, m.x, m.z); const q = In.placeOf(v); return q ? salaEm(p, q.lv || 0, q.x, q.z) : null;
  };
  P.destino = function (v) {
    const w = Vg.wayIn(v); if (!w) return P.sala(v); if (w.out) return 'rua'; const p = In.plan(G.S.buildings.get(w.b)); return p && p.ok && w.to ? salaEm(p, w.to.lv || 0, w.to.x, w.to.z) : null;
  };
  P.sozinha = function (b, sala) {
    const id = sala && typeof sala === 'object' ? sala.id : sala;
    for (const v of In.insideOf(b.id)) { if (v.sleeping || v.age < 2) continue; if (id === undefined || id === null) return false; const s = P.sala(v); if (s && s.id === id) return false; }
    return true;
  };
  P.chave = (v, b) => In.keyed(v, b);
  P.soleira = function (b) {
    const out = []; const [dx, dy] = Vg.door(b);
    for (const v of G.S.villagers.values()) { if (v.inside || v.aboard || v.ug || v.air || v.held || v.carried) continue; const d = Math.hypot(v.x - dx, v.y - dy); if (d <= Vg.IN_R) out.push([d, v]); }
    return out.sort((a, c) => a[0] - c[0] || a[1].id - c[1].id).map(q => q[1]);
  };
  P.cela = function (v) {
    if (!v || !v.jail || v.inside !== v.jail) return null; const b = G.S.buildings.get(v.jail); const q = b && In.placeOf(v); if (!q || !q.item) return null;
    const c = In.cells(b).find(o => o.bed === q.item); if (c && Vg.wayIn(v)) { const s = P.sala(v); if (!s || s.id !== c.room) return null; } // (still on the way to it: past its grating, or not yet)
    return c ? { sala: c.room, porta: c.door, leito: c.bed } : null;
  };
  P.presos = b => In.insideOf(b.id).filter(v => v.jail === b.id && (!Vg.wayIn(v) || P.cela(v))).map(v => Object.assign({ v }, P.cela(v) || { sala: null, porta: null, leito: null }));
})(window.G);
