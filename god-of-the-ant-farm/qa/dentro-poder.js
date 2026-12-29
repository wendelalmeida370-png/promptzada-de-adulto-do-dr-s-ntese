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
//  a12 o desenho: uma malha por cômodo, ≤ 25 mil triângulos e ≤ 10 desenhos cada um — no pior dos casos: o armazém de um povo riquíssimo
//      inteiro nesta sede, cada monte de moeda contado como o mais pesado dos seis povos, a festa, a embaixada e o banquete, com os gêmeos
//      nobres dos pacotes (js/nobre-bens*.js) e o teto da sala (D.alivia: no máximo quatro coisas na forma de longe) —; o mundo igual não
//      refaz nada, e uma moeda a menos refaz só o tesouro
//  a13 o save no meio de tudo: o mesmo plano; o prédio que cai e a cidade tomada (o tesouro é o de quem a tem agora)
//  a14 a leitura barata: o within de um palácio no mega, medido (< 1 ms na máquina livre)
//  a15 cada gêmeo nobre no lugar da coisa da oficina: dentro da caixa dela, do tamanho dela, no mesmo pé ou na mesma cavilha; e o que está
//      sobre outro assenta nele
//  a16 o mundo parado (a pausa): o que se desenha continua a pedir os seus pacotes — nada fica preto ao fim de um minuto — e o que chegou
//      entretanto entra (T-2244)
//  a17 os avessos: por onde se olhe, nenhum bem mostra as costas de uma face que o jogo não desenha — um pano, uma folha, uma concha de uma face
//      só somem-se vistos de trás (T-2245)
//  a18 as tábuas das próprias peças nobres, lidas dos pacotes sem placa: nenhuma dita duas vezes, nada dentro de outra coisa (T-2246)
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
    // (on a board, nothing low shut in between two tall things: a bar of gold between two piles of cloth is a bar nobody sees)
    for (const [onde, q] of L.reduce((m, t) => { const k = t.key.split('/').slice(0, 2).join('/'); if (/prateleira/.test(k)) (m.get(k) || m.set(k, []).get(k)).push(t); return m; }, new Map())) {
      const it = plan(b).items.find(i => i.id === q[0].it), ex = [Math.cos(it.ry || 0), -Math.sin(it.ry || 0)], G_ = new Map(); for (const t of q) { const g = G_.get(t.bem) || { a: 1e9, z: -1e9, y: 0 }, x = t.x * ex[0] + t.z * ex[1], M = G.Dentro3D.medida(t.k); g.a = Math.min(g.a, x); g.z = Math.max(g.z, x); g.y = Math.max(g.y, t.y + M.h * t.s[1]); G_.set(t.bem, g); }
      const pe = Math.min(...q.map(t => t.y)), O = [...G_].sort((u, v) => u[1].a + u[1].z - v[1].a - v[1].z); for (let i = 1; i + 1 < O.length; i++) if (O[i][1].y - pe < 0.55 * (Math.min(O[i - 1][1].y, O[i + 1][1].y) - pe)) bad.push(`${c}: ${onde}: ${O[i][0]} metido entre ${O[i - 1][0]} e ${O[i + 1][0]}`); }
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
    const arr = D.arrumada; D.arrumada = () => false; const cheia = pontos('despensa', 1), rolos = pontos('mesa-escriba', 1); D.arrumada = arr; if (cheia <= pontos('despensa', 1)) bad.push(`${c}: a despensa de fora de uma sede ficou nua também`); if (rolos && rolos <= pontos('mesa-escriba', 1)) bad.push(`${c}: a mesa do escriba com os rolos das caixas`);
    // (the rack of amphorae: as many as the house has of wine and oil — none without them —, and the shelves only what does not fit in it)
    const gr = p.items.find(it => it.kind === 'anforeira'); if (gr) { const casa = {}; const poeCasa = (k, n) => deus(() => { const q = n - Dp.get(ref, k); if (q > 0) Dp.make(ref, k, q, { code: 'prova' }); else if (q < 0) Dp.use(ref, k, -q, { code: 'prova' }); }); for (const k of ['vinho', 'azeite']) { casa[k] = Dp.get(ref, k); poeCasa(k, 0); } const mostra = () => { fresh(); const parte = G.Build3D.fillOf(b)[gr.id], out = G.Build3D.interior(p, b, { fine: true, fill: { [gr.id]: parte } }); return [(out.inst || []).filter(q => q.id === gr.id && /anfora/.test(q.name)).length, coisas(b).filter(t => t.k === 'anforeta' && fnDe(b, t) === 'cozinha').length]; };
      const nada = mostra(); poeCasa('vinho', 2); const duas = mostra(); poeCasa('azeite', 3); const cinco = mostra(); for (const k in casa) poeCasa(k, casa[k]); fresh(); if (nada[0] || nada[1]) bad.push(`${c}: sem vinho nem azeite, ${nada.join(' e ')} ânforas`); if (duas[0] !== 2 || duas[1]) bad.push(`${c}: duas de vinho, ${duas.join(' na grade e ')} na prateleira`); if (cinco[0] !== 3 || !cinco[1]) bad.push(`${c}: cinco ânforas, ${cinco.join(' na grade e ')} na prateleira`); } }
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
const NOBRES = (() => { const out = {}, dir = path.join(__dirname, '..', 'js'); for (const a of fs.readdirSync(dir).filter(n => /^nobre-bens[\w-]*\.js$/.test(n))) new Function('G', fs.readFileSync(path.join(dir, a), 'utf8'))({ Nobre3D: { receive: (q, d) => { for (const k in d.modelos) { const L = d.modelos[k].lod; out[k] = [L[0].nt, L[Math.min(1, L.length - 1)].nt]; } } } }); return out; })();
if (want('a12')) {
  const bad = [], info = []; let pior = 0, piorN = 0; const TC = G.TavernaContexto, luto = TC && TC.luto; if (TC) TC.luto = () => null;
  const openOf = b => ({ b, p: plan(b), out: { at: [b.x * Sp.TILE, Sp.plinth(b).y0, b.y * Sp.TILE] }, MI: new THREE.MeshBasicMaterial(), shade: () => { }, items: null });
  for (const b of pals()) { const c = povo(b), f = fac(b), set = S().settlements.get(b.set), era = poe(f, CHEIO), fe = set.feast; set.feast = 1; const larga = P.banquete(q => (q.id === b.id ? { comida: ['carne', 'horta', 'fruta'], bebida: 'vinho', n: 14, why: 'a prova' } : null)); fresh();
    const o = openOf(b), grp = new THREE.Group(), meshes = []; D.draw(o, grp, meshes); o.items = { grp, meshes }; const salas = meshes.filter(m => /^dentro:sala\//.test(m.name)); const tri = m => { const g = m.geometry, n = g.index ? g.index.count : g.attributes.position.count; return n / 3 * (m.isInstancedMesh ? m.count : 1); }; const por = {};
    for (const m of salas) { const k = m.name.split('/')[1]; const q = por[k] = por[k] || { n: 0, t: 0 }; q.n++; q.t += tri(m); } for (const k in por) { if (por[k].t > 25000 || por[k].n > 10) bad.push(`${c} sala ${k}: ${por[k].t | 0} triângulos em ${por[k].n} desenhos`); pior = Math.max(pior, por[k].t); piorN = Math.max(piorN, por[k].n); } if (!salas.length) bad.push(`${c}: nenhuma malha por cômodo`);
    // (made ahead, a room a step: the step that puts them in makes none — D.prepara, rule 560)
    const o2 = openOf(b); let passos = 0; for (const _ of D.prepara(o2)) passos++; D.draw(o2, new THREE.Group(), []); const dd = D.drawn(o2); if (!dd || dd.novas || passos < salas.length) bad.push(`${c}: ${dd ? dd.novas : '?'} malhas feitas no passo que as põe, ${passos} passos para ${salas.length} salas`);
    // (the same with the noble twins and the arms of the hands' own catalogue, at the worst: winter, whose garlands of boughs weigh more than the flowers; an embassy being heard; the
    // store of a people rich beyond counting, all of it in this one seat — each heap of its money taken as heavy as the heaviest people's —; and the great coin struck beside the small)
    const au = f.aud, frio = At.cold, seis = (At.within(b).poder || {}).parte || 1, rico = Object.fromEntries(Object.entries(CHEIO).map(([k, v]) => [k, (k === 'moedas' ? 3000 : v) * seis])), lenha = poe(f, Object.assign({ wood: 60 }, rico)), outro = pals().map(fac).find(q => q !== f); At.cold = () => 3; if (outro) f.aud = Object.assign({}, au, { b: b.id, dom: { de: outro.id, n: 40, p: ['fruta', 'carne'] } });
    const GD = G.Dinheiro && G.Dinheiro.do ? G.Dinheiro.do(f).grande : null, DN = GD && f.din && f.din.n ? f.din.n : null, dn = DN ? DN[GD.k] : 0; if (DN) DN[GD.k] = 600; fresh();
    const list = D.plan(b, o.p, true).list, gem = {}, WG = G.Atmos.within(b); let g0 = 0; At.cold = frio; f.aud = au; if (DN) { if (dn === undefined) delete DN[GD.k]; else DN[GD.k] = dn; } poe(f, lenha); if (!list.some(t => t.k === 'guirlanda-ramo') || (outro && !list.some(t => t.dom))) bad.push(`${c}: o pior caso sem os ramos ou sem a embaixada`);
    const lvY = (p, lv) => { const v = p.levels.find(l => l.lv === (lv || 0)); return v ? v.y : 0; }, FORMAS = ['disco', 'anel', 'barra', 'fio', 'grao'], nobre = (t, g, k) => { const z = /^moedas-\w+-([gmp])$/.exec(t.k); return z ? Math.max(...FORMAS.map(q => (NOBRES[`moedas-${q}-${z[1]}`] || [0, 0])[k])) : g.L.reduce((s, q) => s + (typeof q[1] === 'function' && q[1](t, WG, null) === false ? 0 : (NOBRES[q[0]] || [0, 0])[k]), 0); }; // (only the shapes it has: a basket of cacao holds no fruit)
    for (const t of list) { const g = D.gemeos.get(t.k), arma = !g && t.k.startsWith('it:') ? t.k.slice(3).split('.') : null; if (!g && !arma) continue; const k = fnDe(b, t) + '/' + t.lv, q = gem[k] = gem[k] || { nobres: [], armas: 0 }; g0++; if (arma) q.armas += (M => (M ? M.idx.length / 3 : 0))(G.ItemForma.build(arma[0], arma[1], 0)); else q.nobres.push({ k: t.k, n: nobre(t, g, 0), m: nobre(t, g, 1), y: t.y - lvY(o.p, t.lv) }); }
    // (the room's budget, D.alivia: past it some take their far shape — a few, never a room of far ones, and none where the store is only full)
    let pesa = null; for (const k in gem) { const L = gem[k].nobres, S = D.alivia(L), n = L.reduce((s, q, i) => s + (S.has(i) ? q.m : q.n), 0) + gem[k].armas; if (n > 25000) bad.push(`${c} ${k}: ${n} triângulos nobres`); if (S.size > 4) bad.push(`${c} ${k}: ${S.size} de ${L.length} coisas na forma de longe`); if (!pesa || n > pesa[1]) pesa = [k, n, S.size]; } const maior = pesa;
    // (nothing changed: nothing made again; a coin's heap less: the treasury alone)
    const antes = new Map(meshes.map(m => [m.name + '#' + m.uuid, m])); const passo = () => { S().clock += 2; D.step(o); return o.items.meshes.filter(m => !antes.has(m.name + '#' + m.uuid)).map(m => m.name); }; const r0 = passo(); if (r0.length) bad.push(`${c}: refeito sem causa: ${r0.join(' ')}`); poe(f, { moedas: 300 }); const novas = passo(), r1 = novas.length; const tes = o.p.rooms.filter(m => m.fn === 'tesouro').map(m => String(m.id)); if (!G.Moeda.de(f).troca && (!r1 || novas.some(n => /^dentro:sala\//.test(n) && !tes.includes(n.split('/')[1])))) bad.push(`${c}: uma moeda a menos refez ${novas.join(' ') || 'nada'}`);
    larga(); set.feast = fe; poe(f, era); info.push(`${c} ${salas.length} malhas${maior && maior[1] ? `, a maior nobre ${maior[0]} ${(maior[1] / 1000).toFixed(1)} mil${maior[2] ? ` (${maior[2]} na forma de longe)` : ''}` : ''}`); }
  if (TC) TC.luto = luto; fresh(); ok('a12 o desenho: uma malha por cômodo, nos tetos (25 mil triângulos, 10 desenhos), feita sala a sala, refeita só a sala cuja causa mudou', !bad.length, `a pior sala ${(pior / 1000).toFixed(1)} mil triângulos em até ${piorN} desenhos; ${info.join('; ')}${bad.length ? ' — ' + bad.slice(0, 5).join('; ') : ''}`);
}

if (want('a13')) {
  const bad = []; const ids = pals().map(b => b.id); for (const id of ids) { const b = S().buildings.get(id); poe(fac(b), CHEIO); S().settlements.get(b.set).feast = 1; } fresh(); const snap = () => ids.map(id => JSON.stringify(D.plan(S().buildings.get(id), plan(S().buildings.get(id)), true).list.map(t => [t.k, t.x, t.y, t.z, t.why]))); const a = snap(); M.salvarCarregar(); fresh(); const c = snap(); const dif = a.filter((q, k) => q !== c[k]).length; if (dif) { bad.push(`${dif} palácios diferentes depois do save`); const k = a.findIndex((q, i) => q !== c[i]), A = JSON.parse(a[k]), C = JSON.parse(c[k]); bad.push(`${A.length} e ${C.length}: ${JSON.stringify(A.find((q, i) => JSON.stringify(q) !== JSON.stringify(C[i])))} → ${JSON.stringify(C.find((q, i) => JSON.stringify(q) !== JSON.stringify(A[i])))}`); }
  // (the town taken: the treasury is of who holds it now; and the building down)
  const b = S().buildings.get(ids[0]), set = S().settlements.get(b.set), f0 = set.fac, g = pals().map(fac).find(f => f && f.id !== f0); poe(g, { moedas: 0, ouro: 0 }); set.fac = g.id; fresh(); if (P.conta) fresh(); const w = At.within(b).poder; if (w && w.tes.some(q => q.k === 'ouro')) bad.push('tomada a cidade, o ouro é ainda o do vencido'); if (w && w.cor !== G.Fac.hex(g.id)) bad.push('tomada a cidade, a cor é ainda a do vencido'); set.fac = f0; fresh();
  const bt = b.built; b.built = false; fresh(); let e = null; try { At.within(b); } catch (x) { e = x; } if (e) bad.push('o within de um palácio em ruína: ' + e.message); b.built = bt; fresh(); if (Object.keys(At.withinErr || {}).length) bad.push('withinErr ' + JSON.stringify(At.withinErr));
  ok('a13 o save no meio de tudo, a cidade tomada, o prédio que cai', !bad.length, `${ids.length} palácios, ${a.reduce((n, q) => n + JSON.parse(q).length, 0)} coisas iguais depois do save; tomada, o tesouro e a cor de quem a tem${bad.length ? ' — ' + bad.slice(0, 4).join('; ') : ''}`);
}

if (want('a16')) {
  // (the noble material as it is on a card, without one: on, its packs asked for and still on their way, then come; the packs' own clock — N.vida, by which they are given back — by the proof's hand)
  const bad = [], b = pals()[0], c = povo(b), N0 = G.Nobre3D; let T = 1000, pedidos = 0, veio = false; if (!N0 || typeof N0.vida !== 'function' || typeof N0.vida() !== 'number') bad.push('o relógio dos pacotes (N.vida) não se lê');
  G.Nobre3D = Object.assign(Object.create(N0 || {}), { on: () => true, nivel: () => 2, vida: () => T, bens: () => { pedidos++; return veio; }, ready: () => false, modelo: () => null, materia: () => ({ precioso: 'ouro' }) }); const f = fac(b), era = poe(f, CHEIO);
  try {
    const o = { b, p: plan(b), out: { at: [b.x * Sp.TILE, Sp.plinth(b).y0, b.y * Sp.TILE] }, MI: new THREE.MeshBasicMaterial(), shade: () => { }, items: null }, grp = new THREE.Group(), meshes = []; D.draw(o, grp, meshes); o.items = { grp, meshes }; const g0 = D.drawn(o).gsig, t0 = S().clock;
    if (!/:0+$/.test(g0)) bad.push(`os pacotes que não vieram ditos em uso (${g0})`); let p0 = pedidos; T += 200; D.step(o); if (pedidos !== p0) bad.push('perguntado a cada quadro'); T += 1000; D.step(o); if (pedidos === p0) bad.push('com o mundo parado ninguém pede os pacotes: em um minuto são devolvidos');
    veio = true; T += 1200; D.step(o); const g1 = D.drawn(o).gsig; if (!/:1+$/.test(g1)) bad.push(`o que chegou com o mundo parado não entrou (${g1})`); if (S().clock !== t0) bad.push('o relógio do mundo andou'); p0 = pedidos; T += 1200; D.step(o); if (pedidos === p0) bad.push('desenhados os gêmeos, ninguém mais os pede');
  } finally { G.Nobre3D = N0; poe(f, era); }
  ok('a16 o mundo parado: os pacotes do que se vê continuam pedidos, e o que chega entra', !bad.length, `${c}${bad.length ? ' — ' + bad.join('; ') : ''}`);
}

if (want('a14')) {
  // (the time of a reading: processor time, against the machine's own measure of today — fifty million turns of a loop, 60 ms on a free one)
  M.pronto('mega'); const cpu = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; }; const med = L => L.sort((x, y) => x - y)[L.length >> 1]; let t = cpu(), q = 0; for (let i = 0; i < 5e7; i++) q = (q * 31 + i) | 0; const regua = cpu() - t, fator = Math.max(1, regua / 60);
  const sedes = [...S().buildings.values()].filter(b => b.built && G.Atmos.usoOf && P.USOS.includes(G.Atmos.usoOf(b)) && plan(b)); const A = [], semA = []; const semOlhar = new Map(); for (let r = 0; r < 40; r++) for (const b of sedes) { fresh(); G.Atmos.fire(b); t = cpu(); const w = At.within(b); A.push(cpu() - t); const s = JSON.stringify(w); if (r === 0) semOlhar.set(b.id, s); else if (r === 20) { D.plan(b, plan(b), true); if (semOlhar.get(b.id) !== s) semA.push(b.id); } }
  const m = med(A), livre = m / fator; ok('a14 a leitura de um palácio barata no mega, igual com e sem alguém olhando', sedes.length > 0 && livre < 1 && !semA.length, `${sedes.length} sede(s) e ${S().villagers.size} pessoas: ${m.toFixed(2)} ms de processador na mediana de ${A.length} (a máquina hoje ${fator.toFixed(1)}× a livre: ${livre.toFixed(2)} ms)${semA.length ? '; diferente em ' + semA.join(' ') : ''}`);
}

// (the noble pieces' own boards, without a card — T-2241 —: the packs of the peoples read for their models' anchors, each piece where the plan has it. No board
// told twice, and the verifier clean on them with the store full and as the world has it: a shelf whose maker named each board twice hid the gold in the cloth)
if (want('a18')) {
  const bad = [], MOD = {}, dir = path.join(__dirname, '..', 'js'); for (const a of fs.readdirSync(dir).filter(n => /^nobre-(?!bens)[a-z]+[\w-]*\.js$/.test(n)).sort()) new Function('G', fs.readFileSync(path.join(dir, a), 'utf8'))({ Nobre3D: { receive: (q, d) => { const c = String(q).split('/')[0], m = MOD[c] = MOD[c] || {}; for (const k in d.modelos || {}) m[k] = { box: d.modelos[k].box, anc: d.modelos[k].anc || {} }; } } });
  const Sa = G.Sala3D, N = G.Nobre3D, era = [Sa.posta, Sa.vestida, N.modelo]; let tabuas = 0, n = 0; const de = (b, k) => { const m = MOD[povo(b)] || {}; return m[k] ? k : m[k + '-2'] ? k + '-2' : null; };
  Sa.vestida = () => true; Sa.posta = (b, it) => { const nome = de(b, it.kind); return nome ? { nome, p: [it.x, plan(b).levels.find(q => q.lv === it.lv).y + (it.y || 0) + 0.012, it.z], ry: it.ry || 0, k: [1, 1, 1] } : null; }; N.modelo = (c, k) => (MOD[c] || {})[k] || null;
  try { for (const cheio of [1, 0]) for (const b of pals()) { const f = fac(b), eram = cheio ? poe(f, Object.assign({ food: 400 }, CHEIO)) : null; fresh(); const T_ = D.surfacesOf(b, plan(b)).filter(s => s.nobre); if (cheio) tabuas += T_.length;
    for (let i = 1; i < T_.length; i++) for (let j = 0; j < i; j++) { const s = T_[i], q = T_[j]; if (s.it === q.it && s.k !== q.k && Math.abs(s.y - q.y) < 0.04 && Math.abs(s.x - q.x) < (s.w + q.w) / 2 - 0.05 && Math.abs(s.z - q.z) < (s.d + q.d) / 2 - 0.05) bad.push(`${povo(b)}: a mesma tábua duas vezes em ${s.it.kind} (${q.k}${q.i} e ${s.k}${s.i})`); }
    const L = coisas(b); n += L.filter(t => T_.some(s => s.it.id === t.it)).length; const q = limpo([b]); if (q.length) bad.push(`${povo(b)}${cheio ? ', cheio' : ''}: ${q.slice(0, 2).join(' | ')}`); if (eram) poe(f, eram); } }
  finally { [Sa.posta, Sa.vestida, N.modelo] = era; fresh(); }
  if (tabuas < 60) bad.push(`só ${tabuas} tábuas nobres lidas dos pacotes`); ok('a18 nas tábuas das próprias peças nobres: nenhuma dita duas vezes, nada dentro de outra coisa, o verificador limpo', !bad.length, `${tabuas} tábuas de ${Object.keys(MOD).length} povos, ${n} coisas pousadas nelas${bad.length ? ' — ' + bad.slice(0, 6).join('; ') : ''}`);
}

// (the noble doubles: each in its place of the workshop's — the same box about the same middle, its foot at the same height —, so that a hand that lays
// one lays the other: what a thing of the workshop's rests on, hides or touches is as true with the noble one)
if (want('a15')) {
  const bad = [], box = {}, dir = path.join(__dirname, '..', 'js'); for (const a of fs.readdirSync(dir).filter(n => /^nobre-bens[\w-]*\.js$/.test(n))) new Function('G', fs.readFileSync(path.join(dir, a), 'utf8'))({ Nobre3D: { receive: (q, d) => { for (const k in d.modelos) box[k] = d.modelos[k].box; } } });
  let n = 0, pior = 0, quem = '', vao = 0, pilhas = 0; const alto = {}; if (!Object.keys(box).length) bad.push('sem pacotes nobres'); else for (const [k, q] of D.gemeos) { const M = D.medida(k); if (!M) { bad.push(`${k}: a oficina não o faz`); continue; } const B = [9, 9, 9, -9, -9, -9]; let falta = ''; for (const [m, , em] of q.L) { const b = box[m]; if (!b) { falta = m; break; } const s = em ? em[3] : 1, o = em || [0, 0, 0]; for (let i = 0; i < 3; i++) { B[i] = Math.min(B[i], b[i] * s + o[i]); B[i + 3] = Math.max(B[i + 3], b[i + 3] * s + o[i]); } } if (falta) { bad.push(`${k}: o pacote não traz «${falta}»`); continue; }
    alto[k] = B[4]; n++; const w = B[3] - B[0], h = B[4] - B[1], d = B[5] - B[2], monte = /^(moedas-|tigela|plumas)/.test(k), gomo = /^guirlanda/.test(k); const pende = /^(presunto|peixe-seco|cebolas|alho|ervas|milho|pimentas|carne-tiras|manto)$/.test(k); const dw = w - M.w, dh = h - M.h, dd = d - M.d; const teto = monte ? 0.09 : gomo ? 0.16 : 0.045; // (a heap is loose at its edge; a garland's length is laid by its own measure: GOMO)
    // (what is asked: it goes through nothing beside it — never bigger than the box the decoration kept for it —; it is the same thing — not a small one lost in that box —; and it stands where the other stood, or hangs from the same peg)
    const e = Math.max(dw, dh, dd), L1 = Math.max(M.w, M.h, M.d); if (e > pior && !gomo) { pior = e; quem = k; } if (e > teto || (!gomo && Math.max(w, h, d) < 0.8 * L1)) bad.push(`${k}: ${[w, d, h].map(v => v.toFixed(2)).join('×')} e a da oficina ${[M.w, M.d, M.h].map(v => v.toFixed(2)).join('×')}`); if (pende ? Math.abs(B[4] - M.h) > 0.03 : !gomo && Math.abs(B[1]) > 0.02) bad.push(pende ? `${k}: o alto a ${B[4].toFixed(3)} m, e a cavilha a ${M.h.toFixed(3)}` : `${k}: o pé a ${B[1].toFixed(3)} m`); }
  // (and what is laid on another rests on it: the noble one's own top, not the workshop's)
  for (const b of pals()) { const f = fac(b), era = poe(f, Object.assign({ food: 400 }, CHEIO)), L = coisas(b); poe(f, era); const por = new Map(L.map(t => [t.key, t])); for (const t of L) { if (t.on !== 'pilha') continue; const q = por.get(t.sobre); if (!q || alto[q.k] === undefined) continue; pilhas++; const g = t.y - q.y - alto[q.k] * q.s[1]; vao = Math.max(vao, g); if (g > 0.012) bad.push(`${povo(b)}: ${t.k} no ar, ${(g * 1000).toFixed(0)} mm acima de ${q.k}`); } }
  ok('a15 os gêmeos nobres no lugar das coisas da oficina: dentro da caixa, do mesmo tamanho, no mesmo pé ou na mesma cavilha; o que está sobre outro, assente nele', !bad.length, `${n} gêmeos; o que mais passa da caixa, ${quem}, ${(pior * 100).toFixed(1)} cm; ${pilhas} coisas sobre outras, o maior vão ${(vao * 1000).toFixed(0)} mm${bad.length ? ' — ' + bad.slice(0, 8).join('; ') : ''}`);
}

if (want('a17')) {
  // (the noble packs' own triangles, whole things put together as they are shown, looked at from where an eye may stand — in front of what is on a wall, from below too what hangs, from
  // all around what stands —: where the nearest face is one seen from behind, and its model is not said to be of two faces, the game draws nothing, and one sees through the thing: T-2245)
  const bad = [], mod = {}, dir = path.join(__dirname, '..', 'js'); for (const a of fs.readdirSync(dir).filter(n => /^nobre-bens[\w-]*\.js$/.test(n))) new Function('G', fs.readFileSync(path.join(dir, a), 'utf8'))({ Nobre3D: { receive: (q, d) => Object.assign(mod, d.modelos) } });
  const arr = (t, T) => { const b = Buffer.from(t, 'base64'); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); }, R = Math.PI / 180, L = 128;
  const VIDRO = { cesto: [{}, { que: 'ovos' }, { que: 'marisco' }], vela: [0, 1, 2, 3].map(vs => ({ vs, lmat: ['bronze', 'madeira', 'barro', 'ferro'][vs] })), lamparina: [{}, { lmat: 'bronze' }], braseira: [{ lit: 1 }, {}], ocote: [{ lit: 1 }, {}], mastro: [{}, { de: 'luto' }] }; for (const k of ['lamparina-pires', 'lamparina-pedra', 'lamparina-pe']) VIDRO[k] = [{ oil: 1 }, { oil: 0 }]; for (const k of ['taca', 'copo', 'caneca']) VIDRO[k] = [{}, { c: { liquido: [120, 30, 42] } }];
  const avesso = (partes, el, az) => { const T = []; let lo = [9, 9, 9], hi = [-9, -9, -9];
    for (const [M, em, li] of partes) { const d = M.lod[Math.min(li, M.lod.length - 1)], b = d.box || M.box, q = arr(d.p, Uint16Array), P = new Float64Array(q.length); for (let i = 0; i < q.length; i++) { const a = i % 3; P[i] = (b[a] + q[i] * (b[a + 3] - b[a]) / 65535) * (em ? em[3] : 1) + (em ? em[a] : 0); lo[a] = Math.min(lo[a], P[i]); hi[a] = Math.max(hi[a], P[i]); } T.push([P, arr(d.i, d.i32 ? Uint32Array : Uint16Array), !!M.duplo]); }
    const C = lo.map((v, i) => (v + hi[i]) / 2), diag = Math.hypot(...lo.map((v, i) => hi[i] - v)), eps = diag * 0.0015 + 0.0004; let t = 0, m = 0;
    for (const e0 of el) for (const a0 of az) { const e = e0 * R, z = a0 * R, f = [Math.cos(e) * Math.sin(z), Math.sin(e), Math.cos(e) * Math.cos(z)], r = [Math.cos(z), 0, -Math.sin(z)], u = [f[1] * r[2] - f[2] * r[1], f[2] * r[0] - f[0] * r[2], f[0] * r[1] - f[1] * r[0]], zf = new Float64Array(L * L).fill(-99), zb = new Float64Array(L * L).fill(-99);
      for (const [P, I, duas] of T) { const n = P.length / 3, X = new Float64Array(n), Y = new Float64Array(n), Z = new Float64Array(n); for (let i = 0; i < n; i++) { const v = [P[i * 3] - C[0], P[i * 3 + 1] - C[1], P[i * 3 + 2] - C[2]]; X[i] = (v[0] * r[0] + v[2] * r[2]) / diag * L * 0.98 + L / 2; Y[i] = (v[0] * u[0] + v[1] * u[1] + v[2] * u[2]) / diag * L * 0.98 + L / 2; Z[i] = v[0] * f[0] + v[1] * f[1] + v[2] * f[2]; }
        for (let i = 0; i < I.length; i += 3) { const [a, c, g] = [I[i], I[i + 1], I[i + 2]], A = (X[c] - X[a]) * (Y[g] - Y[a]) - (X[g] - X[a]) * (Y[c] - Y[a]); if (Math.abs(A) < 1e-9) continue; const zz = A > 0 || duas ? zf : zb;
          const x0 = Math.max(0, Math.ceil(Math.min(X[a], X[c], X[g]) - 0.5)), x1 = Math.min(L - 1, Math.floor(Math.max(X[a], X[c], X[g]) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(Y[a], Y[c], Y[g]) - 0.5)), y1 = Math.min(L - 1, Math.floor(Math.max(Y[a], Y[c], Y[g]) - 0.5));
          for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const px = x + 0.5, py = y + 0.5, w0 = ((X[c] - px) * (Y[g] - py) - (X[g] - px) * (Y[c] - py)) / A, w1 = ((X[g] - px) * (Y[a] - py) - (X[a] - px) * (Y[g] - py)) / A, w2 = 1 - w0 - w1; if (w0 < 0 || w1 < 0 || w2 < 0) continue; const h = w0 * Z[a] + w1 * Z[c] + w2 * Z[g]; if (h > zz[y * L + x]) zz[y * L + x] = h; } } }
      for (let i = 0; i < L * L; i++) if (zf[i] > -98 || zb[i] > -98) { t++; if (zb[i] > zf[i] + eps) m++; } }
    return t ? m / t : 0; };
  const roda = (n, d) => Array.from({ length: n }, (_, i) => i * 360 / n + d), res = [], Wp = W(pals()[0]); for (const [k, q] of D.gemeos) for (const [iv, am] of (VIDRO[k] || [{}]).entries()) { const parede = /^(manto|guirlanda-|cavilha|suporte|ocote)/.test(k), pende = /^(presunto|peixe-seco|cebolas|alho|ervas|milho|pimentas|carne-tiras)$/.test(k), t = Object.assign({ k, c: {} }, am);
    for (const li of [0, 1]) { const partes = q.L.filter(x => typeof x[1] !== 'function' || x[1](t, Wp, null) !== false).map(x => [mod[x[0]], x[2], li]); if (partes.some(x => !x[0]) || (li && partes.every(x => x[0].lod.length < 2))) continue; const v = avesso(partes, parede ? [-35, 0, 25] : pende ? [-45, -15, 12] : [10, 35, 65], parede ? [-65, -30, 0, 30, 65] : roda(li ? 4 : 6, 17)); res.push([v, k + (iv ? '/' + iv : '') + (li ? ' (longe)' : '')]); if (v > (li ? 0.06 : 0.025)) bad.push(`${k}${iv ? '/' + iv : ''}${li ? ' de longe' : ''}: ${(v * 100).toFixed(1)} %`); } }
  res.sort((a, c) => c[0] - a[0]); if (process.env.TUDO) for (const [v, k] of res) console.log(`   ${(v * 100).toFixed(1)} % ${k}`);
  ok('a17 os avessos: por onde se olhe, nenhum bem mostra as costas de uma face que o jogo não desenha', res.length > 80 && !bad.length, `${res.length} formas; as piores ${res.slice(0, 4).map(([v, k]) => `${k} ${(v * 100).toFixed(1)} %`).join(', ')}${bad.length ? ' — ' + bad.slice(0, 14).join('; ') : ''}`);
}

const e = M.erros(); if (!M.limpo()) console.log('  erros:', JSON.stringify(e.mod), e.console.slice(0, 5).join(' | '));
ok('sem erro de módulo nem aviso no console', M.limpo(), JSON.stringify(e.mod));
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU');
process.exit(fails.length ? 1 : 0);
