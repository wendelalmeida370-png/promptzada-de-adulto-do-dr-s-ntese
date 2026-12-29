// dentro-inv: as regras do verificador para a decoração com causa (os interiores 2.0, a frente P5 — D-740 a D-749, js/dentro3d.js e
// G.Atmos.within): o que um prédio mostra por dentro é o que o mundo tem, e está onde pode estar.
//   · nada sem causa (S3): cada coisa tem o seu porquê, e o porquê é verdade agora — a jarra só com bebida no livro, o pão só com o
//     grão de um pão na comida, o presunto só com carne, a réstia só com a horta, o saco só com grão, a caneca na mesa só de quem bebeu,
//     a panela só com o fogo cozinhando, a lamparina só com o que queimar, acesa só com alguém acordado no escuro, o pano só onde o
//     povo tece e só de uma casa que o pagou (L-2251), a teia só na casa velha e sem cuidado, os riscos de carvão só dos anos de doses
//     servidas;
//   · nada vem do nada (S2): nenhum barro onde o povo nunca teve a cerâmica, nenhum metal que ele não tem;
//   · nada flutuando (S3): o que pousa, pousa num tampo ou numa prateleira da peça (as âncoras do modelo), no chão do andar; o que
//     pende, pende de uma parede ou do soalho de cima; o que fica na parede, encostado nela;
//   · nada no caminho nem dentro de um móvel (S3): o que fica no chão fora do corredor, das portas, das escadas e de onde se usa uma
//     peça (o keepClear da planta) e fora de toda peça; o que pende do teto acima das cabeças e das peças;
//   · nada fora do lote (S2);
//   · o que se serve é o que o mundo conta (S3; D-748): o prato da mesa é o que a pessoa come, comido no tanto que o mundo diz (o
//     estágio), com vapor só enquanto quente — servido há menos de At.COOL do fogo que cozinha, e um prato que vem quente —; a caneca
//     vazia só da rodada acabada; o chifre só onde o povo teve o couro do abate (S2);
//   · as marcas da noite (S3; D-749): os ossinhos só com um jogo à mesa, os anéis de cerveja só dos anos de doses, os cacos só de uma
//     caneca de barro quebrada (S2 onde o povo não tem barro), a poça só do que se derramou, a vela no tanto que a noite deixou, a pilha
//     de lenha no tanto que há junto do fogo; a lousa da porta com o porte da casa, colada na parede da frente, por fora.
// O que o prédio tem é perguntado ao mundo (G.Atmos.within, e de novo aqui o livro, a comida, a gente); onde cada coisa está, ao
// G.Dentro3D.plan; onde ela pode estar, à planta (as paredes, os andares, a grade, o keepClear) — nunca às contas do dentro3d.js. As
// regras são QA.dentro(lista); o verificador olha os interiores abertos pelo 3D e, sem 3D, as tavernas e meia dúzia de casas com a
// planta já feita. Carregado depois do qa/qa.js (QA.more); o junta-inv.js o leva para dentro do qa.js.
(function () {
  if (!window.QA || !QA.more) return;
  const FLOOR_UP = 0.012;
  const CLAY = { jarra: 1, 'jarra-alta': 1, anforeta: 1, pote: 1, caneca: 1, taca: 1, copo: 1, lamparinaBarro: 1 };
  const has = (W, list, k) => W[list].some(q => q.k === k);
  const cereal = W => W.comida.some(q => ['trigo', 'cevada', 'sorgo', 'arroz', 'milho'].includes(q.k));
  // (a thing's model: the dishes and the drinks by their own names, the rest 'deco-<coisa>' — as js/dentro3d.js)
  const NM = k => (/^(comida|bebida)-/.test(k) ? k : 'deco-' + k); const MD = k => (/^(nb|it|is):/.test(k) ? G.Dentro3D.medida(k) : G.MESH3D[NM(k)]); // (and of another library — a noble pack's, the hands' catalogue: G.Dentro3D.medida, D-1102)
  // (what is on the tables of a tavern, the world's: who eats which dish — the plate of the day where the world no longer says —,
  // whose round of which drink is done; and what the guests left once up)
  const dishK = part => 'comida-' + (part && part !== '?' ? part : 'provisao');
  const eats = (W, k) => W.mesa.concat(W.sujo || []).some(q => q.prato && dishK(q.prato) === k);
  const drank = (W, d) => W.mesa.concat(W.sujo || []).some(q => q.cup === d);
  const DISHES = ['peixe', 'marisco', 'carne', 'arroz', 'trigo', 'cevada', 'milho', 'sorgo', 'horta', 'ovos', 'leite', 'fruta', 'mel', 'azeite', 'provisao'];
  const DRINKS = { 'bebida-cerveja': 'cerveja', 'bebida-cerveja-copo': 'cerveja', 'bebida-vinho': 'vinho', 'bebida-vinho-copo': 'vinho', 'bebida-pulque': 'pulque', 'bebida-mel': 'mel', 'bebida-mel-caneca': 'mel' };
  const HOTD = { 'comida-leite': 0, 'comida-fruta': 0, 'comida-mel': 0, 'comida-azeite': 0 };
  // (the feast of the day, the world's: a decoration of a kind, of a model; its platter)
  // (whose purse paid for what a building shows of its wealth: a household — the house, the seat —, or a building whose use says it — the
  // tavern's keeper: G.Atmos.rulesOf, the use's own rules)
  const dono = b => !!b && (G.Village.bedsOf(b) > 0 || (G.Atmos.rulesOf ? G.Atmos.rulesOf(b).some(r => r.dono) : b.type === 'taverna'));
  const festa = (W, k) => !!W.festa && W.festa.enfeites.some(e => e.k === k);
  // (a lamp of the oil there is, and the one its people makes: the lucerna of Rome and Greece, the saucer of the Nile, the soapstone of the
  // north, the lamp on its foot of the dawn of the cities — never the lake's, which lit no lamp of oil: G.Atmos.LUZ, D-1012)
  const lamp = (W, k) => (!!W.luz && !!W.luz.oleo && W.luz.k === k) || `${k} sem óleo, ou que não é a lamparina do povo (${W.luz && W.luz.k ? W.luz.k : 'nenhuma: o povo não acende lamparina de óleo'})`;
  const festaM = (W, m) => !!W.festa && W.festa.enfeites.some(e => e.modelo === m);
  const pratoF = (W, m) => !!W.festa && !!W.festa.prato && 'comida-festa-' + W.festa.prato.civ === m;
  // the cause of each thing, read again from what the building has now (G.Atmos.within): true, or what is missing
  const CAUSA = {
    jarra: W => W.bebida.length || W.bens.some(q => q.como === 'potes') || 'jarra sem bebida no livro',
    'jarra-alta': W => W.bebida.some(q => q.k === 'cerveja') || 'jarra alta sem cerveja',
    anforeta: W => W.bebida.some(q => q.k === 'vinho') || W.bens.some(q => q.como === 'anforeta') || 'ânfora sem vinho nem azeite',
    pote: W => W.bebida.some(q => q.k === 'mel') || W.bens.some(q => q.como === 'pote' || q.como === 'potes') || 'pote sem hidromel, mel nem a louça da casa',
    cabaca: W => W.bebida.some(q => q.k === 'pulque') || 'cabaça sem pulque',
    'jarro-madeira': W => W.bebida.length || W.bens.some(q => ['anforeta', 'pote', 'potes'].includes(q.como)) || 'jarro sem bebida nem guardados',
    caneca: W => !!W.louca || 'caneca sem louça (nem fregueses nem moradores)', taca: W => !!W.louca || 'taça sem louça', copo: W => !!W.louca || 'copo sem louça', 'caneca-madeira': W => !!W.louca || 'caneca sem louça',
    tigela: W => W.mesa.some(q => q.prato) || W.comida.length > 0 || 'tigela sem comida', prato: W => W.mesa.some(q => q.prato) || W.comida.length > 0 || 'prato sem comida',
    'prato-peixe': W => W.mesa.some(q => q.prato === 'peixe') || has(W, 'comida', 'peixe') || 'prato de peixe sem peixe',
    pao: W => W.comida.some(q => q.pao) || 'pão sem o grão de um pão na comida', tortilhas: W => has(W, 'comida', 'milho') || W.mesa.some(q => q.prato === 'milho') || 'tortilhas sem milho',
    queijo: W => W.bens.some(q => q.k === 'queijo') || 'queijo sem queijo na casa',
    presunto: W => has(W, 'comida', 'carne') || W.bens.some(q => q.k === 'carne_seca') || 'presunto sem carne',
    'peixe-seco': W => has(W, 'comida', 'peixe') || W.bens.some(q => q.k === 'bacalhau' || q.k === 'atum') || 'peixe seco sem peixe',
    alho: W => has(W, 'comida', 'horta') || 'réstia de alho sem a horta', ervas: W => has(W, 'comida', 'horta') || 'ervas sem a horta', milho: W => has(W, 'comida', 'milho') || 'milho pendurado sem milho',
    saco: W => cereal(W) || 'saco sem grão', cesto: W => W.comida.some(q => ['fruta', 'ovos', 'marisco'].includes(q.k)) || 'cesto sem fruta, ovos nem mariscos',
    lenha: W => !!W.lenha || 'lenha sem madeira no armazém do povo',
    panela: W => !!W.cozinha || 'panela sem fogo cozinhando', caldeirao: W => (!!W.cozinha && !!W.metal) || 'caldeirão sem fogo cozinhando ou sem metal',
    // (the lamp of the people's own — its model the one its people makes, At.LUZ — with the oil there is; the candle where it lights candles;
    // the ocote of the lake, the brazier, the lantern of horn by their causes: D-1012)
    lamparina: W => lamp(W, 'lamparina'), 'lamparina-pires': W => lamp(W, 'lamparina-pires'), 'lamparina-pedra': W => lamp(W, 'lamparina-pedra'), 'lamparina-pe': W => lamp(W, 'lamparina-pe'),
    vela: W => (!!W.luz && W.luz.cera) || festa(W, 'vela') || 'vela sem cera nem sebo, ou de um povo que não acende velas (nem a cera da festa)',
    ocote: W => (!!W.luz && !!W.luz.tocha) || 'tocha de ocote sem madeira ou de um povo que não a acende', braseira: (W, t) => (!!W.luz && (!!W.luz.braseira || (/luz-chao/.test(t.key) && !!W.luz.tocha))) || 'braseiro sem frio nem casa rica, sem lenha ou de um povo que não o usa', // (or the splinters of the lake's light, where no wall of the house has room for their holder: L-2959r)
    bula: (W, t, b) => (!!G.CasaAssina && G.CasaAssina.bulas(b).some(id => t.key === 'bula/' + id)) || 'bula de ninguém que tenha crescido na casa', // (L-2959t)
    lanterna: W => (!!W.luz && !!W.luz.lanterna) || 'lanterna de chifre sem o chifre do boi, sem casa rica ou sem o que queimar',
    'pano-dobrado': W => W.weave || W.bens.some(q => q.k === 'tecido') || 'pano onde o povo não tece',
    // (the rug and the hanging of whoever paid for them: a household, a building whose use says whose wealth it shows — L-2251)
    tapete: (W, t, b) => (!!W.pano && (W.pano.tapete || W.weave) && dono(b)) || 'tapete sem tecelagem, sem riqueza ou sem casa que o pagou', tapecaria: (W, t, b) => (!!W.pano && W.pano.tapecaria && dono(b)) || 'tapeçaria sem tecelagem, sem riqueza ou sem casa que a pagou',
    cavilha: () => true, // (the peg of what hangs: its own cause, checked with it)
    suporte: W => (!!W.luz && (!!W.luz.k || W.luz.cera)) || 'suporte de lamparina sem lamparina nem vela',
    'rabisco-a': W => W.rabiscos > 0 || 'riscos de carvão sem doses servidas', 'rabisco-b': W => W.rabiscos > 0 || 'riscos sem doses', 'rabisco-c': W => W.rabiscos > 0 || 'riscos sem doses', 'rabisco-d': W => W.rabiscos > 0 || 'riscos sem doses',
    teia: W => !!W.teia || 'teia numa casa nova ou cuidada',
    // ---- what is served (D-748): the dish of who eats it; the cup of whose round is done
    'comida-peixe': W => eats(W, 'comida-peixe') || 'prato de peixe sem ninguém comendo peixe', 'comida-marisco': W => eats(W, 'comida-marisco') || 'mariscos sem ninguém comendo',
    'comida-carne': W => eats(W, 'comida-carne') || 'carne sem ninguém comendo carne', 'comida-arroz': W => eats(W, 'comida-arroz') || 'arroz sem ninguém comendo arroz',
    'comida-trigo': W => eats(W, 'comida-trigo') || 'pão e caldo sem ninguém comendo', 'comida-cevada': W => eats(W, 'comida-cevada') || 'caldo de cevada sem ninguém comendo',
    'comida-milho': W => eats(W, 'comida-milho') || 'tortilhas sem ninguém comendo', 'comida-sorgo': W => eats(W, 'comida-sorgo') || 'mingau sem ninguém comendo',
    'comida-horta': W => eats(W, 'comida-horta') || 'sopa sem ninguém comendo', 'comida-ovos': W => eats(W, 'comida-ovos') || 'ovos sem ninguém comendo',
    'comida-leite': W => eats(W, 'comida-leite') || 'coalhada sem ninguém comendo', 'comida-fruta': W => eats(W, 'comida-fruta') || 'frutas sem ninguém comendo',
    'comida-mel': W => eats(W, 'comida-mel') || 'pão com mel sem ninguém comendo', 'comida-azeite': W => eats(W, 'comida-azeite') || 'pão com azeite sem ninguém comendo',
    'comida-provisao': W => eats(W, 'comida-provisao') || 'o prato do dia sem ninguém comendo',
    'bebida-cerveja': W => drank(W, 'cerveja') || 'caneca de cerveja sem rodada', 'bebida-cerveja-copo': W => drank(W, 'cerveja') || 'copo de cerveja sem rodada',
    'bebida-vinho': W => drank(W, 'vinho') || 'taça de vinho sem rodada', 'bebida-vinho-copo': W => drank(W, 'vinho') || 'copo de vinho sem rodada',
    'bebida-pulque': W => drank(W, 'pulque') || 'cuia de pulque sem rodada', 'bebida-mel': W => (drank(W, 'mel') && W.couro) || 'chifre de hidromel sem rodada ou sem o couro do abate',
    'bebida-mel-caneca': W => drank(W, 'mel') || 'caneca de hidromel sem rodada',
    // ---- the marks of the night (D-749)
    'mancha-a': W => W.manchas > 0 || 'anel de cerveja sem doses servidas', 'mancha-b': W => W.manchas > 0 || 'anel sem doses', 'mancha-c': W => W.manchas > 0 || 'mancha sem doses', 'mancha-d': W => W.manchas > 0 || 'mancha sem doses',
    ossos: W => W.mesa.some(q => q.jogo) || 'ossinhos sem jogo à mesa',
    cacos: W => (W.chao.some(q => q.k === 'cacos') && W.barro) || 'cacos sem caneca de barro quebrada', 'caneca-caida': W => W.chao.some(q => q.k === 'caneca-caida') || W.caidos.length > 0 || 'caneca caída sem briga nem desmaio',
    poca: W => W.chao.some(q => q.k === 'poca') || W.caidos.length > 0 || 'poça sem nada derramado',
    lousa: W => (!!W.lousa && W.lousa.k === 'lousa') || 'lousa sem o porte da lousa', quadro: W => (!!W.lousa && W.lousa.k === 'quadro') || 'quadro sem o porte do quadro', placa: W => (!!W.lousa && W.lousa.k === 'placa') || 'placa pintada sem casa rica ou grande',
    'pano-ombro': W => !!W.ombro || 'pano no ombro sem taverneiro de povo que tece',
    // ---- the fourth wave (T7, D-880 to D-885): the feast's decorations by what they are made of, its platter; the door barred and
    // broken in; the games at the tables; the cup of who fainted
    'guirlanda-flores': W => festaM(W, 'guirlanda-flores') || 'guirlanda de flores sem festa', 'guirlanda-horta': W => festaM(W, 'guirlanda-horta') || 'guirlanda da horta sem festa',
    bandeirolas: W => (festaM(W, 'bandeirolas') && W.weave) || 'bandeirolas sem festa ou onde o povo não tece', 'pano-festa': W => (festaM(W, 'pano-festa') && W.weave) || 'pano da festa sem festa ou onde o povo não tece',
    'estandarte-classico': W => festaM(W, 'estandarte-classico') || 'estandarte sem festa', 'estandarte-romano': W => festaM(W, 'estandarte-romano') || 'estandarte sem festa',
    'estandarte-grego': W => festaM(W, 'estandarte-grego') || 'estandarte sem festa', 'estandarte-egipcio': W => festaM(W, 'estandarte-egipcio') || 'estandarte sem festa',
    'estandarte-nordico': W => festaM(W, 'estandarte-nordico') || 'estandarte sem festa', 'estandarte-asteca': W => festaM(W, 'estandarte-asteca') || 'estandarte sem festa',
    petalas: W => festa(W, 'petalas') || 'pétalas sem festa',
    'comida-festa-classico': W => pratoF(W, 'comida-festa-classico') || 'prato da festa sem festa', 'comida-festa-romano': W => pratoF(W, 'comida-festa-romano') || 'prato da festa sem festa',
    'comida-festa-grego': W => pratoF(W, 'comida-festa-grego') || 'prato da festa sem festa', 'comida-festa-egipcio': W => pratoF(W, 'comida-festa-egipcio') || 'prato da festa sem festa',
    'comida-festa-nordico': W => pratoF(W, 'comida-festa-nordico') || 'prato da festa sem festa', 'comida-festa-asteca': W => pratoF(W, 'comida-festa-asteca') || 'prato da festa sem festa',
    tranca: W => (!!W.porta && W.porta.estado === 'trancada') || 'tranca numa porta que não está trancada',
    'porta-caida': W => (!!W.porta && W.porta.estado === 'arrombada') || 'porta caída numa porta que não foi arrombada', lascas: W => (!!W.porta && W.porta.estado === 'arrombada') || 'lascas sem arrombamento',
    dado: W => W.jogos.some(q => q.dados) || 'dados sem jogo de dados', 'copo-dados': W => W.jogos.some(q => q.dados && q.dados.copo) || 'copo de dados sem jogo',
    cartas: W => W.jogos.some(q => q.cartas) || 'cartas sem jogo de cartas', monte: W => W.jogos.some(q => q.cartas && q.cartas.monte) || 'monte sem jogo de cartas',
  };
  // ---- the seats of power (js/dentro-poder.js, D-1100 to D-1109): each thing read again from the world — the store of the people, its years, its wars —,
  // not from the record alone
  const fc = b => G.Fac.ofSet(b.set), tem = (b, k) => { const f = fc(b); return !!f && (f.stock[k] || 0) >= 1; };
  const doc = (W, k) => (!!W.poder && W.poder.arq.tipos.includes(k)) || `${k} de um povo que não escreve nisso`;
  const bem = (k, m) => (W, t, b) => (t.bem && (k ? k.includes(t.bem) : true) && !!W.poder && W.poder.tes.some(q => q.k === t.bem) && tem(b, t.bem)) || `${m} sem o bem no armazém do povo`;
  const DP = {
    'saco-selado': (W, t, b) => (!!W.poder && !!W.poder.moeda && W.poder.moeda.sacos > 0 && tem(b, 'moedas')) || 'saco de moedas sem o dinheiro do povo',
    lingote: bem(['ouro', 'estanho', 'prata'], 'barra'), lingotes: bem(['ouro', 'estanho', 'prata'], 'pilha de barras'), 'lingote-boi': bem(['cobre'], 'lingote'), cofrinho: bem(['joias'], 'cofrinho'), 'tigela-contas': bem(['perolas', 'coral'], 'tigela'), presas: bem(['marfim'], 'presas'),
    'rolo-pano': bem(['seda'], 'seda'), tecidos: (W, t, b) => (t.bem === 'moedas' ? (!!W.poder && !!W.poder.grande && W.poder.grande.pano === 1 && tem(b, 'moedas')) || 'mantas do grande valor sem o dinheiro do povo' : bem(['tecido'], 'panos')(W, t, b)), 'pele-rolo': bem(['pele_rara'], 'peles'), 'plumas-feixe': bem(['plumas'], 'plumas'), 'pote-selado': (W, t, b) => (W.barro ? bem(['incenso', 'especiarias'], 'pote')(W, t, b) : 'pote de barro sem a cerâmica'),
    rolos: W => doc(W, 'rolos'), 'rolos-1': W => doc(W, 'rolos'), tabuletas: W => doc(W, 'tabuletas'), 'tabuletas-1': W => doc(W, 'tabuletas'), livros: W => doc(W, 'livros'), 'livros-1': W => doc(W, 'livros'), 'tabuas-barro': W => doc(W, 'tabuas-barro'), 'tabuas-barro-1': W => doc(W, 'tabuas-barro'),
    'varas-conta': W => doc(W, 'varas-conta'), 'nos-conta': W => doc(W, 'varas-conta'), // (the count of who does not write — and of a people whose writing is for stones: P.ESCRITA)
    'rolo-aberto': W => doc(W, 'rolos'), 'tabuleta-aberta': W => doc(W, 'tabuletas'), 'livro-aberto': W => doc(W, 'livros'), 'tabua-barro': W => doc(W, 'tabuas-barro'), tinteiro: W => (!!W.poder && !!W.poder.arq.esc) || 'tinta de quem não escreve', estilete: W => (!!W.poder && !!W.poder.arq.esc) || 'estilete de quem não escreve',
    'folha-couro': W => (!!W.poder && !!W.couro && !!G.DentroPoder.escreve(W.civ, W.poder.arq.tipos[0]).couro) || 'a pele sob a escrita de quem não escreve em tábuas, ou não tem couro',
    selo: (W, t, b) => (!!W.poder && W.poder.selo > 0 && W.poder.selo === fc(b).leader) || 'selo sem quem governe',
    mastro: (W, t, b) => (t.de === 'luto' ? !!G.TavernaContexto.luto(fc(b).id) : ((G.S.wz && G.S.wz.wars || []).some(w => (w.end && w.treaty && w.treaty.winner === fc(b).id && (w.treaty.loser ? w.treaty.loser === t.de : w.a.includes(t.de) || w.b.includes(t.de))) || (w.peaces || []).some(q => q.winner === fc(b).id && (q.a === t.de || q.b === t.de))) || (G.S.factions.get(t.de) || {}).conq === fc(b).id) && (!t.civ || t.civ === ((G.S.factions.get(t.de) || {}).civ || 'classico'))) || 'estandarte de um povo que não foi vencido, ou luto por ninguém',
    manto: (W, t, b) => (W.weave || W.couro) && [...G.S.villagers.values()].some(v => v.inside === b.id && v.role === 'guerreiro' && !v.sleeping && v.task && G.Atmos.POST.has(v.task.type) && G.Fac.idOfV(v) === fc(b).id) || 'manto sem guarda da casa, ao seu posto', trouxa: W => (!!W.poder && W.poder.ajuda + W.poder.mantos > 0) || 'trouxa de ninguém', 'manta-dobrada': W => W.weave || W.couro || 'manta sem lã nem couro',
    'roupa-dobrada': W => W.weave || W.couro || 'roupa sem pano nem couro', brinquedo: W => (!!W.poder && W.poder.filhos > 0) || 'brinquedo sem criança', 'vaso-flores': W => (!!W.poder && !!W.poder.flor && W.barro && !W.poder.luto) || 'flores no frio, sem jarro ou em luto', pimentas: W => has(W, 'comida', 'horta') || 'pimentas sem a horta', 'carne-tiras': W => has(W, 'comida', 'carne') || has(W, 'bens', 'carne_seca') || 'tiras de carne sem carne', cebolas: W => has(W, 'comida', 'horta') || 'cebolas sem a horta', 'tabua-corte': W => has(W, 'comida', 'horta') || 'legumes sem a horta',
  };
  const deForma = (W, f) => !!W.poder && ((!!W.poder.moeda && W.poder.moeda.forma === (f === 'fio' ? 'barra' : f)) || (f === 'disco' && !!W.poder.grande && !W.poder.grande.pano)); // (its own coin; the discs of the great value)
  for (const f of ['disco', 'anel', 'barra', 'fio', 'grao']) for (const z of ['p', 'm', 'g']) DP[`moedas-${f}-${z}`] = (W, t, b) => (deForma(W, f) && tem(b, 'moedas')) || 'moedas sem o dinheiro do povo, ou de outra forma que não a sua';
  // (the money told and weighed; the yarn of who lives there; the feast's garlands, by the city's own feast and the cold: D-1106)
  const emFesta = b => { const q = G.S.settlements.get(b.set), p0 = q && q.festPlan; return !!q && (q.feast > 0 || !!(p0 && p0.day === G.S.day && p0.key && !p0.cancel)); };
  Object.assign(DP, { 'moedas-colunas': (W, t, b) => (deForma(W, 'disco') && tem(b, 'moedas')) || 'colunas de moedas sem o dinheiro do povo', balanca: (W, t, b) => (!!W.poder && !!W.poder.moeda && tem(b, 'moedas') && G.Origem.matOK(fc(b).id, t.mt, fc(b).tech.known)) || 'balança sem dinheiro a pesar, ou de um metal que o povo não tem',
    novelos: (W, t, b) => (W.weave && [...G.S.villagers.values()].some(v => v.home === b.id)) || 'novelos onde ninguém mora, ou o povo não tece', 'guirlanda-gomo': (W, t, b) => (emFesta(b) && !!W.poder && W.poder.festa === 'flores') || 'guirlanda sem festa, ou de flores no frio', 'guirlanda-ramo': (W, t, b) => (emFesta(b) && !!W.poder && W.poder.festa === 'ramos' && tem(b, 'wood')) || 'ramos sem festa ou sem a lenha do povo', 'guirlanda-laco': (W, t, b) => (emFesta(b) && W.weave) || 'laço sem festa, ou de um povo que não tece' });
  const doDom = b => { const f = fc(b), a = f && f.aud; return !!a && a.b === b.id && !!a.dom && a.dom.n > 0; }; // (an embassy heard in this house, that brought something)
  // (and what the workshop's own things are there for in such a house: a basket of the treasury's cacao, the hall's cups on their sideboard)
  const CESTO = CAUSA.cesto, SACO = CAUSA.saco; DP.cesto = (W, t, b) => (t.dom ? doDom(b) || 'presente sem embaixada' : t.bem ? bem(['cacau'], 'cesto')(W, t, b) : CESTO(W, t, b)); DP.saco = (W, t, b) => (t.dom ? doDom(b) || 'presente sem embaixada' : SACO(W, t, b)); const APAR = k => { const f = CAUSA[k]; DP[k] = (W, t, b) => ((t.aparador || t.banq || t.guarda) && W.poder ? (t.guarda && !W.poder.mantos ? 'caneca de guarda sem guarda de serviço' : t.banq && !W.poder.banquete ? 'mesa posta sem banquete' : W.barro || k === 'caneca-madeira' || 'louça do salão sem a olaria do povo') : f(W, t, b)); }; for (const k of ['taca', 'copo', 'caneca', 'caneca-madeira']) APAR(k);
  for (const k in CAUSA) if (/^comida-/.test(k) && !DP[k]) { const f = CAUSA[k]; DP[k] = (W, t, b) => (t.banq ? (!!W.poder && !!W.poder.banquete) || 'mesa posta sem banquete' : f(W, t, b)); } // (the banquet's dishes: rule 595)
  Object.assign(CAUSA, DP);
  // (what hangs on a house's rack is the sign of a trade somebody grown of that house keeps, of a stuff the people has: D-1550, rule 990)
  const FORA = { 'casa-fio-conchas': ['marisco'], 'casa-fio-peixes': ['peixe'], 'casa-fio-frutas': ['fruta'], 'casa-fio-cebolas': ['horta'], 'casa-fio-pimentas': ['horta'], milho: ['milho'], 'sinal-molhos': ['trigo', 'cevada', 'sorgo', 'arroz'] };
  // (a peg's: the tool of a grown one who lives here and is in, or its clean place while they are out — never both, never of another: D-1551)
  const NOPREGO = (W, t, b) => { const v = G.S.villagers.get(t.prego), DC = G.DentroCasa; if (!v || v.home !== b.id) return 'prego de quem não mora na casa'; if (!G.Vg.grown(v) || v.captive) return 'prego de quem não é um crescido livre da casa'; const k = DC.ferramenta(v); if (!k || G.Itens.def(k).kind !== t.k.slice(3).split('.')[0]) return `prego com o que não é a ferramenta de quem é ${v.roleBack || v.role}`; return (t.k[1] === 't') === (v.inside === b.id && G.Inv.ACT_TOOL[v.act] !== G.Itens.def(k).kind && !G.Inv.kitReal(v)) ? true : 'a ferramenta no prego de quem saiu com ela, ou só o lugar dela com o dono em casa'; };
  const OFICIO = (W, t, b) => { const v = G.S.villagers.get(t.v), f = fc(b); if (!v || v.home !== b.id) return 'sinal do ofício de quem não mora na casa'; if (!G.Vg.grown(v)) return 'sinal do ofício de quem ainda não cresceu'; if ((v.roleBack || v.role) !== t.sinal) return `sinal de ${t.sinal} de quem é ${v.roleBack || v.role}`;
    if ((t.pmat === 'ferro' || t.pmat === 'bronze') && !G.Origem.matOK(f.id, t.pmat, f.tech.known)) return `ferramenta de ${t.pmat} de um povo que não o tem`; if (/^sinal-(serra|forja)$/.test(t.k) && !W.metal) return 'serra ou forja sem metal'; if (t.k === 'sinal-pele' && !W.couro) return 'pele sem couro'; if (t.k === 'sinal-potes' && !W.barro) return 'potes sem barro'; if (t.k === 'casa-meada' && !W.weave) return 'meada de um povo que não fia';
    if (t.k === 'casa-fio-pimentas' && W.civ !== 'asteca') return 'pimentas fora da terra delas'; const q = FORA[t.k]; if (q) { const p = G.Origem.parts('f:' + f.id, 'food'); if (!q.some(k => (p[k] || 0) >= 0.24 || W.comida.some(c => c.k === k))) return `${t.k} sem ${q.join(' nem ')} no livro do povo nem na despensa`; } return true; };
  // (the mats of the night, rolled: as many as the room has of somebody's that nobody lies on — D-1553)
  const ROLOS = (W, t, b) => { const n = G.Interiors.esteiras(b).filter(e => !e.it.de && t.salas.includes(e.it.room) && e.donos.length && !e.deitados.length && !e.ocupada).length; return (n > 0 && t.rolo <= n + 1) || `esteira enrolada (${t.rolo}) num cômodo que tem ${n} por abrir`; };
  // (a toy, of a child of three to seven who lives there; the bands, of a baby under two; both of a stuff the people has — D-1554)
  const CRIANCA = (W, t, b) => { const v = G.S.villagers.get(t.v); if (!v || v.home !== b.id) return `${t.k} de quem não mora na casa`; if (t.k === 'faixas') return v.age >= 2 ? 'faixas sem bebê' : !W.weave ? 'faixas de um povo que não tece' : true; return v.age < 3 || v.age >= 8 ? `brinquedo de quem tem ${v.age | 0} anos` : t.k === 'bicho-barro' && !W.barro ? 'bicho de barro sem barro' : t.k === 'boneca' && !W.weave ? 'boneca de pano sem pano' : true; };
  // (what the door tells: one thing — a grown one dead today or yesterday, a birth, the feast of the town — D-1555)
  const COBERTA = (W, t) => { const v = G.S.villagers.get(t.v); return !(W.weave || W.couro) ? 'coberta num povo sem fio nem couro' : (v && v.sleeping && v.age >= 2) || 'coberta sobre quem não dorme'; }; // (D-1556)
  const PORTA = (W, t, b) => { const S = G.S, v = t.v ? S.villagers.get(t.v) : null; if (t.porta === 'luto') { const d = S.dead.get(t.v); if (t.k !== (W.civ === 'romano' ? 'cipreste' : 'pano-cru')) return `${t.k} por luto num povo ${W.civ}`; return (d && d.age >= 18 && S.day - d.died <= 1 && G.Atmos.moradores(b).some(q => q.widow === d.id || q.father === d.id || q.mother === d.id)) || 'luto à porta por quem não morreu ontem, ou não era dali'; }
    if (t.porta === 'nasceu') return !v || v.home !== b.id || v.age >= 2 || S.day - v.born > 1 ? 'nascimento à porta sem quem tenha nascido ontem ou hoje' : t.k === (W.civ === 'romano' ? 'ramo-festa' : W.civ === 'grego' ? (v.g === 'm' ? 'ramo-oliveira' : 'fita-la') : '') || `${t.k} à porta de um povo ${W.civ}`;
    return t.k !== 'ramo-festa' ? `${t.k} por festa` : !emFesta(b) ? 'ramo de festa num dia sem festa' : G.TavernaContexto && G.TavernaContexto.luto(fc(b).id) ? 'ramo de festa num povo de luto' : true; };
  // (the crockery: a bowl of who eats in the house, laid in the hours of the supper and full only when it is cooked; a cloth over the one of who is far; a cloth of no colour for a grown one dead today or yesterday, of those the house wept; the pile, of
  // as many as it says — D-1552)
  const LOUCA = (W, t, b) => { const S = G.S, L = G.Lar, As = G.CasaAssina, v = t.v ? S.villagers.get(t.v) : null, ceia = L.SUPPER(S.time); if (t.louca === 'pilha') return t.n > 0 && t.n <= G.Atmos.moradores(b).filter(q => q.age >= 2).length ? true : `pilha de ${t.n} tigelas numa casa de ${G.Atmos.moradores(b).length}`;
    if (t.louca === 'luto') { const d = S.dead.get(t.v); return (d && d.age >= 18 && S.day - d.died <= 1 && G.Atmos.moradores(b).some(q => q.widow === d.id || q.father === d.id || q.mother === d.id)) || 'pano de luto por quem não morreu ontem, ou não era dali'; }
    if (!v || v.home !== b.id || v.age < 2) return 'tigela de quem não come ali'; if (t.louca === 'fora') return As.fora(v) || 'pano por cima da tigela de quem não está longe'; if (As.fora(v)) return 'mesa posta para quem está longe';
    return !ceia ? 'mesa posta fora da hora da ceia' : t.k === 'tigela-cheia' && !L.cooked(b) ? 'tigela cheia de uma ceia que ninguém fez' : true; };
  // (the hands' catalogue: an arm of those the people forged — no more of a kind than its share —, a ball of a child's, the knife that notches the tallies; a noble pack's small thing has the cause of the workshop's)
  const PODER = t => (/^it:bola/.test(t.k) ? DP.brinquedo : /^it:faca/.test(t.k) ? (W, q, b) => (!!W.poder && 'it:' + W.poder.arq.faca === q.k && G.Origem.matOK(fc(b).id, q.k.split('.')[1], fc(b).tech.known)) || 'faca de entalhar num povo que escreve, ou de um metal que não tem' : /^it:/.test(t.k) ? (W, q, b) => (tem(b, 'armas') && W.arsenal.some(a => 'it:' + a.k === q.k)) || 'arma que o povo não tem no armazém' : /^nb:.*\/taca$/.test(t.k) ? CAUSA.taca : /^nb:.*\/(?:prato|jarra|copinho|pilha-copinhos)$/.test(t.k) ? (W, q) => (!!W.poder && W.barro && (!!q.aparador || (!!q.banq && !!W.poder.banquete))) || 'louça do salão fora do aparador e da mesa posta, ou sem a olaria do povo' : /^nb:.*\/rhyton$/.test(t.k) ? (W, q, b) => (!!q.aparador && ['ouro', 'prata', 'bronze'].some(x => G.Origem.matOK(fc(b).id, x, fc(b).tech.known))) || 'uma cabeça de metal precioso num povo que não o tem' : /^nb:.*\/(?:selo|sinete)$/.test(t.k) ? DP.selo : /^nb:.*\/varas$/.test(t.k) ? DP['varas-conta'] : /^nb:.*\/tabletes-prateleira$/.test(t.k) ? DP['tabuas-barro'] : /^nb:.*\/cacau$/.test(t.k) ? bem(['cacau'], 'cacau') : null);
  for (const c of ['asteca', 'classico', 'egipcio', 'grego', 'nordico', 'romano']) { const f = CAUSA['estandarte-' + c]; CAUSA['estandarte-' + c] = (W, t, b) => (t.de ? (W.poder ? DP.mastro(W, t, b) : 'troféu ou luto fora de uma sede') : f(W, t, b)); } // (hung in a chief's house, where no pole stands: L-2349k)
  for (const c of ['asteca', 'classico', 'egipcio', 'grego', 'nordico', 'romano']) { CAUSA['bandeira-' + c] = (W, t, b) => (!W.poder ? 'troféu fora de uma sede' : t.civ !== c ? `a bandeira de um povo ${c} num troféu de outro (${t.civ})` : DP.mastro(W, t, b)); CAUSA['manto-' + c] = (W, t, b) => (!W.weave ? 'manto de pano de um povo que não tece' : W.civ !== c && G.DentroPoder.ARMA[W.civ] ? `o manto de um povo ${c} em casa de outro` : DP.manto(W, t, b)); CAUSA['guirlanda-gomo-' + c] = (W, t, b) => (W.civ !== c && G.DentroPoder.ARMA[W.civ] ? `a guirlanda de um povo ${c} em casa de outro` : CAUSA['guirlanda-gomo'](W, t, b)); } // (each people's own: L-2349m, L-2349n, L-2349q)
  CAUSA['tabua-corte-asteca'] = (W, t, b) => (W.civ !== 'asteca' ? 'a tábua da terra do milho noutra cozinha' : CAUSA['tabua-corte'](W, t, b)); // (its own food, its own glass: L-2349o)
  QA.dentroCausa = CAUSA; // (for the guard: every thing of the file has its cause here — rule 296)
  // (two things in one place — each box as it lies, the round things by their circles —: a bar of gold inside the cloth, a cup inside another. What a hand heaps
  // is not that: coins run together, the bags' feet in them. [[how far one goes into the other, the one, the other], …], the worst first — T-2246)
  const entra = (p, q) => { const dx = q.t.x - p.t.x, dz = q.t.z - p.t.z; if (p.r && q.r) return p.r + q.r - Math.hypot(dx, dz); if (p.r) return entra(q, p); if (q.r) { const a = Math.abs(dx * p.c - dz * p.z) - p.a, c = Math.abs(dx * p.z + dz * p.c) - p.n; return q.r - (a > 0 && c > 0 ? Math.hypot(a, c) : Math.max(a, c)); }
    let f = 9; for (const [x, z] of [[p.c, -p.z], [p.z, p.c], [q.c, -q.z], [q.z, q.c]]) { const r = o => o.a * Math.abs(o.c * x - o.z * z) + o.n * Math.abs(o.z * x + o.c * z); f = Math.min(f, r(p) + r(q) - Math.abs(dx * x + dz * z)); } return f; };
  const MOEDAS = /^moedas-/, SOLTO = /^(moedas-|saco-selado$)/, ORELHA = /(^|\/)taca$/; // (a cup with ears is its bowl: two may stand ear by ear)
  // (an arm turned as it hangs or leans: its box there; an arm and the peg it hangs from: one mark — D-1105b)
  const caixaPre = (m, M) => { const X = [9, 9, 9, -9, -9, -9]; for (const x of [-m.w / 2, m.w / 2]) for (const y of [0, m.h]) for (const z of [-m.d / 2, m.d / 2]) for (let i = 0; i < 3; i++) { const v = M[i] * x + M[4 + i] * y + M[8 + i] * z + M[12 + i]; X[i] = Math.min(X[i], v); X[3 + i] = Math.max(X[3 + i], v); } return X; }, noPar = t => t.key.replace('/cavilha/', '/armeiro/');
  // (where a thing may hang in a building: the top of each peg, 56 mm out of its wall, and the pegs and the posts a rack's own model says — its anchors)
  const PINO = 0.0276; const pinosDe = (b, p, list) => { const out = list.filter(t => t.k === 'cavilha').flatMap(t => [[0.016, PINO], [0.034, 0.029]].map(([z, y]) => [t.lv, t.x + z * t.s[2] * Math.sin(t.ry || 0), t.y + y, t.z + z * t.s[2] * Math.cos(t.ry || 0)])); /* (where a cord lies, and its button, that a helmet sits on) */ const MV = G.Movel3D; if (MV && MV.pick) for (const it of p.items) { if (it.kind !== 'armeiro') continue; const mv = MV.pick(it.kind, MV.look(b).civ, it.w, it.d, it.h), l = p.levels.find(q => q.lv === it.lv); if (!mv || !l) continue; const c = Math.cos(it.ry || 0), n = Math.sin(it.ry || 0); for (const a of MV.anchorsOf(mv)) if (/^(espada|elmo|lanca|escudo)$/.test(a.k)) out.push([it.lv, it.x + a.x * c + a.z * n, l.y + (it.y || 0) + FLOOR_UP + a.y, it.z - a.x * n + a.z * c, a.k]); } return out; };
  QA.dentroJuntas = list => { const out = [], por = new Map(); for (const t of list) { const m0 = MD(t.k); if (!m0 || !t.it || t.on === 'parede' || t.on === 'teto') continue; const m = t.deita ? { w: m0.h, d: m0.d, h: m0.w } : m0, s = t.s || [1, 1, 1], a0 = m.w * s[0] / 2, n = m.d * s[2] / 2, a = ORELHA.test(t.k) ? Math.min(a0, n) : a0, k = t.lv + '/' + t.it; (por.get(k) || por.set(k, []).get(k)).push({ t, a, n, r: Math.abs(a - n) < 0.12 * a ? (a + n) / 2 : 0, y0: t.y, y1: t.y + m.h * s[1], c: Math.cos(t.ry || 0), z: Math.sin(t.ry || 0) }); if (t.on === 'armeiro' && t.pre) { const o = por.get(k)[por.get(k).length - 1], X = caixaPre(m0, t.pre); Object.assign(o, { a: (X[3] - X[0]) / 2, n: (X[5] - X[2]) / 2, r: 0, y0: t.y + X[1], y1: t.y + X[4], t: Object.assign({}, t, { x: t.x + (X[0] + X[3]) / 2 * o.c + (X[2] + X[5]) / 2 * o.z, z: t.z - (X[0] + X[3]) / 2 * o.z + (X[2] + X[5]) / 2 * o.c }) }); } }
    for (const B of por.values()) for (let i = 1; i < B.length; i++) for (let j = 0; j < i; j++) { const p = B[i], q = B[j]; if (noPar(p.t) === noPar(q.t)) continue; if (Math.min(p.y1, q.y1) - Math.max(p.y0, q.y0) < 0.02 || (MOEDAS.test(p.t.k) && SOLTO.test(q.t.k)) || (MOEDAS.test(q.t.k) && SOLTO.test(p.t.k))) continue; const f = entra(p, q); if (f > 0.025) out.push([f, p.t, q.t]); } return out.sort((a, b) => b[0] - a[0]); };
  // (the walls' faces of a storey, as the plan has them: the distance of a point to the nearest face)
  // (the distance to the nearest face of a wall of the storey — and to the ring of a round hut, the shell's inner face on its ground storey:
  // the plan keeps the ring as the shell, not as a wall, L-2254)
  // (a dressed piece is as long as its room has made it, not as the plan's box: what stands on it is judged by its own boards, as they are drawn)
  const naNobre = (b, p, it, t) => G.Dentro3D.surfacesOf(b, p).some(s => { if (s.it.id !== it.id || !s.nobre) return false; const c = Math.cos(it.ry || 0), n = Math.sin(it.ry || 0), dx = t.x - it.x, dz = t.z - it.z; return Math.abs(dx * c - dz * n - s.x) < s.w / 2 + 0.06 && Math.abs(dx * n + dz * c - s.z) < s.d / 2 + 0.06 && Math.abs(t.y - s.y) < 0.03; });
  const faceDist = (p, lv, x, z) => { let d = 1e9; for (const w of p.walls) { if (w.lv !== lv) continue; const ax = w.b[0] - w.a[0], az = w.b[1] - w.a[1]; const L2 = ax * ax + az * az || 1; const t = G.clamp(((x - w.a[0]) * ax + (z - w.a[1]) * az) / L2, 0, 1); d = Math.min(d, Math.hypot(x - w.a[0] - ax * t, z - w.a[1] - az * t) - w.t / 2); }
    const sh = p.shell; if (sh && sh.kind === 'round' && lv === Math.min(...p.levels.map(q => q.lv))) d = Math.min(d, sh.r - sh.t - Math.hypot(x - sh.cx, z - sh.cz)); return d; };
  const ovR = (a, c, m) => a[0] < c[2] + m && c[0] < a[2] + m && a[1] < c[3] + m && c[1] < a[3] + m;
  // (what a storey keeps clear, the plan's own: the doors' ways, the stairs, the corridor — turned to the lot — and where one stands)
  const keep = (p, lv) => { const In = G.Interiors, P0 = p._P, s = p.side, L = p.lot.w; const out = [];
    if (P0 && P0.keepClear) for (const r of P0.keepClear(lv)) { const a = In.toLoc(s, L, r[0], r[1]), c = In.toLoc(s, L, r[2], r[3]); out.push([Math.min(a[0], c[0]), Math.min(a[1], c[1]), Math.max(a[0], c[0]), Math.max(a[1], c[1])]); }
    for (const it of p.items) if (it.lv === lv) for (const sp of it.spots || []) if (!sp.on) out.push([sp.x - 0.25, sp.z - 0.25, sp.x + 0.25, sp.z + 0.25]);
    return out; };
  QA.dentro = function (list) {
    const out = []; const D = G.Dentro3D, At = G.Atmos, In = G.Interiors; if (!D || !D.plan || !At || !At.within || !G.MESH3D) return out;
    for (const b of list) {
      if (!b || !b.built || b.type === 'ruin') continue; const p = G.Space.planMade ? G.Space.planMade(b) : null; if (!p || !p.grid) continue;
      const W = At.within(b); const pl = D.plan(b, p, true); const tag = `${b.type}#${b.id}`; const L = p.lot.w; const S = D.surfacesOf ? D.surfacesOf(b, p) : [], PN = pinosDe(b, p, pl.list);
      const fac = G.Fac.ofSet(b.set); const fid = fac ? fac.id : 0; const known = fac && fac.tech ? fac.tech.known : null;
      const counts = {}; for (const t of pl.list) counts[t.k] = (counts[t.k] || 0) + 1;
      // what the counts may be at most, by the world: a vessel a unit of drink (and the open one), the marks, the cups of the seats
      const units = W.bebida.reduce((n, q) => n + q.n + (q.aberta ? 1 : 0), 0) + 1 + W.bens.reduce((n, q) => n + (['anforeta', 'pote', 'potes'].includes(q.como) ? q.n : 0), 0);
      const vessels = ['jarra', 'jarra-alta', 'anforeta', 'pote', 'cabaca', 'jarro-madeira'].reduce((n, k) => n + (counts[k] || 0), 0);
      if (vessels > units + 1) out.push([3, `${tag}: ${vessels} jarras e ânforas desenhadas para ${units - 1} unidade(s) de bebida e guardados`, b.id]);
      // (the arms drawn are no more than the people has; the coin's heaps and the cups of a laid table by the same count — D-1105)
      if (W.arsenal) { const n = pl.list.filter(t => /^it:/.test(t.k) && !t.prego && !/^it:(bola|faca)/.test(t.k)).length, tot = W.arsenal.reduce((s, q) => s + q.n, 0), q = fac ? Math.floor(fac.stock.armas || 0) : 0; if (n > tot || tot > q) out.push([2, `${tag}: ${n} armas desenhadas, ${tot} da casa, ${q} no armazém do povo (nada vem do nada)`, b.id]);
        // (and each of a metal the store's arms are of, by the ledger — its own, or its fittings': L-2340c)
        const de = fac && G.Origem && G.Origem.parts ? G.Origem.parts('f:' + fac.id, 'armas') : null, sabe = de && Object.keys(de).length && !(de['?'] > 0); if (sabe) for (const t of pl.list) { const x = /^it:(?:lanca|espada|arco|clava|escudo|elmo|couraca)(?:\.(\w+))?$/.exec(t.k), m = x && (t.mt || (/^(?:pedra|bronze|ferro)$/.test(x[1]) ? x[1] : null)); if (m && !(de[m] > 0)) { out.push([2, `${tag}: ${t.k} de ${m}, e as armas do armazém são de ${Object.keys(de).join(' e ')} (nada vem do nada)`, b.id]); break; } } }
      if (pl.list.some(t => t.banq) && !(W.poder && W.poder.banquete)) out.push([3, `${tag}: a mesa posta sem banquete`, b.id]);
      if (W.poder) for (const [f, t, q] of QA.dentroJuntas(pl.list).slice(0, 4)) out.push([3, `${tag}: ${t.k} (${t.key}) ${(f * 100).toFixed(0)} cm dentro de ${q.k} (${q.key})`, b.id]);
      const marks = ['rabisco-a', 'rabisco-b', 'rabisco-c', 'rabisco-d'].reduce((n, k) => n + (counts[k] || 0), 0); if (marks > W.rabiscos) out.push([3, `${tag}: ${marks} riscos de carvão para ${W.rabiscos} (doses servidas: ${b.served || 0})`, b.id]);
      const rings = ['mancha-a', 'mancha-b', 'mancha-c', 'mancha-d'].reduce((n, k) => n + (counts[k] || 0), 0); if (rings > W.manchas) out.push([3, `${tag}: ${rings} anéis de cerveja para ${W.manchas} (doses servidas: ${b.served || 0})`, b.id]);
      // (what is served is as much as the world says is eaten, hot only while it is — D-748)
      const byId = new Map(W.mesa.map(q => [q.id, q]));
      for (const t of pl.list) {
        const g = /\/mesa\/(\d+)\/(prato|caneca)$/.exec(t.key); const q = g ? byId.get(+g[1]) : null; if (!g || !q) continue;
        const st = g[2] === 'prato' ? q.ps : q.cs; if ((t.st | 0) !== st) out.push([3, `${tag}: ${t.k} na mesa de #${q.id} no estágio ${t.st | 0}, o mundo diz ${st} (${q.why})`, b.id]);
        if (t.quente && (HOTD[t.k] === 0 || G.S.clock - (t.t0 || 0) >= At.COOL)) out.push([3, `${tag}: ${t.k} com vapor ${HOTD[t.k] === 0 ? 'num prato que não vem quente' : `servido há ${(G.S.clock - t.t0).toFixed(1)} s (esfria em ${At.COOL})`}`, b.id]);
      }
      for (const t of pl.list) {
        if (t.k === 'vela' && W.luz && (t.vs | 0) !== Math.min(3, Math.floor((1 - W.luz.vela) * 4 + 1e-6))) out.push([3, `${tag}: a vela no tanto ${t.vs | 0}, a noite deixou ${W.luz.vela.toFixed(2)}`, b.id]);
        if (t.k === 'lenha' && W.lenha && (t.st | 0) !== 4 - W.lenha.q) out.push([3, `${tag}: a pilha de lenha no tanto ${4 - (t.st | 0)}/4, há ${W.lenha.q}/4 (${W.lenha.why})`, b.id]);
      }
      for (const t of pl.list) {
        const m = MD(t.k); const what = `${tag}: ${t.k} (${t.on}, ${t.key})`;
        if (!m) { out.push([3, `${what} sem modelo`, b.id]); continue; }
        // the cause
        if (!t.why) out.push([3, `${what} sem o porquê`, b.id]);
        const c = t.sinal ? OFICIO : t.prego ? NOPREGO : t.louca ? LOUCA : t.rolo ? ROLOS : t.crianca ? CRIANCA : t.porta ? PORTA : t.coberta ? COBERTA : CAUSA[t.k] || PODER(t); const r = c ? c(W, t, b) : 'coisa sem regra de causa no verificador'; if (r !== true && !(r && typeof r !== 'string')) out.push([3, `${what}: ${r}`, b.id]);
        if (CLAY[t.k] && !W.barro) out.push([2, `${what} de barro onde o povo nunca teve a cerâmica (nada vem do nada)`, b.id]);
        if (t.k === 'caldeirao' && !W.metal) out.push([2, `${what} de metal onde o povo não tem metal`, b.id]);
        // (the stuff of a light: the clay where the people has had the ware, the bronze and the iron where it has had them — D-1012)
        if (t.lmat === 'barro' && !W.barro) out.push([2, `${what} de barro onde o povo nunca teve a cerâmica (nada vem do nada)`, b.id]);
        if ((t.lmat === 'bronze' || t.lmat === 'ferro') && !G.Origem.matOK(fid, t.lmat, known)) out.push([2, `${what} de ${t.lmat} onde o povo não tem a arte e o metal (nada vem do nada)`, b.id]);
        if (t.lit && W.poder && At.salas) { const s = At.salas(b), m = s && p.rooms.find(q => (q.lv || 0) === (t.lv || 0) && t.x >= q.r[0] && t.x <= q.r[2] && t.z >= q.r[1] && t.z <= q.r[3]); if (m && !s.has(m.id)) out.push([3, `${what} acesa numa sala onde ninguém está acordado (${m.fn}: G.Atmos.salas, L-2349h)`, b.id]); }
        if (t.lit && !(W.luz && W.luz.acesa) && !(t.festa && W.festa && W.festa.acesa) && !(t.conselho && W.conselho && At.lit(b))) out.push([3, `${what} acesa sem ninguém acordado no escuro (${W.luz ? W.luz.why : 'nada para queimar'})`, b.id]);
        // (a part of the feast's platter only of what the recipe spent; a die on a face of its own)
        if (/^comida-festa-/.test(t.k) && W.festa && W.festa.prato && JSON.stringify(t.de || []) !== JSON.stringify(W.festa.prato.de)) out.push([3, `${what}: as partes do prato da festa não são as que a receita gastou`, b.id]);
        if (t.k === 'dado' && !(t.face >= 0 && t.face <= 6)) out.push([3, `${what}: um dado sem a face que o mundo jogou`, b.id]);
        // in the lot
        const pad = t.on === 'fora' ? 0.1 : 0; if (!(t.x > -pad && t.x < L + pad && t.z > -pad && t.z < L + pad)) out.push([2, `${what} fora do lote (${t.x}, ${t.z})`, b.id]);
        const l = p.levels.find(q => q.lv === t.lv); if (!l) { out.push([3, `${what} num andar que a planta não tem`, b.id]); continue; }
        if (/^(tapete|tapecaria)$/.test(t.k) && W.poder && G.Sala3D && G.Sala3D.rooms && G.Sala3D.rooms(b, p).some(r => (r.lv || 0) === t.lv && t.x > r.r[0] && t.x < r.r[2] && t.z > r.r[1] && t.z < r.r[3])) out.push([3, `${what}: um pano da oficina numa sala que a arte nobre veste (ela tem os seus)`, b.id]); // (D-1104)
        if (t.pino && !PN.some(q => q[0] === t.lv && Math.hypot(q[1] - t.pino[0], q[2] - t.pino[1], q[3] - t.pino[2]) < 0.01)) out.push([3, `${what} pendurado de coisa nenhuma: sem cavilha em ${t.pino}`, b.id]);
        const sx = t.s[0], sz = t.s[2], c0 = Math.abs(Math.cos(t.ry)), s0 = Math.abs(Math.sin(t.ry));
        const hw = (m.w / 2 * sx) * c0 + (m.d / 2 * sz) * s0, hd = (m.w / 2 * sx) * s0 + (m.d / 2 * sz) * c0; const R = [t.x - hw, t.z - hd, t.x + hw, t.z + hd];
        // (a household's lamp behind who comes in, on the wall that gives way to the eye at the door, while the house has an empty hollow to keep it in: L-2699g)
        if (t.on === 'parede' && p.quadro && b.type !== 'taverna' && /^parede-luz\//.test(t.key)) { const n = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side || 'S']; if (Math.sin(t.ry) * n[0] + Math.cos(t.ry) * n[1] < -0.5 && S.some(s => s.k === 'prateleira' && s.it.kind === 'nicho' && s.lv === t.lv && !pl.list.some(q => q.it === s.it.id))) out.push([4, `${what} atrás de quem entra, com um nicho vazio na casa`, b.id]); }
        // (and none burns a hand under the boards of a floor — L-2699h)
        if (t.lit && p.quadro && b.type !== 'taverna' && /luz/.test(t.key) && t.on === 'parede') { const l = p.levels.find(q => q.lv === t.lv), f = (pl.fontes || []).find(q => q.id === 'd:' + t.key), teto = l && f ? G.Dentro3D.KIT.ceilAt(p, l, f.x, f.z) : Infinity; if (teto - f.y < 0.24) out.push([4, `${what} com a chama a ${Math.round((teto - f.y) * 100)} cm do sobrado`, b.id]); }
        // nothing floating, nothing in the way, nothing in a piece
        if (t.on === 'tampo' || t.on === 'prateleira') {
          const it = p.items.find(q => q.id === t.it); if (!it) { out.push([3, `${what} sobre uma peça que a planta não tem`, b.id]); continue; }
          if (!(t.x > it.r[0] - 0.06 && t.x < it.r[2] + 0.06 && t.z > it.r[1] - 0.06 && t.z < it.r[3] + 0.06) && !naNobre(b, p, it, t)) out.push([3, `${what} fora do tampo da sua peça (${it.kind})`, b.id]);
          if (!S.some(s => s.it === it && Math.abs(s.y - t.y) < 0.02)) out.push([3, `${what} flutuando: a ${t.y} m, sem tampo nem prateleira de ${it.kind} a essa altura`, b.id]);
        } else if (t.on === 'ladeira') { // (on a board that falls to the front: over it, between its lip and its back — T-2249)
          const it = p.items.find(q => q.id === t.it), s = it && (S.ladeiras || []).find(q => q.it === it && t.key.startsWith(`${it.id}/ladeira${q.i}/`)); if (!s) out.push([3, `${what} numa ladeira que a peça não tem`, b.id]); else if (t.y < s.y - s.cai * s.d / 2 - 0.02 || t.y > s.y + s.cai * s.d / 2 + 0.02 || !(t.x > it.r[0] - 0.06 && t.x < it.r[2] + 0.06 && t.z > it.r[1] - 0.06 && t.z < it.r[3] + 0.06)) out.push([3, `${what} fora da sua ladeira`, b.id]);
        } else if (t.on === 'armeiro') { // (an arm on its rack, inside its rectangle: its foot on the floor or in the rack's own trough, a shield on its ledge; what is short hangs from a peg — D-1105b)
          const it = p.items.find(q => q.id === t.it), pe = it && l.y + (it.y || 0) + FLOOR_UP; if (!it || it.kind !== 'armeiro' || !(t.x > it.r[0] - 0.02 && t.x < it.r[2] + 0.02 && t.z > it.r[1] - 0.02 && t.z < it.r[3] + 0.02)) out.push([3, `${what} fora do armeiro`, b.id]); else if (t.k === 'cavilha') { if (t.y < pe + 1 || t.y > pe + it.h) out.push([3, `${what} fora da armação`, b.id]); }
          else if (!t.pino && Math.abs(t.y - pe) > 0.02 && !PN.some(q => q[0] === t.lv && (q[4] === 'lanca' || q[4] === 'escudo') && Math.hypot(q[1] - t.x, q[3] - t.z) < 0.02 && Math.abs(q[2] - t.y - (q[4] === 'escudo' ? m.h / 2 : 0)) < 0.02)) out.push([3, `${what} flutuando no armeiro`, b.id]);
          else if (!t.pino && !/^it:(lanca|escudo)/.test(t.k)) out.push([3, `${what} encostada a coisa nenhuma: o que é curto pende de uma cavilha`, b.id]);
        } else if (t.on === 'pilha') { // (a pile on another: right over it, resting on its top — D-1109)
          const q = pl.list.find(o => o.key === t.sobre), n = q && MD(q.k); if (!q || !n || q.lv !== t.lv || Math.hypot(q.x - t.x, q.z - t.z) > 0.08 || Math.abs(t.y - q.y - n.h * q.s[1]) > n.h * 0.22 + 0.01) out.push([3, `${what} sobre nada: ${q ? 'fora da pilha de baixo' : 'a de baixo não existe'}`, b.id]);
        } else if (t.on === 'festao') { // (a garland: over the heads, under the ceiling, in a room, through no piece but the column it is tied to)
          const m2 = p.rooms.find(r => (r.lv || 0) === t.lv && t.x > r.r[0] - 0.05 && t.x < r.r[2] + 0.05 && t.z > r.r[1] - 0.05 && t.z < r.r[3] + 0.05), alto = (p.shell && Number.isFinite(p.shell.eave) && !(p.abertos || []).length ? p.shell.eave : 1e9) - l.y; if (!m2) out.push([3, `${what} fora de toda sala`, b.id]); if (t.y - l.y < 1.95 || t.y - l.y > alto - 0.1) out.push([3, `${what} fora da altura (${(t.y - l.y).toFixed(2)} m do chão)`, b.id]);
          for (const it of p.items) if (it.lv === t.lv && it.kind !== 'coluna' && t.x > it.r[0] && t.x < it.r[2] && t.z > it.r[1] && t.z < it.r[3] && t.y - 0.12 < l.y + (it.y || 0) + it.h) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
        } else if (t.on === 'mastro') { // (a people's banner: by its own mast, its rod at the cross-bar, that mast without a cloth of its own — L-2349m)
          const q = pl.list.find(o => o.k === 'mastro' && o.lv === t.lv && Math.hypot(o.x - t.x, o.z - t.z) < 0.06); if (!q || !q.semPano || q.de !== t.de) out.push([3, `${what} sem o seu mastro, ou por cima de outro pano`, b.id]); else if (Math.abs(t.y + 1.3 - q.y - 2.135) > 0.03) out.push([3, `${what} fora da travessa do mastro (${(t.y + 1.3 - q.y).toFixed(2)} m)`, b.id]);
        } else if (t.on === 'cama') { // (what lies on a cot: over it, on its top)
          const it = p.items.find(q => q.id === t.it); if (!it || !(t.x > it.r[0] - 0.06 && t.x < it.r[2] + 0.06 && t.z > it.r[1] - 0.06 && t.z < it.r[3] + 0.06)) out.push([3, `${what} fora da cama`, b.id]); else if (t.y < l.y + (it.y || 0) + 0.15 || t.y > l.y + (it.y || 0) + it.h + 0.12) out.push([3, `${what} longe do leito (${(t.y - l.y).toFixed(2)} m)`, b.id]);
        } else if (t.coberta) { // (over who sleeps, where the share-out of the places laid them — D-1556)
          const q = In.places(b).by.get(t.v); if (!q || q.lv !== t.lv || Math.hypot(t.x - q.x, t.z - q.z) > 0.03 || Math.abs(t.y - l.y - (q.y || 0)) > 0.03) out.push([3, `${what} longe de quem dorme`, b.id]);
        } else if (t.on === 'chao' && t.rolo) { // (the mats of the night, rolled: in the corner the plan keeps for them, whose floor is its own to prove — D-1553)
          const c = In.CASA.rolos(p).find(q => q.room === t.sala && q.lv === t.lv); if (Math.abs(t.y - (l.y + FLOOR_UP)) > 0.02) out.push([3, `${what} flutuando: a ${(t.y - l.y).toFixed(3)} m do chão`, b.id]);
          if (!c || t.x < c.r[0] - 0.02 || t.x > c.r[2] + 0.02 || t.z < c.r[1] - 0.02 || t.z > c.r[3] + 0.02) out.push([3, `${what} fora do canto dos rolos`, b.id]);
        } else if (t.on === 'chao') {
          if (Math.abs(t.y - (l.y + FLOOR_UP)) > 0.02) out.push([3, `${what} flutuando: a ${(t.y - l.y).toFixed(3)} m do chão`, b.id]);
          const C = In.CELL; const cell = In.cell(b, t.lv, t.x, t.z), roda = t.roda ? p.items.find(q => q.id === t.roda) : null; if (cell !== C.FLOOR && cell !== C.DOOR && !(roda && cell === C.SOLID)) out.push([3, `${what} sobre o que não é chão (${cell})`, b.id]);
          if (t.roda) { // (a bowl laid by the fire: against its stones — a round one's by its circle —, where one sits; in no other piece, over no stair: D-1552)
            const redondo = roda && /^(lareira-redonda|fogo-chao)$/.test(roda.kind), dx = roda ? t.x - roda.x : 9, dz = roda ? t.z - roda.z : 9; if (!roda || !roda.fire || Math.hypot(dx, dz) > Math.hypot(roda.w, roda.d) / 2 + 0.2) out.push([3, `${what} longe do fogo dela`, b.id]);
            else if (redondo ? Math.hypot(dx, dz) < roda.w / 2 + m.w / 2 * sx - 0.005 : ovR(R, roda.r, -0.015)) out.push([3, `${what} dentro do fogo`, b.id]);
            for (const it of p.items) if (it !== roda && it.lv === t.lv && !it.noite && !it.mole && (it.parts || [it.r]).some(q => ovR(R, q, -0.015))) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; } if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.02))) out.push([3, `${what} sobre uma escada`, b.id]);
          } else if (t.solto) { if (cell !== C.FLOOR) out.push([3, `${what} caído onde não é chão aberto`, b.id]); } // (what fell lies where it fell: in the way too, until it is cleaned)
          else if (t.k !== 'tapete') {
            for (const it of p.items) if (it.lv === t.lv && (it.parts || [it.r]).some(q => ovR(R, q, -0.015))) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
            if (keep(p, t.lv).some(q => ovR(R, q, -0.03))) out.push([3, `${what} no caminho (o corredor, uma porta, uma escada, onde se usa uma peça)`, b.id]);
          } else if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.02))) out.push([3, `${what} sobre uma escada`, b.id]);
        } else if (t.prego) { // (from a peg of the rail below: over the floor, under the sign, in no piece and over no stair)
          const it = p.items.find(q => q.id === t.it); if (!it || it.kind !== 'parede-oficio' || it.lv !== t.lv || t.x < it.r[0] - 0.2 || t.x > it.r[2] + 0.2 || t.z < it.r[1] - 0.2 || t.z > it.r[3] + 0.2) out.push([3, `${what} fora da régua`, b.id]);
          else if (t.y < l.y + 0.01 || t.y + m.h > l.y + (it.y || 0) + it.h * 0.7) out.push([3, `${what} abaixo do chão ou por cima do sinal (${(t.y - l.y).toFixed(2)} a ${(t.y + m.h - l.y).toFixed(2)} m)`, b.id]);
          if (faceDist(p, t.lv, t.x, t.z) < -0.01) out.push([3, `${what} dentro da parede`, b.id]); if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.06))) out.push([3, `${what} sobre uma escada`, b.id]);
          for (const q of p.items) if (q !== it && q.lv === t.lv && q.solid && ovR(R, q.r, -0.06) && t.y < l.y + (q.y || 0) + q.h - 0.02 && t.y + m.h > l.y + (q.y || 0) + 0.02) { out.push([3, `${what} dentro de ${q.kind}`, b.id]); break; }
        } else if (t.sinal) { // (the sign of a trade: from the pegs of its own rack — on the wall, or under the loft's beam —, at their height, in no other piece and over no stair: D-1550)
          const it = p.items.find(q => q.id === t.it), topo = t.y + m.h * sz; if (!it || it.kind !== 'parede-oficio' || it.lv !== t.lv || t.x < it.r[0] - 0.25 || t.x > it.r[2] + 0.25 || t.z < it.r[1] - 0.25 || t.z > it.r[3] + 0.25) out.push([3, `${what} fora da régua`, b.id]);
          else if (Math.abs(topo - (l.y + (it.y || 0) + it.h * 0.94)) > 0.15) out.push([3, `${what} longe dos ganchos (${(topo - l.y).toFixed(2)} m)`, b.id]);
          if (faceDist(p, t.lv, t.x, t.z) < -0.01) out.push([3, `${what} dentro da parede`, b.id]); if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.06))) out.push([3, `${what} sobre uma escada`, b.id]);
          for (const q of p.items) if (q !== it && q.lv === t.lv && q.solid && ovR(R, q.r, -0.05) && t.y < l.y + (q.y || 0) + q.h - 0.02 && topo > l.y + (q.y || 0) + 0.02) { out.push([3, `${what} dentro de ${q.kind}`, b.id]); break; }
        } else if (t.on === 'parede') {
          const d = faceDist(p, t.lv, t.x, t.z); if (d > m.d / 2 * sz + 0.1) out.push([3, `${what} longe da parede (${d.toFixed(2)} m)`, b.id]);
          if (d < -0.01) out.push([3, `${what} dentro da parede`, b.id]);
          // (and clear of the stairs along the wall and of a piece that stands as high as it, before it)
          if (p.stairs.some(st => (st.lv0 === t.lv || st.lv1 === t.lv) && ovR(R, st.r, -0.02))) out.push([3, `${what} sobre uma escada`, b.id]);
          for (const it of p.items) if (it.lv === t.lv && !it.fire && ovR(R, it.r, -0.02) && t.y < l.y + (it.y || 0) + it.h - 0.02) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
        } else if (t.on === 'fora') {
          // (the board at the door: against the front wall, by its outer face; outside the walls; at the eyes of one in the street)
          const sh = p.shell, d = sh && sh.kind === 'round' ? Math.hypot(t.x - sh.cx, t.z - sh.cz) - sh.r : faceDist(p, t.lv, t.x, t.z); /* (a round house: from its ring, the one that is drawn) */ if (d > m.d / 2 * sz + 0.1 || d < -0.01) out.push([3, `${what} solto da parede da frente (${d.toFixed(2)} m)`, b.id]);
          const C = In.CELL; const cell = In.cell(b, t.lv, t.x, t.z); if (cell === C.FLOOR || cell === C.SOLID || cell === C.LOW) out.push([3, `${what} dentro da casa, não na porta`, b.id]);
          const rua = Math.max(l.y, 0); /* (from the threshold: a house of the north has its floor under the street) */ if (t.y - rua < 0.6 || t.y + m.h * t.s[1] - rua > 2.4) out.push([3, `${what} fora da altura dos olhos (${(t.y - rua).toFixed(2)} m)`, b.id]);
        } else if (t.on === 'teto' || t.on === 'canto') {
          let ceil = p.shell && Number.isFinite(p.shell.eave) ? p.shell.eave : Infinity; for (const q of p.levels) if (q.y > l.y + 0.5 && (q.areas || [q.area]).some(r => r && t.x > r[0] && t.x < r[2] && t.z > r[1] && t.z < r[3])) ceil = Math.min(ceil, q.y);
          const top = t.y + m.h * t.s[1]; if (Math.abs(top - ceil) > 0.12) out.push([3, `${what} pendurado a ${top.toFixed(2)} m sem teto ali (${ceil === Infinity ? 'nenhum' : ceil.toFixed(2)})`, b.id]);
          if (t.on === 'teto' && t.y - l.y < 1.9) out.push([3, `${what} pendurado na altura das cabeças (${(t.y - l.y).toFixed(2)} m)`, b.id]);
          if (t.on === 'teto') for (const it of p.items) if (it.lv === t.lv && ovR(R, it.r, -0.02) && t.y < l.y + (it.y || 0) + it.h + 0.05 && !it.fire) { out.push([3, `${what} dentro de ${it.kind}`, b.id]); break; }
        }
      }
      // nothing over another: on the walls (a peg and what hangs from it, a lamp's shelf and its lamp, go together) and on the floor
      const pair = t => t.key.replace(/(^|\/)(cavilha|pende)\//, '$1p/').replace(/^(parede-luz\/\d+).*$/, '$1'); // (a peg and what hangs from it, with the tag of the call that hung them: F7)
      const wall = pl.list.filter(t => t.on === 'parede'), floor = pl.list.filter(t => t.on === 'chao' && t.k !== 'tapete' && !t.solto);
      for (let i = 0; i < wall.length; i++) for (let j = i + 1; j < wall.length; j++) { const a = wall[i], c = wall[j]; if (pair(a) === pair(c)) continue; const ma = MD(a.k), mc = MD(c.k); if (!ma || !mc) continue;
        const dx = Math.hypot(a.x - c.x, a.z - c.z), ya = [a.y, a.y + ma.h * a.s[1]], yc = [c.y, c.y + mc.h * c.s[1]];
        if (dx < (ma.w * a.s[0] + mc.w * c.s[0]) / 2 - 0.02 && Math.min(ya[1], yc[1]) - Math.max(ya[0], yc[0]) > 0.02) out.push([4, `${tag}: ${a.k} e ${c.k} um sobre o outro na parede (${a.key}, ${c.key})`, b.id]); }
      for (let i = 0; i < floor.length; i++) for (let j = i + 1; j < floor.length; j++) { const a = floor[i], c = floor[j]; if (a.lv === c.lv && a.r && c.r && ovR(a.r, c.r, -0.02)) out.push([3, `${tag}: ${a.k} e ${c.k} um dentro do outro no chão`, b.id]); }
      // the lights given to the light of the inside (G.Luz3D) are the lamps lit among the things
      const lit = pl.list.filter(t => t.lit).length; if (pl.fontes.length !== lit) out.push([3, `${tag}: ${pl.fontes.length} luzes da decoração para ${lit} lamparina(s) acesa(s)`, b.id]);
    }
    return out;
  };
  QA.more.push(function (add) {
    const S = G.S; if (!S || !G.Dentro3D) return; const list = [];
    // (the insides the 3D has open; without it, the taverns and a few houses whose plans are made — the checker makes no plan)
    if (G.Build3D && G.Build3D.opened && G.Realm && G.Realm.on) for (const o of G.Build3D.opened()) { const b = S.buildings.get(o.id); if (b) list.push(b); }
    if (!list.length && G.Space && G.Space.planMade) { let h = 0; for (const b of S.buildings.values()) { if (list.length >= 14) break; if (!b.built || !G.Space.planMade(b)) continue; if (b.type === 'taverna') list.push(b); else if (h < 6 && G.BDEF[b.type] && G.BDEF[b.type].housing) { list.push(b); h++; } } }
    for (const [sev, msg, id] of QA.dentro(list)) add('dentro', sev, msg, id);
    // (a rule of a use that says a field no rule declared — refused by the within, counted: G.Atmos.withinErr, F7 D-1010)
    const E = G.Atmos && G.Atmos.withinErr; if (E) for (const k of Object.keys(E).sort()) add('dentro', 3, `a regra do uso ${k.split('.')[0]} diz o campo «${k.split('.').slice(1).join('.')}», que nenhuma regra declarou (${E[k]} vez(es); campos: …, G.Atmos.withinRule)`, 0);
  });
})();
