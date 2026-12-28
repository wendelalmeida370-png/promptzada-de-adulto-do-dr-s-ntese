// a mesa que espera: a partida guardada (como começou e a lista dos lances) refeita em cada passo é a mesma, byte por byte, e acaba do mesmo jeito.
//   node qa/retoma.js     N=120 partidas (o padrão), com milagres, dobros, trocas, casas e desistências
const path = require('path'); for (const f of ['base', 'cartas-dados', 'regra-tabelas', 'regra', 'ia', 'colecao', 'jornada', 'falas', 'guarda']) require(path.join(__dirname, '..', 'js', f + '.js'));
const T = globalThis.T, R = T.Regra, IA = T.IA, N = +process.env.N || 120; const falhas = []; let certos = 0; const certo = (q, o) => { if (q) certos++; else if (falhas.length < 20) falhas.push(o); else falhas.push(''); };
const POVOS = T.Colecao.SEIS, CASAS = [null, ...Object.keys(R.CASAS)], poe = x => JSON.parse(JSON.stringify(x)); let passos = 0, viu = {};
for (let n = 0; n < N; n++) {
  const ac = new T.Acaso(1000 + n), o = { semente: 77 + n * 13, casa: ac.de(CASAS), lados: [0, 1].map(() => { const p = ac.de(POVOS); return { povo: p, baralho: T.Colecao.primeira(p), ouro: {}, nome: '' }; }) };
  const s = R.nova(o), fitas = [R.comeca(s)], lances = []; const da = (...l) => { fitas.push(R.lance(s, l)); lances.push(l); viu[l[0]] = (viu[l[0]] || 0) + 1;
    const q = R.refaz(poe(o), poe(lances)); passos++; certo(q && JSON.stringify(q.s) === JSON.stringify(s), `partida ${n}, lance ${lances.length} (${l[0]}): a refeita não é a mesma`);
    if (q) { certo(R.sinal(q.s) === R.sinal(s), 'o sinal'); certo(JSON.stringify(R.livro(q.fitas, q.s)) === JSON.stringify(R.livro(fitas, s)), 'o livro'); } };
  const cab = () => ({ forca: 2, jeito: {}, acaso: new T.Acaso(T.mistura(o.semente, lances.length)) });
  for (const i of [0, 1]) da('troca', i, ac.um() < .3 ? [] : s.lados[i].mao.slice(0, 2));
  let voltas = 0; while (!s.fim && voltas++ < 60) {
    if (s.pede) { da('responde', 1 - s.pede.lado, ac.um() < .8); continue; }
    if (ac.um() < .01) { da('desiste', 0); break; }
    const i = R.vez(s)[0]; if (i == null) { da('revela'); continue; }
    if (R.podeDobrar(s, i) === true && ac.um() < .08) { da('dobra', i); continue; }
    const M = R.MILAGRES[s.lados[i].mil]; if (M.quando === 'antes' && ac.um() < .25 && R.podeMilagre(s, i) === true) { da('milagre', i, s.lados[i].mil === 'egipcio' ? s.lados[i].sub[0] : undefined); continue; }
    const e = IA.escolhe(R.vista(s, i), cab()); if (M.quando === 'junto' && ac.um() < .3 && R.pode(s, i, Object.assign({}, e, { milagre: true })) === true) e.milagre = true; da('escolhe', i, e);
  }
  certo(!!s.fim, 'a partida ' + n + ' acabou'); const b = R.livro(fitas, s); const soma = [0, 1].map(i => b.ganhas[i].length);
  if (s.fim && s.fim.por === 'gloria') certo(soma[0] + soma[1] === 7, `partida ${n}: as oferendas do livro são ${soma}`);
}
certo(R.refaz({ semente: 1, lados: [0, 1].map(() => ({ povo: 'romano', baralho: T.Colecao.primeira('romano') })) }, [['escolhe', 0, { id: 'romano.naoexiste' }]]) === null, 'um lance que não cabe mais: null, sem quebrar');

// ---- o guardado leva a mesa: confere, junta e nunca ressuscita uma que acabou
const G = T.Guarda; if (G.poeMesa) {
  const novo = o => G.novo(Object.assign({ hora: 10 }, o)); const g = novo(); T.Jornada.escolhe(g, 'romano'); const alvo = { rival: T.Jornada.ORDEM ? T.Jornada.rivais('romano')[0].k : 'tita', tipo: 'jornada' }, p = T.Jornada.partida(g, alvo);
  G.poeMesa(g, { alvo, partida: p, lances: [['troca', 1, []]], r: 1, gloria: [0, 0], sinal: 5 }); const q = G.confere(JSON.stringify(g)); certo(q.onde && q.onde.lances.length === 1 && q.onde.partida.semente === p.semente, 'a mesa atravessa o guardado');
  certo(G.confere(Object.assign(poe(g), { onde: { alvo: { rival: 'x' } } })).onde === null, 'um «onde» de antes, sem lances, é nada: não quebra');
  const outro = poe(g); outro.onde.lances.push(['troca', 0, []]); certo(G.junta(g, outro).onde.lances.length === 2, 'a mesma mesa em dois aparelhos: fica a que andou mais');
  const limpo = novo({ criado: 99 }); certo(G.junta(limpo, g).onde.lances.length === 1, 'um aparelho limpo recebe a mesa que o banco guardou');
  const feito = poe(g); feito.hora = 50; G.tiraMesa(feito); feito.contas.partidas++; certo(G.junta(feito, g).onde === null && G.junta(g, feito).onde === null, 'a que já acabou não volta do outro aparelho');
}
console.log(`${certos} certos, ${falhas.length} falhas (${N} partidas, ${passos} passos refeitos)`, JSON.stringify(viu)); if (falhas.length) { console.log(falhas.filter(Boolean).join('\n')); process.exit(1); }
