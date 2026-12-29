'use strict';
// ============================================================
//  A vida em casa (o Patch 2, a Parte 3). Quem mora numa casa vive
//  nela: deita na sua hora e levanta na sua — o relógio de cada um:
//  o pequeno cedo, o velho de madrugada, o taverneiro depois de
//  fechar a taverna —, ceia o que a despensa tem, cozinha no fogo
//  da casa, conversa com quem ainda está acordado, nina o bebê,
//  fica de cama quando adoece, espera quem está fora. Tudo no passo
//  do mundo e pelas portas de sempre: a tarefa pelo setTask, a
//  despensa pelo livro-razão (G.Depot), o lugar de cada um pela
//  planta da casa (o repartidor dos interiores pergunta G.Lar.want
//  e G.Lar.beds). Ninguém aparece em casa porque alguém chegou:
//  quem está fora está fora pela causa que o mundo tem — o
//  trabalho, o mar, a guerra, a festa, a cadeia —, lida, nunca
//  inventada (G.Lar.why, G.Lar.roster).
//
//  O que uma casa sabe de si (os interiores 3, a onda B, a frente B1;
//  tudo puro, e cada um com o seu vazio num save de antes):
//    L.comodos(b)  [{ id, andar, porta, fam: [ids], camas: [[peça,
//                  lugar]], salas: [cômodos], familias: [ids],
//                  entrada: { porta, lance, andar } }] — de quem é
//                  cada cômodo: um por família, no lote dela (b.lote);
//                  id é o cômodo da planta onde ela começa, salas os
//                  que são dela, familias quem encabeça cada família
//                  dali (mais de uma só onde há mais famílias do que
//                  cômodos: os parentes primeiro). Um só, de todos,
//                  onde mora uma família; fam vazia, ninguém. entrada:
//                  por onde se entra neles — a porta (o mesmo que
//                  porta) ou, onde não há nenhuma, o lance de escada
//                  que lá chega (o id em plan.stairs), e o andar em que
//                  se chega: é ali que uma família põe o que é da sua
//                  porta (os riscos, o luto, o nascimento);
//    L.familias(b) [{ id, gente: [ids] }] — as famílias de uma casa: o
//                  casal (só de gente crescida), os filhos sem par, o
//                  velho sozinho com o filho, o órfão com o tutor;
//    L.loteia(b)   { família: cômodo }, o lote como ele é hoje, ou null
//                  (uma família só) — o dia da cidade o escreve
//                  (act-casa.js), quando o que há já não vale para todas
//                  (L.loteVale(b));
//    L.nasceu(b)   { como, dia, quem } ou null — como a casa veio a
//                  quem mora nela: 'povo', 'maos', 'comprada', 'dada',
//                  'aluguel'; quem 0: ninguém ainda;
//    L.antes(b)    { quem, dia, oficios: [até quatro] } ou null — quem
//                  morou ali antes: quem encabeçava a família, o dia em
//                  que saiu, de que viviam (as sombras das ferramentas
//                  na parede). Fica enquanto a casa está vazia e nos
//                  primeiros anos de quem vem depois;
//    L.riscos(b)   { id: [o ano em que chegou, o ano em que saiu ou 0,
//                  o ano em que nasceu] } — as alturas das crianças no
//                  batente, até doze, os de quem já saiu também (a casa
//                  guarda dias; quem lê, lê anos);
//    L.veio(b, v)  o dia em que alguém veio morar nesta casa, pelo que o
//                  mundo guarda (o registro da casa, as mudanças, o dia em
//                  que a casa veio à família, o do nascimento);
//    L.nascidos(b) [[id, o ano]…] quem nasceu debaixo deste teto, do
//                  mais velho ao mais novo: pelos riscos; sem eles (um
//                  mundo de antes), por quem mora com o pai ou a mãe que
//                  já ali estava;
//    L.palmas(b)   { id: [o dia em que chegou, o dia em que saiu ou
//                  morreu, ou 0, o dia em que nasceu, a tinta: 0 ou 1] } —
//                  quem deixou a mão na parede branca (as primeiras
//                  cidades); numa casa alugada, ninguém;
//    L.lote(b)     { família: cômodo }, como o dia o deixou;
//    L.uso(b)      { bem: [quanto, o dia, o gasto de 0 a 1] } — o que
//                  esta família gastou por último e está em uso: o pano,
//                  a louça, o couro, as joias (a comida da mesa sai por
//                  L.eat, e a ceia de hoje é h.ceia). O gasto: abaixo de
//                  1/4, novo; de 1/2, usado; de 3/4, remendado; daí até
//                  1, no fim. Remendado só onde já não há outro na arca;
//    L.mudou(v)    o código da última mudança de alguém, ou ''
//                  (K.moved, act-casa.js, diz quais são);
//    L.noiteEmCasa()  o corpo do deus acordado na própria casa, do
//                  acender do fogo até o último se deitar;
//    L.ANO, L.ano(dia)  os dias de um ano da casa, e o ano de um dia.
//  A bolsa que se vê (o degrau 0, 1, 2 de uma casa) é a regra do motor
//  In.wealthRule('casa', …), registrada aqui; lê-a o G.Atmos.rich(b).
//  Conta os sinais que duram (L.duram; b.fartura, act-casa.js), nunca
//  os de um dia só.
//  Quem escreve estes campos é só o act-casa.js (e o consumo, o
//  economy.js); quem os lê, lê por aqui. Nada disto decide o que uma
//  pessoa faz, a quem ama ou o que recebe.
// ============================================================
(function (G) {
  const A = G.Act, D = G.Depot; if (!A || !D) return;
  const L = G.Lar = {};
  const AN = A.ANIM;
  // (the gestures of the house, beside the activities' own: cooking the household's supper at the fire, crouched, the whole
  // of its seconds — the god's body at the fire takes as long as anyone of the world, L.COOK —; rocking the baby, seated —
  // their poses are the 3D's, P4's; eating and sitting are the activities' file's)
  L.COOK = 9; // (seconds of the world over the fire for a household's supper)
  // (and the prayer of the faithful, kneeling — before the temple or inside it: five seconds of the world, villagers.js 'pray')
  if (A.addAnim) { A.addAnim('cozinhar', { act: 'cook', dur: L.COOK, contact: L.COOK - 0.2, hands: 2 }); A.addAnim('ninar', { act: 'rock', dur: 0, contact: 0, hands: 2 }); A.addAnim('rezar', { act: 'pray', dur: 5, contact: 4.8, hands: 0 }); }
  const housing = b => !!b && G.Village.bedsOf(b) > 0; // (a house, or the seat where who rules lives: D-205)
  // (the house that serves to live in — standing, or being raised further over its family —: G.Village.livable, L-371)
  const livable = b => G.Village.livable(b);
  const homeOf = v => { const h = v && v.home ? G.S.buildings.get(v.home) : null; return livable(h) ? h : null; };
  const isBody = v => !!(G.Possess && G.Possess.is && G.Possess.is(v));
  const food = h => D.get('h:' + h.id, 'food');

  // ------------------------------ the clock of each one (D-071) ------------------------------
  // when one goes to bed and when one gets up, in the world's hours (S.time, a fraction of the day): the person's, not the
  // sky's alone, and never stored — the age (the little ones early, the old early and up before the light), the trade (the
  // tavern keeper goes to bed after the tavern shuts, G.Taverna.horas: 0.88; the fisher, the shepherd and the priest are up
  // before the dawn), the temper (the idle get up later, the hard-working earlier, the sociable stay up longer) and a half
  // hour of one's own (G.hash of the id): the same person, the same hours, day after day
  const fr = x => x - Math.floor(x);
  L.clock = function (v) {
    const a = v.age, h = G.hash(Math.imul(v.id | 0, 7) + 3), q = G.hash(Math.imul(v.id | 0, 13) + 5);
    let bed, wake;
    if (a < 6) { bed = 0.66 + h * 0.03; wake = 0.03 + q * 0.03; }
    else if (a < 12) { bed = 0.69 + h * 0.03; wake = 0.025 + q * 0.04; }
    else if (a < 16) { bed = 0.72 + h * 0.04; wake = 0.02 + q * 0.05; }
    else if (a >= 62) { bed = 0.70 + h * 0.04; wake = 0.97 + q * 0.04; }
    else { bed = 0.74 + h * 0.07; wake = 0.005 + q * 0.05; }
    if (a >= 16) {
      const T = v.traits || [];
      if (T.includes('Preguiçoso')) wake += 0.025;
      if (T.includes('Trabalhador')) wake -= 0.02;
      if (T.includes('Sociável')) bed += 0.02;
      const r = v.role;
      // (the tavern keeper sleeps late: he closes at night, and his day is the evening's — D-763)
      if (r === 'taverneiro') { bed = 0.895 + h * 0.025; wake = 0.17 + q * 0.04; }
      else if (r === 'pescador' || r === 'pastor' || r === 'sacerdote') wake -= 0.03;
    }
    return { bed: fr(bed), wake: fr(wake) };
  };
  const inWin = (t, a, b) => (a <= b ? t >= a && t < b : t >= a || t < b);
  // (the hours this person sleeps: from the bed to the getting up — what the choice of sleeping asks, instead of the night)
  L.sleepy = function (v) { const c = L.clock(v); return inWin(G.S.time, c.bed, c.wake); };

  // ------------------------------ who is in each house, who cooks there, who carries a baby ------------------------------
  // (counted once a second of the world, in its step; asked from outside it — a panel, a frame —, counted afresh and not
  // kept: the world is the same with or without anyone looking)
  // (pf, pp: in a temple, the faithful and the priests at prayer inside it or on their way in — L.prayIn; care: the one of the
  // house minding the little ones at home by day)
  const HOUSE = () => ({ res: [], out: [], awake: [], cook: 0, care: 0, pf: 0, pp: 0 });
  let ix = null, ixS = null, ixT = -1;
  // (who found no way home a moment ago is not sent home again at once: the search that fails is the dearest one)
  let noWay = new Map();
  G.worldHooks.push(() => { ix = null; ixS = null; ixT = -1; noWay = new Map(); });
  const blocked = v => { const t = noWay.get(v.id); return t !== undefined && G.S.clock - t < 15; };
  function index() {
    const S = G.S; const sec = Math.floor(S.clock);
    if (G.inSim && ix && ixS === S && ixT === sec) return ix;
    const o = { house: new Map(), baby: new Map() };
    const at = id => { let e = o.house.get(id); if (!e) o.house.set(id, e = HOUSE()); return e; };
    for (const v of S.villagers.values()) {
      if (v.home && !v.captive) { const e = at(v.home); e.res.push(v); if (v.inside !== v.home && v.age >= 12) e.out.push(v); }
      if (v.inside && !v.sleeping && v.age >= 3) at(v.inside).awake.push(v);
      if (v.age < 2 && v.carrier) o.baby.set(v.carrier, v.id);
      const t = v.task; if (t && t.type === 'lar' && t.what === 'cozinhar') at(t.home).cook = v.id;
      if (t && t.type === 'lar' && t.what === 'cuidar' && t.st === 2 && !at(t.home).care) at(t.home).care = v.id; // (one minds: the first)
      if (t && t.type === 'pray' && t.inT) { const e = at(t.inT); if (t.priest) e.pp++; else e.pf++; }
    }
    if (G.inSim) { ix = o; ixS = S; ixT = sec; }
    return o;
  }
  const entry = h => index().house.get(h.id) || HOUSE();

  // ------------------------------ a meal at home: from the pantry, in the ledger ------------------------------
  // (a supper cooked today fills more than a cold bite from the jars — the cook's work is that difference)
  L.MEAL = 55; L.COOKED = 65;
  L.eat = function (v, h, cooked) {
    if (!v || !livable(h)) return false;
    const r = D.use('h:' + h.id, 'food', 1, { code: cooked ? 'ceia' : 'refeicao', by: v.id });
    if (!r.ok) return false;
    v.hunger = Math.max(0, v.hunger - (cooked ? L.COOKED : L.MEAL) * r.n);
    G.Vg.emote(v, 'food', 1.4);
    return true;
  };
  L.cooked = h => !!h && h.ceia === G.S.day; // (today's supper is cooked)

  // ------------------------------ the evening and the night at home: the task 'lar' ------------------------------
  // what one does at home, awake: the supper (from the pantry, at the table), cooking it (at the house's fire), talking with
  // whoever is awake, resting by the fire, rocking the baby one carries, lying ill in bed, waiting for one of the house who
  // is out, the first hours of grief at home. Only this file gives it (guard), always through setTask; it keeps the person in
  // the house from one thing to the next — the door is for going out (t.stay)
  const WHAT = { ceia: 1, cozinhar: 1, conversar: 1, descansar: 1, ninar: 1, acamado: 1, esperar: 1, luto: 1, cuidar: 1 };
  L.WHAT = WHAT;
  const PRI = { acamado: 1.3, cozinhar: 0.5, ceia: 0.5, luto: 0.95, cuidar: 0.6 };
  const pri = w => PRI[w] || 0.45;
  const SUPPER = L.SUPPER = t => t > 0.55 && t < 0.85; // (the hours of the supper: the evening and the start of the night — the table is laid by them too: js/dentro-casa.js)
  // how much this person wants to be at home now (a choice of decide, among the others) — or null: the ill and the badly
  // wounded in bed by day (L-227), the widowed in the first hours of grief, and, after dark and before one's own bed time,
  // the evening at home (L-225: awake is not a night outdoors). The evening's going home is decide's own 'home' (L.task)
  L.urge = function (v, night) {
    if (v.captive || v.jail || v.aboard || v.ug || v.held || v.air || v.age < 3 || isBody(v)) return null;
    if (!homeOf(v) || (v.inside !== v.home && blocked(v))) return null;
    if (L.bedrest(v)) return { u: 1.1 + (v.hp < 60 ? 0.3 : 0), pri: PRI.acamado, why: 'acamado' };
    if (!night && L.grief(v)) return { u: 0.8, pri: PRI.luto, why: 'luto' };
    // (the minding below a working day of one in their fifties, above an old one's: the smith of 58 keeps the forge)
    if (!night && !G.isEvening() && L.minder(v)) return { u: 0.5, pri: PRI.cuidar, why: 'cuidar' };
    if (night && !L.sleepy(v)) return { u: 0.7, pri: 0.45, why: 'noite' };
    return null;
  };
  // (the first days of an illness — its fever —: in bed at home. The later ones up and about, still weak)
  L.fever = v => v.sick > G.DAY_LEN * 0.25 && !L.sleepy(v);
  // (in bed at home, by day: the fever, or a bad wound — under 40 of life, not in a fight: in bed until it is over 60 —;
  // 'febre', 'ferida' or null. The wounded in bed heal as one asleep does: needs, villagers.js)
  L.bedrest = v => (L.fever(v) ? 'febre' : !L.sleepy(v) && !(v.sick > 0) && (v.hp < 40 || (v.hp < 60 && v.task && v.task.type === 'lar' && v.task.what === 'acamado')) && !(v.task && WARLIKE[v.task.type]) ? 'ferida' : null);
  const WARLIKE = { fight: 1, combat: 1, band: 1, army: 1, siege: 1, defend: 1, raid: 1, muster: 1, flee: 1, fire: 1, dragao: 1 };
  // (the widowed, the first half day of grief — the death of the partner: Village.kill's mourn of a day and a half —: at
  // home by day, by the fire; the funeral goes first, 1.1)
  L.grief = v => !!v.widow && v.mourn > G.DAY_LEN && v.age >= 16;
  // (the old of a house with little ones — three to six years old — mind them at home by day while the others are at work:
  // the house is not empty by day — the request's 3.1 and 3.2 —; the little ones stay with them instead of trailing after a
  // mother to the field. One minds — the first at home —, the other old of the house go about their day. The little ones of
  // the house who can come home, or none)
  const little = h => entry(h).res.filter(o => o.age >= 3 && o.age < 7 && !o.captive && !o.aboard && !o.held && !o.ug && !o.air);
  L.WAIT_CARE = 20; // (seconds the little ones wait at home for the one minding them who stepped out: L-235)
  L.minder = v => {
    if (v.age < 55 || v.sick > 0 || v.hp < 50 || !(v.home > 0)) return null;
    const h = homeOf(v); if (!h) return null;
    const c = entry(h).care; if (c && c !== v.id) return null;
    const k = little(h); return k.length ? k : null;
  };
  // the task: what to do at home now, by the house and the hour — or null. why: 'acamado' (ill), 'fome' (hungry, already home:
  // only the supper), 'tarde' (the evening's going home), 'noite' (awake after dark). only: just the supper (or cooking it). meal:
  // the weight of a meal of need asked from out of the house — no store to eat at, villagers.js eatTask (L-774)
  L.task = function (v, H, why, only, meal) {
    const S = G.S; const h = homeOf(v);
    if (!h || v.captive || v.jail || v.aboard || v.ug || v.held || v.air || v.age < 3 || isBody(v)) return null;
    if (v.inside !== h.id && blocked(v)) return null;
    let what = null;
    if (why === 'acamado') what = 'acamado';
    else if (why === 'luto') what = 'luto';
    else if (why === 'cuidar') what = 'cuidar';
    // (a little one of a house where someone minds the little ones at home: at home, at play by the fire — or nothing)
    else if (why === 'cuidado') { const e = entry(h); if (!e.care || e.care === v.id) return null; what = 'conversar'; }
    else {
      const e = entry(h); const has = food(h) >= 1; const t = S.time;
      if (has && SUPPER(t) && !L.cooked(h) && !e.cook && v.age >= 14) what = 'cozinhar';
      else if (has && v.hunger > 30 && (SUPPER(t) || why === 'fome')) what = 'ceia';
      else if (only) return null;
      else what = idle(v, h, e);
    }
    return give(v, H, h, what, meal);
  };
  // (awake at home with nothing to eat: the baby in one's arms rocked; one of the house out after dark waited for by the
  // fire; whoever else is awake, talked to; or a rest by the fire)
  function idle(v, h, e) {
    if (index().baby.has(v.id)) return 'ninar';
    // (by day, the old with little ones at home mind them — and the one at home who takes it up is the one minding from now:
    // the count of the house is the second's, and a second old one of the house, looking round in the same second, took it
    // up too — two minding at once, L-446)
    if (!G.isNight() && !G.isEvening() && L.minder(v)) { if (v.inside === h.id) e.care = v.id; return 'cuidar'; }
    if (G.isNight() && v.age >= 16 && waited(v, e)) return 'esperar';
    if (e.awake.some(o => o.id !== v.id && o.age >= 6 && (!o.task || o.task.type === 'lar'))) return 'conversar';
    return 'descansar';
  }
  // (one of the house a grown one waits for: the partner or a grown child out after dark, awake, not on a long road)
  const FAR = { aboard: 1, band: 1, army: 1, combat: 1, siege: 1, expl: 1, migrate: 1, envoy: 1, trade: 1, saga: 1, escort: 1 };
  function waited(v, e) {
    for (const o of e.out) if ((o.id === v.partner || o.mother === v.id || o.father === v.id) && !o.sleeping && !o.aboard && !o.jail && !(o.task && FAR[o.task.type])) return o;
    return null;
  }
  function give(v, H, h, what, meal) {
    const inn = v.inside === h.id;
    // (a meal of need from out of the house weighs as the meal at the store would — on the way and at the table, never after:
    // the evening at home that follows it weighs its own, or the bed would not take one from it, L-774)
    const t = H.setTask(v, { type: 'lar', what, home: h.id, pri: Math.max(pri(what), meal || 0), meal: meal ? 1 : 0, st: 0, stay: h.id, kind: 'lar' });
    if (!t || v.task !== t) return null;
    if (inn) arrive(v, t, h);
    if (what === 'cozinhar') entry(h).cook = v.id;
    return t;
  }
  // (in: the house's jar, if one came home with it, is already in the house — setTask, by G.Life.jarHome, L-300. From the door: in,
  // and the walk to one's place before the evening at home goes on — D-765 —; from another place of the house, the walk to this one)
  function arrive(v, t, h) { G.Vg.goIn(v, h, t); t.st = 2; v.actT = 0; v.moving = false; v.path = null; }
  // (the place at home one takes for what one does there — the table for the supper, the fire for the pot, one's own bed ill —
  // is one's own while one is at it: In.hold, D-762; taken again when what one does changes)
  function seat(v, t, h) {
    const In = G.Interiors; if (!In || !In.hold || t.hw === t.what) return; t.hw = t.what;
    In.unhold(v); const w = L.want(v, h); if (!w || !w.use) return;
    G.Vg.goIn(v, h, t, w.use, { choose: w.item ? Lst => Lst.find(p => p.item === w.item) || Lst[0] : null }); // (and the walk to it, D-1040)
  }
  // (the meal of need over, or nothing left to eat: the evening at home weighs its own — L-774)
  function mealDone(t) { if (t.meal) { t.meal = 0; t.pri = pri(t.what); } }

  // the task's steps: to the door, in, and the evening at home
  L.run = function (v, t, dt, H) { if (t.type === 'lar') { runLar(v, t, dt, H); return true; } return false; };
  function runLar(v, t, dt, H) {
    const S = G.S; const h = S.buildings.get(t.home);
    // (the house gone, a ruin, or no longer one's own — the family moved —: the errand is over)
    if (!livable(h) || v.home !== h.id || !WHAT[t.what]) return H.end(v);
    if (t.st === 0) {
      if (v.inside === h.id) return arrive(v, t, h);
      if (!G.Vg.gotoDoor(v, h)) { noWay.set(v.id, S.clock); return H.end(v); }
      t.st = 1; return;
    }
    // (in only from its door: a way that ended away from it is no way in — the way again, twice, then the errand ends, L-231)
    if (t.st === 1) { if (H.move(v, dt)) { if (!G.Vg.atDoor || G.Vg.atDoor(v, h, G.Vg.IN_R)) arrive(v, t, h); else if ((t.re = (t.re || 0) + 1) <= 2) t.st = 0; else { noWay.set(v.id, S.clock); H.end(v); } } else if (t.age > 60) H.end(v); return; }
    v.moving = false; v.path = null;
    if (G.Vg.onWay(v)) { v.act = ''; return; } // (walking from the door to one's place, or from one to another)
    seat(v, t, h); if (G.Vg.onWay(v)) { v.act = ''; return; }
    const night = G.isNight();
    switch (t.what) {
      case 'acamado': {
        // (in bed while the fever or the wound lasts — fed from the pantry when hungry, the house's care; well again, up)
        v.act = '';
        if (!L.bedrest(v)) return H.end(v);
        if (v.hunger > 55 && !(t.ate > S.clock - 30) && L.eat(v, h, L.cooked(h))) t.ate = S.clock;
        if (G.R() < dt * 0.05) G.Vg.emote(v, 'sick', 1.5);
        return;
      }
      case 'cozinhar': {
        // (over the fire: the household's supper, cooked by the cook's hands — someone else may have done it meanwhile, or the
        // pantry gone empty)
        v.act = AN.cozinhar ? AN.cozinhar.act : '';
        if (L.cooked(h)) { t.what = 'ceia'; v.actT = 0; return; }
        if (food(h) < 1) { t.what = idle(v, h, entry(h)); mealDone(t); v.actT = 0; return; }
        t.w = (t.w || 0) + dt; // (the pot takes its time, whoever stirs it: the body too)
        if (t.w >= L.COOK) { h.ceia = S.day; t.w = 0; t.what = 'ceia'; v.actT = 0; G.Vg.emote(v, 'food', 1.6); }
        return;
      }
      case 'ceia': {
        // (at the table: the pot first, if someone of the house is at the fire — a while —; then the meal, and a while at it)
        if (!t.ate) {
          const e = entry(h);
          if (e.cook && e.cook !== v.id && !L.cooked(h) && v.actT < 20) { v.act = AN.sentar ? AN.sentar.act : ''; return; }
          if (v.hunger > 15 && L.eat(v, h, L.cooked(h))) { t.ate = 1; v.actT = 0; v.act = AN.comer ? AN.comer.act : ''; return; }
          t.what = idle(v, h, e); mealDone(t); v.actT = 0; return;
        }
        v.act = AN.comer ? AN.comer.act : '';
        if (v.actT > 2.4) { t.what = idle(v, h, entry(h)); mealDone(t); t.ate = 0; v.actT = 0; }
        return;
      }
      case 'cuidar': {
        // (minding the little ones by the fire, by day — the evening or the night come, or no little one at home any more:
        // the house's evening goes on)
        v.act = AN.sentar ? AN.sentar.act : '';
        if (night || G.isEvening() || !L.minder(v)) { t.what = idle(v, h, entry(h)); v.actT = 0; return; }
        if (v.hunger > 45 && food(h) >= 1 && v.actT > 6) { t.what = 'ceia'; t.ate = 0; v.actT = 0; return; }
        if (G.R() < dt * 0.05) G.Vg.emote(v, 'heart', 1.2);
        return;
      }
      case 'luto': {
        // (by the fire, the first hours of grief; the grief eased — or the night come —, the house's evening goes on)
        v.act = AN.sentar ? AN.sentar.act : '';
        if (!L.grief(v) || night) { t.what = idle(v, h, entry(h)); v.actT = 0; return; }
        if (v.hunger > 45 && food(h) >= 1 && v.actT > 6) { t.what = 'ceia'; t.ate = 0; v.actT = 0; return; }
        if (G.R() < dt * 0.06) G.Vg.emote(v, 'sad', 1.6);
        return;
      }
      case 'esperar': {
        // (by the fire until the one waited for is home, asleep or gone a long way — or until one's own bed time: decide)
        v.act = AN.sentar ? AN.sentar.act : '';
        if (!night || !waited(v, entry(h))) { t.what = idle(v, h, entry(h)); v.actT = 0; }
        else if (G.R() < dt * 0.04) G.Vg.emote(v, 'question', 1.2);
        return;
      }
      case 'ninar': {
        v.act = AN.ninar ? AN.ninar.act : '';
        if (!index().baby.has(v.id)) { t.what = idle(v, h, entry(h)); v.actT = 0; return; }
        if (G.R() < dt * 0.05) G.Vg.emote(v, 'heart', 1.3);
        if (!night && !G.isEvening() && v.actT > 20) return H.end(v);
        return;
      }
      default: {
        // conversar, descansar: a while by the fire or at the table; by day the house lets one go (the work calls)
        v.act = AN.sentar ? AN.sentar.act : '';
        if (t.what === 'conversar' && G.R() < dt * 0.25 && (!v.emo || v.emo.t < 0.2)) G.Vg.emote(v, 'chat', 1.2);
        if (v.hunger > 45 && food(h) >= 1 && v.actT > 6) { t.what = 'ceia'; t.ate = 0; v.actT = 0; return; }
        // (a little one minded at home stays; the one minding gone out a moment — a meal at the store, a rest —, the little ones
        // wait for her by the fire a while before they go about their day: they went after their mothers to the fields, and
        // into a cave, the moment Cassandra went to eat, L-235)
        const minded = v.age < 7 && !night && !G.isEvening() && !!entry(h).care;
        if (minded) { t.minded = 1; t.gone = 0; } else if (t.minded) t.gone = (t.gone || 0) + dt;
        if (!night && !G.isEvening() && v.actT > 12 && !minded && !(t.minded && t.gone < L.WAIT_CARE)) return H.end(v);
        // (a look round the house every few seconds: one of the house gone out into the night is waited for, the one to talk
        // to gone to bed leaves a rest by the fire, one come home is talked to — the while at home goes on, the same evening)
        t.look = (t.look || 0) + dt;
        if (t.look > 3) { t.look = 0; const w = idle(v, h, entry(h)); if (w !== t.what) t.what = w; }
      }
    }
  }
  L.taskText = function (v, t) {
    if (t.type !== 'lar') return null;
    const S = G.S;
    if (t.st < 2) return t.what === 'acamado' ? (L.bedrest(v) === 'ferida' ? 'Voltando para casa, ferid' + (v.g === 'f' ? 'a' : 'o') : 'Voltando para casa, doente') : t.what === 'luto' ? 'Voltando para casa, de luto' : 'Voltando para casa';
    const nm = id => { const o = S.villagers.get(id); return o ? o.name : 'alguém'; };
    switch (t.what) {
      case 'acamado': return L.bedrest(v) === 'ferida' ? 'De cama, ferid' + (v.g === 'f' ? 'a' : 'o') : 'De cama, doente';
      case 'cuidar': { const h = S.buildings.get(t.home); const k = h ? little(h).filter(o => o.inside === h.id) : []; return k.length ? `Cuidando de ${k.slice(0, 3).map(o => o.name).join(', ')} em casa` : 'Cuidando das crianças em casa'; }
      case 'luto': { const o = S.dead && S.dead.get(v.widow); return o ? `De luto por ${o.name}, em casa` : 'De luto, em casa'; }
      case 'cozinhar': return 'Cozinhando a ceia da casa';
      case 'ceia': return t.ate ? (L.cooked(S.buildings.get(t.home)) ? 'Ceando em casa' : 'Comendo em casa, da despensa') : 'Esperando a ceia ficar pronta';
      case 'esperar': { const h = S.buildings.get(t.home); const o = h ? waited(v, entry(h)) : null; return o ? `Esperando ${o.name} voltar para casa` : 'Esperando em casa'; }
      case 'ninar': { const id = index().baby.get(v.id); return id ? `Ninando ${nm(id)}` : 'Ninando o bebê'; }
      case 'conversar': return v.age < 12 ? 'Brincando em casa, junto ao fogo' : 'Conversando em casa';
      case 'descansar': return v.age < 12 ? 'Brincando em casa, junto ao fogo' : 'Descansando em casa, junto ao fogo';
    }
    return 'Em casa';
  };

  // ------------------------------ where one is, and why (D-072) ------------------------------
  // (as the world has it: at home — asleep, at supper, at the fire —, or away — at work, at sea, at war, in a cell, a captive,
  // in a cave, at a feast, at the tavern —; with a short code for the proofs. 'nada': out with nothing to do, which the
  // checker watches after dark)
  const AT_HOME = { ceia: 'ceia', cozinhar: 'cozinha', conversar: 'conversa', descansar: 'descansa', ninar: 'nina', acamado: 'acamado', esperar: 'espera', luto: 'luto', cuidar: 'cuida' };
  const WAR = { band: 1, army: 1, combat: 1, muster: 1, siege: 1, defend: 1, raid: 1 };
  const HOMEWARD = { lar: 1, sleep: 1, goHome: 1, shelter: 1, family: 1 };
  L.why = function (v) {
    const S = G.S; const t = v.task; const h = v.home ? S.buildings.get(v.home) : null;
    const at = (code, txt) => ({ home: true, code, txt }), away = (code, txt) => ({ home: false, code, txt });
    const inHome = !!(h && v.inside === h.id);
    if (isBody(v)) return inHome ? at('corpo', 'Em casa, vivido pelo deus') : away('corpo', 'Vivido pelo deus');
    // (a baby is where the arms that hold it are: at home, or out with them — never «with nothing to do»)
    if (v.age < 2) { const c = S.villagers.get(v.carrier); const arms = c ? `no colo de ${c.name}` : ''; return inHome ? at('colo', v.sleeping ? 'Dormindo' + (arms ? ', ' + arms : '') : c ? `No colo de ${c.name}` : 'Em casa') : away('colo', c ? (v.sleeping ? `Dormindo, ${arms}` : `No colo de ${c.name}`) : 'Fora de casa'); }
    if (inHome) {
      if (v.sleeping) return at('dorme', 'Dormindo');
      if (t && t.type === 'lar') return at(AT_HOME[t.what] || 'casa', L.taskText(v, t));
      if (t && t.type === 'shelter') return at('abrigo', 'Abrigado da tempestade');
      return at('casa', t ? G.Vg.taskText(v) : 'Em casa');
    }
    if (v.aboard) return away('mar', 'No mar, a bordo');
    if (v.jail) return away('preso', 'Na cadeia');
    if (v.captive) return away('cativo', 'Cativo');
    if (v.ug) return away('caverna', 'Debaixo da terra, numa caverna');
    if (v.inside) { const b = S.buildings.get(v.inside); return away(t && t.type === 'tavern' ? 'taverna' : 'outro', b ? G.Vg.taskText(v) : 'Fora'); }
    if (v.sleeping) return away('relento', 'Dormindo ao relento');
    if (!t) return away('nada', 'Sem afazer');
    const ty = t.type;
    const code = ty === 'fest' ? 'festa' : ty === 'tavern' ? 'taverna' : WAR[ty] ? 'guerra' : HOMEWARD[ty] ? 'caminho' : ty === 'wander' || ty === 'idle' ? 'nada' : 'afazer';
    return away(code, G.Vg.taskText(v));
  };
  // the people of a house: who lives there and who is in it (a guest), each with where they are and why — for the house's
  // card, the god's panel and the proofs; only reads
  L.roster = function (b) {
    const S = G.S; const out = []; if (!b) return out;
    for (const v of S.villagers.values()) {
      if (v.home !== b.id && v.inside !== b.id) continue;
      const w = L.why(v);
      out.push({ id: v.id, name: v.name, age: Math.floor(v.age), lives: v.home === b.id, in: v.inside === b.id, sleeping: !!v.sleeping, code: w.code, why: w.txt });
    }
    out.sort((a, c) => (c.lives - a.lives) || (c.age >= 16) - (a.age >= 16) || c.age - a.age || a.id - c.id);
    return out;
  };

  // ------------------------------ whose each room is, and what a house knows of itself (the interiors 3, wave B: B1) ------------------------------
  // the years a house counts (the children's marks, how long a family has lived there): the days of one of them, in this one
  // place — today a day is a year; the approved calendar will say four
  L.ANO = 1; L.ano = d => Math.floor((Number.isFinite(d) ? d : 0) / L.ANO);
  const residentes = b => { const out = []; for (const v of G.S.villagers.values()) if (v.home === b.id) out.push(v); return out; };
  const moradia = b => !!(b && G.BDEF[b.type] && G.BDEF[b.type].housing); // (a house of the town's: the seat of who rules has its own beds, L-2326)
  const crescido = v => (G.Vg && G.Vg.grown ? G.Vg.grown(v) : v.age >= 18); // (rule 745: a couple is of grown people only)
  const doVelho = (x, y) => (y.age >= 18) - (x.age >= 18) || y.age - x.age || x.id - y.id; // (the grown first, the eldest first)
  // THE FAMILIES OF A HOUSE, as they sleep: a couple living there, both grown; whoever has no partner and no child there goes with their mother, or
  // their father, at any age; a little one with neither, with who has them in charge (G.Tutela), a grandparent, a grown brother or
  // sister; an old one alone with their child there; a grown one alone with a brother or sister; whoever is left is a family of one. Each: { id (who
  // heads it: the eldest grown), gente: [the people] }, the house's owner's first, then the eldest's. Pure; it only says where one sleeps and
  // whose a door is — never who one is, may be or loves (rules 194, 745)
  const FAM = function (b, gente) {
    const S = G.S; const P = gente.slice().sort((x, y) => x.id - y.id); const aqui = new Map(P.map(v => [v.id, v])); const de = new Map();
    for (const v of P) de.set(v.id, [v]);
    const junta = (v, o) => { const a = de.get(v.id), c = de.get(o.id); if (a === c) return; for (const m of a) { c.push(m); de.set(m.id, c); } };
    const at = id => (id ? aqui.get(id) || null : null);
    const par = v => { const o = at(v.partner); return o && o !== v && o.partner === v.id && crescido(v) && crescido(o) ? o : null; };
    const irmaos = (v, o) => v !== o && ((!!v.mother && v.mother === o.mother) || (!!v.father && v.father === o.father));
    const avos = v => { const out = []; for (const pid of [v.mother, v.father]) { const q = pid ? S.villagers.get(pid) || S.dead.get(pid) : null; if (q) for (const id of [q.mother, q.father]) if (at(id)) out.push(at(id)); } return out; };
    for (const v of P) { const o = par(v); if (o) junta(v, o); }
    // (a grown one with a child of theirs there — a widow, a widower — heads their own: a death sends nobody back to the grandparents' room)
    const criam = new Set(); for (const v of P) if (!par(v)) for (const id of [v.mother, v.father]) { const o = at(id); if (o && crescido(o)) criam.add(o.id); }
    for (const v of P) { if (par(v) || criam.has(v.id)) continue; const o = at(v.mother) || at(v.father); if (o && o !== v) junta(v, o); }
    for (const v of P) { const f = de.get(v.id); if (crescido(v) || f.some(crescido)) continue;
      const t = G.Tutela && G.Tutela.de ? G.Tutela.de(v) : null; const o = (t && at(t.id)) || avos(v)[0] || P.filter(q => crescido(q) && irmaos(v, q)).sort(doVelho)[0]; if (o) junta(v, o); }
    for (const v of P) { if (de.get(v.id).length > 1 || !crescido(v)) continue;
      const o = P.filter(q => q !== v && (q.mother === v.id || q.father === v.id)).sort(doVelho)[0] || P.filter(q => crescido(q) && irmaos(v, q)).sort(doVelho)[0]; if (o) junta(v, o); }
    const out = [...new Set(de.values())].map(l => { l.sort(doVelho); return { id: l[0].id, gente: l }; });
    const dono = f => b.dono > 0 && f.gente.some(m => m.id === b.dono); // (the owner's family, the first of the house)
    return out.sort((f, g) => dono(g) - dono(f) || doVelho(f.gente[0], g.gente[0]));
  };
  L.familias = b => (b && G.S ? FAM(b, residentes(b)).map(f => ({ id: f.id, gente: f.gente.map(v => v.id) })) : []);
  // THE ROOMS WITH BEDS, from the ground up (of In.beds' places: the plan's), and WHOSE EACH IS. A family has the room its lot says
  // (b.lote: { who heads it: the room }) and the ones above it up to the next family's — the first, the ones below too —: a child born
  // or a death moves nobody else. With no lot yet, the families are laid along the rooms so that the fewest are left without a bed, and the
  // fewest couples without one for two, the owner's and the eldest lowest; with more families than rooms, those of one blood share one first.
  // Pure: the same answer whoever asks, at any hour; the town's day writes the lot down (act-casa.js)
  // (an open roof is nobody's room: a family with its lot up there lay in the rain with mats free under the tiles. Who has no bed left below goes up, D-1512, js/int-casas.js)
  const aoCeu = b => { const In = G.Interiors, p = In && In.CASA && In.CASA.relento ? In.plan(b) : null; return new Set(p && p.ok ? In.CASA.relento(p).map(i => i.id) : []); };
  function salasDe(b, lugares) {
    const m = new Map(), ceu = aoCeu(b), dentro = ceu.size ? lugares.filter(q => !ceu.has(q.it.id)) : lugares;
    for (const q of dentro.length ? dentro : lugares) { const k = q.it.room; let r = m.get(k); if (!r) m.set(k, r = { id: k, lv: q.it.lv, lug: [] }); r.lug.push(q); }
    return [...m.values()].sort((x, y) => x.lv - y.lv || x.id - y.id);
  }
  const camasDe = r => r.lug.filter(q => !q.crib).length;
  function duplas(r) { // (the beds a couple may share: a double one, or two mats of the night that touch)
    const In = G.Interiors; let n = r.lug.filter(q => q.double && !q.crib).length >> 1; const M = r.lug.filter(q => q.it.noite && q.n === 1 && !q.crib);
    while (M.length > 1) { const a = M.shift(); const k = In.touching ? M.findIndex(o => In.touching(a.it, o.it)) : -1; if (k >= 0) { M.splice(k, 1); n++; } }
    return n;
  }
  const casais = l => l.filter(v => v.partner && v.id < v.partner && l.some(o => o.id === v.partner && o.partner === v.id && crescido(o)) && crescido(v)).length;
  const parentes = (f, g) => !!(G.Casa && G.Casa.kin) && f.gente.some(v => g.gente.some(o => G.Casa.kin(v, o)));
  const avo = (v, o) => [v.mother, v.father].some(id => { const q = id ? G.S.villagers.get(id) || G.S.dead.get(id) : null; return !!q && (q.mother === o.id || q.father === o.id); });
  L.sangue = (v, o) => (!!(G.Casa && G.Casa.kin) && G.Casa.kin(v, o)) || avo(v, o) || avo(o, v); // (a parent, a child, a brother, a grandparent — whoever's family they are counted with)
  // WHO MAY LIE IN HALF OF A BED FOR TWO BESIDE THOSE IN IT (rules 942, 745; L-2916): one judge, asked by the share-out below and by whoever takes a bed that is not
  // theirs — the half of one away for the night (Vg.bedChoice), a bed of nobody's (the engine's places, In.besideRule): the boy with no bed of his own was given, with
  // the husband at sea, the half beside a married man or woman not of his blood (L-2929b). What it costs v: 1 with their own, 3 with a stranger; Infinity, never: a little
  // one and a grown one of another blood — who has them in charge neither —, a stranger's husband or wife, a brother-in-law by his brother's wife. de: whose family one is of
  const casou = v => { const o = v.partner ? G.S.villagers.get(v.partner) : null; return !!o && crescido(v) && crescido(o); };
  const juizDaCama = (v, l, de) => { const alheios = l.filter(o => !(o.id === v.partner && casou(v)) && !L.sangue(o, v) && (crescido(o) !== crescido(v) || de(o) !== de(v) || (o.g !== v.g && (casou(o) || casou(v))))); if (!alheios.length) return 1;
    return alheios.some(o => crescido(o) !== crescido(v)) || alheios.some(casou) || casou(v) ? Infinity : 3; };
  L.naoAoLado = function (v, o, b) { let F = null; return !!v && !!o && !!b && v !== o && juizDaCama(v, [o], q => { F = F || FAM(b, residentes(b)); const f = F.find(e => e.gente.includes(q)); return f ? f.id : -q.id; }) === Infinity; };
  // (how ill a family — or the ones that share a room — is housed in these beds: who has none, then the couples with no bed for two, then the crowding)
  const aperto = (n, k, camas, dup) => Math.max(0, n - camas) * 100 + Math.max(0, k - dup) * 10 + (camas ? n / camas : 9);
  const pede = l => { const gente = [].concat(...l.map(f => f.gente)); return { n: gente.filter(v => v.age >= 2).length, k: l.reduce((s, f) => s + casais(f.gente), 0) }; };
  // (→ [[families, first room, past the last], …] in the rooms' order: every room somebody's)
  function reparte(F, R) {
    let g = F.map(f => [f]);
    while (g.length > R.length) { // (more families than rooms: two that share one — of one blood first, the fewest people)
      let best = null, bs = Infinity;
      for (let i = 0; i < g.length; i++) for (let j = i + 1; j < g.length; j++) { const s = (g[i].some(f => g[j].some(h => parentes(f, h))) ? 0 : 1000) + pede(g[i].concat(g[j])).n; if (s < bs) { bs = s; best = [i, j]; } }
      g[best[0]] = g[best[0]].concat(g[best[1]]); g.splice(best[1], 1);
    }
    const n = g.length, m = R.length; const Q = g.map(pede); const C = [0], U = []; for (const r of R) C.push(C[C.length - 1] + camasDe(r)); U.push(0); for (const r of R) U.push(U[U.length - 1] + duplas(r));
    const custo = (i, a, z) => aperto(Q[i].n, Q[i].k, C[z] - C[a], U[z] - U[a]);
    // (few enough to try every order: the best of all, a family put before one that goes first costing a little; else in their order)
    const livre = n <= 7, tudo = livre ? (1 << n) - 1 : n; const memo = new Map();
    const anda = (feito, a) => { // (the least cost of the families not yet housed along the rooms from a on)
      if (feito === tudo) return a === m ? [0] : [Infinity];
      const key = feito * 64 + a; let r = memo.get(key); if (r) return r; r = [Infinity];
      const faltam = livre ? n - cont(feito) : n - feito;
      for (let i = 0; i < n; i++) { if (livre ? feito & (1 << i) : i !== feito) continue;
        let passa = 0; if (livre) for (let j = 0; j < i; j++) if (!(feito & (1 << j))) passa++;
        for (let z = a + 1; z <= m - (faltam - 1); z++) { const q = anda(livre ? feito | (1 << i) : feito + 1, z); const c = custo(i, a, z) + passa * 0.02 + q[0]; if (c < r[0] - 1e-9) r = [c, i, z]; } }
      memo.set(key, r); return r;
    };
    const out = [], quem = []; let feito = 0, a = 0; for (let k = 0; k < n; k++) { const r = anda(feito, a); out.push([g[r[1]], a, r[2]]); quem.push(r[1]); feito = livre ? feito | (1 << r[1]) : feito + 1; a = r[2]; }
    // (too many for every order — a full ínsula, a block —: laid in their order, then two families change rooms while that houses them better: an old one
    // alone had five beds and the four of another family three, for good, for a lot stays — L-2914)
    if (!livre) for (let volta = 0, mudou = 1; mudou && volta < 12; volta++) { mudou = 0;
      for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) { const [, a1, z1] = out[i], [, a2, z2] = out[j], p = quem[i], q = quem[j]; if (custo(q, a1, z1) + custo(p, a2, z2) < custo(p, a1, z1) + custo(q, a2, z2) - 1e-9) { quem[i] = q; quem[j] = p; out[i][0] = g[q]; out[j][0] = g[p]; mudou = 1; } } }
    return out;
  }
  const cont = x => { let n = 0; for (; x; x &= x - 1) n++; return n; };
  // (the lot as it stands, over the families and the rooms of now: → the same list as reparte's. A family's lot is the one of any of its
  // people — the eldest's —, or the one of a head who is there no more — dead, gone — and was of theirs: the widow, the children)
  function aLotes(b, F, R) {
    const lote = L.lote(b), onde = new Map(R.map((r, i) => [r.id, i]));
    const tem = new Map(); const seu = k => (onde.has(lote[k]) ? onde.get(lote[k]) : -1);
    for (const f of F) { const h = f.gente.find(v => seu(v.id) >= 0); if (h) { f.id = h.id; tem.set(f, seu(h.id)); } }
    const aqui = new Set(); for (const f of F) for (const v of f.gente) aqui.add(v.id);
    for (const k of Object.keys(lote)) { const id = +k; if (aqui.has(id) || seu(k) < 0) continue;
      const f = F.find(q => !tem.has(q) && q.gente.some(v => v.partner === id || v.widow === id || v.mother === id || v.father === id || v.tutor === id)); if (f) tem.set(f, seu(k)); }
    if (!tem.size) return reparte(F, R);
    // (two that shared a room for want of one, and there is one now — a family left —: the last to choose of the two takes it; nobody else moves. L-2915)
    for (let livres = R.length - new Set(tem.values()).size, k = F.length - 1; livres > 0 && k > 0; k--) { const i = tem.get(F[k]); if (i !== undefined && F.some((f, j) => j < k && tem.get(f) === i)) { tem.delete(F[k]); livres--; } }
    const monta = T => { const I = [...new Set(T.values())].sort((x, y) => x - y); return I.map((i, k) => [F.filter(f => T.get(f) === i), k ? i : 0, k + 1 < I.length ? I[k + 1] : R.length, i]); };
    // (a family new to the house: a room nobody's lot begins in, the one that leaves everybody best housed; with none, with the ones
    // of its blood, or where there is most to spare)
    const mal = T => monta(T).reduce((s, [l, a, z]) => { const q = pede(l); let c = 0, d = 0; for (let i = a; i < z; i++) { c += camasDe(R[i]); d += duplas(R[i]); } return s + aperto(q.n, q.k, c, d); }, 0);
    for (const f of F) { if (tem.has(f)) continue; let best = -1, bs = Infinity; const cheios = new Set(tem.values());
      for (let i = 0; i < R.length; i++) { if (cheios.size < R.length && cheios.has(i)) continue;
        const T = new Map(tem); T.set(f, i); const c = mal(T) + (cheios.has(i) && !F.some(g => tem.get(g) === i && parentes(f, g)) ? 50 : 0); if (c < bs - 1e-9) { bs = c; best = i; } }
      tem.set(f, best); }
    return monta(tem);
  }
  // the lot of a house as it is now: { who heads each family: the room it begins in }, or null — one family, or nobody. It asks for the house's plan; the
  // one kept (b.lote) is asked first, with no plan: L.loteVale — the lot tidied of who left, while it answers for every family there; undefined, it has
  // to be drawn again (a family with no room of its own yet); null, no lot needed. The town's day keeps it (act-casa.js, the only one that writes it)
  L.loteia = function (b, gente) {
    const In = G.Interiors; if (!In || !b || !b.built || !b.ip || !moradia(b)) return null; const F = FAM(b, gente || residentes(b)); if (F.length < 2) return null;
    const R = salasDe(b, In.beds(b).places), out = {}; if (R.length < 2) { for (const f of F) out[f.id] = R.length ? R[0].id : 0; return out; } // (all in the one room there is)
    for (const [l, a, , i] of aLotes(b, F, R)) for (const f of l) out[f.id] = R[i === undefined ? a : i].id; return out;
  };
  L.loteVale = function (b, gente) {
    const F = b && moradia(b) ? FAM(b, gente || residentes(b)) : []; if (F.length < 2) return null; const q = L.lote(b), out = {};
    for (const f of F) { const h = f.gente.find(v => q[v.id] !== undefined); if (!h) return undefined; out[h.id] = q[h.id]; }
    // (a room nobody's lot is in any more, and two families still in one: there is a room for one of them)
    const usa = new Set(Object.values(out)); if (usa.size < Object.keys(out).length && Object.values(q).some(k => !usa.has(k))) return undefined; return out;
  };
  // the rooms of a house, each with whose it is (the head of this file says the form)
  L.comodos = function (b) {
    const S = G.S, In = G.Interiors; if (!S || !b || !b.built) return []; const gente = residentes(b);
    const p = In && b.ip ? In.plan(b) : null, tem = !!(p && p.ok); const lug = tem ? In.beds(b).places : [];
    const ids = l => l.map(v => v.id).sort((x, y) => x - y), camas = l => l.map(q => [q.it.id, q.q]); const F = FAM(b, gente), R = salasDe(b, lug);
    // (one family, nobody, beds in one room, the seat of who rules: the house is one, by the door of the street)
    const rua = tem && p.entrance ? p.entrance.door : null, terreo = tem ? p.entryLv || 0 : 0;
    if (F.length < 2 || R.length < 2 || !moradia(b)) { const e = tem && Number.isInteger(rua) && p.doors[rua] ? p.doors[rua].rooms.find(r => r >= 0) : undefined; return [{ id: e === undefined ? (R[0] ? R[0].id : 0) : e, andar: tem ? p.entryLv || 0 : 0, porta: rua, fam: ids(gente), camas: camas(lug), salas: R.map(r => r.id), familias: F.map(f => f.id), entrada: { porta: rua, lance: null, andar: terreo } }]; }
    // (the door of a family's rooms: one of the plan between them and what is not theirs — not the street's, where there is another; none
    // where they are reached by a flight of stairs alone: then the flight, whose head is in the lowest of them — or its foot, of a room under it)
    const na = (lv, q) => { const m = p.rooms.find(o => o.lv === lv && o.r && q[0] > o.r[0] - 0.02 && q[0] < o.r[2] + 0.02 && q[1] > o.r[1] - 0.02 && q[1] < o.r[3] + 0.02); return m ? m.id : -1; };
    const lance = (S, lv) => { const l = p.stairs.filter(s => s.kind !== 'degraus'), chega = l.filter(s => S.includes(na(s.lv1, s.b)) && !S.includes(na(s.lv0, s.a))), sai = l.filter(s => S.includes(na(s.lv0, s.a)) && !S.includes(na(s.lv1, s.b)));
      const s = chega.find(o => o.lv1 === lv) || chega[0] || sai[0] || l.find(o => o.lv1 === lv); return s ? { porta: null, lance: s.id, andar: chega.includes(s) || !sai.includes(s) ? s.lv1 : s.lv0 } : { porta: null, lance: null, andar: lv }; };
    const porta = S => { const q = p.doors.filter(d => d.kind !== 'grade' && S.includes(d.rooms[0]) !== S.includes(d.rooms[1])); const d = q.find(o => !o.outer) || q.find(o => o.id === rua); return d ? d.id : null; };
    return aLotes(b, F, R).map(([l, a, z, i]) => { const D = R.slice(a, z), r = R[i === undefined ? a : i], S = D.map(q => q.id);
      const d = porta(S);
      return { id: r.id, andar: r.lv, porta: d, entrada: d !== null ? { porta: d, lance: null, andar: p.doors[d] && Number.isInteger(p.doors[d].lv) ? p.doors[d].lv : r.lv } : lance(S, r.lv), fam: ids([].concat(...l.map(f => f.gente))), camas: camas([].concat(...D.map(q => q.lug))), salas: S, familias: l.map(f => f.id) }; });
  };
  // (what a house keeps of its own life, each with the empty value a save of before has — nothing is shown of it. Written by js/act-casa.js — the use, by
  // the economy's consumption —, read by everyone here; the forms, at the head of this file)
  const NADA = Object.freeze({}); const obj = o => !!o && typeof o === 'object' && !Array.isArray(o);
  L.nasceu = b => (b && obj(b.nasceu) && b.nasceu.como ? b.nasceu : null);
  L.lote = b => (b && obj(b.lote) ? b.lote : NADA);
  // (the house keeps days, whoever reads reads years: on the day a year becomes four days, a mark made before is still of its year — D-1507)
  L.riscos = function (b) {
    if (!b || !obj(b.riscos)) return NADA; const out = {};
    for (const k of Object.keys(b.riscos)) { const r = b.riscos[k]; if (Array.isArray(r)) out[k] = [L.ano(r[0]), r[1] ? Math.max(1, L.ano(r[1])) : 0, L.ano(r[2])]; }
    return out;
  };
  // the day somebody came to live in a house, by what the world keeps: the house's own register; the last move, one's own or — but for a move to the partner's, which takes only who goes and their children —
  // that of the father, the mother, the partner one lives with there; the day the house came to the family; the day one was born. With nothing kept but the age of the house (a world of before), a grown one is
  // not said to have been a baby there: the year they were fifteen, at the soonest — L-2959i
  const nasceu = v => Math.floor(Number.isFinite(v.born) ? v.born : G.S.day - (v.age || 0));
  L.veio = function (b, v) {
    const S = G.S; for (const R of [b.riscos, b.palmas]) { const r = obj(R) ? R[v.id] : null; if (Array.isArray(r)) return r[0]; }
    const aqui = q => !!q && q.home === b.id, M = q => (aqui(q) && Array.isArray(q.moves) && q.moves.length ? q.moves[q.moves.length - 1] : null), nas = nasceu(v), pais = [v.mother, v.father].map(id => S.villagers.get(id)); let d = -1; const eu = M(v); if (eu) d = eu[0] || 0;
    for (const q of pais.map(M)) if (q && (q[2] !== 'par' || q[0] - nas < 16 * L.ANO)) d = Math.max(d, q[0] || 0);
    const par = M(S.villagers.get(v.partner)); if (par && par[2] !== 'par') d = Math.max(d, par[0] || 0); const n = L.nasceu(b); if (n && n.quem) d = Math.max(d, n.dia || 0);
    if (d < 0 && !pais.some(aqui)) d = nas + 15 * L.ANO;
    return Math.max(0, Math.min(S.day, Math.floor(Math.max(d, nas, b.born || 0))));
  };
  // who was born under this roof: [[id, the year of the birth]…], the first first. By the marks the house keeps; and, where it keeps none — the towns made before the marks, whose altars stood empty in every
  // house: L-2959h —, by who lives there with a father or a mother who was there before the birth. (a mark written a day late, by a world of before, is of a child born there too)
  L.nascidos = function (b) {
    const S = G.S; if (!b || !S) return []; const R = L.riscos(b), Q = new Map(), aqui = id => { const q = id && S.villagers.get(id); return q && q.home === b.id ? q : null; };
    for (const k of Object.keys(R)) if (R[k][0] - R[k][2] <= 0) Q.set(+k, R[k][2]);
    for (const v of residentes(b)) { if (Q.has(v.id) || v.captive) continue; const n = L.ano(nasceu(v)), r = R[v.id]; if (![v.mother, v.father].some(q => { const o = aqui(q); return !!o && L.ano(L.veio(b, o)) <= n && L.ano(nasceu(o)) < n; })) continue; if (r ? r[0] - n <= 1 : L.ano(L.veio(b, v)) <= n) Q.set(v.id, n); }
    return [...Q].sort((x, y) => x[1] - y[1] || x[0] - y[0]);
  };
  // who pressed a hand on the white wall (D-1545): the register as the town's day left it (b.palmas, js/act-casa.js), and who came since. Who goes, or dies, leaves theirs, where it was and of the paint it was; a family has one
  // paint, the one of whoever of it was there first. In a house let, nobody: the wall is another's. The same answer before the town's day and after it — L-2959i
  L.PALMAS = 40;
  L.palmas = function (b, g) {
    const S = G.S; if (!b || !S || b.aluga) return NADA; const hoje = S.day, out = {}, R = obj(b.palmas) ? b.palmas : NADA; g = (g || residentes(b)).filter(v => !v.captive && v.age >= 1); const aqui = new Set(g.map(v => v.id));
    for (const k of Object.keys(R)) { const r = R[k]; if (Array.isArray(r)) out[k] = [r[0], aqui.has(+k) ? 0 : r[1] || Math.max(1, hoje), r[2], r[3] ? 1 : 0]; }
    const dela = (v, q) => !!q && (v.mother === q.id || v.father === q.id || v.partner === q.id || (v.kids || []).includes(q.id) || (!!v.mother && v.mother === q.mother) || (!!v.father && v.father === q.father)), gente = id => S.villagers.get(id) || S.dead.get(id);
    for (const [d, v] of g.filter(v => !out[v.id]).map(v => [L.veio(b, v), v]).sort((x, y) => x[0] - y[0] || x[1].id - y[1].id)) { const K = Object.keys(out).map(Number), par = K.find(id => dela(v, gente(id))); const ult = K.sort((x, y) => out[y][0] - out[x][0] || y - x)[0]; out[v.id] = [d, 0, nasceu(v), par !== undefined ? out[par][3] : ult !== undefined ? 1 - out[ult][3] : 0]; }
    const K = Object.keys(out); if (K.length > L.PALMAS) for (const k of K.filter(k => out[k][1]).sort((x, y) => out[x][1] - out[y][1] || x - y).slice(0, K.length - L.PALMAS)) delete out[k];
    return out;
  };
  // (who lived there before: null while the one there now is the first, or has been there for years)
  L.antes = b => (b && Array.isArray(b.antes) ? { quem: b.antes[0], dia: b.antes[1], oficios: b.antes.slice(2) } : null);
  // (what the family there now has in use of each good, and how worn — nothing of who left. With another in the chest, half the way at the most: it is
  // changed for the new one; with none, mended, and worn out in so many days)
  L.GASTA = { tecido: 10, ceramica: 10, couro: 20, joias: 80 };
  L.uso = function (b) {
    if (!b || !obj(b.uso)) return NADA; const n = L.nasceu(b), out = {}; if (n && !n.quem) return NADA;
    for (const k of Object.keys(b.uso)) { const u = b.uso[k]; if (!Array.isArray(u) || (n && u[1] < n.dia)) continue;
      const ha = G.Eco.houseHas(b, k) > 1e-6, acc = Math.min(1, (b.useAcc && b.useAcc[k]) || 0); out[k] = [u[0], u[1], Math.round(100 * (ha ? acc / 2 : Math.min(1, 0.5 + (G.S.day - u[1]) / 2 / (L.GASTA[k] || 10)))) / 100]; }
    return out;
  };
  // (the code of a person's last move — v.moves[i][2] —, never its prose; '' where none was kept)
  L.mudou = v => { const M = v && v.moves; const m = M && M.length ? M[M.length - 1] : null; return (m && m[2]) || ''; };

  // ------------------------------ the place at home: what each one wants of the plan ------------------------------
  // (for the interiors' one share-out of places, In.places: the rule of the houses and of the temple — pure, asked only of
  // those the world has inside the building, in the step and in the frame alike. A use in order of liking, the 3D's state and
  // how pressing it is (pri: the share-out gives the more pressing first — the ill to the bed, the cook to the fire, the one
  // rocking a baby to a seat, the hungry to the table, before who only sits); { with }: a baby in the arms of who carries it,
  // no place of its own; null: the share-out's own default. With no seat left the share-out sits one on the ground)
  const WANT_PRI = { acamado: 5, cozinhar: 4, ninar: 3, ceia: 2, cuidar: 2, luto: 1, esperar: 1, conversar: 1, descansar: 0 };
  L.want = function (v, b) {
    const S = G.S; const t = v.task;
    // (a baby: in the arms of who carries it; with no arms in the house, in its cradle or a bed — never alone at the fire, D-660)
    if (v.age < 2) { const c = S.villagers.get(v.carrier); return c && c.inside === b.id && !v.sleeping ? { with: c.id } : { use: ['deitar'], item: null, st: 'sleep', pri: 5 }; }
    if (v.sleeping) return { use: ['deitar'], item: null, st: 'sleep', pri: 5 };
    if (t && t.type === 'pray') return t.priest ? { use: ['oficiar', 'rezar', 'sentar'], item: null, st: 'pray', pri: 2 } : { use: ['rezar', 'sentar'], item: null, st: 'pray', pri: 1 };
    if (t && t.type === 'lar') {
      const pri = WANT_PRI[t.what] || 0;
      switch (t.what) {
        // (ill in bed: one's own bed first, the one the household's rule gives)
        case 'acamado': { const In = G.Interiors; const own = In && In.bedOf ? In.bedOf(v) : null; return { use: ['deitar'], item: own && own.item ? own.item.id : null, st: 'sick', pri }; }
        case 'cozinhar': return { use: ['cozinhar', 'assar', 'aquecer'], item: null, st: 'cook', pri };
        case 'ceia': return { use: ['comer', 'sentar', 'aquecer'], item: null, st: t.ate ? 'eat' : 'sit', pri };
        case 'ninar': return { use: ['cuidar', 'sentar', 'aquecer'], item: null, st: 'rock', pri };
        case 'cuidar': return { use: ['sentar', 'aquecer', 'cuidar'], item: null, st: 'sit', pri };
        case 'conversar': return { use: ['sentar', 'comer', 'aquecer'], item: null, st: 'sittalk', pri };
        default: return { use: ['aquecer', 'sentar', 'comer'], item: null, st: 'sit', pri };
      }
    }
    if (t && (t.type === 'shelter' || t.type === 'goHome')) return { use: ['sentar', 'aquecer', 'comer'], item: null, st: 'sit', pri: 0 };
    return null;
  };
  // who sleeps where in a house (the interiors' In.beds shares the beds out by it; people: who lives there, and whoever the
  // world has asleep inside without living there): the order of choosing — the grown first, the eldest first, then the
  // children by age, the babies last —, the couple in one bed, the baby in the cradle if there is one free, else with its
  // mother (or whoever carries it), nobody of the house on the floor by choice — the guest sleeps there, the house's beds are
  // its own people's (L-228: on the floor lying down, the share-out's)
  L.beds = function (b, people) {
    const order = [], pair = new Map(), withM = new Map(), crib = new Set(), floor = new Set();
    const S = G.S; const list = (people || []).slice().sort((x, y) => (y.age >= 16) - (x.age >= 16) || y.age - x.age || x.id - y.id);
    const here = new Set(list.map(v => v.id)); const babies = [];
    const own = v => v.home === b.id;
    for (const v of list) {
      if (v.age < 2) { babies.push(v); continue; }
      order.push(v.id);
      if (!own(v)) { floor.add(v.id); continue; }
      const o = v.partner && here.has(v.partner) ? S.villagers.get(v.partner) : null;
      if (o && own(o) && crescido(v) && crescido(o) && !pair.has(v.id)) { pair.set(v.id, o.id); pair.set(o.id, v.id); } // (a couple is of the grown only: rule 745)
    }
    babies.sort((x, y) => own(y) - own(x) || x.id - y.id);
    for (const v of babies) {
      order.push(v.id); if (own(v)) crib.add(v.id);
      const m = [S.villagers.get(v.mother), S.villagers.get(v.carrier), S.villagers.get(v.father)].find(o => o && here.has(o.id) && o.age >= 14);
      if (m) withM.set(v.id, m.id);
    }
    // (in a seat of power the first to choose is who governs: the bed of state is theirs — L-2326)
    const r = G.Casa && G.Casa.lordOf ? G.Casa.lordOf(b) : null, lord = r && here.has(r.id) && order.includes(r.id) ? r.id : 0; if (lord) { order.splice(order.indexOf(lord), 1); order.unshift(lord); }
    return { order, pair, with: withM, crib, floor, lord };
  };
  // (the great doors of a temple stand open by day while its town has a priest at home to keep it: the god looks out to the altar in the court and
  // the daylight comes in to the image — D-1251; by night, and with none, the common rule of the hour)
  if (G.Interiors && G.Interiors.doorRule) G.Interiors.doorRule('templo', b => { if (G.isNight && G.isNight()) return null; for (const v of G.S.villagers.values()) if (v.role === 'sacerdote' && v.set === b.set && v.set > 0 && !v.captive && !v.jail && !(v.aboard > 0)) return 'aberta'; return null; });
  if (G.Interiors && G.Interiors.placeRule) { G.Interiors.placeRule('casa', (b, v) => L.want(v, b)); G.Interiors.placeRule('templo', (b, v) => L.want(v, b)); }
  if (G.Interiors && G.Interiors.bedRule) G.Interiors.bedRule((b, people) => L.beds(b, people));
  if (G.Interiors && G.Interiors.besideRule) G.Interiors.besideRule((v, o, b) => L.naoAoLado(v, o, b));
  // THE BEDS BY FAMILY (the wave B's front B1, D-1501): where two families or more live, each sleeps in the rooms of its lot (aLotes): the couple in a bed
  // for two of its rooms — or two mats of the night that touch —, else in one another lot has to spare; then the others, the eldest first, a bed of one's own
  // before half of one for two; the baby in the cradle or with its mother. Who has no bed left there takes one elsewhere in the house: the couples first, and
  // together (nobody lies apart from who they married with a whole bed for two empty in the house); then the little ones, as near their mother as there is; then the
  // others. NOBODY UNDER EIGHTEEN LIES IN HALF OF A BED WITH A GROWN ONE WHO IS NOT OF THEIR BLOOD — who has them in charge neither —, nor anybody beside a
  // stranger's husband or wife: rather a whole bed, rather the floor (L-2916, rule 942).
  // A house of one family, the seat of who rules: the engine's share-out. Pure, asked by the engine's own door (In.beds, through In.bedShare)
  function porFamilia(b, todos, places, lotes, R, F) {
    const In = G.Interiors, S = G.S, w = L.beds(b, todos); const by = new Map(), usado = new Set(), floor = [], withM = new Map(), leito = new Map(), sobra = [];
    const de = new Map(); for (const f of F) for (const v of f.gente) de.set(v.id, f);
    const toma = (v, q) => { const a = by.get(v.id); if (a) { usado.delete(a); leito.set(a.it, leito.get(a.it).filter(o => o !== v)); } by.set(v.id, q); usado.add(q); const l = leito.get(q.it); if (l) l.push(v); else leito.set(q.it, [v]); };
    const livre = q => !usado.has(q) && !q.crib;
    const dois = l => { const a = l.find(q => q.double && l.some(o => o !== q && o.it === q.it)); if (a) return [a, l.find(o => o !== a && o.it === a.it)];
      const M = l.filter(q => q.it.noite && q.n === 1); for (const e of M) { const c = M.find(o => o !== e && In.touching && In.touching(e.it, o.it)); if (c) return [e, c]; } return null; };
    const casado = v => w.pair.has(v.id);
    // (what a place costs one: a bed of one's own, half of one with one's own, a whole one for two, half with a stranger; never a little one and a grown one
    // of another blood, never a stranger's husband or wife)
    const custa = (v, q) => { if (q.n < 2) return 0; const l = (leito.get(q.it) || []).filter(o => o !== v); return l.length ? juizDaCama(v, l, o => de.get(o.id)) : 2; };
    const melhor = (l, conta) => { let q = null, c = Infinity; for (const e of l) { const k = conta(e); if (k < c) { c = k; q = e; } } return q; };
    const ordem = w.order.map(id => S.villagers.get(id)).filter(v => v && !w.floor.has(v.id)); const lote = new Map();
    const grupos = lotes.map(([fams, a, z]) => { const seus = new Set([].concat(...fams.map(f => f.gente))), salas = new Set(R.slice(a, z).map(q => q.id)); const g = { gente: ordem.filter(v => seus.has(v)), lug: places.filter(q => salas.has(q.it.room)), lv: R[a].lv }; for (const v of g.gente) lote.set(v.id, g); return g; });
    const pares = [], junta = (v, o, l) => { const ab = dois(l); if (!ab) return false; toma(v, ab[0]); toma(o, ab[1]); return true; };
    for (const g of grupos) for (const v of g.gente) { const o = casado(v) && !by.has(v.id) ? S.villagers.get(w.pair.get(v.id)) : null; if (o && !by.has(o.id) && !pares.some(p => p[1] === v) && !junta(v, o, g.lug.filter(livre))) pares.push([v, o]); }
    const pede = g => g.gente.filter(v => !by.has(v.id) && !w.with.has(v.id)).length;
    for (const [v, o] of pares) for (const g of grupos) if (g !== lote.get(v.id) && g.lug.filter(livre).length - pede(g) >= 2 && junta(v, o, g.lug.filter(livre))) break;
    for (const g of grupos) for (const v of g.gente) {
      if (by.has(v.id)) continue;
      if (w.crib.has(v.id)) { const c = g.lug.find(q => q.crib && !usado.has(q)); if (c) { toma(v, c); continue; } }
      if (w.with.has(v.id)) { withM.set(v.id, w.with.get(v.id)); continue; }
      const q = melhor(g.lug.filter(livre), e => custa(v, e)); if (q) toma(v, q); else sobra.push(v);
    }
    const ceu = aoCeu(b); for (const [v, o] of pares) { const a = by.get(v.id), c = by.get(o.id); if (!(a && c && (a.it === c.it || (In.touching && In.touching(a.it, c.it))))) junta(v, o, places.filter(q => livre(q) && !ceu.has(q.it.id))) || junta(v, o, places.filter(livre)); }
    const longe = (v, q) => Math.abs(q.it.lv - lote.get(v.id).lv) + (ceu.has(q.it.id) ? 99 : 0); // (the open sky, the last of all)
    for (const v of sobra.sort((x, y) => crescido(x) - crescido(y))) { if (by.has(v.id)) continue; const q = melhor(places.filter(livre), crescido(v) ? e => custa(v, e) + longe(v, e) * 0.1 : e => longe(v, e) + custa(v, e) * 0.1); if (q) toma(v, q); else floor.push(v.id); }
    // (the guests: on the floor, the beds are the house's people's — but a baby of theirs, with its mother, or in a bed left free: L-2916b)
    for (const id of w.order) if (w.floor.has(id)) floor.push(id); else if (!de.has(id)) { if (w.with.has(id)) withM.set(id, w.with.get(id)); else { const v = S.villagers.get(id), q = v && places.find(p => livre(p) && !(leito.get(p.it) || []).length); if (q) toma(v, q); else floor.push(id); } }
    return { by, floor, with: withM };
  }
  if (G.Interiors && G.Interiors.bedShare) G.Interiors.bedShare(function (b, todos, places) {
    if (!moradia(b)) return null; const F = FAM(b, todos.filter(v => v.home === b.id)); if (F.length < 2) return null;
    const R = salasDe(b, places); return porFamilia(b, todos, places, R.length < 2 ? [[F, 0, R.length]] : aLotes(b, F, R), R, F);
  });
  // THE PURSE THAT SHOWS (planos/interiores-3-onda-b.md §3.5, D-1502, D-1506): the step of a house — 0, 1, 2 —, by the engine's rule of the wealth of now,
  // from the signs of a good life in it, a point each: four coins for each grown one, twelve for each; leather in the house; pottery; cloth; a house of its
  // own for thirty days or more. None, step 0; one, 1; two or more, or the banner of a merchant house, 2. A sign counts while it LASTS (L.duram): there on most
  // of the last days, by the slow count the town's day keeps (b.fartura, act-casa.js) — a pot bought today and gone tomorrow paints no wall: judged by the
  // signs of one day and held by a wait of twenty, every house went up on its best day and stayed, and in five years the poor house was gone from the town
  // (L-2917). What is there with a little less — two and a half coins, eight; the last of a good not yet used up — neither adds nor takes. An empty house keeps
  // the step of who left it; the seat of who rules has none
  L.BOLSA = [4, 12]; L.BOLSA_FICA = [2.5, 8]; L.PROPRIA = 30; L.DURA = 8;
  L.sinais = function (b, fica, gente) { // (the signs of this day, for the rule, the proofs and the panel: [coins, many coins, leather, pottery, cloth, its own]; gente: who lives there, from one who has just counted them)
    const ref = 'h:' + b.id, tem = k => D.get(ref, k) >= (fica ? 0.01 : 1), m = fica ? L.BOLSA_FICA : L.BOLSA; const g = (gente || entry(b).res).filter(v => v.age >= 16).length, c = D.get(ref, 'moedas') / Math.max(1, g);
    const n = L.nasceu(b), desde = Math.max(b.born || 0, n && n.quem && Number.isFinite(n.dia) ? n.dia : 0); const K = G.Casa;
    return [c >= m[0], c >= m[1], tem('couro'), tem('ceramica'), tem('tecido'), !!b.dono && !(K && K.landlord(b)) && G.S.day - desde >= L.PROPRIA];
  };
  // (the count of the days, one more: of each of the five goods, up a day it is there, down a day it is not, from none to L.DURA. A house first looked at, or
  // another household's: today's signs, as if they had been there. Pure: the one that keeps it is act-casa.js, on the town's day)
  L.conta = function (b, antes, gente) { const s = L.sinais(b, 0, gente), f = L.sinais(b, 1, gente); return s.slice(0, 5).map((x, i) => (Array.isArray(antes) ? Math.max(0, Math.min(L.DURA, (antes[i] | 0) + (x ? 1 : f[i] ? 0 : -1))) : x ? L.DURA : 0)); };
  L.duram = function (b) { const s = L.sinais(b), c = Array.isArray(b.fartura) ? b.fartura : null; return c ? c.map(n => n * 2 > L.DURA).concat(s[5]) : s; };
  L.degrau = b => (b.elite ? 2 : Math.min(2, L.duram(b).filter(Boolean).length));
  // (the wait of five days: the count above is the patience; this one only spares the walls two coats in a week)
  if (G.Interiors && G.Interiors.wealthRule) {
    const In = G.Interiors; In.wealthRule('casa', b => { if (!moradia(b) || !entry(b).res.length) return null; const q = L.degrau(b); return { up: q, keep: q, moedas: D.get('h:' + b.id, 'moedas'), elite: !!b.elite }; }, { days: 5 });
  }

  // ------------------------------ the faithful inside the temple (L-224) ------------------------------
  // (a place free to pray in the temple's plan — the mats and the benches for the faithful, the places where they stand before
  // the cella, the altar for the priest —, counted against those already praying inside and those on their way in: the faithful
  // go in by the door and kneel before the image; full, or a temple with no place of prayer, they keep to the rows before its
  // door. The places as the plan's table has them — the pieces', the rows' and the marks', the usable ones, as the share-out
  // gives them —: by In.slots, the pieces alone, the Greek temple of four, its faithful all standing, had none, and no one
  // went in — L-590, as the audience's L-539. The plan is pure: made now if it is not, it is the same plan, and its table too.
  // A yes keeps the place for this one in the step's count — two sent in the same second are two)
  L.prayIn = function (v, b, priest) {
    const In = G.Interiors; if (!In || !In.plan || !In.table || !b || !b.built || b.type !== 'temple') return false;
    const p = In.plan(b); if (!p || !p.ok) return false;
    const uses = priest ? ['oficiar'] : ['rezar', 'sentar'];
    const tab = In.table(b); let n = 0; if (tab) for (const u of uses) n += (tab.byUse.get(u) || []).length;
    if (!n) return false;
    const o = index(); let e = o.house.get(b.id); if (!e) o.house.set(b.id, e = HOUSE());
    const t = v.task; const mine = t && t.type === 'pray' && t.inT === b.id && !!t.priest === !!priest ? 1 : 0;
    if ((priest ? e.pp : e.pf) - mine >= n) return false;
    if (!mine) { if (priest) e.pp++; else e.pf++; }
    return true;
  };

  // ------------------------------ the god's body at home (the adendo's 4.1) ------------------------------
  // in its own house the body eats at the table what the pantry has (today's supper hot, if it was cooked) and cooks the
  // household's supper at the fire — by the same doors as the people of the world (L.eat, the supper of today), in the world's
  // step, in the same seconds (the gestures 'comer' and 'cozinhar'). Offered where the plan has the piece, on the storey the
  // body is on; offers only read
  const TL = 4; // (the interiors' metres to a tile)
  function pieceAt(b, uses, lv) {
    const In = G.Interiors; if (!In || !In.slots || !In.ready || !In.ready(b)) return null;
    for (const u of uses) for (const q of In.slots(b, u)) if (lv === undefined || lv === null || q.item.lv === lv) return [b.x + q.spot.x / TL, b.y + q.spot.z / TL];
    return null;
  }
  const atHome = v => { const h = homeOf(v); return h && v.inside === h.id ? h : null; };
  // the evening at home of the god's body (the question of a cause of the day's pace, the body's own — G.linger, rule 476: js/casa-ui.js, B7 —, asked at
  // each step; it only reads): the body awake inside its own house, in the evening's hours, from the lighting of the fire — the supper of today on
  // it, or cooked, or someone sat by it — until the last of the house there goes to bed; alone up, until its own hour of bed
  L.NOITE = [0.6, 0.86]; // (from the evening to the end of the hours of the supper: who cannot sleep does not hold the night)
  L.noiteEmCasa = function () {
    const S = G.S, a = S && S.avatar; if (!a || !(S.time > L.NOITE[0] && S.time < L.NOITE[1])) return false;
    const v = S.villagers.get(a.id); if (!v || v.sleeping || v.ebrioD > 0) return false; const h = atHome(v); if (!h || !h.built) return false;
    let acordados = 0, cozinha = 0; for (const o of S.villagers.values()) { if (o.inside !== h.id || o.sleeping || o.id === v.id || o.home !== h.id) continue; if (o.age >= 3) acordados++; if (o.task && o.task.type === 'lar' && o.task.what === 'cozinhar') cozinha = 1; }
    if (!(L.cooked(h) || cozinha || (G.Atmos && G.Atmos.fire && G.Atmos.fire(h)))) return false;
    return acordados > 0 || !L.sleepy(v);
  };
  // (a baby of the body's house — or its own child — within reach of it, and the arms of the house within reach of the baby)
  const ofHouse = (v, b) => b.mother === v.id || b.father === v.id || (!!v.home && b.home === v.home);
  const freeHands = v => !(v.carry && v.carry.n > 1e-6);
  function babyOffers(v, out) {
    const S = G.S; const Vg = G.Vg; if (!Vg.babyReach || !Vg.handBaby) return;
    for (const b of S.villagers.values()) {
      if (b.age >= 2 || b.captive || !ofHouse(v, b) || !Vg.babyReach(b, v)) continue;
      if (b.carrier !== v.id) { out.push({ id: 'lar.pegarBebe:' + b.id, act: 'pegarBebe', baby: b.id, label: `Pegar ${b.name} no colo`, at: [b.x, b.y], anim: 'levantar', hands: 2, ok: Vg.canHold(v) && freeHands(v), why: !freeHands(v) ? 'Suas mãos estão ocupadas.' : 'Agora você não pode segurar um bebê.' }); continue; }
      let n = 0;
      for (const o of S.villagers.values()) {
        if (n >= 3 || o.id === v.id || o.age < 14 || !(o.id === b.mother || o.id === b.father || (b.home && o.home === b.home)) || !Vg.babyReach(b, o)) continue;
        n++; out.push({ id: 'lar.darBebe:' + b.id + ':' + o.id, act: 'darBebe', baby: b.id, to: o.id, label: `Dar ${b.name} a ${o.name}`, at: [o.x, o.y], anim: 'entregar', hands: 1, ok: Vg.canHold(o), why: `${o.name} não pode segurar o bebê agora.` });
      }
    }
  }
  const babyOf = (v, o) => { const b = o && G.S.villagers.get(o.baby); return b && b.age < 2 && ofHouse(v, b) ? b : null; };
  A.def('lar', {
    name: 'Em casa', conserve: false,
    purpose: 'A vida em casa: comer à mesa o que a despensa tem e cozinhar a ceia da casa no fogo, pelas mesmas portas de quem mora nela; pegar no colo um bebê da casa, ou dá-lo a alguém da casa ali perto.',
    needs: 'estar dentro da própria casa, com comida na despensa; para o bebê, estar perto dele (na mesma casa, ou a poucos passos na rua)',
    offers(v, x, y, r) {
      const out = []; babyOffers(v, out);
      const h = atHome(v); if (!h) return out;
      const lv = G.Possess && G.Possess.level ? G.Possess.level() : undefined;
      const has = food(h) >= 1; const hot = L.cooked(h);
      const table = pieceAt(h, ['comer', 'sentar', 'aquecer'], lv);
      // (a house whose plan has no table, seat nor hearth on any storey — most huts —: the meal where the body stands, on the
      // floor, as the people of the house eat in it (D-085); with the body's gesture of eating — one of eating on the floor is
      // the 3D's to make, P3/P4. L-398)
      const floor = !table && !!(G.Interiors && G.Interiors.ready && G.Interiors.ready(h)) && !pieceAt(h, ['comer', 'sentar', 'aquecer']);
      // (here: that meal has no place of its own — what the body faces in reach is meant before it: L-467)
      const atTable = !!table && G.dist(x, y, table[0], table[1]) <= r + 0.5; const at = atTable ? table : floor ? [v.x, v.y] : null;
      if (at) out.push({ id: 'lar.comer:' + h.id, act: 'comer', label: hot ? 'Cear em casa (a ceia de hoje)' : 'Comer em casa, da despensa', at, here: atTable ? 0 : 1, anim: 'comer', hands: 1, ok: has && v.hunger > 15, why: !has ? 'A despensa da casa está vazia.' : 'Você não está com fome.' });
      const fire = pieceAt(h, ['cozinhar', 'assar', 'aquecer'], lv);
      if (fire && G.dist(x, y, fire[0], fire[1]) <= r + 0.5) out.push({ id: 'lar.cozinhar:' + h.id, act: 'cozinhar', label: 'Cozinhar a ceia da casa', at: fire, anim: 'cozinhar', hands: 2, ok: has && !hot, why: hot ? 'A ceia de hoje já está pronta.' : 'A despensa da casa está vazia.' });
      return out;
    },
    acts: {
      comer: {
        deed: 'refeicao',
        can(v) { const h = atHome(v); if (!h) return { ok: false, why: 'Só dentro de casa.' }; if (food(h) < 1) return { ok: false, why: 'A despensa da casa está vazia.' }; if (!(v.hunger > 15)) return { ok: false, why: 'Você não está com fome.' }; return { ok: true }; },
        run(v) { const h = atHome(v); const hot = L.cooked(h); if (!h || !L.eat(v, h, hot)) return { ok: false, why: 'A despensa da casa está vazia.' }; return { ok: true, msg: hot ? 'Você ceia em casa: a ceia de hoje, quente.' : 'Você come em casa, do que a despensa tem.' }; },
      },
      cozinhar: {
        deed: 'cozinha',
        can(v) { const h = atHome(v); if (!h) return { ok: false, why: 'Só dentro de casa.' }; if (L.cooked(h)) return { ok: false, why: 'A ceia de hoje já está pronta.' }; if (food(h) < 1) return { ok: false, why: 'A despensa da casa está vazia.' }; return { ok: true }; },
        run(v) { const h = atHome(v); if (!h || L.cooked(h) || food(h) < 1) return { ok: false, why: 'Agora não dá para cozinhar.' }; h.ceia = G.S.day; return { ok: true, msg: 'A ceia da casa está pronta: quem chegar com fome come quente.' }; },
      },
      // (the baby in the body's arms — or in the arms of one of the house within reach —, by the villagers' one door to a
      // baby's arms, G.Vg.handBaby: D-074)
      pegarBebe: {
        can(v, o) { const b = babyOf(v, o); if (!b) return { ok: false, why: 'O bebê não está mais aqui.' }; if (b.carrier === v.id) return { ok: false, why: 'O bebê já está no seu colo.' }; if (!freeHands(v)) return { ok: false, why: 'Suas mãos estão ocupadas.' }; if (!G.Vg.canHold(v) || !G.Vg.babyReach(b, v)) return { ok: false, why: 'Agora você não pode pegar o bebê.' }; return { ok: true }; },
        run(v, o) { const b = babyOf(v, o); if (!b || !freeHands(v) || !G.Vg.handBaby(b, v)) return { ok: false, why: 'Agora você não pode pegar o bebê.' }; return { ok: true, msg: `Você pega ${b.name} no colo.` }; },
      },
      darBebe: {
        can(v, o) { const b = babyOf(v, o); const c = o && G.S.villagers.get(o.to); if (!b || b.carrier !== v.id) return { ok: false, why: 'Você não está com o bebê.' }; if (!c || !G.Vg.canHold(c) || !G.Vg.babyReach(b, c)) return { ok: false, why: 'Não há quem segure o bebê aqui.' }; return { ok: true }; },
        run(v, o) { const b = babyOf(v, o); const c = o && G.S.villagers.get(o.to); if (!b || b.carrier !== v.id || !c || !G.Vg.handBaby(b, c)) return { ok: false, why: 'Não há quem segure o bebê aqui.' }; return { ok: true, msg: `Você dá ${b.name} a ${c.name}.` }; },
      },
    },
  });

  // ------------------------------ the save: who is at home stays at home (D-073) ------------------------------
  // The save lets everyone out at the door and wakes them (save.js, the same for every building): this hook keeps who was in
  // a house — asleep, at the fire, ill in bed, sheltering — and who slept outdoors, and on loading gives each of them back
  // what they were doing, through setTask, where they were (L-220). The body is the possess.js's own. A save of before keeps
  // no list: everyone at the door, as it always opened
  const r3 = x => Math.round(x * 1000) / 1000;
  (G.saveHooks = G.saveHooks || []).push({
    save(out) {
      const S = G.S; const list = [];
      for (const v of S.villagers.values()) {
        if (isBody(v) || v.age < 2) continue; // (a baby follows whoever carries it: babyUpdate)
        const t = v.task; const b = v.inside ? S.buildings.get(v.inside) : null;
        if (b && housing(b)) {
          const e = [v.id, b.id, r3(v.x), r3(v.y), v.sleeping ? 1 : 0, ''];
          if (t && t.type === 'sleep') e[5] = 'sleep';
          else if (t && t.type === 'lar' && t.st === 2 && WHAT[t.what]) { e[5] = t.what; e.push(t.ate ? 1 : 0, r3(t.w || 0)); }
          else if (t && t.type === 'shelter') e[5] = 'shelter';
          else continue; // (another errand in a house — the end of a day's work —: out at the door, as before)
          list.push(e);
        } else if (b && b.type === 'temple' && t && t.type === 'pray' && t.st === 2 && t.inT === b.id) list.push([v.id, b.id, r3(v.x), r3(v.y), 0, 'pray', t.priest ? 1 : 0, r3(v.actT || 0)]); // (at prayer inside the temple)
        // (asleep out of doors, with why: the way home that ended off its door — t.re, the night where one is, L-231 — and the
        // bed the sleep was chosen for — t.stay. Without them the one who lay down where they were came back from the load as
        // one who had just chosen the street by the door of home, and the checker read a defect in every load, L-705)
        else if (!v.inside && v.sleeping && t && t.type === 'sleep' && t.st >= 2) list.push([v.id, 0, r3(v.x), r3(v.y), 1, 'sleep', t.re || 0, Number.isFinite(t.stay) ? t.stay : -1]);
      }
      out.lar = list;
    },
    load(o) {
      const S = G.S; const list = Array.isArray(o.lar) ? o.lar : [];
      const body = o.avatar && Number.isFinite(o.avatar.id) ? o.avatar.id : 0;
      for (const e of list) {
        if (!Array.isArray(e) || !Number.isFinite(e[0]) || !Number.isFinite(e[2]) || !Number.isFinite(e[3])) continue;
        const v = S.villagers.get(e[0]); if (!v || v.id === body || v.task || v.captive || v.jail || v.aboard || v.ug || v.age < 2) continue;
        const b = e[1] ? S.buildings.get(e[1]) : null; const k = e[5];
        if (k === 'pray') {
          // (at prayer inside the temple: on with it there)
          if (!b || !b.built || b.type !== 'temple') continue;
          const t = { type: 'pray', pri: 0.6, st: 2, b: b.id, inT: b.id, priest: !!e[6], kind: 'pray' };
          G.Vg.setTask(v, t); if (v.task !== t) continue;
          G.Vg.putIn(v, b, 'save'); v.x = e[2]; v.y = e[3]; v.actT = Number.isFinite(e[7]) ? e[7] : 0;
          continue;
        }
        if (e[1] && !livable(b)) continue; // (the house is gone, or a ruin: at the door, as the save left them)
        let t = null;
        if (k === 'sleep') { t = { type: 'sleep', pri: 1.5, st: 2, home: b ? b.id : 0, kind: 'sleep' }; if (!b) { if (Number.isFinite(e[6]) && e[6] > 0) t.re = e[6]; if (Number.isFinite(e[7]) && e[7] >= 0) t.stay = e[7]; } }
        else if (k === 'shelter' && b && b.id === v.home) t = { type: 'shelter', pri: 1.05, st: 2, kind: 'shelter' };
        else if (WHAT[k] && b && b.id === v.home) { t = { type: 'lar', what: k, home: b.id, pri: pri(k), st: 2, stay: b.id, kind: 'lar' }; if (e[6]) t.ate = 1; if (Number.isFinite(e[7]) && e[7] > 0) t.w = e[7]; }
        if (!t) continue;
        G.Vg.setTask(v, t); if (v.task !== t) continue;
        if (b) G.Vg.putIn(v, b, 'save'); else G.Vg.putOut(v, 'save');
        v.x = e[2]; v.y = e[3]; v.path = null; v.moving = false; v.sleeping = !!e[4];
      }
      ix = null;
    },
  });
})(window.G);
