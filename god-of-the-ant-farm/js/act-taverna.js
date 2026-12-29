'use strict';
// ============================================================
//  A taverna (G.Taverna; o exemplo B). O dia de uma taverna é uma
//  operação do mundo ('taverna'): abre na hora dela, fecha na hora
//  dela, e tem o seu livro — quem foi servido, o que se vendeu, o
//  que entrou, o que custou, o que faltou. O taverneiro é o dono:
//  num povo de moeda compra no armazém do povo o que vai servir,
//  pagando do dinheiro da casa dele, e o que os fregueses pagam vai
//  para a casa dele; sem moeda a taverna é do povo, como a feira —
//  o armazém dá, e se serve de graça (D-077). O freguês vem por
//  vontade dele (a hora, o dinheiro da casa, um lugar que sobre):
//  entra, senta, pede, espera ser servido, paga, come ou bebe,
//  talvez outra rodada, e sai — na hora de deitar, quando a taverna
//  fecha, quando o dinheiro acaba, quando ninguém vem servir.
//  Faltando o que pediu, ouve «acabou». Ninguém nasce para encher
//  mesa: sem gente, a taverna fica vazia. A cerveja e o pulque são
//  fornadas da cuba (G.Oficio), do grão que o taverneiro comprou;
//  o vinho e o hidromel vêm do armazém. As bebidas de cada povo são
//  as do tavern.js; a música e as brigas, as de sempre, agora com
//  a gente sentada lá dentro. O corpo do deus pede, paga, bebe,
//  serve, abre e fecha pelas mesmas portas.
//  A noite da taverna (os interiores 2.0, P7 — D-760 a D-766): quem
//  vai é quem quer, da hora em que o seu dia de trabalho acaba noite
//  adentro, nas noites que a vontade de cada um diz (a sorte do dia
//  pelo G.hash da pessoa e do dia, nunca o acaso do mundo) — mais
//  quem tem os amigos lá, quem é de sair, quem desceu do navio hoje;
//  menos o velho, o cansado, quem tem bebê de colo, quem mora longe;
//  nunca sem moeda. Entra pela porta e anda até o banquinho que
//  escolheu — à mesa dos amigos, ou a uma mesa vazia —, que é seu
//  enquanto estiver lá (In.hold). O taverneiro enche a caneca no
//  balcão, leva-a à mesa e só ali o freguês paga. A caneca dura: os
//  goles, a conversa, outra rodada se a bolsa deixa. O músico da
//  noite sobe ao estrado na hora dele e toca o instrumento do povo.
//  Na hora de ir para casa, levanta e sai andando pela porta, que a
//  taverna deixa aberta enquanto atende.
//  A taverna viva (P7, D-800 a D-810): o pedido do corpo é da casa
//  — levantar não o desfaz; o taverneiro o deixa no lugar guardado e
//  chama —; a carta é a prateleira e a origem; a casa lembra os
//  fregueses de sempre e «o de sempre»; às mesas se brinda, se joga
//  ossinhos, se dança, se bate palmas, se canta, se cochila, se joga
//  uma moeda ao músico, e se fala do que se sabe do mundo; o
//  taverneiro limpa as mesas, recolhe as canecas, põe o brigão na
//  rua e chama o fechamento — tudo pela sua causa, nada sorteado.
// ============================================================
(function (G) {
  const A = G.Act, D = G.Depot, E = G.Eco, O = G.Oficio; if (!A || !D || !E || !O) return;
  const T = G.Taverna = {};
  const EPS = 1e-6;
  const r2 = x => Math.round(x * 100) / 100;
  const r4 = x => Math.round(x * 1e4) / 1e4;
  const live = A.live;
  const S_ = () => G.S;
  const AN = A.ANIM;
  const say = (v, key, ctx) => G.Falas && v && G.Falas.say(v, key, ctx);
  const Tv = () => G.Tavern; // (the drinks of each people: tavern.js)
  // (the world round the tavern and its feasts — the fourth wave, T1: taverna-contexto.js, taverna-festa.js, loaded after this file)
  const TC = () => G.TavernaContexto, TF = () => G.TavernaFesta;

  // the price of a meal and of a round, in the people's money; what a round takes of a unit of each drink (an amphora of
  // wine pours ten cups, a jar of beer four); what one pays at the store for the tavern's stock, of the town's price
  T.PRICE = { food: 0.4, drink: 0.3 };
  T.DOSE = { vinho: 0.1, mel: 0.15, cerveja: 0.25, pulque: 0.25 };
  T.SEATS = 8; // (the seats of a tavern whose plan does not say: two benches at each of four tables)
  const BREW = { cerveja: 1, pulque: 1 };
  const DRINKS = ['vinho', 'mel', 'cerveja', 'pulque'];

  A.addAnim('servir', { act: 'serve', dur: 2, contact: 1.4, hands: 1 });
  A.addAnim('beber', { act: 'drink', dur: 6, contact: 5.4, hands: 1 });
  A.addAnim('encher', { act: 'fill', dur: 3, contact: 2.6, hands: 2 });
  // (the song of a full room at night: the lute in the arms, one hand strumming, as the god's view draws it — a gesture of the
  // world's own, with its pose in the 3D; the act stood outside G.Act.ANIM, and the 3D danced it: L-432)
  A.addAnim('tocar', { act: 'play', dur: 4, contact: 3.6, hands: 2 });
  // (the meal at a tavern's table: the plate on the table before one, the hand from it to the mouth, the other on the board — the
  // god's body's mouthful and the guests' meal, D-769; its pose, mesa-clips.js)
  A.addAnim('comerMesa', { act: 'dine', dur: 2.8, contact: 1.3, hands: 1 });

  // ------------------------------ the vat (a trade of the tavern's own, on the engine of the trades) ------------------------------
  // the town's beer or pulque, brewed from what is on the tavern's shelf — bought by its keeper: nothing is fetched for it. The beer
  // of the grain only (the cereal of the fields: G.Origem.CEREAL — a village of fishermen with no field brews none), the pulque of
  // the sap of the maguey (aguamiel, from the agave fields: estates.js) — what each is made of, 20h, D-444
  const OR = () => G.Origem;
  const vat = (k, name) => ({ k, n: 3, in: k === 'pulque' ? 'aguamiel' : 'food', of: k === 'pulque' ? null : (OR() ? OR().CEREAL : null), shelf: 1, name, one: k === 'cerveja' ? 'jarra de cerveja' : 'cabaça de pulque', g: 'f', feito: 'Enchemos', st: [
    { id: 'grao', kind: 'busca', n: 2, name: k === 'pulque' ? 'esperando o aguamiel' : 'esperando o grão' },
    { id: 'macerar', kind: 'mao', anim: 'amassar', use: 'mexer', take: 1, to: 'massa', give: 1.5, name: 'o grão de molho' },
    { id: 'fermentar', kind: 'espera', wait: 100, name: 'fermentando na cuba' },
    { id: 'encher', kind: 'mao', anim: 'encher', use: 'mexer', from: 'massa', take: 1.5, make: 1, brk: 0, name: 'enchendo os jarros' },
  ] });
  O.def('taverna', {
    b: 'taverna', role: 'taverneiro', name: 'Taverna', keep: 1, own: 1,
    rx: (T.VAT = { cerveja: vat('cerveja', 'jarras de cerveja'), pulque: vat('pulque', 'cabaças de pulque') }),
    // what the vat brews next: the people's drink, when it is brewed here and the shelf runs low, from grain the keeper has
    // beyond the day's meals — and the town not hungry (its granaries half full, or food for everyone)
    pick(b, f) {
      const k = brewOf(f, b); if (!k) return null;
      if (D.free('b:' + b.id, k) >= 2) return null;
      if (vatIn(b, k) < 4) return null;
      if ((f.stock.food || 0) <= Math.max(20, Math.min(G.Fac.pop(f.id) * 1.2, G.Village.cap(f.id) * 0.5))) return null;
      return k;
    },
  });
  // the drink a people's tavern brews: its own, or the other one when the store has none of its own (tavern.js)
  function drinkOf(f) { const L = Tv() && Tv().DRINK; return (L && (L[(f && f.civ) || 'classico'] || L.classico)) || { k: 'cerveja' }; }
  // (a people's own drink brewed while there is what it is made of: the pulque with the maguey's sap at hand — on the shelves or in
  // the store —, else the other one; the Aztecs with no agave brew the beer of their maize, 20h)
  function brewOf(f, b) {
    const d = drinkOf(f);
    if (BREW[d.k] && (d.k !== 'pulque' || !d.alt || sapNear(f, b))) return d.k;
    if (d.alt && BREW[d.alt] && (f.stock[d.k] || 0) < 2) return d.alt; return null;
  }
  const sapNear = (f, b) => (f.stock.aguamiel || 0) >= 1 || (!!b && D.get('b:' + b.id, 'aguamiel') >= 1);
  // (what of the vat's own input is on a tavern's shelf, free: the grain of the beer, the sap of the pulque)
  function vatIn(b, k) { const R = k === 'pulque' ? T.VAT.pulque : T.VAT.cerveja; return R.of && OR() ? OR().free('b:' + b.id, R.in, R.of) : D.free('b:' + b.id, R.in); }

  // ------------------------------ hours, the day, who keeps it ------------------------------
  // (the acord with act-lar.js: a pure function of the building and its town — the keeper goes to bed after the closing)
  // (the tavern is the evening's: the people come when the day's work ends — villagers.js decide —, the keeper works the
  // rest of the day at the store, the vat or whatever else is needed)
  T.horas = function (b) { const set = b && S_().settlements.get(b.set); return set && (set.tier || 0) >= 2 ? { abre: 0.55, fecha: 0.88 } : { abre: 0.58, fecha: 0.84 }; };
  const inHours = b => { const h = T.horas(b); const t = S_().time; return t >= h.abre - EPS && t < h.fecha; };
  T.inHours = inHours;
  // (asked often — the customers, the keeper, the lamp at the door in every frame —: an index of the open days, made again
  // when the operations or the clock change)
  let dIdx = null, dS = null, dN = -1, dT = -1;
  G.worldHooks.push(() => { dIdx = null; dS = null; dN = -1; dT = -1; });
  function days() { const S = S_(); const L = A.all(); if (dIdx && dS === S && dN === L.length && dT === S.clock) return dIdx; dIdx = new Map(); dS = S; dN = L.length; dT = S.clock; for (const op of L) if (op.def === 'taverna' && live(op)) dIdx.set(op.at, op); return dIdx; }
  T.dia = function (b) { const id = b && (b.id || b); const op = days().get(id); return op && live(op) ? op : null; };
  const keeperOf = b => { const S = S_(); for (const v of S.villagers.values()) if (v.job === b.id && v.role === 'taverneiro' && (A.able(v) || A.isBody(v))) return v; return null; };
  T.keeperOf = keeperOf;
  // (the keeper at hand: there, awake, not taken by a feast or a trial — the god's body is at hand when it is there)
  const atHand = k => !!k && (A.isBody(k) || (!k.sleeping && !(k.task && (k.task.pri || 0) >= 1.9 && k.task.type !== 'atender')));
  T.atHand = b => atHand(keeperOf(b));
  // open for the people: its day on, in its hours (the day opens only with its keeper at hand; afterwards, with the keeper
  // away — a feast, a trial, the day's other work —, who comes serves himself at the counter: below) — or past them, the keeper
  // waiting for the last game of the god's body at its tables (D-963, below)
  T.aberta = b => { const op = T.dia(b); return !!op && op.st === 'on' && (inHours(b) || lastGame(op, b)); };

  // ------------------------------ the night that lasts for who lives it (D-960 to D-964) ------------------------------
  // The day of the world is short — 200 seconds, the night 0,29 of it — and the god's body lives it at Space.TIME: from the fall of
  // night to the closing were less than two minutes of the player's, and a game of tablets ate the night (the owner played one, and
  // the room was empty when it ended). So the sun lingers for the body at the tavern, the world's step going on and the room alive:
  // inside a tavern open the clock of the day goes at T.PACE_SALA, and at a game at a table (the tablets, the dice, the knucklebones)
  // at T.PACE_MESA — two causes of the day's pace (G.linger, world.js), the body's own. What the night spends goes with the clock —
  // the hunger and the tiredness (the needs), the cup, the plate and the talk between the rounds (noite), the drink in the blood
  // (G.Ebrio, by G.paceCorpo) —, so the night of the people at the tables is the same story, only longer to live; what is lived — the
  // gestures, the words, the songs, the games, the brawls — goes in the seconds of the world. Neither is asked without the body: the
  // world without it is the one before (D-961). Who plays a game with the body is held at the table to its end (segura, D-962); the
  // closing waits for the body's last game (d.ultima, D-963); and who leaves the body's table in the middle of a game loses (D-964)
  T.PACE_SALA = 0.13; // (the body in a tavern open, awake: from the fall of night — 0,73 — to the closing, 10,4 to 14,2 minutes of the player's)
  T.PACE_MESA = 0.05; // (at a game at the table: one of seven rounds thought through — 2 to 4 minutes of the player's — in 18 to 37 minutes of the night)
  T.SEGURA = 3;       // (the weight of the errand at the table of who plays the body's game: only what cannot wait — 3 or more — takes one from it)
  T.ULTIMA = 0.02;    // (of the day past the closing hour: the keeper's patience with the body's last game — about 45 minutes of the night)
  const awake = v => !!v && !v.sleeping && !(v.ebrioD > 0); // (the night is for who lives it: asleep or out of drink, it does not linger)
  // (the god's body in a tavern open, awake — a guest of it: its keeper and who lives in it have their day there)
  function salaCorpo() { const v = bodyOf(); if (!awake(v) || !v.inside) return false; const b = S_().buildings.get(v.inside); return !!b && b.type === 'taverna' && b.built && bodyHere(b) && T.aberta(b); }
  // (the body at a game at a table of the tavern b: the tablets, the dice — still with dice, the game not over —; only read)
  function corpoJoga(b) {
    const v = bodyOf(); if (!v || !b || v.inside !== b.id) return false; const C = G.Cartas, JD = G.JogoDados;
    if (C && C.vivoDe) { const j = C.vivoDe(v); if (j && j.b === b.id) return true; }
    if (JD && JD.gameOf) { const op = JD.gameOf(v); if (op && op.at === b.id && op.data.fase !== 'fim') return true; }
    return false;
  }
  T.corpoJoga = b => (b ? corpoJoga(b) : false);
  // (… and the knucklebones of its table, its throws still in the game)
  function mesaCorpo() {
    const v = bodyOf(); if (!awake(v) || !v.inside) return false; const b = S_().buildings.get(v.inside); if (!b || b.type !== 'taverna') return false;
    if (corpoJoga(b)) return true; const op = T.dia(b); const m = op && op.data.mesa[v.id]; const j = m && m.g && op.data.jogo ? op.data.jogo[m.g] : null;
    return !!j && j.quem.includes(v.id) && S_().clock <= j.ate;
  }
  G.linger('taverna', () => T.PACE_SALA, salaCorpo, true);
  G.linger('mesa', () => T.PACE_MESA, mesaCorpo, true);
  // (the last game, D-963: the closing called with the body at a game here — d.ultima, in the day's book —, the game still on, within the
  // keeper's patience)
  function lastGame(op, b) { const u = op && op.data && op.data.ultima; const S = S_(); return !!u && S.day === op.data.day && S.time < u.ate && corpoJoga(b); }
  T.ultima = b => { const op = b && T.dia(b); return !!op && lastGame(op, b); };
  // who plays a game with the god's body now — the tablets, the dice (G.Cartas.prendeCorpo, G.JogoDados.prendeCorpo) —: held at the table
  // to its end, D-962. Only read
  function segura(v) { return !!v && !A.isBody(v) && !!((G.Cartas && G.Cartas.prendeCorpo && G.Cartas.prendeCorpo(v)) || (G.JogoDados && G.JogoDados.prendeCorpo && G.JogoDados.prendeCorpo(v))); }
  T.segura = segura;
  // (the night's clock at the tables, D-961: with the body lingering the sun — G.paceCorpo under 1 —, the stamps of the cup or the plate and
  // of the next look at a round slide with what the clock did not go, so they last the same share of the night — longer in seconds; the
  // draught at the mouth stays in the seconds of the world. The wait for a round is the keeper's, in seconds — the night does not count all
  // of it (m.ws, the share it did not count): that share goes into the round that came (m.pw), which lasts that much more of the night, so
  // it ends — and the drink goes down — at the hour it did without the body. Only the people of the world: the body's cup is its player's)
  function noite(m, dt) { const k = G.paceCorpo; if (!(k < 1) || m.corpo || m.body) return; const s = dt * (1 - k), now = S_().clock; if ((m.st === 3 || m.st === 4) && m.cup > 0) m.cup += s; if (m.nx > now) m.nx += s; if (m.st === 2) m.ws = (m.ws || 0) + s; }
  // (the round come: the wait the night did not count goes into it — written only where there was one, with the body)
  function veio(m) { if (m.ws) { m.pw = m.ws; m.ws = 0; } else if (m.pw) m.pw = 0; }
  const pwOf = m => (m && m.pw > 0 ? m.pw : 0);
  // (the draughts of a cup the night makes longer: as many more as it lasts — the first as it comes, the last at its end, the others spread
  // over it, each in the seconds of the world)
  function goles(a, dur, sip, k) { const nd = Math.max(3, Math.round(3 / Math.max(k, 0.25))); const gap = dur / (nd - 1); return a < sip || (a >= gap && a % gap < sip * 0.5) || a >= dur - sip * 0.5; }
  // (the keeper called to the counter, when free of the tavern's own errands and of what weighs more — hunger, sleep, a
  // storm, a feast —: the day's other work, a walk, nothing)
  const OWN = { atender: 1, abastecer: 1, oficio: 1, carga: 1 };
  // (at the counter: the keeper's errand there, arrived — st 1 —, not his way to it: called from the market across the town, he
  // walked half a minute, the guests waited for him all of it, and none served himself, L-592)
  const serving = (b, op) => { const k = keeperOf(b); return !!k && atHand(k) && ((A.isBody(k) && G.dist(k.x, k.y, b.x + b.w / 2, b.y + b.h / 2) < Math.max(b.w, b.h) + 2.5) || (!!k.task && k.task.type === 'atender' && k.task.op === op.id && k.task.st >= 1)); };
  T.serving = b => { const op = T.dia(b); return !!op && serving(b, op); };
  function callKeeper(b, op) {
    const k = keeperOf(b); if (!k || !G.inSim || A.isBody(k) || !atHand(k)) return;
    const t = k.task; if (t && (OWN[t.type] || (t.pri || 0) > 1 || t.type === 'shelter')) return;
    // (and his hands free: the call sends a plain load in them to its place first, as the work of his day would — the cup the
    // armless are given passes through the server's hand, D-152 —, and the next look brings him to the counter. Xiuhtonal of
    // Tenochtitlan, called to the counter with the meat of a hunt in his hands, kept it all the evening — no evening choice of
    // a grown one takes a load to the store —, and the guest with no arms was served nothing, L-793)
    if (G.Vg.plainLoad(k) && !(k._noStore > S_().clock)) { if (!t || t.type !== 'deliver') G.Vg.give(k, { type: 'deliver', pri: 1, kind: 'deliver' }); return; }
    G.Vg.give(k, { type: 'atender', id: b.id, op: op.id, pri: 1.05, st: 0 });
  }
  // where the takings go: the keeper's house (or his purse); a tavern with no keeper, the people's treasury
  const payeeOf = b => { const k = keeperOf(b); const h = k && E.homeOf(k); return h ? 'h:' + h.id : k ? 'p:' + k.id : 'f:' + G.Village.facOfSet(b.set); };
  const coin = b => E.coinage(G.Village.facOfSet(b.set));
  T.withCoin = coin;
  // what is on the shelf to serve: a meal, and a round of a drink (the people's own first)
  function drinkOn(b) { const f = G.Fac.get(G.Village.facOfSet(b.set)); const d = drinkOf(f); for (const k of [d.k, d.alt].concat(DRINKS)) if (k && D.free('b:' + b.id, k) >= T.DOSE[k] - EPS) return k; return null; }
  T.drinkOn = drinkOn;
  T.menu = function (b) {
    const out = []; if (D.free('b:' + b.id, 'food') >= 1 - EPS && !(TC() && TC().fome(b))) out.push({ k: 'food', n: 1, p: T.PRICE.food, dish: T.dish(b) }); // (the people's hunger: no plate, D-817)
    const k = drinkOn(b); if (k) out.push({ k, n: T.DOSE[k], p: T.PRICE.drink }); return out;
  };
  // what a round or a meal is called, as its people says it ("uma caneca de cerveja", "um prato de comida")
  // (the dish is what the meal is made of — the next of the shelf's food by the rule, what is eaten: a plate of fish only where
  // fish came to the shelf from the people's catch, 20h)
  const DISH = { peixe: 'um prato de peixe', marisco: 'um prato de mariscos', carne: 'um prato de carne', leite: 'uma tigela de coalhada', ovos: 'um prato de ovos', horta: 'uma sopa de legumes', fruta: 'uma tigela de frutas', trigo: 'pão com caldo', cevada: 'um caldo de cevada', arroz: 'um prato de arroz', milho: 'tortilhas de milho', sorgo: 'um mingau de sorgo' };
  T.DISH = DISH;
  T.dish = b => { const t = b && OR() ? OR().next('b:' + b.id, 'food') : null; return (t && DISH[t]) || 'um prato de comida'; };
  T.nome = (k, b) => (k === 'food' ? T.dish(b) : (Tv() && Tv().NAME[k] ? Tv().NAME[k][2] : 'uma bebida'));
  // the seats (D-762): the free places to sit at the tables, as the interiors' share-out has them after everyone inside — the
  // seats kept for whoever is at the stage too (In.freeCount) — less who is on the way to them (the door turned back who had set
  // out to a tavern its wish had counted with room: L-1926); a tavern with no plan, a count. Counted once a step of the world
  const SEAT_USES = ['sentar', 'comer'];
  let rIdx = null, rS = null, rT = -1;
  G.worldHooks.push(() => { rIdx = null; rS = null; rT = -1; });
  function freeSeats(b, op) {
    const S = S_(); if (G.inSim && rIdx && rS === S && rT === S.clock && rIdx.has(b.id)) return rIdx.get(b.id);
    const In = G.Interiors; const n0 = In && In.freeCount && In.table && In.table(b) ? In.freeCount(b, SEAT_USES) : null;
    const n = n0 === null || n0 === undefined ? T.SEATS - Object.keys(op.data.mesa).length : n0;
    if (G.inSim) { if (!rIdx || rS !== S || rT !== S.clock) { rIdx = new Map(); rS = S; rT = S.clock; } rIdx.set(b.id, n); }
    return n;
  }
  // (full at the door: no seat for one more — the one at the door is not inside yet, nor counted on the way)
  function full(b, op) { return freeSeats(b, op) < 1; }
  T.full = full;
  T.room = b => { const op = T.dia(b); return op ? freeSeats(b, op) - goers(b.id).coming : 0; };
  // (and where a guest sits is a seat — a bench, a stool, a chair at a table —, never the keeper's fire: with no bench free the
  // share-out's last rule gave the hearth and the stove first, a guest sat at the stove, a stool stayed free, and the door let
  // one in more than the tavern's places, L-479. The interiors load after this file: the rule is given at each world)
  // (the seat one sat down on is one's own: In.hold, below; the rule is for whoever has none — a load, the body —; talking with
  // the table, seated with the gesture of the talk, D-761)
  const seatOf = (b, v) => (v.task && v.task.type === 'tavern' ? { use: SEAT_USES, st: v.task.pose || 'sit' } : v.task && v.task.type === 'hide' && v.task.b === b.id ? HIDE : null);
  // (who hides from the war in it crouches on its floor, by the walls and the benches — no seat of a guest: D-813)
  const HIDE = Object.freeze({ use: ['esconder'], st: 'rest' });
  G.worldHooks.push(() => {
    if (G.Interiors && G.Interiors.placeRule) G.Interiors.placeRule('taverna', seatOf);
    // (the door of a tavern is open while its day is: the evening comes and goes through it, D-766 — before, the time's rule
    // locked it at the fall of night with the tables full, L-1923)
    if (G.Interiors && G.Interiors.doorRule) G.Interiors.doorRule('taverna', b => (T.aberta(b) ? 'aberta' : null));
  });

  // ------------------------------ the evening's wish (D-760) ------------------------------
  // The tavern is an evening out, chosen among the evening's other choices (villagers.js, decide: 'tavern', beside going home, the
  // plaza and the theatre) — nobody is sent to fill a table. Who: every grown one of a town with a tavern now and then; more who is
  // outgoing (the índole) or sociable, who has friends there tonight (G.Lacos: the ones one is fond of, at its tables or on the way
  // there — the friends go together), who is in mourning, the sailor ashore today; less the old, the tired, who has a baby in the
  // arms at home, who lives far from it, and a tavern with nothing to serve. When: from the end of one's working day (an hour of
  // one's own, G.hash of the id; the old, the nobles and the merchants from the opening) to a while before one's own hour to go
  // home — one's bed time and a little more, a night out (G.Lar.clock), never past the closing. How often: the wish is a share of
  // the nights, and whether tonight is one of them is the day's own lot for each one (G.hash of the person and the day: none of
  // the world's chance, D-760), once a night (v.tavDay, which the tavern writes as one sits down). What stops it: no coin for a
  // round, no seat for one more — who is on the way counts —, too long a walk, hunger to starving, worn out, a load in the hands or
  // the leg of an operation (D-094), the little ones to mind, the bed of the ill, the stoker's furnace; never the god's body
  T.PRI = 0.48;     // (the errand's weight: above the evening at home and the way home, 0,45 — one goes out after the supper —,
                    //  below the supper itself, 0,5, and any work)
  T.GO = 1.05;      // (the wish of tonight's one: above going home and the evening at home)
  T.IN = 1.2;       // (one on the way or at the table: the evening's choices do not take one from it — sleep, hunger, the closing do)
  T.BASE = 0.4;     // (the share of the nights, of anyone …)
  T.EXT = 0.25;     // (… more by how outgoing one is — the índole's ext, 0 to 1 —,)
  T.SOCIAL = 0.15;  // (sociable,)
  T.FRIEND = 0.3;   // (with friends there tonight,)
  T.SHORE = 0.45;   // (ashore from the sea today, D-155,)
  T.MOURN = 0.15;   // (drinking a sorrow;)
  T.DEVOUT = 0.15;  // (less the devout,)
  T.ELDER = 0.6;    // (the old,)
  T.SPENT = 22;     // (and none for one worn out — the bed's own mark, villagers.js: the tired one sits at the table and rests there, Vg.REST —
  T.WALK_E = 0.45;  //  nor for one the walk there would wear out: the energy a tile of the way takes, 100/80 of it a centésimo of the day
                    //  at about three tiles a centésimo. They set out and turned back to bed halfway, L-1928)
  T.BABY = 0.5;     // (a mother or father of a baby,)
  T.DRY = 0.3;      // (a tavern with nothing to drink on its shelf)
  T.NEAR = 12;      // (home within this many tiles of the tavern: the whole wish; beyond, less with each tile — over T.SPAN more —,
  T.SPAN = 40;      //  never under T.FLOOR of it)
  T.FLOOR = 0.3;
  T.REACH = 30;     // (a walk to the door longer than this: not tonight)
  T.MATE_PULL = 8;  // (of two taverns, the one with friends at it counts as this many tiles nearer)
  T.MIN = 0.03;     // (of the day: nobody sets out within this of one's own hour to go home)
  T.FOND = 15;      // (the fondness — G.Lacos afeto — that makes one a friend at the table)
  const ax = (v, k) => (G.Indole ? G.Indole.ax(v, k) : 50) / 99;
  const hasT = (v, k) => (v.traits || []).includes(k);
  T.lot = v => G.hash(Math.imul(v.id | 0, 131) + Math.imul(S_().day | 0, 7919) + 23);
  // (the hour of one's own from which a cup may be: who works, a little before the working day ends — 0,55 to 0,60: on a night
  // of the tavern the day's plain work is put down for it, as for the plaza (T.CUT), and one sits down with the strength the day
  // left, resting there (Vg.REST) into the night: the world's people are worn out by dark, and who went from the work at 0,6 and
  // the walk there was in bed by 0,7, L-1928 —; the old, the nobles and the merchants from the opening)
  T.hourOf = function (v, b) {
    const h = T.horas(b); const q = G.hash(Math.imul(v.id | 0, 37) + 19);
    return v.age >= 62 || v.grp === 'nobreza' || v.grp === 'mercadores' ? h.abre + 0.03 * q : Math.max(h.abre, T.WORK + (T.EVE - T.WORK) * q);
  };
  T.WORK = 0.55; T.EVE = 0.6; // (the hours of who works: from T.WORK, each at one's own, to the working day's end)
  T.CUT = 1.01;     // (the choice's weight before the working day ends: a plain task of the day — 1 — is put down for the tavern)
  // (the day's work one puts down for it: the plaza's own rule — no load in it, no operation, no post, no stone of the great work)
  const PLAIN = { chop: 1, farm: 1, gather: 1, shell: 1, fish: 1, estate: 1, pave: 1, drill: 1, build: 1 };
  const plainWork = (v, t) => !!t && !!PLAIN[t.type] && t.kind === 'work' && (t.pri || 0) <= 1 && !(t.type === 'build' && t.id === (S_().settlements.get(v.set) || {}).gw) && !(v.carry && v.carry.n > EPS);
  T.priOf = (v, cur) => (S_().time < T.EVE && plainWork(v, cur) ? T.CUT : T.PRI);
  // (the hour to go home: one's bed time — the clock of each one, act-lar.js — and a night out of one's own, never past the closing)
  T.leaveOf = function (v, b) {
    const h = T.horas(b); const c = G.Lar ? G.Lar.clock(v) : { bed: 0.8 }; const bed = c.bed < 0.4 ? c.bed + 1 : c.bed;
    return Math.min(h.fecha - 0.004, bed + 0.01 + 0.045 * G.hash(Math.imul(v.id | 0, 53) + 29));
  };
  // (what one feels for another at the tables: the fondness, the partner's more — G.Lacos, pure)
  function fond(v, o) {
    if (!o || o === v) return 0; const L = G.Lacos; const s = L ? L.sente(v, o) : null;
    const f = s ? s.afeto : v.partner === o.id ? 60 : 0; return f >= T.FOND ? f + (v.partner === o.id ? 30 : 0) : 0;
  }
  T.fond = fond;
  // (who is at each tavern's tables tonight and who is on the way there: counted once a step of the world; asked from outside it,
  // counted afresh and not kept)
  let gIdx = null, gS = null, gT = -1;
  G.worldHooks.push(() => { gIdx = null; gS = null; gT = -1; });
  const NOBODY = { at: [], coming: 0, way: [] };
  function goers(bid) {
    const S = S_(); if (!(G.inSim && gIdx && gS === S && gT === S.clock)) {
      const m = new Map(); for (const v of S.villagers.values()) { const t = v.task; if (!t || t.type !== 'tavern') continue; let e = m.get(t.id); if (!e) m.set(t.id, e = { at: [], coming: 0, way: [] }); if (t.st >= 1) e.at.push(v); else { e.coming++; e.way.push(v); } }
      if (!G.inSim) return m.get(bid) || NOBODY;
      gIdx = m; gS = S; gT = S.clock;
    }
    return gIdx.get(bid) || NOBODY;
  }
  // (the friends of this one at a tavern tonight — at its tables or on the way)
  T.mates = function (v, b) { const g = goers(b.id); let n = 0; for (const o of g.at) if (fond(v, o)) n++; for (const o of g.way) if (fond(v, o)) n++; return n; };
  const babyOf = v => (v.kids || []).some(id => { const k = S_().villagers.get(id); return k && k.age < 2; });
  // the share of the nights this person wants a cup at this tavern, as things are now — 0 to 1
  T.wish = function (v, b) {
    let p = T.BASE + T.EXT * ax(v, 'ext');
    if (hasT(v, 'Sociável')) p += T.SOCIAL; if (hasT(v, 'Devoto')) p -= T.DEVOUT;
    if (v.mourn > 0) p += T.MOURN; if (G.Harbor && G.Harbor.shoreLeave && G.Harbor.shoreLeave(v)) p += T.SHORE;
    if (T.mates(v, b)) p += T.FRIEND;
    if (v.age >= 62) p *= T.ELDER; if (babyOf(v)) p *= T.BABY;
    const hm = v.home && S_().buildings.get(v.home); const far = hm ? G.dist(hm.x + hm.w / 2, hm.y + hm.h / 2, b.x + b.w / 2, b.y + b.h / 2) : 0;
    if (far > T.NEAR) p *= Math.max(T.FLOOR, 1 - (far - T.NEAR) / T.SPAN);
    // (nothing to drink: only the hungry, for the plate — where there is one: with neither on the shelf, the hungry set out at their whole
    // wish, sat, asked, heard «acabou» and went home, L-2142)
    { const mn = T.menu(b); if (!mn.some(x => x.k !== 'food') && !(v.hunger > 40 && mn.some(x => x.k === 'food'))) p *= T.DRY; }
    // (the world round it — the sick none, the mourning and the town's sickness fewer, the storm and the town's feast more — and the
    // tavern's own feast tonight: D-668, D-816, D-818)
    { const c = TC() ? TC().vontade(v, b) : null; if (c) p = c.mul > 0 ? p * c.mul + c.add : 0; }
    if (p > 0 && TF()) p += TF().vontade(b);
    return Math.max(0, Math.min(1, p));
  };
  // (the keeper of a tavern is no guest of one: his evening is his counter)
  const keeps = v => v.role === 'taverneiro' && !!v.job && !!S_().buildings.get(v.job) && S_().buildings.get(v.job).type === 'taverna';
  // the keeper at his post (D-763): from a little before his tavern opens to its closing, its day not ended — the counter is his
  // evening, before the plaza, the theatre, the way home and the evening at home (decide weighs his work so: villagers.js). Before,
  // his work weighed as anyone's evening work, and the keepers of the ready metropolis were at the theatre, at supper or at home
  // while their guests waited at the tables, and left unserved: L-1929
  T.ONDUTY = 0.02; // (of the day before the opening: to the counter)
  T.onDuty = function (v) {
    if (!keeps(v) || A.isBody(v)) return false; const b = S_().buildings.get(v.job); if (!b.built) return false;
    const h = T.horas(b); const t = S_().time; if (t < h.abre - T.ONDUTY) return false;
    const op = T.dia(b); if (t >= h.fecha && !(op && lastGame(op, b))) return false; // (past the hour only for the body's last game: D-963)
    return !!op || !openedToday(b);
  };
  // the tavern this person would go to now, by the wish — or none: it only reads
  // (whom the house serves no drink nor lets to its games, by age — D-2140 —: the words of the house; '' for the grown. The food, the
  // song and the talk are everybody's)
  T.menor = (v, k) => (G.Vg.grown(v) ? '' : `${v.name} tem ${Math.floor(v.age)} anos: ${k === 'jogo' ? 'aqui não joga' : `aqui não se lhe serve ${k ? T.nome(k) : 'bebida'}`}.`);
  T.pick = function (v) {
    const S = S_(); if (v.captive || (!G.Vg.grown(v) && !A.isBody(v)) || (v.carry && v.carry.n > EPS)) return null;
    // (the tavern of one's own streets: the way there from where one is, and half the way from it home after — of two in
    // reach, the one by home, not the one by the workplace across the town: the nights of a quarter are its residents',
    // Bairros Vivos, D-157. A sailor ashore today drinks where he landed: the tavern of the port, D-155. The one with friends
    // at it, nearer by T.MATE_PULL)
    const hm = v.home && S.buildings.get(v.home); const hw = hm && !(G.Harbor && G.Harbor.shoreLeave && G.Harbor.shoreLeave(v)) ? T.HOME : 0;
    let best = null, bd = 1e9, lot = -1; const body = A.isBody(v);
    // (a bard of a feast tonight goes to it, from its opening — D-822)
    const fb = !body && TF() ? TF().bardoDe(v) : null;
    for (const b of E.byType(v.set, 'taverna')) {
      if (fb && b !== fb) continue;
      const op = T.dia(b); if (!op || !T.aberta(b)) continue;
      // (no coin for a round: on the house's slate, if one is a regular the keeper trusts — or a bard of the feast, whose drink is the
      // house's —; one who did not pay what the slate had, not till one can — D-825)
      if (coin(b) && E.purse(v) + EPS < T.PRICE.drink && fb !== b && !T.fiadoOk(b, v, T.PRICE.drink)) continue;
      if (coin(b) && T.caloteiro(b, v) && E.purse(v) + EPS < (T.fiado(b, v).deve || 0) + T.PRICE.drink + T.FIADO_PAGA) continue;
      // (the storm: the tavern nearer than home is the shelter, tired or not — D-816)
      const dr = G.Vg.door(b); const d0 = G.dist(v.x, v.y, dr[0], dr[1]); const ab0 = !body && fb !== b && !!(TC() && TC().abriga(v, b)); if (d0 >= T.REACH || (!body && !ab0 && v.energy < T.SPENT + 2 + T.WALK_E * d0)) continue;
      // (the evening's own hours and the night's lot, of the people of the world; the god's body goes when the player says)
      if (!body) {
        // (caught out in the storm by its door: in out of it, whatever one's hour and the night's lot — D-816)
        const ab = ab0;
        if ((fb !== b && !ab && S.time < T.hourOf(v, b) - EPS) || S.time > T.leaveOf(v, b) - T.MIN) continue;
        if (fb !== b && !ab) { if (lot < 0) lot = T.lot(v); if (lot >= T.wish(v, b)) continue; }
      }
      if (T.room(b) < 1) continue;
      const d = d0 + (hw ? hw * G.dist(hm.x, hm.y, b.x, b.y) : 0) - (T.mates(v, b) ? T.MATE_PULL : 0); if (d >= bd) continue;
      if (!G.W.reaches(v, dr[0], dr[1])) continue;
      best = b; bd = d;
    }
    return best;
  };
  // how much this grown one wants the tavern now (a choice of decide), or 0 — one on the way or at the table stays (T.IN)
  T.urge = function (v, cur) {
    if (cur && cur.type === 'tavern') return T.IN;
    const S = S_();
    // (caught out in the storm: what weighs under the shelter's own weight — the day's work, the walk home out of it — is put down for a nearer
    // tavern, D-816)
    const storm = !v.inside && S.weather && S.weather.storm > 0 && S.weather.rain > 0.3;
    if (cur && (cur.pri || 0) >= T.PRI && !(S.time < T.EVE && plainWork(v, cur)) && !(storm && (cur.pri || 0) < 1.06)) return 0; // (an errand under way that weighs as much: the cup waits — a plain task of the day before its end is put down)
    if (v.tavDay === S.day || !G.Vg.grown(v) || v.captive || v.jail || v.aboard || v.ug || v.held || v.air || (v.carry && v.carry.n > EPS)) return 0;
    if ((v.energy < T.SPENT && !storm) || v.hunger > 85 || A.isBody(v) || keeps(v)) return 0; // (worn out and caught in the storm: in out of it all the same — the table holds a doze, D-816)
    if (!E.byType(v.set, 'taverna').length) return 0;
    if (G.Vg.handsBusy(v) || (G.Lar && (G.Lar.bedrest(v) || G.Lar.minder(v)))) return 0;
    const b = T.pick(v); if (!b) return 0;
    if (TF() && TF().bardoDe(v) === b) return TF().BARDO_GO; // (the bard's errand to the feast, D-822)
    if (TC() && TC().abriga(v, b)) return TC().TEMPORAL_GO; // (in out of the storm, D-816)
    return T.GO;
  };
  // (one the tavern keeps: on the way there before one's hour to go home, at the table in its hours — with the strength for it)
  T.stays = function (v, cur) {
    if (!cur || cur.type !== 'tavern' || !(v.energy > 20)) return false;
    const b = S_().buildings.get(cur.id); if (!b) return false;
    return cur.st >= 1 ? inHours(b) || lastGame(T.dia(b), b) : S_().time < T.leaveOf(v, b);
  };
  T.visitTask = function (v, H) {
    const best = T.pick(v); if (!best) return null;
    callKeeper(best, T.dia(best)); // (one coming: the keeper to the counter)
    const t = H.setTask(v, { type: 'tavern', id: best.id, op: T.dia(best).id, pri: 0.5, st: 0 });
    if (t && G.inSim && gIdx && gS === S_() && gT === S_().clock) { let e = gIdx.get(best.id); if (!e) gIdx.set(best.id, e = { at: [], coming: 0, way: [] }); e.coming++; e.way.push(v); }
    return t;
  };

  // ------------------------------ the day opens and closes ------------------------------
  // (once a day: at its opening hour, with its keeper at hand and something to serve; a day that could not open — the
  // shelf empty — opens later the same day once the keeper has bought; a day ended is not opened again)
  // (a day cut short — its keeper away, the tavern fallen — may open again the same day; one that closed is closed)
  const openedToday = b => A.all().some(op => op.def === 'taverna' && op.at === b.id && op.data && op.data.day === S_().day && (live(op) || op.st === 'ok'));
  function open(b) {
    const S = S_(); const k = keeperOf(b); if (!k || !atHand(k) || !G.inSim || T.dia(b) || openedToday(b) || !inHours(b)) return null;
    if (!T.menu(b).length) return null;
    if (TC() && TC().shut(b)) return null; // (the war at the door, the fire close by: not tonight — D-668)
    // (the day's book: served, takings, what the keeper paid for the stock — «gasto»: a house's .custo is what it cost its
    // family, L-236, and only act-casa.js and social.js write it —, wants, refusals; and the night's music: the sets played, who
    // played them, the musician of the moment, when the next set may be)
    const op = A.start('taverna', { at: b.id, set: b.set, fac: G.Village.facOfSet(b.set), to: 'b:' + b.id, why: 'dia', by: k.id, x: b.x + b.w / 2, y: b.y + b.h / 2,
      data: { day: S.day, servidos: 0, receita: 0, gasto: 0, vendas: {}, faltas: 0, recusas: 0, cheia: 0, mesa: {}, fila: [], q: 0, sets: 0, musicos: [], mus: 0, musT: 0, mesas: 0 } });
    if (op) A.join(op, k, 'dono');
    if (op && TF()) TF().prep(op, b); // (a feast tonight: the decorations, the bards, the dish — D-819)
    return op;
  }
  T.open = b => (G.inSim ? open(b) : null);
  function close(op, st, why) {
    const S = S_(); const b = S.buildings.get(op.at); const d = op.data;
    if (b && TF()) TF().fim(op, b); // (the feast over with the night)
    // (the ones still at the tables at the closing drank together: a tie between each two — G.Lacos.ato, 22b D-575)
    if (G.Lacos) { const ids = Object.keys(d.mesa); for (let i = 0; i < ids.length; i++) for (let j = i + 1; j < ids.length; j++) { const a = S.villagers.get(+ids[i]), c = S.villagers.get(+ids[j]); if (a && c) G.Lacos.ato(a, c, 'mesa'); } }
    // everyone out: what is still in the hands is finished in a hurry, and the last ones get up and walk out by the door (D-765)
    for (const id of Object.keys(d.mesa)) { const v = S.villagers.get(+id); if (!v) continue; finishCup(v, op); if (v.task && v.task.type === 'tavern' && v.task.op === op.id) G.Vg.endTask(v); }
    d.mesa = {}; d.fila = []; d.mus = 0;
    // (what lies on the tables — the body's order waiting, a plate's rest —: back to the shelf, the rest to the slop; the vessels taken up;
    // and the day's book into the house's memory of its regulars, D-800, D-804)
    // (a day whose tavern is gone — it burnt, fell, was pulled down — closes with no keeper of it: keeperOf asks the building, and the
    // close of the day of a tavern that fell threw there, the day left open over a ruin, L-2140)
    const k = b ? keeperOf(b) : null;
    emptyTables(op, b, k); if (b) remember(b, d);
    // (the cups the keeper was carrying go back to the shelf)
    for (const v of S.villagers.values()) if (v.carry && v.carry.op === op.id && v.carry.n > EPS && b) D.move('v:' + v.id, 'b:' + b.id, v.carry.k, v.carry.n, { op: op.id, code: 'taverna-volta', by: v.id, part: true });
    if (k && st === 'ok' && d.servidos >= 3) A.note(k, 'memory', `Um dia na taverna: ${d.servidos} servidos${coin(b) ? `, ${String(r2(d.receita)).replace('.', ',')} de receita e ${String(r2(d.gasto)).replace('.', ',')} de custo` : ''}${d.faltas ? `; faltou o que pediam ${d.faltas} ${d.faltas > 1 ? 'vezes' : 'vez'}` : ''}${d.sets ? `; ${d.sets === 1 ? 'uma música' : d.sets + ' músicas'} no estrado` : ''}.`);
    A.end(op, st, why);
  }
  T.close = (op, why) => { if (op && live(op) && G.inSim) close(op, 'ok', why || 'fechada'); };
  // (the day cut short by the world round it — the war, the fire —: it may open again when that is past, the same day — D-668)
  T.cut = (op, why) => { if (op && live(op) && G.inSim) close(op, 'int', why || 'interrompida'); };
  // once a second: the taverns that should open, open
  A.hooks.tick.push(function () {
    const S = S_();
    for (const set of S.settlements.values()) for (const b of E.byType(set.id, 'taverna')) if (!T.dia(b) && inHours(b)) open(b);
  });
  // (who is at a table: a person of the world at it by the errand of this day, or the god's body by its door)
  function atTable(v, op) {
    const m = op.data.mesa[v.id]; if (!m) return false;
    if (m.corpo) return A.isBody(v) && v.inside === op.at; // (the body at a table of its own seat, or at the counter: D-767)
    if (m.body) { const b = S_().buildings.get(op.at); return A.isBody(v) && !!b && G.dist(v.x, v.y, b.x + b.w / 2, b.y + b.h / 2) < Math.max(b.w, b.h) + 2.5; }
    return !!(v.task && v.task.type === 'tavern' && v.task.op === op.id && v.task.st >= 1);
  }
  function tick(op) {
    const S = S_(); const b = S.buildings.get(op.at); const d = op.data;
    if (!b || b.type !== 'taverna' || !b.built) return close(op, 'int', 'a taverna caiu');
    if (G.Village.facOfSet(b.set) !== op.fac) return close(op, 'int', 'a taverna mudou de dono');
    // (the world round it shuts it: the war at the door — who is at the tables hides there, the keeper bars or shelters —, the fire close
    // by — everyone out —; D-668, D-813)
    if (TC() && TC().shut(b)) return TC().fecha(op, b);
    // (the closing call, a little before the hour: the keeper calls, the tables get up and go out by the door — the sleepers woken —, D-807;
    // the god's body in the house, seated or standing, is told as the tables are — the world never moves it: the door stays unlocked
    // while it is in, In.doorState. The body alone at the closing heard nothing, and was locked in for the night, L-2160)
    // (the god's body at a game at the tables as the closing comes: the last game — the keeper says so and waits for it past the hour, to
    // the end of his patience, T.ULTIMA; nobody else stays, no game begins — D-963)
    { const h = T.horas(b); if (!d.fecha && d.day === S.day && S.time >= h.fecha - T.FECHA) { d.fecha = r1(S.clock); const ul = corpoJoga(b); if (ul) d.ultima = { t: r1(S.clock), ate: r4(h.fecha + T.ULTIMA) };
      if (Object.keys(d.mesa).some(id => !d.mesa[id].corpo) || bodyHere(b) || ul) { say(keeperOf(b), ul ? 'ultima_partida' : 'fechando', {}); tally(d, 'fechar', ul ? 'ultima' : 'hora'); } } }
    if (d.day !== S.day || !(inHours(b) || lastGame(op, b))) { if ((Object.keys(d.mesa).length || bodyHere(b)) && !d.fecha) say(keeperOf(b), 'fechando', {}); if (d.ultima && !inHours(b)) say(keeperOf(b), S.time >= d.ultima.ate ? 'ultima_tempo' : 'ultima_fim', {}); return close(op, 'ok', 'fechou'); }
    // (no keeper of it any more — the trade given to someone else, the keeper gone — for half a minute: the tavern closes,
    // and opens again when it has one)
    const kp = keeperOf(b);
    if (!kp) { if (!d.sem) d.sem = S.clock; else if (S.clock - d.sem > 30) return close(op, 'int', 'sem taverneiro'); } else d.sem = 0;
    // (someone waiting at a table: the keeper back to the counter, if free)
    if (d.fila.length) callKeeper(b, op);
    // (the god's body at the tables: its entry, D-767)
    corpoTick(op, b);
    // whoever left by another door (another errand, taken away, dead) is no longer at the tables
    for (const id of Object.keys(d.mesa)) { if (d.mesa[id].corpo) continue; const v = S.villagers.get(+id); if (!v || !atTable(v, op)) { if (v) finishCup(v, op); delete d.mesa[id]; } } // (the body's: corpoTick — its order waits)
    if (d.fila.some(id => !d.mesa[id])) d.fila = d.fila.filter(id => d.mesa[id]);
    // (a cup of the day in the hands of one taken from the round by another errand — the keeper called to the cave, to the war, to a fire —:
    // put down on the counter as he went, by the ledger; it went off in his hands, L-1986)
    { for (const v of S.villagers.values()) { const c = v.carry; if (!c || c.op !== op.id) continue; const t = v.task; if (!c || c.op !== op.id || !(c.n > EPS) || d.mesa[v.id] || (t && ((t.type === 'atender' && v.inside === b.id) || t.type === 'tavern') && t.op === op.id)) continue; D.move('v:' + v.id, 'b:' + b.id, c.k, c.n, { op: op.id, code: 'taverna-volta', by: v.id, part: true }); } }
    if (d.mus && !(d.mesa[d.mus] && d.mesa[d.mus].st === 6)) d.mus = 0;
    // (the most at the tables at once, for the day's book)
    const n = Object.keys(d.mesa).length; if (n > (d.mesas || 0)) d.mesas = n;
    // a cup set down where someone fell is spilt
    for (const o of (S.loose || []).slice()) if (o.op === op.id) D.use('g:' + o.id, o.k, o.n, { op: op.id, code: 'derramou' });
    // (the tables' own life: the toast, the game, the talk — D-806, D-810; the night's fire and light, burning what the house has — D-811)
    alive(op, b); burn(op, b);
  }

  // ------------------------------ a round: served, paid, drunk ------------------------------
  // the hand that gives a customer at a table what was asked (or the other thing on the shelf) — from the shelf (self: the customer
  // at the counter, the keeper away; the god's body that keeps the tavern) or from the server's own hands, the cup he brought to the
  // table (from: 'v:…', D-763) —, the price from the customer's house to the keeper's — both or neither, once (the key of the
  // round). → { ok, k, n | why }
  // (self: nobody to say «aqui está»)
  // (of0, dish0: the god's body's order — the part of the food asked, from the shelf at the counter, and the dish's own name, D-768)
  function serve(op, v, c, self, from0, k0, of0, dish0, n0) {
    const S = S_(); const b = S.buildings.get(op.at); const d = op.data; const m = d.mesa[c.id];
    if (!b || !m) return { ok: false, why: 'Não está mais na mesa.' };
    if (c.carry && c.carry.n > EPS) return { ok: false, why: 'Está com as mãos ocupadas.' };
    // (one serving oneself from the shelf with a slate open: it is paid first, as at the keeper's counter; the one who broke its term and
    // cannot pay it is not served by the house's shelf either — D-825, L-1989)
    if (self && coin(b) && T.fiado(b, c)) { T.cobra(b, c, keeperOf(b)); if (T.caloteiro(b, c)) return { ok: false, why: 'Primeiro paga o que deve.' }; }
    const src = from0 || 'b:' + b.id;
    const item = from0 ? brought(b, k0, n0) : pickItem(b, m); if (item && dish0) item.dish = dish0;
    if (item && item.k !== 'food' && !G.Vg.grown(c)) { d.fila = d.fila.filter(id => id !== c.id); m.out = 1; return { ok: false, why: T.menor(c, item.k) }; } // (the drink never reaches the hands of one not grown: D-2140)
    if (item && !of0 && item.of) of0 = item.of; // (the feast's plate: of the part it is of, D-820)
    if (!item) { d.faltas++; say(v, 'acabou', { bem: m.want === 'food' ? 'a comida' : 'a bebida' }); m.out = 1; return { ok: false, why: 'Acabou.' }; }
    const key = 'tv:' + op.id + ':' + d.q;
    // (a round the god's body paid for the table: from its coins, while it has them — D-808)
    const pay = m.paga ? S.villagers.get(m.paga) : null; const payer = pay && coin(b) && canPay(pay, item.p) ? pay : c;
    // (the round of the house — the feast's, the bards' — is the keeper's, given from his shelf; the round on the slate is owed: neither
    // takes a coin now, D-821, D-825)
    const casa = !!m.casa || !!(TF() && TF().naCasa(b, c)); const fiado = !casa && !!m.fiado;
    const code = casa ? 'rodada-casa' : fiado ? 'fiado' : 'taverna';
    const from = coin(b) && !casa && !fiado ? E.coinRef(payer) : null;
    if (from && D.get(from, 'moedas') + EPS < item.p) { d.recusas++; say(c, 'sem_dinheiro', {}); m.out = 2; return { ok: false, why: 'Sem dinheiro para pagar.' }; }
    // (the dish's part, for the day's book: what the plate is of — the part asked, or the next of the food by the rule)
    const pt = item.k === 'food' ? (of0 ? (Array.isArray(of0) ? of0[0] : of0) : OR() ? OR().next(src, 'food') : null) : null;
    // who cannot hold a cup (both arms lost) is given to eat and to drink by the hand that serves (D-152, L-693): the cup goes
    // from the shelf to the server's hand — the same round in the book, paid the same — and from that hand to the mouth, there
    // and then; nobody is served so at a counter with no keeper. Before, the cup never fitted the customer's hands: the customer
    // waited, left unserved, and came back every night
    const fed = D.strength(c) <= 0;
    if (fed && self) return { ok: false, why: 'Não consegue se servir.' };
    let r;
    if (fed && from0) {
      // (the cup already in the server's hand: from it to the mouth — the round in the book as any — and the price)
      r = D.use(src, item.k, item.n, { op: op.id, code, by: c.id, mine: true, key });
      if (r.ok && from) D.move(from, payeeOf(b), 'moedas', item.p, { op: op.id, code: 'taverna', by: v.id, key: key + ':p' });
    } else {
      const to = 'v:' + (fed ? v.id : c.id);
      const of = of0 || undefined;
      r = from ? D.swap([src, to, item.k, item.n], [from, payeeOf(b), 'moedas', item.p], { op: op.id, code: 'taverna', by: v.id, key, of })
        : D.move(src, to, item.k, item.n, { op: op.id, code, by: v.id, key, of });
      if (r.ok && fed) D.use(to, item.k, item.n, { op: op.id, code: item.k === 'food' ? 'refeicao' : 'bebida', by: c.id, mine: true, key: key + ':boca' });
    }
    if (!r.ok) return { ok: false, why: r.why || 'Não deu.' };
    d.q++; d.servidos++; d.vendas[item.k] = r2((d.vendas[item.k] || 0) + item.n); if (from) d.receita = r2(d.receita + item.p);
    const bk = item.k === 'food' ? 'food:' + (pt || '?') : item.k; book(d, c.id, bk);
    if (payer !== c && !casa && !fiado) { delete m.paga; d.rodadas = (d.rodadas || 0) + 1; if (G.Lacos) G.Lacos.ato(payer, c, 'dadiva'); }
    if (casa) { delete m.casa; d.casa = (d.casa || 0) + 1; }
    if (fiado) { delete m.fiado; T.anota(b, c, item.p, v); d.fiado = r2((d.fiado || 0) + item.p); }
    if (item.festa) d.banquete = (d.banquete || 0) + 1;
    if (G.Urban) G.Urban.noteB(b, 'noite', 1); // (the life of the quarter: a round served)
    m.st = fed ? 4 : 3; m.k = item.k; m.cup = r1(S.clock); if (!m.corpo) veio(m); if (fed) taste(c, item.k, b);
    d.fila = d.fila.filter(id => id !== c.id);
    // (the regular greeted by name with «o de sempre» — D-804)
    if (!self) { const sp = T.sempre(b, c); say(v, sp && sp.key === bk ? 'servir_sempre' : 'servir_taverna', { bem: item.dish || T.nome(item.k, b), nome: c.name }); }
    if (c.task && c.task.type === 'tavern' && c.task.op === op.id) { c.task.st = m.st; c.actT = 0; }
    return { ok: true, k: item.k, n: item.n, p: from ? item.p : 0 };
  }
  T.serve = (op, v, c) => (G.inSim && op && live(op) ? serve(op, v, c) : { ok: false, why: '' });
  // (what was asked, of the shelf's — or the other thing on it on the first round)
  function pickItem(b, m) {
    // (a regular's own drink, when the shelf has it — «o de sempre», D-804)
    if (m.want !== 'food' && m.sk && T.DOSE[m.sk] && D.free('b:' + b.id, m.sk) >= T.DOSE[m.sk] - EPS) return { k: m.sk, n: T.DOSE[m.sk], p: T.PRICE.drink };
    const menu = T.menu(b); const asked = m.want === 'food' ? menu.find(x => x.k === 'food') : menu.find(x => x.k !== 'food');
    const it = asked || (m.r === 0 ? menu[0] : null); // (on the first round one takes what there is; later, only what one wants)
    // (the feast's dish: the plate of the night, of its part and more of it, while the shelf has enough — D-820)
    if (it && it.k === 'food') { const pf = TF() ? TF().pratoFor(b) : null; if (pf) return { k: 'food', n: pf.n, p: T.PRICE.food, dish: pf.dish, of: pf.of, festa: 1 }; }
    return it;
  }
  // (what the server brought in his hands: a round of it — n0, what he filled at the counter: the feast's plate takes more)
  function brought(b, k, n0) { return k === 'food' ? { k: 'food', n: n0 > EPS ? n0 : 1, p: T.PRICE.food, dish: T.dish(b), festa: n0 > 1 + EPS ? 1 : 0 } : k && T.DOSE[k] ? { k, n: n0 > EPS ? n0 : T.DOSE[k], p: T.PRICE.drink } : null; }
  // (a cup downed at once: the drinking match's round — taverna-festa.js, D-823)
  T.gole = (v, op) => (G.inSim && op && live(op) ? finishCup(v, op) : null);
  const r1 = x => Math.round(x * 10) / 10;
  // what was served, eaten or drunk (in the ledger: the meal, the round) — and what it does to one
  function finishCup(v, op) {
    const c = v.carry; if (!c || c.op !== op.id || !(c.n > EPS)) return null;
    // (not the server's: the cups carried to the tables are the shelf's until they are handed over)
    if (v.task && v.task.type === 'atender' && v.task.op === op.id) return null;
    const k = c.k;
    if (k !== 'food' && !G.Vg.grown(v)) { D.move('v:' + v.id, 'b:' + op.at, k, c.n, { op: op.id, code: 'taverna-volta', by: v.id, mine: true }); return null; } // (back to the shelf, not drunk: D-2140)
    const r = D.use('v:' + v.id, k, c.n, { op: op.id, code: k === 'food' ? 'refeicao' : 'bebida', by: v.id, mine: true });
    if (!r.ok) return null;
    taste(v, k, S_().buildings.get(op.at), r.n); return k;
  }
  // what a meal or a round does to one (from one's own cup, or from the server's hand)
  // (n: what of the good went down — a round when not said; 0, already in the body sip by sip: the god's, T.bite)
  function taste(v, k, b, n) {
    const S = S_();
    if (k === 'food') { v.hunger = Math.max(0, v.hunger - 35); return; }
    // (the rounds of the day, for the morning after — tavern.js —; the drink in the body is G.Ebrio's, by what the drink is: T2, D-831)
    v.drinks = (v.drinks || 0) + 1; v.drinkDay = S.day;
    if (b) b.served = (b.served || 0) + 1;
    if (G.Ebrio && n !== 0) G.Ebrio.dose(v, k, n);
  }
  // what one asks for: a meal when hungry (and there is one), a round otherwise
  const want = (v, b) => (v.hunger > 40 && D.free('b:' + b.id, 'food') >= 1 - EPS ? 'food' : 'drink');
  // another round? a free evening, a sorrow, merry company — fewer with each one, none past the purse or the shelf
  function again(v, b, m) {
    if (m.r >= 4 + (G.Ebrio ? G.Ebrio.mais(v) : 0) || !T.menu(b).some(x => x.k !== 'food')) return false; // (the drunk past the usual four: T2)
    if (coin(b) && E.purse(v) + EPS < T.PRICE.drink && !T.fiadoOk(b, v, T.PRICE.drink)) return false;
    const tr = v.traits || [];
    const w = 0.25 + (tr.includes('Sociável') ? 0.25 : 0) + (tr.includes('Glutão') ? 0.2 : 0) + (v.mourn > 0 ? 0.3 : 0) - (tr.includes('Devoto') ? 0.15 : 0) - m.r * 0.12 + (G.Ebrio ? G.Ebrio.sede(v) : 0);
    return G.R() < w;
  }
  // (time to go home: the person's own hour — the bed time and a night out, T.leaveOf —; past the closing, or before the dawn)
  T.sleepy = v => { const t = v.task; const b = t && t.type === 'tavern' ? S_().buildings.get(t.id) : null; const s = S_().time; return s < 0.2 || (b ? s >= T.leaveOf(v, b) : s > 0.88); };
  const sleepy = v => T.sleepy(v);

  // ------------------------------ the customer (the errand 'tavern') ------------------------------
  // st 0 on the way to the door; 1 walking in, from the door to the seat; 2 at the table, waiting to be served (in the queue);
  // 3 with what was served in the hands — the cup lasts, sips and talk —; 4 given to eat or to drink by the server's hand;
  // 5 at the table between rounds, talking; 6 at the stage, playing (the musician of the night)
  T.HOME = 0.5; // (how much the way home weighs in the choice of a tavern)
  T.CUP = 14;   // (seconds of the world a cup lasts, at the least — and up to T.CUPX more, by the person: sips, and the talk between)
  T.CUPX = 8;
  T.MEAL = 8;   // (seconds over a plate)
  T.TALK = 14;  // (seconds at the table between one round and the asking for another, and between two looks at whether to stay)
  T.SELF = 12;  // (nobody at the counter this long: one serves oneself there)
  T.WAIT = 45;  // (waited this long for a round: one leaves unserved)
  const cupOf = v => T.CUP + T.CUPX * G.hash(Math.imul(v.id | 0, 61) + 41);
  // (the seconds of the world one's cup — or plate — lasts at the plain pace, and the wait the night did not count that it carries (D-961):
  // the 3D reads how much is drunk by it, P5)
  const pwOfV = v => { const t = v && v.task; const op = t && t.type === 'tavern' && t.op ? A.get(t.op) : null; return pwOf(op && op.data && op.data.mesa ? op.data.mesa[v.id] : null); };
  T.cupOf = v => cupOf(v) + pwOfV(v);
  T.mealOf = v => T.MEAL + pwOfV(v);
  // (at the table with someone to talk to: one at the same table — In.groupOf of the seats —, or a friend anywhere in the room)
  function company(v, b, op) {
    const d = op.data; const m = d.mesa[v.id]; if (!m) return false;
    for (const id in d.mesa) { if (+id === v.id) continue; const o = d.mesa[id]; if (o.st < 2) continue; if (m.g && o.g === m.g) return true; if (fond(v, S_().villagers.get(+id))) return true; }
    return false;
  }
  // the seat of one coming in (D-761): of the free ones, at the table where one's friends sit — the more one likes them, the
  // likelier —; else at a table where nobody sits yet (one's company may come); else any. Pure: the interiors give the list
  function seatFor(v, b, op, list) {
    const S = S_(); const d = op.data; const score = new Map(), taken = new Set();
    for (const id in d.mesa) { const m = d.mesa[id]; if (!m.g) continue; const g = m.g; taken.add(g); const f = fond(v, S.villagers.get(+id)); if (f) score.set(g, (score.get(g) || 0) + f); }
    let best = null, bs = -1;
    for (const p of list) { const s = score.get(p.grp) || 0; const k = s > 0 ? 1000 + s : !taken.has(p.grp) ? 10 : 1; if (k > bs) { bs = k; best = p; } }
    return best;
  }
  T.seatFor = (v, b, list) => { const op = T.dia(b); return op ? seatFor(v, b, op, list) : null; };
  function walkB(v, t, b, dt, H) {
    // (to the door itself: one is in only from it — the way that ended across the street is the way again, twice: L-1927)
    const key = 'b' + b.id; const dr = G.Vg.door(b);
    if (t.wk !== key) { t.wk = key; if (!H.goto(v, dr[0], dr[1], false) && !H.goto(v, dr[0], dr[1], true)) { t.wk = null; return -1; } }
    if (H.move(v, dt)) { t.wk = null; if (G.dist(v.x, v.y, dr[0], dr[1]) < T.AT_DOOR) { t.rt = 0; return 1; } t.rt = (t.rt || 0) + 1; return t.rt > 3 ? -1 : 0; }
    return 0;
  }
  T.AT_DOOR = 0.75; // (tiles from the door's own point: at it — the walk in from there is the interiors', In.walkIn)
  function leave(v, t, op, H) {
    // (whoever leaves the table drank with the ones still at it: a tie with each — G.Lacos.ato, 22b D-575)
    if (op && op.data && op.data.mesa[v.id] && G.Lacos) for (const id of Object.keys(op.data.mesa)) { const o = S_().villagers.get(+id); if (o && o !== v) G.Lacos.ato(v, o, 'mesa'); }
    if (op && op.data && op.data.mesa[v.id]) { finishCup(v, op); delete op.data.mesa[v.id]; op.data.fila = op.data.fila.filter(id => id !== v.id); if (op.data.mus === v.id) op.data.mus = 0; }
    return H.end(v); // (up from the seat and out by the door, walking: D-765)
  }
  function order(v, t, b, op) { const S = S_(); const d = op.data; const m = d.mesa[v.id]; m.want = want(v, b); m.st = 2; if (!d.fila.includes(v.id)) d.fila.push(v.id); t.st = 2; t.wt = 0; v.actT = 0; m.nx = r1(S.clock + T.TALK); if (m.ws) m.ws = 0; callKeeper(b, op); }
  function runFregues(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id); const op = t.op ? A.get(t.op) : null;
    if (!b || !b.built || !op || !live(op)) return v.ebrioD > 0 && G.Ebrio ? G.Ebrio.aoChao(v) : leave(v, t, op, H); // (out of drink as the day ended: down at the door — T2)
    const d = op.data;
    if (!G.Vg.grown(v)) return t.st === 0 ? H.end(v) : leave(v, t, op, H); // (of a save from before the rule: up from the table and home — D-2140)
    if (t.st === 0) {
      if (!T.aberta(b)) return H.end(v);
      const r = walkB(v, t, b, dt, H); if (r < 0) return H.end(v); if (r === 0) return;
      if (full(b, op)) { d.cheia++; G.Vg.emote(v, 'sad', 1); say(keeperOf(b), 'cheia', {}); return H.end(v); }
      // (a seat at the friends' table, kept for one while one is at the tavern — In.hold —; in by the door, and the walk to it)
      const In = G.Interiors; const pl = In && In.hold ? In.hold(v, b, SEAT_USES, L => seatFor(v, b, op, L), 1) : null;
      // (the last seat taken in this same moment by one who came in first: full after all — nobody sits in the air, nor stands)
      if (!pl && In && In.table && In.table(b)) { d.cheia++; G.Vg.emote(v, 'sad', 1); return H.end(v); }
      t.use = pl ? pl.use : 'sentar'; G.Vg.enter(v, b, t); v.tavDay = S.day;
      // (the step's counts know it at once: one seat fewer, one fewer on the way)
      if (rIdx && rS === S && rT === S.clock && rIdx.has(b.id)) rIdx.set(b.id, rIdx.get(b.id) - 1);
      if (gIdx && gS === S && gT === S.clock && gIdx.has(b.id)) { const e = gIdx.get(b.id); e.coming = Math.max(0, e.coming - 1); e.way = e.way.filter(o => o !== v); e.at.push(v); }
      d.mesa[v.id] = { t: r1(S.clock), r: 0, want: want(v, b), st: 1, it: pl ? pl.item : 0, q: pl ? pl.q : -1, g: pl && In.groupOf ? In.groupOf(b, pl.item) : 0, nx: 0, cup: 0 };
      // (a regular's own drink, the house remembers — and tonight's visit, in the day's book: D-804)
      { const sp = T.sempre(b, v); if (sp && sp.k && sp.k !== 'food') d.mesa[v.id].sk = sp.k; book(d, v.id, null); }
      t.st = 1; v.actT = 0; return;
    }
    const m = d.mesa[v.id]; if (!m) return leave(v, t, op, H);
    if (v.ebrioD > 0 || m.dz) return caidoMesa(v, t, b, op, m, H); // (passed out of drink at the tables: the house's — T2, below)
    if (t.st === 1) { // walking from the door to the seat
      if (G.Vg.entering(v)) { v.act = ''; return; }
      say(v, 'pedir_taverna', { bem: m.want === 'food' ? T.dish(b) : T.nome(drinkOn(b) || 'cerveja') });
      return order(v, t, b, op);
    }
    noite(m, dt); // (the night's clock: the cup, the plate and the talk between the rounds go by it — D-961)
    // (at a game with the god's body: held at the table to its end — nothing of the evening takes one from it, only what cannot wait, 3 or
    // more: the fire, the panic, the war, the faint; D-962)
    const held = segura(v); if (held && !(t.pri >= T.SEGURA)) { t.pj = t.pri; t.pri = T.SEGURA; } else if (!held && t.pj !== undefined) { t.pri = t.pj; delete t.pj; }
    // (the closing call: up and out by the door, each a moment after the other — the one dozing woken first —, D-807; who plays the body's
    // last game stays for it, D-963)
    if (d.fecha && t.st !== 6 && !held && S.clock >= d.fecha + T.SAI * G.hash(Math.imul(v.id | 0, 89) + 7)) { if (m.zz) m.zz = 0; return leave(v, t, op, H); }
    // (the game of tablets keeps one past one's hour till it ends, T5; the arm wrestle, the match: to their end; the storm outside: one stays under the roof past one's hour — D-816)
    if ((sleepy(v) && !m.zz && !held && !(G.Cartas && G.Cartas.prende && G.Cartas.prende(v)) && !(TF() && TF().ocupado(v, op)) && !(TC() && TC().of(b).tempestade && S.time < T.horas(b).fecha)) || !(inHours(b) || lastGame(op, b))) return leave(v, t, op, H);
    if (t.st === 6) return playing(v, t, b, op, dt, H);
    if (t.st === 7 || t.st === 8) return selfServe(v, t, b, op, dt, H);
    if (t.st === 9) { // dancing by the stage while the song is on (D-806); the song over, or worn out, back to one's seat — kept for one
      v.act = 'danca'; t.pose = undefined; life(v, t, b, op, dt);
      if ((musicOn(op) || ebDanca(v, m)) && v.energy > T.DANCA_E - 12 && !brawls.has(v.id)) return;
      t.use = m.use || 'sentar'; t.near = null; t.st = 5; m.st = 5; m.nx = r1(S.clock + T.TALK); v.actT = 0; return;
    }
    const talk = company(v, b, op); const sit = talk ? 'sittalk' : 'sit';
    // (nothing for one — the shelf out of what was asked, no coin for it —: with company at the table one stays for the talk, the
    // round of the others, till one's hour; alone, home)
    if (m.out) { if ((!talk || m.out === 2) && !held) return leave(v, t, op, H); m.out = 0; d.fila = d.fila.filter(q => q !== v.id); t.st = 5; m.st = 5; m.nx = r1(S.clock + T.TALK); m.dry = 1; }
    if (t.st === 2) { // at the table, waiting to be served
      if (v.carry && v.carry.op === op.id) { t.st = 3; v.actT = 0; m.st = 3; m.cup = r1(S.clock); veio(m); return; }
      v.act = sit; t.pose = talk ? 'sittalk' : undefined; t.wt = (t.wt || 0) + dt;
      // (waiting for the round, the hands free: the bones of the table's game, the claps and the song of the music on — D-806; on the
      // feast's night who would dance to the song gets up for it from the wait as well: the round not yet taken leaves the queue and is
      // asked again after the song — the ring of D-822, L-1988)
      if (!brawls.has(v.id) && !(v.carry && v.carry.n > EPS)) { const j = d.jogo && m.g ? d.jogo[m.g] : null; const jd = G.JogoDados ? G.JogoDados.ato(v) : null; const a = j && j.quem.includes(v.id) ? 'jogo-ossos' : jd || (musicOn(op) && !d.fecha ? listen(v, m, d) : ''); if (a === 'jogo-ossos' || a === jd) v.act = a; else if (a === 'danca' && d.festa && !m.vem && !d.fecha && !held && !(TF() && TF().ocupado(v, op)) && !answering(m)) { d.fila = d.fila.filter(q => q !== v.id); toDance(v, t, b, op, m); v.act = shown(d, m, 'danca'); return; } else if (a && a !== 'danca') v.act = shown(d, m, a); const fa = !jd && TF() ? TF().actOf(v, m, op, b) : null; if (fa === 'torcer') { v.act = fa; const ev = TF().torcida(op, m); if (ev && m.tor !== ev[0]) { m.tor = ev[0]; tally(d, 'torcer', ev[1]); } } }
      if (G.Cartas && G.Cartas.ato && !brawls.has(v.id)) { const cj = G.Cartas.ato(v); if (cj) v.act = cj; } // (the tablets' game at the table: T5)
      // (nobody at the counter for a while — the keeper away —: one gets up, walks to the counter, serves oneself there and pays
      // as to the keeper, and walks back to one's seat, kept — L-1930; a tavern with no buyer's place at its counter, at the table)
      // (one at a time at the buyer's place: with another there — a guest at his own round, the body —, one waits, never pushes him off it,
      // L-1987; and the one past his slate's term without the coins for it does not serve himself: the house's shelf is not his, L-1989)
      if (t.wt > T.SELF && !serving(b, op) && !m.vem && !counterTaken(b) && !(coin(b) && T.caloteiro(b, v) && E.purse(v) + EPS < T.fiado(b, v).deve + T.PRICE.drink + T.FIADO_PAGA)) {
        const In = G.Interiors; const seat = In && In.placeOf ? In.placeOf(v) : null; m.use = t.use; t.use = 'comprar'; const ctr = seat ? In.placeOf(v) : null;
        if (ctr && ctr.use === 'comprar') { t.st = 7; t.ww = r1(S.clock + G.Vg.within(v, b, seat, ctr)); v.actT = 0; return; }
        t.use = m.use; const r = serve(op, v, v, true); t.wt = r.ok ? 0 : t.wt; if (r.ok) return;
      }
      if (t.wt > T.WAIT && !held) { d.recusas++; say(v, 'sem_servico', {}); return leave(v, t, op, H); }
      life(v, t, b, op, dt); return;
    }
    if (t.st === 3) { // eating or drinking what was served: the cup lasts — the sips, and the talk between them
      const c = v.carry; if (!c || c.op !== op.id) { t.st = 5; m.st = 5; m.nx = r1(S.clock + T.TALK); return; }
      const a = S.clock - (m.cup || S.clock); const food = c.k === 'food'; const dur = (food ? T.MEAL : cupOf(v)) + pwOf(m); const sip = AN.beber.dur * G.paceCorpo;
      // (the first draught as the cup comes, one at its middle, the last at its end; the talk of the table between — the cup by the night's
      // clock, the draughts in the seconds of the world, more of them in a cup the night makes longer: D-961)
      const drinking = food || (G.paceCorpo < 1 ? goles(a, dur, sip, G.paceCorpo) : a < sip || (a >= dur / 2 && a < dur / 2 + sip * 0.5) || a >= dur - sip * 0.5);
      v.act = drinking ? (food ? AN.comerMesa.act : AN.beber.act) : sit; t.pose = food ? 'eat' : talk ? 'sittalk' : undefined; // (the plate on the table, the hand from it to the mouth: D-769)
      if (food) m.comido = r2(Math.min(1, a / dur)); // (how much of the plate is eaten, by the meal's time: P5)
      // (the toast of the friends at the table, the cups raised together: a round just come, or one of them just sat down — D-806)
      { const br = !food && d.brinde && m.g ? d.brinde[m.g] : null; if (br && S.clock - br.t < T.BRINDE && br.quem.includes(v.id)) v.act = 'brinde';
        else if (!food && musicOn(op) && listen(v, m, d) === 'cantar-junto') v.act = shown(d, m, 'cantar-junto'); }
      life(v, t, b, op, dt); if (t.st !== 3) return; // (up to the stage from the cup — a bard of a feast, D-822: the round's end is not his now, L-1985)
      if (a < dur) return;
      { const part = food && OR() ? OR().next('v:' + v.id, 'food') : null; const k0 = c.k; if (finishCup(v, op)) leaveVessel(d, b, m, v, k0, part, 0, 0); delete m.comido; } m.r++;
      if (S.time < T.leaveOf(v, b) - T.MIN && again(v, b, m)) return order(v, t, b, op);
      t.st = 5; m.st = 5; m.nx = r1(S.clock + T.TALK); v.actT = 0; return;
    }
    if (t.st === 4) { // given to eat or to drink by the server's hand (D-152): the same while at the table, nothing in the hands
      v.act = 'sit'; t.pose = m.k === 'food' ? 'eat' : undefined;
      life(v, t, b, op, dt); if (t.st !== 4) return;
      if (S.clock - (m.cup || S.clock) < (m.k === 'food' ? T.MEAL : cupOf(v)) + pwOf(m)) return; // (and the wait the night did not count: D-961)
      m.r++;
      if (S.time < T.leaveOf(v, b) - T.MIN && again(v, b, m)) return order(v, t, b, op);
      t.st = 5; m.st = 5; m.nx = r1(S.clock + T.TALK); return;
    }
    if (t.st === 5) { // at the table between rounds: the talk; now and then, another round — or home, with nobody to talk to
      v.act = sit; t.pose = talk ? 'sittalk' : undefined;
      life(v, t, b, op, dt); if (t.st !== 5) return; // (up to the stage: the next round is not asked for now — L-1985)
      if (answering(m)) return; // (the answer to what was done to one first: no doze, no song, no round meanwhile — L-2162)
      // (what one does between the rounds, by its cause — the doze, the bones, the song, the coin to the musician: D-806)
      if (t.st === 5 && d.mus !== v.id && !brawls.has(v.id) && !(d.expulsa && d.expulsa.b === v.id) && !(v.carry && v.carry.n > EPS)) { const a = mood(v, t, b, op, m); if (a) { v.act = a; if (a === 'cochilo') t.pose = undefined; if (t.st === 9) return; } }
      if (m.zz) return; // (dozing: no round more, no going home at one's hour — till the closing, or one wakes)
      if (G.Cartas && G.Cartas.prende && G.Cartas.prende(v)) return; // (in the middle of a game of tablets: the table holds one — T5)
      if (S.clock < (m.nx || 0)) return;
      m.nx = r1(S.clock + T.TALK);
      if (S.time < T.leaveOf(v, b) - T.MIN && again(v, b, m)) return order(v, t, b, op);
      if (!talk) return leave(v, t, op, H);
      return;
    }
    return leave(v, t, op, H);
  }
  // the evening inside: a song at the stage at the musician's own hour, and now and then a fight between two who drank too much
  // (court.js had them at the door; here they happen among the people at the tables)
  const brawls = new Map(); G.worldHooks.push(() => brawls.clear());
  T.brawling = v => brawls.has(v.id);
  // the musician of the night (D-764): of who sits at the tables between rounds, the most outgoing and open of those who play —
  // the índole's ext and abe, or the sociable —, at an hour of their own after the room has three, goes up to the stage — the
  // musician's place of the plan, 'tocar' — and plays a set of T.SET seconds on the people's instrument (G.Inv's kit gives it: the
  // lyre, the drum, of what the people had), rests T.REST, plays again while the night lasts. The bard, the trade, is its own patch
  T.SET = 12; T.REST = 9;
  T.MUSE = 1.1; // (ext + abe, of 2: who plays)
  const muse = v => ax(v, 'ext') + ax(v, 'abe') + (hasT(v, 'Sociável') ? 0.25 : 0);
  T.muse = muse; // (who plays: the bards of a feast are chosen by it, taverna-festa.js)
  T.musHour = v => 0.62 + 0.08 * G.hash(Math.imul(v.id | 0, 71) + 47);
  function life(v, t, b, op, dt) {
    const S = S_(); const d = op.data; const night = G.isNight() || G.isEvening();
    // (put out by the keeper: the two of the act — D-809)
    if (d.expulsa && d.expulsa.b === v.id) { v.act = 'expulsar'; const k = S.villagers.get(d.expulsa.a); if (k) G.faceTo(v, k.x - v.x, k.y - v.y); return; }
    // (the mourning: no music — D-816; the feast: its bards before anyone, from the opening, playing together — D-822)
    // (and who is answering what was done to him at the table — the drink in the face — or is in a brawl is not taken up to play now: the
    // answer comes first, even on a feast's night. The bard who led the feast went up to the stage with the drink on his face, L-2162)
    const quiet = !!(TC() && TC().calado(b)); const lead = !quiet && TF() ? TF().lider(op, b) : null; const held = answering(d.mesa[v.id]) || brawls.has(v.id);
    if (lead && !d.mus && S.clock >= (d.musT || 0) && (t.st === 5 || t.st === 2 || t.st === 3)) { if (lead === v && !held) { TF().toStage(op, v); startSet(v, t, b, op); TF().coro(op, b, v); } }
    else if (!quiet && night && !d.mus && S.clock >= (d.musT || 0) && t.st === 5) {
      // (once a look of the musician's own seat: the room of two or more, and the best of who would play there now)
      let n = 0, best = null, bs = T.MUSE;
      for (const id of Object.keys(d.mesa)) { const m = d.mesa[id]; if (m.body) continue; n++; const o = S.villagers.get(+id); if (!o || m.st !== 5 || !o.task || o.task.type !== 'tavern' || S.time < T.musHour(o) || answering(m) || brawls.has(o.id)) continue; if ((G.Cartas && G.Cartas.prende && G.Cartas.prende(o)) || segura(o)) continue; const s = muse(o); if (s > bs) { bs = s; best = o; } } // (who plays the tablets stays at the game: T5; and the body's game, D-962)
      if (n >= 2 && best === v) startSet(v, t, b, op); // (two at the tables: someone to play to — the living tavern, D-806)
      else if (n >= 2 && !best) d.musT = r1(S.clock + T.TALK);
    }
    const br = brawls.get(v.id);
    if (br) {
      const o = S.villagers.get(br.with);
      if (!o || br.t < S.clock) { brawls.delete(v.id); return; }
      // (with the fists, not a weapon: the shove and the blow of two at a table — the kit puts the sword in the hand of «fight», P7)
      v.act = 'shove'; G.faceTo(v, o.x - v.x, o.y - v.y);
      if (G.R() < dt * 1.5) { if (o.hp > 25) { G.Vg.damage(o, 2, 'brawl'); blood(op, br); if (G.R() < T.DERRUBA) spill(op, b, o); } o.stagT = S.clock + 0.3; G.Audio && G.Audio.at(v.x, v.y, 'hit'); }
      return;
    }
    if (ebLife(v, t, b, op, dt)) return; // (what the drink has one do at the tables, by who one is — T2, below)
    // (a fight has a cause: how quarrelsome the drunk one is, and whom of the drunk at the tables he dislikes — G.Convivio, 22b D-581)
    const cv = G.Convivio;
    if (G.Ebrio && G.Ebrio.bebado(v) && night && G.R() < dt * 0.006 * (cv ? cv.briga(v) : 1) && G.Vg.grown(v)) {
      let o = null;
      if (cv) o = cv.rival(v, Object.keys(op.data.mesa).filter(id => !brawls.has(+id) && !op.data.mesa[id].body));
      else for (const id of Object.keys(op.data.mesa)) { const q = S.villagers.get(+id); if (q && q !== v && G.Ebrio.bebado(q) && !brawls.has(q.id) && !op.data.mesa[id].body) { o = q; break; } }
      if (o) brawl(v, o, b, op);
    }
  }
  // (a brawl between two at the tables: who started it — a, the drunk one —, the time it lasts, the world's chance as it always was; the
  // first blow that lands is its first blood, and the keeper may put the one who started it out, D-809)
  function brawl(v, o, b, op) {
    const S = S_(); const cv = G.Convivio;
    const until = S.clock + G.rr(4, 7); brawls.set(v.id, { with: o.id, t: until, a: v.id }); brawls.set(o.id, { with: v.id, t: until, a: v.id });
    if (cv && cv.brigou(v, o)) { brawls.delete(v.id); brawls.delete(o.id); }
    if (G.Urban) G.Urban.noteB(b, 'crime', 1); // (the life of the quarter: a brawl)
    G.Vg.emote(v, 'angry', 3); G.Vg.emote(o, 'angry', 3);
    const set = S.settlements.get(b.set);
    if (G.R() < 0.35 || !(set && set._brawl)) { if (set) set._brawl = S.day; G.Village.log(G.pick([`Briga na taverna de ${set ? set.name : ''}: ${v.name} e ${o.name} beberam demais e saíram no braço.`, `${v.name} acusou ${o.name} de roubar no jogo de dados. A taverna de ${set ? set.name : ''} virou ringue.`, `Uma jarra voou na taverna de ${set ? set.name : ''}: ${v.name} e ${o.name}, bêbados, foram separados à força.`]), 'war', b.x, b.y); }
  }
  // (the cup knocked out of the hand of who is hit in a brawl: the drink spilt — by the ledger, «derramou» —, the cup on the floor by the
  // seat — of clay it breaks, of wood it rolls whole: the 3D says which by the people's ware — and the spill; until the keeper wipes them,
  // D-749. Kept in the day's book in the form the 3D reads, op.data.chao: [{ k: 'cacos' | 'poca', x, z, lv, bebida, n }])
  T.DERRUBA = 0.35;
  function spill(op, b, o) {
    const c = o.carry; if (!c || c.op !== op.id || c.k === 'food' || !(c.n > EPS)) return; const m = op.data.mesa[o.id]; const In = G.Interiors; const pl = In && In.placeOf ? In.placeOf(o) : null;
    const r = D.use('v:' + o.id, c.k, c.n, { op: op.id, code: 'derramou', by: o.id, mine: true, part: true }); if (!r.ok || !pl) return;
    const L = chaoOf(op.data); if (L.length >= 12) L.splice(0, 2); const h = G.hash(Math.imul(o.id | 0, 97) + L.length * 13 + 5) * 6.283; const at = m && m.it ? { it: m.it, q: m.q, g: m.g || 0 } : {};
    L.push(Object.assign({ k: 'cacos', x: r2(pl.x + Math.cos(h) * 0.35), z: r2(pl.z + Math.sin(h) * 0.35), lv: pl.lv || 0, bebida: c.k, n: 1, t: r1(S_().clock) }, at));
    L.push(Object.assign({ k: 'poca', x: r2(pl.x + Math.cos(h) * 0.55), z: r2(pl.z + Math.sin(h) * 0.55), lv: pl.lv || 0, bebida: c.k, n: r2(0.6 + r.n / (T.DOSE[c.k] || r.n) * 0.6), t: r1(S_().clock) }, at));
  }
  function blood(op, br) { const d = op.data; if (!d.briga && br && br.a) { const w = brawls.get(br.a); d.briga = { a: br.a, b: w ? w.with : 0, t: r1(S_().clock), k: 0 }; } }
  // (the god's hand — or a proof's —: two at the tables come to blows now, the first one the starter)
  T.briga = function (v, o) {
    if (!G.inSim || !v || !o || v === o) return false; const t = v.task; const op = t && t.type === 'tavern' ? A.get(t.op) : null; const b = op && live(op) ? S_().buildings.get(op.at) : null;
    if (!b || !op.data.mesa[v.id] || !op.data.mesa[o.id] || brawls.has(v.id) || brawls.has(o.id)) return false; brawl(v, o, b, op); return brawls.has(v.id);
  };
  // (at the counter for one's own round, the keeper away: the walk there, the round taken from the shelf and paid, the walk back to
  // the seat — st 7 there, 8 back)
  function selfServe(v, t, b, op, dt, H) {
    const S = S_(); const d = op.data; const m = d.mesa[v.id]; const In = G.Interiors;
    if (S.clock < (t.ww || 0)) { v.act = ''; return; }
    if (t.st === 7) {
      v.act = AN.servir.act; if (v.actT < AN.servir.contact) return;
      const r = serve(op, v, v, true); const ctr = In.placeOf(v); t.use = m.use || 'sentar'; const seat = In.placeOf(v);
      t.st = 8; m.st = r.ok ? 3 : 2; t.wt = 0; t.ww = r1(S.clock + G.Vg.within(v, b, ctr, seat)); v.actT = 0; return;
    }
    // (back at the seat: with the cup, the round; without, waiting again — or home, the shelf out of it)
    if (v.carry && v.carry.op === op.id) { t.st = 3; m.st = 3; m.cup = r1(S.clock); veio(m); v.actT = 0; return; }
    t.st = m.st === 5 ? 5 : 2; v.actT = 0; if (t.st === 2 && !d.fila.includes(v.id) && !m.out) d.fila.push(v.id);
  }
  // (up to the stage: the seat kept, the walk there — the musician's place of the plan; with none, the song at the table —, the set)
  function startSet(v, t, b, op) {
    const S = S_(); const d = op.data; const In = G.Interiors;
    const seat = In && In.placeOf ? In.placeOf(v) : null; d.mesa[v.id].use = t.use;
    t.use = (In && In.table && In.table(b) && (In.table(b).byUse.get('tocar') || []).length) ? 'tocar' : 'sentar';
    const stage = t.use === 'tocar' && In.placeOf ? In.placeOf(v) : null;
    const mt = seat && stage && stage.use === 'tocar' ? G.Vg.within(v, b, seat, stage) : 0;
    if (t.use === 'tocar' && !(stage && stage.use === 'tocar')) t.use = d.mesa[v.id].use || 'sentar'; // (the stage taken: at the table)
    t.st = 6; d.mesa[v.id].st = 6; d.mus = v.id; d.sets++; if (!d.musicos.includes(v.id)) d.musicos.push(v.id);
    t.mw = r1(S.clock + mt); t.me = r1(t.mw + T.SET); v.actT = 0;
  }
  function playing(v, t, b, op, dt, H) {
    const S = S_(); const d = op.data; const m = d.mesa[v.id];
    if (S.clock < t.mw) { v.act = ''; return; } // (walking to the stage)
    v.act = AN.tocar.act; t.pose = undefined;
    if (G.VR() < dt * 0.8 && G.FX && G.FX.floater) G.FX.floater(v.x + G.vrr(-0.2, 0.3), v.y - 0.1, G.vpick(['♪', '♫']), '#ffe9a8', 1.6);
    // (a bard round the stage: his set is the leader's — back to his seat when it ends, D-822)
    if (t.coro) { if (S.clock < t.me && d.mus && musicOn(op)) return; t.coro = 0; t.use = m.use || 'sentar'; t.near = null; t.st = 5; m.st = 5; m.nx = r1(S.clock + T.TALK); if (d.coro) d.coro = d.coro.filter(id => id !== v.id); v.actT = 0; return; }
    if (S.clock < t.me && (G.isNight() || G.isEvening() || (TF() && TF().noiteDe(b)))) return;
    // (the set over: the coins of who liked it thrown to the musician, D-806; back to one's seat, and a rest before the next)
    tips(op, b, v); if (d.pedida && d.pedida.mus === v.id) delete d.pedida;
    t.use = m.use || 'sentar'; t.st = 5; m.st = 5; m.nx = r1(S.clock + T.TALK); d.mus = 0; d.musT = r1(S.clock + T.REST); v.actT = 0;
  }

  // ------------------------------ the keeper ------------------------------
  // a customer waiting: serve; the shelf low and nobody waiting: buy at the store; the vat; and the counter, open
  // (in: the keeper behind the counter already — the counter again is no going out and in, t.stay)
  T.task = function (v, b, f, H, inn) {
    const op = T.dia(b); const busy = !!op && op.st === 'on' && (inHours(b) || lastGame(op, b)); const stay = inn || v.inside === b.id ? b.id : undefined; // (and the body's last game: D-963)
    if (busy && (op.data.fila.length || corpoNext(op.data))) return H.setTask(v, { type: 'atender', id: b.id, op: op.id, pri: 1.05, st: 0, stay }); // (and the god's body calling at a table: D-767)
    // (a door broken in: mended first, with nobody waiting — taverna-contexto.js, D-815)
    { const tc = TC() ? TC().consertoTask(v, b, H) : null; if (tc) return tc; }
    const need = restockPick(b, f, v); if (need) return H.setTask(v, { type: 'abastecer', id: b.id, k: need.k, n: need.n, of: need.of || undefined, pri: 1, st: 0 });
    const brew = TC() && TC().fome(b) && brewOf(f, b) === 'cerveja' ? null : O.task(v, b, f, H); if (brew) return brew; // (no grain to the vat in the hunger, D-817)
    if (busy) return H.setTask(v, { type: 'atender', id: b.id, op: op.id, pri: 1, st: 0, idle: 1, stay });
    return null;
  };
  // what the shelf lacks that the store has and the keeper can pay for: the day's meals and the grain of the vat; the people's
  // drink where it is not brewed (the wine, the mead)
  function restockPick(b, f, v) {
    if (v.carry && v.carry.n > EPS) return null;
    const ref = 'b:' + b.id; const d = drinkOf(f); const bw = brewOf(f, b); const brews = bw === 'cerveja';
    const cands = [];
    const food = D.get(ref, 'food'); const want = 6 + (brews ? 4 : 0) + (b.festa && b.festa.dia >= S_().day && b.festa.fase < 9 ? 6 : 0); // (and for a feast: more, D-820)
    // (with the vat's beer to brew and too little grain on the shelf, the food bought is grain — what the store has of it, 20h)
    const grain = brews && OR() && OR().amount(ref, 'food', OR().CEREAL) < 4 && OR().free('f:' + f.id, 'food', OR().CEREAL) >= 1 ? OR().CEREAL : null;
    if (food < want - 1 && (f.stock.food || 0) >= 16 && !(TC() && TC().fome(b))) cands.push({ k: 'food', n: want - food, of: grain, ja: food < 3 ? 2 : 0 }); // (none in the people's hunger, D-817)
    const seca = !drinkOn(b); // (not a cup to pour: as bad a night as no food)
    if (bw === 'pulque' && D.get(ref, 'aguamiel') < 4 && D.free('f:' + f.id, 'aguamiel') >= 1) cands.push({ k: 'aguamiel', n: 4 - D.get(ref, 'aguamiel'), ja: seca && D.get(ref, 'aguamiel') < 1 ? 2 : 0 });
    for (const k of [d.k, d.alt]) if (k && !BREW[k] && D.get(ref, k) < T.DOSE[k] * 4 && D.free('f:' + f.id, k) >= 1) { cands.push({ k, n: 2, ja: seca ? 2 : 0 }); break; }
    // (and what the night burns, D-811: the wood of the fire — and of the torch of ocote, where that is the light —, and what its people puts in
    // its lamp, in its candle, on the embers of its brazier, the first of its custom that the store has: G.Atmos.queima, D-1180; bought
    // before the doors open. With them open, only what the house lacks altogether — not a light to light, not a log for the fire —, with nobody
    // waiting at the counter (T.task) and time to come back: two trips fit in a morning, the food and the wood took both of them every day, and
    // the house stood in the dark night after night beside a store full of oil: T-2324. ja 1.5: none at all, before what is only low)
    const aberta = T.aberta(b), escura = T.semLuz(b), fria = !T.temLenha(b);
    if (!aberta || ((escura || fria) && S_().time < T.horas(b).fecha - T.ida(b))) {
      const Q = G.Atmos.queima(b); const lenha = T.LENHA_N + Q.ocote, falta = fria || (escura && !!Q.ocote);
      if (D.get(ref, 'wood') < lenha && D.free('f:' + f.id, 'wood') >= 4 && (!aberta || falta)) cands.push({ k: 'wood', n: lenha + 1 - D.get(ref, 'wood'), ja: falta ? 1.5 : D.get(ref, 'wood') < lenha * 0.7 ? 1 : 0 }); // (a night burns seven tenths of it)
      // (the best of the custom that there is, on the shelf or in the store: the tallow bought for the candle does not stand for the oil of the lamp)
      for (const [L, min] of aberta && !escura ? [] : [[Q.velas, VELA() * 2], [Q.oleos, T.OLEO * 2]].concat(aberta ? [] : [[Q.resinas, T.RESINA * 2]])) { const k = L.find(q => D.get(ref, q) >= min || D.free('f:' + f.id, q) >= 1); if (k && D.get(ref, k) < min && !cands.some(c => c.k === k)) cands.push({ k, n: 1, ja: D.get(ref, k) < min / 2 - EPS ? (escura && L !== Q.resinas ? 1.5 : 1) : 0 }); }
    }
    // (ja: what tonight cannot do without — nothing to eat or to drink first, then no fire, no light — before what the larder is merely short
    // of: one good a trip, few trips a morning, and the light stood last of the list, behind a larder that is short every day, L-2423; the
    // drink of a dry shelf had fallen behind it in its turn, L-2426)
    cands.sort((p, q) => (q.ja || 0) - (p.ja || 0));
    // (and the stuff of the deck the house lacks — the pottery's clay of the Greek's, the apiary's wax of the Roman's: G.JogosCasa, the J front, D-931)
    if (!T.aberta(b) && G.JogosCasa) for (const c of G.JogosCasa.falta(b, f)) if (!cands.some(x => x.k === c.k)) cands.push(c);
    // (T3, D-845: the house's cook buys and cooks the food, its brewer the grain or the honey of the vat — what the keeper still buys)
    for (const c of (G.TavernaOficios ? G.TavernaOficios.keeperBuys(b, cands) : cands)) {
      const n = Math.floor(Math.min(c.n, c.of ? OR().free('f:' + f.id, c.k, c.of) : D.free('f:' + f.id, c.k), D.room('v:' + v.id, c.k, { to: ref }), D.room(ref, c.k)) + EPS);
      if (n < 1) continue;
      if (coin(b) && D.get(E.coinRef(v), 'moedas') + EPS < r2(G.Dinheiro.atacado(f, c.k) * n)) continue;
      return { k: c.k, n, of: c.of || null };
    }
    return null;
  }
  // the purchase at the store's door: the goods into the arms, marked for the tavern, and the coins from the keeper's house to
  // the treasury — both or neither; a people without coin: the store gives (the people's tavern)
  function buy(v, b, f, k, n, of) {
    const ref = 'b:' + b.id;
    n = Math.floor(Math.min(n, of && OR() ? OR().free('f:' + f.id, k, of) : D.free('f:' + f.id, k), D.room('v:' + v.id, k, { to: ref }), D.room(ref, k)) + EPS);
    if (n < 1) return { ok: false, why: D.free('f:' + f.id, k) < 1 ? 'O armazém não tem.' : 'Não cabe mais.' };
    let r, cost = 0;
    if (coin(b)) {
      cost = r2(G.Dinheiro.atacado(f, k) * n); const from = E.coinRef(v);
      if (D.get(from, 'moedas') + EPS < cost) return { ok: false, why: 'Falta dinheiro para comprar.' };
      r = D.swap(['f:' + f.id, 'v:' + v.id, k, n], [from, 'f:' + f.id, 'moedas', cost], { code: 'atacado', by: v.id, to: ref, of: of || undefined });
      if (r.ok) { E.ensure(f); f.eco.sales += cost; }
    } else r = D.move('f:' + f.id, 'v:' + v.id, k, n, { code: 'taverna-povo', by: v.id, to: ref, of: of || undefined });
    if (!r.ok) return r;
    const op = T.dia(b); if (op && cost) op.data.gasto = r2(op.data.gasto + cost);
    return { ok: true, n, cost };
  }
  function runAbastecer(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id); const f = G.Fac.ofV(v);
    if (!b || !b.built || b.type !== 'taverna' || !f) return H.end(v);
    if (t.st === 0) { const s = G.Village.nearestDropoff(v.x, v.y, v.set); if (!s) return H.end(v); const r = walkStore(v, t, s, dt, H); if (r < 0) return H.end(v); if (r > 0) { t.st = 1; v.actT = 0; } return; }
    v.act = AN.examinar.act; if (v.actT < AN.examinar.contact) return;
    const r = buy(v, b, f, t.k, t.n, t.of); if (!r.ok) return H.end(v);
    return H.setTask(v, { type: 'carga', to: 'b:' + b.id, pri: 1, st: 0 });
  }
  // (to a store's front, as the deliveries go)
  function walkStore(v, t, b, dt, H) {
    const key = 's' + b.id;
    if (t.wk !== key) { t.wk = key; if (!G.Vg.gotoB(v, b, 0.2)) { t.wk = null; return -1; } }
    if (H.move(v, dt)) { t.wk = null; const [fx, fy] = G.Village.frontTile(b); if (G.dist(v.x, v.y, fx, fy) < 2.2 || G.dist(v.x, v.y, b.x + b.w / 2, b.y + b.h / 2) < Math.max(b.w, b.h)) { t.rt = 0; return 1; } t.rt = (t.rt || 0) + 1; return t.rt > 3 ? -1 : 0; }
    return 0;
  }
  // the keeper at work (D-763): at the counter, the first one waiting — and whoever waits at the same table for the same thing,
  // up to T.TRAY —; the cups filled at the counter from the shelf into his hands (the shelf's still: «taverna-caneca», bound to
  // the shelf), the walk to the table (the plan's walk, In.walkBetween), each one's handed over there and paid there (the round
  // in the book, «taverna»), and the walk back — a cup whose drinker left goes back to the shelf. st 0 to the door, 1 at the
  // counter, 2 filling, 3 on the way to the table, 4 at the table, 5 on the way back
  T.TRAY = 4;
  const counterOf = (b, v) => { const In = G.Interiors; return In && In.placeOf ? In.placeOf(v) : null; };
  function runAtender(v, t, dt, H) {
    const S = S_(); const b = S.buildings.get(t.id); const op = t.op ? A.get(t.op) : null;
    if (!b || !b.built || !op || !live(op) || !(inHours(b) || lastGame(op, b))) return backToShelf(v, b, op, H, true); // (the counter kept for the body's last game: D-963)
    const d = op.data;
    if (t.st === 0) {
      if (v.inside === b.id) { t.st = 1; v.actT = 0; t.wt = 0; t.use = 'vender'; return; } // (already behind the counter)
      const r = walkB(v, t, b, dt, H); if (r < 0) return H.end(v); if (r > 0) { t.st = 1; v.actT = 0; t.wt = 0; t.use = 'vender'; G.Vg.enter(v, b, t); } return;
    }
    if (G.Vg.entering(v) || S.clock < (t.ww || 0)) { v.act = ''; return; } // (walking: from the door, to a table, back)
    if (t.st === 1) {
      v.act = d.fecha && S.clock - d.fecha < T.FECHA_ATO ? 'fechar' : AN.servir.act; // (the closing called from the counter, D-807)
      // (cups or a plate of this day in the hands, for nobody's round — a save in the middle of one —: back to the shelf first. With
      // them the next round's cups did not fit his hands, and every guest after was told «acabou» all night: L-1932)
      if (v.carry && v.carry.op === op.id && v.carry.n > EPS) D.move('v:' + v.id, 'b:' + b.id, v.carry.k, v.carry.n, { op: op.id, code: 'taverna-volta', by: v.id, part: true });
      // (a brawl at the tables past its first blood: the keeper puts out the one who started it — if he is one who would, by his índole
      // and his strength —, before anything else, D-809)
      { const br = d.briga; if (br && !br.k) { const o = S.villagers.get(br.a); br.k = -1;
        if (o && brawls.has(o.id) && d.mesa[o.id] && brave(v)) { br.k = v.id; t.ex = o.id; t.corpo = null; t.cust = null; walkTo(v, t, b, o.id); t.st = 30; tally(d, 'expulsar', 'briga'); return; } } }
      // (one passed out of drink at the tables or on the floor of the house: dragged out to the street — T2, below)
      if (ebKeeper(v, t, b, op)) return;
      // (a feast tonight: the speech from the counter, when the room has its people — D-821)
      if (TF() && TF().fala(v, t, b, op)) return;
      // (the god's body at a table, calling — or its order nobody is fetching —: to it before the guests of the world, D-767)
      const cb = corpoNext(d);
      if (cb) {
        const m = cb.m; m.srv = v.id; t.corpo = cb.id; t.cust = null;
        if (m.cv === 'pedido') { t.k = m.pedido.k; t.of = m.pedido.of || null; t.n1 = t.k === 'food' ? m.pedido.n || 1 : T.DOSE[t.k] || 0.25; t.st = 12; v.actT = 0; return; }
        walkTo(v, t, b, cb.id); t.st = 10; return;
      }
      // (the body's order gone cold on a table: taken back first; the tables waiting to be cleared, between rounds every T.CHORE_N of
      // them on a busy night — D-800, D-806)
      { const ch = choreOf(b, op); if (ch && (ch.kind === 'volta' || (d.fila.length && (t.n || 0) - (t.nc || 0) >= T.CHORE_N))) { t.ch = ch; t.nc = t.n || 0; walkTo(v, t, b, ch.near); t.st = 20; return; } }
      const id = d.fila.find(q => d.mesa[q] && d.mesa[q].st === 2 && !d.mesa[q].body);
      const body = !id && d.fila.find(q => d.mesa[q] && d.mesa[q].body);
      // (nobody waiting a while: the keeper's day goes on — the shelf, the vat, or the counter again, staying in: T.task)
      if (!id && !body) {
        t.wt = (t.wt || 0) + dt;
        // (nobody waiting: the body's order cold on a table taken back; a table left with its cups and plates cleared and wiped; the
        // empty cups of a table taken up — D-800, D-806)
        if (t.wt > T.CHORE_WAIT) { const ch = choreOf(b, op); if (ch) { t.ch = ch; t.nc = t.n || 0; walkTo(v, t, b, ch.near); t.st = 20; return; } }
        // (the house without a light, or without a log: he does not wait for a slow evening — at the first lull he looks whether the store has it, once a wait: T-2324)
        if (!t.viu && t.wt > T.ESPIA) { t.viu = 1; if (T.semLuz(b) || !T.temLenha(b)) { const f = G.Fac.ofV(v), n = f && restockPick(b, f, v); if (n) { H.setTask(v, { type: 'abastecer', id: b.id, k: n.k, n: n.n, of: n.of || undefined, pri: 1, st: 0 }); return; } } }
        if (t.wt > (t.idle ? 25 : 8)) { const f = G.Fac.ofV(v); if (!(f && T.task(v, b, f, H, true))) return H.end(v); } return;
      }
      const c = S.villagers.get(id || body); if (!c) { d.fila = d.fila.filter(q => q !== (id || body)); return; }
      // (the god's body is served at the counter, as it always was: it walks to it itself)
      if (body) { t.st = 7; t.cust = [c.id]; v.actT = 0; return; }
      const m = d.mesa[c.id]; const item = pickItem(b, m);
      if (!item) { d.faltas++; say(v, 'acabou', { bem: m.want === 'food' ? 'a comida' : 'a bebida' }); m.out = 1; d.fila = d.fila.filter(q => q !== c.id); return; }
      // (the slate, D-825: what one owes paid first where one can; one who did not pay it is not served till he does; no coin for this one:
      // on the slate, if the keeper trusts him)
      if (coin(b) && T.fiado(b, c)) T.cobra(b, c, v);
      if (coin(b) && T.caloteiro(b, c)) { d.recusas++; say(v, 'fiado_nao', { nome: c.name }); m.out = 2; d.fila = d.fila.filter(q => q !== c.id); return; }
      if (coin(b) && !m.casa && !(TF() && TF().naCasa(b, c)) && !canPay(c, item.p) && T.fiadoOk(b, c, item.p, v)) { m.fiado = 1; say(v, 'fiado_sim', { nome: c.name }); }
      // (a regular whose own drink the shelf is out of: said so, by name, and the other one brought — D-804)
      if (m.sk && m.want !== 'food' && item.k !== 'food' && item.k !== m.sk) say(v, 'sempre_acabou', { nome: c.name, bem: THE[m.sk] || 'a bebida de sempre', outro: T.nome(item.k) });
      // (the others waiting at the same table for the same thing: one walk for all of them)
      const g = m.g || 0; const L = [c.id];
      if (g) for (const q of d.fila) { if (L.length >= T.TRAY || q === c.id) continue; const o = d.mesa[q]; if (o && o.st === 2 && !o.body && o.g === g && (o.want === 'food') === (item.k === 'food') && (!coin(b) || o.casa || o.fiado || canPay(S.villagers.get(q), item.p))) L.push(q); }
      if (coin(b) && !m.casa && !m.fiado && !(TF() && TF().naCasa(b, c)) && !canPay(c, item.p)) { d.recusas++; say(c, 'sem_dinheiro', {}); m.out = 2; d.fila = d.fila.filter(q => q !== c.id); return; }
      t.st = 2; t.cust = L; t.k = item.k; t.n1 = item.n; t.of = item.of || null; t.dish = item.festa ? item.dish : null; v.actT = 0; return;
    }
    if (t.st === 2) { // filling at the counter
      v.act = AN.encher.act; if (v.actT < AN.encher.contact) return;
      const L = t.cust.filter(q => d.mesa[q] && d.mesa[q].st === 2); const n = r2(t.n1 * L.length);
      const r = L.length ? D.move('b:' + b.id, 'v:' + v.id, t.k, n, { op: op.id, code: 'taverna-caneca', by: v.id, to: 'b:' + b.id, key: 'tc:' + op.id + ':' + d.q + ':' + L[0], of: t.of || undefined }) : { ok: false };
      if (!r.ok) { for (const q of L) { d.faltas++; d.mesa[q].out = 1; } if (L.length) say(v, 'acabou', { bem: t.k === 'food' ? 'a comida' : 'a bebida' }); t.st = 1; t.cust = null; return; }
      t.cust = L; for (const q of L) d.mesa[q].vem = 1; // (on its way: the guest waits for it, not for a self-service)
      const from = counterOf(b, v); t.near = L[0]; t.nearAt = nearSeat(L[0], b); const to = counterOf(b, v);
      t.st = 3; t.ww = r1(S.clock + (to && to.near ? G.Vg.within(v, b, from, to) : 0)); v.actT = 0; return;
    }
    if (t.st === 3) { t.st = 4; v.actT = 0; return; } // (at the table)
    if (t.st === 4) { // handing over, one by one, each paid
      v.act = AN.entregar.act; if (v.actT < AN.entregar.contact) return;
      for (const q of t.cust) { const c = S.villagers.get(q); const m = d.mesa[q]; if (m) delete m.vem; if (!c || !m || m.st !== 2 || !v.carry || v.carry.k !== t.k) continue; serve(op, v, c, false, 'v:' + v.id, t.k, null, t.dish || null, t.n1); }
      const from = counterOf(b, v); t.near = null; t.nearAt = null; t.use = 'vender'; const to = counterOf(b, v);
      t.st = 5; t.ww = r1(S.clock + G.Vg.within(v, b, from, to)); t.cust = null; v.actT = 0; return;
    }
    if (t.st === 5) { // back at the counter: a cup nobody took, to the shelf
      if (v.carry && v.carry.op === op.id && v.carry.n > EPS) D.move('v:' + v.id, 'b:' + b.id, v.carry.k, v.carry.n, { op: op.id, code: 'taverna-volta', by: v.id, part: true });
      t.st = 1; t.n = (t.n || 0) + 1; v.actT = 0; t.wt = 0;
      return;
    }
    // the god's body at its table (D-767): st 10 come to it, the menu opened with the house's word; 11 waiting there for the order;
    // 12 at the counter, filling what was asked; 13 come back with it; 14 handing it over, paid there — and the walk back, st 5
    // (st 50: the feast's speech from the counter — taverna-festa.js, D-821)
    if (t.st === 50) { if (TF() && TF().runKeeper(v, t, b, op, H)) return; t.st = 1; return; }
    if (t.st >= 10 && t.st <= 14) {
      const m = t.corpo ? d.mesa[t.corpo] : null; const c = m ? S.villagers.get(t.corpo) : null;
      const mineM = !!m && !!m.corpo && m.srv === v.id && !!c;
      if (t.st === 10) {
        if (!mineM || m.cv !== 'chama' || !m.seat) return corpoBack(v, t, b);
        v.act = 'listen'; faceTo(v, c);
        const L = cartaOf(b).filter(x => x.ok).slice(0, 2).map(x => x.nome); const bem = L.length > 1 ? L.join(' e ') : L[0] || 'pouca coisa';
        const hi = G.Falas ? G.Falas.hello(v).replace('Bom dia!', S.time >= 0.72 ? 'Boa noite!' : 'Boa tarde!') : ''; // (the evening's greeting)
        // (a regular of the house: by name, «o de sempre» — or, out of it today, said so and another thing offered — D-804)
        const sp = T.sempre(b, c); const its = cartaOf(b); const us = sp && sp.key ? its.find(x => keyOf(x) === sp.key || (sp.k === 'food' && x.k === 'food' && [].concat(x.of || []).includes(sp.of))) : null;
        const alt = its.find(x => x.ok && x !== us);
        m.ola = (m.falta ? say(v, 'carta_falta', { bem: m.falta }) : sp && sp.key && us && us.ok ? say(v, 'carta_sempre', { nome: c.name, bem: G.cap(us.nome) })
          : sp && sp.key && alt ? say(v, 'carta_sempre_falta', { nome: c.name, bem: theOf(sp), outro: alt.nome }) : say(v, 'carta_taverna', { nome: hi, bem })) || '';
        m.sempre = sp && sp.key && us && us.ok ? keyOf(us) : '';
        m.cv = 'carta'; m.ct = r1(S.clock); m.ck = (m.ck || 0) + 1; m.st = 1; delete m.falta; t.st = 11; v.actT = 0; return;
      }
      if (t.st === 11) {
        if (mineM && m.cv === 'carta') { v.act = 'listen'; faceTo(v, c); return; }
        if (mineM && m.cv === 'pedido' && m.pedido) { t.k = m.pedido.k; t.of = m.pedido.of || null; t.n1 = t.k === 'food' ? m.pedido.n || 1 : T.DOSE[t.k] || 0.25; walkTo(v, t, b, null); t.st = 12; return; }
        return corpoBack(v, t, b); // («agora não», the body up, the menu waited out)
      }
      if (t.st === 12) {
        if (!mineM || m.cv !== 'pedido' || !m.pedido) return corpoBack(v, t, b);
        v.act = AN.encher.act; if (v.actT < AN.encher.contact) return;
        // (what is in the hands already: the round asked — a save in the middle of it —, or something else of the day, to the shelf)
        const h = v.carry; const has = !!h && h.op === op.id && h.k === t.k && h.n >= t.n1 - EPS;
        if (h && h.n > EPS && !has && h.op === op.id) D.move('v:' + v.id, 'b:' + b.id, h.k, h.n, { op: op.id, code: 'taverna-volta', by: v.id, part: true });
        const r = has ? { ok: true } : D.move('b:' + b.id, 'v:' + v.id, t.k, t.n1, { op: op.id, code: 'taverna-caneca', by: v.id, to: 'b:' + b.id, key: 'tc:' + op.id + ':' + d.q + ':c' + t.corpo + ':' + r1(S.clock), of: t.of || undefined });
        // (the shelf out of it since the order — the god's hand, another round —: back to the table to say so, the menu again)
        if (!r.ok) { d.faltas++; m.falta = m.pedido.nome; delete m.pedido; delete m.guarda; m.cv = 'chama'; m.srv = 0; m.cs = r1(S.clock); say(v, 'acabou', { bem: m.falta }); t.corpo = null; t.st = 1; v.actT = 0; return; }
        m.vem = 1; walkTo(v, t, b, nearOf(m, t.corpo)); t.st = 13; return;
      }
      if (t.st === 13) { if (!mineM || m.cv !== 'pedido') return corpoBack(v, t, b); t.near = nearOf(m, t.corpo); t.st = 14; v.actT = 0; return; }
      // (st 14: handed over, one's hands free and the coin for it — else it goes back, and the screen says why)
      if (!mineM || m.cv !== 'pedido' || !m.pedido) return corpoBack(v, t, b);
      v.act = AN.entregar.act; faceTo(v, c); if (v.actT < AN.entregar.contact) return;
      delete m.vem; const p = m.pedido;
      // (the body up from its seat — or out of the house —: the order set down at the seat kept for it, and the call, D-800)
      if ((!m.seat || c.inside !== b.id) && m.guarda) return setDown(op, b, v, t, m, c);
      if (c.carry && c.carry.n > EPS) { m.cv = 'entre'; m.srv = 0; m.st = 5; m.mao = r1(S.clock); delete m.pedido; delete m.guarda; return corpoBack(v, t, b); }
      if (coin(b) && !canPay(c, p.k === 'food' ? T.PRICE.food : T.PRICE.drink)) { m.cv = 'entre'; m.srv = 0; m.st = 5; m.sem = r1(S.clock); delete m.pedido; delete m.guarda; return corpoBack(v, t, b); }
      const r = serve(op, v, c, false, 'v:' + v.id, p.k, null, p.nome, t.n1);
      if (r.ok) { m.cv = 'servido'; m.prato = p.nome; m.want = p.k === 'food' ? 'food' : p.k; m.pof = Array.isArray(p.of) ? p.of[0] : p.of || null; } else { m.cv = 'entre'; m.st = 5; }
      delete m.guarda;
      m.srv = 0; delete m.pedido; return corpoBack(v, t, b);
    }
    // the keeper's chores (D-800, D-806): st 20 on the way to the table, 21 at it — the cold order taken back, the table cleared and
    // wiped, the empty cups taken up —, and the walk back (st 5)
    if (t.st === 20) { t.st = 21; v.actT = 0; return; }
    if (t.st === 21) {
      const ch = t.ch; if (!ch) return corpoBack(v, t, b);
      v.act = ch.kind === 'volta' ? AN.servir.act : ch.kind === 'limpar' || ch.kind === 'chao' ? 'limpar-mesa' : 'recolher-canecas';
      if (v.actT < (ch.kind === 'volta' ? AN.servir.contact : T.CHORE)) return;
      chore(op, b, v, ch); t.ch = null; return corpoBack(v, t, b);
    }
    // the brawler put out (D-809): st 30 on the way to him, 31 the act of the two — and out by the door he goes, not to come back tonight
    if (t.st === 30) { const o = S.villagers.get(t.ex); if (!o || !d.mesa[o.id]) { delete d.expulsa; return corpoBack(v, t, b); } t.st = 31; v.actT = 0; d.expulsa = { a: v.id, b: o.id, t: r1(S.clock) }; return; }
    if (t.st === 31) {
      const o = S.villagers.get(t.ex); if (!o || !d.mesa[o.id]) { delete d.expulsa; return corpoBack(v, t, b); }
      v.act = 'expulsar'; faceTo(v, o); if (v.actT < T.EXPULSA) return;
      say(v, 'expulsar', {}); const w = brawls.get(o.id); if (w) brawls.delete(w.with); brawls.delete(o.id);
      if (G.Lacos) G.Lacos.ato(v, o, 'atrito'); outOf(o, op); d.expulsos = (d.expulsos || 0) + 1; delete d.expulsa; delete d.briga; t.ex = 0;
      return corpoBack(v, t, b);
    }
    if (t.st === 40 || t.st === 41) return ebDrag(v, t, b, op, H); // (the one out of drink dragged out — T2, below)
    if (t.st === 7) { // the god's body at the counter: served there, from the shelf
      v.act = AN.servir.act; if (v.actT < AN.servir.dur) return;
      const c = S.villagers.get(t.cust[0]); if (c && d.mesa[c.id]) serve(op, v, c); else d.fila = d.fila.filter(q => q !== t.cust[0]);
      t.st = 1; t.cust = null; v.actT = 0; return;
    }
    return H.end(v);
  }
  const canPay = (c, p) => !!c && D.get(E.coinRef(c), 'moedas') + EPS >= p;
  // (the errand cut — the day over, the tavern gone —: a cup in the hands goes back to the shelf on the way out)
  function backToShelf(v, b, op, H, end) {
    if (b && op && v.carry && v.carry.op === op.id && v.carry.n > EPS) D.move('v:' + v.id, 'b:' + b.id, v.carry.k, v.carry.n, { op: op.id, code: 'taverna-volta', by: v.id, part: true });
    if (op && op.data && v.task && v.task.cust) for (const q of v.task.cust) if (op.data.mesa[q]) delete op.data.mesa[q].vem;
    if (end) return H.end(v);
  }

  // ------------------------------ the god's body at a table (D-767, D-768) ------------------------------
  // The body sits down on a free seat of an open tavern — the plan's own place, taken by its hands (Possess.use, the verb «lugar») —
  // and is a guest at a table like anyone: its entry at the tables is made in the world's step (corpo: 1), and the keeper is
  // called to it. He walks to its table (the plan's walk, In.walkBetween), stands beside it (t.near: the floor by the one served,
  // turned to it) and says the house's word; the menu is open (cv 'carta') while he waits there — the body's screen shows what the
  // house has now (T.carta, only read: the people's drinks, the kitchen's dishes by what they are made of, the price, «não há») and
  // the order goes by the body's hands (Possess.apply → T.order). He goes back to the counter, fills the cup or the plate from the
  // shelf into his hands — of the dish asked, by the food's part (of: the rice, the fish; 20h) —, brings it and hands it over at
  // the table, paid there (serve, as anyone's round). The body drinks it a sip at a time and eats it a mouthful at a time (T.bite:
  // the Depot's use with the origin of what is eaten, the hunger down by what was eaten, the drink's effect at its last sip), seated,
  // with the gestures of the table (mesa-clips.js); the cup it emptied stays on the table (atmos.js reads the entry). The bad cases:
  // up from the seat before it came — undone, nothing paid (the cup in his hands back to the shelf); no keeper to come — the body is
  // told the counter's way and serves itself there (cv 'carta', srv −1), as anyone does; the shelf out of what was asked — «não
  // há», and the keeper back at the table to say so; no coin for it — the screen says why; the keeper gone or taken in the middle —
  // called again, another or the counter; a save in the middle — the entry comes back (the order fetched again, what was served
  // in the hands); the god's hand on the shelf — the menu says what is left. None of it is asked without the body: the world
  // without it is the same
  T.CARTA = 50;   // (seconds of the world the keeper waits at the table with the menu open; then «quando quiser, é só chamar»)
  T.SIPS = 3;     // (the sips of a round,)
  T.BITES = 4;    // (the mouthfuls of a plate)
  T.CALL = 6;     // (seconds of the world seated with nobody to come: the body is told to serve itself at the counter)
  T.COUNTER = 0.4; // (tiles from the buyer's place at the counter — a metre and a half —: at it)
  const CV = T.CV = { chama: 'esperando quem atenda', carta: 'o cardápio aberto', pedido: 'o pedido a caminho', mesa: 'o pedido esperando na mesa', servido: 'servido', entre: 'entre um pedido e outro' };
  const bodyOf = () => { const a = S_().avatar; return a ? S_().villagers.get(a.id) || null : null; };
  // (the god's body in the tavern — the world's record, v.inside — and not of its house: a guest the closing is called to, L-2160)
  const bodyHere = b => { const v = bodyOf(); return !!v && v.inside === b.id && v.job !== b.id && v.home !== b.id; };
  // (the body's own place at a seat of this tavern: the plan's place its hands hold — Possess.useOf)
  const bodyUse = b => { const P = G.Possess; const u = P && P.useOf ? P.useOf() : null; return u && u.b === b.id && SEAT_USES.includes(u.use) ? u : null; };
  const holding = (v, op) => !!(v && op && v.carry && v.carry.op === op.id && v.carry.n > EPS);
  const groupOf = (b, it) => (G.Interiors && G.Interiors.groupOf ? G.Interiors.groupOf(b, it) : 0);
  // (where the one who buys stands at the counter, in tiles — In.bizSpot, the plan's selling piece —, and the body at it)
  function counterAt(b) { const In = G.Interiors; const s = In && In.bizSpot ? In.bizSpot(b, 0) : null; return s && s.buyer ? s.buyer : null; }
  const atCounter = (v, b) => { const c = counterAt(b); return !!c && G.dist(v.x, v.y, c[0], c[1]) < T.COUNTER; };
  // (the buyer's place at the counter taken by someone inside now: the plan has one, and no one more fits it)
  const counterTaken = b => { const In = G.Interiors; return !!(counterAt(b) && In && In.freePlace && !In.freePlace(b, 'comprar')); };
  // (the parts of the kitchen's food in the order the menu says them, and the dish each one is — the parts said alike are one dish)
  const MENU_FOOD = ['peixe', 'marisco', 'carne', 'arroz', 'trigo', 'cevada', 'milho', 'sorgo', 'horta', 'ovos', 'leite', 'fruta', 'mel', 'azeite', 'provisao', '?'];
  const DISH_M = Object.assign({}, DISH, { mel: 'pão com mel', azeite: 'pão com azeite', provisao: 'o prato do dia', '?': 'o prato do dia' });
  T.DISH_M = DISH_M;
  const drinkName = k => (Tv() && Tv().NAME[k] ? Tv().NAME[k][2] : 'uma bebida');
  // (what each dish is, as its line says it — by what it is made of, and where that came from: of the people's own work — the catch, the
  // fields, the slaughter or the hunt, the cows, the hens, the garden, the trees (G.Origem.madeBy: «do dia» only when it was today) —,
  // or come from elsewhere, the people making none of it in the T.FRESCO days and more its record covers (by the trade, a gift, a raid);
  // with no record of the people long enough — a save of before —, only what it is. D-803: nothing said that the world does not say)
  T.FRESCO = 4;
  const DESC_FOOD = { peixe: 'peixe cozido', marisco: 'mariscos cozidos', carne: 'carne assada na brasa', arroz: 'arroz cozido', trigo: 'pão de trigo com caldo quente', cevada: 'caldo grosso de cevada', milho: 'tortilhas de milho, quentes', sorgo: 'mingau de sorgo', horta: 'sopa de legumes', ovos: 'ovos cozidos', leite: 'coalhada fresca', fruta: 'frutas', mel: 'pão com mel', azeite: 'pão com azeite', provisao: 'das provisões guardadas', '?': 'o que a cozinha tem hoje' };
  const OWN_FOOD = { peixe: 'peixe do dia, da pesca do povo', marisco: 'mariscos da praia, catados pelo povo', carne: 'carne do abate e da caça do povo, assada na brasa', arroz: 'arroz das lavouras do povo', trigo: 'pão do trigo das lavouras do povo, com caldo', cevada: 'caldo da cevada das lavouras do povo', milho: 'tortilhas do milho das roças do povo', sorgo: 'mingau do sorgo das lavouras do povo', horta: 'sopa dos legumes das hortas do povo', ovos: 'ovos das galinhas do povo', leite: 'coalhada do leite dos currais do povo', fruta: 'frutas dos pomares e do mato, colhidas pelo povo', mel: 'pão com o mel das colmeias do povo', azeite: 'pão com o azeite do povo' };
  const AWAY = { peixe: 'peixe que veio de fora', marisco: 'mariscos que vieram de fora', carne: 'carne que veio de fora, assada', arroz: 'arroz que veio de fora', trigo: 'pão de trigo que veio de fora', cevada: 'caldo de cevada que veio de fora', milho: 'tortilhas de milho que veio de fora', sorgo: 'mingau de sorgo que veio de fora', horta: 'sopa de legumes que vieram de fora', ovos: 'ovos que vieram de fora', leite: 'coalhada que veio de fora', fruta: 'frutas que vieram de fora', mel: 'pão com mel que veio de fora', azeite: 'pão com azeite que veio de fora' };
  function descFood(fid, t) {
    if (!OWN_FOOD[t] || !OR() || !OR().madeBy) return DESC_FOOD[t] || '';
    const day = OR().madeBy(fid, t, T.FRESCO);
    if (day > 0) return t === 'peixe' && day !== S_().day ? 'peixe da pesca do povo' : OWN_FOOD[t];
    if (day === 0) return AWAY[t];
    // (no record long enough — a save of before, a world just begun —: what the people has the means to make now, else only what it is)
    return meansOf(fid, t) ? (t === 'peixe' ? 'peixe da pesca do povo' : OWN_FOOD[t]) : DESC_FOOD[t] || '';
  }
  // (the means a people has now to make a food: its farms of that grain, its fishermen, its hunters, butchers and pens, its pens of milk
  // and eggs, its fruit-pickers, its bee-keepers — read once a day of the world for each people; only read)
  const MEANS_ROLE = { peixe: ['pescador'], carne: ['cacador', 'acougueiro', 'pastor'], leite: ['pastor'], ovos: ['pastor'], fruta: ['fruticultor', 'coletor'], mel: ['apicultor'] };
  const means = new Map(); let meansDay = -1, meansS = null; G.worldHooks.push(() => { means.clear(); meansDay = -1; meansS = null; });
  function meansOf(fid, t) {
    const S = S_(); if (meansS !== S || meansDay !== S.day) { means.clear(); meansS = S; meansDay = S.day; }
    let m = means.get(fid);
    if (!m) { m = new Set(); means.set(fid, m);
      for (const b of S.buildings.values()) { if (!b.built || G.Village.facOfSet(b.set) !== fid) continue; if (b.type === 'farm' && G.Estates && G.Estates.grainFor) { const g = G.Estates.grainFor(b); if (g) m.add(g); } if (b.type === 'curral') { m.add('carne'); m.add('leite'); m.add('ovos'); } }
      const roles = new Set(); for (const v of S.villagers.values()) if (v.role && G.Fac.idOfV(v) === fid) roles.add(v.role);
      for (const k of Object.keys(MEANS_ROLE)) if (MEANS_ROLE[k].some(r => roles.has(r))) m.add(k); }
    return m.has(t);
  }
  T.meansOf = meansOf;
  T.descFood = (b, t) => descFood(G.Village.facOfSet(b.set), t);
  // (what each drink is: the beer of the house's vat by the grain it was brewed of — b.malte, D-802 —, or the people's store's; the pulque
  // of the agave's sap; the wine and the mead of the store)
  function descDrink(b, k, brew) {
    { const tc = G.TavernaOficios && G.TavernaOficios.desc(b, k); if (tc) return tc; } // (the beer and the mead of the house's brewer: T3, D-846)
    if (k === 'cerveja') { const g = T.malte(b); const nm = g && OR().FOOD[g] ? OR().FOOD[g].nome : ''; if (nm) return `cerveja de ${nm} da casa, da cuba`; return brew === 'cerveja' && b.malte && b.malte['?'] ? 'cerveja do armazém do povo' : brew === 'cerveja' ? 'cerveja da casa' : 'cerveja do armazém do povo'; }
    if (k === 'pulque') return brew === 'pulque' ? 'pulque da seiva do agave, da casa' : 'pulque do armazém do povo';
    if (k === 'mel') return 'hidromel de mel, do armazém do povo';
    if (k === 'vinho') return 'vinho das ânforas do armazém do povo';
    return 'do armazém do povo';
  }
  // the menu of the house (D-768, D-803), as its screen says it — only what is there, nothing made up: each drink on the shelf, and the
  // people's own drink «não há» only where the house makes it or the store has it to buy (an Aztec tavern with no agave says nothing of
  // a pulque it never had); each dish of the shelf's food by its part (the rice only with rice on the shelf, the fish only with fish),
  // the parts said alike as one dish, with where it came from; the plate of the day «não há» when the kitchen has nothing; the house's
  // price; how many rounds of it the shelf has, free. Pure
  function cartaOf(b) {
    const ref = 'b:' + b.id; const fid = G.Village.facOfSet(b.set); const f = G.Fac.get(fid); const dk = drinkOf(f); const out = [];
    const ks = []; for (const k of [dk.k, dk.alt].concat(DRINKS)) if (k && T.DOSE[k] && !ks.includes(k)) ks.push(k);
    const brew = f ? brewOf(f, b) : null;
    for (const k of ks) {
      const n = Math.floor(D.free(ref, k) / T.DOSE[k] + EPS);
      if (n < 1 && !(k === dk.k && (brew === k || (f && (f.stock[k] || 0) >= 1)))) continue;
      out.push({ id: k, k, of: null, sort: 'beber', nome: drinkName(k), p: T.PRICE.drink, n, ok: n >= 1, de: brew === k ? 'cuba' : 'armazem', desc: descDrink(b, k, brew) });
    }
    const O1 = OR(); const said = new Set(); const hunger = !!(TC() && TC().fome(b)); // (the people's hunger: no plate, D-817)
    // (the feast's dish in the place of the plain plate of its part, while there is enough: its name, its portion — D-820)
    const fe = TF() ? TF().noiteDe(b) : null; const pf = fe && fe.prato && !fe.prato.fim ? fe.prato : null;
    if (O1 && !hunger) for (const t of MENU_FOOD) {
      const nm = DISH_M[t]; if (!nm || said.has(nm)) continue; const parts = MENU_FOOD.filter(x => DISH_M[x] === nm);
      const n = Math.floor(O1.free(ref, 'food', parts) + EPS); if (n < 1) continue; said.add(nm);
      const fest = !!pf && parts.length === 1 && pf.de.includes(t); const nf = fest ? Math.floor(O1.free(ref, 'food', parts) / TF().PRATO_N + EPS) : 0;
      const ds = (G.TavernaOficios && G.TavernaOficios.desc(b, 'food', t)) || descFood(fid, t); // (the cook's dish: T3, D-846)
      if (fest && nf >= 1) out.push({ id: 'food:' + t, k: 'food', of: t, sort: 'comer', nome: pf.nome, p: T.PRICE.food, n: nf, ok: true, de: t, desc: `o prato da festa (${fe.causa}): ${ds}`, porcao: TF().PRATO_N, festa: 1 });
      else out.push({ id: 'food:' + t, k: 'food', of: parts.length > 1 ? parts : t, sort: 'comer', nome: nm, p: T.PRICE.food, n, ok: true, de: t, desc: ds });
    }
    else if (!hunger) { const n = Math.floor(D.free(ref, 'food') + EPS); if (n >= 1) out.push({ id: 'food', k: 'food', of: null, sort: 'comer', nome: T.dish(b), p: T.PRICE.food, n, ok: true, de: null, desc: 'o prato do dia' }); }
    if (!out.some(x => x.sort === 'comer')) out.push({ id: 'food', k: 'food', of: null, sort: 'comer', nome: 'o prato do dia', p: T.PRICE.food, n: 0, ok: false, de: null, desc: 'o que a cozinha tem hoje' });
    return out;
  }
  T.cartaOf = b => (b && b.type === 'taverna' ? cartaOf(b) : []);
  // how the menu of a house looks (D-768, only read): the people of the building (b.style — the people that built it — else the
  // people that keeps it), and its size and means now — the step of the tavern (the taberna, the taverna, the hospedaria: G.Escala),
  // the keeper's house (G.Atmos.rich), the great city it stands in, a shelf of many things —: the small and poor one is the slate on
  // the wall, chalked by hand with what it has today; the large or rich one, the menu with its border and a figure of each thing;
  // between, the board. → { tema, porte, pts, why }
  const THEMES = { romano: 1, grego: 1, egipcio: 1, nordico: 1, asteca: 1, classico: 1 };
  const SIZE = { taberna: 0, taverna: 1, hospedaria: 2 };
  T.look = function (b) {
    if (!b) return { tema: 'classico', porte: 'lousa', pts: 0, why: '' };
    const f = G.Fac.get(G.Village.facOfSet(b.set)); const set = S_().settlements.get(b.set);
    const tema = THEMES[b.style] ? b.style : f && THEMES[f.civ] ? f.civ : 'classico';
    const sz = SIZE[b.esc] || 0, rich = G.Atmos && G.Atmos.rich ? G.Atmos.rich(b) : 0, big = !!(set && (set.tier || 0) >= 4), many = cartaOf(b).filter(x => x.ok).length >= 4;
    const pts = sz + (rich >= 1 ? 1 : 0) + (big ? 1 : 0) + (many ? 1 : 0);
    const why = [sz ? b.esc : '', rich >= 1 ? 'casa de posses' : '', big ? 'cidade grande' : '', many ? 'muita coisa na prateleira' : ''].filter(Boolean).join(', ');
    return { tema, porte: pts >= 2 ? 'carta' : pts >= 1 ? 'quadro' : 'lousa', pts, why };
  };
  // what the body's hands and its screen read of it at a tavern (only read): the day, its entry, the seat its hands hold, the
  // keeper and whether he can come, the counter, what is in its hands of the house
  T.corpo = function (v) {
    if (!v || !A.isBody(v) || !v.inside) return null; const S = S_(); const b = S.buildings.get(v.inside);
    if (!b || b.type !== 'taverna' || !b.built) return null; const op = T.dia(b); if (!op || !live(op)) return null;
    const d = op.data; const m = d.mesa[v.id] && d.mesa[v.id].corpo ? d.mesa[v.id] : null; const u = bodyUse(b);
    const k = keeperOf(b); const can = !!k && k !== v && atHand(k); const c = holding(v, op) ? v.carry : null;
    // (the order on the table, D-800: what it is, still hot or not, and whether the body is on the seat kept for it; the keeper's call;
    // the regular's «o de sempre», D-804)
    const x = m && m.cv === 'mesa' ? naOf(d).find(q => q.id === m.na) : null;
    const mesa = x ? { nome: m.prato || T.nome(x.k, b), k: x.k, food: x.k === 'food', quente: S.clock - x.t < T.QUENTE, aqui: !!u && !!m.guarda && u.it === m.guarda[0] && u.q === m.guarda[1] } : null;
    return { op: op.id, b: b.id, open: T.aberta(b), cv: m ? m.cv : null, ck: m ? m.ck || 0 : 0, srv: m ? m.srv || 0 : 0, seat: !!u, it: u ? u.it : 0, mesa, guarda: !!(m && m.guarda), ch: m ? m.ch || 0 : 0, chegou: m ? m.chegou || '' : '', sempre: T.sempre(b, v), frio: m ? m.frio || 0 : 0,
      pedido: m && m.pedido ? { k: m.pedido.k, of: m.pedido.of, nome: m.pedido.nome } : null, falta: m ? m.falta || '' : '', sem: m ? m.sem || 0 : 0, mao: m ? m.mao || 0 : 0, so: m ? m.so || 0 : 0, ola: m ? m.ola || '' : '',
      hold: c ? { k: c.k, n: c.n, food: c.k === 'food', nome: (m && m.prato) || (c.k === 'food' ? T.dish(b) : drinkName(c.k)), dose: c.k === 'food' ? 1 : T.DOSE[c.k] || c.n } : null,
      keeper: k ? k.id : 0, can, serving: serving(b, op), counter: counterAt(b), atCounter: atCounter(v, b), moeda: !!coin(b), mine: k === v, cup: m ? m.cup || 0 : 0 };
  };
  T.carta = function (v) { const s = T.corpo(v); if (!s) return null; const b = S_().buildings.get(s.b); s.items = cartaOf(b); if (!G.Vg.grown(v)) s.items = s.items.map(x => (x.k === 'food' ? x : Object.assign({}, x, { ok: false, idade: T.menor(v, x.k) }))); s.price = n => money(b, n); return s; };
  T.holds = v => { const c = v && v.carry; const op = c && c.op ? A.get(c.op) : null; return !!(op && op.def === 'taverna' && live(op) && c.n > EPS && op.data.mesa[v.id] && op.data.mesa[v.id].corpo); };
  // (a fresh entry of the body at the tables: seated — u, the place its hands hold — or standing at the counter)
  function corpoEntry(op, b, v, u) {
    const S = S_(); const has = holding(v, op);
    return { t: r1(S.clock), r: 0, want: 'drink', st: has ? 3 : 1, body: 1, corpo: 1, cv: has ? 'servido' : 'chama', srv: 0, ck: 0, seat: u ? 1 : 0, it: u ? u.it : 0, q: u ? u.q : -1, g: u ? groupOf(b, u.it) : 0, nx: 0, cup: has ? r1(S.clock) : 0, cs: r1(S.clock) };
  }
  // the body's entry, each second of the world (tick): made when it sits down, its seat followed. The body's order is the house's
  // (D-800): up from the seat — or out of the house — it stays in the day's book with the seat kept for the body (In.keepRule); the
  // keeper brings it all the same and, the body not on its seat, sets it down there and calls; sat down again, it is handed over and
  // paid there, once; the body gone from the house, the order waits on the table a while — the food cooling, T.QUENTE —, and after
  // T.FORA the keeper takes it back to the shelf, nothing paid. Let go: up with nothing of the house in the hands and nothing asked, or
  // out of the house (what it held of the house set down at its seat — a plate's rest —, D-801); the keeper who had its order still on
  // it, or the order called again; the menu waited out; the keeper called, or the counter said
  const pending = m => m.cv === 'pedido' || m.cv === 'mesa';
  function corpoTick(op, b) {
    const S = S_(); const d = op.data; const v = bodyOf();
    for (const id of Object.keys(d.mesa)) {
      const m = d.mesa[id]; if (!m.corpo) continue; const w = S.villagers.get(+id);
      if (w && w === v && v.inside === b.id) { if (m.fora) m.fora = 0; continue; }
      if (holding(w, op)) leaveOn(op, b, w, m);
      if (w && pending(m) && m.guarda) { if (!m.fora) m.fora = r1(S.clock); m.seat = 0; m.it = 0; m.q = -1; m.g = 0; if (m.cv === 'pedido' && !m.srv) callKeeper(b, op); continue; } // (the order is the house's: it waits)
      delete d.mesa[id];
    }
    if (!v || v.inside !== b.id) return;
    let m = d.mesa[v.id]; if (m && !m.corpo) return; // (the old way, from the door: its own)
    const u = bodyUse(b); const has = holding(v, op);
    if (!m) { if (!u || !T.aberta(b)) return; m = d.mesa[v.id] = corpoEntry(op, b, v, u); }
    if (u) {
      if (!m.seat || m.it !== u.it || m.q !== u.q) {
        m.seat = 1; m.it = u.it; m.q = u.q; m.g = groupOf(b, u.it); m.ult = [u.it, u.q, m.g];
        if (m.cv === 'entre' && !has) { m.cv = 'chama'; m.cs = r1(S.clock); m.so = 0; }
        if (m.cv === 'pedido') m.guarda = [u.it, u.q, m.g]; // (the order on its way follows the body to its new seat)
      }
      // (back on the seat its order waits at: handed over now, paid there, once — D-800)
      if (m.cv === 'mesa' && m.guarda && m.guarda[0] === u.it && m.guarda[1] === u.q) atSeatAgain(op, b, v, m);
    } else if (m.seat) {
      m.seat = 0; m.it = 0; m.q = -1; m.g = 0;
      // (up from the seat with nothing of the house in the hands and nothing asked: off the tables — the order asked stays, D-800)
      if (!has && m.srv !== -1 && !pending(m)) { delete d.mesa[v.id]; return; }
      if (m.cv === 'carta' && m.srv > 0) { m.cv = has ? 'servido' : 'entre'; m.srv = 0; m.st = has ? 3 : 5; } // (the menu shut by getting up)
    }
    if (has && m.cv !== 'servido') { m.cv = 'servido'; m.st = 3; m.srv = 0; delete m.pedido; delete m.vem; delete m.guarda; delete m.na; }
    if (!has && m.cv === 'servido') { m.cv = 'entre'; m.st = 5; }
    // (the keeper who had its order still on it — else called again: another, or the counter)
    if (m.srv > 0) { const k = S.villagers.get(m.srv); const t = k && k.task; if (!k || !A.able(k) || !t || t.type !== 'atender' || t.op !== op.id || t.corpo !== v.id) { m.srv = 0; delete m.vem; if (m.cv === 'carta') m.cv = 'chama'; m.cs = r1(S.clock); } }
    // (the menu waited out at the table: «quando quiser, é só chamar»)
    // (after the closing call, no promise of the counter: «o salão fecha» and then «fico no balcão, é só chamar» to the body still at the
    // table, L-2160)
    if (m.cv === 'carta' && m.srv > 0 && S.clock - (m.ct || 0) > T.CARTA) { if (!d.fecha) say(S.villagers.get(m.srv), 'carta_depois', {}); m.cv = 'entre'; m.srv = 0; m.st = 5; }
    // (the menu of the counter walked away from: shut)
    if (m.cv === 'carta' && m.srv === -1 && !atCounter(v, b)) { if (!has && !m.seat) { delete d.mesa[v.id]; return; } m.cv = has ? 'servido' : 'entre'; m.srv = 0; }
    // (calling, or an order nobody is fetching: the keeper to the counter — and nobody to come a while, the counter's way said)
    if ((m.seat && m.cv === 'chama') || (m.cv === 'pedido' && !m.srv)) {
      callKeeper(b, op); const k = keeperOf(b);
      if (k && k !== v && atHand(k)) m.so = 0; else if (m.seat && !m.so && S.clock - (m.cs || 0) > T.CALL) m.so = r1(S.clock);
    }
  }
  // (where the keeper stands to hand the body its order: by the body on its seat, else by the seat kept for it — In.places)
  const nearOf = (m, id) => (m.seat || !m.guarda ? id : [m.guarda[0], m.guarda[1]]);
  // (the order set down at the body's seat, the body not on it: from the keeper's hands onto the table — the house's still, unpaid —,
  // and the call from where he is, the body's name as he knows it — D-800)
  T.QUENTE = 14;  // (seconds of the world a plate set down keeps its steam)
  T.FORA = 30;    // (seconds of the world the order waits on the table after the body left the house — and after it was set down)
  function setDown(op, b, v, t, m, c) {
    const S = S_(); const p = m.pedido; const g = m.guarda; const id = S.nextId++;
    const r = D.move('v:' + v.id, 't:' + op.id, t.k, t.n1, { op: op.id, code: 'taverna-mesa', by: v.id, of: p.of || undefined, mesa: { id, it: g[0], q: g[1], g: g[2], who: c.id, kind: 'pedido', of: p.of || null } });
    if (!r.ok) { m.srv = 0; m.cs = r1(S.clock); return corpoBack(v, t, b); } // (it stays in his hands: back to the shelf at the counter, the order fetched again)
    m.cv = 'mesa'; m.na = id; m.mt = r1(S.clock); m.prato = p.nome; m.srv = 0; delete m.pedido; m.st = 5;
    const nm = callName(v, c); m.chegou = say(v, 'pedido_chegou', { nome: nm }) || `${nm}, sente-se — o seu pedido chegou.`; m.ch = (m.ch || 0) + 1;
    return corpoBack(v, t, b);
  }
  // (how the keeper calls the body: by name, a regular of the house or someone he knows — G.Possess.knows, from his side —, else
  // «Senhor», «Senhora»)
  function callName(k, c) { const b = k && S_().buildings.get(k.job); const P = G.Possess; return (b && T.sempre(b, c)) || (P && P.knows && P.knows.person(k, c)) ? c.name : c.g === 'f' ? 'Senhora' : 'Senhor'; }
  // (sat down again at the seat its order waits at: from the table into the hands, paid there — both or neither, once by its key)
  function atSeatAgain(op, b, v, m) {
    const S = S_(); const d = op.data; const x = naOf(d).find(q => q.id === m.na && q.kind === 'pedido');
    if (!x) { m.cv = 'entre'; m.st = 5; delete m.na; delete m.guarda; return; }
    if (v.carry && v.carry.n > EPS) { if (!m.mao) m.mao = r1(S.clock); return; } // (the hands full: it waits on the table)
    const price = x.k === 'food' ? T.PRICE.food : T.PRICE.drink; const key = 'tm:' + op.id + ':' + x.id;
    const ctx = { op: op.id, code: 'taverna', by: v.id, key, cid: x.id, of: x.of || undefined };
    if (coin(b) && !canPay(v, price)) { if (m.semN !== x.id) { m.sem = r1(S.clock); m.semN = x.id; } return; }
    const hot = S.clock - x.t < T.QUENTE; const of = x.of;
    const r = coin(b) ? D.swap(['t:' + op.id, 'v:' + v.id, x.k, x.n], [E.coinRef(v), payeeOf(b), 'moedas', price], ctx) : D.move('t:' + op.id, 'v:' + v.id, x.k, x.n, ctx);
    if (!r.ok) return;
    d.q++; d.servidos++; d.vendas[x.k] = r2((d.vendas[x.k] || 0) + x.n); if (coin(b)) d.receita = r2(d.receita + price);
    book(d, v.id, x.k === 'food' ? 'food:' + ((Array.isArray(of) ? of[0] : of) || '?') : x.k);
    m.cv = 'servido'; m.st = 3; m.cup = r1(S.clock); m.want = x.k === 'food' ? 'food' : x.k; m.frio = hot ? 0 : 1; m.pof = (Array.isArray(of) ? of[0] : of) || null; delete m.na; delete m.guarda; delete m.sem; delete m.mao;
  }
  // (out of the house with the house's cup or plate in the hands: set down at its last seat — the rest of it on the table, for the
  // keeper to clear (D-801) —; with no seat known, the rest is spilt, as it was)
  function leaveOn(op, b, w, m) {
    const S = S_(); const c = w.carry; const food = c.k === 'food'; const u = m.ult;
    const part = food && OR() ? OR().next('v:' + w.id, 'food') : null;
    if (u && u[0]) { const id = S.nextId++; const r = D.move('v:' + w.id, 't:' + op.id, c.k, c.n, { op: op.id, code: 'sobra-mesa', by: w.id, mesa: { id, it: u[0], q: u[1], g: u[2], who: w.id, kind: 'sobra', of: part } });
      if (r.ok) { leaveVessel(op.data, b, { it: u[0], q: u[1], g: u[2] }, w, c.k, part, id, food ? c.n : c.n / (T.DOSE[c.k] || c.n)); return; } }
    D.use('v:' + w.id, c.k, c.n, { op: op.id, code: 'sobra', by: w.id, mine: true });
  }
  // (the next of the body's to see to, for a keeper at the counter: its call at a table, or its order nobody is fetching)
  function corpoNext(d) { for (const id of Object.keys(d.mesa)) { const m = d.mesa[id]; if (m.corpo && !m.srv && ((m.cv === 'chama' && m.seat) || (m.cv === 'pedido' && m.pedido))) return { id: +id, m }; } return null; }
  // (the keeper's walk between the counter and the body's table: In.walkBetween of the places the share-out gives him before and after)
  function walkTo(v, t, b, near) { const S = S_(); const from = counterOf(b, v); t.near = near || null; t.nearAt = nearSeat(near, b); if (!near) t.use = 'vender'; const to = counterOf(b, v); t.ww = r1(S.clock + G.Vg.within(v, b, from, to)); v.actT = 0; }
  // (the seat of the one the keeper walks to — [the piece, its place] —: where he stands if they get up meanwhile, In.places)
  function nearSeat(near, b) { if (!near || Array.isArray(near)) return null; const op = T.dia(b); const m = op && op.data.mesa[near]; return m && m.it ? [m.it, m.q] : m && m.guarda ? [m.guarda[0], m.guarda[1]] : null; }
  // (back to the counter, done with the body or let go by it: st 5 puts what is in the hands back on the shelf)
  function corpoBack(v, t, b) { walkTo(v, t, b, null); t.corpo = null; t.cust = null; t.st = 5; }
  const faceTo = (v, o) => { if (o) G.faceTo(v, o.x - v.x, o.y - v.y); };
  // the body's order (its hands, in the world's step: Possess.apply): what the menu has now, the coin for it, the hands free
  T.order = function (v, opId, k, of) {
    if (!G.inSim || !v || !A.isBody(v)) return { ok: false, why: '' };
    const S = S_(); const op = A.get(opId); const b = op && live(op) ? S.buildings.get(op.at) : null; const d = op && op.data; const m = d && d.mesa[v.id];
    if (!b || !T.aberta(b)) return { ok: false, why: 'A taverna está fechada.' };
    if (!m || !m.corpo || m.cv !== 'carta') return { ok: false, why: 'Ninguém está anotando o pedido agora.' };
    const ofKey = x => (Array.isArray(x) ? x.join('+') : x || '');
    const it = cartaOf(b).find(x => x.k === k && ofKey(x.of) === ofKey(of)); if (!it) return { ok: false, why: 'Isso a casa não tem.' };
    if (it.k !== 'food' && !G.Vg.grown(v)) return { ok: false, why: T.menor(v, it.k) };
    if (!it.ok) return { ok: false, why: `Não há ${it.nome.replace(/^(um|uma|o|a) /, '')} agora.` };
    if (v.carry && v.carry.n > EPS) return { ok: false, why: 'Suas mãos estão ocupadas.' };
    if (coin(b) && !canPay(v, it.p)) return { ok: false, why: `Falta dinheiro: ${it.nome} custa ${money(b, it.p)}.` };
    if (D.strength(v) <= 0) return { ok: false, why: 'Sem os braços, você não consegue segurar a caneca.' };
    delete m.falta; delete m.sem; delete m.mao;
    if (m.srv === -1) { // (at the counter, by one's own hands, from the shelf — paid as to the keeper)
      const r = serve(op, v, v, true, 'b:' + b.id, k, it.of, it.nome, it.porcao || 0); if (!r.ok) return r;
      m.cv = 'servido'; m.srv = 0; m.prato = it.nome; m.want = k === 'food' ? 'food' : k;
      return { ok: true, k, msg: `Você se serve de ${it.nome}${r.p ? ` e deixa ${money(b, r.p)} no balcão` : ''}.` };
    }
    const kp = S.villagers.get(m.srv);
    m.pedido = { k, of: it.of || null, nome: it.nome, n: it.porcao || undefined }; m.cv = 'pedido'; m.st = 2; m.want = k === 'food' ? 'food' : k;
    if (m.seat) m.guarda = [m.it, m.q, m.g]; // (the seat kept for the order while it is on its way — and on the table: D-800)
    if (kp) { say(kp, 'pedido_ok', { bem: it.nome }); if (G.Possess.dealt) G.Possess.dealt({ to: kp.id }); } // (face to face: the two have met)
    return { ok: true, k, msg: kp ? `${G.cap(G.Possess.knows.call(v, kp))} vai buscar ${it.nome}.` : 'Pedido feito.' };
  };
  // (the menu shut with nothing asked: «agora não» — the keeper goes back)
  T.dismiss = function (v, opId) {
    if (!G.inSim || !v || !A.isBody(v)) return { ok: false, why: '' };
    const op = A.get(opId); const m = op && live(op) ? op.data.mesa[v.id] : null; if (!m || !m.corpo || m.cv !== 'carta') return { ok: true };
    if (m.srv === -1 && !m.seat && !holding(v, op)) { delete op.data.mesa[v.id]; return { ok: true }; }
    m.cv = holding(v, op) ? 'servido' : 'entre'; m.srv = 0; m.st = holding(v, op) ? 3 : 5; return { ok: true };
  };
  // (seated, between one order and the next: the keeper called to the table again)
  T.call = function (v, opId) {
    if (!G.inSim || !v || !A.isBody(v)) return { ok: false, why: '' };
    const S = S_(); const op = A.get(opId); const b = op && live(op) ? S.buildings.get(op.at) : null; if (!b || !T.aberta(b)) return { ok: false, why: 'A taverna está fechada.' };
    const u = bodyUse(b); if (!u) return { ok: false, why: 'Sente-se a uma mesa primeiro.' };
    let m = op.data.mesa[v.id]; if (m && !m.corpo) return { ok: false, why: '' };
    if (holding(v, op)) return { ok: false, why: 'Termine primeiro o que tem nas mãos.' };
    if (!m) m = op.data.mesa[v.id] = corpoEntry(op, b, v, u);
    if (m.cv === 'chama' || m.cv === 'carta' || m.cv === 'pedido') return { ok: true, msg: '' };
    if (m.cv === 'mesa') return { ok: false, why: 'O seu pedido está esperando na sua mesa: sente-se lá.' };
    m.cv = 'chama'; m.srv = 0; m.cs = r1(S.clock); m.so = 0; m.st = 1;
    const k = keeperOf(b); return { ok: true, msg: k && k !== v && atHand(k) ? `Você chama ${G.Possess.knows.call(v, k)}.` : 'Você chama, mas não há quem sirva agora.' };
  };
  // (at the counter with nobody serving there: the menu of the shelf, to serve oneself — as anyone of the world does, L-1930)
  T.counter = function (v, opId) {
    if (!G.inSim || !v || !A.isBody(v)) return { ok: false, why: '' };
    const S = S_(); const op = A.get(opId); const b = op && live(op) ? S.buildings.get(op.at) : null; if (!b || !T.aberta(b)) return { ok: false, why: 'A taverna está fechada.' };
    if (v.inside !== b.id || !atCounter(v, b)) return { ok: false, why: 'Chegue ao balcão.' };
    const k = keeperOf(b); if (k && k !== v && serving(b, op)) return { ok: false, why: `${G.cap(G.Possess.knows.call(v, k))} está no balcão: sente-se, que ele serve à mesa.` };
    if (holding(v, op)) return { ok: false, why: 'Você já tem nas mãos o que pediu.' };
    if (v.carry && v.carry.n > EPS) return { ok: false, why: 'Suas mãos estão ocupadas.' };
    let m = op.data.mesa[v.id]; if (m && !m.corpo) return { ok: false, why: '' };
    if (!m) m = op.data.mesa[v.id] = corpoEntry(op, b, v, null);
    delete m.pedido; delete m.falta; delete m.sem; m.cv = 'carta'; m.srv = -1; m.ck = (m.ck || 0) + 1; m.ct = r1(S.clock); m.ola = '';
    return { ok: true, msg: '' };
  };
  // a sip of the round, a mouthful of the plate (the body's hands, in the world's step): the Depot's use of the hands, with the origin
  // of what is eaten (20h); the hunger down by what was eaten; the drink's effect at its last sip; the cup or the plate emptied, the
  // entry between one order and the next. A plate only at a table
  T.bite = function (v) {
    if (!G.inSim || !v || !A.isBody(v)) return { ok: false, why: '' };
    const c = v.carry; const op = c && c.op ? A.get(c.op) : null;
    if (!op || op.def !== 'taverna' || !live(op) || !(c.n > EPS)) return { ok: false, why: 'Não há o que beber nem comer.' };
    const m = op.data.mesa[v.id]; if (!m || !m.corpo) return { ok: false, why: '' };
    const k = c.k, food = k === 'food'; const b = S_().buildings.get(op.at);
    if (!food && !G.Vg.grown(v)) { finishCup(v, op); return { ok: false, why: T.menor(v, k) }; }
    if (food && !bodyUse(b)) return { ok: false, why: 'Sente-se a uma mesa para comer.' };
    const one = food ? 1 / T.BITES : (T.DOSE[k] || c.n) / T.SIPS; const n = c.n <= one * 1.5 ? c.n : one;
    const r = D.use('v:' + v.id, k, n, { op: op.id, code: food ? 'refeicao' : 'bebida', by: v.id, mine: true, part: true });
    if (!r.ok) return { ok: false, why: 'Não deu.' };
    if (food) v.hunger = Math.max(0, v.hunger - 35 * r.n); else if (G.Ebrio) G.Ebrio.dose(v, k, r.n); // (the sip in the body: T2)
    const left = holding(v, op) ? v.carry.n : 0; const last = !(left > EPS); if (food) m.comido = r2(1 - left); // (how much of the plate is eaten: P5)
    if (last) {
      if (food) m.pr = (m.pr || 0) + 1; else { taste(v, k, b, 0); m.r++; }
      if (m.seat) leaveVessel(op.data, b, m, v, k, food ? m.pof || null : null, 0, 0); // (the cup drunk, the plate scraped, left on the table)
      delete m.comido;
      m.cv = 'entre'; m.st = 5; m.nx = r1(S_().clock + T.TALK); G.Possess.deed(food ? 'refeicao' : 'rodada');
    }
    return { ok: true, k, food, last, left };
  };

  // ------------------------------ what stays on the tables (D-800, D-801) ------------------------------
  // The tables of a tavern's day are a holder of the ledger ('t:' and the day's id): what lies on them — the body's order set down at
  // its seat while it was up, a plate left half eaten — is there by the ledger, each thing at its seat (the piece and its place, the
  // table), until a hand takes it: the body sitting down again (paid there), the keeper taking it back to the shelf (nothing paid), or
  // the keeper clearing a plate's rest (the slop, «sobra»). The vessels emptied and left on a table — the cups drunk, the plates scraped
  // — are the day's own list (d.sujo, the form the 3D reads: P5): the cup and the plate are the house's, of its kit (D-612), never goods
  // of the ledger; the keeper
  // takes them up. Only this file writes the tables (rule 340); the 3D reads them by T.mesas (P5)
  const naOf = d => (Array.isArray(d.na) ? d.na : (d.na = []));
  const deixaOf = d => (Array.isArray(d.sujo) ? d.sujo : (d.sujo = []));
  const chaoOf = d => (Array.isArray(d.chao) ? d.chao : (d.chao = []));
  D.addKind('t', {
    obj: id => { const op = A.get(id); return op && op.def === 'taverna' && live(op) ? op : null; },
    get: (op, k, c) => { let n = 0; for (const x of naOf(op.data)) if (x.k === k && (!c || !c.cid || x.id === c.cid)) n += x.n; return r4(n); },
    room: (op, k) => (k === 'moedas' || k === 'water' ? 0 : Infinity),
    take: (op, k, n, c) => { const L = naOf(op.data); let left = n;
      for (let i = 0; i < L.length && left > EPS; i++) { const x = L[i]; if (x.k !== k || (c && c.cid && x.id !== c.cid)) continue; const m = Math.min(left, x.n); x.n = r4(x.n - m); left = r4(left - m); if (x.n <= EPS) { L.splice(i, 1); i--; } }
      return { k, n }; },
    put: (op, rec, c) => { const at = (c && c.mesa) || {}; const S = S_(); naOf(op.data).push({ id: at.id || S.nextId++, k: rec.k, n: rec.n, it: at.it || 0, q: Number.isFinite(at.q) ? at.q : -1, g: at.g || 0, who: at.who || 0, kind: at.kind || 'pedido', of: at.of || null, t: r1(S.clock) }); },
    list: op => { const o = {}; for (const x of naOf(op.data)) o[x.k] = r4((o[x.k] || 0) + x.n); return o; },
    owner: op => ({ fac: op.fac, bld: op.at }),
    items: op => naOf(op.data).map(x => ({ cid: x.id, k: x.k, n: x.n, op: op.id })),
    place: op => S_().buildings.get(op.at) || null,
    all: () => A.all().filter(op => op.def === 'taverna' && live(op)),
  });
  T.DEIXA = 16; // (vessels left on a day's tables, at most: past it, the oldest with nothing in it is forgotten)
  // (a vessel emptied — or left with a rest — at a seat: the cup drunk, the plate scraped. In the form the 3D reads (P5, T-1782): x, z,
  // lv — the seat, metres of the lot (In.placeFor) —, k — 'food' or the drink —, prato — the part of the food —, resto — 0 to 1 not
  // eaten —; and the world's own: the table, the seat, who, when, na — the rest of it on the table, by the ledger)
  function leaveVessel(d, b, m, v, k, of, na, resto) {
    if (!m || !m.it) return; const L = deixaOf(d); const In = G.Interiors; const pl = b && In && In.placeFor ? In.placeFor(b, m.it, m.q) : null; if (!pl) return;
    if (L.length >= T.DEIXA) { const i = L.findIndex(x => !x.na); if (i >= 0) L.splice(i, 1); }
    L.push({ x: r2(pl.x), z: r2(pl.z), lv: pl.lv || 0, k, prato: k === 'food' ? of || '?' : null, resto: resto ? r2(Math.min(1, resto)) : 0, g: m.g || 0, it: m.it, q: m.q, na: na || 0, who: v ? v.id : 0, t: r1(S_().clock) });
  }
  // what is on the tables of a tavern now (P5 reads it — only read): [{ g the table, it + q the seat, k 'caneca' | 'prato', bem the
  // good, who, of the part of the food, comido 0..1 of the plate, quente, estado }]: the round in a hand at its seat (bebendo, comendo:
  // how much of the plate is eaten — by the body's mouthfuls, by the time of a meal for the others), the body's order set down at its
  // seat waiting for it (pedido: hot for T.QUENTE seconds), the vessels left (deixado: the cup drunk, the plate scraped, or with its rest)
  T.mesas = function (b) {
    const op = b && T.dia(b); const out = []; if (!op) return out; const S = S_(); const d = op.data;
    for (const id of Object.keys(d.mesa)) { const m = d.mesa[id]; const v = S.villagers.get(+id); if (!v || !m.it) continue;
      const c = v.carry && v.carry.op === op.id && v.carry.n > EPS ? v.carry : null; if (!c) continue; const food = c.k === 'food';
      const eaten = food ? (m.corpo ? 1 - c.n : (S.clock - (m.cup || S.clock)) / (T.MEAL + pwOf(m))) : 0;
      out.push({ g: m.g || 0, it: m.it, q: m.q, k: food ? 'prato' : 'caneca', bem: c.k, who: v.id, of: food && OR() ? OR().next('v:' + v.id, 'food') : null, comido: r2(Math.max(0, Math.min(1, eaten))), quente: food && !m.frio, estado: food ? 'comendo' : 'bebendo' }); }
    for (const x of naOf(d)) if (x.kind === 'pedido') out.push({ g: x.g, it: x.it, q: x.q, k: x.k === 'food' ? 'prato' : 'caneca', bem: x.k, who: x.who, of: x.of, comido: 0, quente: S.clock - x.t < T.QUENTE, estado: 'pedido' });
    for (const x of deixaOf(d)) out.push({ g: x.g, it: x.it, q: x.q, k: x.k === 'food' ? 'prato' : 'caneca', bem: x.k, who: x.who, of: x.prato, comido: r2(1 - (x.resto || 0)), quente: false, estado: 'deixado' });
    return out;
  };
  // (the seat kept for the body's order while it is up — In.keepRule: nobody else is given it, D-800)
  const kept = b => { const op = T.dia(b); if (!op) return null; let L = null; for (const id in op.data.mesa) { const m = op.data.mesa[id]; if (m.corpo && m.guarda && pending(m)) (L || (L = [])).push([m.guarda[0], m.guarda[1], +id]); } return L; };
  G.worldHooks.push(() => { if (G.Interiors && G.Interiors.keepRule) G.Interiors.keepRule('taverna', kept); });
  // (everything on the tables at the end of the day: the order waiting back to the shelf, the rests to the slop; the vessels taken up)
  function emptyTables(op, b, k) {
    const d = op.data; const ref = 't:' + op.id; const shelf = b && D.exists('b:' + b.id) ? 'b:' + b.id : null;
    for (const x of naOf(d).slice()) { const c = { op: op.id, by: k ? k.id : 0, cid: x.id, part: true, of: x.of || undefined };
      if (x.kind === 'pedido' && shelf) D.move(ref, shelf, x.k, x.n, Object.assign(c, { code: 'taverna-volta' })); else D.use(ref, x.k, x.n, Object.assign(c, { code: 'sobra' })); }
    d.na = []; d.sujo = []; d.chao = []; // (the floor swept at the closing too)
  }


  // ------------------------------ the fire and the light of the night (D-811) ------------------------------
  // What the house burns, by the book, is what its people lights itself with (G.Atmos.queima, D-1180 — a tavern of the lake burnt wax and
  // olive oil, which nobody there lights, and nothing of it was seen: L-2255): the keeper buys it at the store with the rest (restockPick);
  // the fire of the open tavern burns its wood all evening (T.LENHA_S a second of the world); in the dark, the candle is lit — a candle is
  // G.Atmos.VELA of wax or of tallow off the shelf — and burns down by the night (T.VELA_S), the lamp is filled with T.OLEO of oil and burns
  // it (T.OLEO_S), the torches of the lake take their splinters off the wood (T.OCOTE, T.OCOTE_S) and a pinch of resin goes on the embers
  // of the rich keeper's brazier (T.RESINA, T.RESINA_S); each burnt a share at a time (every T.QUEIMA seconds, «lenha», «vela»,
  // «lamparina», «ocote», «resina-queimada»). What is not on the shelf is not lit: the room is darker; a rest, from T.RESTO of one up, is. The 3D reads what is left by
  // G.Taverna.luz(b) → { vela 0..1 (the candle of tonight), azeite 0..1 (the lamp's oil), ocote 0..1, resina 0..1, lenha (the wood by the
  // fire), velaK, oleoK, resinaK (the good of each) } (P5, T-1782)
  T.LENHA_N = 2; T.LENHA_S = 0.025; T.VELA_S = 0.0016; T.OLEO = 0.25; T.OLEO_S = 0.004; T.OCOTE = 0.4; T.OCOTE_S = 0.0064; T.RESINA = 0.1; T.RESINA_S = 0.0016; T.RESTO = 0.2; T.QUEIMA = 10;
  const VELA = () => (G.Atmos && G.Atmos.VELA) || 0.1;
  // (the lights of a night: [what is left of it, the good, when it was lit] in the day's record — the same fields as ever for the candle and
  // the lamp —, what burns, how much one is, how much of it a second, the ledger's cause. An old save's candle, with no good said, is of wax,
  // its lamp of olive oil)
  const LUZES = [
    { n: 'vela', k: 'velaK', t: 'velaT', de: Q => Q.velas, um: VELA, s: 'VELA_S', code: 'vela', antes: 'cera' },
    { n: 'oleo', k: 'oleoK', t: 'oleoT', de: Q => Q.oleos, um: () => T.OLEO, s: 'OLEO_S', code: 'lamparina', antes: 'azeite' },
    { n: 'ocote', k: 'ocoteK', t: 'ocoteT', de: Q => (Q.ocote ? ['wood'] : []), um: () => T.OCOTE, s: 'OCOTE_S', code: 'ocote', antes: 'wood' },
    { n: 'resina', k: 'resinaK', t: 'resinaT', de: Q => Q.resinas, um: () => T.RESINA, s: 'RESINA_S', code: 'resina-queimada', antes: 'copal' },
  ];
  const dark = () => G.isNight() || (G.isEvening() && S_().time > 0.66);
  // whether this shelf has of that light what the night would light with it — a rest of it is enough (n: 'vela', 'oleo', 'ocote', 'resina'; k: the
  // good) —: what is drawn in a tavern asks the shelf, before the dark and after the doors too, never the store of the people (L-2427). Pure
  T.acende = (b, n, k) => { const L = LUZES.find(q => q.n === n); return !!L && D.get('b:' + b.id, k) >= L.um() * T.RESTO - EPS; };
  // whether the house has nothing to light tonight by: no light of tonight's lit yet, and none on the shelf to light. Pure
  T.semLuz = function (b) { const op = T.dia(b), d = op ? op.data : null; if (d && (d.velaT || d.oleoT || d.ocoteT)) return false; const Q = G.Atmos.queima(b); return !Q.velas.some(k => T.acende(b, 'vela', k)) && !Q.oleos.some(k => T.acende(b, 'oleo', k)) && !(Q.ocote && T.acende(b, 'ocote', 'wood')); };
  // (of the day: a trip to the store and back, before the closing — a store far off takes its way, a second and a half a tile: Luxor's is a sixth of the day —; the seconds of a lull at the counter)
  T.IDA = 0.1; T.ESPIA = 2;
  T.ida = function (b) { const x = b.x + b.w / 2, y = b.y + b.h / 2, s = G.Village.nearestDropoff(x, y, b.set); return s ? Math.max(T.IDA, 0.02 + G.dist(x, y, s.x + s.w / 2, s.y + s.h / 2) * 3 / G.DAY_LEN) : 1; };
  // the wood by the fire of the hearth: none, and nothing burns in it (G.Atmos.fire, L-2428). Pure
  T.temLenha = b => D.get('b:' + b.id, 'wood') > 0.02;
  function burn(op, b) {
    const S = S_(); const d = op.data; const ref = 'b:' + b.id; if (S.clock < (d.luzT || 0)) return; const dt = d.luzT ? Math.min(T.QUEIMA * 2, S.clock - d.luzT + T.QUEIMA) : 0; d.luzT = r1(S.clock + T.QUEIMA);
    if (!T.aberta(b) || !(dt > 0)) return; const c = { op: op.id, by: 0, part: true, mine: true };
    // (the fire: its wood all evening)
    { const n = Math.min(D.get(ref, 'wood'), T.LENHA_S * dt); if (n > EPS) D.use(ref, 'wood', r4(n), Object.assign({ code: 'lenha' }, c)); }
    if (!dark()) return;
    // (each light of the house, by the custom of its people: lit in the dark when none of it burns and the shelf has one whole — or, with none whole of
    // any, what last night left, from a fifth of one up: a lamp burns the oil it has, L-2424 —; down by the night)
    const Q = G.Atmos.queima(b); d.escuro = 1; // (from here on, a light that is not lit is out, whatever the store of the people has: T.luz)
    for (const L of LUZES) {
      if (!(d[L.n] > EPS) && !d[L.t]) { const um = L.um(), ks = L.de(Q), k = ks.find(q => D.get(ref, q) >= um - EPS) || ks.find(q => D.get(ref, q) >= um * T.RESTO); if (k) { d[L.n] = r4(Math.min(um, D.get(ref, k))); d[L.k] = k; d[L.t] = r1(S.clock); } }
      if (d[L.n] > EPS) { const k = d[L.k] || L.antes; const n = Math.min(d[L.n], T[L.s] * dt, D.get(ref, k)); if (n > EPS) { const r = D.use(ref, k, r4(n), Object.assign({ code: L.code }, c)); if (r.ok) d[L.n] = r4(Math.max(0, d[L.n] - r.n)); } else d[L.n] = 0; }
    }
  }
  // what the house has to burn now (only read): the candle of tonight, the lamp's oil, the ocote, the resin, each 0..1 of a whole one — before
  // the dark, not counted (undefined: the 3D draws the one the store has, whole); in the dark, none on the shelf, none alight: 0 (a lamp drawn
  // burning by the store's oil burnt nothing in the ledger, L-2420) —, and of what; the wood by the fire
  T.luz = function (b) {
    const op = b && T.dia(b); if (!op) return null; const d = op.data; const k = L => (d[L.t] ? d[L.k] || L.antes : undefined), q = L => (d[L.t] ? r2(Math.min(1, Math.min(d[L.n] || 0, D.get('b:' + b.id, k(L))) / L.um())) : d.escuro ? 0 : undefined); const [V, O2, P, R] = LUZES;
    return { vela: q(V), azeite: q(O2), ocote: q(P), resina: q(R), velaK: k(V), oleoK: k(O2), resinaK: k(R), lenha: r2(D.get('b:' + b.id, 'wood')) };
  };

  // ------------------------------ the keeper's chores (D-800, D-806) ------------------------------
  // with nobody waiting: the body's order gone cold on a table, taken back to the shelf (the body away from the house T.FORA); a table
  // left — nobody at it — with its cups and plates: taken up, the rests to the slop, the board wiped with the rag (the kit: the loom's
  // wool, or a twist of straw); the empty cups of a table with people at it, taken up when there are two or more
  T.CHORE_WAIT = 2.5; T.CHORE = 2.4; T.CHORE_N = 3; // (seconds idle before a chore; the chore's gesture; the rounds between two chores on a busy night)
  const cold = (m, S) => m.cv === 'mesa' && m.fora > 0 && S.clock - Math.max(m.fora, m.mt || 0) > T.FORA;
  function choreOf(b, op) {
    const S = S_(); const d = op.data;
    for (const id of Object.keys(d.mesa).sort((a, c) => a - c)) { const m = d.mesa[id]; if (m.corpo && cold(m, S) && m.guarda && m.na) return { kind: 'volta', g: m.guarda[2], near: [m.guarda[0], m.guarda[1]], id: +id }; }
    // (an order whose body is no more — dead, or let go —: taken back as a cold one)
    for (const x of naOf(d)) if (x.kind === 'pedido' && !Object.keys(d.mesa).some(id => d.mesa[id].corpo && d.mesa[id].na === x.id)) return { kind: 'volta', g: x.g, near: [x.it, x.q], na: x.id };
    // (the floor after a brawl — the shards, the spill —: wiped first, D-749)
    const CH = chaoOf(d); if (CH.length && CH[0].it) return { kind: 'chao', g: CH[0].g, it: CH[0].it, near: [CH[0].it, CH[0].q] };
    const L = deixaOf(d); const rests = naOf(d).filter(x => x.kind === 'sobra'); if (!L.length && !rests.length) return null;
    const sat = new Set(); for (const id in d.mesa) { const m = d.mesa[id]; if (m.g && m.st >= 1) sat.add(m.g); if (m.corpo && m.guarda && pending(m)) sat.add(m.guarda[2]); }
    const by = new Map(); const add = (x, cup) => { if (!x.g) return; let e = by.get(x.g); if (!e) by.set(x.g, e = { g: x.g, cups: 0, t: x.t, near: [x.it, x.q] }); if (cup) e.cups++; };
    for (const x of L) add(x, x.k !== 'food'); for (const x of rests) add(x, false);
    let best = null;
    for (const e of [...by.values()].sort((a, c) => a.t - c.t || gcmp(a.g, c.g))) { if (!sat.has(e.g)) return { kind: 'limpar', g: e.g, near: e.near }; if (e.cups >= 2 && !best) best = { kind: 'recolher', g: e.g, near: e.near }; }
    return best;
  }
  function chore(op, b, v, ch) {
    const S = S_(); const d = op.data;
    if (ch.kind === 'volta') {
      const m = ch.id ? d.mesa[ch.id] : null; const x = naOf(d).find(q => q.id === (m ? m.na : ch.na)); if (!x || (m && !cold(m, S))) return;
      const r = D.move('t:' + op.id, 'v:' + v.id, x.k, x.n, { op: op.id, code: 'taverna-mesa-volta', by: v.id, cid: x.id, of: x.of || undefined, to: 'b:' + b.id });
      if (r.ok) { say(v, 'pedido_volta', {}); if (m) delete d.mesa[ch.id]; d.voltas = (d.voltas || 0) + 1; tally(d, 'pedido-volta', m ? 'esfriou' : 'sem-dono'); }
      return;
    }
    if (ch.kind === 'chao') { const before = chaoOf(d).length; d.chao = chaoOf(d).filter(x => x.it !== ch.it); d.lavadas = (d.lavadas || 0) + before - d.chao.length; tally(d, 'limpar-mesa', 'chao-sujo'); return; }
    let n = 0; d.sujo = deixaOf(d).filter(x => { if (x.g !== ch.g || (ch.kind !== 'limpar' && x.k === 'food')) return true; n++; return false; });
    if (ch.kind === 'limpar') for (const x of naOf(d).slice()) if (x.g === ch.g && x.kind === 'sobra') { D.use('t:' + op.id, x.k, x.n, { op: op.id, code: 'sobra', by: v.id, cid: x.id, part: true }); n++; }
    d.lavadas = (d.lavadas || 0) + n; tally(d, ch.kind === 'limpar' ? 'limpar-mesa' : 'recolher-canecas', ch.kind === 'limpar' ? 'mesa-deixada' : 'canecas-vazias');
  }
  // (one taken from the tables by another's hand: the cup finished, the entry let go, and out by the door, walking)
  function outOf(o, op) { const d = op.data; finishCup(o, op); delete d.mesa[o.id]; d.fila = d.fila.filter(id => id !== o.id); if (d.mus === o.id) d.mus = 0; if (o.task && o.task.type === 'tavern' && o.task.op === op.id) G.Vg.endTask(o); }
  // (the keeper who puts a brawler out: grown, not old, with arms, not hurt, and of the índole for it — not nervous, quick to anger)
  T.BRAVO = 0.45; T.EXPULSA = 1.6;
  const brave = k => !A.isBody(k) && G.Vg.grown(k) && k.age < 66 && D.strength(k) > 0 && (k.hp === undefined || k.hp > 40) && (1 - ax(k, 'neu')) * 0.6 + (G.Indole && G.Indole.faceta ? G.Indole.faceta(k, 'agressivo') : 0.5) * 0.4 >= T.BRAVO;
  T.brave = brave;

  // ------------------------------ the tables' own life (D-806, D-810) ------------------------------
  // Each thing one does at a table has its cause in the world, and each is counted with it in the day's book (d.atos): the toast when
  // a round comes to friends or one of them sits down; the game of knucklebones where the people has the bone, between who is of the
  // índole for it; with the song on, the dance by the stage (who likes it, not worn out, the drink helping), the song sung along (who
  // drank), the claps; the doze, worn out or drunk past the third round, till the closing or one wakes; the coin thrown to the
  // musician by who liked the song; the keeper's chores; the brawler put out; the closing called. No chance of the world in any of it:
  // the índole, the drink, the clock and the ids (G.hash)
  // (a table's name — the interiors' group, a string — as a number for the hash, and two of them in a fixed order)
  const gk = g => { const t = String(g); let h = 7; for (let i = 0; i < t.length; i++) h = (Math.imul(h, 31) + t.charCodeAt(i)) | 0; return h; };
  T.gk = gk;
  const gcmp = (a, c) => (String(a) < String(c) ? -1 : String(a) > String(c) ? 1 : 0);
  function tally(d, a, why) { const o = d.atos || (d.atos = {}); const e = o[a] || (o[a] = {}); e[why] = (e[why] || 0) + 1; }
  T.FECHA = 0.012; T.FECHA_ATO = 2.6; T.SAI = 3; // (the closing call, of the day before the hour; the keeper's call; the seconds the last ones take to rise, each at a moment of one's own)
  T.BRINDE = 2.4; T.BRINDE_GAP = 8;               // (a toast, its seconds; and none again at the same table so soon)
  T.SONO = 26;                                     // (the energy under which one dozes off at the table)
  T.DANCA_X = 0.45; T.DANCA_E = 30;               // (who dances: outgoing past this, with the strength for it — awake, a little above the doze)
  T.JOGA = 0.5; T.JOGO = 18; T.JOGO_P = 0.45;      // (who plays the bones: of the índole past this; a game's seconds; the share of the looks a game begins)
  T.GORJETA_P = 0.6; T.GORJETA_T = 1.6; T.TIP = 0.1; // (who throws a coin of those who liked the song; the moment; the coin)
  T.FALA = 9; T.OUVE = 0.8;                        // (seconds between two words of a table, and a share more; tiles from a table the body hears it)
  const musicOn = op => { const mu = op.data.mus && S_().villagers.get(op.data.mus); const t = mu && mu.task; return !!(t && t.type === 'tavern' && t.st === 6 && S_().clock >= (t.mw || 0)); };
  T.musicOn = b => { const op = T.dia(b); return !!op && musicOn(op); };
  // (the song of the moment: the one the body asked for — of its people —, else the musician's own people's)
  T.cancao = function (b) { const op = T.dia(b); if (!op || !musicOn(op)) return null; const d = op.data; const mu = S_().villagers.get(d.mus); return d.pedida && d.pedida.mus === d.mus ? d.pedida.civ : mu ? G.Fac.civOfV(mu) : null; };
  // (the doze: worn out, or drunk past the third round; awake again rested, or the drink worn off)
  function doze(v, m, d) {
    const S = S_(); const drunk = G.Ebrio ? G.Ebrio.tonto(v) : false; // (past the staggering mark of one's own: G.Ebrio, T2)
    if (m.zz) { if (!drunk && v.energy > T.SONO + 10) m.zz = 0; return !!m.zz; }
    if (v.energy < T.SONO || drunk) { m.zz = r1(S.clock); tally(d, 'cochilo', drunk ? 'bebida' : 'cansaco'); return true; }
    return false;
  }
  // (what one does while the song is on — once a song for each one: dancing, singing along, clapping, or only listening)
  function listen(v, m, d) {
    if (d.mus === v.id) return ''; // (the musician plays: his own song is not his to clap)
    if (m.mx === d.sets) return m.ma || ''; m.mx = d.sets; const S = S_();
    // (who drank livens up: a round in one, or the cup in the hand)
    const h = G.hash(Math.imul(v.id | 0, 113) + Math.imul(d.sets | 0, 433) + 61); const lit = (G.Ebrio && G.Ebrio.alegre(v)) || (v.drinks || 0) >= 1 || !!(v.carry && v.carry.k !== 'food' && v.carry.op);
    let a = '';
    const fe = d.festa ? 1 : 0; // (the feast's night: more dance, the tired too — the ring of it, D-822)
    if (ax(v, 'ext') >= T.DANCA_X - 0.1 * fe && v.energy > T.DANCA_E - 8 * fe && G.Vg.grown(v) && v.age < 60 && h < 0.4 + (lit ? 0.25 : 0) + 0.2 * fe) a = 'danca';
    else if (lit && h < 0.75) a = 'cantar-junto';
    else if (h < 0.3 + 0.5 * ax(v, 'abe')) a = 'palmas';
    m.ma = a; m.mw = a === 'palmas' ? 'musica' : lit ? 'bebida' : 'indole'; return a;
  }
  // (the song's act shown — counted in the day's book once a song for each one, with the cause it was chosen by)
  function shown(d, m, a) { if (!a || m.mt === d.sets) return a; m.mt = d.sets; tally(d, a, m.mw || 'musica'); return a; }
  function toDance(v, t, b, op, m) {
    const In = G.Interiors; const mu = S_().villagers.get(op.data.mus); const mp = mu && In && In.placeOf ? In.placeOf(mu) : null;
    m.use = t.use; t.use = 'dancar'; t.near = mp && mp.item ? [mp.item, mp.q] : null; t.st = 9; m.st = 9; v.actT = 0;
  }
  // (between the rounds, by the cause: the coin just thrown, the doze, the game at the table, the song)
  function mood(v, t, b, op, m) {
    const S = S_(); const d = op.data;
    if (m.gt && S.clock - m.gt < T.GORJETA_T) return 'gorjeta';
    if (!segura(v) && doze(v, m, d)) return 'cochilo'; // (the body's game keeps one awake to its end: D-962)
    { const cj = G.Cartas && G.Cartas.ato ? G.Cartas.ato(v) : ''; if (cj) return cj; } // (the tablets' game at the table: T5, cartas-mesa.js)
    // (the drinking match, the arm wrestle, the cheering round them — taverna-festa.js, D-823, D-824)
    { const fa = TF() ? TF().actOf(v, m, op, b) : null; if (fa) { if (fa === 'torcer') { const ev = TF().torcida(op, m); if (ev && m.tor !== ev[0]) { m.tor = ev[0]; tally(d, 'torcer', ev[1]); } } return fa; } }
    const j = d.jogo && m.g ? d.jogo[m.g] : null; if (j && j.quem.includes(v.id)) return 'jogo-ossos';
    { const jd = G.JogoDados && G.JogoDados.ato(v); if (jd) return jd; } // (the dice game of the table: its own file — T4, D-850)
    if (musicOn(op) && !d.fecha) { const a = listen(v, m, d); if (a === 'danca') { toDance(v, t, b, op, m); return shown(d, m, 'danca'); } if (a) return shown(d, m, a); }
    return null;
  }
  // (the coins of who liked the song, at its end: a coin from one's purse to the musician's — by the ledger —, keeping the price of a round)
  function tips(op, b, mu) {
    const S = S_(); const d = op.data; if (!coin(b)) return;
    for (const id of Object.keys(d.mesa).sort((a, c) => a - c)) {
      // (who answered this song: clapped, sang, danced)
      const m = d.mesa[id]; if (m.body || m.mt !== d.sets || !m.ma) continue; const v = S.villagers.get(+id); if (!v || v === mu || !v.task || v.task.type !== 'tavern') continue;
      if (G.hash(Math.imul(v.id | 0, 211) + Math.imul(d.sets | 0, 97) + 13) >= T.GORJETA_P * (0.5 + ax(v, 'ama'))) continue;
      if (E.coinRef(v) === E.coinRef(mu) || E.purse(v) + EPS < T.TIP + T.PRICE.drink) continue;
      if (E.spend(v, T.TIP, E.coinRef(mu), 'gorjeta')) { m.gt = r1(S.clock); tally(d, 'gorjeta', 'musica'); d.gorjetas = r2((d.gorjetas || 0) + T.TIP); }
    }
  }
  function alive(op, b) {
    const S = S_(); const d = op.data; const groups = new Map();
    for (const id of Object.keys(d.mesa)) { const m = d.mesa[id]; if (!m.g || m.body || m.st < 2 || m.st === 6) continue; const v = S.villagers.get(+id); if (!v || !v.task || v.task.type !== 'tavern') continue; let L = groups.get(m.g); if (!L) groups.set(m.g, L = []); L.push([v, m]); }
    const f = G.Fac.get(op.fac); const set = S.settlements.get(b.set);
    for (const [g, L] of [...groups].sort((a, c) => gcmp(a[0], c[0]))) { toast(op, d, g, L, b); game(op, d, g, L); talk(op, b, d, g, L, f, set); if (TF()) TF().mesa(op, b, d, g, L); }
    if (TF()) TF().noite(op, b); // (the feast: the preparing, the ring of the dancers, the drinking match — D-819 to D-824)
    // (the games of tables left: who is still at it — at the table, its round in the hands or between the rounds, or the body seated there
    // —, and the game's end)
    if (d.jogo) for (const g of Object.keys(d.jogo)) { const j = d.jogo[g]; j.quem = j.quem.filter(id => { const m = d.mesa[id]; return !!m && String(m.g) === g && ((m.st >= 2 && m.st <= 5) || (m.corpo && m.seat)); }); if (S.clock > j.ate || j.quem.length < 2) delete d.jogo[g]; }
    // (each one's entry says the table whose game one is in — m.jogo, what the 3D reads: P5)
    for (const id of Object.keys(d.mesa)) { const m = d.mesa[id]; const j = d.jogo && m.g ? d.jogo[m.g] : null; if (j && j.quem.includes(+id)) m.jogo = m.g; else if (m.jogo) delete m.jogo; }
  }
  function toast(op, d, g, L, b) {
    const S = S_(); const cups = L.filter(([v, m]) => m.st === 3 && v.carry && v.carry.op === op.id && v.carry.k !== 'food');
    // (the mourning: one toast at a table, to the memory of the ruler who died — no merry ones — D-816)
    const lu = b && TC() ? TC().calado(b) : null;
    if (lu) { const M = d.lembrou || (d.lembrou = {}); if (M[g] || !cups.length || L.length < 2) return; M[g] = r1(S.clock); (d.brinde || (d.brinde = {}))[g] = { t: r1(S.clock), quem: cups.map(([v]) => v.id), memoria: lu.quem }; tally(d, 'brinde', 'memoria'); say(cups[0][0], 'brinde_memoria', { bem: lu.quem }); return; }
    if (cups.length < 2) return;
    const br = d.brinde && d.brinde[g]; if (br && S.clock - br.t < T.BRINDE_GAP) return;
    const fresh = cups.some(([v, m]) => m.cup && S.clock - m.cup < 1.5 * G.paceCorpo), came = L.some(([v, m]) => S.clock - (m.t || 0) < 3.5); if (!fresh && !came) return; // (the cup's stamp goes by the night's clock: D-961)
    const quem = []; for (const [v] of cups) if (cups.some(([o]) => o !== v && fond(v, o))) quem.push(v.id); if (quem.length < 2) return;
    (d.brinde || (d.brinde = {}))[g] = { t: r1(S.clock), quem }; tally(d, 'brinde', fresh ? 'rodada' : 'chegada');
  }
  const gamer = v => ax(v, 'ext') * 0.6 + (1 - ax(v, 'con')) * 0.4; // (who plays: the outgoing and the easygoing — the índole)
  function game(op, d, g, L) {
    const S = S_(); if (d.jogo && d.jogo[g]) return;
    if (TC() && TC().calado(S.buildings.get(op.at))) return; // (no game in mourning, D-816)
    if (d.braco && d.braco[g]) return; // (the table at an arm wrestle, D-824)
    if (G.JogoDados && G.JogoDados.atMesa(op.at, g)) return; // (the table at the dice: no bones there now — T4)
    if (!OR() || !OR().matOK(op.fac, 'osso')) return; // (no bone had — no beast slaughtered, hunted or offered —: no knucklebones)
    const k = Math.floor(S.clock / T.JOGO); const jk = d.jk || (d.jk = {}); if (jk[g] === k) return; jk[g] = k; // (a look a game's while)
    const quem = L.filter(([v, m]) => (m.st === 5 || m.st === 2) && !(v.carry && v.carry.n > EPS) && !m.zz && G.Vg.grown(v) && !brawls.has(v.id) && gamer(v) >= T.JOGA).map(([v]) => v.id).slice(0, 4);
    if (quem.length < 2 || G.hash(Math.imul(op.id | 0, 31) + Math.imul(gk(g), 7) + Math.imul(k, 977) + 5) >= T.JOGO_P) return;
    (d.jogo || (d.jogo = {}))[g] = { t0: r1(S.clock), ate: r1(S.clock + T.JOGO), quem, n: 0 }; tally(d, 'jogo-ossos', 'indole');
  }
  // (what is said at a table is heard from where each one is — the seat, not the door's point the world keeps in v.x, v.y for who is
  // inside —: on the same storey, with no wall between, T.OUVE tiles off at the most. Measured from the door, who sat across the room
  // from it heard no table, and who stood by it heard them all: L-3552)
  T.escuta = function (me, v) {
    const In = G.Interiors, p = In.posOf(me), q = In.posOf(v);
    return G.dist(p[0], p[1], q[0], q[1]) <= T.OUVE && G.SocVerbos.veem(me, v);
  };
  // the talk of a table (D-810): one of it speaks now and then — the turn by the ids and the clock —, of what one knows of the world:
  // a rumour one knows (G.Boatos: by name, or by the talk of one's town), the town's feast today, the people's war, the store running
  // low, the jokes of who drank; never a word with no cause. The body near the table hears it: the rumour is its own now, by name — the
  // NOTÍCIA of its screen (G.Possess.knows)
  function talk(op, b, d, g, L, f, set) {
    const S = S_(); const F0 = d.fala || (d.fala = {}); if (S.clock < (F0[g] || 0)) return;
    // (in mourning the talk is low and seldom — D-816)
    const lu = TC() ? TC().calado(b) : null;
    const n = d.falaN || 0; F0[g] = r1(S.clock + (T.FALA + 5 * G.hash(Math.imul(gk(g), 131) + n)) * (lu ? 2 : 1));
    const who = L.filter(([v, m]) => (m.st === 3 || m.st === 5) && !m.zz && !brawls.has(v.id)).map(([v]) => v).sort((a, c) => a.id - c.id); if (who.length < 2) return;
    const v = who[Math.floor(G.hash(Math.imul(gk(g), 7919) + Math.imul(n, 31) + 3) * who.length) % who.length];
    const w = wordOf(v, set, f, n, b); if (!w) return;
    d.falaN = n + 1; const fa = d.falas || (d.falas = {}); fa[w.why] = (fa[w.why] || 0) + 1;
    if (!(G.Skip && G.Skip.on) && G.Talk) G.Talk.say(v, w.txt, { dur: Math.min(6, 1.8 + w.txt.length / 14), style: lu ? 'whisper' : undefined });
    const me = bodyOf(); if (w.r && me && me.inside === b.id && T.escuta(me, v) && G.Boatos && G.Boatos.ensina && G.Boatos.ensina(me, w.r, 'ouviu', G.Boatos.deQuem(v, w.r))) d.ouviu = (d.ouviu || 0) + 1;
  }
  T.WHY_FALA = Object.freeze(['boato', 'festa', 'guerra', 'colheita', 'bebida', 'luto']);
  function wordOf(v, set, f, n, b) {
    const S = S_(); const L = []; const line = (key, ctx) => (G.Falas ? G.Falas.line(key, Object.assign({ v, n }, ctx || {})) : null);
    // (the ruler who died, of whom the mourning speaks; the feast of the house tonight, of its cause — D-816, D-821)
    { const lu = b && TC() ? TC().calado(b) : null; if (lu) { const t = line('mesa_luto', { bem: lu.quem }); if (t) return { txt: t, why: 'luto' }; } }
    { const fe = b && TF() ? TF().noiteDe(b) : null; if (fe && fe.fase >= 2) { const t = line('mesa_festa_casa', { bem: fe.causa }); if (t) L.push({ txt: t, why: 'festa' }); } }
    const Bo = G.Boatos; if (Bo) { let best = null; for (const r of Bo.list()) { const how = Bo.sabe(v, r); if (!how) continue; if (!best || (r.d || 0) > (best.r.d || 0)) best = { r, how }; } if (best) { const t = Bo.frase(best.r, Bo.deQuem(v, best.r), best.how); if (t) L.push({ txt: t, why: 'boato', r: best.r }); } }
    const FE = G.Fest; const plan = set && set.festPlan && set.festPlan.day === S.day ? set.festPlan : null; const fd = plan && plan.key && FE && FE.DEF ? FE.DEF[plan.key] : null;
    if (fd && FE.window && FE.window(set)) { const t = line('mesa_festa', { bem: fd.name }); if (t) L.push({ txt: t, why: 'festa' }); }
    const en = f ? G.Fac.enemiesOf(f.id).sort((a, c) => a.id - c.id) : []; if (en.length) { const t = line('mesa_guerra', { bem: 'os de ' + en[0].name }); if (t) L.push({ txt: t, why: 'guerra' }); }
    if (f && G.Village.foodSafe && !G.Village.foodSafe(f.id)) { const t = line('mesa_colheita'); if (t) L.push({ txt: t, why: 'colheita' }); }
    if (G.Ebrio && G.Ebrio.alegre(v)) { const t = line('mesa_bebida'); if (t) L.push({ txt: t, why: 'bebida' }); }
    return L.length ? L[Math.floor(G.hash(Math.imul(v.id | 0, 17) + Math.imul(n, 613) + 11) * L.length) % L.length] : null;
  }

  // ------------------------------ the regulars (D-804) ------------------------------
  // the house remembers who comes and what they ask — from the day's book (d.ped: who sat tonight, what each was served), into the
  // tavern's memory at the closing (b.freg: [[id, noites, dia, { what: times }], …], up to T.FREG; only this file writes it, rule 341).
  // A regular: T.SEMPRE nights or more, the last within T.ESQUECE days; «o de sempre», what one asks most. The body's memory is the
  // person's: the record is by the person, never by who lives it
  T.FREG = 40; T.SEMPRE = 3; T.ESQUECE = 30;
  function book(d, id, key) { const P = d.ped || (d.ped = {}); const q = P[id] || (P[id] = {}); if (key) q[key] = (q[key] || 0) + 1; }
  T.freg = function (b, v) { const L = b && Array.isArray(b.freg) ? b.freg : null; if (!L || !v) return null; for (const e of L) if (e[0] === v.id) return e; return null; };
  T.sempre = function (b, v) {
    const e = T.freg(b, v); if (!e || e[1] < T.SEMPRE || S_().day - e[2] > T.ESQUECE) return null;
    let key = null, n = 0; for (const k of Object.keys(e[3] || {}).sort()) if (e[3][k] > n) { n = e[3][k]; key = k; }
    if (!key) return { noites: e[1], key: null };
    const food = key.startsWith('food:'); const part = food ? key.slice(5) : null;
    return { noites: e[1], key, k: food ? 'food' : key, of: part && part !== '?' ? part : null, nome: food ? DISH_M[part] || 'um prato de comida' : drinkName(key) };
  };
  function remember(b, d) {
    const S = S_(); const L = Array.isArray(b.freg) ? b.freg : (b.freg = []);
    for (const id of Object.keys(d.ped || {}).sort((a, c) => a - c)) {
      if (!S.villagers.has(+id)) continue; let e = L.find(q => q[0] === +id); if (!e) { e = [+id, 0, 0, {}]; L.push(e); }
      if (e[2] !== d.day) { e[1] = Math.min(999, e[1] + 1); e[2] = d.day; }
      const P = d.ped[id]; for (const k of Object.keys(P)) e[3][k] = Math.min(99, (e[3][k] || 0) + P[k]);
      const ks = Object.keys(e[3]); if (ks.length > 4) { ks.sort((a, c) => e[3][c] - e[3][a] || (a < c ? -1 : 1)); for (const k of ks.slice(4)) delete e[3][k]; }
    }
    // (the forgotten: the dead, the long gone; past T.FREG, the fewest nights)
    // (one who owes the house is not forgotten for being away: the slate stays till it is paid — D-825)
    for (let i = L.length - 1; i >= 0; i--) if (!S.villagers.has(L[i][0]) || (S.day - L[i][2] > T.ESQUECE * 2 && !L[i][4])) L.splice(i, 1);
    if (L.length > T.FREG) { L.sort((a, c) => (c[4] ? 1 : 0) - (a[4] ? 1 : 0) || c[1] - a[1] || c[2] - a[2] || a[0] - c[0]); L.length = T.FREG; }
    settle(b);
  }

  // ------------------------------ the slate: «fiado» (D-825) ------------------------------
  // A regular of the house (T.sempre) the keeper trusts — the trust of his ties with him (G.Lacos), or a generous keeper — may drink
  // with no coin, on the slate: the round served with no coin («fiado», the ledger's line of the drink that left the shelf), what he
  // owes written in the house's book of its regulars (b.freg, the entry's fifth place: { deve, d, k, ult }) and in his ties — the
  // debt of the society (G.Lacos, «deve»), which the day of his town pays back when he has the coins, or breaks past its term (the
  // keeper's «traiu», the name of «caloteiro»: soc-vida.js). Up to T.FIADO_MAX owed; one who did not pay is not served till he pays
  // — he pays at the counter first thing («fiado»), the house's book and his ties put right
  T.FIADO_MAX = 1.2; T.FIADO_CONF = 10; T.FIADO_PAGA = 0.5; // (the most on the slate; the trust it takes; the coin one keeps back paying it)
  const debtOf = (b, c) => { const e = T.freg(b, c); return e && e[4] && typeof e[4] === 'object' ? e[4] : null; };
  T.fiado = (b, c) => debtOf(b, c);
  T.caloteiro = (b, c) => { const q = debtOf(b, c); return !!(q && q.cal); };
  T.fiadoOk = function (b, c, p, k) {
    k = k || keeperOf(b); if (!coin(b) || !k || A.isBody(k) || !c || A.isBody(c) || E.coinRef(c) === E.coinRef(k)) return false;
    if (!T.sempre(b, c)) return false; const q = debtOf(b, c); if (q && q.cal) return false; if ((q ? q.deve : 0) + p > T.FIADO_MAX + EPS) return false;
    const s = G.Lacos && G.Lacos.sente ? G.Lacos.sente(k, c) : null;
    return (!!s && s.confianca >= T.FIADO_CONF) || (!!G.Indole && G.Indole.faceta(k, 'generoso') >= 0.55);
  };
  T.anota = function (b, c, p, k) {
    if (!G.inSim) return; const S = S_(); const L = Array.isArray(b.freg) ? b.freg : (b.freg = []); let e = L.find(q => q[0] === c.id); if (!e) { e = [c.id, 0, 0, {}]; L.push(e); }
    const q = e[4] && typeof e[4] === 'object' ? e[4] : (e[4] = { deve: 0, d: S.day, k: k.id });
    q.deve = r2(q.deve + p); q.k = k.id; q.ult = S.day;
    if (G.Lacos) G.Lacos.marca(c, 'deve', k.id, 45, q.deve);
  };
  // (paid at the counter: what is owed, from his coins to the keeper's house — with enough left for the round —, the slate wiped, the ties
  // put right)
  T.cobra = function (b, c, k) {
    const q = debtOf(b, c); if (!q || !coin(b) || !G.inSim) return 0; const kk = S_().villagers.get(q.k) || k; if (!kk) return 0;
    if (E.purse(c) + EPS < q.deve + T.PRICE.drink + T.FIADO_PAGA) return 0;
    if (!E.spend(c, q.deve, E.coinRef(kk), 'fiado')) return 0;
    const Lc = G.Lacos; if (Lc) { Lc.desmarca(c, 'deve', kk.id); if (q.cal) Lc.desmarca(kk, 'traiu', c.id); Lc.ato(c, kk, 'cumpriu'); Lc.marca(kk, 'pagou', c.id, 30); }
    const e = T.freg(b, c); const was = q.deve; e.length = 4; say(c, 'fiado_paga', {}); return was;
  };
  // (the house's book put right by the ties, at the closing: the debt still open — the society's «deve» —, paid by the day of the town (the
  // mark gone), or broken past its term — the keeper's «traiu» since the slate: the house serves him no more till he pays; the debtor
  // dead, the slate wiped)
  function settle(b) {
    const S = S_(); const Lc = G.Lacos;
    for (const e of Array.isArray(b.freg) ? b.freg : []) {
      const q = e[4]; if (!q) continue; const c = S.villagers.get(e[0]);
      if (!c || !Lc) { e.length = 4; continue; }
      const mk = Lc.lembra(c, q.k).find(x => x[0] === 'deve'); if (mk) { if (Number.isFinite(mk[4])) q.deve = r2(mk[4]); continue; }
      if (q.cal) continue;
      const k = S.villagers.get(q.k); const km = k ? Lc.lembra(k, c.id) : [];
      if (km.some(x => x[0] === 'traiu' && x[2] >= q.d)) q.cal = S.day; else e.length = 4;
    }
  }
  // (the key of a line of the menu, as the day's book says it: the drink, or the food by its part)
  const keyOf = it => (it.k === 'food' ? 'food:' + ((Array.isArray(it.of) ? it.of[0] : it.of) || '?') : it.k);
  // (a drink, or a dish, said with its article: «o pulque acabou», «a cerveja», «o prato de arroz»)
  const THE = { cerveja: 'a cerveja', vinho: 'o vinho', mel: 'o hidromel', pulque: 'o pulque' };
  const theOf = sp => (sp.k === 'food' ? String(sp.nome).replace(/^um /, 'o ').replace(/^uma /, 'a ') : THE[sp.k] || sp.nome);
  T.keyOf = keyOf;

  // ------------------------------ the grain of the house's beer (D-802) ------------------------------
  // what its vat's batches were brewed of — the parts of the grain each took (G.Origem: a use tells the parts that left; the batch keeps
  // them, act-oficio.js) —, kept on the tavern as the beer on its shelf: a batch made adds its grain, a pour out of the shelf takes its
  // share, beer that came from the store is of a grain not known. Only this file writes b.malte (rule 341)
  G.worldHooks.push(() => { if (D.onMove && !D.onMove.includes(malt)) D.onMove.push(malt); });
  function malt(e) {
    if (e[5] !== 'cerveja') return; const S = S_(); const from = e[3], to = e[4], n = e[6];
    const tav = ref => { if (typeof ref !== 'string' || ref.charCodeAt(0) !== 98 || ref[1] !== ':') return null; const b = S.buildings.get(+ref.slice(2)); return b && b.type === 'taverna' ? b : null; };
    const bt = tav(to), bf = tav(from);
    if (bt && bt !== bf) { const M = bt.malte && typeof bt.malte === 'object' ? bt.malte : (bt.malte = {}); const op = e[8] === 'fornada' ? A.get(e[7]) : null; const de = op && op.data && op.data.de;
      const tot = de ? Object.keys(de).reduce((a, k) => a + de[k], 0) : 0;
      if (tot > EPS) for (const k of Object.keys(de)) M[k] = r4((M[k] || 0) + n * de[k] / tot); else M['?'] = r4((M['?'] || 0) + n); }
    if (bf && bf !== bt && bf.malte) { const left = D.get(from, 'cerveja'); const M = bf.malte; const all = Object.keys(M).reduce((a, k) => a + M[k], 0); const f0 = all > EPS ? Math.max(0, Math.min(1, left / all)) : 0;
      for (const k of Object.keys(M)) { M[k] = r4(M[k] * f0); if (M[k] <= EPS) delete M[k]; } }
  }
  // (the grain the beer on a shelf is mostly of — a cereal of G.Origem —, or null: none brewed here, or not known)
  T.malte = function (b) { const M = b && b.malte; if (!M) return null; let best = null, bn = 0; for (const k of Object.keys(M).sort()) if (M[k] > bn) { bn = M[k]; best = k; } return best && best !== '?' && OR() && OR().FOOD[best] ? best : null; };

  // ------------------------------ the body's verbs at a tavern (D-808) ------------------------------
  // what the body's hands can do there besides the menu, as it is now (only read: the screen's verbs ask it): a round for its table —
  // the keeper serves everyone at it, the body pays each cup as it is handed over —; a song asked of the night's musician, of the body's
  // people if he knows it; a coin to the musician; a place in the game of bones at its table, and a throw with a little stake
  T.RODADA = 6; T.MUSICA = 0.2; T.APOSTA = 0.1; T.MUSE_ASK = 0.9;
  const civName = c => (G.CIVS && G.CIVS[c] && G.CIVS[c].adj) || null;
  // (who would play the song asked: the musician at the stage, else of who sits at the tables between rounds the one most for it)
  function musicianFor(op) {
    const S = S_(); const d = op.data; if (d.mus && S.villagers.get(d.mus)) return S.villagers.get(d.mus);
    let best = null, bs = T.MUSE_ASK; for (const id of Object.keys(d.mesa).sort((a, c) => a - c)) { const m = d.mesa[id]; if (m.body || m.st !== 5) continue; const o = S.villagers.get(+id); if (!o || !o.task || o.task.type !== 'tavern' || segura(o)) continue; const s = muse(o); if (s > bs) { bs = s; best = o; } } // (not who plays the body's game: D-962)
    return best;
  }
  // (does the musician know the songs of the body's people: his own, or of a people his has met — and he is open to them — by the hash)
  function knowsSong(mu, v) {
    const cm = G.Fac.civOfV(mu), cv = G.Fac.civOfV(v); if (cm === cv) return true;
    const fm = G.Fac.get(G.Fac.idOfV(mu)), fv = G.Fac.idOfV(v); if (!fm || !fm.rel || !fm.rel[fv]) return false;
    return G.hash(Math.imul(mu.id | 0, 53) + String(cv).length * 977 + 3) < 0.35 + 0.5 * ax(mu, 'abe');
  }
  function verbs(v, op, b) {
    const S = S_(); const d = op.data; const me = d.mesa[v.id]; const at = !!me && me.corpo && me.seat; const out = {};
    { const quem = []; if (at && me.g) for (const id of Object.keys(d.mesa).sort((a, c) => a - c)) { const m = d.mesa[id]; const o = S.villagers.get(+id); if (!o || o === v || m.body || m.g !== me.g || m.st === 6 || m.st === 9 || m.paga || m.zz) continue; if (quem.length < T.RODADA) quem.push(o); }
      const k = drinkOn(b); const free = !(v.carry && v.carry.n > EPS) && !!me && (me.cv === 'entre' || me.cv === 'chama');
      const n = quem.length + (free && k ? 1 : 0); const p = r2(n * T.PRICE.drink);
      out.rodada = !at ? { ok: false, why: 'Sente-se a uma mesa primeiro.' } : !G.Vg.grown(v) ? { ok: false, why: T.menor(v, k) } : !quem.length ? { ok: false, why: 'Não há ninguém à sua mesa.' } : !k ? { ok: false, why: 'Não há o que beber agora.' }
        : !T.atHand(b) || keeperOf(b) === v ? { ok: false, why: 'Não há quem sirva a mesa agora.' } : D.free('b:' + b.id, k) + EPS < n * T.DOSE[k] ? { ok: false, why: 'Não há bebida para tantos.' }
          : coin(b) && !canPay(v, p) ? { ok: false, why: `Falta dinheiro: a rodada custa ${money(b, p)}.` } : { ok: true, quem, k, n, p, mine: free && k ? { k, nome: drinkName(k) } : null }; }
    { const mu = musicianFor(op); const asked = d.pedida && d.pedida.by === v.id;
      out.musica = !mu ? { ok: false, why: 'Ninguém aqui toca esta noite.' } : mu === v ? { ok: false, why: '' } : asked ? { ok: false, why: 'Você já pediu uma: espere.' } : coin(b) && !canPay(v, T.MUSICA) ? { ok: false, why: `Falta dinheiro: ${money(b, T.MUSICA)} ao músico.` } : { ok: true, mu, p: coin(b) ? T.MUSICA : 0 }; }
    { const j = at && me.g && d.jogo ? d.jogo[me.g] : null; const dentro = !!j && j.quem.includes(v.id);
      out.jogo = !at ? { ok: false, why: 'Sente-se a uma mesa primeiro.' } : !G.Vg.grown(v) ? { ok: false, why: T.menor(v, 'jogo') } : !j ? { ok: false, why: 'Ninguém joga ossinhos à sua mesa.' } : !dentro && d.fecha ? { ok: false, why: 'A taverna está fechando: nenhum jogo novo.' } : dentro && j.quem.length < 2 ? { ok: false, why: 'Não há com quem jogar.' }
        : dentro && coin(b) && !canPay(v, T.APOSTA) ? { ok: false, why: `Falta dinheiro para a aposta (${money(b, T.APOSTA)}).`, dentro } : { ok: true, j, dentro, aposta: coin(b) ? T.APOSTA : 0 }; }
    return out;
  }
  // (only read, for the screen: the verbs of the body at its tavern now, and the coin to a musician)
  T.verbos = function (v) { const s = v && T.corpo(v); if (!s) return null; const op = A.get(s.op); const b = S_().buildings.get(s.b); const r = verbs(v, op, b); r.price = n => money(b, n); return r; };
  T.gorjetaCan = function (v, o) {
    const S = S_(); if (!v || !o || v === o || !A.isBody(v)) return { ok: false, why: '' }; const b = S.buildings.get(v.inside); const op = b && b.type === 'taverna' ? T.dia(b) : null;
    if (!op || o.inside !== b.id || !(op.data.mus === o.id || (op.data.musicos || []).includes(o.id))) return { ok: false, why: '' };
    if (!coin(b)) return { ok: false, why: 'O povo não usa moeda.' }; if (E.coinRef(v) === E.coinRef(o)) return { ok: false, why: 'É da sua casa.' };
    return canPay(v, T.TIP) ? { ok: true, p: T.TIP, price: money(b, T.TIP) } : { ok: false, why: 'Você não tem com que dar gorjeta.' };
  };
  const bodyAt = (v, opId) => { if (!G.inSim || !v || !A.isBody(v)) return null; const op = A.get(opId); const b = op && live(op) ? S_().buildings.get(op.at) : null; return b && T.aberta(b) ? { op, b } : null; };
  // the round for the table (the body's hands, in the world's step): each one at its table to be served the house's drink — the keeper
  // fills them as one tray —, paid by the body as each is handed over; the body's own cup too, its hands free; the fame of the round
  T.rodada = function (v, opId) {
    const x = bodyAt(v, opId); if (!x) return { ok: false, why: 'A taverna está fechada.' }; const { op, b } = x; const c = verbs(v, op, b).rodada; if (!c.ok) return c;
    const d = op.data; const me = d.mesa[v.id];
    for (const o of c.quem) { const m = d.mesa[o.id]; m.paga = v.id; if (m.st === 5 && o.task && o.task.type === 'tavern' && o.task.st === 5) { order(o, o.task, b, op); m.want = 'drink'; } }
    if (c.mine) { me.pedido = { k: c.mine.k, of: null, nome: c.mine.nome }; me.cv = 'pedido'; me.st = 2; me.srv = 0; me.guarda = [me.it, me.q, me.g]; }
    say(v, 'rodada_mesa', {}); if (G.Fama && G.Fama.feito) G.Fama.feito(v, 'rodada'); tally(d, 'rodada', 'corpo'); callKeeper(b, op);
    return { ok: true, msg: `Você paga uma rodada para a mesa: ${c.n} ${c.n === 1 ? 'caneca' : 'canecas'}, ${money(b, c.p)}.`, n: c.n };
  };
  // a song asked: the coin to the musician (by the ledger) and the song of the body's people — if he knows it; if not, he says so and
  // takes nothing. Not at the stage, he goes up now; at it, the next song is the one asked
  T.musica = function (v, opId) {
    const x = bodyAt(v, opId); if (!x) return { ok: false, why: 'A taverna está fechada.' }; const { op, b } = x; const c = verbs(v, op, b).musica; if (!c.ok) return c;
    const S = S_(); const d = op.data; const mu = c.mu; const civ = G.Fac.civOfV(v); const povo = civName(civ);
    if (G.Possess.dealt) G.Possess.dealt({ to: mu.id });
    if (!knowsSong(mu, v)) { say(mu, 'musica_nao', { povo: povo ? povo + 's' : 'da sua terra' }); return { ok: true, nao: 1, msg: `${G.cap(G.Possess.knows.call(v, mu))} não sabe as canções ${povo ? povo + 's' : 'da sua terra'}.` }; }
    if (c.p && !E.spend(v, c.p, E.coinRef(mu), 'musica')) return { ok: false, why: 'Não deu.' };
    d.pedida = { civ, by: v.id, mus: mu.id, t: r1(S.clock) }; say(mu, 'musica_sim', { povo: povo || 'da sua terra' }); tally(d, 'musica', 'pedida');
    const t = mu.task; if (d.mus === mu.id && t && t.st === 6) t.me = r1(Math.max(t.mw || 0, S.clock) + T.SET); else if (!d.mus && t && t.type === 'tavern' && t.st === 5 && d.mesa[mu.id]) startSet(mu, t, b, op);
    return { ok: true, msg: `${G.cap(G.Possess.knows.call(v, mu))} toca uma canção ${povo || 'da sua terra'}${c.p ? ` (${money(b, c.p)})` : ''}.` };
  };
  // a coin thrown to the musician, purse to purse by the ledger
  T.gorjeta = function (v, oId) {
    if (!G.inSim || !v || !A.isBody(v)) return { ok: false, why: '' }; const S = S_(); const o = S.villagers.get(oId); const c = T.gorjetaCan(v, o); if (!c.ok) return c;
    if (!E.spend(v, T.TIP, E.coinRef(o), 'gorjeta')) return { ok: false, why: 'Não deu.' };
    const op = T.dia(S.buildings.get(v.inside)); if (G.Lacos) G.Lacos.ato(v, o, 'dadiva'); if (G.Possess.dealt) G.Possess.dealt({ to: o.id }); say(o, 'gorjeta_obrigado', {}); if (op) tally(op.data, 'gorjeta', 'corpo');
    return { ok: true, msg: `Você joga ${c.price} para ${G.Possess.knows.call(v, o)}.` };
  };
  // a cup paid for one at the tables (the body's hands — «Pagar uma bebida a …», the invitation to drink of two already at the tavern:
  // the wave 4 I, D-921): a round of one, as the round of the table — the one between rounds orders now, the house's drink; whoever is
  // at their cup or waiting has the next one paid —, the body paying it as it is handed over (serve: m.paga). Only read
  T.convidaCan = function (v, o) {
    const S = S_(); if (!v || !o || v === o || !A.isBody(v) || !v.inside) return { ok: false, why: '' };
    const b = S.buildings.get(v.inside); const op = b && b.type === 'taverna' && b.built ? T.dia(b) : null; if (!op || !live(op) || !T.aberta(b)) return { ok: false, why: '' };
    const d = op.data; const m = d.mesa[o.id]; const nm = G.Possess.knows.call(v, o);
    if (!m || m.body || m.corpo || o.inside !== b.id) return { ok: false, why: `${G.cap(nm)} não está às mesas.` };
    if (!G.Vg.grown(v) || !G.Vg.grown(o)) return { ok: false, why: T.menor(G.Vg.grown(v) ? o : v, drinkOn(b)) };
    if (m.st === 1) return { ok: false, why: `${G.cap(nm)} ainda está chegando à mesa.` };
    if (m.st === 6) return { ok: false, why: `${G.cap(nm)} está tocando.` };
    if (m.st === 9) return { ok: false, why: `${G.cap(nm)} está dançando.` };
    if (m.zz) return { ok: false, why: `${G.cap(nm)} cochila na mesa.` };
    if (m.paga) return { ok: false, why: `A próxima de ${nm} já está paga.` };
    const k = drinkOn(b); if (!k) return { ok: false, why: 'Não há o que beber agora.' };
    if (!T.atHand(b) || keeperOf(b) === v) return { ok: false, why: 'Não há quem sirva agora.' };
    if (D.free('b:' + b.id, k) + EPS < T.DOSE[k]) return { ok: false, why: 'Não há bebida na prateleira.' };
    if (coin(b) && !canPay(v, T.PRICE.drink)) return { ok: false, why: `Falta dinheiro: ${drinkName(k)} custa ${money(b, T.PRICE.drink)}.` };
    return { ok: true, k, p: coin(b) ? T.PRICE.drink : 0, price: coin(b) ? money(b, T.PRICE.drink) : '', op: op.id };
  };
  T.convida = function (v, oId) {
    if (!G.inSim || !v || !A.isBody(v)) return { ok: false, why: '' }; const S = S_(); const o = S.villagers.get(oId); const c = T.convidaCan(v, o); if (!c.ok) return c;
    const op = A.get(c.op); const b = S.buildings.get(op.at); const d = op.data; const m = d.mesa[o.id];
    m.paga = v.id; const now = m.st === 5 && o.task && o.task.type === 'tavern' && o.task.st === 5; if (now) { order(o, o.task, b, op); m.want = 'drink'; }
    if (G.Possess.dealt) G.Possess.dealt({ to: o.id }); tally(d, 'rodada', 'convite'); callKeeper(b, op); const nm = G.Possess.knows.call(v, o);
    return { ok: true, now: now ? 1 : 0, msg: now ? `Você paga ${drinkName(c.k)} para ${nm}${c.price ? ` (${c.price})` : ''}.` : `A próxima de ${nm} é por sua conta${c.price ? ` (${c.price})` : ''}.`, k: c.k };
  };
  // the game of bones at the body's table: in, and then a throw — against each of the others in turn, the four bones' faces by the hash
  // of the throw (the astragalus' 1, 3, 4, 6: never the world's chance), the stake from the loser's coins to the winner's at once
  const FACES = [1, 3, 4, 6];
  T.jogar = function (v, opId) {
    const x = bodyAt(v, opId); if (!x) return { ok: false, why: 'A taverna está fechada.' }; const { op, b } = x; const c = verbs(v, op, b).jogo; if (!c.ok) return c;
    const S = S_(); const d = op.data; const j = c.j;
    if (!c.dentro) { j.quem.push(v.id); j.ate = Math.max(j.ate, r1(S.clock + T.JOGO)); tally(d, 'jogo-ossos', 'corpo'); return { ok: true, entrou: 1, msg: 'Você entra no jogo de ossinhos.' }; }
    const others = j.quem.filter(id => id !== v.id).map(id => S.villagers.get(id)).filter(Boolean); if (!others.length) return { ok: false, why: 'Não há com quem jogar.' };
    const o = others[j.n % others.length]; j.n++; j.ate = Math.max(j.ate, r1(S.clock + T.JOGO * 0.5));
    const roll = w => { let s = 0; for (let i = 0; i < 4; i++) s += FACES[Math.floor(G.hash(Math.imul(op.id | 0, 7) + Math.imul(j.n, 977) + Math.imul(w.id | 0, 131) + i * 53 + 29) * 4) % 4]; return s; };
    const a = roll(v), bb = roll(o); const st = c.aposta; const nm = G.Possess.knows.call(v, o); const same = E.coinRef(v) === E.coinRef(o);
    if (G.Possess.dealt) G.Possess.dealt({ to: o.id }); tally(d, 'jogo-ossos', 'aposta');
    let msg, got = 0;
    if (a > bb) { if (st && !same && canPay(o, st) && E.spend(o, st, E.coinRef(v), 'aposta')) { got = st; msg = `Os ossinhos caem: ${a} contra ${bb}. Você ganha ${money(b, st)} de ${nm}.`; } else msg = `Os ossinhos caem: ${a} contra ${bb}. Você ganha${st ? `, mas ${nm} não tem com que pagar` : ''}.`; }
    else if (a < bb) { if (st && !same && E.spend(v, st, E.coinRef(o), 'aposta')) got = -st; msg = `Os ossinhos caem: ${a} contra ${bb}. Você perde${got ? ` ${money(b, st)} para ${nm}` : ''}.`; }
    else msg = `Os ossinhos caem: ${a} a ${bb}. Empate.`;
    return { ok: true, msg, a, b: bb, got, win: a > bb ? 1 : a < bb ? -1 : 0 };
  };

  // ------------------------------ the definition, and the god's body at the tavern ------------------------------
  const where = b => G.Village.buildName(b).toLowerCase();
  const money = (b, n) => (G.Falas ? G.Falas.price(b, n) : String(n));
  A.def('taverna', {
    name: 'Taverna', conserve: false, many: false,
    purpose: 'O dia de uma taverna: abrir na hora, servir quem chega (comida e a bebida do povo), receber, comprar o que falta no armazém, fazer a cerveja na cuba, fechar.',
    needs: 'uma taverna na cidade com o seu taverneiro, e o que servir na prateleira',
    title(op) { const S = S_(); const b = S.buildings.get(op.at); const d = op.data; return `O dia ${b ? 'd' + (G.gen(G.Village.buildName(b)) === 'a' ? 'a ' : 'o ') + where(b) : 'da taverna'}: ${d.servidos} servidos${Object.keys(d.mesa).length ? `, ${Object.keys(d.mesa).length} à mesa agora` : ''}`; },
    avail(c, v, set) {
      for (const b of E.byType(set.id, 'taverna')) { const op = T.dia(b); if (!op) continue; return { ok: T.aberta(b), why: T.aberta(b) ? '' : 'fechada a esta hora', txt: `A taverna de ${set.name} está aberta`, known: G.dist(v.x, v.y, b.x, b.y) < 30 }; }
      return null;
    },
    tick,
    // (the keeper with the cups on his way to a table or handing them over: his hands are the round's — a call from outside
    // waits, D-094)
    leg(op, v) { const t = v.task; return t && t.type === 'atender' && t.op === op.id && t.st >= 2 && t.st <= 14 && t.st !== 7 ? 'servir' : null; }, // (and at the god's body's table, with its order: D-767)
    text(v, t, op) {
      const S = S_();
      if (t.type === 'atender' && t.st >= 10 && t.st <= 14) { const c = t.corpo && S.villagers.get(t.corpo); const nm = c ? c.name : 'um freguês'; return t.st <= 11 ? `Atendendo à mesa de ${nm}` : t.st === 12 ? `Enchendo o pedido de ${nm}` : `Levando o pedido à mesa de ${nm}`; }
      if (t.type === 'atender' && (t.st === 40 || t.st === 41)) { const c = S.villagers.get(t.ex); return `Tirando ${c ? c.name : 'um bêbado'} da taverna`; } // (T2)
      if (t.type === 'atender') { const c = t.cust && S.villagers.get(t.cust[0]); return t.st < 1 ? 'Indo para a taverna' : t.st === 2 && c ? `Enchendo ${t.cust.length > 1 ? 'as canecas' : 'a caneca'} de ${c.name}` : (t.st === 3 || t.st === 4) && c ? `Levando ${t.k === 'food' ? 'o prato' : 'a bebida'} à mesa de ${c.name}` : 'No balcão da taverna'; }
      if (t.type === 'tavern') {
        if (t.st === 6) return 'Tocando música na taverna';
        if (brawls.has(v.id)) return 'Brigando na taverna';
        if (v.ebrioD > 0) return 'Desmaiado de bêbado na taverna'; // (T2)
        if (t.st === 0) return 'Indo para a taverna';
        if (t.st === 1) return 'Entrando na taverna';
        if (t.st === 2) return 'Sentado na taverna, esperando ser servido';
        if (t.st === 3) return v.carry && v.carry.k === 'food' ? 'Comendo na taverna' : G.Ebrio && G.Ebrio.bebado(v) ? 'Bebendo além da conta na taverna' : 'Bebendo e conversando na taverna';
        if (t.st === 5) return 'Conversando à mesa da taverna';
        if (t.st === 7) return 'Servindo-se no balcão da taverna';
        if (t.st === 8) return 'Voltando à mesa da taverna';
      }
      return null;
    },
    offers(v, x, y, r) {
      const S = S_(); const out = [];
      for (const b of S.buildings.values()) {
        if (b.type !== 'taverna' || !b.built) continue;
        const at = G.Vg.door(b); if (G.dist(x, y, at[0], at[1]) > r + 2) continue;
        if (G.Village.facOfSet(b.set) !== G.Fac.idOfV(v)) continue;
        const op = T.dia(b); const mine = v.job === b.id && v.role === 'taverneiro';
        const m = op && op.data.mesa[v.id]; const c = v.carry;
        if (mine) {
          if (!op && inHours(b)) out.push({ id: 'taverna.abrir:' + b.id, act: 'abrir', b: b.id, label: 'Abrir a taverna', at, anim: 'apontar', hands: 0, ok: !openedToday(b) && T.menu(b).length > 0, why: openedToday(b) ? 'Hoje a taverna já abriu e fechou.' : 'Não há o que servir: compre no armazém primeiro.' });
          if (op && live(op)) {
            out.push({ id: 'taverna.fechar:' + op.id, act: 'fechar', op: op.id, label: 'Fechar a taverna por hoje', at, anim: 'apontar', hands: 0 });
            const id = op.data.fila[0]; const w = id && S.villagers.get(id);
            if (w) out.push({ id: 'taverna.servir:' + op.id + ':' + w.id, act: 'servir', op: op.id, cust: w.id, label: `Servir ${w.name} (${op.data.mesa[w.id] && op.data.mesa[w.id].want === 'food' ? 'comida' : 'bebida'})`, at, anim: 'servir', hands: 1 });
          }
          continue;
        }
        if (!op || !T.aberta(b)) continue;
        if (m && m.corpo) continue; // (the body at a table, or at the counter: its own hands — the provider of cardapio-ui.js, D-767)
        if (m && c && c.op === op.id) { out.push({ id: 'taverna.consumir:' + op.id, act: 'consumir', op: op.id, label: c.k === 'food' ? 'Comer' : `Beber ${T.nome(c.k)}`, at, anim: c.k === 'food' ? 'comer' : 'beber', hands: 1 }); continue; }
        if (m) { out.push({ id: 'taverna.sair:' + op.id, act: 'sair', op: op.id, label: 'Levantar e sair da taverna', at, anim: 'apontar', hands: 0 }); continue; }
        if (c && c.n > EPS) continue;
        // (a tavern with seats in its plan: the body goes in and sits down, and the keeper comes to its table — D-767; ordering from the
        // door is the way of a tavern with no plan)
        { const tb = G.Interiors && G.Interiors.table ? G.Interiors.table(b) : null; if (tb && tb.byUse && SEAT_USES.some(u => (tb.byUse.get(u) || []).length)) continue; }
        for (const it of T.menu(b)) out.push({ id: 'taverna.pedir:' + op.id + ':' + it.k, act: 'pedir', op: op.id, k: it.k, label: `Sentar e pedir ${T.nome(it.k)}${coin(b) ? ` (${money(b, it.p)})` : ''}`, at, anim: 'apontar', hands: 0, ok: (it.k === 'food' || G.Vg.grown(v)) && !full(b, op) && (!coin(b) || E.purse(v) + EPS >= it.p), why: it.k !== 'food' && !G.Vg.grown(v) ? T.menor(v, it.k) : full(b, op) ? 'A taverna está cheia.' : 'Falta dinheiro.' });
      }
      return out;
    },
    acts: {
      pedir: {
        can(v, o) { const op = A.get(o.op); if (!op || !live(op)) return { ok: false, why: 'A taverna fechou.' }; const b = S_().buildings.get(op.at); if (!T.aberta(b)) return { ok: false, why: 'A taverna está fechada.' }; if (o.k !== 'food' && !G.Vg.grown(v)) return { ok: false, why: T.menor(v, o.k) }; if (op.data.mesa[v.id]) return { ok: false, why: 'Você já está à mesa.' }; if (full(b, op)) return { ok: false, why: 'A taverna está cheia.' }; if (coin(b) && E.purse(v) + EPS < T.PRICE[o.k === 'food' ? 'food' : 'drink']) return { ok: false, why: 'Falta dinheiro.' }; return { ok: true }; },
        run(v, o) { const op = A.get(o.op); const S = S_(); op.data.mesa[v.id] = { t: Math.round(S.clock * 10) / 10, r: 0, want: o.k === 'food' ? 'food' : 'drink', st: 2, body: 1 }; op.data.fila.push(v.id); const b = S.buildings.get(op.at); say(v, 'pedir_taverna', { bem: T.nome(o.k) }); return { ok: true, msg: keeperOf(b) && !A.isBody(keeperOf(b)) ? 'Você senta e pede. Agora é esperar ser servido.' : 'Você senta e pede — mas não há ninguém para servir agora.' }; },
      },
      consumir: {
        deed: 'comer',
        can(v, o) { const op = A.get(o.op); return op && v.carry && v.carry.op === op.id ? { ok: true } : { ok: false, why: 'Você não tem nada para beber.' }; },
        run(v, o) { const op = A.get(o.op); const c0 = v.carry; if (c0 && c0.k !== 'food' && !G.Vg.grown(v)) { const why = T.menor(v, c0.k); finishCup(v, op); return { ok: false, why }; } const k = finishCup(v, op); const m = op.data.mesa[v.id]; if (m) { m.r++; m.st = 2; } return k ? { ok: true, msg: k === 'food' ? 'Você come.' : 'Você bebe.' } : { ok: false, why: 'Não deu.' }; },
      },
      sair: {
        can(v, o) { const op = A.get(o.op); return op && op.data.mesa[v.id] ? { ok: true } : { ok: false, why: 'Você não está à mesa.' }; },
        run(v, o) { const op = A.get(o.op); finishCup(v, op); delete op.data.mesa[v.id]; op.data.fila = op.data.fila.filter(id => id !== v.id); return { ok: true, msg: 'Você se levanta e sai.' }; },
      },
      servir: {
        deed: 'trabalho',
        can(v, o) { const op = A.get(o.op); if (!op || !live(op)) return { ok: false, why: 'A taverna fechou.' }; if (!G.Vg.grown(v) && G.isNight()) return { ok: false, why: `${v.name} tem ${Math.floor(v.age)} anos: não trabalha na taverna depois de escurecer.` }; const c = S_().villagers.get(o.cust); return c && op.data.mesa[c.id] ? { ok: true } : { ok: false, why: 'Não está mais à mesa.' }; },
        run(v, o) { const op = A.get(o.op); const c = S_().villagers.get(o.cust); op.data.fila = op.data.fila.filter(id => id !== c.id); const r = serve(op, v, c); return r.ok ? { ok: true, n: r.n, msg: `Você serve ${T.nome(r.k)} a ${c.name}${r.p ? ` e recebe ${money(S_().buildings.get(op.at), r.p)}` : ''}.` } : r; },
      },
      abrir: {
        can(v, o) { const b = S_().buildings.get(o.b); if (!b || v.job !== b.id) return { ok: false, why: 'A taverna não é sua.' }; if (!G.Vg.grown(v)) return { ok: false, why: `${v.name} tem ${Math.floor(v.age)} anos: quem abre a taverna é gente crescida.` }; if (!inHours(b)) return { ok: false, why: 'Não é hora de abrir.' }; if (openedToday(b) || T.dia(b)) return { ok: false, why: 'Hoje a taverna já abriu.' }; return T.menu(b).length ? { ok: true } : { ok: false, why: 'Não há o que servir.' }; },
        run(v, o) { const b = S_().buildings.get(o.b); const op = open(b); return op ? { ok: true, msg: 'Você abre a taverna.' } : { ok: false, why: 'Não deu para abrir.' }; },
      },
      fechar: {
        can(v, o) { const op = A.get(o.op); return op && live(op) && v.job === op.at ? { ok: true } : { ok: false, why: 'A taverna não é sua.' }; },
        run(v, o) { const op = A.get(o.op); if (Object.keys(op.data.mesa).length) say(v, 'fechando', {}); close(op, 'ok', 'fechada pelo taverneiro'); return { ok: true, msg: 'Você fecha a taverna por hoje.' }; },
      },
    },
  });
  // (whoever dies or is taken leaves the tables; the keeper gone, the day closes when nobody keeps it — tick)
  A.hooks.gone.push(function (v) {
    for (const op of A.all()) {
      if (op.def !== 'taverna' || !live(op)) continue;
      if (op.data.mesa[v.id]) { delete op.data.mesa[v.id]; op.data.fila = op.data.fila.filter(id => id !== v.id); }
      // (the keeper who had the god's body's order, gone or taken in the middle of it: the order called again at once — another, or
      // the counter — D-767)
      for (const id in op.data.mesa) { const m = op.data.mesa[id]; if (m.corpo && m.srv === v.id) { m.srv = 0; delete m.vem; if (m.cv === 'carta') m.cv = 'chama'; m.cs = r1(S_().clock); } }
    }
  });

  // ------------------------------ a bebedeira (T2, D-830 a D-839) ------------------------------
  // The drink in each one is G.Ebrio's (embriaguez.js: the stomach, the blood, the faint, the hangover): the tavern gives it its doses
  // (taste, T.bite) and lives what the drunk do at its tables by who they are (G.Ebrio.impulso, pure) — the act at the table (m.eb:
  // [act, the other, until, the way of it, the cause, the contact done, since]) and the other's answer (m.ebR: [act, who, until, to hit
  // back]), in the day's book (op.data: a save keeps them) and counted in it with the way (d.atos); the drink thrown at the other leaves
  // by the ledger ('jogou') and lies on the floor (d.chao, the 3D's poça: P5); the dance in the middle of the hall with no music on; the
  // one passed out at the table (m.dz: 'mesa', or 'chao'), dragged out to the street by the keeper (st 40, 41: «arrastar» / «arrastado»)
  // or home by a friend of the table (G.Ebrio.arrasta); the day ended over one still out puts one down at the door. Nothing drawn by
  // lot: the índole, the drink, the ids and the clock (G.hash)
  T.IMP = 6;       // (seconds between two looks of a drunk one at what to do — each at a moment of one's own)
  T.ARRASTA = 2.2; // (seconds of the keeper taking hold of one out of drink before the drag)
  T.CAIDO = 3.1;   // (the errand of one out at the table: nothing of the evening takes one from it)
  T.JOGA = 0.55;   // (seconds into the throw the drink leaves the cup)
  T.MOLHA = 2;     // (seconds of the wet one's start)
  const ACTING = { 2: 1, 3: 1, 4: 1, 5: 1 }; // (at the table: waiting, with the cup, given to drink, between rounds)
  // (who is about at the tables, for the drunk one's look: [person, at one's own table]; and the partner drawn into another's talk)
  function ebCtx(v, b, op, m, slot) {
    const S = S_(); const d = op.data; const quem = []; let par = null;
    for (const id of Object.keys(d.mesa)) {
      if (+id === v.id) continue; const mo = d.mesa[id]; if (mo.body || mo.corpo || mo.dz || !ACTING[mo.st]) continue;
      const o = S.villagers.get(+id); if (!o || !o.task || o.task.type !== 'tavern' || o.ebrioD > 0 || brawls.has(o.id)) continue;
      quem.push([o, !!(m.g && mo.g === m.g)]);
      const e = mo.eb; if (o.id === v.partner && e && e[1] && e[1] !== v.id && S.clock < e[2] && (e[0] === 'talk' || e[0] === 'hug' || e[3] === 'corte')) { const x = S.villagers.get(e[1]); if (x && x.g !== o.g && !(G.Vg.relatedClose && G.Vg.relatedClose(o, x))) par = [o, x]; }
    }
    const c = v.carry;
    return { slot, quem, cup: !!(c && c.op === op.id && c.k !== 'food' && c.n > EPS), musica: musicOn(op), dito: !!m.ss, cj: m.cj || 0, par };
  }
  // (who is answering what a drunk one did to him at the table — the drink in the face, the insult, the hug —: the answer (m.ebR) not given
  // yet — under way, or its end due, the hit back of the quick to anger with it; only ebLife gives it. It comes before the rest of the
  // table's life: the stage, the dance, the doze, the next round wait for it — L-2162)
  const answering = m => !!(m && m.ebR);
  T.answering = answering;
  // the drunk one's act at the tables, each step of one's table life: the other's answer, the act under way, or a look at what to do
  function ebLife(v, t, b, op, dt) {
    const S = S_(); const d = op.data; const m = d.mesa[v.id]; if (!m || m.body || m.corpo || !G.Ebrio) return false; void dt;
    if (m.ebR) {
      if (S.clock < m.ebR[2] && ACTING[t.st]) { v.act = m.ebR[0]; faceTo(v, S.villagers.get(m.ebR[1])); return true; }
      const w = m.ebR; delete m.ebR; const o = S.villagers.get(w[1]);
      if (w[3] && o && d.mesa[o.id] && ACTING[t.st] && !brawls.has(v.id) && !brawls.has(o.id)) { brawl(v, o, b, op); tally(d, 'revida', 'molhado'); return false; } // (the wet one hits back)
    }
    if (m.eb) { if (S.clock < m.eb[2]) return ebStep(v, t, b, op, m); ebDone(v, b, op, m); }
    if (!ACTING[t.st] || m.zz || brawls.has(v.id) || d.mus === v.id || (d.expulsa && d.expulsa.b === v.id) || S.clock < (m.ec || 0) || !G.Ebrio.alegre(v)) return false;
    const slot = Math.floor((S.clock + T.IMP * G.hash(Math.imul(v.id | 0, 389) + 3)) / T.IMP); if (m.ek === slot) return false; m.ek = slot;
    const imp = G.Ebrio.impulso(v, ebCtx(v, b, op, m, slot)); if (!imp) return false;
    if (imp.a === 'danca' && segura(v)) return false; // (not up to dance from the body's game: D-962)
    return ebStart(v, t, b, op, m, imp, slot);
  }
  function ebStart(v, t, b, op, m, imp, slot) {
    const S = S_(); const d = op.data; const o = imp.o ? S.villagers.get(imp.o) : null; const mo = o ? d.mesa[o.id] : null;
    tally(d, imp.a, imp.fam); m.ec = r1(S.clock + (imp.dur || 2) + 5 + 7 * G.hash(Math.imul(v.id | 0, 53) + (slot | 0)));
    { const w = G.Ebrio.fala(v, imp.a, o, imp, slot); if (w && !(G.Skip && G.Skip.on) && G.Talk) G.Talk.say(v, w, { dur: Math.min(5, 1.6 + w.length / 15) }); }
    if (imp.a === 'briga') { if (o && mo && !brawls.has(o.id) && !brawls.has(v.id)) brawl(v, o, b, op); return false; } // (the call to the fists: the tavern's brawl)
    m.eb = [imp.a, o ? o.id : 0, r1(S.clock + imp.dur), imp.fam, imp.why, 0, r1(S.clock)];
    if (imp.fam === 'segredo') m.ss = 1; if (imp.fam === 'corte' && o) m.cj = o.id;
    if (o && mo && ACTING[mo.st] && !mo.eb && !mo.zz && !brawls.has(o.id)) { const rv = G.Ebrio.resposta(o, imp.a, v, imp.fam); if (rv) mo.ebR = [rv, v.id, r1(S.clock + imp.dur), 0]; }
    if (imp.a === 'danca') { toDance(v, t, b, op, m); v.act = 'danca'; return false; } // (to the floor, the music or none: st 9)
    v.act = imp.a; if (o) faceTo(v, o); return true;
  }
  function ebStep(v, t, b, op, m) {
    const S = S_(); const e = m.eb; if (e[0] === 'danca' || !ACTING[t.st]) return false;
    const o = e[1] ? S.villagers.get(e[1]) : null; v.act = e[0]; if (o) faceTo(v, o);
    if (e[0] === 'jogar-bebida' && !e[5] && S.clock >= e[6] + T.JOGA) { e[5] = 1; thrown(v, o, b, op); }
    return true;
  }
  // (the drink thrown: out of the cup by the ledger — 'jogou' —, on the floor by the one it was thrown at — a poça, d.chao —, the
  // other wet a while — G.Ebrio.molha —; the shame of it left in the other, and the quick to anger hit back)
  function thrown(v, o, b, op) {
    const S = S_(); const d = op.data; const c = v.carry; if (!o || !c || c.op !== op.id || c.k === 'food' || !(c.n > EPS)) return false;
    const k = c.k; const r = D.use('v:' + v.id, k, c.n, { op: op.id, code: 'jogou', by: v.id, mine: true, part: true }); if (!r.ok) return false;
    const mo = d.mesa[o.id]; const In = G.Interiors; const pl = In && In.placeOf ? In.placeOf(o) : null;
    if (pl) { const L = chaoOf(d); if (L.length >= 12) L.splice(0, 2); const h = G.hash(Math.imul(o.id | 0, 131) + L.length * 7 + 9) * 6.283; const at = mo && mo.it ? { it: mo.it, q: mo.q, g: mo.g || 0 } : {};
      L.push(Object.assign({ k: 'poca', x: r2(pl.x + Math.cos(h) * 0.3), z: r2(pl.z + Math.sin(h) * 0.3), lv: pl.lv || 0, bebida: k, n: r2(0.6 + r.n / (T.DOSE[k] || r.n) * 0.6), t: r1(S.clock), de: 'jogou' }, at)); }
    G.Ebrio.molha(o, k); d.jogadas = (d.jogadas || 0) + 1;
    if (G.Lacos) { G.Lacos.ato(v, o, 'bebida'); G.Lacos.marca(o, 'humilhou', v.id, 35); }
    if (mo && ACTING[mo.st] && !brawls.has(o.id)) mo.ebR = ['molhado', v.id, r1(S.clock + T.MOLHA), G.Ebrio.revida(o, v) ? 1 : 0];
    { const w = G.Ebrio.fala(o, 'molhado', v, null, m0(mo)); if (w && !(G.Skip && G.Skip.on) && G.Talk) G.Talk.say(o, w, { dur: 2.4 }); }
    return true;
  }
  const m0 = mo => (mo && mo.ek) || 0;
  // (the act over: what it leaves between the two — the society's doors, G.Ebrio.fim —; the jealous one's shout ends in the fists)
  function ebDone(v, b, op, m) {
    const S = S_(); const d = op.data; const e = m.eb; delete m.eb; if (!e) return;
    const o = e[1] ? S.villagers.get(e[1]) : null; const there = !!(o && d.mesa[o.id]);
    const ouv = [];
    if (e[3] === 'segredo') for (const id of Object.keys(d.mesa)) { const q = d.mesa[id]; const w = S.villagers.get(+id); if (w && w !== v && !q.body && ((m.g && q.g === m.g) || +id === e[1])) ouv.push(w); }
    if (e[3] === 'ciume' && there && !brawls.has(o.id) && !brawls.has(v.id)) brawl(v, o, b, op);
    const r = G.Ebrio.fim(v, e[0], there ? o : null, e[3], e[4], ouv);
    if (r && (e[3] === 'segredo' || e[3] === 'corte')) tally(d, e[3] === 'segredo' ? 'segredo:' + e[4] : 'corte:' + r, 'bebida');
  }
  // (the drunk one's dance on the floor of the hall, with no music on: while the act lasts — G.Ebrio)
  const ebDanca = (v, m) => !!(m && m.eb && m.eb[0] === 'danca' && S_().clock < m.eb[2]);
  // one out of drink at the tables: the cup falls from the hand — spilt —, down on the table or the floor; nobody of the evening calls
  // one out of it; a friend of the table, sober and strong, takes one home before the keeper comes; woken, the night is over — home
  function caidoMesa(v, t, b, op, m, H) {
    const S = S_(); const d = op.data;
    if (!(v.ebrioD > 0)) { delete m.dz; delete m.arr; m.zz = 0; t.pri = 0.5; return leave(v, t, op, H); }
    if (!m.dz) {
      m.dz = ACTING[t.st] ? 'mesa' : 'chao'; const c = v.carry;
      if (c && c.op === op.id && c.n > EPS) { if (c.k === 'food') D.use('v:' + v.id, c.k, c.n, { op: op.id, code: 'sobra', by: v.id, mine: true }); else spill(op, b, v); }
      { const w = brawls.get(v.id); if (w) { brawls.delete(w.with); brawls.delete(v.id); } }
      // (out is asleep at the table for the rest of the room: no game, no word, no round — m.zz, the doze's mark)
      if (d.mus === v.id) d.mus = 0; d.fila = d.fila.filter(q => q !== v.id); delete m.eb; delete m.ebR; m.zz = r1(S.clock);
      if (t.st === 9 || t.st === 7 || t.st === 8 || t.st === 6) { t.use = m.use || t.use; t.near = null; } t.st = 5; m.st = 5;
      tally(d, 'desmaio', 'bebida');
    }
    t.pri = T.CAIDO; t.pose = undefined; v.moving = false;
    // (the keeper who came for one: still at it, or let go)
    if (m.arr) { const k = S.villagers.get(m.arr); const kt = k && k.task; if (!kt || kt.type !== 'atender' || kt.ex !== v.id || (kt.st !== 40 && kt.st !== 41)) delete m.arr; }
    v.act = m.arr && S.villagers.get(m.arr).task.st === 41 ? 'arrastado' : 'desmaio';
    if (!m.arr && S.clock >= (m.af || 0)) {
      m.af = r1(S.clock + 2); const f = friendFor(v, b, op);
      if (f) {
        const fm = d.mesa[f.id]; if (fm) { finishCup(f, op); delete d.mesa[f.id]; d.fila = d.fila.filter(q => q !== f.id); }
        delete d.mesa[v.id]; d.fila = d.fila.filter(q => q !== v.id); tally(d, 'arrastar', 'amigo');
        { const w = G.Ebrio.fala(f, 'levar', v, null, m0(fm)); if (w && !(G.Skip && G.Skip.on) && G.Talk) G.Talk.say(f, w, { dur: 2.6 }); }
        G.Ebrio.arrasta(f, v, b, 'casa'); return;
      }
    }
    // (the day ending with one still out and nobody to drag one: down at the door)
    if (!m.arr && d.fecha && S.clock > d.fecha + 3 * T.SAI && !ebKeeperOf(b)) { delete d.mesa[v.id]; d.fila = d.fila.filter(q => q !== v.id); G.Ebrio.aoChao(v); }
  }
  // (a friend at the tables who takes one home: one who likes one well — the house's own measure of a friend, T.FOND —, sober and strong,
  // of one's own town, with one's house to go to and the way there; the fondest first)
  function friendFor(v, b, op) {
    const S = S_(); const h = S.buildings.get(v.home); if (!G.Village.livable(h)) return null; const dr = G.Vg.door(h);
    let best = null, bs = T.FOND - 1;
    for (const id of Object.keys(op.data.mesa)) {
      const mo = op.data.mesa[id]; if (+id === v.id || mo.body || mo.corpo || mo.dz || !ACTING[mo.st]) continue; const f = S.villagers.get(+id);
      if (!f || f.set !== v.set || !G.Ebrio.forte(f) || brawls.has(f.id) || op.data.mus === f.id || (f.carry && f.carry.n > EPS && f.carry.op !== op.id) || segura(f)) continue; // (not from the body's game: D-962)
      const k = fond(f, v); if (k > bs && G.W.reaches(f, dr[0], dr[1])) { bs = k; best = f; }
    }
    return best;
  }
  // (who is out of drink in the house for the keeper to drag: at the tables, else the god's body on the floor)
  function caidoDe(b, op) {
    const S = S_(); const d = op.data;
    for (const id of Object.keys(d.mesa)) { const m = d.mesa[id]; if (!m.dz || m.arr || m.corpo || m.body) continue; const o = S.villagers.get(+id); if (o && o.ebrioD > 0 && o.inside === b.id && !G.Vg.leaving(o)) return o; }
    const me = bodyOf(); if (me && me.inside === b.id && me.ebrioD > 0 && !d.arrB) return me;
    return null;
  }
  const ebKeeperOf = b => { const k = keeperOf(b); return k && !A.isBody(k) && G.Ebrio && G.Ebrio.forte(k) && atHand(k) ? k : null; };
  // the keeper at the counter (st 1), his hands free: one out of drink to drag, before anything else
  function ebKeeper(v, t, b, op) {
    if (!G.Ebrio || A.isBody(v) || !G.Ebrio.forte(v) || (v.carry && v.carry.n > EPS)) return false;
    const d = op.data; const o = caidoDe(b, op); if (!o) return false;
    t.ex = o.id; t.corpo = null; t.cust = null; walkTo(v, t, b, o.id); t.st = 40;
    const mo = d.mesa[o.id]; if (mo) mo.arr = v.id; else d.arrB = v.id; tally(d, 'arrastar', 'desmaio');
    return true;
  }
  // (st 40 the walk to the one out, 41 the hold of the two — «arrastar» / «arrastado» —, and out by the door with them: G.Ebrio.arrasta)
  function ebDrag(v, t, b, op, H) {
    const S = S_(); const d = op.data; const o = S.villagers.get(t.ex); const mo = o ? d.mesa[o.id] : null; void H;
    if (!o || !(o.ebrioD > 0) || o.inside !== b.id) { if (mo) delete mo.arr; if (d.arrB === v.id) delete d.arrB; t.ex = 0; return corpoBack(v, t, b); }
    if (t.st === 40) { t.st = 41; v.actT = 0; return; }
    v.act = 'arrastar'; faceTo(v, o); if (v.actT < T.ARRASTA) return;
    { const w = G.Ebrio.fala(v, 'arrastar', o, null, d.q | 0); if (w && !(G.Skip && G.Skip.on) && G.Talk) G.Talk.say(v, w, { dur: 2.6 }); }
    if (mo) { delete d.mesa[o.id]; d.fila = d.fila.filter(q => q !== o.id); if (d.mus === o.id) d.mus = 0; }
    delete d.arrB; d.arrastados = (d.arrastados || 0) + 1; t.ex = 0;
    if (!G.Ebrio.arrasta(v, o, b, 'rua')) return corpoBack(v, t, b);
  }
  // (for the proofs only — the god's hand of a proof —: one at the tables does now what the drink would have one do, by the same path)
  T.ebrioProva = function (v, a, o) {
    if (!G.inSim || !v || !G.Ebrio) return false; const t = v.task; const op = t && t.type === 'tavern' ? A.get(t.op) : null; const b = op && live(op) ? S_().buildings.get(op.at) : null;
    const m = b ? op.data.mesa[v.id] : null; if (!m || !ACTING[t.st] || m.eb) return false;
    const fam = a === 'jogar-bebida' || a === 'insult' || a === 'threaten' || a === 'spit' || a === 'swear' || a === 'shout' || a === 'briga' ? 'agressivo' : a === 'weep' || a === 'tell' ? 'triste' : 'expansivo';
    const slot = (m.ek | 0) + 1; m.ek = slot; ebStart(v, t, b, op, m, { a, o: o ? o.id : 0, dur: G.Ebrio.DUR[a] || 3, fam, why: fam }, slot); return true;
  };

  // ------------------------------ the task machines, the keeper's job and the words of this file ------------------------------
  const oldRun = E.run;
  E.run = function (v, t, dt, H) {
    if (t.type === 'tavern') { runFregues(v, t, dt, H); return true; }
    if (t.type === 'atender') { runAtender(v, t, dt, H); return true; }
    if (t.type === 'abastecer') { runAbastecer(v, t, dt, H); return true; }
    return oldRun(v, t, dt, H);
  };
  // (the keeper's day is this file's alone: one owner for the tavern — the counter, the stock, the vat)
  const oldJob = E.jobTask;
  E.jobTask = function (v, H) {
    if (v.role === 'taverneiro') { const S = S_(); const b = v.job && S.buildings.get(v.job); const f = G.Fac.ofV(v); if (!b || !b.built || b.type !== 'taverna' || !f) return null; E.ensure(f); return T.task(v, b, f, H); }
    return oldJob(v, H);
  };
  E.tavernTask = (v, H) => T.visitTask(v, H);
  const oldText = E.taskText;
  E.taskText = function (v, t) {
    if (t.type === 'abastecer') return t.st < 1 ? `Indo ao armazém comprar ${t.k === 'food' ? 'comida' : Tv() && Tv().NAME[t.k] ? Tv().NAME[t.k][0] : E.name(t.k)} para a taverna` : `Comprando ${t.k === 'food' ? 'comida' : Tv() && Tv().NAME[t.k] ? Tv().NAME[t.k][0] : E.name(t.k)} para a taverna`;
    return oldText(v, t);
  };
  // the tavern's panel: open or shut, the day's book, the tables
  const oldHTML = E.buildingHTML;
  E.buildingHTML = function (b, plink, esc) {
    let h = oldHTML(b, plink, esc);
    if (b.type === 'taverna' && b.built) {
      const hr = T.horas(b); const op = T.dia(b); const hh = x => `${Math.floor(x * 24)}h`;
      if (op && live(op)) { const d = op.data; h += `<div class="doing">Aberta (das ${hh(hr.abre)} às ${hh(hr.fecha)}): ${d.servidos} servidos hoje${coin(b) ? `, ${esc(money(b, d.receita))} de receita` : ''}${Object.keys(d.mesa).length ? ` · ${Object.keys(d.mesa).length} à mesa agora` : ''}${d.faltas ? ` · faltou ${d.faltas}×` : ''}</div>`; }
      else { const why = TC() ? TC().shut(b) : ''; h += `<div class="doing">Fechada${why ? ' — ' + why : inHours(b) ? (T.menu(b).length ? '' : ' — não há o que servir') : ` — abre às ${hh(hr.abre)}`}.</div>`; }
      // (the world round it and its feast: D-668, D-818)
      if (TC()) { const c = TC().of(b); const L = [c.luto ? `de luto por ${esc(c.luto.quem)}` : '', c.tempestade ? 'cheia de quem foge da tempestade' : '', c.fome ? 'sem comida: o povo passa fome' : '', c.doenca >= TC().DOENCA ? 'pouca gente: há doença na cidade' : '', TC().trancada(b) ? 'a porta trancada' : '', TC().arrombada(b) ? 'a porta arrombada' : ''].filter(Boolean); if (L.length) h += `<div class="doing">${G.cap(L.join(' · '))}.</div>`; }
      { const fe = b.festa && b.festa.dia >= S_().day ? b.festa : null; if (fe) h += `<div class="doing">${fe.dia > S_().day ? 'Amanhã' : fe.fase === 9 ? 'Houve festa' : 'Hoje'}: festa — ${esc(fe.causa)}${fe.prato ? ` (${esc(fe.prato.nome)})` : ''}${fe.bardos.length ? `, ${fe.bardos.length} bardos` : ''}.</div>`; }
    }
    return h;
  };
  A.hooks.canon.push(['taverna', () => A.all().filter(op => op.def === 'taverna' && live(op)).map(op => [op.id, op.at, op.data.day, op.data.servidos, r2(op.data.receita), Object.keys(op.data.mesa).sort().join(','), op.data.fila.join(',')])]);

  // ------------------------------ the save ------------------------------
  // (the errands are not saved: the people at the tables of an open day are seated again, as they were — waiting, or with
  // what was served in their hands —; a day of a tavern is the world's, never ended by a save. L-190's rule. Only who was
  // at a table at the save: the tables keep for a second whoever left by another door, and the load sat them down again;
  // the save says who sat there by the errand each one had, and the one who had left is let go at the next look — L-435)
  (G.saveHooks = G.saveHooks || []).push({
    save(out) {
      const S = S_(); const L = [];
      for (const op of A.all()) if (op.def === 'taverna' && live(op)) for (const id in op.data.mesa || {}) { const v = S.villagers.get(+id); if (v && !op.data.mesa[id].body && atTable(v, op)) L.push(op.id + ':' + id); }
      out.taverna = L;
    },
    load(o) {
      const S = S_();
      // (a save of before has no list: everyone at the tables, as it always loaded)
      const keep = o && Array.isArray(o.taverna) ? new Set(o.taverna) : null; const took = new Set();
      for (const op of A.all()) {
        if (op.def !== 'taverna') continue;
        // (a day saved before its book said «gasto» has what the keeper paid as «custo» — the word went to what a house cost
        // its family, L-236 —: the old word is taken)
        const d = op.data; if (!(typeof d.gasto === 'number' && isFinite(d.gasto))) { d.gasto = typeof d.custo === 'number' && isFinite(d.custo) ? d.custo : 0; delete d.custo; }
        if (!live(op)) continue;
        d.mesa = d.mesa && typeof d.mesa === 'object' ? d.mesa : {}; d.fila = Array.isArray(d.fila) ? d.fila.filter(id => d.mesa[id]) : [];
        // (what lies on the tables — the ledger's 't:' holder — and the vessels left, as they were; a damaged one mended, never trusted.
        // The brawl is the world's chance of the moment, not saved: its blood and its expulsion with it — D-800, D-809)
        d.na = Array.isArray(d.na) ? d.na.filter(x => x && typeof x === 'object' && typeof x.k === 'string' && Number.isFinite(x.n) && x.n > EPS && Number.isFinite(x.id)) : [];
        d.sujo = Array.isArray(d.sujo) ? d.sujo.filter(x => x && typeof x === 'object' && typeof x.k === 'string' && x.it && Number.isFinite(x.x) && Number.isFinite(x.z)) : [];
        d.chao = Array.isArray(d.chao) ? d.chao.filter(x => x && typeof x === 'object' && (x.k === 'cacos' || x.k === 'poca') && Number.isFinite(x.x) && Number.isFinite(x.z)) : [];
        delete d.briga; delete d.expulsa;
        for (const id of Object.keys(d.mesa)) {
          const v = S.villagers.get(+id); const m = d.mesa[id];
          // (the god's body's entry kept as it was — the order to fetch again, what was served in the hands; the menu shut, called
          // again: whoever had it has no errand now — D-767. The step lets it go if the body is not there)
          if (v && m.corpo) { m.srv = 0; delete m.vem; if (!CV[m.cv]) m.cv = 'chama'; if (m.cv === 'carta') m.cv = 'chama'; if (m.cv === 'pedido' && !m.pedido) m.cv = 'chama'; if (m.cv === 'servido' && !holding(v, op)) { m.cv = 'entre'; m.st = 5; }
            // (the order on the table: its thing there still — D-800)
            if (m.cv === 'mesa' && !(m.na && d.na.some(x => x.id === m.na && x.kind === 'pedido'))) { m.cv = 'entre'; m.st = 5; delete m.na; delete m.guarda; }
            if (m.guarda && (!(Array.isArray(m.guarda) && m.guarda.length === 3) || !pending(m))) delete m.guarda;
            m.cs = r1(S.clock); continue; }
          if (!v || m.body || v.captive || v.jail) { delete d.mesa[id]; continue; }
          if (keep && !keep.has(op.id + ':' + id)) continue;
          // (as they were: with what was served in the hands, given it by the server's hand, between rounds — the musician back at
          // the seat —, or waiting, in the queue; on the seat they had, In.holdAt — D-762)
          const st = v.carry && v.carry.op === op.id ? 3 : m.st === 4 ? 4 : m.st === 5 || m.st === 6 || m.st === 9 ? 5 : 2; // (the dancer back at the seat)
          delete m.vem; m.st = st;
          G.Vg.setTask(v, { type: 'tavern', id: op.at, op: op.id, pri: 0.5, st, wt: 0, use: m.use || 'sentar', kind: 'tavern' });
          // (a seat two held in a save — a save of before L-1980 — given to the first only: the other is seated by the share-out, T-1922)
          const b = S.buildings.get(op.at); if (b && v.task && v.task.type === 'tavern') { G.Vg.putIn(v, b, 'save'); const sk = op.at + ':' + m.it + ':' + m.q; if (m.it && took.has(sk)) { m.it = 0; m.q = -1; } if (b && m.it && G.Interiors && G.Interiors.holdAt && !G.Interiors.holdAt(v, b, m.it, m.q, 1)) { m.it = 0; m.q = -1; } if (m.it) took.add(sk); if (st === 2 && !d.fila.includes(+id)) d.fila.push(+id); }
          else delete d.mesa[id];
        }
        d.fila = d.fila.filter(id => d.mesa[id] && d.mesa[id].st === 2); d.mus = 0;
      }
      // (the house's memory of its regulars and the grain of its beer, as they were — a damaged one let go: D-802, D-804)
      for (const b of S.buildings.values()) {
        if (b.type !== 'taverna') continue;
        if (b.freg !== undefined) b.freg = Array.isArray(b.freg) ? b.freg.filter(e => Array.isArray(e) && Number.isInteger(e[0]) && Number.isFinite(e[1]) && Number.isFinite(e[2]) && e[3] && typeof e[3] === 'object').slice(0, T.FREG) : undefined;
        if (b.freg) for (const e of b.freg) if (e.length > 4 && !(e[4] && typeof e[4] === 'object' && Number.isFinite(e[4].deve) && Number.isFinite(e[4].d) && Number.isInteger(e[4].k))) e.length = 4; // (the slate, D-825)
        if (b.malte !== undefined) { const M = b.malte && typeof b.malte === 'object' ? b.malte : {}; b.malte = {}; for (const k of Object.keys(M)) if (Number.isFinite(M[k]) && M[k] > EPS && (k === '?' || (OR() && OR().FOOD[k]))) b.malte[k] = M[k]; }
      }
      brawls.clear();
    },
  });
})(window.G);
