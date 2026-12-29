'use strict';
// ============================================================
//  O passeio — the tour of the palaces (D-1241 to D-1243). Any
//  world with a palace standing can be walked through as an
//  exhibition: a small bar over the body's screen names the
//  palace one is at — its people, its town, who rules from it —,
//  steps to the one before and the one after, and to each of its
//  places (the façade, the hall of the throne, the council, the
//  audience, the banquet, the court, a chamber, the town's temple
//  dressed in the same art); and the film
//  shows it all by itself, the eye flying through each hall.
//   · Pa.sedes(): the palaces of this world, by people;
//   · Pa.lugares(b): the places of one, from its plan;
//   · Pa.ponto(b, id): where one stands to see a place, and the
//     way one looks (only read: the plan, the map of the feet);
//   · Pa.vai(k, id), Pa.visita(b, id): the god goes there;
//   · Pa.filme(on): the film — Pa.planos(b) its shots.
//   · Pa.revelacao(b, id): the first sight of a place — arriving
//     there by the tour, the eye flies through it once and comes
//     back behind the shoulders (D-1282); any key cuts it short;
//   · Pa.mapa(): the realm's map on the council's table (js/mapa3d.js):
//     the eye goes down to it and stays until a key (D-1308);
//   · Pa.entra(o): the exhibition opened through a throne of the
//     opening (js/abertura.js, D-1079): under the photograph of a hall,
//     the hall itself, the eye where the photograph was taken from
//     (Pa.daPorta) — and when it goes, on to the throne and back;
//   · Pa.segura(shot): the eye held still at a shot, for who measures
//     the machine there (js/medida.js, D-1078) — in a street full of
//     people (Pa.planoDaGente), in the open land (Pa.planoDaTerra).
//  Whose body: who rules from that seat, or one of the house, or
//  of the town (Possess.can) — the god goes from one to another as
//  from any body to another (Modes.switchTo), and its own hand
//  sets the body down at the place (Possess.pousa): nothing else
//  of the world is touched, and none of this draws on any chance.
//  The day and the night at a touch only in the exhibition world
//  (worlds/vitrine.js: G.mod('vitrine')), as the photo mode does; there
//  each place has its own hour of the day — the one the sun favours it
//  at —, and the sun lingers while one visits (D-1198).
// ============================================================
(function (G) {
  const Pa = G.Passeio = { on: false, k: 0, onde: 'fora' };
  const SEDE = /^(palacio|grande_palacio|palacio_colossal)$/;
  const ORDEM = ['egipcio', 'grego', 'romano', 'asteca', 'nordico', 'classico'];
  // (the places worth the walk, in the order one would show a house in; the rest of the plan — the kitchen, the guards — one finds on foot)
  const NOMES = { patio: 'Pátio', trono: 'Salão do trono', conselho: 'Conselho', audiencia: 'Audiência', banquete: 'Banquete', vestibulo: 'Vestíbulo', gabinete: 'Gabinete', tesouro: 'Tesouro', aposento: 'Aposentos', familia: 'Família', filhos: 'Quarto dos filhos', hospedes: 'Hóspedes' };
  const FRENTE = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  const TL = () => G.Space.TILE;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const povoDe = b => b.style || (b.ip && b.ip.c) || 'classico';

  // ------------------------------ the palaces, and their places ------------------------------
  const vestido = (b, fn) => !!(G.Sala3D && G.Sala3D.receita && G.Sala3D.receita(povoDe(b), fn)); // (its people's art has a recipe for it)
  // the rooms one lives in, behind the ones of state: on the walk only where the people's art dresses them; and the second pack of pieces some of
  // the rooms are drawn from, which comes when one of them is to be seen (D-1228)
  const VIVE = /^(gabinete|tesouro|familia|filhos|hospedes)$/;
  const grupo = (b, id) => (id === 'casa' ? 'casa' : id && G.Sala3D && G.Sala3D.grupo ? G.Sala3D.grupo(povoDe(b), id) : '');
  // the temple the tour goes to from a palace: its town's, dressed in its people's art — the largest, then the nearest
  Pa.templo = function (b) {
    let best = null, bs = 1e9; for (const t of G.S.buildings.values()) { if (t.type !== 'temple' || !t.built || t.set !== b.set || !G.Interiors.has(t) || !vestido(t, 'templo')) continue; const s = Math.hypot(t.x - b.x, t.y - b.y) - t.w * 1000 + t.id * 1e-6; if (s < bs) { bs = s; best = t; } }
    return best;
  };
  // the house of the people the tour shows after its palace (D-1282b): one of the same town, of the same people, with the picture composed for its door
  // (plan.quadro, D-1493) — a plain house before a hut or one of two floors, the nearest first, and one that lacks no piece of the picture; found once a world
  const casas = new Map(); const quadroDe = c => { const p = G.Space.planNow(c); return (p && p.quadro) || null; };
  Pa.casa = function (b) {
    const S = G.S; if (casas.has(b.id)) { const i = casas.get(b.id), c = S.buildings.get(i); if (!i || (c && c.built)) return i ? c : null; }
    const L = []; for (const c of S.buildings.values()) if (/^(house|hut|sobrado)$/.test(c.type) && c.built && c.set === b.set && povoDe(c) === povoDe(b) && G.Interiors.has(c)) L.push([Math.hypot(c.x - b.x, c.y - b.y) + (c.type === 'house' ? 0 : 60), c.id, c]);
    let best = null; for (const [, , c] of L.sort((p, q) => p[0] - q[0] || p[1] - q[1]).slice(0, 12)) { const q = quadroDe(c); if (!q) continue; if (!q.falta.length) { best = c; break; } best = best || c; }
    casas.set(b.id, best ? best.id : 0); return best;
  };
  // (on the sill of its street door, looking in: where who comes stops)
  function soleira(c) {
    const p = G.Space.planNow(c), e = p && p.entrance; if (!e) return null; const f = FRENTE[p.side] || FRENTE.S, C = G.Interiors.CELL, lv = p.entryLv || 0, x0 = e.x - f[0] * 0.35, z0 = e.z - f[1] * 0.35; let at = null, bd = 1e9;
    for (const m of p.rooms) if (m.lv === lv) for (let z = m.r[1] + 0.3; z < m.r[3] - 0.2; z += 0.1) for (let x = m.r[0] + 0.3; x < m.r[2] - 0.2; x += 0.1) { const d = Math.hypot(x - x0, z - z0); if (d < bd && G.Interiors.cell(c, lv, x, z) === C.FLOOR) { bd = d; at = [x, z]; } }
    return at && { b: c.id, x: at[0], z: at[1], lv, yaw: Math.atan2(-f[1], -f[0]) };
  }
  // (and the body two steps in, straight on from the sill as far as the floor goes free: on the sill itself its own back, a foot from the eye, was all one saw of
  // a room of three metres)
  function dentro(c) {
    const at = soleira(c); if (!at) return null; const C = G.Interiors.CELL, dx = Math.cos(at.yaw), dz = Math.sin(at.yaw), livre = s => [-0.25, 0, 0.25].every(u => G.Interiors.cell(c, at.lv, at.x + dx * s - dz * u, at.z + dz * s + dx * u) === C.FLOOR);
    let s = 0; while (s < 1.3 && livre(s + 0.1) && livre(s + 0.45)) s += 0.1; return Object.assign({}, at, { x: at.x + dx * s, z: at.z + dz * s });
  }
  // (and who opens it: a grown one of the house, who is home before who is out; else whoever the palace gives)
  function morador(c) {
    let m = null, ms = 9; for (const v of G.S.villagers.values()) { if (v.home !== c.id || !G.Vg.grown(v) || !G.Possess.can(v).ok || !G.Vg.canSend(v)) continue; const s = (v.inside === c.id ? 0 : 1) + (v.carry && v.carry.n > 0 ? 2 : 0); if (s < ms || (s === ms && v.id < m.id)) { ms = s; m = v; } }
    return m;
  }
  Pa.sedes = function () {
    const S = G.S; if (!S || !S.buildings) return []; const L = [];
    for (const b of S.buildings.values()) if (b.built && SEDE.test(b.type) && G.Interiors.has(b)) L.push(b);
    const o = b => { const k = ORDEM.indexOf(povoDe(b)); return (k < 0 ? ORDEM.length : k) + (vestido(b, 'trono') ? 0 : 100); }; // (the ones dressed in their people's art first)
    return L.sort((a, b) => o(a) - o(b) || a.w - b.w || a.id - b.id);
  };
  Pa.nome = function (b) {
    const C = G.CIVS[povoDe(b)]; const n = G.BDEF[b.type].name; const set = G.S.settlements.get(b.set);
    return { titulo: C ? `${n} ${C.sing[0].toLowerCase()}` : `${n} das primeiras cidades`, cidade: set ? set.name : '' };
  };
  const salaDe = (p, id) => { const L = p.rooms.filter(m => m.fn === id); return L.sort((a, c) => (c.r[2] - c.r[0]) * (c.r[3] - c.r[1]) - (a.r[2] - a.r[0]) * (a.r[3] - a.r[1]) || a.id - c.id)[0] || null; };
  Pa.lugares = function (b) {
    const p = G.Space.planNow(b); const L = [{ id: 'fora', nome: 'Fachada' }]; if (!p) return L;
    for (const id in NOMES) if (salaDe(p, id) && (!VIVE.test(id) || vestido(b, id))) L.push({ id, nome: NOMES[id] });
    if (Pa.templo(b)) L.push({ id: 'templo', nome: 'Templo' }); if (Pa.casa(b)) L.push({ id: 'casa', nome: 'Casa do povo' }); return L;
  };
  // a room in its own frame: the origin the middle of its floor (world metres), ez toward the street, ex across, its size
  Pa.quadro = function (b, p, m) {
    const ez = FRENTE[p.side] || FRENTE.S, ex = [ez[1], -ez[0]], r = m.r, l = p.levels.find(q => q.lv === m.lv) || { y: 0, h: 3 }; const T = TL();
    const w = r[2] - r[0], d = r[3] - r[1]; const o = [b.x * T + (r[0] + r[2]) / 2, G.Space.plinth(b).y0 + l.y, b.y * T + (r[1] + r[3]) / 2];
    const pt = (x, y, z) => [o[0] + ex[0] * x + ez[0] * z, o[1] + y, o[2] + ex[1] * x + ez[1] * z];
    const loc = (x, z) => { const dx = b.x * T + x - o[0], dz = b.y * T + z - o[2]; return [dx * ex[0] + dz * ex[1], dx * ez[0] + dz * ez[1]]; };
    return { o, ex, ez, W: Math.abs(w * ex[0] + d * ex[1]), D: Math.abs(w * ez[0] + d * ez[1]), H: l.h, pt, loc };
  };
  // what a room is looked at for: its throne, its table, its bed — else its middle
  const FOCO = { trono: /^trono/, conselho: /^mesa/, audiencia: /^(trono|cadeira|mesa)/, banquete: /^(leito|mesa|triclinio)/, aposento: /^(cama|leito)/, gabinete: /^mesa/, tesouro: /^(arca|cofre|estante)/, familia: /^mesa/, filhos: /^(cama|berco)/, hospedes: /^cama/ };
  // (the place of honour first: a feast is looked at for who gives it, not for the couch at its side — L-2329d)
  function foco(p, m) {
    const re = FOCO[m.fn]; let best = null, ba = 0;
    if (re) for (const it of p.items) if (it.room === m.id && it.r && re.test(it.kind)) { const a = (it.r[2] - it.r[0]) * (it.r[3] - it.r[1]) * (it.papel === 'honra' ? 9 : 1); if (a > ba) { ba = a; best = it; } }
    return best ? { x: (best.r[0] + best.r[2]) / 2, z: (best.r[1] + best.r[3]) / 2, it: best } : { x: (m.r[0] + m.r[2]) / 2, z: (m.r[1] + m.r[3]) / 2, it: null };
  }
  // (the open land near a town — the measure's —: a step of free ground with no house near it, and the way from there with the most trees and water before the eye)
  function campo(b) {
    const S = G.S, W = G.W, V = Math.PI * 2; let best = null, bs = 0;
    for (let r = 14; r <= 47; r += 3) for (let a = 0; a < 24; a++) {
      const x = Math.floor(b.x + b.w / 2 + Math.cos(a / 24 * V) * r), y = Math.floor(b.y + b.w / 2 + Math.sin(a / 24 * V) * r); if (!W.inb(x, y) || !W.walkableXY(x + 0.5, y + 0.5)) continue; const i = W.idx(x, y); if (S.wall[i] || S.treeAt[i] || W.isWater(i)) continue;
      let casa = false; for (let dy = -4; dy <= 4 && !casa; dy++) for (let dx = -4; dx <= 4; dx++) if (W.inb(x + dx, y + dy) && (S.occ[W.idx(x + dx, y + dy)] || S.wall[W.idx(x + dx, y + dy)])) { casa = true; break; } if (casa) continue;
      for (let g = 0; g < 16; g++) { const yaw = g / 16 * V; let s = 0; for (let d = 2; d <= 26; d += 1.5) for (const l of [-0.5, -0.25, 0, 0.25, 0.5]) { const tx = Math.floor(x + 0.5 + Math.cos(yaw + l) * d), ty = Math.floor(y + 0.5 + Math.sin(yaw + l) * d); if (!W.inb(tx, ty)) { s -= 0.5; continue; } const j = W.idx(tx, ty); s += S.treeAt[j] ? 1 : W.isWater(j) ? 0.6 : S.occ[j] ? -0.5 : 0; }
        if (s > bs) { bs = s; best = { x: x + 0.5, y: y + 0.5, yaw }; } } }
    return best;
  }
  // where one stands to see a place, and the way one looks (yaw: the body's, the world's plane). The façade: out before the entrance, as
  // far as the front asks and nothing built in between; the throne's hall: by the way in, on the throne's own axis; another room: the free
  // place of it farthest from what it is looked at for. And with room behind the shoulders, where the eye stands: against the wall of the
  // way in, or with a house at the back, the eye was thrown into the neck and the head filled the picture (L-2623)
  // (lado: the throne's hall alone — so many metres aside of its axis, to the right of who looks at the throne, instead of on it: → lado, the ones it found; eixo, the way the axis looks)
  Pa.ponto = function (b, id, lado) {
    if (id === 'terra') return campo(b);
    if (id === 'templo') { const t = Pa.templo(b); return t ? Pa.ponto(t, 'fora') : null; } if (id === 'casa') { const c = Pa.casa(b); return c ? dentro(c) : null; }
    const p = G.Space.planNow(b); if (!p) return null; const T = TL(), n = b.w * T; const f = FRENTE[p.side] || FRENTE.S;
    if (id === 'fora') {
      const S = G.S, W = G.W; const cx = b.x * T + n / 2, cz = b.y * T + n / 2; let best = null, bs = 1e9; const alvo = n * 0.62 + 5;
      const livre = (X, Z) => { const x0 = cx + f[0] * n / 2, z0 = cz + f[1] * n / 2, d = Math.hypot(X - x0, Z - z0), k = Math.ceil(d / 1.5); let c = 0;
        for (let i = 1; i < k; i++) { const tx = Math.floor((x0 + (X - x0) * i / k) / T), ty = Math.floor((z0 + (Z - z0) * i / k) / T); if (!W.inb(tx, ty)) return 9; const i0 = W.idx(tx, ty), q = S.occ[i0]; if (S.wall[i0]) c++; if (q && q !== b.id) { const o = S.buildings.get(q); if (o && !/^(square|road|well|farm|garden)$/.test(o.type)) c++; } } return c; };
      // (what stands on a tile: a building, or the town's own wall — the exhibition's Egyptian town had raised one at the visitor's back, and the eye was in it: L-2672)
      const cheia = (X, Z) => { const tx = Math.floor(X / T), ty = Math.floor(Z / T); if (!W.inb(tx, ty) || S.wall[W.idx(tx, ty)]) return 1; const q = S.occ[W.idx(tx, ty)], o = q && S.buildings.get(q); return o && !/^(square|road|well|farm|garden)$/.test(o.type) ? 1 : 0; };
      // (the eye has a width, and it looks over a shoulder: a hand from a wall that runs along beside the body, it was in the wall — L-2623)
      const costas = (X, Z) => { const dx = X - cx, dz = Z - cz, q = Math.hypot(dx, dz) || 1, ux = dx / q, uz = dz / q; let c = 0; for (const r of [0, 1.2, 2.4, 3.6, 4.6]) if ([-0.9, 0, 0.9].some(l => cheia(X + ux * r - uz * l, Z + uz * r + ux * l))) c++; return c; };
      // (and a house beside the body, or between it and the front at the side of the look, takes half of a wide screen: the open side of a street before the
      // side along its walls — L-2632)
      const lados = (X, Z) => { const dx = X - cx, dz = Z - cz, q = Math.hypot(dx, dz) || 1, ux = dx / q, uz = dz / q; let c = 0; for (const r of [4.5, 2.5, 0.5, -1.5, -4]) for (const l of [-3.8, -2, 2, 3.8]) if (cheia(X + ux * r - uz * l, Z + uz * r + ux * l)) c++; return c; };
      for (let d = 3; d <= n * 1.1 + 12; d += 1) for (let s = -8; s <= 8; s += 1) {
        const X = cx + f[0] * (n / 2 + d) - f[1] * s, Z = cz + f[1] * (n / 2 + d) + f[0] * s; const x = X / T, y = Z / T;
        if (!W.inb(Math.floor(x), Math.floor(y)) || !W.walkableXY(x, y)) continue; const sc = Math.abs(d - alvo) + Math.abs(s) * 0.7 + livre(X, Z) * 6 + costas(X, Z) * 4 + lados(X, Z) * 1.2; if (sc < bs) { bs = sc; best = { x, y, yaw: Math.atan2(cz - Z, cx - X) }; } }
      return best;
    }
    const m = salaDe(p, id); if (!m) return null; const C = G.Interiors.CELL; const lv = m.lv;
    // (a small room of beds all alike: looked at toward the bed that leaves the most room behind the shoulders and the longest look — toward the first of
    // them, the nearest, the children's room was seen from 1.4 m with the back on the wall: L-2486)
    const F0 = foco(p, m), alvos = [F0]; if (/^(filhos|hospedes)$/.test(id) && F0.it) for (const it of p.items) if (it !== F0.it && it.room === m.id && it.kind === F0.it.kind) alvos.push({ x: (it.r[0] + it.r[2]) / 2, z: (it.r[1] + it.r[3]) / 2, it });
    const livre = (x, z) => { for (const [dx, dz] of [[0, 0], [0.35, 0], [-0.35, 0], [0, 0.35], [0, -0.35]]) if (G.Interiors.cell(b, lv, x + dx, z + dz) !== C.FLOOR) return false; const ins = G.Space.indoor(b.x * T + x, b.y * T + z, lv, b.id); return !!(ins && ins.b === b && ins.walk && ins.shell); };
    let best = null, bs = -1e9; const r = m.r;
    // (the metres of the room behind one who looks at it from there, and the ones the eye asks: a third of the room at most)
    const costas = (x, z, F) => { const dx = x - F.x, dz = z - F.z, q = Math.hypot(dx, dz); if (q < 1e-3) return 0; const ux = dx / q, uz = dz / q; return Math.min(ux > 1e-6 ? (r[2] - x) / ux : ux < -1e-6 ? (r[0] - x) / ux : 99, uz > 1e-6 ? (r[3] - z) / uz : uz < -1e-6 ? (r[1] - z) / uz : 99); };
    const quer = Math.min(id === 'trono' ? 3 : 2.3, Math.hypot(r[2] - r[0], r[3] - r[1]) * 0.3);
    for (let z = r[1] + 0.45; z <= r[3] - 0.45; z += 0.25) for (let x = r[0] + 0.45; x <= r[2] - 0.45; x += 0.25) for (const F of alvos) {
      const dx = x - F.x, dz = z - F.z, along = dx * f[0] + dz * f[1], side = Math.abs(dx * f[1] - dz * f[0] - (lado || 0));
      const sc = (id === 'trono' ? along - side * 3 : Math.hypot(dx, dz)) - Math.max(0, quer - costas(x, z, F)) * (id === 'trono' ? 2.2 : 1.3); if (sc <= bs || !livre(x, z)) continue; bs = sc; best = { b: b.id, x, z, lv, yaw: Math.atan2(F.z - z, F.x - x) }; }
    if (best && lado) { best.lado = (best.x - F0.x) * f[1] - (best.z - F0.z) * f[0]; best.eixo = Math.atan2(-f[1], -f[0]); } return best;
  };
  // whose body the god lives there: who rules from the seat; else one of its house, else the nearest grown one of the town who can be lived
  // and sent (nobody in the middle of a work, a voyage, a sickbed) — of those, one with nothing in the arms nor on the back: a builder's load
  // of wood stood between the eye and the front (L-2621), a gatherer's basket over the hall (L-2623) —; else the body of now
  Pa.corpo = function (b, id) {
    if (id === 'casa') { const c = Pa.casa(b), v = c && morador(c); if (v) return v; }
    const S = G.S, me = G.Possess.body(); const pode = v => !!v && v.age >= 16 && ((me && v.id === me.id) || G.Possess.can(v).ok);
    const l = G.Casa && G.Casa.lordOf ? G.Casa.lordOf(b) : null; if (pode(l)) return l; if (me && me.set === b.set) return me;
    const nada = v => { const H = G.Inv ? G.Inv.held(v) : null; return H && H.costas ? 5e4 : 0; };
    let best = null, bd = 1e9; for (const v of S.villagers.values()) { if (v.set !== b.set || !pode(v) || !G.Vg.canSend(v)) continue; const d = (v.home === b.id ? 0 : 1e4) + (v.carry && v.carry.n > 0 ? 1e5 : 0) + nada(v) + Math.hypot(v.x - b.x, v.y - b.y); if (d < bd || (d === bd && v.id < best.id)) { bd = d; best = v; } }
    return best || me;
  };

  // ------------------------------ going there ------------------------------
  let card = null, bar = null, sheet = null, leg = null, sigBar = '', tCard = 0, chegou = null, vem = null, tArte = 0, topo = '', pe = ''; const vistos = new Set(); // (vistos: the places seen for the first time already, this session's)
  // (what the picture waits for behind the title: the people's art loaded, the front — or the rooms — dressed in it, and the light of the
  // building's rooms baked: a few seconds at most, the switch's own limit)
  // (a people whose art is not made yet, or did not come, is not waited for: every place of its palace stood nine seconds in the dark — L-2622)
  const arte = (b, id) => { const N = G.Nobre3D; if (!N || !N.estado) return 'sem'; const e = N.estado(povoDe(b)), g = e === 'pronta' ? grupo(b, id) : ''; return g ? N.estado(povoDe(b), g) : e; }; // (id: the place; its own pack after the first)
  const VEM = 30; // (s: how long the dark, or the god's view, waits for an art on its way — a page just opened brings it from the net)
  // (dressed: the first sight of Mênfis's palace flew before a bare front, and the art came over it a moment later — L-2624. Behind the dark the
  // work goes at FOLGA times its pace: nobody sees those frames)
  const FOLGA = 8, FAZ = 9; let escuro = false;
  const vestindo = (b, id) => { if (id === 'terra' || arte(b, id) !== 'pronta') return false; const Fa = G.Fachada3D, Sa = G.Sala3D; if (id === 'fora' || id === 'templo') { const a = id === 'templo' ? Pa.templo(b) : b; return !!(a && Fa && Fa.pronta && !Fa.pronta(a)); } if (id === 'casa') { const c = Pa.casa(b), p = c && G.Space.planNow(c); return !!(p && Sa && Sa.pronta && !Sa.pronta(c, p)); } const p = G.Space.planNow(b); return !!(p && Sa && Sa.pronta && !Sa.pronta(b, p, id)); };
  const espera = (b, id) => { const LZ = G.Luz3D; if (arte(b, id) === 'vindo' || vestindo(b, id)) return true; const d = id === 'casa' && Pa.casa(b) ? Pa.casa(b).id : b.id, q = LZ && LZ.state && G.Possess.body() && G.Possess.body().inside === d ? LZ.state(d) : null; return !!(q && (!q.sig || q.jsig)); };
  // (behind a photograph, which was taken of the whole hall, the furniture's packs and what of the insides is still being made are waited for too; and the palace's front, whose
  // lattice stands in the hall's windows — L-2319aj)
  const inteiro = b => { const P = G.Movel3D && G.Movel3D.packs ? G.Movel3D.packs() : null, Fa = G.Fachada3D; return !(P && (P.busy || P.queue.length)) && !(G.Build3D.emObra && G.Build3D.emObra()) && !(Fa && Fa.pronta && !Fa.pronta(b)); };
  // (the longest it waits: for an art on its way, VEM; from when it came, FAZ more for the dressing — k times both behind a photograph, which one looks at)
  const prazo = (b, id, k) => { let t0 = -1, veio = -1; return () => { const t = G.Modes.t; if (t0 < 0 || t < t0) { t0 = t; veio = -1; } if (arte(b, id) === 'vindo') { veio = -1; return VEM * k; } if (veio < 0) veio = t - t0; return veio + FAZ * k; }; };
  // (the first sight of a place is of the place: until the body takes a step there, the screen says nothing of what the hands would take — no card
  // of the E, no gold round a chair: on the phone the two covered a third of the room one had come to see, L-2485)
  let posto = null;
  Pa.quieto = () => { if (!Pa.on || !posto) return false; const p = G.Avatar.pos(); if (!p) return true; if (posto === 'vem') { if (!escuro && G.Modes.inc()) posto = { X: p.X, Z: p.Z }; return true; } if (Math.hypot(p.X - posto.X, p.Z - posto.Z) > 0.25) posto = null; return !!posto; };
  Pa.vai = function (k, id, o) {
    const L = Pa.sedes(); if (!L.length) return false; k = ((k % L.length) + L.length) % L.length; const b = L[k]; id = id || 'fora';
    let at = Pa.ponto(b, id, o && o.lado); if (!at && id !== 'fora') { id = 'trono'; at = Pa.ponto(b, id); } if (!at) { id = 'fora'; at = Pa.ponto(b, id); } if (!at) return false;
    const v = Pa.corpo(b, id); if (!v) return false;
    if (filme && filme.um) solta(); const outro = Pa.on !== true || L[Pa.k] !== b || (o && o.titulo);
    // (the body beside what one looks at, not before it: the eye turned a little past it, and less tilted — the walls and the ceiling in the picture)
    const rua = id === 'fora' || id === 'templo' || id === 'terra'; at.olhar = at.yaw + (rua || id === 'casa' ? 0 : 0.15); at.tomba = rua ? 0.16 : 0.1; if (at.lado) { at.olhar = at.eixo; at.ombro = -at.lado; } // (out of a photograph: the eye on the hall's own axis, as the photograph was, and the body beside it)
    at.antes = () => { amanhece(b, id); if (o && o.antes) o.antes(); }; at.espera = () => { const q = espera(b, id) || (!!o && !!o.direto && !inteiro(b)); escuro = q; return q; }; at.limite = prazo(b, id, o && o.direto ? 4 : 1); at.chega = () => { escuro = false; if (o && o.chega) { titulo(null); o.chega(); } else if (revela(b, id) && outro) { if (!card || card.classList.contains('hidden')) titulo(b); tCard = -1.8; } else titulo(null); };
    const M3 = G.Modes;
    if (M3.state === 'INC') { if (outro) titulo(b); if (!M3.switchTo(v, at)) { titulo(null); return false; } }
    else if (o && o.direto) { if (!M3.direto(v, at)) return false; } // (behind a photograph: no flight, no dark)
    else if (M3.state === 'GOD') { if (!M3.enter(v, at)) return false; chegou = () => { if (!espera(b, id)) { at.chega(); return; } titulo(b); M3.cortina(at); }; } // (the flight down from the god's view: once the eye is in the body — and the dark again, under the title, while the front is dressed)
    else return false;
    Pa.on = true; Pa.k = k; Pa.onde = id; Pa.b = b.id; Pa.at = at; sigBar = ''; posto = 'vem'; fina = !!(o && o.direto); if (!fina) entrega();
    if (G.Nobre3D && G.Nobre3D.want) { const nx = L[(k + 1) % L.length], N = G.Nobre3D, pv = povoDe(b); N.want(pv); if (!rua) for (const g of new Set(Pa.lugares(b).map(q => grupo(b, q.id)))) if (g) N.want(pv, g); if (nx !== b) N.want(povoDe(nx)); } // (once inside, the rooms one lives in; and the next one's art on its way)
    return true;
  };
  Pa.visita = function (b, id) { const k = Pa.sedes().indexOf(b); return k >= 0 && Pa.vai(k, id); };
  Pa.comeca = function () { const L = Pa.sedes(); if (!L.length) { G.IncUI && G.Modes.is('INC') ? G.IncUI.toast('Nenhum palácio de pé neste mundo.') : G.UI.notice('Nenhum palácio de pé neste mundo ainda.', 'eye'); return false; }
    // (from the god's view the flight waits for the first people's art: the front seen from the air already dressed. The god is told; asked
    // again, it leaves at once)
    if (!vem && G.Modes.god && G.Modes.god() && arte(L[0]) === 'vindo') { const eu = vem = { n: 0 }; G.UI.notice(`${Pa.nome(L[0]).titulo}: trazendo a arte do palácio…`, 'eye');
      const olha = () => { if (vem !== eu) return; if (G.Main.mode !== 'game' || !G.Modes.god()) { vem = null; return; } const M = Pa.sedes(); if (!M.length || arte(M[0]) !== 'vindo' || ++eu.n > VEM * 4) { vem = null; if (M.length) Pa.vai(0, 'fora'); } else setTimeout(olha, 250); }; setTimeout(olha, 250); return true; }
    vem = null; return Pa.vai(0, 'fora'); };
  Pa.fim = function () { Pa.on = false; if (filme) Pa.filme(false); desenha(); };
  Pa.vitrine = () => !!(G.S && G.mod('vitrine')); // (the exhibition world: the day and the night at a touch)
  Pa.noite = () => G.Ceu.sun(G.S.time).s < 0.02; // (by the sky's own sun: it rises at 23.6 h of the clock and sets at 17.6 — the early morning was called night)
  // the exhibition's day is each place's own (D-1198): the hour of the clock at which the sun is where that front, that room is seen best, chosen by
  // eye from photographs of every place through the day — and there the sun hardly walks while one visits: a cause of the body (G.linger), the
  // exhibition's alone. The night is one for all
  const DIA = 9.5, NOITE = 21.6, SOL = {
    // (and in the rooms one lives in — D-1228 —, the hour at which the most of the sun comes in through their windows, measured: the study's desk before
    // noon, the Roman bedchamber at sunrise, the Greek one late; a room no sun ever reaches has the DIA)
    grego: { fora: 14.5, trono: 7, conselho: 4, templo: 3, banquete: 15.5, gabinete: 11.5, tesouro: 12, aposento: 13.5, familia: 13.5, hospedes: 4 },
    egipcio: { fora: 4, trono: 5, conselho: 14, templo: 14.5, gabinete: 11.5, tesouro: 11.5, aposento: 15 }, romano: { fora: 14.5, trono: 3.1, conselho: 14, templo: 14.5, banquete: 4.5, gabinete: 15, tesouro: 4.5, aposento: 3.2, hospedes: 2.5 },
    asteca: { fora: 14.5, trono: 5, conselho: 4, templo: 14.5, banquete: 15.5, gabinete: 11.5, tesouro: 11.5, aposento: 15 }, nordico: { fora: 4, trono: 16, conselho: 12, templo: 14.5, gabinete: 2.5, tesouro: 2.5 },
    classico: { fora: 13.5, trono: 2, conselho: 14, templo: 14.5, banquete: 4.5, gabinete: 15, tesouro: 5, aposento: 3.2, familia: 1.7, hospedes: 2.5 },
  };
  Pa.sol = (b, id) => ((b && SOL[povoDe(b)]) || {})[id] || DIA; Pa.PASSO = 0.04;
  function visita() { return !!Pa.on && Pa.vitrine(); }
  G.linger('passeio', () => Pa.PASSO, visita, true);
  // (h: the hour of the clock; without it, the day's turned into the night and back)
  // (the house being shown is lit by who shows it, every room of it: G.Atmos.salas)
  if (G.Atmos) G.Atmos.visita = b => !!Pa.on && (b.id === Pa.b || (Pa.onde === 'casa' && !!Pa.at && b.id === Pa.at.b));
  Pa.hora = function (h) { if (!Pa.vitrine()) return; G.S.time = (h >= 0 ? h : Pa.noite() ? Pa.sol(G.S.buildings.get(Pa.b), Pa.onde) : NOITE) / 24; if (G.Atmos && G.Atmos.flush) G.Atmos.flush(); sigBar = ''; };
  // (the hour lent to a scene of its own — js/gente-cena.js —, given back as it was, to the last figure: one hour in six, divided by twenty-four, falls a step beside: L-2894)
  Pa.relogio = function (t) { if (!Pa.vitrine()) return; G.S.time = t; if (G.Atmos && G.Atmos.flush) G.Atmos.flush(); sigBar = ''; };
  // (going to a place by day: its hour, behind the dark. And a house of the people is seen in the evening, its fire lit and the people home — SERAO, lent: the
  // next place has the day back, unless the night was asked for with the button)
  const SERAO = 20; let serao = false;
  const amanhece = (b, id) => { if (!Pa.vitrine() || (Pa.noite() && !serao)) return; serao = id === 'casa'; Pa.hora(serao ? SERAO : Pa.sol(b, id)); };
  Pa.vira = () => { serao = false; Pa.hora(); };
  const passo = d => { const L = Pa.lugares(G.S.buildings.get(Pa.b)); const i = L.findIndex(q => q.id === Pa.onde); Pa.vai(Pa.k, L[(i + d + L.length) % L.length].id); };
  G.worldHooks.push(() => { Pa.on = false; Pa.b = 0; casas.clear(); serao = false; filme = null; chegou = null; vem = null; escuro = false; vistos.clear(); calado = vemT = 0; fina = false; { const r = root(); if (r) r.classList.remove('ps-chega', 'ps-vem'); } if (G.Modes && G.Modes.olho === olho) G.Modes.olho = null; tela(false); titulo(null); });

  // ------------------------------ the film ------------------------------
  // the eye through a palace by itself: each shot a path — the eye, what it looks at, the lens — over its seconds, in the frame of a room or
  // of the building's front. A path that crosses something solid is moved to the side that is clear (Cam3D.solidAll: what is drawn)
  let filme = null; const suave = t => t * t * (3 - 2 * t);
  const mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
  function limpo(e0, e1) { const C3 = G.Cam3D; if (!C3.solidAll) return true; const n = Math.max(2, Math.ceil(Math.hypot(e1[0] - e0[0], e1[1] - e0[1], e1[2] - e0[2]) / 0.25)); for (let i = 0; i <= n; i++) { const q = mix(e0, e1, i / n); for (const [x, y, z] of [[0, 0, 0], [0.25, 0, 0], [-0.25, 0, 0], [0, 0, 0.25], [0, 0, -0.25], [0, 0.2, 0]]) if (C3.solidAll(q[0] + x, q[1] + y, q[2] + z)) return false; } return true; }
  // (what the eye sees from a path: the share of the looks that get from six points of it to the points asked for — a town's wall or a house over the
  // way stops them; L-2678)
  const ve = (a, c) => { const C3 = G.Cam3D; if (!C3.solidAll) return true; const n = Math.max(2, Math.ceil(Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]) / 0.6)); for (let i = 1; i < n; i++) { const q = mix(a, c, i / n); if (C3.solidAll(q[0], q[1], q[2])) return false; } return true; };
  const avista = (e0, e1, alvos) => { let n = 0; for (let i = 0; i <= 5; i++) { const e = mix(e0, e1, i / 5); for (const c of alvos) if (ve(e, c)) n++; } return n / (6 * alvos.length); };
  const plano = (s, e0, e1, a0, a1, f0, f1, o) => Object.assign({ s, e0, e1, a0, a1, f0, f1: f1 === undefined ? f0 : f1 }, o || {});
  // a room one lives in, in one shot: from its front, at the eye's height, slowly toward what it is looked at for — where its maker judged it from
  // (the studio's «porta») —, by the first side that is clear; never nearer than a stride to it. (visita: only the first sight's, not the film's)
  function entrando(Q, t) {
    const W = Q.W / 2, D = Q.D / 2; const xs = [0, 0.4, -0.4, 0.8, -0.8, 1.2, -1.2, 1.7, -1.7].filter(x => Math.abs(x) < W - 0.45);
    for (const z of [D - 0.5, D - 0.9, D - 1.4]) for (const k of [0.36, 0.24, 0.12]) for (const x of xs) {
      const x1 = x + (t[0] - x) * 0.3, z1 = z - 2 * D * k; if (Math.hypot(x1 - t[0], z1 - t[1]) < 1.15 || z1 < t[1]) continue; const a = Q.pt(x, 1.64, z), c = Q.pt(x1, 1.55, z1); if (limpo(a, c)) return [a, c]; }
    // (a little room, full: along a wall from the corner farthest from it, as far as a stride of it)
    let m = null, md = 0; for (const [sx, sz] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) for (const k of [0.5, 0.75, 0.95]) { const x = sx * (W - 0.5), z0 = sz * (D - 0.5), z1 = z0 * k, d = Math.min(Math.hypot(x - t[0], z1 - t[1]), 1.6) - (1 - k) * -0.1; if (d <= md) continue; const a = Q.pt(x, 1.8, z0), c = Q.pt(x, 1.7, z1); if (limpo(a, c)) { m = [a, c]; md = d; } }
    return m;
  }
  Pa.planos = function (b, soFora) {
    const p = G.Space.planNow(b); if (!p) return []; const T = TL(), n = b.w * T, f = FRENTE[p.side] || FRENTE.S, y0 = G.Space.plinth(b).y0; const out = [];
    { const cx = b.x * T + n / 2, cz = b.y * T + n / 2; const P = (s, y, d) => { const X = cx + f[0] * (n / 2 + d) - f[1] * s, Z = cz + f[1] * (n / 2 + d) + f[0] * s; return [X, y0 + y, Z]; };
      // (the way to the front from the street's side, from the other, from nearer — and, where a wall closes the street, down from over it: the first clear
      // one that sees the whole front from end to end; none, the one that sees the most. O: where the ground rises before the front, the eye walks on it)
      const frente = [-1, 0, 1].map(s => P(s * n * 0.3, n * 0.12, 1.2)), O = (s, y, d) => { const q = P(s, y, d); q[1] = Math.max(q[1], G.Space.footAt(q[0] / T, q[2] / T) + 1.75); return q; }; const acha = L => { let m = null, mv = 0; for (const q of L) { if (!limpo(q[0], q[1])) continue; const v = avista(q[0], q[1], frente); if (v === 1) return q; if (!m || v > mv + 0.01) { m = q; mv = v; } } return m || L[0]; };
      const rua = [], alto = [], fim = k => Math.min(n * 0.22 + 4, (n * 0.5 + 5) * k * 0.72), LADOS = [-1, 1]; for (const k of [1, 0.8, 0.62]) for (const s of LADOS) rua.push([O(s * n * 0.42, 2.6, (n * 0.5 + 5) * k), O(0, 1.9, fim(k))]);
      for (const d of [8.5, 7, 5.5]) for (const s of LADOS) rua.push([O(s * n * 0.5, 2.4, d), O(0, 1.9, d), 66, 60]); // (a narrow street, the town's wall at the eye's back: along the front, the lens wider)
      for (const k of [1, 0.8, 0.62]) for (const s of LADOS) rua.push([O(s * n * 0.42, n * 0.42, (n * 0.5 + 5) * k), O(0, 1.9, fim(k))]);
      for (const k of [1, 0.75, 0.5]) for (const s of [1, -1]) alto.push([P(s * n * 0.75, n * 0.5, n * 0.55 * k), P(s * n * 0.3, n * 0.62, n * 0.8 * k)]);
      { const [e0, e1, f0, f1] = acha(rua); out.push(plano(7, e0, e1, P(0, n * 0.2, -n * 0.1), P(0, 3.2, -n * 0.05), f0 || 52, f1 || 46, { fora: 1, chao: y0 })); }
      { const [e0, e1] = acha(alto); out.push(plano(6, e0, e1, P(0, n * 0.12, -n * 0.45), P(0, n * 0.14, -n * 0.35), 50, 46, { fora: 1, chao: y0 })); } }
    if (soFora) return out; const m = salaDe(p, 'trono');
    if (m) { const Q = Pa.quadro(b, p, m), F = foco(p, m), t = Q.loc(F.x, F.z); const W = Q.W / 2, D = Q.D / 2, H = Q.H; const A = (x, y, z) => Q.pt(x, y, z), C = { chao: Q.o[1] }; const tz = t[1], tx = t[0];
      const lado = (fn, L) => { for (const x of L) { const [e0, e1] = fn(x); if (limpo(e0, e1)) return [e0, e1, x]; } const [e0, e1] = fn(L[0]); return [e0, e1, L[0]]; };
      { const [e0, e1] = lado(x => [A(x, 1.65, D - 0.75), A(x * 0.6, 1.8, D - 0.75 - Q.D * 0.36)], [0, 0.5, -0.5, 1, -1]); out.push(plano(8, e0, e1, A(tx, H * 0.55, tz), A(tx, 1.7, tz), 66, 50, C)); }
      { const [e0, e1] = lado(x => [A(x, 1.5, D - 1.3), A(x, 2.4, tz + 2.6)], [-W + 1.6, -W + 2.2, -W + 1.1, W - 1.6, W - 2.2, W - 1.1]); out.push(plano(7, e0, e1, A(tx, 2.2, tz - 0.2), A(tx, 1.6, tz), 56, 50, C)); }
      { const [e0, e1] = lado(x => [A(x, 1.3, D * 0.5), A(-x, 1.5, D * 0.25)], [1.2, 0.8, 0.4, 0]); out.push(plano(6, e0, e1, A(tx, H * 0.7, tz), A(0, H + 1.5, -D * 0.2), 68, 74, C)); }
      { const [e0, e1] = lado(x => [A(tx + x, 1.6, tz + 3.0), A(tx - x, 1.75, tz + 3.0)], [2, 1.4, 0.8]); out.push(plano(7, e0, e1, A(tx, 1.75, tz), A(tx, 1.55, tz), 44, 40, C)); }
      { const [e0, e1] = lado(x => [A(x, 2.3, tz + 1.5), A(x, 2.6, tz + 2.6)], [0, 0.9, -0.9, 1.6, -1.6]); out.push(plano(6, e0, e1, A(0, 1.9, D), A(0, 2.6, D), 70, 64, C)); } }
    for (const id of ['conselho', 'audiencia', 'banquete', 'patio', 'gabinete', 'tesouro', 'aposento', 'familia', 'filhos', 'hospedes']) { const q = salaDe(p, id); if (!q || (VIVE.test(id) || id === 'aposento') && !vestido(b, id)) continue; const Q = Pa.quadro(b, p, q), W = Q.W / 2, D = Q.D / 2; const F = foco(p, q), t = Q.loc(F.x, F.z);
      if (grupo(b, id)) { const e = entrando(Q, t); if (e) out.push(plano(6, e[0], e[1], Q.pt(t[0] * 0.4, Q.H * 0.46, -D), Q.pt(t[0], 1.05, t[1]), 72, 60, { sala: id, chao: Q.o[1], visita: /^(familia|filhos|hospedes)$/.test(id) })); continue; }
      let e = null; for (const [sx, sz] of [[-1, 1], [1, 1], [1, -1], [-1, -1]]) { const a = Q.pt(sx * (W - 0.7), 1.9, sz * (D - 0.7)), c = Q.pt(sx * (W - 0.8), 2.2, sz * (D - 0.7) * 0.35); if (limpo(a, c)) { e = [a, c]; break; } }
      if (e) out.push(plano(id === 'patio' ? 5 : 6, e[0], e[1], Q.pt(t[0], 1.2, t[1]), Q.pt(t[0], 1.4, t[1]), 72, 66, { sala: id, chao: Q.o[1] }));
      if (id === 'conselho') { const M = folha(b); if (M) out.push(Object.assign(Pa.sobreOMapa(M), { sala: 'mapa', chao: Q.o[1] })); } }
    return out;
  };
  const folha = b => (G.Mapa3D && G.Mapa3D.folha ? G.Mapa3D.folha(b) : null);
  // over the realm's map, on the council's table: down over the corner of the sheet nearest to the eye (or farthest from the capital), along it, close
  // over the capital, and up until the whole of it is in the picture, its north up (on a screen upright, the part of it round the capital).
  // M: G.Mapa3D.folha; asp: the screen's; de: { e, o, f, corpo } the eye it leaves from (its place, the way it looks, its lens) and the body's feet — else it
  // begins over the sheet
  Pa.sobreOMapa = function (M, asp, de) {
    asp = asp || (typeof innerWidth === 'number' && innerHeight > 0 ? innerWidth / innerHeight : 16 / 9); const P = (x, y, z) => [M.c[0] + M.ex[0] * x + M.ez[0] * z, M.c[1] + y, M.c[2] + M.ex[2] * x + M.ez[2] * z];
    const w = M.w / 2, d = M.d / 2, cx = G.clamp(M.cap[0], -w * 0.8, w * 0.8), cz = G.clamp(M.cap[1], -d * 0.75, d * 0.6), s = (de ? (de.e[0] - M.c[0]) * M.ex[0] + (de.e[2] - M.c[2]) * M.ex[2] < 0 : cx > 0) ? -1 : 1; const L = f => lente(f, { aspect: asp });
    // (as high as the whole asks, never into what is over the table)
    // (de.direto: no long way over the sheet — up, over the body's head, and there)
    const f = L(42), v = Math.tan(f * Math.PI / 360), C3 = G.Cam3D; let h = Math.min(1.95, 1.1 * Math.max(d / v, w / (v * asp))); const alto = (x, y) => P(x, y, d * 0.1 + y * 0.24); while (h > 0.8 && C3.solidAll && C3.solidAll(...alto(0, h + 0.2))) h -= 0.1;
    const vis = h * v * asp, fx = vis >= w ? 0 : G.clamp(cx, vis - w, w - vis);
    const E = [P(s * w * 0.8, 0.85, d * 1.05), P(s * w * 0.5, 0.42, d * 0.75), P(cx, 0.34, cz + 0.38), alto(fx, h)], A = [P(s * w * 0.3, 0, 0), P(s * w * 0.05, 0, -d * 0.1), P(cx, 0, cz), P(fx, 0, -d * 0.02)], F = [[L(52)], [L(46)], [L(42)], [f]];
    if (!de) return { s: 11, E, A, F }; if (de.direto) for (const Q of [E, A, F]) Q.splice(0, 3);
    // (from behind the shoulders: over the body's own head, where it stands in the way; and from the north of the table, round its side)
    const vai = (e, a, f) => { E.unshift(e); A.unshift(a); F.unshift([f]); }, meio = L(56), e = de.e, z = (e[0] - M.c[0]) * M.ez[0] + (e[2] - M.c[2]) * M.ez[2]; if (z < 0) vai(P(s * (w + 0.3), 1.2, 0), P(0, 0, 0), meio);
    const b = de.corpo; if (b && (b[0] - e[0]) * (M.c[0] - e[0]) + (b[2] - e[2]) * (M.c[2] - e[2]) > 0 && Math.hypot(b[0] - e[0], b[2] - e[2]) < Math.hypot(M.c[0] - e[0], M.c[2] - e[2])) { let y = b[1] + 2.3; while (y > b[1] + 1.95 && C3.solidAll && C3.solidAll(b[0], y + 0.2, b[2])) y -= 0.05; vai([b[0], y, b[2]], P(0, 0, 0), meio); }
    const D = Math.max(4, Math.hypot(M.c[0] - e[0], M.c[2] - e[2])); vai(e, e.map((x, i) => x + de.o[i] * D), de.f); return { s: de.direto ? 0.8 + 0.75 * (E.length - 1) : 1.5 + 2.4 * (E.length - 1), E, A, F }; // (looking as far as the table is: at what is nearer, the eye went past it and swung round)
  };
  // the first sight of a place, one shot: before the front, a crane from over its side down to behind the shoulders; in the throne's hall, the
  // throne close, and then all the hall opening round it as the eye goes back to the way in; in another room, the film's own shot of it
  Pa.revelacao = function (b, id) {
    // (a house of the people: from its door, a step in, the whole of it before the eye, the wall of its people at the back. And there the eye stays, till a key or
    // a finger: behind the shoulders of who stands on the sill of a room of three metres, the body is the picture. And who opened the door is out of it meanwhile)
    if (id === 'casa') {
      const c = Pa.casa(b), at = c && soleira(c); if (!at) return null; const p = G.Space.planNow(c), f = FRENTE[p.side] || FRENTE.S, y = G.Space.plinth(c).y0 + (p.levels.find(l => l.lv === at.lv) || { y: 0 }).y, l = p.quadro && p.quadro.espelho ? -1 : 1, X = c.x * TL() + at.x, Z = c.y * TL() + at.z;
      const P = (s, h, d) => [X - f[0] * d + f[1] * s * l, y + h, Z - f[1] * d - f[0] * s * l]; // (s: aside, to the wide side of the door; d: into the house)
      for (const i of [0, 0.15, 0.3]) for (const d of [0.55, 0.35, 0.15]) for (const s of [0.35, 0.15, 0, -0.2]) { const e0 = P(s, 1.6, i), e1 = P(s * 0.6, 1.5, i + d); if (limpo(e0, e1)) return plano(6.5, e0, e1, P(0, 1.3, 3), P(0, 1.1, 3), 72, 62, { sala: 'casa', chao: y, fica: 1 }); }
      return null;
    }
    if (id === 'templo') { const t = Pa.templo(b); return t ? Pa.revelacao(t, 'fora') : null; }
    const p = G.Space.planNow(b); if (!p) return null; const T = TL(), n = b.w * T, f = FRENTE[p.side] || FRENTE.S, y0 = G.Space.plinth(b).y0;
    if (id === 'fora') {
      const at = Pa.ponto(b, 'fora'); if (!at) return null; const cx = b.x * T + n / 2, cz = b.y * T + n / 2; const X = at.x * T, Z = at.y * T, yb = G.Space.footAt ? G.Space.footAt(at.x, at.y) : y0; const u = [-Math.cos(at.yaw), -Math.sin(at.yaw)];
      const P = (s, y, d) => [cx + f[0] * (n / 2 + d) - f[1] * s, y0 + y, cz + f[1] * (n / 2 + d) + f[0] * s];
      // (it ends behind the shoulders; in a crowded street, where a wall stands right behind the body, nearer to it, and it begins nearer to the front — L-2620)
      for (const [r, h] of [[4.5, 3.1], [3.2, 2.9], [2.1, 2.7], [1.3, 2.6], [0.8, 2.6]]) { const e1 = [X + u[0] * r, (Number.isFinite(yb) ? yb : y0) + h, Z + u[1] * r]; if (!limpo(e1, e1)) continue;
        for (const k of [1, 0.6, 0.35]) for (const [s, y, d] of [[0.55, 0.6, 0.3], [-0.55, 0.6, 0.3], [0.3, 0.75, 0.45], [-0.3, 0.75, 0.45]]) { const e0 = P(n * s, n * y + 2, (n * d + 4) * k); if (limpo(e0, e1)) return plano(6.5, e0, e1, P(0, n * 0.3, -n * 0.15), P(0, n * 0.2, 0), 58, 56, { fora: 1, chao: y0 }); }
        const e0 = [e1[0], e1[1] + 9, e1[2]]; if (limpo(e0, e1)) return plano(5.5, e0, e1, P(0, n * 0.3, -n * 0.15), P(0, n * 0.2, 0), 58, 56, { fora: 1, chao: y0 }); }
      return null;
    }
    if (id !== 'trono') return Pa.planos(b).find(q => q.sala === id) || null;
    const m = salaDe(p, 'trono'); if (!m) return null; const Q = Pa.quadro(b, p, m), F = foco(p, m), [tx, tz] = Q.loc(F.x, F.z), D = Q.D / 2, H = Q.H; const A = (x, y, z) => Q.pt(x, y, z);
    for (const x of [0.7, -0.7, 0.3, 1.1, -1.1]) for (const y of [2.9, 2.5, 3.4]) { const e0 = A(tx + x, 1.85, tz + 2.3), e1 = A(tx + x * 0.25, y, D - 1.1); if (limpo(e0, e1)) return plano(7.5, e0, e1, A(tx, 1.75, tz), A(tx, Math.min(H * 0.42, 3.4), tz), 42, 64, { chao: Q.o[1] }); }
    return null;
  };
  // (once a place: the next time one is simply there)
  function revela(b, id) {
    const c = b.id + '|' + id; if (filme || (id !== 'casa' && vistos.has(c)) || !G.Modes.inc()) return false; vistos.add(c); const q = Pa.revelacao(b, id); if (!q) return false;
    filme = { um: 1, b: b.id, planos: [q], i: 0, t: 0, volta: -1, de: null }; tela(true); legenda((Pa.lugares(b).find(l => l.id === id) || {}).nome || ''); G.Modes.olho = olho; return true;
  }
  const solta = () => { const m = filme && filme.mapa; filme = null; if (!m) tela(false); else if (G.MapaUI) G.MapaUI.larga(); if (G.Modes.olho === olho) G.Modes.olho = null; };
  // the map of the council one is in: the eye goes from behind the shoulders to it, and stays over it — there it is the map's own (js/mapa-ui.js: drag, come
  // near, touch), until it is shut —; the tour's button takes the long way over the sheet, the hand at the table (Pa.sobe, asked by G.MapaUI.abre) the short one
  Pa.temMapa = b => Pa.onde === 'conselho' && !!folha(b);
  Pa.mapa = function () {
    const v = G.Possess.body(), b = v && G.S.buildings.get(v.inside); if (!Pa.on || filme || !G.Modes.inc() || !b || b.id !== Pa.b || !Pa.temMapa(b)) return false; return G.MapaUI.abre({ b, longo: 1 });
  };
  Pa.sobe = function (b, direto) { if (filme && filme.um) { if (!filme.mapa) tela(false); filme = null; } if (filme || !G.Modes.inc() || !folha(b)) return false; filme = { um: 1, mapa: 1, b: b.id, planos: [{ s: 13, mapa: b.id, fica: 1, direto }], i: 0, t: 0, volta: -1, de: null }; G.Modes.olho = olho; return true; };
  Pa.desce = () => { if (filme && filme.mapa) solta(); }; // (at once: the body is left)
  // (a touch on the way there: straight to the end of it, in little more than half a second)
  Pa.apressa = function () { const fi = filme, q = fi && fi.planos && fi.planos[fi.i]; if (!q || !q.mapa || !q.E || fi.t >= q.s || fi.pula) return; const c = G.Realm.camera && G.Realm.camera(); if (!c) { fi.t = q.s; return; } fi.pula = { p: c.position.clone(), q: c.quaternion.clone(), f: c.fov, t: 0 }; };
  // ------------------------------ out of a photograph (js/abertura.js, D-1079) ------------------------------
  // where the photographs of the opening are taken from, and where the live eye begins: the studio's camera «porta» (qa/visual/estudio.js) — at the way in, on the
  // hall's axis, 1.65 m up, its look over the throne, 74° of field from top to bottom. w: from the hall's own frame to the world's metres; t: the throne, in that frame
  Pa.daPorta = function (b) {
    const p = G.Space.planNow(b), m = p && salaDe(p, 'trono'), s = m && G.Sala3D && G.Sala3D.sala ? G.Sala3D.sala(b, p, m) : null; if (!s) return null;
    const c = Math.cos(s.yaw), n = Math.sin(s.yaw), D = s.D / 2, w = (x, y, z) => [s.o[0] + c * x + n * z, s.o[1] + y, s.o[2] - n * x + c * z], th = s.itens.find(i => /^trono/.test(i.kind)), t = th ? [th.x, th.y, th.z] : [0, 0, 1 - D];
    return { s, w, t, e: w(0, 1.65, D - 0.45), a: w(t[0] * 0.5, Math.max(2, s.H * 0.27), -D), f: 74 };
  };
  Pa.NOITE = NOITE;
  // (the art of a people asked for ahead: at the touch, while its photograph opens and the world comes. What did not come the last time is asked for anew, at once: it is a
  // hand that asks, not a frame that is drawn — L-2319r)
  Pa.chama = povo => { const N = G.Nobre3D, V = G.Movel3D; if (!N || !N.want || !G.Realm.ready()) return; if (V && V.torna) V.torna(); if (N.torna) N.torna(povo); N.want(povo); };
  // the exhibition has just been opened behind a photograph of one of its halls: that hall, at the photograph's own hour. o: povo, hora; lente(): what the
  // screen shows of the photograph's field now; pronto(): the live picture is ready under it — it goes, in so many seconds; falhou(): the people's art did not
  // come, and a bare hall is no answer to its photograph; quieto: the player asked for less motion, and the eye is behind the shoulders at once; dedos: a finger
  // opened it; fogo: the second of the fires' clock the photograph was taken at (js/fx3d.js, prende). → is it on the way?
  Pa.entra = function (o) {
    const L = Pa.sedes(), k = L.findIndex(b => povoDe(b) === o.povo), b = L[k], q = b ? Pa.daPorta(b) : null; if (!q) return false; const asp = typeof innerWidth === 'number' && innerHeight > 0 ? innerWidth / innerHeight : 16 / 9;
    return Pa.vai(k, 'trono', { direto: 1, lado: -G.Cam3D.aoLado(TERCO, 3, asp), antes: () => Pa.hora(o.hora), chega: () => (o.falhou && arte(b, 'trono') === 'falhou' ? o.falhou() : daFoto(b, q, o)) });
  };
  // the arrival, in one line without a stop: the eye where the photograph was taken from; nearer to the throne; and back, past who lives there, to its own place behind the
  // shoulders — by the side that is clear: the long fire of a northern hall lies on its axis. The line's last place is the body's own eye, as it is at each moment: nothing is
  // left to be done when it is over (the eye had stopped in the air, and set out again to get behind the body: a pull — L-2319s). And that eye is on the hall's axis, the throne
  // in the middle of the picture as in the photograph, the body beside it: TERCO of the half picture to the left, a third of its width
  const TERCO = Pa.TERCO = 0.34;
  function daFoto(b, q, o) {
    vistos.add(b.id + '|trono'); if (filme) solta(); if (o.dedos) G.Input3D.dedos(); const { w, t } = q, z0 = q.s.D / 2 - 0.45, z1 = t[2] + 2.5, zm = (z0 + z1) / 2, cam = G.Realm.camera(), L = f => lente(f, cam), fora = w(0, 1.8, z0);
    const via = x => [q.e, w(t[0] * 0.4 + x, 1.78, zm), w(t[0] + x * 0.7, 1.85, z1), w(t[0] + x * 0.6, 2.3, zm), fora];
    const E = [0.9, 0.6, 1.3, -0.9, -0.6, -1.3, 0.3, 0].map(via).find(P => P.every((e, i) => !i || limpo(P[i - 1], e))) || via(0.6);
    const A = [q.a, w(t[0], 2, t[2]), w(t[0], 1.7, t[2]), w(t[0], 1.95, t[2]), q.a.slice()], F = [[o.lente()], [L(58)], [L(46)], [L(57)], [L(68)]];
    filme = { um: 1, chega: 1, foto: { o, n: 0, bons: 0, t0: 0, t1: 0, sai: 0, firme: 0, lidas: [] }, abre: 1, b: b.id, planos: [{ s: 8.6, E, A, F, chao: q.s.o[1], doCorpo: 1 }], i: 0, t: 0, volta: -1, de: null }; tela(true); legenda('Salão do trono', '', ''); G.Modes.olho = olho;
  }
  // (the line's last place, the body's eye of now — the look as far off as the throne is: it is the way one looks that has to be the same —; the wall that is opened for that
  // eye, once this one has its back to it)
  function noCorpo(fi, q, cam, corpo) {
    corpo(); const l = G.Cam3D.last, n = q.E.length - 1; if (fi.t < q.s / 2) G.Cam3D.solta(); if (!l) return; const p = l.pos, d = Math.hypot(l.at[0] - p[0], l.at[1] - p[1], l.at[2] - p[2]) || 1; q.E[n] = p.slice(); q.A[n] = p.map((x, i) => x + (l.at[i] - x) / d * 9); q.F[n] = [cam.fov];
  }
  // (under the photograph: the eye still, until the frames come evenly — the first ones make the shaders and hand the pictures to the card —, FIRME at most; then
  // the photograph is told to go, and when half of it is gone the eye sets out. By the machine's own clock: a frame's rdt is cut at a tenth of a second)
  const FIRME = 6000, ACOSTUMA = Pa.ACOSTUMA = 4, LEITURAS = Pa.LEITURAS = 3;
  function naFoto(fi, q) {
    const F = fi.foto, t = performance.now(); if (F.sai) { recem(fi, 1); if (t >= F.sai) { fi.foto = null; if (F.o.quieto) acaba(fi); } return; }
    if (F.o.fogo >= 0 && G.FX3D && G.FX3D.prende) G.FX3D.prende(F.o.fogo); // (its fires, those the photograph caught)
    F.bons = F.t1 && t - F.t1 < 120 ? F.bons + 1 : 0; F.t1 = t; if (!F.t0) F.t0 = t; q.F[0][0] = F.o.lente(); if (++F.n > 3 && !F.firme && (F.bons > 2 || t - F.t0 > FIRME)) F.firme = 1;
    if (F.firme && (iguala(fi, F) || F.firme++ > LEITURAS * 2)) F.sai = t + F.o.pronto() * 550; recem(fi, 1); // (counted in frames: one that is never painted does not keep the hall shut)
  }
  // And its light is the photograph's. The hall used to wait with an eye already used to its dark, half as open again, and as the photograph went its fires flared and its walls
  // paled (L-2319v). So this eye has just come in at the door, as the photographs' had, and opens by as much as makes the two pictures equally light: a card that burns two
  // lights where theirs burnt four shows the same night a fifth darker, and the same morning a tenth lighter. It is read on the card itself, behind the photograph
  // (Realm.clareza), LEITURAS times at most: how much the picture gains by the eye's opening is learnt from the first to the last, and one that gains nothing is a browser that keeps
  // its pixels to itself — then the eye is left alone. And it gets used to the place, and gives back what it was lent, on the way to the throne, in ACOSTUMA seconds
  const recem = (fi, k) => { if (G.Ceu3D && G.Ceu3D.recem) G.Ceu3D.recem(k, 1 + (fi.abre - 1) * k); };
  function iguala(fi, F) {
    const alvo = F.o.luz ? F.o.luz() : 0, L = F.lidas, u = L[L.length - 1], v = L.length > 1 && L[0]; if (!alvo || !G.Realm.clareza || u && Math.abs(u[1]) < 0.02) return true;
    if (u) { const ganha = v ? (u[1] - v[1]) / (u[0] - v[0]) : 0.75; if (L.length === 2 && !(ganha > 0.15)) { fi.abre = 1; return true; }
      fi.abre = Math.exp(G.clamp(u[0] - u[1] / G.clamp(ganha, 0.3, 1.2), -0.7, 0.8)); if (L.length >= LEITURAS) return true; }
    G.Realm.clareza(c => { L.push([Math.log(fi.abre), Math.log(Math.max(1, c) / alvo)]); }); return false;
  }
  // and then nothing over the hall but its name and one line, what the hands do — said since the eye turned back —, until the body takes a step or CALADO seconds go by; then the
  // screen of the body comes softly, a piece after another (style.css, .ps-chega and .ps-vem). The panel of who one is, the clock, the bag, the tour's bar, the name in large
  // letters and four rows of keys had come at once, over the first look at a hall one had been brought to see (L-2319s)
  const CALADO = Pa.CALADO = 4; let calado = 0, vemT = 0, fina = false; // (fina: the tour's bar folded to the palace's name — so it is born when one comes by the opening)
  const maos = () => { const I = G.Input3D, k = ['frente', 'esquerda', 'tras', 'direita'].map(a => (I.keyLabel ? I.keyLabel(a) : '').split(' / ')[0]); return I.device === 'touch' ? 'O polegar esquerdo anda, o direito olha em volta' : I.device === 'pad' ? 'O bastão esquerdo anda, o direito olha em volta' : `${k.join(k.every(q => q.length === 1) ? '' : ' ')} para andar · clique e olhe em volta`; };
  const acaba = fi => { if (fi.chega) { calado = CALADO; const r = root(); if (r) r.classList.add('ps-chega'); diz(); } solta(); };
  const diz = () => { if (leg && !leg.classList.contains('diz')) { leg.querySelector('span').textContent = maos(); leg.classList.add('diz'); } };
  function entrega() { calado = 0; const r = root(); if (!r || !r.classList.contains('ps-chega')) return; r.classList.remove('ps-chega'); r.classList.add('ps-vem'); vemT = 2.6; if (leg) leg.classList.add('sai'); }
  // ------------------------------ for who measures the machine (js/medida.js, D-1078) ------------------------------
  // the eye held at a shot: it goes there in the shot's own seconds and stays, nobody in its way, till it is let go — or a key, a finger, and it goes back behind
  // the shoulders as from any first sight. → «is it held still?»; null when it cannot be now
  Pa.segura = function (q, texto) {
    if (!Pa.on || !q || !G.Modes.inc() || (filme && !filme.um)) return null; if (filme) solta();
    const fi = filme = { um: 1, mede: 1, b: Pa.b, planos: [Object.assign({}, q, { fica: 1 })], i: 0, t: 0, volta: -1, de: null }; tela(true); legenda(texto || '', 'parar'); G.Modes.olho = olho; return () => filme === fi && fi.volta < 0;
  };
  Pa.diz = t => { if (filme && filme.mede) legenda(t, 'parar'); };
  Pa.larga = () => { if (filme && filme.mede) solta(); };
  Pa.povo = povoDe;
  // the street full of people: the thickest knot of them near a front, from the eye's height, the front behind them. Nobody about: the way to the front
  Pa.planoDaGente = function (b) {
    const p = G.Space.planNow(b); if (!p) return null; const T = TL(), n = b.w * T, f = FRENTE[p.side] || FRENTE.S, y0 = G.Space.plinth(b).y0, W = G.W, S = G.S; const cx = b.x * T + n / 2 + f[0] * n / 2, cz = b.y * T + n / 2 + f[1] * n / 2;
    const L = []; for (const v of S.villagers.values()) { if (v.inside || v.aboard || v.held) continue; const X = v.x * T, Z = v.y * T; if (Math.hypot(X - cx, Z - cz) < 42 && (X - cx) * f[0] + (Z - cz) * f[1] > -2) L.push([X, Z, v.id]); }
    const perto = (X, Z, r) => L.filter(o => Math.hypot(o[0] - X, o[1] - Z) < r); let m = null, mn = 0; for (const q of L) { const c = perto(q[0], q[1], 7).length; if (c > mn || (c === mn && q[2] < m[2])) { mn = c; m = q; } }
    if (mn >= 4) {
      const Q = perto(m[0], m[1], 7), gx = Q.reduce((s, o) => s + o[0], 0) / mn, gz = Q.reduce((s, o) => s + o[1], 0) / mn; const chao = (X, Z) => { const y = G.Space.footAt(X / T, Z / T); return Number.isFinite(y) ? y : y0; }; const a0 = Math.atan2(gz - cz, gx - cx), alvo = [gx, chao(gx, gz) + 1.5, gz]; let e = null, es = -1e9;
      for (const r of [9, 11, 7, 13]) for (const a of [0, 0.35, -0.35, 0.7, -0.7, 1.05, -1.05, 1.5, -1.5]) {
        const X = gx + Math.cos(a0 + a) * r, Z = gz + Math.sin(a0 + a) * r, tx = Math.floor(X / T), ty = Math.floor(Z / T); if (!W.inb(tx, ty) || S.occ[W.idx(tx, ty)] || S.wall[W.idx(tx, ty)] || W.isWater(W.idx(tx, ty))) continue; const o = [X, chao(X, Z) + 1.7, Z]; if (!limpo(o, o) || !ve(o, alvo)) continue;
        const s = -Math.abs(a) * 2 - Math.abs(r - 9) * 0.4 - perto(X, Z, 1.8).length * 4 + (ve(o, [cx, y0 + 4, cz]) ? 2 : 0); if (s > es) { es = s; e = o; } }
      if (e) { const a = mix(alvo, [cx, y0 + 5, cz], 0.22), u = [e[0] - a[0], 0, e[2] - a[2]], d = Math.hypot(u[0], u[2]) || 1; const e0 = [e[0] + u[0] / d * 1.6, e[1] + 0.5, e[2] + u[2] / d * 1.6]; return plano(3, limpo(e0, e) ? e0 : e, e, a, a, 62, 60, { fora: 1, chao: e[1] - 1.7 }); }
    }
    return Pa.planos(b, true)[0] || null;
  };
  // the open land, from where the body was taken to (Pa.ponto(b, 'terra')): a man's height over the grass
  Pa.planoDaTerra = function () {
    const at = Pa.at; if (Pa.onde !== 'terra' || !at) return null; const T = TL(), y = G.Space.footAt(at.x, at.y), c = Math.cos(at.yaw), s = Math.sin(at.yaw), X = at.x * T, Z = at.y * T, e = [X, y + 1.7, Z], a = [X + c * 30, y + 2.9, Z + s * 30]; return plano(3, [X - c * 1.4, y + 2.3, Z - s * 1.4], e, a, a, 62, 60, { fora: 1, chao: y });
  };
  const VOLTA = 1.15; // (s: the way back behind the shoulders)
  Pa.filme = function (on) {
    if (on === false) { if (!filme) return; if (filme.um) { if (filme.volta < 0) filme.volta = 0; if (filme.mapa && G.MapaUI) G.MapaUI.larga(); return; } filme = null; tela(false); if (G.Modes.olho === olho) G.Modes.olho = null; if (Pa.on) Pa.vai(Pa.k, Pa.onde); return; }
    const L = Pa.sedes(); if (!L.length) return; if (filme && filme.um) solta(); filme = { k: Pa.on ? Pa.k : 0, n: 0, i: 0, t: 0, planos: null }; cena();
  };
  Pa.filmando = () => filme;
  function cena() {
    const fi = filme; if (!fi) return; const L = Pa.sedes(), R = L.flatMap((_, i) => { const k = (fi.k + i) % L.length; return Pa.templo(L[k]) ? [[k, 'trono'], [k, 'templo']] : [[k, 'trono']]; }); if (fi.n >= R.length) { Pa.filme(false); return; }
    tela(true); const [k, id] = R[fi.n], b = L[k]; // (each palace, and its temple after it)
    const ok = Pa.vai(k, id, { titulo: id === 'trono' ? 1 : 0, chega: () => { if (filme !== fi) return; fi.planos = id === 'templo' ? Pa.planos(Pa.templo(b), true) : Pa.planos(b).filter(q => !q.visita); fi.i = 0; fi.t = 0; fi.sai = false; fi.onde = id; luzDo(fi, fi.planos[0]); G.Modes.olho = olho; } });
    if (!ok) { filme = null; tela(false); }
  }
  // (by day in the exhibition each shot has the hour of the place it shows: the front's, the hall's, the council's)
  Pa.doPlano = (q, templo) => (q.fora ? (templo ? 'templo' : 'fora') : q.sala === 'mapa' ? 'conselho' : q.sala || 'trono'); // (the place a shot shows; qa/visual/filme.js asks it too)
  const luzDo = (fi, q) => { if (q) amanhece(Pa.sedes()[Pa.k], Pa.doPlano(q, fi.onde === 'templo')); };
  // (the lens on a screen upright: the picture as wide as a room asks, 44° of side)
  const lente = (f, cam) => (cam.aspect >= 1 ? f : Math.min(88, Math.max(f, 2 * Math.atan(Math.tan(22 * Math.PI / 180) / cam.aspect) * 180 / Math.PI)));
  // (a path of several places: one smooth line through them all)
  const curva = (P, k) => { const n = P.length - 1, u = Math.min(k * n, n - 1e-6), i = Math.floor(u), t = u - i; const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(n, i + 2)]; return b.map((_, j) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t)); };
  const poe = Pa.poe = (cam, q, t) => { const k = suave(G.clamp(t / q.s, 0, 1)); const e = q.E ? curva(q.E, k) : mix(q.e0, q.e1, k), a = q.A ? curva(q.A, k) : mix(q.a0, q.a1, k); cam.position.set(e[0], e[1], e[2]); cam.fov = q.F ? curva(q.F, k)[0] : lente(G.lerp(q.f0, q.f1, k), cam); cam.near = q.fora ? 0.3 : 0.08; cam.far = 1600; cam.updateProjectionMatrix(); cam.lookAt(a[0], a[1], a[2]); };
  // who is not in a shot of the film (L-2677): the body one visits with — it waits by the way in, on the hall's own axis, and the eye went through its
  // head; in the first sight of a place, which ends behind its shoulders, it stays —, whoever stands within PERTO of the eye's way as the shot begins,
  // where it goes at people's height, and whoever comes that near to the eye itself later on. Out once is out till the shot's end: nobody blinks.
  // In the film, too, who stands before what the shot looks at — the eye came up to the throne of Rome and stopped at the back of a man asking there
  // (L-2679) —: nobody between the eye and its aim, where the look passes at a body's height; who is at the aim itself (on the throne) is what it shows.
  // And the dead who still lie where they fell are in no shot of the film: it shows a place, and a palace of the exhibition was filmed with a body at
  // the foot of its stairs (L-2693); in the first sight of a place, whose last frame is the game's own, they stay.
  // (The drawing asks it: People3D.fora, given anew each frame)
  const PERTO = 1.1, ALTO = 2.6, TAPA = 0.6, NO_ALVO = 1.2, CORPO = 2;
  Pa.fora = function (q, semCorpo, some) { // (some(): the body one visits with is out of it now — it stands before the eye that comes in by the door, D-1079)
    const W = []; for (let i = 0; i <= 32; i++) { const e = q.E ? curva(q.E, i / 32) : mix(q.e0, q.e1, i / 32); if (e[1] - q.chao < ALTO) W.push(e); }
    const O = []; if (semCorpo && !q.fora) for (let i = 0; i <= 16; i++) { const k = i / 16; O.push([q.E ? curva(q.E, k) : mix(q.e0, q.e1, k), q.A ? curva(q.A, k) : mix(q.a0, q.a1, k)]); }
    const tapa = (X, Z) => O.some(([e, a]) => { const dx = a[0] - e[0], dz = a[2] - e[2], d = dx * dx + dz * dz; if (d < 0.01) return false; const u = ((X - e[0]) * dx + (Z - e[2]) * dz) / d; return u > 0 && u < 1 && Math.hypot(e[0] + dx * u - X, e[2] + dz * u - Z) < TAPA && Math.hypot(a[0] - X, a[2] - Z) > NO_ALVO && G.lerp(e[1], a[1], u) - q.chao < CORPO; });
    const saiu = new Set(), visto = new Set(), eu = G.Possess.body() ? G.Possess.body().id : 0;
    return (id, X, Z, morto) => {
      if (id === eu || morto) return !!semCorpo || (!morto && !!some && some()); if (saiu.has(id)) return true; const perto = (x, z) => Math.hypot(x - X, z - Z) < PERTO; let sai = false;
      if (!visto.has(id)) { visto.add(id); sai = W.some(e => perto(e[0], e[2])) || tapa(X, Z); }
      const c = G.Realm.camera && G.Realm.camera(); if (!sai && c && c.position.y - q.chao < ALTO) sai = perto(c.position.x, c.position.z);
      if (sai) saiu.add(id); return sai; };
  };
  const semQuem = (fi, q) => { if (fi.noPlano !== q) { fi.noPlano = q; fi.sem = Pa.fora(q, !fi.um || !!fi.mede || q.sala === 'casa', fi.foto ? () => fi.volta < 0 && fi.t < q.s / 2 : null); } if (G.People3D) G.People3D.fora = fi.sem; };
  // (the eye of the frame, asked by the modes while the film runs — modes.js: true, the camera placed; corpo(): the body's own eye)
  function olho(rdt, cam, corpo) {
    const fi = filme; if (!fi || !fi.planos) return false; G.Cam3D.solta();
    if (!fi.planos.length) { G.Modes.olho = null; fi.n++; cena(); return false; }
    let q = fi.planos[fi.i]; fi.t += rdt; if (fi.foto) { naFoto(fi, q); fi.t = 0; if (filme !== fi) return false; if (fi.foto && fi.foto.o.quieto) { corpo(); return true; } }
    if (fi.um) {
      if (q.doCorpo && fi.volta < 0) { noCorpo(fi, q, cam, corpo); if (fi.t < ACOSTUMA) recem(fi, suave(1 - fi.t / ACOSTUMA)); if (fi.t > q.s * 0.56) diz(); if (fi.t >= q.s) { semQuem(fi, q); acaba(fi); return true; } }
      if (q.mapa && !q.E) { corpo(); const M = folha(G.S.buildings.get(q.mapa)); if (!M) { solta(); return true; } const o = cam.getWorldDirection(cam.position.clone()), p = cam.position, c = G.Avatar.pos(); Object.assign(q, Pa.sobreOMapa(M, cam.aspect, { e: [p.x, p.y, p.z], o: [o.x, o.y, o.z], f: cam.fov, corpo: c && [c.X, c.Y, c.Z], direto: q.direto })); fi.t = 0; const b = G.S.buildings.get(q.mapa), m = salaDe(G.Space.planNow(b), 'conselho'), T = TL(); q.r = [b.x * T + m.r[0], b.y * T + m.r[1], b.x * T + m.r[2], b.y * T + m.r[3]]; }
      const vai = () => { if (fi.pula) { const u = fi.pula, k = suave(Math.min(1, u.t / 0.65)); poe(cam, q, q.s); const p1 = cam.position.clone(), q1 = cam.quaternion.clone(), f1 = cam.fov; cam.position.copy(u.p).lerp(p1, k); cam.quaternion.copy(u.q).slerp(q1, k); cam.fov = G.lerp(u.f, f1, k); cam.updateProjectionMatrix(); return; } if (!(q.mapa && fi.t >= q.s && G.MapaUI && G.MapaUI.olho(cam, q))) poe(cam, q, fi.t); }; if (fi.pula && fi.volta < 0) { fi.pula.t += rdt; if (fi.pula.t >= 0.65) { fi.pula = null; fi.t = q.s; } }
      if (fi.volta < 0 && (fi.t < q.s || q.fica)) { vai(); if (!q.mapa) semQuem(fi, q); if (q.mapa && G.Ceu3D && G.Ceu3D.sobreAFolha) G.Ceu3D.sobreAFolha(); const r = q.r, p = cam.position; if (r && (p.x < r[0] + 0.12 || p.z < r[1] + 0.12 || p.x > r[2] - 0.12 || p.z > r[3] - 0.12)) { corpo(); vai(); } return true; } // (the body's eye may stand in the wall behind it, cut open: the cut stays until this one is out of it)
      // back behind the shoulders: from where the eye was left to the body's own, the lens with it
      if (!fi.de) { if (fi.volta < 0) { fi.volta = 0; poe(cam, q, q.s); } fi.de = { p: cam.position.clone(), q: cam.quaternion.clone(), f: cam.fov }; if (!fi.mapa && !fi.chega) tela(false); }
      fi.volta += rdt; corpo(); if (!fi.mapa) semQuem(fi, q); const k = suave(Math.min(1, fi.volta / VOLTA)); // (whom the shot left out comes back with the hands, not in the middle of the way)
      const p1 = cam.position.clone(), q1 = cam.quaternion.clone();
      cam.position.copy(fi.de.p).lerp(p1, k); cam.quaternion.copy(fi.de.q).slerp(q1, k); cam.fov = G.lerp(fi.de.f, cam.fov, k); cam.updateProjectionMatrix(); if (k >= 1) acaba(fi); return true;
    }
    if (fi.t >= q.s && fi.i + 1 < fi.planos.length) { fi.i++; fi.t = 0; q = fi.planos[fi.i]; luzDo(fi, q); }
    if (fi.t >= q.s && !fi.sai) { fi.sai = true; fi.n++; cena(); if (filme !== fi) return false; } // (the last shot's end held in the dark while the next palace comes)
    poe(cam, q, fi.t); semQuem(fi, q);
    if (sheet) sheet.style.opacity = Math.max(0, 1 - Math.min(fi.t, q.s - fi.t) / 0.22).toFixed(2); // (a blink of dark between two shots)
    return true;
  }
  Pa.olho = olho;

  // ------------------------------ the screen ------------------------------
  const root = () => document.getElementById('inc-root');
  function monta() {
    const r = root(), hud = document.getElementById('inc-hud'); if (!r || !hud || bar) return;
    bar = document.createElement('div'); bar.className = 'ps-bar panel hidden';
    bar.innerHTML = `<button class="ps-b" data-p="ant" title="Palácio anterior" aria-label="Palácio anterior">‹</button><div class="ps-mid"><div class="ps-cima"><button class="ps-tit" data-p="dobra"></button><div class="ps-atos"></div></div><div class="ps-chips"></div></div><button class="ps-b" data-p="prox" title="Próximo palácio" aria-label="Próximo palácio">›</button>`;
    hud.appendChild(bar);
    bar.addEventListener('mousedown', e => e.stopPropagation());
    bar.addEventListener('click', e => { const t = e.target.closest('[data-p],[data-l]'); if (!t) return; e.stopPropagation(); if (G.Audio) G.Audio.play('click');
      if (t.dataset.l) { Pa.vai(Pa.k, t.dataset.l); return; }
      const p = t.dataset.p; if (p === 'dobra') { fina = !fina; sigBar = ''; desenha(); } else if (p === 'ant') Pa.vai(Pa.k - 1, 'fora'); else if (p === 'prox') Pa.vai(Pa.k + 1, 'fora'); else if (p === 'hora') Pa.vira(); else if (p === 'mapa') Pa.mapa(); else if (p === 'filme') Pa.filme(true); else if (p === 'medir') G.Medida.abre(); else if (p === 'gente') G.GenteCena.entra('passeio'); else if (p === 'fim') Pa.fim(); });
    card = document.createElement('div'); card.className = 'ps-card hidden'; r.appendChild(card);
    sheet = document.createElement('div'); sheet.className = 'ps-film hidden'; r.appendChild(sheet);
    leg = document.createElement('div'); leg.className = 'ps-leg hidden'; r.appendChild(leg);
    const sai = e => { if (!filme) return; e.stopPropagation(); e.preventDefault(); Pa.filme(false); };
    card.addEventListener('click', sai); sheet.addEventListener('click', sai); card.addEventListener('touchend', sai); sheet.addEventListener('touchend', sai);
  }
  // the title over the dark, while the hall is made behind it
  function titulo(b) {
    monta(); if (!card) return; if (!b) { card.classList.add('sai'); tCard = 0.8; return; }
    const N = Pa.nome(b); const r = G.Casa && G.Casa.lordOf ? G.Casa.lordOf(b) : null;
    card.className = 'ps-card'; tCard = 0; tArte = 0; const NB = G.Nobre3D; const falta = NB && NB.on && NB.on() && NB.FEITOS && !NB.FEITOS.includes(povoDe(b));
    card.innerHTML = `<i></i><b>${esc(N.titulo)}</b><span>${esc(N.cidade)}${r ? ` · onde governa ${esc(r.name)}` : ''}</span><i></i><em>${falta ? 'a arte deste povo ainda está no ateliê' : ''}</em>`;
  }
  const tela = on => { monta(); const r = root(); if (r) { r.classList.toggle('ps-on-film', !!on); r.classList.toggle('ps-da-foto', !!on && !!filme && !!filme.foto); } if (sheet) { sheet.classList.toggle('hidden', !on); sheet.style.opacity = 0; } if (leg && !on && !calado) leg.classList.add('hidden'); };
  // (the place's name in the lower band, and how to go on without waiting)
  function legenda(t, faz, linha) { if (!leg) return; leg.className = 'ps-leg' + (linha === undefined ? '' : ' foto'); leg.innerHTML = `<b>${esc(t)}</b><span>${linha !== undefined ? esc(linha) : `${G.Input3D.device === 'touch' ? 'toque' : 'qualquer tecla'} para ${faz || 'seguir'}`}</span>`; leg.classList.toggle('hidden', !t); }
  function desenha() {
    monta(); if (!bar) return; const vis = Pa.on && !filme && G.Modes.inc() && !G.IncUI.hudOff(); const r = root(); r.classList.toggle('ps-on', vis);
    const b = vis ? G.S.buildings.get(Pa.b) : null; if (vis && !b) { Pa.on = false; return; }
    // (a phone upright: the bar under the panel of who one is, wherever that ends — a line more in it, what the arms carry, and the bar lay over
    // it, L-2621)
    if (vis) { const w = r.querySelector('.ih-who'), q = w && innerWidth <= 760 && innerHeight >= 500 ? w.getBoundingClientRect() : null; const t = q && q.height > 0 ? Math.ceil(q.bottom + 8) + 'px' : ''; if (t !== topo) { topo = t; if (t) r.style.setProperty('--ps-top', t); else r.style.removeProperty('--ps-top'); } }
    // (and the news under the bar as it stands: with a height guessed for it, a news of two lines went under it — L-2485)
    if (vis) { const q = bar.getBoundingClientRect(), h = q.height > 0 ? Math.ceil(q.bottom + 8) + 'px' : ''; if (h !== pe) { pe = h; if (h) r.style.setProperty('--ps-b', h); else r.style.removeProperty('--ps-b'); } }
    const mp = vis && Pa.temMapa(b); const sig = vis ? [Pa.b, Pa.onde, Pa.vitrine() ? (Pa.noite() ? 'n' : 'd') : '-', mp ? 'm' : '', fina ? 'f' : '', G.Input3D.device].join('|') : ''; if (sig === sigBar) return; sigBar = sig;
    bar.classList.toggle('hidden', !vis); bar.classList.toggle('fina', fina); if (!vis) return; const N = Pa.nome(b), n = Pa.sedes().length;
    const k = a => (G.Input3D.device === 'touch' ? '' : `<kbd>${esc(G.Input3D.label(a))}</kbd>`);
    { const e = bar.querySelector('.ps-tit'), d = fina ? 'Abrir o passeio pelos palácios' : 'Recolher o passeio'; e.innerHTML = `<b>${esc(N.titulo)}</b><small>${esc(N.cidade)} · ${Pa.k + 1} de ${n}</small><i></i>`; e.title = d; e.setAttribute('aria-expanded', String(!fina)); } bar.querySelectorAll('.ps-b').forEach((e, i) => { e.innerHTML = i ? `›${k('passeioProx')}` : `‹${k('passeioAnt')}`; }); // (the key of each arrow on the arrow: beside the name they cut it short)
    const c = bar.querySelector('.ps-chips'); c.innerHTML = Pa.lugares(b).map(q => `<button data-l="${q.id}" class="${q.id === Pa.onde ? 'on' : ''}">${q.nome}</button>${mp && q.id === Pa.onde ? `<button data-p="mapa" class="ps-mapa">Ver o mapa${k('passeioMapa')}</button>` : ''}`).join('') + (Pa.vitrine() && povoDe(b) === 'grego' && G.GenteCena ? '<button data-p="gente">A gente nova</button>' : '');
    // (the places go by under the finger when they do not fit, the one one is at in sight; what is done stays at hand beside the name, never past the edge)
    const o = c.querySelector('.on'), u = c.querySelector('.ps-mapa') || o; if (o && c.clientWidth) { c.classList.toggle('mais', c.scrollWidth > c.clientWidth + 4); c.scrollLeft = (o.offsetLeft + u.offsetLeft + u.offsetWidth - c.clientWidth) / 2 - c.offsetLeft; }
    const ato = (p, i, t, d) => `<button data-p="${p}" title="${d}" aria-label="${d}">${i}${t ? `<span> ${t}</span>` : ''}</button>`, nt = Pa.noite();
    bar.querySelector('.ps-atos').innerHTML = (Pa.vitrine() ? ato('hora', nt ? '☀' : '☾', nt ? 'Dia' : 'Noite', nt ? 'Ver de dia' : 'Ver de noite') : '') + ato('filme', '▶', 'Filme', 'Filme dos palácios') + (Pa.vitrine() && G.Medida ? ato('medir', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3.6 17.4a8.6 8.6 0 1 1 16.8 0M12 15.6l4.1-5.8M7.4 12.2l.9.6M12 8.2v1.2" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/></svg>', 'Medir', 'Medir quanto do jogo esta máquina aguenta') : '') + ato('fim', '✕', '', 'Fechar o passeio');
  }
  let dT = 0;
  if (G.IncUI && G.IncUI.frames) G.IncUI.frames.push(rdt => {
    if (escuro) { if (G.Modes.is('INC')) G.Realm.folga = FOLGA; else escuro = false; } // (behind the dark: Realm.folga)
    if (tCard < 0) { tCard += rdt; if (tCard >= 0) titulo(null); } // (the title held over the first of the picture)
    else if (tCard > 0) { tCard -= rdt; if (tCard <= 0 && card) card.className = 'ps-card hidden'; }
    // (the dark that lasts says why)
    if (card && tCard === 0 && !card.classList.contains('hidden')) { tArte += rdt; const em = card.querySelector('em'), b = G.S.buildings.get(Pa.b); if (em && b && tArte > 1.4) { const t = arte(b, Pa.onde) === 'vindo' ? 'trazendo a arte deste povo…' : em.dataset.v ? '' : em.textContent; if (em.textContent !== t) { em.textContent = t; em.dataset.v = 1; } } }
    if (chegou && G.Modes.inc()) { const f = chegou; chegou = null; f(); }
    if (calado > 0 && !filme) { calado -= rdt; if (calado <= 0 || !Pa.quieto() || !G.Modes.inc() || G.Modes.panel()) entrega(); } // (a step, the time, or a panel asked for)
    if (vemT > 0) { vemT -= rdt; if (vemT <= 0) { const r = root(); if (r) r.classList.remove('ps-vem'); if (leg && leg.classList.contains('sai')) leg.className = 'ps-leg hidden'; } }
    if (filme && filme.mapa && !G.Modes.inc()) { solta(); G.Modes.olho = null; } // (death, a load, the god's view: the eye over the table goes with the body)
    if (!Pa.on && !sigBar) return; if (Pa.on && !G.Modes.inc() && !G.Modes.is('TO_INC')) { Pa.on = false; if (filme) { filme = null; G.Modes.olho = null; tela(false); } }
    dT -= rdt; if (dT > 0) return; dT = 0.2; desenha();
  });
  if (G.Input3D && G.Input3D.def) {
    const In = G.Input3D; In.def('passeioAnt', 'Passeio pelos palácios: o anterior', ['pageup']); In.def('passeioProx', 'Passeio pelos palácios: o próximo', ['pagedown']); In.def('passeioLugar', 'Passeio pelos palácios: outro lugar do palácio', ['home']); In.def('passeioHora', 'Passeio pelos palácios: dia ou noite (no mundo da vitrine)', ['end']); In.def('passeioMapa', 'Passeio pelos palácios: olhar o mapa do reino (no conselho)', ['insert']);
    In.on('passeioAnt', () => { if (Pa.on) Pa.vai(Pa.k - 1, 'fora'); return Pa.on; }); In.on('passeioProx', () => { if (Pa.on) Pa.vai(Pa.k + 1, 'fora'); else Pa.comeca(); return true; });
    In.on('passeioLugar', () => { if (Pa.on) passo(1); return Pa.on; }); In.on('passeioHora', () => { if (Pa.on) Pa.vira(); return Pa.on; }); In.on('passeioMapa', () => Pa.on && Pa.mapa());
  }
  if (G.MapaUI && G.MapaUI.liga && G.Interact && G.IncUI) G.MapaUI.liga(); // (the map's screen joins the keys and the hands: all of the body's files are here now)
})(window.G);
