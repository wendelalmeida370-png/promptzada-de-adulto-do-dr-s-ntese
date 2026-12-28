'use strict';
// A prova da Jornada, da coleção e do guardado, em Node:  node qa/jornada.js [vidas]
//  n1 os dados fecham · n2 os baralhos de todos cabem no molde · n3 vidas inteiras com resultados ao acaso (toda tabuleta alcançável, nada trava)
//  n4 as arcas cumprem o que prometem · n5 dourar e o pó · n6 juntar dois guardados · n7 velho, estranho, estragado · n8 as falas · n9 o navegador e o banco
const path = require('path'), R = path.resolve(__dirname, '..');
global.window = global; const disco = {}; global.localStorage = { getItem: k => (k in disco ? disco[k] : null), setItem: (k, v) => { disco[k] = String(v); }, removeItem: k => { delete disco[k]; } };
for (const f of ['base', 'cartas-dados', 'regra-tabelas', 'regra', 'colecao', 'jornada', 'falas', 'guarda']) { try { require(path.join(R, 'js', f + '.js')); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; } }
const T = global.T, J = T.Jornada, K = T.Colecao, G = T.Guarda; let falhas = 0, n = 0;
const ok = (c, m) => { n++; if (!c) { falhas++; console.log('  FALHOU: ' + m); } return c; }, parte = m => console.log(m);
const copia = o => JSON.parse(JSON.stringify(o)), ordena = o => (o && typeof o === 'object' && !Array.isArray(o) ? Object.fromEntries(Object.keys(o).sort().map(k => [k, ordena(o[k])])) :
  Array.isArray(o) ? o.map(ordena) : o);
const igual = (a, b) => JSON.stringify(ordena(a)) === JSON.stringify(ordena(b));

// uma vida: joga a Jornada com a chance dada, escolhendo ao acaso; devolve o guardado e o que viu
const vive = (semente, chance, voltas, cada) => {
  const ac = new T.Acaso(semente), g = G.novo({ semente: 's' + semente, aparelho: 'n' + semente, criado: semente }), visto = {}; let passos = 0; J.fezLicao(g);
  const e = J.escolhe(g, ac.de(J.ORDEM)); ok(e && g.baralhos.length === 1 && g.arcas.length === 1, 'a primeira caixa'); visto.escolha = 1;
  while (passos++ < 4000) {
    while (g.arcas.length) { const a = g.arcas[0], r = K.abreArca(g, a.n); ok(r && r.cartas.length === 3 && r.cartas.every(Boolean), 'a arca dá três'); visto['arca.' + a.tipo] = 1;
      for (const c of r.cartas) if (c.dourou) visto.arca_dourada = 1; }
    const o = J.onde(g); ok(o.texto && o.fase, 'onde sempre responde'); visto['fase.' + o.fase] = 1;
    if (o.fase === 'fim') { if (g.jornada.volta >= voltas) break; if (ac.um() < .5) { ok(J.viraRoda(g), 'vira a roda'); continue; } }
    // onde ir: o caminho, outra terra aberta, uma mesa livre
    let alvo = o.fase === 'fim' ? { rival: 'deus', tipo: 'vidro' } : { rival: o.rival, tipo: o.fase === 'jogos' ? 'jogos' : o.fase === 'vidro' ? 'vidro' : 'jornada' };
    if (o.fase === 'terra' && ac.um() < .3) { const l = J.ORDEM.filter(p => J.terraAberta(g, p) && !J.terraFeita(g, p)); const p = ac.de(l); alvo = { rival: J.rivais(p)[g.jornada.terras[p] || 0].k, tipo: 'jornada' }; }
    if (ac.um() < .12) alvo = { rival: ac.de(Object.keys(J.RIVAIS).filter(k => k !== 'deus')), tipo: 'livre', forca: 1 + ac.inteiro(3), povo: ac.de(J.ORDEM) };
    const p = J.partida(g, alvo);
    ok(p.voce.baralho.length === 20 && p.outro.baralho.length === 20, 'dois baralhos de vinte (' + alvo.rival + ': ' + p.outro.baralho.length + ')'); ok(p.forca >= 1 && p.forca <= 3, 'a força');
      ok(p.aposta.length, 'há o que ganhar'); ok(K.confere(p.voce.baralho) === true, 'o seu baralho cabe: ' + K.confere(p.voce.baralho));
    const v = ac.um() < chance ? 0 : 1, jog = ac.embaralha(p.voce.baralho).slice(0, 7), po = g.po, tinha = K.minhas(g).length;
    const r = J.recebe(g, p, { vence: v, gloria: v ? [5, 11] : [10, 6], por: 'gloria', conta: { jogadas: jog, venceram: jog.slice(0, 3), destinos: ac.um() < .3 ? ['espelho'] : [], conjuntos: [] } });
    ok(r.premios.length >= 2, 'toda partida deixa alguma coisa'); ok(v === 0 || g.po > po || r.premios.some(x => x.t === 'arca'), 'até a perdida'); ok(K.minhas(g).length >= tinha, 'nada se perde');
    for (const x of r.premios) { visto['premio.' + x.t] = 1; ok(x.id === undefined || T.CARTAS[x.id], 'o prêmio existe'); }
    if (ac.um() < .15) { const l = K.minhas(g).filter(id => K.podeDourar(g, id) === true); if (l.length) { ok(K.doura(g, ac.de(l)) === true, 'dourar'); visto.dourou = 1; } }
    if (ac.um() < .1) { const m = K.montaMeu(g, ac.de(g.caixas)); ok(K.confere(m.cartas) === true, 'monta para mim: ' + K.confere(m.cartas));
      const b = K.novoBaralho(g, { povo: m.povo, cartas: m.cartas, hora: passos, ativo: 1 }); if (!b) K.apagaBaralho(g, g.baralhos[0].id, passos); }
    ok(g.po >= 0, 'o pó nunca é negativo'); if (passos % 25 === 0) { const c = G.confere(JSON.stringify(g)); ok(c && igual(c.col, g.col) && igual(c.jornada, g.jornada) && igual(c.arcas,
      g.arcas) && c.po === g.po, 'guardar e abrir dá o mesmo'); } if (cada) cada(g, passos);
  }
  return { g, visto, passos };
};

parte('n1 os dados');
{ const riv = Object.values(J.RIVAIS); ok(riv.length === 26, 'vinte e seis à mesa'); for (const p of J.ORDEM) { const l = J.rivais(p); ok(l.length === 4 && l[3].campeao, 'quatro em ' + p);
  ok(new Set(l.map(r => r.premio)).size === 4, 'prêmios diferentes em ' + p); ok(K.primeira(p).length === 20 && K.confere(K.primeira(p)) === true, 'a caixa de ' + p + ' é um baralho'); }
  for (const r of riv) if (r.premio) ok(T.CARTAS[r.premio], 'existe ' + r.premio); for (const id of T.CARTAS_IDS) ok(J.dica(G.novo(), id).length > 10, 'a dica de ' + id);
  if (T.Regra && T.Regra.CASAS) for (const p of J.ORDEM) ok(T.Regra.CASAS[J.TERRAS[p].casa], 'a regra da casa de ' + p + ' existe na regra'); }

parte('n2 os baralhos de todos');
for (const k of Object.keys(J.RIVAIS)) for (const o of [{}, { grau: 3 }, { volta: 2, forca: 3 }, { livre: 1, forca: 2 }, { livre: 1, forca: 3 }]) {
  const l = J.baralhoDe(k, o); ok(l.length === 20 && new Set(l).size === 20 && l.every(id => T.CARTAS[id]), k + ' tem vinte (' + l.length + ')');
    if (k !== 'deus') { const c = K.confere(l, J.RIVAIS[k].povo); ok(c === true, k + ' cabe no molde: ' + c); } else ok(l.filter(id => id.startsWith('formigas.')).length === 5, 'o Formigueiro inteiro');
  if (J.RIVAIS[k].premio) ok(l.includes(J.RIVAIS[k].premio), k + ' joga com o que põe na mesa'); ok(igual(l, J.baralhoDe(k, o)), 'sempre o mesmo'); }

const V = +(process.argv[2] || 24); parte('n3 ' + V + ' vidas inteiras'); let partidas = 0, primeira = [], todas = 0; const visto = {};
for (let s = 1; s <= V; s++) { let fim1 = 0, faltava = null; const r = vive(s * 97, .35 + (s % 6) * .12, 3, (g, p) => { if (!fim1 && g.jornada.vidro) { fim1 = p; faltava = K.conta(g); } });
  partidas += r.passos; primeira.push(fim1); Object.assign(visto, r.visto); ok(r.g.jornada.volta >= 3, 'chega à terceira roda (' + s + ')'); if (K.minhas(r.g).length === 179) todas++;
  if (s <= 3) console.log('   vida ' + s + ': vidro na partida ' + fim1 + ' com ' + faltava.tem + '/179; no fim da 3ª roda ' + K.minhas(r.g).length + ', douradas ' + K.conta(r.g).ouro + ', ' +
    JSON.stringify(r.g).length + ' letras');
  ok(JSON.stringify(r.g).length < 60000, 'cabe em 60 KB'); }
console.log('   até o vidro: ' + Math.min(...primeira) + ' a ' + Math.max(...primeira) + ' partidas · completaram o Álbum: ' + todas + ' de ' + V);
for (const f of ['fase.terra', 'fase.jogos', 'fase.vidro', 'fase.fim', 'arca.madeira', 'arca.bronze', 'arca.ouro', 'arca_dourada', 'dourou', 'premio.tabuleta', 'premio.reliquia', 'premio.caixa',
  'premio.dourada', 'premio.louro', 'premio.serie', 'premio.abre', 'premio.po', 'premio.colar', 'premio.arca']) ok(visto[f], 'aconteceu: ' + f);
{ const g = vive(5, .6, 2).g; const q = J.partida(g, { rival: 'tita', tipo: 'livre' }); let i = 0; while (K.minhas(g).length < 179 && i++ < 6000) { J.recebe(g, g.jornada.vidro || !J.vidroAberto(g) ?
  q : J.partida(g, { rival: 'deus', tipo: 'vidro' }), { vence: 0 }); while (g.arcas.length) K.abreArca(g, g.arcas[0].n); if (J.onde(g).fase !== 'fim') { const o = J.onde(g);
  J.recebe(g, J.partida(g, { rival: o.rival, tipo: o.fase === 'jogos' ? 'jogos' : o.fase === 'vidro' ? 'vidro' : 'jornada' }), { vence: 0 });
  } else if (T.CARTAS_IDS.some(id => id.startsWith('formigas') && !K.tem(g, id))) J.recebe(g, J.partida(g, { rival: 'deus', tipo: 'vidro' }), { vence: 0 }); }
  ok(K.minhas(g).length === 179, 'as 179 se alcançam (faltam ' + T.CARTAS_IDS.filter(id => !K.tem(g, id)).join(' ') + ')'); }

parte('n4 as arcas');
for (const tipo of ['madeira', 'bronze', 'ouro']) { const q = {}; let ou = 0, nov = 0; for (let s = 1; s <= 1500; s++) { const g = G.novo({ semente: 'a' + s, aparelho: 'x' });
  K.ganhaCaixa(g, J.ORDEM[s % 6]); const a = K.poeArca(g, tipo, J.ORDEM[(s + 1) % 6]), r = K.abreArca(g, a.n), m = r.cartas.map(c => K.RARIDADES.indexOf(T.CARTAS[c.id].rar));
  ok(Math.max(...m) >= K.RARIDADES.indexOf(K.ARCAS[tipo].ao_menos), tipo + ' cumpre a raridade'); ok(r.cartas.some(c => c.nova), tipo + ' traz uma nova');
  if (tipo === 'ouro') ok(r.cartas.some(c => c.ouro), 'a de ouro traz uma dourada'); ok(!r.cartas.some(c => T.CARTAS[c.id].exp > 1), 'relíquia não cai de arca');
  ok(K.abreArca(g, a.n) === null, 'não se abre duas vezes'); for (const c of r.cartas) { q[T.CARTAS[c.id].rar] = (q[T.CARTAS[c.id].rar] || 0) + 1; ou += c.ouro; nov += c.nova;
  } } console.log('   ' + tipo + ': ' + K.RARIDADES.map(r => r + ' ' + ((q[r] || 0) / 45).toFixed(1) + '%').join(' · ') + ' · douradas ' + (ou / 45).toFixed(1) + '% · novas ' + (nov / 45).toFixed(0) + '%'); }
{ const g = G.novo(); for (const id of T.CARTAS_IDS) K.ganha(g, id); const po = g.po, a = K.poeArca(g, 'madeira', 'grego'), r = K.abreArca(g, a.n);
  ok(r.cartas.length === 3 && g.po > po, 'com o Álbum cheio, a arca vira pó'); }

parte('n5 o pó e a folha de ouro');
{ const g = G.novo(); K.ganhaCaixa(g, 'grego'); ok(K.podeDourar(g, 'grego.zeus') !== true, 'sem pó não doura'); ok(K.podeDourar(g, 'romano.marte') === 'Esta ainda não é sua.', 'nem o que não se tem');
  K.po(g, 500); ok(K.doura(g, 'grego.zeus') === true && g.po === 0 && K.dourada(g, 'grego.zeus'), 'doura e gasta'); ok(K.podeDourar(g, 'grego.zeus') === 'Já está dourada.', 'uma vez só');
  const r = K.ganha(g, 'grego.hidra'); ok(!r.nova && r.po === 10 && g.po === 10, 'a repetida vira pó');
  const b = K.primeira('grego'); ok(K.cabe(b, 'grego.zeus') !== true && K.cabe(b.slice(1), 'grego.velocino') === true && K.cabe(b.slice(0, 19), 'romano.jupiter') !== true, 'cabe ou diz por quê');
    ok(K.confere(b.slice(1)) === 'Falta uma tabuleta.', 'falta uma'); }

parte('n6 juntar dois');
{ const a = vive(11, .6, 1).g, b = vive(23, .6, 1).g; a.hora = 100; b.hora = 200; const j = G.junta(a, b), k = G.junta(b, a); ok(T.CARTAS_IDS.every(id => K.quantas(j, id) === Math.max(K.quantas(a,
  id), K.quantas(b, id))), 'a maior conta de cada'); ok(J.ORDEM.every(p => (j.jornada.terras[p] || 0) >= Math.max(a.jornada.terras[p] || 0, b.jornada.terras[p] || 0)), 'o ponto mais longe');
  ok(igual(j.col, k.col) || T.CARTAS_IDS.every(id => K.quantas(j, id) === K.quantas(k, id)), 'nas duas ordens'); ok(igual(G.junta(a, a), G.confere(a)), 'juntar consigo mesmo não muda nada');
  ok(igual(G.junta(j, b).col, j.col), 'juntar de novo não muda nada');
  // o pó gasto não volta, a arca aberta não volta, o baralho apagado não volta
  const g = G.novo({ aparelho: 'tel' }); K.ganhaCaixa(g, 'grego'); K.po(g, 600); K.poeArca(g, 'ouro', 'grego'); K.novoBaralho(g, { povo: 'grego', cartas: K.primeira('grego'), nome: 'Outro',
    hora: 5 }); g.hora = 10; const velho = copia(g); K.doura(g, 'grego.zeus'); K.abreArca(g, g.arcas[0].n); const po = g.po; K.apagaBaralho(g, g.baralhos[1].id, 9); g.hora = 20; const m = G.junta(g, velho);
  ok(m.po === po, 'o pó gasto fica gasto (' + m.po + ' / ' + po + ')'); ok(!m.arcas.length, 'a arca aberta fica aberta'); ok(m.baralhos.length === 1, 'o baralho apagado fica apagado');
    ok(m.ajustes && m.aparelho === 'tel', 'o aparelho é o daqui');
  const novo = G.novo({ criado: 9e12, hora: 9e12 }), z = G.junta(novo, a); ok(igual(z.col, G.confere(a).col) && z.jornada.povo === a.jornada.povo,
    'o PC aberto pela primeira vez não apaga o telefone'); const rec = G.novo({ vida: 1 }); ok(K.minhas(G.junta(a, rec)).length === 0, 'quem começou de novo por querer manda');
  const p1 = copia(g), p2 = copia(g); p2.aparelho = 'pc'; K.poeArca(p1, 'madeira'); K.poeArca(p2, 'bronze'); ok(G.junta(p1, p2).arcas.length === 2, 'as arcas dos dois aparelhos'); }

parte('n7 velho, estranho, estragado');
{ for (const x of [null, '', '{', 'oi', '[]', '{}', '7', '{"v":1,"col":[],"jornada":{}}', '{"v":1,"col":{}}']) ok(G.confere(x) === null, 'recusa ' + x); const v0 = G.confere({ col: { 'grego.zeus': [2,
  1], 'nao.existe': [1, 0], 'grego.hidra': 'x' }, jornada: { licao: 1, povo: 'grego', terras: { romano: 9, marte: 3 } }, po: 30 });
  ok(v0 && v0.v === 1 && K.dourada(v0, 'grego.zeus') && !v0.col['nao.existe'] && v0.jornada.terras.romano === 4 && v0.po === 30, 'o de antes abre'); ok(J.onde(v0).texto, 'e joga');
  const g = vive(7, .5, 1).g, s = JSON.stringify(g), ac = new T.Acaso(3); for (let i = 0; i < 400; i++) { const o = copia(g), ks = Object.keys(o), k = ac.de(ks);
    o[k] = ac.de([null, 7, 'x', [], {}, -1, [null], { a: 1 }, NaN]); let c = null; try { c = G.confere(o); if (c) { J.onde(c); K.conta(c); if (c.baralhos.length) J.partida(c, { rival: 'tita',
    tipo: 'livre' }); G.junta(c, g); } } catch (e) { ok(false, 'quebrou com ' + k + ': ' + e.message); } } for (let i = 1; i < 40;
    i++) ok(G.confere(s.slice(0, Math.floor(s.length * i / 40))) === null, 'cortado no meio é recusado'); }

parte('n7b o nó paga, a saída cedo não, o porquê medido, os destinos na mesa');
{ const nasce = () => { const g = G.novo({ aparelho: 'x' }); J.fezLicao(g); J.escolhe(g, 'asteca'); return g; }, joga = (g, res) => { const p = J.partida(g, { rival: 'tita', tipo: 'livre', forca: 2 }); return J.recebe(g, p, Object.assign({ vence: 0, gloria: [9, 5], por: 'gloria', conta: { rodadas: 7 } }, res)); };
  const po = r => r.premios.filter(x => x.t === 'po').reduce((a, x) => a + x.n, 0), con = r => (r.premios.find(x => x.t === 'colar') || { n: 0 }).n; const a = joga(nasce(), { vale: 1 }), b = joga(nasce(), { vale: 2 }), c = joga(nasce(), { vale: 4 });
  ok(po(b) === 2 * po(a) && po(c) === 4 * po(a), 'o pó vezes o nó: ' + [po(a), po(b), po(c)]); ok(con(a) === 2 && con(b) === 4 && con(c) === 8, 'as contas vezes o nó'); ok(c.premios.some(x => x.t === 'arca'), 'no ×4, uma arca');
  const d1 = joga(nasce(), { vence: 1, vale: 1 }), d2 = joga(nasce(), { vence: 1, vale: 4 }); ok(po(d1) === po(d2) && con(d1) === con(d2) && po(d1) > 0, 'quem perde não paga o nó'); const cedo = joga(nasce(), { vence: 1, por: 'desiste', conta: { rodadas: 2 } });
  ok(po(cedo) === 0 && con(cedo) === 0, 'levantar-se cedo não paga nada');
  // o segundo povo: à terceira vitória, dois à escolha; quem já tem os seis (a vida de antes) não vê nada
  const g = nasce(); let viu = null; for (let i = 0; i < 6 && !viu; i++) { joga(g, {}); viu = J.segundo(g); if (g.contas.vitorias < 3) ok(!viu, 'antes da terceira, nada'); } ok(viu && viu.length === 2 && !viu.includes('asteca') && g.contas.vitorias === 3, 'na terceira vitória, dois povos');
  J.levaSegundo(g, viu[0]); ok(!J.segundo(g) && K.confere(K.montaMeu(g, viu[0]).cartas) === true, 'e o baralho dele já dá para jogar'); ok(igual(G.confere(JSON.stringify(g)).jornada.segundo, viu[0]), 'e fica guardado');
  // o porquê da derrota: uma frase curta, tirada da conta
  const p = J.partida(nasce(), { rival: 'tita', tipo: 'livre', forca: 2 }), f = c => J.medida(p, { vence: 1, por: 'gloria', gloria: [6, 13], conta: Object.assign({ chamas: [0, 0], milagre: 1, acesas: 3 }, c) });
  ok(/Sobraram 5 chamas/.test(f({ chamas: [5, 0] })), f({ chamas: [5, 0] })); ok(/milagre/.test(f({ milagre: 0 })), f({ milagre: 0 })); ok(/três oferendas mais caras/.test(f({ levou: [{ k: 'anfora', v: 1 }], levouEle: [{ k: 'coroa', v: 4 }, { k: 'lira', v: 2 }, { k: 'flauta', v: 2 }] })), 'as três mais caras'); ok(J.medida(p, { vence: 0 }) === '', 'na vitória, nada');
  // toda mesa da Jornada tem dois destinos possíveis
  let menos = 0; for (const eu of K.SEIS) { const h = G.novo({ aparelho: 'y' }); J.fezLicao(h); J.escolhe(h, eu); for (const r of Object.keys(J.RIVAIS)) { if (r === 'velho' || r === 'deus') continue; const q = J.partida(h, { rival: r, tipo: 'livre', forca: 2 }); if (J.pares(q.voce.baralho, q.outro.baralho).length < 2) menos++; } } ok(menos === 0, 'mesas com menos de dois destinos: ' + menos); }

parte('n8 as falas');
for (const k of Object.keys(J.RIVAIS)) for (const m of T.Falas.MOMENTOS) { const l = T.Falas.de(k)[m]; ok(l && l.length >= 3 && new Set(l).size === l.length && l.every(f => [...f].length <= 70 &&
  f === f.trim()), 'as falas de ' + k + ' em ' + m); const a = T.Falas.diz(k, m), b = T.Falas.diz(k, m); ok(a && b && a !== b, 'não repete a última'); }

(async () => {
  parte('n9 o navegador e o banco');
  const g = G.abre(); ok(g && G.g === g && G.nuvem === 'nao', 'abre sem nada guardado'); J.fezLicao(g); J.escolhe(g, 'nordico'); G.grava({ ja: true }); const g2 = G.abre();
    ok(K.minhas(g2).length === 20, 'abre o que gravou');
  disco['tabuletas.guardado'] = disco['tabuletas.guardado'].slice(0, 500); const g3 = G.abre(); ok(K.minhas(g3).length === 20 && disco['tabuletas.guardado.estragado'],
    'estragado: volta a cópia da última vez, e o estragado fica à parte');
  const ls = global.localStorage; global.localStorage = { getItem() { throw new Error('não'); }, setItem() { throw new Error('não'); } }; ok(G.abre() && (G.grava({ ja: true }), true),
    'sem localStorage, joga-se'); global.localStorage = ls;
  // um banco de mentira: demora, recusa uma vez, conta as escritas ao mesmo tempo
  let dados = null, juntas = 0, maxJ = 0, sets = 0, recusa = 1; const outro = vive(31, .7, 1).g; dados = { v: 1, hora: 5, dados: JSON.stringify(outro) };
  const doc = { async get() { await T.espera(5); return { exists: !!dados, data: () => Object.freeze(copia(dados)), metadata: { fromCache: false } }; }, async set(o) { juntas++;
    maxJ = Math.max(maxJ, juntas); await T.espera(20); juntas--; if (recusa-- > 0) throw new Error('agora não'); sets++; dados = copia(o); } };
  let caminho = ''; global.claude = { use: async n => (await T.espera(10), n === 'db' ? { doc: c => (caminho = c, doc) } : { id: async () => 'u1' }) }; const a = G.abre(), antes = K.minhas(a).length;
    let avisou = 0; T.ouve('guarda', o => { if (o.juntou) avisou++; }); ok(antes === 20, 'antes do banco, o daqui'); await T.espera(120);
  ok(G.nuvem === 'tem' && caminho === 'data/users/u1/progresso', 'o caminho do banco'); ok(G.g === a && K.minhas(a).length > 20 && avisou, 'juntou no mesmo objeto e avisou'); for (let i = 0; i < 5;
    i++) { K.po(a, 1); G.grava(); G.sobeJa(); } await T.espera(80); await G.sobeJa(); await T.espera(60); ok(maxJ === 1, 'uma escrita de cada vez'); ok(sets >= 1 && G.confere(dados.dados).po === a.po,
    'e chega lá, depois da recusa');
  global.claude = { use: () => new Promise(() => {}) }; ok(G.abre(), 'um banco que nunca responde não segura ninguém'); global.claude = { use: async () => null }; G.abre(); await T.espera(20);
    ok(G.nuvem === 'nao', 'sem banco, só aqui'); G.recomeca(); ok(K.minhas(G.g).length === 0 && G.g.vida === 1, 'começar de novo');
  ok(!T.erros.length, 'T.erros vazio: ' + T.erros[0]); console.log(falhas ? falhas + ' FALHAS de ' + n : 'tudo certo: ' + n + ' conferências, ' + partidas + ' partidas'); process.exit(falhas ? 1 : 0);
})();
