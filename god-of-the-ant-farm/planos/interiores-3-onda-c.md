# Os interiores 3 — o contrato da onda C: a lei

*Do arquiteto, 24/12/2026; segunda mão, depois de um diretor de arte e um engenheiro o terem lido contra o código. As portas das fundações
(o kit da planta, a decoração por uso, os pacotes, a barra do lugar, a demora) entram pelos nomes do
[contrato delas](interiores-3-contrato.md); o que a [onda B](interiores-3-onda-b.md) traz usa-se com os nomes dela. Os números são desta onda:
as regras do guard 1010 a 1089, as decisões D-1570 a D-1649, os defeitos L-2980 a L-3059, os limites de prova T-2800 a T-2879. As siglas entre
colchetes dizem de onde vem cada coisa: [P] o mundo e a planta, [D] as peças e o desenho, [H] a história, [V] a vida e os ofícios, [K] o
diretor, [M] medido para este contrato (§12).*

A onda C é a cadeia, o quartel, a torre de vigia, o cercado dos cativos e, na praça, o lugar onde a palavra é dita. São poucos prédios e hoje
os mais fracos da cidade: a cadeia tem nota 2,5, o quartel 2, e a torre não tem dentro nenhum [P §2]. São também os lugares onde o jogo mostra
**que espécie de mundo é este**.

**O pedido do dono:** «a taverna atualmente é nota 10, mas ela em breve vai ser nota 7 … eu quero que ela seja o mínimo» (desde 29/12/2026 a régua são os seis
palácios: D-1217b); «quero
detalhes»; «lembrando sempre da regra do nada vem do nada, e fazendo tudo com muita qualidade, dando suporte e infraestrutura para os
próximos ofícios»; «Me surpreende. Eu quero uma coisa linda.»

---

## 1. A onda numa página

### A lei é uma espera, e a espera se vê

![Seis cadeias vazias, cada uma à sua hora: romana, grega, egípcia, asteca, nórdica, das primeiras cidades](onda-c/cadeias-dia.png)

*As seis cadeias de 8 metros, pobres e sem ninguém, vistas por quem deu dois passos dentro da porta. São estudos feitos das plantas em escala
deste contrato, com o sol que o jogo já tem; não são fotos do jogo.*

Nenhum destes povos tinha uma cadeia como a dos filmes. Ninguém era condenado a anos atrás de grades: **esperava-se**. Esperava-se o juiz, a
família com o dinheiro da multa, o navio que voltava, o dia da assembleia [H §1]. Então a cadeia não é o lugar do castigo. É uma sala de
espera com tranca, e cada povo espera por uma coisa diferente. Por isso cada uma tem a sua luz, que nenhuma outra tem:

| O povo | O que se espera | O que a luz faz ali, e em mais nenhum lugar |
|---|---|---|
| **romano** | que alguém traga água, e uma palavra | **ao meio-dia a parede da cadeia vira água**: o sol entra por uma fenda que não se vê, bate no anel de água e volta, tremendo, na cal do fundo |
| **grego** | os amigos | **uma sala com sol no chão**, três banquinhos fora do lugar, e um pedaço de chão vazio, iluminado, onde cabe mais um |
| **egípcio** | que alguém leia o seu nome | **riscas**: o toldo listrado deixa passar a luz em tiras, e a única abertura grande dele cai no rolo aberto do escriba |
| **asteca** | que o juiz se sente | **uma coluna só, no escuro**: a única boca de teto que se vê em toda a onda, em cima de um assento vazio |
| **nórdico** | que o dano se pague, e um amigo que não vá embora | **duas luzes que não se misturam**: o fogo baixo, quente, e a janela fria do amigo, com um banco de cada lado |
| **primeiras cidades** | que o dia acabe, trabalhando | **o sol da manhã deitado**, atravessando a farinha que ficou no ar por cima da mó |

Nada disto é efeito. É a conta do sol do jogo (`js/ceu.js:39–51`) feita sobre cada planta (§2.12). **Funciona com a cadeia vazia**, que é como ela
está quase sempre; e, para quem vive o corpo de um preso, a mancha de sol no chão é o relógio: anda mais de um centímetro por segundo, e vê-se
andar [H §1.4; D §4.2].

E à noite, quando o sol já não ajuda, cada uma fica com **uma chama só**, a do guarda, do lado de fora da grade:

![As mesmas seis, às nove da noite, com a luz do guarda](onda-c/cadeias-noite.png)

### Cada lugar tem um vazio que espera por alguém

É a gramática da onda, e serve os cinco lugares. Nunca se mostra o sofrimento: mostra-se o lugar de quem falta.

- **Na cadeia:** o prego vazio atrás do guarda. A coisa voltou para o dono.
- **No quartel:** o escudo que falta na parede; o pano dobrado no catre.
- **Na torre:** o cesto apagado, com a lenha pronta.
- **Na praça:** a pedra sem ninguém.
- **No cercado:** o chão gasto do lado de dentro do portão, onde se fica olhando.

### Três coisas que vão fazer parar

**1. A árvore das amarras.** À porta da cadeia de quatro dos povos (o romano, o grego, o asteca e o nórdico; o Egito conta com rolos de corda e as primeiras cidades com fichas de barro, §2) há um tronco vivo, com brotos, e **enrolada nele, em faixas deitadas, a tira que atou cada pessoa que dali
saiu livre**. As velhas são cinzentas e já fazem parte da casca. A mais nova é clara e ainda tem a ponta solta. Quem sai enrola a sua, com as próprias
mãos, à altura do peito. Os gregos faziam isso de verdade, no bosque de Fliunte (Pausânias 2.13 [H §1.2]). Uma cadeia nova tem a casca nua; uma antiga
e justa está vestida até o chão. Lê-se da rua, sem uma palavra: **daqui se sai.**

![À porta de uma cadeia: ela enrola a tira de quem saiu](onda-c/arvore.png)

**2. O sol na cela, com alguém dentro.** De manhã na palha, ao meio-dia no chão, à tarde na parede, onde estão os traços dele: um, dois, nunca mais de
três, porque a maior pena deste mundo são três dias (`js/crime.js:75–82`). E, no chão, **um desenho da vida de cada um que ali passou**: um barco, se era
pescador; duas figuras pequenas, se tem filhos; uma estrada e uma árvore, se vinha de longe.

![A mesma cela, a três horas do dia](onda-c/cela-tres-horas.png)

*O sol anda sozinho; quem lá está, ou se senta nele, ou não.*

**3. O alto da torre.** Sobe-se com o próprio corpo, em menos de meio minuto, e a vista vem aos pedaços: numa fresta, o beiral do vizinho; na outra, os
telhados; na terceira, o muro e o campo. Então o alçapão abre-se, o corpo pousa as mãos no parapeito, e **a cidade inteira está lá embaixo**, com a fumaça de
cada casa onde há alguém acordado (isso já é verdade no jogo). Uma daquelas casas é a dele. Uma das janelas é a de quem ele ama. É o presente da onda
a quem nunca foi preso nem soldado.

![Do alto da torre, com as mãos no parapeito](onda-c/torre-alto.png)

### E um lugar que não é para fazer parar

O cercado não tem peça herói, nem raio de luz, nem moldura. Ali o sol está em toda parte, e é por isso que falta sombra. Da rua não se vê uma cena: veem-se
pedaços de gente entre os paus. O que há de bonito **só se ouve**: uma voz baixa, sem instrumento, que se cala quando você chega. Cada um tem nome, está
sentado com os da sua cidade, e tem quatro saídas. **Quem passa pode dar água, dar pão, dizer uma palavra, ou abrir o portão**, e aí responde por isso.

**A régua da onda.** Entrar numa cadeia vazia e ficar um minuto olhando. Entrar num quartel e saber, sem perguntar, se há guerra e quem não
volta. Subir à torre só pela vista. Sair do cercado calado. E que ninguém, em nenhum destes lugares, seja um enfeite: quem ali está é uma
pessoa que o mundo conhece pelo nome.

---

## 2. Os lugares, povo por povo

### 2.1 O que todos têm

**A obra-prima desta onda é a de 8 metros.** Dos 12 prédios de cadeia e 18 de quartel que estão de pé nos mundos prontos, todos têm 8 m [M], e quase nenhum teria
lugar para mais: só 3 dos 26 lotes estudados aceitariam um de 12, e um aceitaria 16 [P, conferido]. Desenha-se primeiro, e melhor, a cadeia de 8, o quartel de 8 e a
torre de 4. As de 12 (e o quartel de 16) estão riscadas no §11 para a cidade que lá chegar, e só se modelam depois de a C0a as ter contado nascer (§3.1).

**A cadeia:**

1. **A porta da rua.** Fica ao sul em 10 das 12 cadeias de pé, a leste nas outras 2; no quartel, ao sul em 15 de 18, a leste em 3 [M: `lados.txt`]. A planta gira com a porta
   (`P.frame`), mas **o sol não gira**: o rasgo escolhe-se pelos pontos cardeais do mundo (§5.4). **O vizinho é a regra, não a exceção**: em 7 das 12 o lado
   sul não está livre, e em 6 há um prédio do outro lado da rua, a uma casa só. Nenhuma peça depende, por isso, do sol baixo.
2. **O rasgo.** Numa parede de 40 cm uma janela reta quase não deixa entrar sol (0 a 8 % do vão). O rasgo abre para dentro e deixa um lábio fino por
   fora: passa metade [H §1.4; D §4.2]. Por fora 0,60 × 0,60 com o peitoril a 1,70 m; por dentro, 25 cm mais largo de cada lado e o
   peitoril descendo a 45°. **Duas barras de pau de 9 cm, nunca quatro de ferro**: a mancha partida em três é o que se lembra.
3. **A segunda porta**, de paus, entre a guarda e as celas; só ela tem tranca. **Vazia a casa, está aberta de par em par**, e é a moldura por onde se vê a peça.
4. **A tábua dos pregos** fica **em frente da grade da cela comum**: quem espera vê o que é seu o dia inteiro, e vê quando sai do prego. A coisa verdadeira de cada um,
   devolvida à saída. Quem não trazia nada deixa o manto ou o chapéu. Um cinto pendura-se enrolado e nunca em laço; **nunca há prego por cima de um assento**.
5. **A mesa da visita.** Um vão de 1,00 a 1,10 m na parede da guarda, com a tábua a 0,78 e a grade por cima até 1,60: banco dos dois lados, e a tigela passa por
   baixo. Na asteca não há mesa: a tigela passa por baixo dos paus.
6. **A cela de espera**, separada: quem ainda não ouviu a palavra do governante não fica com quem já a ouviu (D-974).
7. **Onde se ouve alguém é uma mesa e dois bancos iguais.** Nada mais. É onde se pergunta; nunca onde se faz doer. Na de 8 m é a própria mesa da guarda, com o segundo banco puxado; a de 12 tem um quarto para isso.
8. **Ninguém trancado sem saída.** Se o prédio arde ou é tomado, quem guarda (ou a primeira pessoa que chega) abre a segunda porta, e o preso que
   foge do fogo não é fugitivo (§3.1).
9. **Por fora, a mesma frase nos seis: um muro comprido e cego, uma abertura pequena, e debaixo dela um banco gasto** (na asteca, nem a abertura: só o muro e o banco; na cadeia de uma cidade pobre, o degrau gasto da porta faz de banco, §3.5). É o sinal da lei nesta onda. Não há emblema.

![As seis cadeias de 8 m na rua, entre casas](onda-c/rua-da-lei.png)

**O quartel de 8 metros** tem a sua forma em cada povo (§2.2 a §2.7), e em todos três coisas: a peça ao fundo, ou no meio; **os escudos de quem ali tem o seu posto**; e uma
**cela de guarda** de 2,10 × 2,20 m com dois lugares e janela, que resolve o que hoje mais falta (§3.1). **O quartel nunca tem raio de luz.** O raio é da cadeia; aqui a luz é
a de um quarto de gente.

![Os seis quartéis de 8 m](onda-c/quarteis-8.png)

**Três homens por catre.** Hoje, dos 431 guerreiros dos oito mundos, **nenhum** está dentro de um quartel [P]: dormem em casa, com a
mulher e os filhos, e muito bem. O quartel recebe cada um **uma noite em três** (§3.4). Por isso seis catres servem dezoito soldados, e um quarto com camas passa a ser um lugar vivo.

**Os escudos contam-se.** A parede tem **12 ganchos** (18 no de 12 m), e um povo com cinco soldados fica com cinco escudos juntos e bonitos, não com sete buracos: os ganchos vazios de
quem nunca existiu não se desenham. Buraco é só o de quem **falta hoje**: a marca do escudo dele, **mais clara que a parede**, porque ali não bateu fumaça.

![O mesmo quartel: em paz, em campanha, doze dias depois](onda-c/quartel-tres-tempos.png)

*Em paz: seis escudos nesta parede, a arca fechada, dois homens conversando. Em campanha: cinco marcas claras e um só escudo que ficou, os panos dobrados em cada catre, a arca aberta e vazia.
Doze dias depois: voltaram quase todos. Falta um escudo, e há um catre só com as cordas e uma coisa pequena em cima.*

### 2.2 Romano: a parede que vira água

![Romano: as plantas](onda-c/planta-romano.png)

- **Da porta.** Uma parede de cal lisa, sem nada pendurado. Pela segunda porta, aberta, um corredor de pedra e, ao fundo, uma claridade que se mexe na parede. Só ao segundo olhar se
  percebe que vem de baixo: há água ali. A sala de baixo do Cárcere de Roma tem mesmo uma nascente [H §2.2].
- **A cor:** cal, pedra molhada, madeira escura. O vermelho de Pompeia fica para quem tem com que pagar (§3.5). **A luz: a única da onda que vem de baixo.**
- **A peça: o anel da água.** Um anel de pedra de 1,10 × 1,10 m, com a borda a 0,45 m do chão (senta-se nela) e a água a 0,20 m da borda. A fenda do teto, de 1,30 × 0,60, está atrás da verga da
  segunda porta e **não se vê da entrada**. A conta, feita com raios [M: `luzes.py`]: ao meio-dia 61 % da água está ao sol, e **95 % do que ela devolve cai na parede do fundo, entre 1,96 e 2,60 m
  de altura**; nada no teto. Dura das 10h46 às 13h41, 118 segundos do corpo, e a claridade passeia 0,77 m para o lado enquanto isso.
- **Dois lugares gastos.** No corpo da guarda, um banco de pau de 1,30 m tem dois assentos cavados pelo uso, a um braço um do outro. Em Roma guardava-se um homem ao lado de um
  soldado, os dois o dia inteiro no mesmo banco. Não há corrente: há os dois lugares.
- **O chão da cela comum.** Riscos na laje junto do banco: um tabuleiro, um barco, uma casa (em Corinto acharam-se assim [H §2.2]).
- **O quartel.** Dois lados iguais, quatro catres de cada, e a passagem livre pelo meio até o **estandarte, entre duas lucernas, por cima da arca do soldo**. A arca abre-se no dia em que o livro paga.
- **Por fora.** Pedra à vista, sem reboco nem barra; a porta recuada 0,60 m num muro grosso, com um degrau.
- **A palavra.** Um estrado de madeira que se arma no dia e uma cadeira dobrável.
- **As três bolsas.** Pobre: cal, terra batida no corredor, tábuas em volta da água. Remediada: laje e a barra vermelha, da cintura para baixo, só na guarda. Rica: o anel lavrado, a verga de
  pedra. **A água é a mesma nas três.**

### 2.3 Grego: três banquinhos e um lugar ao sol

![Grego](onda-c/planta-grego.png)

- **Da porta.** Três portas no mesmo eixo: a da rua, a do pátio, a da sala. Ao fundo, com sol no chão, três banquinhos puxados por mãos diferentes em volta de uma cama baixa. Entre eles sobra um
  pedaço de chão vazio, ao sol, do tamanho de uma pessoa. **Não há um quarto banquinho.** Há o lugar dele.
- **A cor:** cal, madeira clara, o preto das cerâmicas. **A luz:** a do pátio, larga e limpa. É a única cadeia de onde se ouvem vozes conversando.
- **A peça: os três banquinhos e o chão ao sol.** De todas as cadeias antigas, a mais bem contada é a de Atenas: os amigos chegavam antes do sol e passavam lá o dia, sentados na cama [H §2.3]. A sala dos
  amigos fica ao fundo do pátio, com uma grade de 1,80 m que se abre à hora da visita. O sol está no chão dela **das 9 às 15 horas** (ao meio-dia de 2,37 a 3,72 m do fundo do lote).
- **Do lado de fora**, o banco dos amigos, de 2,40 m, gasto em três lugares: chegava-se antes de abrir.
- **A tina de lavar** no pátio. **Não há cicuta, nem nada que a lembre** [K 11].
- **O quartel é um ginásio**, porque o grego guardava as armas em casa: um pórtico sobre a rua com os escudos à vista de quem passa, e por trás dele o chão de areia, o relógio de água e o banco onde cada
  um tem o lugar marcado com um sinal. Só seis catres: esvazia à noite.
- **Por fora.** Muro liso, porta larga recuada; o quartel, um pórtico de colunas.
- **A palavra.** A pedra do arauto e os votos num vaso.
- **As três bolsas.** Pobre: terra batida, a cama de cordas, os banquinhos remendados. Remediada: cal, uma manta. Rica: a soleira de mármore, só onde houver; um lécito no nicho. O que mais muda numa
  cela grega é **quantos vieram**, e isso não é bolsa.

### 2.4 Egípcio: o nome no registro

![Egípcio](onda-c/planta-egipcio.png)

- **Da porta.** Um portão baixo, de baixar a cabeça; a sombra do portal; e do outro lado do segundo portão um pátio todo riscado de sol. As tiras de luz sobem pela parede do fundo. Só uma coisa está
  inteira ao sol: uma mesa baixa com um rolo aberto.
- **A cor:** adobe, ocre, o branco do linho. **A luz: riscada.** O toldo tem tiras de 0,42 m com frestas de 5 cm, e uma abertura de 0,60 × 0,45 sobre o rolo (das 10h56 às 13h32).
- **A peça: o posto do registro.** Temos uma lista verdadeira, de quase quatro mil anos atrás, com o nome de cada um, o pai, a terra e o que lhe
  aconteceu (o papiro de Brooklyn [H §2.4]). Aqui cada preso é **uma linha no rolo**, com o seu sinal, e quem sai tem a linha riscada a
  vermelho. São sinais, nunca letras. Nunca se copia o costume de prender os parentes de quem fugiu.
- **O trabalho do pátio é corda.** As tiras enroladas, em fila contra o muro, são as amarras: a árvore, no Egito, é uma fila de rolos.
- **O quartel é um pátio entre dois muros de escudos.** Em Qadesh o acampamento foi cercado pelos escudos altos dos soldados, em pé, lado a lado [H §3.4]. Têm de 1,40 a 1,60 m, encostam uns nos outros e
  passa-se pelo meio. **Os buracos são os que estão fora.**
- **Por fora.** Um recinto de adobe com os muros inclinados e um só portão.
- **A palavra.** À porta do templo: uma esteira, o escriba no chão, o bastão do oficial.
- **As três bolsas.** Pobre: o toldo remendado, dois cântaros. Remediada: o toldo inteiro, três cântaros no suporte. Rica: o portal pintado, as estacas do toldo de madeira lavrada.

### 2.5 Asteca: o assento do juiz

![Asteca](onda-c/planta-asteca.png)

- **Da porta.** Uma casa escura e fresca, cheirando a pinho. Duas gaiolas de paus grossos, amarrados com corda, uma de cada lado, e entre elas uma rua de 2,10 m. No fim
  da rua uma coluna de luz cai do teto num assento de palha com encosto. Está vazio.
- **A cor:** o preto da fumaça, o amarelo da esteira. **A luz:** uma só, no meio do escuro, das 11h11 às 13h16.
- **A peça: o assento do juiz.** O nome da cadeia, *cuauhcalli*, quer dizer casa de madeira [H §2.5]. Das duas gaiolas vê-se o mesmo
  lugar, e dali só se sai pela palavra de quem ali se senta. **É um palpite nosso, e fica escrito que é:** as fontes põem a justiça no palácio ([H §2.5], linha 103); nós pomos na cadeia
  um lugar para o juiz que vem até ela. Ninguém se senta ali em desenho nenhum: o assento é a espera.
- **A gaiola** tem 2,45 × 3,70 m para três pessoas, limpa, com esteiras; a vassoura está à mão, porque se varre antes do sol.
- **Nada** de altar, de pedra, de cabeças. Nem aqui nem em nenhum desenho da onda.
- **O quartel é a casa do canto**, onde se dança e canta até tarde: oito esteiras, o fogo que não se apaga no meio, o tambor de pé ao fundo. Vê-se de noite.
- **Só no de 12 m, dentro**, de um lado e do outro do pátio: **dois guerreiros-águia de barro em tamanho natural**, como os que se acharam na Casa das Águias [H §3.5]. Um rosto de gente, sério, dentro de um bico
  aberto. Saem da oficina da vitrine (`arte/nobre`), não da do dia a dia, e só existem onde a olaria os pode ter feito.
- **Por fora.** Casa baixa sem janelas de frente, sobre um degrau, com a boca no teto.
- **A palavra.** O juiz numa esteira à beira do mercado, com o livro de figuras aberto.
- **As três bolsas.** Pobre: paus com casca. Remediada: paus lavrados. Rica: as mesmas gaiolas, os cantos entalhados, manta de algodão. **O assento é de palha nas três.**

### 2.6 Nórdico: a casa da espera

![Nórdico](onda-c/planta-nordico.png)

- **Da porta.** Não parece uma cadeia, porque não é: estes povos não a tinham [H §2.6]. É uma casa. Porta baixa, um fogo no canto, um banco para os velhos, uma mesa com uma balança. Ao fundo, uma grade
  larga; atrás dela um quarto com cama boa e, na parede do norte, uma janela com luz fria e um banco por baixo.
- **A cor:** pinho e fumaça, lã. **A luz:** fogo de um lado, janela do outro, e no meio a penumbra.
- **A peça: a janela do amigo.** Conta-se de um poeta que tinha uma noite para compor o poema que lhe salvaria a vida; um pássaro à janela não o deixava; o amigo sentou-se lá fora, a
  noite inteira, enxotando-o [H §2.6: saga, história incerta; que fosse costume de um povo é palpite nosso]. O vão tem 0,70 × 0,75 a 1,00 m do chão, com um banco por dentro e outro por fora, dentro do lote.
- **A balança.** O que se fez paga-se: a família traz a prata cortada, pesa-se, e a porta abre-se. Sem prata no livro do povo, os pratos estão vazios; continua sendo a coisa que se espera.
- **O quartel é o salão do bando**: o fogo a todo o comprido, um banco largo de cada lado, e por cima do lugar de cada homem o escudo dele. O baú
  em que se senta é o que leva no barco.
- **Por fora.** Casa pequena de toras e relva; o quartel, um casco de barco virado.
- **A palavra.** Um círculo de varas com corda, de 5 m, que se arma e se desarma. Todos de pé. Quem está de fora também decide.
- **As três bolsas.** Pobre: chão de terra, pele de cabra. Remediada: tábuas. Rica: os postes entalhados, urso na cama. O fogo arde nas três.

### 2.7 Primeiras cidades: a farinha no ar

![Primeiras cidades](onda-c/planta-classico.png)

- **Da porta.** Cedo, pela segunda porta: uma sala de barro, um pátio com um forno ao lado, e um feixe de sol quase deitado que entra pelo vão do pátio, atravessa o pó de farinha e pousa numa mó, no chão.
  Ao meio-dia é uma sala fresca e quieta. **É a única das seis que se vai ver de manhã.**
- **A cor:** barro, palha, o branco da farinha. **A luz: de lado, rasante, com corpo.** O feixe vê-se no ar das 7h12 às 10h24 (130 segundos do corpo) e toca a mó das 8h36 às 9h48 [M: `luzes.py`].
- **A peça: a mó.** A mais antiga ideia de cadeia que se conhece é um hino a Nungal, a deusa que a guarda: diz que a casa é um **ventre**, de onde
  a pessoa volta a nascer, limpa como prata [H §2.7]. Ali não se cumpre um castigo: trabalha-se, come-se a mesma tigela que toda a cidade come, e sai-se.
- **Quem sai deixa uma ficha de barro** com a marca do polegar, num cordão à porta. É a árvore das amarras deste povo.
- **O quartel é a roda do jarro**: três bancos de barro em volta de um jarro grande, com canudos de junco, um por homem, e na parede as fichas da ração. **A que
  falta é de quem está fora.** Ao lado das lanças, as enxadas: são os mesmos homens.
- **Por fora.** Casa de barro alisado, de cantos redondos, sem quina. A torre é de pedra e barro com a escada por dentro, porque a mais antiga torre do mundo é assim (Jericó [H §4.1]).
- **A palavra.** A porta da cidade, com bancos de barro.
- **As três bolsas.** Pobre: três quartos e a mó. Remediada: o forno caiado, esteiras tingidas. Rica: o nicho da deusa, a parede polida.

### 2.8 Os quartéis maiores

![O de 16](onda-c/planta-quartel-16.png)

O de **12 m** tem pátio e a forma do seu povo (está desenhado ao lado de cada um, acima). O de **16 m** desenha-se uma vez, com pátio e pórtico, e cada povo troca o meio e a sala do fundo.
Só ele tem os feridos (dois catres junto da rua: patch 38), o muro de treino baixo (patch 29) e o fogão grande. Os dois ficam atrás da medida do §3.1.

### 2.9 A torre

![As três torres por dentro, andar por andar](onda-c/planta-torre.png)

**São três torres por dentro, não seis nem uma.**

- **A de pedra ou barro** (romana, grega, egípcia, das primeiras cidades; 4 m, piso de cima a 11,18): **uma função por andar**, porque o vão tem 3 m e não cabe mais. A **lenha** e a palha seca (uma torre sem lenha é uma
  torre cega, e sabe-se já ali embaixo); a **palha de quem dorme** e o prego do manto; a arca das **flechas**; um banquinho diante de uma fresta e, no chão, o jogo que alguém riscou nas noites compridas; e o **alto**.
  Quatro escadas de mão de 2,75 m, cada uma num canto. **≈ 26 s.**
- **A nórdica** sobe-se **por fora**, no andaime: uma escada até 4,20 m do lado leste, outra até 8,40 do lado oeste, a cidade crescendo em volta; depois um quarto fechado, quente, com o fogo coberto; e o alto. **≈ 24 s.**
- **A asteca** é baixa: um degrau de pedra a oeste até 2,10, outro ao norte até 4,20, uma casinha onde se dorme, e uma escada até o terraço, a 6,95. **≈ 20 s.**

**A subida em pedaços.** Cada andar tem **uma** fresta de 0,16 m, e cada uma olha para um lado diferente: o beiral do vizinho; os telhados; o muro e o campo. O som também sobe em camadas: primeiro a rua, depois
os cães e os martelos, depois só o vento. Não há elevador nem corte: a subida é metade do presente.

**O alto.** O parapeito tem 0,90 m (`js/int-familias.js:451`). Com o olho atrás do ombro, meia tela seria parede. Por isso há **quatro lugares de vigiar**, um por lado, e quem lá chega **pousa as mãos no parapeito**: o olho sobe à linha do rosto (≈ 1,90 m
do piso), avança e baixa 20°, o parapeito ocupa menos de 12 % do quadro e o corpo fica num canto, em mãos e braços. Mexeu-se, volta ao que era.

**O que se procura lá de cima, e está mesmo lá:** a casa do corpo, e se há fumaça nela; a janela de quem ele ama; o lugar onde trabalha; a outra torre. Ninguém o explica: a tela diz o nome quando o olhar se demora.

**Por fora, seis silhuetas** que se conhecem ao longe:

![As seis torres, ao cair da noite](onda-c/torres-seis.png)

Romana quadrada, com varanda de madeira; grega esbelta, que afina e acaba num abrigo de colunas curtas; egípcia de adobe claro, inclinada, com cimalha e merlões redondos; asteca baixa, com os degraus à vista e a casinha em
cima; nórdica de toras, com as escadas por fora; das primeiras cidades, um tronco grosso de barro com três pilastras.

**A torre do sinal, de 8 m, só na capital**: 14 m até o piso de cima, dois que dormem, o relógio de água e **o quadro das torres vistas**: uma
mesa com uma pedrinha para cada torre que dali se vê, posta na direção certa. É a porta que fica escrita para a rede dos fogos (patch 33).

### 2.10 O cercado

![O cercado e a praça](onda-c/planta-cercado-praca.png)
![Ao meio-dia, de dentro; e da rua, à tarde](onda-c/cercado.png)

**A cerca tem dois lados.** No canto sudeste ela recua 2,00 × 1,70 m e faz um recanto: um banco por dentro, um banco por fora, uma árvore. Ali a
família chega à mão. É a única parte do cercado que alguém pensou com cuidado, e foi quem está do lado de fora.

- **Dentro:** 14 lugares de dormir, em três ninhos tortos de 5, 5 e 4, **cada um com os da mesma cidade** (`v.captive.home`), nunca pelo povo nem pela cara. De dia
  as esteiras estão enroladas e o chão está livre. Um quebra-vento de ramos por ninho, feito por eles, que só aparece quando o vento ou o frio o pediram; um fogo de sobras por noite,
  que gasta uma lenha do povo que ali os tem (`cercado-fogo`); o cocho da água; e o **telheiro de 4,00 × 2,40 m**, no canto noroeste, a única sombra, onde quase nunca cabem todos.
- **Da rua** veem-se tiras: um ombro, uma mão, uma cor entre dois paus. É de propósito. **Do lado de dentro**, sentado, vê-se o portão ao sol do meio-dia e a rua do outro lado, onde a vida continua.
- **Quem está sentado sozinho olha para o lado da sua cidade** (ela tem lugar no mapa). Ninguém explica. Quem descobrir, descobriu.
- **A voz.** Ao fim da tarde, alguém canta baixo, sem instrumento. Para quando o corpo do jogador chega a 6 m. Se ele se sentar no banco de fora e ficar quieto, recomeça.
- **Ninguém tem menos de dezoito anos.** Nunca. É a primeira coisa que a onda muda no mundo (§3.1).
- **Ninguém amarrado, ninguém ferido à vista, ninguém despido, ninguém apanhando.** O feitor senta-se de costas para a cerca, no seu banco.
- **Não há cercado rico.** O que muda de uma cidade para outra é a água, a sombra e quantos ali estão. É por aí que se conhece o governo.

### 2.11 A palavra na praça

A forca que o jogo já tem fica onde está e como está. Ao lado dela, na praça mais antiga da cidade (`G.Polity.forum`), nasce **a pedra da
palavra**: 1,60 × 1,20 × 0,45, com o assento de quem julga; a 2,60 m, no mesmo chão que todo mundo, uma laje para quem ouve; um banco para
as testemunhas. A sentença e o **perdão** dizem-se ali, em vinte segundos, com quem quiser ouvir. É no dia do perdão que a praça enche. O posto do
juiz (patch 34) fica pronto.

**O quadro da cidade** (o pedido do dono, 29/12/2026: «lá no quadro da cidade tem lá que paga X»; entra na frente C1, com a pedra). Fica ao lado da
pedra da palavra, na mesma praça, e na cidade sem praça de pedra, à porta de quem governa. É onde se põe o que a cidade quer que todos saibam: a
cabeça a prêmio, quem sumiu, os braços que faltam, o decreto novo. De 0 a 6 avisos, cada um com dono, dia e, se paga, a bolsa de onde sai o
prêmio; quem põe e quem tira anda até lá. **Nada escrito de verdade:** no mundo, um rosto pintado, uma figura, riscos de conta; as palavras são da
tela, quando se chega perto. Vazio, mostra os pregos e as marcas dos que já estiveram ali.

| Povo | O quadro | O que se sabe |
|---|---|---|
| romano | a tábua caiada do fórum, com moldura; o rosto em vermelho e preto | conhecido (o *album*, a tábua branca dos avisos) |
| grego | as tábuas penduradas debaixo dos heróis da cidade, na praça | conhecido (o monumento dos heróis, em Atenas) |
| egípcio | lascas de pedra com o rosto desenhado, em nichos, à porta da guarda; o arauto diz em voz alta | o arauto e os desenhos em lascas, conhecidos; o quadro, inventado |
| asteca | a folha de papel de amate pintada, presa em varas, à entrada do mercado; o pregoeiro | o pregoeiro, conhecido; a folha ali, provável |
| nórdico | sem quadro: um poste na praça da assembleia com o bastão de entalhes, que passa de casa em casa | conhecido (o bastão que leva o recado; o fora da lei dito na assembleia) |
| primeiras cidades | o poste do arauto, com o chifre e as fichas de barro no cordão | conhecido (o arauto que toca o chifre pelas ruas) |

O que ele abre está no [`missoes.md`](missoes.md) §3c.

### 2.12 As contas

**A luz**, com a fórmula do jogo, sobre as plantas do §11:

| Planta | O que a luz faz | Das | Às | Segundos do corpo |
|---|---|---|---|---|
| CR8 / CR12 | a água acende a parede do fundo | 10h46 / 10h37 | 13h41 / 13h50 | 118 / 130 |
| CG8 | sol no chão da sala dos amigos | 9h | 15h | ≈ 240 |
| CE8 / CE12 | a abertura do toldo no rolo | 10h56 / 10h50 | 13h32 / 13h37 | 105 / 112 |
| CA8 / CA12 | a boca no assento | 11h11 / 11h14 | 13h16 / 13h13 | 84 / 81 |
| CN8 | o fogo e a janela do norte, sem sol | sempre | sempre | — |
| CC8 | o feixe no ar / na mó | 7h12 / 8h36 | 10h24 / 9h48 | 130 / 48 |
| qualquer rasgo ao sul | o que passa por cima de uma casa de 6 m, a 4 m de distância | 8h46 | 15h41 | 280 |
| o mesmo | por cima de um sobrado de 8,4 m | 10h43 | 13h44 | 122 |

O feixe da manhã das primeiras cidades é o único que o vizinho pode tirar: entra por cima do muro de 2,00 m do pátio do forno. Se a leste houver um prédio de mais de 4 m a menos de duas casas, a receita põe o pátio do outro lado
(o feixe passa a ser o da tarde, e a hora dela, as 15h).

**Cabem?** As 44 folhas do §11 passaram no programa: nenhuma peça sobre outra (também as esteiras tortas), nenhuma fora da sala, nenhuma cela sem porta, e um corpo de **0,66 m** de largura chega a pé, da rua, a
**todos** os lugares. O caminho largo (0,84 m) chega a:

| | Dormem | Caminho largo até | | Dormem | Caminho largo até |
|---|---|---|---|---|---|
| **CR8** | 8 | 6 de 9 | **CR12** | 14 | 12 de 12 |
| **CG8** | 7 | 7 de 7 | **CG12** | 13 | 11 de 11 |
| **CE8** | 8 | 7 de 8 | **CE12** | 14 | 13 de 13 |
| **CA8** | 6 | 6 de 6 | **CA12** | 12 | 11 de 11 |
| **CN8** | 5 | 7 de 7 | **CN12** | 10 | 10 de 10 |
| **CC8** | 6 | 7 de 7 | **CC12** | 14 | 9 de 11 |
| **QR8** | 8 + 2 | 7 de 7 | **QR12** | 10 + 2 | 9 de 9 |
| **QG8** | 6 + 2 | 7 de 7 | **QG12** | 6 + 2 | 9 de 9 |
| **QE8** | 5 + 2 | 4 de 7 | **QE12** | 9 + 2 | 9 de 9 |
| **QA8** | 8 + 2 | 6 de 6 | **QA12** | 10 + 2 | 7 de 7 |
| **QN8** | 5 + 2 | 5 de 6 | **QN12** | 7 + 2 | 10 de 10 |
| **QC8** | 8 + 2 | 6 de 6 | **QC12** | 10 + 2 | 9 de 9 |
| **Cercado** | 14 | 7 de 7 | **Q16** | 16 + 2 | 8 de 10 |

(No quartel, «+ 2» é a cela de guarda.) O programa não conhece a altura debaixo de um lance de escada nem o corpo sentado:
é a primeira coisa que a C3 prova no motor.

---

## 3. O que o mundo já sabe, e onde se vê

### 3.1 Antes do desenho: a lei tem de acontecer

É o achado mais importante das leituras, e a primeira frente da onda. **Hoje a lei existe no código e quase nunca no mundo:**

| O que se mediu nos mundos prontos | Por quê | O que a onda muda |
|---|---|---|
| **Megalópole: 54 crimes, 54 sem cadeia**; 5 cadeias de pé, todas vazias. Metrópole: 47 de 47 [P] | a cidade do crime não tem cadeia: é o último desejo do planejador, podada pela obra grande (`js/village.js:1620, 1700–1708`); em Argos, 117 buscas sem achar um lote de 8 m; noutras, falta a pedra (30; `js/crime.js:41, 63`) | a cadeia ganha **a sua própria prioridade** (abaixo). **E enquanto não há cadeia: a cela de guarda do quartel** (2 lugares); e, sem quartel, **a marcha** até a cadeia do povo mais perto |
| **A pena não dura**: quem é preso às 23h sai à meia-noite, para uma rua escura (`js/crime.js:345`) | conta-se `S.day >= v.jailUntil` | contam-se **meios-dias vividos**; sai-se ao primeiro nascer do sol depois do último (t 0,02 a 0,05) |
| **O carcereiro dorme em casa**; a fuga só acontece de noite, ≈ 20 % por noite (`js/crime.js:497–503`) | não há turno | a casa tem catre e luz; o turno da noite entra medido |
| **431 guerreiros, nenhum no quartel** | ninguém os manda para lá | a noite de quartel (§3.4) |
| **A torre atira sozinha**, sem ninguém em cima (`js/war.js:1126–1143`), e o fogo dela arde sempre, em 214 torres, sem gastar nada (`js/render.js:1022, 2789`; `js/build3d.js:2182`) | `b.manned` é escrito (`js/economy.js:1140`) e ninguém o lê | a flecha tem dono. O fogo, só aceso, com lenha |
| **Um terço dos cativos são menores**: 16 de 34 no mundial; e 27 dos 28 habitantes de Delfos estão cativos **na sua própria cidade**, a 22 m das suas casas vazias [P] | `Wr.conquer` (`js/war.js:333`) leva a cidade inteira; `Wr.enslave` (`:360`) apaga a casa; a guerra florida até **escolhe** menores de 16 (`:622`) | nenhum menor, por nenhuma porta. Quem é tomado com a cidade fica cativo **em sua casa**; o cercado é de quem foi trazido de longe |
| **O resgate não existe** (busca vazia) | | a escada de Hamurábi (§3.6) |

**A cadeia no plano da cidade.** Não entra no `DEFENCE`: ali abafaria a poda das obras grandes na linha 1671. Entra no `want` **antes do curral e da taverna** só quando houve 2 crimes ou mais em 12 dias (a conta de hoje,
`js/crime.js:63`), a pedra existe, e o lote não foi recusado hoje (`set.semLote`, o dia da última busca vazia: uma busca por dia, não 117). *Prova:* Argos, 30 dias, com e sem a chave, contando os degraus de obra pública que cada um ergueu: os mesmos, ou um a menos.

**Quantos cabem, por uma porta só.** Hoje `BDEF.cadeia.cells` (4) é lido em dez linhas de três arquivos, que discordam entre si: `js/crime.js:33, 299, 369, 411, 493`, `js/interiors.js:1921, 2503, 2665`, `js/int-civicos.js:230, 235`. Ficam **`Cr.isJail(b)`** (cadeia, ou quartel com cela de guarda) e **`Cr.cells(b)`**: o
número de **lugares de dormir** de preso da planta (CR8 8, CG8 7, CE8 8, CA8 6, CN8 5, CC8 6; a cela de guarda, 2), um preso por palha, e a gaiola conta como sala. As dez linhas mudam **no primeiro commit da C0a**, com esta prova: dois presos num quartel, salva, abre, vivem três dias e saem.

**A pena em meios-dias.** `c.meiosDias` sobe quando o relógio passa t 0,375 com a pessoa na cela. Uma pena de *n* acaba no **primeiro nascer do sol depois de *n* meios-dias**. Uma pena de um dia dura assim entre 0,65 e 1,65 dias; nunca minutos. *Prova:* presos a t 0,1, 0,36, 0,5, 0,75 e 0,99, no passo, no salto, com o save no meio.

**Os degraus, em números** (`js/escala.js`; o de 8 é o de hoje):

| Degrau | n (casas) | Conta | Trabalho | Pede |
|---|---|---|---|---|
| cadeia, 8 m | 2 | madeira 18, pedra 30 (a de hoje) | 36 | tier 3 (a de hoje) |
| cadeia, 12 m (`k` 2,2) | 3 | madeira 40, pedra 66 | 80 | tier 4, 140 pessoas, a de 8 cheia em 3 dos últimos 12 dias |
| quartel, 8 m | 2 | madeira 34, pedra 18 (a de hoje) | 40 | o de hoje |
| quartel, 12 m (`k` 2,2) | 3 | madeira 75, pedra 40 | 88 | tier 4, 120 pessoas, 18 guerreiros com posto |
| quartel, 16 m (`k` 3,6; `kw` 4) | 4 | madeira 123, pedra 65 | 160 | tier 5, 200 pessoas, só na capital |
| torre do sinal, 8 m (`k` 3) | 2 | madeira 54, pedra 36 | 66 | capital, tier 4 |

Nenhum destes nasceria sozinho: `V.grow` só olha obra pública (`civic`, `temple`, `monument`; `js/village.js:886, 1535–1545`). Precisam de uma porta: **`V.lawWork(set)`**, chamada no `V.grow` depois das outras. Durante a obra os presos vão para a cela de guarda ou para a cadeia do
povo mais perto; os que dormem no quartel voltam para casa; as armas ficam no livro, no mesmo lugar. **A C0a mede dez sementes por 60 anos antes de alguém modelar um só de 12: se nascerem menos de três, os de 12 e de 16 ficam no papel, e a onda não perde nada.**

**As quinze chaves.** Cada mudança do mundo tem a sua (`G.Lei.off.<nome>`, só das provas), entra num commit seu, e é medida sozinha:

| Chave | O que muda | Mede-se com | O que se espera |
|---|---|---|---|
| `plano` | a prioridade da cadeia | Argos 30 dias; `degraus` | mais cadeias; obra pública igual |
| `cela` | a cela de guarda do quartel | `cadeia` a1 | «não havia cela» cai para perto de zero |
| `marcha` | o preso vai a pé a outra cidade | `cadeia` a1, a3 | idem |
| `pena` | meios-dias e nascer do sol | `cadeia` a2; crime por ano | presos ao mesmo tempo sobe; crimes por ano, ± 10 % ou menos |
| `menores` | nenhum menor preso nem cativo | `cercado` r1, r2 | cativos −30 a −47 % |
| `emcasa` | os cativos da cidade tomada em suas casas | Delfos 10 anos; `casa-cheia` | nascimentos e camas dentro de ± 10 % |
| `noite` | a noite de quartel | `sociedade-eco` | casais e nascimentos ± 10 % |
| `torre` | a flecha com dono | `torre` t5 | mortos de guerra ± 10 % |
| `facho` | o fogo que gasta lenha | madeira por povo | −2 % ou menos |
| `resgate` | as saídas pagas | moedas; cativos | menos cativos, moedas iguais (mudam de mão) |
| `visita` | quem vai à cadeia | `dia` | horas de trabalho −1 % ou menos |
| `turno` | o carcereiro à noite | `cadeia` a11 | fugas por ano ± 10 % |
| `colheita` | o perdão da colheita | presos no outono | poucos casos: conta-se |
| `palavra` | a praça que ouve | `juntar` | nada na economia |
| `incendio` | os presos soltos no fogo | `cadeia` a3 | nada |

**E uma medida de todas juntas**, no fim: dez sementes, 40 anos, `qa/oficio-eco.js` e `qa/sociedade-eco.js`: a gente, os nascimentos, os casais, os mortos de guerra, as moedas e a madeira, cada um a ± 10 % do mundo de antes. A impressão digital igual só se pede **com todas desligadas**. Uma que não couber na faixa
afina-se ou fica desligada, e a onda sai do mesmo jeito: o desenho vive com o que o mundo der.

**A marcha.** Até 45 casas de caminho (Argos a Corinto são 41; as outras medidas, 19 a 38 [P]). O tempo vem do **caminho**: comprimento dividido pelo passo, mais um quarto de folga; hoje um limite de 80 s põe o preso na cela de repente (`js/crime.js:299–345`). O guarda morre no caminho: o preso está solto, e
é fuga. Cai a noite: param na cidade mais perto do caminho. O save no meio: a marcha recomeça de onde estavam.

**O menor, porta por porta.** A idade é uma só, 18 (`G.Vg.grown`). `Wr.enslave` e `Wr.capture` passam a responder `true` ou `false`, e **quem chama tem de ler a resposta** (regra 1012): quase todas as portas mudam a
cidade da pessoa logo na linha seguinte, sem perguntar.

| Porta | Hoje | O que passa a acontecer a quem tem menos de 18 |
|---|---|---|
| `js/war.js:333` a conquista | cativo, sem casa | fica livre, da cidade nova, **na sua casa**, com os seus |
| `:366` a captura | levado | recusa antes de largar a tarefa dele e de mudar a cidade |
| `:521` a aceitação | aceite aos anos | já não acontece: não há menor cativo; o save de antes passa pelo primeiro dia |
| `:622` a guerra florida | é escolhido **por** ter menos de 16 | quem procura alvo salta-o: **nem golpe, nem laço** [K 1] |
| `:625`, `:832`, `:841` a leva de presos | serve quem tem 4 anos ou mais | só gente crescida, na escolha e no laço |
| `js/army.js:832` a hoste | igual | igual |
| `js/politics.js:744, 1175` um povo que se desfaz | cativo desde os 14 | vai com a família, livre |
| `js/village.js:2459` perdido em terra inimiga | cativo | fica nessa cidade, livre; o dia da cidade lhe dá quem o crie |
| `js/fleets.js:481, 506` navio tomado, náufrago de batalha | cativo na capital do outro | desembarca livre, igual |
| `js/expeditions.js:861` quem fica para trás | cativo | não se escolhe um menor; se só houver menores, ninguém fica |
| `js/expeditions.js:1405` náufrago | cativo | o ramo do hóspede, que já existe: água, comida e um canto perto do fogo |
| `js/story-deeds.js:320`, `js/story-lib.js:617` as histórias | cativo | a história escolhe outra pessoa, ou não acontece |
| `js/devmode.js:258` a mão de quem prova | cativo | recusa, e diz por quê |

A C0b refaz esta lista com uma busca por `enslave(`, `capture(` e `captive =`: `js/activity.js:875–876` já embrulha o `G.War.enslave` e tem de devolver a resposta.

**E quem cria o menor.** O `js/soc-tutela.js:18, 41–57` dá um tutor a quem perdeu pai e mãe. «Não ter quem o crie» passa a ser: **nenhum dos pais vivo, livre e na mesma cidade**. Quando um deles volta, o tutor devolve a criança no dia da cidade. Os menores já cativos de um mundo guardado saem no **primeiro dia** depois de abrir
(nunca no load, L-419): com um parente adulto livre, para a casa dele; senão, pela `G.Tutela.adota`, e visitam os pais à cerca. *Prova:* uma razia que deixa uma criança só; o save; o resgate da mãe; a criança em casa dela no dia seguinte.

**Quem fica cativo em casa** guarda o `v.home` (o `Wr.enslave` só o apaga, `js/war.js:362`, quando a pessoa é levada). É a mudança mais funda, porque muita gente lê essa casa. Uma leitura só, **`G.War.keptHome(v)`** (cativo na cidade de onde é), e estes a perguntam: `js/village.js:1613` (a conta das camas), `:1802` (o papel de cativo),
`:2072` (o repartidor de casas), `js/villagers.js:2139, 2200` (o sono, o ir para casa), `js/act-casa.js:48, 50` (quem mora, quem paga) e, no mesmo arquivo, `K.plan`, `K.heldFor` e a fila, `js/life.js:640` (o par, os filhos). **Um dono só: a C7.** *Prova:* Delfos, dez anos: ninguém ao relento, nenhuma casa com duas famílias que não as teve.

**O cercado cheio.** São 14 lugares. `G.War.penRoom(set)` diz quantos há; sem lugar, **ninguém é tomado**: quem ia ser levado foge. O lugar é dado pelo repartidor de sempre (`In.places`), sem sorteio.

### 3.2 Causa → o que se vê → onde → quem lê

| A causa (o mundo) | O que se vê | Onde | Quem lê |
|---|---|---|---|
| **A cadeia** | | | |
| `b.passou[]` com fim `cumpriu` ou `perdao` | uma tira a mais, clara, com a ponta solta; em 4 dias escurece | a árvore das amarras, à porta (24 no máximo; a mais velha cai) | quem passa na rua, a ≈ 15 m; o juiz (34) |
| `b.passou[]` com fim `fugiu` | uma tira cortada, no chão da guarda | por dentro, debaixo da tábua | o carcereiro, o corpo |
| cada um de `b.passou[]` | **um** desenho da vida dele: o ofício, os filhos, a estrada de quem veio de longe, dois traços se ama alguém | o chão da cela comum, ≤ 6 à vista | quem se senta ali |
| `c.meiosDias` do preso | os traços dele: 0 a 3 | a parede ao lado da palha dele, à altura de quem está sentado | o corpo |
| `c.guardado` | a coisa verdadeira, pelo `G.ItemArt`; senão o manto ou o chapéu | o prego dele, na tábua, **em frente da grade** | a família, o ladrão (34) |
| `c.guardado` devolvido | o prego vazio, com a sombra | a tábua | todos |
| `c.visitas[]` de hoje | o banco de fora ocupado; a tigela **da casa dela** na mesa da visita; o pano que a tapava, dobrado | a mesa da visita | a família, o corpo |
| ninguém veio até t 0,70 | a tigela da cidade, igual para todos (código `preso`, que já existe) | ao lado da palha | |
| há crianças de quem está preso | uma, com um adulto, **do lado de fora**, no banco do rasgo | a rua | |
| espera a palavra do governante (`c.st`) | está na cela de espera | | o corpo |
| ninguém preso | tudo limpo, **duas ou três** palhas enroladas a um canto, a segunda porta aberta | | todos: **é o caso comum** |
| a bolsa do povo; `Cr.sentence(f).days` | §3.5 | | |
| **O quartel** | | | |
| `G.Quartel.gente(b)` (abaixo) | o escudo de cada um, com o seu sinal | a parede; na egípcia, os trilhos | o comandante (29) |
| está de serviço fora, ou em campanha | a marca mais clara do escudo; o pano dobrado no catre | | a família |
| morreu, há 12 dias ou menos (`b.qt`) | o catre só com as cordas; em cima, **uma** coisa pequena dele | | quem lá dorme |
| `alarmT > 0` | o armeiro vazio, a porta aberta de par em par, um banco caído | | |
| o soldo pago hoje (livro, `js/polity.js:222, 410`) | a arca aberta | ao pé do estandarte | |
| o povo não pagou | a arca aberta e vazia: um dia só | | todos |
| `f.stock` das armas (`G.Atmos.guardado`) | quantas, e de que metal | o armeiro | o ferreiro, o comandante |
| guerra, e contra quem | o quadro da ordem: tabuinhas com o sinal do outro povo | junto da porta | |
| **A torre** | | | |
| lenha da torre, 0 a 6 (o livro, `b:`) | a pilha, contada | o pé | quem sobe |
| vigia lá em cima | um vulto no parapeito, de noite contra o céu | o alto, visto da rua | todos |
| `b.facho.st === 'aceso'` | o fogo, a luz nas nuvens baixas, a fumaça de dia | o alto; visto de 30 casas de noite, 22 de dia | as outras torres (33), a cidade |
| sem lenha, ou chuva forte | o cesto escuro, molhado | | |
| **O cercado** | | | |
| `v.captive.home` | com quem cada um se senta | três ninhos | |
| `cercado-fogo` pago | o fogo | o meio | |
| `G.Lacos` com alguém da cidade, ou família em visita | gente no banco de fora; as mãos no recanto | o canto sudeste | |
| o corpo deu água | o jarro que ficou | junto do cocho | |
| `G.War.resgate(v)` com quem pague | um molho pequeno com o sinal dele, no poste do portão | por fora | o mercador, o negociador (36) |
| quem aceitou, foi resgatado ou voltou | **o lugar dele, varrido** | | |
| **A praça** | | | |
| `set.palavra` (`pena` ou `perdao`, 20 s) | quem julga no assento, quem ouve na laje, até 24 em volta | a pedra | todos; o boato |

**`G.Quartel.gente(b)`** é uma leitura pura, feita antes de se desenhar o primeiro escudo (C0a): os guerreiros **livres** da cidade, do que tem o posto há mais tempo ao mais novo, desempatados pelo id, repartidos pelos quartéis dela e cortados no número de ganchos. O mundo de hoje não serve: `E.place` zera o `v.job` de quem não tem ofício
de posto (`js/economy.js:383–398`), e o `v.job` de um guerreiro nunca diz «este quartel».

**A coisa guardada é um lugar do livro.** `c.guardado` não é uma lembrança: é o lugar `'gd:'` do `G.Depot` (letra nova, só do `lei-visita.js`; o `'c:'` já é das carroças, `js/city.js:663`), com a coisa dentro. Solto, volta para a mochila dele; morto, vai para a família; fugido, fica no prego e pode ir-se buscar; ruína, cai no chão. O registro de crimes tem 60 linhas (`js/crime.js`): **só se apaga um
crime já fechado**, ou a coisa perdia o dono.

**Nada disto se inventa:** cada linha tem a sua no `CAUSA` do `qa/dentro-inv.js`, e uma coisa sem causa não se desenha.

**E não se mostra tudo ao mesmo tempo.** Num olhar: **uma peça, um fato de agora, uma voz baixa.** Uma cadeia de 8 m tem no máximo sete manchas (a peça, a segunda porta, a tábua, a mesa da visita, a palha, o desenho do chão, a luz do guarda). A que não couber, espera.

### 3.3 Quando duas causas querem o mesmo lugar

1. **O prego de uma pessoa:** a coisa verdadeira; senão o manto; nunca os dois.
2. **A tábua cheia** (mais presos do que pregos): os que chegaram primeiro; os outros, dobrado embaixo.
3. **O chão da cela comum:** os seis desenhos mais novos, nunca sob uma palha nem em cima uns dos outros.
4. **A mesa da visita:** a visita de agora; depois a tigela que ficou; depois nada.
5. **O catre do quartel:** quem lá dorme hoje; senão o luto (12 dias); senão o pano de quem está fora; senão vazio e feito. Com três homens por catre, o luto ganha ao pano: é a notícia maior.
6. **Os escudos:** 12 ganchos no de 8, 18 no de 12, 30 no de 16; os que lá têm o posto há mais tempo. Por cidade, 18 escudos ao todo fora da capital.
7. **O cesto da torre:** o alarme ganha à paz.
8. **A pedra da palavra:** um caso de cada vez; o perdão antes da pena.

### 3.4 A noite de quartel

Nenhum soldado sai de casa: o `v.home` não se mexe. Uma noite em três, `(G.hash(v.id) + S.day) % 3 === 0`, quem é do `G.Quartel.gente(b)` fica lá para dormir, com a mesma hora e o mesmo sono de sempre, só noutro lugar. Não fica quem tem um filho com menos de dois
anos, quem está doente ou de luto, nem o corpo do deus.

**E se tocar o alarme?** Hoje quem está dentro de um prédio não conta como defesa (`!o.inside`, `js/war.js:832`): seria trancar o exército no dia da guerra. Quem dorme no quartel **acorda ao alarme e está na rua, armado, em 6 segundos, pela porta**. *Prova:* uma razia de noite com seis dormindo lá dentro; os mortos da cidade, iguais ou menos.

### 3.5 A bolsa que se vê, e o governo que não é bolsa (D-1226)

**De quem é?** Do povo. Por isso a regra é nova: `In.wealthRule('cadeia' | 'quartel' | 'torre', …)` (o motor: `js/interiors.js`, D-992) lê duas
coisas, no dia da cidade: as **moedas do tesouro por adulto** e a **pedra** em estoque. Nunca a riqueza de quem está preso. Para começar, 3 e
9 moedas por adulto; a C3 conta os sete mundos e ajusta as marcas até que nenhuma das três bolsas tenha menos de uma cidade em cinco (na
megalópole, Hrafn tem 2.107 moedas e Tenochtitlán 304 [P]: é o par da prova das duas cidades).

| | Pobre | Remediada | Rica |
|---|---|---|---|
| a parede | cal, terra, adobe ou tora, bem alisada; **sem barra de cor** | a barra do povo, só na guarda | a barra pintada, o canto lavrado |
| o chão | terra batida, varrida | tábua ou esteira | laje, só da pedra que o povo tem |
| a grade | paus com casca, amarrados | paus lavrados, encaixados | os mesmos, com o cimo entalhado |
| a cama do preso | palha nova, um pano | esteira e manta | esteira, manta, um banquinho |
| o catre do soldado | cordas e pele | tábua e lã | o mesmo, com a arca dele aos pés |
| a luz | a do sol, e uma luz do guarda | duas | uma por passagem |
| por fora | um degrau gasto, um ramo verde na porta | o banco de fora | o banco com sombra |
| **o que não muda** | **a luz do povo, a peça, a árvore, os dois bancos iguais, a limpeza** | | |

**E o governo é outra coisa.** `Cr.sentence(f).days` diz quanto se espera; a bolsa diz em que se dorme. Põem-se as duas lado a lado, e quem passa na rua entende sem ler nada:

![A cadeia de um conselho pobre; a cadeia de um tirano rico](onda-c/dois-governos.png)

*À esquerda, adobe e telhado de palha; a porta aberta, o carcereiro ao sol, a árvore vestida até o chão. À direita, cal; a porta mal aberta, um guarda armado, três pessoas no banco esperando notícias, e três tiras na árvore.*

**As outras três perguntas.** *Tem a cidade?* Cada metal, pano e azeite pelo `G.Origem.matOK` e pelo livro: a tranca e as chaves são
de madeira, corda ou osso onde não houve metal (hoje o armeiro, o balde, as chaves e as barras das janelas são de ferro em todos os povos [D §3];
corrige-se aqui). *Em que rua?* `G.Urban.is(q, 'perigoso')` põe um segundo banco fora e a luz acesa. *Em que cidade?* O degrau.

### 3.6 As saídas do cercado, e quem paga

Quatro, e o cercado nunca é um beco: a **paz** (`G.War.homecoming`), a **aceitação** ao fim dos anos (`js/war.js:521`), a **fuga** (`:530`), e a nova,
o **resgate**. `G.War.resgate(v)` é uma pergunta pura, que responde `{ quem, preço, porquê }` pela escada de Hamurábi, que tem mais de 3.700 anos e já trazia a moral dentro: **a casa dele**, se
tem com quê; senão **o templo da sua cidade**; senão **o palácio**. E a casa, o campo e o pomar **nunca** se dão em resgate: a lei antiga dizia-o
assim [H §6.3]. Paga-se pelo livro (`resgate`), e a casa que pagou fica mais pobre à vista de todos, com um lugar cheio à mesa. Quem negocia é o
mercador (patch 36); nesta onda, a família do mundo fá-lo sozinha, uma por cidade e por estação, e o corpo do jogador pode fazê-lo pela mão.

**A porta da misericórdia**, para o corpo que passa, quatro verbos: **dar água** (um gesto; ninguém a cobra), **dar pão** (pelo livro, da
mochila), **dizer uma palavra** (o nome da cidade de onde vieram: quem ouve levanta a cabeça), **abrir o portão** (com a mão na tranca três
segundos; quem quiser foge, com quem o viu fazer: é crime, com testemunhas, e é a coisa mais lembrada que o seu personagem pode fazer).

### 3.7 Três retratos, para afinar o ouvido

- **A cadeia de uma aldeia grega, vazia.** As três portas abertas no mesmo eixo. Na sala do fundo a cama tem a manta dobrada; os banquinhos ficaram como os deixaram. O sol está no chão, onde
  cabe mais um. Três tiras no tronco da porta; a mais nova ainda clara. O carcereiro varre.
- **O quartel de uma cidade em guerra, às dez da manhã.** Oito marcas claras na parede, à altura do peito, sete vazias. Seis catres com o
  pano dobrado. Um sem nada, só as cordas, e em cima dele uma flauta. A arca do soldo aberta e vazia. Ninguém fala: não está lá ninguém.
- **O cercado, ao cair da tarde.** Três ninhos. O fogo é pequeno. Uma mulher de fora sentou-se no banco e tem a mão entre os paus; do lado de dentro
  está o irmão. Não dizem nada. Do outro lado da rua acendem-se as lamparinas.

---

## 4. O lugar pela hora, pela estação, pela guerra e pela paz

| Hora do dia | A cadeia | O quartel | A torre | O cercado |
|---|---|---|---|---|
| 0,97–0,05 a madrugada | a luz do guarda, uma; **ao primeiro sol abre-se a porta a quem cumpriu** | roncos; o último turno chega | um turno acaba, outro sobe | as brasas |
| 0,05–0,10 | o guarda conta em voz alta; as palhas enrolam-se | a fila da panela | a lenha sobe, se falta | as esteiras enroladas, os ninhos |
| 0,10–0,30 a manhã | **a farinha no ar** nas primeiras cidades; os presos no pátio, nas de governo justo | o treino, na areia ou na rua | olha-se | quem trabalha sai com o feitor |
| 0,30–0,55 o meio do dia | **a luz de cada povo na sua peça**; quem é ouvido, é agora | a sesta, o couro, o óleo | o jogo no chão | a sombra do telheiro |
| 0,55–0,72 a tarde | **a visita**: a tigela, o banco de fora cheio | as armas contadas e penduradas | a cidade inteira de ouro | a família no recanto; a voz |
| 0,74–0,97 a noite | **uma chama só, do lado de fora da grade** | quem lá dorme hoje; o fogo; a conversa | o vulto contra o céu | o fogo |

**A noite da cadeia** faz-se com três coisas e mais nenhuma. *A sombra das barras:* quando o guarda faz a ronda com a lamparina, a sombra da grade gira no teto da cela, devagar, e volta. *A lua*, pelo mesmo rasgo, a ≈ 0,60 m de onde esteve o sol, fraca e azul:
o jogo já sabe onde ela está (`G.Ceu.moonDir`), e isso acontece uma noite em oito. *E o escuro*, que se deixa ficar escuro.

**O som** (`G.Audio.scene`; cada som com o seu dono, regra 53): pelo rasgo entra **a rua**, com o que nela há; de manhã alguém **conta em voz alta**; **a chave ouve-se antes da pessoa**, três segundos antes de ela aparecer; em Roma, água; na mó, pedra. Uma cadeia vazia não é muda: ouve-se a cidade, de longe.

**A estação:** o sol do jogo faz **o mesmo caminho o ano inteiro** (`js/ceu.js:39–51`: a hora, e nenhum dia), e por isso as contas do §2.12 valem
sempre. O que muda é o que o mundo já faz mudar: o frio põe o pano nos ombros, a manta dobrada na palha, o
quebra-vento, o fogo do salão mais alto; a chuva apaga o facho em dez segundos e enche o cocho; a colheita **pede de volta os presos** (os papiros
gregos do Egito estão cheios desse pedido [H §2.4]): com o celeiro esperando braços, quem está por furto sai um nascer do sol mais cedo, dito na praça. É da C7, com a sua chave (`colheita`); se a medida mostrar menos de um caso por povo em dez anos, corta-se.

**A guerra:** a segunda porta da cadeia abre-se se o prédio arde ou é tomado, e os presos saem **livres de fuga** (o `runCela`, `js/crime.js:369–411`, já larga quem perdeu o prédio); o quartel
esvazia-se e diz quantos; a torre acende; o cercado enche. **A paz:** o fogo da torre pode dizer a paz (na Babilônia o perdão das dívidas anunciava-se
com uma tocha [H §6.4]); o portão abre-se e a gente vai a pé para casa; doze dias depois, os catres voltam a ter pano.

**Como se faz, sem refazer a planta:**
1. **A planta não sabe que horas são, nem quem lá está**, nem se há guerra. A chave é a de sempre (o prédio, o registro, a bolsa).
2. **O que troca muito é da camada viva** (`Dc.vivo(b)`, da frente B6 da onda B; **ainda não existe no código**: §7): as coisas nos pregos, as palhas enroladas, os escudos, os panos, a tigela,
   a arca, a pilha de lenha, o jarro. Ligam-se e desligam-se a cada meio segundo num prédio aberto.
3. **O que troca pouco entra na assinatura:** a árvore, os desenhos do chão, o quadro das torres, a bolsa.
4. **A palha é `noite: 1`** (da B0; também ainda não existe): o lugar existe sempre, mas de dia não é sólida e o chão está livre.
5. **O sol é a luz do jogo**, com a janela de verdade: não há peça de sol. O que é novo é a **mancha exata** (§5.4), que é desenho e nada mais.
6. **A rua da cadeia:** a visita vai pela vontade dela (`G.Vg.want('visita', …)`), como quem vai aos banhos: ninguém manda gente a uma cadeia para a
   encher.

---

## 5. As peças, a parede, a luz, o lado de fora

### 5.1 Os móveis (família nova `lei` no `pacotes.py`; `js/movelmesh-lei.js`)

Largura × fundo × altura, em metros. A coluna «Mod.» diz quantos modelos se fazem; o material de cada um sai do `G.Origem.matOK`, e é ele que faz a diferença entre os
povos onde a forma é a mesma. Os pacotes de hoje pesam ≈ 12,5 KB por móvel e ≈ 9 KB por coisa [M: 72 modelos em 894 KB na taverna].

| Peça | Povo | L × F × A | Mod. | Lugares de uso | Âncoras | Triângulos |
|---|---|---|---|---|---|---|
| `palha-lei` (palha, esteira, junco) | todos | 0,70 × 1,80 × 0,08 | 3 | `deitar` (`noite: 1`) | `riscos` | 160 a 220 |
| `grade-porta` (folha de paus) | três feitios | 0,86 × 0,07 × 2,05 | 3 | — (é porta) | `tranca` | 600 |
| `segunda-porta` (folha larga, com tranca) | três feitios | 0,95 a 1,40 × 0,09 × 2,05 | 3 | — | `tranca`, `chaves` | 600 |
| `gaiola` (módulo de paus Ø 0,11, seis lados) | asteca | 1,20 × 0,14 × 2,10 | 1 | — (parede vazada) | — | **350; de longe 80; por instâncias** |
| `mesa-visita` (o vão inteiro: tábua, grade, vão da tigela 0,30 × 0,25) | três acabamentos | 0,41 × 1,10 × 1,60 | 3 | `sentar` de um lado e do outro | `tigela`, `pano`, `mao` | 900 |
| `tabua-pregos` (seis cavilhas, a cada 0,19) | todos | 1,20 × 0,08 × 0,12, a 1,45 do chão | 2 | `guardar` | `prego1` a `prego6` | 260 |
| `arvore-amarras`: **só o tronco**, vivo, com três brotos (a copa é de uma forma de planta que já existe) | todos menos o Egito e as primeiras cidades | Ø 0,30 × 2,60 | 3 | `enrolar` | `f1` a `f24`, do chão a 1,90 | 700 |
| `fila-rolos` (o Egito) · `cordao-fichas` (primeiras cidades) | um cada | 2,40 × 0,35 × 0,30 · 1,00 × 0,05, a 1,60 | 2 | `pousar`, `pendurar` | `f1` a `f24` | 200 · 160 |
| `anel-agua` | romano | 1,10 × 1,10 × 0,45 | 1 | `beber`, `sentar` ×2 | `agua` | 1.400 |
| `banco-dois` (dois assentos cavados) | romano | 1,30 × 0,40 × 0,45 | 1 | `sentar` ×2 | — | 300 |
| `cama-baixa` | grego | 0,85 × 1,95 × 0,38 | 1 | `deitar`, `sentar` ×2 | `manta` | 700 |
| `banquinho-amigo` (três, desiguais) | grego | 0,38 × 0,36 × 0,42 | 3 | `sentar` | — | 220 |
| `banco-amigos` (gasto em três lugares) | todos | 2,40 × 0,36 × 0,45 (o nórdico, 1,30) | 1 | `sentar` ×3 | — | 280 |
| `tina-lavar` | grego | Ø 0,70 × 0,45 | 1 | `lavar` | `agua` | 700 |
| `posto-registro` | egípcio | 1,00 × 0,75 × 0,45 | 1 | `escrever` | `rolo`, `fichas` | 1.800 |
| `toldo-riscado` (tiras de 0,42, frestas de 0,05, uma abertura) | egípcio | 4,00 × 2,70, a 2,60 | 1 | — | — | 400 |
| `assento-juiz` (assento e encosto de palha) | asteca | 0,56 × 0,50 × 0,95 | 1 | `julgar` | `livro` | 900 |
| `mesa-balanca` | nórdico | 1,20 × 0,70 × 0,78 | 1 | `pesar` | `balanca`, `prata` | 600 |
| `janela-amigo` (caixilho, tábua e banco de dentro) | nórdico | 0,90 × 0,45 × 1,80 | 1 | `sentar` | `mao` | 500 |
| `mo-sela` | primeiras cidades | 0,45 × 0,75 × 0,30 | 1 | `moer` | `grao`, `farinha` | 900 (a da onda B, se já existir) |
| `catre` | cordas · tábua · barro | 0,80 × 1,90 × 0,45 | 3 | `deitar` | `pano`, `coisa` | 700 |
| `banco-corrido` (o lugar de 1,00) | nórdico | 1,00 × 1,95 × 0,45 | 1 | `deitar`, `sentar` | `pano`, `coisa` | 500 |
| `armeiro` (vazio) | três | 1,60 × 0,50 × 1,60 | 3 | `pegar`, `guardar` | `h1` a `h8`, `e1` a `e4` | 500 |
| `ganchos-escudo` (fiada de seis; também o trilho no chão, do Egito) | dois | 2,40 × 0,10 (o trilho, 2,88 × 0,22) | 2 | — | `s1` a `s6` | 300 |
| `poste-treino` | todos | 0,50 × 0,50 × 1,80 | 1 | `treinar` ×2 | — | 600 |
| `nicho-estandarte` | romano, egípcio | 1,40 × 0,55 × 2,20 | 2 | `velar` | `haste` | 1.600 |
| `relogio-agua` · `banco-marcado` | grego | 0,42 × 0,42 × 0,90 · 1,90 × 0,42 | 2 | `ver` · `sentar` ×3 | — | 500 · 300 |
| `guerreiro-aguia` (vitrine, só no de 12) | asteca | 0,70 × 0,62 × 1,75 | 1 | — | — | 5.500 |
| `tambor-pe` | asteca | Ø 0,56 × 1,10 | 1 | `tocar` | — | 700 |
| `banco-alto` | nórdico | 1,10 × 0,55 × 1,30 | 1 | `sentar` | — | 700 |
| `jarro-canudos` · `banco-barro` | primeiras cidades | Ø 0,60 × 0,95 · 0,45 × 1,60 | 2 | `beber` ×4 · `sentar` ×3 | `c1` a `c8` | 900 · 160 |
| `quadro-ordem` (também o das fichas da ração) | todos | 1,40 × 0,08 × 0,90 | 1 | `ler` | `t1` a `t6`, `senha` | 260 |
| `escada-mao` (lance de 2,75, com alçapão) | todos | 0,60 × 0,60 | 1 | `subir` | — | 400 |
| `cesto-fogo` (barro; metal onde houve) | dois tamanhos | Ø 0,60 e Ø 1,00 | 2 | `acender`, `alimentar` | `chama` | 900 |
| `lenha-coberta` | todos | 0,90 × 0,60 × 0,70 | 1 | `guardar` | `n1` a `n6` | 500 |
| `quadro-torres` | capital | 1,60 × 0,70 × 0,74 | 1 | `ler` | `p1` a `p24` | 600 |
| `telheiro` (2 esteios, a cerca e a palha) | cercado | 4,00 × 2,40 × 2,20 | 1 | — | — | 700 |
| `cocho-agua` | cercado | 0,95 × 0,42 × 0,45 | 1 | `beber` ×2 | `agua`, `jarro` | 300 |
| `quebra-vento` (ramos trançados) | cercado | 1,30 × 0,12 × 1,10 | 1 | — | — | 600 |
| `pedra-palavra` · `laje-ouvir` | todos | 1,60 × 1,20 × 0,45 · 0,80 × 0,80 × 0,05 | 2 | `julgar` · `ouvir` | — | 500 · 60 |
| `estrado-palavra` (romano) · `circulo-varas` (nórdico) | um cada | 2,00 × 1,40 × 0,60 · Ø 5,00 | 2 | `julgar` | — | 600 · 1.400 |

**São 66 modelos, ≤ 1,1 MB.** Já existem e usam-se: `banco`, `banquinho`, `mesa`, `arca`, `talha`, `suporte`, `lar`, `fogao`, `fogo-comprido`, `forno` (o da onda B; se ela vier depois, o `fogao`), `estandarte-<povo>` (passa do
pacote da taverna para o `comum`), `mesa-escriba` (a do palácio).

**A árvore das amarras tem uma forma só**, e é regra (1033): faixas **deitadas**, enroladas no tronco, justas, do chão a 1,90 m; **ponta solta de um palmo só na mais nova**. Nenhuma faixa num galho, nenhuma pendurada, nenhuma em laço ou argola. *Prova de
gente:* mostra-se a foto a quem não conhece o jogo e pergunta-se o que é. Se alguém disser outra coisa que não «uma árvore com fitas» ou «com cordas enroladas», volta à oficina.

### 5.2 As coisas da decoração (`js/decomesh-lei.js`; 20 modelos, ≤ 0,3 MB; família `lei` do `DECO`)

`faixa-amarra` (uma volta no tronco; corda, couro ou pano; nova com ponta, velha sem: 2 modelos, 90, por instâncias), `amarra-cortada` (100), `rolo-corda` (200), `ficha-polegar` (60),
`chaves` (madeira, osso ou metal; 250), `tabuinha` (60), `tabuinha-senha` (60), `fichas` (200), `prata-cortada` (200), `balanca` (900; os pratos cheios só com prata no livro),
`livro-dobrado` (300), `frasco-raspadeira` (250), `manta-dobrada`, `manta-aberta`, `cordas-nuas` (os três estados do catre; ≤ 400 cada), `trouxa` (250), `fogo-gravetos` (400),
`palha-enrolada` (200), `vassoura` (200). **Pintadas, sem triângulos:** a marca clara de cada escudo, a sombra do prego (a da onda B), os desenhos do chão, os traços.

**A regra que poupa metade da onda** [D §3]: *tudo o que uma pessoa carrega, na parede ou no chão, vem do `G.ItemArt`, nunca de um modelo
novo.* A espada, o escudo, o chapéu, a flauta, o machado: o que está no prego **é o dele**. O escudo do Egito é o do `G.ItemArt` na medida alta (1,40 a 1,60 m).

**O atlas da lei:** uma figura só, `arte/lei-sinais.png` → `js/lei-atlas.js`, 1.024 × 1.024 em 144 quadros de 85 pontos: **72 sinais** (doze de cada povo) e **72 desenhos de chão** (doze de cada povo). Pintado à mão pela oficina (C2), num canal só (a cor
vem do lugar), ≤ 250 KB no disco, 1,4 MB na placa. O escudo leva o seu quadro num atributo da instância (`aSinal`), e uma de quatro cores, pelo `G.hash` do id, e um risco por
batalha (`v.vet`). A linha dele vai no `arte/LICENCAS.md` e no `ORIGEM.md`. Nenhum sinal que se possa confundir com um de ódio; a lista dos doze de cada povo passa pelo diretor antes de ir para o forno.

### 5.3 As paredes, os chãos, os tetos

Zero texturas de parede novas: os materiais de dentro que já há (`arte/mat_dentro.py`). A barra do povo vem da B4, e **só entra da bolsa remediada para cima**. A grade deixa de ser um modelo de
ferro (`gradeGeo`, `js/build3d.js:4054`) e passa a ser de paus. A parede da cela tem a marca de quem ali se encosta: um palmo mais escuro, de 0,40 a 0,90 m,
junto de cada palha. **Na romana, a parede do fundo é cal lisa e nua**: é a tela da água. O teto da casa asteca e do salão nórdico é negro de fumaça. A cadeia é **limpa** nos seis povos: não há palha podre, nem rato, nem
mancha.

### 5.4 A luz

1. **O rasgo escolhe-se pelo mundo, não pela planta.** A receita lê de que lado está o sul (`rec.s` e `rec.pw`) e põe os rasgos na parede de fora que mais olha para ele: sul, senão leste, senão oeste. **Um arranjo das celas por quadrante** (porta a sul, a
   leste, a oeste, a norte), os quatro no catálogo. Se nenhuma parede livre servir, a cela tem luz de céu, de um vão alto; **nunca uma mancha falsa**.
2. **Só o sol alto conta** (t 0,28 a 0,44, das 10h45 às 13h45). Com o vizinho a uma casa (4 m), um prédio de 6 m de alto deixa passar o sol das 8h46 às 15h41; um sobrado de 8,4 m, das 10h43 às 13h44; uma ínsula de 14 m, nunca [M]. A receita não sabe o que se vai construir em frente: põe
   o rasgo tão alto quanto o teto deixa (peitoril a 1,70), e as peças têm a luz **por cima** (a fenda, a boca, o pátio), que o vizinho não tira. *Foto obrigatória:* a cadeia da megalópole com a casa em frente.
3. **A mancha exata** (frente C4). Hoje o sol já entra pela janela, pela sombra do mundo: dá uma bolha mole, e na Leve nada [D §4.1]. O que se
   pede é a conta do vão no sombreador de dentro (o que o `facho` do `js/sala3d.js:445+` já faz por ponto: um retângulo, a direção do sol, a
   penumbra), em até quatro vãos por prédio com `rasgo` ou `boca`. Fica nítida em todas as qualidades, **também no celular**. Custa ≤ 0,15 ms.
4. **O feixe no ar**: a malha do `K.fachos`, aberta a um interior comum com rasgo ou boca. Uma chamada; só com o sol no vão. Vê-se **só no asteca e nas primeiras cidades**: nas outras o ar está limpo (o estudo das três horas, no §1, desenha-o para se perceber de onde vem o sol).
5. **A água na parede:** a mesma conta, espelhada na água do anel (y 0,25), com a onda do `G.Agua`, sobre a parede do fundo. Sai da conta, não se pinta: a `qa/lei-sol.js` diz **onde** a mancha cai (§8).
6. **A parede vazada.** A grade e a gaiola são sólidas para o corpo e mais nada. A planta marca-as (`vaza: 1`, na porta ou na parede), e três leitores perguntam a essa marca: o olho (`js/cam3d.js:325`; a grade fica em trama, `C3.keepBoxes`), a luz (`G.Luz3D`) e a fala
   (`G.SocVerbos.parede`). É o único quadro da onda que hoje não se consegue: o olho no corredor, a pessoa atrás dos paus.
7. **À noite**: a luz do guarda, uma, do povo (`G.Atmos.LUZ`), só com o que queimar no livro, do lado de fora da grade.
8. **O quartel não tem rasgo nem feixe.**

### 5.5 Por fora

`js/forma-lei.js`, pura, no molde do `js/forma-saber.js` (o risco, a pintura e a planta saem da mesma conta, `In.byRisk`): **o deus, o 3D e a figura
de longe ficam iguais de uma vez**. Hoje a cadeia, o quartel e a torre são a mesma caixa com outro telhado (`js/build3d.js:1700, 2632, 2633, 2696`;
`js/forma.js:1089–1120`). Primeiro cadeia de 8, quartel de 8, torre de 4 e cercado, seis mãos; depois os maiores.

| Povo | Cadeia | Quartel | Torre |
|---|---|---|---|
| romano | bloco baixo de pedra à vista, porta recuada 0,60, um degrau | muro e portão de duas folhas; o frontão ao fundo do pátio | quadrada, 11,2 m, varanda de madeira a 9 m |
| grego | muro liso, porta larga recuada, banco de fora | pórtico de colunas sobre a rua, com os escudos | esbelta, de pedra lavrada, afina para cima; abrigo de colunas curtas |
| egípcio | recinto de adobe inclinado, um portão baixo | dois panos inclinados e as hastes | adobe claro, inclinada, cimalha larga, merlões redondos |
| asteca | casa sem janela sobre um degrau, boca no teto | três degraus, porta larga | três degraus de pedra, 9 m, casinha em cima |
| nórdico | casa de toras e relva, uma janela | casco de barco virado, 4,4 m por dentro | toras, abrigo aberto dos quatro lados, as escadas por fora |
| primeiras cidades | barro alisado, cantos redondos, o cordão de fichas | barro, com pilastras e o pátio à vista | tronco de pedra e barro, três pilastras |

**O que se senta do lado de fora é da planta**: o banco dos amigos, o do rasgo e os dois do cercado ficam dentro do lote e são lugares que se alcançam da rua, como a soleira (`plan.fora`, C3).

**O fogo da torre deixa de arder sempre** (`js/render.js:1022, 2789`, `js/build3d.js:2182`, `js/arch.js:1769`). As cidades de noite ficam mais escuras,
e isso muda o jogo inteiro: por isso vem junto com **a cidade de longe** (frente C5), que hoje também falta: do alto vê-se um em três telhados a 200
m, e nenhuma fumaça além de 80 m nem fogueira além de 60 [D §6]. Três peças de desenho, pela causa que já existe: até 160 fogos, 200 fumaças
de chaminé dobradas pelo vento, 300 janelas acesas. Serve a torre, o navio, a serra, tudo.

### 5.6 Os orçamentos

**A soma de cada planta de 8 m**, com as peças do §11, a casca, os escudos e as coisas [M: `tri.py`]:

| | Casca | Móveis | Paus e portas | Escudos | Coisas | **De perto** | **De longe** |
|---|---|---|---|---|---|---|---|
| CR8 | 3.160 | 7.260 | 2.400 | — | 2.600 | **15.400** | 5.000 |
| CG8 | 3.480 | 5.900 | 3.000 | — | 2.600 | **15.000** | 5.000 |
| CE8 | 2.940 | 6.460 | 2.400 | — | 2.600 | **14.400** | 4.600 |
| CA8 | 1.220 | 3.480 | 8.540 | — | 2.600 | **15.800** | 4.200 |
| CN8 | 2.620 | 5.400 | 1.200 | — | 2.600 | **11.800** | 3.800 |
| CC8 | 3.480 | 5.480 | 2.400 | — | 2.600 | **14.000** | 4.700 |
| o quartel de 8, o mais pesado (QR8) | 1.660 | 9.560 | 1.870 | 12 × 420 | 1.200 | **19.300** | 4.900 |
| CA12, a mais pesada das cadeias | 1.220 | 4.900 | 18.100 | — | 2.600 | **26.800** | 6.800 |
| QA12, com as duas águias | 2.820 | 17.400 | 600 | 18 × 420 | 1.200 | **29.600** | 7.600 |
| Q16 | 4.100 | 22.800 | 600 | 30 × 420 | 1.200 | **41.300** | 10.500 |
| a torre de 4 | 1.220 | 1.580 | — | — | 1.200 | **4.000** | 1.400 |

**Os tetos** saem daí, com um quinto de folga: cadeia de 8, **19 mil** de perto e 6 mil de longe; quartel de 8, **23 mil** e 6 mil; os de 12, 36 mil e 9 mil; o de 16, 50 mil e 13 mil; a torre, 5 mil.

| O resto | Triângulos | Desenhos | Tempo |
|---|---|---|---|
| por fora, cada prédio (perto / longe) | 2 a 6 mil / 150 a 220 | os do quarteirão, nenhum a mais | — |
| abrir uma cadeia ou um quartel de 8 | — | ≤ 30 | casca ≤ 25 ms, móveis ≤ 20, decoração ≤ 8, em fatias de 4 |
| a mancha exata | 12 a 24 | — | ≤ 0,15 ms |
| a cidade de longe | ≤ 1.000 | ≤ 3 | ≤ 0,4 ms na Alta |
| o fogo da torre (um volume, `G.Fogo3D`) | — | 1 | ≤ 0,3 ms |
| a planta | — | — | mediana ≤ 5 ms, a pior ≤ 60 |
| **o peso da onda no disco** | | | **≤ 1,7 MB**: móveis 1,1; coisas 0,3; o atlas 0,25 |

A C2 faz primeiro **um pacote de prova** com seis modelos, mede-o, e só então faz o resto. A cadeia não leva fachada nobre: `js/fachada3d.js:281` já pula os lotes de menos de 16 m, e pôr palácio na rua da cadeia é o que a D-1226 proíbe. **Exceção
única:** as duas águias do quartel asteca de 12 m, que são de barro.

---

## 6. O que cada ofício que vem encontra pronto

**Papéis novos**: `chefe-da-guarda`, `juiz`, `testemunha`, `acusado`, `familia`, `vigia`, `arqueiro`, `instrutor`, `cativo`,
`feitor`, `ferido`. **A receita diz o papel em cada peça** (D-993). Eles entram na lista `In.PAPEIS` **quando a frente O a trouxer: hoje não existe no código**, nem o `In.postoRule`; até lá a receita grava o papel na planta (que já o guarda) e ninguém o lê.

| Lugar: peça | `papel`: `faz` | O corpo já faz nesta onda | O patch |
|---|---|---|---|
| cadeia: mesa da guarda | `chefe-da-guarda`: `escrever` | ler quem está e por quanto | a guarda; o juiz lê as ocorrências (34) |
| cadeia: tábua dos pregos | `carcereiro`: `guardar`, `pegar` | reaver o que é seu | o ladrão (34) |
| cadeia: segunda porta | `carcereiro`: `velar` | — | a guarda |
| cadeia: mesa da visita | `familia` e `preso`: `sentar` | **dar comida, falar, ouvir o que se diz lá dentro** | o advogado e o juiz (34), o bardo |
| cadeia: quarto de ouvir, dois bancos | `juiz`: `ouvir`; `testemunha`: `depor` | **contar o que viu** (hoje conta-se sozinho, sem querer: `js/crime.js:441–457`) | 34 |
| cadeia: palha | `preso`: `deitar`, `olhar` | **cumprir a sua pena** (abaixo) | — |
| cadeia: a árvore | `preso` solto: `enrolar` | **enrolar a sua tira** | — |
| quartel: poste | `soldado`: `treinar`; `instrutor`: `mandar` | treinar (`js/act-servicos.js:731, 747`), agora no chão que houver: o pátio do egípcio, a areia do grego, a rua em frente nos outros | o guerreiro e o instrutor (29) |
| quartel: arca e mesa do soldo | `comandante`: `pagar` | — | o tesoureiro, o comandante (29, 33) |
| quartel: mesa do mapa (12 e 16) | `comandante`: `olhar` | ver o mapa do reino (`G.MapaUI`) | o comandante (33) |
| quartel de 16: catres dos feridos | `ferido`: `deitar`; ao lado, 0,45 × 0,45 livres | — | o curandeiro (38) |
| quartel: armeiro | `soldado`: `pegar`, `guardar` | — | o ferreiro, o intendente |
| torre: os quatro lados | `vigia`: `vigiar` | **subir, pousar as mãos, olhar longe** | o vigia; o pirata (36), o astrônomo (38) |
| torre: cesto | `vigia`: `acender` | **acender** (com a lenha dele; à toa é falta, e a cidade lembra) | a rede dos fogos (33) |
| torre: arca das flechas | `arqueiro`: `pegar` | — | o arqueiro (29) |
| torre do sinal: o quadro | `vigia`: `ler` | ler que torres se veem | 33 |
| cercado: recanto e portão | `familia`, `feitor`: `velar` | **água, pão, palavra, abrir** | o mercador (36), o capataz |
| praça: a pedra | `juiz`: `julgar`; `acusado`: `ouvir`; `testemunha`: `depor` | ouvir | o juiz (34), o arauto |

**O corpo que cumpre a própria pena.** Hoje, com o corpo preso, o jogo expulsa o jogador dele (`js/possess.js:62–66`), e quem manda na cela é a tarefa `cela`, que o corpo do deus não tem (a dele é `avatar`). Para poder ficar: `v.jail` posto; o `Cr.keeps` e o `Cr.update` aceitam, no lugar da tarefa, **o corpo estar na sala da
cela** (`G.Possess.onPlan`); **fuga é atravessar a porta da rua**; o load devolve-o à mesma palha. Vai na C0a, com a prova do save.

A barra «Cela» (`G.AcoesUI.bar('cela', …)`), por esta ordem: **Olhar para o prego** (a sua coisa, do outro lado da grade), **Sentar ao sol**, **Riscar a parede** (o traço de hoje, um), **Falar com quem está ao lado**, **Chamar o guarda**, **Dormir** (e o
dia passa); a visita dos seus vem mesmo; o relógio é a mancha. Um dia são pouco mais de doze minutos do corpo. **Sair do corpo pode-se
sempre**, com o botão de sempre. No fim, o guarda tira a coisa do prego e a devolve, e a última ação é na rua: **enrolar a tira na árvore**.

**O que se escreve agora, vazio, para quem vier:** `G.Facho.vizinhos(b)` (que torres se veem, com a distância; só se lê);
`G.AcoesUI.slot('cela' | 'quartel' | 'torre' | 'cerca', …)`; `G.War.resgate(v)`; `set.palavra`; `Cr.isJail`, `Cr.cells`; o muro de treino baixo.

---

## 7. As frentes

| Frente | O que entrega |
|---|---|
| **C0a — os contratos** | **nada muda no mundo.** Todos os campos vazios, as famílias `lei` no `pacotes.py`, `Cr.isJail`/`Cr.cells` e as dez linhas que hoje leem o `cells`, o lugar por palha, `Wr.enslave`/`capture` respondendo, `G.War.keptHome`, `G.War.penRoom`, `G.Quartel.gente`, o corpo na cela, as quinze chaves (desligadas), `qa/lei-inv.js`, o palco (`qa/visual/palco-lei.js`: seis povos, três bolsas, com e sem gente, uma cadeia com a casa em frente; nenhum mundo pronto tem um preso). E **a medida dos degraus** (§3.1): dez sementes × 60 anos |
| **C0b — a lei acontece** | as mudanças do mundo, **uma por commit, cada uma com a sua chave e a sua medida**: o plano da cadeia, a pena, a marcha, os menores (todas as portas), a tutela, a cela de guarda |
| **C1 — a mão de cada povo, por fora** | cadeia, quartel, torre e cercado, seis mãos, no 3D, no deus e ao longe; a pedra da palavra; depois os maiores, se a medida os deixou |
| **C2 — a oficina** | os móveis do §5.1, as coisas do §5.2, o atlas da lei |
| **C3 — as plantas** | as do §11 no motor: primeiro as doze de 8 m, as três torres e o cercado (que passa a prédio com planta e porta); os quatro quadrantes; os papéis; os vãos vazados; os lugares de fora; a regra da bolsa; a versão e o catálogo dos tipos |
| **C4 — o sol e a grade** | o rasgo, a mancha exata, o feixe, a água na parede; a parede vazada para o olho, a luz e a fala; o olho na escada da torre e no parapeito |
| **C5 — o fogo e a cidade de longe** | `G.Facho`, a flecha com dono, a lenha; as três peças de longe |
| **C6 — a vida da cadeia** | a visita, o prego, a tigela, o turno do carcereiro, a fala pela grade, as crianças do lado de fora; a decoração da cadeia; a barra «Cela»; o som de toda a onda; as poses de toda a onda |
| **C7 — o quartel, o cercado e a palavra** | a noite de quartel e o alarme, os três estados do catre, os escudos, a arca; os cativos em casa, o cercado por cidades, o resgate, os quatro verbos; a colheita; a palavra na praça |

**De quem é cada arquivo.** Um dono só; quem precisa de uma linha num arquivo alheio pede-a ao dono, com o texto pronto.

| Arquivo | Dono | Quem lhe pede |
|---|---|---|
| `js/crime.js`, `js/village.js`, `js/escala.js`, `js/save.js`, `js/justice.js`, `js/soc-tutela.js`, `arte/blender/pacotes.py` | C0 | C5 (a lenha), C6 (o turno), C7 (as camas dos cativos) |
| `js/politics.js`, `js/fleets.js`, `js/expeditions.js`, `js/story-deeds.js`, `js/story-lib.js`, `js/devmode.js`, `js/activity.js:875–876`, `js/siege.js:647` (só as linhas da tabela dos menores) | C0 | — |
| `js/war.js` | **C0 até a C0b acabar; depois C7** | C5: só a função `towers` (`:1126–1143`), num commit seu |
| `js/army.js` | C5 (`:166`, a conta de quem guarnece) | C0: a `:832`, a dos menores |
| `js/economy.js` (`:383–398`, `:1115–1141`, o posto do guarda) | C5 | C7 |
| `js/villagers.js`, `js/act-casa.js`, `js/life.js`, `js/act-servicos.js:731–748`, `js/court.js` | C7 | C6 (a vontade da visita entra pelo `G.Vg.want`, sem tocar no arquivo) |
| `js/act-quartel.js`, `js/dentro-quartel.js`, `js/cercado.js`, `js/lei-praca.js` (novos) | C7 | — |
| `js/forma-lei.js` (novo), as linhas destes tipos em `js/arch.js`, `js/render.js`, `js/forma.js`, `js/build3d.js` por fora | C1 | C4: a janela, por dentro do `build3d.js` |
| `arte/blender/moveis_lei.py`, `deco_lei.py`, `arte/lei-sinais.png` (novos) e o que eles geram | C2 | todas |
| `js/int-lei.js` (novo), `js/int-civicos.js`, `js/int-familias.js`, `js/int-moveis.js`, `js/interiors.js` | C3 (as linhas 1921, 2503 e 2665, no primeiro commit, são da C0a) | C0 |
| `js/luz3d.js`, `js/ceu3d.js`, `js/sala3d.js` (o facho), `js/cam3d.js`, `js/avatar.js` (as mãos no parapeito) | C4 | — |
| `js/facho.js`, `js/longe3d.js` (novos), `js/fx3d.js` | C5 | C7 (o fogo do cercado) |
| `js/lei-visita.js`, `js/dentro-cadeia.js`, `js/cela-ui.js` (novos), `js/soc-verbos.js`, `js/interact.js`, `js/modes.js` | C6 | C7 (os quatro verbos) |
| `js/possess.js` | C0a (o corpo na cela), depois C6 | — |
| `js/audio-src.js` (`G.Audio.ATO`, `scene`), `js/vida3d.js` (`TASK_OF`), os clipes, o `CAUSA` do `qa/dentro-inv.js` | **C6, por todas** | C5 (acender, vigiar), C7 (dormir no quartel, o cercado, a palavra) |
| `qa/AUDIT.md`, `qa/guard.js`, `index.html`, `ORIGEM.md`, `arte/LICENCAS.md` | cada frente a sua linha | — |

O `CLAUDE.md` ninguém toca: a linha nova vai na mensagem de quem junta.

**Os campos que a C0a publica, vazios, no primeiro commit:**

| Campo | Forma | Quem o enche | Vive em |
|---|---|---|---|
| `c.meiosDias`, `c.hora` | quantos meios-dias já viveu na cela; a hora em que foi preso | C0b | save (`S.crimes`) |
| `c.cama` | o lugar da planta em que dorme (um preso, uma palha) | C0a | save |
| `c.juiz`, `c.ouvido` | id de quem disse a pena; dia em que foi ouvido | C0b; C7 | save |
| `c.visitas` | `[{ quem, dia, k, n }]`, 6 no máximo | C6 | save |
| `c.guardado` | `{ k, n }` ou `null`: só a nota; a coisa está no lugar `'gd:'` do livro | C6 | save, e o livro |
| `b.passou` | `[{ id, dia, n, fim, oficio, filhos, longe, ama }]`, 24; `fim`: `cumpriu`, `perdao`, `fugiu`; os quatro últimos, lidos à saída, dizem que desenho é o dele; **uma memória, duas vistas** (a árvore e o chão) | C0b | save |
| `b.qt` | `[{ id, dia }]`, 24: quem tinha o posto ali e morreu | C0b (na morte: o registro dos mortos não diz a cidade, `js/village.js:2277`) | save |
| `b.facho` | `{ st, t0, por, ate }` | C5 | save |
| `b.lenha` | 0 a 6 | C5 | o livro (`b:`) |
| `set.palavra`, `set.semLote` | `{ kind, quem, juiz, t0, until }`; o dia da última busca vazia | C7; C0b | save |
| `Cr.isJail(b)`, `Cr.cells(b)`, `Cr.jailsOf(set)`, `G.War.keptHome(v)`, `G.War.penRoom(set)`, `G.Quartel.gente(b)` | leituras puras | C0a | derivado |
| `within(b).lei` | `{ amarras, chao, pregos, visita, palhas, escudos, catres, arca, ordem, lenha, grupos }`, vazio | C6 (cadeia), C7 (quartel, cercado), C5 (torre) | derivado |

**A ordem.**

```
C0a ─┬─ C0b (uma mudança por commit) ───────────┐
     ├─ C1 ──────────────┐                      │
     ├─ C2 ──────────────┤                      │
     ├─ C3 ── C4 ────────┼── C6 ──┐             │
     └─ C5 ──────────────┴── C7 ──┴── junta ────┴── a medida de todas ── os mundos prontos, as fotos
```

C1, C2, C3 e C5 andam ao mesmo tempo depois da C0a; a C2 pode começar já, que as medidas estão no §5 e no §11. **O desenho nunca espera pela C0b**: o palco lhe dá presos, soldados e cativos. A C4 começa
pelo sombreador e pela câmera, que não esperam ninguém, e fecha com as plantas da C3. A C6 e a C7 escrevem as regras puras logo contra os campos
vazios. Com quatro mãos: C0a; depois C0b, C2, C3, C1; depois C5, C4, C6, C7. **Primeiro uma torre, um rasgo e uma
grade**: três protótipos, antes de se fazer dezoito.

**Do que depende.** Quatro nomes que este contrato usa **ainda não estão no código**: `Dc.vivo` e a sombra do prego (B6), a palha `noite: 1` (B0), a barra do povo (B4), e o `In.PAPEIS`/`In.postoRule` (frente O). Se a onda C andar antes da B, a C0a escreve a `noite: 1`
e a C6 o `Dc.vivo`, com os nomes delas, e a B os encontra feitos. Também S (o assento), V (o linho, o algodão), W (a moeda do cofre).

**Uma subida de versão por tipo** (`VERSION_T.cadeia`, `.quartel`, `.torre`, `.cercado`), um catálogo (`node qa/catalogo.js gera cadeia,quartel,torre,cercado`), **uma** geração de mundos prontos,
no fim, com a onda B.

**Os números** (dez de cada por frente; a C0a e a C0b dividem os seus ao meio):

| | C0 | C1 | C2 | C3 | C4 | C5 | C6 | C7 |
|---|---|---|---|---|---|---|---|---|
| regras | 1010 a 1019 | 1020 a 1029 | 1030 a 1039 | 1040 a 1049 | 1050 a 1059 | 1060 a 1069 | 1070 a 1079 | 1080 a 1089 |
| decisões D- | 1570 a 1579 | 1580 a 1589 | 1590 a 1599 | 1600 a 1609 | 1610 a 1619 | 1620 a 1629 | 1630 a 1639 | 1640 a 1649 |
| defeitos L- | 2980 a 2989 | 2990 a 2999 | 3000 a 3009 | 3010 a 3019 | 3020 a 3029 | 3030 a 3039 | 3040 a 3049 | 3050 a 3059 |
| limites T- | 2800 a 2809 | 2810 a 2819 | 2820 a 2829 | 2830 a 2839 | 2840 a 2849 | 2850 a 2859 | 2860 a 2869 | 2870 a 2879 |

**As regras a escrever no guard** (todas se leem no código; o que só se vê no mundo é do `qa/lei-inv.js`):
- **1010** `v.jail`, `c.meiosDias`, `c.cama`, `b.passou`, `b.qt` só o `crime.js` escreve (o `b.qt`, chamado pelo `village.js` na morte). **1011** `BDEF.*.cells` só se lê dentro do `Cr.cells`, e `type === 'cadeia'` numa pergunta de cela só dentro do `Cr.isJail`.
  **1012** `captive = {` só dentro do `Wr.enslave`; ele recusa quem tem menos de 18; **e nenhuma chamada ao `enslave` ou ao `capture` joga fora a resposta**. **1013** nenhuma sentença, nenhum sacrifício, nenhuma cela sem o
  `G.Vg.grown`. **1014** quem pergunta se um cativo mora em casa pergunta ao `G.War.keptHome`. **1015** cada chave `G.Lei.off.*` lê-se num lugar só.
- **1020** o `forma-lei.js` é puro; nenhum povo pelo nome fora da sua tabela. **1021** fogo nenhum na forma: só o `G.Atmos.fire`. **1030** nenhum móvel da lei traz louça, comida, água
  nem pessoa. **1031** nenhum crânio, chicote, sangue ou instrumento de castigo nos arquivos da onda (a lista de palavras, com fronteira de palavra). **1032** o metal de uma peça só pelo `matOK`. **1033** toda `faixa-amarra` é posta por uma função só, que a deita no tronco
  abaixo de 1,90 m; nenhuma corda da onda tem laço nem argola.
- **1041** a chave da planta não lê hora, presos nem guerra. **1042** cada peça de uso da lei diz o seu `papel`. **1043** uma grade ou gaiola diz `vaza: 1`. **1044** o rasgo escolhe o lado pela função do mundo, nunca por um lado escrito à mão.
  **1050** a mancha não escreve no mundo e lê só o `G.Ceu.sun`. **1051** a parede vazada é sólida para o corpo, sempre.
- **1060** só o `facho.js` escreve `b.facho` e `b.lenha`. **1061** `towers` só atira com `G.Facho.vigia(b)`. **1062** o `longe3d.js` só pergunta ao `G.Atmos`. **1070** só o
  `lei-visita.js` escreve `c.visitas` e o lugar `'gd:'`, e a tigela vem da casa pelo livro. **1071** a coisa guardada sai do prego só para o dono ou o herdeiro. **1072** a fala com
  um preso só com a grade ou a mesa da visita no meio. **1073** a barra «Cela» tem sempre a saída do corpo.
- **1080** a noite de quartel não toca o `v.home` nem o `G.R`. **1081** o grupo do cercado é `v.captive.home`, nunca `civ` nem genoma. **1082** o resgate nunca toma casa,
  campo nem horta. **1083** só o `lei-praca.js` escreve `set.palavra`. **1084** quem desenha um escudo pergunta ao `G.Quartel.gente`.

---

## 8. As provas

**Todas as frentes:** `node qa/guard.js`; a vida curta, uma vez, depois de juntar; a D-666: só as partes rápidas do que se mexeu. **Com as quinze chaves do §3.1 desligadas, o mundo é o de antes**, pela impressão digital; com elas ligadas, vale a tabela das medidas.

| Frente | As provas rápidas |
|---|---|
| C0a | `qa/cadeia.js` a0 (dois presos num quartel: salva, abre, três dias, saem) e a10a (o corpo na cela: salva, abre, está na mesma palha); `qa/oldsave.js`; `qa/invariancia.sh` com tudo desligado; `node qa/junta-inv.js`. **A medida dos degraus**, uma vez |
| C0b | `qa/cadeia.js` a1 a a6; `qa/cercado.js` r1, r2; `qa/ladrao-bairro.js`; `qa/escala.js`; `ONLY=g1,g2,g3 node qa/degraus.js`; `qa/solto.js`; `qa/load-oficio.js`; `qa/fundadores.js`. **Medida**, uma chave de cada vez: `qa/sociedade-eco.js` e `qa/oficio-eco.js` contra o mundo de antes |
| C1 | `qa/visual/lei-forma.js` (nova, segundos: as seis silhuetas de cada tipo diferem em 15 % ou mais dos pontos; os tetos de triângulos; nada fora do lote); `qa/visual/forma-deus.js`; `qa/visual/fidelidade.js` só destes tipos |
| C2 | `qa/visual/moveis.js`, `malhas.js`, `pacotes.js`; os dois `--confere`; uma folha de olho humano, com a prova de gente da árvore (§5.1) |
| C3 | `qa/plantas-iguais.js grava` e `compara` (**só** os quatro tipos mudam); `qa/catalogo.js gera` e `confere` deles; `qa/motor-plantas.js`; `qa/plantas.js` só dos tipos, **nos quatro quadrantes**; `qa/visual/soleira.js`; `qa/visual/corpo-casa.js`; `ONLY=o4 TIPOS=cadeia,quartel,torre node qa/olho-dentro.js` |
| C4 | `qa/lei-sol.js` (abaixo); `ONLY=l1,l2,l3 node qa/luz.js`; `ONLY=o1,o8,o10,o18 node qa/olho-dentro.js`; `ONLY=e11 node qa/encarna.js`; duas fotos pela fila: o rasgo com a casa em frente, e as mãos no parapeito |
| C5 | `qa/torre.js` (nova, t1 a t6); `ONLY=p1,p2,p4 node qa/portao-guerra.js` (o p1 e o p2 já falhavam: T-1888); `ONLY=x1 node qa/oficio-fica.js`; `qa/atmosfera.js`; `qa/visual/fogo.js`; antes e depois, a mesma cidade à noite |
| C6 | `qa/cadeia.js` a7 a a12; `qa/sabe.js`; `qa/interacao.js`; `qa/acoes.js` (a10 a a12, e a parte da «Cela»); `qa/sociedade-corpo.js`; `ONLY=d1,d3,d7,d10,d16,d18 node qa/dentro.js`; `qa/dentro-igual.js` (a taverna e a casa iguais); `ONLY=s1,s2,s8 node qa/som.js` |
| C7 | `qa/quartel.js` (nova, q1 a q6) e `qa/cercado.js` r3 a r9; `qa/morar-palacio.js` `ONLY=m1`; `qa/casa-cheia.js`; `qa/dia.js` `ONLY=a,s`; `qa/juntar.js`; `qa/fome.js`. **Medida:** as mesmas duas de cima, e Delfos por dez anos |

**`qa/cadeia.js`:** a1 furta-se numa cidade com cadeia, numa só com quartel, numa sem nada, e a quinze casas de outra: **em nenhum caso «não havia cela»
com uma livre a 45 casas de caminho**. a2 a pena de um, dois e três, com a prisão a t 0,1, 0,36, 0,5, 0,75 e 0,99: sai no primeiro nascer do sol depois do último meio-dia, no passo, no salto e depois de um save no meio. a3
os casos ruins: morre na marcha; anoitece na marcha; salva-se na marcha; o guarda morre no caminho; morre na cela (a coisa vai para a família); a cadeia arde, é tomada, é
desfeita pelo deus com gente dentro, entra em obra; a cidade muda de povo; o preso é do corpo do deus. a4 mais presos do que palhas. a5 um menor faz um furto: não há cela; e o filho de quem foi preso tem quem o crie nesse dia. a6
um save de antes, com um preso no meio da pena e a planta velha. a7 a visita sai de casa com a tigela e a comida some da despensa dela; ninguém tem família; a visita
morre no caminho; chove. a8 o prego: a coisa volta igual; o dono morreu; fugiu; o jogador a tem na mochila; o registro de 60 crimes encheu. a9 a árvore: 30 solturas, 24 faixas; um fugido, a cortada
por dentro. a10 o corpo preso: olha o prego, senta, risca, recebe visita, sai do corpo, volta, foge pela rua, é solto e enrola a tira. a11 as fugas por ano, dez mundos, contra as de antes. a12 o
corpo dá comida pela grade, e não por cima do muro.

**`qa/torre.js`:** t1 ninguém em cima: não atira, não acende, e a tela diz por quê («não há ninguém de vigia»). t2 acende-se com lenha, gasta-a, apaga na
chuva, apaga sem lenha. t3 save com o fogo aceso. t4 o vigia morre lá em cima; a torre cai com gente dentro; o deus a arranca. t5 os mortos de guerra por
povo e por ano, com e sem dono da flecha. t6 **três torres, dois guerreiros livres**: cada um sobe a uma, a mais ameaçada primeiro; ninguém guarnece duas.
**`qa/quartel.js`:** q1 uma noite em três, e em casa as outras; q2 uma razia à noite com seis dormindo lá dentro: todos na rua, armados, em 6 segundos; q3 o catre de quem morreu; o quartel de
antes, com a planta velha; q4 mais soldados do que lugares; q5 a cidade tomada: os escudos são dos novos; q6 a parede com 0, 1, 5, 12 e 18 soldados: nunca um buraco sem um ausente.
**`qa/cercado.js`:** r1 **nenhum cativo com menos de 18**, por nenhuma das portas da tabela do §3.1, uma a uma, e cada menor acaba o dia com uma casa e alguém; r2 um save de antes com crianças cativas: livres no primeiro dia, cada uma com um tutor de verdade; a mãe volta, e a criança volta para ela; r3 Delfos: tomada, a gente dorme
em sua casa; r4 a paz no meio da noite; r5 o resgate: paga a casa, o templo, o palácio, e nunca se perde uma casa; r6 os quatro verbos do corpo, com e sem quem
veja; r7 a mão do deus abre, fecha e arranca o cercado cheio; r8 um save de antes, com o cercado sem planta e gente lá dentro; r9 o décimo quinto cativo: não é tomado.

**O verificador** (`qa/lei-inv.js`, no `junta-inv`): ninguém na cela sem um crime do registro e uma pena por acabar; ninguém com menos de 18 em `v.jail` nem em `v.captive`; nenhum menor de 14 sem pai, mãe ou tutor livres na sua cidade; presos ≤ `Cr.cells`, um por palha; todo preso numa cadeia de pé
do seu povo, ou a caminho; toda coisa num prego tem dono vivo ou herdeiro; `b.passou` ≤ 24; fogo aceso, lenha gasta e alguém em cima; uma flecha de torre, um vigia, e um vigia numa torre só; cercado ≤ 14; ninguém do
cercado sem uma saída; nenhuma marca de escudo sem um ausente; **toda cadeia com um rasgo que olha para o sul, o leste ou o oeste do mundo, ou uma boca** (era a regra 1040: não se lê no código, vê-se na planta).

**A prova do sol — `qa/lei-sol.js`** (nova, segundos): **em toda cadeia do catálogo**, nos quatro quadrantes, com o `G.Ceu.sun` e a própria casca, e **com uma casa de 6 m posta em frente**. (1) A luz do povo está na peça à hora da tabela do §2.12. (2) Na romana, o programa segue
cada raio do sol até a água e da água até a parede: **90 % ou mais caem na parede do fundo, entre 1,70 e 2,70 m**, e nada no teto. (3) Num rasgo, há mancha dentro da cela entre t 0,28 e 0,44. (4) Onde não há sol possível, não há mancha.

**A prova da ideia — `qa/lei-retrato.js`** (nasce vazia na C0a). Do **olho de verdade**, dois passos dentro da porta: **80 % ou mais da peça à vista**, a menos de 20° do eixo; e nenhum par de povos com a massa de luz no mesmo terço do quadro **e** com a mesma forma. Mas quem decide é gente: **mostram-se as seis, em cinzento, a quem nunca as
viu, com os nomes dos povos ao lado.** Se não acertar as seis, a que falhou volta à mesa.

**E a folha das duas cidades** (D-1226): a mesma cadeia em Hrafn e em Tenochtitlán, e a do tirano rico ao lado da do conselho pobre; a foto pobre tem de ser tão bonita como a outra, ou volta à mesa.

**A nota.** A `node qa/padrao.js cadeia,quartel,torre` acima da taverna de hoje, e fotos no palco: cada povo, da porta, à hora dele, às 12 e às 21, **com a
bolsa 0 e sem ninguém dentro**. Se a cadeia vazia não for bonita, a onda não acabou.

---

## 9. O que fica fora, o que já se errou, os riscos

**Fica fora:** a rede dos fogos de torre em torre (patch 33: a causa e o lugar ficam); o julgamento (34) e as penas novas; a cadeia de 16 m; a canção que abre
o portão e o asilo à porta do templo (as duas ideias mais bonitas que a história dá: ficam escritas aqui, para o bardo e o sacerdote); a escola de
treino; os soldos que mudam o mundo; a oficina do carrasco (nem agora nem depois dentro destes prédios); a escravidão como trabalho com lucro (o capataz é
dos planos dele, e o dono já lhe pôs os limites).

**Não se faz, e não se volta a propor** [K 11]: cicuta; altar ou sacrifício em qualquer desenho; crânios; beliches romanos; traços em feixes de cinco; masmorra nórdica; mãos vermelhas em parede nenhuma; ninguém
ferido, amarrado à vista ou humilhado; a dor como jogo ou como som.

**O que se desenhou e se jogou fora:**
1. **O mesmo raio de sol nas seis cadeias.** Bonito uma vez; seis vezes é a mesma foto. Cada povo ficou com o que a luz só faz nele.
2. **O poste das amarras**, com cavilhas e cordas penduradas: à distância lia-se outra coisa. É um tronco vivo, com faixas deitadas.
3. **A água funda** (3,20 m, como no Cárcere de Roma): a conta do sol diz que a luz nunca volta. E **a água no chão a 0,45 m, longe da parede**: a claridade ia para o teto. O anel encostou-se à parede do fundo.
4. **Uma corrente**, mesmo vazia. Os dois lugares gastos dizem o mesmo e não prendem ninguém.
5. **A janela reta**: numa parede de 40 cm deixa passar um fio. Daí o rasgo. E **quatro barras finas**: não fazem sombra (menos de um ponto). Duas, de 9 cm.
6. **A cadeia de 12 m como obra-prima**: quase não há cidade onde nasça. A de 8 é a que se vai ver.
7. **A lista dos mortos na parede do quartel**: não há escrita no mundo, e uma lista é um monumento, não um quarto. O catre nu e a flauta.
8. **As duas águias à porta do quartel**: na rua são um emblema; dentro, de um lado e do outro do pátio, são duas pessoas.
9. **A casa da guarda de 4 m**, em toda aldeia: a cela de guarda do quartel faz o mesmo sem um prédio novo (pergunta 2).
10. **O cercado com peça herói.** Tentou-se o fogo no centro da composição: fica bonito, e é isso que está errado.
11. **Os retratos feitos com muita gente:** uma cadeia tem ninguém, quase sempre.

**Os riscos:**
1. **Mais gente presa muda a economia.** É o que se quer, e é por isso que se mede: na megalópole seriam os 54 do registro, que tem 60 linhas; se os braços faltarem no campo, a colheita pede-os de volta (§4).
2. **O sol tapado.** Um prédio alto que se ergue em frente **depois** tira o rasgo a uma cadeia já feita. As peças têm a luz por cima e não o sentem; as celas ficam mais escuras, e é verdade.
3. **A porta a leste** (2 cadeias e 3 quartéis em 30): a planta gira, a luz não. Os quadrantes são quatro plantas, não uma girada: é trabalho da C3, e é a `qa/lei-sol.js` que diz se ficou bem.
4. **Uma forma nova muda onde as portas nascem** (`Space.entryFits`): os mundos prontos geram-se de novo, uma vez, no fim. Um prédio já de pé num
   save guarda a sua porta.
5. **O cercado passa a ter paredes que o mundo conhece**: quem o desenhar avisa o chão (`W.touchWalk`), e num save de antes a gente que lá está pode ficar sobre um esteio. É a r8.
6. **As cidades mais escuras à noite** (o fogo falso da torre). Entra só com a cidade de longe pronta, e a foto do antes e do depois vai ao dono.
7. **O corpo numa escada de 0,60 × 0,60**, quatro vezes seguidas: é a escada de mão com alçapão que o motor já sabe
   (`js/int-familias.js:318–337`), mas nunca se subiram quatro. É o primeiro protótipo.
8. **A parede vazada** mexe na câmera de todo o jogo. Só as portas e paredes com a marca.
9. **Os cativos em casa** é a mudança mais funda. É a última chave a ligar, e pode ficar para depois sem que o cercado perca o desenho.
10. **As quinze chaves juntas** podem sair da faixa mesmo quando cada uma cabe nela. Por isso há uma medida de todas, e uma ordem para as desligar: `turno`, `colheita`, `noite`, `emcasa`.
11. **As fontes históricas** foram lidas em resumos de busca; o que é certo, o que é provável e o que é palpite nosso (o assento do juiz dentro da cadeia, o amigo na janela como hábito de um povo, quem olha para o
    lado de casa) está dito em [H §10, §11] e, onde importa, no próprio texto.

---

## 10. As perguntas ao dono

1. **O tom.** Um lugar grave e humano, sem horror: ninguém é ferido à vista, nem amarrado, nem humilhado; a cadeia é limpa, tem sol e recebe visitas. *Recomendo sim.* É mais
   verdadeiro do que a masmorra dos filmes, e pesa mais.
2. **As aldeias sem cadeia.** Hoje quase ninguém é preso porque quase ninguém tem cadeia. *Recomendo* a cela de guarda no quartel e a marcha até a cadeia mais perto, **sem inventar um
   prédio novo**. (A outra saída era uma casinha da guarda, de 4 m, em toda aldeia.)
3. **O soldado que dorme no quartel uma noite em três**, em vez de todas em casa ou todas no quartel? *Recomendo sim*: o quartel ganha vida e nenhuma família perde o pai.
4. **A torre que não atira se não houver ninguém em cima.** Deixa de ser mágica e passa a valer a pena ter um vigia; enfraquece um pouco quem se defende. *Recomendo sim*, medido
   primeiro.
5. **Os cativos de uma cidade tomada ficam em suas casas**, e o cercado é só de quem foi trazido de longe? *Recomendo sim.* A outra parte já está decidida e não é pergunta: **nenhuma
   criança, nunca, num cercado ou numa cela.**

---

## 11. As medidas exatas

Metros, a partir do canto noroeste do lote: o primeiro número cresce para leste, o segundo **para a rua (sul)**. As paredes de fora têm 0,40 m e as de dentro
0,18. `larg×fundo @ canto`. **[p]** pisa-se · **[h]** está na parede e não ocupa chão · **[B]** lugar de dormir · **[F]** fogo · **[H]** a peça que espera. Uma porta dá-se pelo
meio e pela largura; «giro», a peça torta, em graus. O corpo da prova tem 0,66 m de largura. A receita (C3) usa estas medidas no lote justo; noutro lote, guarda-se **a
ordem** (a peça no eixo, a comum ao sul, a guarda à porta), e não os centímetros. **Primeiro as de 8 m, as torres e o cercado: são as que se fazem já.** As maiores vêm depois e esperam a medida do §3.1. Estão escritas para a porta a sul; os
outros três quadrantes são da C3 (§5.4). As siglas: a primeira letra diz o prédio (C cadeia, Q quartel, T torre), a segunda o povo (R romano, G grego, E egípcio, A asteca, N nórdico, C das primeiras cidades), o número os metros do lote. T4 é a torre de pedra ou barro; TN, a nórdica; TA, a asteca; T8, a do sinal; o número depois do ponto é o andar.

**CR8** — Cadeia romana de 8 m: a parede que vira água. Lote 8, teto a 3.
- salas: cela comum ,5–3,44 × 3,4–7,5 · corpo da guarda 3,62–7,5 × 4,9–7,5 · a água 3,62–5,02 × ,5–4,72 · cela 1 ,5–3,44 × ,5–3,22 · cela de espera 5,2–7,5 × ,5–4,72
- portas (meio; largura): rua 4,32;7,5 1,05 · segunda porta 4,32;4,81 ,95 grade, tranca · comum 3,53;4,17 ,85 grade · cela 1 3,53;2,82 ,8 grade · espera 5,11;3,2 ,8 grade
- peças: palha ×4 1,8×,7 [pB] @ ,52;3,45 ,52;4,25 ,52;5,05 ,52;5,85 · banco de pedra 2,1×,4 @ ,7;7,1 · jarro de água ,42×,42 @ 2,92;3,45 · palha ×4 1,8×,7 [pB] @ ,52;,53 ,52;1,6 5,68;,53 5,68;1,6 · tábua dos pregos ,08×,95 [h] @ 4,94;3,68 · mesa da visita ,41×1,1 @ 3,03;5,45 · banco da visita ,3×1 @ 3,64;5,5 · banco de dois lugares 1,3×,4 @ 5,05;4,92 · mesa da guarda ,65×1,1 @ 6,8;5 · tamborete ,36×,36 @ 6,37;5,75 · catre da noite 1,88×,8 @ 5,6;6,68 · anel da água 1,1×1,1 [H] @ 3,77;1,05
- passagem da visita (centro; largura; peitoril; verga): visita 3,53;6 1,1 ,78 1,6
- lugares: cela comum 2,75;4,9 · banco 2,4;6,7 · visita por dentro 2,68;6 · visita por fora 4,32;6 · guarda à mesa 6;6,2 · nos dois lugares 5,4;5,7 · cela 1 2,75;2,75 · espera 6,2;3,4 · à beira da água 4,32;2,55
- luz: janelas 1,8;7,5 S rasgo ,6 · ,5;1,7 O rasgo ,6 · 7,5;3,4 L rasgo ,6; fenda do teto 4,32;3,25 1,3×,6; alvo do sol: a água 3,9;1,18 ,84×,84 a 0

**CG8** — Cadeia grega de 8 m: três banquinhos e o chão ao sol. Lote 8, teto a 3.
- salas: corpo da guarda 2,9–7,5 × 5,6–7,5 · cela de espera ,5–2,72 × 5,6–7,5 · pátio ,5–7,5 × 3,9–5,42 (céu) · sala dos amigos 2,48–5,52 × ,5–3,72 · cela 1 ,5–2,3 × ,5–3,72 · cela 2 5,7–7,5 × ,5–3,72
- portas (meio; largura): rua 4;7,5 1,3 · segunda porta 4;5,51 1,3 grade, tranca · amigos 4;3,81 1,8 grade · espera 1,6;5,51 ,85 grade · cela 1 1,6;3,81 ,85 grade · cela 2 6,4;3,81 ,85 grade
- peças: cama baixa 1,95×,85 [B] @ 2,62;,53 · banquinho 1 ,36×,36 @ 2,95;2,1 · banquinho 2 ,36×,36 [H] @ 3,75;1,62 · banquinho 3 ,36×,36 @ 4,78;1,98 · cântaro ,42×,42 @ 5,02;,55 · palha ×2 1,8×,7 [pB] @ ,52;5,62 ,52;6,78 · palha ×4 ,7×1,8 [pB] @ ,52;,52 1,58;,52 6,78;,52 5,72;,52 · mesa da guarda 1,05×,62 @ 5,6;5,62 · tamborete ,36×,36 @ 6,95;5,8 · catre da noite 1,88×,8 @ 5,6;6,68 · tábua dos pregos 1,2×,08 [h] @ 4,78;5,34 · tina de lavar ,6×,6 @ 6,8;4,35 · jarro grande ,46×,46 @ ,55;4,45
- fora da casca: banco dos amigos 2,4×,36 @ ,6;7,52
- lugares: na roda 4;2,75 · guarda à mesa 5,2;6,3 · espera 2;6,55 · cela 1 1,5;3 · cela 2 6,4;3 · tina 6,4;4,7 · pregos 5,3;4,6
- luz: janelas 1,6;7,5 S rasgo ,6 · ,5;2,2 O rasgo ,6 · 7,5;2,2 L rasgo ,6; alvo do sol: o chão ao sol, onde cabe mais um 3,55;2,45 ,9×,8 a 0

**CE8** — Cadeia egípcia de 8 m: o nome no registro. Lote 8, teto a 3,2.
- salas: cela comum ,5–3,3 × 3,6–7,5 · portal e guarda 3,48–7,5 × 5,4–7,5 · pátio 3,48–7,5 × 2,5–5,22 (céu) · cela de espera ,5–3,3 × ,5–3,42 · cela 1 3,48–7,5 × ,5–2,32
- portas (meio; largura): rua (baixa) 4,6;7,5 1,1 · segundo portão 4,6;5,31 1,1 grade, tranca · comum 3,39;4,6 ,85 grade · espera 3,39;2,95 ,8 grade · cela 1 6,6;2,41 ,85 grade
- peças: esteira ×4 1,8×,7 [pB] @ ,52;3,65 ,52;4,45 ,52;5,25 ,52;6,05 · banco de adobe 2,2×,38 @ ,6;7,12 · esteira ×4 1,8×,7 [pB] @ ,52;,53 ,52;1,6 3,5;,53 5,66;,53 · posto do registro 1×,75 [H] @ 4,1;2,95 · três cântaros no suporte ,45×,95 @ 7,02;2,6 · tábua dos pregos ,08×1,3 [h] @ 7,42;3,75 · catre da noite 1,88×,8 @ 5,6;6,68 · banquinho da guarda ,36×,36 @ 6,2;5,6 · mesa da visita ,41×1 @ 2,87;5,75 · banco da visita ,28×,9 @ 3,5;5,8
- passagem da visita (centro; largura; peitoril; verga): visita 3,39;6,25 1 ,78 1,6
- lugares: cela comum 2,7;4,6 · visita por dentro 2,54;6,25 · visita por fora 4,15;6,25 · espera 2,7;2,6 · diante do registro 4,6;4,2 · cela 1 6,6;1,7 · guarda 5,6;6,2 · pregos 6,9;4,4
- luz: janelas 1,9;7,5 S rasgo ,6 · ,5;1,9 O rasgo ,6; fresta do toldo 4,6;4,55 ,6×,45 a 2,6; alvo do sol: o rolo aberto 4,15;3 ,9×,65 a 0

**CA8** — Cadeia asteca de 8 m: o assento do juiz. Lote 8, teto a 3,2.
- grades de pau: gaiola 1 ,5–2,95 × 1,3–5 · gaiola da espera 5,05–7,5 × 1,3–5
- portas (meio; largura): rua 4;7,5 1,4 · porta da gaiola 1 2,95;4,33 ,86 grade · porta da gaiola da espera 5,05;4,33 ,86 grade
- peças: esteira ×6 1,8×,7 [pB] @ ,6;1,4 ,6;2,22 ,6;3,04 5,6;1,4 5,6;2,22 5,6;3,04 · esteira do juiz 1,1×1 [p] @ 3,45;1,45 · assento de encosto ,56×,5 [H] @ 3,72;1,35 · braseiro da guarda ,5×,5 [F] @ 5,6;5,9 · banco da guarda 2,1×,38 @ 5,3;7,1 · tábua dos pregos ,08×1,3 [h] @ ,5;5,35 · mesa baixa e livro ,8×,55 @ ,9;6,7 · esteira da noite 1,8×,7 [p] @ 5,6;5,1
- passagem da visita (centro; largura; peitoril; verga): tigela, por baixo dos paus 1,7;5 ,4 0 ,28 · tigela, por baixo dos paus 6,3;5 ,4 0 ,28
- lugares: gaiola 1 2,5;4,35 · gaiola da espera 5,5;4,35 · diante do juiz 4;2,8 · guarda 5,2;6,5 · visita à grade 1,8;5,5 · pregos 1;6,1
- luz: boca do teto 4;3,26 raio ,38; alvo do sol: o assento do juiz 3,62;1,25 ,76×,76 a 0

**CN8** — Casa da espera nórdica de 8 m: a janela do amigo. Lote 8, teto a 3.
- salas: a casa ,5–4,9 × 2,9–7,5 · quarto do amigo ,5–4,9 × ,5–2,72 · quarto 2 (espera) 5,08–7,5 × 3,9–7,5 · a cama do guarda 5,08–7,5 × ,5–3,72
- portas (meio; largura): rua (baixa) 2,3;7,5 1 · quarto do amigo 2,3;2,81 1,6 grade · quarto 2 4,99;4,9 ,85 grade · a cama do guarda 4,99;3,22 ,8 vão
- peças: banco da janela 1,5×,38 [H] @ 1,55;,52 · cama boa ,85×1,95 [B] @ 4,03;,55 · pele 2 ,7×1,8 [pB] @ ,52;,55 · lareira do canto ,95×,95 [F] @ ,55;2,95 · mesa da balança 1,2×,7 @ 3,35;5,75 · banco dos velhos ,38×1,9 @ ,52;4,6 · tábua dos pregos ,08×,7 [h] @ 4,82;3,75 · lenha ,7×,7 @ ,55;6,75 · cama boa 2 ,85×1,95 [B] @ 6,62;3,95 · pele ×2 1,8×,7 [pB] @ 5,12;5,98 5,12;6,76 · cama do guarda ,85×1,95 @ 6,62;,55 · arca do guarda 1,1×,45 @ 5,12;,55
- fora da casca: banco do amigo 1,3×,27 @ 1,65;0
- lugares: no banco da janela 2,3;1,3 · quarto do amigo 3,3;2,3 · quarto 2 5,8;5,3 · balança 2,95;6,1 · fogo 1,85;3,5 · velhos 1,35;5,5 · cama do guarda 6;2
- luz: janelas 2,3;,5 N do amigo ,7 · 6,2;7,5 S rasgo ,6

**CC8** — Cadeia das primeiras cidades, de 8 m: a mó e a farinha no ar. Lote 8, teto a 3.
- salas: entrada e guarda 2,68–5,1 × 5,5–7,5 · a sala da mó 2,68–5,1 × ,5–5,32 · quarto 1 ,5–2,5 × 4–7,5 · quarto 2 (espera) ,5–2,5 × ,5–3,82 · quarto 3 5,28–7,5 × 4,4–7,5 · pátio do forno 5,28–7,5 × ,5–4,22 (céu)
- portas (meio; largura): rua 3,7;7,5 1,05 · segunda porta 3,7;5,41 ,95 grade, tranca · quarto 1 2,59;4,6 ,85 grade · quarto 2 2,59;3,2 ,85 grade · quarto 3 5,19;6,3 ,85 grade · pátio 5,19;2,6 1,6 vão
- peças: esteira ×6 1,8×,7 [pB] @ ,52;5,2 ,52;6 ,52;,52 ,52;1,32 5,68;4,42 5,68;6,78 · a mó ,45×,75 [H] @ 4,02;1,45 · jarro ,5×,5 @ 2,72;,55 · banco de barro 1,6×,4 @ 3,4;,52 · tábua dos pregos ,08×1,3 [h] @ 5,02;3,62 · nicho das fichas ,08×,6 [h] @ 2,68;2,05 · forno 1×1 [F] @ 6,45;,55 · mesa da guarda ,62×,42 @ 4,45;5,52 · banco da entrada ,38×1,3 @ 2,72;5,75 · esteira da noite 1,8×,7 [p] @ 3,27;6,78
- lugares: quarto 1 2,05;4,5 · quarto 2 2,05;3,2 · quarto 3 5,9;6 · à mó 3,6;1,85 · guarda 4,5;6,4 · forno 6;2 · pregos 4,5;4,2
- luz: janelas 1,5;7,5 S rasgo ,6 · ,5;2,4 O rasgo ,6 · 6,4;7,5 S rasgo ,6; alvo do sol: a mó 3,95;1,35 ,6×,95 a ,3

**QR8** — Quartel romano de 8 m: o eixo. Lote 8, teto a 3,2.
- grades de pau: cela de guarda ,5–2,6 × 5,3–7,5
- portas (meio; largura): rua 4;7,5 1,4 · cela de guarda 2,6;5,98 ,86 grade
- peças: palha ×2 1,8×,7 [pB] @ ,53;5,4 ,53;6,78 · catre ×8 1,9×,8 [B] @ ,5;,6 ,5;1,68 ,5;2,76 ,5;3,84 5,6;,6 5,6;1,68 5,6;2,76 5,6;3,84 · nicho do estandarte 1,4×,55 [H] @ 3,3;,5 · arca do soldo ,8×,45 @ 3,6;1,08 · lucerna a ,16×,1 [h] @ 3,02;,56 · lucerna b ,16×,1 [h] @ 4,82;,56 · armeiro ,5×1,6 @ 7;5,05 · mesa e bancos 1,5×,68 @ 5,15;6,8 · quadro da ordem ,5×,08 [h] @ 2,68;7,42 · ganchos dos escudos a ,08×4,04 [h] @ ,5;,6 · ganchos dos escudos b ,08×4,04 [h] @ 7,42;,6
- lugares: cela de guarda 2,1;6,03 · diante do eixo 4;2,1 · catre 1 2,8;1 · catre 5 5,2;1 · catre 4 2,9;3,9 · armeiro 6,55;5,6 · mesa 5,9;6,35
- luz: janelas 1,5;7,5 S rasgo ,6 · 5,8;7,5 S comum ,6

**QG8** — Quartel grego de 8 m: o pórtico dos escudos. Lote 8, teto a 3,2.
- salas: o pórtico ,5–7,5 × 6,1–7,5 · a areia ,5–7,5 × ,5–5,92
- grades de pau: cela de guarda ,5–2,6 × 3,7–5,92
- portas (meio; largura): rua 4;7,5 6,2 · porta 4;6,01 1,3 · cela de guarda 2,6;4,45 ,86 grade
- peças: palha ×2 1,8×,7 [pB] @ ,53;3,8 ,53;5,2 · catre ×6 1,9×,8 [B] @ ,5;,6 ,5;1,62 ,5;2,64 5,6;,6 5,6;1,62 5,6;2,64 · areia 2,3×2,9 [p] @ 2,85;1,3 · banco marcado 1,9×,42 [H] @ 3,05;,52 · armeiro ,5×1,6 @ 7;3,9 · óleo e raspadeiras ,08×,4 [h] @ 7,42;5,52 · relógio de água ,42×,42 @ 5,55;4 · coluna a ,34×,34 @ 1,95;7,12 · coluna b ,34×,34 @ 5,71;7,12 · banco da rua a 2×,36 @ ,55;6,12 · banco da rua b 2×,36 @ 5,45;6,12 · ganchos dos escudos a 2,55×,08 [h] @ ,6;6,1 · ganchos dos escudos b 2,55×,08 [h] @ 4,85;6,1
- lugares: cela de guarda 2,1;4,5 · banco marcado 4;1,35 · catre 1 2,75;1,9 · catre 4 5,25;1,9 · a areia 4;3 · armeiro 6,6;4,7 · no pórtico 3;6,85
- luz: janelas 7,5;5,1 L rasgo ,6 · ,5;1,9 O rasgo ,6

**QE8** — Quartel egípcio de 8 m: o muro de escudos. Lote 8, teto a 3,2.
- salas: o dormitório ,5–7,5 × ,5–3,64 · pátio dos escudos 2,68–7,5 × 3,82–7,5 (céu) · cela de guarda ,5–2,5 × 5,3–7,5 · o pão ,5–2,5 × 3,82–5,12
- portas (meio; largura): rua 4,55;7,5 1,4 · dormitório 4,55;3,73 1,7 vão · cela de guarda 2,59;6 ,85 grade · o pão 2,59;4,5 ,8
- peças: catre ×5 ,8×1,9 [B] @ ,55;,5 1,5;,5 2,45;,5 5,72;,5 6,67;,5 · estandarte 1,2×,5 [H] @ 3,95;,5 · arca do soldo ,8×,45 @ 4,15;1,05 · trilho de escudos a ,22×2,88 @ 3,4;4,52 · trilho de escudos b ,22×2,88 @ 5,48;4,52 · palha ×2 1,8×,7 [pB] @ ,52;5,35 ,52;6,78 · banco do barbeiro ,36×1,6 @ 7,1;5 · cântaros ,45×,7 @ 7,02;6,75 · mesa do pão 1,2×,55 @ ,52;3,85 · feixes de arcos ,4×,85 @ 7,08;2,75
- lugares: estandarte 4,55;2 · catre 1 1,4;3 · catre 5 6,4;3 · pão 2;4,75 · cela de guarda 2;6,2 · por dentro do muro 4,55;5,8 · por fora do muro 6,4;5,8
- luz: janelas 1,5;7,5 S rasgo ,6

**QA8** — Quartel asteca de 8 m: a casa do canto. Lote 8, teto a 3,2.
- grades de pau: cela de guarda ,5–2,6 × 5,3–7,5
- portas (meio; largura): rua 4;7,5 1,6 · cela de guarda 2,6;5,98 ,86 grade
- peças: palha ×2 1,8×,7 [pB] @ ,53;5,4 ,53;6,78 · esteira ×8 1,8×,7 [pB] @ ,52;1,02 5,68;1,02 ,52;1,94 5,68;1,94 ,52;2,86 5,68;2,86 ,52;3,92 5,68;3,92 · tambor de pé ,56×,56 [H] @ 3,72;1 · banco pintado a 2,6×,4 @ ,52;,52 · banco pintado b 2,6×,4 @ 4,88;,52 · o fogo que não apaga ,9×,9 [F] @ 3,55;3,55 · armeiro ,5×1,6 @ 7;5,1 · lenha ,9×,6 @ 5,2;6,85 · ganchos dos escudos a 6×,08 [h] @ 1;,5
- lugares: cela de guarda 2,1;6,03 · ao tambor 4;2 · esteiras 1 2,8;2,4 · esteiras 2 5,2;2,4 · fogo 4;4,9 · armeiro 6,55;5,9
- luz: janelas 1,5;7,5 S rasgo ,6

**QN8** — Quartel nórdico de 8 m: os dois bancos. Lote 8, teto a 3,8.
- grades de pau: cela de guarda ,5–2,6 × 5,3–7,5
- portas (meio; largura): rua 4;7,5 1,1 · cela de guarda 2,6;5,98 ,86 grade
- peças: palha ×2 1,8×,7 [pB] @ ,53;5,4 ,53;6,78 · lugar ×5 1×1,95 [B] @ ,5;1,15 ,5;3,17 6,5;1,15 6,5;3,17 6,5;5,19 · o fogo comprido ,9×2,9 [FH] @ 3,55;1,9 · o assento alto 1×,62 @ 3,5;,55 · arca do bando ,9×,5 @ 5;,55 · barril ,6×,6 @ 2;,55 · esteio a ,26×,26 @ 2,7;3,2 · esteio b ,26×,26 @ 5,04;3,2 · remos e cordas 2,4×,32 @ 5;7,17 · ganchos dos escudos a ,08×3,97 [h] @ ,5;1,15 · ganchos dos escudos b ,08×5,97 [h] @ 7,42;1,15 · ganchos dos escudos c 2,5×,08 [h] @ 2,75;,5
- lugares: cela de guarda 2,1;6,03 · assento alto 4;1,52 · lugar 1 1,9;2,1 · lugar 3 6,1;2,1 · lugar 5 6,1;6,2 · junto ao fogo 3,05;4,2
- luz: janelas 1,5;7,5 S rasgo ,6

**QC8** — Quartel das primeiras cidades, de 8 m: a roda do jarro. Lote 8, teto a 3,2.
- grades de pau: cela de guarda ,5–2,6 × 5,3–7,5
- portas (meio; largura): rua 4;7,5 1,3 · cela de guarda 2,6;5,98 ,86 grade
- peças: palha ×2 1,8×,7 [pB] @ ,53;5,4 ,53;6,78 · esteira ×8 1,8×,7 [pB] @ ,52;,52 ,52;1,42 ,52;2,32 ,52;3,22 5,68;,52 5,68;1,42 5,68;2,32 5,68;3,22 · o jarro comum ,6×,6 [H] @ 3,7;2,45 · banco de barro a ,36×1,3 @ 2,66;2,1 · banco de barro b ,36×1,3 @ 4,98;2,1 · banco de barro c 1,3×,36 @ 3,35;1,05 · parede das fichas de ração 2×,08 [h] @ 3;,5 · forno ,95×,95 [F] @ 6,5;4,3 · enxadas e lanças ,08×1,5 [h] @ 7,42;5,5 · mesa do pão 1,2×,6 @ 5,2;6,85
- lugares: cela de guarda 2,1;6,03 · ao jarro 4;3,45 · esteiras 1 2,4;4,2 · esteiras 2 5,4;4,2 · forno 6,1;4,75 · enxadas 6,9;6,1
- luz: janelas 1,5;7,5 S rasgo ,6 · 7,5;3 L rasgo ,6 · ,5;3 O rasgo ,6

**T4.0** — 0 · o pé. Lote 4, piso a ,15.
- portas (meio; largura): rua 1,35;3,2 ,85
- peças: lance que sobe ,6×,6 [E] @ 1,57;,95 · pilha de lenha ,58×1,3 [H] @ 2,6;1,7 · palha seca ,5×,5 @ 1,98;2,62 · tina ,42×,42 @ 2,72;,85
- lugares: ao lance 1,15;1,25 · à lenha 2,25;2,2

**T4.1** — 1 · o descanso. Lote 4, piso a 2,9.
- peças: alçapão do lance que chega ,6×,6 [pE] @ 1,57;,95 · lance que sobe ,65×,6 [E] @ 1,88;2,45 · palha de quem dorme ,7×1,8 [pB] @ ,85;1,32 · banco ,34×1 @ 2,8;1,1 · prego do manto ,07×,6 [h] @ 3,1;2,2
- lugares: ao lance 1,5;2,75 · janela 2,45;1,9

**T4.2** — 2 · as flechas. Lote 4, piso a 5,65.
- peças: alçapão do lance que chega ,65×,6 [pE] @ 1,88;2,45 · lance que sobe ,6×,6 [E] @ 1,57;,95 · arca das flechas ,42×1 [H] @ 2,7;1,45 · feixes de reserva ,4×,5 @ ,88;2,6
- lugares: ao lance 1,2;1,25 · à arca 2,35;2

**T4.3** — 3 · a janela. Lote 4, piso a 8,4.
- peças: alçapão do lance que chega ,6×,6 [pE] @ 1,57;,95 · lance que sobe ,65×,6 [E] @ 1,88;2,45 · banquinho do vigia ,36×,36 [H] @ 2,68;1,75 · tabuleiro riscado no chão ,4×,4 [p] @ ,95;1,7
- lugares: ao lance 1,5;2,75 · à janela 2,33;1,95

**T4.4** — 4 · o alto. Lote 4, piso a 11,18.
- peças: alçapão do lance que chega ,65×,6 [pE] @ 1,88;2,45 · cesto do fogo ,6×,6 [HF] @ 1,7;1,3 · lenha coberta ,62×,6 @ 2,7;,68 · arca das flechas ,36×,76 @ ,64;,66
- lugares: sul 1,4;3,05 · leste 3,04;1,9 · norte 2;,95 · oeste ,94;2,1

**TN.0** — 0 · o pé, entre os quatro esteios. Lote 4, piso a ,1.
- portas (meio; largura): rua 1,2;3,8 ,95
- peças: esteio a ,28×,28 @ ,35;,35 · esteio b ,28×,28 @ 3,37;,35 · esteio c ,28×,28 @ ,35;3,37 · esteio d ,28×,28 @ 3,37;3,37 · escada de mão, por fora ,6×,6 [E] @ 3,2;1,6 · pilha de lenha 2×,55 [H] @ ,9;,3
- lugares: à escada 2,8;1,9 · à lenha 1,9;1,3

**TN.1** — 1 · o patamar aberto. Lote 4, piso a 4,2.
- peças: alçapão da escada que chega ,6×,6 [pE] @ 2,78;1,6 · escada que sobe ,6×,6 [E] @ ,62;1,6 · corda e balde ,45×,45 @ 2,6;,65
- lugares: à escada 1,6;1,9 · ao vento 2;3

**TN.2** — 2 · o quarto de tábuas. Lote 4, piso a 8,4.
- peças: alçapão da escada que chega ,6×,6 [pE] @ ,74;1,6 · escada que sobe ,6×,6 [E] @ 2,68;,74 · pele de quem dorme 1,8×,7 [pB] @ 1,46;2,58 · arca das flechas ,95×,42 [H] @ 1,55;,74 · prego do manto ,07×,6 [h] @ ,72;2,6
- lugares: à escada 2,95;1,7 · à arca 1,95;1,52 · janela 1,75;2,2

**TN.3** — 3 · o alto. Lote 4, piso a 11,18.
- peças: alçapão da escada que chega ,6×,6 [pE] @ 2,68;,74 · cesto do fogo ,6×,6 [HF] @ 1,7;1,55 · lenha coberta ,62×,6 @ ,6;2,8 · o corno ,35×,5 @ ,56;,75
- lugares: sul 2;3,08 · leste 3,05;2,2 · norte 2;,95 · oeste ,95;1,9

**TA.0** — 0 · o pé e a escada de fora. Lote 4.
- portas (meio; largura): rua ,45;3,95 ,7
- peças: o corpo de pedra e terra 3,15×3,15 @ ,8;,8 · escada de fora, 0 a 2,10 m ,75×2,2 [pE] @ ,05;,8
- lugares: ao pé ,43;3,45 · primeiro patamar ,43;,43

**TA.1** — 1 · o segundo lance, pelo norte. Lote 4, piso a 2,1.
- peças: o corpo de pedra e terra 3,15×3,15 @ ,8;,8 · escada de fora, 2,10 a 4,20 m 2,2×,75 [pE] @ ,8;,05
- lugares: primeiro patamar ,43;,43 · chegada 3,45;,43

**TA.2** — 2 · a casinha. Lote 4, piso a 4,2.
- salas: beira ,8–3,95 × ,8–1,55 (céu) · beira  ,8–1,55 × 1,55–3,95 (céu) · a casinha 1,73–3,77 × 1,73–3,77
- portas (meio; largura): casinha 1,64;2,35 ,8
- peças: escada de mão para o telhado ,6×,1 [h] @ 2,4;,8 · esteira de quem dorme 1,8×,7 [pB] @ 1,8;3,03 · arca das flechas ,42×1 [H] @ 3,32;1,8 · tigela de água ,3×,3 @ 1,8;1,78
- lugares: à escada 2,7;1,22 · dentro 2,6;2,5 · beira oeste 1,17;3,4

**TA.3** — 3 · o alto. Lote 4, piso a 6,95.
- peças: braseiro da torre ,56×,56 [HF] @ 2,5;2,5 · lenha ,5×,5 @ 3,35;1,68 · concha no suporte ,4×,4 @ 1,68;3,45
- lugares: norte 2,65;2,05 · sul 2,75;3,5 · oeste 2,05;2,8 · leste 3,5;2,8

**CERCADO** — O cercado, 8 m: a cerca tem dois lados. Lote 8, teto a 1,6.
- portas (meio; largura): portão 3,2;7,7 1,1
- peças: quebra-vento ×2 1,3×,12 @ 2,35;2,52 5,1;2,52 · quebra-vento 3 ,12×1,45 @ 2,5;4,75 · fogo de sobras ,6×,6 [FH] @ 3,62;3,55 · telheiro: esteio a ,12×,12 @ ,62;,36 · telheiro: esteio b ,12×,12 @ 4,2;,36 · cocho de água ,95×,42 @ 4;6,98 · banco de dentro ,34×1,2 @ 5,32;6,35
- esteiras tortas (centro; graus): 1.1 1,5;1,5 8 · 1.2 2,44;1,5 3 · 1.3 3,36;1,52 6 · 1.4 1,36;3,12 95 · 1.5 1,38;3,98 86 · 2.1 4,92;1,5 -3 · 2.2 5,8;1,5 2 · 2.3 6,72;1,5 -4 · 2.4 6,62;3,06 84 · 2.5 6,58;3,98 92 · 3.1 1,36;5,24 84 · 3.2 1,36;6,12 90 · 3.3 4,62;5,28 96 · 3.4 6,62;4,98 95
- fora da casca: banco de fora ,34×1,2 @ 5,9;6,35 · a árvore ,4×,4 @ 7;6,9 · banco do feitor 1,4×,2 @ 1,2;7,78
- lugares: ninho 1 2,6;3,3 · ninho 2 5,1;3,3 · ninho 3 3,2;5,3 · fogo 4;4,6 · água 4,4;6,6 · do lado de dentro 4,98;6,05 · ao portão 3,2;7,1

**CR12** — Cadeia romana de 12 m: a água do meio-dia. Lote 12, teto a 3.
- salas: cela comum ,5–5,42 × 4,9–11,5 · corpo da guarda 5,6–9,1 × 8,3–11,5 · ouvir 9,28–11,5 × 8,3–11,5 · a água 5,6–7,2 × ,5–8,12 · cela 1 ,5–5,42 × ,5–4,72 · cela de espera 7,38–11,5 × 6–8,12 · pátio 7,38–11,5 × ,5–5,82 (céu)
- portas (meio; largura): rua 6,4;11,5 1,1 · segunda porta 6,4;8,21 ,95 grade, tranca · ouvir 9,19;9,95 ,9 · comum 5,51;6,6 ,9 grade · cela 1 5,51;3,8 ,85 grade · espera 7,29;7,4 ,85 grade · pátio 7,29;4,4 ,95 grade
- peças: palha ×7 1,8×,7 [pB] @ ,52;5,75 ,52;6,55 ,52;7,35 ,52;8,15 ,52;8,95 ,52;9,75 ,52;10,55 · banco de pedra 2,6×,4 @ 2,6;11,1 · jarro de água ,5×,5 @ ,6;4,95 · balde ,35×,35 @ 1,3;4,95 · mesa da visita ,47×1,5 @ 4,95;9,1 · banco da visita ,32×1,5 @ 5,95;9,1 · mesa da guarda 1,1×,7 @ 7,08;9,05 · tamborete ,36×,36 @ 8,26;9,2 · tábua dos pregos 1,4×,08 [h] @ 7,2;8,3 · catre da noite 1,88×,8 @ 7,16;10,66 · mesa de ouvir ,7×1,1 @ 10,2;9,3 · tamborete a ,4×,4 @ 10,35;8,8 · tamborete b ,4×,4 @ 10,35;10,5 · anel da água 1,1×1,1 [H] @ 5,85;1,05 · palha ×7 1,8×,7 [pB] @ ,52;2,74 ,52;4 ,52;,54 ,52;1,8 9,68;6,03 9,68;7,39 7,6;6,03 · banco do pátio ,4×3 @ 11,1;1,2
- lugares: cela comum 3,4;8 · banco de pedra 3,9;10,75 · visita por dentro 4,6;9,8 · visita por fora 6,62;9,8 · guarda à mesa 7,2;9,95 · ouvir a 9,7;9 · ouvir b 9,7;10,9 · cela 1 4,2;2,4 · espera 8,4;7,2 · à beira da água 6,4;2,55 · pátio ao sol 9,8;2 · banco do pátio 10,7;2,7
- luz: janelas 3,9;11,5 S rasgo ,6 · ,5;3,7 O rasgo ,6 · ,5;1,5 O rasgo ,6 · 10,4;11,5 S comum ,5; fenda do teto 6,4;3,25 1,4×,6; alvo do sol: a água 5,98;1,18 ,84×,84 a 0

**CG12** — Cadeia grega de 12 m: três banquinhos e o sol. Lote 12, teto a 3.
- salas: sala dos amigos ,5–4,62 × 7,9–11,5 · corpo da guarda 4,8–7,2 × 8,3–11,5 · ouvir 7,38–11,5 × 8,3–11,5 · corredor 5,1–6,9 × 3,8–8,12 · cela 1 ,5–4,92 × 5,85–7,72 · cela 2 ,5–4,92 × 3,8–5,67 · cela de espera 7,08–11,5 × 6,05–8,12 · cela 3 7,08–11,5 × 3,8–5,87 · pátio ,5–11,5 × ,5–3,62 (céu)
- portas (meio; largura): rua 6;11,5 1,4 · segunda porta 6;8,21 1,1 grade, tranca · amigos 4,71;9,95 1,1 grade · ouvir 7,29;10,95 ,9 · cela 1 5,01;7,1 ,85 grade · cela 2 5,01;4,9 ,85 grade · espera 6,99;7,1 ,85 grade · cela 3 6,99;4,9 ,85 grade · pátio 6;3,71 1,4 vão
- peças: cama baixa a ,85×1,95 [B] @ ,52;8,1 · arca dos amigos 1,1×,45 @ 3,4;7,92 · banquinho 1 ,36×,36 @ 1,62;10,12 · banquinho 2 ,36×,36 [H] @ 2,05;9,42 · banquinho 3 ,36×,36 @ 3,35;10,35 · cântaro ,42×,42 @ ,55;11 · mesa da guarda ,62×1 @ 4,82;10,45 · tábua dos pregos ,08×1,1 [h] @ 4,8;8,45 · prateleira dos frasquinhos ,08×1,1 [h] @ 7,12;8,6 · catre da noite ,8×1,88 @ 6,38;8,7 · mesa de ouvir 1,1×,7 @ 9;9,6 · tamborete a ,4×,4 @ 8,52;9,75 · tamborete b ,4×,4 @ 10,18;9,75 · banco das testemunhas 1,8×,35 @ 9,2;8,32 · palha ×12 1,8×,7 [pB] @ ,52;5,88 2,4;5,88 ,52;7 ,52;3,83 2,4;3,83 ,52;4,95 9,68;6,08 7,8;6,08 9,68;7,4 9,68;3,83 7,8;3,83 9,68;5,15 · tina de lavar ,7×,7 @ 5,65;,95 · jarro grande ,5×,5 @ 6,6;,6 · banco do pátio 3,4×,4 @ 1,2;,52 · banco do pátio b 2,9×,4 @ 7,6;,52
- fora da casca: banco dos amigos 2,6×,36 @ 1,3;11,52
- lugares: na roda dos amigos 2,55;10,45 · cama 1,7;8,9 · guarda à mesa 5,75;10,6 · ouvir a 8,7;10,6 · ouvir b 10,9;10,4 · cela 1 3,4;6,9 · cela 2 3,4;4,9 · espera 8,6;7,1 · cela 3 8,6;4,9 · tina 6;2 · banco do pátio 2,8;1,3
- luz: janelas 2,56;11,5 S rasgo ,6 · ,5;6,8 O rasgo ,6 · ,5;4,75 O rasgo ,6 · 11,5;7,1 L rasgo ,6 · 11,5;4,85 L rasgo ,6 · 9,5;11,5 S comum ,5; alvo do sol: o lugar do quarto amigo 2,31;10,1 ,5×,6 a 0

**CE12** — Cadeia egípcia de 12 m: o nome no registro. Lote 12, teto a 3,2.
- salas: cela comum ,5–4,3 × 4,9–11,5 · portal e guarda 4,48–8,42 × 8,3–11,5 · ouvir 8,6–11,5 × 8,3–11,5 · pátio 4,48–11,5 × 2,7–8,12 (céu) · cela de espera ,5–4,3 × 2,7–4,72 · cela 1 ,5–4,3 × ,5–2,52 · cela 2 4,48–7,9 × ,5–2,52 · despensa do pão 8,08–11,5 × ,5–2,52
- portas (meio; largura): rua (baixa) 6,45;11,5 1,2 · segundo portão 6,45;8,21 1,4 grade, tranca · comum 4,39;7,4 ,9 grade · espera 4,39;3,75 ,85 grade · cela 1 2,4;2,61 ,85 grade · cela 2 6,2;2,61 ,85 grade · despensa 9,8;2,61 ,85 tranca · ouvir 8,51;8,95 ,85
- peças: esteira ×6 1,8×,7 [pB] @ ,52;5,2 ,52;6 ,52;6,8 ,52;7,6 ,52;8,4 ,52;9,2 · banco de adobe 3,6×,4 @ ,6;11,1 · mesa da visita ,47×1,5 @ 3,83;9,1 · banco da visita ,32×1,5 @ 4,95;9,1 · catre da noite ,8×1,88 @ 7,6;9,55 · tábua dos pregos 1,1×,08 [h] @ 7,3;8,3 · banquinho da guarda ,36×,36 @ 7,1;10,9 · mesa de ouvir 1,1×,7 @ 9,5;9,7 · tamborete a ,4×,4 @ 9,05;9,85 · tamborete b ,4×,4 @ 10,65;9,85 · posto do registro 1,1×,8 [H] @ 5,9;5,15 · três cântaros no suporte ,45×1,3 @ 11;6,6 · banco do pátio 1,9×,4 @ 7,1;2,72 · estacas do toldo a ,12×,12 @ 4,95;3,15 · estacas do toldo b ,12×,12 @ 10,6;4,6 · banca da corda ,45×,45 @ 9,3;5,2 · esteira ×8 1,8×,7 [pB] @ ,52;2,73 ,52;4 ,52;,53 ,52;1,8 2,42;,53 4,5;,53 4,5;1,8 2,48;2,73 · prateleira dos pães 2,8×,35 @ 8,3;,52
- lugares: cela comum 3,2;7,5 · visita por dentro 3,45;9,8 · visita por fora 5,6;9,8 · guarda 7,2;8,8 · ouvir a 9,25;9,4 · ouvir b 10,85;9,4 · diante do registro 6,45;6,35 · o escriba 6,45;4,8 · espera 3,3;3,7 · cela 1 3,3;1,6 · cela 2 6,8;1,9 · despensa 9,8;1,4 · a banca da corda 9,5;6,1
- luz: janelas 2,4;11,5 S rasgo ,6 · ,5;3,7 O rasgo ,6 · ,5;1,5 O rasgo ,6 · 10,1;11,5 S comum ,5; fresta do toldo 6,45;6,75 ,6×,45 a 2,6; alvo do sol: o rolo aberto 5,95;5,2 1×,7 a 0

**CA12** — Cadeia asteca de 12 m: a esteira do juiz. Lote 12, teto a 3,4.
- grades de pau: gaiola 1 1,6–5,3 × 1,5–4,4 · gaiola 2 6,7–10,4 × 1,5–4,4 · gaiola 3 1,6–5,3 × 5,8–8,7 · gaiola da espera 6,7–10,4 × 5,8–8,7
- portas (meio; largura): rua 6;11,5 1,6 · porta da gaiola 1 4,55;4,4 ,86 grade · porta da gaiola 2 7,45;4,4 ,86 grade · porta da gaiola 3 4,55;5,8 ,86 grade · porta da gaiola da espera 7,45;5,8 ,86 grade
- peças: esteira ×12 ,7×1,8 [pB] @ 1,72;1,62 2,52;1,62 3,32;1,62 7,94;1,62 8,74;1,62 9,54;1,62 1,72;6,78 2,52;6,78 3,32;6,78 7,94;6,78 8,74;6,78 9,54;6,78 · esteira do juiz 1,1×1 [p] @ 5,45;4,6 · assento de encosto ,56×,5 [H] @ 5,72;4,5 · braseiro da guarda ,5×,5 [F] @ 8,35;9,7 · banco da guarda 2,4×,38 @ 7,6;11,1 · tábua dos pregos ,08×1,2 [h] @ ,5;9,5 · mesa baixa e livro ,8×,55 @ 1,1;10,2 · esteira da visita 1,6×,7 [p] @ 3,2;9,05 · esteira da noite 1,8×,7 [p] @ 9,65;9,3 · vassoura e cuias ,35×,35 @ ,55;8,2
- lugares: gaiola 1 4,5;3,9 · gaiola 2 7,5;3,9 · gaiola 3 4,5;6,4 · gaiola da espera 7,5;6,4 · diante do juiz 6;5,75 · fundo 6;1 · anel oeste 1;5 · anel leste 11;5 · guarda 8,6;10,6 · visita à grade 3 4;9,4 · pregos 1;9,6
- luz: boca do teto 6;6,45 raio ,4; alvo do sol: o assento do juiz 5,62;4,42 ,76×,76 a 0

**CN12** — Nórdica de 12 m: a casa da espera. Lote 12, teto a 3,4.
- salas: salão 4,08–7,92 × ,5–11,5 · quarto 1 ,5–3,9 × 7,7–11,5 · quarto 2 8,1–11,5 × 7,7–11,5 · quarto 3 ,5–3,9 × 3,7–7,52 · quarto 4 (espera) 8,1–11,5 × 3,7–7,52 · despensa ,5–3,9 × ,5–3,52 · a cama do guarda 8,1–11,5 × ,5–3,52
- portas (meio; largura): rua 6;11,5 1,2 · quarto 1 3,99;8,6 ,9 grade · quarto 2 8,01;8,6 ,9 grade · quarto 3 3,99;4,6 ,9 grade · quarto 4 8,01;4,6 ,9 grade · despensa 3,99;2 ,9 · guarda 8,01;2 ,9
- peças: fogo comprido ,8×2,4 [F] @ 5,6;5,6 · mesa da balança 1,6×,8 [H] @ 5,2;1,05 · banco do salão a ,4×2,6 @ 4,1;5,4 · banco do salão b ,4×2,6 @ 7,5;5,4 · banco dos velhos 2×,38 @ 5;,52 · tábua dos pregos ,08×1,2 [h] @ 4,08;9,7 · cama boa ×4 ,85×1,95 [B] @ ,55;7,75 10,6;7,75 ,55;3,75 10,6;3,75 · pele ×4 ,7×1,8 [pB] @ 1,75;7,75 8,9;7,75 1,75;3,75 8,9;3,75 · pele ×2 1,8×,7 [pB] @ ,55;5,8 9,65;5,8 · banco da janela ×2 2,4×,38 @ 1;11,1 8,6;11,1 · cama do guarda ,85×1,95 @ 10,6;,55 · arcas da despensa 2,6×,55 @ ,55;,52 · tamborete ,36×,36 @ 9,2;,9
- fora da casca: banco do amigo 1,3×,34 @ 1,55;11,52 · banco do amigo b 1,3×,34 @ 9,15;11,52
- lugares: quarto 1 2,9;9,6 · banco da janela 2,2;10,75 · quarto 2 9,2;10,2 · quarto 3 2,9;5,3 · quarto 4 9;5,3 · balança 6;2,25 · velhos 4,7;1,6 · despensa 2,5;2 · cama do guarda 9,8;2 · junto ao fogo 5,05;6,8
- luz: janelas 2,2;11,5 S do amigo ,7 · 9,8;11,5 S do amigo ,7 · ,5;5,6 O rasgo ,6 · 11,5;5,6 L rasgo ,6

**CC12** — Cadeia de 12 m: a mó na luz. Lote 12, teto a 3.
- salas: entrada e guarda 4–8 × 8,7–11,5 · a sala da mó 3,6–8,4 × 3,5–8,52 · quarto 1 ,5–3,82 × 8,7–11,5 · ouvir 8,18–11,5 × 8,7–11,5 · quarto 2 ,5–3,42 × 4,7–8,52 · quarto 3 ,5–3,42 × ,5–4,52 · quarto da espera 8,58–11,5 × 4,7–8,52 · quarto 4 8,58–11,5 × ,5–4,52 · pátio do forno 3,6–8,4 × ,5–3,32 (céu)
- portas (meio; largura): rua 6;11,5 1,1 · segunda porta 6;8,61 1 grade, tranca · quarto 1 3,91;9,6 ,85 grade · ouvir 8,09;9,6 ,85 · quarto 2 3,51;6,6 ,85 grade · quarto 3 3,51;4,05 ,8 grade · espera 8,49;6,6 ,85 grade · quarto 4 8,49;4,05 ,8 grade · pátio 6;3,41 1,1 vão
- peças: a mó ,75×,45 [H] @ 5,62;4,55 · banco de barro a ,4×1,1 @ 3,62;7,35 · nicho das fichas ,6×,08 [h] @ 7,6;8,44 · forno 1×1 [F] @ 3,7;,55 · banco do forno 2,6×,4 @ 5,6;,52 · jarro ,5×,5 @ 7,86;7,85 · esteira ×2 ,7×1,8 [pB] @ ,52;8,72 1,27;8,72 · esteira ×12 1,8×,7 [pB] @ ,52;4,72 ,52;5,5 ,52;7,8 ,52;,52 ,52;1,32 ,52;2,9 9,68;4,72 9,68;5,5 9,68;7,8 9,68;,52 9,68;1,32 9,68;2,9 · banco da janela 2,8×,4 @ ,6;11,1 · mesa da guarda ,62×1 @ 6,6;8,95 · tábua dos pregos ,08×1,1 [h] @ 4;10 · esteira da noite 1,8×,7 [p] @ 6,15;10,75 · mesa de ouvir 1,1×,7 @ 9,35;9,7 · tamborete a ,4×,4 @ 8,9;9,85 · tamborete b ,4×,4 @ 10,5;9,85
- lugares: à mó 6;5,6 · quarto 1 2,9;9,6 · guarda 5,5;9,8 · ouvir a 9,1;10,7 · ouvir b 10,7;10,7 · quarto 2 2,7;6,6 · quarto 3 2,7;2,4 · espera 9,2;6,6 · quarto 4 9,2;2,4 · pátio 6;1,6 · forno 5,15;1,4
- luz: janelas 1,9;11,5 S rasgo ,6 · ,5;6,6 O rasgo ,6 · ,5;2,4 O rasgo ,6 · 11,5;6,6 L rasgo ,6 · 11,5;2,4 L rasgo ,6 · 9,9;11,5 S comum ,5

**QR12** — Quartel de 12 m: o eixo. Lote 12, teto a 3,4.
- salas: pátio 3,88–8,12 × 3,78–11,5 (céu) · o estandarte 3,88–8,12 × ,5–3,6 · dormitório 1 ,5–3,7 × ,5–6,1 · dormitório 2 8,3–11,5 × ,5–6,1 · a mesa ,5–3,7 × 6,28–9,42 · cela de guarda ,5–3,7 × 9,6–11,5 · armas 8,3–11,5 × 6,28–8,6 · comando 8,3–11,5 × 8,78–11,5
- portas (meio; largura): rua 6;11,5 1,6 · dormitório 1 3,79;4,95 ,95 · dormitório 2 8,21;4,95 ,95 · estandarte 6;3,69 2,6 vão · mesa 3,79;7 ,95 · armas 8,21;7,6 ,9 tranca · comando 8,21;9,6 ,9 · cela de guarda 3,79;10,5 ,85 grade
- peças: catre ×10 1,9×,8 [B] @ ,5;,55 ,5;1,65 ,5;2,75 ,5;3,85 ,5;4,95 9,6;,55 9,6;1,65 9,6;2,75 9,6;3,85 9,6;4,95 · nicho do estandarte 1,6×,6 [H] @ 5,2;,5 · arca do soldo ,9×,48 @ 5,55;1,12 · mesa do soldo 1,1×,7 @ 7;1,9 · mesa comprida ,7×2 @ 1,15;7,25 · banco a ,34×2 @ ,72;7,25 · banco b ,34×2 @ 1,95;7,25 · fogão 1,2×,6 [F] @ ,5;6,28 · armeiro a ,5×1,6 @ 11;6,9 · armeiro b 1,6×,5 @ 9,2;6,28 · poste ×2 ,5×,5 @ 4,55;5,6 6,95;5,6 · armas de pau ,4×1,3 @ 3,88;8,6 · bebedouro ,5×,9 @ 7,62;10,4 · mesa do mapa 1,1×1 @ 9,5;9,6 · quadro da ordem 1,5×,08 [h] @ 9,2;8,78 · palha ×2 1,8×,7 [pB] @ ,52;9,63 ,52;10,77 · ganchos dos escudos a ,08×1,9 [h] @ 3,88;7,9 · ganchos dos escudos b ,08×1,4 [h] @ 8,04;5,6 · ganchos dos escudos c ,75×,08 [h] @ 3,9;3,78 · ganchos dos escudos d ,75×,08 [h] @ 7,35;3,78
- lugares: catre 1 2,9;1 · catre 10 9,1;5,4 · estandarte 4,6;1,6 · à mesa 2,8;8,6 · armas 10;7,6 · mapa 9;10,1 · poste 1 4,8;6,9 · poste 2 7,2;6,9 · cela de guarda 2,9;10,5
- luz: janelas 2;11,5 S rasgo ,6 · 10;11,5 S comum ,6

**QG12** — Quartel de 12 m: o ginásio. Lote 12, teto a 3,4.
- salas: a areia 3,48–8,52 × 3,6–11,5 (céu) · a parede dos escudos 3,48–8,52 × ,5–3,42 · dormitório 1 ,5–3,3 × ,5–4,6 · dormitório 2 8,7–11,5 × ,5–4,6 · óleo e água ,5–3,3 × 4,78–7,4 · a mesa ,5–3,3 × 7,58–9,52 · cela de guarda ,5–3,3 × 9,7–11,5 · armas 8,7–11,5 × 4,78–7,3 · comando 8,7–11,5 × 7,48–11,5
- portas (meio; largura): rua 6;11,5 1,8 · escudos 6;3,51 4,2 vão · dormitório 1 3,39;2,6 ,9 · dormitório 2 8,61;2,6 ,9 · óleo e água 3,39;6 1,2 vão · a mesa 3,39;8,9 ,9 · cela de guarda 3,39;10,6 ,85 grade · armas 8,61;6 ,9 tranca · comando 8,61;9,4 ,9
- peças: catre ×6 1,9×,8 [B] @ ,5;,55 9,6;,55 ,5;3,75 9,6;3,75 ,5;1,62 9,6;1,62 · banco marcado 4×,45 [H] @ 4;,52 · coluna ×6 ,35×,35 @ 4,15;4,6 4,15;7 4,15;9,4 7,5;4,6 7,5;7 7,5;9,4 · poste 1 ,5×,5 @ 5,75;7,8 · relógio de água ,45×,4 @ 7,95;3 · tina ,8×,8 @ ,55;4,85 · frascos e raspadeiras ,08×1,1 [h] @ ,5;6 · mesa 1,5×,65 @ ,52;7,62 · banco da mesa 1,5×,34 @ ,52;8,4 · armeiro a ,5×1,6 @ 11;5,2 · armeiro b 1,6×,5 @ 9;4,78 · mesa do mapa 1,1×1 @ 9,6;8,9 · quadro da ordem 1,4×,08 [h] @ 9,4;7,48 · palha ×2 1,8×,7 [pB] @ ,52;9,73 ,52;10,77 · ganchos dos escudos a 4,8×,08 [h] @ 3,6;,5
- lugares: banco marcado 6;1,6 · catre 1 2,8;1 · catre 3 9,2;1 · tina 1,9;5,6 · mesa 2,7;9 · armas 9,8;6,4 · mapa 9,2;10,3 · poste 6;8,9 · cela de guarda 2,8;10,5
- luz: janelas 1,9;11,5 S rasgo ,6 · 10,1;11,5 S comum ,6

**QE12** — Quartel de 12 m: o muro de escudos. Lote 12, teto a 3,4.
- salas: pátio 3,88–11,5 × 4,8–11,5 (céu) · o estandarte 3,88–8,12 × ,5–4,62 · dormitório 1 ,5–3,7 × ,5–7 · dormitório 2 8,3–11,5 × ,5–4,62 · o pão e o escriba ,5–3,7 × 7,18–9,42 · cela de guarda ,5–3,7 × 9,6–11,5
- portas (meio; largura): rua 6;11,5 1,6 · estandarte 6;4,71 2,6 vão · dormitório 1 3,79;6,2 ,95 · dormitório 2 8,21;3,9 ,95 · o pão 3,79;8,3 ,95 · cela de guarda 3,79;10,5 ,85 grade
- peças: catre ×9 1,9×,8 [B] @ ,5;,55 ,5;1,65 ,5;2,75 ,5;3,85 ,5;4,95 ,5;6,05 9,6;,55 9,6;1,65 9,6;2,75 · estandarte 1,2×,55 [H] @ 5,4;,5 · arca do soldo ,9×,48 @ 5,55;1,1 · trilho de escudos a ,22×4,2 @ 4,75;5,6 · trilho de escudos b ,22×4,2 @ 7,05;5,6 · feixes de arcos ,4×1,6 @ 3,88;1,4 · mesa do mapa 1×,9 @ 6,95;1,9 · a árvore ,5×,5 @ 9,4;7,4 · banco do barbeiro 1,9×,38 @ 8,7;8,6 · cântaros ,45×1,2 @ 11;5 · mesa do pão 1,5×,65 @ ,52;7,22 · posto do escriba ,9×,6 @ 2,3;7,2 · poste 1 ,5×,5 @ 9,9;10,2 · palha ×2 1,8×,7 [pB] @ ,52;9,63 ,52;10,77
- lugares: estandarte 4,9;1,8 · catre 1 2,9;1 · catre 7 9,1;1 · pão 2,6;8,6 · barbeiro 9,6;9,4 · escudos por dentro 6;7,5 · escudos por fora 4,3;9 · cela de guarda 2,9;10,5 · poste 10,1;9,7
- luz: janelas 2;11,5 S rasgo ,6

**QA12** — Quartel de 12 m: a casa do canto. Lote 12, teto a 3,4.
- salas: pátio do fogo 3,2–8,8 × 3,7–11,5 (céu) · a casa do canto ,5–11,5 × ,5–3,52 · esteiras 1 ,5–3,02 × 3,7–9,4 · esteiras 2 8,98–11,5 × 3,7–7,6 · armas e trajes 8,98–11,5 × 7,78–11,5 · cela de guarda ,5–3,02 × 9,58–11,5
- portas (meio; largura): rua 6;11,5 2 · casa do canto 6;3,61 4 vão · esteiras 1 3,11;6,6 1 · esteiras 2 8,89;6,6 1 · armas 8,89;9,6 ,9 tranca · cela de guarda 3,11;10,5 ,85 grade
- peças: esteira ×10 1,8×,7 [pB] @ ,52;3,75 ,52;4,67 ,52;5,59 ,52;6,51 ,52;7,43 ,52;8,35 9,68;3,75 9,68;4,67 9,68;5,59 9,68;6,51 · tambor de pé ,56×,56 [H] @ 5,72;1 · banco pintado a 4,4×,42 @ ,52;,52 · banco pintado b 4,4×,42 @ 7,1;,52 · escudos de pena 2×,08 [h] @ 5;,5 · o fogo que não apaga ,9×,9 [F] @ 5,55;6,4 · banco do pátio a ,4×1,4 @ 3,22;4,6 · banco do pátio b ,4×1,4 @ 8,38;4,6 · armeiro a ,5×1,6 @ 11;8,2 · manequim do traje ,5×,45 @ 9,05;11 · mesa do mapa (esteira) 1,3×,9 @ 1;2,2 · palha ×2 1,8×,7 [pB] @ ,52;9,62 ,52;10,77 · lenha ,8×,7 @ 7,9;10,6 · ganchos dos escudos a 4,3×,08 [h] @ ,6;,5 · ganchos dos escudos b 4,3×,08 [h] @ 7,1;,5 · guerreiro-águia a ,7×,62 @ 3,24;3,74 · guerreiro-águia b ,7×,62 @ 8,06;3,74
- lugares: ao tambor 6;2,1 · esteiras 1 2,7;6,6 · esteiras 2 9,35;6,6 · fogo 6;8 · armas 9,9;9,6 · cela de guarda 2,6;10,5 · mapa 2,8;2,6

**QN12** — Quartel de 12 m: o salão do bando. Lote 12, teto a 4,4.
- salas: o salão 2,7–9,3 × ,5–11,5 · armas ,5–2,52 × ,5–4,4 · a cerveja e o pão ,5–2,52 × 4,58–9,3 · cela de guarda ,5–2,52 × 9,48–11,5 · comando 9,48–11,5 × ,5–5,8 · remos, cordas, peles 9,48–11,5 × 5,98–11,5
- portas (meio; largura): rua 6;11,5 1,4 · armas 2,61;1,05 ,85 tranca · cela de guarda 2,61;10,75 ,85 grade · comando 9,39;1,05 ,85 · remos 9,39;10,75 ,9 · despensa 1,51;4,49 ,8
- peças: lugar ×8 ,95×1,95 [B] @ 2,72;1,75 8,33;1,75 2,72;3,77 8,33;3,77 2,72;5,79 8,33;5,79 2,72;7,81 8,33;7,81 · o fogo comprido 1×4,4 [FH] @ 5,5;3,6 · o assento alto 1,1×,7 @ 5,45;,55 · arca do bando ,9×,5 @ 4,2;,55 · armeiro a ,5×1,6 @ ,5;1,6 · barris ,7×1,9 @ ,55;5,4 · mesa do mapa 1,1×1 @ 10,3;2,6 · remos e cordas ,45×3 @ 11;6,5 · palha g1 1,8×,7 [pB] @ ,53;9,5 · esteio a ,28×,28 @ 4,45;3,2 · esteio b ,28×,28 @ 7,27;3,2 · esteio c ,28×,28 @ 4,45;8,1 · esteio d ,28×,28 @ 7,27;8,1 · ganchos dos escudos a ,08×8 [h] @ 2,7;1,75 · ganchos dos escudos b ,08×8 [h] @ 9,22;1,75
- lugares: assento alto 6;1,8 · lugar 1 4,1;2,6 · lugar 5 7,9;2,6 · lugar 8 7,9;8,6 · junto ao fogo 4,95;5,6 · armas 1,6;2,4 · despensa 1,8;6,4 · cela de guarda 2,1;10,8 · comando 10;2,2 · remos 10,2;9
- luz: janelas 1,5;11,5 S rasgo ,6

**QC12** — Quartel de 12 m: o jarro comum. Lote 12, teto a 3,2.
- salas: pátio 3,88–8,12 × 3,78–11,5 (céu) · a sala das fichas 3,88–8,12 × ,5–3,6 · quarto 1 ,5–3,7 × ,5–6,1 · quarto 2 8,3–11,5 × ,5–6,1 · o pão ,5–3,7 × 6,28–9,42 · cela de guarda ,5–3,7 × 9,6–11,5 · armas 8,3–11,5 × 6,28–8,6 · comando e enxadas 8,3–11,5 × 8,78–11,5
- portas (meio; largura): rua 6;11,5 1,5 · quarto 1 3,79;4,95 ,95 · quarto 2 8,21;4,95 ,95 · fichas 6;3,69 2 vão · pão 3,79;7,2 ,95 · armas 8,21;7,6 ,9 tranca · comando 8,21;9,6 ,9 · cela de guarda 3,79;10,5 ,85 grade
- peças: esteira ×10 1,8×,7 [pB] @ ,52;,55 9,68;,55 ,52;1,55 9,68;1,55 ,52;2,55 9,68;2,55 ,52;3,55 9,68;3,55 ,52;4,55 9,68;4,55 · o jarro comum ,6×,6 [H] @ 5,7;5,6 · banco de barro a ,4×1,3 @ 4,4;5,3 · banco de barro b ,4×1,3 @ 7,2;5,3 · parede das fichas de ração 2×,08 [h] @ 5;,5 · mesa do escriba 1×,7 @ 5,5;1,2 · forno 1×1 [F] @ ,55;6,33 · mesa do pão 1,4×,65 @ ,52;8,2 · armeiro a ,5×1,6 @ 11;6,9 · bolas de funda ,6×,5 @ 9;6,33 · enxadas e lanças 1,8×,08 [h] @ 9;8,78 · mesa do mapa 1,1×1 @ 9,5;9,6 · poste 1 ,5×,5 @ 5,75;8,6 · palha ×2 1,8×,7 [pB] @ ,52;9,63 ,52;10,77 · ganchos dos escudos a 1×,08 [h] @ 3,9;3,78 · ganchos dos escudos b 1×,08 [h] @ 7,1;3,78
- lugares: ao jarro 6;6,6 · fichas 4,8;1,6 · quarto 1 2,9;4,4 · quarto 2 9,1;4,4 · pão 2,7;8 · armas 10;7,6 · mapa 9;10,2 · poste 6;9,6 · cela de guarda 2,9;10,5
- luz: janelas 2;11,5 S rasgo ,6

**Q16** — Quartel de 16 m: o grande eixo (romano; os outros trocam o meio). Lote 16, teto a 3,6.
- salas: pátio com pórtico 4,48–11,52 × 4,48–15,5 (céu) · o que todos defendem 5,68–10,32 × ,5–4,3 · dormitório 1 ,5–5,5 × ,5–4,3 · dormitório 2 10,5–15,5 × ,5–4,3 · dormitório 3 ,5–4,3 × 4,48–11,2 · cela de guarda ,5–4,3 × 11,38–13,4 · os feridos ,5–4,3 × 13,58–15,5 · a mesa e a cozinha 11,7–15,5 × 4,48–9,7 · armas 11,7–15,5 × 9,88–12,4 · comando 11,7–15,5 × 12,58–15,5
- portas (meio; largura): rua 8;15,5 2,2 · eixo 8;4,39 3 vão · dormitório 1 5;4,39 ,9 · dormitório 2 11;4,39 ,9 · dormitório 3 4,39;8 1 · cela de guarda 4,39;12,4 ,9 grade · feridos 4,39;14,5 ,95 · mesa 11,61;6,6 1,1 · armas 11,61;11,1 ,9 tranca · comando 11,61;13,9 ,95
- peças: catre ×8 ,8×1,9 [B] @ ,55;,5 11,5;,5 1,6;,5 12,55;,5 2,65;,5 13,6;,5 3,7;,5 14,65;,5 · catre ×6 1,9×,8 [B] @ ,5;4,55 ,5;5,65 ,5;6,75 ,5;7,85 ,5;8,95 ,5;10,05 · catre ferido ×2 1,9×,8 [B] @ ,5;13,62 ,5;14,68 · palha ×2 1,8×,7 [pB] @ ,52;11,42 ,52;12,66 · nicho do estandarte 1,6×,6 [H] @ 7,2;,5 · arca do soldo ,9×,48 @ 7,55;1,12 · mesa do soldo 1,1×,7 @ 9;2,4 · mesa comprida ,7×3,6 @ 13,05;5,4 · banco a ,34×3,6 @ 12,62;5,4 · banco b ,34×3,6 @ 13,85;5,4 · fogão ,6×1,2 [F] @ 14,9;5 · armeiro a ,5×1,6 @ 15;10,2 · armeiro b 1,6×,5 @ 12,6;9,88 · armeiro c 1,6×,5 @ 12,9;11,9 · mesa do mapa 1,8×1,2 @ 12,9;13,5 · quadro da ordem 1,8×,08 [h] @ 12,6;12,58 · poste ×3 ,5×,5 @ 6;9 9,5;9 7,75;6,8 · muro de treino ,3×2,4 @ 10,7;8 · tanque ,5×1,6 @ 4,95;12,9 · coluna ×8 ,35×,35 @ 5,55;5,6 10,1;5,6 5,55;7,8 10,1;7,8 5,55;10,3 10,1;10,3 5,55;12,65 10,1;12,65
- lugares: catre 1 1;3 · catre 8 14,9;3 · catre 9 3,1;5 · eixo 6,6;2,2 · mesa 14,55;8 · armas 14;11,4 · mapa 12,4;13 · poste 1 6,25;10,3 · feridos 3,1;14,5 · cela de guarda 3,2;12,4

**T8.0** — 0 · o pé. Lote 8, piso a ,15.
- portas (meio; largura): rua 4;6 1
- peças: escada que sobe ,8×1,3 [E] @ 5,15;2,6 · pilha de lenha ,6×2,2 [H] @ 2,05;2,1 · palha ,8×,8 @ 2,05;4,9 · cântaros ,5×,9 @ 5,45;4,9
- lugares: à escada 5,5;4,3 · à lenha 3;3,2

**T8.1** — 1 · os dois que dormem. Lote 8, piso a 3,65.
- peças: vão da escada que chega ,8×1,3 [E] @ 5,15;2,6 · escada que sobe ,8×1,3 [E] @ 2,05;2,6 · catre ×2 1,9×,8 [B] @ 2,05;5,15 4,05;5,15 · fogareiro ,5×,5 [F] @ 3,75;2,05 · banco ,7×,35 @ 4,4;2,05
- lugares: à escada 2,45;4,3 · catre 4;4,7 · fogareiro 4;3

**T8.2** — 2 · as flechas e a água. Lote 8, piso a 7,15.
- peças: vão da escada que chega ,8×1,3 [E] @ 2,05;2,6 · escada que sobe ,8×1,3 [E] @ 5,15;2,6 · arca das flechas 1,5×,5 @ 3,2;2,05 · cântaro ,5×,5 @ 2,1;5,4 · armeiro 1,6×,45 @ 4,2;5,5
- lugares: à escada 5,5;4,3 · arca 4;3

**T8.3** — 3 · o quadro das torres. Lote 8, piso a 10,65.
- peças: vão da escada que chega ,8×1,3 [E] @ 5,15;2,6 · escada que sobe ,8×1,3 [E] @ 2,05;2,6 · mesa do quadro das torres vistas 1,6×,7 [H] @ 3,6;5,2 · banquinho ,36×,36 @ 4,2;4,75 · relógio de água ,45×,45 @ 5,5;5,4
- lugares: à escada 2,45;4,3 · quadro 3,2;4,9 · janela 4;2,5

**T8.4** — 4 · o alto. Lote 8, piso a 14,15.
- peças: vão da escada que chega ,8×1,3 [E] @ 2,05;2,6 · cesto do fogo grande 1×1 [HF] @ 3,5;3 · lenha coberta 1,2×,7 @ 4,9;1,4 · palha molhada ,7×,8 @ 5,9;3,2 · arca das flechas 1×,5 @ 1,4;5,9 · banco do vigia 1,4×,36 @ 4,4;6,2
- lugares: sul 3,6;6,3 · leste 6,3;4,8 · norte 3,2;1,8 · oeste 1,75;5,2

---

## 12. De onde vem cada número

- **[P]** `o-mundo-e-a-planta.md` · **[D]** `as-peças-e-o-desenho.md` · **[H]** `a-história.md` · **[V]** `a-vida-e-os-ofícios.md` · **[K]** `0-DO-DIRETOR.md`: as leituras desta
  onda e as decisões do diretor, na pasta de trabalho dela.
- **As contas dos mundos** (cadeias, crimes, guerreiros, torres, cativos) são lidas dos oito mundos prontos, sem os viver [P §2 a §6]; as portas e os vizinhos dos 12 prédios de cadeia e 18 de quartel, lidas de novo para esta mão em megalópole, mundial, metrópole, anos1000 e anos100 [M].
  Não se viveu mundo nenhum para este contrato: com que frequência há alguém numa cela, depois da C0b, só a prova o dirá.
- **O sol:** `js/ceu.js:39–51`; a hora escrita `h` é `t = 0,02 + (h − 6) ÷ 13 × 0,71`; um dia do corpo, 740 s. Ao meio-dia, 61° de altura, e o sol sempre na metade sul do céu: a luz anda 0,56 m para norte por metro de altura. A água de Roma: raios do sol pela fenda até a água, espelhados até a parede, a cada
  meio milésimo do dia, com o anel de 0,42 m de raio de água.
- **Verificado no código:** `js/crime.js:33, 41, 61–64, 75–82, 299–302, 339–346, 369, 411, 493, 497–503`; `js/village.js:24, 886, 1535–1545, 1611–1613, 1620, 1671, 1700–1708, 1802, 2072, 2459`; `js/war.js:333, 360–371, 519–530, 622, 625, 832, 841, 1126–1143`; `js/army.js:166, 832`;
  `js/economy.js:383–398, 1115–1141`; `js/activity.js:875–876`; `js/soc-tutela.js:18, 41–57`; `js/interiors.js:1921, 2503, 2665`; `js/int-civicos.js:230, 235`; `js/villagers.js:2139, 2203`; `js/act-casa.js:48, 50`; `js/cam3d.js:325`; `js/possess.js:62–66`; `js/siege.js:647`;
  `js/politics.js:744, 1175`; `js/fleets.js:481, 506`; `js/expeditions.js:861, 1405`; `js/story-deeds.js:320`; `js/story-lib.js:617`; `js/devmode.js:258`; `js/city.js:663`. As outras linhas são das leituras.
- **Achados que não são desta onda e se registram:** o sacrifício toma cativos desde os 14 anos (`js/siege.js:647`) e a justiça não pergunta a idade (`js/war.js:433`,
  `J.sentence`): a C0b corrige os dois; a mesma pena para um furto e para uma morte (`Cr.sentence`): é do juiz (34); e o corpo conta por si, sem querer, um crime que viu
  (`js/crime.js:441–457`): a C6 faz disso uma escolha.
- **A história:** Pausânias 2.13 (Fliunte); Platão, *Fédon* e *Críton*; o Código Teodosiano 9.3 (os presos à luz do sol); o Cárcere Tuliano; o papiro de Brooklyn 35.1446; o
  código de Hamurábi §32 (o resgate); o hino a Nungal; as tabuinhas de Vindolanda; a Casa das Águias; Qadesh; Jericó; Birka. Autor, lugar e grau de certeza em [H §11].
- **As imagens** foram feitas por um programa de traçar raios escrito para esta onda, a partir das plantas do §11 e do sol do jogo: servem para a composição, a luz e a escala. As pessoas são manequins, e nenhuma peça tem ali o seu detalhe.
