// casa: um teto para chamar de meu, provocado de propósito (C1, a atividade 01) — no mundo pronto «metrópole» (a cidade de
// moeda com mais adultos sem par — hoje, Hedeby) e no «cidade» (um povo sem moeda). Sem uma cidade que sirva, falha
// dizendo o que falta.   node qa/casa.js
// h1 toda casa tem dono (o mais velho que mora nela; a vazia é do povo); h2 quem precisa de casa (o casal na casa cheia
// dos pais — o que o dia da cidade pergunta: de uma casa cheia, só a família mais moça, D-098) põe no diário e junta — e a casa que junta não compra luxo; h11 a casa vazia do povo, comprada pelo livro
// ('compra-casa'), e a família muda com a sua parte ('mudança'); h3 com o bastante, paga os materiais de uma nova pelo
// livro ('obra-casa'), e a cidade diz onde e quão alta; h6 save no meio da obra; h4 os construtores levantam, a família
// muda e é a dona; h12 o aluguel: a casa que o dono deixou vazia, alugada; o aluguel de cada dia pelo livro ('aluguel');
// o que não se paga fica devendo, e o dono acaba vendendo a casa ao povo; h5 a herança (o companheiro; o filho mais velho
// onde ele morar; ninguém: o povo); h7 quem encomendou morre no meio da obra: a família muda igual; h8 a obra que nunca
// começa devolve o que se pagou; h15 a obra que se perde (o fogo) devolve o que não se levantou; h13 o barraco (social.js):
// a família sai para uma casa com lugar levando o que é seu, ou faz do barraco uma cabana pagando a madeira do povo — pelo
// livro —, e quem pagou a cabana fica nela (D-098, T-235); h14 a terra cara (social.js): a família rica compra a casa da família simples do centro, cada uma com o que é
// seu, pelo livro, por pelo menos o que a casa custou; h17 a terra cara paga o que a casa custou (L-236): a família que
// acabou de pagar a sua casa fica com ela ou recebe pelo menos o que pagou, a troca de preço justo ainda vem, a casa de
// aluguel não é dos inquilinos para vender nem a do corpo do deus entra na troca, e o verificador vê a casa trocada por
// menos (o custo da casa — b.custo — é o que a compra, a obra e a troca guardam: h11, h4, h12); h10 o salto: a obra termina
// e a família muda (vista quando a casa fica pronta: a terra cara pode mandá-la adiante, T-139; a mão da prova mantém a
// pedra e a madeira do povo enquanto o salto roda, T-202); h16 a ruína (a casa que caiu, a da cidade abandonada) sem dono
// quando o dono morre (L-304); h9 um povo sem moeda: o povo levanta com o que tem; o h10 vê, quando a terra cara compra a
// casa nova, que pagou pelo menos o que a família pagou por ela; h18 o dia da cidade não decide a casa da família do corpo,
// nem com o par do corpo à frente dela na fila (L-452); h19 a família de posição que mora de aluguel também compra a casa cara:
// é a dona da casa nova, e quem vendeu vai morar de aluguel na casa que ela deixou (D-159);
// e o verificador limpo. Os casos que vivem dias do mundo (h7, h8, h15, h14, h10) partem do mundo pronto de novo, e o h7
// e o h10 preparam a cidade pelas portas do mundo: em paz, com os materiais de uma casa no armazém (a guerra que vier no
// meio só faz esperar mais).
const M = require('./nodemundo.js');
// (the rules of the home, lar-inv.js — its sale of a house for less than it cost, L-236: h17 asks them by name)
const G = M.load({ qa: true, extra: ['js/space.js', 'js/possess.js', 'qa/atividades-inv.js', 'qa/lar-inv.js'] });
const fails = []; const mid = []; // (what the checker saw in the middle of a case: the case fails, even if the end looks clean)
const ok = (name, c, info) => { const m = mid.splice(0); const pass = c && !m.length; const now = pass ? [] : bad().map(q => q.msg); console.log(`${pass ? 'PASSOU' : 'FALHOU'} | casa ${name} | ${info}${m.length ? ' — o verificador, no meio do caso: ' + m.slice(0, 2).join(' · ') : ''}${now.length ? ' — o verificador agora: ' + now.slice(0, 2).join(' · ') : ''}`); if (!pass) fails.push(name); };
const bad = () => QA.check().filter(q => q.sev <= 2 && (q.sys === 'act' || q.sys === 'nan'));
const watch = () => { const bb = bad(); if (bb.length) { console.log('   verificador no meio:', bb.slice(0, 2).map(q => q.msg).join(' · ')); for (const q of bb) if (!mid.includes(q.msg)) mid.push(q.msg); return true; } return false; };
const D = G.Depot, A = G.Act, K = G.Casa, E = G.Eco, W = G.W;
const r2 = x => Math.round(x * 100) / 100;
let S;
const fine = (sec, until) => { for (let k = 0; k < sec * 10; k++) { M.viver(0.1); if (k % 10 === 9 && watch()) return false; if (until && until()) return true; } return false; };
const book = f => D.ledger().filter(f);
if (!K) { console.log('FALHOU | casa | G.Casa não existe'); process.exit(1); }
const housing = b => !!(b && G.BDEF[b.type] && G.BDEF[b.type].housing);
const residents = b => [...S.villagers.values()].filter(v => v.home === b.id && !v.captive);
// (the day of the houses of one town, as the world's step runs it — now, by the test's hand; then a second of the world)
const townDay = set => { K.day(set); M.viver(1); };
// (the next day of the world: the test sets the hour to the end of this one)
const nextDay = () => { const d = S.day; S.time = Math.max(S.time, 0.9995); for (let k = 0; k < 40 && S.day === d; k++) M.viver(0.1); for (let k = 0; k < S.settlements.size + 4; k++) M.viver(0.1); };
const coins = ref => D.get(ref, 'moedas');
const costOf = b => (b && Number.isFinite(b.custo) && b.custo > 0 ? b.custo : 0); // (what a house cost the family that has it: G.Casa, L-236)

M.pronto('metropole'); S = G.S; M.viver(2); G.inSim++;
S.time = 0.15; S.weather.storm = 0;
// (the town of the cases: a town of coin with the most grown people without a partner — the couples of the cases come from them)
const singles = s => [...S.villagers.values()].filter(v => v.set === s.id && v.age >= 18 && v.age < 50 && !v.partner && !v.captive).length;
// (and the couples a town can give: those of a full house the town's day asks, and the pairs its single men and single women
// make — h2's, when the cases' town has none, T-320)
const couples = s => { const L = [...S.villagers.values()].filter(v => v.set === s.id && v.age >= 18 && v.age < 50 && !v.partner && !v.captive && !v.jail && !v.aboard && v.home); const m = L.filter(v => v.g === 'm').length; return Math.min(m, L.length - m) + K.queue(s).filter(e => e[1] === 'casal').length; };
let set = [...S.settlements.values()].filter(s => E.coinage(s.fac)).sort((a, b) => singles(b) - singles(a) || a.id - b.id)[0];
if (!set) { console.log('FALHOU | casa | nenhuma cidade com moeda na metrópole'); process.exit(1); }
console.log(`(${set.name}: ${G.Village.pop(set.id)} habitantes; moeda: ${E.coinage(set.fac) ? 'sim' : 'não'}; uma casa nova custa uns ${K.price(set, 'house')} moedas)`);
// (a case that lives days of the world starts from the ready world again, the same town: what an earlier case lived — a war
// in the middle, the couples it took — does not carry into it)
const set0 = set.id;
function reload() { M.pronto('metropole'); S = G.S; M.viver(2); S.time = 0.15; S.weather.storm = 0; set = S.settlements.get(set0); taken.clear(); }
// ---------------- h1: every lived-in house has an owner, the eldest who lives in it; an empty one is the people's
{
  // (looked at right when the town's day settles the owners: in the second after it the village's housing may already have
  // moved a single grown one into a house of the people with room — village.js, every 2,5 s —, whose owner the next day
  // gives: T-132)
  // (and a let house whose tenants owed too much: the day's rent sells it to the people, and the family stays in it until
  // the next town day gives it an owner — rent(), act-casa.js: in the metrópole of L-322 one of them was in Tenochtitlan)
  const letBefore = new Set([...S.buildings.values()].filter(b => b.set === set.id && b.aluga).map(b => b.id));
  K.day(set);
  const homes = [...S.buildings.values()].filter(b => b.set === set.id && housing(b) && b.built && b.type !== 'ruin');
  const sold = homes.filter(b => letBefore.has(b.id) && !b.dono && !b.aluga);
  const wrong = homes.filter(b => { if (sold.includes(b)) return false; const L = residents(b).filter(v => v.age >= 16 && v.set === b.set); return L.length ? !(b.dono && S.villagers.has(b.dono)) : !!b.dono && !S.villagers.has(b.dono); });
  const owned = homes.filter(b => b.dono).length;
  M.viver(1);
  ok('h1 toda casa tem dono', homes.length >= 5 && !wrong.length && owned >= homes.length * 0.6, `${owned} de ${homes.length} casas de ${set.name} com dono${sold.length ? ` (${sold.map(b => '#' + b.id).join(', ')}: a de aluguel que o dono vendeu hoje ao povo, com a família ainda nela)` : ''}${wrong.length ? `; SEM DONO CERTO: ${wrong.slice(0, 3).map(b => '#' + b.id).join(', ')}` : ''}`);
}
// a couple in a full house that is not theirs (the parents'): the test's hand makes one if the town has none
const taken = new Set();
function couple(town, avoid) {
  town = town || set; avoid = avoid || (() => false);
  for (const v of [...S.villagers.values()].filter(o => o.set === town.id).sort((a, b) => a.id - b.id)) { if (taken.has(v.id) || avoid(v) || avoid(S.villagers.get(v.partner))) continue; const why = K.need(v); if (why === 'casal' && !K.waiting(v)) { taken.add(v.id); taken.add(v.partner); return v; } }
  // (two grown people without partners, of two houses — the test's hand makes them a couple in his house, full, that is
  // not theirs)
  const sib = (a, b) => (!!a.mother && a.mother === b.mother) || (!!a.father && a.father === b.father) || a.mother === b.id || a.father === b.id || b.mother === a.id || b.father === a.id;
  const free = [...S.villagers.values()].filter(v => v.set === town.id && v.age >= 18 && v.age < 50 && !v.partner && !v.captive && !v.jail && !v.aboard && v.home && !taken.has(v.id) && !avoid(v) && !(S.avatar && S.avatar.id === v.id)).sort((a, b) => a.id - b.id);
  for (const m of free.filter(v => v.g === 'm')) {
    const b = S.buildings.get(m.home); if (!b || !b.built || b.type === 'barraco' || b.dono === m.id) continue;
    const f = free.find(v => v.g === 'f' && v.id !== b.dono && !sib(v, m)); if (!f) continue;
    f.home = b.id; m.partner = f.id; f.partner = m.id; b.res = Math.max(b.res || 0, G.BDEF[b.type].housing);
    if (K.need(m) === 'casal') { taken.add(m.id); taken.add(f.id); return m; }
  }
  return null;
}
// (the coins of a house set to n — the test's hand: a poor year, a good one)
const setCoins = (ref, n) => { const c = coins(ref); if (c > n) D.use(ref, 'moedas', c - n, { code: 'teste' }); else if (c < n) D.make(ref, 'moedas', n - c, { code: 'teste' }); };
// (a built house of the people, empty, where the city puts one — the test's hand, when the town has none)
function emptyHouse(owner, type, town) {
  type = type || 'house'; town = town || set;
  const occ = new Map(); for (const v of S.villagers.values()) if (v.home) occ.set(v.home, (occ.get(v.home) || 0) + 1);
  if (!owner) { const b = [...S.buildings.values()].filter(q => q.set === town.id && q.built && q.type === type && !q.dono && !occ.get(q.id)).sort((a, c) => a.id - c.id)[0]; if (b) return b; }
  const pos = G.Village.findSite(town, type); if (!pos || pos.demolish) return null;
  const b = G.Village.addBuilding(type, pos[0], pos[1], town.id, true);
  if (owner) b.dono = owner.id;
  return b;
}
// (the test's hand before a family raises its own: no empty house of the people left to buy — taken down —, and the
// builders free — the other commissions of the town finished, their families moved in)
function clearWay(v) {
  for (let k = 0; k < 8; k++) { const fr = K.plan(v, null, set, null, K.need(v)).free; if (!fr) break; G.Village.removeBuilding(fr); }
  for (const b of [...S.buildings.values()]) if (b.set === set.id && b.encomenda && !b.built && !b.encomenda.fam.includes(v.id)) G.Village.completeBuilding(b);
}
// (a couple for a commission, the way cleared: a couple whose need went with it — the families of the other commissions
// moved out, and the house it shared is no longer full — gives its place to the next. In the cases' town, or, when it has
// none to give, in the next town of coin with the most couples to give, as h2's (T-320): the case lives in that town — `set`
// is it until the case gives it back. In the metrópole of the generation 14 Hedeby, the town of coin with the most single
// people, has none: of its seven single men three own their houses, three live in houses the city is raising, and the last
// one's household pays rent — his couple would be a tenant («aluga»), not one in others' full house —, and its day asks no
// couple; h7, h8, h15 and h10 had «nenhum outro casal», T-456)
const caseTown = () => (set.id !== set0 ? `(em ${set.name}: ${S.settlements.get(set0).name} não tem casal para o caso) ` : '');
function readyCouple() {
  const towns = [set].concat([...S.settlements.values()].filter(s => s !== set && E.coinage(s.fac)).sort((a, b) => couples(b) - couples(a) || a.id - b.id));
  for (const tw of towns) {
    const was = set; set = tw;
    for (let k = 0; k < 6; k++) { const v = couple(tw); if (!v) break; clearWay(v); if (K.need(v)) return v; }
    set = was;
  }
  return null;
}
// (what a commission needs to stand, before the case: the town at peace — the case lives until no fight is at it and no
// army is coming, up to two days of the world — and the materials of a house in the people's store: what the city's own
// works took is given back by the god's hand, in the ledger. The world can still bring a war in the middle: the case then
// waits for the work longer, not forever)
function readyTown() {
  let w = 0; for (; w < 400 && G.War.threat(set.id); w++) M.viver(1);
  stockUp();
  return w;
}
// (the materials of three sobrados in the people's store: what the city's own works took, given back by the god's hand)
function stockUp() {
  const f = 'f:' + set.fac; const cost = G.BDEF.sobrado.cost;
  for (const k in cost) { const lack = cost[k] * 3 - D.get(f, k); if (lack > 0) D.make(f, k, lack, { code: 'teste', part: true }); }
}
// (the skip, as M.saltar runs it, with the god's hand keeping the people's stone and wood while it runs — as the quarteirão's
// year() does with its feed(): the case is the house a family paid for standing and the family moving in, not the town's
// store; in the final metrópole twenty works of Hedeby's people waited for stone, and the house stood at 58% for years, T-202)
// — and the gods' peace over the years it runs, the god's power (Politics.divinePeace), renewed before it lapses: in the
// metrópole of the generation 10 lived by the L-446, a war on day 66 killed half of Tenochtitlan's builders and kept the rest at
// the dead, the hiding and the trials until the fifth year ended with the house at 67%, T-320
function skipFed(n) {
  const d0 = S.day; const low = () => Object.keys(G.BDEF.sobrado.cost).some(k => D.get('f:' + set.fac, k) < G.BDEF.sobrado.cost[k]);
  G.Skip.on = true; G.FX.off = true; W.pathGreed = 1.3;
  try { while (G.S.day - d0 < n) { if (!(G.S.divinePeace > G.DAY_LEN * 0.25)) G.Politics.divinePeace(); G.Main.skipStep(1); if (low()) stockUp(); } } finally { G.Skip.on = false; G.FX.off = false; W.pathGreed = W.PATH_EXACT; }
}
const warNote = (w, t0) => `${w ? `; a cidade esperou ${w} s por paz antes do caso` : ''}${G.War.threat(set.id) ? '; a cidade em guerra agora' : ''}${t0 !== undefined ? ` (o caso: ${Math.round(S.clock - t0)} s do mundo)` : ''}`;
// (and the gods' peace held while a case lives days of the world in it, as skipFed holds it: in the metrópole of the
// generation 15, at 42045e0, the Guerra da Garganta do Sol took Miztli to arms on day 68, while his house went up — wounded,
// taken captive, dead —, and the house stood on day 74 for Moctezuma (h4); it took Tlacaélel, the landlord of h12, from his
// house, and his rent went to his purse, as the game pays one with no house; and the husbands of Tenochtitlan from their
// houses, none left at home with the wife (h5): T-529)
const peace = () => { if (!(S.divinePeace > G.DAY_LEN * 0.25)) G.Politics.divinePeace(); };
// ---------------- h2: the need goes into the diary, and the house saves (no luxury bought while it does)
let hv = null, hHome = null, chain = '';
{
  // (a couple the town's day asks: of a full house, only its youngest family is — D-098 —, by the head the day names)
  const find = tw => { for (let k = 0; k < 8 && !hv; k++) { const c = couple(tw); if (!c) break; const e = K.queue(tw).find(q => q[0].id === c.id || q[0].id === c.partner); if (e) hv = e[0]; } return hv; };
  find(set);
  // (none: h1's day may have taken the town's one couple — in the metrópole of the generation 10, Tenochtitlan's only couple
  // the day asked took a commission in it, and the town has nine single women and not one single man —: the ready world
  // again; and still none, the town of coin with the most couples to give, for h2 to h4, T-320)
  if (!hv) { reload(); if (find(set)) chain = 'o mundo pronto de novo: o dia da cidade do h1 levou o casal dela'; }
  if (!hv) for (const tw of [...S.settlements.values()].filter(s => s !== set && E.coinage(s.fac)).sort((a, b) => couples(b) - couples(a) || a.id - b.id)) if (find(tw)) { chain = `em ${tw.name}: ${set.name} não tem casal`; set = tw; break; }
  hHome = hv && S.buildings.get(hv.home);
  let info = 'nenhum casal numa casa cheia', fine2 = false;
  if (hv) {
    setCoins('h:' + hHome.id, 1); // (a house with too few coins even for a rent: it saves)
    // (the family saves by the head the town's day asks — either of the two, the first of them in the world's list: in the
    // final metrópole Gudrun came before Gunnar, and the case waited for him, T-200 —; the cases after go on with that one)
    const saves = () => !!hHome.poupa && (hHome.poupa.by === hv.id || hHome.poupa.by === hv.partner);
    for (let k = 0; k < 3 && !saves(); k++) townDay(set);
    if (saves() && hHome.poupa.by === hv.partner) hv = S.villagers.get(hv.partner);
    const goal = (A.diary(hv).goals || []).find(g => g.src === 'casa-nova');
    const list = G.Compras ? G.Compras.list(hHome).map(q => q.k) : [];
    fine2 = !!goal && !!hHome.poupa && hHome.poupa.by === hv.id && !list.includes('joias');
    info = `${hv.name} e ${S.villagers.get(hv.partner).name} na casa #${hHome.id} (${residents(hHome).length} pessoas, dono ${S.villagers.get(hHome.dono) ? S.villagers.get(hHome.dono).name : hHome.dono}): no diário «${goal ? goal.txt : 'NADA'}»; a casa ${hHome.poupa ? `junta até ${hHome.poupa.alvo}` : 'NÃO junta'}; o que vai comprar: ${list.join(', ') || 'nada'}${list.includes('joias') ? ' — JOIAS mesmo juntando' : ''}`;
  }
  ok('h2 precisar e juntar', fine2 && !bad().length, (chain ? `(${chain}) ` : '') + info);
}
// ---------------- h11: the people's empty house, bought through the ledger; the family moves with its share
{
  // (a second couple in the cases' town — h2 took the first —, or, when that town has nobody left to make one of — no single
  // woman among its grown people in a newer world —, in the next town of coin with the most grown people without a partner:
  // the purchase is the same in any town of coin, T-129)
  let v = couple(), t11 = set;
  if (!v) for (const tw of [...S.settlements.values()].filter(s => s !== set && E.coinage(s.fac)).sort((a, b) => singles(b) - singles(a) || a.id - b.id)) { v = couple(tw); if (v) { t11 = tw; break; } }
  let info = 'nenhum outro casal', fine11 = false;
  if (v) {
    // (the empty house the family would buy: the people's first one, or one the city puts up now — the test's hand)
    // (with beds for the whole family, as h12's: a house of four beds does not fit a family of six, and the plan never takes
    // it — a bigger family in an older world, T-111)
    const h = S.buildings.get(v.home); const b = K.plan(v, null, t11, null, K.need(v)).free || emptyHouse(null, K.family(v).length > G.BDEF.house.housing ? 'sobrado' : 'house', t11);
    if (b && K.plan(v, null, t11, null, K.need(v)).free === b) {
      const price = r2(K.price(t11, b.type, [b.x, b.y]) * 0.8); setCoins('h:' + h.id, price + 6);
      const L0 = S.ledgerN; const food0 = D.get('h:' + h.id, 'food');
      const r = K.order(v);
      const paid = book(e => e[0] > L0 && e[8] === 'compra-casa' && e[3] === 'h:' + h.id && e[4] === 'f:' + t11.fac)[0];
      const moved = book(e => e[0] > L0 && e[8] === 'mudança' && e[3] === 'h:' + h.id && e[4] === 'h:' + b.id);
      const p = S.villagers.get(v.partner);
      fine11 = !!r.ok && !!r.bought && r.b === b && !!paid && Math.abs(paid[6] - price) < 0.01 && b.dono === v.id && v.home === b.id && p.home === b.id && (food0 < 0.01 || moved.some(e => e[5] === 'food')) && Math.abs(costOf(b) - price) < 0.01;
      info = `${v.name} ${r.ok && r.bought ? `comprou a casa vazia #${b.id} do povo por ${paid ? paid[6] : '?'} moedas (livro ${paid ? paid[0] : '—'})` : 'NÃO comprou: ' + (r.why || JSON.stringify(r))}; a família ${v.home === b.id && p.home === b.id ? 'mudou' : 'NÃO mudou'}; a mudança no livro: ${moved.map(e => `${e[6]} ${e[5]}`).join(', ') || 'nada'} (a despensa da casa velha tinha ${r2(food0)}); dono: ${b.dono === v.id ? v.name : b.dono}; o custo guardado: ${costOf(b)}`;
    } else info = b ? `a casa vazia #${b.id} (${b.type}, ${G.BDEF[b.type].housing} camas) não é a que o plano da família toma (${K.family(v).length} pessoas; o plano: ${(K.plan(v, null, t11, null, K.need(v)).free || {}).id || 'nenhuma'})` : 'a cidade não tem lugar para uma casa vazia';
    if (t11 !== set) info = `(em ${t11.name}: ${set.name} não tem mais com quem fazer um casal) ` + info;
  }
  ok('h11 comprar a casa vazia do povo', fine11 && !bad().length, info);
}
// ---------------- h3: with enough, the materials paid through the ledger; the city says where and how tall
let hb = null, hPaid = 0;
{
  let info = 'sem o casal de h2', fine3 = false;
  if (hv) {
    clearWay(hv);
    // (the couple's house may no longer be full — in a small town the others of it went in the cases between, to the
    // people's empty house of h11 or to a commission the way cleared, and «A família tem onde morar», T-201 —: the test's
    // hand fills it to its beds again, as couple() does)
    const full0 = !K.need(hv); if (full0) hHome.res = Math.max(hHome.res || 0, G.BDEF[hHome.type].housing);
    const price = K.price(set, 'sobrado') + 4; setCoins('h:' + hHome.id, price * 3); // (a good year)
    const L0 = S.ledgerN;
    const r3 = K.order(hv); // (the family's decision, now — the day of the town takes the most urgent family first)
    hb = K.waiting(hv); hPaid = hb && hb.encomenda ? hb.encomenda.paid : 0;
    // (the coins set aside in the site itself: the people are paid when it stands)
    const paid = hb && book(e => e[0] > L0 && e[8] === 'obra-casa' && e[3] === 'h:' + hHome.id && e[4] === 'h:' + hb.id)[0];
    if (!hb) console.log(`   (h3: a decisão: ${JSON.stringify(r3).slice(0, 200)})`);
    const val = hb && G.Urban ? r2(G.Urban.valueAt(set, hb.x + 0.5, hb.y + 0.5)) : null;
    const why3 = { obra: !!hb, livro: !!paid, dono: !!hb && hb.dono === hv.id, obraAberta: !!hb && !hb.built, encomenda: !!(hb && hb.encomenda), ele: !!(hb && hb.encomenda && hb.encomenda.fam.includes(hv.id)), par: !!(hb && hb.encomenda && hb.encomenda.fam.includes(hv.partner)), preco: !!(hb && hb.encomenda && paid && Math.abs(paid[6] - hb.encomenda.paid) < 0.01) };
    fine3 = Object.values(why3).every(Boolean);
    if (!fine3) console.log(`   (h3: ${JSON.stringify(why3)})`);
    info = (full0 ? '(a casa do casal já não estava cheia: a mão da prova a encheu de novo) ' : '') + (hb ? `${hv.name} guardou ${paid ? paid[6] : '?'} moedas da casa na obra (livro ${paid ? paid[0] : '—'}: vão ao povo quando ela ficar de pé); a cidade pôs ${G.Village.buildName(hb).toLowerCase()} em ${hb.x},${hb.y} (a terra ali vale ${val}; ${G.Urban && G.Urban.DEAR ? `um sobrado pede ${G.Urban.DEAR.sobrado}` : ''}); dono: ${hb.dono === hv.id ? hv.name : hb.dono}; a família da encomenda: ${hb.encomenda.fam.length}` : 'nenhuma obra encomendada');
  }
  ok('h3 pagar e encomendar', fine3 && !bad().length, info);
}
// ---------------- h6: a save in the middle of the work: the commission goes on
if (hb) {
  const id = hb.id; const str = G.Save.serialize(); G.Save.apply(JSON.parse(str)); G.Main.mode = 'game'; S = G.S; set = S.settlements.get(set.id);
  hb = S.buildings.get(id); hv = S.villagers.get(hv.id); hHome = S.buildings.get(hHome.id);
  const rt = QA.roundTrip ? QA.roundTrip() : { diff: [] }; S = G.S; set = S.settlements.get(set.id); hb = S.buildings.get(id); hv = S.villagers.get(hv.id); hHome = S.buildings.get(hHome.id);
  ok('h6 save no meio da obra', !!hb && !!hb.encomenda && hb.dono === hv.id && !rt.diff.length && !bad().length, hb ? `depois do load a obra #${hb.id} continua encomendada por ${hv.name} (${Math.round((hb.progress || 0) * 100)}%); a ida e volta do verificador: ${rt.diff.length ? rt.diff.slice(0, 2).join(' · ') : 'sem diferença'}` : 'a obra SUMIU no save');
}
// ---------------- h4: the builders raise it; the family moves with its share, through the ledger; it is theirs
{
  let info = 'sem a obra de h3', fine4 = false;
  if (hb) {
    const from = hHome; const L0 = S.ledgerN; const pantry0 = D.get('h:' + from.id, 'food');
    // (the family of the order as it stands now: in the years a small town takes to raise the house one of them may die — in the
    // Argos of the generation 18 Clio, who ordered it, a smuggler, was executed a year into the work, and her partner Castor moved
    // in with their son and owns it, as G.Casa's rule gives it, h7's case by the world's own hand; the test looked for her in the
    // house and for the tidying in her diary, T-619 —: the living ones of the town move in, the first of them — the one who
    // ordered, while alive — owns it and tidies it, in the diary)
    const ordem = hb.encomenda ? hb.encomenda.fam.slice() : [hv.id, hv.partner].filter(Boolean);
    // (up to h7's time: a small town of few builders takes longer — Hedeby, of 13 people, in the final metrópole, T-201)
    peace(); const done = fine(3000, () => { peace(); return hb.built; });
    // (the move into the new house, from the house the family lives in when it stands — in the generation 7's metrópole the
    // family's house was bought in the middle, the land dear, and the family lived the last days of the work in another,
    // #3270: the move came from there, T-270)
    const moved = book(e => e[0] > L0 && e[8] === 'mudança' && /^h:/.test(e[3]) && e[3] !== 'h:' + hb.id && e[4] === 'h:' + hb.id);
    const via = [...new Set(moved.map(e => e[3]).filter(r => r !== 'h:' + from.id))];
    const moves = v => !!v && S.villagers.has(v.id) && !v.captive && v.set === hb.set; // (who the house's rule moves in: act-casa.js)
    const lead = ordem.map(id => S.villagers.get(id)).find(moves);
    const gone = ordem.filter(id => !S.villagers.has(id)).map(id => (id === hv.id ? hv.name : '#' + id));
    const fam = [hv, S.villagers.get(hv.partner)].filter(moves);
    const arranged = !!lead && (lead.diary || []).some(e => /Arrumamos a casa nova/.test(e.txt));
    const people = book(e => e[0] > L0 && e[8] === 'obra-casa' && e[3] === 'h:' + hb.id && e[4] === 'f:' + set.fac)[0]; // (the coins set aside, to the people)
    // (what the house cost the family is kept with it: the materials and the ground it paid — L-236)
    fine4 = done && !!lead && fam.length > 0 && fam.every(v => v.home === hb.id) && hb.dono === lead.id && !hb.encomenda && moved.length >= 1 && arranged && !!people && hPaid > 0 && Math.abs(costOf(hb) - hPaid) < 0.01;
    info = `${done ? `levantada no dia ${Math.round(S.day)}` : 'NÃO terminou em 3000 s'}${gone.length ? ` (morreu no meio da obra: ${gone.join(', ')})` : ''}: ${fam.map(v => `${v.name} mora ${v.home === hb.id ? 'nela' : 'em #' + v.home}`).join(', ') || 'ninguém do casal vivo'}; a mudança no livro: ${moved.map(e => `${e[6]} ${e[5]}`).join(', ') || 'NADA'} (a despensa da casa velha tinha ${r2(pantry0)}${via.length ? `; a mudança veio de ${via.join(', ')}, a casa onde a família morava quando a obra ficou pronta` : ''}); dona: ${lead && hb.dono === lead.id ? `${lead.name}, da família` : hb.dono}; no diário${lead ? ` de ${lead.name}` : ''}: ${arranged ? '«Arrumamos a casa nova…»' : 'NADA da arrumação'}; as moedas guardadas na obra ao povo: ${people ? people[6] + ' (livro ' + people[0] + ')' : 'NADA'}; o custo guardado: ${costOf(hb)} (pagou ${hPaid})`;
  }
  ok('h4 levantar e mudar', fine4 && !bad().length, info);
}
set = S.settlements.get(set0) || set; // (h2 to h4 in another town, when the cases' town had no couple for them: back to it)
// ---------------- h12: a rent — an empty house its owner left, rented; the rent of a day; what is owed; the owner gives up
{
  // (the couple as h11's: in the cases' town, or in the next town of coin when that one has nobody left to make one of, T-129)
  // (and a town with someone to be the owner — of 30 or more, with a house standing, kin of none of the couple —: the couple of
  // Kaupang, in the metrópole of the generation 24, had nobody there to let them a house, T-1158)
  const kinOf = (o, x) => !!x && (x.id === o.id || x.id === o.partner || x.mother === o.id || x.father === o.id || o.mother === x.id || o.father === x.id || (!!o.mother && x.mother === o.mother) || (!!o.father && x.father === o.father));
  // (the owner chosen first, and the couple of no kin of the owner's: in Kaupang every grown one who could let a house was kin of
  // the couple the case made, T-1158)
  const ownerIn = tw => [...S.villagers.values()].filter(o => o.set === tw.id && o.age >= 30 && o.home && !taken.has(o.id) && S.buildings.get(o.home) && S.buildings.get(o.home).built).sort((a, b) => a.id - b.id)[0];
  peace(); let o12 = ownerIn(set), v = o12 ? couple(set, x => !!x && kinOf(o12, x)) : null, t12 = set;
  if (!v) for (const tw of [...S.settlements.values()].filter(s => s !== set && E.coinage(s.fac) && ownerIn(s)).sort((a, b) => singles(b) - singles(a) || a.id - b.id)) { o12 = ownerIn(tw); v = couple(tw, x => !!x && kinOf(o12, x)); if (v) { t12 = tw; break; } }
  let info = 'nenhum outro casal', fine12 = false;
  const owner = v && o12 && !kinOf(o12, v) && !kinOf(o12, S.villagers.get(v.partner)) ? o12 : null;
  if (v && owner) {
    taken.add(owner.id);
    // (the test's hand: the owner bought it — with beds for the whole family —, and lives in his own)
    const h = S.buildings.get(v.home); const made = emptyHouse(owner, K.family(v).length > G.BDEF.house.housing ? 'sobrado' : 'house', t12);
    if (made) made.custo = K.price(t12, made.type, [made.x, made.y]); // (what it cost him)
    if (made) {
      setCoins('h:' + h.id, K.rentOf(t12, made.type) * 4);
      const plan0 = K.plan(v, null, t12, null, K.need(v));
      const r = K.order(v); const b = r.b; const lord = b && S.villagers.get(b.dono);
      if (!r.rented) console.log(`   (h12: ${v.name} ${K.need(v)}, família ${K.family(v).length}, ${Math.floor(K.savings(v))} moedas; a casa feita #${made.id} (${made.type}, dono ${made.dono}, ${G.BDEF[made.type].housing} camas, moradores ${[...S.villagers.values()].filter(q => q.home === made.id).length}); o plano: livre ${plan0.free ? plan0.free.id : '-'}, aluguel ${plan0.lease ? plan0.lease.id : '-'} a ${plan0.rent}, preço ${plan0.price})`);
      const rent = b ? K.rentOf(t12, b.type) : 0;
      const lets = r.ok && r.rented && v.home === b.id && b.aluga && lord && lord.home !== b.id;
      // (the owner kin of none of the family — not the partner's sister either: the day's rent would end the lease, L-315)
      const kinLord = lets && K.family(v).filter(m => kinOf(lord, m)).map(m => m.name);
      // (a day goes by: the rent of a day, to the owner's house)
      const L0 = S.ledgerN; const o0 = lord ? coins('h:' + lord.home) : 0;
      // (the owner's house keeps its coins by the ledger — the rent comes in, and the family may pay for things of its own
      // in the days of the case: in an older world it raised a house with 16.6 of them, and a count by the coins saw a loss,
      // T-111)
      const H12 = lord ? 'h:' + lord.home : null; const own12 = []; const onOwn = e => { if (e[5] === 'moedas' && (e[3] === H12 || e[4] === H12)) own12.push(e); }; D.onMove.push(onOwn);
      if (lets) { setCoins('h:' + b.id, rent * 2); b.aluga.pago = S.day - 1; townDay(t12); }
      // (to the house where the owner lived as it was paid: the owner's own family may move that very day — Ahmose's, of the
      // metrópole, moved to another house in the town's day that paid him, with the rent in what it took along, T-695)
      const paid = lets && book(e => e[0] > L0 && e[8] === 'aluguel' && e[3] === 'h:' + b.id && e[4] === H12)[0];
      const moved12 = lets && H12 !== 'h:' + lord.home ? `, que se mudou no mesmo dia para a casa #${lord.home}` : '';
      const need = K.need(v);
      // (then nothing to pay with, for days: owed; too much owed and the owner sells the house to the people)
      let gaveUp = false, owed = 0, sold = null, took12 = false, rent2 = rent, type2 = b ? b.type : '';
      if (lets) {
        // (the rent owed is the rent of the house as it stands that day — the town may better it the day before, and the rent
        // follows: Freydis's house of Hedeby, in the metrópole of the generation 28 with the code of the L-823 to L-829, was made a
        // sobrado in the town's day that paid her, and two days owed were two of 0,72, not of 0,56, T-1264)
        setCoins('h:' + b.id, 0); if (b.aluga) b.aluga.pago = S.day - 2; townDay(t12); owed = b.aluga ? b.aluga.deve : -1; rent2 = K.rentOf(t12, b.type); type2 = b.type;
        const L1 = S.ledgerN; if (b.aluga) { b.aluga.pago = S.day - K.OWE_DAYS; townDay(t12); }
        // (the owner gave up: no rent, the house sold to the people by the ledger, his no more. The same day of the town
        // then asks its families in need, the most urgent first, and the family living in the people's house may take it for
        // its own, at no cost — L-236: in Tenochtitlan Nenetl's was the first of the queue, and the house had her for owner
        // when the proof looked for «no owner»; in Mênfis another family went first and it had none. Both are the rule: T-804)
        sold = book(e => e[0] > L1 && e[8] === 'venda-casa' && e[4] === 'h:' + lord.home)[0];
        const mine = !!b.dono && K.family(v).some(m => m.id === b.dono) && !costOf(b);
        gaveUp = !b.aluga && !!sold && b.dono !== lord.id && (!b.dono || mine); took12 = mine;
      }
      D.onMove.splice(D.onMove.indexOf(onOwn), 1);
      const net12 = r2(own12.reduce((a, e) => a + (e[4] === H12 ? e[6] : 0) - (e[3] === H12 ? e[6] : 0), 0));
      const kept12 = !!H12 && Math.abs(coins(H12) - (o0 + net12)) < 0.02;
      // (the house the people bought costs the family living in it nothing: L-236)
      fine12 = lets && !kinLord.length && !!paid && Math.abs(paid[6] - rent) < 0.01 && kept12 && need === 'aluga' && Math.abs(owed - rent2 * 2) < 0.01 && gaveUp && v.home === b.id && !costOf(b);
      if (!fine12 && lets) console.log(`   (h12: as moedas da casa do dono ${r2(o0)} → ${r2(coins(H12))}, pelo livro ${r2(o0 + net12)}: ${own12.map(e => `${e[8]} ${e[6]} ${e[3]}→${e[4]}`).slice(0, 8).join(' · ')})`);
      // (and where the day's rent went when not to the owner's house: the game pays an owner with no house — taken captive, in the
      // street — into his purse, T-529)
      const elsewhere = !paid && lets ? book(e => e[0] > L0 && e[8] === 'aluguel' && e[3] === 'h:' + b.id) : [];
      const whyNot = elsewhere.length ? `o aluguel do dia foi a ${elsewhere.map(e => e[4]).join(', ')}, não à casa de ${lord.name} (${lord.captive ? 'cativo' : lord.home ? 'casa #' + lord.home : 'sem casa'})` : 'NENHUM aluguel no livro';
      info = `${v.name} ${lets ? `alugou a casa #${b.id} de ${lord.name} (${rent} moedas ao ano)${kinLord.length ? ` — PARENTE de ${kinLord.join(', ')}` : ''}` : 'NÃO alugou: ' + (r.why || JSON.stringify(r))}; ${paid ? `o aluguel do dia foi à casa de ${lord.name} (livro ${paid[0]}, ${paid[6]})${moved12}` : whyNot}; no diário, a família de aluguel quer casa: ${need || 'NÃO'}; sem moeda dois dias: deve ${owed}${rent2 !== rent ? ` (dois dias de ${rent2}: a casa é agora ${type2})` : ''}; ${gaveUp ? `devendo demais, ${lord.name} vendeu a casa ao povo${sold ? ` por ${sold[6]} moedas` : ''}; a família continua nela${took12 ? ' e, a primeira da fila do dia, ficou com a casa do povo sem custo' : ''}` : 'o dono NÃO desistiu'}`;
    } else info = 'a cidade não tem lugar para uma casa vazia';
  }
  if (v && t12 !== set) info = `(em ${t12.name}: ${set.name} não tem mais com quem fazer um casal) ` + info;
  ok('h12 o aluguel', fine12 && !bad().length, info);
}
// ---------------- h5: inheritance — the partner; the eldest child wherever he lives; nobody: the people
{
  // (in the town of the cases, or, with none there, in another town of coin, the first by id: the town with the most singles of
  // the metrópole of the generation 28 had no house whose owner lives in it with a partner — «nenhuma casa com dono casado»,
  // T-1236)
  const wed = q => housing(q) && q.built && q.dono && S.villagers.has(q.dono) && S.villagers.get(q.dono).partner && S.villagers.get(S.villagers.get(q.dono).partner) && S.villagers.get(S.villagers.get(q.dono).partner).home === q.id && !taken.has(q.dono);
  peace(); const b = [...S.buildings.values()].filter(q => q.set === set.id && wed(q)).sort((a, c) => a.id - c.id)[0] || [...S.buildings.values()].filter(q => q.set !== set.id && E.coinage(G.Village.facOfSet(q.set)) && wed(q)).sort((a, c) => a.id - c.id)[0];
  let info = 'nenhuma casa com dono casado', fine5 = false;
  if (b) {
    const o = S.villagers.get(b.dono), p = S.villagers.get(o.partner);
    G.Village.kill(o, 'teste');
    const first = b.dono === p.id;
    // (and the partner dies too: the eldest living child — wherever — or, with none, the eldest who lives there, or the people)
    const kids = (p.kids || []).map(id => S.villagers.get(id)).filter(k => k && k.age >= 16 && !k.captive).sort((a, c) => c.age - a.age || a.id - c.id);
    const rest = residents(b).filter(v => v.id !== p.id && v.age >= 16).sort((a, c) => c.age - a.age || a.id - c.id);
    const want = kids[0] || rest[0] || null;
    G.Village.kill(p, 'teste');
    const second = want ? b.dono === want.id : b.dono === 0;
    const memo = first && (A.diary(p).memories || []).some(m => /Herdei/.test(m.txt));
    fine5 = first && second;
    info = `${o.name} morreu: a casa #${b.id} ficou com ${first ? p.name + ' (o companheiro)' : 'OUTRO: ' + b.dono}; ${p.name} morreu: ficou com ${want ? (second ? want.name + (kids[0] ? ` (o filho mais velho${want.home === b.id ? ', que mora nela' : ', que mora noutra casa'})` : ' (o mais velho que mora nela)') : 'OUTRO: ' + b.dono) : (second ? 'o povo (ninguém)' : 'OUTRO: ' + b.dono)}${memo ? '; no diário: «Herdei a casa…»' : ''}`;
  }
  ok('h5 a herança', fine5 && !bad().length, info);
}
// ---------------- h7: the one who ordered the house dies in the middle of the work: the family moves just the same
{
  reload();
  const v = readyCouple(); let info = 'nenhum casal para o caso em nenhuma cidade de moeda', fine7 = false;
  if (v) {
    const w = readyTown(); const h = S.buildings.get(v.home); setCoins('h:' + h.id, (K.price(set, 'sobrado') + 4) * 3);
    K.order(v);
    const b = K.waiting(v); const p = S.villagers.get(v.partner);
    if (b && p) {
      G.Village.kill(v, 'teste'); const t0 = S.clock; const fam0 = b.encomenda ? b.encomenda.fam.slice() : [];
      // (the partner moves and owns it; when the world took the partner too before it stood — a war in the middle: in the
      // generation 7's Tenochtitlan, with the pasture's minimum, L-396, the Guerra do Monte Barune called Tenoch to arms on day
      // 64, and he fell —, the family left of the commission moves, and the house is the first of it's, as act-casa.js says:
      // T-280)
      let gone = null; const away = () => !S.villagers.has(p.id) || p.captive;
      const done = fine(3000, () => { if (!gone && away()) gone = { d: Math.round(S.day), how: p.captive ? 'cativo' : ((S.dead && S.dead.get && S.dead.get(p.id)) || {}).cause || '?' }; return b.built || !S.buildings.has(b.id); });
      const left = fam0.map(id => S.villagers.get(id)).filter(o => o && !o.captive && o.set === b.set);
      fine7 = done && b.built && (!away() ? p.home === b.id && b.dono === p.id : left.length > 0 && left.every(o => o.home === b.id) && b.dono === left[0].id);
      const whose = !away() ? `${p.name} ${p.home === b.id ? 'mudou para ela' : 'NÃO mudou (mora em #' + p.home + ')'} e é ${b.dono === p.id ? 'a dona' : 'NÃO a dona (' + b.dono + ')'}`
        : `${p.name} ${gone && gone.how === 'cativo' ? 'foi levado cativo' : `morreu (${gone ? gone.how : '?'})`} no dia ${gone ? gone.d : '?'}, antes de a casa ficar pronta: a família da encomenda que sobrou (${left.map(o => o.name).join(', ') || 'ninguém'}) ${left.length && left.every(o => o.home === b.id) ? 'mudou para ela' : 'NÃO mudou'}, e a dona é ${left.length && b.dono === left[0].id ? left[0].name + ' (a primeira dela)' : 'OUTRA (' + b.dono + ')'}`;
      info = `${v.name} encomendou a casa #${b.id} e morreu no meio da obra: ${b.built ? 'a obra terminou' : S.buildings.has(b.id) ? `a obra NÃO terminou (${Math.round((b.progress || 0) * 100)}%)` : 'a obra SUMIU'}; ${whose}${warNote(w, t0)}`;
    } else info = `${v.name}: nenhuma obra encomendada`;
  }
  ok('h7 morre no meio da obra', fine7 && !bad().length, caseTown() + info);
  set = S.settlements.get(set0) || set;
}
// ---------------- h8: a commission that never starts gives back what was paid
{
  reload();
  const v = readyCouple(); let info = 'nenhum casal para o caso em nenhuma cidade de moeda', fine8 = false;
  if (v) {
    const h = S.buildings.get(v.home); setCoins('h:' + h.id, (K.price(set, 'sobrado') + 4) * 3);
    K.order(v);
    const b = K.waiting(v);
    if (b) {
      const paid = b.encomenda.paid; const L0 = S.ledgerN; const id = b.id;
      b.encomenda.d = S.day - K.MAX_WAIT - 1; b.progress = 0; // (the test's hand: days went by and nobody touched the work)
      for (let k = 0; k < 3 && S.buildings.has(id); k++) townDay(set);
      const back = book(e => e[0] > L0 && e[8] === 'obra-devolvida' && e[3] === 'h:' + id && e[4] === 'h:' + v.home)[0];
      fine8 = !S.buildings.has(id) && !!back && Math.abs(back[6] - paid) < 0.01;
      info = `a obra #${id} de ${v.name} parada: ${S.buildings.has(id) ? 'CONTINUA no chão' : 'tirada do chão'}; voltaram à família ${back ? back[6] : 'NADA'} das ${paid} moedas guardadas na obra`;
    } else info = `${v.name}: nenhuma obra encomendada`;
  }
  ok('h8 a obra que não começa devolve', fine8 && !bad().length, caseTown() + info);
  set = S.settlements.get(set0) || set;
}
// ---------------- h15: a work that is lost (fire takes it half built): the people give back what was not raised of it
{
  reload();
  const v = readyCouple(); let info = 'nenhum casal para o caso em nenhuma cidade de moeda', fine15 = false;
  if (v) {
    const h = S.buildings.get(v.home); setCoins('h:' + h.id, (K.price(set, 'sobrado') + 4) * 3);
    K.order(v);
    const b = K.waiting(v);
    if (b) {
      const paid = b.encomenda.paid; b.progress = 0.4; const L0 = S.ledgerN; // (the test's hand: the walls half up)
      G.Village.destroyBuilding(b, 'fire');
      const back = book(e => e[0] > L0 && e[8] === 'obra-devolvida' && e[3] === 'h:' + b.id && e[4] === 'h:' + v.home)[0];
      const raised = book(e => e[0] > L0 && e[8] === 'obra-casa' && e[3] === 'h:' + b.id && e[4] === 'f:' + set.fac)[0];
      const memo = (v.diary || []).some(e => /se perdeu/.test(e.txt));
      fine15 = !b.encomenda && !!back && Math.abs(back[6] - r2(paid * 0.6)) < 0.02 && !!raised && Math.abs(raised[6] - r2(paid * 0.4)) < 0.02 && memo && !K.waiting(v);
      info = `a obra #${b.id} de ${v.name} pegou fogo a 40%: voltaram ${back ? back[6] : 'NADA'} das ${paid} guardadas na obra (o que não se levantou: ${r2(paid * 0.6)}), e ${raised ? raised[6] : 'NADA'} ao povo pelo que já estava de pé; no diário: ${memo ? '«A obra da nossa casa se perdeu…»' : 'NADA'}`;
    } else info = `${v.name}: nenhuma obra encomendada`;
  }
  ok('h15 a obra que se perde devolve', fine15 && !bad().length, caseTown() + info);
  set = S.settlements.get(set0) || set;
}
// ---------------- h13: the shack (social.js): the family leaves it for a house with room taking what is its own, or makes it a hut paying the people's wood — in the ledger
// (each of the two ways on purpose — h13 a family of three or more where a house has room for it, h13b a family one bigger than any
// room in its town —, and the coins counted by the ledger: the family may buy something on the case's day with the shack's
// coins, and in the metropolis of the v37 Túlia's family went with 12,4 of the 14, the rest paid at a stall, T-192)
{
  const free = s => { const occ = new Map(); for (const v of S.villagers.values()) if (v.home) occ.set(v.home, (occ.get(v.home) || 0) + 1); let n = 0; for (const b of S.buildings.values()) if (b.set === s.id && b.built && housing(b) && b.type !== 'barraco') n = Math.max(n, G.BDEF[b.type].housing - (occ.get(b.id) || 0)); return n; };
  // (the case's people past the age a town sends out to found another — 17 to 32, village.js checkExpansion: the day of
  // the case can be the day the town sends settlers, and the shack's people were among them in a newer world, T-128)
  // (three of different houses, none with a partner; for a family bigger than any room — the metropolis of the v37 has five
  // free beds in a house at the least, and few alone past 32 — couples too, and never so many of one house that the beds
  // they leave give the family the room it lacks: in the metropolis of the v37 the four of the case went back to a house
  // two of them had left)
  const fit = o => o.age >= 32 && o.age < 60 && o.home && !o.captive && !o.jail && !o.aboard && !taken.has(o.id) && !(S.avatar && S.avatar.id === o.id);
  // (tight: the family must find no room — the bed each one leaves counted on its house for the three too: in the Tebas of the
  // generation 11, with two free beds at the most, the family was three, one from a house with two free, which had room for
  // the three the moment they left it, and they went there — T-349)
  const some = (town, n, tight) => {
    const out = []; const seenH = new Set(); const occ = new Map(); for (const v of S.villagers.values()) if (v.home) occ.set(v.home, (occ.get(v.home) || 0) + 1);
    const left = new Map(); const budget = h => { const b = S.buildings.get(h); return b && housing(b) ? n - 1 - (G.BDEF[b.type].housing - (occ.get(h) || 0)) - (left.get(h) || 0) : n; };
    const take = (...vs) => { for (const q of vs) { out.push(q); left.set(q.home, (left.get(q.home) || 0) + 1); } };
    for (const v of [...S.villagers.values()].filter(o => o.set === town.id && fit(o)).sort((a, b) => a.id - b.id)) {
      if (out.includes(v)) continue;
      if (n <= 3) { if (seenH.has(v.home) || v.partner || (tight && budget(v.home) < 1)) continue; seenH.add(v.home); take(v); }
      else if (!v.partner) { if (budget(v.home) >= 1) take(v); }
      else { const p = S.villagers.get(v.partner); if (p && p.set === town.id && fit(p) && (p.home === v.home ? budget(v.home) >= 2 : budget(v.home) >= 1 && budget(p.home) >= 1)) take(v, p); }
      if (out.length >= n) break;
    }
    return out.length >= n ? out : [];
  };
  // (the family of the way out as the world makes a shack's: grown ones past 32, each with the partner — one of a couple goes
  // where the other lives, village.js assignHousing — and the children under 16 who live with either, with the mother or else
  // the father (the same); three at the least, and no more than the town's room. In the metropolis of the generation 16 every
  // one past 32 of Birka had little ones: the three of the case went to the shack, six children went after them, and a family of
  // nine found no house with room — the shack became a hut)
  const parentOf = k => { const m = S.villagers.get(k.mother), f = S.villagers.get(k.father); return m && m.set === k.set && m.home ? m : f && f.set === k.set && f.home ? f : null; };
  const family = (town, room) => {
    const out = [];
    for (const v of [...S.villagers.values()].filter(o => o.set === town.id && fit(o)).sort((a, b) => a.id - b.id)) {
      if (out.includes(v)) continue;
      const p = v.partner ? S.villagers.get(v.partner) : null; if (p && p.set === town.id && !fit(p)) continue;
      const ad = p && p.set === town.id ? [v, p] : [v];
      const kids = [...S.villagers.values()].filter(k => k.set === town.id && k.age < 16 && !k.captive && ad.includes(parentOf(k)));
      if (kids.some(k => k.aboard || taken.has(k.id) || (S.avatar && S.avatar.id === k.id)) || out.length + ad.length + kids.length > room) continue;
      out.push(...ad, ...kids); if (out.length >= 3) break;
    }
    return out.length >= 3 ? out : [];
  };
  const shack = (name, want, size) => {
    let town = null, pos = null, ppl = [];
    for (const tw of [...S.settlements.values()].filter(s => E.coinage(s.fac) && G.Village.pop(s.id) > 20).sort((a, b) => free(a) - free(b) || a.id - b.id)) {
      const n = size(tw); if (!n) continue;
      const p = G.Village.findSite(tw, 'hut'); const q = want === 'hut' ? some(tw, n, true) : family(tw, free(tw)); if (p && !p.demolish && q.length >= n) { town = tw; pos = p; ppl = q; break; }
    }
    let info = 'nenhuma cidade de moeda com lugar para um barraco e a família do caso (de 32 anos ou mais)', fine = false;
    if (town) {
      const room0 = free(town);
      const sh = G.Village.addBuilding('barraco', pos[0], pos[1], town.id, true);
      const homes0 = ppl.map(v => v.home); // (the houses they left: one of them with room for the three is the case's premise gone)
      for (const v of ppl) { taken.add(v.id); v.home = sh.id; v.hhType = 'barraco'; }
      // (twenty coins: the family buys what the shack lacks on the day — a purchase took 2,3 of 14 in the metropolis of the
      // v37, and the 11,7 left were short of the twelve a hut asks)
      const C0 = 20; D.make('h:' + sh.id, 'moedas', C0, { code: 'teste' });
      const f = G.Fac.get(town.fac); if (D.free('f:' + f.id, 'wood') < 12) D.make('f:' + f.id, 'wood', 20, { code: 'teste', part: true });
      const L0 = S.ledgerN; const wood0 = D.get('f:' + f.id, 'wood');
      nextDay(); // (the street's day of each town: social.js)
      const hut = sh.type === 'hut', left = ppl.every(v => v.home && v.home !== sh.id);
      const coin8 = book(e => e[0] > L0 && e[8] === 'obra-casa' && e[3] === 'h:' + sh.id && e[4] === 'f:' + f.id && e[5] === 'moedas')[0];
      const woodUse = book(e => e[0] > L0 && e[8] === 'obra-casa' && e[3] === 'f:' + f.id && e[5] === 'wood')[0];
      const went = book(e => e[0] > L0 && e[8] === 'mudança' && e[3] === 'h:' + sh.id && e[5] === 'moedas')[0];
      // (the shack's coins spent on the day by the family itself — a purchase —, less what came in: the rest is what is its own to
      // take, or to build with. In the hut's case a move is spent too: one of the family who leaves for a house of his own takes
      // his share of the house's coins with him (act-casa.js move) — with the generation-6 worlds Irene moved to the house
      // #16556 the same day and took 1,39 of the 12,5, one share of nine, T-235 —; in the way out, the move is the case)
      const moved = want === 'hut' ? book(e => e[0] > L0 && e[3] === 'h:' + sh.id && e[5] === 'moedas' && e[8] === 'mudança').reduce((a, e) => a + e[6], 0) : 0;
      const spent = book(e => e[0] > L0 && e[3] === 'h:' + sh.id && e[5] === 'moedas' && e[8] !== 'mudança' && e[8] !== 'obra-casa').reduce((a, e) => a + e[6], 0) + moved - book(e => e[0] > L0 && e[4] === 'h:' + sh.id && e[5] === 'moedas').reduce((a, e) => a + e[6], 0);
      // (and the house's record a hut's at once, the same day, not at the next turn of the day — L-350)
      const rec = sh.ip ? sh.ip.t : '-';
      // (and the one who paid the hut lives on in it: of a house too full the young single ones leave first, never its owner —
      // D-098; in the v37, before it, Irene paid the hut and moved to another house the same day, T-235)
      const owner = S.villagers.get(sh.dono), stays = !!owner && owner.home === sh.id;
      if (want === 'hut') fine = hut && !!coin8 && Math.abs(coin8[6] - 8) < 1e-6 && !!woodUse && Math.abs(coins('h:' + sh.id) - (C0 - 8 - spent)) < 1e-6 && !!sh.dono && ppl.some(v => v.id === sh.dono) && rec === 'hut' && stays;
      else fine = left && !!went && Math.abs(went[6] - (C0 - spent)) < 1e-6 && coins('h:' + sh.id) < 1e-6;
      info = `${town.name} (no máximo ${room0} cama(s) livre(s) numa casa): ${ppl.map(v => (v.age < 16 ? `${v.name} (${Math.floor(v.age)} anos)` : v.name)).join(', ')} num barraco com ${C0} moedas${Math.abs(spent) > 1e-6 ? ` (${r2(spent)} gastas no dia pela família, menos o que entrou${moved > 1e-6 ? `; ${r2(moved)} delas levadas por quem se mudou para outra casa, a parte dele` : ''})` : ''} → ${hut ? `o barraco virou cabana: ${coin8 ? coin8[6] : 'NADA'} moedas ao tesouro (livro ${coin8 ? coin8[0] : '—'}), ${woodUse ? woodUse[6] : 'NADA'} de madeira do armazém (${r2(wood0)} → ${r2(D.get('f:' + f.id, 'wood'))}), ficaram ${r2(coins('h:' + sh.id))} moedas, dono ${sh.dono ? (S.villagers.get(sh.dono) || {}).name : 'NENHUM'}${owner ? `, que ${stays ? 'ficou nela' : 'SE MUDOU no mesmo dia (T-235)'}` : ''}; o registro da planta diz ${rec} no mesmo dia` : left ? `saíram para uma casa com lugar (#${ppl[0].home}${homes0.includes(ppl[0].home) ? ', de onde saiu um deles' : ''}) levando ${went ? went[6] : 'NADA'} moedas (livro ${went ? went[0] : '—'}), ficaram ${r2(coins('h:' + sh.id))} no barraco` : `NADA aconteceu (${ppl.map(v => `${v.name} ${v.home === sh.id ? 'no barraco' : v.home ? 'na casa #' + v.home : 'sem casa'}${v.set !== town.id ? ', partiu da cidade' : ''}`).join('; ')})`}`;
    }
    ok(name, fine && !bad().length, info);
  };
  shack('h13 o barraco: a família sai para uma casa com lugar, levando o que é seu', 'left', tw => free(tw) >= 3 ? 3 : 0);
  // (a people whose houses keep their coins: in a communal one the coins of every house are made the same at the turn of the
  // day — polity.js —, and the shack's twenty were 11,9 at its street's hour, short of the twelve a hut asks)
  const own = tw => { const f = G.Fac.get(tw.fac); return !!f && G.Polity.econOf(f) !== 'comunal'; };
  shack('h13b o barraco: sem casa com lugar, a família faz dele uma cabana, pagando a madeira do povo', 'hut', tw => own(tw) && free(tw) + 1 <= 10 ? Math.max(3, free(tw) + 1) : 0);
}
// (a pair the dear land's own rules would trade, social.js moveUp: in a big town of coin — the most people first —, the rich
// family's house below the town's middle land and the plain family's in its top quarter (no elite house, no noble living in
// it), each house fitting the other's family — in the cities grown by L-322 the dearest house that fitted was below the top
// quarter, and no trade came, T-133 —; each lived in by its owner, and not by the god's body (L-236); none of the families
// the cases took. { city, cheap, dear, tried } — or { why }: what the towns lacked)
// (the town's day of houses first, as the world runs it each day: it gives the houses of an older world their owners — the
// ready worlds are older than G.Casa, and two seconds of the world give only the first town its day)
function dearPair() {
  // (a people whose houses keep their own coins: in a communal one every house's coins are made the same at the turn of the
  // day — polity.js —, and the rich family of Roma of the metrópole of the generation 21, given forty, had 16,3 when its
  // town's day came, the plain one too: no rich one to buy, no plain one to sell, T-1130)
  const cities = [...S.settlements.values()].filter(s => (s.tier || 0) >= 3 && E.coinage(s.fac) && G.Polity.econOf(G.Fac.get(s.fac)) !== 'comunal').sort((a, b) => G.Village.pop(b.id) - G.Village.pop(a.id) || a.id - b.id);
  const tried = [];
  for (const city of cities) {
    const sn = G.Urban && G.Urban.peek ? G.Urban.peek(city.id) : null; if (!sn) continue;
    K.day(city);
    const occ = new Map(); for (const v of S.villagers.values()) if (v.set === city.id && v.home) { const l = occ.get(v.home) || []; l.push(v); occ.set(v.home, l); }
    const homes = [...S.buildings.values()].filter(b => b.set === city.id && b.built && housing(b) && b.type !== 'barraco' && !b.upgradeFrom && (occ.get(b.id) || []).length && !(occ.get(b.id) || []).some(v => v.jail || v.aboard || taken.has(v.id))).map(b => { const c = G.Village.center(b); const o = sn.cells.get(G.Urban.cellOf(c[0], c[1])); return o ? { b, val: o.value, cap: G.BDEF[b.type].housing, n: occ.get(b.id).length } : null; }).filter(Boolean).sort((a, b) => a.val - b.val || a.b.id - b.b.id);
    if (homes.length < 8) { tried.push(`${city.name}: menos de oito casas`); continue; }
    // (the middle and the top quarter over the houses moveUp itself counts: lived in by people of the town, not captives)
    const occ2 = new Map(); for (const v of S.villagers.values()) if (v.set === city.id && v.home && !v.captive) occ2.set(v.home, (occ2.get(v.home) || 0) + 1);
    const vals = [...S.buildings.values()].filter(b => b.set === city.id && b.built && housing(b) && b.type !== 'barraco' && !b.upgradeFrom && occ2.get(b.id) && ![...S.villagers.values()].some(v => v.home === b.id && v.set === city.id && !v.captive && (v.jail || v.aboard))).map(b => { const c = G.Village.center(b); const o = sn.cells.get(G.Urban.cellOf(c[0], c[1])); return o ? o.value : null; }).filter(x => x !== null).sort((a, b) => a - b);
    const mid = vals[vals.length >> 1], high = vals[Math.floor(vals.length * 0.75)];
    const noble = h => (occ.get(h.b.id) || []).some(v => v.grp === 'nobreza');
    const own = h => (occ.get(h.b.id) || []).some(v => v.id === h.b.dono && !v.captive) && !(occ.get(h.b.id) || []).some(v => S.avatar && S.avatar.id === v.id);
    // (every cheap house against every dear one, the widest gap first, as moveUp itself weighs them: in the Argos of the
    // generation 16 the cheapest house, of six, fitted in no dear one, and the pair the dear land would trade was further up)
    let cheap = null, dear = null;
    for (const c of homes) if (c.val < mid && !c.b.elite && own(c)) for (const h of homes) if (h.val >= high && h.cap >= c.n && c.cap >= h.n && !h.b.elite && !noble(h) && h.val - c.val > 9 && own(h) && (!dear || h.val - c.val > dear.val - cheap.val)) { cheap = c; dear = h; }
    if (dear) return { city, cheap, dear, tried };
    tried.push(`${city.name}: nenhuma casa de terra cara que sirva (o meio da terra a ${Math.round(mid)}, o quarto de cima a partir de ${Math.round(high)})`);
  }
  return { why: tried.join(' · ') || 'nenhuma cidade grande de moeda' };
}
// (the dear land's pair in the first ready world that has one, the metrópole first — the world found once, then reopened
// each time —: the metrópole of the generation 22 has none, its dear houses its elite's and its nobles', or let, or too
// small for the family of a cheap one, T-1130)
let dearW = null;
function dearStage() {
  const tried = [];
  for (const w of dearW ? [dearW] : ['metropole', 'mega', 'mundial', 'cidade']) {
    M.pronto(w); S = G.S; M.viver(2); S.time = 0.15; S.weather.storm = 0; set = S.settlements.get(set0); taken.clear();
    const pr = dearPair(); if (!pr.why) { dearW = w; pr.world = w; pr.tried = tried.concat(pr.tried || []); return pr; }
    tried.push(`${w}: ${pr.why}`);
  }
  return { why: tried.join(' · ') };
}
const dearOf = pr => (pr.world && pr.world !== 'metropole' ? `(${pr.world}) ` : '');
// (the sales of a house between two families from ledger line L0 on — the dear land's: the price from the house sold to the
// seller's new one —, each with what the house sold had cost its family as the price was paid: cAt, filled by onSale)
const isH = r => typeof r === 'string' && r[0] === 'h' && r[1] === ':';
const salesFrom = L0 => book(e => e[0] > L0 && e[8] === 'compra-casa' && e[5] === 'moedas' && isH(e[3]) && isH(e[4]));
// (and the cost of the house the buyer gave for it: gAt — none when the buyers rented the roof they leave, D-159: tAt, with
// that house's owner, lAt; as the price is paid the families have not moved yet, and the owner of a house given in trade
// still lives in it)
const saleWatch = () => { const cAt = new Map(), gAt = new Map(), tAt = new Map(), lAt = new Map(); const f = e => { if (e[8] === 'compra-casa' && e[5] === 'moedas' && isH(e[3]) && isH(e[4])) { const hl = S.buildings.get(+e[4].slice(2)); const o = hl && hl.dono ? S.villagers.get(hl.dono) : null; cAt.set(e[0], costOf(S.buildings.get(+e[3].slice(2)))); gAt.set(e[0], costOf(hl)); tAt.set(e[0], !(o && o.home === hl.id)); lAt.set(e[0], hl ? hl.dono || 0 : 0); } }; D.onMove.push(f); return { cAt, gAt, tAt, lAt, stop: () => D.onMove.splice(D.onMove.indexOf(f), 1) }; };
const fairPrice = c => Math.max(12, r2(c)); // (what the trade pays: at least the house's cost, and twelve — social.js)
// ---------------- h14: the dear land (social.js): a rich family buys the house of a plain family in the heart, each with its own, in the ledger
{
  // (the big towns of coin, the most people first: the first with a pair the dear land's own rules would trade — T-133)
  const pr = dearStage(); let info = pr.why || '', fine14 = false;
  if (!pr.why) {
    const { city, cheap, dear, tried } = pr;
    // (the test's hand: a rich family on cheap ground — with what the house it buys cost its family, L-236 —, a plain one on dear)
    setCoins('h:' + cheap.b.id, Math.max(40, fairPrice(costOf(dear.b)) + 28)); setCoins('h:' + dear.b.id, 5);
    D.make('h:' + dear.b.id, 'food', 3, { code: 'teste' });
    const before = coins('h:' + cheap.b.id) + coins('h:' + dear.b.id);
    const L0 = S.ledgerN;
    // (the two houses' coins change only by the ledger: the price passes between them, and the day may bring the families
    // other coin of their own — a rent, a sale: in the cidade of L-322 one of them got 1,1 that day, T-133)
    const R14 = ['h:' + cheap.b.id, 'h:' + dear.b.id]; const own14 = []; const on14 = e => { if (e[5] === 'moedas' && (R14.includes(e[3]) || R14.includes(e[4]))) own14.push(e); }; D.onMove.push(on14);
    const sw = saleWatch();
    nextDay();
    D.onMove.splice(D.onMove.indexOf(on14), 1); sw.stop();
    const net14 = r2(own14.reduce((a, e) => a + (R14.includes(e[4]) ? e[6] : 0) - (R14.includes(e[3]) ? e[6] : 0), 0));
    const price = salesFrom(L0)[0];
    const moves = book(e => e[0] > L0 && e[8] === 'mudança' && e[3][0] === 'h' && e[4][0] === 'h');
    const ours = price && ((price[3] === 'h:' + dear.b.id && price[4] === 'h:' + cheap.b.id));
    const after = coins('h:' + cheap.b.id) + coins('h:' + dear.b.id);
    // (the price: the house's cost to the family that had it as it was paid, and never less than twelve — L-236)
    const want = price ? fairPrice(sw.cAt.get(price[0]) || 0) : 0;
    fine14 = !!price && Math.abs(price[6] - want) < 1e-6 && moves.length >= 2 && (!ours || (Math.abs(before + net14 - after) < 0.02 && dear.b.dono && cheap.b.dono));
    info = (tried.length ? tried.join(' · ') + ' · ' : '') + `${dearOf(pr)}${city.name}: ` + (price ? `${ours ? 'a família rica da casa #' + cheap.b.id + ' (terra a ' + Math.round(cheap.val) + ') comprou a casa #' + dear.b.id + ' (terra a ' + Math.round(dear.val) + ')' : 'outra troca da terra cara aconteceu'}: o preço, ${price[6]} moedas (o justo: ${want}), pelo livro (${price[0]}); ${moves.length} mudanças no livro (${moves.slice(0, 4).map(e => `${e[6]} ${e[5]}`).join(', ')}); as moedas das duas casas ${ours ? `${r2(before)} → ${r2(after)} (pelo livro ${r2(before + net14)})` : '—'}; donos: ${ours ? `${(S.villagers.get(dear.b.dono) || {}).name} e ${(S.villagers.get(cheap.b.dono) || {}).name}` : '—'}` : `NENHUMA troca no dia (a casa #${cheap.b.id}, terra a ${Math.round(cheap.val)}, e a #${dear.b.id}, terra a ${Math.round(dear.val)})`);
  }
  ok('h14 a terra cara', fine14 && !bad().length, info);
}
// ---------------- h17: the dear land pays at least what the house cost the family that has it (L-236): the family that has
// just paid for its house keeps it, or is paid at least that; a trade at a fair price still comes, and each house then costs
// its new family what it paid; a let house is not its tenants' to sell, nor does the house of the god's body go into the
// trade; and the checker sees a house traded for less than it cost, and one sold by its tenants
{
  // (each part from the ready world again — the same town, the same pair —, and a day of the world. The test's hand: the plain
  // family on dear ground has just paid for its house — what G.Casa keeps of a house bought or raised, its materials and its
  // ground: what a house of its kind costs there, never less than 32 coins —; the rich family on cheap ground has coin(paid))
  const part = (coin, hand) => {
    const pr = dearStage(); if (pr.why) return { why: pr.why };
    const { city, cheap, dear } = pr; const paid = r2(Math.max(32, K.price(city, dear.b.type, [dear.b.x, dear.b.y])));
    dear.b.custo = paid; setCoins('h:' + cheap.b.id, r2(coin(paid))); setCoins('h:' + dear.b.id, 5);
    const x = hand ? hand(pr) : {};
    const dono0 = dear.b.dono, fam0 = residents(dear.b).map(v => v.id);
    const R = ['h:' + cheap.b.id, 'h:' + dear.b.id]; const flow = []; const onF = e => { if (e[5] === 'moedas' && (R.includes(e[3]) || R.includes(e[4]))) flow.push(e); };
    const c0 = coins(R[0]) + coins(R[1]); const L0 = S.ledgerN; const sw = saleWatch(); D.onMove.push(onF);
    nextDay();
    sw.stop(); D.onMove.splice(D.onMove.indexOf(onF), 1);
    if (x.undo) x.undo();
    const sales = salesFrom(L0); const ours = sales.find(e => e[3] === 'h:' + dear.b.id);
    const net = r2(flow.reduce((a, e) => a + (R.includes(e[4]) ? e[6] : 0) - (R.includes(e[3]) ? e[6] : 0), 0));
    const lar = QA.check().filter(q => q.sys === 'lar' && /L-236/.test(q.msg)).map(q => q.msg);
    const B = e => S.buildings.get(+e.slice(2));
    return { city, cheap, dear, paid, dono0, fam0, sales, ours, x, lar,
      // (every sale of the day at least the house's cost as it was paid, and twelve; then the house sold costs the buyer the
      // price and the house it gave, and the cheap one costs the seller nothing)
      fair: sales.every(e => e[6] + 0.01 >= fairPrice(sw.cAt.get(e[0]) || 0)),
      // (bought by a family that rented its roof: the house sold costs it the price alone, and the house it leaves is its
      // owner's as before)
      booked: sales.every(e => (sw.tAt.get(e[0]) ? Math.abs(costOf(B(e[3])) - r2(e[6])) < 0.01 : Math.abs(costOf(B(e[3])) - r2(e[6] + (sw.gAt.get(e[0]) || 0))) < 0.01 && !costOf(B(e[4])))),
      kept: dear.b.dono === dono0 && (S.villagers.get(dono0) || {}).home === dear.b.id,
      books: Math.abs(c0 + net - (coins(R[0]) + coins(R[1]))) < 0.02 };
  };
  const nm = id => { const v = S.villagers.get(id); return v ? v.name : '#' + id; };
  const saleTxt = q => (q.sales.length ? q.sales.map(e => `${e[3]} por ${e[6]}`).join(', ') : 'nenhuma');
  // (1) the rich family has one coin less than the house cost: the plain family keeps it — or another rich family pays it
  const a = part(p => p - 1); let ok1 = false, info1 = a.why || '';
  // (the checker, by the test's hand in the ledger: the old trade's twelve coins for the house just paid — and a let house
  // sold by its tenants — are seen; a sale at what the house cost is not)
  let seenLow = false, seenLet = false, quiet = false;
  if (!a.why) {
    ok1 = (a.ours ? a.ours[6] + 0.01 >= a.paid : a.kept) && a.fair && a.booked && !a.lar.length;
    info1 = `${a.city.name}: a casa #${a.dear.b.id} de ${nm(a.dono0)} custou ${a.paid} à família; a família rica da #${a.cheap.b.id} com ${r2(a.paid - 1)} → ${a.ours ? `vendida por ${a.ours[6]}` : a.kept ? 'a família ficou com ela' : 'a família NÃO ficou com ela, e NADA recebeu'}; as trocas do dia: ${saleTxt(a)}${a.fair ? '' : ' — ABAIXO DO CUSTO'}${a.booked ? '' : ' — o custo NÃO passou certo'}${a.lar.length ? ' — o verificador: ' + a.lar[0] : ''}`;
    const hd = a.dear.b, o = hd.dono; const lord = [...S.villagers.values()].find(v => v.set === a.city.id && v.age >= 30 && v.home && v.home !== hd.id && !v.captive);
    const sale = n => { setCoins('h:' + hd.id, n + 1); D.move('h:' + hd.id, 'h:' + a.cheap.b.id, 'moedas', n, { code: 'compra-casa', by: o }); return QA.check().filter(q => q.sys === 'lar' && /L-236/.test(q.msg) && q.msg.includes('#' + hd.id + ':')).map(q => q.msg); };
    hd.custo = a.paid; seenLow = sale(12).some(m => /menos do que tinha custado/.test(m));
    if (lord) { hd.dono = lord.id; hd.custo = 0; seenLet = sale(12).some(m => /sem ser do dono/.test(m)); hd.dono = o; }
    hd.custo = a.paid; quiet = !sale(a.paid).length;
    info1 += `; o verificador: a venda por 12 ${seenLow ? 'vista' : 'NÃO vista'}, a dos inquilinos ${seenLet ? 'vista' : lord ? 'NÃO vista' : '(ninguém de fora para ser o dono)'}, a pelo custo ${quiet ? 'calada' : 'ACUSADA'}`;
  }
  ok('h17 a terra cara paga o que a casa custou (1: falta dinheiro)', ok1 && seenLow && seenLet && quiet && !bad().length, info1);
  // (2) the rich family has the cost and more: a trade comes, at a fair price — ours, or another the day found better: the dear
  // house bought by another rich family, on land cheaper still — the day weighs every rich family against every plain one and
  // takes the widest gap (social.js moveUp): in the Roma of the generation 18 the family of the #27900, rich on cheaper land than
  // the test's, bought it, and the test asked for its own buyer, T-618 —; then the family that sold lives in the house of the one
  // that bought, whoever it is
  const b2 = part(p => p + 6); let ok2 = false, info2 = b2.why || '';
  if (!b2.why) {
    const o2 = b2.ours, to = o2 ? +o2[4].slice(2) : 0; const went = b2.fam0.every(id => !S.villagers.has(id) || S.villagers.get(id).home === to);
    const buyer = !o2 ? '' : to === b2.cheap.b.id ? 'comprou-a' : `a família da #${to}, rica em terra mais barata ainda, comprou-a`;
    ok2 = b2.sales.length >= 1 && b2.fair && b2.booked && !b2.lar.length && (!o2 || (Math.abs(o2[6] - fairPrice(b2.paid)) < 1e-6 && b2.books && went));
    info2 = `${b2.city.name}: a casa #${b2.dear.b.id} custou ${b2.paid}; a família rica da #${b2.cheap.b.id} com ${r2(b2.paid + 6)} → ${o2 ? `${buyer} por ${o2[6]} (livro ${o2[0]}); a família que vendeu mora ${went ? `na casa de quem comprou (#${to})` : `NÃO na casa de quem comprou (#${to})`}; o custo agora: #${b2.dear.b.id} ${costOf(b2.dear.b)}, #${to} ${costOf(S.buildings.get(to))}; as moedas da casa vendida ${b2.books ? 'pelo livro' : 'FORA DO LIVRO'}` : 'outra troca'}; as trocas do dia: ${saleTxt(b2)}${b2.fair ? '' : ' — ABAIXO DO CUSTO'}${b2.booked ? '' : ' — o custo NÃO passou certo'}${b2.lar.length ? ' — o verificador: ' + b2.lar[0] : ''}`;
  }
  ok('h17 a terra cara paga o que a casa custou (2: a troca justa)', ok2 && !bad().length, info2);
  // (3) a let house: its owner lives in another — the test's hand gives the dear one to someone of the town who lives
  // elsewhere —: its tenants do not sell it, though the rich family has coin enough
  const c = part(p => p + 6, pr => { const lord = [...S.villagers.values()].find(v => v.set === pr.city.id && v.age >= 30 && v.home && v.home !== pr.dear.b.id && v.home !== pr.cheap.b.id && !v.captive && !taken.has(v.id)); if (lord) pr.dear.b.dono = lord.id; return { lord }; });
  let ok3 = false, info3 = c.why || '';
  if (!c.why) {
    ok3 = !!c.x.lord && !c.ours && c.dear.b.dono === c.x.lord.id && c.fair && !c.lar.length;
    info3 = c.x.lord ? `${c.city.name}: a casa #${c.dear.b.id}, de ${c.x.lord.name} (mora na #${c.x.lord.home}), alugada à família de lá → ${c.ours ? `os inquilinos a VENDERAM por ${c.ours[6]}` : 'ficou de fora da troca'}; dona: ${nm(c.dear.b.dono)}; as trocas do dia: ${saleTxt(c)}${c.lar.length ? ' — o verificador: ' + c.lar[0] : ''}` : 'ninguém de fora para ser o dono';
  }
  ok('h17 a terra cara paga o que a casa custou (3: a casa de aluguel)', ok3 && !bad().length, info3);
  // (4) the god's body lives in the dear house: the player's house is not traded
  const d = part(p => p + 6, pr => { const v = residents(pr.dear.b).filter(o => o.age >= 16).sort((p1, q1) => p1.id - q1.id).find(o => G.Possess.can(o).ok); if (!v || !G.Possess.take(v).ok) return {}; return { body: v, undo: () => G.Possess.release('deus') }; });
  let ok4 = false, info4 = d.why || '';
  if (!d.why) {
    ok4 = !!d.x.body && !d.ours && d.kept && (S.villagers.get(d.x.body.id) || {}).home === d.dear.b.id && d.fair && !d.lar.length;
    info4 = d.x.body ? `${d.city.name}: o deus vivendo ${d.x.body.name}, da casa #${d.dear.b.id} → ${d.ours ? `a casa VENDIDA por ${d.ours[6]}` : 'a casa ficou de fora da troca'}; ${d.x.body.name} mora ${(S.villagers.get(d.x.body.id) || {}).home === d.dear.b.id ? 'nela' : 'NOUTRA'}; as trocas do dia: ${saleTxt(d)}` : 'ninguém da casa que o deus pudesse viver';
  }
  ok('h17 a terra cara paga o que a casa custou (4: a casa do corpo)', ok4 && !bad().length, info4);
}
// ---------------- h19: the family of standing that rents its roof buys the dear house too (D-159): it has no house to give
// in trade — the family that sells goes to live in the house it leaves, as tenants of that house's owner (the lease made as
// they move in); when it is the owner's kin it lives there for nothing, as the house's rule has it, and its life does not
// say «de aluguel»
{
  const kinOf = (o, v) => o.id === v.id || o.id === v.partner || o.mother === v.id || o.father === v.id || v.mother === o.id || v.father === o.id || (!!o.mother && v.mother === o.mother) || (!!o.father && v.father === o.father);
  const B = ref => S.buildings.get(+ref.slice(2));
  // (the town as h14 has it: a rich family on cheap ground, a plain one that owns its house on dear ground; and a day)
  const stage = () => { const pr = dearStage(); if (pr.why) return pr; setCoins('h:' + pr.cheap.b.id, Math.max(40, fairPrice(costOf(pr.dear.b)) + 28)); setCoins('h:' + pr.dear.b.id, 5); return pr; };
  // (a trade of the day, as the day ends: who owns what, what it cost, and how the sellers live in the house the buyers left)
  const judge = (sale, sw) => {
    const hs = B(sale[3]), hl = B(sale[4]); const buyers = residents(hs), sellers = residents(hl); const o = S.villagers.get(hl.dono);
    const ten = !!sw.tAt.get(sale[0]), owner = buyers.some(v => v.id === hs.dono), stays = hl.dono === sw.lAt.get(sale[0]) && !sellers.some(v => v.id === hl.dono);
    const kin = !!o && sellers.some(v => kinOf(o, v)), rents = sellers.some(v => v.age >= 16 && K.tenant(v, hl));
    const cost = Math.abs(costOf(hs) - r2(sale[6])) < 0.01, fair = sale[6] + 0.01 >= fairPrice(sw.cAt.get(sale[0]) || 0);
    const said = re => sellers.some(v => (v.bio || []).some(b2 => re.test(String(b2[2]))));
    const told = said(/^Vendeu a casa/), toldRent = said(/foi morar de aluguel/);
    // (the house left is its owner's as before, and costs that owner what it had cost: 21, by the test's hand)
    const lcost = Math.abs(costOf(hl) - 21) < 0.01;
    const fine = ten && buyers.length > 0 && sellers.length > 0 && owner && stays && lcost && cost && fair && told && (kin ? !rents && !hl.aluga && !toldRent : rents && toldRent);
    return { fine, ten, rents, kin, txt: !ten ? `a casa #${hs.id} foi comprada por uma família DONA da casa que deixou (#${hl.id})` : `a família que morava de aluguel na casa #${hl.id} comprou a casa #${hs.id} por ${sale[6]} moedas (custava ${r2(sw.cAt.get(sale[0]) || 0)} à família que a tinha): ${owner ? 'é a dona dela' : 'NÃO é a dona dela'}, e ela lhe custou ${costOf(hs)}; a casa que deixou ${stays ? `segue de ${o ? o.name : '?'}` : 'MUDOU de dono'}${lcost ? '' : ` (e o que ela custou ao dono MUDOU: ${costOf(hl)}, não 21)`}, e a família que vendeu ${!sellers.length ? 'NÃO mora nela' : kin ? `é parente do dono e mora nela ${rents || hl.aluga ? 'PAGANDO aluguel' : 'sem aluguel'}, e a vida dela ${toldRent ? 'DIZ' : 'não diz'} «de aluguel»` : `${rents ? 'mora nela de aluguel' : 'NÃO mora nela de aluguel'}, e a vida dela ${toldRent ? 'diz' : 'NÃO diz'}`}` };
  };
  // (who buys that day, left to itself: the day takes the widest step up among all the rich of the town — the house that
  // family lives in is the one the test's hand lets, and the house it buys the one whose family goes to live there)
  let pr = stage(), info19 = pr.why || '', fine19 = false;
  if (!pr.why) {
    const L00 = S.ledgerN; nextDay(); const s0 = salesFrom(L00)[0];
    if (!s0) info19 = `${pr.city.name}: NENHUMA troca da terra cara no dia`;
    else {
      const idL = +s0[4].slice(2), idS = +s0[3].slice(2);
      // (a day with the house the buyers live in owned by `pick`'s choice — someone who lives elsewhere, the lease made by the
      // house's own port)
      const part = pick => {
        const q = stage(); if (q.why) return { txt: q.why };
        const hl = S.buildings.get(idL), hs = S.buildings.get(idS); if (!hl || !hs) return { txt: 'as casas do caso não existem mais' };
        const lord = pick(hl, hs, q.city); if (!lord) return { none: true };
        hl.dono = lord.id; hl.custo = 21; K.lease(hl, true);
        const let0 = !!K.landlord(hl) && residents(hl).some(v => K.tenant(v, hl));
        const L0 = S.ledgerN, sw = saleWatch(); nextDay(); sw.stop();
        const sale = salesFrom(L0).find(e => e[3] === 'h:' + idS && e[4] === 'h:' + idL);
        const lar = QA.check().filter(q2 => q2.sys === 'lar' && /L-236/.test(q2.msg)).map(q2 => q2.msg);
        if (!sale) return { txt: `a casa #${idL}, de ${lord.name} (mora na #${lord.home}), alugada (${let0 ? 'o aluguel feito' : 'SEM aluguel'}): a família dela NÃO comprou a casa #${idS} no dia (as trocas: ${salesFrom(L0).map(e => `${e[3]} por ${e[6]}`).join(', ') || 'nenhuma'})` };
        const c = judge(sale, sw); c.fine = c.fine && let0 && !lar.length; c.txt += lar.length ? ' — o verificador: ' + lar[0] : ''; return c;
      };
      const free = (v, hl, hs) => v.age >= 30 && v.home && v.home !== hl.id && v.home !== hs.id && !v.captive && !v.jail && !v.aboard && !taken.has(v.id);
      const all = () => [...S.villagers.values()].sort((x, y) => x.id - y.id);
      // (1) the owner kin of neither family: the family that sold rents the house
      // (of the town, or else of another: Birka of today has nobody of thirty who is of neither family's blood and lives in a third house, T-2735)
      const fora = (hl, hs, city) => all().filter(v => free(v, hl, hs) && ![...residents(hl), ...residents(hs)].some(o => kinOf(o, v))).sort((x, y) => (y.set === city.id) - (x.set === city.id) || x.id - y.id)[0];
      const a = part(fora);
      // (2) the owner kin of the family that sells — a father, a mother, a brother who lives elsewhere —: it lives there for nothing
      const k = part((hl, hs) => all().find(v => free(v, hl, hs) && residents(hs).some(o => kinOf(o, v)) && !residents(hl).some(o => kinOf(o, v))));
      fine19 = !!a.fine && a.rents && !a.kin && (k.none || (!!k.fine && k.kin));
      info19 = `${pr.city.name}: (1) o dono sem parentesco: ${a.none ? 'ninguém de fora para ser o dono' : a.txt}; (2) o dono parente de quem vende: ${k.none ? '(ninguém da família que vende mora noutra casa: o caso não se faz neste mundo)' : k.txt}`;
    }
  }
  ok('h19 quem mora de aluguel também compra a casa cara', fine19 && !bad().length, info19);
}
// ---------------- h10: the skip: the work ends and the family moves in
{
  reload();
  const v = readyCouple(); let info = 'nenhum casal para o caso em nenhuma cidade de moeda', fine10 = false;
  if (v) {
    const w = readyTown(); const h = S.buildings.get(v.home); setCoins('h:' + h.id, (K.price(set, 'sobrado') + 4) * 3);
    K.order(v);
    const b = K.waiting(v); const paid10 = b && b.encomenda ? b.encomenda.paid : 0;
    // (two years of the skip, and a year more at a time while the work stands unfinished — a war in the middle holds the
    // builders —, up to five; the people's stone and wood kept by the god's hand, T-202)
    if (b) {
      // (the family's move, seen when the house stands — act-casa.js moves it as the work is finished —: in the years of a city
      // after it, the dear land may send it on, social.js moveUp — a rich family of cheap ground bought the new sobrado from
      // Citlali's the next morning —, T-139)
      let movedIn = false; const c0 = G.Village.completeBuilding;
      G.Village.completeBuilding = function (x) { const r = c0.apply(this, arguments); if (x && x.id === b.id) movedIn = movedIn || (G.S.villagers.get(v.id) || {}).home === b.id; return r; };
      // (and when the dear land buys the new house, it pays at least what the family paid for it — L-236: Citlali's sobrado
      // went for twelve coins)
      const sold10 = []; const on10 = e => { if (e[8] === 'compra-casa' && e[5] === 'moedas' && e[3] === 'h:' + b.id && isH(e[4])) sold10.push(e[6]); };
      let y = 2;
      D.onMove.push(on10);
      try { skipFed(2); for (; y < 5 && !b.built && S.buildings.has(b.id) && b.encomenda; y++) skipFed(1); } finally { G.Village.completeBuilding = c0; D.onMove.splice(D.onMove.indexOf(on10), 1); }
      // (a house finished and lived in that the city is already raising further — a house to a sobrado: built again from
      // the ground of the old one — is a work that ended; in a world changed by L-201 the skip ended on it at 72%, T-111)
      const up = !b.built && !!b.upgradeFrom && !b.encomenda;
      const now = S.buildings.get(v.home);
      fine10 = (b.built || up) && (v.home === b.id || movedIn) && !b.encomenda && sold10.every(n => n + 0.01 >= paid10);
      info = `um salto de ${y} anos: a obra #${b.id} ${b.built ? 'terminou' : up ? `terminou, e a cidade já a aumenta (${G.Village.buildName(b).toLowerCase()}, ${Math.round((b.progress || 0) * 100)}%)` : S.buildings.has(b.id) ? `NÃO terminou (${Math.round((b.progress || 0) * 100)}%)` : 'SUMIU'} e ${v.name} ${v.home === b.id ? 'mora nela' : movedIn ? `mudou para ela quando ficou pronta (agora mora em ${now ? now.type + '#' + now.id : 'nenhuma casa'})` : 'NÃO mudou'}${sold10.length ? `; a terra cara comprou a casa nova por ${sold10.join(', ')} (a família pagou ${paid10})${sold10.every(n => n + 0.01 >= paid10) ? '' : ' — MENOS do que pagou'}` : ''}${warNote(w)}`;
    }
    else info = `${v.name}: nenhuma obra encomendada`;
  }
  ok('h10 o salto', fine10 && !bad().length && M.limpo(), caseTown() + info);
  set = S.settlements.get(set0) || set;
}
// ---------------- h16: what is left of a house — the ruin of one that fell, or of one in a town left to the wind — keeps the
// owner it had, and is no one's to inherit: with the owner gone, it is nobody's (L-304)
{
  reload();
  const her = () => QA.check().filter(q => /a herança não passou/.test(q.msg)).map(q => q.msg);
  const h = [...S.buildings.values()].filter(b => housing(b) && b.built && b.dono && S.villagers.has(b.dono)).sort((a, b) => a.id - b.id)[0];
  let info = 'nenhuma casa com dono', fine16 = false;
  if (h) {
    // (1) a house that falls — its owner alive —, and then the owner dies
    const o = S.villagers.get(h.dono);
    G.Village.destroyBuilding(h, 'fire'); const kept = h.dono === o.id;
    G.Village.kill(o, 'teste');
    const m1 = her().filter(m => m.includes('#' + h.id + ':'));
    // (2) a town left to the wind — its people moved to another town of the same people, the owner of one of its houses
    // with them (the test's hand) —, and then the owner dies
    let m2 = null, b2 = null, o2 = null;
    for (const s of [...S.settlements.values()].sort((a, c) => G.Village.pop(a.id) - G.Village.pop(c.id) || a.id - c.id)) {
      const to = [...S.settlements.values()].find(x => x.id !== s.id && x.fac === s.fac); if (!to) continue;
      b2 = [...S.buildings.values()].filter(b => b.set === s.id && housing(b) && b.built && b.dono && S.villagers.has(b.dono)).sort((a, c) => a.id - c.id)[0]; if (!b2) continue;
      o2 = S.villagers.get(b2.dono);
      for (const v of S.villagers.values()) if (v.set === s.id) { G.Vg.endTask(v); v.set = to.id; const hh = S.buildings.get(v.home); if (hh && hh.set === s.id) v.home = 0; }
      G.Village.abandon(s); G.Village.kill(o2, 'teste');
      m2 = her().filter(m => m.includes('#' + b2.id + ':'));
      break;
    }
    fine16 = kept && h.type === 'ruin' && !h.dono && !m1.length && !!b2 && b2.type === 'ruin' && !b2.dono && !!m2 && !m2.length;
    info = `a ${h.origType}#${h.id} de ${o.name} pegou fogo (a ruína guardou o dono: ${kept ? 'sim' : 'não'}); ${o.name} morreu: a ruína ${h.dono ? 'AINDA DE #' + h.dono : 'sem dono'}${m1.length ? ' — ' + m1[0] : ''}; ${b2 ? `a cidade da ${b2.origType}#${b2.id} abandonada, ${o2.name} morreu: a ruína ${b2.dono ? 'AINDA DE #' + b2.dono : 'sem dono'}${m2 && m2.length ? ' — ' + m2[0] : ''}` : 'NENHUMA cidade com uma casa de dono para abandonar'}`;
  }
  ok('h16 a ruína sem dono', fine16 && !bad().length, info);
}
// ---------------- h9: a people without coin: the people raise it with what they have
{
  // (a world with a people without coin: the «cidade», or, with none there — its four peoples knew the coin by day 16 in the
  // generation 15: «nenhuma cidade sem moeda» —, a new world by the game's own door, its peoples born without it and held so
  // while the case runs: M.semMoeda, D-143, T-527)
  const W9 = M.semMoeda('cidade'); S = G.S; G.inSim = Math.max(G.inSim, 1); taken.clear();
  // (the biggest town of a people without coin — or, when it has nobody left to make a couple of, the next one: in the cidade
  // grown by L-322 the single men of Argos all own the house they live in, T-134)
  const noCoin = [...S.settlements.values()].filter(s => !E.coinage(s.fac)).sort((a, b) => G.Village.pop(b.id) - G.Village.pop(a.id) || a.id - b.id);
  set = noCoin[0];
  let info = 'nenhuma cidade sem moeda', fine9 = false;
  let v = null; for (const tw of noCoin) { v = couple(tw); if (v) { set = tw; break; } }
  // (or, when none of its towns has anyone to make a couple of — in the cidade of the generation 10 nobody of 18 to 50 is
  // single —, the family the town's day asks first, of a house too full for its beds: the people raise it a house the same
  // way, T-320)
  const asked = tw => { const q = K.queue(tw).find(e => !A.isBody(e[0]) && !K.waiting(e[0])); return q ? q[0] : null; };
  if (!v) for (const tw of noCoin) { v = asked(tw); if (v) { set = tw; break; } }
  const why9 = v ? K.need(v) : '';
  if (set) {
    const f = G.Fac.get(set.fac); for (const k of ['wood', 'stone']) if ((f.stock[k] || 0) < 60) D.make('f:' + f.id, k, 60, { code: 'teste', part: true });
    if (v) {
      // (the builders free — the town's other orders finished: the world raises two at a time — and wood and stone for the
      // house the family needs, a sobrado for seven; then the family's decision, now, as h7's: the town's day takes the most
      // urgent family first, and in an older world two others took the builders before this one's turn, T-111)
      clearWay(v);
      const def = G.BDEF[K.plan(v, null, set, null, K.need(v)).type];
      for (const k in def.cost) { const want = def.cost[k] * 1.5 + 10; if ((f.stock[k] || 0) < want) D.make('f:' + f.id, k, want - (f.stock[k] || 0), { code: 'teste', part: true }); }
      const L0 = S.ledgerN; const h0 = v.home;
      const r = K.order(v);
      // (the people raise one — or give the empty one it has: in a people without coin, nothing is paid)
      const b = K.waiting(v) || (v.home !== h0 ? S.buildings.get(v.home) : null);
      const paid = book(e => e[0] > L0 && e[5] === 'moedas' && (e[8] === 'obra-casa' || e[8] === 'compra-casa' || e[8] === 'aluguel')).length;
      fine9 = !!r.ok && !!b && !paid && b.dono === v.id;
      info = `${set.name} (sem moeda${W9.novo ? ", num mundo novo" : ""}): ${v.name} (${why9 === 'casal' ? 'o casal na casa cheia' : `a família que o dia da cidade pergunta: ${why9}`}) ${b ? (b.built ? `recebeu do povo a casa vazia #${b.id}` : `pediu ao povo, e o povo pôs ${G.Village.buildName(b).toLowerCase()} em ${b.x},${b.y}`) : 'NÃO conseguiu casa: ' + (r.why || JSON.stringify(r))}; moedas pagas: ${paid}`;
    } else info = `${noCoin.map(s => s.name).join(', ')}${W9.novo ? ' (num mundo novo)' : ''}: nenhum casal numa casa cheia, nem família que o dia da cidade pergunte`;
  }
  W9.solta();
  ok('h9 um povo sem moeda', fine9 && !bad().length, info);
}
// ---------------- h18: the town's day leaves the house of the body's family to the body, whoever of its grown ones heads it in
// the day's queue (L-452: with the partner at the head, the day rented, bought or raised for the family and moved the body)
{
  reload(); G.inSim = Math.max(G.inSim, 1);
  // (a family the day asks — the only one it asks of its house —, with a partner at home who can be lived: the body is the
  // partner, not the head the queue names; the first such family of the towns of coin, in their order)
  const ref = o => (o.home && G.Village.livable(S.buildings.get(o.home)) ? 'h:' + o.home : 'p:' + o.id);
  let t18 = null, head = null, body = null, why18 = '';
  for (const tw of [...S.settlements.values()].filter(s => E.coinage(s.fac)).sort((a, b) => a.id - b.id)) {
    const q = K.queue(tw);
    // (and a house of that family alone: the pot of a house is of all who live in it, and another family under the same roof —
    // the owner's, rich, in the Argos of the generation 28 — orders its own house with it on the same day: 25 coins of the pot
    // went to the rich owner's work, «as moedas da casa mexidas», a decision of that family, not of the body's, T-1235)
    const alone = h => { const fam = new Set(K.family(h).map(o => o.id)); return [...S.villagers.values()].every(o => o.home !== h.home || fam.has(o.id)); };
    for (const [h, w] of q) { const p = S.villagers.get(h.partner); if (h.home && p && p.home === h.home && !K.waiting(h) && !K.gaveUp(h) && q.filter(e => e[0].home === h.home).length === 1 && alone(h) && G.Possess.can(p).ok) { t18 = tw; head = h; body = p; why18 = w; break; } }
    if (t18) break;
  }
  let info = 'nenhuma família da fila do dia com o par em casa para viver', fine18 = false;
  if (t18) {
    // (the test's hand: the builders free, no empty house of the people, the family with the coins for one of its own — a good
    // year — and the town's other families in need with none — a poor one —: the day can decide only for this one)
    set = t18; clearWay(head);
    for (const [o] of K.queue(t18)) if (o !== head) setCoins(ref(o), 0);
    setCoins(ref(head), 200);
    const home0 = head.home, c0 = coins(ref(head));
    const what = () => { const w = K.waiting(head); return w ? `mandou levantar ${G.Village.buildName(w).toLowerCase().replace(/ \(obra\)$/, '')} #${w.id}` : head.home !== home0 ? `mudou para a casa #${head.home}` : ''; };
    const took = G.Possess.take(body);
    // (the rent of the day is owed, not decided: a family that pays one pays it with the god's body in it too — «as moedas da casa mexidas», T-2734)
    const L18 = S.ledgerN; K.day(t18); const renda = book(e => e[0] > L18 && e[3] === ref(head) && e[5] === 'moedas' && e[8] === 'aluguel').reduce((t, e) => t + e[6], 0);
    const withBody = what(); const kept = !withBody && body.home === home0 && Math.abs(coins(ref(head)) + renda - c0) < 0.01;
    if (took.ok) G.Possess.release('deus');
    // (the god's view back: the same day decides for the family — the case would show nothing if it did not)
    K.day(t18); const without = what();
    fine18 = !!took.ok && kept && !!without;
    info = `${t18.name}: a família de ${head.name} #${head.id} (a cabeça na fila do dia: ${why18}), o corpo ${body.name} #${body.id}, o par${took.ok ? '' : ' (NÃO tomado: ' + took.why + ')'}: com o corpo, o dia ${kept ? 'deixou a casa da família ao corpo' : `DECIDIU por ela: ${withBody || 'as moedas da casa mexidas'}${body.home !== home0 ? ', e o corpo mudou de casa' : ''}`}; sem o corpo, o mesmo dia ${without || 'NÃO decidiu (o caso não mostra nada)'}`;
  }
  ok('h18 o dia da cidade deixa a casa da família do corpo ao corpo, mesmo com o par à frente na fila (L-452)', fine18 && !bad().length, info);
}
const e = M.erros();
ok('limpo', M.limpo() && !bad().length, M.limpo() ? 'sem erro de módulo nem aviso no console' : `erros de módulo ${JSON.stringify(e.mod)}; console: ${e.console.slice(0, 3).join(' | ')}`);
console.log(fails.length ? `CASA: FALHOU (${fails.join(', ')})` : 'CASA: ok');
process.exit(fails.length ? 1 : 0);
