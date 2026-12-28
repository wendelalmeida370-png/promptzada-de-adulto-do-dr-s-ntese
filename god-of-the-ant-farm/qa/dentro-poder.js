// dentro-poder: a decoração e a luz do poder (a frente A3 da I-2 — D-1100 a D-1109; regras 590 a 599): o que um palácio mostra por
// dentro é o que o povo tem e vive AGORA, cada coisa com a sua causa. Em Node, sem placa, no mundo da vitrine (os palácios dos seis povos):
//   a1 puro: o within e o plano iguais duas vezes; nenhum sorteio; o armazém, a gente e as guerras como estavam
//   a2 o tesouro é o do povo: cada bem à vista só com o bem no armazém (a parte da casa entre as sedes), as moedas na forma do dinheiro do
//      povo, nenhuma num povo que troca; a mão do deus leva tudo — as prateleiras vazias —, e devolve
//   a3 o gabinete: tantos escritos quantos os anos e os atos; quem não escreve conta em varas e nós, com a faca ao lado
//   a4 as armas do armeiro: tantas quantas a parte da casa no armazém; nenhuma sem armas
//   a5 a guarda, a gente do serviço, os filhos: o manto, a trouxa, a caneca e o brinquedo de quem está lá — e, com a pessoa morta no
//      meio, nem eles; o catre vazio com a manta dobrada
//   a6 a cozinha: o que pende e o que está na tábua pela comida da casa e pelo que o povo planta e cria (na terra do milho, nem alho nem
//      porco: pimentas em fio, a carne em tiras); sem comida, nada
//   a7 os estandartes dos vencidos: só de uma guerra acabada e vencida por este povo, na cor do vencido; a perdida, a de agora e a paz
//      sem vencedor, nenhum
//   a8 a festa e o luto: as guirlandas só com a festa da cidade (de flores; no frio, de ramos, e só com lenha), o pano escuro no luto
//   a9 a embaixada: o que ela trouxe, no chão diante de quem governa, enquanto é ouvida (P.deliver) — com um save no meio —, e depois não
//  a10 o banquete pela mão da prova (P.banquete): a mesa posta só com ele; antes e depois, nada nas mesas e a louça no aparador
//  a11 a luz: nenhuma sala do palácio às escuras com alguém acordado de noite; ninguém acordado, nenhuma acesa; sem o que queimar, nenhuma
//  a12 o desenho: uma malha por cômodo, ≤ 25 mil triângulos e ≤ 10 desenhos cada um — com o armazém cheio, a festa, a embaixada e o
//      banquete, contados também os gêmeos nobres dos pacotes (js/nobre-bens*.js) —; o mundo igual não refaz nada, e uma moeda a menos
//      refaz só o tesouro
//  a13 o save no meio de tudo: o mesmo plano; o prédio que cai e a cidade tomada (o tesouro é o de quem a tem agora)
//  a14 a leitura barata: o within de um palácio no mega, medido (< 1 ms na máquina livre)
//   node qa/dentro-poder.js            ONLY=a1,a2 …
'use strict';
const path = require('path'), fs = require('fs');
const T = require('./visual/tres-node.js'); const { G, M, THREE } = T.load({ extra: ['qa/dentro-inv.js'] }); const QA = globalThis.QA || window.QA;
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean); const want = k => !ONLY.length || ONLY.includes(k);
M.pronto('vitrine');
const D = G.Dentro3D, At = G.Atmos, P = G.DentroPoder, Sp = G.Space, Dp = G.Depot, S = () => G.S;
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | dentro-poder ${name} | ${info}`); if (!c) fails.push(name); return c; };
const plan = b => Sp.planNow(b), fresh = () => At.flush(), fac = b => G.Fac.ofSet(b.set); const deus = fn => { G.inSim++; try { return fn(); } finally { G.inSim--; } };
const pals = () => [...S().buildings.values()].filter(b => b.built && b.type === 'palacio' && plan(b) && plan(b).ok).sort((a, c) => a.id - c.id); const povo = b => b.style || 'classico';
const W = b => { fresh(); return At.within(b); }, coisas = b => { fresh(); return D.plan(b, plan(b), true).list; }; const fnDe = (b, t) => { const p = plan(b), m = p.rooms.find(q => (q.lv || 0) === t.lv && t.x >= q.r[0] - 0.02 && t.x <= q.r[2] + 0.02 && t.z >= q.r[1] - 0.02 && t.z <= q.r[3] + 0.02); return m ? m.fn : '?'; };
const limpo = L => QA.dentro(L).map(q => q[1]);
// (the store of a people set by the god's hand, and as it was given back)
const BENS = ['moedas', ...Object.keys(P.TESOURO)];
function poe(f, L) { const era = {}; deus(() => { for (const k in L) { const n = era[k] = Dp.get('f:' + f.id, k), q = L[k] - n; if (q > 0) Dp.make('f:' + f.id, k, q, { code: 'prova' }); else if (q < 0) Dp.use('f:' + f.id, k, -q, { code: 'prova' }); } }); fresh(); return era; }
const CHEIO = { moedas: 900, ouro: 24, cobre: 60, estanho: 30, joias: 9, plumas: 8, incenso: 6, cacau: 20, perolas: 3, marfim: 4, seda: 3, tecido: 40, armas: 40 };
const livres = () => [...S().villagers.values()].filter(v => v.age >= 18 && !v.aboard && !v.jail && !v.captive && !v.inside);
if (!pals().length) { console.log('FALHOU: a vitrine sem palácios'); process.exit(1); }

if (want('a1')) {
  const bad = []; const foto = () => JSON.stringify([S().rng, [...S().factions.values()].map(f => f.stock), [...S().villagers.values()].map(v => [v.id, v.inside, v.home, v.job, v.role]), S().wz, S().nextId]); let n = 0; const r0 = foto(); let vr = 0; const VR = G.VR; G.VR = function () { vr++; return VR.apply(this, arguments); };
  for (const b of pals()) { const a = JSON.stringify(W(b)), c = JSON.stringify(W(b)); if (a !== c) bad.push(`${povo(b)}: dois within diferentes`); const x = JSON.stringify(coisas(b)), y = JSON.stringify(coisas(b)); if (x !== y) bad.push(`${povo(b)}: dois planos diferentes`); n += JSON.parse(x).length; }
  G.VR = VR; if (foto() !== r0) bad.push('o mundo mudou'); if (vr) bad.push(`${vr} sorteios do olhar`); const E = Object.keys(At.withinErr || {}); if (E.length) bad.push('campos não declarados: ' + E.join(' ')); const q = limpo(pals()); if (q.length) bad.push(q.slice(0, 3).join(' | '));
  ok('a1 puro: o mesmo within e o mesmo plano, nenhum sorteio, o mundo como estava, o verificador limpo', !bad.length, `${pals().length} palácios, ${n} coisas${bad.length ? ' — ' + bad.join('; ') : ''}`);
}

if (want('a2')) {
  const bad = [], info = []; const FORMA = { disco: 'disco', anel: 'anel', barra: 'barra', grao: 'grao' };
  for (const b of pals()) { const f = fac(b), era = poe(f, CHEIO), w = W(b).poder, L = coisas(b).filter(t => t.bem && fnDe(b, t) === 'tesouro'), c = povo(b); const M0 = G.Moeda.de(f);
    if (!w) { bad.push(`${c}: sem o registro`); continue; } const sedes = [...S().buildings.values()].filter(q => q.built && ['palacio', 'paco', 'grande_palacio', 'palacio_colossal'].includes(q.type) && G.Fac.ofSet(q.set) === f).length; if (w.parte !== sedes) bad.push(`${c}: a parte de ${w.parte} sedes, e são ${sedes}`);
    for (const q of w.tes) if (Math.floor(CHEIO[q.k] / sedes) < 1) bad.push(`${c}: ${q.k} à vista sem a parte da casa`);
    const din = L.filter(t => t.bem === 'moedas'); if (M0.troca ? din.length : !din.length) bad.push(`${c}: ${din.length} coisa(s) de dinheiro num povo que ${M0.troca ? 'troca' : 'tem moeda'}`); const montes = din.map(t => t.k).filter(k => /^moedas-/.test(k)); if (!M0.troca && montes.some(k => { const m = /^moedas-(\w+)-/.exec(k); return m && m[1] !== FORMA[M0.forma] && !(M0.forma === 'barra' && m[1] === 'fio'); })) bad.push(`${c}: ${montes.join(' ')} para a moeda «${M0.forma}»`);
    const q0 = limpo([b]); if (q0.length) bad.push(`${c}: ${q0.slice(0, 2).join(' | ')}`);
    poe(f, Object.fromEntries(BENS.map(k => [k, 0]))); const nada = coisas(b).filter(t => t.bem); if (nada.length) bad.push(`${c}: o armazém vazio, e ainda ${nada.map(t => t.k).join(' ')}`); const lz = coisas(b).filter(t => fnDe(b, t) === 'tesouro' && !('lit' in t) && t.k !== 'suporte'); if (lz.length) bad.push(`${c}: o tesouro vazio com ${lz.map(t => t.k).join(' ')}`);
    poe(f, Object.assign({}, CHEIO, { moedas: 40 })); const pouco = coisas(b).filter(t => t.bem === 'moedas').length; if (!M0.troca && !(pouco > 0 && pouco < din.length)) bad.push(`${c}: 900 moedas ${din.length} coisas, 40 moedas ${pouco}`); poe(f, era); info.push(`${c} ${M0.troca ? 'troca' : M0.plural} (${din.length} de dinheiro, ${L.length - din.length} de bens)`); }
  // (a people that barters — the coins it holds, taken in a war or in trade, are nobody's money there —: none shown)
  { const b = pals()[0], f = fac(b), era = poe(f, { moedas: 500 }), de = G.Moeda.de; G.Moeda.de = x => Object.assign({}, de.call(G.Moeda, x), { troca: 1 }); const n = coisas(b).filter(t => t.bem === 'moedas').length; G.Moeda.de = de; poe(f, era); if (n) bad.push(`um povo que troca com ${n} coisas de dinheiro`); }
  ok('a2 o tesouro é o do povo: os bens do armazém, a moeda na sua forma; vazio, vazio', !bad.length, `${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 6).join('; ') : ''}`);
}

if (want('a3')) {
  const bad = [], info = [];
  for (const b of pals()) { const f = fac(b), c = povo(b), w = W(b).poder, A = w.arq, L = coisas(b).filter(t => t.arq); const fechados = L.filter(t => /\/b$/.test(t.key) || t.on === 'prateleira').length; if (A.n < 1 || A.n > 30) bad.push(`${c}: ${A.n} pilhas`); if (!L.length) bad.push(`${c}: nenhum escrito`); if (fechados > A.n * 5) bad.push(`${c}: ${fechados} nos nichos, e o povo tem ${A.n} pilhas`);
    const f0 = f.founded; f.founded = f0 - 200; const mais = W(b).poder.arq.n; f.founded = f0; if (!(mais > A.n)) bad.push(`${c}: duzentos anos a mais e ${mais} pilhas (${A.n})`);
    const kn = f.tech && f.tech.known, e0 = kn && kn.escrita; if (kn) { kn.escrita = 0; const q = W(b).poder.arq, l2 = coisas(b).filter(t => t.arq); kn.escrita = e0; fresh(); if (q.tipos.join() !== 'varas-conta' || q.pena || l2.some(t => !/^(varas-conta|nos-conta|it:faca\..*|nb:.*\/varas)$/.test(t.k))) bad.push(`${c}: sem a escrita, ${q.tipos.join('+')} e ${[...new Set(l2.map(t => t.k))].join(' ')}`); if (!q.faca || !l2.some(t => t.k === 'it:' + q.faca && t.deita)) bad.push(`${c}: conta em varas sem a faca que as entalha (${q.faca})`); }
    info.push(`${c} ${A.n} × ${A.nome}`); }
  ok('a3 o gabinete: os escritos dos anos e dos atos; quem não escreve conta em varas e nós, com a faca que as entalha', !bad.length, `${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a4')) {
  const bad = [], info = [];
  for (const b of pals()) { const f = fac(b), c = povo(b); const era = poe(f, { armas: 40 }); const w = W(b), n = w.arsenal.reduce((s, q) => s + q.n, 0), L = coisas(b).filter(t => t.on === 'armeiro'), dito = Math.min(18, Math.floor(40 / (w.poder.parte + [...S().buildings.values()].filter(q => q.built && q.type === 'quartel' && G.Fac.ofSet(q.set) === f).length)));
    if (n !== dito) bad.push(`${c}: ${n} armas, e a parte da casa é ${dito}`); const vagas = plan(b).items.filter(it => it.kind === 'armeiro').length; if (!vagas) bad.push(`${c}: sem armeiro`); if (!L.length) bad.push(`${c}: o armeiro vazio com 40 armas no armazém`); poe(f, { armas: 0 }); const z = coisas(b).filter(t => /^it:(lanca|espada|arco|clava|escudo|elmo)/.test(t.k)); if (z.length) bad.push(`${c}: sem armas no armazém, ${z.length} na parede`); poe(f, era); info.push(`${c} ${L.length} no armeiro de ${n}`); }
  ok('a4 as armas da casa: a parte dela no armazém, do metal de que o povo as forjou; sem armas, a armação', !bad.length, `${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a5')) {
  const bad = [], info = [];
  for (const b of pals()) { const c = povo(b), f = fac(b); const meus = livres(); const n0 = [...S().villagers.values()].filter(v => v.inside === b.id && v.role === 'guerreiro').length; const g = meus[0], s = meus[1], era = [g.inside, g.role, s.job, s.role]; g.inside = b.id; g.role = 'guerreiro'; s.job = b.id; s.role = 'servo';
    const cri = [...S().villagers.values()].find(v => v.age >= 2 && v.age < 10 && v.home !== b.id), casa = cri && cri.home; const br0 = coisas(b).filter(t => t.filho).length; if (cri) cri.home = b.id; const w = W(b).poder, L = coisas(b);
    const mt = L.filter(t => t.k === 'manto').length, tr = L.filter(t => t.k === 'trouxa'), man = L.filter(t => t.k === 'manta-dobrada').length, br = L.filter(t => t.filho).length, cat = plan(b).items.filter(it => it.kind === 'catre').length; if (w.mantos !== Math.min(4, n0 + 1) || mt < 1) bad.push(`${c}: ${w.mantos} de serviço, ${mt} manto(s)`); if (!tr.length || tr.length + man !== cat) bad.push(`${c}: ${tr.length} trouxas e ${man} mantas em ${cat} catres`); if (cri && br < 1) bad.push(`${c}: uma criança e nenhum brinquedo`); const q = limpo([b]); if (q.length) bad.push(`${c}: ${q.slice(0, 2).join(' | ')}`);
    // (the guard dead, the servant gone, the child moved, in the middle)
    [g.inside, g.role, s.job, s.role] = era; if (cri) cri.home = casa; const L2 = coisas(b); if (n0 === 0 && L2.some(t => t.k === 'manto' || t.guarda)) bad.push(`${c}: o manto de quem já não está`); if (L2.filter(t => t.filho).length !== br0) bad.push(`${c}: o brinquedo de quem já não mora`); info.push(`${c} ${mt} manto, ${tr.length}/${cat} trouxas, ${br} brinquedo(s)`); }
  ok('a5 a guarda, o serviço e os filhos: as coisas de quem está — e não as de quem já não está', !bad.length, `${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a6')) {
  const bad = [], info = [];
  for (const b of pals()) { const c = povo(b), ref = 'h:' + b.id, era = Dp.get(ref, 'food'); const soCarne = () => coisas(b).filter(t => fnDe(b, t) === 'cozinha'); if (era > 0) deus(() => Dp.use(ref, 'food', era, { code: 'prova' })); const zero = soCarne().filter(t => /^(presunto|carne-tiras|peixe-seco|cebolas|alho|ervas|pimentas|milho|pao|tortilhas|tabua-corte|saco|cesto)$|^prato/.test(t.k) && !/cera|ficou/.test(t.why)); if (zero.length) bad.push(`${c}: sem comida, ${zero.map(t => t.k).join(' ')}`);
    deus(() => { Dp.make(ref, 'food', 12, { code: 'prova', of: 'carne' }); Dp.make(ref, 'food', 12, { code: 'prova', of: 'horta' }); }); const L = soCarne().map(t => t.k); const [carne, fio, alheio] = c === 'asteca' ? ['carne-tiras', 'pimentas', ['presunto', 'cebolas', 'alho']] : ['presunto', 'cebolas', ['carne-tiras', 'pimentas']]; if (!L.includes(carne)) bad.push(`${c}: carne na despensa e nenhuma pendurada — ${carne} — (${L.join(' ')})`); if (!L.includes(fio)) bad.push(`${c}: horta na despensa e nenhum fio de ${fio}`); for (const k of alheio) if (L.includes(k)) bad.push(`${c}: ${k}, que não é da terra dele`); if (L.includes('peixe-seco')) bad.push(`${c}: peixe sem peixe`); const q = limpo([b]); if (q.length) bad.push(`${c}: ${q.slice(0, 2).join(' | ')}`);
    deus(() => { Dp.use(ref, 'food', Dp.get(ref, 'food'), { code: 'prova' }); if (era > 0) Dp.make(ref, 'food', era, { code: 'prova' }); }); fresh(); info.push(`${c}: ${[...new Set(L)].join(' ')}`);
    // (the larder and the scribes' desks as the boxes draw them: bare — full or empty, the same points; the one of a house still shows its fill)
    const p = plan(b), pontos = (kind, fill) => { const F = {}; for (const it of p.items) F[it.id] = fill; const out = G.Build3D.interior(p, b, { fine: true, fill: F }); let n = 0; for (const it of p.items) if (it.kind === kind && out.item[it.id]) n += out.item[it.id][2] - out.item[it.id][1]; return n; }; if (pontos('despensa', 1) !== pontos('despensa', 0)) bad.push(`${c}: a despensa desenha potes seus por dentro das coisas dela`);
    const arr = D.arrumada; D.arrumada = () => false; const cheia = pontos('despensa', 1), rolos = pontos('mesa-escriba', 1); D.arrumada = arr; if (cheia <= pontos('despensa', 1)) bad.push(`${c}: a despensa de fora de uma sede ficou nua também`); if (rolos && rolos <= pontos('mesa-escriba', 1)) bad.push(`${c}: a mesa do escriba com os rolos das caixas`); }
  ok('a6 a cozinha pela comida da casa e pela terra do povo: a carne no gancho, as cebolas (ou as pimentas) em fio; sem comida, nada', !bad.length, `${info.slice(0, 1).concat(info.filter(x => x.startsWith('asteca'))).join(' | ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a7')) {
  const bad = [], info = []; const s = S(); const era = s.wz ? s.wz.wars.slice() : null; if (!s.wz) s.wz = { wars: [] };
  for (const b of pals()) { const c = povo(b), f = fac(b), g = pals().map(fac).find(q => q && q !== f && q.id !== f.id); const guerra = (win, end, treaty = true) => ({ id: 90000 + f.id, name: 'a Guerra da Prova', a: [f.id], b: [g.id], start: 1, end, treaty: treaty ? { winner: win, terms: [] } : null }); const v = () => { const L = coisas(b).filter(t => t.k === 'mastro' && typeof t.de === 'number' && t.de === g.id); return L; }; const base = v().length; if (base) { info.push(`${c} já o tinha vencido`); continue; }
    const com = q => { s.wz.wars.push(q); const L = v(); const x = limpo([b]); if (x.length) bad.push(`${c}: ${x[0]}`); s.wz.wars.pop(); return L; };
    const venceu = com(guerra(f.id, 10)), perdeu = com(guerra(g.id, 10)), agora = com(guerra(f.id, 0)), nada = com(guerra(0, 10)); if (venceu.length !== 1) bad.push(`${c}: vencida, ${venceu.length} estandarte(s)`); else { const pano = venceu[0].c.tinto, longe = q => { const h = G.Fac.hex(q.id), r = typeof h === 'string' ? G.hex2rgb(h) : h; return Math.hypot(...r.map((x, j) => x - pano[j])); }, eu = longe(g); if (eu > 60 || pals().map(fac).some(q => q && longe(q) < eu - 1)) bad.push(`${c}: a cor do pano não é a do vencido (${pano.join(',')})`); } // (dyed wool: a little of its own tone in it, and yet of all the peoples' colours the nearest is the beaten one's)
    if (perdeu.length || agora.length || nada.length) bad.push(`${c}: estandarte de uma guerra ${perdeu.length ? 'perdida' : agora.length ? 'que corre' : 'sem vencedor'}`); info.push(`${c} vence ${povo(pals().find(q => fac(q) === g))}`); }
  if (era) s.wz.wars = era; fresh(); ok('a7 os estandartes: só dos povos vencidos numa guerra acabada, na cor deles', !bad.length, `${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a8')) {
  const bad = [], info = []; const cold = At.cold, TC = G.TavernaContexto, luto = TC && TC.luto;
  for (const b of pals()) { const c = povo(b), set = S().settlements.get(b.set), f = fac(b), fe = set.feast, fp = set.festPlan; const g = () => coisas(b).filter(t => /^guirlanda-/.test(t.k)), kinds = () => [...new Set(g().map(t => t.k))].sort().join(' '); const guarda_ = () => { const q = limpo([b]); if (q.length) bad.push(`${c}: ${q.slice(0, 2).join(' | ')}`); };
    if (TC) TC.luto = () => null; set.feast = 0; set.festPlan = null; if (g().length) bad.push(`${c}: guirlanda sem festa`); set.festPlan = { day: S().day, key: 'colheita', cancel: 1 }; if (g().length) bad.push(`${c}: guirlanda de uma festa desfeita`); set.festPlan = { day: S().day, key: 'colheita' }; At.cold = () => 0; const flor = kinds(); guarda_(); if (!/guirlanda-gomo/.test(flor)) bad.push(`${c}: festa e «${flor}»`);
    At.cold = () => 3; const lenha = Dp.get('f:' + f.id, 'wood'); if (lenha < 1) poe(f, { wood: 5 }); const frio = kinds(); guarda_(); if (!/guirlanda-ramo/.test(frio) || /gomo/.test(frio)) bad.push(`${c}: no frio «${frio}»`); const w0 = poe(f, { wood: 0 }); if (g().length) bad.push(`${c}: ramos sem lenha`); poe(f, { wood: Math.max(lenha, w0.wood) }); At.cold = () => 0;
    if (TC) { TC.luto = fid => (fid === f.id ? { id: 7, quem: 'quem se foi' } : null); const L = coisas(b); if (L.some(t => /^guirlanda-/.test(t.k)) || L.some(t => t.k === 'vaso-flores')) bad.push(`${c}: festa no luto`); if (At.within(b).weave && !L.some(t => t.k === 'mastro' && t.de === 'luto')) bad.push(`${c}: luto sem o pano escuro`); guarda_(); TC.luto = luto; }
    set.feast = fe; set.festPlan = fp; At.cold = cold; fresh(); info.push(`${c}: ${flor.split(' ').length} de flores, ${frio.split(' ').length} de ramos`); }
  if (TC) TC.luto = luto; At.cold = cold; ok('a8 a festa e o luto: guirlandas só com a festa da cidade, ramos no frio, o pano escuro de quem se foi', !bad.length, `${info[0]}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a9')) {
  const bad = []; let info = ''; const L = pals(), b = L.find(q => { const f = fac(q); return f && !f.aud && G.Politics.ruler(f); }), from = b && L.map(fac).find(f => f && f.id !== fac(b).id && f.alive !== false);
  if (!b || !from) bad.push('sem dois povos'); else { const to = fac(b); G.Fac.rel(from.id, to.id); const v = livres().find(q => G.Fac.ofSet(q.set) === from) || livres()[0]; const r = G.Politics.leaderPe; const antes = coisas(b).filter(t => t.dom).length; const era = Dp.get('f:' + from.id, 'food'); if (era < 200) deus(() => Dp.make('f:' + from.id, 'food', 300, { code: 'prova', of: 'fruta' }));
    deus(() => G.Politics.deliver(from, to, 'contato', v)); const dom = to.aud && to.aud.dom; if (!dom) bad.push(`o primeiro contato sem presente (${JSON.stringify(to.aud || null)})`); else { const casa = S().buildings.get(to.aud.b), q = coisas(casa).filter(t => t.dom); if (casa.type === 'palacio' && !q.length) bad.push('o presente não está diante de quem governa'); const x = limpo([casa]); if (x.length) bad.push(x[0]); const s0 = JSON.stringify(q); const hid = casa.id, tid = to.id;
        M.salvarCarregar(); fresh(); const c2 = S().buildings.get(hid); const s1 = JSON.stringify(coisas(c2).filter(t => t.dom)); if (s0 !== s1) bad.push('o presente diferente depois do save'); const f2 = G.Fac.get(tid); const n = q.length; if (f2.aud) { const au = f2.aud; f2.aud = null; if (coisas(c2).some(t => t.dom)) bad.push('o presente ficou depois da audiência'); f2.aud = au; } info = `${from.name} trouxe ${dom.n} de ${dom.p.join(' e ') || 'comida'}: ${n} no chão da sala (${casa.type})${antes ? ', antes ' + antes : ''}; igual depois do save; acabada a audiência, nenhum`; } G.Politics.leaderPe = r; }
  ok('a9 a embaixada: o que trouxe, diante de quem governa enquanto é ouvida', !bad.length, `${info}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a10')) {
  const bad = [], info = [];
  for (const b of pals()) { const c = povo(b); const mesas = ['mesa-banquete', 'mesinha-banquete', 'esteira-banquete', 'mesa-cavalete']; const n = () => coisas(b).filter(t => t.banq).length; if (n()) bad.push(`${c}: mesa posta sem banquete`); const ap = coisas(b).filter(t => t.aparador).length; const larga = P.banquete(q => (q.id === b.id ? { comida: ['carne', 'horta', 'fruta'], bebida: 'vinho', n: 8, why: 'o banquete da prova' } : null)); const com = n(); const tem = plan(b).items.some(it => mesas.includes(it.kind)); if (tem && !com) bad.push(`${c}: o banquete com as mesas vazias`); if (com > 16) bad.push(`${c}: ${com} coisas para oito`); const q = limpo([b]); if (q.length) bad.push(`${c}: ${q.slice(0, 2).join(' | ')}`); larga(); if (n()) bad.push(`${c}: a mesa posta depois do banquete`); if (coisas(b).filter(t => t.aparador).length !== ap) bad.push(`${c}: o aparador mudou`); info.push(`${c} ${com} postas${tem ? '' : ' (sem mesa armada: a festa a arma)'}, ${ap} no aparador`); }
  ok('a10 o banquete pela mão da prova: a mesa posta só com ele; entre um e outro, a louça no aparador', !bad.length, `${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a11')) {
  const bad = [], info = []; const L3 = G.Luz3D, t0 = S().time; const FORA = { patio: 1, galeria: 1, corredor: 1, escada: 1, varanda: 1 };
  for (const b of pals()) { const c = povo(b), p = plan(b); let inn = [...S().villagers.values()].filter(v => v.inside === b.id), hosp = null; if (!inn.length) { hosp = livres()[0]; hosp.inside = b.id; inn = [hosp]; } const era = inn.map(v => v.sleeping); S().time = 0.95; const nomes = {};
    const acesas = sono => { for (const v of inn) v.sleeping = sono; fresh(); const L = D.plan(b, p, true); const F = L3.sources(b, p); const por = new Map(); for (const s of F) { const m = p.rooms.find(q => q.id === s.sala) || p.rooms.find(q => (q.lv || 0) === (s.lv || 0) && s.x >= q.r[0] && s.x <= q.r[2] && s.z >= q.r[1] && s.z <= q.r[3]); if (m) por.set(m.id, (por.get(m.id) || 0) + 1); } return { por, lit: L.list.filter(t => t.lit).length, F }; };
    const n = acesas(false), W1 = At.within(b); if (!W1.luz) { bad.push(`${c}: nada que queimar`); S().time = t0; continue; } for (const m of p.rooms) { if (m.open || m.circ || FORA[m.fn]) continue; if (!n.por.get(m.id)) bad.push(`${c}: ${m.fn} às escuras com alguém acordado`); else nomes[m.fn] = 1; } const z = acesas(true); if (z.lit) bad.push(`${c}: ${z.lit} acesas com todos dormindo`);
    // (the oil, the wax and the wood taken by the god's hand: no small light)
    const refs = ['f:' + fac(b).id, 'h:' + b.id, 'b:' + b.id], keep = []; deus(() => { for (const r of refs) for (const k of ['azeite', 'oleo', 'cera', 'wood']) { const q = Dp.get(r, k); if (q > 0) { keep.push([r, k, q]); Dp.use(r, k, q, { code: 'prova' }); } } }); const s = acesas(false); if (s.lit) bad.push(`${c}: ${s.lit} acesas sem o que queimar`); deus(() => { for (const [r, k, q] of keep) Dp.make(r, k, q, { code: 'prova' }); });
    inn.forEach((v, k) => { v.sleeping = era[k]; }); if (hosp) hosp.inside = 0; S().time = t0; fresh(); info.push(`${c} ${Object.keys(nomes).length} cômodos com luz, ${n.lit} chamas pequenas`); }
  ok('a11 a luz: nenhuma sala às escuras com alguém acordado, nenhuma acesa para ninguém, nem sem o que queimar', !bad.length, `${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 8).join('; ') : ''}`);
}

// (the noble twins of the packs, read off their files: how many triangles each has near)
const NOBRES = (() => { const out = {}, dir = path.join(__dirname, '..', 'js'); for (const a of fs.readdirSync(dir).filter(n => /^nobre-bens[\w-]*\.js$/.test(n))) new Function('G', fs.readFileSync(path.join(dir, a), 'utf8'))({ Nobre3D: { receive: (q, d) => { for (const k in d.modelos) out[k] = d.modelos[k].lod[0].nt; } } }); return out; })();
if (want('a12')) {
  const bad = [], info = []; let pior = 0, piorN = 0; const TC = G.TavernaContexto, luto = TC && TC.luto; if (TC) TC.luto = () => null;
  const openOf = b => ({ b, p: plan(b), out: { at: [b.x * Sp.TILE, Sp.plinth(b).y0, b.y * Sp.TILE] }, MI: new THREE.MeshBasicMaterial(), shade: () => { }, items: null });
  for (const b of pals()) { const c = povo(b), f = fac(b), set = S().settlements.get(b.set), era = poe(f, CHEIO), fe = set.feast; set.feast = 1; const larga = P.banquete(q => (q.id === b.id ? { comida: ['carne', 'horta', 'fruta'], bebida: 'vinho', n: 14, why: 'a prova' } : null)); fresh();
    const o = openOf(b), grp = new THREE.Group(), meshes = []; D.draw(o, grp, meshes); o.items = { grp, meshes }; const salas = meshes.filter(m => /^dentro:sala\//.test(m.name)); const tri = m => { const g = m.geometry, n = g.index ? g.index.count : g.attributes.position.count; return n / 3 * (m.isInstancedMesh ? m.count : 1); }; const por = {};
    for (const m of salas) { const k = m.name.split('/')[1]; const q = por[k] = por[k] || { n: 0, t: 0 }; q.n++; q.t += tri(m); } for (const k in por) { if (por[k].t > 25000 || por[k].n > 10) bad.push(`${c} sala ${k}: ${por[k].t | 0} triângulos em ${por[k].n} desenhos`); pior = Math.max(pior, por[k].t); piorN = Math.max(piorN, por[k].n); } if (!salas.length) bad.push(`${c}: nenhuma malha por cômodo`);
    // (made ahead, a room a step: the step that puts them in makes none — D.prepara, rule 560)
    const o2 = openOf(b); let passos = 0; for (const _ of D.prepara(o2)) passos++; D.draw(o2, new THREE.Group(), []); const dd = D.drawn(o2); if (!dd || dd.novas || passos < salas.length) bad.push(`${c}: ${dd ? dd.novas : '?'} malhas feitas no passo que as põe, ${passos} passos para ${salas.length} salas`);
    // (the same with the noble twins)
    const list = D.plan(b, o.p, true).list, gem = {}; let g0 = 0; for (const t of list) { const g = D.gemeos.get(t.k); if (!g) continue; const n = g.L.reduce((s, q) => s + (NOBRES[q[0]] || 0), 0); const k = fnDe(b, t) + '/' + t.lv; gem[k] = (gem[k] || 0) + (n || 0); g0++; } for (const k in gem) if (gem[k] > 25000) bad.push(`${c} ${k}: ${gem[k]} triângulos nobres`); const maior = Object.entries(gem).sort((a, z) => z[1] - a[1])[0];
    // (nothing changed: nothing made again; a coin's heap less: the treasury alone)
    const antes = new Map(meshes.map(m => [m.name + '#' + m.uuid, m])); const passo = () => { S().clock += 2; D.step(o); return o.items.meshes.filter(m => !antes.has(m.name + '#' + m.uuid)).map(m => m.name); }; const r0 = passo(); if (r0.length) bad.push(`${c}: refeito sem causa: ${r0.join(' ')}`); poe(f, { moedas: 300 }); const novas = passo(), r1 = novas.length; const tes = o.p.rooms.filter(m => m.fn === 'tesouro').map(m => String(m.id)); if (!G.Moeda.de(f).troca && (!r1 || novas.some(n => /^dentro:sala\//.test(n) && !tes.includes(n.split('/')[1])))) bad.push(`${c}: uma moeda a menos refez ${novas.join(' ') || 'nada'}`);
    larga(); set.feast = fe; poe(f, era); info.push(`${c} ${salas.length} malhas${maior && maior[1] ? `, a maior nobre ${maior[0]} ${(maior[1] / 1000).toFixed(1)} mil` : ''}`); }
  if (TC) TC.luto = luto; fresh(); ok('a12 o desenho: uma malha por cômodo, nos tetos (25 mil triângulos, 10 desenhos), feita sala a sala, refeita só a sala cuja causa mudou', !bad.length, `a pior sala ${(pior / 1000).toFixed(1)} mil triângulos em até ${piorN} desenhos; ${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a13')) {
  const bad = []; const ids = pals().map(b => b.id); for (const id of ids) { const b = S().buildings.get(id); poe(fac(b), CHEIO); S().settlements.get(b.set).feast = 1; } fresh(); const snap = () => ids.map(id => JSON.stringify(D.plan(S().buildings.get(id), plan(S().buildings.get(id)), true).list.map(t => [t.k, t.x, t.y, t.z, t.why]))); const a = snap(); M.salvarCarregar(); fresh(); const c = snap(); const dif = a.filter((q, k) => q !== c[k]).length; if (dif) { bad.push(`${dif} palácios diferentes depois do save`); const k = a.findIndex((q, i) => q !== c[i]), A = JSON.parse(a[k]), C = JSON.parse(c[k]); bad.push(`${A.length} e ${C.length}: ${JSON.stringify(A.find((q, i) => JSON.stringify(q) !== JSON.stringify(C[i])))} → ${JSON.stringify(C.find((q, i) => JSON.stringify(q) !== JSON.stringify(A[i])))}`); }
  // (the town taken: the treasury is of who holds it now; and the building down)
  const b = S().buildings.get(ids[0]), set = S().settlements.get(b.set), f0 = set.fac, g = pals().map(fac).find(f => f && f.id !== f0); poe(g, { moedas: 0, ouro: 0 }); set.fac = g.id; fresh(); if (P.conta) fresh(); const w = At.within(b).poder; if (w && w.tes.some(q => q.k === 'ouro')) bad.push('tomada a cidade, o ouro é ainda o do vencido'); if (w && w.cor !== G.Fac.hex(g.id)) bad.push('tomada a cidade, a cor é ainda a do vencido'); set.fac = f0; fresh();
  const bt = b.built; b.built = false; fresh(); let e = null; try { At.within(b); } catch (x) { e = x; } if (e) bad.push('o within de um palácio em ruína: ' + e.message); b.built = bt; fresh(); if (Object.keys(At.withinErr || {}).length) bad.push('withinErr ' + JSON.stringify(At.withinErr));
  ok('a13 o save no meio de tudo, a cidade tomada, o prédio que cai', !bad.length, `${ids.length} palácios, ${a.reduce((n, q) => n + JSON.parse(q).length, 0)} coisas iguais depois do save; tomada, o tesouro e a cor de quem a tem${bad.length ? ' — ' + bad.slice(0, 4).join('; ') : ''}`);
}

if (want('a14')) {
  // (the time of a reading: processor time, against the machine's own measure of today — fifty million turns of a loop, 60 ms on a free one)
  M.pronto('mega'); const cpu = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; }; const med = L => L.sort((x, y) => x - y)[L.length >> 1]; let t = cpu(), q = 0; for (let i = 0; i < 5e7; i++) q = (q * 31 + i) | 0; const regua = cpu() - t, fator = Math.max(1, regua / 60);
  const sedes = [...S().buildings.values()].filter(b => b.built && G.Atmos.usoOf && P.USOS.includes(G.Atmos.usoOf(b)) && plan(b)); const A = [], semA = []; const semOlhar = new Map(); for (let r = 0; r < 40; r++) for (const b of sedes) { fresh(); G.Atmos.fire(b); t = cpu(); const w = At.within(b); A.push(cpu() - t); const s = JSON.stringify(w); if (r === 0) semOlhar.set(b.id, s); else if (r === 20) { D.plan(b, plan(b), true); if (semOlhar.get(b.id) !== s) semA.push(b.id); } }
  const m = med(A), livre = m / fator; ok('a14 a leitura de um palácio barata no mega, igual com e sem alguém olhando', sedes.length > 0 && livre < 1 && !semA.length, `${sedes.length} sede(s) e ${S().villagers.size} pessoas: ${m.toFixed(2)} ms de processador na mediana de ${A.length} (a máquina hoje ${fator.toFixed(1)}× a livre: ${livre.toFixed(2)} ms)${semA.length ? '; diferente em ' + semA.join(' ') : ''}`);
}

const e = M.erros(); if (!M.limpo()) console.log('  erros:', JSON.stringify(e.mod), e.console.slice(0, 5).join(' | '));
ok('sem erro de módulo nem aviso no console', M.limpo(), JSON.stringify(e.mod));
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU');
process.exit(fails.length ? 1 : 0);
