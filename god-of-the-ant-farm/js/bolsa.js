'use strict';
// ============================================================
//  Bolsa: the money of the lived body — how much there is, and
//  what came in and went out. The one door every screen of the
//  body asks about coins: the coins in sight, the bag, the diary,
//  the stake and the end of a game. It reads the depot (the
//  number is always the ledger's own, never one kept apart) and
//  keeps the memory of the movements.
//
//  WHAT A SCREEN ASKS (v the body; what it may know is asked of
//  G.Possess.knows: one's own house's pot, one's own purse):
//    G.Bolsa.de(v)       → { n, ref, casa, bolso, mao, troca, M } or null
//                          n: the coins that pay (the family's pot, or the purse of who has no house); bolso: what is in the
//                          purse of who has a house (the day puts it in the pot); mao: { n, meu } a bag of coins in the hands;
//                          troca: the people knows no coin; M: the money, by G.Moeda
//    G.Bolsa.n(v)        → the same n alone, unrounded: what a screen that watches it asks at every frame (null: not to be known)
//    G.Bolsa.cabe(v, x)  → '' or why x coins cannot be paid («Falta: você tem 0,1 dracma.»)
//    G.Bolsa.linhas(v,m) → the last movements, newest first: [{ dn, s, txt, quem, day, h, k, solto }]
//    G.Bolsa.dia(v) / noite(v) → { d, g, p, n } what came in, what went out and the balance, today and in the last night
//
//  THE MEMORY (S.bolsa) is the world's, and goes in the save: the ledger of a city runs through its four thousand lines in
//  minutes and a save keeps the last four hundred, and who was across the table, or what was in the cup, is only there to be
//  seen at the instant of the payment. It is written by the listener below and by nothing else, inside the step where the
//  coins moved, only while a body is lived and only for its own coins: a world with no body has no S.bolsa, and nothing of the
//  world reads it (guard 652) — the world is the same with it and without it.
//
//  HOW A NEW TRADE TELLS ITS MONEY (a wage, a fee, a gift, a sale of a profession to come): move the coins by the ledger with
//  a code of their own — G.Depot.move(from, to, 'moedas', n, { code: 'consulta', by: v.id }) — and say it in words here, or
//  from the trade's own file:
//    G.Bolsa.causa('consulta', q => q.ganho ? `a consulta de ${q.quem}` : `a consulta com ${q.quem}`)
//  q: { ganho, quem, de, a, por, com, contra (the other one, as the body calls them, with the preposition; '' when nobody),
//  onde («na taverna (Bairro do Porto)»), coisa (what was bought or sold), casa («da casa de Snorri»), eu (by the body's own
//  hand or for it), e (the line) }. The number in sight, the sound, the diary and the balance follow by themselves. A code with
//  no words is a failure of the guard (653).
// ============================================================
(function (G) {
  const Bo = G.Bolsa = {};
  const D = () => G.Depot, E = () => G.Eco, Po = () => G.Possess;
  const EPS = 1e-6, r2 = x => Math.round(x * 100) / 100, r4 = x => Math.round(x * 1e4) / 1e4;
  Bo.MAX = 60; Bo.CORPOS = 4; Bo.NOITE = [0.73, 0.02]; // (lines kept of a body; the bodies remembered; the night, as G.isNight has it)

  // ============================== the memory ==============================
  // S.bolsa = [ { id, t0, ref, n, L, D, N } ] — the last one is the body lived now. ref, n: whose coins and how many, as the last
  // movement left them; t0: the life it is of (S.avatar.t0); D, N: { d, g, p } what came in and went out today and in the last
  // night (the day it began). A line: { d, h, n (+ or −), s (left after), c (the ledger's code), k (how many in one), w and nm (the
  // other person, and the name they had for the body), b (the building), g and q (the good), f (who of the house, when it was
  // not the body), o (the game or the operation), p (a people), z (a prize of a tournament) }
  let ult = null; G.worldHooks.push(() => { ult = null; }); // (the ledger's line just before: the good's half of a purchase)
  const pess = id => (id ? G.S.villagers.get(id) || null : null);
  const pred = id => (id ? G.S.buildings.get(id) || null : null);
  function livro(v, a) {
    const S = G.S, L = S.bolsa || (S.bolsa = []); let r = L.find(x => x.id === v.id);
    if (r) { if (L[L.length - 1] !== r) { L.splice(L.indexOf(r), 1); L.push(r); } return r; }
    r = { id: v.id, t0: a.t0, ref: '', n: 0, L: [], D: null, N: null }; L.push(r); if (L.length > Bo.CORPOS) L.splice(0, L.length - Bo.CORPOS); return r;
  }
  const noiteDe = (d, h) => (h > Bo.NOITE[0] ? d : h < Bo.NOITE[1] ? d - 1 : null); // (the day a night began; null by day)
  // (who is across: from the other side of the movement, asked now — the game's table is cleared a moment later)
  const adulto = b => { let m = null; for (const o of G.S.villagers.values()) if (o.home === b.id && o.age >= 16 && (!m || o.age > m.age || (o.age === m.age && o.id < m.id))) m = o; return m; };
  function outro(v, ref, e, x) {
    const other = e[3] === ref ? e[4] : e[3], by = pess(e[9]); const [kind, id] = D().parse(other);
    if (kind === 'p' || kind === 'v') { if (id !== v.id) x.w = id; }
    else if (kind === 'f') x.p = id;
    else if (kind === 'h') { const b = pred(id); if (b) { const m = by && by.home === id ? by : b.dono && pess(b.dono) && pess(b.dono).home === id ? pess(b.dono) : adulto(b); if (m) x.w = m.id; } }
    else if (kind === 'u' && G.Cartas) { const j = G.Cartas.jogo(id); x.o = id; if (j) { x.b = j.b; const o = j.quem.find(q => q !== v.id && (pess(q) || {}).home !== v.home) || j.quem.find(q => q !== v.id); if (o) x.w = o; } else x.z = 1; }
    else if (kind === 'j' && G.Act) { const op = G.Act.get(id); x.o = id; if (op) { x.b = op.at; if (op.def !== 'jogo-dados') x.z = 1; else { const L = op.data.quem.filter(q => q !== v.id); if (L.length === 1) x.w = L[0]; } } }
  }
  function ouve(e) {
    const S = G.S, a = S.avatar; const antes = ult; ult = e; if (!a || e[5] !== 'moedas' || e[3] === e[4]) return;
    const v = pess(a.id); if (!v) return; const ref = E().coinRef(v); const mine = e[4] === ref ? 1 : e[3] === ref ? -1 : 0;
    if (!mine) { const r = S.bolsa && S.bolsa.find(x => x.id === v.id); if (r && r.t0 === a.t0 && (e[3] === r.ref || e[4] === r.ref)) r.n = r4(D().get(r.ref, 'moedas')); return; } // (the pot of the house just left: its count kept, nothing told)
    const r = livro(v, a), dn = mine * e[6], now = r4(D().get(ref, 'moedas')), was = r4(now - dn);
    // (a pot that is not the one of before — another house, the street — is no gain and no loss: said apart. The same pot with
    // another sum means time passed with nobody living this body)
    if (r.ref && r.ref !== ref) nova(r, { d: S.day, h: r4(S.time), n: r4(was - r.n), s: was, c: ref[0] === 'h' ? '@casa' : '@rua', k: 1 });
    else if (r.ref && r.t0 !== a.t0 && Math.abs(was - r.n) > 0.005) nova(r, { d: S.day, h: r4(S.time), n: r4(was - r.n), s: was, c: '@fora', k: 1 });
    else if (r.ref && Math.abs(was - r.n) > 0.01) Bo.furos = (Bo.furos || 0) + 1; // (coins changed by no movement of the ledger: the checker counts it)
    r.ref = ref; r.t0 = a.t0; r.n = now;
    const x = { d: S.day, h: r4(S.time), n: r4(dn), s: now, c: e[8] || 'gasto', k: 1 };
    outro(v, ref, e, x);
    if (antes && antes[0] === e[0] - 1 && antes[8] === e[8] && antes[5] !== 'moedas') { x.g = antes[5]; x.q = r2(antes[6]); }
    const op = e[7] && G.Act ? G.Act.get(e[7]) : null; if (op && !x.b && op.at) x.b = op.at;
    if (!x.b) { const by = pess(e[9]); if (by && by.inside && pred(by.inside) && by.inside !== v.home) x.b = by.inside; }
    // (whose doing, in a house of many: who drank — the cup went into their hands —, else who the ledger names)
    { const cup = e[8] === 'taverna' && x.g && antes[4][0] === 'v' ? +antes[4].slice(2) : e[9]; const m = pess(cup); if (m && m.id !== v.id && m.home && m.home === v.home) x.f = m.id; if (x.w && x.f === x.w) delete x.w; }
    const o = pess(x.w); if (o) x.nm = Po().knows.call(v, o);
    const q = r.L[r.L.length - 1];
    if (q && q.c === x.c && q.d === x.d && q.w === x.w && q.b === x.b && q.f === x.f && q.o === x.o && q.g === x.g && q.p === x.p && q.n > 0 === x.n > 0) { q.n = r4(q.n + x.n); q.s = x.s; q.h = x.h; q.k++; if (x.q) q.q = r2((q.q || 0) + x.q); }
    else nova(r, x);
    const soma = (K, d) => { const t = r[K] && r[K].d === d ? r[K] : (r[K] = { d, g: 0, p: 0 }); if (dn > 0) t.g = r4(t.g + dn); else t.p = r4(t.p - dn); };
    soma('D', S.day); const ni = noiteDe(S.day, S.time); if (ni !== null) soma('N', ni);
  }
  function nova(r, x) { r.L.push(x); if (r.L.length > Bo.MAX) r.L.splice(0, r.L.length - Bo.MAX); }
  D().onMove.push(ouve);

  // ------------------------------ the save ------------------------------
  const fin = Number.isFinite; const conta = t => (t && fin(t.d) && fin(t.g) && fin(t.p) ? { d: t.d, g: t.g, p: t.p } : null);
  function linha(x) {
    if (!x || typeof x.c !== 'string' || ![x.d, x.h, x.n, x.s].every(fin)) return null; const o = { d: x.d, h: x.h, n: x.n, s: x.s, c: x.c, k: fin(x.k) ? x.k : 1 };
    for (const k of ['w', 'b', 'q', 'f', 'o', 'p', 'z']) if (fin(x[k])) o[k] = x[k]; for (const k of ['nm', 'g']) if (typeof x[k] === 'string') o[k] = x[k]; return o;
  }
  G.saveHooks.push({
    save(out) { if (Array.isArray(G.S.bolsa) && G.S.bolsa.length) out.bolsa = G.S.bolsa; },
    load(o) {
      const S = G.S; delete S.bolsa; ult = null; if (!Array.isArray(o.bolsa)) return;
      const L = o.bolsa.filter(r => r && fin(r.id) && typeof r.ref === 'string' && fin(r.n) && Array.isArray(r.L)).slice(-Bo.CORPOS).map(r => ({ id: r.id, t0: fin(r.t0) ? r.t0 : -1, ref: r.ref, n: r.n, L: r.L.map(linha).filter(Boolean).slice(-Bo.MAX), D: conta(r.D), N: conta(r.N) }));
      if (L.length) S.bolsa = L;
    },
  });

  // ============================== the reading ==============================
  const doCorpo = v => (v && G.S.bolsa && G.S.bolsa.find(r => r.id === v.id)) || null;
  Bo.de = function (v) {
    if (!v || !G.S || !v.id) return null; const ref = E().coinRef(v), casa = ref[0] === 'h'; const b = casa ? pred(+ref.slice(2)) : null;
    if (casa && !Po().knows.house(v, b)) return null;
    const M = G.Moeda.de(v), c = v.carry && v.carry.k === 'moedas' && v.carry.n > EPS ? v.carry : null;
    return { ref, casa, n: r2(D().get(ref, 'moedas')), bolso: casa ? r2(D().get('p:' + v.id, 'moedas')) : 0, mao: c ? { n: r2(c.n), meu: !c.to || c.to === ref } : null, troca: M.troca, M };
  };
  Bo.onde = v => E().coinRef(v); // (whose coins they are: 'h:' the house, 'p:' the purse)
  Bo.n = function (v) { if (!v || !G.S || !v.id) return null; const ref = E().coinRef(v); return ref[0] === 'h' && !Po().knows.house(v, pred(+ref.slice(2))) ? null : D().get(ref, 'moedas'); };
  Bo.cabe = function (v, x) { const q = Bo.de(v); if (!q) return ''; if (D().get(q.ref, 'moedas') + EPS >= x) return ''; return `Falta: você tem ${G.Moeda.quanto(q.n, v)}.`; };
  const saldo = t => ({ d: t.d, g: r2(t.g), p: r2(t.p), n: r2(t.g - t.p) });
  Bo.dia = function (v) { const r = doCorpo(v), d = G.S.day; return saldo(r && r.D && r.D.d === d ? r.D : { d, g: 0, p: 0 }); };
  // (the last night: the one that runs, or the one of before)
  Bo.noite = function (v) { const r = doCorpo(v); const at = noiteDe(G.S.day, G.S.time), d = at === null ? G.S.day - 1 : at; const t = saldo(r && r.N && r.N.d === d ? r.N : { d, g: 0, p: 0 }); t.agora = at !== null; return t; };

  // ------------------------------ in words ------------------------------
  const CAUSA = {}; Bo.causa = function (code, f) { CAUSA[code] = f; return Bo; }; Bo.temCausa = code => !!CAUSA[code]; Bo.causas = () => Object.keys(CAUSA);
  // («de o ferreiro» is «do ferreiro»; a name takes the bare one)
  const com = (p, w) => { if (!w) return ''; const m = /^([oa])s? /.exec(w); if (!m) return p + ' ' + w; const J = { de: 'd', a: '', por: 'pel' }; return p === 'a' && m[1] === 'a' ? 'à' + w.slice(1) : p === 'a' ? 'a' + w : J[p] !== undefined ? J[p] + w : p + ' ' + w; };
  function lugar(v, b) {
    if (!b) return ''; const nm = G.Village.buildName(b).toLowerCase(); const fem = /^(taverna|banca|feira|praça|casa|forja|doca|biblioteca|hospedaria|taberna|oficina|olaria|salga|arena|termas|torre|muralha|mina|fazenda|horta|padaria|tecelagem|fornalha|cervejaria)/.test(nm), pl = /^(termas|banhos)/.test(nm);
    const q = G.Urban && G.Urban.at ? G.Urban.at(b.x + b.w / 2, b.y + b.h / 2) : null; const bairro = q && !q.whole && Po().knows.district(v, q) ? q.name : ''; const set = G.S.settlements.get(b.set); const fora = set && set.id !== v.set && Po().knows.town(v, set) ? set.name : '';
    return `${pl ? (fem ? 'nas' : 'nos') : fem ? 'na' : 'no'} ${nm}${bairro || fora ? ` (${[bairro, fora].filter(Boolean).join(', ')})` : ''}`;
  }
  const bebida = (k, n) => { const T = G.Taverna, nm = T && T.nome && k !== 'food' ? T.nome(k) : ''; return k === 'food' ? 'a comida' : nm && n < 2 ? nm : E().name(k); };
  const mais = (a, b) => (b ? a + ' ' + b : a);
  Object.assign(CAUSA, {
    // (the table)
    taverna: q => (q.ganho ? mais(`a venda de ${bebida(q.e.g, q.e.k).replace(/^a comida$/, 'comida')}`, q.onde) : mais(bebida(q.e.g, q.e.k), q.onde)),
    rodada: q => (q.ganho ? `a rodada que ${q.quem || 'alguém'} lhe pagou` : `a rodada que você pagou ${q.a}`), gorjeta: q => (q.ganho ? 'a gorjeta de quem gostou' : `a gorjeta ${q.a || 'ao músico'}`), musica: q => (q.ganho ? 'a música pedida' : 'a música que você pediu'), fiado: q => (q.ganho ? `o fiado ${q.de} pago` : 'o fiado na taverna, pago'),
    aposta: q => (q.e.o ? mais('a aposta nas Tabuletas,', q.contra) : q.ganho ? `os ossinhos ganhos ${q.de}` : mais('os ossinhos perdidos', q.contra)), pote: q => (q.e.z ? 'o prêmio do torneio de Tabuletas' : mais('o pote das Tabuletas,', q.contra)), 'pote-volta': q => (q.e.z ? 'a inscrição do torneio, de volta' : 'a sua aposta nas Tabuletas, de volta'), torneio: q => (q.ganho ? 'o torneio de Tabuletas da festa' : 'a inscrição no torneio de Tabuletas'),
    'dados-aposta': q => mais('a aposta no copo de dados,', q.contra), 'dados-premio': q => mais('o pote do copo de dados,', q.contra), 'dados-volta': () => 'a sua aposta do copo de dados de volta', 'torneio-premio': () => 'o prêmio do torneio de dados que a casa deu', 'torneio-campeao': () => 'o torneio de dados da festa', 'aposta-braco': q => (q.ganho ? mais('a queda de braço ganha', q.de) : mais('a queda de braço perdida', q.quem && `para ${q.quem}`)),
    'aluguel-jogo': q => (q.ganho ? 'o aluguel dos jogos da taverna' : mais('o aluguel do jogo', q.onde)), 'venda-jogo': q => (q.ganho ? 'um jogo vendido' : `${q.coisa || 'um jogo'} comprado ao taverneiro`), 'soldo-taverna': q => (q.ganho ? 'o dia de trabalho na taverna' : 'o soldo de quem trabalha na taverna'), 'compra-taverna': q => (q.ganho ? `${q.coisa} para a taverna, vendida` : `${q.coisa || 'as compras'} para a taverna`), frete: q => (q.ganho ? 'o frete da carga da taverna' : 'o frete de quem trouxe a carga'), 'porta-madeira': () => 'a madeira para consertar a porta',
    // (the work, the market)
    salario: () => 'o salário', soldo: () => 'o soldo da viagem', paga: () => 'a paga do trabalho no cais', venda: q => (q.ganho ? `${q.coisa || 'a mercadoria'} na sua banca` : mais(q.coisa || 'uma compra', q.quem ? `da banca ${q.de}` : 'na banca')), compra: q => (q.ganho ? mais('a venda de', q.coisa || 'mercadoria') : mais(q.coisa || 'uma compra', q.casa || 'do armazém do povo')), atacado: q => (q.ganho ? mais(q.coisa || 'a mercadoria', 'vendida ao armazém') : mais(q.coisa || 'a mercadoria', 'do armazém do povo, para vender')), comissao: () => 'a parte da caravana', cunhagem: () => 'a cunhagem', gasto: () => 'uma despesa', termas: () => 'a entrada dos banhos', 'termas-volta': () => 'a entrada dos banhos de volta', teatro: () => 'a entrada do teatro', 'teatro-volta': () => 'a entrada do teatro de volta',
    // (the state, the house, the land)
    imposto: q => (q.ganho ? 'o imposto recolhido' : 'o imposto'), multa: () => 'a multa da guarda', comum: q => (q.ganho ? 'a parte de cada casa, da bolsa comum' : 'o que passava da parte de cada casa, à bolsa comum'), estatizou: () => 'o que o governo tomou das casas ricas', 'renda-da-terra': () => 'a renda da terra', aluguel: q => (q.ganho ? mais('o aluguel', q.casa) : mais('o aluguel da casa,', q.a)), 'venda-casa': () => 'a casa vendida ao povo', 'compra-casa': q => (q.ganho ? 'a venda da casa' : 'a compra da casa'), 'obra-casa': q => (q.ganho ? 'a obra da casa' : 'a obra da casa nova'), 'obra-devolvida': () => 'a obra da casa que não se ergueu, de volta', 'obra-da-cidade': q => (q.ganho ? 'o que veio da casa que a cidade derrubou' : 'a casa que a cidade derrubou: o dinheiro foi com a família'), 'mudança': q => (q.ganho ? 'o que veio na mudança' : 'o que foi com quem se mudou'), bolso: q => (q.ganho ? `o que ${q.eu ? 'você' : q.membro || 'alguém da casa'} trazia no bolso, ao pote` : 'o bolso, ao pote da casa'),
    // (the people)
    emprestimo: q => (q.ganho ? mais('um empréstimo', q.de) : mais('um empréstimo', q.a)), divida: q => (q.ganho ? mais('uma dívida paga', q.por) : mais('uma dívida paga', q.a)), ajuda: q => (q.ganho ? mais('a ajuda', q.de) : mais('uma ajuda', q.a)), herdado: q => (q.ganho ? mais('o que ficou', q.de || 'de quem morreu') : 'o que ficou de quem morreu'), roubo: q => (!q.ganho ? 'um ladrão levou' : q.eu ? 'o que você roubou' : 'moedas trazidas para casa, sem dizer de onde'), devolvido: q => (q.ganho ? 'o que o ladrão devolveu' : 'o roubo devolvido'),
    'chuva-de-moedas': () => 'a chuva de moedas do deus', 'saque-motim': () => 'o saque do motim', segredo: q => (q.e.n / q.e.k >= 5 ? 'um saco de moedas deixado à porta, sem nome' : q.eu ? 'a parte da sua irmandade' : 'moedas que chegaram sem se dizer de onde'), historia: q => (q.ganho ? 'uma venda de que ainda se fala' : 'uma história'), dragao: () => 'o dragão, que levou o ouro', ruina: () => 'a casa em ruínas', desfeito: () => 'um negócio desfeito', perdido: () => 'moedas perdidas',
    // (the memory's own)
    '@casa': () => 'a sua casa agora é outra: este é o pote dela', '@rua': () => 'você está sem casa: isto é o que há no seu bolso', '@fora': () => 'o que mudou enquanto você não vivia esta pessoa',
  });
  function diz(v, e) {
    const o = pess(e.w), quem = o ? Po().knows.call(v, o) : e.nm || '', m = e.f ? pess(e.f) : null, membro = m ? Po().knows.call(v, m) : '';
    const g = e.g ? (G.Itens && G.Itens.isThing && G.Itens.isThing(e.g) ? G.Itens.nome(e.g) : E().name(e.g)) : '', coisa = g ? (e.q > 1.5 && !(G.Itens && G.Itens.isThing && G.Itens.isThing(e.g)) ? `${G.Moeda.num(Math.round(e.q))} de ${g}` : g) : '';
    const q = { ganho: e.n > 0, quem, de: com('de', quem), a: com('a', quem), por: com('por', quem), com: com('com', quem), contra: com('contra', quem), casa: quem ? `da casa ${com('de', quem)}` : '', onde: lugar(v, pred(e.b)), coisa, membro, eu: !e.f, e };
    const f = CAUSA[e.c]; let t = f ? f(q) : e.c.replace(/-/g, ' '); t = String(t).replace(/[\s,]+$/, '').replace(/\s+/g, ' ');
    if (e.k > 1 && e.c !== 'imposto') t += ` (${e.k} vezes)`;
    return { txt: t, membro: membro && !q.ganho ? membro : membro && !['bolso', 'herdado'].includes(e.c) ? membro : '' };
  }
  Bo.linhas = function (v, max) {
    const r = doCorpo(v); if (!r) return []; const out = [];
    for (let i = r.L.length - 1; i >= 0 && out.length < (max || Bo.MAX); i--) { const e = r.L[i], t = diz(v, e); out.push({ dn: r2(e.n), s: r2(e.s), txt: t.txt, quem: t.membro, day: e.d, h: e.h, k: e.k, code: e.c, solto: e.c[0] === '@' ? 1 : 0 }); }
    return out;
  };
})(window.G);
