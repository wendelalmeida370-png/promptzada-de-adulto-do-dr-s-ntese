// postos-lista: o que cada prédio tem de ter — os postos de ofício, de condição e de função do levantamento B
// (planos/levantamentos/interiores3-B-oficios.md), por tipo e por degrau, com a peça, o material e o patch de cada um (D-1002).
// São só dados: o qa/postos.js os compara com o In.postos de cada prédio e escreve o qa/postos-matriz.md, a lista de trabalho das
// ondas. Uma onda que faz um posto não mexe aqui: a planta passa a tê-lo e a matriz o conta sozinha. Só se acrescenta o que um
// documento novo pede; tirar ou diminuir uma linha é afrouxar (o dono decide).
//
// UMA LINHA:  '[n>=6] {romano grego} papel|papel/faz|faz ×10/16/24 · quem · a peça · materiais · #40'
//   [n>=6]      só nos degraus de 6 casas ou mais (n: o lado do lote em casas de 4 m); {…} só nesses povos; {!…} em todos menos esses
//   papel/faz   o que o In.postos tem de dizer (qualquer dos papéis com qualquer dos afazeres); '*' qualquer; '@sala' só nessa sala
//   ×a/b/c      quantos, pelo degrau (o 1.º, o 2.º, o 3.º da lista de degraus da entrada; o último vale para os de cima); sem isso, 1
//   quem        o ofício (a chave do OFICIOS), 'c:' uma condição, 'f:' uma função ou um cargo — vírgulas entre eles
//   materiais   as chaves do MATERIAIS que o posto gasta ou de que a peça é feita, separadas por espaço ('-': nada além da planta)
//   #40         o patch, se não é o da entrada ('#-': nenhum patch tem este ofício)
(function () {
  // ------------------------------ os 85 ofícios (oficios.md §6), as 13 condições, as funções e os cargos ------------------------------
  const OFICIOS = {
    pescador: 'pescador', mergulhador: 'mergulhador', navegador: 'navegador', marinheiro: 'marinheiro', naval: 'construtor naval', estivador: 'estivador', remador: 'remador de galé', pirata: 'pirata', agricultor: 'agricultor', vinhateiro: 'vinhateiro e lagareiro',
    apicultor: 'apicultor', pastor: 'pastor', cavalos: 'criador de cavalos', cozinheiro: 'cozinheiro', padeiro: 'padeiro', acougueiro: 'açougueiro', mateiro: 'mateiro', cacador: 'caçador', falcoeiro: 'falcoeiro', ervanario: 'ervanário',
    lenhador: 'lenhador', guia: 'guia de montanha', alturas: 'coletor das alturas', mineiro: 'mineiro', garimpeiro: 'garimpeiro', cavernas: 'explorador de cavernas', explorador: 'explorador', correio: 'correio', arqueologo: 'arqueólogo', tesouros: 'caçador de tesouros',
    saqueador: 'saqueador de túmulos', ferreiro: 'ferreiro', armeiro: 'armeiro', ourives: 'ourives', oleiro: 'oleiro', tecelao: 'tecelão', alfaiate: 'alfaiate', coureiro: 'coureiro', carpinteiro: 'carpinteiro', cordoeiro: 'cordoeiro',
    vidreiro: 'vidreiro', construtor: 'construtor', soldado: 'soldado', cavaleiro: 'cavaleiro', mercenario: 'mercenário', comandante: 'comandante', gladiador: 'gladiador', guarda: 'guarda', recompensas: 'caçador de recompensas', capataz: 'capataz',
    ladrao: 'ladrão', salteador: 'salteador', contrabandista: 'contrabandista', falsificador: 'falsificador', espiao: 'espião', assassino: 'assassino', taverneiro: 'taverneiro', mercador: 'mercador', caravaneiro: 'caravaneiro', banqueiro: 'banqueiro',
    sacerdote: 'sacerdote', oraculo: 'oráculo', monge: 'monge', escriba: 'escriba', curandeiro: 'curandeiro', filosofo: 'filósofo', astronomo: 'astrônomo', engenheiro: 'engenheiro', medico: 'médico', naturalista: 'naturalista',
    alquimista: 'alquimista', bardo: 'bardo', musico: 'músico', ator: 'ator', pintor: 'pintor', escultor: 'escultor', auriga: 'auriga', atleta: 'atleta', governante: 'quem governa', conselheiro: 'conselheiro',
    juiz: 'juiz', carrasco: 'carrasco', embaixador: 'embaixador', agitador: 'agitador', fiscal: 'fiscal',
  };
  const CONDICOES = { galeote: 'galeote', mina: 'escravo da mina', 'gladiador-escravo': 'gladiador escravo', preso: 'cativo e preso', servo: 'servo', mendigo: 'mendigo', exilado: 'exilado', foragido: 'foragido', naufrago: 'náufrago', perdido: 'perdido', familia: 'órfão, criança, ancião', viuvo: 'viúvo', herdeiro: 'herdeiro' };
  // (quem não tem prédio: vive na estrada, na mata, no rio, na caverna — e por quê)
  const SEM_PREDIO = { lenhador: 'a mata; a lenha dele chega ao armazém', alturas: 'os penhascos', garimpeiro: 'o rio', cavernas: 'as cavernas', salteador: 'a estrada', exilado: 'fora da cidade', perdido: 'a mina, a mata, a montanha', naufrago: 'a praia (a doca é de quem o recolhe)' };

  // ------------------------------ os materiais e as fontes de hoje ------------------------------
  // bens: as chaves do armazém que o dão (uma basta) · sempre: do catálogo das coisas, tirado da madeira e do chão · sem: não há
  // fonte no mundo hoje, e por quê — o posto que o pede espera a fonte, nunca a inventa (D-440); com «bens» ao lado, os nomes que o bem
  // terá: no dia em que um deles existir na economia (G.Eco.GOODS), a prova o dá por achado e a matriz tira o negrito sozinha
  // povo: o que o material é em cada povo, com o que ele ainda pede (outra chave daqui): escreve-se com tinta no papiro e no amate; na
  // cera, no barro e na madeira risca-se, e nada falta
  const MATERIAIS = {
    madeira: { bens: ['wood'] }, lenha: { bens: ['wood'] }, pedra: { bens: ['stone'] }, agua: { nome: 'água', bens: ['water'] }, comida: { bens: ['food'] }, cereal: { bens: ['food'], nota: 'as partes de cereal da comida (G.Origem)' }, carne: { bens: ['food'], nota: 'a parte de carne' }, peixe: { bens: ['food'], nota: 'a parte de peixe' }, leite: { bens: ['food', 'queijo'], nota: 'a parte de leite' },
    la: { nome: 'lã', bens: ['la'] }, tecido: { bens: ['tecido'] }, couro: { bens: ['couro'] }, pele: { bens: ['peles', 'pele_rara', 'couro_exotico'] }, metal: { nome: 'metal (bronze ou ferro)', bens: ['minerio', 'cobre', 'ferramentas', 'armas'] }, ferramentas: { bens: ['ferramentas'] }, armas: { bens: ['armas'] },
    ouro: { bens: ['ouro'] }, joias: { bens: ['joias'] }, moedas: { bens: ['moedas'] }, argila: { bens: ['argila'] }, ceramica: { nome: 'cerâmica', bens: ['ceramica'] }, tijolo: { bens: ['tijolo', 'adobe'] },
    cera: { bens: ['cera'] }, mel: { bens: ['mel'] }, sal: { bens: ['sal'] }, seda: { bens: ['seda'] }, perola: { nome: 'pérola', bens: ['perolas'] }, incenso: { bens: ['incenso'] }, vinho: { bens: ['vinho'] }, bebida: { bens: ['cerveja', 'vinho', 'mel'] }, plumas: { bens: ['plumas'] }, marfim: { bens: ['marfim'] }, cacau: { nome: 'cacau, café, especiaria', bens: ['cacau', 'cafe', 'especiarias'] }, seco: { nome: 'carne-seca, bacalhau', bens: ['carne_seca', 'bacalhau', 'atum'] },
    luz: { nome: 'o que arde na luz de cada povo', bens: ['azeite', 'oleo', 'cera', 'wood'] }, vela: { nome: 'pano de vela', bens: ['tecido'] },
    corda: { sempre: 1 }, vime: { sempre: 1 }, palha: { sempre: 1 }, osso: { sempre: 1, nota: 'onde o povo caça ou cria' }, escrita: { nome: 'material de escrever', sempre: 1, nota: 'o papiro só do povo com uma cidade à beira da água doce (G.Origem.junco), o amate da madeira, a tabuinha de cera e madeira, o barro cozido, a madeira riscada: D-867, D-868',
      povo: { egipcio: { nome: 'papiro', pede: ['tinta'] }, asteca: { nome: 'amate', pede: ['tinta'] }, romano: { nome: 'tabuinha de cera', pede: ['cera'] }, grego: { nome: 'barro', pede: ['ceramica'] }, classico: { nome: 'barro', pede: ['ceramica'] }, nordico: { nome: 'madeira riscada', pede: ['madeira'] } } },
    tinta: { nome: 'tinta e pigmento', bens: ['tinta', 'pigmento', 'ocre'], sem: 'nenhum bem de cor no mundo (nem o ocre, nem a galha, nem a fuligem)' }, tintura: { nome: 'tintura (púrpura, índigo, ruiva)', bens: ['tintura', 'purpura', 'indigo', 'ruiva'], sem: 'nenhuma planta nem caramujo de tingir' }, vidro: { bens: ['vidro'], sem: 'nem a areia de vidro, nem a cinza, nem o forno' }, gemas: { nome: 'pedras brutas', bens: ['gemas', 'pedras_brutas'], sem: 'a veia da caverna já dá a joia pronta (ORIGEM.md §6 F)' }, cal: { nome: 'cal e gesso', bens: ['cal', 'gesso'], sem: 'nenhum forno de cal' },
    pergaminho: { bens: ['pergaminho'], sem: 'nenhuma receita do couro o faz' }, linho: { nome: 'linho e algodão', bens: ['linho', 'algodao'], sem: 'nenhuma lavoura de fibra (a frente V a faz)' }, chumbo: { bens: ['chumbo'], sem: 'nenhuma jazida' }, feno: { bens: ['feno'], sem: 'a manjedoura gasta comida do armazém (ORIGEM.md §6 E)' }, sebo: { nome: 'sebo e gordura', bens: ['sebo', 'gordura'], sem: 'o abate não o separa (D-1014)' }, 'oleo-de-peixe': { nome: 'óleo de peixe', bens: ['oleo_peixe'], sem: 'a salga não o faz (D-1014)' }, chifre: { nome: 'chifre de boi', bens: ['chifre'], sem: 'o abate não o separa (D-1014)' },
    ervas: { nome: 'ervas de remédio', bens: ['ervas'], sem: 'nenhuma colheita de erva' }, tanino: { nome: 'casca de curtir', bens: ['tanino', 'casca'], sem: 'o couro já chega curtido' }, garum: { nome: 'garum', bens: ['garum'], sem: 'a salga só faz bacalhau e atum' }, resina: { nome: 'breu e resina', bens: ['resina', 'breu'], sem: 'nenhuma árvore dá breu para calafetar' }, prata: { bens: ['prata'], sem: 'nenhuma jazida' }, areia: { nome: 'areia (relógio, arena)', sempre: 1 }, alambique: { nome: 'destilado', bens: ['destilado'], sem: 'nem o vidro, nem a arte' },
  };

  // ------------------------------ as entradas ------------------------------
  const L = [];
  const row = (tipos, onda, patch, line, extra) => {
    const F = line.split(' · ').map(s => s.trim()); let head = F[0]; const r = { tipos, onda, patch: patch === null ? null : patch, line };
    let m = head.match(/^\[n>=(\d+)\]\s*/); if (m) { r.min = +m[1]; head = head.slice(m[0].length); }
    m = head.match(/^\{(!?)([^}]*)\}\s*/); if (m) { r.povos = m[2].split(' '); r.fora = !!m[1]; head = head.slice(m[0].length); }
    m = head.match(/^(\S+?)\/([^\s@]+)(?:@(\S+))?(?:\s+×([\d/]+))?$/); if (!m) throw new Error('postos-lista: não entendi «' + line + '»');
    r.papel = m[1].split('|'); r.faz = m[2].split('|'); r.fn = m[3] ? m[3].split('|') : null; r.n = (m[4] || '1').split('/').map(Number);
    r.quem = F[1].split(',').map(s => s.trim()); r.peca = F[2]; r.precisa = !F[3] || F[3] === '-' ? [] : F[3].split(/\s+/);
    if (F[4]) { m = F[4].match(/^#(-|\w+)$/); if (!m) throw new Error('postos-lista: o patch de «' + line + '»'); r.patch = m[1] === '-' ? null : +m[1]; }
    L.push(Object.assign(r, extra || {}));
  };
  // E(tipos, onda, patch, linhas): um tipo (ou vários, em ordem de degrau: o × conta por essa ordem)
  const E = (tipos, onda, patch, lines, extra) => lines.trim().split('\n').forEach(l => { l = l.trim(); if (l && !l.startsWith('//')) row(tipos.split(' '), onda, patch, l, extra); });

  // ================ a taverna: feita — e o que os planos ainda lhe pedem (as linhas do futuro com o patch) ================
  E('taverna', '—', 27, `
    taverneiro/servir · taverneiro · o balcão e a prateleira · bebida madeira
    fregues/comprar · c:familia · o lado de cá do balcão · -
    cozinheiro/cozinhar · cozinheiro · o fogo de cada povo · lenha comida
    cervejeiro/mexer · taverneiro · a cuba · cereal agua lenha
    musico/tocar · musico, bardo · o estrado do músico · madeira couro
    fregues/beber ×8/16/30 · marinheiro, estivador, ladrao, espiao · os bancos às mesas · madeira bebida
    taverneiro/dormir · taverneiro · a cama do dono · madeira palha
    [n>=3] hospede/dormir ×1/2/4 · f:hóspede, explorador · as camas de cima · madeira palha
    [n>=3] taverneiro/guardar ×1/2/2 · taverneiro · a adega · madeira
    [n>=3] cozinheiro/guardar · cozinheiro · a despensa · vime comida`, { estrita: 1 }); // (feita: faltar uma destas é um achado, nunca uma linha a menos)
  E('taverna', '—', 27, `
    taverneiro/cobrar · taverneiro · a tábua do fiado e a caixa da noite · madeira moedas
    guarda/vigiar · guarda · o posto do leão de chácara, à porta · - · #27
    [n>=3] taverneiro/hospedar · taverneiro · o balcão com o livro dos hóspedes e o cofre dos valores · madeira escrita
    recrutador/recrutar · mercenario, mateiro, pirata · a mesa de quem recruta · madeira escrita · #33
    carrasco/beber · carrasco · a mesa à parte · madeira · #34
    pescador/registrar · pescador · a tábua dos recordes na parede · madeira escrita · #26
    fregues/conversar@fundos · espiao, pirata, ladrao · a sala dos fundos, com a mesa dela · madeira
    fregues/riscar · bardo, f:quem deixa o nome · a parede dos rabiscos · -
    [n>=3] servente/dormir · f:servente · o quarto de quem serve · madeira palha`, { achado: 'L-2245' }); // (o que falta à taverna feita: um achado aberto até existir — e no dia em que existe em todo povo, a linha passa às estritas: a p3 o cobra)

  // ================ onda A: o palácio vivido e a casa rica ================
  const PODER = 'palacio grande_palacio palacio_colossal';
  E(PODER, 'A', 40, `
    governante/trono · governante · o trono, sobre o estrado · madeira
    arauto/arauto · f:arauto · de pé ao lado do trono · -
    suplicante/audiencia|fila ×6/10/20 · f:quem pede audiência · o chão da audiência, diante do trono · -
    cortesao/corte ×10/16/16 · conselheiro · os bancos da corte · madeira
    guarda/vigiar ×2/4/6 · guarda · de pé às portas de Estado · armas
    governante/cabeceira · governante · a cadeira alta da cabeceira · madeira couro
    conselheiro/conselho ×9/15/23 · conselheiro, f:general, f:tesoureiro · a mesa grande do conselho · madeira
    escriba|secretario/escrever@conselho · escriba · a mesa do taquígrafo · madeira escrita
    governante/selar · governante · o gabinete, a escrivaninha com o selo e o livro do reino · madeira cera escrita
    comandante/consultar · comandante · a mesa do mapa · madeira escrita · #33
    conviva|honra/comer|reclinar@banquete|trono ×12/24/40 · conselheiro, embaixador · as mesas do banquete (o romano e o grego deitados) · madeira comida
    familia/comer|reclinar@jantar|familia ×4/6/8 · governante, c:herdeiro, c:familia · a mesa da família de quem governa · madeira comida
    musico/tocar · musico, bardo · o lugar dos músicos no banquete · madeira couro · #39
    servente|criado|camareiro|provador/servir|provar ×1/2/3 · c:servo, f:servente · a copa e o provador · ceramica · #28
    cozinheiro/cozinhar@cozinha ×1/2/3 · cozinheiro, assassino · a cozinha do mestre-cuca · lenha comida · #28
    tesoureiro|mordomo/guardar ×1/2/2 · f:tesoureiro · os cofres do tesouro · madeira metal moedas
    guarda/vigiar@tesouro|antecamara · guarda · o posto diante do tesouro · armas
    guarda/armar@guarda ×1/2/2 · guarda · o armeiro da guarda · madeira armas
    guarda/dormir ×2/4/6 · guarda · os catres da guarda · madeira palha
    servente|pessoal/dormir ×6/10/16 · c:servo, escriba · o alojamento do pessoal · madeira palha
    hospede/dormir ×1/2/4 · embaixador, c:preso · a ala dos hóspedes (o embaixador, o refém) · madeira tecido
    familia/dormir ×6/8/10 · governante, c:herdeiro, c:viuvo · os aposentos de quem governa · madeira tecido
    familia/cuidar · c:familia · o berço e a ama · madeira
    escriba|arquivista/arquivar ×1/2/2 · escriba, espiao · a arca das cartas e o arquivo · madeira escrita
    escriba/escrever@escritorio|estudo|gabinete|arquivo ×2/4/4 · escriba · as mesas dos escribas · madeira escrita
    sacerdote/oficiar · sacerdote · o oratório da casa · luz incenso · #38
    medico/curar · medico, curandeiro · a mesa do médico da corte · madeira ervas · #38
    astronomo/observar · astronomo · o terraço do astrólogo · escrita · #38
    juiz/julgar · juiz · a cadeira do juízo, na audiência · madeira · #34
    acusado/ouvir|esperar · c:preso, c:foragido · o lugar do acusado, diante do juízo · madeira · #34
    testemunha/depor · f:testemunha · o lugar da testemunha · madeira · #34
    escriba|secretario/escrever@audiencia|trono · escriba · a mesa do escrivão, ao lado do juízo · madeira escrita · #34
    preso/esperar · c:preso · a cela de espera · metal · #34
    governante/falar · governante, f:arauto · a varanda sobre a multidão · -
    mensageiro/entregar · correio, f:mensageiro · a mesa do mestre do correio · madeira escrita · #37
    embaixador|suplicante/esperar@antecamara|audiencia|patio|vestibulo ×2/6/8 · embaixador · os bancos da antecâmara · madeira
    escultor/expor · escultor, arqueologo · o pedestal e a coleção · pedra · #39`);
  E('paco', 'A', 40, `
    governante/trono · governante, f:governador · o assento do chefe · madeira
    cozinheiro/cozinhar · cozinheiro · o fogo no meio do salão · lenha comida
    cortesao/corte ×8 · conselheiro, soldado · os bancos em roda · madeira
    musico/tocar · bardo · o lugar do escaldo · madeira couro · #39
    conviva/comer ×6 · conselheiro · a mesa da festa · madeira comida
    suplicante/audiencia · f:quem pede audiência · diante do chefe · -
    familia/dormir@aposento|quarto ×2 · governante, c:herdeiro · as camas num cômodo à parte · madeira pele
    guarda/velar|vigiar · guarda · o banco de guarda, à porta · madeira armas
    tesoureiro/guardar · fiscal · o depósito do tributo · madeira vime`);
  // (a casa rica: o degrau da família, 2 casas e mais; o que não vale para a casa de 4 m)
  E('house', 'A', 23, `
    [n>=2] conviva|morador/comer|reclinar@triclinio|jantar|banquete|lar|salao ×4 · governante · a sala do banquete de casa · madeira comida
    [n>=2] visita/esperar · f:visita · o vestíbulo · madeira
    [n>=2] sacerdote|morador/oficiar · c:familia · o altar da casa · luz pedra
    [n>=2] servente/dormir · c:servo · a cama do criado · madeira palha
    [n>=2] mercador/escrever · mercador · o escritório da casa mercante, com o cofre · madeira escrita moedas · #37
    [n>=2] colecionador/expor · tesouros, arqueologo, escultor · o lugar da coleção · pedra · #38`);

  // ================ onda B: as casas do povo ================
  E('barraco', 'B', 23, `
    morador/dormir · c:mendigo, c:familia · a palha do barraco · palha
    morador/cozinhar · c:mendigo · o fogo · lenha comida`);
  E('hut house sobrado insula quarteirao', 'B', 23, `
    morador/cozinhar · c:familia, padeiro · o fogo da casa · lenha comida
    morador/comer ×2 · c:familia · onde a família come junta · comida
    morador/dormir ×3/4/4/8/24 · c:familia, c:viuvo · as camas · madeira palha
    morador/cuidar · c:familia · o berço, onde há um bebê · madeira
    doente/deitar · curandeiro, medico · onde se cura um doente em casa · palha ervas · #38
    aprendiz/dormir · f:aprendiz · a esteira do aprendiz · palha · #32
    morador/oferecer · c:familia · o nicho dos mortos da casa · luz · #38`);
  E('sobrado insula quarteirao', 'B', 37, `
    mercador|artesao/vender · mercador, alfaiate, coureiro · a loja da rua · madeira
    morador/lavar · c:familia · a latrina e a água, embaixo · agua ceramica`);

  // ================ onda C: a lei, a guarda e as armas ================
  E('cadeia', 'C', 34, `
    preso/dormir ×6 · c:preso, ladrao, contrabandista · a palha das celas · palha metal
    preso/sentar · c:preso, pirata · a cela comum: o banco de pedra e as argolas · pedra metal
    preso/esperar · c:preso, c:foragido · a cela de espera de quem vai a juízo · madeira
    condenado/esperar · c:preso, carrasco · a cela dos condenados · pedra metal
    carcereiro/escrever · guarda · a mesa com o livro dos presos · madeira escrita
    carcereiro/chaves · guarda · o quadro das chaves · madeira metal
    carcereiro/velar|vigiar · guarda · o posto à vista das celas · madeira
    carcereiro/dormir · guarda · o catre do carcereiro · madeira palha
    visita/falar · f:visita, juiz · a grade da visita, com o banco · madeira metal
    guarda/escrever · guarda, f:chefe da guarda · o posto da guarda: o livro das ocorrências, o quadro da ronda · madeira escrita
    guarda/armar · guarda · o armeiro e o suporte das tochas · madeira armas
    guarda/provas · guarda, fiscal · a arca das provas · madeira metal
    recompensas/entregar · recompensas · o balcão e a tábua das recompensas · madeira escrita moedas · #-
    juiz/ouvir · juiz · a sala de ouvir · madeira
    cozinheiro|carcereiro/guardar · guarda · a despensa da ração · vime comida
    carrasco/acoitar · carrasco · o poste do açoite, no pátio · madeira couro`);
  E('quartel', 'C', 33, `
    soldado/treinar ×3 · soldado, gladiador · os postes do pátio · madeira palha
    soldado/armar ×2 · soldado, armeiro · o armeiro · madeira armas
    soldado/exercitar · soldado · as armas de madeira · madeira
    soldado/dormir ×6 · soldado, mercenario · o dormitório · madeira palha
    soldado/comer ×6 · soldado · o refeitório · madeira comida
    cozinheiro/cozinhar · cozinheiro · a cozinha do quartel · lenha comida · #28
    comandante/escrever · comandante, f:general · a mesa do soldo e o quadro do turno · madeira escrita moedas
    comandante/consultar · comandante · a mesa do mapa · madeira escrita
    comandante/dormir · comandante · o quarto do oficial · madeira palha
    mercenario/contratar · mercenario · onde se contrata por soldo · madeira moedas
    cavaleiro/selar · cavaleiro · a selaria e o poste dos cavalos · couro madeira
    guarda/vigiar · soldado · a sentinela da porta · armas
    preso/esperar · c:preso · a cela de espera (hoje ao relento, diante da porta) · madeira metal · #34`);
  E('torre', 'C', 33, `
    guarda/vigiar ×2 · guarda, soldado · a plataforma da torre · armas
    soldado/guardar · soldado · a arca das flechas · madeira armas
    guarda/acender · guarda, f:vigia do fogo · o braseiro do alarme · lenha metal`);
  E('cercado', 'C', 36, `
    preso/dormir ×8 · c:preso, c:mina, c:galeote · o telheiro e a palha dos cativos · palha madeira
    preso/beber · c:preso · a água dos cativos · agua madeira
    capataz/vigiar · capataz · o posto do feitor, ao portão · madeira
    preso/acorrentar · c:preso · os postes das correntes · metal madeira`);

  // ================ onda D: o porto e o fisco ================
  E('doca', 'D', 35, `
    pescador/remendar ×2 · pescador · o galpão das redes e os varais · corda madeira
    marinheiro/embarcar · marinheiro, remador · a prancha · madeira
    marinheiro/cordame · marinheiro · os rolos de corda e a vela dobrada · corda vela
    estivador/chamada ×6 · estivador · o chão da chamada da manhã · -
    capataz/escolher · capataz, estivador · o caixote do capataz da estiva · madeira
    estivador/guindaste ×2 · estivador, f:roda do guindaste · o guindaste de roda · madeira corda metal
    navegador/consultar · navegador · a tábua dos navios e das marés · madeira escrita · #26
    passageiro/comprar · explorador, pirata · o balcão das passagens · madeira moedas
    naval/construir ×2 · naval, carpinteiro · a carreira do estaleiro · madeira resina · #-
    fiscal/conferir · fiscal · a mesa da alfândega: a balança, a vara, o manifesto · madeira metal escrita
    guarda/vigiar · guarda, c:galeote · os guardas do cais, de noite · luz armas
    pescador/registrar · pescador · a tábua dos recordes do cais · madeira escrita · #26`);
  E('armazem', 'D', 35, `
    estivador/entregar ×2 · estivador · os estrados e as baias · madeira
    conferente/conferir · escriba, fiscal · a mesa com o livro da carga · madeira escrita
    entregador/entregar · mercador, caravaneiro · quem entrega, à mesa · -
    capataz/pagar · capataz · a sala do capataz: a mesa e a arca do pagamento · madeira moedas
    fiscal/lacrar · fiscal, contrabandista · a porta que se lacra · cera
    guarda/vigiar · guarda, ladrao · a guarda da noite · luz armas · #-`);
  E('perolaria', 'D', null, `
    mergulhador/guardar · mergulhador · as pedras de lastro, as cordas e as facas · corda pedra ferramentas
    mergulhador/abrir ×2 · mergulhador · a mesa das ostras · madeira ferramentas
    mergulhador/vender · mergulhador, ourives · a caixa das pérolas e o balcão · madeira perola`);
  E('salga', 'D', 28, `
    salgador/salgar ×2 · acougueiro · os tanques da salmoura · pedra sal peixe
    salgador/secar · acougueiro, pescador · os varais e as esteiras · madeira vime
    salgador/fermentar · acougueiro · as cubas do garum · ceramica garum
    salgador/defumar · acougueiro · o defumadouro · lenha madeira
    salgador/cortar · acougueiro · a mesa de limpar o peixe · madeira ferramentas
    entregador/entregar · pescador, cacador · a porta de entrega e a arca do sal · madeira sal`);

  // ================ onda E: o mercado, a feira, o clandestino, o armazém, o celeiro ================
  E('mercado feira', 'E', 37, `
    mercador|feirante/vender ×4/16 · mercador · as bancas · madeira
    fregues/comprar ×4/16 · c:familia, ladrao · o lado de cá das bancas · -
    fiscal/medir · fiscal · a mesa de pedra das medidas e os pesos da cidade · pedra metal · #34
    cambista/trocar · banqueiro · a mesa do cambista · madeira moedas · #-
    cozinheiro/vender · cozinheiro · o balcão de comida, com o fogareiro · lenha ceramica comida · #28
    mercador/guardar · mercador · o depósito dos mercadores · madeira
    mercador/contar · mercador, f:relógio de sol · a tábua de contas, o relógio de sol · madeira pedra`);
  E('feira', 'E', 37, `
    caravaneiro/descarregar · caravaneiro · o pátio das carroças · -
    sacerdote|fiscal/julgar · fiscal, juiz · a tenda de quem julga a feira · madeira tecido · #34`);
  E('mercado_negro', 'E', 34, `
    contrabandista/vender · contrabandista, saqueador · a frente que disfarça · madeira
    contrabandista/guardar · contrabandista, pirata · o depósito do fundo falso · madeira
    contrabandista/vigiar · contrabandista, c:foragido · o olheiro da porta e a porta dos fundos · -
    falsificador/fundir · falsificador · a oficina escondida · lenha metal chumbo · #-`);
  E('storehouse', 'E', 37, `
    escriba|conferente/escrever|conferir · escriba, fiscal · o lugar de pesar e anotar · madeira escrita
    entregador/entregar · lenhador, construtor · a porta das carroças · -
    guarda/vigiar · guarda, ladrao · a guarda do armazém (L-16) · luz armas · #-
    fiscal/lacrar · fiscal · a porta que se lacra · cera · #34`);
  E('celeiro', 'E', 28, `
    agricultor/entregar · agricultor · a boca das tulhas · madeira cereal
    fiscal/medir · fiscal · as medidas do grão · madeira metal · #34
    escriba/escrever · escriba · a conta da colheita · madeira escrita`);

  // ================ onda F: as oficinas ================
  E('workshop', 'F', 32, `
    artesao/trabalhar ×2 · carpinteiro, construtor · as bancadas · madeira ferramentas
    artesao/cortar · carpinteiro · o cepo e o cavalete de serrar · madeira ferramentas
    carpinteiro/tornear · carpinteiro · o torno · madeira metal
    coureiro/trabalhar · coureiro · a bancada do coureiro · madeira couro
    cordoeiro/torcer · cordoeiro · a roda da corda · madeira corda
    alfaiate/cortar · alfaiate · a mesa de cortar o pano · madeira tecido
    vidreiro/soprar · vidreiro · o forno do vidro · lenha vidro
    tanoeiro/trabalhar · carpinteiro · os aros e os barris · madeira metal
    engenheiro/trabalhar · engenheiro · a mesa dos modelos · madeira metal corda · #38
    aprendiz/trabalhar · f:aprendiz · o lugar do aprendiz · madeira
    artesao/expor · f:mestre · a prateleira da peça de mestre · madeira
    mercador|artesao/vender · f:quem encomenda · a frente da encomenda · madeira`);
  E('forja', 'F', 32, `
    ferreiro/forjar · ferreiro · o fogo da forja · lenha pedra
    ferreiro/martelar · ferreiro · a bigorna · metal
    ferreiro/temperar · ferreiro · a tina · madeira agua
    ferreiro/trabalhar · armeiro, ferreiro · a bancada · madeira ferramentas
    aprendiz/soprar · f:aprendiz · o fole · couro madeira
    ferreiro/fundir · ferreiro, mineiro · o forno de fundir e os moldes · argila lenha metal
    armeiro/expor · armeiro · a estante das armas acabadas · madeira armas
    fregues/encomendar · f:quem encomenda, carrasco, pirata · a mesa da encomenda · madeira`);
  E('ourives', 'F', 32, `
    ourives/lavrar · ourives · a bancada à janela · madeira ouro
    ourives/fundir · ourives, saqueador · a fornalha · lenha argila
    ourives/pesar · ourives, fiscal · a balança fina e a pedra de toque · metal pedra
    ourives/lapidar · ourives · a roda de lapidar · pedra gemas
    ourives/comprar · mergulhador, cacador, garimpeiro · o balcão de comprar · madeira moedas
    ourives/guardar · ourives · o cofre · madeira metal`);
  E('olaria', 'F', 32, `
    oleiro/tornear · oleiro · a roda · madeira argila
    oleiro/cozer · oleiro · o forno · lenha argila
    oleiro/amassar · oleiro · o tanque do barro · argila agua
    oleiro/moldar · oleiro, construtor · a eira dos tijolos · argila palha
    oleiro/trabalhar · oleiro · a bancada · madeira
    oleiro/pintar · pintor, oleiro · a mesa de pintar os vasos · tinta · #39
    oleiro/vender · f:quem compra · a frente da venda · madeira ceramica`);
  E('tecelagem', 'F', 32, `
    tecelao/tecer ×3 · tecelao · os teares · madeira la
    tecelao/fiar · tecelao · a roca e o fuso · madeira la linho
    tecelao/tingir · tecelao · as tinas de tingir e o varal · madeira tintura
    tecelao/guardar · alfaiate, tecelao · a prateleira dos panos feitos · madeira tecido
    tecelao|mercador/vender · f:quem compra · a frente da venda · madeira tecido`);
  E('sericultura', 'F', 32, `
    sericultor/alimentar · tecelao · as bandejas do bicho-da-seda · vime
    sericultor/ferver · tecelao · a caldeira dos casulos · lenha metal
    sericultor/fiar · tecelao · a dobadoura · madeira seda`);
  E('acougue', 'F', 28, `
    acougueiro/cortar · acougueiro · o cepo · madeira ferramentas
    acougueiro/pendurar · acougueiro · os ganchos · metal carne
    acougueiro/abater · acougueiro, pastor · o lugar do abate, com a argola · pedra metal
    acougueiro/vender · f:quem compra, pescador · o balcão e a balança · madeira metal
    acougueiro/defumar · acougueiro · o defumadouro · lenha madeira
    acougueiro/separar · coureiro, navegador · o sebo, o chifre e o couro à parte · sebo chifre`);

  // ================ onda G: a fé, o saber, os banhos, a memória ================
  E('temple', 'G', 38, `
    sacerdote/oficiar · sacerdote, monge · o altar · pedra luz
    sacerdote/acender · sacerdote · os fogos do terreiro · lenha
    fiel|ofertante/ofertar · c:familia, pescador, navegador · a mesa das oferendas · pedra comida
    fiel/rezar ×8/12/20/40 · c:familia, monge, c:mendigo · o lugar dos fiéis · -
    sacerdote/guardar · sacerdote, saqueador · o tesouro do templo · madeira metal
    sacerdote/vestir · sacerdote · a sacristia: a arca das vestes · madeira tecido
    sacerdote/dormir · sacerdote · a cama do sacerdote · madeira palha
    [n>=4] escriba/arquivar · escriba, tesouros · o arquivo: a lista dos mortos · madeira escrita
    [n>=4] sacerdote/calendario · f:guardião do calendário · a parede do calendário · tinta
    [n>=4] astronomo/observar · astronomo · o terraço das estrelas · pedra escrita
    [n>=4] sacerdote/expor · arqueologo · o lugar das relíquias · pedra
    [n>=6] sacerdote/governar · f:sumo-sacerdote · a sala do sumo-sacerdote · madeira
    [n>=4] curandeiro/curar · curandeiro, medico · o dormitório dos doentes e a mesa de quem cura · palha ervas
    oraculo/responder · oraculo · o assento do oráculo · metal incenso`);
  E('biblioteca', 'G', 38, `
    copista/escrever ×1/3 · escriba · o scriptorium · madeira escrita tinta
    leitor/ler ×4/16 · filosofo, naturalista, bardo · as mesas de leitura · madeira
    copista/arquivar ×2/6 · escriba · as estantes · madeira
    bibliotecario/catalogar · f:bibliotecário-mor · o catálogo na entrada · madeira escrita
    [n>=3] mestre/ensinar · filosofo, escriba, c:familia · a sala da escola: a cadeira do mestre · madeira
    [n>=3] leitor|aluno/ouvir ×6 · c:familia · os bancos dos discípulos · madeira
    [n>=3] arqueologo/restaurar · arqueologo · a sala das antiguidades e a bancada de restaurar · madeira ceramica cal
    [n>=3] decifrador/decifrar · arqueologo, escriba · a mesa do decifrador · madeira argila
    [n>=3] naturalista/desenhar · naturalista, navegador · o livro dos bichos e os mapas · escrita tinta
    [n>=3] copista/raros · tesouros · o depósito dos raros · madeira metal`);
  E('banhos', 'G', 38, `
    foguista/alimentar · f:foguista · a fornalha · lenha pedra
    banhista/banhar ×4/16/40 · c:familia · as piscinas · agua pedra
    banhista/despir ×1/6/12 · c:familia, ladrao · o vestiário com os cabides · madeira
    guarda|servente/guardar · guarda, f:servente · quem guarda a roupa · madeira
    [n>=5] servente/untar · f:servente, curandeiro · a mesa da massagem · madeira tecido
    [n>=5] curador/abrir · f:curador das águas, engenheiro · as comportas da água · metal madeira`);
  E('monument', 'G', 38, `
    ofertante/ofertar · c:familia · diante do monumento · comida
    fiel/rezar ×2 · c:familia · o lugar de quem vem lembrar · -
    guarda/vigiar · guarda, saqueador · o posto do vigia, com a ronda · luz · #-
    escriba/gravar · escriba, escultor · a face que se grava · pedra ferramentas
    [n>=4] morto/jazer · governante, saqueador · a câmara do túmulo · pedra`);
  E('cemetery', 'G', 38, `
    guarda/vigiar · guarda, saqueador · o vigia da noite, com o cão · luz · #-
    familia/lembrar · c:viuvo, bardo · a lamparina dos túmulos · luz ceramica
    sacerdote/enterrar · sacerdote, carrasco · o lugar do enterro, e o campo dos condenados à parte · -`);
  E('estatua', 'G', 39, `
    escultor/gravar · escultor · o pedestal que se grava e se raspa · pedra ferramentas
    ofertante/ofertar · c:familia · o pé da estátua · -`);

  // ================ onda H: o espetáculo ================
  E('teatro', 'H', 39, `
    ator|gladiador/atuar|lutar ×2 · ator, gladiador, atleta · o palco, a areia, o campo · madeira
    ator/vestir · ator · o vestiário, com as máscaras · madeira tecido
    musico/tocar · musico, bardo · o lugar dos músicos · madeira couro
    governante/trono|assistir · governante · o camarote de quem paga os jogos · madeira pedra
    {romano} gladiador/esperar · gladiador, c:gladiador-escravo · o túnel e a grade da Arena · metal madeira · #33
    {romano} bestiario/soltar · gladiador, cacador · as jaulas das feras · metal madeira · #33
    {romano} medico/curar · medico · o lugar dos médicos · ervas tecido · #33
    {romano} apostador/apostar · mercador · onde se aposta · madeira moedas · #33
    {romano} preso/esperar · c:preso, carrasco · a cela sob a areia · metal · #34
    {asteca} atleta/esperar · atleta · o vestiário da pelota · couro madeira`);
  E('maravilha', 'H', 39, `
    {romano} gladiador/lutar ×2 · gladiador, c:gladiador-escravo · a areia · armas areia · #33
    {romano} governante/trono · governante · o camarote · pedra
    {romano} gladiador/esperar · gladiador · o túnel e a grade · metal madeira · #33
    {romano} bestiario/soltar · gladiador, cacador · as jaulas e o elevador das feras · metal madeira corda · #33
    {romano} medico/curar · medico · o lugar dos médicos · ervas tecido · #33
    {romano} apostador/apostar · mercador · onde se aposta · madeira moedas · #33
    {nordico} governante/trono · governante · o assento do chefe · madeira
    {nordico} musico|ator/tocar|atuar · bardo · o lugar do escaldo · madeira couro
    {nordico} cozinheiro/cozinhar · cozinheiro · o fogo comprido do banquete · lenha comida
    {asteca} sacerdote/oficiar · sacerdote · a pedra do sacrifício no alto · pedra
    {asteca} sacerdote/acender · sacerdote · os fogos do alto · lenha
    {egipcio} morto/jazer · governante, saqueador, arqueologo · a câmara e o sarcófago · pedra · #38
    {egipcio} guarda/vigiar · guarda, saqueador · o vigia da pirâmide · luz · #38
    {grego classico} sacerdote/oficiar · sacerdote · o altar do santuário da cidade · pedra luz · #38
    {grego classico} sacerdote|tesoureiro/guardar · f:tesoureiro · o tesouro da cidade · madeira metal · #38`);

  // ================ onda I: o campo, a mina, a administração e a praça ================
  E('farm', 'I', 28, `
    agricultor/debulhar · agricultor, fiscal · a eira · palha cereal
    agricultor/guardar · agricultor · o telheiro das ferramentas e do arado · madeira ferramentas`);
  E('plantacao', 'I', 28, `
    lavrador/secar · agricultor · o terreiro de secar · vime cacau`);
  E('pomar', 'I', 28, `
    lagareiro/prensar · vinhateiro · o lagar do azeite, com a prensa · madeira pedra corda
    fruticultor/guardar · agricultor · os cestos da colheita · vime`);
  E('vinhedo', 'I', 28, `
    lagareiro/pisar ×2 · vinhateiro · a tina de pisar · pedra
    lagareiro/prensar · vinhateiro · a prensa do lagar · madeira pedra corda
    vinhateiro/guardar · vinhateiro · a adega do vinho · ceramica vinho`);
  E('horta', 'I', 28, `
    agricultor/plantar · agricultor, ervanario · os canteiros · -`);
  E('apiario', 'I', 28, `
    apicultor/tirar · apicultor · as colmeias, com a fumaça · palha argila
    apicultor/espremer · apicultor · onde se espreme o mel e se faz a cera · madeira mel cera`);
  E('salina', 'I', 28, `
    salineiro/raspar · f:salineiro · o monte do sal · madeira sal
    salineiro/ensacar · f:salineiro · o depósito dos sacos · tecido sal`);
  E('curral', 'I', 28, `
    pastor/abrigar · pastor, cacador · o abrigo das crias · madeira palha
    pastor/ordenhar · pastor · o lugar da ordenha · ceramica leite
    pastor/alimentar · pastor · as manjedouras · madeira feno
    queijeiro/coalhar · pastor · a queijaria: as formas e a prateleira de curar · madeira vime leite
    pastor/dormir · pastor · o telheiro do pastor · palha`);
  E('estabulo', 'I', 28, `
    cavalarico/alimentar ×2 · cavalos · as baias e as manjedouras · madeira feno
    cavalarico/selar · cavalos, cavaleiro, correio · a selaria · madeira couro
    cavalarico/domar · cavalos, auriga · o redondel · madeira
    cavalarico/dormir · cavalos, bardo · o palheiro · palha`);
  E('mina', 'I', 31, `
    mineiro/içar ×2 · mineiro · o sarilho da boca do poço · madeira corda
    mineiro/lavar · mineiro, c:mina · o lavadouro · madeira agua
    mineiro/moer · mineiro · o pilão do minério · pedra
    mineiro/escorar · mineiro, engenheiro · a pilha das escoras · madeira
    fiscal/pesar · fiscal · a mesa do quinto, com a balança · madeira metal · #34
    capataz/vigiar · capataz · o posto do feitor · madeira · #36
    guarda/guardar · guarda · a arca trancada do ouro · madeira metal ouro · #-`);
  E('administracao', 'I', 38, `
    escriba/escrever ×2 · escriba, f:recenseador · as mesas dos escribas · madeira escrita
    escriba/arquivar · escriba, f:censor · o arquivo das listas e dos mapas dos campos · madeira escrita
    escriba/atender · escriba, f:medidor dos campos · o balcão do povo · madeira
    juiz/julgar · juiz · a sala do tribunal: a cadeira do juízo · madeira pedra · #34
    juri/votar ×6 · juiz · os bancos do júri e as urnas · madeira ceramica · #34
    preso/esperar · c:preso · o lugar do acusado · madeira · #34`);
  E('coletoria', 'I', 34, `
    cobrador/cobrar ×2 · fiscal · o balcão e a balança · madeira metal
    cobrador/escrever · fiscal · o livro do imposto e o mapa dos campos · madeira escrita
    cobrador/guardar · fiscal, ladrao · o cofre · madeira metal moedas
    moedeiro/cunhar · ourives, falsificador · o cunho, a bigorna e o forno · metal lenha`);
  E('praca', 'I', 40, `
    orador/falar · governante, agitador, filosofo · a pedra de falar · pedra
    ouvinte/ouvir ×5 · c:familia · o chão em volta da pedra · -
    passante/conversar ×4 · c:familia, c:mendigo · o largo · -
    arauto/arauto · f:arauto · ao lado da pedra · -
    fiscal/medir · fiscal · a mesa de pedra das medidas · pedra metal · #34
    juri/votar · juiz · o lugar do júri e das urnas · pedra ceramica · #34
    preso/expor · carrasco, c:preso · o pelourinho · madeira metal · #34
    escriba/contar · f:recenseador, f:censor · a mesa do censo · madeira escrita · #38
    escriba/gravar · escultor, escriba · a pedra da lei · pedra ferramentas · #39
    passante/horas · f:relógio de sol, astronomo · o relógio de sol · pedra metal · #38`);
  E('campfire', 'I', 39, `
    morador|ouvinte/sentar ×4 · bardo, c:mendigo, c:familia · os troncos em volta do fogo · madeira lenha`);
  E('well aqueduto', 'I', 38, `
    aguadeiro/tirar · f:aguadeiro · a boca da água · madeira corda agua
    curador/abrir · f:curador das águas, engenheiro · as comportas · metal`);
  E('ruin', 'I', 38, `
    arqueologo/escavar · arqueologo, tesouros · o chão da escavação · ferramentas`);

  // ------------------------------ os prédios que os planos pedem e que não existem (levantamento B §14) ------------------------------
  const NOVOS = [];
  const N = (id, nome, onda, patch, saida, lines) => { NOVOS.push({ id, nome, onda, patch, saida }); lines.trim().split('\n').forEach(l => row([id], onda, patch, l.trim(), { novo: 1 })); };
  N('alfandega', 'a alfândega', 'D', 35, 'um tipo novo junto da doca, ou um degrau dela', 'fiscal/conferir · fiscal · o balcão do manifesto, a balança, a vara de sondar · madeira metal escrita\n fiscal/apreender · fiscal, contrabandista · o depósito da apreensão · madeira metal');
  N('estaleiro', 'o estaleiro', 'D', null, 'um degrau da doca (a carreira já mora nela)', 'naval/construir ×2 · naval, carpinteiro · a carreira e a bancada · madeira resina metal');
  N('capitania', 'a capitania', 'D', 35, 'um cômodo da alfândega ou da doca grande', 'navegador/consultar · navegador, marinheiro · a tábua dos navios, o livro, o balcão das passagens · madeira escrita');
  N('farol', 'o farol', 'D', 26, 'um tipo novo, com o saber', 'faroleiro/acender · f:faroleiro · o fogo no alto · lenha pedra');
  N('ludus', 'a escola de gladiadores', 'H', 33, 'um tipo novo (a planta do quartel)', 'gladiador/treinar ×4 · gladiador, c:gladiador-escravo · o pátio dos postes · madeira\n gladiador/dormir ×6 · c:gladiador-escravo · as celas · palha metal\n medico/curar · medico · o médico da escola · ervas tecido');
  N('escola', 'a escola, a academia', 'G', 38, 'um cômodo da biblioteca, ou o pórtico da praça', 'mestre/ensinar · filosofo, escriba · a cadeira do mestre e os bancos · madeira escrita');
  N('observatorio', 'o observatório', 'G', 38, 'o terraço do templo', 'astronomo/observar · astronomo · o gnômon e o caderno do céu · pedra metal escrita');
  N('cura', 'o templo da cura e o hospital', 'G', 38, 'um degrau do templo', 'curandeiro/curar · curandeiro, medico, ervanario · a mesa de quem cura e o canteiro · madeira ervas\n doente/dormir ×6 · f:doente · o dormitório · palha tecido');
  N('moeda', 'a casa da moeda', 'I', 34, 'um degrau da coletoria', 'moedeiro/cunhar · ourives, falsificador · o cunho, o forno, a balança fina · metal ouro lenha');
  N('tribunal', 'o tribunal', 'I', 34, 'um cômodo da administração de 16 m e do palácio', 'juiz/julgar · juiz · a cadeira do juízo, o acusado, a testemunha · madeira pedra\n escriba/escrever · escriba · o escrivão e o relógio de água · madeira escrita ceramica');
  N('guarda', 'o posto da guarda', 'C', null, 'um cômodo da cadeia', 'guarda/escrever · guarda, recompensas · o livro das ocorrências, a tábua das recompensas · madeira escrita\n guarda/apagar · f:vigia do fogo · a bomba e os baldes · metal madeira couro');
  N('carrasco', 'a casa do carrasco', 'C', 34, 'uma casa fora dos muros', 'carrasco/afiar · carrasco · o machado e a pedra de afiar · metal pedra');
  N('moinho', 'o moinho', 'I', 28, 'um tipo novo, com o saber', 'moleiro/moer · padeiro · a mó e a roda · pedra madeira cereal');
  N('padaria', 'a padaria', 'E', 28, 'um tipo novo', 'padeiro/assar · padeiro · o forno, a gamela, a banca do pão · lenha cereal tijolo');
  N('lagar', 'o lagar', 'I', 28, 'um prédio de apoio do vinhedo e do pomar', 'lagareiro/prensar · vinhateiro · a prensa · madeira pedra');
  N('curtume', 'o curtume', 'F', 32, 'um tipo novo, longe das casas', 'coureiro/curtir ×2 · coureiro · as tinas de curtir · pele tanino agua');
  N('estalagem', 'a estalagem da estrada, a estação do correio, o caravançará', 'E', 37, 'a hospedaria fora da cidade, com o estábulo', 'mensageiro/trocar · correio · os cavalos frescos · feno madeira\n caravaneiro/descarregar · caravaneiro · o pátio das carroças · -');
  N('banco', 'o banco', 'E', null, 'a mesa do cambista na feira', 'banqueiro/emprestar · banqueiro · a mesa e o cofre · madeira metal moedas');
  N('confraria', 'a sala da confraria', 'F', 32, 'um cômodo da oficina do mestre', 'mestre/julgar · f:mestre · a mesa da peça de mestre · madeira');
  N('circo', 'o circo, o estádio, o ginásio', 'H', 39, 'tipos novos', 'auriga/largar ×4 · auriga · as baias de largada · madeira\n atleta/treinar ×4 · atleta · a palestra · areia');
  N('passo', 'o abrigo do passo', 'I', 42, 'um tipo novo', 'guia/abrigar · guia, mateiro · o fogo, as camas, o pedágio · lenha palha');
  N('atelie', 'o ateliê do pintor, a oficina do escultor', 'F', 39, 'um cômodo da oficina', 'pintor/pintar · pintor · o andaime e os potes · madeira tinta cal\n escultor/esculpir · escultor · o bloco e o cavalete · pedra ferramentas');
  N('mosteiro', 'o mosteiro, o eremitério', 'G', 38, 'a caverna; o mosteiro, decisão do dono', 'monge/viver · monge · a cela do monge · palha luz');
  N('laboratorio', 'o laboratório do alquimista', 'F', 38, 'um cômodo da casa ou da oficina', 'alquimista/destilar · alquimista, ervanario · o alambique · vidro metal alambique');
  N('viveiro', 'o lugar das aves do falcoeiro', 'I', null, 'um cômodo do palácio ou do estábulo', 'falcoeiro/cuidar · falcoeiro · os poleiros · madeira couro carne');
  N('tenda', 'a tenda de guerra', 'C', 33, 'do acampamento do exército', 'comandante/consultar · comandante · a mesa do mapa · madeira tecido escrita');

  module.exports = { LISTA: L, NOVOS, OFICIOS, CONDICOES, SEM_PREDIO, MATERIAIS,
    ONDAS: { '—': 'a taverna (feita)', A: 'o palácio vivido e a casa rica', B: 'as casas do povo', C: 'a lei, a guarda e as armas', D: 'o porto e o fisco', E: 'o comércio', F: 'as oficinas', G: 'a fé, o saber e os banhos', H: 'o espetáculo', I: 'o campo, a mina, a administração e a praça' },
    // (o que uma linha espera: os materiais dela sem fonte no mundo — e, no povo dito, os que o material de escrever dele ainda pede)
    semFonte: (G, k) => { const m = MATERIAIS[k]; return !!(m && m.sem) && !(m.bens || []).some(b => G.Eco.GOODS[b]); }, // (a good that came since — the flax — is a source)
    pede: (r, povo) => r.precisa.concat(...r.precisa.map(k => (((MATERIAIS[k].povo || {})[povo] || {}).pede || []))),
    espera: (G, r, povo) => module.exports.pede(r, povo).filter(k => module.exports.semFonte(G, k)),
    // (o posto q do jogo serve à linha r)
    serve: (r, q) => q.ok && (r.papel[0] === '*' || r.papel.includes(q.papel)) && (r.faz[0] === '*' || r.faz.includes(q.faz)) && (!r.fn || r.fn.includes(q.fn)),
    // (a linha vale para este tipo, neste degrau e neste povo; e quantos pede)
    vale: (r, tipo, n, povo) => r.tipos.includes(tipo) && !(r.min && n < r.min) && !(r.povos && r.povos.includes(povo) === r.fora),
    quantos: (r, tipo, k) => { const i = r.tipos.length > 1 && r.n.length > 1 ? r.tipos.indexOf(tipo) : k; return r.n[Math.min(i, r.n.length - 1)]; } };
})();
