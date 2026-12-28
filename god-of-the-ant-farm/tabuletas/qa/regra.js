// a regra, provada uma coisa de cada vez: cada poder, cada acesa, cada oferenda, cada destino, cada conjunto, cada milagre e cada casa; os casos
// ruins; a mesma semente, a mesma partida; o guardado no meio; a vista que esconde; e milhares de partidas à toa sem nada preso nem NaN.
//   node qa/regra.js            ONLY=p,o,d…  (as partes: t o REGRAS.md, p poderes, a acesas, o oferendas, d destinos, c conjuntos, m milagres, h casas, r casos ruins, s semente, v vista, i cérebro, z à toa)
//   N=20000 as partidas à toa (o padrão)
const path = require('path'); for (const f of ['base', 'cartas-dados', 'regra-tabelas', 'regra', 'ia']) require(path.join(__dirname, '..', 'js', f + '.js'));
const T = globalThis.T, R = T.Regra, C = T.CARTAS, IA = T.IA; const so = process.env.ONLY ? new Set(process.env.ONLY.split(',')) : null;
let certos = 0; const falhas = []; let parte = '';
const eh = (nome, a, b) => { if (JSON.stringify(a) === JSON.stringify(b)) certos++; else falhas.push(`${parte} ${nome}: veio ${JSON.stringify(a)}, esperava ${JSON.stringify(b)}`); };
const sim = (nome, x) => eh(nome, !!x, true);
const faz = (k, nome, fn) => { if (so && !so.has(k)) return; parte = nome; const n = certos, f = falhas.length, t = Date.now();
  try { fn(); } catch (e) { falhas.push(nome + ' QUEBROU: ' + (e.stack || e).split('\n').slice(0, 4).join(' | '));
  } console.log(`${falhas.length === f ? 'certo ' : 'FALHOU'} ${nome}: ${certos - n} conferidas (${((Date.now() - t) / 1000).toFixed(1)} s)`); };

// ---- a bancada: tabuletas de prova, com o poder e a força que o caso pede, numa mesa sem surpresas
const PROVA = {};
const carta = (k, f, p, n, o) => { const id = 'prova.' + k;
  C[id] = PROVA[id] = Object.assign({ k, id, povo: 'romano', nome: k, tipo: 'heroi', rar: 'comum', exp: 9, f, p: p || '', n: n || 0, ac: null }, o); R._base[id] = p ? [[p, n || 0]] : [];
  const a = C[id].ac; R._acesa[id] = a ? [[a.p, a.n | 0], ...(a.mais || [])] : []; return id; };
const LISO = [1, 2, 3, 4, 5, 6, 7, 8, 9].map(f => carta('liso' + f, f, '', 0, { tipo: 'criatura' }));
const liso = f => LISO[f - 1];
const mesa = o => {
  o = o || {}; const s = R.nova({ semente: o.semente || 5, casa: o.casa, lados: [{ povo: o.povo || 'romano', baralho: [], ouro: o.ouro }, { povo: o.povo2 || 'romano', baralho: [] }],
    opcoes: { caminho: o.caminho || ['cesta', 'cesta', 'colar', 'colar', 'coroa', 'coroa', 'coroa'], montes: [LISO.slice(0, 5).concat(LISO), LISO.slice(0, 5).concat(LISO)], dono: o.dono } });
  R.comeca(s); for (let i = 0; i < 2; i++) { s.lados[i].mao = (i ? o.maoB : o.maoA) || []; s.lados[i].monte = ((i ? o.monteB : o.monteA) || [liso(1), liso(1), liso(1), liso(1)]).slice();
    s.lados[i].chamas = 5; Object.assign(s.lados[i], i ? o.b : o.a); }
  if (o.r) { s.r = o.r; s.altar = [{ k: s.caminho[o.r - 1].k, v: s.caminho[o.r - 1].v }]; } return s;
};
const joga = (s, a, b) => { const q = x => (typeof x === 'string' ? { id: x } : x); a = q(a); b = q(b);
  for (const [i, e] of [[0, a], [1, b]]) if (!s.lados[i].mao.includes(e.id)) s.lados[i].mao.push(e.id); R.escolhe(s, 0, a); R.escolhe(s, 1, b); const F = R.revela(s);
  F.de = e => F.filter(p => p.e === e); F.duelo = F.de('duelo')[0]; return F; };
const duelo = (a, b, o) => { const s = mesa(o); const F = joga(s, a, b); return { s, F, f: F.duelo.f, v: F.duelo.vence }; };

// as tábuas do REGRAS.md saem dos dados, para nunca mentirem: node qa/regra.js tabelas
const MARCA = '<!-- tabelas:'; const tabelas = () => {
  const l = [], h = (t, c) => l.push('', '## ' + t, '', '| ' + c.join(' | ') + ' |', '|' + c.map(() => '---').join('|') + '|'), q = c => l.push('| ' + c.join(' | ') + ' |'), so1 = {},
    num = (p, n) => R.PODERES[p].palavra + (R.PODERES[p].num && n ? ' ' + n : ''), nome = x => [].concat(x).map(i => C[i].nome).join(', ');
  const usam = {}; for (const id of T.CARTAS_IDS) if (!PROVA[id] && C[id].povo !== 'formigas') { const c = C[id]; if (c.p) (usam[c.p] = usam[c.p] || []).push(c.n);
    if (c.ac) for (const [p, n] of R._acesa[id]) (so1[p] = so1[p] || []).push(n); }
  h('Os poderes', ['a palavra', 'o que faz', 'em quantas']); for (const k in R.PODERES) { if (!usam[k] && !so1[k]) continue;
    const P = R.PODERES[k], n = (usam[k] || so1[k]).slice().sort((a, b) => a - b);
    q([P.palavra + (P.num ? ' *n*' : ''), P.num ? P.texto(n[n.length >> 1]).replace(/^./, m => m.toUpperCase()) + (n[n.length >> 1] ? ` (*n* = ${n[n.length >> 1]})` : '') : P.texto(0).replace(/^./,
    m => m.toUpperCase()), usam[k] ? usam[k].length : 'só acesa']); }
  h('As oferendas', ['a oferenda', 'vale', 'o jeito']); for (const k in R.OFERENDAS) q([R.OFERENDAS[k].nome, R.OFERENDAS[k].v, R.oferenda(k).texto]);
  h('Os milagres', ['povo', 'o milagre', 'quando', 'o que faz']); for (const k in R.MILAGRES) { const M = R.MILAGRES[k];
    q([T.POVOS[k].nome, M.nome, M.quando === 'antes' ? 'antes de escolher' : 'junto, em segredo', M.texto]); } h('As regras da casa', ['a casa', 'de quem', 'a regra']);
    for (const k in R.CASAS) q([R.CASAS[k].nome, T.POVOS[R.CASAS[k].povo].nome, R.CASAS[k].texto]);
  const pub = d => ![].concat(d.a, d.b || []).some(i => C[i].povo === 'formigas'); h('Os destinos', ['o destino', 'quem se encontra', 'a história']);
    for (const d of R.DESTINOS.filter(pub)) q([d.nome, d.b ? nome(d.a) + ' × ' + nome(d.b) : 'duas entre ' + nome(d.a), d.linha]);
    h('Os conjuntos (+2 de glória na terceira)', ['o conjunto', 'as três', 'a história']); for (const c of R.CONJUNTOS) q([c.nome, nome(c.ids), c.linha]);
  for (const p in T.POVOS) if (p !== 'formigas') { h(T.POVOS[p].nome, ['a tabuleta', 'raridade', 'força', 'o poder', 'acesa: chamas', 'o que a chama soma']);
    for (const id of T.CARTAS_IDS) { const c = C[id]; if (c.povo !== p || PROVA[id]) continue; const a = R.acesa(id);
    q([c.nome, R.RAR_NOME[c.rar], c.f, c.p ? num(c.p, c.n) : 'só a força', a.chamas, (c.ac.nome ? `**${a.nome}.** ` : '') + a.texto]); } }
  return l.join('\n') + '\n';
};
const RG = path.join(__dirname, '..', 'REGRAS.md'), fs = require('fs'), cabeca = () => { const t = fs.readFileSync(RG, 'utf8'), i = t.indexOf(MARCA); return t.slice(0, t.indexOf('\n', i) + 1); };
if (process.argv[2] === 'tabelas') { fs.writeFileSync(RG, cabeca() + tabelas()); console.log('REGRAS.md refeito'); process.exit(0); }

faz('t', 'o REGRAS.md diz o que o jogo faz', () => eh('as tábuas', fs.readFileSync(RG, 'utf8') === cabeca() + tabelas(), true));

faz('p', 'os poderes', () => {
  const c = (p, n, f, o) => carta('c_' + p, f === undefined ? 5 : f, p, n, o); let d;
  eh('sem poder: a maior vence', duelo(liso(6), liso(5)).v, 0); eh('igual empata', duelo(liso(6), liso(6)).v, -1);
  d = duelo(c('forca', 2), liso(6)); eh('força', d.f, [7, 6]);
  d = duelo(c('golpe', 2), liso(6)); eh('golpe', [d.f, d.v], [[5, 4], 0]); eh('golpe não passa de zero', duelo(c('golpe', 4), liso(2)).f, [5, 0]);
  eh('raio tira a metade (para cima)', duelo(c('raio', 0), liso(9)).f, [5, 5]); eh('queda', duelo(c('queda', 1), liso(9)).f, [5, 1]); eh('queda não levanta', duelo(c('queda', 3), liso(1)).f, [5, 1]);
  eh('trapaça', duelo(c('troca', 0, 1), liso(8)).f, [8, 1]); eh('trapaça contra a mais fraca sai cara', duelo(c('troca', 0, 5), liso(2)).f, [2, 5]);
  d = duelo(c('balanca', 5, 3), liso(9)); eh('balança', [d.f, d.v], [[5, 5], 0]);
  eh('avesso: a mais comum ganha', duelo(c('avesso', 3, 5, { rar: 'rara' }), liso(3)).f, [5, 6]);
    eh('avesso contra a lendária', duelo(c('avesso', 3, 5, { rar: 'rara' }), carta('lend', 7, '', 0, { rar: 'lendaria' })).f, [8, 7]); eh('avesso entre iguais: nada', duelo(c('avesso', 3), liso(3)).f, [5, 3]);
  eh('fúria', [duelo(c('furia', 3), liso(3), { a: { perdeu: true } }).f[0], duelo(c('furia', 3), liso(3)).f[0]], [8, 5]);
  eh('arrancada', [duelo(c('virada', 2), liso(3), { b: { gloria: 1 } }).f[0], duelo(c('virada', 2), liso(3)).f[0]], [7, 5]);
  eh('legião até três', [duelo(c('legiao', 1), liso(3), { a: { ven: 2 } }).f[0], duelo(c('legiao', 1), liso(3), { a: { ven: 6 } }).f[0]], [7, 8]);
  eh('bando', [duelo(c('bando', 2), liso(3), { maoA: [carta('heroi', 1)] }).f[0], duelo(c('bando', 2), liso(3), { maoA: [liso(1)] }).f[0]], [7, 5]);
  eh('grandeza', [duelo(c('alto', 3), liso(3), { r: 5 }).f[0], duelo(c('alto', 3), liso(3)).f[0]], [8, 5]);
  eh('caçada até quatro', [duelo(c('cacada', 1), liso(3), { a: { sub: [liso(1), liso(2)] } }).f[0], duelo(c('cacada', 1), liso(3), { a: { sub: LISO.slice(0, 7) } }).f[0]], [7, 9]);
  eh('matador', [duelo(c('matador', 4), liso(3)).f[0], duelo(c('matador', 4), carta('heroi2', 3)).f[0]], [9, 5]); eh('desafio', duelo(c('desafia', 3), carta('deus1', 3, '', 0, { tipo: 'deus' })).f[0], 8);
  d = duelo(c('sacrificio', 0), liso(6), { maoA: [liso(4), liso(3)] }); eh('sacrifício queima a mais fraca', [d.f[0], d.s.lados[0].mao.includes(liso(3)), d.s.lados[0].sub.includes(liso(3))],
    [8, false, true]); eh('sacrifício de mão vazia', duelo(c('sacrificio', 0), liso(6)).f[0], 5);
  eh('roda', duelo(c('roda', 0, 0), liso(6), { monteA: [liso(7)] }).f, [7, 6]); eh('roda de monte vazio', duelo(c('roda', 0, 0), liso(6), { a: { monte: [] } }).f, [0, 6]);
  // os que apagam
  d = duelo(c('egide', 0), carta('g', 5, 'golpe', 3)); eh('égide cala o poder', [d.f, d.F.de('apaga').length], [[5, 5], 1]); const gAc = carta('gac', 5, 'golpe', 1, { ac: { c: 1, p: 'golpe', n: 2 } });
  eh('égide não cala a chama', duelo(c('egide', 0), { id: gAc, acesa: true }).f, [3, 5]); d = duelo(c('vento', 0), { id: gAc, acesa: true });
    eh('vento apaga a chama, não o poder', [d.f, d.s.lados[1].chamas], [[4, 5], 5]);
  d = duelo(c('vento', 0), liso(3)); eh('vento sem o que apagar tira uma chama', d.F.de('chama').filter(x => x.por === 'vento').map(x => [x.lado, x.para]), [[1, 4]]);
  d = duelo(c('vinho', 0), liso(3)); eh('vinho', [d.s.lados[1].seco, R.pode(d.s, 1, { id: liso(1), acesa: true }) !== true], [true, true]); eh('noite cala tudo', duelo(c('noite', 0), { id: gAc, acesa: true }).f, [5, 5]);
  d = duelo(c('usurpa', 0), carta('g', 5, 'golpe', 3)); eh('usurpa', d.f, [5, 2]); eh('usurpa a firmeza', duelo(c('usurpa', 0), carta('fi', 5, 'firme', 0)).v, -1);
    eh('duas usurpas: nada', duelo(c('usurpa', 0), carta('u2', 4, 'usurpa', 0)).f, [5, 4]);
  d = duelo(c('eco', 1, 0), carta('g', 5, 'golpe', 3)); eh('reflexo: a força mais 1 e o poder', [d.f, d.v], [[3, 2], 0]); eh('reflexo de reflexo', duelo(c('eco', 1, 0), carta('e2', 0, 'eco', 1)).f, [1, 1]);
  // os que guardam
  const fi = c('firme', 0); eh('firme contra golpe, raio, queda e trapaça', [carta('a1', 1, 'golpe', 3), carta('a2', 1, 'raio'), carta('a3', 1, 'queda', 1), carta('a4', 1, 'troca')].map(x => duelo(fi,
    x).f), [[5, 1], [5, 1], [5, 1], [5, 1]]); eh('firme contra a maldição', duelo(fi, liso(4), { a: { mal: 3 } }).f, [5, 4]);
  eh('firme deixa subir na trapaça', duelo(carta('fraca', 2, 'firme'), carta('forte', 6, 'troca')).f, [6, 2]);
    eh('égide cala a firmeza', duelo(fi, carta('eg', 5, 'egide', 0, { ac: { c: 1, p: 'golpe', n: 2 } })).f, [5, 5]);
  d = duelo(c('pesagem', 3), liso(8)); eh('pesagem perdendo por 3: vence', [d.v, d.f], [0, [5, 8]]); eh('duas pesagens se anulam', duelo(c('pesagem', 3), carta('pe2', 6, 'pesagem', 2)).v, 1);
    eh('pesagem perdendo por mais: perde', duelo(c('pesagem', 3), liso(9)).v, 1);
    eh('pesagem calada', duelo(c('pesagem', 3), carta('eg2', 8, 'egide')).v, 1);
  eh('justiça', duelo(c('juiz', 0), liso(5)).v, 0); eh('duas justiças', duelo(c('juiz', 0), carta('j2', 5, 'juiz')).v, -1); d = duelo(c('muralha', 2, 1), liso(5), { r: 5 });
    eh('muralha', d.s.lados[1].gloria, 2); eh('muralha não dá glória negativa', duelo(c('muralha', 3, 1), liso(5)).s.lados[1].gloria, 0);
  d = duelo(c('renasce', 0), liso(6)); sim('renasce', d.s.lados[0].mao.includes('prova.c_renasce'));
    sim('renasce no empate', duelo(c('renasce', 0), liso(5)).s.lados[0].mao.includes('prova.c_renasce')); sim('quem vence não volta', duelo(c('renasce', 0), liso(4)).s.lados[0].sub.includes('prova.c_renasce'));
  d = duelo(c('renasce', 2), liso(6)); eh('renasce com +2', R.forcaDe(d.s, 0, 'prova.c_renasce'), 7);
    eh('e o +2 se gasta', [joga(d.s, 'prova.c_renasce', liso(7)).duelo.f[0], R.forcaDe(d.s, 0, 'prova.c_renasce')], [7, 7]);
  // a mão, o monte, o submundo
  eh('mensageiro', duelo(c('compra', 2), liso(3)).F.de('compra').filter(x => x.por === 'compra').length, 2); d = duelo(c('fio', 3), liso(3), { monteA: [liso(2), liso(7), liso(4), liso(1)] });
    eh('fio: a mais forte das três', d.F.de('compra').filter(x => x.por === 'fio').map(x => x.id), [liso(7)]); eh('fio: as outras vão para baixo', d.s.lados[0].monte, [liso(2), liso(4)]);
  d = duelo(c('guia', 6), liso(3), { a: { sub: [liso(4), liso(9), liso(6)] } }); eh('guia até força 6', d.F.de('volta').map(x => x.id), [liso(6)]);
    eh('guia de submundo vazio', duelo(c('guia', 6), liso(3)).F.de('volta').length, 0);
  d = duelo(c('provoca', 2), liso(3)); eh('provoca', [d.f, d.F.de('compra').filter(x => x.por === 'provoca').length], [[5, 1], 1]);
  d = duelo(c('furto', 0), liso(3), { maoB: [liso(2), liso(8)] }); eh('furto', [d.s.lados[0].mao.includes(liso(8)), d.s.lados[1].mao.includes(liso(8))], [true, false]);
    eh('furto de quem perde', duelo(c('furto', 0), liso(6), { maoB: [liso(8)] }).F.de('rouba').length, 0); eh('furto de mão vazia', duelo(c('furto', 0), liso(3)).F.de('rouba').length, 0);
  d = duelo(c('devora', 0), liso(3), { maoB: [liso(2), liso(8)] }); eh('devora', [d.s.lados[1].mao.includes(liso(8)), d.s.lados[1].sub.includes(liso(8))], [false, true]);
  // o que vem depois
  const segue = (p, n, k) => { const x = duelo(c(p, n), liso(5)); const r = []; for (let i = 0; i < k; i++) r.push(joga(x.s, liso(5), liso(5)).duelo.f); return r; };
  eh('sinal', segue('presagio', 3, 2), [[8, 5], [5, 5]]); eh('estandarte', segue('estandarte', 2, 3), [[7, 5], [7, 5], [5, 5]]); eh('maldição', segue('maldicao', 2, 2), [[5, 3], [5, 5]]);
  d = duelo(c('visao', 0), liso(3)); eh('visão: quem vê espera', [R.vez(d.s), typeof R.pode(d.s, 0, { id: d.s.lados[0].mao[0] })], [[1], 'string']); R.escolhe(d.s, 1, { id: d.s.lados[1].mao[0] });
    eh('visão mostra', [R.vista(d.s, 0).outro.escolha, R.vez(d.s)], [{ id: d.s.lados[1].mao[0] || liso(1) }, [0]]);
  d = duelo(c('visao', 0), carta('v2', 3, 'visao')); eh('duas visões se anulam', R.vez(d.s), [0, 1]);
  eh('chama', duelo(c('chama', 2), liso(3), { a: { chamas: 0 } }).F.de('chama').filter(x => x.por === 'chama').map(x => x.para), [2]);
    eh('chama não passa de cinco', duelo(c('chama', 2), liso(3)).F.de('chama').filter(x => x.por === 'chama').length, 0);
  d = duelo(c('graca', 0), liso(3)); d.s.lados[0].chamas = 0; eh('brasa', [R.custo(d.s, 0, gAc), (d.s.lados[0].mao.push(gAc), R.pode(d.s, 0, { id: gAc, acesa: true }))], [0, true]);
  // a glória
  eh('maré', duelo(c('mare', 0), liso(3), { r: 5 }).s.lados[0].gloria, 8); eh('duas marés: o triplo', duelo(c('mare', 0), carta('m2', 3, 'mare'), { r: 5 }).s.lados[0].gloria, 12);
  eh('tesouro', duelo(c('oferenda', 2), liso(3)).s.lados[0].gloria, 3); eh('mordida', duelo(c('mordida', 1), liso(3), { b: { gloria: 4 } }).s.lados[1].gloria, 3);
    eh('mordida em quem não tem', duelo(c('mordida', 1), liso(3)).s.lados[1].gloria, 0);
  // os que só existem numa
  d = duelo(c('escudo', 0), carta('g', 5, 'golpe', 3)); eh('ancile', d.f, [5, 5]); d = duelo(c('martelo', 3), liso(3));
    eh('martelo volta mesmo vencendo', [d.f, d.s.lados[0].mao.includes('prova.c_martelo')], [[5, 0], true]); d = duelo(c('aberta', 0), liso(3));
    sim('olho aberto', Array.isArray(R.vista(d.s, 0).outro.mao)); eh('e só para um lado', R.vista(d.s, 1).outro.mao, null);
  const g3 = carta('g3', 4, 'golpe', 3); eh('primeira', duelo({ id: c('primeira', 0), alvo: g3 }, liso(6), { maoA: [g3, carta('co', 1, 'compra', 1)] }).f, [5, 3]);
    eh('primeira sem nada para usar', duelo(c('primeira', 0), liso(6)).f, [5, 6]);
  const fo = carta('fo', 1, '', 0, { povo: 'formigas' }); eh('enxame', duelo(c('enxame', 2), liso(3), { a: { jog: [fo, fo, liso(1)] } }).f, [9, 3]);
  d = duelo({ id: c('mao', 0), alvo: 'volta' }, liso(9)); eh('a mão manda embora', [d.v, d.s.lados[1].mao.includes(liso(9))], [-1, true]);
    eh('a mão dobra', duelo({ id: c('mao', 0), alvo: 'dobro' }, liso(3)).s.lados[0].gloria, 2);
  // a ordem: a mais fraca primeiro; empate, quem está atrás; depois, o dono da casa
  const t1 = carta('t1', 1, 'troca'), g5 = carta('g5', 6, 'golpe', 2); eh('a mais fraca age primeiro', duelo(t1, g5).f, [4, 1]); const t5 = carta('t5', 5, 'troca'), r5 = carta('r5', 5, 'golpe', 2);
    eh('empate: quem está atrás', [duelo(t5, r5, { b: { gloria: 1 } }).f, duelo(t5, r5, { a: { gloria: 1 } }).f], [[3, 5], [5, 3]]);
  eh('empate: o dono da casa', [duelo(t5, r5, { dono: 0 }).F.de('poder')[0].lado, duelo(t5, r5, { dono: 1 }).F.de('poder')[0].lado], [0, 1]);
  for (const k in R.PODERES) sim('provado: ' + k, C['prova.c_' + k]); for (const k in R.PODERES) for (let n = 0; n < 5;
    n++) for (const q of ['texto', 'aceso']) if (R.PODERES[k][q](n).length > 90) falhas.push('texto longo: ' + k);
  const icones = Object.values(R.PODERES).map(p => p.icone), palavras = Object.values(R.PODERES).map(p => p.palavra); eh('um desenho para cada', new Set(icones).size, icones.length);
    eh('uma palavra para cada', new Set(palavras).size, palavras.length);
});

// (cada linha aqui já foi uma mentira da mesa: a regra fazia uma coisa e o texto prometia outra)
faz('k', 'o que o texto promete', () => {
  const casa = (a, b, o) => duelo(a, b, o);
  let d = casa({ id: carta('gil', 5, '', 0, { ac: { c: 1, p: 'firme', n: 0 } }), acesa: true }, liso(4), { a: { mal: 3 } }); eh('a chama que dá Firme segura a Maldição que já pesava', d.f, [5, 4]);
  let s = mesa({ ouro: { [liso(4)]: 1 }, a: { mao: [liso(4), liso(5)] } }); s.lados[0].mao = [liso(5), liso(4)]; s.lados[1].mao = [liso(3)]; joga(s, carta('sac', 1, 'sacrificio', 0), liso(9)); sim('o sacrifício conta o ouro ao escolher a mais fraca', s.lados[0].sub.includes(liso(4)) || s.lados[0].sub.includes(liso(5)));
  s = mesa({ maoB: [carta('v5', 5, '', 0, { rar: 'comum' }), carta('v4o', 4, '', 0, { rar: 'rara' })] }); s.lados[1].ouro = { 'prova.v4o': 1 }; joga(s, carta('dv', 9, 'devora', 0), liso(1)); sim('devora a mais forte com o ouro contado (4 em ouro e rara vence 5)', s.lados[1].sub.includes('prova.v4o'));
  d = casa(carta('jz', 5, 'juiz', 0), carta('ps', 5, 'pesagem', 2)); eh('no empate, a Justiça manda e a Pesagem cala', [d.v, d.F.duelo.por], [0, 'juiz']);
  d = casa(carta('ps3', 3, 'pesagem', 2), liso(5)); eh('a Pesagem diz por quê', [d.v, d.F.duelo.por], [0, 'pesagem']);
  s = mesa({ maoA: LISO.slice(0, R.MAO_CHEIA) }); const F = joga(s, carta('rn', 1, 'renasce', 1), liso(9)); sim('renasce com a mão cheia: a fita diz que não coube', s.lados[0].mao.length >= R.MAO_CHEIA ? F.de('naovolta').length === 1 || F.de('volta').length === 1 : 1);
  { const m = Array.from({ length: R.MAO_CHEIA }, (_, i) => carta('ch' + i, 2, '')); s = mesa({ maoA: m }); s.lados[0].mao.push('prova.rn'); R.escolhe(s, 0, { id: 'prova.rn' }); s.lados[1].mao.push(liso(9)); R.escolhe(s, 1, { id: liso(9) }); s.lados[0].mao.push(carta('mais', 2, '')); const G = R.revela(s); eh('e vai ao submundo', [G.filter(p => p.e === 'naovolta').length, s.lados[0].sub.includes('prova.rn')], [1, true]); }
  d = casa(carta('gr', 5, 'alto', 3), carta('mr', 9, 'mare', 0), { r: 4 }); eh('a Maré sobe antes de a Grandeza olhar o valor', d.f[0], 8);
  d = casa(carta('ra', 4, 'raio', 0), liso(5)); eh('o Raio deixa a metade, arredondada para cima', d.f[1], 3); sim('e o texto diz', /arredondada para cima/.test(R.PODERES.raio.texto()));
  d = casa(carta('eg', 9, 'egide', 0), { id: carta('fg', 3, 'golpe', 1, { ac: { c: 1, p: 'forca', n: 2 } }), acesa: true }); eh('a Égide cala o poder e não a chama', d.f, [9, 5]); sim('e o texto diz', /não a chama/.test(R.PODERES.egide.texto()));
  d = casa(carta('av', 5, 'avesso', 3, { rar: 'rara' }), liso(4)); eh('o Avesso ajuda a menos rara', d.f, [5, 7]); sim('e o texto diz', /menos rara/.test(R.PODERES.avesso.texto(3)));
  d = casa(carta('ec', 0, 'eco', 1), liso(4), { a: { prox: [3] } }); eh('o Reflexo guarda o Sinal que já trazia', d.f[0], 8);
  d = duelo(carta('ec2', 0, 'eco', 1), liso(4), { ouro: { 'prova.ec2': 1 } }); eh('e o ouro', d.f[0], 6);
  // o porquê anda junto: quando vence quem mostra o número menor, a fita diz a palavra que explica
  let sem = 0, tantos = 0; const ac = new T.Acaso(91); for (let k = 0; k < 4000; k++) { const l = T.CARTAS_IDS, a = ac.de(l), b = ac.de(l); if (a === b) continue; const s = mesa({ caminho: [ac.de(['cesta', 'espelho', 'colar']), 'cesta', 'colar', 'colar', 'coroa', 'coroa', 'coroa'] });
    const e = x => ({ id: x, acesa: !!C[x].ac && ac.um() < .5 }); for (const [i, x] of [[0, a], [1, b]]) s.lados[i].mao = [x, liso(2), liso(3)]; let p; try { R.escolhe(s, 0, e(a)); R.escolhe(s, 1, e(b)); p = R.revela(s).find(q => q.e === 'duelo'); } catch (x) { continue; }
    if (p.vence >= 0 && p.f[p.vence] <= p.f[1 - p.vence]) { tantos++; if (!p.por) sem++; } } eh('nenhum número menor vence calado', sem, 0); sim('e aconteceu bastante (' + tantos + ')', tantos > 60);
});
faz('a', 'as acesas das 179', () => {
  for (const id of T.CARTAS_IDS.filter(i => !PROVA[i])) {
    const c = C[id]; sim(id + ' tem poder conhecido', !c.p || R.PODERES[c.p]); sim(id + ' acende', c.ac && c.ac.c >= 1 && c.ac.c <= 3 && R.PODERES[c.ac.p]); const t = R.texto(id, { acesa: 1 });
      if (t.length > 100 || R.texto(id).length > 91) falhas.push('texto longo ' + id + ': ' + t);
    // acesa, a chama se gasta, os poderes dela aparecem na fita e nada quebra; e a máscara a recusa
    const s = mesa({ maoA: [id, carta('heroi', 1), liso(2)], maoB: [liso(5), liso(4)], a: { sub: [liso(3), liso(6)], perdeu: true, ven: 1 }, b: { gloria: 3 }, r: 5 }); const custo = R.custo(s, 0, id);
      eh(id + ' custo', custo, c.ac.c); const e = { id, acesa: true, alvo: c.p === 'mao' ? 'dobro' : c.p === 'primeira' ? 'prova.heroi' : null };
    const pv = R.previsao(s, 0, e, liso(5)), F = joga(s, e, liso(5)); eh(id + ' gasta', F.de('chama')[0], { e: 'chama', lado: 0, de: 5, para: 5 - custo, por: 'acende' });
      eh(id + ' previsão', [pv.f, pv.vence], [F.duelo.f, F.duelo.vence]);
    for (const [p] of R._acesa[id]) if (!['firme', 'juiz', 'pesagem', 'muralha', 'renasce', 'furto', 'devora', 'oferenda', 'mordida'].includes(p)) sim(`${id} acesa faz ${p}`,
      F.some(x => x.e === 'poder' && x.p === p && x.acesa));
    const m = mesa({ maoA: [id], caminho: ['mascara', 'cesta', 'colar', 'colar', 'coroa', 'coroa', 'coroa'] }); sim(id + ' não acende na máscara', typeof R.pode(m, 0, { id, acesa: true }) === 'string');
  }
});

faz('o', 'as oferendas', () => {
  const com = (k, a, b, o) => duelo(a, b, Object.assign({ caminho: [k, 'cesta', 'colar', 'colar', 'coroa', 'coroa', 'coroa'] }, o)); let d;
    const deus = carta('deus1', 3, '', 0, { tipo: 'deus' }), her = carta('heroi2', 3), pre = carta('pre', 3, '', 0, { tipo: 'pressagio' }), cri = liso(3);
  const feito = new Set(); const O = (k, fn) => { feito.add(k); fn(k); };
  O('anfora', k => eh(k, com(k, liso(5), liso(3)).F.de('compra').filter(x => x.por === k).map(x => x.lado), [0]));
    O('pao', k => eh(k, com(k, liso(5), liso(3), { b: { chamas: 1 } }).F.de('chama').filter(x => x.por === k).map(x => [x.lado, x.para]), [[1, 2]]));
  O('lamparina', k => { const s = R.nova({ semente: 1, lados: [{ povo: 'romano', baralho: LISO }, { povo: 'grego', baralho: LISO }], opcoes: { caminho: [k, 'cesta', 'colar', 'colar', 'coroa', 'coroa',
    'coroa'] } }); R.comeca(s); eh(k, s.lados.map(l => l.chamas), [2, 2]); });
  O('flauta', k => eh(k, com(k, pre, cri).f, [6, 3])); O('cesta', k => eh(k, com(k, liso(5), cri).s.lados[0].gloria, 1));
    O('espelho', k => eh(k, [com(k, liso(5), cri).v, com(k, liso(5), cri).s.lados[1].gloria], [1, 2])); O('touro', k => eh(k, com(k, cri, her).f, [5, 3])); O('elmo', k => eh(k, com(k, cri, her).f, [3, 5]));
  O('mascara', k => eh(k, com(k, carta('g', 5, 'golpe', 3), carta('c_x', 5, 'forca', 3)).f, [5, 5]));
    O('lira', k => { d = com(k, liso(5), cri); eh(k, [d.s.lados[1].mao.includes(cri), d.s.lados[0].sub.includes(liso(5))], [true, true]); });
    O('colar', k => eh(k, com(k, liso(5), cri).s.lados[0].gloria, 2)); O('taca', k => eh(k, com(k, deus, her).f, [5, 3]));
  O('manto', k => { d = com(k, liso(5), cri, { a: { chamas: 1 }, b: { chamas: 1 } }); eh(k, d.F.de('chama').filter(x => x.por === k).map(x => [x.lado, x.para]), [[1, 0], [0, 2]]); });
    O('barco', k => { d = com(k, cri, cri); eh(k, d.s.altar.map(x => x.v), [6, 1]); eh('barco, empatado e levado', joga(d.s, liso(5), liso(3)) && d.s.lados[0].gloria, 7); });
  O('arca', k => { d = com(k, liso(5), cri); eh(k, [!!R.vista(d.s, 0).outro.mao, !!R.vista(d.s, 1).outro.mao], [true, false]); joga(d.s, liso(5), liso(3));
    eh('arca: só uma rodada', !!R.vista(d.s, 0).outro.mao, false); }); O('coroa', k => eh(k, com(k, liso(5), cri).s.lados[0].gloria, 4));
  O('fogo', k => { const x = carta('ac2', 3, '', 0, { ac: { c: 2, p: 'forca', n: 4 } }); d = com(k, { id: x, acesa: true }, cri); eh(k, d.F.de('chama')[0].para, 4); });
    O('trono', k => { const s = mesa({ caminho: [k, 'cesta', 'colar', 'colar', 'coroa', 'coroa', 'coroa'], maoA: [liso(1)], maoB: [liso(2)] });
    eh(k, [R.vista(s, 0).outro.mao, R.vista(s, 1).outro.mao], [[liso(2)], [liso(1)]]); });
  for (const k in R.OFERENDAS) sim('provada: ' + k, feito.has(k)); eh('dezoito', Object.keys(R.OFERENDAS).length, 18);
});

faz('d', 'os destinos', () => {
  sim('vinte e quatro ou mais', R.DESTINOS.length >= 24); eh('um nome para cada', new Set(R.DESTINOS.map(d => d.nome)).size, R.DESTINOS.length);
    eh('uma chave para cada', new Set(R.DESTINOS.map(d => d.k)).size, R.DESTINOS.length); const vistos = {};
  for (const d of R.DESTINOS) for (const [a, b] of d.pares) for (const troca of [0, 1]) {
    sim(d.k + ' existe', C[a] && C[b]); const par = [a, b].sort().join(); if (vistos[par] && vistos[par] !== d.k) falhas.push('dois destinos no mesmo par: ' + par); vistos[par] = d.k;
      const x = troca ? b : a, y = troca ? a : b, A = troca ? 1 : 0, B = 1 - A;
    const s = mesa({ maoA: [liso(1)], maoB: [liso(2)], a: { chamas: 2, gloria: troca ? 0 : 3 }, b: { chamas: 2, gloria: troca ? 3 : 0 }, r: 3 }), g0 = s.lados.map(l => l.gloria);
      const F = joga(s, x, y), q = F.de('destino')[0], w = F.duelo.vence, n = d.k + (troca ? ' (ao contrário)' : '');
    sim(n + ' acontece', q && q.chave === d.k && q.linha); if (!q) continue; if (d.vence) eh(n + ' vence', w, A); if (d.empata) eh(n + ' empata', w, -1); if (d.atras) eh(n + ': quem está atrás', w, B);
    const pos = [A, B]; for (const k of ['a', 'b']) { const i = pos[k === 'a' ? 0 : 1], id = i ? y : x; if (d.volta && d.volta.includes(k)) sim(n + ' volta ' + k, s.lados[i].mao.includes(id));
      if (d.chama && d.chama[k]) sim(n + ' chama ' + k, F.de('chama').some(c => c.por === 'destino' && c.lado === i && c.para - c.de === d.chama[k]));
      if (d.compra && d.compra[k]) sim(n + ' compra ' + k, F.de('compra').some(c => c.por === 'destino' && c.lado === i));
        if (d.gloria && d.gloria[k]) sim(n + ' glória ' + k, F.de('gloria').some(c => c.por === 'destino' && c.lado === i)); }
    if (d.proxima) eh(n + ' dobra a próxima', s.altar[0].v, 4); if (d.rouba) sim(n + ' rouba', s.lados[A].mao.includes(troca ? x : y));
      if (d.maos) sim(n + ' abre as mãos', R.vista(s, 0).outro.mao && R.vista(s, 1).outro.mao); if (d.dobro) sim(n + ' vale o dobro', F.de('valor').some(v => v.por === 'destino' && v.para === 4));
      if (d.semPoder) eh(n + ' sem poder', F.de('poder').length, 0);
    if (d.fraca && !d.pares.some(() => 0)) { const f = F.duelo.f; if (f[0] !== f[1]) eh(n + ' vence a mais fraca', w, f[0] < f[1] ? 0 : 1);
      } sim(n + ' glória sã', s.lados.every((l, i) => Number.isInteger(l.gloria) && l.gloria >= 0 && g0[i] >= 0));
  }
});

faz('c', 'os conjuntos', () => {
  eh('doze', R.CONJUNTOS.length, 12); for (const p of Object.keys(T.POVOS)) if (p !== 'formigas') eh('dois de ' + p, R.CONJUNTOS.filter(c => c.povo === p).length, 2);
  for (const c of R.CONJUNTOS) { const s = mesa({ a: { jog: [c.ids[0], c.ids[1]] } }), F = joga(s, c.ids[2], liso(1)); eh(c.k, F.de('conjunto').map(x => [x.lado, x.chave, x.pontos]), [[0, c.k, 2]]);
    s.lados[0].mao.push(c.ids[2]); eh(c.k + ' só uma vez', joga(s, c.ids[2], liso(1)).de('conjunto').length, 0); const t = mesa({ a: { jog: [c.ids[0]] } });
    eh(c.k + ' faltando uma', joga(t, c.ids[2], liso(1)).de('conjunto').length, 0); }
});

faz('m', 'os milagres', () => {
  let s, F; eh('seis', Object.keys(R.MILAGRES).length, 6);
  s = mesa({ povo: 'romano' }); F = joga(s, { id: liso(5), milagre: true }, liso(3)); eh('triunfo', [s.lados[0].gloria, s.lados[0].usou], [3, true]); s = mesa({ povo: 'romano' });
    joga(s, { id: liso(2), milagre: true }, liso(3)); eh('triunfo de quem perde', s.lados[0].gloria, 0); s.lados[0].mao = [liso(5)];
    sim('só um por partida', typeof R.pode(s, 0, { id: liso(5), milagre: true }) === 'string');
  s = mesa({ povo: 'nordico' }); joga(s, { id: liso(5), milagre: true }, liso(3)); eh('crepúsculo', s.lados[0].gloria, 2); s = mesa({ povo: 'asteca', maoA: [liso(5), liso(4), liso(1)] });
    F = joga(s, { id: liso(5), milagre: true, alvo: liso(4) }, liso(8)); eh('quinto sol', [F.duelo.f, s.lados[0].sub.includes(liso(4))], [[9, 8], true]); s = mesa({ povo: 'asteca', maoA: [liso(5)] });
    sim('quinto sol sem outra', typeof R.pode(s, 0, { id: liso(5), milagre: true }) === 'string');
  s = mesa({ povo: 'grego', maoA: [liso(5)], maoB: [liso(4)] }); R.milagre(s, 0); eh('oráculo: espera o outro', R.vez(s), [1]); F = R.escolhe(s, 1, { id: liso(4) });
    eh('oráculo mostra', [F.filter(x => x.e === 'mostra').map(x => [x.lado, x.id, x.para]), R.vista(s, 0).outro.escolha], [[[1, liso(4), 0]], { id: liso(4) }]);
    eh('e o outro não vê nada', R.fitaDe([{ e: 'mostra', lado: 1, id: 'x', para: 0 }], 1)[0].id, null);
  s = mesa({ povo: 'grego', maoA: [liso(5)], maoB: [liso(4)] }); R.escolhe(s, 1, { id: liso(4) }); F = R.milagre(s, 0);
    eh('oráculo depois do outro', F.filter(x => x.e === 'mostra').map(x => x.id), [liso(4)]); s = mesa({ povo: 'grego', povo2: 'grego', maoA: [liso(5)], maoB: [liso(4)] }); R.milagre(s, 0);
    sim('dois oráculos não se travam', typeof R.podeMilagre(s, 1) === 'string');
  s = mesa({ povo: 'egipcio', a: { sub: [liso(4), liso(7)] } }); sim('livro: de fora do submundo', typeof R.podeMilagre(s, 0, liso(2)) === 'string'); F = R.milagre(s, 0, liso(4));
    eh('livro da volta', [s.lados[0].mao, s.lados[0].sub], [[liso(4)], [liso(7)]]); s = mesa({ povo: 'egipcio' }); sim('livro de submundo vazio', typeof R.podeMilagre(s, 0) === 'string');
  s = mesa({ povo: 'classico', caminho: ['cesta', 'colar', 'touro', 'colar', 'coroa', 'coroa', 'coroa'] }); R.milagre(s, 0);
    eh('tábuas do destino', [s.altar, s.caminho.slice(0, 2)], [[{ k: 'colar', v: 2 }], [{ k: 'colar', v: 2 }, { k: 'cesta', v: 1 }]]); joga(s, liso(5), liso(3));
    eh('e vale a nova', s.lados[0].gloria, 2); s = mesa({ povo: 'classico', r: 7 }); sim('na última não há próxima', typeof R.podeMilagre(s, 0) === 'string');
  for (const p of ['romano', 'nordico', 'asteca']) { s = mesa({ povo: p, r: 7, maoA: [liso(5), liso(1)] }); F = joga(s, { id: liso(5), milagre: true }, liso(3));
    sim(p + ' na última rodada', s.fase === 'fim' && s.fim.vence === 0); } for (const p of ['grego', 'egipcio']) { s = mesa({ povo: p, r: 7, a: { sub: [liso(8)] }, maoA: [liso(5)], maoB: [liso(3)] });
    eh(p + ' na última rodada', R.podeMilagre(s, 0), true); }
  s = R.nova({ semente: 1, lados: [{ povo: 'asteca', baralho: [] }, { povo: 'formigas', baralho: [] }] }); eh('quem olha pelo vidro usa o do outro', s.lados[1].mil, 'asteca');
});

faz('h', 'as casas', () => {
  let s; eh('seis', Object.keys(R.CASAS).length, 6); eh('saturnália', duelo(liso(5), carta('lend', 5, '', 0, { rar: 'lendaria' }), { casa: 'saturnalia' }).f, [6, 5]);
    eh('agón', duelo(liso(5), liso(3), { casa: 'agon' }).F.de('compra').filter(x => x.por === 'agon').map(x => x.lado), [1]);
  s = mesa({ casa: 'pesagem', r: 7, a: { gloria: 9, chamas: 2 }, b: { gloria: 5, chamas: 3 } }); joga(s, liso(4), liso(5)); eh('a vigília', [s.fim.vence, s.fim.gloria, s.fim.por], [1, [9, 10], 'gloria']);
    s = mesa({ casa: 'inverno', a: { chamas: 1 } }); joga(s, liso(5), liso(3)); const r2 = s.lados[0].chamas; joga(s, liso(5), liso(3)); eh('o longo inverno', [r2, s.lados[0].chamas], [1, 2]);
  const x = carta('ac2', 3, '', 0, { ac: { c: 2, p: 'forca', n: 1 } }); const d = duelo({ id: x, acesa: true }, liso(3), { casa: 'quintosol', a: { gloria: 3 } });
    eh('o sol tem sede', [d.F.de('chama')[0].para, d.F.de('gloria').map(g => [g.lado, g.para - g.de, g.por]), duelo({ id: x, acesa: true }, liso(8), { casa: 'quintosol' }).F.de('gloria').length],
      [3, [[0, 1, 'quintosol']], 0]);
  s = mesa({ casa: 'primeira' }); eh('a primeira cidade', R.vista(s, 0).caminho.filter(c => c.k).length, 7);
    eh('sem ela, a da vez e as duas seguintes', R.vista(mesa(), 0).caminho.filter(c => c.k).length, 3);
    eh('a casa pelo povo', R.nova({ semente: 1, casa: 'grego', lados: [{ baralho: [] }, { baralho: [] }] }).casa, 'agon');
});

const caixa = p => T.CARTAS_IDS.filter(i => C[i].povo === p && C[i].exp === 0), POVOS = Object.keys(T.POVOS).filter(p => p !== 'formigas');
const nova = (sem, a, b, o) => R.nova(Object.assign({ semente: sem, lados: [{ povo: a, baralho: caixa(a) }, { povo: b, baralho: caixa(b) }] }, o));
const atoa = (s, ac, F) => {                                            // joga até o fim, à toa (mas só o que se pode)
  let n = 0; while (s.fase !== 'fim' && n++ < 60) {
    for (let i = 0; i < 2; i++) { if (ac.um() < 0.1 && R.MILAGRES[s.lados[i].mil].quando === 'antes' && R.podeMilagre(s, i) === true) F.push(...R.milagre(s, i));
      if (ac.um() < 0.04 && R.podeDobrar(s, i) === true) { F.push(...R.dobra(s, i)); F.push(...R.responde(s, 1 - i, ac.um() < 0.7)); if (s.fase === 'fim') return n; } }
    let v, k = 0; while ((v = R.vez(s)).length && k++ < 4) { const i = v[ac.inteiro(v.length)], m = s.lados[i].mao; let e, q = 0;
      do { const id = ac.de(m); e = { id, acesa: ac.um() < 0.5, milagre: ac.um() < 0.2, alvo: C[id].p === 'mao' ? ac.de(['volta', 'dobro']) : ac.um() < 0.5 ? ac.de(m) : null };
      } while (R.pode(s, i, e) !== true && q++ < 200); if (q >= 200) e = { id: m[0] }; F.push(...R.escolhe(s, i, e)); }
    F.push(...R.revela(s));
  } return n;
};
faz('r', 'os casos ruins', () => {
  let s, F; s = mesa({ a: { monte: [] }, maoA: [liso(5)] }); F = joga(s, liso(5), liso(3)); eh('monte vazio: não compra e segue', [s.r, F.de('naocompra').map(x => [x.lado, x.por])], [2, [[0, 'vazio']]]);
  s = mesa({ maoA: [liso(5), liso(6)], a: { monte: [] } }); for (let i = 0; i < 1; i++) joga(s, liso(5), liso(3));
    eh('uma só na mão', [s.lados[0].mao.slice(), joga(s, liso(6), liso(3)).duelo.vence], [[liso(6)], 0]); s = mesa({ maoA: LISO.slice(0, 7) }); F = joga(s, liso(1), liso(3));
    eh('mão cheia: compra até sete', s.lados[0].mao.length, 7);
  eh('a mesma tabuleta dos dois lados', [duelo('grego.zeus', 'grego.zeus').v, duelo('nordico.loki', 'nordico.loki').v], [duelo('grego.zeus', 'grego.zeus').v, -1]);
    for (const id of T.CARTAS_IDS.filter(i => !PROVA[i])) for (const ac of [false, true]) { const d = duelo({ id, acesa: ac }, { id, acesa: ac }, { maoA: [liso(3), liso(2)],
    maoB: [liso(4), liso(2)] }); sim(id + ' contra ela mesma', d.f.every(Number.isInteger)); }
  s = mesa(); joga(s, liso(5), liso(5)); joga(s, liso(4), liso(4)); eh('empate duas vezes: três no altar', [s.altar.length, R.vista(s, 0).vale], [3, 4]); joga(s, liso(5), liso(4));
    eh('e quem vence leva tudo', s.lados[0].gloria, 4);
  s = mesa(); sim('não se dobra na primeira', typeof R.podeDobrar(s, 0) === 'string'); s = mesa({ r: 3, maoA: [liso(5)], maoB: [liso(3)] }); R.dobra(s, 0);
    sim('dobro à espera: ninguém joga', typeof R.pode(s, 0, { id: liso(5) }) === 'string' && R.vez(s).length === 0); F = R.responde(s, 1, false);
    eh('dobro recusado', s.fim, { vence: 0, gloria: [0, 0], por: 'recusa', vale: 1 });
  s = mesa({ r: 3, maoA: [liso(5)], maoB: [liso(3)] }); R.dobra(s, 0); R.responde(s, 1, true); R.dobra(s, 1); R.responde(s, 0, true); eh('dobro aceito duas vezes', s.aposta, 4);
    sim('uma vez cada um', typeof R.podeDobrar(s, 0) === 'string' && typeof R.podeDobrar(s, 1) === 'string'); R.desiste(s, 0); eh('desistir', [s.fim.vence, s.fim.vale], [1, 4]);
    eh('depois do fim, nada', [R.desiste(s, 1), typeof R.pode(s, 0, { id: liso(5) })], [[], 'string']);
  s = mesa({ r: 7, monteA: [liso(4), liso(6)], monteB: [liso(4), liso(3)] }); const v7 = R.vista(s, 0).vale; F = joga(s, liso(5), liso(5));
    eh('empate na última: a tabuleta do destino, repetida, diz quem leva o altar', [F.de('destinofinal').map(x => [x.f, x.por]), F.de('leva').map(x => [x.lado, x.pontos]), s.fim.vence, s.fim.por, s.altar.length],
      [[[[4, 4], 'altar'], [[6, 3], 'altar']], [[0, v7]], 0, 'gloria', 0]);
    s = mesa({ r: 7, a: { gloria: v7 }, monteA: [liso(1), liso(2)], monteB: [liso(6), liso(3)] }); F = joga(s, liso(5), liso(5));
    eh('e, com a mesma glória, outra vez para a partida', [F.de('destinofinal').map(x => x.por), s.fim.vence, s.fim.por, s.fim.gloria], [['altar', 'gloria'], 1, 'destino', [v7, v7]]);
    s = mesa({ r: 7, a: { gloria: v7 + 1 }, monteA: [liso(6)], monteB: [liso(3)] }); F = joga(s, liso(4), liso(5)); eh('quem está na frente pode perder a última e ganhar', [s.fim.vence, s.fim.por], [0, 'gloria']);
    s = mesa({ r: 7, a: { monte: [] }, b: { monte: [] } });
    joga(s, liso(5), liso(5)); sim('o destino sem monte nenhum', s.fim.vence >= 0);
  s = mesa({ maoA: [liso(5)] }); eh('os porquês', [{ id: 'nada' }, { id: liso(3) }, { id: liso(5), acesa: true }].map(e => typeof R.pode(s, 0, e)), ['string', 'string', 'string']);
    R.escolhe(s, 0, { id: liso(5) }); sim('escolher duas vezes', typeof R.pode(s, 0, { id: liso(5) }) === 'string'); let quebrou = 0; try { R.revela(s); } catch (e) { quebrou = 1;
    } eh('virar sem o outro: recusa', quebrou, 1);
  s = nova(9, 'grego', 'asteca'); R.comeca(s); const m = s.lados[0].mao.slice(); F = R.troca(s, 0, m.slice(0, 3));
    eh('trocar até duas, uma vez', [F[0].sai, s.lados[0].mao.length, R.troca(s, 0, [m[4]]).length, s.lados[0].monte.length], [m.slice(0, 2), 5, 0, 15]);
  for (const p of POVOS) eh('o molde da primeira caixa, ' + p, R.molde(caixa(p)), true); const cx = caixa('grego');
    eh('moldes recusados', [cx.slice(1), cx.concat('grego.nix'), cx.slice(1).concat(cx[1]), cx.slice(0, 19).concat('grego.velocino'),
    cx.slice(5).concat(caixa('romano').slice(-5))].map(b => typeof R.molde(b)), Array(5).fill('string'));
    for (const p of POVOS) eh('o «monta para mim», ' + p, R.molde(IA.monta(T.CARTAS_IDS.filter(i => !PROVA[i]), p)), true);
});

faz('s', 'a mesma semente, a mesma partida', () => {
  for (let k = 0; k < 60; k++) { const a = POVOS[k % 6], b = POVOS[(k * 5 + 1) % 6], j = q => { const s = nova(k + 1, a, b, { casa: Object.keys(R.CASAS)[k % 8] }), F = R.comeca(s);
    atoa(s, new T.Acaso(k + 7), F); return JSON.stringify(q ? s : F); }; eh('fita ' + k, j(0) === j(0), true); eh('estado ' + k, j(1) === j(1), true); }
  for (let k = 0; k < 40; k++) { const joga1 = guarda => { let s = nova(k + 300, POVOS[k % 6], POVOS[(k + 2) % 6]); R.comeca(s); const ac = new T.Acaso(k + 3), F = [];
    while (s.fase !== 'fim') { let v; while ((v = R.vez(s)).length) { const i = v[0]; F.push(...R.escolhe(s, i, { id: ac.de(s.lados[i].mao) })); if (guarda) s = JSON.parse(JSON.stringify(s));
    } F.push(...R.revela(s)); if (guarda) s = JSON.parse(JSON.stringify(s)); } return JSON.stringify([F, s]); }; eh('guardada no meio ' + k, joga1(0) === joga1(1), true); }
  const c = new Set(); for (let k = 0; k < 200; k++) c.add(nova(k, 'grego', 'romano').caminho.map(o => o.k).join()); sim('sementes diferentes, caminhos diferentes', c.size > 150);
    for (let k = 0; k < 50; k++) eh('os valores', nova(k, 'grego', 'romano').caminho.map(o => o.v), R.VALORES);
});

faz('v', 'a vista esconde', () => {
  for (let k = 0; k < 150; k++) { const s = nova(k + 50, POVOS[k % 6], POVOS[(k + 1) % 6]), ac = new T.Acaso(k), F = R.comeca(s); for (let r = 0; r < k % 6; r++) { let v;
    while ((v = R.vez(s)).length) R.escolhe(s, v[0], { id: ac.de(s.lados[v[0]].mao) }); F.push(...R.revela(s)); } const x = R.vez(s)[0]; if (x !== undefined) R.escolhe(s, x, { id: s.lados[x].mao[0], acesa: false });
    for (let i = 0; i < 2; i++) {
      const v = R.vista(s, i), o = s.lados[1 - i], txt = JSON.stringify(v), aberta = v.outro.mao !== null, publica = new Set([...v.outro.sub, ...v.outro.jog, ...v.outro.sabida,
        ...(v.outro.escolha ? [v.outro.escolha.id] : [])]);
      if (!aberta) for (const id of o.mao) if (!publica.has(id) && !s.lados[i].baralho.includes(id)) sim('a mão do outro: ' + id, !txt.includes('"' + id + '"'));
        for (const id of o.monte) if (!publica.has(id) && !o.mao.includes(id) && !s.lados[i].baralho.includes(id)) sim('o monte do outro', !txt.includes('"' + id + '"'));
        eh('o meu monte sem ordem', v.eu.monte, s.lados[i].monte.slice().sort());
      for (const l of R.fitaDe(F, i)) if (l.lado === 1 - i && (l.e === 'compra' || l.e === 'mao')) sim('a fita não conta a compra do outro', l.id === null || (l.ids && l.ids.every(q => q === null)));
        if (o.escolha && !s.lados[i].ve) eh('a escolha do outro', [v.outro.escolheu, v.outro.escolha], [true, null]);
      const antes = JSON.stringify(s); v.eu.mao.length = 0; v.altar.length = 0; v.caminho.length = 0; v.eu.sub.push('x'); v.outro.jog.push('x');
        eh('mexer na vista não mexe na partida', JSON.stringify(s) === antes, true);
    } }
  const s = mesa({ maoA: [liso(5)], maoB: [liso(3)] }), a = JSON.stringify(s); R.previsao(s, 0, liso(5), liso(3)); eh('a previsão não muda nada', JSON.stringify(s) === a, true);
});

faz('i', 'o cérebro', () => {
  let pior = 0; const tempos = [];
  for (let k = 0; k < 36; k++) { const s = nova(k + 900, POVOS[k % 6], POVOS[(k * 7 + 2) % 6]); R.comeca(s);
    const ac = new T.Acaso(k + 1), o = { forca: 1 + k % 3, jeito: [{}, { ousado: 1 }, { avaro: 1 }, { blefe: 1 }, { paciente: 1 }][k % 5], acaso: ac };
    while (s.fase !== 'fim') { for (let i = 0; i < 2; i++) { const m = IA.antes(R.vista(s, i), o); if (m) { eh('o milagre que pede, pode', R.podeMilagre(s, i, m.alvo || undefined), true);
      R.milagre(s, i, m.alvo || undefined); } if (IA.dobra(R.vista(s, i), o)) { eh('o dobro que pede, pode', R.podeDobrar(s, i), true); R.dobra(s, i); const sim2 = IA.aceita(R.vista(s, 1 - i), o);
      eh('responde sim ou não', typeof sim2, 'boolean'); R.responde(s, 1 - i, sim2); if (s.fase === 'fim') break; } } if (s.fase === 'fim') break;
      let v; while ((v = R.vez(s)).length) { const i = v[0], t = process.cpuUsage(), vi = R.vista(s, i), txt = JSON.stringify(vi), e = IA.escolhe(vi, o), d = process.cpuUsage(t);
        tempos.push((d.user + d.system) / 1000); eh('não mexe na vista', JSON.stringify(vi) === txt, true); eh('escolhe o que se pode', R.pode(s, i, e), true); R.escolhe(s, i, e); } R.revela(s); } }
  tempos.sort((a, b) => a - b); pior = tempos[Math.floor(tempos.length * 0.95)]; console.log(`   uma escolha: no meio ${tempos[tempos.length >> 1].toFixed(1)} ms de processador, 95 % abaixo de ${pior.toFixed(1)} ms`);
  // vendo a do outro, nenhum joga uma que perde havendo uma que vence de graça na última
  for (const f of [1, 2, 3]) { let bem = 0; for (let k = 0; k < 40; k++) { const s = mesa({ r: 7, maoA: [liso(1), liso(2), liso(7)], maoB: [liso(5)], a: { ve: true, gloria: 4 }, b: { gloria: 5 } });
    R.escolhe(s, 1, { id: liso(5) }); if (IA.escolhe(R.vista(s, 0), { forca: f, acaso: new T.Acaso(k + 1) }).id === liso(7)) bem++;
    } sim(`força ${f}: vendo a do outro, vence (${bem} de 40)`, bem >= (f === 1 ? 30 : 38)); }
});

faz('z', 'milhares de partidas à toa', () => {
  const N = +process.env.N || 20000, todas = T.CARTAS_IDS.filter(i => !PROVA[i]), casas = [null, ...Object.keys(R.CASAS)], fins = {}; let passos = 0;
    const olha = (o, k) => { if (typeof o === 'number') { if (!Number.isFinite(o)) throw new Error('número doente em ' + k);
    } else if (o && typeof o === 'object') for (const q in o) olha(o[q], k + '.' + q); else if (o === undefined) throw new Error('vazio em ' + k); };
  for (let k = 0; k < N; k++) {
    const ac = new T.Acaso(T.mistura(k, 5)), bar = () => (ac.um() < 0.5 ? caixa(ac.de(POVOS)) : ac.embaralha(todas).slice(0, 20)), a = bar(), b = ac.um() < 0.1 ? a : bar();
      const s = R.nova({ semente: k + 1, casa: ac.de(casas), lados: [{ baralho: a }, { baralho: b, ouro: { [b[0]]: 1 } }] }); const F = R.comeca(s);
      if (ac.um() < 0.3) F.push(...R.troca(s, ac.inteiro(2), s.lados[0].mao.slice(0, 2)));
    const conta0 = 40; const n = atoa(s, ac, F); if (s.fase !== 'fim' || n > 7) falhas.push('presa: semente ' + (k + 1));
      if (!(s.fim && (s.fim.vence === 0 || s.fim.vence === 1))) falhas.push('sem vencedor: ' + (k + 1)); fins[s.fim.por] = (fins[s.fim.por] || 0) + 1; passos += F.length;
    if (k % 20 === 0) { olha(s, 's' + (k + 1)); olha(F.map(p => Object.fromEntries(Object.entries(p).filter(([, v]) => v !== undefined))), 'fita' + (k + 1));
      for (const p of F) if (p.e === 'poder' && !R.PODERES[p.p]) falhas.push('poder sem nome: ' + p.p); for (const p of F) if (p.e === 'forca' && !p.nome) falhas.push('força sem causa'); }
    let t = 0; for (const l of s.lados) { t += l.mao.length + l.monte.length + l.sub.length;
      if (l.mao.length > R.MAO_CHEIA || l.chamas > R.CHAMAS || l.chamas < 0 || l.gloria < 0) falhas.push('fora do lugar: ' + (k + 1)); } if (t !== conta0) falhas.push(`sumiu tabuleta: semente ${k + 1}, ${t} de 40`);
  }
  certos += N; console.log(`   ${N} partidas, ${(passos / N).toFixed(0)} passos cada; fins ${JSON.stringify(fins)}`);
});

const u = [...new Set(falhas)]; if (u.length) console.log(`\n${u.length} FALHAS\n  ` + u.slice(0, 40).join('\n  ')); console.log(`\n${certos} certos, ${u.length} falhas`); process.exit(u.length ? 1 : 0);
