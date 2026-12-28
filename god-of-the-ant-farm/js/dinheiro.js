'use strict';
// ============================================================
//  Dinheiro: what each people's money is made of, and how it comes
//  to be (I-2 W; planos/moeda.md, D-1170 to D-1179). One value
//  underneath — the number «moedas» of the depot, the same in every
//  price —, each people's own money above it, born only of its stuff:
//    romano    the silver struck (denários), with the face of who rules; the
//              gold struck only for the great value, of what the goldsmith leaves
//    grego     the silver struck (dracmas), with the face
//    nordico   the silver cut in pieces and weighed: nobody strikes
//    classico  the silver weighed by the scribe — a siclo —, noted on a tablet
//    egipcio   the copper weighed in debens
//    asteca    the cacao of the grove counted, and the cotton mantle for the great value
//  The coletoria does it (economy.js runMint; the body's hands, act-servicos.js), by the one door here (Di.faz): what goes in leaves the
//  people's store in the ledger, what comes out enters the treasury in the ledger, by the cause of its manner («cunhagem», «pesagem»,
//  «contagem»). A people that knows the coin and never had the stuff has no money (E.coinage): it barters, as before it knew.
//
//  THE DOORS (all read only, but the two said to act)
//    G.Dinheiro.POVO[civ]        the table: { k, lote, por, modo, guarda, grande }
//    G.Dinheiro.do(x)            → that line, for a people, its number or a civilization
//    G.Dinheiro.quer(fid, k)     → is k the stuff of this people's money, and does it know the coin (the mine asks, and the raider at an
//                                enemy's store: economy.js, war.js)
//    G.Dinheiro.pode(f)          → { k, n, por, moedas, modo, of, grande } the batch that can be made now — or null
//    G.Dinheiro.reserva(f, k)    → how much of k the people keeps back from its merchants for its money
//    G.Dinheiro.feito(f)         → { material: coins born of it } since the people has money
//    G.Dinheiro.frase(f)         → its money, or why it has none, said in one line
//    G.Dinheiro.casa(f)          → where its money is made: the tax office, or the market, the storehouse, the forge
//    G.Dinheiro.chama(f)         ACTS: the day's weighing of a people without a tax office, or with nobody in it → who was called, or null
//    G.Dinheiro.faz(f, b, who)   ACTS: makes the batch (in the world's step) → { ok, n, k, gasto }
//    G.Dinheiro.espera(f)        → the stuff of the first money it still waits for (it knows the coin and has made none of its own), or null
//    G.Dinheiro.preco(x, k)      → what a unit of a good is worth to a people: its price by what that people prizes. Every price of the
//                                world asks here — the stall, the fair, the store's wholesale, what is given in exchange (guard 666)
//    G.Dinheiro.atacado(x, k)    → the store's price of a unit: what a merchant, a keeper or a cook pays the people for it
//    G.Dinheiro.apreco(x, k)     → the prizing alone (1: as anyone)
//
//  HOW A PROFESSION THAT COMES PLUGS IN
//    · another good that a people prizes (the jade, the amber, the lapis): its line in Di.APRECO — several are written already, for a
//      good that does not exist weighs nothing — and every merchant reads it;
//    · a money-changer reads Di.do(x).k and Di.preco to weigh one people's money against another's; the fee is his;
//    · the moneyer's own play (the die, the scales) calls Di.pode for the batch and Di.faz at the contact of the last stroke;
//    · a new money (a people that takes to striking gold): change its line here, its figure in js/moeda.js — nothing else knows.
//  The mark that a people has money (f.din) is written only in this file (guard 662).
// ============================================================
(function (G) {
  const D = G.Depot, E = G.Eco; if (!D || !E) return;
  const Di = G.Dinheiro = {}; const EPS = 1e-6;
  const has = (fid, k) => G.Civ.has(fid, k);
  const fz = o => { for (const k in o) if (o[k] && typeof o[k] === 'object') fz(o[k]); return Object.freeze(o); };

  // ============================== the table ==============================
  // k: the stuff; lote: how much of it a batch takes; por: the coins a unit gives — every one at the same measure, the unit's price and a
  // fifth more, as the gold was struck before (5 → 6): the prices stay where they were —; modo: how it becomes money; guarda: what the
  // batch leaves in the store for its other uses (the forge's copper, the lords' cup of cacao); grande: the money of the great value, only
  // once there is the common one, of what is over (sobra), never more than a coin in four
  Di.POVO = fz({
    romano: { k: 'prata', lote: 2, por: 3, modo: 'cunha', guarda: 0, grande: { k: 'ouro', lote: 1, por: 6, sobra: 9, nome: ['áureo de ouro', 'áureos de ouro'] } },
    grego: { k: 'prata', lote: 2, por: 3, modo: 'cunha', guarda: 0 },
    nordico: { k: 'prata', lote: 2, por: 3, modo: 'pesa', guarda: 0 },
    classico: { k: 'prata', lote: 2, por: 3, modo: 'pesa', guarda: 0 },
    egipcio: { k: 'cobre', lote: 6, por: 1, modo: 'pesa', guarda: 7 },
    asteca: { k: 'cacau', lote: 1, por: 5, modo: 'conta', guarda: 1, grande: { k: 'tecido', of: 'algodao', lote: 3, por: 2, sobra: 12, nome: ['manta de algodão', 'mantas de algodão'] } },
  });
  Di.CODIGO = fz({ cunha: 'cunhagem', pesa: 'pesagem', conta: 'contagem' }); // (the ledger's cause of each manner: no coin of a treasury is born by another)
  Di.POR_GENTE = 3; // (the treasury asks for money while it holds less than this for each of its people: the measure of before)
  const facOf = x => (typeof x === 'number' ? G.Fac.get(x) : x && x.stock ? x : null);
  const civOf = x => (typeof x === 'string' ? x : (facOf(x) || {}).civ);
  Di.do = x => Di.POVO[civOf(x)] || Di.POVO.classico;
  Di.quer = (fid, k) => { const f = G.Fac.get(fid); return !!f && Di.do(f).k === k && has(fid, 'moeda'); };
  Di.reserva = (f, k) => { const P = Di.do(f); return P.k === k && has(f.id, 'moeda') ? P.guarda + P.lote * 4 : 0; };
  Di.feito = f => Object.assign({}, (f && f.din && f.din.n) || {});
  // (it has made no coin of its own stuff yet, whatever it keeps — another people's coins, those of a world saved before —: its first
  // batch goes before the forge's share and whatever the treasury holds; the mine, the miners and the forge read it too, economy.js)
  const sem = (f, P) => !(f.din && f.din.n[P.k] > 0);
  Di.espera = f => { const P = f && f.alive !== false && has(f.id, 'moeda') ? Di.do(f) : null; return P && sem(f, P) ? P.k : null; };

  // ============================== what can be made now ==============================
  const livre = (f, k, of) => { const ref = 'f:' + f.id; const n = D.free(ref, k); return of && G.Origem ? Math.min(n, G.Origem.amount(ref, k, of)) : n; };
  const lote = (P, modo, grande) => ({ k: P.k, n: P.lote, por: P.por, moedas: P.lote * P.por, modo, of: P.of || null, grande: grande ? 1 : 0 });
  Di.pode = function (f) {
    if (!f || f.alive === false || !has(f.id, 'moeda')) return null; const P = Di.do(f), Q = P.grande, estreia = sem(f, P);
    if (!estreia && (f.stock.moedas || 0) >= G.Fac.pop(f.id) * Di.POR_GENTE) return null;
    if (Q && f.din) { const n = f.din.n; if ((n[Q.k] || 0) * 3 < (n[P.k] || 0) && livre(f, Q.k, Q.of) + EPS >= Q.sobra + Q.lote) return lote(Q, P.modo, 1); }
    // (the forge's share of the copper only where the forge can use it: the art of the bronze, and a tin to go with it)
    const guarda = estreia || (P.k === 'cobre' && !(has(f.id, 'bronze') && D.free('f:' + f.id, 'estanho') >= 1)) ? 0 : P.guarda;
    return livre(f, P.k, P.of) + EPS >= P.lote + guarda ? lote(P, P.modo, 0) : null;
  };
  // where it is made: the tax office; a people that has none yet weighs and counts at its market or its storehouse, and strikes at its forge or its
  // workshop — nobody needs a roof of its own to put silver on a scale. Pure
  Di.ONDE = fz({ cunha: ['coletoria', 'forja', 'workshop'], pesa: ['coletoria', 'mercado', 'storehouse'], conta: ['coletoria', 'mercado', 'storehouse'] });
  Di.casa = function (f) {
    const L = Di.ONDE[Di.do(f).modo]; let best = null, bs = 1e9; const cap = f.capital;
    for (const b of G.S.buildings.values()) { const i = b.built ? L.indexOf(b.type) : -1; if (i < 0 || G.Village.facOfSet(b.set) !== f.id) continue; const s = i * 4 + (b.set === cap ? 0 : 1); if (s < bs || (s === bs && b.id < best.id)) { bs = s; best = b; } }
    return best;
  };
  // the day's weighing of a people without a tax office (economy.js asks every ten seconds): once a day, in the morning's light, whoever
  // of the town has the head for sums — the scribe, the one of the stall, the smith at a mint, else the eldest free — makes a few batches.
  // The day of the last batch goes with the people (f.dinDia), as the rest: one frightened off on the way to it is not the day's weighing
  // lost — the next call finds another
  Di.QUEM = ['escriba', 'feirante', 'mercador', 'ferreiro'];
  const atende = v => !v.jail && !v.captive && !(G.S.avatar && G.S.avatar.id === v.id) && !(G.Naval && G.Naval.away(v));
  Di.chama = function (f) {
    const S = G.S; if (f.dinDia === S.day || S.time < 0.3 || S.time > 0.62) return null; const M = Di.pode(f); if (!M) return null; const b = Di.casa(f); if (!b) return null;
    // (its own collector does it — if he can: a town short of hands leaves the office empty, and one in jail, at sea or whose body the god
    // lives was a post filled by nobody: the silver lay there and nobody was told — L-2417)
    if (b.type === 'coletoria') for (const v of S.villagers.values()) if (v.job === b.id && v.role === 'cobrador' && atende(v)) return null;
    for (const v of S.villagers.values()) if (v.task && v.task.type === 'mint' && G.Fac.idOfV(v) === f.id) return null;
    let who = null, bs = 1e9; for (const v of S.villagers.values()) { if (v.set !== b.set || v.age < 16 || v.sleeping || (v.task && v.task.pri >= 2) || !G.Vg.canSend(v)) continue; const i = Di.QUEM.indexOf(v.role); const s = (i < 0 ? 9 : i) * 200 - v.age; if (s < bs) { bs = s; who = v; } }
    if (!who) return null; G.Vg.setTask(who, { type: 'mint', id: b.id, pri: 1.5, modo: M.modo, mais: 4 }); return who;
  };
  // (the proofs only: a people that has its money already, as after its first batch — the guard cobra, rule 663)
  Di.prova = f => { f.din = f.din || { d: G.S.day, de: 'prova', n: {} }; return f.din; };
  // the batch, done: the stuff out of the store, the coins into the treasury, both in the ledger. Only in the step of the world
  Di.faz = function (f, b, who) {
    const M = Di.pode(f); if (!M) return { ok: false, why: Di.falta(f) };
    const ref = 'f:' + f.id, code = Di.CODIGO[M.modo]; const c = { code, by: who || 0 }; if (M.of) c.of = M.of;
    if (!D.use(ref, M.k, M.n, c).ok) return { ok: false, why: 'Não deu.' };
    D.make(ref, 'moedas', M.moedas, { code, by: who || 0 });
    E.used(f, M.k, M.n); E.made(f, 'moedas', M.moedas);
    const nova = !M.grande && sem(f, Di.do(f)); nasce(f, code); f.dinDia = G.S.day; f.din.n[M.k] = (f.din.n[M.k] || 0) + M.moedas;
    if (nova) { const s = b && G.S.settlements.get(b.set); G.Village.log(primeira(f, s ? s.name : ''), 'trade', b ? b.x : undefined, b ? b.y : undefined); }
    return { ok: true, n: M.moedas, k: M.k, gasto: M.n, modo: M.modo, grande: M.grande };
  };

  // ============================== a people comes to have money ==============================
  // f.din = { d: the day, de: how ('cunhagem', 'pesagem', 'contagem', the ledger's cause of what came from abroad, 'heranca', 'antes'), n: { stuff: coins } }
  function nasce(f, de) { if (!f.din) f.din = { d: G.S.day, de, n: {} }; return f.din; }
  // (money of its own stuff won from another people — a tribute, a siege bought off — is money in its hands: the Norse of the plan have
  // silver «by the mine, the trade and the sack». Of another's stuff, it is only a pile nobody counts by, till its own comes)
  D.onMove.push(function (e) {
    if (e[5] !== 'moedas' || e[4][1] !== ':' || e[4][0] !== 'f' || e[3][0] !== 'f') return;
    const f = G.Fac.get(+e[4].slice(2)); if (!f || f.din || !has(f.id, 'moeda')) return;
    const o = G.Fac.get(+e[3].slice(2)); if (o && o !== f && o.din && Di.do(o).k === Di.do(f).k) nasce(f, e[8] || 'de fora');
  });
  // (a people that breaks off takes the use of the money of the one it was, with the pots of its houses)
  const create0 = G.Fac.create;
  G.Fac.create = function (o) { const f = create0.apply(this, arguments); const p = o && o.parent ? G.Fac.get(o.parent) : null; if (f && p && p.din) { nasce(f, 'heranca'); } return f; };

  // ============================== said ==============================
  const NOME = { prata: 'prata', cobre: 'cobre', cacau: 'cacau', ouro: 'ouro', tecido: 'algodão' };
  const oNome = f => { const M = G.Moeda ? G.Moeda.de(f) : { plural: 'moedas' }; return M.plural; };
  const rei = f => { const r = G.Politics && G.Politics.ruler(f); return r ? r.name : ''; };
  function primeira(f, onde) {
    const em = onde ? ' em ' + onde : '', r = rei(f);
    return ({
      romano: `${f.name} bateu os seus primeiros denários de prata${em}${r ? `, com o rosto de ${r}` : ''}.`,
      grego: `${f.name} bateu as suas primeiras dracmas de prata${em}${r ? `, com o rosto de ${r}` : ''}.`,
      nordico: `${f.name} cortou e pesou a sua primeira prata${em}: agora se paga em pedaços, na balança.`,
      classico: `Os escribas de ${f.name} pesaram os primeiros siclos de prata${em} e anotaram o peso no barro.`,
      egipcio: `${f.name} pesou o seu primeiro cobre${em}: daqui em diante tudo vale tantos debens.`,
      asteca: `${f.name} contou os seus primeiros grãos de cacau como dinheiro${em}.`,
    })[f.civ] || `${f.name} fez o seu primeiro dinheiro${em}.`;
  }
  Di.fazendo = function (f, t) {
    if (!f) return 'Cuidando do dinheiro do povo'; const b = t && G.S.buildings.get(t.id); if (!t || !t.st) return `Indo cuidar do dinheiro do povo${b ? ` (${G.Village.buildName(b)})` : ''}`;
    return ({ romano: 'Cunhando denários', grego: 'Cunhando dracmas', nordico: 'Cortando e pesando a prata', classico: 'Pesando a prata e anotando na tabuinha', egipcio: 'Pesando o cobre na balança', asteca: 'Contando os grãos de cacau' })[f.civ] || 'Pesando a prata';
  };
  Di.falta = function (f) {
    if (!f) return 'Ninguém aqui faz dinheiro.'; const P = Di.do(f); const m = NOME[P.k];
    if (!has(f.id, 'moeda')) return 'O povo não conhece a moeda.';
    if (!sem(f, P) && (f.stock.moedas || 0) >= G.Fac.pop(f.id) * Di.POR_GENTE) return 'O tesouro já tem o que precisa.';
    const n = livre(f, P.k, P.of); return n >= P.lote ? `O pouco ${m === 'prata' ? 'de prata' : 'de ' + m} do armazém tem outro uso.` : `Não há ${m} no armazém.`;
  };
  Di.frase = function (f) {
    if (!f || !has(f.id, 'moeda')) return 'Sem moeda.'; const P = Di.do(f), m = NOME[P.k];
    // (with the stuff there and no house to make it in, it says so: L-2415g)
    const teto = !E.coinage(f.id) && Di.pode(f) && !Di.casa(f) ? { cunha: 'oficina nem forja onde se bata', pesa: 'armazém nem mercado onde se pese', conta: 'armazém nem mercado onde se conte' }[P.modo] : '';
    if (!E.coinage(f.id) && f.stock.moedas >= 1) return `Tem no tesouro moedas de outros povos, mas ainda não a sua, ${teto ? 'porque não há ' + teto : 'por falta de ' + m}: entre os seus, troca coisa por coisa.`;
    if (teto) return `Sabe o que é uma moeda e já tem ${m}, mas não há ${teto}: troca coisa por coisa.`;
    if (!E.coinage(f.id)) return `Sabe o que é uma moeda, mas ainda não teve ${m}: troca coisa por coisa.`;
    const como = { romano: 'de prata, com o rosto de quem governa', grego: 'de prata, com o rosto de quem governa', nordico: 'prata cortada, paga na balança', classico: 'prata pesada pelo escriba e anotada no barro', egipcio: 'cobre pesado na balança', asteca: 'cacau contado grão a grão' }[f.civ] || 'prata pesada';
    const g = P.grande && f.din.n[P.grande.k] ? ` Para o valor grande, ${P.grande.nome[1]}.` : '';
    return `O dinheiro: ${oNome(f)} — ${como}.${g}`;
  };
  // what the hands offer to do at the coletoria, and what they say when it is done (act-servicos.js)
  Di.verbo = f => { const M = Di.pode(f), P = Di.do(f), v = { cunha: 'Cunhar', pesa: 'Pesar', conta: 'Contar' }[P.modo]; const q = M || lote(P, P.modo, 0); return `${v} o dinheiro do povo (${q.n} de ${NOME[q.k]} ${q.n > 1 ? 'dão' : 'dá'} ${G.Moeda ? G.Moeda.quanto(q.moedas, f) : q.moedas})`; };
  Di.conta = (f, r) => { const q = G.Moeda ? G.Moeda.quanto(r.n, f) : r.n; return r.grande ? (r.k === 'ouro' ? 'Você funde o ouro e bate um áureo com o rosto de quem governa.' : 'Você dobra as mantas de algodão, conta-as e as guarda no tesouro: cada uma vale um punhado de grãos.')
    : r.modo === 'cunha' ? `Você funde a prata, põe o disco entre os cunhos e bate: ${q} com o rosto de quem governa.` : r.modo === 'conta' ? `Você separa os grãos bons dos murchos e conta: ${q} no tesouro.` : f.civ === 'classico' ? `Você põe a prata na balança contra as pedras do templo e anota no barro: ${q}.` : f.civ === 'egipcio' ? `Você equilibra o cobre contra o peso de pedra: ${q} no tesouro.` : `Você corta a prata e a põe na balança: ${q} no tesouro.`; };

  // ============================== what each people prizes ==============================
  // (over the one price of a good, E.PRICE: the gold and the silver are asked for first everywhere; the peoples part in the measure. The
  // feathers of the quetzal and the jade above the gold for the Aztec; the silver rarer than the gold for the Egyptian, whose land has the
  // one and not the other; the Norse, who measure all in silver, love the amber; the lapis for the first cities. A line of a good that the
  // world has not yet — jade, turquesa, ambar, lapis — waits for it: it weighs nothing till then)
  Di.APRECO = fz({
    romano: { ouro: 1.15, prata: 1.1, perolas: 1.2, seda: 1.2, marfim: 1.1, ambar: 1.15 },
    grego: { ouro: 1.1, prata: 1.15, marfim: 1.2, perolas: 1.05, ambar: 1.1 },
    egipcio: { prata: 2.4, ouro: 1.05, incenso: 1.25, marfim: 1.1, lapis: 1.5, turquesa: 1.3 },
    nordico: { prata: 1.3, ouro: 1.05, ambar: 1.5, peles: 0.9, seda: 1.15 },
    asteca: { jade: 2.2, turquesa: 1.6, plumas: 2, ouro: 0.85, prata: 0.8, cacau: 1.1, pele_rara: 1.1 },
    classico: { prata: 1.2, ouro: 1.1, lapis: 1.6, incenso: 1.1, marfim: 1.1 },
  });
  Di.apreco = (x, k) => (Di.APRECO[civOf(x)] || Di.APRECO.classico)[k] || 1;
  Di.preco = (x, k) => (E.PRICE[k] || 0.3) * Di.apreco(x, k);
  Di.ATACADO = 0.6;
  Di.atacado = (x, k) => Di.preco(x, k) * Di.ATACADO;

  // ============================== the save ==============================
  // (f.din goes with the people, whole. A save from before knew the coin by the art alone: a people of it with coins anywhere keeps its
  // money — the coins are there, whatever they were struck of)
  (G.saveHooks = G.saveHooks || []).push({
    save(out) { out.dinV = 1; },
    load(o) {
      if (o.dinV >= 1) return; const S = G.S; const casa = new Set();
      for (const b of S.buildings.values()) if (b.coin > 0) casa.add(G.Village.facOfSet(b.set));
      for (const f of S.factions.values()) if (!f.din && has(f.id, 'moeda') && ((f.stock.moedas || 0) > 0 || casa.has(f.id))) nasce(f, 'antes');
    },
  });
})(window.G);
