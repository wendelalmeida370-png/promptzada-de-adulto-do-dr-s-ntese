'use strict';
// ============================================================
//  O lazer da cidade (o adendo 4.3): o teatro (G.Teatro), a
//  biblioteca (G.Biblioteca) e a praça (G.Praca).
//
//  O teatro. O espetáculo do dia é uma operação do mundo
//  ('espetaculo'): as portas abrem na hora dele, os atores do teatro
//  sobem ao palco (o uso 'atuar' da planta; o romano luta de mentira
//  na arena, 'lutar'), a peça começa com eles lá, dura o que dura e
//  acaba com os aplausos, antes da noite. O público vem por vontade
//  sua: a saída do fim da tarde (uma escolha da pessoa, ao lado da
//  taverna e de casa: G.Teatro.urge) ou o lazer de quem está sem
//  trabalho (a vida da cidade: G.Teatro.visit) — num povo de moeda
//  paga a entrada ao tesouro —, senta nas fileiras ('assistir'; no
//  salão nórdico, os bancos: 'sentar'), assiste, aplaude e sai. Sem
//  ator, não há peça: quem pagou recebe de volta. Os atores recebem
//  do tesouro por peça (num povo de moeda). O corpo do deus assiste,
//  ou, sendo ator, atua — pelas mesmas portas.
//
//  A biblioteca. Quem vem ler — por vontade sua: a pausa do dia de
//  quem lê (G.Biblioteca.urge, D-201), ou o passeio de quem está sem
//  trabalho — senta numa mesa de leitura ('ler') e lê
//  um rolo; cada leitura soma à pesquisa do povo um tanto — e não mais
//  que um tanto por dia em cada biblioteca —; o copista, o ofício
//  dela, copia rolos na mesa do escriba ('escrever'), que também
//  somam. O corpo lê, e sendo o copista, copia.
//
//  A praça. A conversa de quem passa é a vida da cidade (city.js); o
//  corpo do deus pode falar ao povo de cima da pedra ('falar'): quem
//  está na praça ouve, e a cidade fica um pouco mais leal — uma vez
//  por dia.
// ============================================================
(function (G) {
  const A = G.Act, D = G.Depot, E = G.Eco; if (!A || !D || !E || !G.BDEF.teatro || !G.BDEF.biblioteca) return;
  const EPS = 1e-6;
  const r2 = x => Math.round(x * 100) / 100;
  const live = A.live;
  const S_ = () => G.S;
  const say = (v, key, ctx) => G.Falas && v && G.Falas.say(v, key, ctx);
  const facOf = b => G.Village.facOfSet(b.set);
  const coin = b => E.coinage(facOf(b));
  const money = (b, n) => (G.Falas ? G.Falas.price((G.Fac.get(facOf(b)) || {}).civ || 'classico', n) : String(n));
  const where = b => G.Village.buildName(b).toLowerCase();
  const de = b => 'd' + (G.gen(G.Village.buildName(b)) === 'a' ? 'a ' : 'o ') + where(b);
  const n_ = b => 'n' + (G.gen(G.Village.buildName(b)) === 'a' ? 'a ' : 'o ') + where(b);
  const near = (v, b) => v.inside === b.id || G.dist(v.x, v.y, b.x + b.w / 2, b.y + b.h / 2) < Math.max(b.w, b.h) + 2.5;
  // (in by the door, and the walk to a free place of the use, t.use, held while one is at it: G.Vg.goIn, D-1040)
  function goIn(v, t, b, use) { t.use = use; G.Vg.goIn(v, b, t, use); }
  function walkB(v, t, b, dt, H) {
    const key = 'b' + b.id;
    if (t.wk !== key) { t.wk = key; if (!G.Vg.gotoB(v, b, 0.2)) { t.wk = null; return -1; } }
    if (H.move(v, dt)) { t.wk = null; const [fx, fy] = G.Village.frontTile(b); if (G.dist(v.x, v.y, fx, fy) < 2.2 || G.dist(v.x, v.y, b.x + b.w / 2, b.y + b.h / 2) < Math.max(b.w, b.h)) { t.rt = 0; return 1; } t.rt = (t.rt || 0) + 1; return t.rt > 3 ? -1 : 0; }
    return 0;
  }
  // (a place of one of these uses in the plan — the interiors' allotter, counting who is inside: In.freePlace, P4 —; a
  // building with no plan, the count of today)
  const In = () => G.Interiors;
  const planned = b => { const I = In(); return !!(I && I.freePlace && I.table && I.table(b)); };
  // (the places of a use the plan has, usable — its pieces', its rows' and its marks': the interiors' table, In.table)
  const placesOf = (b, use) => { const I = In(); const t = I && I.freePlace && I.table ? I.table(b) : null; const L = t && t.byUse && t.byUse.get(use); return L ? L.length : 0; };
  // (a use of a theatre's pieces; of an arena's places, its rows' and its marks' too — the Colosseum's sand has no piece)
  const hasUse = (b, use) => { const I = In(); return arena(b) ? placesOf(b, use) > 0 : !!(I && I.slots && planned(b) && I.slots(b, use).length); };
  // (the buildings of the shows: the theatres, and the Colosseum of a capital — a wonder whose form is the amphitheatre's
  // (G.Forma: amphi), the games on its sand, its fighters the actors of its arena, its rows and its podium the public's: as
  // many as its plan has places, In.places — D-120)
  // (a step of its own: the classic wonder of the Romans is drawn as an arena too, and stays as it was)
  const arena = b => { if (!b || b.type !== 'maravilha' || !b.built || !G.Forma || b.w === G.Escala.n0(b.type)) return false; const F = G.Forma.of(b.type, b.style || 'classico', b.w); return !!(F && F.amphi); };
  const isShow = b => !!b && b.built && (b.type === 'teatro' || arena(b));
  const showsOf = setId => { const a = E.byType(setId, 'maravilha').filter(arena); const t = E.byType(setId, 'teatro'); return a.length ? t.concat(a) : t; };
  const fighters = b => placesOf(b, 'lutar');

  // ============================== the theatre ==============================
  const Tt = G.Teatro = {};
  Tt.isShow = isShow; // (where a show is given: a theatre standing, or the Colosseum — the verifier asks the same, L-569)
  Tt.FEE = 0.1;    // (the entry, in the people's money: a small coin)
  Tt.WAGE = 0.3;   // (what the treasury pays each actor for a show)
  Tt.PLAY = 16;    // (the seconds of the play, of the world: two hours of its day — it ends before the night)
  Tt.CAP = 24;     // (the seats of a theatre whose plan does not say)
  Tt.LATE = 6;     // (one may still come in this long after the play began)
  Tt.STOP = 6;     // (the stage empty this long: the play stopped there)
  Tt.STAGE = 1.6;  // (the actor on the stage, the doors open or the play on: what can wait waits — L-426)
  A.addAnim('assistir', { act: 'sit', dur: 2, contact: 1.2, hands: 0 });
  A.addAnim('atuar', { act: 'talk', dur: 6, contact: 5.4, hands: 2 });
  A.addAnim('lutarJogo', { act: 'fight', dur: 4, contact: 3.6, hands: 2 });
  // ---- the actor: a trade of the town (two for each theatre standing, in a town of twelve grown hands or more; under the
  // ceiling of the trades, D-090) — and the fighters of an arena, a post for each place to fight on its sand (D-120)
  G.BDEF.teatro.jobs = 2; G.BDEF.teatro.role = 'ator';
  const oldJobsOf = E.jobsOf; E.jobsOf = b => (arena(b) ? { n: fighters(b), role: 'ator' } : oldJobsOf(b));
  G.ROLE.ator = ['Ator', 'Atriz'];
  if (!E.JOB_ROLES.includes('ator')) E.JOB_ROLES.push('ator');
  E.JOB_OF.ator = ['teatro'];
  if (G.Art && G.Art.CLOTH) G.Art.CLOTH.ator = '#8a3a5a';
  // ---- hours, the show of the day, who acts
  // (the doors at the end of the working day, the play as the evening begins — the hour one is free —, over before the night,
  // when the town goes to bed: G.isEvening, G.isNight; before the doors, the actors come to make ready — from the far end of a
  // city a walk takes longer than the doors give them)
  // (the games of a Colosseum stand out by the town's edge — D-120: its doors open in time for the town to walk there from its
  // middle, at the time the actors walk, and so its preparation; never before the end of the working afternoon)
  Tt.horas = b => {
    if (!arena(b)) return { prep: 0.5, abre: 0.56, peca: 0.6, fecha: 0.73 };
    const set = S_().settlements.get(b.set); const dr = G.Vg.door(b); const far = set ? G.dist(set.cx, set.cy, dr[0], dr[1]) : 0;
    const abre = Math.max(Tt.EARLY, Math.min(0.56, 0.6 - (far * Tt.WALK + 8) / G.DAY_LEN));
    return { prep: Math.min(0.5, abre), abre, peca: 0.6, fecha: 0.73 };
  };
  Tt.WAITS = 0.03; // (the play begins at its hour with an actor on the stage; this long after it with none, there is no play)
  // (the preparation opens in time for the farthest actor of the theatre to walk to the stage — 1,3 s a tile on the straight
  // line, the streets go round, and 8 s to spare —, never before 0,40, the end of the working afternoon, nor after its hour:
  // called at 0,50, an actor more than some 29 tiles off never came by the cancelling at 0,63, and in the mega three shows of
  // five were cancelled «sem atores», L-425. One asleep is not called, and is not waited for)
  Tt.WALK = 1.3; Tt.EARLY = 0.4;
  const opensAt = b => {
    const h = Tt.horas(b); const dr = G.Vg.door(b); let far = 0;
    for (const v of actorsOf(b)) if (!v.sleeping) far = Math.max(far, G.dist(v.x, v.y, dr[0], dr[1]));
    return Math.max(Tt.EARLY, Math.min(h.prep, h.peca - (far * Tt.WALK + 8) / G.DAY_LEN));
  };
  Tt.opensAt = opensAt;
  // (in its hours: from the preparation to the closing; a preparation opened early for a far actor stays open)
  const inHours = b => { const h = Tt.horas(b); const t = S_().time; if (t >= h.fecha || t < Tt.EARLY - EPS) return false; if (t >= h.prep - EPS) return true; return !!Tt.dia(b) || t >= opensAt(b) - EPS; };
  Tt.inHours = inHours;
  let dIdx = null, dS = null, dN = -1, dT = -1;
  G.worldHooks.push(() => { dIdx = null; dS = null; dN = -1; dT = -1; });
  function days() { const S = S_(); const L = A.all(); if (dIdx && dS === S && dN === L.length && dT === S.clock) return dIdx; dIdx = new Map(); dS = S; dN = L.length; dT = S.clock; for (const op of L) if (op.def === 'espetaculo' && live(op)) dIdx.set(op.at, op); return dIdx; }
  Tt.dia = function (b) { const id = b && (b.id || b); const op = days().get(id); return op && live(op) ? op : null; };
  const actorsOf = b => { const out = []; for (const v of S_().villagers.values()) if (v.job === b.id && v.role === 'ator' && (A.able(v) || A.isBody(v))) out.push(v); return out; };
  Tt.actorsOf = actorsOf;
  // (the stage: the actors' place in the plan — the Roman arena's floor is for the games, 'lutar' —; the seats: the rows,
  // or the benches of a northern hall)
  const stageUse = b => (hasUse(b, 'atuar') || !hasUse(b, 'lutar') ? 'atuar' : 'lutar');
  const seatUse = b => (hasUse(b, 'assistir') || !hasUse(b, 'sentar') ? 'assistir' : 'sentar');
  Tt.stageUse = stageUse; Tt.seatUse = seatUse;
  // (the emperor's box of the Colosseum — D-125, the pulvinar —: at the games, the ruler of the arena's people on its throne, and
  // up to four of the court on its bench — the ruler's family first (the partner, the children, the parents, the brothers and
  // sisters), then the people's nobles (the palace's own: the group 'nobreza' of polity.js) —; the rest of them on the rows when
  // the box is full. Who has a place there is the allotter's, by the rule of the type (In.placeRule 'maravilha', as the tavern's
  // and the palace's): the errand names no seat. → 'trono', 'corte' (kin: 2, a noble: 1), or null)
  const boxOf = (v, b) => {
    if (!arena(b) || !hasUse(b, 'trono') || !G.Politics) return null;
    const f = G.Fac.get(G.Village.facOfSet(b.set)); const r = f && G.Politics.ruler(f); if (!r || G.Fac.idOfV(v) !== f.id) return null;
    if (v === r) return 'trono';
    const kin = v.id === r.partner || v.mother === r.id || v.father === r.id || r.mother === v.id || r.father === v.id || (!!r.mother && v.mother === r.mother) || (!!r.father && v.father === r.father);
    return kin || (G.Polity && G.Polity.groupOf(v) === 'nobreza') ? 'corte' : null;
  };
  const kinOf = (v, b) => { const f = G.Fac.get(G.Village.facOfSet(b.set)); const r = f && G.Politics.ruler(f); return !!r && (v.id === r.partner || v.mother === r.id || v.father === r.id || r.mother === v.id || r.father === v.id || (!!r.mother && v.mother === r.mother) || (!!r.father && v.father === r.father)); };
  Tt.boxOf = boxOf; // (for the proofs)
  const rowUse = (v, b) => (boxOf(v, b) ? undefined : seatUse(b)); // (the box's people: no seat named, the rule gives it)
  const boxPlace = (b, v) => { const t = v.task; if (!t || t.type !== 'teatro' || t.id !== b.id || !(t.st >= 1)) return null; const k = boxOf(v, b); return k ? { use: [k, seatUse(b)], st: 'sit', pri: k === 'trono' ? 6 : kinOf(v, b) ? 5.5 : 5 } : null; };
  G.worldHooks.push(() => { const I = In(); if (I && I.placeRule) I.placeRule('maravilha', boxPlace); });
  function full(b, op) {
    const I = In(); if (planned(b)) return !I.freePlace(b, [seatUse(b), 'sentar']);
    return Object.keys(op.data.plateia).length >= Tt.CAP;
  }
  Tt.full = b => { const op = Tt.dia(b); return !op || full(b, op); };
  // (open to the public: the doors open, the play not too far gone)
  const aberto = (b, op) => !!op && op.st === 'on' && inHours(b) && (op.data.fase === 'portas' || (op.data.fase === 'peca' && S_().clock - op.data.t0 < Tt.LATE));
  Tt.aberto = b => aberto(b, Tt.dia(b));
  const shut = op => (op && op.data.fase === 'preparo' ? 'as portas ainda não abriram' : 'a peça já vai longe');
  // (who is in the audience: a person of the world in a seat by the errand of this show, or the god's body by its door)
  function seated(v, op, b) {
    const m = op.data.plateia[v.id]; if (!m) return false;
    if (m.body) return A.isBody(v) && near(v, b);
    return !!(v.task && v.task.type === 'teatro' && v.task.op === op.id && v.task.st >= 1);
  }
  function onStage(v, op, b) {
    const m = op.data.atores[v.id]; if (!m) return false;
    if (m.body) return A.isBody(v) && near(v, b);
    return !!(v.task && v.task.type === 'atuar' && v.task.op === op.id && v.task.st >= 1);
  }
  // ---- the show opens, plays, ends
  const openedToday = b => A.all().some(op => op.def === 'espetaculo' && op.at === b.id && op.data && op.data.day === S_().day);
  function open(b) {
    const S = S_(); if (!G.inSim || !b || !b.built || Tt.dia(b) || openedToday(b) || !inHours(b)) return null;
    if (!actorsOf(b).length) return null; // (no actors, no show today)
    // (the town's feast in the show's hours — from its doors to its closing —: no show today, kept for another day — the feast
    // calls the whole town, the rows and the actors too, D-126: the Bela Festa do Vale of Mênfis falls at 0,62, in the play, and
    // took its audience on its way in —. A day of the world is a year, and a big town has its feast every year: one before the
    // doors — the morning's, the games of 0,30 to 0,44 — or after the closing leaves the show its day, D-130)
    const fw = G.Fest && G.Fest.window ? G.Fest.window(S.settlements.get(b.set)) : null; const h = Tt.horas(b);
    if (fw && fw[0] < h.fecha && fw[1] > h.abre) return null;
    return A.start('espetaculo', { at: b.id, set: b.set, fac: facOf(b), to: 'b:' + b.id, why: 'dia', by: 0, x: b.x + b.w / 2, y: b.y + b.h / 2,
      data: { day: S.day, fase: 'preparo', t0: 0, tf: 0, entradas: 0, receita: 0, voltas: 0, pagos: 0, vistos: 0, atores: {}, plateia: {}, q: 0 } });
  }
  Tt.open = b => (G.inSim ? open(b) : null);
  // the entry: in a people of coin, from the spectator's house (or purse) to the people's treasury — once (the key of it)
  function payEntry(v, op, b) {
    if (!coin(b)) return { ok: true, n: 0 };
    const d = op.data; const r = D.move(E.coinRef(v), 'f:' + op.fac, 'moedas', Tt.FEE, { op: op.id, code: 'teatro', by: v.id, key: 'tt:' + op.id + ':' + d.q });
    if (!r.ok) return r;
    d.q++; d.receita = r2(d.receita + Tt.FEE); return { ok: true, n: Tt.FEE };
  }
  // the entry back, to one who saw no play — from the people's treasury, once
  function refund(v, op, m) {
    if (!(m.paid > EPS)) return;
    const d = op.data; const r = D.move('f:' + op.fac, E.coinRef(v), 'moedas', m.paid, { op: op.id, code: 'teatro-volta', by: v.id, key: 'tt:' + op.id + ':volta:' + v.id + ':' + m.t, part: true });
    if (r.ok) { d.receita = r2(d.receita - r.n); m.paid = r2(m.paid - r.n); d.voltas++; }
  }
  // the actors' pay for a show: from the treasury to each one's house (or purse), in a people of coin that has it
  function wage(op, b, v) {
    if (!coin(b)) return 0; const f = G.Fac.get(op.fac); if (!f || D.free('f:' + f.id, 'moedas') + EPS < Tt.WAGE) { v.unpaid = (v.unpaid || 0) + 1; return 0; }
    const r = D.move('f:' + f.id, E.coinRef(v), 'moedas', Tt.WAGE, { op: op.id, code: 'salario', by: v.id, key: 'tt:' + op.id + ':cache:' + v.id });
    if (!r.ok) return 0; v.unpaid = 0; E.ensure(f); f.eco.wages = r2((f.eco.wages || 0) + r.n); op.data.pagos = r2(op.data.pagos + r.n); return r.n;
  }
  function close(op, st, why) {
    const S = S_(); const d = op.data;
    for (const id of Object.keys(d.plateia)) { const v = S.villagers.get(+id); if (v && v.task && v.task.type === 'teatro' && v.task.op === op.id) G.Vg.endTask(v, { walk: 1 }); }
    for (const id of Object.keys(d.atores)) { const v = S.villagers.get(+id); if (v && v.task && v.task.type === 'atuar' && v.task.op === op.id) G.Vg.endTask(v, { walk: 1 }); }
    // (and who has its errand out of its rows and its stage — on the way to them —: the errand ends with the show; a feast begun
    // by the god's word with the play on left three with the errand of a show that was no more, D-130, L-595)
    for (const v of S.villagers.values()) if (v.task && (v.task.type === 'teatro' || v.task.type === 'atuar') && v.task.op === op.id) G.Vg.endTask(v, { walk: 1 });
    d.plateia = {}; d.atores = {};
    A.end(op, st, why);
  }
  Tt.close = (op, why) => { if (op && live(op) && G.inSim) close(op, 'ok', why || 'fechado'); };
  // (no play: who paid gets it back, and goes home)
  function cancel(op, b, why) {
    const S = S_(); const d = op.data;
    for (const id of Object.keys(d.plateia)) { const v = S.villagers.get(+id); if (v) refund(v, op, d.plateia[id]); }
    if (Object.keys(d.plateia).length) { const v = S.villagers.get(+Object.keys(d.plateia)[0]); say(v, 'teatro_sem_peca', {}); }
    close(op, 'int', why);
  }
  // (the town's feast begins — on the god's word, or a feast of the calendar moved in its day —: its shows under way end there,
  // nobody left in them, before the feast looks for its people — it takes all, the actors and the rows too, as it takes the
  // patrol, D-126 —: before the play there is no play, and who paid gets it back; in the play, it stopped there, seen in part;
  // at the applause, it is over. D-130 → how many ended)
  Tt.feast = function (set) {
    let n = 0; if (!set) return 0;
    for (const b of showsOf(set.id)) { const op = Tt.dia(b); if (!op) continue; n++;
      if (op.data.fase === 'fim') close(op, 'ok', 'acabou'); else if (op.data.fase === 'peca') close(op, 'int', 'a festa'); else cancel(op, b, 'a festa'); }
    return n;
  };
  // (the doors open: the actors called to the stage, when free of what weighs more — hunger, sleep, a storm, a feast, a
  // trial — and of an errand of their own)
  function callActors(b, op) {
    if (!G.inSim) return;
    for (const v of actorsOf(b)) {
      if (op.data.atores[v.id] || A.isBody(v) || v.sleeping) continue;
      const t = v.task; if (t && (t.type === 'atuar' || (t.pri || 0) > 1 || t.type === 'shelter' || t.type === 'carga')) continue;
      G.Vg.give(v, { type: 'atuar', id: b.id, op: op.id, pri: 1.05, st: 0 });
    }
  }
  // (the actor called, on his way to the stage, is in the leg of the show — on the stage, the show's own leg says it —: an
  // errand from outside asks the hands' rule first and waits, D-094. The cave's mine (1,25) took the actor of the day on her way
  // across Mênfis (1,05), and the show was called off «sem atores» at 0,63, L-503)
  A.hooks.leg.push(v => { const t = v.task; if (!t || t.type !== 'atuar' || t.st !== 0 || !t.op) return null; const op = A.get(t.op); return op && live(op) && op.def === 'espetaculo' && op.data.fase !== 'fim' ? 'palco' : null; });
  // the applause: who watched the play, glad of it (a little more devout, a sorrow lighter, the town a little more loyal); the
  // actors, paid
  function applause(op, b) {
    const S = S_(); const d = op.data; const set = S.settlements.get(b.set); let n = 0;
    for (const id of Object.keys(d.plateia)) {
      const v = S.villagers.get(+id); const m = d.plateia[id]; if (!v || m.st !== 2) continue;
      n++; m.done = 1; v.devotion = Math.min(100, (v.devotion || 0) + 0.5); G.Vg.emote(v, 'happy', 3);
      if (v.mourn > 0) v.mourn = Math.max(0, v.mourn - G.DAY_LEN * 0.1);
      if (v.showDay !== S.day) { v.showDay = S.day; A.note(v, 'memory', `Vimos um espetáculo ${n_(b)}.`); }
    }
    d.vistos = n;
    if (set && n) set.loyalty = Math.min(100, (set.loyalty ?? 60) + Math.min(2, 0.2 * n));
    for (const id of Object.keys(d.atores)) {
      const v = S.villagers.get(+id); if (!v) continue; wage(op, b, v); G.Vg.emote(v, 'happy', 3);
      if (v.showDay !== S.day) { v.showDay = S.day; A.note(v, 'memory', `Atuamos ${n_(b)}${n ? ` para ${n} ${n > 1 ? 'pessoas' : 'pessoa'}` : ', para as fileiras vazias'}.`); }
    }
    const first = S.villagers.get(+Object.keys(d.plateia)[0]); if (first) say(first, 'teatro_aplausos', {});
  }
  function tick(op) {
    const S = S_(); const b = S.buildings.get(op.at); const d = op.data;
    if (!isShow(b)) return close(op, 'int', 'o teatro caiu');
    if (facOf(b) !== op.fac) return close(op, 'int', 'o teatro mudou de dono');
    // who left by another door is no longer in the audience, or on the stage
    for (const id of Object.keys(d.plateia)) { const v = S.villagers.get(+id); if (!v || !seated(v, op, b)) delete d.plateia[id]; }
    for (const id of Object.keys(d.atores)) { const v = S.villagers.get(+id); if (!v || !onStage(v, op, b)) delete d.atores[id]; }
    const h = Tt.horas(b); const actors = Object.keys(d.atores).length;
    // (the actors make ready behind closed doors: called to the stage, the public not yet in)
    if (d.fase === 'preparo') {
      if (d.day !== S.day || S.time >= h.fecha) return cancel(op, b, 'fechou');
      callActors(b, op);
      if (S.time >= h.abre - EPS) { d.fase = 'portas'; A.log(op, 'portas', actors, 0); }
      return;
    }
    if (d.fase === 'portas') {
      if (d.day !== S.day || S.time >= h.fecha) return cancel(op, b, 'fechou');
      callActors(b, op);
      if (S.time >= h.peca - EPS && actors) {
        d.fase = 'peca'; d.t0 = S.clock; A.log(op, 'peca', actors, Object.keys(d.plateia).length);
        for (const id of Object.keys(d.plateia)) d.plateia[id].st = 2;
        say(S.villagers.get(+Object.keys(d.atores)[0]), 'teatro_comeca', {});
        return;
      }
      if (S.time >= h.peca + Tt.WAITS) return cancel(op, b, 'sem atores');
      return;
    }
    if (d.fase === 'peca') {
      // (the actors gone from the stage a while: the play stopped there — no applause, no refund: it was seen in part; nor does
      // it end while the stage is empty)
      if (!actors) { if (!d.sem) d.sem = S.clock; else if (S.clock - d.sem > Tt.STOP) return close(op, 'int', 'a peça parou'); return; }
      d.sem = 0;
      if (S.clock - d.t0 >= Tt.PLAY) { applause(op, b); d.fase = 'fim'; d.tf = S.clock; A.log(op, 'fim', d.vistos); }
      return;
    }
    if (d.fase === 'fim' && S.clock - d.tf >= 4) return close(op, 'ok', 'acabou');
  }
  A.hooks.tick.push(function () {
    const S = S_();
    for (const set of S.settlements.values()) for (const b of showsOf(set.id)) if (!Tt.dia(b) && inHours(b)) open(b);
  });
  // ---- the spectator (the errand 'teatro': st 0 on the way, 1 seated waiting, 2 watching)
  // (the walk to the door, in the world's seconds — 1,3 s a tile on the straight line, the streets go round, as the actors' —,
  // and the seconds left to come in: to the late door, Tt.LATE after the play begins)
  const walkTo = (v, b) => { const dr = G.Vg.door(b); return G.dist(v.x, v.y, dr[0], dr[1]) * Tt.WALK; };
  const leftIn = (b, op) => (op.data.fase === 'peca' ? op.data.t0 + Tt.LATE - S_().clock : (Tt.horas(b).peca - S_().time) * G.DAY_LEN + Tt.LATE);
  // (setting out before the doors open: the show of the day made ready behind its closed doors, and a walk longer than the time
  // to the doors — the theatre stands at the edge of a town (D-120: up to the radius + 12), and from the town's middle the
  // doors' hour is too late to set out: in the metropolis of the generation 14, Hedeby's theatre 28 tiles from it, L-509)
  const early = (b, op, v) => !!op && op.st === 'on' && op.data.fase === 'preparo' && inHours(b) && walkTo(v, b) > (Tt.horas(b).abre - S_().time) * G.DAY_LEN;
  // the theatre for this person now: its show open, in reach, a seat free, and — in a people of coin — a house that can pay
  // the entry; none of it, no errand (nobody is made up to fill a row). far: the evening out of one who sets out before the
  // doors open (Tt.go), to wait by them
  Tt.visit = function (v, b, H, far) {
    H = H || G.Vg.H;
    if (!v || !b || v.captive || v.jail || v.age < 6 || (v.carry && v.carry.n > EPS) || A.isBody(v)) return null;
    if (!isShow(b) || facOf(b) !== G.Fac.idOfV(v)) return null;
    const op = Tt.dia(b); if (!(aberto(b, op) || (far && early(b, op, v))) || full(b, op) || op.data.plateia[v.id] || op.data.atores[v.id]) return null;
    if (coin(b) && E.purse(v) + EPS < Tt.FEE) return null;
    const dr = G.Vg.door(b); if (!G.W.reaches(v, dr[0], dr[1])) return null;
    return H.setTask(v, { type: 'teatro', id: b.id, op: op.id, pri: 0.45, st: 0 });
  };
  // the evening out at the theatre — a choice of the villagers' decide, beside the tavern and home: how much this grown one
  // wants to go now (the doors of a show of the town open — or, for one from far off, about to open —, a seat free, the entry
  // in the house, and the door near enough to come in by the late door), or 0; one already in the rows or on the way stays for
  // the play (the work, the tavern, a chat do not take one from it; hunger and sleep do)
  function tonight(v) {
    for (const b of showsOf(v.set)) {
      const op = Tt.dia(b); if (!op || !(aberto(b, op) || early(b, op, v)) || full(b, op) || facOf(b) !== G.Fac.idOfV(v)) continue;
      if (coin(b) && E.purse(v) + EPS < Tt.FEE) continue;
      // (one who cannot be at the door by the late door does not set out: from 17 to 38 tiles off when the doors had opened,
      // nine of Hedeby a day walked to its theatre and turned back at the late door, and its rows stayed empty, L-509)
      if (walkTo(v, b) > leftIn(b, op)) continue;
      const dr = G.Vg.door(b); if (G.W.reaches(v, dr[0], dr[1])) return b;
    }
    return null;
  }
  Tt.urge = function (v, cur) {
    if (cur && cur.type === 'teatro') return 1;
    // (the stoker of baths still open, the fire not fed to their closing, keeps the furnace: no evening out — D-204)
    if (G.Termas && G.Termas.onDuty && G.Termas.onDuty(v)) return 0;
    if (v.age < 16 || v.captive || v.jail || v.aboard || (v.carry && v.carry.n > EPS) || A.isBody(v) || !tonight(v)) return 0;
    return (v.traits.includes('Curioso') || v.traits.includes('Sociável') ? 0.55 : 0.4) + G.R() * 0.5;
  };
  Tt.go = function (v, H) { const b = tonight(v); return b ? Tt.visit(v, b, H, true) : null; };
  function leave(v, op, H) { if (op && op.data && op.data.plateia && op.data.plateia[v.id]) delete op.data.plateia[v.id]; return H.end(v); }
  function runPlateia(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id); const op = t.op ? A.get(t.op) : null;
    if (!b || !b.built || !op || !live(op)) return leave(v, op, H);
    const d = op.data;
    if (t.st === 0) {
      // (set out before the doors opened — from the far end of the town —: on the way, and then by the door until it opens)
      const wait = d.fase === 'preparo';
      if (!aberto(b, op) && !wait) return H.end(v);
      if (wait && t.at) { v.act = 'wait'; v.moving = false; return; }
      const r = walkB(v, t, b, dt, H); if (r < 0) return H.end(v); if (r === 0) return;
      if (wait) { t.at = 1; v.act = 'wait'; v.moving = false; return; }
      if (full(b, op)) { G.Vg.emote(v, 'sad', 1); say(v, 'teatro_cheio', {}); return H.end(v); }
      const p = payEntry(v, op, b); if (!p.ok) return H.end(v);
      goIn(v, t, b, rowUse(v, b)); d.entradas++; if (G.Urban) G.Urban.noteB(b, 'noite', 1); // (the life of the quarter: one more at the show)
      d.plateia[v.id] = { t: Math.round(S.clock * 10) / 10, st: d.fase === 'peca' ? 2 : 1, paid: p.n };
      t.st = 1; v.actT = 0; return;
    }
    const m = d.plateia[v.id]; if (!m) return leave(v, op, H);
    if (G.Vg.onWay(v)) { v.act = ''; t.st = m.st === 2 ? 2 : 1; return; } // (still on the way to the seat)
    v.act = 'sit'; t.st = m.st === 2 ? 2 : 1;
    if (d.fase === 'fim' && m.done) { G.Vg.emote(v, 'happy', 1.5); }
  }
  // ---- the actor (the errand 'atuar': st 0 on the way, 1 on the stage)
  // the show of the actor's theatre, before its end: to the stage
  Tt.task = function (v, b, f, H) {
    const op = Tt.dia(b); if (!op || op.st !== 'on' || op.data.fase === 'fim' || !inHours(b)) return null;
    return H.setTask(v, { type: 'atuar', id: b.id, op: op.id, pri: 1.05, st: 0 });
  };
  function runAtor(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id); const op = t.op ? A.get(t.op) : null;
    if (!b || !b.built || !op || !live(op) || op.data.fase === 'fim') { if (op && op.data && op.data.atores) delete op.data.atores[v.id]; return H.end(v); }
    const d = op.data;
    if (t.st === 0) {
      const r = walkB(v, t, b, dt, H); if (r < 0) return H.end(v); if (r === 0) return;
      goIn(v, t, b, stageUse(b)); d.atores[v.id] = { t: Math.round(S.clock * 10) / 10 }; A.join(op, v, 'ator');
      t.st = 1; v.actT = 0; return;
    }
    if (!d.atores[v.id]) return H.end(v);
    if (G.Vg.onWay(v)) { v.act = ''; v.actT = 0; return; }
    // (on the stage, the doors open or the play on, the actor stays over what can wait — a meal of one not starving (1,2), the
    // bed of his hour (1,5) or of a common tiredness, the house's water and purchases —; the starving (2,5), the worn out
    // (2,5) and what weighs more go: a meal at hunger 75 took the one actor of Tenochtitlan from the stage four seconds from
    // the end, and the play stopped, three days of three, L-426. Behind the closed doors he may still go and eat, and is
    // called again)
    t.pri = d.fase === 'preparo' ? 1.05 : Tt.STAGE;
    v.act = d.fase === 'peca' ? (stageUse(b) === 'lutar' ? AN_.lutarJogo.act : AN_.atuar.act) : 'wait';
  }
  const AN_ = A.ANIM;

  // ============================== the library ==============================
  const Bi = G.Biblioteca = {};
  Bi.READ = 0.25;  // (the research a reading adds to its people's)
  Bi.COPY = 0.4;   // (and a scroll copied)
  Bi.MAX = 8;      // (readings a library counts in a day — and copies: MAX - 2)
  Bi.CAP = 8;      // (the readers of a library whose plan does not say)
  // the grand library (the bigger step of the type's ladder, G.Escala: a lot of 16 m — D-192): the same reading and the same
  // copying for more people — its plan seats twice the readers and has the desks of three copyists (js/int-saber.js), its day
  // counts twice the readings and the copies of a classic library's, and it employs three copyists
  Bi.grande = b => !!b && b.type === 'biblioteca' && b.w > G.BDEF.biblioteca.w;
  Bi.maxOf = b => Bi.MAX * (Bi.grande(b) ? 2 : 1);
  Bi.maxCopias = b => (Bi.MAX - 2) * (Bi.grande(b) ? 2 : 1);
  Bi.copistas = b => (Bi.grande(b) ? 3 : 1);
  A.addAnim('ler', { act: 'read', dur: 4, contact: 3, hands: 1 });
  A.addAnim('copiar', { act: 'write', dur: 6, contact: 5.4, hands: 1 });
  G.BDEF.biblioteca.jobs = 1; G.BDEF.biblioteca.role = 'copista';
  { const jobs0 = E.jobsOf; E.jobsOf = b => (Bi.grande(b) ? { n: Bi.copistas(b), role: 'copista' } : jobs0(b)); } // (the grand library's three)
  G.ROLE.copista = ['Copista', 'Copista'];
  if (!E.JOB_ROLES.includes('copista')) E.JOB_ROLES.push('copista');
  E.JOB_OF.copista = ['biblioteca'];
  if (G.Art && G.Art.CLOTH) G.Art.CLOTH.copista = '#5a5a7a';
  Bi.horas = b => ({ abre: 0.28, fecha: 0.72 });
  const libOpen = b => { const h = Bi.horas(b); const t = S_().time; return t >= h.abre - EPS && t < h.fecha; };
  Bi.aberta = b => !!b && b.built && b.type === 'biblioteca' && libOpen(b);
  // the library's book of the day (on the building, in the save): who reads now, how many readings and copies counted today
  function book(b) {
    const S = S_(); const k = b.livros && typeof b.livros === 'object' ? b.livros : (b.livros = { day: S.day, lidos: 0, copias: 0, pts: 0, quem: {} });
    if (k.day !== S.day) { k.day = S.day; k.lidos = 0; k.copias = 0; k.pts = 0; }
    if (!k.quem || typeof k.quem !== 'object') k.quem = {};
    return k;
  }
  Bi.book = book;
  function readersFull(b) {
    const I = In(); if (planned(b)) return !I.freePlace(b, 'ler');
    return Object.keys(book(b).quem).length >= Bi.CAP;
  }
  // what a reading or a copy adds to the people's research: a little, and no more than the day of each library allows
  function learn(b, pts, kind) {
    const f = G.Fac.get(facOf(b)); const k = book(b);
    if (kind === 'ler' ? k.lidos >= Bi.maxOf(b) : k.copias >= Bi.maxCopias(b)) return 0;
    if (kind === 'ler') k.lidos++; else k.copias++;
    if (G.Urban) G.Urban.noteB(b, 'saber', 1); // (the life of the quarter: a scroll read or copied)
    if (!f || !f.tech) return 0;
    if (!f.tech.cur && G.Civ && G.Civ.nextTech) f.tech.cur = G.Civ.nextTech(f);
    if (!f.tech.cur) return 0;
    f.tech.pts = r2((f.tech.pts || 0) + pts); k.pts = r2(k.pts + pts); return pts;
  }
  Bi.learn = (b, pts, kind) => (G.inSim ? learn(b, pts, kind) : 0);
  // ---- the reader (the errand 'ler': st 0 on the way, 1 reading)
  Bi.visit = function (v, b, H) {
    H = H || G.Vg.H;
    if (!v || !b || v.captive || v.jail || v.age < 10 || (v.carry && v.carry.n > EPS) || A.isBody(v)) return null;
    if (b.type !== 'biblioteca' || !b.built || facOf(b) !== G.Fac.idOfV(v) || !libOpen(b) || readersFull(b)) return null;
    const f = G.Fac.get(facOf(b)); if (!f || !f.tech || !f.tech.known || !f.tech.known.escrita) return null; // (reading is the writing's)
    if (v.readDay === S_().day) return null; // (a scroll a day: the wish and the town's leisure alike — D-201)
    const dr = G.Vg.door(b); if (!G.W.reaches(v, dr[0], dr[1])) return null;
    return H.setTask(v, { type: 'ler', id: b.id, pri: Bi.PRI, st: 0 });
  };
  // ---- the wish to read (D-201)
  // Reading is a pause of one's day too, by each one's own wish (villagers.js, decide: 'ler', beside the baths) — of a
  // people that knows the writing. Who: the curious (the trait), the people of letters (the priests, the scribes), the nobles
  // and the merchants; the others do not read. Less who lives far from the library. When: in the library's hours, each one
  // from an hour of one's own in its morning, and only with the time to walk there and read a scroll before it shuts. How
  // often: a share of the days (Bi.wish), today being one of them or not by the day's own lot of each one (G.hash of the
  // person and the day: none of the world's chance is drawn, and the person has no new field), once a day (v.readDay, which
  // the reading itself writes). What stops it: the tables full — who is on the way counts —, too long a walk, hunger, a load
  // in the hands or the leg of an operation (D-094), the little ones to mind at home; never the god's body
  Bi.PRI = 0.35;     // (the errand's priority: below any work — a reading never cuts a task under way)
  Bi.IN = 1.5;       // (what the scroll is worth to one seated at it: above every other wish of the day)
  Bi.CURIOUS = 0.4;  // (the share of the days with a reading: of the curious,)
  Bi.LETTERS = 0.3;  // (of the people of letters — the priest, the scribe —)
  Bi.WELL = 0.25;    // (and of a noble's or a merchant's house; they add up)
  Bi.NEAR = 10;      // (home within this many tiles of the library: the whole wish; beyond, less with each tile — over Bi.SPAN
  Bi.SPAN = 40;      //  tiles more —, never under Bi.FLOOR of it)
  Bi.FLOOR = 0.25;
  Bi.REACH = 30;     // (a walk to the door longer than this: no reading)
  Bi.SCROLL = 36;    // (the seconds the longest scroll takes, sat down: runLeitor)
  Bi.SLACK = 0.06;   // (of the day: who is far from the library may set out this long before it is too late to — see Bi.pick)
  Bi.HOME = 0.5;     // (of two libraries, how much the way home weighs: D-157)
  Bi.HUNGRY = 55;    // (hungrier than this, the meal first: the way there and the scroll add a quarter of a day's hunger)
  Bi.SPENT = 25;     // (and more worn out than this, the bed)
  const LETTERS = { sacerdote: 1, escriba: 1 }, WELLOFF = { nobreza: 1, mercadores: 1 };
  const lit = b => { const f = G.Fac.get(facOf(b)); return !!(f && f.tech && f.tech.known && f.tech.known.escrita); };
  // the share of the days this person wants to read at this library — 0 to 1; 0 for who does not read
  Bi.wish = function (v, b) {
    let p = 0;
    if (v.traits && v.traits.includes('Curioso')) p += Bi.CURIOUS;
    if (LETTERS[v.role]) p += Bi.LETTERS;
    if (WELLOFF[v.grp]) p += Bi.WELL;
    if (!(p > 0)) return 0;
    const hm = v.home && S_().buildings.get(v.home); const bx = b.x + b.w / 2, by = b.y + b.h / 2;
    const far = hm ? G.dist(hm.x + hm.w / 2, hm.y + hm.h / 2, bx, by) : G.dist(v.x, v.y, bx, by);
    if (far > Bi.NEAR) p *= Math.max(Bi.FLOOR, 1 - (far - Bi.NEAR) / Bi.SPAN);
    return Math.min(1, p);
  };
  // (the day's lot of each one, 0 to 1: under the wish, today is a day to read — the same all day, another tomorrow)
  Bi.lot = v => G.hash(Math.imul(v.id | 0, 137) + Math.imul(S_().day | 0, 7907) + 9);
  // (the hour of one's own, from which the reading may be: in the library's morning — a walk across the town and a scroll
  // take a quarter of the day, and the library shuts at dusk. With its hours of today, 0,29 to 0,36)
  Bi.hourOf = function (v, b) { const h = Bi.horas(b); return h.abre + (h.fecha - h.abre) * (0.02 + 0.16 * G.hash(Math.imul(v.id | 0, 37) + 13)); };
  // (who is on the way to each library, counted once a step of the world when someone asks; the one just sent, added — and
  // who found no way there is not sent again for the rest of the day: the search that fails is the dearest one)
  let cIdx = null, cS = null, cT = -1, noWay = new Map();
  G.worldHooks.push(() => { cIdx = null; cS = null; cT = -1; noWay = new Map(); });
  const lost = v => { const t = noWay.get(v.id); return t !== undefined && S_().clock - t < G.DAY_LEN * 0.5 && S_().clock >= t; };
  // (kept for the step of the world it was counted in; asked from outside the step — a panel, a proof —, counted afresh and
  // not kept: the world is the same with or without anyone looking)
  function coming(b) {
    const S = S_(); if (G.inSim && cIdx && cS === S && cT === S.clock) return cIdx.get(b.id) || 0;
    const m = new Map(); for (const v of S.villagers.values()) { const t = v.task; if (t && t.type === 'ler' && t.st === 0) m.set(t.id, (m.get(t.id) || 0) + 1); }
    if (G.inSim) { cIdx = m; cS = S; cT = S.clock; }
    return m.get(b.id) || 0;
  }
  // (the tables one more could count on: the plan's places to read, less who reads and who is on the way; with no plan, the
  // count — read off the book of the day as it is: the book is the reading's to write)
  const tables = b => (planned(b) ? placesOf(b, 'ler') : Bi.CAP);
  Bi.tables = tables;
  const atTables = b => Object.keys((b.livros && b.livros.quem) || {}).length;
  const room = b => tables(b) - atTables(b) - coming(b);
  Bi.room = room;
  const noSeat = b => (planned(b) ? !In().freePlace(b, 'ler') : atTables(b) >= Bi.CAP);
  // the library this person would go to now, by the wish — or none: it only reads
  Bi.pick = function (v) {
    const S = S_();
    const fid = G.Fac.idOfV(v); const hm = v.home && S.buildings.get(v.home); let best = null, bd = 1e9, lot = -1;
    for (const b of E.byType(v.set, 'biblioteca')) {
      if (!b.built || facOf(b) !== fid || !libOpen(b) || !lit(b)) continue;
      const dr = G.Vg.door(b); const d0 = G.dist(v.x, v.y, dr[0], dr[1]); if (d0 >= Bi.REACH) continue;
      // (the walk and a scroll's worth of time before it shuts: who cannot have it does not set out — and who is far sets
      // out before the hour of one's own, with Bi.SLACK of the day to spare before it is too late)
      const last = Bi.horas(b).fecha - (d0 * Tt.WALK + Bi.SCROLL) / G.DAY_LEN;
      if (S.time > last || S.time < Math.min(Bi.hourOf(v, b), last - Bi.SLACK) - EPS) continue;
      if (lot < 0) lot = Bi.lot(v);
      if (lot >= Bi.wish(v, b)) continue;
      if (room(b) < 1 || noSeat(b)) continue;
      const d = d0 + (hm ? Bi.HOME * G.dist(hm.x, hm.y, b.x, b.y) : 0); if (d >= bd) continue;
      if (!G.W.reaches(v, dr[0], dr[1])) continue;
      best = b; bd = d;
    }
    return best;
  };
  // how much this grown one wants to read now (a choice of decide, among the others), or 0; one already on the way or at
  // a table stays for the scroll — the work, a chat, the way home do not take one from it; hunger and sleep do; the stoker
  // at his post does not go (G.Termas.onDuty)
  Bi.urge = function (v, cur) {
    if (cur && cur.type === 'ler') return cur.st >= 1 ? Bi.IN : 1; // (at the table, no other wish takes one from the scroll — as the bath's, D-203)
    const S = S_();
    if (cur && (cur.pri || 0) >= Bi.PRI) return 0; // (an errand under way that weighs as much: the scroll waits, and hides no other wish)
    if (v.readDay === S.day || v.age < 16 || v.captive || v.jail || v.aboard || v.ug || v.held || v.air || (v.carry && v.carry.n > EPS)) return 0;
    if (v.hunger > Bi.HUNGRY || v.energy < Bi.SPENT || A.isBody(v)) return 0;
    if (!E.byType(v.set, 'biblioteca').length) return 0;
    if (lost(v) || G.Vg.handsBusy(v) || (G.Termas && G.Termas.onDuty && G.Termas.onDuty(v)) || (G.Lar && (G.Lar.bedrest(v) || G.Lar.minder(v)))) return 0;
    return Bi.pick(v) ? 0.7 : 0;
  };
  Bi.go = function (v, H) {
    const b = Bi.pick(v); const t = b ? Bi.visit(v, b, H) : null;
    if (t && G.inSim && cIdx && cS === S_() && cT === S_().clock) cIdx.set(b.id, (cIdx.get(b.id) || 0) + 1);
    return t;
  };
  function runLeitor(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id);
    const out = () => { if (b && b.livros && b.livros.quem) delete b.livros.quem[v.id]; return H.end(v); };
    if (!b || !b.built || b.type !== 'biblioteca') return out();
    if (t.st === 0) {
      if (!libOpen(b)) return H.end(v);
      const r = walkB(v, t, b, dt, H); if (r < 0) { noWay.set(v.id, S.clock); return H.end(v); } if (r === 0) return;
      if (readersFull(b)) { G.Vg.emote(v, 'sad', 1); return H.end(v); }
      goIn(v, t, b, 'ler'); const k = book(b); k.quem[v.id] = { t: Math.round(S.clock * 10) / 10, dur: Math.round(G.rr(20, 34)) };
      t.st = 1; v.actT = 0; return;
    }
    const m = book(b).quem[v.id]; if (!m) return H.end(v);
    if (!libOpen(b)) return out();
    if (G.Vg.onWay(v)) { v.act = ''; v.actT = 0; m.t = Math.round(S.clock * 10) / 10; return; } // (the scroll opens at the table)
    v.act = AN_.ler.act; if (v.actT < m.dur) return;
    learn(b, Bi.READ, 'ler');
    if (v.readDay !== S.day) { v.readDay = S.day; A.note(v, 'memory', `Li um rolo ${n_(b)}.`); }
    return out();
  }
  // (who reads at a table of this library now: the errand of it, seated)
  const reading = (v, b) => !!(v && v.task && v.task.type === 'ler' && v.task.id === b.id && v.task.st >= 1);
  // once a second: whoever left the reading by another door — an elder's bed before the library shuts, the family at the
  // door, an errand that weighs more — is no longer at its tables. The book kept them for ever: a library with no plan full
  // of nobody, and the load sat them down to read again, out of their beds (L-435). Every library with a book, standing or
  // under works: a library growing into the grand one is a work (not built), out of the town's list of buildings by type, and
  // the two who read in the library of Mênfis of the metrópole of the generation 21 when its works began — sent to the mine
  // and to the watch at that instant — stayed in its book for the whole day of the works (L-797)
  A.hooks.tick.push(function () {
    const S = S_();
    for (const b of S.buildings.values()) {
      if (b.type !== 'biblioteca') continue; const q = b.livros && b.livros.quem; if (!q) continue;
      for (const id of Object.keys(q)) if (!reading(S.villagers.get(+id), b)) delete q[id];
    }
  });
  // ---- the copyist (the errand 'copiar' at the scribe's desk, 'escrever')
  Bi.task = function (v, b, f, H) {
    if (!libOpen(b) || book(b).copias >= Bi.maxCopias(b)) return null;
    return H.setTask(v, { type: 'copiar', id: b.id, pri: 1, st: 0, dur: Math.round(G.rr(24, 36)) });
  };
  function runCopista(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id);
    if (!b || !b.built || b.type !== 'biblioteca' || !libOpen(b)) return H.end(v);
    if (t.st === 0) { const r = walkB(v, t, b, dt, H); if (r < 0) return H.end(v); if (r > 0) { goIn(v, t, b, 'escrever'); t.st = 1; v.actT = 0; } return; }
    if (G.Vg.onWay(v)) { v.act = ''; v.actT = 0; return; }
    v.act = AN_.copiar.act; if (v.actT < t.dur) return;
    learn(b, Bi.COPY, 'copiar'); void S;
    return H.end(v);
  }

  // ============================== the plaza ==============================
  const Pr = G.Praca = {};
  Pr.RADIUS = 6; // (who hears: within this of the plaza's middle)
  A.addAnim('falar', { act: 'talk', dur: 8, contact: 7.2, hands: 2 });
  // the ones at the plaza now — standing there in the city's life, talking, passing by
  Pr.ouvintes = function (b, but) {
    const S = S_(); const [cx, cy] = G.Village.center(b); const out = [];
    for (const v of S.villagers.values()) if (v !== but && v.set === b.set && !v.captive && !v.sleeping && !v.inside && v.age >= 6 && G.dist(v.x, v.y, cx, cy) <= Pr.RADIUS) out.push(v);
    return out;
  };

  // ------------------------------ the plaza at the end of the afternoon (D-225) ------------------------------
  // The plaza of one's streets is where the day ends for a part of the town: one stops there to talk on the way home — a
  // choice of the person, nobody is sent to fill it. Who: every grown one with a home now and then; more the old, the
  // young and the sociable; the trader where there is a market — at its door while it sells, at the plaza beside it after.
  // Less who lives far from it. When: the end of the afternoon — the world's people are up before the light and worn out
  // before dark: the evening is short. Each one from an hour of one's own, a little before the working day ends (the old
  // from the middle of the afternoon): decide's own 'praca', worth more than a plain day's work and less than a hard
  // worker's — on a day of the plaza the working day ends there: the axe, the hoe, the net, the trowel and the drill are put down
  // (Pr.CUT; never a load, an operation, a post, the stone of the works) —; and, the working day over, on the way home
  // (decide's 'home': the supper and the garden first, then the plaza, then the family at the door) — until dark, and no
  // longer than one's legs hold (Pr.TIRED). Not in the rain, under a winter the god sends, with the war at the gates, in a panic or
  // during a feast of the town (Pr.fair). How often: the wish is a share of the days (Pr.wish),
  // and whether today is one of them is the day's own lot of each one (G.hash of the person and the day: none of the
  // world's chance is drawn, the person has no new field). What stops it: hunger, weariness, an illness, a load or the leg
  // of an operation (D-094), the little ones to mind, a baby in one's arms, the furnace to feed, the plaza full, too long a
  // walk; never the god's body. What one does there: stands and talks (the task 'praca', this file's alone), at a place
  // of one's own off the fountain, facing whoever is nearest. It holds as the evening at home does (Pr.PRI): the tavern's
  // cup and the theatre, chosen before it, lose nobody to it, and one at the plaza is not taken to them
  Pr.PRI = 0.45;     // (the errand's priority: the evening at home's — below any work, above a stroll)
  Pr.CUT = 1.01;     // (the choice's own weight before the working day ends: a plain task of the day — 1 — is put down for it)
  Pr.OPEN = 0.5;     // (the hour from which the old may be there,)
  Pr.WORK = 0.53;    // (and the others: each from an hour of one's own in the 0,07 of the day after it — the working day ends at 0,6;)
  Pr.EVE = 0.6;      // (from then on the plaza is on the way home — and, for a little longer, for whom the working day's
  Pr.LATE = 0.62;    //  end found in the middle of a plain task: the task holds itself against the way home, not against the plaza)
  Pr.SHUT = 0.73;    // (and the dark sends everyone home)
  Pr.EARLY = 0.6;    // (what the plaza is worth before the working day ends: above a plain day's work — 0,55 —, below a hard worker's;)
  Pr.OVER = 0.96;    // (and to one still at a plain task after it: above the way home — a task under way is never left for home, nor for the tavern)
  Pr.BASE = 0.6;    // (the share of the evenings with the plaza on the way home, of anyone …)
  Pr.OLD = 0.25;     // (… added for the old — 62 and over —,)
  Pr.YOUNG = 0.2;    // (for the young — under 26 —,)
  Pr.SOCIAL = 0.15;  // (for the sociable,)
  Pr.TRADER = 0.3;   // (and for a trader where the market is: at its door, or at a plaza within Pr.NEAR of it)
  Pr.NEAR = 8;       // (home within this many tiles: the whole wish; beyond, less with each tile — over Pr.SPAN tiles
  Pr.SPAN = 30;      //  more —, never under Pr.FLOOR of it)
  Pr.FLOOR = 0.2;
  Pr.REACH = 30;     // (a walk there longer than this: not today — the tavern's own reach)
  Pr.WALK = 1.5;     // (the seconds a tile takes, the streets going round: the baths' own measure)
  Pr.STAY = 6;       // (the seconds there that make it worth the walk)
  Pr.HERE = 0.5;     // (of two plazas, how much the walk from here weighs beside the way home: the plaza of one's streets, D-157)
  Pr.HUNGRY = 65;    // (hungrier than this, the meal first)
  Pr.SPENT = 23;     // (more worn out than this, one does not set out: the bed calls at 22;)
  Pr.TIRED = 15;     // (and worn out to this, home — the family at the door stays up as long)
  Pr.PER = 3;        // (who a plaza holds, for each tile of it: twelve on the plaza of two by two — 5 m² each)
  Pr.DOOR = 6;       // (and who stands talking at a market's door)
  const TRADERS = { mercador: 1, feirante: 1 };
  // (the day's work one puts down for the plaza: no load in it, no operation, no post, no stone a great work waits for —
  // and of the works, never the great one of the town, which has the turn: D-174)
  const PLAIN = { chop: 1, farm: 1, gather: 1, shell: 1, fish: 1, estate: 1, pave: 1, drill: 1, build: 1 };
  const plain = (v, t) => !!PLAIN[t.type] && t.kind === 'work' && t.pri <= 1 && !(t.type === 'build' && t.id === (S_().settlements.get(v.set) || {}).gw);
  const isTrader = v => !!TRADERS[v.role] || v.grp === 'mercadores';
  // (the house one lives in: standing, or under the works of its upgrade — the family lives there all the same, V.livable, L-371:
  // with the house standing only, who lived in a sobrado rising had no plaza on the way home, nor the children one to play at —
  // 46 of the 752 of the metrópole of the generation 21, L-790)
  const homeOf = v => { const h = v.home ? S_().buildings.get(v.home) : null; return G.Village.livable(h) ? h : null; };
  const midOf = b => [b.x + b.w / 2, b.y + b.h / 2];
  // (a market sells in the stalls' hours — with stalls of its own, while one of the town is open and manned)
  const sells = b => !!(G.Biz && G.Biz.hours()) && (!G.Biz.hasStalls(b) || G.Biz.selling(b.set));
  // the weather and the peace of a plaza: no rain, no winter of the god's over it, no war at
  // the gates of its town, no feast of the town under way (the feast has its own gathering), no panic about it
  Pr.fair = function (b) {
    const S = S_(); const w = S.weather || {}; if (w.rain > 0.3 || w.storm > 0) return false;
    // (the weather, not the land: who lives in the cold is dressed for it — G.Atmos.dress — and stops at the plaza as the others
    // do. The cold of the place itself shut the plaza of Hedeby, of every ready world, for good — and Mileto's —: D-245. What
    // empties it is what comes and goes: the rain, the storm, the winter the god sends)
    const [cx, cy] = midOf(b);
    for (const q of S.winters || []) if (q.t > 2 && G.dist(cx, cy, q.x, q.y) <= q.r) return false;
    for (const p of S.panic || []) if (G.dist(cx, cy, p.x, p.y) <= p.r + 2) return false;
    if (G.War && G.War.threat && G.War.threat(b.set)) return false;
    if (G.Fest && G.Fest.active && G.Fest.active(b.set)) return false;
    return true;
  };
  // (asked by everyone standing there, every step: kept for the second of the world it was asked in, in its step only)
  let fIdx = new Map(), fS = null, fT = -1;
  const fairNow = b => { const S = S_(); if (!G.inSim) return Pr.fair(b); const sec = Math.floor(S.clock); if (fS !== S || fT !== sec) { fIdx = new Map(); fS = S; fT = sec; } let r = fIdx.get(b.id); if (r === undefined) fIdx.set(b.id, r = Pr.fair(b)); return r; };
  // the share of the evenings this person stops at this plaza (or at this market's door), as things are — 0 to 1
  const own = v => Pr.BASE + (v.age >= 62 ? Pr.OLD : v.age < 26 ? Pr.YOUNG : 0) + ((v.traits || []).includes('Sociável') ? Pr.SOCIAL : 0);
  Pr.wish = function (v, b, far) {
    let p = own(v);
    if (isTrader(v) && (b.type === 'mercado' || E.byType(b.set, 'mercado').some(m => G.dist(m.x, m.y, b.x, b.y) <= Pr.NEAR))) p += Pr.TRADER;
    if (far === undefined) { const hm = homeOf(v); far = hm ? G.dist(...midOf(hm), ...midOf(b)) : 0; }
    if (far > Pr.NEAR) p *= Math.max(Pr.FLOOR, 1 - (far - Pr.NEAR) / Pr.SPAN);
    return Math.min(1, p);
  };
  // (the day's lot of each one, 0 to 1: under the wish, today the plaza is on the way home — the same all day)
  Pr.lot = v => G.hash(Math.imul(v.id | 0, 151) + Math.imul(S_().day | 0, 7901) + 23);
  // (the hour of one's own from which one may be there: the old in the afternoon, the others as the working day ends)
  Pr.hourOf = v => { const q = G.hash(Math.imul(v.id | 0, 41) + 17); return v.age >= 62 ? Pr.OPEN + 0.06 * q : Pr.WORK + (Pr.EVE - Pr.WORK) * q; };
  // (who is at each plaza or on the way, counted once a step of the world when someone asks; the one just sent, added — and
  // who found no way there is not sent again for the rest of the day)
  let pIdx = null, pS = null, pT = -1, pNoWay = new Map();
  G.worldHooks.push(() => { pIdx = null; pS = null; pT = -1; pNoWay = new Map(); fIdx = new Map(); fS = null; fT = -1; });
  const pLost = v => { const t = pNoWay.get(v.id); return t !== undefined && S_().clock - t < G.DAY_LEN * 0.5 && S_().clock >= t; };
  function atPlaza(b) {
    const S = S_(); if (G.inSim && pIdx && pS === S && pT === S.clock) return pIdx.get(b.id) || 0;
    const m = new Map(); for (const v of S.villagers.values()) { const t = v.task; if (t && t.type === 'praca') m.set(t.id, (m.get(t.id) || 0) + 1); }
    if (G.inSim) { pIdx = m; pS = S; pT = S.clock; }
    return m.get(b.id) || 0;
  }
  Pr.holds = b => (b.type === 'praca' ? Math.round(Pr.PER * b.w * b.h) : Pr.DOOR);
  Pr.room = b => Pr.holds(b) - atPlaza(b);
  // (the person's own: grown, at liberty, awake, well, hands free, fed and rested enough — the cheap ones first)
  const able = v => !(v.age < 16 || v.captive || v.jail || v.aboard || v.ug || v.held || v.air || v.sleeping || v.sick > 0 || v.fear > 60 || (v.carry && v.carry.n > EPS) || v.hunger > Pr.HUNGRY || v.energy < Pr.SPENT || A.isBody(v));
  const tied = v => pLost(v) || G.Vg.handsBusy(v) || !!G.Vg.holdsBaby(v) || !!(G.Termas && G.Termas.onDuty && G.Termas.onDuty(v)) || !!(G.Lar && (G.Lar.bedrest(v) || G.Lar.minder(v) || G.Lar.grief(v)));
  // the plaza (or the market's door, while it sells) this person would stop at now, by the wish — or none: it only reads
  Pr.pick = function (v) {
    const S = S_(); if (S.time < Pr.OPEN || S.time >= Pr.SHUT || !able(v)) return null;
    const hm = homeOf(v); if (!hm) return null;
    const lot = Pr.lot(v); if (lot >= own(v) + (isTrader(v) ? Pr.TRADER : 0)) return null; // (no wish of this one reaches it today)
    const fid = G.Fac.idOfV(v); const [hx, hy] = midOf(hm); let best = null, bd = 1e9;
    for (const type of ['praca', 'mercado']) for (const b of E.byType(v.set, type)) {
      if (!b.built || facOf(b) !== fid || (type === 'mercado' && !sells(b))) continue;
      const [cx, cy] = midOf(b); const d0 = G.dist(v.x, v.y, cx, cy); if (d0 >= Pr.REACH) continue;
      const far = G.dist(hx, hy, cx, cy);
      // (the walk there and a while of talk before dark: who cannot have it goes home)
      if (S.time + (d0 * Pr.WALK + Pr.STAY) / G.DAY_LEN > Pr.SHUT) continue;
      if (lot >= Pr.wish(v, b, far)) continue;
      const d = far + Pr.HERE * d0; if (d >= bd) continue;
      // (the plaza full — one already there keeps the place —, or no place to be now)
      if ((Pr.room(b) < 1 && !(v.task && v.task.type === 'praca' && v.task.id === b.id)) || !fairNow(b)) continue;
      if (!G.W.reaches(v, ...Pr.spot(v, b))) continue;
      best = b; bd = d;
    }
    return best && !tied(v) ? best : null;
  };
  // where this person stands there today: about the plaza's middle, off the fountain — or about the market's door —, by
  // the person and the day (no chance drawn)
  Pr.spot = function (v, b) {
    const k = Math.imul(v.id | 0, 53) + Math.imul(S_().day | 0, 389); const a = G.hash(k + 1) * Math.PI * 2, q = G.hash(k + 2);
    if (b.type === 'praca') { const [cx, cy] = midOf(b); const r = 0.55 + 0.4 * q; return [G.clamp(cx + Math.cos(a) * r, b.x + 0.2, b.x + b.w - 0.2), G.clamp(cy + Math.sin(a) * r, b.y + 0.2, b.y + b.h - 0.2)]; }
    const d = G.Vg.door(b);
    for (const s of [1, -1]) { const x = d[0] + s * Math.cos(a) * (0.3 + 0.5 * q), y = d[1] + s * Math.sin(a) * (0.3 + 0.5 * q); if (G.W.walkableXY(x, y) && !S_().occ[G.W.idx(x, y)]) return [x, y]; }
    return [d[0], d[1]];
  };
  // how much this grown one wants the plaza now (a choice of decide, among the others), or 0: before the working day
  // ends, from one's hour; and for a little after it, only to one still in the middle of a plain task — from then on one
  // stops there on the way home (decide's 'home': Pr.go), the tavern and the theatre chosen before it as ever
  Pr.urge = function (v, cur) {
    const S = S_(); if (S.time >= Pr.LATE || S.time < Pr.hourOf(v)) return 0;
    const over = S.time >= Pr.EVE; // (the working day over)
    if (cur && cur.type === 'praca') return over ? 0 : Pr.EARLY; // (there, or on the way: one stays — the errand holds itself)
    // (an errand under way that weighs as much: the plaza waits — but a plain task of the day's work, which is put down)
    if (cur ? (cur.pri || 0) >= Pr.PRI && !plain(v, cur) : over) return 0;
    if (over && !(cur && plain(v, cur))) return 0;
    return Pr.pick(v) ? (over ? Pr.OVER : Pr.EARLY) : 0;
  };
  Pr.go = function (v, H) {
    const S = S_(); const b = Pr.pick(v); if (!b) return null;
    const [x, y] = Pr.spot(v, b);
    const t = H.setTask(v, { type: 'praca', id: b.id, pri: Pr.PRI, st: 0, x: r2(x), y: r2(y) });
    if (!t || v.task !== t) return null;
    if (G.inSim && pIdx && pS === S && pT === S.clock) pIdx.set(b.id, (pIdx.get(b.id) || 0) + 1);
    return t;
  };
  // the task: to one's place there, and the talk — until it is time to go home, or the plaza is no place to be (the rain
  // that starts, the war at the gates, a feast, a panic; the plaza pulled down; the market shut)
  function runPraca(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id);
    if (!b || !b.built || (b.type !== 'praca' && b.type !== 'mercado') || S.time >= Pr.SHUT || S.time < Pr.OPEN || v.energy < Pr.TIRED || !fairNow(b) || (b.type === 'mercado' && !sells(b))) return H.end(v);
    if (t.st === 0) { if (!H.goto(v, t.x, t.y, false)) { pNoWay.set(v.id, S.clock); return H.end(v); } t.st = 1; return; }
    if (t.st === 1) { if (H.move(v, dt, 0.85)) { t.st = 2; v.actT = 0; t.look = 0; } else if (t.age > 45) H.end(v); return; }
    v.act = 'talk';
    // (now and then: facing whoever stands nearest — alone, the plaza's middle —, and a word seen, by the person and the
    // second: no chance drawn)
    if (S.clock >= t.look) {
      t.look = S.clock + 3; let o = null, od = 2.5 * 2.5;
      for (const w of S.villagers.values()) { if (w === v || w.inside || w.sleeping || w.set !== v.set) continue; const d = G.dist2(v.x, v.y, w.x, w.y); if (d < od && d > 0.01) { od = d; o = w; } }
      const [cx, cy] = midOf(b); G.faceTo(v, (o ? o.x : cx) - v.x, (o ? o.y : cy) - v.y);
      const h = G.hash(Math.imul(v.id | 0, 29) + Math.floor(S.clock)); if (o && h < 0.5) G.Vg.emote(v, h < 0.35 ? 'chat' : 'happy', 1.4);
    }
  }
  // the children's afternoon (D-226): on the days their lot says, the children of the streets about a plaza — seven and
  // over: the little ones stay with whoever minds them — play at it and not about their door, from the middle of the
  // afternoon until dark, in fair weather. The game is the children's own (villagers.js, 'play'): this only says where —
  // the plaza's middle, or null
  Pr.KIDS = 0.6;     // (the share of the afternoons a child of the plaza's streets plays at it)
  Pr.playAt = function (v) {
    const S = S_(); if (v.age < 7 || v.age >= 16 || S.time < Pr.OPEN || S.time >= Pr.SHUT) return null;
    if (G.hash(Math.imul(v.id | 0, 157) + Math.imul(S.day | 0, 7879) + 31) >= Pr.KIDS) return null;
    const hm = homeOf(v); if (!hm) return null; const fid = G.Fac.idOfV(v); const [hx, hy] = midOf(hm); let best = null, bd = Pr.NEAR;
    for (const b of E.byType(v.set, 'praca')) { if (!b.built || facOf(b) !== fid) continue; const [cx, cy] = midOf(b); const d = G.dist(hx, hy, cx, cy); if (d < bd && fairNow(b)) { best = b; bd = d; } }
    return best ? midOf(best) : null;
  };
  Pr.taskText = function (v, t) {
    const b = S_().buildings.get(t.id); const mk = !!b && b.type === 'mercado';
    if (t.st < 2) return mk ? 'Indo ao mercado, para a conversa do fim do dia' : 'Indo à praça, para a conversa do fim do dia';
    return mk ? `De conversa à porta ${de(b)}` : `De conversa ${b ? n_(b) : 'na praça'}`;
  };

  // ============================== the definitions, and the god's body ==============================
  A.def('espetaculo', {
    name: 'Espetáculo', conserve: false, many: false,
    purpose: 'O espetáculo do dia de um teatro: as portas abrem, os atores sobem ao palco, o público paga a entrada (num povo de moeda), senta, assiste e aplaude; os atores recebem do tesouro.',
    needs: 'um teatro com os seus atores',
    // (the actor on the stage — making ready behind the closed doors too, the doors open or the play on — is in the leg of the
    // show: a call from outside below 3 does not take him from it — a secret meeting, a funeral, the cave —, D-094, L-426,
    // L-503; and on his way to the stage, by the hook below. His own needs are his: behind the closed doors a meal of 1,2 may
    // still take him, and he is called again)
    leg(op, v) { const d = op.data; const m = d && d.atores && d.atores[v.id]; return m && !m.body && d.fase !== 'fim' ? 'palco' : null; },
    title(op) { const S = S_(); const b = S.buildings.get(op.at); const d = op.data; return `O espetáculo ${b ? de(b) : 'do teatro'}: ${d.fase === 'preparo' ? 'os atores se preparam' : d.fase === 'portas' ? 'as portas abertas' : d.fase === 'peca' ? 'a peça em cena' : 'os aplausos'}, ${Object.keys(d.plateia).length} na plateia`; },
    avail(c, v, set) {
      for (const b of showsOf(set.id)) { const op = Tt.dia(b); if (!op) continue; const ok = aberto(b, op); return { ok, why: ok ? '' : shut(op), txt: `Há espetáculo ${n_(b)} de ${set.name} hoje`, known: G.dist(v.x, v.y, b.x, b.y) < 30 }; }
      return null;
    },
    tick,
    text(v, t, op) {
      const S = S_(); const b = S.buildings.get(t.id);
      if (t.type === 'teatro') { const jg = arena(b); if (t.st === 0) return t.at ? (jg ? 'Esperando as portas dos jogos abrirem' : 'Esperando as portas do teatro abrirem') : jg ? 'Indo aos jogos' : 'Indo ao teatro'; return op.data.fase === 'peca' ? (jg ? `Assistindo aos jogos ${n_(b)}` : `Assistindo à peça ${n_(b)}`) : op.data.fase === 'fim' ? 'Aplaudindo' : jg ? 'Esperando os jogos começarem' : 'Esperando a peça começar'; }
      if (t.type === 'atuar') { if (t.st === 0) return 'Indo para o palco'; return op.data.fase === 'peca' ? (b && stageUse(b) === 'lutar' ? 'Lutando na arena, de mentira, para o público' : 'Atuando no palco') : 'No palco, esperando a hora'; }
      return null;
    },
    offers(v, x, y, r) {
      const S = S_(); const out = [];
      for (const b of S.buildings.values()) {
        if (!isShow(b)) continue;
        const at = G.Vg.door(b); if (v.inside !== b.id && G.dist(x, y, at[0], at[1]) > r + 2) continue;
        if (facOf(b) !== G.Fac.idOfV(v)) continue;
        const op = Tt.dia(b); if (!op) continue; const d = op.data;
        if (d.plateia[v.id] || d.atores[v.id]) { out.push({ id: 'espetaculo.sair:' + op.id, act: 'sair', op: op.id, label: d.atores[v.id] ? 'Descer do palco' : 'Sair do teatro', at, anim: 'apontar', hands: 0 }); continue; }
        if (v.job === b.id && v.role === 'ator' && d.fase !== 'fim') out.push({ id: 'espetaculo.atuar:' + op.id, act: 'atuar', op: op.id, label: d.fase === 'peca' ? 'Voltar ao palco' : 'Subir ao palco', at, anim: 'atuar', hands: 2, use: stageUse(b) });
        else if (!(v.carry && v.carry.n > EPS)) out.push({ id: 'espetaculo.assistir:' + op.id, act: 'assistir', op: op.id, label: `Assistir ao espetáculo${coin(b) ? ` (${money(b, Tt.FEE)})` : ''}`, at, anim: 'assistir', hands: 0, use: seatUse(b), ok: aberto(b, op) && !full(b, op) && (!coin(b) || E.purse(v) + EPS >= Tt.FEE), why: !aberto(b, op) ? G.cap(shut(op)) + '.' : full(b, op) ? 'O teatro está cheio.' : 'Falta dinheiro para a entrada.' });
      }
      return out;
    },
    acts: {
      assistir: {
        deed: 'espetaculo',
        can(v, o) { const op = A.get(o.op); if (!op || !live(op)) return { ok: false, why: 'Não há espetáculo.' }; const b = S_().buildings.get(op.at); if (!b || !aberto(b, op)) return { ok: false, why: G.cap(shut(op)) + '.' }; if (op.data.plateia[v.id]) return { ok: false, why: 'Você já está na plateia.' }; if (full(b, op)) return { ok: false, why: 'O teatro está cheio.' }; if (coin(b) && E.purse(v) + EPS < Tt.FEE) return { ok: false, why: 'Falta dinheiro para a entrada.' }; return { ok: true }; },
        run(v, o) { const S = S_(); const op = A.get(o.op); const b = S.buildings.get(op.at); const p = payEntry(v, op, b); if (!p.ok) return { ok: false, why: p.why || 'Não deu para pagar.' }; op.data.entradas++; if (G.Urban) G.Urban.noteB(b, 'noite', 1); op.data.plateia[v.id] = { t: Math.round(S.clock * 10) / 10, st: op.data.fase === 'peca' ? 2 : 1, paid: p.n, body: 1 }; return { ok: true, msg: `Você ${p.n ? `paga ${money(b, p.n)} e ` : ''}senta nas fileiras${op.data.fase === 'peca' ? ': a peça já começou' : ': a peça começa logo'}.` }; },
      },
      atuar: {
        deed: 'trabalho',
        can(v, o) { const op = A.get(o.op); if (!op || !live(op) || op.data.fase === 'fim') return { ok: false, why: 'Não há peça agora.' }; if (v.job !== op.at || v.role !== 'ator') return { ok: false, why: 'Só os atores daqui sobem ao palco.' }; return { ok: true }; },
        run(v, o) { const S = S_(); const op = A.get(o.op); op.data.atores[v.id] = { t: Math.round(S.clock * 10) / 10, body: 1 }; A.join(op, v, 'ator'); return { ok: true, msg: op.data.fase === 'peca' ? 'Você volta à cena.' : 'Você sobe ao palco: quando der a hora, a peça começa.' }; },
      },
      sair: {
        can(v, o) { const op = A.get(o.op); return op && live(op) && (op.data.plateia[v.id] || op.data.atores[v.id]) ? { ok: true } : { ok: false, why: 'Você não está no teatro.' }; },
        run(v, o) { const op = A.get(o.op); delete op.data.plateia[v.id]; delete op.data.atores[v.id]; return { ok: true, msg: 'Você sai do teatro.' }; },
      },
    },
  });
  A.def('leitura', {
    name: 'Leitura', conserve: false, many: true,
    purpose: 'Ler um rolo na biblioteca (a pesquisa do povo avança um pouco) e, sendo o copista, copiar rolos na mesa do escriba; e, na praça, falar ao povo de cima da pedra.',
    needs: 'uma biblioteca de um povo que conhece a escrita; para falar, a praça da cidade',
    offers(v, x, y, r) {
      const S = S_(); const out = []; const f = G.Fac.ofV(v); if (!f || v.captive || v.age < 10) return out;
      const free = !(v.carry && v.carry.n > EPS);
      for (const b of S.buildings.values()) {
        if (!b.built || facOf(b) !== f.id || (b.type !== 'biblioteca' && b.type !== 'praca')) continue;
        const at = G.Vg.door(b); if (v.inside !== b.id && G.dist(x, y, at[0], at[1]) > r + 2) continue;
        if (b.type === 'biblioteca' && free) {
          const lit = !!(f.tech && f.tech.known && f.tech.known.escrita);
          out.push({ id: 'leitura.ler:' + b.id, act: 'ler', b: b.id, label: 'Ler um rolo', at, anim: 'ler', hands: 1, use: 'ler', ok: lit && libOpen(b), why: !lit ? 'O povo ainda não conhece a escrita.' : 'A biblioteca está fechada a esta hora.' });
          if (v.job === b.id && v.role === 'copista') out.push({ id: 'leitura.copiar:' + b.id, act: 'copiar', b: b.id, label: 'Copiar um rolo', at, anim: 'copiar', hands: 1, use: 'escrever', ok: libOpen(b), why: 'A biblioteca está fechada a esta hora.' });
        }
        if (b.type === 'praca' && v.age >= 16) out.push({ id: 'leitura.falar:' + b.id, act: 'falar', b: b.id, label: 'Falar ao povo', at, anim: 'falar', hands: 2, use: 'falar', ok: v.speakDay !== S.day, why: 'Você já falou ao povo hoje.' });
      }
      return out;
    },
    acts: {
      ler: {
        deed: 'leitura',
        can(v, o) { const b = S_().buildings.get(o.b); const f = G.Fac.ofV(v); if (!b || b.type !== 'biblioteca' || !libOpen(b)) return { ok: false, why: 'A biblioteca está fechada.' }; return f && f.tech && f.tech.known && f.tech.known.escrita ? { ok: true } : { ok: false, why: 'O povo ainda não conhece a escrita.' }; },
        run(v, o) { const S = S_(); const b = S.buildings.get(o.b); const n = learn(b, Bi.READ, 'ler'); if (v.readDay !== S.day) { v.readDay = S.day; A.note(v, 'memory', `Li um rolo ${n_(b)}.`); } return { ok: true, msg: n ? 'Você lê um rolo inteiro. O que se sabe na cidade vai um pouco mais longe.' : 'Você lê um rolo. Hoje a biblioteca já ensinou o que tinha para ensinar.' }; },
      },
      copiar: {
        deed: 'trabalho',
        can(v, o) { const b = S_().buildings.get(o.b); if (!b || v.job !== b.id || v.role !== 'copista') return { ok: false, why: 'Só o copista daqui copia os rolos.' }; return libOpen(b) ? { ok: true } : { ok: false, why: 'A biblioteca está fechada.' }; },
        run(v, o) { const b = S_().buildings.get(o.b); const n = learn(b, Bi.COPY, 'copiar'); return { ok: true, msg: n ? 'Você copia um rolo, letra por letra. Mais um que não se perde.' : 'Você copia um rolo; os de hoje já estão contados.' }; },
      },
      falar: {
        deed: 'fala',
        can(v, o) { const b = S_().buildings.get(o.b); if (!b || b.type !== 'praca') return { ok: false, why: 'Não há praça aqui.' }; return v.speakDay !== S_().day ? { ok: true } : { ok: false, why: 'Você já falou ao povo hoje.' }; },
        run(v, o) {
          const S = S_(); const b = S.buildings.get(o.b); const set = S.settlements.get(b.set); const who = Pr.ouvintes(b, v);
          v.speakDay = S.day;
          for (const q of who) G.Vg.emote(q, 'chat', 2);
          if (set && who.length) set.loyalty = Math.min(100, (set.loyalty ?? 60) + Math.min(3, 0.3 * who.length));
          A.note(v, 'memory', who.length ? `Falei ao povo na praça de ${set ? set.name : ''}: ${who.length} ouviram.` : 'Falei na praça vazia.');
          return { ok: true, n: who.length, msg: who.length ? `${who.length} ${who.length > 1 ? 'pessoas param' : 'pessoa para'} para ouvir. A cidade gosta de ser ouvida.` : 'Ninguém na praça para ouvir.' };
        },
      },
    },
  });
  // (whoever dies or is taken leaves the rows, the stage, the reading table)
  A.hooks.gone.push(function (v) {
    for (const op of A.all()) if (op.def === 'espetaculo' && live(op)) { delete op.data.plateia[v.id]; delete op.data.atores[v.id]; }
    for (const b of S_().buildings.values()) if (b.livros && b.livros.quem && b.livros.quem[v.id]) delete b.livros.quem[v.id];
  });

  // ============================== the task machines, the trades' jobs, the words of this file ==============================
  const oldRun = E.run;
  E.run = function (v, t, dt, H) {
    if (t.type === 'teatro') { runPlateia(v, t, dt, H); return true; }
    if (t.type === 'atuar') { runAtor(v, t, dt, H); return true; }
    if (t.type === 'ler') { runLeitor(v, t, dt, H); return true; }
    if (t.type === 'copiar') { runCopista(v, t, dt, H); return true; }
    if (t.type === 'praca') { runPraca(v, t, dt, H); return true; }
    return oldRun(v, t, dt, H);
  };
  const oldJob = E.jobTask;
  E.jobTask = function (v, H) {
    const S = S_();
    if (v.role === 'ator') { const b = v.job && S.buildings.get(v.job); const f = G.Fac.ofV(v); if (!isShow(b) || !f) return null; return Tt.task(v, b, f, H); }
    if (v.role === 'copista') { const b = v.job && S.buildings.get(v.job); const f = G.Fac.ofV(v); if (!b || !b.built || b.type !== 'biblioteca' || !f) return null; return Bi.task(v, b, f, H); }
    return oldJob(v, H);
  };
  // (the trades of these buildings: two actors for each theatre, a copyist for each library — three for a grand one, D-192 —,
  // under the ceiling, D-090)
  const oldDemand = E.demand;
  E.demand = function (set, fac, Ad) {
    const out = oldDemand(set, fac, Ad);
    if (Ad >= 12) { let n = 2 * E.byType(set.id, 'teatro').length; for (const b of E.byType(set.id, 'maravilha')) if (arena(b)) n += fighters(b); if (n) out.ator = (out.ator || 0) + n; }
    if (Ad >= 10 && fac.tech && fac.tech.known && fac.tech.known.escrita) { let n = 0; for (const b of E.byType(set.id, 'biblioteca')) n += Bi.copistas(b); if (n) out.copista = (out.copista || 0) + n; }
    return out;
  };
  const oldText = E.taskText;
  E.taskText = function (v, t) {
    if (t.type === 'ler') return t.st < 1 ? 'Indo à biblioteca' : 'Lendo um rolo na biblioteca';
    if (t.type === 'copiar') return t.st < 1 ? 'Indo à biblioteca' : 'Copiando um rolo na biblioteca';
    if (t.type === 'praca') return Pr.taskText(v, t);
    return oldText(v, t);
  };
  // the panels: the show of the day; the library's day
  const oldHTML = E.buildingHTML;
  E.buildingHTML = function (b, plink, esc) {
    let h = oldHTML(b, plink, esc);
    const hh = x => `${Math.floor(x * 24)}h`;
    if (isShow(b)) {
      const hr = Tt.horas(b); const op = Tt.dia(b); const n = actorsOf(b).length;
      if (op && live(op)) { const d = op.data; h += `<div class="doing">${d.fase === 'preparo' ? `Os atores se preparam: as portas abrem às ${hh(hr.abre)}` : d.fase === 'portas' ? `Portas abertas: a peça começa às ${hh(hr.peca)}` : d.fase === 'peca' ? 'A peça em cena' : 'Os aplausos'} · ${Object.keys(d.plateia).length} na plateia · ${Object.keys(d.atores).length} no palco${coin(b) ? ` · ${esc(money(b, d.receita))} de entradas` : ''}</div>`; }
      else h += `<div class="doing">${n ? `Espetáculo às ${hh(hr.peca)}` : 'Sem atores: sem espetáculo'}.</div>`;
    }
    if (b.type === 'biblioteca' && b.built) {
      const k = b.livros && b.livros.day === S_().day ? b.livros : null;
      h += `<div class="doing">${libOpen(b) ? 'Aberta' : 'Fechada'} — hoje ${k ? k.lidos : 0} leituras e ${k ? k.copias : 0} cópias${k && k.pts ? ` (a pesquisa do povo +${k.pts})` : ''}.</div>`;
    }
    return h;
  };
  A.hooks.canon.push(['espetaculo', () => A.all().filter(op => op.def === 'espetaculo' && live(op)).map(op => [op.id, op.at, op.data.day, op.data.fase, op.data.entradas, r2(op.data.receita), Object.keys(op.data.plateia).sort().join(','), Object.keys(op.data.atores).sort().join(',')])]);

  // ============================== the save ==============================
  // (the errands are not saved: the audience and the actors of a show under way are put back where they were, the readers at
  // their tables — and the show and the reading go on; L-190's rule. Only who was there at the save: the rows, the stage and
  // the library's book keep for a second whoever left by another door — to bed, to the family at the door, to eat —, and the
  // load sat them down again, out of their beds; the save says who was there by the errand each one had, and the one who had
  // left is let go at the next look, as the world without the save does — L-435. And who was at the plaza's talk, or on
  // the way to it, goes on with it: the place, the spot and the kind of the choice it came from — D-225)
  (G.saveHooks = G.saveHooks || []).push({
    save(out) {
      const S = S_(); const plateia = [], atores = [], ler = [];
      for (const op of A.all()) {
        if (op.def !== 'espetaculo' || !live(op)) continue;
        const d = op.data; const b = S.buildings.get(op.at);
        for (const id in d.plateia || {}) { const v = S.villagers.get(+id); if (v && !d.plateia[id].body && seated(v, op, b)) plateia.push(op.id + ':' + id); }
        for (const id in d.atores || {}) { const v = S.villagers.get(+id); if (v && !d.atores[id].body && onStage(v, op, b)) atores.push(op.id + ':' + id); }
      }
      for (const b of S.buildings.values()) if (b.type === 'biblioteca' && b.livros && b.livros.quem) for (const id in b.livros.quem) if (reading(S.villagers.get(+id), b)) ler.push(b.id + ':' + id);
      const praca = []; for (const v of S.villagers.values()) { const t = v.task; if (t && t.type === 'praca') praca.push([v.id, t.id, r2(t.x), r2(t.y), t.kind === 'praca' ? 1 : 0]); }
      out.lazer = { plateia, atores, ler, praca };
    },
    load(o) {
      const S = S_();
      // (a save of before has no lists: everyone the rows, the stage and the book had, as it always loaded)
      const sv = o && o.lazer && typeof o.lazer === 'object' ? o.lazer : null;
      const list = k => (sv && Array.isArray(sv[k]) ? new Set(sv[k]) : null);
      const kp = list('plateia'), ka = list('atores'), kl = list('ler');
      for (const op of A.all()) {
        if (op.def !== 'espetaculo' || !live(op)) continue;
        const b = S.buildings.get(op.at); // (its places: the rows or the benches, the stage or the sand)
        const d = op.data; d.plateia = d.plateia && typeof d.plateia === 'object' ? d.plateia : {}; d.atores = d.atores && typeof d.atores === 'object' ? d.atores : {};
        for (const [id, m] of Object.entries(d.plateia)) {
          const v = S.villagers.get(+id); if (!v || m.body || v.captive || v.jail) { delete d.plateia[id]; continue; }
          if (kp && !kp.has(op.id + ':' + id)) continue;
          G.Vg.setTask(v, { type: 'teatro', id: op.at, op: op.id, pri: 0.45, st: m.st === 2 ? 2 : 1, use: b ? rowUse(v, b) : 'assistir', kind: 'leisure' });
          if (b && v.task && v.task.type === 'teatro') G.Vg.putIn(v, b, 'save'); else delete d.plateia[id];
        }
        for (const [id, m] of Object.entries(d.atores)) {
          const v = S.villagers.get(+id); if (!v || m.body || v.captive || v.jail) { delete d.atores[id]; continue; }
          if (ka && !ka.has(op.id + ':' + id)) continue;
          G.Vg.setTask(v, { type: 'atuar', id: op.at, op: op.id, pri: 1.05, st: 1, use: b ? stageUse(b) : 'atuar', kind: 'work' });
          if (b && v.task && v.task.type === 'atuar') G.Vg.putIn(v, b, 'save'); else delete d.atores[id];
        }
      }
      for (const b of S.buildings.values()) {
        if (b.type !== 'biblioteca' || !b.livros || !b.livros.quem) continue;
        for (const [id, m] of Object.entries(b.livros.quem)) {
          const v = S.villagers.get(+id); if (!v || v.captive || v.jail) { delete b.livros.quem[id]; continue; }
          if (kl && !kl.has(b.id + ':' + id)) continue;
          G.Vg.setTask(v, { type: 'ler', id: b.id, pri: 0.35, st: 1, use: 'ler', kind: 'leisure' });
          if (v.task && v.task.type === 'ler') { G.Vg.putIn(v, b, 'save'); v.actT = Math.max(0, S.clock - (m.t || S.clock)); } else delete b.livros.quem[id];
        }
      }
      // (the plaza's talk: back on the way to one's spot — who stood there is there in a step; a damaged list, nothing)
      if (sv && Array.isArray(sv.praca)) for (const e of sv.praca) {
        if (!Array.isArray(e) || !e.slice(0, 4).every(Number.isFinite)) continue;
        const v = S.villagers.get(e[0]); const b = S.buildings.get(e[1]);
        if (!v || v.captive || v.jail || v.sleeping || v.age < 16 || !b || !b.built || (b.type !== 'praca' && b.type !== 'mercado') || b.set !== v.set || !G.W.inb(e[2], e[3])) continue;
        const t = G.Vg.setTask(v, { type: 'praca', id: b.id, pri: Pr.PRI, st: 0, x: e[2], y: e[3] }); if (t && v.task === t) t.kind = e[4] ? 'praca' : 'home';
      }
    },
  });
})(window.G);
