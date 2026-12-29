# Os planos — o caderno do que vem

Aqui ficam as ideias e os planos do dono para o futuro do jogo, organizados para qualquer conversa nova achar. **Leia este
índice antes de planejar ou de começar um patch.** Ideia nova do dono entra aqui (num arquivo do assunto, com a data), e o
que for feito sai da lista «a fazer» com o commit que fez.

## O roteiro

**A ordem de fazer está em [`roteiro.md`](roteiro.md)** (a linha do brainstorm, a lógica da ordem e os patches de 23 a 42). A
ordem em que o dono pede os PDFs é a do que ele acha divertido de ler; a de fazer é a do roteiro.

| Patch | O quê |
|---|---|
| **antes de tudo** | **Os interiores 2.0** — o piloto da taverna, depois as outras ondas (aprovado, 23/11/2026) |
| logo depois dos palácios | **G — A gente e os bichos sublimes** (o rework completo das pessoas e dos animais: a escultura, a pele, o cabelo, a roupa, o andar, os gestos; o pedido de 23/12/2026) |
| depois do G | **N — A natureza sublime** (o céu, a tempestade, o vento, o mar, a praia, os rios, a mata, a terra, as cavernas, o fogo — lindos e lógicos; o pedido de 23/12/2026) |
| antes do 23 | **O calendário** — o ano de quatro estações e a natureza viva (aprovado; três ondas) |
| 23 | As Vidas (a memória, os laços, a aba de Relacionamentos, a voz, as animações, as missões; a memória do mundo e o livro das vidas) |
| 24 | Os grupos e o conflito (os companheiros, as equipes, as tripulações, as tropas; o inimigo que age) |
| depois do 24 | **M — As missões** (escritas à mão, com elenco do mundo; a régua é The Witcher 3; o pedido de 29/12/2026) |
| 25 | A fundação dos ofícios e a Pesca de água doce |
| 26 | Os barcos pequenos e a Pesca inteira |
| 27 | O acabamento, o molde afinado, a cozinha e o taverneiro (o segundo ofício) |
| Sa | **O saber** (a base da descoberta, antes da terra) |
| 28 a 32 | A terra, **a escalada**, a mata, o subterrâneo e a mina, a oficina |
| 33 a 36 | A arena e a guerra, a sombra e a lei (o juiz), o porto e o navio por dentro, a viagem e a batalha no mar |
| 37 a 40 | O comércio, a fé, o saber e o passado, a arte, o poder |
| 41 e 42 | **O mundo grande** (quando o PC novo chegar) e **a montanha** de dias |

## O mapa do jogo, a página do dono (pedido de 29/12/2026)

«Eu queria ver o projeto todo. Onde a gente está, qual o caminho. Aí a gente vai sempre atualizando esse roadmap, conforme for avançando. É só para
me manter atualizado, informado, para não ficar perdido. Acho que é importante para estruturar o projeto.»

A página é um formigueiro cortado ao meio: as etapas do jogo em camadas de terra, do que já está no ar até o que ainda vem, com uma formiga por mão
que trabalha agora. Mora em `roadmap/`; os fatos dela estão num arquivo só, `roadmap/dados.js`, e nada mais se escreve à mão. **A cada marco** — uma
versão no ar, uma etapa ou uma parte que começa ou acaba, uma mão que entrega, uma ideia nova do dono — muda-se o `dados.js`, roda-se
`node planos/roadmap/confere.js` (a página contra o `roteiro.md` e o `oficios.md`) e atualiza-se a página do dono. O passo a passo: `roadmap/LEIA.md`.

## A ordem do dono em vigor (28/12/2026)

«Não é para economizar token, não é para diminuir o nível, não é para ficar medíocre. É só uma maneira otimizada e mais inteligente de não
desperdiçar inteligência… Eu quero a tecnologia de ponta… Eu quero meu jogo com nível soberano. Acima de jogos AAA. Uma qualidade brutal, uma
qualidade incrível, fantástica, que deixe as pessoas boquiabertas com o nível que a gente está alcançando.»

Na prática: (1) a qualidade do jogo é o teto que o ofício permite, em cada aspecto, e nada se corta por custo de trabalho; (2) quem orquestra
dosa o esforço de cada mão pela natureza da tarefa — o máximo onde há arquitetura, algoritmo, modelagem, arte, jogabilidade; menos só onde o mesmo
resultado sai com menos —; (3) poucas frentes de cada vez, acabadas e entregues, antes de abrir outras (em 24/12 uma semana inteira de trabalho
foi gasta em quarenta horas com vinte frentes abertas, e quase todas pararam a meio); (4) **as Tabuletas avulsas estão prontas** («eu tô jogando
aqui, ficou muito bom»): nada mais se gasta com elas por agora — todo o esforço vai para o jogo principal.

## Onde estamos (a versão 32.5)

- **Pronto e no jogo:** a taverna (o piloto); as fundações dos interiores (o kit da planta, a luz de cada povo, os pacotes de modelos, a barra do
  lugar, **a bolsa** — o dinheiro do corpo à vista —, **o linho do Egito e o algodão dos astecas**, **os postos de cada ofício**); os seis palácios e
  os templos vestidos (a vitrine), com a luz nova, o passeio, a noite, a primeira vista e o ▶ Filme; **o palácio vivido** — o banquete, o gabinete, o
  tesouro, o aposento, a família, os hóspedes — dos seis povos; o som das salas; o mapa de verdade; o amor
  só de gente crescida.
- **O que a versão 32 trouxe:** **a moeda de cada povo** (o dinheiro tem nome, peso e, onde se cunha, o rosto de quem governa; vê-se no pote da casa,
  no bolso e no diário); **o mundo pela porta** (ninguém aparece nem some dentro de uma casa: entra-se e sai-se a pé, e cada porta sabe de quem é);
  **a luz na gente** (a pele e o pelo deixam de ser plástico, a criança tem cara de criança); a escada das distâncias, a fila do quadro e o medidor da
  placa (o jogo sabe quanto custa cada parte do que mostra); **a medida** (um botão na vitrine que diz o que cabe em quem joga); a tela do corpo no
  celular, com sinais desenhados; a carga que pousa no ombro e não dentro da cabeça; a taverna que não fica sem cerveja.
- **O que a 32.1 trouxe:** **a abertura do jogo** (seis salas do trono lado a lado, o dia a virar noite numa onda que atravessa os seis povos, e cada
  trono é uma porta: toca-se nele e a fotografia vira o lugar de verdade); **a moeda viva** (metal batido, em relevo de verdade, que se vira no dedo —
  de um lado o rosto de quem governa, do outro o que aquele povo fez); o dinheiro que chega a todo povo que sabe o que é uma moeda; os chapéus, os
  lenços e as coroas por cima do cabelo, com a trança inteira; a carga bem posta no ombro; o motor das casas do povo (o que se vê da porta é pensado
  como um quadro, as esteiras da noite, a escada que dá a volta, o telhado que se abre para a câmara); a borda limpa do ouro; as paredes lisas sem
  listras; o fogo da qualidade do celular com a cor do fogo da qualidade alta.
- **O que a 32.2 trouxe:** **o palácio vivido das primeiras cidades**, o sexto e último (nove salas: o banquete com a parede inteira de taças e o polvo
  na gruta, o gabinete dos papiros, o tesouro, o quarto dos golfinhos, a galeria da família com os lírios, os filhos, os hóspedes); **a página que chega
  antes do jogo** (a primeira sala do trono aparece em um ou dois segundos, e o resto baixa por trás dela); a sombra fina de cada chama e a galeria
  da família clara de dia nos seis povos.
- **O que a 32.3 trouxe:** **o que a casa sabe** (de quem é cada cômodo e cada cama, quem nasceu ali, quem comprou, quem morou antes, a altura das
  crianças no batente; a família dorme junta, e nenhum menor divide a cama com um adulto que não é do seu sangue; a casa pobre continua pobre e a
  rica continua rica pelo que dura nela, e não pelo que se comprou ontem); a abertura que se põe a arder (o fogo da fotografia pega e se mexe);
  a moeda que acena sem se rasgar; **os mundos prontos apertados** (a página pesa trinta megabytes a menos).
- **O que a 32.4 trouxe:** **o pai e a filha dentro do jogo** (a primeira gente nova, no salão do palácio grego ao fogo e na rua ao meio-dia, com a
  vida do rosto e das mãos; `#gente-nova` leva direto à cena; o dono viu e disse sim no mesmo dia: «Ficou lindo… Ficou incrível, cara. Parabéns»); **a decoração com causa dos palácios** (o tesouro, as
  armas, a despensa e a mesa mostram o que o livro da cidade guarda, a guirlanda só pende em dia de festa e o pano escuro no luto); **a luz que se
  compra** (o óleo de peixe, o sebo, o chifre, o ocote e o copal: cada taverna acende o que o seu povo sabe fazer); a página dos **doze folhetos de
  cordel** com as histórias do caderno.
- **O que a 32.5 trouxe:** **as casas de cada povo** (da porta vê-se de quem é: o fogão alto com o altar pintado de Roma, a lareira redonda da
  Grécia, a cama-altar do Egito, as três pedras do fogo dos astecas, o fogo comprido do Norte entre os postes entalhados, o banco e a parede das
  mãos das primeiras cidades; a pobre e a rica saem da mesma mão e de outra bolsa; a esteira que se abre de noite, o esconderijo do dinheiro, o
  canto de quem tem ofício; a pintura de cada povo na parede, o teto visto de baixo, a marca da família no batente), e a **«Casa do povo»** no
  passeio da vitrine, vista da porta à noitinha; **a regra dos dezoito** (quem ainda não cresceu fica fora da guerra, da cela, do cativeiro, da
  bebida e da aposta); a lamparina que só arde onde há alguém acordado; o taverneiro da casa às escuras que vai buscar a luz.
- **Nas mãos agora:** o segundo passo das paredes e da luz das casas (a B4). O desenho das seis tavernas e o livro delas estão prontos, com o dono. O
  retrato do dia, parte a parte, está no `roadmap/dados.js` (a página do dono).
- **A seguir, com o pedido escrito:** a casa de aluguel (a B3), o retrato e a vida das casas (a B6 e a B7); a taverna do Norte, a primeira das seis
  (`interiores-3-onda-t.md`); o cavalo dentro do jogo (o pelo, o potro, os hábitos); o templo egípcio por
  dentro, «do branco ao escuro»; a cozinha, a guarda e o serviço dos palácios; a casa do chefe e o paço; o pano que cai; o assento de verdade; as cores do
  pano (`as-cores.md`). As ondas de verdade do patch G estão livres: o dono disse sim ao pai e à filha em 29/12/2026; começam pelo segundo tempo do contrato (`gente-e-bichos-contrato.md` §10).
- **Desenhado e à espera de vez:** a lei (a onda C, com o livro já nas mãos do dono), o porto (D, idem) e as oficinas (F). Por desenhar: o comércio
  (E), a fé e o saber (G), o espetáculo (H), os prédios sem interior (I).
- **Depois:** G → N → o calendário → o 23.

**A direção de arte está decidida** (o dono, 23/12/2026, vendo o filme dos seis palácios: «Essa é a direção de arte que eu quero. Essa é a
direção do projeto»): a arte dos palácios é a medida de tudo o que vem — `../arte/BIBLIA.md` §1, o ponto 8; D-1217.
**E tudo condiz com o lugar** (o dono, no mesmo dia): a qualidade é a mesma em todo prédio, o luxo não — o casebre é de casebre, o porto pobre é
de porto pobre, e só se vê o material que a cidade tem. A régua: [`interiores-3.md`](interiores-3.md) §4.4; D-1226.

## Os arquivos

- [`roteiro.md`](roteiro.md) — o roteiro: a linha do brainstorm e a ordem de fazer.
- [`gente-e-bichos.md`](gente-e-bichos.md) (o contrato da equipe: [`gente-e-bichos-contrato.md`](gente-e-bichos-contrato.md)) — a gente e os bichos sublimes (o
  patch G): o pedido do dono de 23/12/2026, o rework completo das pessoas e dos animais (a arte e a animação) sobre a genética que já existe;
  entra logo depois dos palácios, antes da natureza. O primeiro passo é o protótipo «O pai e a filha».
- [`as-cores.md`](as-cores.md) — as cores do pano: a garança, o pastel, o açafrão, a cochonilha, a púrpura, cada uma com o seu campo, o seu bicho ou o seu mar (a frente Y2; vem antes
  das roupas dos povos do patch G, porque sem fonte não há vermelho).
- [`natureza-sublime.md`](natureza-sublime.md) (o contrato da equipe: [`natureza-sublime-contrato.md`](natureza-sublime-contrato.md)) — a natureza sublime: o pedido do dono de 23/12/2026 e o desenho de cada parte (um vento só
  para o mundo, o mar que nasce do vento, a tempestade, a praia, a mata, as cavernas, o fogo que o vento leva).
- [`mapa.md`](mapa.md) — o mapa de verdade: o pedido do dono de 23/12/2026 (o mapa do conselho mostra a cidade como ela é, casa por casa, e
  se olha em qualquer partida), o que cada ofício vai fazer com ele depois — a guerra, as rotas, a emboscada, o cartógrafo — e a
  arquitetura que já fica pronta para isso.
- [`interiores-3-onda-b.md`](interiores-3-onda-b.md) — a onda B dos interiores: as casas do povo («uma olhada da porta, e você sabe quem mora
  ali»: o fundo diz o povo, o alto diz o ofício, o chão diz a hora, a família assina a casa), com os desenhos em `onda-b/`, as oito
  frentes e os números delas. Abre depois de a planta dos palácios (a onda A) entrar; o livro para o dono, com as quatro escolhas que ele
  pode vetar (D-1227), é o [`pdf/interiores-3-onda-b.pdf`](pdf/interiores-3-onda-b.pdf).
- [`interiores-3-onda-c.md`](interiores-3-onda-c.md) — a onda C dos interiores: a lei (a cadeia, o quartel, a torre de vigia, o cercado dos cativos e a
  palavra na praça: «a lei é uma espera, e a espera se vê»), com os desenhos em `onda-c/`, as nove frentes (a C0a, os nomes e as leituras, antes de
  todas), as plantas em metros dos seis povos, a mancha de sol calculada pelo sol do jogo, e as cinco perguntas ao dono (§10).
  O livro para o dono, com as cinco escolhas que ele pode vetar (entregue em 28/12/2026), é o [`pdf/interiores-3-onda-c.pdf`](pdf/interiores-3-onda-c.pdf).
- [`interiores-3-onda-d.md`](interiores-3-onda-d.md) — a onda D dos interiores: o porto («o cais é a memória do mar»: cada coisa nele é um navio que
  chegou, que vai ou que falta), com os desenhos em `onda-d/`, as oito frentes (a D0, o chão sobre o mar, sozinha e primeiro), as medidas dos
  portos que existem e as quatro perguntas ao dono com a recomendação. O livro para o dono, com as quatro escolhas que ele pode vetar (entregue
  em 24/12/2026), é o [`pdf/interiores-3-onda-d.pdf`](pdf/interiores-3-onda-d.pdf).
- [`interiores-3-onda-f.md`](interiores-3-onda-f.md) — a onda F dos interiores: as oficinas («a coisa está a meio»: uma tábua com tantos lugares
  quantas peças a fornada tem; a oficina parada vem primeiro e diz por que parou; uma coisa inesquecível por povo), com os desenhos em `onda-f/`, as
  oito frentes (a F0, a olaria dos seis povos, sozinha e primeiro) e as quatro perguntas ao dono.
- [`../tabuletas/CONTRATO.md`](../tabuletas/CONTRATO.md) — as Tabuletas como um jogo à parte (pedido do dono de 23/12/2026, para ele se
  divertir enquanto o jogo é feito): as cartas novas, a chama, os milagres, os destinos do mito; as ideias que derem certo voltam para o
  [`tabuletas.md`](tabuletas.md).
- [`npcs-brainstorm.md`](npcs-brainstorm.md) — o brainstorm dos NPCs: a matriz de impacto e dificuldade, as falas
  contextuais, as animações e o teto delas, as missões geradas e os truques para chegarem perto das melhores.
- [`patch23-as-vidas.md`](patch23-as-vidas.md) — o plano do Patch 23, com as ondas, as frentes, os números e as provas.
- [`missoes.md`](missoes.md) — as missões (o patch M, depois do 24): o pedido do dono de 29/12/2026, com a régua do The Witcher 3; a missão
  escrita à mão com elenco do mundo, as dez perguntas, a estrutura de um episódio, a oficina, as provas.
- [`missoes-caderno.md`](missoes-caderno.md) — o caderno de histórias (29/12/2026): oitenta e cinco ideias de missão, doze delas com cenas, falas e saídas;
  as que são primas e não andam juntas, as que ficaram pelo caminho e por quê, e o que o mundo precisa passar a anotar ou aprender a fazer.
- [`missoes-fatos.md`](missoes-fatos.md) — a despensa: os fatos com drama que o mundo já guarda, por quanto tempo e onde se leem; o que acontece
  e ninguém anota; dez histórias que aconteceram de verdade em dois mundos prontos.
- [`oficios.md`](oficios.md) — a visão dos ofícios: o molde das dez coisas, a progressão, a escada, a lista de todos os
  ofícios e condições, a ordem dos patches.
- [`marcas.md`](marcas.md) — as marcas do mundo: o registro da memória que fica (a pintura, a inscrição, a estátua com o rosto,
  o nome dos lugares, o livro, a canção, o túmulo, o tesouro), como duram e se apagam, e o livro das vidas do jogador.
- [`cozinha.md`](cozinha.md) — a comida e a cozinha: a base dos ofícios da comida (os ingredientes comuns e raros, o preparo, as
  receitas de cada povo e a combinação livre, a qualidade, o que a comida faz, a mesa, os ofícios).
- [`grupos.md`](grupos.md) — o grupo: a máquina dos companheiros, das equipes, das tripulações e das tropas (os membros, o líder,
  os papéis, as ordens, o ânimo, a carga comum; as portas onde cada ofício entra).
- [`economia-oficios.md`](economia-oficios.md) — a economia dos ofícios: os nove jeitos de ganhar, o jeito de cada ofício, juntar
  um ofício de soldo com um de risco (o tempo, o posto, a licença), as regras do dinheiro.
- [`pericias.md`](pericias.md) — o catálogo das bases e das perícias (com as técnicas de todos os ofícios agrupadas por perícia
  e a matriz ofício × perícias).
- [`oficios-fundacao.md`](oficios-fundacao.md) — a fundação dos ofícios por inteiro (o Patch 25).
- [`oficio-pesca.md`](oficio-pesca.md) — a Pesca por inteiro (o primeiro ofício, nos Patches 25 e 26).
- [`navios.md`](navios.md) — a vida a bordo e o porto (os barcos e os navios por dentro, o itinerário do porto, a viagem, a
  batalha no mar): a mecânica fundamental que o dono vai pedir, da qual a Pesca e o mar dependem.
- [`condicao-escravo-gale.md`](condicao-escravo-gale.md) — o remador de galé por inteiro (a condição do galeote e o ofício
  do remador livre; Patches 35 e 36).
- [`oficio-gladiador.md`](oficio-gladiador.md) — o gladiador por inteiro (a escola, os tipos, a arena visceral, o favor da
  multidão, as feras e as execuções, os jogos, a fama nos muros; Patch 33).
- [`oficio-capataz.md`](oficio-capataz.md) — o capataz por inteiro (o comitre da galé e o feitor: o poder, o medo, o ódio que
  volta, a corrupção, a redenção; Patch 36).
- [`oficio-estivador.md`](oficio-estivador.md) — o estivador por inteiro (o homem do porto: a carga, o porão, a turma, a noite
  do porto, o contrabando).
- [`oficio-mineiro.md`](oficio-mineiro.md) — o mineiro por inteiro (os minerais e as pedras, a prospecção, a picareta, o fogo e
  a água, a escora, o desabamento, o garimpo, os títulos, os lendários).
- [`passado.md`](passado.md) — o passado em camadas: os povos antigos que nascem com o mundo, o passado do próprio mundo, o
  tempo que enterra, quem acha, o valor de uma antiguidade (a base dos três ofícios abaixo).
- [`oficio-arqueologo.md`](oficio-arqueologo.md) — o arqueólogo por inteiro (a sombra rasante, a quadrícula, as camadas, a
  restauração, a decifração, o livro do povo antigo).
- [`oficio-cacador-tesouros.md`](oficio-cacador-tesouros.md) — o caçador de tesouros por inteiro (as pistas, a expedição, as
  defesas dos antigos, a lei do achado, os rivais).
- [`oficio-saqueador.md`](oficio-saqueador.md) — o saqueador de túmulos por inteiro (a noite, o túnel, o ouro derretido, a
  maldição que é crença, a lei e a família do morto).
- [`calendario.md`](calendario.md) — o ano de quatro estações: a análise (o que muda, o que se ganha, o que custa, como fazer
  sem quebrar) — aprovado: o primeiro patch.
- [`natureza-viva.md`](natureza-viva.md) — a natureza viva: os bichos com as estações (as migrações, o relógio do dia, os nichos da
  copa à toca, as relações entre as espécies, a hibernação, o mar que muda, o olho da natureza).
- [`mundo-grande.md`](mundo-grande.md) — o mundo grande: os mapas de dias (2 e 5 km de lado) e as montanhas grandes; o detalhe
  como conta, a vida por importância, o 3D por pedaços.
- [`escalada.md`](escalada.md) — a escalada: o corpo na vertical (as pegas, a rocha que diz, a corda, a queda), a base dos
  ofícios das alturas e de muitos outros.
- [`montanha.md`](montanha.md) — a montanha como mar: a expedição de dias, a altura, o frio, o tempo, o cume, as lendas e os
  ofícios das alturas.
- [`oficio-navegador.md`](oficio-navegador.md) — o navegador por inteiro (o mar sem mapa, as estrelas e a sua altura, a sonda,
  o corvo, a nuvem da ilha, as monções, o périplo, a rota secreta do estanho).
- [`oficio-mateiro.md`](oficio-mateiro.md) — o mateiro, o desbravador da mata (a mata que pesa — a fase B da natureza —, o facão
  e a trilha que o mato fecha, a febre, rio abaixo, a árvore da vista, a cidade engolida).
- [`oficio-pirata.md`](oficio-pirata.md) — o pirata por inteiro (a tábua do porto, a perseguição pelo vento, a abordagem, o nome que
  rende, o saque pelo livro, o resgate, o motim, o corsário, o rei do mar).
- [`oficio-taverneiro.md`](oficio-taverneiro.md) — o taverneiro por inteiro (a cuba e a adega, ler a sala, o fiado, a briga, ouvir e
  vender o que se ouve, a hospedaria, a lei da bebida de cada povo; o segundo ofício, no Patch 27).
- [`oficio-governante.md`](oficio-governante.md) — quem governa por inteiro (o poder em cada regime, as alavancas, os estamentos,
  a corte, governar com o que se sabe, o golpe e a revolução, o legado).
- [`oficio-juiz.md`](oficio-juiz.md) — o juiz por inteiro (o caso, as testemunhas, a audiência, a sentença na moldura da lei, as
  pressões, o erro, o júri, o preço do sangue; com a sombra, no Patch 34).
- [`oficio-carrasco.md`](oficio-carrasco.md) — o carrasco por inteiro (o cadafalso, o golpe, a mão que treme, a vida à parte, a
  consciência; com o juiz, no Patch 34).
- [`oficio-cacador.md`](oficio-cacador.md) — o caçador por inteiro (a espreita contra o vento, o tiro, o rastro de sangue, a fera
  que caça gente, a caçada em turma, o equilíbrio da mata).
- [`oficio-bardo.md`](oficio-bardo.md) — o bardo por inteiro (as histórias verdadeiras do mundo, a versão escolhida, a canção que muda
  a fama e vira lenda, a canção como marca).
- [`subterraneo.md`](subterraneo.md) — o subterrâneo no corpo (as cavernas, as minas, a luz, o desabamento, o passado de
  verdade para cavar) e os ofícios que ele abre.
- [`leitura.md`](leitura.md) — a leitura, a sexta máquina do mundo (o porquê de cada «não» chega ao jogador dentro do mundo: o
  gesto, a fala, o diário, o olho de quem sabe).
- [`primeira-hora.md`](primeira-hora.md) — a primeira hora: o que um jogador novo vive nos primeiros dez minutos, na primeira hora
  e na primeira vida, as escolhas do dono e o teste do novato (rascunho).
- [`vozes.md`](vozes.md) — as vozes e o rosto que fala: as vozes de IA nas falas curtas e fixas, os murmúrios por povo, a boca que
  acompanha, e a captura do rosto (a decidir).
- [`saber.md`](saber.md) — o saber: a base da descoberta, da pesquisa e da técnica (quem descobriu, por que causa, onde mora, como
  se perde), o catálogo de 187 descobertas em seis eras, os grupos de pesquisa, as oito perícias novas, como o corpo
  descobre e os seis ofícios do saber.
- [`oficio-fiscal.md`](oficio-fiscal.md) — o fiscal por inteiro (o jogo de anomalia: a verdade do mundo contra o declarado, o
  mercado, a alfândega, a cobrança, o censo, a corrupção, o outro lado, o livro dos truques).
- [`eras.md`](eras.md) — as eras do jogo: a ideia do dono para muito depois (os limiares, como se atravessa, o futuro que sai do
  passado, o que fazer agora sem desviar da era antiga).
- [`interiores-2.md`](interiores-2.md) — os interiores 2.0: a auditoria (as fotos, a planta, o desenho e a luz, a câmera, a vida
  dentro), tudo o que está errado, as regras (a decoração com causa — a regra magna), as decisões e o piloto da taverna.
- [`interiores-2-contrato.md`](interiores-2-contrato.md) — o contrato técnico da equipe dos interiores 2.0 (as frentes, quem é dono
  de cada arquivo, as portas, as peças novas, os números reservados, as provas).
- `pdf/` — os planos em PDF para o dono ler.

## As decisões do dono (valem para todos os planos)

- **Nenhuma IA dentro do jogo.** A IA faz o jogo; dentro dele, a inteligência dos NPCs é a das regras — a memória, os laços,
  as metas, os planos e milhares de falas escritas por nós (18/11/2026).
- **Os NPCs mais imersivos possíveis:** vida própria, rotina que pode mudar ou durar a vida inteira, iniciativa (convidar, pedir,
  armar contra o corpo), reações espontâneas, milhares de falas, centenas de animações.
- **A mira das pessoas é o teto** (29/12/2026): o comportamento mais realista da história dos videogames; quem joga tem a ilusão de que cada
  pessoa carrega um cérebro de IA — na memória, nas falas, nas reações, nas interações, nas animações, nas emoções, na lógica e nas decisões —,
  sem IA nenhuma rodando no jogo ([`patch23-as-vidas.md`](patch23-as-vidas.md) §0, com a prova do cérebro).
- **A régua das missões é The Witcher 3** (29/12/2026): a qualidade e a estrutura dele são o mínimo a buscar, chegando o mais perto que der com
  técnicas de roteiro e de missão; um patch só delas, o M, depois do 24 ([`missoes.md`](missoes.md)).
- **O corpo pode entrar nas histórias:** quem tem laço com ele (ou ouviu a fama dele) pode pedir ajuda; a missão nasce do motor
  de histórias que já existe.
- **A máxima de cada ofício e de cada condição:** «isso é tão divertido que poderia ser um jogo sozinho — eu jogaria só isso
  durante horas a fio», pelo conteúdo, pela estrutura, pelo ciclo e pelas recompensas.
- **Os ofícios são profundos e ligados ao mundo,** nunca um minijogo solto — «só esse ofício poderia ser um jogo». Ofício no
  sentido largo: o que o personagem está vivendo, também as condições (escravo de galé, preso, órfão) e as passagens entre elas.
- **Os barcos e os navios por dentro** (entrar em canoas, barcos e navios gigantes, o itinerário do porto, a hora em que cada
  navio sai e chega): o dono vai pedir mais para frente; todo plano de ofício do mar conta com eles.
- **O subterrâneo no Modo Encarnado** (as minas, as cavernas, os tesouros, a arqueologia, os aventureiros): o dono vai pedir em
  breve; o tesouro é sempre o passado de verdade do mundo.
- **O passado em camadas** (aprovado pelo dono, 19/11/2026): os povos antigos nascem com o mundo, como a geologia, e o passado do
  próprio mundo cresce com os anos e os cobre ([`passado.md`](passado.md)).
- **O mundo grande** (19/11/2026): uma modalidade de mapas maiores que o Titânico e montanhas maiores, para a navegação, a
  floresta e a montanha durarem dias; o maior com 5 km de lado; os tamanhos de hoje ficam; **entra quando o PC novo do dono
  chegar** ([`mundo-grande.md`](mundo-grande.md)).
- **O vento que empurra o navio** (19/11/2026): a vela pelo ângulo do vento, a galé que rema contra, as correntes e a maré; e o
  **navegador** (as estrelas, a sonda, as aves, os marcos, as monções) ([`navios.md`](navios.md) §2b, §2c).
- **O ano de quatro estações** (**aprovado**, 19/11/2026): um ano vira quatro dias, um dia por estação; é o primeiro patch,
  antes do 23 ([`calendario.md`](calendario.md)).
- **Todo patch vem com o arcabouço inteiro** (20/11/2026): nenhuma coisa nova chega sem as animações, o cérebro, os sons, as
  interações, o desenho e as provas de que precisa — e com a melhoria do que já existe onde ela pedir.
- **A natureza viva** (20/11/2026, o pedido do dono): os bichos ainda melhores junto com as estações — as migrações, o relógio do
  dia, os nichos em cada altura, as relações entre as espécies, a hibernação, o mar que muda, tudo de verdade e lindo como um
  documentário; o calendário vira três ondas ([`natureza-viva.md`](natureza-viva.md)).
- **As marcas do mundo** (**aprovado**, 20/11/2026): uma base — a memória do mundo — e um registro só das marcas, para a
  continuidade de séculos. **É uma máquina do mundo, não dos ofícios** (a batalha, a cheia, o milagre também deixam marca); os
  ofícios têm um pé nela. **As seis máquinas do mundo** (as falas, as animações, as interações, o grupo, as marcas, a leitura) servem a tudo, e
  cada ofício as alimenta ([`marcas.md`](marcas.md)).
- **A análise de game design** (**aprovada**, 20/11/2026): **a meta alta** — a máxima de cada ofício é para manter o nível lá em
  cima; **a profundidade mora nas bases, nas perícias e no próprio ofício quando ele pede** (a pirataria, quem governa, o mateiro),
  nunca menos do que o ofício pede, e todo ofício com o molde inteiro (o laço de jogo, a recompensa, a progressão, o retorno que se
  vê e se ouve), sempre divertido; nenhum refaz o que é comum; **a leitura**, a sexta
  máquina do mundo ([`leitura.md`](leitura.md)); **a prova da diversão em todo patch** (as quatro perguntas do teste do dono) e **a
  primeira hora** ([`primeira-hora.md`](primeira-hora.md)); **o deus conferido em cada ofício** — entra só a mecânica pertinente e
  divertida, nunca para encher linguiça; **a tabela dos ofícios**, feita pelo código ([`oficios-fundacao.md`](oficios-fundacao.md)
  §2.14–2.15).
- **As vozes** (**aprovado**, 20/11/2026): **vozes de verdade, feitas por IA, nas falas curtas e fixas** e **os murmúrios por povo**
  nas outras, no Patch 27 — tudo feito sem trabalho do dono, que só joga e diz se gostou; a captura do rosto fica a decidir
  ([`vozes.md`](vozes.md)).
- **O saber** (**aprovado**, 20/11/2026, a ideia do dono): uma base da tecnologia, da pesquisa e da ciência — todo saber com quem o
  descobriu, a causa, onde mora e como se perde —; **187 descobertas em seis eras**, que rendem até o ano 1000, cada uma com
  um efeito de verdade; os grupos de pesquisa; oito perícias novas; **os seis ofícios do saber** (o filósofo, o astrônomo, o
  engenheiro, o médico, o naturalista, o alquimista) ([`saber.md`](saber.md)).
- **Toda descoberta com o que se vê** (20/11/2026): além do efeito, a coisa no mundo — o guindaste, a foice, o arado pesado, a bússola
  —, nas duas vistas; **o teto do saber antigo é a beira da pólvora** ([`saber.md`](saber.md) §4b).
- **As eras do jogo** (a ideia do dono, para muito depois — Patch 70 a 100): a era antiga é uma só; um dia, a passagem com causa para
  as eras seguintes e o futuro que sai das escolhas do mundo ([`eras.md`](eras.md)).
- **Quem faz o que as descobertas trazem** (20/11/2026, a pergunta do dono sobre o censo): uma família nova na lista, **os cargos**
  (nomeados por quem governa), e as funções e especialidades novas; **o correio e o fiscal viram ofícios** (o 84.º e o 85.º, 21/11/2026 — o fiscal é o jogo de anomalia: o mercado, a alfândega, a
  cobrança); **o censo é função** (os recenseadores), **com a sua estrutura de jogo**, e **o censor é o cargo** de quem o chefia
  ([`saber.md`](saber.md) §14b).
- **Os interiores 2.0 antes de todo o roteiro** (**aprovado**, 23/11/2026): os interiores estavam inviáveis (caixas, sem luz,
  claustrofóbicos, gente atravessando as mesas, surgindo e sumindo); **a taverna é o piloto** e o padrão dela vira a referência dos
  outros 30 tipos; **a decoração tem causa, nunca sorteio — a regra magna** ([`interiores-2.md`](interiores-2.md)).
- **Os interiores 3 — todas as edificações no padrão da taverna** (**aprovado**, 24/11/2026): depois do piloto, antes do calendário e do Patch 23; as fundações e nove ondas, o palácio primeiro; **a casa pronta para o ofício** — cada prédio já tem o lugar físico dos ofícios que vêm (a mesa do conselho, a cela de espera, as amarras do cais); **a régua são os seis palácios** (29/12/2026, D-1217b; antes era a taverna); e, a pedido do dono, **o mercado de escravos e a casa de prazer** (onda E), com as regras de conteúdo do D-980 e do D-981 — nada explícito, só adultos (uma regra do mundo com a sua prova), a escravidão como foi e nunca um enfeite, cada pessoa escravizada com a sua causa no mundo, e o caminho da liberdade no centro ([`interiores-3.md`](interiores-3.md); o contrato das fundações em [`interiores-3-contrato.md`](interiores-3-contrato.md); os levantamentos inteiros em `levantamentos/`).
- **A taverna, outra vez** (pedido do dono, 29/12/2026): refeita do zero no padrão dos seis palácios, com a mesma mão e outra bolsa — seis casas,
  uma de cada povo, com lugar para beber, cantar com o bardo, dançar, jogar, conhecer pessoas e ouvir. É a onda T dos interiores 3, logo depois
  das casas do povo e antes da lei ([`interiores-3-onda-t.md`](interiores-3-onda-t.md)).
- **Onde as histórias começam** (ideia do dono, 29/12/2026): em qualquer lugar. A taverna, o porto e o mercado se destacam pelo que ali se ouve; há também
  o quadro da cidade, a batida na porta, a coisa achada, o que você já fez, a prece ouvida como deus ([`missoes.md`](missoes.md) §3b).
- **Um cartaz, três verdades** (o exemplo do dono, 29/12/2026): a cabeça a prêmio, de um bandido, de quem se levantou contra a fome ou de um inimigo de quem
  governa. Uma ideia entre centenas; o que fica dela é a riqueza, e uma ferramenta: a mesma porta, várias verdades, e quem escolhe é o que
  aconteceu no mundo ([`missoes.md`](missoes.md) §3c).
- **O jeito do deus, e a lembrança de quem emprestou o corpo** (do caderno, 29/12/2026; valem até um veto do dono): em qualquer corpo, ao pegar uma coisa, você
  a vira e olha embaixo, e um dia alguém reconhece; e quem volta a ser dono do corpo lembra do que fez, sem saber dizer por quê ([`missoes-caderno.md`](missoes-caderno.md)).
- **A vitrine — os salões do poder que se veem** (pedido do dono, 22/12/2026: «me surpreende… modelagem 3D absurda, das edificações, dos detalhes»): a frente visual da onda A dos interiores 3 — o material nobre (mármore, ouro, relevo gravado), a sala montada pela arte de cada povo, a planta do salão do trono, a fachada, os seis ateliês. O contrato, com a direção de arte de cada povo e a lista da crítica: [`vitrine.md`](vitrine.md).
- **O dinheiro de cada povo** (**aprovado**, 25/11/2026): um valor só por baixo, o dinheiro de cada povo por cima — o denário e a dracma de prata **com o rosto de quem governa**, a prata pesada do nórdico e das primeiras cidades, o deben de cobre do egípcio, o grão de cacau e a manta de algodão do asteca —, cada um do seu material e da sua fonte (nada vem do nada); a frente W da Fase 1 dos interiores 3, e depois o lote com o rei de cada cunhagem, o colecionador, o falsificador e o cambista ([`moeda.md`](moeda.md)).
- **A lista dos ofícios** (**aprovada**, 20/11/2026): 85 ofícios (com o carrasco, os seis do saber, o correio e o fiscal) e 13 condições, sem redundância — o que não aguentava horas
  virou especialidade, papel, título ou função do mundo ([`oficios.md`](oficios.md) §6).
- **A comida e a cozinha** (**aprovado**, 20/11/2026): uma base nova sobre a origem da comida que já existe — os ingredientes
  finos, as receitas de cada povo, a combinação livre, a qualidade em sete degraus de palavras, **o retorno pelo mundo** (o rosto
  de quem come, o prato que volta, o boato, a casa que enche) e **os estados que a comida dá**, pequenos e com preço
  ([`cozinha.md`](cozinha.md)).
- **O grupo** (**aprovado**, 20/11/2026): uma máquina só para os companheiros, as equipes, as tripulações, as gangues e
  as tropas; cada ofício registra nela os seus papéis, ordens e situações; o Patch 24 vira «Os grupos e o conflito»; **obedecer nunca é automático** —
  cada um responde pela índole, pelo laço, pelo jeito de dizer e pelo contexto ([`grupos.md`](grupos.md) §5).
- **A economia dos ofícios** (**aprovado**, 20/11/2026): nove jeitos de ganhar, do soldo ao achado; quanto mais
  seguro, menor o teto; o tempo é o que se divide entre os ofícios ([`economia-oficios.md`](economia-oficios.md)).
- **Cada ofício traz as suas falas, animações e interações** (20/11/2026): todo patch de ofício alimenta a máquina de falas,
  a fábrica de animações e os verbos do mundo com o que é dele ([`oficios-fundacao.md`](oficios-fundacao.md) §2.14).
- **As quatro camadas** (**aprovado**, 19/11/2026): as bases (as leis do mundo, para todos), as perícias (o saber, com a
  prática e as técnicas, de qualquer ofício — a estrutura que todo ofício daquela atividade respeita), os ofícios (o papel e o
  pacote, que usam perícias) e as condições ([`pericias.md`](pericias.md)).
- **A escalada como base** (19/11/2026): antes dos ofícios das alturas, um sistema de escalada no corpo, do jeito da
  Antiguidade; a montanha é uma expedição como uma navegação ([`escalada.md`](escalada.md), [`montanha.md`](montanha.md)).
- **As Tabuletas viram coleção, liga e ofício** (24/11/2026, a ideia do dono): uma base (a tabuleta como coisa do mundo, com raridades, douradas e únicas — o rei que vira tabuleta, as relíquias achadas pelo boato), uma perícia, o tabulista (o 86.º ofício), o pintor de tabuletas, as variações e os torneios do bairro ao mundo; no Patch 39b ([`tabuletas.md`](tabuletas.md)).
- **A aba de Relacionamentos** no estilo do The Sims, com o laço de fundo, o momento e o porquê (entra no Patch 23).
- **O alvo é o PC;** o celular continua funcionando, sem pôr teto em nada.
