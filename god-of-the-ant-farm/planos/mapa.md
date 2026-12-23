# O mapa de verdade

O mapa do reino sobre a mesa do conselho deixa de ser só bonito e passa a ser **útil**: a cidade desenhada nele é a cidade do
jogo, casa por casa, com o mercado, o templo, o porto e a muralha no lugar em que estão — e a arquitetura por baixo já nasce
pronta para a guerra, as rotas de comércio e os ofícios que vão usar o mapa, cada um no patch dele.

## 1. O pedido do dono (23/12/2026)

> «Claude, tá vendo essa imagem aí do mapa do reino? Achei muito legal esse conceito aí. Queria que você fizesse um mapa de
> acordo com o mapa real do reino. Por exemplo, se o reino ficar com uma determinada posição, né, se as casas, por exemplo,
> crescerem de uma determinada maneira, o mapa representar isso de verdade. Tipo, o mapa de fato representar o mapa do reino.
> Acho que isso aí vai ser muito legal. Tipo, o mercado fica em tal lugar. Aí o mapa vai representar isso, entendeu? Acho que aí
> deixa de ser ilustrativo e vira algo que de fato é útil. Inclusive isso aí pode até, né, mais pra frente, quando a gente botar o
> ofício de cartografia, de escriba, ter essa abertura, né, para o cara fazer um mapa e tal, e também para o ofício de general,
> né, de coronel, do cara usar o mapa para poder planejar as guerras, planejar tomar territórios, planejar ofensivas ou defesa do
> reino, esse tipo de coisa.»

> «Não, calma, você não precisa criar, você não precisa trabalhar nesses ofícios agora não, cara. Só assim, isso vai entrar mais
> pra frente, né? […] É só preparando o terreno para o futuro, entendeu? Que esse mapa aí vai servir para planejamento de guerra,
> de rotas de comércio, né? De como interceptar o comércio do inimigo, como interceptar uma rota, como pegar uma tropa
> desprevenida, entendeu? Isso vai entrar, mas não precisa ser agora não, tá? Só quero que você já deixe, vamos dizer assim, a
> infraestrutura, né, a arquitetura de código, né, o game design preparado para isso.»

> «Tipo, isso vai entrar, obviamente, esses ofícios vão entrar no jogo. Mas acho que mais pra frente, né? […] Agora eu só queria
> que você fizesse esse conceito aí.»

**A leitura (D-1390):** agora, o conceito — o mapa verdadeiro, que se olha e se entende no jogo normal — e a arquitetura em que
os ofícios vão entrar. Nenhum ofício, nenhuma ordem de guerra, nenhum mapa como coisa de vender: cada um no patch dele, na ordem
do [`roteiro.md`](roteiro.md).

## 2. O conceito (o que se faz agora)

1. **O reino como ele é.** A folha grande mostra as terras que o povo conhece, os rios, os morros, as matas, as estradas — e, nas
   cidades do próprio povo, **as casas onde elas estão**: a cidade que cresce para o lado do rio cresce para o lado do rio no mapa.
   As cidades dos outros são um símbolo no seu lugar: ninguém tem a planta da cidade alheia.
2. **A planta da cidade.** Escolhida uma cidade do povo, outra folha abre sobre a primeira: a cidade de perto, cada prédio no seu
   lote e do seu tamanho, desenhado pela sua função e à maneira do povo — a casa, o sobrado, o mercado com as bancas, a praça, o
   templo, o palácio, a oficina, o porto com os barcos, o quartel, a taverna, os banhos, a mina, os campos pela planta que têm, a
   muralha com as torres e os portões, as ruas de terra e as calçadas, as pontes, o aqueduto, as árvores em volta.
3. **Ele muda com o mundo.** Uma casa nova aparece; um bairro queimado sai; a muralha que se fecha se fecha no mapa. Uma obra em
   curso é uma obra; uma ruína, uma ruína.
4. **Só o que o povo sabe** (D-1301): a terra que ninguém viu é a folha em branco. O mercado clandestino é uma casa como as outras.
5. **Serve para se achar.** Os nomes — das cidades, dos bairros, dos lugares que importam — ficam na tela, por cima do desenho
   (o mapa em si não tem letras). Tocar num prédio diz o que é e como está; tocar numa cidade abre a planta dela; as rotas de
   comércio ligam e desligam; um sinal diz onde o corpo está.
6. **A cidade crescendo.** Cada prédio sabe o dia em que nasceu: um botão desenha a cidade de hoje na ordem em que ela apareceu, da
   primeira fogueira até agora.
7. **Olha-se em qualquer partida**: na mesa do conselho de um palácio, com «Olhar o mapa» — o olho vai até a folha, sobre a mesa,
   com as peças dos exércitos onde eles estão —; no passeio dos palácios, pelo mesmo caminho; e na vista do deus, pelo painel do
   povo e da cidade. Onde a qualidade não tem a mesa nobre, o mesmo desenho enche a tela.

## 3. O que ele vai ser na mão de cada ofício (depois, cada um no seu patch)

| Quem | Patch | O que faz com o mapa | O que já fica pronto para ele |
|---|---|---|---|
| **Quem governa** e o conselho | 40 | olha o reino e decide: onde a próxima obra, que cidade socorrer; ouve o general com o dedo na folha | a folha, a planta, tocar numa coisa e saber dela |
| **O comandante** (general e coronel são títulos) | 33 | planeja o ataque, a defesa, a tomada de um território; escolhe por onde marchar, onde esperar, quando atacar | as ferramentas sobre a folha, as peças, a camada dos planos |
| **O batedor e o espião** | 33, 34 | trazem o que viram: a tropa em tal lugar, há dois dias; a planta da cidade inimiga, com o portão fraco | cada coisa do mapa diz quem a sabe e desde quando |
| **O salteador, o corsário, o pirata** | 34, 36 | leem a rota do outro: onde a estrada passa na mata, a ponte, o estreito | a camada das rotas, por terra e por mar, com o caminho de verdade |
| **O mercador e o caravaneiro** | 37 | a rota mais curta, a mais segura, o que falta em cada cidade | as rotas com o comprimento e o tempo de viagem |
| **O navegador** | 36 | os portos, as correntes, as terras novas que entram na folha | o mar que o povo viu, e só ele |
| **O escriba** e **o cartógrafo** (ramo do naturalista) | 38 | **fazem o mapa**: medem, desenham, copiam, vendem; o mapa roubado, o mapa errado, o mapa velho | o desenho sai de dados guardados, não do mundo: um mapa de ontem se desenha como era ontem |
| **O engenheiro, o recenseador, o medidor dos campos, o fiscal** | 34, 38 | o muro novo riscado na planta; as casas contadas; o campo medido contra o declarado | cada prédio com o seu lote e o seu nome na folha |
| **O correio** | 37 | o tempo que uma notícia leva; o mapa que se atrasa | o dia de cada coisa sabida |

### 3.1 Como se planeja uma guerra sobre ele (o desenho do jogo, para o 33)

1. **A notícia, não a verdade.** O exército inimigo aparece onde foi **visto pela última vez**, com o dia; quanto mais velha a
   notícia, mais apagada a peça e maior a roda em volta dela — o quanto ele pode ter andado desde então. Sem batedor, sem peça.
2. **O plano é uma coisa do conselho.** Traços e peças sobre a folha: marchar por aqui, esperar ali, atacar ao amanhecer, cortar a
   volta. Cada plano tem autor, dia e alvo, fica no mundo (no save) e pode ser roubado por um espião — ou deixado à mostra de
   propósito, falso.
3. **A conta que o comandante faz.** O tempo da marcha pelo caminho de verdade (a mata, o rio, a ponte), a comida para tantas
   bocas em tantos dias, quem chega primeiro, o que se perde deixando a cidade sem guarda.
4. **Interceptar.** Duas coisas que andam — uma caravana na rota, a minha tropa — e o lugar onde se encontram: a folha mostra em
   que trechos da rota ainda dá tempo de chegar antes, e quais deles escondem quem espera (a mata, o desfiladeiro, a ponte).
5. **Pegar desprevenida.** Uma tropa dorme, acampa, atravessa um rio, volta carregada: a hora e o lugar valem mais que o número. O
   mapa diz o que se sabe disso; o resto é risco.
6. **A ordem anda a pé.** O plano aceito vira ordens (as portas da guerra que já existem: `G.Wars`, os bandos, as frotas), que
   chegam por quem as leva; o mapa mostra o que foi mandado e, quando a notícia volta, o que aconteceu.
7. **O mesmo para quem não é o jogador.** Um general do mundo planeja com o que o povo dele sabe, pela mesma porta — nunca com a
   verdade do mundo.

## 4. A arquitetura (o que fica pronto agora)

Três coisas separadas, cada uma na sua porta:

- **O que se sabe — `G.Mapa`** (`js/mapa.js`): puro, sem 3D, sem tela, sem sorteio, sem escrever nada. Um dia o general do mundo
  pergunta a ela no passo do mundo; por isso ela não guarda nada que dependa de quem olhou.
- **Como se desenha — a mão de cada povo** (`js/mapa-arte.js`, `js/mapa-planta.js`, `js/mapa-<povo>.js`): só dos dados, nunca do
  mundo. Os dados são texto: guardados e lidos de novo, o desenho sai igual.
- **Onde se olha** — a folha sobre a mesa (`js/mapa3d.js`) e a tela (`js/mapa-ui.js`): os nomes, os toques, as ferramentas.

### 4.1 A janela, as camadas, as feições

```js
// a janela J: um pedaço do mundo como um povo o conhece (x0, y0, w, h em casas do mundo)
G.Mapa.reino(fid, asp)          // → J { fid, set: 0, escala: 'reino', x0, y0, w, h, asp } ou null
G.Mapa.cidade(set, asp, fid)    // → J { fid, set, escala: 'cidade', … } ou null: só de uma cidade cuja planta o povo tem
G.Mapa.temPlanta(fid, set)      // as do próprio povo; um dia, a que um espião trouxer
// uma camada: o que uma parte do mapa mostra. Um módulo novo registra a sua, e a mesa, a tela, o toque e a prova a conhecem
G.Mapa.camada(id, { ord, nome, escalas: ['reino', 'cidade'], liga, viva, le(J, o) /* → [feição…] */, sig(J) /* → texto */ })
//   liga: a tela oferece ligar e desligar (as rotas, os bairros); viva: anda sozinha (as tropas), lida a cada segundo e meio, fora da pintura
//   pinta: entra na folha pintada e na assinatura dela (sem isto, quem a desenha é a tela); toque: quem vem antes sob o dedo (0 primeiro);
//   nomes: o quanto pesam os nomes das suas feições (sem isto, a tela não as nomeia)
// uma feição: uma coisa no mapa, onde ela está
{ c: 'predios', k: 'mercado', id, x, y, w, h /* o lote */, pts /* ou uma linha */, t /* o grau */, dir, est: '' | 'obra' | 'ruina' | 'fogo',
  nasceu, nome, meu, povo, cor, v /* 0–1, do id: a variação */, sabe: { de: 'seu' | 'visto' | 'boato', dia } }
G.Mapa.le(J, { camadas, ate })  // → L { J, terra, camadas: { id: [feição…] } }: JSON puro. ate: um dia — só o que já tinha nascido
G.Mapa.sig(J)                   // muda quando a pintura mudaria (as camadas vivas de fora)
G.Mapa.sig(J, G.Mapa.PINTA)     // só a da folha pintada; G.Mapa.sigs(J, so) → { id: texto }, uma por camada
G.Mapa.em(L, x, y, r)           // as feições sob um ponto do mundo, por ordem do toque (G.Mapa.toque(id, f))
G.Mapa.diz(f)                   // { nome, linhas } o que se sabe dela, para a tela; a primeira linha é para que ela serve (G.Mapa.serve(f))
// na tela, em fatias: G.Mapa.lendo(J, q) (um gerador), nunca o le de uma vez
```

**As camadas de agora:** `terra` (a costa, as águas, a altura, a mata), `arvores`, `campos`, `ruas`, `pontes`, `aquedutos`, `muros`,
`predios`, `cidades`, `bairros` (só os nomes), `rotas` (por terra e por mar; liga), `barcos` (os do povo, no cais), `tropas` (os
exércitos e as frotas; viva). **As que vão chegar**, cada uma com o módulo do seu patch: `planos`, `batidas` (o que os batedores
viram, com o dia), `rotas-alheias`, `perigos`, `censo`.

**A cidade de outro povo é uma marca**, com um lugar na folha que a leitura escolhe (`sx`, `sy`, `raio`): a mão, o nome e o dedo leem
o mesmo. Dela só se diz «Cidade grande» ou «Povoação» e desde quando os povos se conhecem — o mundo ainda não guarda o que cada povo
sabe de cada cidade; é do patch dos batedores. `pontes` traz também o vau (`k: 'vau'`).

### 4.2 A mão de cada povo

A folha da cidade é pintada pelo mesmo caminho da do reino (`Mp.arte`, em passos), com um vocabulário de desenhos por povo: um
desenho por função, no quadro do lote (`mapa-planta.js` diz a caneta, o quadro e o que falta a cada mão; quem não tem um desenho
usa o comum, na tinta do povo). Um desenho de camada nova entra pelo mesmo registro.

### 4.3 A tela e as ferramentas

`G.MapaUI.abre({ b })` (a mesa de um prédio) ou `({ fid, set })` (o painel do deus). A tela não sabe se a folha está na mesa ou
enche a tela: as duas são uma **superfície** com as mesmas perguntas (onde um ponto do mundo cai na tela, que ponto do mundo está
sob o dedo, arrastar, aproximar). Sobre ela, **uma ferramenta por vez**: agora só `olhar`. O comandante chega com a dele:

```js
G.MapaUI.ferramenta('marchar', { nome, icone, pode(J), toque(J, x, y, feicoes), arrasta(…), solta(…), camada: 'planos' })
G.MapaUI.camada('planos', (pena, feicoes, J) => …)   // como a tela desenha a camada dele
G.MapaUI.ficha((f, J) => …)                          // o que ele acrescenta à ficha de uma coisa
G.MapaUI.muda('planos')                              // o plano mudou: só essa camada é lida de novo, e a folha não se pinta
```

### 4.4 O que não se faz agora, de propósito

Nenhum plano no save, nenhuma ordem, nenhum mapa no inventário, nenhuma conta de emboscada: código sem uso apodrece. O que existe
hoje é usado hoje — a camada, a feição com quem a sabe e desde quando, os dados que se guardam, a ferramenta —, e cada uma dessas
portas tem a sua prova.

## 5. O contrato da frente (quem faz o quê)

**As leis.** Só se vê: nada escreve no mundo nem sorteia (as variações pelo `G.hash` do id). Nada vem do nada: a folha é do que o
povo tem (`Mp.suporte`), o ouro só de quem tem ouro. Nenhuma letra no desenho. Desenho próprio, inspirado nos mapas antigos, nunca
copiado. Gente, se houver, vestida; nada de sofrimento como enfeite.

**As medidas.** A folha do reino e a da cidade em 1.536 pontos na Média, 2.048 na Alta, 3.072 na Ultra; um lote de casa (4 m) com 18
pontos ou mais na planta; nenhum passo da pintura acima de 4 ms num PC; a planta inteira pintada em menos de 1,5 s de passos. O que
se lê de um mundo de 160 casas de lado, em menos de 40 ms. O jogo com o mapa aberto não perde quadros.

**Os arquivos e os donos.**

| Mão | Arquivos | O que entrega |
|---|---|---|
| A base | `js/mapa.js` (novo), `js/mapa-planta.js` (novo), `js/mapa3d.js`, `js/mapa-arte.js`, `qa/mapa.js` (novo), `qa/visual/mapa-folha.js` (novo) | as janelas, as camadas, as feições; a pintura da planta com o vocabulário comum; a folha do reino com as casas; a folha de provas |
| A arte 1 | `js/mapa-egipcio.js`, `js/mapa-asteca.js` | os desenhos da cidade à maneira do egípcio e do asteca |
| A arte 2 | `js/mapa-grego.js`, `js/mapa-romano.js` | … do grego e do romano |
| A arte 3 | `js/mapa-nordico.js`, `js/mapa-classico.js` | … do nórdico e das primeiras cidades |
| A tela | `js/mapa-ui.js` (novo), a sua seção do `css/style.css`, `js/passeio.js` (o olho), `js/ui.js` (o botão do deus), `qa/visual/mapa-tela.js` (novo) | olhar o mapa na mesa e na tela, os nomes, o toque, as rotas, a cidade crescendo |
| O crítico | nenhum | as fotos, a verdade do mapa contra o mundo, o celular e o PC |
| O acabamento | todos | o que o crítico achou |

**Os números:** decisões D-1390 a D-1409, bugs L-2640 a L-2669, limites de prova T-2505 a T-2529, regras do guard 840 a 849.

**As provas** (`qa/mapa.js`, em Node, menos de um minuto): a planta é a cidade — todo prédio do povo na janela é uma feição no seu
lote, e nenhuma a mais; erguer, queimar, derrubar, murar e calçar muda a assinatura e o desenho; nada do que o povo não sabe; o mundo
igual antes e depois, sem sorteio; o que se toca é o que está ali; guardada e lida de novo, a folha se pinta igual; todo tipo de
prédio tem desenho em toda mão, dentro do seu lote; as rotas são as do mundo; o verbo na mesa do conselho de qualquer mundo.
