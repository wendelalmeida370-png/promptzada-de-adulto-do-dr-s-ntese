// O MAPA DO JOGO — a única fonte dos fatos da página.
// Aqui se escreve; a página só lê e conta. Nenhum número de progresso é digitado: ele sai da lista das partes.
//
// Os estados de uma parte (e de uma etapa sem partes):
//   pronto     está no jogo que o dono abre
//   sai        está feito e provado; sai na próxima versão
//   agora      há uma mão trabalhando nisto agora
//   seguir     é o próximo da fila (alguns já começados)
//   desenhado  o livro ou o projeto está pronto; espera a vez de ser construído
//   plano      está no roteiro aprovado; ainda sem desenho
//
// A imagem de cada etapa é fotos/<id>.webp (ou fotos/<f>.webp, se a `arte` disser f), e t diz o que ela é:
//   foto       fotografia do jogo de hoje: já existe
//   ensaio     feito por nós, ainda fora do jogo
//   desenho    tirado do livro ou do projeto daquela parte
//   pintura    pintura nossa, das Tabuletas: ainda vem (quando a etapa fica pronta, uma foto toma o lugar dela)
//   a          a descrição, para quem ouve a página em vez de a ver
//   foco       (só se for preciso) o ponto da imagem que nunca se corta: '50% 40%', da esquerda e do alto
//
// O que cada lista aceita a mais:
//   etapas     patch: a linha dela na tabela do roteiro («A ordem de fazer»); na página só se vê quando é um número
//              livro: 'entregue' (também num grupo de partes): o livro ilustrado já está com o dono
//   maos       leva: o que a formiga carrega: torrao folha semente moeda ladrilho tijolo chave lamparina barro pano corda feno
//   proxima    parte: o nome da parte que ela traz, quando os dois nomes não são iguais
//   numeros    vem: true: ainda não existe (aparece apagado)
//   so_voce    toque e link: o que se lê no botão e aonde ele leva (o jogo, ou um lugar desta página: '#etapa-gente')
//   ofícios e condições: uma palavra pouco conhecida leva a explicação entre parênteses, e a conferência não a conta no nome
//   mudou      uma entrada por atualização, a mais nova em cima, no máximo dez: { quando: a hora em UTC, itens: [{ e, t, etapa }] }
//              e: 'pronto' (ficou pronto), 'comecou' (começou) ou 'novo' (uma novidade); t: uma frase; etapa: o id dela, ou 'entrada'
//              leva: (se quiser) o que a formiga traz na abertura, dos mesmos nomes de `maos`
//              antes: (só quando uma etapa inteira fica pronta) a imagem que ela tinha, guardada em fotos/<nome>.webp:
//              na abertura, essa pintura vira a fotografia
//   oficios    [nome, 1 se o livro dele já está escrito, a etapa em que entra]; sem etapa: nenhum plano lhe deu lugar ainda
//
// A cada marco: ponha o que mudou em `mudou`, mude os estados, a lista `maos`, a `proxima`, a linha nova em `historia`, acerte `atualizado`
// e rode `node planos/roadmap/confere.js`. O passo a passo está no LEIA.md.
window.MAPA = {
  atualizado: '2026-12-29T23:03:49Z',

  // o que mudou, do mais novo ao mais antigo: é a primeira coisa que a página conta a quem volta
  mudou: [
    { quando: '2026-12-29T23:03:49Z', itens: [
      { e: 'novo', t: 'A versão 33.2 está no ar: a porta da casa conta à rua se há festa, um nascimento ou um luto.', etapa: 'predios', leva: 'folha' },
      { e: 'pronto', t: 'Cada criança pequena tem o seu brinquedo no chão da casa: um pião, um barquinho, um bicho, uma boneca.', etapa: 'predios', leva: 'barro' },
      { e: 'pronto', t: 'Onde há bebê, as faixas dele secam na parede perto do fogo.', etapa: 'predios', leva: 'pano' },
    ] },
    { quando: '2026-12-29T22:34:29Z', itens: [
      { e: 'novo', t: 'A versão 33.1 está no ar: na mesa da casa há uma tigela para cada pessoa, posta na hora da ceia.', etapa: 'predios', leva: 'barro' },
      { e: 'pronto', t: 'Quem está longe tem um pano por cima da tigela. Quem morreu deixa no lugar um pano sem cor.', etapa: 'predios', leva: 'pano' },
      { e: 'pronto', t: 'As esteiras de dormir só ficam abertas com alguém deitado. De dia estão enroladas no canto.', etapa: 'predios', leva: 'feno' },
    ] },
    { quando: '2026-12-29T21:38:50Z', itens: [
      { e: 'novo', t: 'A versão 33 está no ar: de dia a casa se enche de luz do dia, e à noite quem manda é o fogo.', etapa: 'predios', leva: 'lamparina' },
      { e: 'pronto', t: 'Quem trabalha com ferramenta tem o seu prego. Quem sai leva a dela, e fica a marca na parede.', etapa: 'predios', leva: 'corda' },
      { e: 'pronto', t: 'A porta diz a bolsa: viga e tábua em quem tem pouco, pedra cortada em quem tem mais. E a tinta é da terra dali.', etapa: 'predios', leva: 'chave' },
    ] },
    { quando: '2026-12-29T20:41:21Z', itens: [
      { e: 'novo', t: 'A versão 32.9 está no ar: na parede de cada casa pende o sinal do trabalho de quem mora ali.', etapa: 'predios', leva: 'corda' },
      { e: 'pronto', t: 'A rede é de quem pesca, a serra de quem constrói, os molhos de quem colhe. Quem se muda leva o seu.', etapa: 'predios', leva: 'feno' },
      { e: 'pronto', t: 'A madeira que fica na sombra do fogo ganhou a luz que as paredes devolvem. A escada não é mais preta.', etapa: 'predios', leva: 'lamparina' },
    ] },
    { quando: '2026-12-29T19:55:32Z', itens: [
      { e: 'novo', t: 'A versão 32.8 está no ar: a esteira é de junco trançado, e não mais uma grade amarela.', etapa: 'predios', leva: 'feno' },
      { e: 'pronto', t: 'A madeira perto do fogo pega a luz dele. Antes a escada e os bancos pareciam tinta preta.', etapa: 'predios', leva: 'lamparina' },
      { e: 'pronto', t: 'A primeira casa de cada povo já abre com as peças dela. Antes abria com peças de reserva.', etapa: 'predios', leva: 'chave' },
    ] },
    { quando: '2026-12-29T19:20:50Z', itens: [
      { e: 'novo', t: 'A versão 32.7 está no ar: a casa guarda as marcas de cada família, mesmo de quem já morreu ou foi embora.', etapa: 'predios', leva: 'barro' },
      { e: 'pronto', t: 'O fogo deixa fuligem na parede e cinza em volta. Quanto mais velha a casa, mais escura a mancha.', etapa: 'predios', leva: 'lamparina' },
      { e: 'pronto', t: 'Vistas de dentro, as portas e as janelas têm a moldura do seu povo. Antes era a mesma tábua para todos.', etapa: 'predios', leva: 'chave' },
    ] },
    { quando: '2026-12-29T18:36:30Z', itens: [
      { e: 'novo', t: 'A versão 32.6 está no ar: o fogo de cada casa tem brasa de verdade, e a luz da sala ficou mais macia.', etapa: 'predios', leva: 'lamparina' },
      { e: 'pronto', t: 'Cada povo tece o seu próprio pano de parede e o seu tapete. Antes era um desenho só.', etapa: 'predios', leva: 'pano' },
      { e: 'pronto', t: 'Os telhados de palha e de turfa da cidade inteira ganharam desenho de verdade.', etapa: 'predios', leva: 'feno' },
    ] },
    { quando: '2026-12-29T17:34:39Z', itens: [
      { e: 'novo', t: 'A versão 32.5 está no ar: as casas de cada povo têm planta própria, com os móveis e as coisas de quem mora ali.', etapa: 'predios', leva: 'torrao' },
      { e: 'novo', t: 'Você disse sim ao pai e à filha. As pessoas novas já podem entrar no mundo, um povo de cada vez.', etapa: 'gente', leva: 'barro' },
      { e: 'pronto', t: 'As seis tavernas estão desenhadas, e o livro delas está com você. A primeira a ser feita é a do Norte.', etapa: 'taverna2', leva: 'folha' },
      { e: 'pronto', t: 'Quem ainda não cresceu ficou fora da guerra, da cadeia, da bebida e da aposta.', etapa: 'taverna2', leva: 'corda' },
    ] },
    { quando: '2026-12-29T15:21:00Z', itens: [
      { e: 'novo', t: 'A versão 32.4 está no ar: o pai e a filha esperam você dentro do jogo. Abra e diga sim ou não.', etapa: 'gente', leva: 'barro' },
      { e: 'pronto', t: 'A decoração dos palácios tem causa: o tesouro, as armas e a cozinha mostram o que a cidade guardou de verdade.', etapa: 'predios', leva: 'folha' },
      { e: 'pronto', t: 'Cada taverna acende o que o seu povo sabe fazer: óleo de peixe, sebo, chifre ou resina.', etapa: 'predios', leva: 'lamparina' },
      { e: 'pronto', t: 'O caderno de histórias está escrito: oitenta e cinco ideias de missão. Doze viraram folhetos de cordel para você ler.', etapa: 'missoes', leva: 'semente' },
    ] },
    { quando: '2026-12-29T11:46:00Z', itens: [
      { e: 'novo', t: 'A versão 32.3 está no ar: a casa sabe quem mora nela, quem nasceu ali e quem morou antes.', etapa: 'predios', leva: 'chave' },
      { e: 'novo', t: 'O fogo das fotografias da abertura agora se acende e se mexe. E o jogo baixa 30 MB a menos.', etapa: 'entrada', leva: 'lamparina' },
      { e: 'novo', t: 'O pai e a filha já estão de pé dentro do jogo. Falta vestir neles o rosto e o cabelo novos.', etapa: 'gente', leva: 'barro' },
    ] },
  ],

  no_ar: {
    versao: '33.2', nome: 'O que a porta conta', quando: '2026-12-29T23:03:41Z',
    link: 'https://claude.ai/artifact/UQMozpnZA5U6o4vRE82p22',
  },

  // o que já se pode abrir: as páginas do projeto
  abrir: [
    { n: 'O jogo', d: 'A versão 33.2.', link: 'https://claude.ai/artifact/UQMozpnZA5U6o4vRE82p22', arte: { f: 'abertura', t: 'foto', a: 'As seis salas do trono lado a lado, com o nome do jogo' } },
    { n: 'Doze histórias de cordel', d: 'Os folhetos no barbante, para ler no celular.', link: 'https://claude.ai/artifact/2x7FhpWae7R8c8YfhuKadm', arte: { f: 'cordel', t: 'desenho', a: 'Três capas de folheto cortadas em madeira: uma mão com moedas, um homem que mente e um pote muito feio' } },
    { n: 'O cavalo, vivo', d: 'O cavalo em barro, andando e galopando.', link: 'https://claude.ai/artifact/8nDpVmXSdpYdHRwtq3iV5r', arte: { f: 'cavalo', t: 'ensaio', a: 'O cavalo em barro, no galope' } },
    { n: 'A tempestade', d: 'O ensaio do mar bravo.', link: 'https://claude.ai/artifact/MgeLVeVqCCXvGg3DVYcfvA', arte: { f: 'natureza', t: 'ensaio', a: 'O convés de um navio na tempestade, com um raio no horizonte' } },
    { n: 'As Tabuletas', d: 'O jogo de cartas avulso.', link: 'https://claude.ai/artifact/3RY41UW21C71XpzwiCkhxP', arte: { f: 'tabuletas', t: 'pintura', a: 'A mão que segura a primeira tabuleta' } },
  ],

  // o tamanho do que já existe, contado no próprio jogo (node planos/roadmap/conta.js)
  numeros: [
    { v: 72, n: 'espécies de bichos' }, { v: 56, n: 'tipos de prédio' }, { v: 53, n: 'poderes divinos' }, { v: 664, n: 'peças de palácio e templo' },
    { v: 153, n: 'tipos de móvel' }, { v: 68, n: 'objetos que cabem na mão' }, { v: 57, n: 'gestos de trabalho' }, { v: 187, n: 'descobertas planejadas', vem: true },
  ],

  ritmo: 'Da versão 27 à 33 em sete dias: de 23 a 29 de dezembro.',
  jeito: 'Cada parte passa por quem faz, por dois leitores que a veem pela primeira vez e por quem acaba. Só entra no jogo depois das provas.',

  // uma frase só: onde estamos
  onde: 'As casas já contam de quem são. O trabalho volta em 4 de janeiro, com o retrato de cada família.',

  proxima: {
    versao: '34',
    traz: [
      { n: 'O retrato de cada família', e: 'agora', arte: { f: 'g-casas', t: 'foto', a: 'Uma casa do Norte à noite, vista da porta: o fogo no meio e os postes entalhados' }, d: 'O sinal, o prego, a mesa, a porta e os brinquedos já estão prontos. Faltam a cama vazia e a esteira gasta.' },
      { n: 'O prédio de aluguel', e: 'desenhado', d: 'Muitas famílias uma por cima da outra, com a mesma escada e a mesma água.' },
      { n: 'O dia inteiro da casa', e: 'desenhado', d: 'O pão de manhã, o fogo à noite, e cada um no seu canto a cada hora.' },
    ],
  },

  // uma formiga por mão que trabalha neste momento; etapa: o id da etapa, ou 'entrada' (a porta do formigueiro, na superfície: a abertura do jogo)
  maos: [
    { n: 'O retrato de cada família', leva: 'corda', d: 'A mesa e o prego de cada um já estão prontos. Depois vêm a cama vazia de quem partiu e a esteira gasta.', etapa: 'predios' },
  ],

  atos: [
    // ————————————————————————————————————————————————————————————————————————————————————————————— I
    {
      id: 'mundo', n: 'I', nome: 'O mundo nasce', lema: 'Um mundo que vive sozinho, e você dentro dele.',
      quando: 'Setembro a novembro de 2026',
      etapas: [
        { id: 'povos', arte: { t: 'foto', a: 'A cidade vista do alto, com as roças, o rio e as casas' }, nome: 'O mundo e os povos', e: 'pronto', quando: 'setembro e outubro',
          frase: 'Ilhas e continentes que nascem sozinhos, seis povos que crescem, guerreiam, navegam e governam. E você é o deus de tudo isso.',
          traz: ['72 espécies de bichos', '53 poderes divinos', '56 tipos de prédio'] },
        { id: 'descer', arte: { t: 'foto', a: 'Andando por uma rua da cidade, com duas pessoas à frente' }, nome: 'Descer ao mundo', e: 'pronto', quando: 'outubro',
          frase: 'Escolher qualquer pessoa e viver a vida dela em 3D: a mesma cidade, a mesma família, a mesma hora.' },
        { id: 'reforma', arte: { t: 'foto', a: 'A rua no fim da tarde, com a luz dourada nas paredes' }, nome: 'A primeira reforma visual', e: 'pronto', quando: 'outubro',
          frase: 'As casas de cada povo com o seu material, a água, a luz do dia e a da noite.' },
        { id: 'vivos', arte: { t: 'foto', a: 'Uma casa aberta por cima, com escada, mesa e fogão' }, nome: 'Os prédios vivos', e: 'pronto', quando: 'outubro e novembro',
          frase: 'Os prédios ganham planta, porta e escada, e a família come, dorme e trabalha dentro deles.',
          traz: ['31 tipos de prédio com interior'] },
        { id: 'bairros', arte: { t: 'foto', a: 'Uma pirâmide à beira do lago' }, nome: 'Os bairros e os monumentos', e: 'pronto', quando: 'novembro',
          frase: 'Bairro rico, bairro pobre, zona do porto. Templos e palácios do tamanho que um templo e um palácio têm.' },
        { id: 'bichos', arte: { t: 'foto', a: 'Leões correndo atrás de uma zebra no capim' }, nome: 'Os bichos que pensam', e: 'pronto', quando: 'novembro',
          frase: 'Cada bicho tem corpo, medo, fome e cabeça própria. Caça, foge, luta e cria os filhotes.' },
        { id: 'corpo', arte: { t: 'foto', a: 'Um romano de capa subindo para o templo, na neve' }, nome: 'O corpo do jogador', e: 'pronto', quando: 'novembro',
          frase: 'Correr, saltar, nadar, lutar com espada e escudo, carregar a mochila e trabalhar com as mãos.' },
        { id: 'natureza1', arte: { t: 'foto', a: 'A mata ao entardecer, com uma manada ao longe' }, nome: 'A natureza nova', e: 'pronto', quando: 'novembro',
          frase: 'A mata, o relevo, os rios e o céu refeitos. É a base da natureza sublime, que vem no Ato II.' },
        { id: 'sociedade', arte: { t: 'foto', a: 'A festa em volta da fogueira, à noite' }, nome: 'A sociedade', e: 'pronto', quando: 'novembro',
          frase: 'Cada pessoa com a sua índole, os seus amores, inimizades e segredos. E o filho puxa ao pai e à mãe.' },
        { id: 'taverna', arte: { t: 'foto', a: 'A taverna vista da rua, à noite, com alguém de tocha na mão' }, nome: 'A taverna', patch: 'I', e: 'pronto', quando: 'novembro',
          frase: 'O primeiro prédio com vida dentro: a cerveja feita ali, os fregueses, a briga, os dados e as Tabuletas. Vai ser refeita no padrão dos palácios.' },
      ],
    },

    // ————————————————————————————————————————————————————————————————————————————————————————————— II
    {
      id: 'beleza', n: 'II', nome: 'A beleza', lema: 'Tudo o que existe fica lindo: os prédios, as pessoas, os bichos, a natureza.',
      porque: 'É dentro destes prédios, com estas pessoas e debaixo deste céu, que você vai trabalhar depois. Por isso a beleza vem antes dos ofícios.',
      etapas: [
        { id: 'predios', arte: { t: 'foto', a: 'O salão do trono do Egito, aceso à noite' }, nome: 'Todos os prédios por dentro', patch: 'I-2',
          frase: 'Entrar em qualquer prédio do mundo e não querer sair. A régua são os seis palácios.',
          partes: [
            { n: 'As bases de todo prédio', arte: { f: 'g-bases', t: 'foto', a: 'Uma aldeia do Norte à noite, com a fogueira no meio' }, itens: [
              { n: 'A luz de cada povo', e: 'pronto', d: 'O fogo ilumina de verdade, e o olho se acostuma ao escuro.' },
              { n: 'O som das salas', e: 'pronto', d: 'Cada sala tem o seu eco, e a porta abafa o que vem de fora.' },
              { n: 'O seu dinheiro à vista', e: 'pronto', d: 'A bolsa na tela, com o que você tem.' },
              { n: 'O linho do Egito e o algodão dos astecas', e: 'pronto', d: 'O pano sai da planta certa.' },
              { n: 'O lugar de cada ofício', e: 'pronto', d: 'Cada trabalhador tem o seu posto dentro da sala.' },
              { n: 'Entrar e sair pela porta', e: 'pronto', d: 'Ninguém mais aparece ou some dentro de casa.' },
              { n: 'O dinheiro de cada povo', e: 'pronto', d: 'A moeda de prata tem o rosto de quem governa.' },
              { n: 'A moeda viva', e: 'pronto', d: 'O dinheiro em relevo de verdade, que você vira no dedo.' },
              { n: 'O assento de verdade', e: 'seguir', d: 'Sentar e deitar encostando na cadeira e na esteira.' },
              { n: 'A luz que se compra', e: 'pronto', d: 'Óleo de peixe, sebo, chifre e copal (uma resina), cada um da sua fonte.' },
              { n: 'As cores do pano', e: 'seguir', d: 'O vermelho, o azul e a púrpura, cada cor com o seu campo ou o seu mar.' },
            ] },
            { n: 'Os palácios e os templos', arte: { f: 'g-palacios', t: 'foto', a: 'A parede de taças no banquete das primeiras cidades, à noite, com o polvo no meio' }, itens: [
              { n: 'Os seis palácios por fora', e: 'pronto' },
              { n: 'Os salões do trono e do conselho', e: 'pronto' },
              { n: 'O mapa de verdade na mesa do conselho', e: 'pronto', d: 'Mostra a sua cidade, casa por casa.' },
              { n: 'O passeio e o filme', e: 'pronto', d: 'A câmera anda sozinha pelos seis.' },
              { n: 'A vida no palácio: cinco povos', e: 'pronto', d: 'Banquete, gabinete, tesouro e quarto na Grécia, no Egito, em Roma, no Norte e nos astecas.' },
              { n: 'A vida no palácio: as primeiras cidades', e: 'pronto', d: 'A parede inteira de taças no banquete, os golfinhos no quarto, os lírios na galeria da família.' },
              { n: 'Cinco templos por dentro', e: 'pronto' },
              { n: 'O templo do Egito por dentro', e: 'seguir', d: 'Do branco do sol ao escuro do santuário.' },
              { n: 'A decoração com causa', e: 'pronto', d: 'O que se vê conta o que aconteceu: a festa, a guerra ganha, o tesouro cheio ou vazio.' },
              { n: 'A cozinha, a guarda e os criados', e: 'seguir', d: 'Já começado.' },
              { n: 'A casa do chefe e o palácio pequeno', e: 'seguir', d: 'Já começado.' },
              { n: 'A corte que vive', e: 'plano', d: 'O banquete acontecendo, a audiência, os burocratas do palácio.' },
            ] },
            { n: 'As casas do povo', arte: { f: 'g-casas', t: 'foto', a: 'Uma casa do Norte à noite, vista da porta: o fogo no meio e os postes entalhados' }, livro: 'entregue', itens: [
              { n: 'Como cada casa é montada', e: 'pronto', d: 'O fundo diz o povo, o alto diz o ofício, o chão diz a hora.' },
              { n: 'O que a casa sabe', e: 'pronto', d: 'Quem nasceu ali, quem comprou, quem morou antes, e a cama de cada um.' },
              { n: 'As plantas de cada povo', e: 'pronto', d: 'O fogo alto é Roma, a lareira redonda é a Grécia, a cama-altar é o Egito.' },
              { n: 'A parede, a luz e a vista da porta', e: 'pronto' },
              { n: 'As coisas da casa', e: 'pronto', d: 'Do casebre à casa rica: a mesma mão, outra bolsa.' },
              { n: 'O prédio de aluguel', e: 'desenhado' },
              { n: 'O retrato de cada família', e: 'agora', d: 'O sinal do ofício, o prego de cada um e a mesa já estão prontos; o resto vem depois.' },
              { n: 'O dia inteiro da casa', e: 'desenhado' },
            ] },
            { n: 'A lei', arte: { f: 'g-lei', t: 'desenho', a: 'O sol atravessando as grades de uma cela do Egito' }, livro: 'entregue', itens: [
              { n: 'A cadeia', e: 'desenhado' }, { n: 'O quartel', e: 'desenhado' }, { n: 'A torre de vigia', e: 'desenhado' },
              { n: 'O cercado dos cativos', e: 'desenhado' }, { n: 'A palavra na praça', e: 'desenhado' },
            ] },
            { n: 'O porto', arte: { f: 'g-porto', t: 'desenho', a: 'Os navios de olho pintado, enfileirados no cais' }, livro: 'entregue', itens: [
              { n: 'A doca e o cais', e: 'desenhado', d: 'Quem desceu do navio hoje traz as novas, e você ouve.' }, { n: 'O armazém do porto', e: 'desenhado' },
              { n: 'A alfândega', e: 'desenhado' }, { n: 'O estaleiro', e: 'desenhado' },
            ] },
            { n: 'O comércio', arte: { f: 'g-comercio', t: 'foto', a: 'As barracas da feira, com os toldos coloridos' }, itens: [
              { n: 'O mercado e a feira', e: 'plano', d: 'Entre um preço e outro, corre tudo o que se diz na cidade.' }, { n: 'O armazém e o celeiro', e: 'plano' },
              { n: 'O mercado clandestino', e: 'plano' }, { n: 'O mercado de escravos', e: 'plano', d: 'Mostrado como foi, com o caminho da liberdade no centro.' },
              { n: 'A casa de prazer', e: 'plano', d: 'Só adultos, nada explícito.' },
            ] },
            { n: 'As oficinas', arte: { f: 'g-oficinas', t: 'desenho', a: 'O oleiro espreita o fogo do forno' }, itens: [
              { n: 'A forja', e: 'desenhado' }, { n: 'A olaria', e: 'desenhado' }, { n: 'A tecelagem', e: 'desenhado' },
              { n: 'A ourivesaria', e: 'desenhado' }, { n: 'O açougue e a salga', e: 'desenhado' }, { n: 'A casa da seda e as outras oficinas', e: 'desenhado' },
            ] },
            { n: 'A fé e o saber', arte: { f: 'g-fe', t: 'foto', a: 'O templo do Egito ao pôr do sol' }, itens: [
              { n: 'A vida no templo', e: 'plano' }, { n: 'A biblioteca', e: 'plano' }, { n: 'Os banhos', e: 'plano' },
            ] },
            { n: 'O espetáculo', arte: { f: 'g-espetaculo', t: 'foto', a: 'O Coliseu visto de baixo' }, itens: [
              { n: 'O teatro', e: 'plano' }, { n: 'As maravilhas', e: 'plano' }, { n: 'A escola de gladiadores', e: 'plano' },
            ] },
            { n: 'Os que ainda não têm dentro', itens: [
              { n: 'A administração e a coletoria', e: 'plano', d: 'A coletoria é onde se cobram os impostos.' }, { n: 'O estábulo', e: 'plano' },
              { n: 'A boca da mina', e: 'plano' }, { n: 'A casa dos mergulhadores', e: 'plano' },
            ] },
          ] },

        { id: 'taverna2', arte: { t: 'desenho', a: 'A taverna do Norte por dentro: um navio virado, com o fogo no meio' }, nome: 'A taverna, outra vez', patch: 'T', livro: 'entregue',
          frase: 'A casa onde a cidade se encontra, refeita do zero. Ali você bebe, canta, dança, joga e ouve a primeira linha de uma história.',
          partes: [
            { n: 'O lugar', itens: [
              { n: 'O desenho das seis casas', e: 'pronto', d: 'Uma para cada povo, cada uma com a sua obra de arte. O livro está com você.' },
              { n: 'A taverna de cada povo, por fora e por dentro', e: 'desenhado', d: 'A do Norte primeiro: um navio virado, com o fogo no meio.' },
              { n: 'A pobre, a do bairro e a rica', e: 'desenhado', d: 'No porto, vela remendada faz de toldo. Na rua rica, a casa tem os seus músicos.' },
              { n: 'O fogo, a cozinha e a adega', e: 'desenhado' },
            ] },
            { n: 'A noite', itens: [
              { n: 'A noite é de quem já cresceu', e: 'pronto', d: 'Beber, apostar e namorar só depois dos 18 anos. Na guerra e na cadeia, a mesma regra.' },
              { n: 'Beber e cantar', e: 'desenhado', d: 'A canção conta um feito que aconteceu de verdade no seu mundo.' },
              { n: 'A roda de dança', e: 'desenhado', d: 'O meio da sala é livre, e os tambores mandam.' },
              { n: 'A mesa das Tabuletas e a dos dados', e: 'desenhado', d: 'Com plateia e aposta.' },
              { n: 'Conhecer pessoas', e: 'desenhado', d: 'O lugar vago ao lado de alguém, o convite, quem apresenta quem.' },
            ] },
            { n: 'O segredo', itens: [
              { n: 'Os cantos onde se cochicha', e: 'desenhado', d: 'O meio é da festa, o canto é do segredo.' },
              { n: 'O posto de quem trabalha ali', e: 'desenhado', d: 'Pronto para o dia em que você quiser tocar a casa, ou cantar nela.' },
            ] },
          ] },

        { id: 'gente', arte: { t: 'ensaio', a: 'O pai e a filha de corpo inteiro, à luz do fogo: ela com a mão no braço dele' }, nome: 'As pessoas e os bichos', patch: 'G', livro: 'entregue',
          frase: 'Ninguém igual a ninguém. Rosto, pele, cabelo, roupa e andar refeitos do zero, e os bichos junto.',
          partes: [
            { n: 'Os consertos nas pessoas de hoje', itens: [
              { n: 'O andar consertado', e: 'pronto', d: 'O pé não desliza mais no chão.' }, { n: 'A criança com cara de criança', e: 'pronto' },
              { n: 'A pele e o pelo na luz', e: 'pronto', d: 'Deixaram de parecer plástico.' },
              { n: 'Os chapéus e a carga no ombro', e: 'pronto', d: 'O chapéu e a coroa ficam por cima do cabelo.' }, { n: 'O pano que cai e balança', e: 'seguir', d: 'Já começado.' },
            ] },
            { n: 'O pai e a filha', seu_sim: true, itens: [
              { n: 'O barro: rosto, mãos, corpo, roupa e luz', e: 'pronto', d: 'Os dois de corpo inteiro na mesma cena: ela com a mão no braço dele.' },
              { n: 'A pele, o olho, o cabelo e o gesto', e: 'pronto', d: 'Ela olha, ele demora a se virar, e o sorriso começa pelos olhos.' },
              { n: 'Os dois dentro do jogo', e: 'pronto', d: 'Você abriu a cena e disse sim.' },
            ] },
            { n: 'O cavalo', arte: { f: 'cavalo', t: 'ensaio', a: 'O cavalo em barro, no galope' }, itens: [
              { n: 'O corpo em barro e o andar', e: 'pronto', d: 'A página «O cavalo, vivo» já está com você, com a crina, o rabo e o olho novos.' },
              { n: 'O pelo, a cor e a entrada no jogo', e: 'seguir' },
            ] },
            { n: 'O corpo de todos', itens: [{ n: 'Oito corpos, as mãos e os pés, o cão e o lobo', e: 'desenhado' }] },
            { n: 'A cabeça de todos', itens: [{ n: 'Todas as idades, o olho, as expressões, os cabelos', e: 'desenhado' }] },
            { n: 'O primeiro povo inteiro: os romanos', itens: [{ n: 'O jogo passa a usar as pessoas novas', e: 'desenhado' }] },
            { n: 'A vida', itens: [{ n: 'Sessenta gestos, a lágrima, o suor, os bichos da fazenda', e: 'desenhado' }] },
            { n: 'Os outros cinco povos', itens: [{ n: 'A roupa, a pintura e a dança de cada um', e: 'desenhado' }] },
            { n: 'As marcas', itens: [{ n: 'A cicatriz, a velhice, as armaduras, o urso, o elefante e as aves', e: 'desenhado' }] },
            { n: 'O fecho', itens: [{ n: 'O dragão', e: 'desenhado' }] },
          ] },

        { id: 'natureza', arte: { t: 'ensaio', a: 'O convés de um navio na tempestade, com um raio no horizonte' }, nome: 'A natureza sublime', patch: 'N', livro: 'entregue',
          frase: 'O céu, o vento, o mar, a mata e o fogo, lindos e lógicos. O mesmo vento move o capim, a roupa, a vela e a onda.',
          partes: [
            { n: 'A base e a medida', e: 'desenhado' },
            { n: 'A luz', e: 'desenhado', d: 'Nuvens com volume e a sombra delas correndo no chão.' },
            { n: 'A paisagem', e: 'desenhado', d: 'O mar, a praia, os rios, a cachoeira e o carvalho.' },
            { n: 'A força', e: 'desenhado', d: 'A chuva, o raio, o mar bravo e o navio na tempestade.' },
            { n: 'Debaixo', e: 'desenhado', d: 'As cavernas e o fundo da água.' },
            { n: 'O mundo sente', e: 'desenhado', d: 'A tempestade que se vê chegar e o fogo que o vento leva.' },
            { n: 'A costura', e: 'desenhado', d: 'Tudo junto, afinado, com vinte fotografias de prova.' },
          ] },
      ],
    },

    // ————————————————————————————————————————————————————————————————————————————————————————————— III
    {
      id: 'vidas', n: 'III', nome: 'O tempo e as vidas', lema: 'Cada pessoa vira uma história.',
      porque: 'As estações mudam a comida, o preço e o trabalho de todo mundo, e quase todo ofício vive das pessoas: o mestre, o freguês, a multidão. As missões fecham o ato, porque as melhores precisam de gente que lembra, mente e guarda segredo.',
      etapas: [
        { id: 'calendario', arte: { t: 'pintura', a: 'A primavera entre a neve e as flores' }, nome: 'O ano de quatro estações', patch: 'C', livro: 'entregue',
          frase: 'Primavera, verão, outono e inverno mudam a roça, o mar, os bichos e a vida de todo mundo.',
          partes: [
            { n: 'O ano de quatro dias', e: 'plano', d: 'Um dia para cada estação.' },
            { n: 'As estações ligadas', e: 'plano', d: 'O plantio, a colheita, o frio e o mar fechado.' },
            { n: 'A natureza viva', e: 'plano', d: 'As migrações, a hibernação, os ninhos e a câmera de documentário.' },
          ] },
        { id: 'asvidas', arte: { t: 'pintura', a: 'Ariadne segura o fio que atravessa o labirinto' }, nome: 'As Vidas', patch: '23', livro: 'entregue',
          frase: 'A mira é o teto: as pessoas com o comportamento mais realista da história dos videogames. Tão bem feito que parece haver um cérebro de IA dentro de cada uma.',
          partes: [
            { n: 'A memória', e: 'plano', d: 'O que você faz marca a pessoa, e o que é grande ela lembra pela vida inteira.' },
            { n: 'Os laços e a aba de Relacionamentos', e: 'plano', d: 'No estilo do The Sims, com o porquê de cada sentimento.' },
            { n: 'As falas', e: 'plano', d: 'Milhares. Cada uma sabe o que aconteceu, quem está ouvindo e o jeito de quem fala.' },
            { n: 'As emoções', e: 'plano', d: 'Alegria, mágoa, medo e saudade têm causa, levam tempo para passar e aparecem no rosto e no andar.' },
            { n: 'As reações', e: 'plano', d: 'O susto, o olhar torto, o choro no enterro: na hora certa, e cada um do seu jeito.' },
            { n: 'As animações', e: 'plano', d: 'Centenas de gestos: o abraço de reencontro, o cochicho, o empurrão, o consolo.' },
            { n: 'A lógica', e: 'plano', d: 'Cada um age pelo que sabe, e não pelo que o jogo sabe. Se foi enganado, erra.' },
            { n: 'As decisões', e: 'plano', d: 'Cada um quer alguma coisa da vida, faz planos, muda de ideia e tem um porquê.' },
            { n: 'As interações', e: 'plano', d: 'Eles também procuram você: convidam, pedem, cobram e fazem as pazes.' },
            { n: 'A vida que muda', e: 'plano', d: 'O luto, a riqueza, a guerra e o amor mudam quem a pessoa é.' },
            { n: 'O livro das suas vidas', e: 'plano', d: 'Quinhentos anos depois, achar a marca que você deixou.' },
          ] },
        { id: 'grupos', arte: { t: 'pintura', a: 'Três companheiros erguem as canecas' }, nome: 'Os grupos e o conflito', patch: '24', livro: 'entregue',
          frase: 'Ter companheiros, chefiar uma equipe, e um inimigo que faz planos contra você.',
          partes: [
            { n: 'O grupo', e: 'plano', d: 'Companheiros, equipe, tripulação e tropa. Ninguém obedece no automático.' },
            { n: 'O inimigo que age', e: 'plano', d: 'A mentira, o segredo e a chantagem.' },
          ] },
        { id: 'missoes', arte: { t: 'pintura', a: 'O guerreiro de espada na mão, diante do dragão' }, nome: 'As missões', patch: 'M',
          frase: 'A régua é The Witcher 3: missões com história, surpresa, escolha difícil e consequência. E todas nascem do que aconteceu de verdade no mundo.',
          partes: [
            { n: 'O caderno de histórias', e: 'pronto', d: 'Oitenta e cinco ideias, com o que o mundo precisa anotar para cada uma. Doze estão em folhetos.' },
            { n: 'Onde as histórias começam', e: 'plano', d: 'Em qualquer lugar. Um boato na taverna, um aviso na praça, uma batida na porta, um anel na barriga do peixe.' },
            { n: 'O quadro da cidade', e: 'plano', d: 'Na praça: uma cabeça a prêmio, uma criança que sumiu. Cada aviso tem dono, e com ele se fala.' },
            { n: 'Uma porta, várias verdades', e: 'plano', d: 'O procurado pode ser só um bandido. Ou quem se levantou contra a fome. Ou um inimigo do rei.' },
            { n: 'O motivo de verdade', e: 'plano', d: 'Quem pede tem nome, passado e razão. Nenhuma missão sai de um sorteio.' },
            { n: 'O roteiro escrito à mão', e: 'plano', d: 'A história é escrita por nós, cena por cena. O mundo dá o elenco, o lugar e o porquê.' },
            { n: 'A surpresa', e: 'plano', d: 'O que parecia ser não era. E as pistas estavam lá desde o começo.' },
            { n: 'A investigação', e: 'plano', d: 'Pegadas, objetos e testemunhas, que às vezes mentem.' },
            { n: 'A escolha sem lado certo', e: 'plano', d: 'Conversa, luta, moedas, esperteza ou silêncio. Cada caminho leva a um fim.' },
            { n: 'A encenação', e: 'plano', d: 'A câmera de conversa, o rosto e os gestos de quem fala, sem parar o jogo.' },
            { n: 'O eco', e: 'plano', d: 'Dias ou anos depois, alguém agradece, cobra ou se vinga.' },
          ] },
      ],
    },

    // ————————————————————————————————————————————————————————————————————————————————————————————— IV
    {
      id: 'primeiros', n: 'IV', nome: 'Os primeiros ofícios', lema: 'O dia em que você escolhe do que viver.',
      porque: 'A pesca é o ofício mais simples: o que funcionar nela vai servir para todos os outros. O taverneiro é o contrário dela, e tira a prova.',
      etapas: [
        { id: 'pesca', arte: { t: 'pintura', a: 'O sábio vestido de peixe saindo do mar' }, nome: 'A pesca, o primeiro ofício', patch: '25', livro: 'entregue',
          frase: 'Ler a água, lançar, esperar, fisgar e lutar com o peixe. O que nascer aqui serve a todos os outros ofícios.',
          partes: [
            { n: 'O que todo ofício tem', e: 'plano', d: 'A prática, as técnicas, os títulos e os recordes.' },
            { n: 'O mestre e o aprendiz', e: 'plano' },
            { n: 'Vender com as próprias mãos', e: 'plano' },
            { n: 'A pesca do rio e do lago', e: 'plano', d: 'Doze espécies e a lenda do Velho do Lago.' },
          ] },
        { id: 'barcos', arte: { t: 'pintura', a: 'O barqueiro na canoa, à noite' }, nome: 'Os barcos pequenos', patch: '26', livro: 'entregue',
          frase: 'Entrar na canoa, remar, sentir o vento na vela e a maré, e pescar no mar.',
          partes: [
            { n: 'A canoa, a jangada e o barco a remo', e: 'plano' },
            { n: 'O vento, a corrente e a maré', e: 'plano' },
            { n: 'A pesca na costa', e: 'plano' },
            { n: 'O mergulho', e: 'plano', d: 'O recife, a pérola e o tubarão.' },
            { n: 'A salga e o mercado do peixe', e: 'plano' },
          ] },
        { id: 'cozinha', arte: { t: 'pintura', a: 'A taverneira serve a cerveja do jarro' }, nome: 'A cozinha, o taverneiro e as vozes', patch: '27', livro: 'entregue',
          frase: 'Cozinhar as receitas de cada povo e tocar a sua própria taverna. E as pessoas ganham voz.',
          partes: [
            { n: 'A cozinha de cada povo', e: 'plano', d: 'Receitas de verdade e combinação livre.' },
            { n: 'O taverneiro, o segundo ofício', e: 'plano' },
            { n: 'As vozes', e: 'plano', d: 'Vozes nas falas curtas, e murmúrios de cada povo nas outras.' },
            { n: 'A primeira hora do jogo refeita', e: 'plano' },
          ] },
        { id: 'saber', arte: { t: 'pintura', a: 'O deus da escrita com a pena e a paleta' }, nome: 'O saber', patch: 'Sa', livro: 'entregue',
          frase: 'São 187 descobertas em seis eras. Cada uma tem quem descobriu e por quê, e pode se perder.',
          partes: [
            { n: 'As 187 descobertas, à vista no mundo', e: 'plano', d: 'O guindaste no cais, o arado no campo, a bússola na mão.' },
            { n: 'O saber que se ganha e se perde', e: 'plano' },
            { n: 'Descobrir com o corpo', e: 'plano', d: 'Observar, medir, misturar e demonstrar.' },
            { n: 'A escola, o observatório e o patrono', e: 'plano' },
          ] },
      ],
    },

    // ————————————————————————————————————————————————————————————————————————————————————————————— V
    {
      id: 'maos', n: 'V', nome: 'Quem tira e quem faz', lema: 'Da terra, da mata e da mina até a mão do artesão.',
      porque: 'Primeiro quem tira da natureza, depois quem transforma. A escalada vem antes da mata e da mina porque a árvore e o poço precisam dela.',
      etapas: [
        { id: 'terra', arte: { t: 'pintura', a: 'A deusa do milho no meio da roça' }, nome: 'A terra', patch: '28',
          frase: 'Plantar, colher e criar bichos. É a vida da maior parte do povo.',
          partes: [
            { n: 'A lavoura', e: 'plano' }, { n: 'A criação', e: 'plano' },
            { n: 'O padeiro, o açougueiro e o queijeiro', e: 'plano' },
          ] },
        { id: 'escalada', arte: { t: 'pintura', a: 'O esquilo que sobe e desce a árvore do mundo' }, nome: 'A escalada', patch: '29', livro: 'entregue',
          frase: 'O corpo na parede: a pedra que você vê é a pedra que segura. Serve à mata, à mina, à guerra e ao ladrão.',
          partes: [
            { n: 'O corpo na parede', e: 'plano' }, { n: 'A rocha que diz', e: 'plano' }, { n: 'A corda', e: 'plano' },
            { n: 'O mundo inteiro escala', e: 'plano' }, { n: 'As ferramentas', e: 'plano' },
          ] },
        { id: 'mata', arte: { t: 'pintura', a: 'O guardião da floresta de cedros' }, nome: 'A mata', patch: '30', livro: 'entregue',
          frase: 'Entrar na mata fechada, perder o rumo, abrir trilha. E a fera que lê você.',
          partes: [
            { n: 'A mata que pesa', e: 'plano', d: 'O passo, a vista, o rumo, a trilha que o mato fecha.' },
            { n: 'O mateiro', e: 'plano' }, { n: 'O caçador', e: 'plano' },
            { n: 'O lenhador e o ervanário', e: 'plano' }, { n: 'O mel e os ninhos do alto', e: 'plano' },
          ] },
        { id: 'mina', arte: { t: 'pintura', a: 'O senhor debaixo da terra, com a chave e as pedras' }, nome: 'O subterrâneo e a mina', patch: '31', livro: 'entregue',
          frase: 'Descer com uma lamparina, seguir o veio, escorar o teto e voltar vivo.',
          partes: [
            { n: 'O escuro, o ar e a água', e: 'plano' }, { n: 'O mineiro', e: 'plano' },
            { n: 'As pedras e o garimpo', e: 'plano' },
            { n: 'O passado enterrado', e: 'plano', d: 'Os povos antigos e os tesouros que o tempo cobriu.' },
          ] },
        { id: 'oficina', arte: { t: 'pintura', a: 'O ferreiro diante da fornalha' }, nome: 'A oficina', patch: '32',
          frase: 'Fazer com as próprias mãos a espada, o vaso, o pano e a casa.',
          partes: [
            { n: 'O ferreiro e o armeiro', e: 'plano' }, { n: 'O oleiro e o tecelão', e: 'plano' },
            { n: 'O carpinteiro e o marceneiro', e: 'plano' }, { n: 'Construir pedra a pedra', e: 'plano' },
          ] },
      ],
    },

    // ————————————————————————————————————————————————————————————————————————————————————————————— VI
    {
      id: 'sangue', n: 'VI', nome: 'Quem luta, rouba e navega', lema: 'Sangue, sombra e mar.',
      porque: 'A espada, a corda e a madeira já têm quem as faça. Agora têm para que servir.',
      etapas: [
        { id: 'arena', arte: { t: 'pintura', a: 'O gladiador de elmo e escudo na areia' }, nome: 'A arena e a guerra', patch: '33', livro: 'entregue',
          frase: 'O combate profundo, a multidão gritando, a areia que guarda a luta.',
          partes: [
            { n: 'O combate profundo', e: 'plano' }, { n: 'O gladiador', e: 'plano' },
            { n: 'O guerreiro, o mercenário e o campeão', e: 'plano' }, { n: 'A escada no muro do cerco', e: 'plano' },
          ] },
        { id: 'sombra', arte: { t: 'pintura', a: 'A deusa da justiça com a balança' }, nome: 'A sombra e a lei', patch: '34', livro: 'entregue',
          frase: 'De um lado o ladrão, o espião e o assassino. Do outro, o fiscal, o juiz e o carrasco.',
          partes: [
            { n: 'O ladrão, o espião e o contrabandista', e: 'plano' },
            { n: 'O fiscal', e: 'plano', d: 'O jogo de achar a mentira.' },
            { n: 'O preso e o juiz', e: 'plano' }, { n: 'O carrasco', e: 'plano' },
          ] },
        { id: 'navio', arte: { t: 'pintura', a: 'O navio de cabeça de dragão, com os escudos na borda' }, nome: 'O porto e o navio por dentro', patch: '35', livro: 'entregue',
          frase: 'Subir a bordo, sentir o chão balançar e achar trabalho no cais.',
          partes: [
            { n: 'O navio por dentro', e: 'plano' }, { n: 'O porto e a tábua dos navios', e: 'plano' },
            { n: 'O estivador', e: 'plano' }, { n: 'O marinheiro e o remador', e: 'plano' },
          ] },
        { id: 'batalha', arte: { t: 'pintura', a: 'O capitão amarrado ao mastro, entre as sereias' }, nome: 'A viagem e a batalha no mar', patch: '36', livro: 'entregue',
          frase: 'Dias no mar, navegar pelas estrelas, abordar, naufragar e virar pirata.',
          partes: [
            { n: 'Os dias no mar', e: 'plano' }, { n: 'A batalha', e: 'plano' }, { n: 'O pirata', e: 'plano' },
            { n: 'O navegador', e: 'plano' }, { n: 'O remador acorrentado e o capataz', e: 'plano' },
          ] },
      ],
    },

    // ————————————————————————————————————————————————————————————————————————————————————————————— VII
    {
      id: 'topo', n: 'VII', nome: 'Quem troca, reza, canta e governa', lema: 'O topo da escada.',
      porque: 'O mercador, o sacerdote, o artista e o rei dependem de todo o resto. Por isso vêm no fim.',
      etapas: [
        { id: 'comercio', arte: { t: 'pintura', a: 'O deus dos mercadores tocando o gado' }, nome: 'O comércio', patch: '37',
          frase: 'Levar o que sobra numa cidade para onde falta, por terra e por mar.',
          partes: [{ n: 'O mercador', e: 'plano' }, { n: 'O caravaneiro', e: 'plano' }, { n: 'O correio', e: 'plano' }] },
        { id: 'fe', arte: { t: 'pintura', a: 'A sacerdotisa do oráculo entre a fumaça e a serpente' }, nome: 'A fé, o saber e o passado', patch: '38', livro: 'entregue',
          frase: 'Rezar, curar, estudar o céu e desenterrar o que o próprio mundo esqueceu.',
          partes: [
            { n: 'O sacerdote, o oráculo e o curandeiro', e: 'plano' },
            { n: 'Os seis ofícios do saber', e: 'plano', d: 'Do filósofo ao alquimista.' },
            { n: 'O arqueólogo, o caçador de tesouros e o saqueador', e: 'plano' },
          ] },
        { id: 'arte', arte: { t: 'pintura', a: 'O músico com a lira, no carro do sol' }, nome: 'A arte', patch: '39', livro: 'entregue',
          frase: 'Cantar as histórias verdadeiras do mundo e ver o mundo mudar por causa delas.',
          partes: [
            { n: 'O bardo', e: 'plano' }, { n: 'O músico e o ator', e: 'plano' },
            { n: 'O pintor e o escultor', e: 'plano' }, { n: 'O auriga e o atleta', e: 'plano', d: 'O auriga é o piloto de biga.' },
          ] },
        { id: 'tabuletas', arte: { t: 'pintura', a: 'A mão que segura a primeira tabuleta' }, nome: 'As Tabuletas no mundo', patch: '39b', livro: 'entregue',
          frase: 'As cartas viram coisa do mundo: feitas, roubadas, herdadas e únicas. Hoje você já joga a versão avulsa.',
          partes: [
            { n: 'A coleção: as raras, as douradas e as únicas', e: 'plano' },
            { n: 'O tabulista', e: 'plano', d: 'O 86º ofício, ideia sua.' },
            { n: 'Os torneios, do bairro ao mundo', e: 'plano' },
          ] },
        { id: 'poder', arte: { t: 'pintura', a: 'O triunfo: o carro, os cavalos brancos e a coroa' }, nome: 'O poder', patch: '40', livro: 'entregue',
          frase: 'Governar: as leis, o tesouro, a guerra, a corte e o que fica do seu nome.',
          partes: [
            { n: 'Ser rei, cônsul, imperador ou porta-voz', e: 'plano' },
            { n: 'O conselho, as leis e o tesouro', e: 'plano' },
            { n: 'O conselheiro, o embaixador e o agitador', e: 'plano' },
          ] },
      ],
    },

    // ————————————————————————————————————————————————————————————————————————————————————————————— VIII
    {
      id: 'grande', n: 'VIII', nome: 'O mundo grande', lema: 'Dias de viagem pela frente.',
      porque: 'O chão grande espera o seu PC novo. Até lá, tudo já é feito pensando nele.',
      etapas: [
        { id: 'mundogrande', arte: { t: 'pintura', a: 'O gigante que carrega o céu nas costas' }, nome: 'O mundo grande', patch: '41', livro: 'entregue',
          frase: 'Mapas tão grandes que atravessar leva dias. Entra quando o seu PC novo chegar, e pode vir antes.',
          partes: [
            { n: 'Os mapas de dias', e: 'plano', d: 'Com 2 e 5 quilômetros de lado.' },
            { n: 'As montanhas grandes', e: 'plano', d: 'De 500 a 1.000 metros.' },
            { n: 'A viagem que vale a pena', e: 'plano' },
          ] },
        { id: 'montanha', arte: { t: 'pintura', a: 'A caçadora de esquis descendo a neve' }, nome: 'A montanha', patch: '42', livro: 'entregue',
          frase: 'Uma expedição de dias para o alto: o ar fino, o frio, a tempestade e o cume com o seu nome.',
          partes: [
            { n: 'A expedição', e: 'plano' }, { n: 'A altura e o frio', e: 'plano' },
            { n: 'O tempo e os perigos', e: 'plano' }, { n: 'O cume e as lendas', e: 'plano' },
            { n: 'Os ofícios das alturas', e: 'plano' },
          ] },
      ],
    },
  ],

  horizonte: {
    nome: 'As eras', livro: 'entregue', arte: { f: 'eras', t: 'pintura', a: 'Mãos de todos os povos em volta da tábua do destino' },
    frase: 'Muito lá na frente: a pólvora, as máquinas, a eletricidade e o futuro que sair das escolhas do seu mundo.',
  },

  // os 85 ofícios aprovados (planos/oficios.md §6), cada um com a etapa em que entra (planos/roteiro.md §3): o ato sai dela
  oficios: {
    familias: [
      { n: 'O mar', lista: [['Pescador', 1, 'pesca'], ['Mergulhador', 0, 'barcos'], ['Navegador', 1, 'batalha'], ['Marinheiro', 0, 'navio'], ['Construtor naval', 0], ['Estivador', 1, 'navio'], ['Remador de galé', 1, 'navio'], ['Pirata', 1, 'batalha']] },
      { n: 'A terra', lista: [['Agricultor', 0, 'terra'], ['Vinhateiro', 0, 'terra'], ['Apicultor', 0, 'terra'], ['Pastor', 0, 'terra'], ['Criador de cavalos', 0, 'terra']] },
      { n: 'A cozinha', lista: [['Cozinheiro', 0, 'cozinha'], ['Padeiro', 0, 'terra'], ['Açougueiro', 0, 'terra']] },
      { n: 'A mata', lista: [['Mateiro', 1, 'mata'], ['Caçador', 1, 'mata'], ['Falcoeiro', 0, 'mata'], ['Ervanário', 0, 'mata'], ['Lenhador', 0, 'mata']] },
      { n: 'As alturas', lista: [['Guia de montanha', 0, 'montanha'], ['Coletor das alturas', 0, 'montanha']] },
      { n: 'O subterrâneo', lista: [['Mineiro', 1, 'mina'], ['Garimpeiro', 0, 'mina'], ['Explorador de cavernas', 0]] },
      { n: 'A descoberta e a estrada', lista: [['Explorador', 0], ['Correio', 0, 'comercio']] },
      { n: 'O passado', lista: [['Arqueólogo', 1, 'fe'], ['Caçador de tesouros', 1, 'fe'], ['Saqueador de túmulos', 1, 'fe']] },
      { n: 'A oficina', lista: [['Ferreiro', 0, 'oficina'], ['Armeiro', 0, 'oficina'], ['Ourives', 0, 'oficina'], ['Oleiro', 0, 'oficina'], ['Tecelão', 0, 'oficina'], ['Alfaiate', 0, 'oficina'], ['Coureiro', 0, 'oficina'], ['Carpinteiro', 0, 'oficina'], ['Cordoeiro', 0, 'oficina'], ['Vidreiro', 0, 'oficina'], ['Construtor', 0, 'oficina']] },
      { n: 'A luta', lista: [['Soldado', 0, 'arena'], ['Cavaleiro', 0, 'arena'], ['Mercenário', 0, 'arena'], ['Comandante', 0, 'arena'], ['Gladiador', 1, 'arena'], ['Guarda', 0, 'arena'], ['Caçador de recompensas', 0, 'arena'], ['Capataz', 1, 'batalha']] },
      { n: 'A sombra', lista: [['Ladrão', 0, 'sombra'], ['Salteador', 0, 'sombra'], ['Contrabandista', 0, 'sombra'], ['Falsificador', 0, 'sombra'], ['Espião', 0, 'sombra'], ['Assassino', 0, 'sombra']] },
      { n: 'O comércio', lista: [['Taverneiro', 1, 'cozinha'], ['Mercador', 0, 'comercio'], ['Caravaneiro', 0, 'comercio'], ['Banqueiro', 0, 'comercio']] },
      { n: 'A fé e o saber', lista: [['Sacerdote', 0, 'fe'], ['Oráculo', 0, 'fe'], ['Monge', 0, 'fe'], ['Escriba', 0, 'fe'], ['Curandeiro', 0, 'fe'], ['Filósofo', 0, 'fe'], ['Astrônomo', 0, 'fe'], ['Engenheiro', 0, 'fe'], ['Médico', 0, 'fe'], ['Naturalista', 0, 'fe'], ['Alquimista', 0, 'fe']] },
      { n: 'A arte', lista: [['Bardo', 1, 'arte'], ['Músico', 0, 'arte'], ['Ator', 0, 'arte'], ['Pintor', 0, 'arte'], ['Escultor', 0, 'arte'], ['Auriga (piloto de biga)', 0, 'arte'], ['Atleta', 0, 'arte']] },
      { n: 'O poder', lista: [['Quem governa', 1, 'poder'], ['Conselheiro', 0, 'poder'], ['Juiz', 1, 'sombra'], ['Carrasco', 1, 'sombra'], ['Embaixador', 0, 'poder'], ['Agitador', 0, 'poder'], ['Fiscal', 1, 'sombra']] },
    ],
    extra: { n: 'Tabulista', d: 'O 86º ofício, ideia sua: viver de jogar Tabuletas.' },
    condicoes: ['Galeote (preso no remo)', 'Escravo da mina', 'Gladiador escravo', 'Cativo e preso', 'Servo', 'Mendigo', 'Exilado', 'Foragido', 'Náufrago', 'Perdido', 'Órfão, criança, ancião', 'Viúvo', 'Herdeiro'],
  },

  // do mais novo ao mais antigo; q: a hora (UTC) ou só o dia
  historia: [
    { q: '2026-12-29T23:03:41Z', n: 'Versão 33.2: o que a porta conta', d: 'Festa, nascimento e luto à vista de quem passa. E os brinquedos no chão.' },
    { q: '2026-12-29T22:34:22Z', n: 'Versão 33.1: a mesa que espera', d: 'Uma tigela por pessoa. E de dia o chão da casa fica livre.' },
    { q: '2026-12-29T21:38:41Z', n: 'Versão 33: o prego vazio', d: 'De dia entra o dia. Na parede fica a marca da ferramenta de quem saiu.' },
    { q: '2026-12-29T20:41:15Z', n: 'Versão 32.9: o sinal do ofício', d: 'A parede de cada casa diz de que se vive nela.' },
    { q: '2026-12-29T19:55:14Z', n: 'Versão 32.8: a esteira de junco', d: 'O junco trançado, a madeira à luz do fogo, a casa que abre pronta.' },
    { q: '2026-12-29T19:20:25Z', n: 'Versão 32.7: as marcas de cada família', d: 'As mãos na parede, a altura das crianças na porta, a fuligem de cada fogo.' },
    { q: '2026-12-29T18:36:02Z', n: 'Versão 32.6: o fogo de cada casa', d: 'O pano de cada povo na parede, a palha com desenho de verdade e a brasa nos fogões.' },
    { q: '2026-12-29T17:33:32Z', n: 'Versão 32.5: as casas de cada povo', d: 'Cada povo com a sua planta, os seus móveis e a marca da família. E quem ainda não cresceu, fora da guerra e da aposta.' },
    { q: '2026-12-29T15:18:41Z', n: 'Versão 32.4: o pai e a filha', d: 'As duas primeiras pessoas novas estão dentro do jogo. E os palácios mostram o que a cidade guardou.' },
    { q: '2026-12-29T11:44:43Z', n: 'Versão 32.3: o que a casa sabe', d: 'Cada casa lembra quem nasceu ali e quem morou antes. A abertura se acende, e o jogo ficou mais leve de baixar.' },
    { q: '2026-12-29T08:57:00Z', n: 'A régua subiu outra vez, a seu pedido', d: 'Todo prédio no padrão dos seis palácios. A taverna vai ser refeita do zero.' },
    { q: '2026-12-29T08:44:19Z', n: 'Versão 32.2: as primeiras cidades', d: 'O palácio do sexto povo por dentro, e o jogo que mostra a primeira sala antes de acabar de baixar.' },
    { q: '2026-12-29T07:38:00Z', n: 'Versão 32.1: a porta dos seis tronos', d: 'O jogo abre com os seis tronos, o dinheiro vira no dedo e o chapéu fica por cima do cabelo.' },
    { q: '2026-12-29T04:29:00Z', n: 'A régua subiu, a seu pedido', d: 'As pessoas mais realistas da história dos videogames, e as missões no nível do The Witcher 3, agora com uma etapa só delas.' },
    { q: '2026-12-28T23:19:00Z', n: 'O cavalo, vivo', d: 'A página do cavalo em barro andando, trotando e galopando.' },
    { q: '2026-12-28T17:01:00Z', n: 'Versão 32: o dinheiro tem rosto', d: 'A moeda com o rosto de quem governa, todo mundo entrando e saindo pela porta, a luz nova na pele das pessoas.' },
    { q: '2026-12-28T07:22:00Z', n: 'Versão 31: Roma, o Norte e os astecas', d: 'O palácio por dentro desses três povos, e o som de cada sala.' },
    { q: '2026-12-24T10:07:00Z', n: 'Versão 30: a Grécia e o Egito', d: 'O banquete, o gabinete, o tesouro e o quarto dos dois primeiros povos.' },
    { q: '2026-12-24T07:43:00Z', n: 'As Tabuletas avulsas', d: 'O jogo de cartas para você se divertir enquanto o jogo grande cresce.' },
    { q: '2026-12-23T21:28:00Z', n: 'Versão 29: o dinheiro à vista', d: 'A sua bolsa na tela.' },
    { q: '2026-12-23T13:32:00Z', n: 'Versão 28: os seis palácios', d: 'A arte de cada povo, o mapa de verdade e o andar consertado.' },
    { q: '2026-12-23T03:52:00Z', n: 'Versão 27: o passeio', d: 'Visitar os palácios por dentro.' },
    { q: '2026-11-24', n: 'A taverna', d: 'O primeiro prédio com vida dentro.' },
    { q: '2026-11-21', n: 'Os livros dos ofícios', d: 'O roteiro inteiro, escrito e aprovado por você.' },
    { q: '2026-11-18', n: 'A sociedade', d: 'A índole, os amores e os segredos de cada pessoa.' },
    { q: '2026-11-11', n: 'Os monumentos', d: 'Templos, palácios e maravilhas do tamanho certo.' },
    { q: '2026-10-13', n: 'Descer ao mundo', d: 'O primeiro passo em 3D, no corpo de uma pessoa.' },
    { q: '2026-09-28', n: 'O primeiro dia', d: 'O mundo visto do alto, com você de deus.' },
  ],

  // o que só o dono pode fazer; nada para por causa disto
  so_voce: [
    { n: 'Medir o seu PC', d: 'Abra o jogo no PC e siga: Mundos prontos, A vitrine, Visitar por dentro, Medir. Tire uma foto do resultado: ela me diz quanta qualidade o seu PC aguenta.', toque: 'Abrir o jogo', link: 'https://claude.ai/artifact/UQMozpnZA5U6o4vRE82p22' },
    { n: 'Vetar o que não gostar', d: 'Os livros das tavernas, das casas, do porto e da lei estão na nossa conversa, em PDF. Sem veto, vale o que eu recomendei.', toque: 'Ver o que está desenhado', link: '#etapa-predios' },
  ],

  leis: [
    { n: 'Nada vem do nada', d: 'Toda coisa feita gasta um material que veio de algum lugar do mundo.' },
    { n: 'Tudo condiz com o lugar', d: 'A mesma mão, outra bolsa: palácio é palácio, casebre é casebre.' },
    { n: 'A régua são os seis palácios', d: 'Todo prédio é feito com o mesmo capricho, do casebre à taverna.' },
    { n: 'Nenhuma IA dentro do jogo', d: 'O cérebro de cada pessoa é feito de regras, escritas por nós. A meta é que ninguém perceba.' },
    { n: 'O alvo é o PC', d: 'E o celular continua funcionando.' },
  ],
};
