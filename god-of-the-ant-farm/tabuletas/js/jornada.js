'use strict';
// ============================================================
//  A Jornada (T.Jornada): seis terras à volta do mar, quatro tavernas em
//  cada uma, os Jogos dos Povos e quem olha pelo vidro; depois tudo de
//  novo numa roda mais difícil, com prêmios de ouro. Pura: lê e muda só o
//  guardado `g`; todo acaso vem da semente dele. Roda no Node.
//   g.jornada = { licao, povo (o do primeiro baralho), volta, terras: { povo: n de tavernas vencidas }, ordem: [a ordem em que entrou],
//                 jogos: { povo: 1 }, serie: { povo, v, d } | null, vidro, venceu: { rival: n }, perdeu: { rival: n } }
// ============================================================
(function (T) {
  const J = T.Jornada = {}, K = T.Colecao;

  // ------------------------------ as terras ------------------------------
  J.ORDEM = ['romano', 'grego', 'egipcio', 'nordico', 'asteca', 'classico'];
  J.TERRAS = {
    romano: { nome: 'A Terra das Sete Colinas', curto: 'Sete Colinas', casa: 'saturnalia', linha: 'Todas as estradas chegam aqui. Quase todas passam por uma taverna.' },
    grego: { nome: 'As Ilhas do Vinho Escuro', curto: 'Ilhas do Vinho', casa: 'agon', linha: 'Cada ilha tem um deus, um navio e uma opinião.' },
    egipcio: { nome: 'O Vale da Cheia', curto: 'Vale da Cheia', casa: 'pesagem', linha: 'O rio sobe, o rio desce, e a cerveja nunca acaba.' },
    nordico: { nome: 'Os Fiordes da Noite Longa', curto: 'Fiordes', casa: 'inverno', linha: 'Aqui a noite dura meses. Ainda bem que há jogo.' },
    asteca: { nome: 'O Lago dos Cinco Sóis', curto: 'Lago dos Sóis', casa: 'quintosol', linha: 'Já houve quatro mundos. Neste, serve-se chocolate.' },
    classico: { nome: 'A Terra Entre os Rios', curto: 'Entre os Rios', casa: 'primeira', linha: 'Aqui inventaram a cidade, a escrita e a conta do bar.' },
  };
  // ------------------------------ os adversários ------------------------------
  // jeito: ousado (acende e arrisca), avaro (guarda a chama), blefe (dobra sem ter), paciente (espera a rodada boa); de 0 a 1
  // premio: a tabuleta que ele põe na mesa (a do campeão é a relíquia); taverna: onde se senta com ele
  const R = J.RIVAIS = {};
  const poe = (povo, l) => l.forEach((r, i) => { r.povo = povo; r.parada = i; r.campeao = i === 3; if (i === 3) r.premio = K.reliquia(povo).split('.')[1]; r.premio = povo + '.' + r.premio; R[r.k] = r; });
  poe('romano', [
    { k: 'tita', nome: 'Tita', titulo: 'a Quituteira', taverna: 'O Forno de Tita', premio: 'flora', jeito: { ousado: .5, avaro: .2, blefe: .1, paciente: .4 },
      linha: 'Joga como cozinha: põe tudo na panela e ri do que sair.' },
    { k: 'gaio', nome: 'Gaio', titulo: 'o Cocheiro', taverna: 'A Roda Vermelha', premio: 'auriga', jeito: { ousado: .95, avaro: .05, blefe: .5, paciente: .05 },
      linha: 'Só conhece uma velocidade. Os cavalos dele também.' },
    { k: 'severo', nome: 'Severo', titulo: 'o Cobrador', taverna: 'O Denário Contado', premio: 'saturno', jeito: { ousado: .2, avaro: .95, blefe: .2, paciente: .8 },
      linha: 'Guarda cada chama como se fosse moeda. Porque é.' },
    { k: 'domicia', nome: 'Domícia', titulo: 'a Dama dos Dados', taverna: 'O Salão do Capitólio', jeito: { ousado: .6, avaro: .5, blefe: .75, paciente: .7 },
      linha: 'Já sabe o que você vai jogar. O ruim é que às vezes sabe mesmo.' },
  ]);
  poe('grego', [
    { k: 'nicon', nome: 'Nícon', titulo: 'o Pescador de Esponjas', taverna: 'A Esponja Seca', premio: 'golfinho', jeito: { ousado: .4, avaro: .4, blefe: .2, paciente: .9 },
      linha: 'Prende o fôlego até a rodada boa aparecer.' },
    { k: 'melita', nome: 'Melita', titulo: 'a Oleira', taverna: 'O Pote Rachado', premio: 'ariadne', jeito: { ousado: .45, avaro: .5, blefe: .3, paciente: .6 },
      linha: 'Mãos de barro, olho de águia, nenhum pote inteiro.' },
    { k: 'licas', nome: 'Licas', titulo: 'o Filósofo Descalço', taverna: 'O Barril Virado', premio: 'prometeu', jeito: { ousado: .55, avaro: .3, blefe: .85, paciente: .5 },
      linha: 'Diz que ganhar não importa. Diz isso quando perde.' },
    { k: 'timandra', nome: 'Timandra', titulo: 'a Poetisa', taverna: 'A Casa das Nove Lamparinas', jeito: { ousado: .7, avaro: .4, blefe: .6, paciente: .75 },
      linha: 'Faz versos dos adversários. Alguns rimam com «derrota».' },
  ]);
  poe('egipcio', [
    { k: 'ipi', nome: 'Ipi', titulo: 'o Cervejeiro', taverna: 'O Pote Sem Fundo', premio: 'bes', jeito: { ousado: .65, avaro: .1, blefe: .4, paciente: .3 }, linha: 'A cerveja é dele. A sorte, ele jura que também.' },
    { k: 'nefret', nome: 'Nefret', titulo: 'a Perfumista', taverna: 'Lótus e Mirra', premio: 'hathor', jeito: { ousado: .35, avaro: .5, blefe: .7, paciente: .7 },
      linha: 'Sente o cheiro de um blefe do outro lado da sala.' },
    { k: 'hori', nome: 'Hori', titulo: 'o Escriba Distraído', taverna: 'O Papiro Manchado', premio: 'imhotep', jeito: { ousado: .5, avaro: .35, blefe: .15, paciente: .35 },
      linha: 'Anota tudo. Depois perde onde anotou.' },
    { k: 'merit', nome: 'Merit', titulo: 'a Guarda dos Selos', taverna: 'A Porta dos Sete Selos', jeito: { ousado: .4, avaro: .8, blefe: .4, paciente: .95 },
      linha: 'Nunca abriu um selo sem ordem. Nunca perdeu a paciência.' },
  ]);
  poe('nordico', [
    { k: 'orm', nome: 'Orm', titulo: 'o Barqueiro', taverna: 'O Remo Quebrado', premio: 'drakkar', jeito: { ousado: .5, avaro: .6, blefe: .15, paciente: .7 }, linha: 'Fala uma palavra por légua. Já é muito.' },
    { k: 'gudrun', nome: 'Gudrun', titulo: 'a Ferreira', taverna: 'A Bigorna Quente', premio: 'sigurd', jeito: { ousado: .85, avaro: .2, blefe: .1, paciente: .3 },
      linha: 'Resolve tudo no martelo, e quase tudo se resolve.' },
    { k: 'ulf', nome: 'Ulf', titulo: 'Sem-Sono', taverna: 'A Vela Que Não Apaga', premio: 'nidhogg', jeito: { ousado: .75, avaro: .3, blefe: .8, paciente: .15 },
      linha: 'Não dorme desde o outono. Joga para passar o inverno.' },
    { k: 'ragna', nome: 'Ragna', titulo: 'a Contadora de Histórias', taverna: 'O Salão da Lareira Comprida', jeito: { ousado: .55, avaro: .55, blefe: .6, paciente: .9 },
      linha: 'Conhece o fim de todas as histórias. Até o desta.' },
  ]);
  poe('asteca', [
    { k: 'tochtli', nome: 'Tochtli', titulo: 'o Mercador de Cacau', taverna: 'A Espuma do Cacau', premio: 'quetzal', jeito: { ousado: .45, avaro: .75, blefe: .65, paciente: .5 },
      linha: 'Paga em cacau, cobra em cacau, bebe o troco.' },
    { k: 'xoco', nome: 'Xoco', titulo: 'a Tecelã de Plumas', taverna: 'O Tear das Mil Plumas', premio: 'ehecatl', jeito: { ousado: .3, avaro: .5, blefe: .35, paciente: .85 },
      linha: 'Uma pluma de cada vez. E quando se vê, é um manto.' },
    { k: 'itzli', nome: 'Itzli', titulo: 'o Jogador de Bola', taverna: 'O Arco de Pedra', premio: 'jogador', jeito: { ousado: .95, avaro: .1, blefe: .3, paciente: .1 },
      linha: 'Joga com o quadril, com o ombro e sem pensar.' },
    { k: 'citlali', nome: 'Citlali', titulo: 'a Leitora de Estrelas', taverna: 'O Terraço da Via Láctea', jeito: { ousado: .65, avaro: .45, blefe: .55, paciente: .8 },
      linha: 'Leu o seu jogo no céu ontem à noite. Achou bonito.' },
  ]);
  poe('classico', [
    { k: 'zizi', nome: 'Zizi', titulo: 'a Pisadora de Barro', taverna: 'O Tijolo Fresco', premio: 'zigurate', jeito: { ousado: .7, avaro: .15, blefe: .2, paciente: .4 },
      linha: 'Pisou o barro de metade da cidade. Deixa pegada em tudo.' },
    { k: 'puzur', nome: 'Puzur', titulo: 'o Medidor de Cevada', taverna: 'A Medida Justa', premio: 'nisaba', jeito: { ousado: .15, avaro: .95, blefe: .1, paciente: .85 },
      linha: 'Mede a cevada, a cerveja e as palavras. Nessa ordem.' },
    { k: 'adad', nome: 'Adad', titulo: 'o Pastor do Telhado', taverna: 'As Cabras de Cima', premio: 'dumuzi', jeito: { ousado: .6, avaro: .3, blefe: .7, paciente: .45 },
      linha: 'Cria cabras no telhado. Elas dão palpite.' },
    { k: 'kubau', nome: 'Kubau', titulo: 'a Taverneira que Virou Rainha', taverna: 'O Trono e o Barril', jeito: { ousado: .7, avaro: .6, blefe: .7, paciente: .85 },
      linha: 'Começou servindo cerveja. Terminou servindo ordens.' },
  ]);
  R.deus = { k: 'deus', nome: 'Quem Olha pelo Vidro', titulo: '', povo: 'formigas', parada: 0, campeao: true, taverna: 'O Outro Lado', premio: 'formigas.mao', jeito: { ousado: .8, avaro: .5,
    blefe: .5, paciente: .9 }, linha: 'Estava olhando desde a primeira partida.' };
  R.velho = { k: 'velho', nome: 'O Velho Taverneiro', titulo: '', povo: 'romano', parada: -1, mestre: true, taverna: 'A Primeira Mesa', premio: '', jeito: { ousado: .3, avaro: .4, blefe: .1,
    paciente: .8 }, linha: 'Ensinou meio mundo a jogar. A outra metade finge que sabe.' };
  J.rivais = povo => Object.values(R).filter(r => r.povo === povo && !r.mestre && r.k !== 'deus').sort((a, b) => a.parada - b.parada);
  J.campeao = povo => J.rivais(povo)[3];

  // ------------------------------ o estado ------------------------------
  J.nova = () => ({ licao: 0, povo: null, volta: 1, terras: {}, ordem: [], jogos: {}, serie: null, vidro: 0, segundo: null, venceu: {}, perdeu: {} });
  const feitas = (g, p) => g.jornada.terras[p] || 0;
  J.terraFeita = (g, p) => feitas(g, p) >= 4;
  J.terrasFeitas = g => J.ORDEM.filter(p => J.terraFeita(g, p)).length;
  // na primeira roda, as Sete Colinas abrem o mundo; depois delas, entra-se por onde se quiser
  J.porta = g => g.jornada.ordem[0] || (g.jornada.povo === 'romano' ? 'grego' : 'romano');
  J.terraAberta = (g, p) => !!g.jornada.povo && (p === J.porta(g) || g.jornada.volta > 1 || J.terraFeita(g, J.porta(g)) || feitas(g, p) > 0);
  // o segundo povo: na terceira vitória, o Velho põe duas caixas na mesa e você leva uma (→ [povo, povo], ou null)
  J.segundo = g => { const j = g.jornada; if (!j.povo || j.segundo || g.caixas.length > 1 || (g.contas.vitorias || 0) < 3) return null;
    const falta = J.ORDEM.filter(p => !g.caixas.includes(p)), aqui = j.ordem[j.ordem.length - 1], a = falta.includes(aqui) ? aqui : falta[0], ac = new T.Acaso(T.mistura(T.semente(g.semente), 77)); return [a, ac.de(falta.filter(p => p !== a))]; };
  J.levaSegundo = (g, povo) => { const l = J.segundo(g); if (!l || !l.includes(povo)) return null; g.jornada.segundo = povo; g.caixas.push(povo); return K.ganhaCaixa(g, povo); };
  J.jogosAbertos = g => J.terrasFeitas(g) === 6;
  J.jogosFeitos = g => J.ORDEM.filter(p => g.jornada.jogos[p]).length;
  J.vidroAberto = g => J.jogosFeitos(g) === 6;
  // como está cada taverna: 'feita' (pode-se voltar), 'vez', 'fechada'
  J.estado = (g, k) => {
    const r = R[k]; if (!r) return 'fechada'; if (k === 'velho') return 'feita'; if (k === 'deus') return g.jornada.vidro ? 'feita' : J.vidroAberto(g) ? 'vez' : 'fechada';
    if (!J.terraAberta(g, r.povo)) return 'fechada'; const f = feitas(g, r.povo); return r.parada < f ? 'feita' : r.parada === f ? 'vez' : 'fechada';
  };
  // onde a Jornada está, para o «Continuar»
  J.onde = g => {
    const j = g.jornada; if (!j.licao) return { fase: 'licao', texto: 'A primeira partida, com o Velho Taverneiro' };
    if (!j.povo) return { fase: 'escolha', texto: 'Escolha o seu primeiro baralho' };
    if (j.serie) { const r = J.campeao(j.serie.povo); return { fase: 'jogos', povo: j.serie.povo, rival: r.k, texto: 'Jogos dos Povos · ' + r.nome + ', ' + j.serie.v + ' a ' + j.serie.d }; }
    if (J.vidroAberto(g)) return j.vidro ? { fase: 'fim', texto: 'Todas as mesas vencidas' } : { fase: 'vidro', rival: 'deus', texto: 'Há alguém atrás do vidro' };
    if (J.jogosAbertos(g)) { const p = J.ORDEM.find(x => !j.jogos[x]); return { fase: 'jogos', povo: p, rival: J.campeao(p).k, texto: 'Os Jogos dos Povos · ' + J.jogosFeitos(g) + ' de 6 louros' }; }
    const ult = j.ordem.slice().reverse().find(p => !J.terraFeita(g, p)), p = ult || J.ORDEM.find(x => J.terraAberta(g, x) && !J.terraFeita(g, x)), r = J.rivais(p)[feitas(g, p)];
    return { fase: 'terra', povo: p, rival: r.k, nova: !ult && j.ordem.length > 0, texto: !ult && j.ordem.length ? 'Uma terra nova o espera' : J.TERRAS[p].curto + ' · ' + r.nome + ', ' + r.titulo };
  };

  // ------------------------------ a força e o baralho de cada um ------------------------------
  // a força cresce com a ordem em que se entra nas terras, não com o nome delas
  const FORCA = [[1, 1, 1, 2], [1, 1, 2, 2], [1, 2, 2, 3], [2, 2, 2, 3], [2, 2, 3, 3], [2, 3, 3, 3]];
  J.grau = (g, povo) => { const i = g.jornada.ordem.indexOf(povo); return Math.min(5, i < 0 ? g.jornada.ordem.length : i); };
  J.forca = (g, k) => { const r = R[k]; if (k === 'deus' || g.jornada.volta > 2) return 3; if (k === 'velho') return 1; const f = FORCA[J.grau(g, r.povo)][r.parada];
    return Math.min(3, f + (g.jornada.volta > 1 ? 1 : 0)); };
  // o molde de cada um: os primeiros têm menos raras; o campeão tem o molde cheio e a relíquia
  const MOLDES = [{ unica: 0, lendaria: 1, rara: 2, incomum: 6 }, { unica: 0, lendaria: 2, rara: 3, incomum: 6 }, { unica: 0, lendaria: 3, rara: 4, incomum: 6 }, {}];
  J.baralhoDe = (k, o) => {
    o = o || {}; const r = R[k], s = T.mistura(T.semente('mesa.' + k), o.volta || 1);
    if (k === 'deus') {                                       // o Formigueiro inteiro e quinze que ele tirou das prateleiras dos outros
      const fo = K.dePovo('formigas'), ac = new T.Acaso(s), l = fo.slice(), c = { unica: 0, lendaria: 2, rara: 4, incomum: 5, comum: 4 }, poco = ac.embaralha(T.CARTAS_IDS.filter(id => T.CARTAS[id].exp < 2));
      for (const id of poco) { const q = T.CARTAS[id].rar; if (c[q] > 0) { c[q]--; l.push(id); } } return l.slice(0, 20);
    }
    if (k === 'velho') return K.primeira(o.povo || 'romano');
    const i = Math.min(3, r.parada + (o.livre || o.volta > 1 ? Math.max(0, (o.forca || 1) - 1) : o.grau >= 3 ? 1 : 0));
    const poco = T.CARTAS_IDS.filter(id => { const c = T.CARTAS[id]; return c.povo === r.povo ? (c.exp !== 2 || r.campeao) : c.exp <= 1 && c.rar === 'comum'; });
    const mo = x => K.monta(poco.concat(x.filter(id => !poco.includes(id))), r.povo, { semente: s, solto: 3, com: [r.premio].concat(x), molde: MOLDES[i] });   // a que ele põe na mesa está sempre no baralho dele
    let l = mo([]); if (!o.contra) return l; const h = comHistoria(r, o.contra), com = []; for (const id of h) { if (J.pares(o.contra, l).length >= 2 || com.length > 3) break; if (l.includes(id)) continue; const t = mo(com.concat(id)); if (t.includes(id)) { com.push(id); l = t; } }
    return l;
  };

  // ------------------------------ a mesa ------------------------------
  J.regraDaCasa = k => { const c = T.Regra && T.Regra.CASAS && T.Regra.CASAS[k]; return c ? { k, nome: c.nome, texto: c.texto } : k ? { k, nome: CASAS[k][0], texto: CASAS[k][1] } : null; };
  const CASAS = { saturnalia: ['Saturnália', 'as comuns têm +1.'], agon: ['Agón', 'quem perde a rodada compra uma.'], pesagem: ['A Vigília', 'no fim, quem guardou mais chamas ganha 1 de glória.'],
    inverno: ['O Longo Inverno', 'rodada par não dá chama.'], quintosol: ['O Sol Tem Sede', 'acender custa uma a menos, mas a acesa que perde custa 1 de glória.'], primeira: ['A Primeira Cidade',
      'as sete oferendas ficam à vista.'] };
  const casaDe = (g, r) => (r.parada === 2 || (g.jornada.volta > 1 && r.parada === 3) ? J.TERRAS[r.povo].casa : null);
  // tudo o que a tela de antes e a mesa precisam. alvo: { rival, tipo: 'jornada' | 'jogos' | 'vidro' | 'livre', baralho (id), forca, casa, povo }
  // a gentileza: as primeiras vitórias vêm fáceis, e quem perde duas vezes para o mesmo rival o encontra mais distraído
  J.brando = (g, k) => T.prende([.42, .38, .33, .28, .23, .18, .14, .1, .06, .03][g.contas.vitorias || 0] || 0, 0, 1) + Math.min(.42, .14 * (g.jornada.perdeu[k] || 0));
  // os pares entre dois baralhos: [{ k, meu, dele }]
  J.pares = (meu, dele) => { const l = []; if (T.Regra && T.Regra.destinoDe) for (const a of meu) for (const b of dele) { const d = a !== b && T.Regra.destinoDe(a, b); if (d) l.push({ k: d.k, meu: a, dele: b }); } return l; };
  // (o rival traz à mesa quem tem história com as suas: as do povo dele primeiro, depois um viajante comum)
  const comHistoria = (r, meu) => { const n = {}; for (const id of T.CARTAS_IDS) { const c = T.CARTAS[id]; if (c.exp > 1 || c.rar === 'unica' || (c.povo !== r.povo && c.rar !== 'comum' && c.rar !== 'incomum')) continue; const q = J.pares(meu, [id]).length; if (q) n[id] = q; }
    return Object.keys(n).sort((a, b) => (T.CARTAS[b].povo === r.povo) - (T.CARTAS[a].povo === r.povo) || K.RARIDADES.indexOf(T.CARTAS[a].rar) - K.RARIDADES.indexOf(T.CARTAS[b].rar) || n[b] - n[a] || (a < b ? -1 : 1)); };
  J.dizem = (g, p) => { const l = J.pares(p.voce.baralho, p.outro.baralho); if (!l.length) return null; const ac = new T.Acaso(p.semente), novos = l.filter(x => !g.destinos[x.k]), x = ac.de(novos.length ? novos : l), n = [T.CARTAS[x.meu].nome, T.CARTAS[x.dele].nome];
    return Object.assign({ txt: ac.de([`Dizem que ${n[0]} e ${n[1]} não podem se ver.`, `Dizem que ${n[0]} e ${n[1]} têm contas a acertar.`, `Dizem que, quando ${n[0]} encontra ${n[1]}, a mesa treme.`]) }, x); };
  J.partida = (g, alvo) => {
    const k = alvo.rival, r = R[k], b = K.baralho(g, alvo.baralho || g.ativo), livre = alvo.tipo === 'livre', jogos = alvo.tipo === 'jogos', volta = g.jornada.volta;
    const tipo = livre ? 'livre' : k === 'deus' ? 'vidro' : jogos ? 'jogos' : 'jornada', estado = livre ? 'feita' : J.estado(g, k), forca = alvo.forca || (jogos ? 3 : J.forca(g, k));
    const casa = alvo.casa !== undefined ? alvo.casa : livre || jogos || k === 'deus' || k === 'velho' ? null : casaDe(g, r), n = g.contas.partidas;
    const cartas = J.baralhoDe(k, { volta: jogos ? volta + 1 : volta, grau: J.grau(g, r.povo), forca, livre, povo: alvo.povo, contra: b ? b.cartas : null }), ouro = {};
    // na segunda roda (e nos Jogos), eles também têm tabuletas douradas
    const nd = tipo === 'vidro' ? 4 : volta > 1 ? 3 + Math.min(5, volta) : jogos ? 3 : 0; if (nd) for (const id of new T.Acaso(T.semente('ouro.' + k + volta)).embaralha(cartas).slice(0, nd)) ouro[id] = 1;
    const primeira = tipo === 'jornada' ? estado === 'vez' : tipo === 'vidro' ? !g.jornada.vidro : jogos ? !g.jornada.jogos[r.povo] : false;
    const F = T.Falas && T.Falas.de ? T.Falas.de(k) : null;
    return { tipo, rival: k, povo: r.povo, forca, casa, primeira, semDobra: tipo === 'jornada' && volta === 1 && J.ORDEM.reduce((q, p) => q + feitas(g, p), 0) < 2 ? 1 : 0, baralho: b && b.id, semente: T.mistura(T.semente(g.semente), 104729 + n * 31), aposta: J.aposta(g, { tipo, rival: k, primeira, forca }),
      voce: { povo: b ? K.povoDe(b.cartas) : 'romano', baralho: b ? b.cartas.slice() : K.primeira('romano'), ouro: b ? K.ouroDe(g, b.cartas) : {}, nome: 'Você' },
      outro: { povo: r.povo, baralho: cartas, ouro, nome: r.nome, titulo: r.titulo, rosto: k, jeito: Object.assign({}, r.jeito, { brando: tipo === 'jornada' && volta === 1 ? J.brando(g, k) : 0 }), falas: F,
        revanche: (g.jornada.perdeu[k] || 0) > 0 || (g.jornada.venceu[k] || 0) > 0 } };
  };
  // o que está na mesa, dito antes: [{ t, … , txt }]
  const CAIXA = p => 'A caixa ' + T.POVOS[p].de;
  J.aposta = (g, p) => {
    const r = R[p.rival], v = g.jornada.volta;
    if (p.tipo === 'livre' || !p.primeira) return [{ t: 'po', txt: J.miudos(p).po + ' de pó' }, { t: 'colar', txt: '2 contas no colar' }];
    if (p.tipo === 'vidro') return [{ t: 'tabuleta', id: 'formigas.mao', txt: 'O que está do outro lado' }, { t: 'arca', tipo: 'ouro', txt: 'Uma arca de ouro' }];
    if (p.tipo === 'jogos') return [{ t: 'louro', povo: r.povo, txt: 'O louro ' + T.POVOS[r.povo].de }, { t: 'arca', tipo: 'ouro', txt: 'Uma arca de ouro' }];
    const l = [], cx = r.campeao && !temCaixa(g, r.povo);
    if (v > 1) l.push({ t: 'dourada', povo: r.povo, txt: 'Uma dourada ' + T.POVOS[r.povo].de });
    else l.push({ t: 'tabuleta', id: r.premio, txt: T.CARTAS[r.premio].nome });
    if (r.campeao && v === 1) l.push(cx ? { t: 'caixa', povo: r.povo, txt: CAIXA(r.povo) } : { t: 'dourada', id: unica(r.povo), povo: r.povo, txt: T.CARTAS[unica(r.povo)].nome + ', em ouro' });
    l.push({ t: 'arca', tipo: arcaDe(r), txt: K.ARCAS[arcaDe(r)].nome }); return l;
  };
  const arcaDe = r => (r.campeao ? 'ouro' : r.parada === 2 ? 'bronze' : 'madeira');
  const unica = p => K.primeira(p).find(id => T.CARTAS[id].rar === 'unica');
  const temCaixa = (g, p) => g.caixas.includes(p);
  J.temCaixa = temCaixa;

  // ------------------------------ os passos ------------------------------
  J.fezLicao = g => { g.jornada.licao = 1; };
  // a primeira caixa: o baralho de quem começa, e uma arca para abrir logo
  J.escolhe = (g, povo) => {
    if (g.jornada.povo || !J.TERRAS[povo]) return null;
    g.jornada.licao = 1; g.jornada.povo = povo; g.caixas.push(povo); const c = K.ganhaCaixa(g, povo); g.ativo = c.baralho; for (const id of c.novas) delete g.novas[id];
    return { caixa: c, arca: K.poeArca(g, 'madeira', povo, 'boas-vindas') };
  };
  const conta = (g, k, n) => { g.contas[k] = (g.contas[k] || 0) + (n == null ? 1 : n); };
  // o miúdo de uma vitória nesta mesa (o que o nó dobra): pó e contas
  J.miudos = p => ({ po: p.tipo === 'vidro' ? 40 : p.tipo === 'jogos' ? 30 : 20 + 10 * (p.forca || 1), contas: 2 });
  // acabou uma partida: o que se ganhou, dito na ordem de mostrar. res: { vence: 0 | 1, gloria: [a, b], por, conta }
  // quem espera na estrada (null: é hora de escolher terra, ou já são os Jogos)
  J.proximo = g => { const o = J.onde(g); return o.fase === 'terra' && !o.nova && o.rival ? R[o.rival] : null; };
  // por que se perdeu, medido na partida que acabou: o que ficou por usar primeiro, depois onde foi a glória
  J.medida = (p, res) => {
    const c = res && res.conta || {}, n = (c.chamas || [])[0] | 0, nome = R[p.rival] ? R[p.rival].nome : 'o outro', de = /^O /.test(nome) ? 'do ' + nome.slice(2) : 'de ' + nome; if (res.vence === 0 || res.por === 'desiste' || res.por === 'recusa') return '';
    const mil = !c.milagre && !(p.opcoes && p.opcoes.semMilagre); if (n >= 3) return `Sobraram ${n} chamas no seu braseiro${mil ? ', e o milagre ficou por usar' : ''}.`; if (mil) return 'O seu milagre ficou por usar.';
    const caras = (c.levou || []).map(o => ({ v: o.v, k: o.k, l: 0 })).concat((c.levouEle || []).map(o => ({ v: o.v, k: o.k, l: 1 }))).sort((a, b) => b.v - a.v).slice(0, 3), d = Math.abs(res.gloria[1] - res.gloria[0]);
    if (caras.length === 3 && caras.every(o => o.l)) return `As três oferendas mais caras foram ${de}.`; if (c.acesas === 0) return 'Nenhuma das suas foi acesa: a chama é força.'; if (d <= 3 && res.por === 'gloria') return `Foi por ${d} de glória: uma oferenda a mais virava a mesa.`;
    const x = caras.find(o => o.l), of = x && T.Regra && T.Regra.oferenda(x.k); return of ? `A mais cara, ${of.nome}, foi ${de}.` : ''; };
  J.recebe = (g, p, res) => {
    const j = g.jornada, r = R[p.rival], venceu = res.vence === 0, premios = [], v = j.volta, antes = J.onde(g);
    conta(g, 'partidas'); conta(g, venceu ? 'vitorias' : 'derrotas'); g.contas.seguidas = venceu ? (g.contas.seguidas || 0) + 1 : 0; g.contas.melhor = Math.max(g.contas.melhor || 0, g.contas.seguidas);
    const nos = venceu ? Math.max(1, res.vale | 0) : 1, cedo = res.por === 'desiste' && !venceu && ((res.conta && res.conta.rodadas) || 7) < 4;   // (quem se levanta antes da quarta rodada não leva nada por isso)
    const pov = p.voce && p.voce.povo; if (pov) { const c = g.contas.povo[pov] = g.contas.povo[pov] || [0, 0]; c[0]++; if (venceu) c[1]++; }
    j[venceu ? 'venceu' : 'perdeu'][p.rival] = (j[venceu ? 'venceu' : 'perdeu'][p.rival] || 0) + 1;
    J.anota(g, res.conta); const po = n => { K.po(g, n); premios.push({ t: 'po', n }); }, arca = (tipo, povo, de) => premios.push({ t: 'arca', arca: K.poeArca(g, tipo, povo, de) });
    const dour = (id, povo) => { id = id || J.proximaDourada(g, povo, T.mistura(g.contas.partidas, T.semente(g.semente))); if (id) premios.push(Object.assign({ t: 'dourada' }, K.ganha(g, id, {
      ouro: 1 }))); else po(200); };
    const tab = id => premios.push(Object.assign({ t: r.campeao ? 'reliquia' : 'tabuleta' }, K.ganha(g, id)));
    // --- a primeira vitória em cada mesa ---
    if (p.tipo === 'jornada' && venceu && J.estado(g, p.rival) === 'vez') {
      if (!j.ordem.includes(r.povo)) j.ordem.push(r.povo); j.terras[r.povo] = r.parada + 1;
      if (v > 1) { dour(r.campeao && !K.dourada(g, K.reliquia(r.povo)) ? K.reliquia(r.povo) : null, r.povo); } else {
        tab(r.premio);
        if (r.campeao) { if (temCaixa(g, r.povo)) dour(unica(r.povo)); else { g.caixas.push(r.povo); premios.push(Object.assign({ t: 'caixa' }, K.ganhaCaixa(g, r.povo))); } }
      }
      arca(arcaDe(r), r.povo, p.rival);
      if (r.campeao) { if (v === 1 && r.povo === J.porta(g)) premios.push({ t: 'abre', o: 'mundo', txt: 'O mar está aberto: escolha para onde ir.' }); if (J.jogosAbertos(g)) premios.push({ t: 'abre',
        o: 'jogos', txt: 'Os seis campeões o chamam: começam os Jogos dos Povos.' }); }
    } else if (p.tipo === 'jogos' && !j.jogos[r.povo]) {
      // --- os Jogos: melhor de três; a série espera por você entre uma partida e outra ---
      const s = j.serie && j.serie.povo === r.povo ? j.serie : (j.serie = { povo: r.povo, v: 0, d: 0 }); s[venceu ? 'v' : 'd']++;
      if (s.v === 2) { j.jogos[r.povo] = 1; j.serie = null; premios.push({ t: 'louro', povo: r.povo }); dour(K.dourada(g, K.reliquia(r.povo)) ? null : K.reliquia(r.povo), r.povo);
        arca('ouro', r.povo, 'jogos'); if (J.vidroAberto(g)) premios.push({ t: 'abre', o: 'vidro', txt: 'O céu da taverna rachou. Há alguém olhando.' }); }
      else if (s.d === 2) { j.serie = null; premios.push({ t: 'serie', povo: r.povo, v: s.v, d: s.d, acabou: 1 }); po(25); } else { premios.push({ t: 'serie', povo: r.povo, v: s.v, d: s.d }); if (!venceu) po(12); }
    } else if (p.tipo === 'vidro' && venceu) {
      const f = K.dePovo('formigas').filter(id => !K.tem(g, id)), ord = ['formigas.mao', 'formigas.operarias', 'formigas.tunel', 'formigas.soldado', 'formigas.rainha'].filter(id => f.includes(id));
      for (const id of ord.slice(0, j.vidro ? 1 : 3)) premios.push(Object.assign({ t: 'tabuleta' }, K.ganha(g, id))); if (!ord.length) dour(null, 'formigas');
      if (!j.vidro) { j.vidro = 1; arca('ouro', null, 'vidro'); premios.push({ t: 'abre', o: 'volta', txt: 'A roda recomeça: as mesmas mesas, mais difíceis, com prêmios de ouro.' }); }
    } else if (!venceu && !cedo) po(10);
    // --- o miúdo de toda vitória; com o nó puxado, tantas vezes quanto ele diz (no ×4, também uma arca) ---
    if (venceu) { po(J.miudos(p).po * nos); if (nos >= 4) arca('madeira', r.povo === 'formigas' ? null : r.povo, 'no'); }
    // --- o colar: toda partida põe contas nele, até a perdida ---
    const n = venceu ? 2 * nos : cedo ? 0 : 1; if (!n) return { venceu, premios, antes, agora: J.onde(g), cedo: 1, nos }; g.colar += n; const c = { t: 'colar', n, total: Math.min(g.colar, K.COLAR), de: K.COLAR }; premios.push(c);
    while (g.colar >= K.COLAR) { g.colar -= K.COLAR; conta(g, 'colares'); arca(g.contas.colares % 3 === 0 ? 'bronze' : 'madeira', pov || null, 'colar'); }
    return { venceu, premios, antes, agora: J.onde(g), nos };
  };
  // qual ganha a folha de ouro: uma que você já tem e ainda não é dourada, daquele povo; as mais raras primeiro, com um pouco de sorte
  J.proximaDourada = (g, povo, s) => {
    let l = K.dePovo(povo).filter(id => K.tem(g, id) && !K.dourada(g, id)); if (!l.length) l = K.minhas(g).filter(id => !K.dourada(g, id)); if (!l.length) return null;
    const ac = new T.Acaso(s || 1), nota = {}; for (const id of l) nota[id] = K.RARIDADES.indexOf(T.CARTAS[id].rar) + ac.um() * 3; return l.sort((a, b) => nota[b] - nota[a])[0];
  };
  // a roda seguinte: só depois do vidro, e só quando se quer
  J.podeVirar = g => !!g.jornada.vidro;
  J.viraRoda = g => { if (!J.podeVirar(g)) return false; const j = g.jornada; j.volta++; j.terras = {}; j.ordem = []; j.jogos = {}; j.serie = null; j.vidro = 0; return true; };
  // o que a mesa contou da partida: { jogadas: [ids], venceram: [ids], destinos: [chaves], conjuntos: [chaves] }
  J.anota = (g, c) => {
    if (!c) return; const soma = (o, l) => { for (const id of l || []) if (T.CARTAS[id]) o[id] = (o[id] || 0) + 1; }; soma(g.jogadas, c.jogadas); soma(g.venceram, c.venceram);
    for (const k of c.destinos || []) if (!g.destinos[k]) g.destinos[k] = 1; for (const k of c.conjuntos || []) if (!g.conjuntos[k]) g.conjuntos[k] = 1;
  };
  // de onde vem uma tabuleta que falta: a dica do Álbum
  J.dica = (g, id) => {
    const c = T.CARTAS[id]; if (!c) return ''; const r = Object.values(R).find(x => x.premio === id && x.k !== 'deus');
    if (c.exp === 3) return 'Está do outro lado do vidro.';
    if (r) return r.campeao ? 'É a relíquia de ' + r.nome + ', ' + r.titulo + '. Só há uma no mundo.' : r.nome + ', ' + r.titulo + ', põe esta na mesa. E às vezes sai de uma arca.';
    if (c.exp === 0) return 'Vem na caixa ' + T.POVOS[c.povo].de + ', que ' + J.campeao(c.povo).nome + ' guarda. E às vezes sai de uma arca.';
    return 'Sai das arcas; com mais sorte, das que vêm ' + { romano: 'das Sete Colinas', grego: 'das Ilhas do Vinho Escuro', egipcio: 'do Vale da Cheia', nordico: 'dos Fiordes',
      asteca: 'do Lago dos Cinco Sóis', classico: 'da Terra Entre os Rios' }[c.povo] + '.';
  };
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
