# A vitrine — os salões do poder que se veem

> O pedido do dono (22/12/2026): «usar as habilidades, a capacidade de gerar gráficos bonitos, de gerar coisas foda, de modelagem
> 3D absurda, das edificações, dos detalhes. Eu quero que você me surpreenda… usa o Blender, usa todas as ferramentas necessárias…
> Eu quero uma coisa linda.» E o de antes: «o palácio tem que ser majestoso por dentro, tem que ser lindo, tem que ser incrível,
> perfeito, bonito esteticamente, artístico.»
>
> Este arquivo é o contrato: o que se faz, quem faz o quê, as portas entre os arquivos, as medidas, a direção de arte de cada
> povo e como se prova. É a frente visual da onda A dos Interiores 3 (`interiores-3-onda-a.md`); a vida do palácio (os ofícios,
> o conselho, o banquete) vem depois, por cima do que aqui fica de pé.

## 1. O que muda para quem joga

Hoje o salão do trono é uma sala grande de reboco liso com uma cadeira, duas lamparinas e seis bancos. Vira o lugar mais bonito do
jogo: colunas com capitel esculpido, friso em relevo, teto trabalhado, piso de mosaico ou de pedra polida que reflete, o trono de
estado sobre o estrado, as estátuas dos dois lados, o fogo dos braseiros no ouro, o sol entrando em fachos pelas janelas altas —
cada povo com a sua arte. Depois do salão, a sala do conselho, a audiência, o banquete, o pátio; e a fachada, vista da rua.

**A barra:** uma foto tirada à altura dos olhos, da porta, tem de fazer a pessoa parar. Ver a §8 (a lista da crítica de arte).

## 2. Como funciona (a arquitetura)

```
 arte/nobre/*.py ──(barro, relevo, gravação, tinta)──► js/nobre-<povo>.js   o pacote: as figuras e as formas de um povo
                                                         │  (nunca no index.html: vem só quando um salão daquele povo abre)
                                                         ▼
 js/nobre3d.js   G.Nobre3D   abre os pacotes, faz a forma (geo) e o material nobre (PBR na luz da sala, o reflexo, o corte do olho)
                                                         │
 js/int-palacio.js  a planta: o que é sólido, o que acende, onde se senta ──► S (a sala dita a uma receita)
                                                         ▼
 js/sala3d.js    G.Sala3D    o kit K (a linha, a parede, o piso, o teto, o modelo, o facho…) e a vida de um interior aberto
 js/sala-<povo>.js           a receita de cada povo: G.Sala3D.estilo('grego', { trono(S, K) {…}, conselho(S, K) {…}, fora(F, K) {…} })
 js/fachada3d.js G.Fachada3D a mesma arte do lado de fora: a fachada nobre de um palácio perto do olho
```

**Três leis:**

1. **O mundo manda.** Coluna, estrado, trono, braseiro, estátua e banco são da planta (sólidos para o corpo e para as pessoas,
   com lugar, com fogo que tem causa). A receita só lhes dá a cara. Uma receita nunca põe no caminho uma coisa em que o corpo
   esbarraria sem ela estar na planta: o que ela acrescenta fica na parede (até 12 cm; até 60 cm dentro da faixa do estrado), no
   teto, no chão (até 2 cm de altura) ou sobre uma peça da planta.
2. **Nada vem do nada** (D-440). O material é o que o povo tem: o ouro só com ouro (senão bronze, senão ocre pintado: o
   `precioso` do material), o ferro, a lã, o couro idem. Pedra, madeira, barro, reboco e tinta de terra: todo povo tem. Nada de
   vidro, prata, linho, jade ou obsidiana de verdade — a pedra colorida é «pedra», a cor é tinta.
3. **Só se vê.** Nenhum arquivo daqui escreve no mundo nem tira de acaso nenhum: a escolha é do id do prédio (`S.dado(k)`).

**Quando:** `G.Nobre3D.on()` — a partir da Média. Na Baixa, sem o pacote, ou até ele chegar: o interior de hoje. O celular roda
na Média, com as figuras menores. O PC é o alvo (Alta e Ultra).

## 3. O pacote (o formato que o ateliê escreve e o motor lê)

`js/nobre-<povo>.js` (e `js/nobre-<povo>-2.js`, … — até 8 MB cada; pedidos por `mais`), gerado, nunca à mão:

```js
G.Nobre3D.receive('grego', {
  v: 1,
  tex: { trono: { w: 2048, h: 2048, a: 'data:image/webp;base64,…', n: 'data:image/jpeg;base64,…', o: 'data:image/webp;base64,…', heroi: 1 } },
  modelos: { trono: { set: 'trono', box: [x0,y0,z0, x1,y1,z1], lod: [{ nv, nt, p, n, t, i, i32, ub }, …], anc: { assento: [0,0.5,0.1] }, duplo: 0 } },
  trims:   { friso:  { set: 'faixas', v: [0.62, 0.74], h: 0.9, len: 3.6 } },
  tiles:   { reboco: { set: 'parede', m: [2.4, 2.4] } },
  murais:  { emblema: { set: 'piso', uv: [0, 0, 0.5, 0.5], m: [3.2, 3.2] } },
  mais: ['nobre-grego-2.js'],
});
```

- **`tex`** — um jogo de figuras: `a` a cor (sRGB), `n` o relevo (tangente, à maneira do OpenGL: +Y para cima), `o` a sombra de
  contato, a aspereza e o metal em R, G, B (o metal: 0 ou 255). Lados em potência de 2, até 2048. Só **WebP ou JPEG** (o relevo em
  JPEG 4:4:4: o WebP borra o relevo; nada de AVIF — o aparelho do dono pode não abrir). `heroi: 1` — a figura fica um degrau maior
  em cada qualidade (o trono, o emblema do chão).
- **O precioso:** onde o metal é de cor quente (ouro, bronze), o material o pinta de ouro, de bronze ou de ocre conforme o que o
  povo tem. Pinte ouro como ouro no `a`; o motor faz o resto. O ferro (cinza) fica ferro.
- **`modelos`** — metros, Y para cima, a frente para **+Z**, a origem no chão, no meio da base. `lod[0]` de perto, `lod[1]` ≤ 25 %
  dos triângulos. `p` Uint16 sobre a `box` (ou a `box` do próprio nível), `n` octaédrica em Int8, `t` Uint16 sobre `ub` (ou
  [0,1]), `i` Uint16 (ou Uint32 com `i32`), tudo em base64. `anc`: pontos com nome (o assento, onde pende uma lamparina). **`bico1`, `bico2`, …** num lampadário: a ponta de cada pavio, onde a
  chama nasce — o motor acende uma chama em cada um (D-1303); sem eles, uma só, no meio do alto da peça. A receita também pode dizê-los
  (`K.item(it, 'lampadario', { bicos: [[x, y, z], …] })`, no quadro do modelo).
- **`trims`** — faixas horizontais de uma figura que se repete ao longo de u: `v` de baixo a cima, `h` a altura em metros, `len` os
  metros de uma repetição. **v = 0 é o pé da figura** (o `flipY` do three).
- **`tiles`** — a figura inteira se repete a cada `m` metros. **`murais`** — um retângulo da figura, com o seu tamanho em metros.
- **Os grupos (D-1206).** O pacote de um povo tem um primeiro grupo, sem nome — os salões, as fachadas, os templos —, que toda casa vestida pede, e outros
  que só algumas salas desenham: hoje um, **`corte`**, o do palácio vivido (o banquete, o tesouro, o gabinete, o arquivo), em `js/nobre-<povo>-corte.js`
  (`-corte-p2.js`…), cada arquivo com o seu `g: 'corte'`. A oficina escreve nele com `Pacote('grego', 'corte')` ou `Atelie('grego', grupo='corte', …)`. Quem o
  pede é a sala: a receita diz `banquete.grupo = 'corte'`, e o motor o traz quando uma dessas salas abre; os salões vestem-se antes, sem esperar, e a sala
  entra quando ele chega. Uma peça do grupo pode vestir as figuras do primeiro (um leito com o bronze dos salões); nunca o contrário.
- **O orçamento de um povo:** 14 MB de arquivo no primeiro grupo (salão, conselho, fachada, templo; D-1288) e 6,5 MB no `corte` (D-1095o). Trono ≤ 20 mil triângulos; coluna inteira ≤ 9
  mil; estátua ≤ 12 mil; o que pode ser o herói de uma sala do palácio vivido (a cratera, a harpa, o biombo, a parede das taças, o aparador, a arca, o cofre, a estante, o leito, a cama) ≤ 9 mil; os outros ≤ 6 mil. A sala inteira ≤ 350 mil triângulos e ≤ 45 chamadas de desenho; só vão à placa as salas
  que o olho alcança (D-1207).

## 4. O material nobre — `G.Nobre3D` (V1)

`N.mat(povo, set, { corte: 'olho' | 'trama' | '', precioso, dupla, cor, brilho })` → um `MeshStandardMaterial` do three remendado:

- **a luz da sala** — o volume da `G.Luz3D` (o `gxVolAt` do `ceu3d.js`), o sol com a sombra, as chamas: como todo material aceso;
- **o reflexo** — só o especular vem do ambiente; a parte difusa do ambiente é 0 (a sala já tem a sua luz). A força do reflexo
  acompanha a luz da sala (à noite, com o fogo apagado, o ouro não brilha sozinho). Na Média, um ambiente parado; na Alta e na
  Ultra, **a sonda da sala** (uma câmera de cubo na camada dos interiores, uma face por quadro, refeita quando a luz muda), com o
  reflexo corrigido pela caixa da sala: a janela aparece no piso polido onde deve;
- **o ouro** — folha de ouro (linear ≈ 1,00 0,70 0,29, aspereza 0,28–0,42), escuro nos fundos (a sombra do `o` pesa também no
  especular), nunca amarelo de plástico;
- **o corte do olho** — `corte: 'olho'` para o que é casca (parede, teto, coluna encostada), que cede como a casca (`M3EYE`);
  `'trama'` para o que é peça (trono, estátua, coluna solta: `M3FADE`), com as portas que o `build3d.js` dá em `B3.eyeGLSL()`;
- as figuras pela qualidade (Média 512, Alta 1024, Ultra 2048; as `heroi` um degrau acima), a memória devolvida quando nenhum
  salão daquele povo está aberto há um minuto.

Pronto quando: as fotos do salão (de dia e de noite) mostram ouro que parece ouro e mármore que parece mármore, sem a peça «acesa»
no escuro; o console limpo na Média, na Alta e na Ultra; `qa/visual/nobre.js` (Node, segundos) prova a leitura do pacote, os
remendos do sombreador no lugar e os orçamentos de todo pacote que existir.

## 5. A sala — `G.Sala3D`, `S` e o kit `K` (V2)

`S` já está escrita no `js/sala3d.js` (leia o cabeçalho): a sala no seu próprio quadro — o meio do chão na origem, o fundo (o trono)
em −z, a frente (a porta) em +z, `S.lados.fundo|frente|esq|dir` com as aberturas, `S.itens`, `S.colunas`, `S.tem(m)`, `S.rico`,
`S.precioso`, `S.dado(k)`. `S.H` é o teto do andar: o salão aberto até a cumeeira sobe além dele, e a altura de cada ponto é a do `S.telhado`
(`null` onde há teto; com ele `K.aguas`, `K.caibros`, `K.trave`), com as aberturas do `S.lanternas`; o estrado, degrau a degrau, é o `S.estrados`
(`[{ x0, z0, x1, z1, y }]`, o alto por último). A receita que desenha as colunas do salão aberto (`K.item`, `K.toma`) tira com elas as traves
simples que as amarram: as lavradas são dela. O kit que a receita recebe (as assinaturas são o contrato; o V2 pode acrescentar, não tirar):

| Porta | O que faz |
|---|---|
| `K.modelo(nome, { p, ry, k, cor, lod })` | uma peça do pacote, por instância |
| `K.item(it, nome, o)` | a peça da planta `it` desenhada com o modelo `nome` (e tirada das caixas do `FURN`); falso se o pacote não a tem |
| `K.toma(it)` | a receita desenha a peça da planta: ninguém mais |
| `K.linha(trim, { lados, y, perfil, sai, de, ate, vaos })` | uma faixa ou uma moldura ao longo das paredes: `perfil` é a seção ([[sai, sobe], …], a figura correndo por ela), com a meia-esquadria nos cantos, cortada nas aberturas que a cruzam |
| `K.parede(lado, { de, ate, u0, u1, tile\|mural\|trim, sai })` | o revestimento de um lado entre duas alturas, recortado nas aberturas |
| `K.moldura(lado, vao, { trim, w, sai, inteiras })` | o batente de uma abertura; `K.vaos(lado, tipo)` as lista. `inteiras`: quantas figuras a faixa tem no seu comprimento — cada lado leva um número inteiro delas, cada canto uma só, e uma janela rente ao chão três lados (L-2691h) |
| `K.cortina(lado, janela, { tile, cor, laco, sem })` | o pano da janela de quem dorme: a sanefa em festões e um pano franzido de cada lado, dentro do vão; `sem`: o lado de uma chama (D-1095n) |
| `K.pedra({ tile, cor })`, `K.ombreira(lado, vao, { tile, cor } \| false)` | o vão pela espessura da parede — os lados, a verga, o peitoril, a soleira — em pedra: toda abertura o tem sozinha, na pedra que veste aquele lado; `K.pedra` escolhe a da sala inteira, `K.ombreira` a de uma só (`false`: a receita tem o seu) (L-2637) |
| `K.piso({ tile\|mural, r, y })`, `K.medalhao(mural, { x, z, ry, k })` | o pavimento e o seu emblema |
| `K.teto({ tile\|mural, y })`, `K.caixoes({ nu, nv, fundo, trim, desce, modelo })`, `K.vigas({ eixo, passo, sec, trim, y })` | o teto: pintado, de caixotões fundos de verdade, de vigas |
| `K.bloco(r3, { trim, tile, cor })`, `K.torno(perfil, o)`, `K.varre(perfil, caminho, o)` | as formas simples feitas no jogo; `sombra: false` no torno e no varrido: não fazem sombra nenhuma (uma lâmpada pendurada, cuja luz arde dentro do prato: L-2691n) |
| `K.pano({ mural, x, y, z, ry, w, h, ondas })` | o pano que pende e mexe de leve |
| `K.mapa(peça, { ry, y, margem })` | o mapa do reino sobre uma mesa (D-1301); a mesa do conselho o ganha sozinha, sem a receita pedir — quem o quer de outro jeito chama a porta antes |
| `K.fachos()` | o sol que entra pelas janelas em fachos de luz com poeira, só quando ele entra mesmo |
| `K.porta(vao, nome, { duas })`, `K.portas({ folha, grande })` | a folha nobre de uma porta da sala no lugar da tábua (D-1283): o motor a pendura nos gonzos da porta do mundo e a vira com ela, do tamanho do vão, em duas folhas num vão de mais de 1,5 m. **Toda porta de um prédio vestido já a tem sem pedir** (D-1289: as dos cômodos sem receita também, desde os primeiros quadros do interior aberto), com os modelos `folha-dentro` (1,2 × 2,6 m, uma folha) e, num vão de mais de 1,5 m, `porta-folha` (1,2 × 4,2 m, em duas: a mesma da fachada); a receita só chama para trocar uma (`K.porta(v, nome)`) ou para não as querer (`K.portas(false)`). Na fachada, fechadas: `K.fecha([x, y, z], ry, w, h)` |

Tudo o que não é modelo é juntado por material (uma malha por jogo de figuras e modo de corte), com a cor do vértice para a sombra
dos cantos. `Sa.make` trabalha por fatias: nenhum quadro pára mais que alguns milissegundos. `Sa.step`: o pano, o facho, o nível. As
coisas do `G.Dentro3D` numa sala nobre: as do livro ficam (o que se come, o que se bebe); o tapete e o pano de parede dele não
atravessam a arte da receita.

Pronto quando: uma receita de prova com o pacote de prova enche o salão sem erro, nas quatro direções em que um palácio olha a rua,
`qa/visual/sala.js` (Node, < 1 min) prova — todo recorte fora das aberturas, os cantos fechados, nada além das folgas da lei 1, os
triângulos e as chamadas no orçamento, o `drop` devolve tudo —, e o `encarna` e11 passa.

## 6. A planta do poder (V4)

O salão do trono de `palacio`, `grande_palacio` e `palacio_colossal`: 14 m de través, 9,4 m de fundo, 9,4 m de pé-direito. No quadro
do `S` (x para a direita, z para a porta, o fundo em z = −4,7):

- **`estrado-trono`** 4,0 × 2,7 × 0,45, encostado no fundo, no meio (z −4,7 a −2,0): três degraus de 15 cm na frente (dois pisos de
  0,30); os lados são uma borda, que ninguém sobe nem desce. O corpo e as pessoas sobem andando, sem pulo; quem senta no trono está à altura dele.
- **`trono-estado`** 1,2 × 1,0 (assento a 0,50 do estrado), em cima do estrado, z ≈ −4,1. É o trono do governante: tudo o que hoje
  procura a peça `trono` continua achando (a corte, a audiência, o retrato do lugar).
- **`coluna`** × 8: duas fileiras em x = ±3,6, em z = −4,0, −1,4, +1,2, +3,8 (a porta de cada lado cai no meio de um vão), sólidas,
  0,9 × 0,9, até o teto. O nórdico: postes de 0,55. O clássico: as mesmas.
- **`estatua`** × 2: 0,9 × 1,8 × 1,9, em (±2,7, −2,75), olhando para a porta.
- **`braseiro-estado`** × 2 em (±3,6, −0,1), no vão entre as colunas (0,7 × 0,7 × 1,1), com fogo de verdade: aceso como o
  `lampadario` de hoje (a mesma causa, a mesma pergunta), e os dois `lampadario` no estrado, nos cantos do fundo.
- **`banco-corte`** junto às paredes dos lados; a guarda em (±2,6, −1,2); a audiência em fileiras na nave, o corredor do meio livre.
- **O fogo do salão:** o nórdico, o lar comprido (3,2 × 1,0) em (0, +0,9); o clássico, o `lar-redondo` de 2,4 m em (0, +0,7).
- **As janelas:** o fundo sem as duas do meio (a parede atrás do trono é a tela do salão: 6,3 m inteiros), as duas das naves
  laterais ficam; a frente ganha uma fileira alta por cima do portal (a luz que cai no trono).
- **O nórdico é aberto até o telhado** (como a taverna: D-720).
- **O conselho** (`grande_palacio`, `palacio_colossal`: 7,4 × 9,4): a `mesa-conselho` de 6,0 × 1,3 no eixo, a `cadeira-alta` do
  governante na ponta do fundo e as dos conselheiros dos dois lados. No `palacio` (3,5 × 9,4), a de 4,0 × 1,1.

A versão das plantas sobe só nesses três tipos (`In.VERSION_T`), com o catálogo deles refeito e os outros iguais byte a byte. Toda
peça nova tem a sua caixa simples no `FURN` (a Baixa e quem espera o pacote).

Pronto quando: as plantas dos seis povos nos três tamanhos passam no validador e no catálogo; a corte e a audiência funcionam
(as provas rápidas do palácio); o corpo sobe o estrado andando e senta no trono de quem governa como hoje; `qa/salao-trono.js`
(Node, < 1 min) prova.

## 7. O palco, o estúdio e a fachada (V5)

- **O palco** — `node qa/visual/palco.js SAIDA.json`: um mundo pequeno de prova com um palácio de pé de cada povo (e um grande
  palácio de dois), a corte dentro, o ouro e o bronze tidos, a hora boa. Só para as fotos; não vai para o `worlds/`.
- **O estúdio ao vivo** — `qa/visual/estudio.js`: um navegador que fica aberto com o palco carregado e o corpo no salão; a um
  pedido (uma linha num arquivo ou na entrada), relê `js/sala-<povo>.js`, o pacote e, se preciso, `js/sala3d.js` / `js/nobre3d.js`, refaz a sala
  e tira as fotos pedidas em segundos, sem abrir o jogo de novo. Câmeras: `porta` (da porta para o trono, 1,65 m), `trono` (de perto),
  `volta` (do trono para a porta), `alto`, `detalhe:<x,y,z,→x,y,z>`, `rua` (a fachada), `rua-perto`. Horas quaisquer. A luz assada antes
  da foto, o console vigiado.
- **A fachada** — `G.Fachada3D` (`js/fachada3d.js`): um palácio cujo povo tem a receita `fora` é, a menos de 60 m do olho, desenhado com
  a fachada nobre (o pórtico, as colunas, o frontão, a escadaria, as portas, as estátuas) no lugar da massa do quarteirão
  (os cortes do `build3d.js` tiram a de antes), com dois níveis; de longe, a de hoje. `F` é o quadro de fora: os lados para
  fora, as aberturas, as colunas da forma, a escadaria, os beirais e as empenas, os corpos do prédio.
  O que `F` traz está dito no topo do `Fa.fora` (`js/fachada3d.js`): `F.lados` com os nomes em `F.corpo`, `F.patio`, `F.podio` e `F.volta` (as paredes
  todas: uma linha que dá a volta é pedida uma vez só, com ela, ou as quinas não se acham; servem
  no `K.parede`, `K.linha` e `K.moldura` como os lados de uma sala), `F.colunas`, `F.degraus`, `F.portais`, `F.telhados`, `F.empenas`,
  `F.frontao`, `F.cornijas`, `F.entablamentos`, `F.itens`, `F.roupa`, `F.els`. **O que a receita desenha no lugar da peça de hoje, ela
  toma** (`K.toma(F.colunas)`, `K.toma(F.roupa)`…); o que não toma continua. Quem reveste as paredes toma a `F.roupa` (os caixilhos de
  hoje saltam até 16 cm). As folhas de uma porta vão pelo `K.folha` / `K.folhas`. De longe (`F.longe`) a receita roda outra vez, com o
  kit mais simples, e pode deixar de fora as miudezas — mas toma as mesmas peças. `node qa/visual/fachada.js PASTA_DO_JOGO` confere.
  O palácio ferido escurece sozinho, pela mesma fuligem do desenho de antes; `F.ferido` (0 inteiro, 1, 2, 3 quase em ruína) é para a
  receita que quiser dizer mais — uma cornija partida, uma cortina a menos (D-1235).
- **Os fogos da entrada** (D-1285): de noite a fachada vive do fogo. A receita põe uma bacia sobre uma base do seu povo de cada lado
  da escada, onde ninguém anda, e diz onde fica a borda dela — `K.fogo([x, y, z], { r: o raio, alto: a altura das chamas })`, no
  quadro de `F`; o motor a acende (só no escuro, com alguém acordado no palácio e a lenha do povo: a mesma causa do braseiro de
  Estado do salão) e o `fx3d.js` desenha as brasas, as línguas, as faíscas e a luz que sobe pela parede. A receita nunca acende nada.

## 8. A barra da arte (a lista da crítica)

A crítica olha as fotos do jogo — nunca o que o autor diz — e reprova por qualquer destas:

1. **A composição:** da porta, à altura dos olhos, o trono é a primeira coisa que se vê, emoldurado pelas colunas; a luz leva a ele.
2. **Nada liso:** nenhum pedaço maior que 1,5 m² sem relevo, desenho, veio ou desgaste, visto a 2 m.
3. **Todo encontro tem moldura:** o rodapé, a cornija, a base e o capitel, o batente.
4. **O material se lê** de um olhar: o mármore, o ouro, a madeira, a lã, o reboco pintado — pela luz neles, não só pela cor.
5. **O relevo é fundo:** sombra nos recortes, luz nas arestas; nunca papel de parede.
6. **A cor:** três tons que mandam e um acento; o ouro em até um décimo do que se vê; nenhum tom de brinquedo.
7. **A escala:** o assento a 0,5 m, o degrau de 15 cm, a figura do friso legível do chão.
8. **A nitidez:** ≥ 256 pontos por metro à altura dos olhos na Ultra (512 no trono e no emblema).
9. **Sem defeito:** emenda à vista, figura esticada, peça no ar, faces brigando, luz vazando, mancha preta, repetição que salta.
10. **De noite:** o fogo faz poças quentes, o ouro responde, o salão continua lindo e legível.
11. **De verdade e original:** plausível para o povo, com causa (D-440), inspirado na história e nunca cópia de uma obra ou de um
    jogo. As figuras humanas sempre vestidas; nada de cativos ou de sofrimento como enfeite.

## 9. A direção de arte, povo por povo

As referências (o que existia, com as fontes) estão no `levantamentos/interiores3-D-referencias.md` (§2). As peças de cada povo, com o corte do
salão e as medidas: [`vitrine-pecas.md`](vitrine-pecas.md). As alturas são do chão do
salão (9,4 m). Os nomes das peças do pacote são os mesmos em todo povo: `trono`, `estrado` (as peças do estrado), `coluna` (inteira, ou
`base`, `fuste`, `capitel`), `estatua`, `braseiro`, `lampadario`, `banco-corte`, `mesa-conselho`, `cadeira-alta`; e os do povo.

### Grego — «o marfim e o mar»
**Paleta:** mármore quente `#e9e2d4`, azul fundo `#1f3f6e`, vermelho de terra `#8f3a28`, ouro; seixo escuro `#2b2b2e` e creme `#e4dac4`.
- **Colunas** jônicas: base ática com trança em relevo, 24 caneluras, pescoço de palmetas e lótus, volutas de olho dourado, ovos e dardos.
- **Paredes:** ortostatos de mármore cinza de 1,1 m com moldura branca; reboco em blocos marcados, vermelho, até 4,4 m; meandro azul
  e ouro; o **friso** de 1,0 m em relevo (6,3 a 7,3 m) — uma procissão de cavaleiros, carros e portadores, sobre fundo azul, com toques
  de ouro —; dentículos e cornija.
- **Atrás do trono:** uma edícula rasa (duas meias-colunas, o frontão com um sol de dezesseis raios em ouro) e, dentro dela, um painel
  pintado: dois grifos diante de uma palmeira.
- **Teto:** caixotões fundos, azuis, com a roseta de ouro e a borda de ovos.
- **Chão:** na nave, o tapete de seixos — a borda de ondas, a borda de flores e gavinhas, no meio a caça ao leão (composição própria) —;
  nas laterais, lajes de mármore polido.
- **Trono:** espaldar alto de madeira escura com marfim e ouro, braços que terminam em esfinges, pés torneados com palmetas, a
  Vitória alada (vestida) no topo de cada montante; escabelo com leões. **Estátuas:** dois leões sentados de mármore, a juba dourada de leve.
- **Fogo:** trípodes de bronze com patas de leão e cabeças de grifo.
- **De fora:** o pórtico de seis colunas, o friso de tríglifos azuis e métopas em relevo, o frontão com cavalos, os acrotérios
  dourados, as portas de bronze com cabeças de leão.

### Egípcio — «a noite de estrelas sobre o papiro»
**Paleta:** azul `#1f3a7a` e turquesa `#2f7f8f`, vermelho `#a4452c`, ocre `#d9a441`, verde `#3f7d4e`, gesso `#efe6d0`, preto, ouro.
- **Colunas** papiriformes de 1,1 m: sépalas na base, fuste com faixas e registros em relevo rebaixado e pintado (o papiro, o lótus,
  o rei diante dos deuses, vestido), o capitel aberto em flor.
- **Paredes:** rodapé de «fachada de palácio» (nichos pintados) de 1,2 m; o **mural do pântano** (papiros, patos levantando voo, garças,
  peixes na água) de 1,3 a 5,6 m; a faixa de signos inventados; o friso de *kheker*; toro e cornija em gola.
- **Teto:** azul-noite com estrelas de ouro em fileiras; na nave, abutres de asas abertas.
- **Chão:** da porta ao trono, a passadeira pintada com os **nove arcos** e lótus; dos lados, **o tanque pintado** — água em ondas,
  peixes, flores de lótus, patos.
- **Estrado e dossel:** alabastro; o dossel sobre duas colunas finas douradas, a gola, a fileira de cobras erguidas com o disco.
- **Trono:** madeira folhada a ouro, patas e cabeças de leão, braços de cobras aladas, o espaldar com o sol de raios sobre um casal
  real, em azul, turquesa e vermelho. **Estátuas:** dois chacais deitados, pretos e ouro, sobre arcas; ou dois falcões coroados.
- **Fogo:** o lótus de bronze em pedestal. **Luz:** as grades de pedra nas janelas altas, os fachos oblíquos.
- **De fora:** o pilono com os mastros, o rei em relevo rebaixado, a gola com o sol alado sobre o portão, dois colossos sentados, a
  esfinge de cada lado.

### Romano — «a aula do mármore»
**Paleta:** pórfiro `#5d1f26`, serpentina `#2f5a45`, amarelo antigo `#d8a64a`, pavonazzetto (branco com veios roxos), mármore branco,
bronze dourado.
- **Colunas** coríntias: fuste canelado de pavonazzetto e de amarelo antigo, capitel de acanto (as folhas soltas do sino), base ática
  sobre plinto.
- **Paredes:** o revestimento de mármores: rodapé de pórfiro com molduras de serpentina (1,4 m), os grandes painéis com pilastras de
  candelabros em relevo, nichos com edículas (dentro, uma águia, um troféu, a Vitória vestida); o friso de guirlandas, bucrânios e
  águias; a cornija de modilhões.
- **Atrás do trono:** a **abside**: um arco sobre duas colunas de amarelo antigo, e dentro a concha dourada em relevo fundo.
- **Teto:** caixotões oitavados com a roseta de ouro. **Chão:** *opus sectile* de discos e quadrados em pórfiro, serpentina e amarelo,
  polido, que reflete as janelas.
- **Trono:** mármore branco e bronze dourado, braços em grifos alados, a águia com a coroa de louro no topo, o assento de pano
  púrpura. **Estátuas:** dois leões de basalto verde-escuro, uma pata sobre a esfera.
- **Fogo:** candelabros de bronze de pé de garra. **De fora:** o pódio, seis colunas coríntias, o frontão com a águia e a coroa, as
  portas de bronze, a quadriga no topo.

### Asteca — «o jaguar e as plumas»
**Paleta:** vermelho `#a12d22`, turquesa `#2a9d9a`, ocre `#e0a32e`, reboco polido `#f1ead9`, preto, verde de pluma `#1f7a55`, cedro.
- **Colunas:** as quatro da frente, **pilares-serpente** (a cabeça de boca aberta na base, o corpo emplumado no fuste, o rabo no alto);
  as do fundo, pilares quadrados com guerreiros águia e onça em relevo pintado.
- **Paredes:** o talude branco com a faixa vermelha; a banqueta com a marcha dos guerreiros em relevo (1,0 m); o mural de códice
  (serpentes emplumadas, onças que sopram búzios, a montanha de água); a faixa de discos e a greca escalonada.
- **Atrás do trono:** o **leque de plumas** de 4 m, verde e azul, com discos de ouro, em relevo fundo.
- **Teto:** vigas de cedro lavradas, tábuas pintadas. **Chão:** reboco vermelho polido; diante do trono, **o disco do sol** de 3,2 m em
  relevo pintado (desenho próprio).
- **Trono:** o assento de junco trançado de espaldar alto, coberto de pele de onça, sobre o estrado com cabeças de serpente; o
  biombo dourado de um lado. **Estátuas:** duas onças de pedra pintada, sentadas.
- **Fogo:** braseiros de barro com um rosto de deus. **De fora:** a plataforma, a escadaria entre as alfardas com cabeças de serpente,
  o friso de discos, as ameias, as bandeiras de pluma.

### Nórdico — «a floresta entalhada»
**Paleta:** carvalho alcatroado `#3a2417`, pinho mel `#8a5a30`, vermelho `#9b3324`, amarelo `#cf9a36`, preto, bronze, lã azul `#2f4a66`.
- **Postes** (0,55 m) entalhados de alto a baixo com bichos que se entrelaçam (desenho próprio, à maneira de Oseberg e de Urnes), a cor
  nos fundos, uma cabeça de dragão segurando cada viga.
- **O telhado à vista:** tesouras lavradas, o cavername de barco virado, a lanterna de fumaça de onde desce um facho sobre o fogo.
- **Paredes:** pranchas em pé, a faixa entalhada, a **tapeçaria comprida** que corre a sala (navios, cavalos, guerreiros, a árvore; lã),
  a fileira de escudos pintados.
- **Atrás do trono:** a **proa de dragão** de um navio, de 3 m, entre dois postes de assento alto com cabeças de bicho.
- **Chão:** tábuas largas, junco, peles. **O lar comprido** de pedra com a brasa.
- **Trono:** o assento largo de honra, o espaldar entalhado com o grande bicho, peles. **Estátuas:** dois lobos (ou corvos sobre
  postes) de madeira entalhada.
- **Fogo:** a roda de ferro com lamparinas de pedra, pendurada; as cestas de ferro. **De fora:** o grande salão com dragões nas
  empenas, o portal entalhado, as portas com ferragens, os escudos, as pedras rúnicas.

### Clássico (as primeiras cidades) — «o salão do grifo»
**Paleta:** vermelho `#a63a2a`, azul `#2e6c8e`, ocre `#d9a441`, creme `#efe3c8`, preto, gesso-alabastro `#e6dccb`, bronze, ouro.
- **Colunas** que afinam para baixo, vermelhas, de capitel de almofada preto com o toro de ouro; as do fundo com o pé revestido de
  **mosaico de cones** (zigue-zagues e losangos).
- **Paredes:** ortostatos de gesso com veios; o **afresco dos grifos** entre lírios e bandas onduladas, dos dois lados do trono; a procissão
  de portadores; o friso de meias-rosetas e a espiral corrida; a cornija de discos de viga.
- **Teto:** vigas e tábuas pintadas, a lanterna sobre o lar. **Chão:** quadrados pintados, cada um com o seu padrão; diante do trono, **o
  polvo** e os golfinhos.
- **O lar redondo** de borda pintada de espirais e chamas, no meio.
- **Trono:** gesso-alabastro, o espaldar em forma de folha ondulada, o assento talhado; dois grifos deitados em relevo aos lados.
  **Estátuas:** dois touros de pedra, os chifres dourados.
- **Fogo:** a lamparina de pedra de pé alto; os braseiros de bronze. **De fora:** a parede de recortes, as colunas vermelhas, o relevo
  de dois grifos sobre o portal, os chifres de pedra no alto, os touros alados na porta.

## 9b. O templo egípcio por dentro: «do branco ao escuro» (28/12/2026)

As fotografias dos seis templos, tiradas a 28/12 (de dia e de noite, por fora e por dentro), mostraram cinco vestidos e um nu: o egípcio é majestoso
da rua e pobre por dentro — os cômodos dele chamam-se `patio`, `hipostila`, `santuario` e `camara`, e nenhuma receita tinha esses nomes; de noite a
sala das colunas é uma tela preta. A ideia, que as frentes seguem:

- **O templo é uma máquina de tirar a luz**, passo a passo, até a única coisa que brilha ser o deus. O pátio (já feito) é branco e aberto.
- **A sala das colunas** é o pântano da primeira manhã: colunas de papiro, abertas junto do eixo, em botão na sombra; o chão é a água; o teto é a noite,
  com os abutres de asas abertas a voar para o deus e as barcas das estrelas dos lados. Pelas grades de pedra do alto entram umas lâminas de sol,
  que andam com a hora: mais nada é claro.
- **O santuário** é pequeno, alto, escuro — e de ouro: a barca do deus com o véu de linho, o sacrário de pedra escura aberto sobre a figura, duas lamparinas.
  Da porta grande, no eixo, por entre as colunas, vê-se esse brilho pequeno no fundo do escuro: é a fotografia.
- **O escuro é uma cor, nunca uma tela preta** (a luminância média das fotos, de 0 a 255: a sala 45 a 70 às 10 h, com as lâminas acima de 180; o santuário 40 a 70, com o ouro
  acima de 150; de noite 30 a 50 e 45 a 75). A noite só tem luz com causa: duas lamparinas da planta, de um lado e do outro do portal do santuário.
- **Não é o palácio outra vez**: o palácio é um pântano de dia, pintado para gente; o templo é de pedra, mais velho e mais pesado, para quem não é gente.
- O pacote vai num terceiro grupo do povo, `templo` (≤ 6 MB, D-1206), que só estas salas pedem.

As filas de bancos das naves (nenhum dos seis povos se sentava em bancos diante de um deus) ficam para a onda G, a fé e o saber.

## 10. Quem faz o quê, os números e as regras de trabalho

| Frente | Arquivos (só dela) | Regras | D- | L- | T- |
|---|---|---|---|---|---|
| **V1** o material nobre | `js/nobre3d.js`, `qa/visual/nobre.js`; no `ceu3d.js`/`luz3d.js` só o gancho que o reflexo pedir | 680–689 | 1190–1199 | 2500–2509 | 2390–2399 |
| **V2** a sala | `js/sala3d.js`, `js/sala-grego.js` (a primeira receita, a prova de uso), `qa/visual/sala.js`; no `build3d.js`, os ganchos de `makeOpen`/`makeItems`/`stepOpen`; no `dentro3d.js`, o da sala nobre | 690–699 | 1200–1209 | 2510–2519 | 2400–2409 |
| **V3** a forma (a escultura) e os modelos do povo-molde | `arte/nobre/forma.py`, `tinta.py`, `ver.py`, `arte/nobre/povos/grego.py`, `js/nobre-grego.js` | 700–704 | 1210–1214 | 2520–2524 | 2410–2414 |
| **V6** o desenho (os relevos, os mosaicos, os murais) do povo-molde | `arte/nobre/relevo.py`, `motivos.py`, `mosaico.py`, `afresco.py`, `arte/nobre/povos/grego_plano.py`, `js/nobre-grego-2.js` | 705–709 | 1215–1219 | 2525–2529 | 2415–2419 |
| **V4** a planta do poder | `js/int-palacio.js`, `js/int-moveis.js`, `js/forma-poder.js`, `js/interiors.js`, o catálogo, `js/avatar.js`/`js/space.js` (o estrado), o `FURN` das peças novas no `build3d.js`, `qa/salao-trono.js` | 710–719 | 1220–1229 | 2530–2539 | 2420–2429 |
| **V5** o palco, o estúdio, a fachada | `qa/visual/palco.js`, `qa/visual/estudio.js`, `js/fachada3d.js`; no `build3d.js`, o gancho da fachada | 720–729 | 1230–1239 | 2540–2549 | 2430–2439 |
| **Os seis ateliês** (grego, egípcio, romano, asteca, nórdico, clássico) | `arte/nobre/povos/<povo>.py`, `js/nobre-<povo>*.js`, `js/sala-<povo>.js` | 740–759 | 1250–1279, cinco a cada um | 2550–2597, oito a cada um | 2450–2497, oito a cada um |
| **O supervisor** | a junção, este arquivo, o `CLAUDE.md` | 730–739 | 1240–1249 | 2492–2499 | 2440–2449 |
| **O templo egípcio por dentro** (28/12, o §9b) | `js/sala-egipcio-nave.js`, `js/nobre-egipcio-templo*.js`, `arte/nobre/povos/egipcio_{colunas,santuario,templo_plano}.py`; as duas lamparinas na planta (`js/int-civicos.js`, só o templo com «hipostila») | 583, 584 | 1229, com letras | 2509–2519 | 2541–2549 |

- **Um ramo por frente** (`vitrine-v1` … `vitrine-v6`, `vitrine-<povo>`), no seu próprio worktree; commits pequenos; ninguém empurra para o
  GitHub (o supervisor junta e empurra). Precisa do que outra frente já fez? `git merge vitrine-v2` no seu ramo.
- **O pacote pesa no repositório:** commit do `js/nobre-<povo>*.js` só num marco (até quatro vezes), nunca a cada ajuste.
- **As figuras intermediárias** ficam fora do repositório (na pasta de rascunho); o que as faz fica no `arte/nobre/`.
- **Antes de cada commit:** `node qa/guard.js`; antes de entregar, a vida curta (`node qa/soak.js 103 continente 128 4 normal 5 1 1`) e as provas
  rápidas do que mexeu. Nada de regressão longa (D-666).
- **A máquina:** 4 núcleos e 15 GB para todos. O navegador só pela fila (`bash qa/navegador.sh …`); uma coisa pesada por frente de
  cada vez; o Cycles com poucas amostras.
- **O registro:** cada defeito achado no jogo, cada limite e cada decisão numa linha do `qa/AUDIT.md` (§24, «A vitrine»), com os números da
  frente; regra nova no `qa/guard.js` com o seu número; prova nova com a sua linha no `qa/README.md`.

## 11. O que as revisões ensinaram (leia antes de esculpir, desenhar ou armar)

Dois críticos de olhos frescos olharam o grego pronto: o salão do trono ficou com 8,5, e as outras salas não. O que separou uma nota da
outra, medido nas fotos — vale para todo povo:

1. **O dia entra.** Às 10 h, o teto grego media 0,15 de luminância contra 0,48 da coluna: caixotão azul-marinho com viga ocre vira cáqui e
   preto. O teto pede vigas claras e fundos um tom e meio mais claros do que parecem certos na folha: **0,28 ou mais às 10 h**. Uma nave sem
   janela é uma cripta ao meio-dia: dê-lhe a porta, uma abertura ou uma superfície que brilhe.
2. **Cada sala tem o seu tema, e o tema não se repete.** O emblema do povo mora no salão do trono. O conselho, a audiência, o banquete, os
   aposentos e a nave têm, cada um, a sua imagem grande. A nave é a casa do deus — a estátua do culto, o altar, a parede de pedra —, nunca o
   salão do rei com bancos. Um segundo desenho para o painel de cima das portas.
3. **Nenhum campo de cor maior que 1,2 m de lado sem filete, painel ou figura.** No conselho, a parede do fundo tinha 20 m² de ocre liso.
4. **As peças da planta também se vestem** (`K.item`, `K.toma`): o leito e a mesa do banquete, a cama e o armário do rei, os bancos da nave, a
   arca. Um móvel comum no meio de uma sala nobre derruba a sala inteira.
5. **Uma faixa guarda a sua proporção.** No degrau, a faixa cobre só o espelho que se vê (do topo do degrau de baixo ao topo deste, com um bocel
   na beirada); num parapeito, um ladrilho ou um painel em relevo, com a faixa numa tira de 20 a 25 cm. Um meandro de 1 m de altura é brinquedo.
6. **O trono manda.** O que está atrás dele o emoldura do chão para cima e não pesa mais que ele: nada pendurado sobre a cabeça de quem governa,
   nada com o dobro da largura dele. Os braços do trono são peças — 8 a 9 cm, curva, encaixe no espaldar —, não tábuas.
7. **As caras.** O leão com lábio e queixo de homem é a falha que mais se vê: focinho largo e curto, arcada marcada, lábio partido, dedos
   separados, costela e tendão. A juba é uma massa só com as mechas gravadas (nunca folhas soltas), com ouro só nas pontas. O rosto pequeno pede o
   dobro da área na folha.
8. **O fundo de um relevo posto na parede fica à frente dela** (4,5 cm no plano da peça): atrás, a parede fura a figura.
9. **Nenhuma fresta.** Pedaços de parede e de chão que se encontram dividem os mesmos vértices, ou se sobrepõem 5 mm a 2 mm de altura; um
   ponto acima de 0,8 de luminância dentro de uma parede escura é luz vazando.
10. **O bronze tem causa em toda parte** (`S.tem`, `S.precioso`): a bacia da entrada, a perna da mesa, a grade. Sem o metal, barro ou pedra — e
    com ele, o material de metal, nunca mármore tingido.
11. **O que encosta no que é da planta:** a pilastra fica entre os bancos, não através deles, e a base dela chega ao chão.
12. **Todo tamanho é um tamanho:** o templo de 4 × 4 casas tem a nave de 5,8 m, e ela também se veste — uma receita que desiste deixa a porta
    nobre numa sala nua. As canaluras de uma coluna trazem a sombra do sulco no próprio mapa, para se lerem sem sol.
13. **As fatias** (`Sa.FATIA`) ficam em 4 ms: meça-as no conselho e na audiência do grande palácio, e pare no meio de um laço comprido.
14. **As noites de todas as salas**, não só a do trono: 21,5 h na audiência, no banquete, nos aposentos e na nave.
