'use strict';
// ============================================================
//  The posts (interiors 3, front O; D-971, D-1000 to D-1004): where, in a building, each one who works there, serves there, is
//  kept there or comes there does what they do — the anvil's side of the smith, the straw of the prisoner, the head of the
//  council's table —, read from its plan. One list for whoever asks: a trade's errand, the body's verbs, the animation, the proofs.
//  Only read: pure, derived from the plan, never stored; the plan is the interiors.js' and this file never changes it.
//
//  ---- THE MANUAL (for the trades that come) ----
//
//  In.postos(b) → [post, …], frozen, in the plan's order ([] for a building with no plan, one not finished, a ruin):
//    { id, papel, oficio, faz, lv, x, z, room, item, senta }      the contract (planos/interiores-3-contrato.md)
//    + { fn, use, q, ry, st, on, chao, ok, de }
//    papel   who: 'carcereiro', 'preso', 'governante', 'fregues'…   — the vocabulary: In.PAPEIS
//    oficio  the trade the world's share-out gives (v.role: 'carcereiro', 'copista'…), '' for a condition or a function
//    faz     what is done there: 'escrever', 'vigiar', 'dormir'…
//    lv x z  the storey and the point, in metres of the lot (the world's tile: b.x + x / 4, b.y + z / 4); ry the way one faces
//    room fn the room's id and what the room is; item the piece's id, or the mark's ('<b>:m0'), null for a bare floor
//    use q   the plan's own use of the place and which of the piece's places it is: what the share-out of places understands
//    senta   1 where one sits ON the piece there; st the 3D's state word there; on 1 where the place is on the piece
//    chao    1 where the work is done seated and there is no seat: on the ground (a scribe at a desk with no stool — for the recipes)
//    ok      1 where the body gets there on foot from the door (0 is a finding: qa/postos.js, qa/postos-inv.js)
//    de      who said it: 'planta' (the recipe), 'regra' (a rule of the type), 'tabela' (the table below)
//  In.postosDe(b, { papel, oficio, faz, fn, room, item, lv }) → those of them that fit (a list accepted in each field)
//  In.postosJa(b) → the same list if the plan is already made, else null and the plan put in line: for the drawing and the screens.
//
//  THE STEP AND THE DRAWING. A plan is a function of the building's record: In.postos makes it now if it is not made (In.plan, as
//  G.Space.planNow), so the world's step always has the answer — it never decides anything by «is the plan made yet». The drawing
//  must not stop a frame for a plan: it asks In.postosJa.
//
//  WHO SAYS A POST, the first wins at one place:
//    1. the recipe, where it knows (D-993): P.at / P.place / P.marks / P.zone / P.groups with { papel, oficio, faz };
//    2. a rule of the type: In.postoRule(tipo, fn), from the trade's own file — never by editing this one;
//    3. the tables: In.postoUso (by the plan's use) and In.postoPeca (by the piece), which any file may add to.
//
//  A NEW TRADE, in its own file (this one loads right after the interiors.js: every int-*.js may say it as it loads; a file before
//  them in index.html — an act-*.js — says it in a G.worldHooks.push, with a function of its own, not one made anew each time):
//    In.postoUso('sondar', { papel: 'fiscal', oficio: 'fiscal' });                      // a new use of a place, whatever the piece
//    In.postoPeca('mesa-alfandega', 'conferir', { papel: 'fiscal', oficio: 'fiscal' }); // that piece's use only
//    In.postoRule('cadeia', K => [
//      ...K.nas('mesa-escriba', 'escrever', { papel: 'chefe-da-guarda', oficio: 'guarda' }),   // who sits at a piece already there
//      K.chao(K.sala('corredor'), K.porta(), 0.9, { papel: 'guarda', oficio: 'guarda', faz: 'vigiar' }), // a bare floor, on foot
//    ]);
//  The rule is pure (the plan and nothing else: no world, no chance, nothing written) and says nothing where the plan has not got
//  what it needs (null is left out). Its key is a building's type ('grande_palacio') or its use ('palacio': the three palaces;
//  'casa': every house). A papel new to the game goes to In.PAPEIS with its words (In.postoPapel('fiscal', 'o fiscal')).
//
//  TO TAKE A POST. The share-out of the places (In.places) gives the places of pieces and of marks: the errand names it —
//  t.use = p.use; t.item = p.item —, or holds it, In.hold(v, b, p.use, In.postoEscolhe(p)). A post on a bare floor or in a zone has
//  no place in the share-out (item null): who works standing with no piece is better given a P.marks by the recipe.
//  The seats of the rows (the theatre, the arena) are not listed one by one: In.table(b).rows has them.
// ============================================================
(function (G) {
  const In = G.Interiors; if (!In) return;
  const r2 = x => Math.round(x * 100) / 100;
  const isIn = (want, x) => want === undefined || want === null || want === '*' || (Array.isArray(want) ? want.includes(x) : want === x);

  // ------------------------------ the words ------------------------------
  // (every papel a post may have, and how the game says it: a post with another is a finding of the checker)
  const PAPEIS = In.PAPEIS = {
    // who rules, and the court
    governante: 'quem governa', arauto: 'o arauto', conselheiro: 'o conselheiro', cortesao: 'o cortesão', suplicante: 'quem pede audiência', escriba: 'o escriba', secretario: 'o secretário', tesoureiro: 'o tesoureiro', comandante: 'o comandante', conviva: 'o conviva', servente: 'o servente', familia: 'a família de quem governa', hospede: 'o hóspede',
    // the law and the arms
    guarda: 'o guarda', carcereiro: 'o carcereiro', preso: 'o preso', soldado: 'o soldado', gladiador: 'o gladiador',
    // the houses of drink and trade
    taverneiro: 'o taverneiro', cozinheiro: 'o cozinheiro', cervejeiro: 'o cervejeiro', musico: 'o músico', fregues: 'o freguês', mercador: 'o mercador', feirante: 'o feirante', estivador: 'o estivador', pescador: 'o pescador', conferente: 'quem confere a carga', entregador: 'quem entrega',
    // the workshops
    artesao: 'o artesão', ferreiro: 'o ferreiro', ourives: 'o ourives', oleiro: 'o oleiro', tecelao: 'o tecelão', acougueiro: 'o açougueiro',
    // the faith, the learning, the baths, the show
    sacerdote: 'o sacerdote', fiel: 'o fiel', ofertante: 'quem oferece', copista: 'o copista', leitor: 'o leitor', foguista: 'o foguista', banhista: 'o banhista', ator: 'o ator', orador: 'quem fala ao povo', ouvinte: 'quem ouve', passante: 'quem para para conversar', espectador: 'o espectador',
    // the houses
    morador: 'quem mora ali', visita: 'a visita',
  };
  In.postoPapel = (id, words) => { PAPEIS[id] = String(words || id); return id; };

  // ------------------------------ the tables ------------------------------
  // by the plan's use of the place, whatever the piece (a use of nobody's work — to get onto a bench, to warm oneself, to drink at a
  // fountain — is no post). faz: the use itself where not said
  const o = (papel, oficio, faz) => ({ papel, oficio: oficio || '', faz });
  const USOS = {
    trono: o('governante'), cabeceira: o('governante'), conselho: o('conselheiro'), corte: o('cortesao'), audiencia: o('suplicante'), fila: o('suplicante'), arauto: o('arauto'), vigiar: o('guarda', 'guerreiro'), 'posto-guarda': o('guarda', 'guerreiro', 'vigiar'),
    remendar: o('pescador', 'pescador'), escrever: o('escriba', 'escriba'), arquivar: o('escriba', 'escriba'), consultar: o('comandante', 'guerreiro'), conferir: o('conferente'), entregar: o('entregador'), reclinar: o('conviva'), servir: o('servente'),
    armar: o('soldado', 'guerreiro'), treinar: o('soldado', 'guerreiro'), lutar: o('gladiador', 'ator'), atuar: o('ator', 'ator'), tocar: o('musico'), assistir: o('espectador'),
    cozinhar: o('cozinheiro', 'cozinheiro'), assar: o('cozinheiro', 'cozinheiro'), mexer: o('cervejeiro', 'cervejeiro'), vender: o('mercador', 'mercador'), comprar: o('fregues'),
    trabalhar: o('artesao'), cortar: o('artesao'), tecer: o('tecelao', 'tecelao'), forjar: o('ferreiro', 'ferreiro'), martelar: o('ferreiro', 'ferreiro'), temperar: o('ferreiro', 'ferreiro'), tornear: o('oleiro', 'oleiro'), cozer: o('oleiro', 'oleiro'), amassar: o('oleiro', 'oleiro'), moldar: o('oleiro', 'oleiro'), lavrar: o('ourives', 'ourives'), fundir: o('ourives', 'ourives'), pendurar: o('acougueiro', 'acougueiro'),
    oficiar: o('sacerdote', 'sacerdote'), acender: o('sacerdote', 'sacerdote'), ofertar: o('ofertante'), rezar: o('fiel'), ler: o('leitor'), alimentar: o('foguista', 'foguista'), banhar: o('banhista'), despir: o('banhista'),
    falar: o('orador'), discursar: o('orador'), ouvir: o('ouvinte'), conversar: o('passante'),
  };
  // (the uses that alone say nobody: the way onto a piece, and what the rules of each type say who does — a seat, a bed, a store)
  In.POSTO_SEM = new Set(['acesso', 'entrar', 'topo', 'aquecer', 'beber', 'sentar', 'comer', 'deitar', 'guardar', 'pegar', 'cuidar']);
  // by the piece and its use, in any building
  const PECAS = {
    chaves: { pegar: o('carcereiro', 'carcereiro', 'chaves') },
    palha: { deitar: o('preso', '', 'dormir') },
    trono: { sentar: o('governante', '', 'trono') },
    'trono-estado': { sentar: o('governante', '', 'trono') },
    'estante-arquivo': { guardar: o('escriba', 'escriba', 'arquivar') },
    'mesa-mapa': { conferir: o('comandante', 'guerreiro', 'consultar') },
    'mesa-conselho': { conferir: o('secretario', 'escriba') },
  };
  In.postoUso = function (use, d) { if (use && d && d.papel) USOS[use] = o(d.papel, d.oficio, d.faz); else delete USOS[use]; sayVer++; };
  In.postoPeca = function (kind, use, d) { const P = PECAS[kind] || (PECAS[kind] = {}); if (d && d.papel) P[use] = o(d.papel, d.oficio, d.faz); else delete P[use]; sayVer++; };
  let sayVer = 0; // (a table or a rule more: the lists kept are read again)

  // ------------------------------ the rules of the types ------------------------------
  const RULES = new Map();
  In.postoRule = function (tipo, fn) { if (typeof fn !== 'function') { RULES.delete(tipo); sayVer++; return; } let L = RULES.get(tipo); if (!L) RULES.set(tipo, L = []); if (L.includes(fn)) return; L.push(fn); sayVer++; }; // (the same rule twice — a file that says it in a world hook — is one)

  // ------------------------------ reading a plan ------------------------------
  const STANDS = { sit: 1, eat: 1, rock: 1, sittalk: 1 };
  const APPROACH = { acesso: 1, entrar: 1 };
  const ONTO = 1.2; // (the stride within which a standing place of a piece is the way onto it: interiors.js, ontoOf)
  const offR = (it, sp) => Math.hypot(Math.max(it.r[0] - sp.x, 0, sp.x - it.r[2]), Math.max(it.r[1] - sp.z, 0, sp.z - it.r[3]));
  // (one gets to a place standing where the body fits; on a piece, by one of its standing places that does — as the share-out has it)
  const okOf = (it, sp) => { if (!sp.on) return sp.ok ? 1 : 0; const L = it.spots.filter(q => !q.on); const N = it.r ? L.filter(q => offR(it, q) <= ONTO) : L; return (N.length ? N : L).some(q => q.ok) ? 1 : 0; };
  const post = (p, place, d, at) => Object.freeze({
    id: p.id + ':p:' + place, papel: d.papel, oficio: d.oficio || '', faz: d.faz || at.use || '', lv: at.lv, x: at.x, z: at.z, room: at.room, item: at.item, senta: at.on && STANDS[at.st] ? 1 : 0,
    fn: (p.rooms[at.room] || {}).fn || '', use: at.use || '', q: at.q, ry: at.ry || 0, st: at.st || 'idle', on: at.on ? 1 : 0, chao: at.chao || (STANDS[at.st] && !at.on) ? 1 : 0, ok: at.ok ? 1 : 0, de: at.de,
  });
  const stateOf = use => (In.USE_ST || {})[use] || 'idle';
  const atItem = (it, q, de) => { const sp = it.spots[q]; return { lv: it.lv, x: sp.x, z: sp.z, ry: sp.ry, room: it.room, item: it.id, use: sp.use, q, on: sp.on, st: stateOf(sp.use), ok: okOf(it, sp), de }; };
  const markId = (p, M) => p.id + ':m' + M.id;
  const atMark = (p, M, j, de) => { const q = M.pts[j]; const st = M.st || stateOf(M.use); return { lv: M.lv, x: q.x, z: q.z, ry: q.ry, room: M.room, item: markId(p, M), use: M.use, q: j, on: 0, st: STANDS[st] ? 'rest' : st, chao: STANDS[st] ? 1 : 0, ok: q.ok ? 1 : 0, de }; };

  // the kit a rule works with: the plan (K.p) and how to say a post on it. Each of these gives a post, a list of them, or null
  function kitOf(p) {
    const K = { p, tipo: p.type, uso: p.use, povo: p.style };
    K.salas = fn => p.rooms.filter(m => isIn(fn, m.fn));
    K.sala = fn => K.salas(fn)[0] || null;
    K.pecas = (kind, fn) => p.items.filter(it => isIn(kind, it.kind) && isIn(fn, (p.rooms[it.room] || {}).fn));
    K.porta = () => (p.entrance ? { lv: p.entrance.lv || 0, x: p.entrance.x, z: p.entrance.z } : null);
    // (every place of that use on a piece)
    K.na = (it, use, d) => (it ? it.spots.map((sp, q) => (isIn(use, sp.use) && !APPROACH[sp.use] ? say(p, it.id.slice(String(p.id).length + 1) + '.' + q, d, atItem(it, q, 'regra')) : null)).filter(Boolean) : []);
    // (and on every piece of a kind, in the rooms of a kind)
    K.nas = (kind, use, d, fn) => K.pecas(kind, fn).flatMap(it => K.na(it, use, d));
    K.nasMarcas = (use, d, fn) => (p.marks || []).filter(M => isIn(use, M.use) && isIn(fn, (p.rooms[M.room] || {}).fn)).flatMap(M => M.pts.map((q, j) => say(p, 'm' + M.id + '.' + j, d, atMark(p, M, j, 'regra'))));
    // (standing on a bare floor of a room, near a point of it — a piece, the door, [x, z] —, at least that far from its middle: the
    // nearest place where the whole body stands, the door reaches, and off the places of use of the pieces; null where there is none)
    K.chao = (room, near, far, d) => {
      if (!room || !near || !p.reach) return null; const at = Array.isArray(near) ? { lv: room.lv, x: near[0], z: near[1] } : near; if ((at.lv || 0) !== room.lv) return null;
      const R = room.r, busy = p.items.filter(it => it.lv === room.lv).flatMap(it => it.spots).concat((p.marks || []).filter(M => M.lv === room.lv).flatMap(M => M.pts));
      for (let rad = far || 0; rad <= (far || 0) + 2.5; rad += 0.25) { const n = Math.max(1, Math.round(2 * Math.PI * rad / 0.4));
        for (let k = 0; k < n; k++) { const a = k / n * Math.PI * 2; const x = r2(at.x + Math.sin(a) * rad), z = r2(at.z + Math.cos(a) * rad);
          if (x < R[0] + 0.3 || x > R[2] - 0.3 || z < R[1] + 0.3 || z > R[3] - 0.3 || !In.inRoomPt(room, x, z, -0.3) || !In.standsAt(p, room.lv, x, z, In.BODY.r) || !In.fitStand(p, room.lv, x, z, null) || busy.some(q => Math.hypot(q.x - x, q.z - z) < 0.55)) continue;
          return say(p, 'c' + room.lv + ':' + x + ':' + z, d, { lv: room.lv, x, z, ry: r2(Math.atan2(x - at.x, z - at.z)), room: room.id, item: null, use: d.faz || '', q: -1, on: 0, st: d.st || 'idle', ok: 1, de: 'regra' }); } }
      return null;
    };
    // (this place is nobody's post here, whatever the tables say)
    K.nao = (kind, use, fn) => K.nas(kind, use, { papel: '' }, fn);
    return K;
  }
  const say = (p, place, d, at) => ({ place, d, at }); // (what a rule says of a place: made a post where nobody said it before)

  // the posts of a plan made — the proofs' and the sample plans' door; In.postos is this one of a building's own plan
  In.postosDaPlanta = function (p) {
    if (!p || !p.ok || !p.items) return Object.freeze([]);
    const byId = new Map(p.items.map(it => [it.id, it]));
    // (a place the plan itself gives up — the body does not fit — beside another of the same use on the same piece is no post: the
    // share-out never gives it; where all of them are so, the post stands with ok 0, and is a finding)
    const spare = at => { if (at.ok || at.q < 0) return false; const it = byId.get(at.item); return !!it && it.spots.some((sp, q) => sp.use === at.use && okOf(it, sp)); };
    const by = new Map(); const order = []; const put = (place, d, at) => { if (by.has(place)) return; by.set(place, d && d.papel && !spare(at) ? post(p, place, d, at) : null); order.push(place); };
    const cut = it => it.id.slice(String(p.id).length + 1); // (the piece's number in its plan)
    // ---- 1. what the recipe says (D-993): the pieces with a papel, the seats of a group, the marks, the zones
    const seats = it => it.spots.map((sp, q) => q).filter(q => { const sp = it.spots[q]; return sp.on && !APPROACH[sp.use]; });
    for (const it of p.items) {
      if (!it.papel) continue; const works = it.spots.map((sp, q) => q).filter(q => !APPROACH[it.spots[q].use]);
      // (the places the word itself names, else those the table knows somebody works at, else all of them)
      let L = works.filter(q => it.spots[q].use === it.faz); if (!L.length) L = works.filter(q => (PECAS[it.kind] || {})[it.spots[q].use] || USOS[it.spots[q].use]); if (!L.length) L = works;
      for (const q of L) put(cut(it) + '.' + q, it, atItem(it, q, 'planta'));
    }
    for (const g of p.groups || []) for (const id of g.items || []) { const it = byId.get(id); if (it) for (const q of seats(it)) put(cut(it) + '.' + q, g, atItem(it, q, 'planta')); }
    for (const M of p.marks || []) if (M.papel) M.pts.forEach((q, j) => put('m' + M.id + '.' + j, M, atMark(p, M, j, 'planta')));
    for (const z of p.zones || []) { if (!z.papel) continue; const cx = r2((z.r[0] + z.r[2]) / 2), cz = r2((z.r[1] + z.r[3]) / 2); const pt = p.reach ? In.fitStand(p, z.lv, cx, cz, null) : null;
      put('z' + z.id, z, { lv: z.lv, x: pt ? pt[0] : cx, z: pt ? pt[1] : cz, ry: 0, room: z.room, item: null, use: z.faz || '', q: -1, on: 0, st: 'idle', ok: pt ? 1 : 0, de: 'planta' }); }
    // ---- 2. the rules of the type, the last registered first — a trade that comes says more than the ones before it —, of its type,
    // of its use, of every building
    const L = []; for (const k of [p.type, p.use !== p.type ? p.use : null, '*']) if (k && RULES.has(k)) L.push(...RULES.get(k).slice().reverse());
    if (L.length) { const K = kitOf(p); for (const f of L) for (const s of [].concat(f(K) || []).flat(3)) if (s && s.place) put(s.place, s.d, s.at); }
    // ---- 3. the tables
    for (const it of p.items) { const mine = PECAS[it.kind]; it.spots.forEach((sp, q) => { const d = (mine && mine[sp.use]) || USOS[sp.use]; if (d) put(cut(it) + '.' + q, d, atItem(it, q, 'tabela')); }); }
    for (const M of p.marks || []) { const d = USOS[M.use]; if (d) M.pts.forEach((q, j) => put('m' + M.id + '.' + j, d, atMark(p, M, j, 'tabela'))); }
    return Object.freeze(order.map(k => by.get(k)).filter(Boolean));
  };

  // ------------------------------ the doors ------------------------------
  // (kept by the plan's key, as the table of places is: the step asks again and again, and the plans' cache holds fewer)
  const kept = new Map(); G.worldHooks.push(() => kept.clear());
  const NONE = Object.freeze([]);
  const works = b => !!(b && b.built && b.type !== 'ruin'); // (nobody has a post in a site or in a ruin)
  In.postos = function (b) {
    const key = works(b) ? In.keyOf(b) : null; if (!key) return NONE; const c = kept.get(b.id); if (c && c.key === key && c.ver === sayVer) return c.out;
    const out = In.postosDaPlanta(In.plan(b)); kept.set(b.id, { key, ver: sayVer, out }); if (kept.size > In.SHELLS) kept.delete(kept.keys().next().value); return out;
  };
  In.postosJa = function (b) {
    const key = works(b) ? In.keyOf(b) : null; if (!key) return NONE; const c = kept.get(b.id); if (c && c.key === key && c.ver === sayVer) return c.out;
    return In.want(b) ? In.postos(b) : null;
  };
  In.postosDe = (b, w) => In.postos(b).filter(p => !w || (isIn(w.papel, p.papel) && isIn(w.oficio, p.oficio) && isIn(w.faz, p.faz) && isIn(w.fn, p.fn) && isIn(w.room, p.room) && isIn(w.item, p.item) && isIn(w.lv, p.lv)));
  In.postoEscolhe = p => L => L.find(e => e.item === p.item && e.q === p.q) || null; // (for In.hold: that very place, or none)

  // ------------------------------ the buildings of today ------------------------------
  // what the pieces of today's plans are in each building, by the same door the trades use: [the piece, its use, the room, who]
  const rows = L => K => L.flatMap(([kind, use, fn, d]) => (d ? K.nas(kind, use, d, fn) : K.nao(kind, use, fn)));
  const SIT = ['sentar', 'comer'];
  In.postoRule('taverna', rows([
    [['balcao', 'balcao-alvenaria'], 'vender', '*', o('taverneiro', 'taverneiro', 'servir')],
    ['*', 'deitar', 'aposento', o('taverneiro', 'taverneiro', 'dormir')],
    ['*', SIT, ['salao', 'terreiro', 'galeria'], o('fregues', '', 'beber')],
    ['cesto', 'guardar', 'cozinha', o('cozinheiro', 'cozinheiro', 'guardar')],
    [['pipas', 'barril', 'anforeira'], 'guardar', '*', o('taverneiro', 'taverneiro', 'guardar')],
  ]));
  // (upstairs, where the keeper has no room of his own — the taberna —, the first bed is his; every other one is the guests')
  In.postoRule('taverna', K => { let own = !K.sala('aposento'); return K.pecas('*', 'quarto').map(it => { const L = K.na(it, 'deitar', own ? o('taverneiro', 'taverneiro', 'dormir') : o('hospede', '', 'dormir')); if (L.length) own = false; return L; }); });
  In.postoRule('cadeia', rows([
    ['mesa-escriba', 'escrever', '*', o('carcereiro', 'carcereiro', 'escrever')],
    ['catre', 'deitar', '*', o('carcereiro', 'carcereiro', 'dormir')],
    ['*', 'sentar', ['corredor', 'guarda', 'salao'], o('carcereiro', 'carcereiro', 'velar')],
  ]));
  In.postoRule('quartel', rows([
    ['mesa-escriba', 'escrever', '*', o('comandante', 'guerreiro', 'escrever')],
    ['*', 'deitar', '*', o('soldado', 'guerreiro', 'dormir')],
    ['*', SIT, '*', o('soldado', 'guerreiro', 'comer')],
  ]));
  const THRONE = [['trono', 'trono-estado'], 'sentar', '*', o('governante', '', 'trono')];
  const COURT = [
    THRONE,
    [['cofre', 'arca-ferro'], 'guardar', ['tesouro', 'conselho', 'trono'], o('tesoureiro', '', 'guardar')],
    [['arca', 'estante'], 'guardar', ['escritorio', 'estudo', 'gabinete', 'arquivo'], o('escriba', 'escriba', 'arquivar')],
    ['mesa-escriba', 'escrever', 'conselho', o('secretario', 'escriba', 'escrever')],
    ['armeiro', 'armar', '*', o('guarda', 'guerreiro', 'armar')],
    ['*', 'deitar', ['guarda', 'servico'], o('guarda', 'guerreiro', 'dormir')],
    ['*', 'sentar', 'guarda', o('guarda', 'guerreiro', 'velar')],
    ['*', 'deitar', 'hospedes', o('hospede', '', 'dormir')],
    ['*', 'deitar', '*', o('familia', '', 'dormir')],
    ['banco', 'sentar', ['audiencia', 'vestibulo', 'antecamara', 'patio'], o('suplicante', '', 'esperar')],
    [['banco', 'banco-corte'], 'sentar', 'trono', o('cortesao', '', 'corte')],
    ['*', SIT, ['banquete', 'trono', 'jantar'], o('conviva', '', 'comer')],
  ];
  In.postoRule('palacio', rows(COURT)); In.postoRule('paco', rows(COURT));
  In.postoRule('armazem', rows([['estrado', 'entregar', '*', o('estivador', 'estivador', 'entregar')]]));
  In.postoRule('feira', rows([[['banca', 'banquinha', 'balcao', 'balcao-alvenaria'], 'vender', '*', o('feirante', 'feirante', 'vender')]]));
  In.postoRule('forja', rows([['bancada', 'trabalhar', '*', o('ferreiro', 'ferreiro', 'trabalhar')], ['cepo', 'cortar', '*', o('ferreiro', 'ferreiro', 'cortar')]]));
  In.postoRule('olaria', rows([['bancada', 'trabalhar', '*', o('oleiro', 'oleiro', 'trabalhar')]]));
  In.postoRule('tecelagem', rows([['bancada', 'trabalhar', '*', o('tecelao', 'tecelao', 'trabalhar')]]));
  In.postoRule('acougue', rows([['cepo', 'cortar', '*', o('acougueiro', 'acougueiro', 'cortar')], [['balcao', 'balcao-alvenaria', 'banca'], 'vender', '*', o('acougueiro', 'acougueiro', 'vender')]]));
  In.postoRule('templo', rows([['*', 'sentar', '*', o('fiel', '', 'rezar')], ['cofre', 'guardar', '*', o('sacerdote', 'sacerdote', 'guardar')], ['*', 'cozinhar', '*', null]]));
  In.postoRule('biblioteca', rows([
    ['*', 'cozinhar', '*', null], // (the reading hall's fire warms the readers: nobody cooks among the scrolls)
    ['mesa-escriba', 'escrever', '*', o('copista', 'copista', 'escrever')],
    [['estante', 'arca'], 'guardar', '*', o('copista', 'copista', 'arquivar')],
    ['*', 'sentar', '*', o('leitor', '', 'ler')],
  ]));
  In.postoRule('banhos', rows([['lenha', 'pegar', '*', o('foguista', 'foguista', 'pegar')], ['*', 'sentar', '*', o('banhista', '', 'descansar')]]));
  In.postoRule('teatro', rows([THRONE, ['*', 'audiencia', '*', null], ['cabide', 'despir', '*', o('ator', 'ator', 'vestir')], ['*', 'sentar', ['camarim', 'preparacao', 'bastidores'], o('ator', 'ator', 'esperar')], ['*', SIT, '*', o('espectador', '', 'assistir')]]));
  In.postoRule('maravilha', rows([THRONE, ['*', 'audiencia', '*', null], ['*', SIT, '*', o('espectador', '', 'assistir')]]));
  In.postoRule('casa', rows([
    ['*', ['cozinhar', 'assar', 'aquecer'], '*', o('morador', '', 'cozinhar')], // (the brazier too: the household cooks at it — act-lar.js)
    ['*', 'deitar', '*', o('morador', '', 'dormir')],
    ['berco', 'cuidar', '*', o('morador', '', 'cuidar')],
    ['*', 'sentar', 'vestibulo', o('visita', '', 'esperar')],
    ['*', SIT, '*', o('morador', '', 'comer')],
  ]));
})(window.G);
