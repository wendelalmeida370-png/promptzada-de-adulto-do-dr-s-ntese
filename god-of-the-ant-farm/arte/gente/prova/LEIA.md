# O palco do protótipo «O pai e a filha» (portões 2 e 3)

Duas pessoas **dentro do motor do jogo**: o sol, o céu, o volume de luz de dentro, as chamas, o ar e a curva de tom são os do jogo. O que
se vê aqui é o que se verá lá; nada precisa ser traduzido depois.

```
node qa/visual/estudio.js abre ESTUDIO --mundo PALCO.json --q alta        (um estúdio aberto serve a todas as mãos)
python arte/gente/prova/empacota.py PAC.js pai=UM.npz filha=DOIS.npz      (a escultura em barro, para ver a forma na luz do jogo)
node arte/gente/prova/foto.js ESTUDIO SAIDA "fundo=cinza hora=3 cams=pai@30,0.95;filha@-30,0.95;par@0,2.4 tag=a1" [ARQUIVO.js …]
```

O cabeçalho do `foto.js` diz tudo o que se pede. No fundo cinza a foto custa 2 a 8 segundos; na rua e no salão, a primeira custa meio
minuto (o palácio se veste) e as outras 5 a 10. **O estúdio é um só para muitas mãos**: peça poucas câmeras por vez, pequenas (560 × 720)
enquanto procura, grandes (`w=1000 h=1280 ss=2`) só para julgar.

| Fundo | O que se julga nele |
|---|---|
| `cinza`, `hora=3` ou `9.5` ou `15.5` | a matéria, sozinha: a pele, o olho, o fio, o pano, com o sol de lado, alto, dourado |
| `rua`, `hora=14` | o meio da tarde ao ar livre, com o palácio atrás |
| `rua`, `hora=1.2` | a manhã rosa, sol rasante |
| `salao`, `hora=21.5` | a noite ao fogo: a luz que decide (o braseiro de um lado, o azul da noite do outro) |
| `salao`, `hora=7` | o dia dentro de casa |

## Quem faz o quê

| Mão | Arquivos | O que entrega |
|---|---|---|
| **A malha** | `arte/gente/malha.py` (+ `.c`), `prova/pele-malha.js` | a mesma malha para os dois, assentada no campo de cada um; o uv; o relevo, a cavidade, a curvatura e a espessura assados; os níveis; o piscar, o sorriso, o olhar para baixo |
| **A pele e o olho** | `arte/gente/pele.py`, `prova/pele.js`, `arte/gente/olho.py`, `prova/olho.js` | o material da pele; as figuras do sangue, do óleo, do poro, das manchas; o globo, a córnea, a íris, o canto rosado, a fita molhada |
| **Os fios** | `arte/gente/fios.py`, `prova/fios.js` | o cabelo dela (longo, repartido, preso), o dele (curto, ralo, grisalho), a barba de três dias, as sobrancelhas, os cílios |
| **O pano** | `arte/gente/pano.py` (+ `.c`), `prova/pano.js` | a túnica de lã de cada um, inteira, da gola à bainha, com o cordão: as dobras, a costura, a trama, a penugem contra a luz |
| **Os braços** | `arte/gente/bracos.py`, `arte/gente/mao.py`, `prova/bracos.js` | os quatro braços com as mãos no gesto, o que cada mão toca, a caneca do torno; a pele deles é a do rosto (`pele.py`, `pele.js`) |
| **As miudezas** | `arte/gente/miudezas.py`, `prova/miudezas.js` | o que cada um usa e leva além da lã: dele, as botas de vaca com as correias, as faixas das canelas e o anel; dela, os sapatos de cabra, a agulha de osso, os brincos e o fio de contas; e a sombra das solas no chão |
| **A luz** | `prova/luz.js` | como a gente responde à luz do lugar: a chave, a sombra só, a cor dela, o olho que se habitua, os pés no chão |
| **Quem junta** | `prova/vida.js`, `prova/prova.json`, `prova/palco.js` | as partes todas num corpo só, na ordem do `prova.json`; onde os dois pisam; a vida mínima: respirar, piscar, olhar um para o outro, o quase sorriso |

Os pacotes (as malhas e as imagens) são feitos por comando e **não vão para o git**: cada mão os escreve em `prova/pac/` da sua árvore.

## O quadro e os nomes

Metros; +y para cima; o rosto para +z; o meio dos olhos em (0; 1,700; z do campo). O campo é o do `cabeca.py` (milímetros, a origem entre
os olhos: x/1000, y/1000 + 1,700, z/1000). As pessoas chamam-se `pai` e `filha`. Uma peça de pacote é `<parte>:<pessoa>` (`pele:pai`,
`fios:filha`, `pano:pai`, `olho:filha`).

```js
GP.pacote('pele:pai', { … })                  // no arquivo do pacote
GP.parte('pele', { ordem: 10, faz(c) { … return [malhas] }, cada(c) { … } })
```

Ordem: pele 10, braços 12, caneca 14, olho 20, pano 30, miudezas 35, fios 40, vida 90, ombros 90 (a vida só escreve `c.vida`; quem desenha lê no seu `cada`). A lista dos arquivos, na ordem em que se registram, é a do `prova.json` (`partes`): o `junta.sh` lê-a de lá, e uma parte nova nesta pasta entra sozinha, no fim.

**`c.vida`** — escrito pela `vida.js`; sem ela, tudo em repouso: `{ pisca: 0..1, olhar: [graus para a esquerda dela, graus para cima],
sorriso: 0..1, respira: -1..1, ombros: radianos, para a esquerda da pessoa }`.

## O pacote da pele (a malha → a pele, o olho, os fios, o pano)

`malha.py` escreve dois arquivos por pessoa:

- **`pac/pele-<pessoa>.js`** — `GP.pacote('pele:<pessoa>', { nv, caixa: [x0, y0, z0, x1, y1, z1], v: u16×3, uv: u16×2, n: i16×3 (÷ 32767), t: i16×4,
  zona: u8, niveis: [{ i: u32 }, …], formas: { pisca: […], olha_baixo: …, sorriso: …, respira: … } })`, tudo em base64 (`GP.abre`); uma forma é
  `{ k: u32 (os pontos), d: i16×3, e: escala em metros }`, e a do piscar são três no caminho, em arco sobre o globo.
- **`pac/assado-<pessoa>.npz`** (para as outras mãos, em Python) — no uv, 1024 × 1024: `lugar` (x, y, z do campo), `normal` (do campo),
  `relevo` (a normal na tangente da malha), `ceu` (quanto do céu cada ponto vê), `cavo` (a cavidade fina), `curva` (a curvatura média, em
  1/mm), `esp` (a espessura da carne para dentro, em mm), `zona` (0 pele, 1 lábio, 2 borda da pálpebra, 3 canto rosado, 4 narina, 5 couro
  cabeludo, 6 orelha, 7 pescoço), e `v`, `n`, `f`, `uv` da malha de perto.
- **`pac/linhas-<pessoa>.json`** — as linhas que os outros seguem, em metros, cada ponto com a sua normal: `cilio_cima_e/_d`,
  `cilio_baixo_e/_d` (a borda de fora de cada pálpebra), `sobrancelha_e/_d` (o eixo e a largura), `cabelo` (a linha onde o cabelo nasce,
  fechada), `barba` (a região), `labio`, `gola`; e `olho_e/_d: { c: [x, y, z], r, eixo, iris_r, cornea_r }`.

Enquanto a malha não chega, cada mão trabalha com o campo do `cabeca.py` direto (o `lugar` e a `normal` saem dele) e troca depois: por
isso as linhas e as zonas têm nome desde já.

## A luz

O material é sempre um `THREE.MeshStandardMaterial` (ou `MeshPhysicalMaterial`) **remendado** por `onBeforeCompile` — a luz do jogo já
entra nos pedaços do three.js (o `js/ceu3d.js`): quem escreve um sombreador do zero fica sem ela. O molde é o `prova/barro.js`:

```js
m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, os_meus); GP.remenda(sh, [
  ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra],
  ...GP.recebe,                                  // a sombra e a cor dela, na luz que manda
  ['p', '…', '…'],                               // a minha resposta à luz, no RE_Direct_Physical (js/nobre3d.js, N.remendos, é o exemplo)
]); }; m.customProgramCacheKey = () => 'gp:pele'; // um nome por programa: sem ele, dois materiais dividem o mesmo
```

Dentro do laço das luzes: `gxWP`, `gxNW` (o ponto e a normal, no mundo), `directLight.direction` (na vista), `gxIn` (0 fora, 1 dentro de casa). `gpSombra(ponto, normal)` diz quanto da chave chega ali, e
`gpEspessura(ponto, normal)` quanta carne a luz atravessou (a orelha contra o sol). Uma peça que faz sombra com recorte diz com que material: `malha.userData.sombra`; a que não faz: `malha.userData.semSombra = true`.
**Quem está perto faz a sombra com um corpo leve** (`malha.userData.dobro`): os mesmos pontos com a lista de triângulos de um nível de longe (`GP.dobroDe`, na `pele-malha.js`), porque a folha da sombra desenha cada peça dezasseis vezes.
Peça nova traz o seu dobro, ou pesa dezasseis vezes o que vale. O vidro que deixa passar a luz não a faz: a gota do brinco deitava no pescoço uma nódoa inteira.
**A cor da sombra mede-se uma vez por lugar, e sempre do mesmo sítio** (o primeiro olhar, no `palco.js`: perto e largo, antes da primeira fotografia): medida da câmera de quem pede, a doze metros e com a lente apertada, a rua já não tinha casas e a lã ficava salmão. No jogo, quem chamar o `GP.acende` guarda a mesma regra.

**No máximo 14 imagens num material** (o jogo já gasta oito a dez): as nossas vão empilhadas ou em canais. O laço das luzes do three.js é
desenrolado por texto: um remendo dentro dele é repetido por luz.

### A luz da gente (`luz.js`)

**O lugar fica como o jogo o faz; o que muda é como a gente lhe responde.** Isso está num arquivo só, e a pele, o olho, os fios, a lã, o couro e os braços pegam-no inteiro: `Object.assign(sh.uniforms, GP.U)`, `GP.GLSL.sombra` logo depois de `<lights_pars_begin>`, `...GP.recebe` (quem lê a sombra do seu jeito, como a pele, os braços e o cabelo: `...GP.acesaCom('o que faz a directLight')`). Cada matéria escreve só o que é dela. As regras, para qualquer pessoa em qualquer lugar: **a chave vem de cima dos olhos** (a chama que mais pesa no rosto, do seu lado e com a sua força, nunca a menos de 26° acima deles; um lampadário pesa por inteiro, uma brasa no chão um terço; a segunda chama é só a beira de quem a tem por trás); **uma sombra só** (a média de dezasseis luzes pequenas — quatro, de longe —, cada uma com o seu retrato nítido dos dois, todos numa folha: nítida ao pé do que tapa, larga longe, sem pontos nem dentes; tira a chave e mais nada); **a sombra é uma cor** (o que se vê em volta, desenhado muito pequeno do ponto dos olhos, sem a cor da chama: a parede vermelha devolve vermelho, a relva palha, e a noite da janela fica com o azul dela); **o olho habitua-se ao fogo** (a pele perde um terço da cor da chama, a lã menos; o mármore fica); **ninguém boia** (o chão lê a mesma folha: a mancha dos pés e, ao pé de uma chama, a sombra que eles lhe fazem). Os números estão todos em `GP.LUZ`, cada um com o seu porquê, e **nenhum se muda por causa de uma fotografia**: muda-se a regra, e prova-se onde ninguém afinou (`serie.sh … provas`, seis lugares).

**Os dois lugares** são o `SALAO` e a `RUA` do `serie.sh`. Quem olha fica do outro lado do nariz, nunca do lado da chave — é ali que a sombra desenha o osso — e, de dois metros para longe, com os olhos à altura dos deles. Uma peça que não deve fazer sombra diz `userData.semSombra`; a que tem furos (o cabelo, a trama) traz o material da sombra dela em `userData.sombra`.

## A junção (uma pessoa só, de oito matérias)

Os pacotes nascem numa **mesa** (uma pasta), cada um por um comando, e nesta ordem — quem vem depois lê quem veio antes:

```
python arte/gente/malha.py MESA pai filha
    as cabeças e os bustos: pele-<p>.js, assado-<p>.npz, linhas-<p>.json; e a gaiola.npz, que guarda o uv: fica na mesa (12 min)
python arte/gente/bracos.py MESA pai filha guarda=POSTOS caneca=CANECA.npz
    os quatro braços e a caneca: bracos-<p>.js, caneca.js, assado-braco-<p>.npz (POSTOS guarda os gestos resolvidos: sem ela, mais 23 min) (5 a 8 min)
python arte/gente/pele.py MESA MESA
    a cor, o relevo e a matéria da pele, do rosto, dos braços e das mãos, e o poro (só os braços: `… bracos`) (1 min)
python arte/gente/formas.py MESA
    o piscar, o olhar, o sorriso, a respiração: escreve DENTRO de pele-<p>.js, que por isso nunca é um atalho para outra mesa (6 min)
python arte/gente/olho.py MESA pai   e   olho.py MESA filha
    o olho, e a pálpebra que o cobre (22 s cada)
python arte/gente/fios.py MESA MESA pai filha album
    o cabelo, a barba, as sobrancelhas, os cílios, e o álbum dos fios (de 1 a 2 min)
python arte/gente/pano.py MESA --pele MESA --bracos MAOS pai filha
    as túnicas: caem (10 e 6 min) e acabam-se; com so=veste, só o acabamento, sobre o caimento-<p>.npz (2 min o acabamento)
python arte/gente/miudezas.py lugares MESA
    onde pousam o anel, os brincos, a agulha e as contas; se der o mesmo de antes, os pacotes valem como estão (20 s)
python arte/gente/miudezas.py faz MESA pai lado=2048 ns=.7 saia=…   e   … faz MESA filha lado=1536 …
    os calçados e o miúdo (3 e 1 min)
python arte/gente/malha.py MESA sob MESA/pano-pai.js MESA/pano-filha.js
    por último, e uma vez: tira da pele de longe o que a lã do mesmo nível tapa (1 min)
python arte/gente/prova/publica.py MESA[:MESA…]
    veste a cena do jogo, na pasta gente/ (1 min; a última pasta manda); com «partes» no lugar da mesa, só a luz, a vida e a cena, quando nenhum pacote mudou (1 s)
bash arte/gente/prova/junta.sh ESTUDIO MESA SAIDA "PEDIDO"
    uma fotografia com tudo, as partes na ordem que elas pedem
bash arte/gente/prova/serie.sh ESTUDIO MESA SAIDA [PARTE …]
    a série inteira do portão, com o filme e a conta do custo
```

`MAOS` é a pasta onde o `mao.py` deixou `um-bracos.npz`, `dois-bracos.npz` e `caneca-posta.npz` (o gesto das mãos). O `sob` vale para a roupa com que foi corrido: roupa nova, pele de longe nova (a `malha.py` outra vez, ou uma cópia de antes dele).
**O que muda, muda até onde chega**: um rosto refeito pede a pele, as formas, o olho, os fios e o `so=veste`; um pescoço, um ombro ou um braço, também o caimento; só um lóbulo, um dedo ou o coque pedem o forno das miudezas.

O `junta.sh` fotografa por cima da escultura nova **e** da velha: uma mesa por barro, nunca uma mesa escrita em cima da outra. No pedido, `vida=` dá a
pose à mão (`olha:camera;vira:0.5;pisca:0.5;sorriso:0.4;pai.olha:outro`), ou só a de uma câmera (`cams=pai@15,0.35|pisca:1+sorriso:0.2`);
sem ela, vive a cena de vinte segundos do `vida.js` (`t=`, ou o sexto número da câmera). `hoje=1` põe duas pessoas de hoje do jogo ao lado; `mede=1` conta o custo.
Vários pedidos de uma vez, separados por ` // `, esperam pelo navegador da máquina uma vez só (é o que o `serie.sh` faz com cada parte, e com todas as que se pedem, com `JUNTO=1` à frente do comando; `MENOR=0.7` encolhe todas, para passar os olhos pela série; `cinco` são os cinco quadros grandes do portão); o registro de cada um fica em `SAIDA/<tag>.txt`.

**Onde os dois ficam** diz o `serie.sh` (`SALAO` e `RUA`), e porquê; como ficam um para o outro, o `palco.js` (`LUGAR`): lado a lado, cada um nove graus para dentro, ela com a mão direita pousada no braço esquerdo que ele dá. Sem `lugar=`, ficam a um metro
do meio da sala, virados para a porta (na rua, a nove metros da fachada), e ninguém escolheu ali a luz. As figuras são inteiras, do cabelo ao sapato: nenhum quadro precisa de cortar nada para esconder um fim. **Os pés pisam o chão que se vê** (`GP.chaoQueSeVe`, no `palco.js`): numa sala nobre o mosaico
está 21 mm acima do andar que o jogo conhece, e o par é posto por cima dele; o registro da fotografia diz quanto.
**Não se mexe um braço sem o outro**: as duas mãos que se tocam foram postas uma na outra. O pano, as contas e o alto do braço respiram com a pele (`GP.GLSL.sopro`, a mesma conta da forma `respira`), e a respiração morre um dedo acima do cotovelo; `c.vida.ombros` fica em zero enquanto o busto não virar também.

As emendas têm dono aqui, e cada uma já foi um defeito que se via:

- **Não chove na fotografia**: um aguaceiro que passava pela cidade desenhava os seus fios à volta da lente, dentro da sala, e um deles ficava na testa dela como um arranhão (`palco.js`).
- **Um toque de fogo por olho**, à mesma altura e do mesmo lado nos dois; o mundo refletido se cala dentro de casa.
- **O cílio não brilha** (é o escuro do olho), e na pálpebra fechada a borda das duas é a linha dos cílios, não um cordão claro. Os dela saem da borda para a frente, um pouco para baixo, e só o
  último terço sobe (`cilios`, no `fios.py`): de frente vê-se a raiz como uma linha escura e, acima dela, só pontas finíssimas — nunca um pente sobre a pálpebra. São tufos de dois a quatro,
  nenhum do comprimento do outro, mais longos para fora; em baixo, nela, poucos, de quatro milímetros. Os dele, curtos, ralos e cinzentos.
- **A prega da pálpebra dela** é uma linha funda, com a sombra só junto dela, da cor da pele mais escura e mais vermelha (`PREGA`, no `pele.py`): uma faixa larga e castanha lê-se como pintura de festa.
- **A linha da boca** é funda e vermelha no meio, afina a caminho do canto e some antes dele, onde fica só a covinha (`dobras`, no `pele.py`; `gpVa`, no `pele.js`). O mesmo traço
  escuro de ponta a ponta é uma máscara; e o vinco que passava o canto, com a beira clara, era uma cicatriz: a normal da malha (`morre`, no `malha.py`) e o relevo (`sem_cicatriz`, no `pele.py`) morrem ali. **A narina** é pintada, não assada: uma beira redonda e uma sombra macia lá dentro, sem vermelho.
- **O relevo da escultura traz as emendas dela**: o risco entre o nariz e o lábio (`sem_risco`) e o fio que desce do lóbulo da orelha ao canto da mandíbula (`sem_costura`) alisam-se
  quando a pele é pintada; a cova fica, o fio não.
- **O nariz dela são três formas**, a bola e as duas asas (`nariz_dela`, no `cabeca.py`): uma barra só, com um brilho de asa a asa, é de boneca. A parede dele que se vira do fogo tem por céu a face acesa ao lado, e não a noite:
  a sombra é castanha e vermelha, nunca roxa, firme do lado da chama e a morrer em cinco milímetros do lado da face (`vgNz` e `gpPd`, no `pele.js`). De dia, onde o nariz assenta no lábio, a pele
  corre ao longo do sol e a segunda sombra perdoava-lhe tudo: ficava um fio claro à volta. Quem diz se há sol ali é o lugar três milímetros abaixo.
- **O pescoço segura a cabeça**: o músculo de trás da orelha à covinha entre as clavículas, os dois ossos, as pregas deitadas e, nele, as duas cordas e o pomo são relevo pintado (`colo`, no `pele.py`).
  Dão a luz e a sombra, não o contorno: esse é da escultura. A parede ao lado da laringe dele (onze milímetros em oito) abre-se em rampa (`alisa`, no `malha.py`): uma sombra pode ter um lado duro, o do fogo, nunca os dois.
- **O sorriso** não dobra a pele debaixo dos olhos: a pálpebra e a maçã sobem juntas (`solta`, no `formas.py`), e a normal de uma forma do sorriso pede-se a meio dele, que é como ele quase sempre está
  (`caminho`, no `vida.js`): a do sorriso inteiro, tomada por quatro décimos, acendia pregas que não existem. Ao esticar, os lábios afinam e os cantos vão para trás e para cima (`estica`).
- **O risco do cabelo** é uma linha de um milímetro e meio, e só se abre nos últimos treze, até à testa; entre dois bancos de cabelo, à sombra deles, a pele dali é mais escura (`risca`, no `pele.py`): ao fogo era um fio claro.
- **A sombra que o pano faz** é lançada de sete milímetros para dentro (`pano.js`), menos a da bainha virada: essa olha para dentro, e empurrada saía por cima do ombro numa faixa preta.
- **O remendo dele** é outro fio na mesma trama, metade mais grosso e um décimo mais claro, com cada ponta onde calhou: um quadriculado grande e claro lê-se como defeito da imagem.
- **A linha da testa dela não se desenha**: é só onde os fios curtos nascem, cada um no seu lugar (`curtos`, em `manto_dela`, no `fios.py`).
- **Entre dois dedos** a sombra que um lança no outro tem o vermelho dos dois (`gpDaLuz`, no `pele.js`), e a pele dali, que não é de nenhum deles, tem o seu céu (`pele.py`): preta, era um buraco cortado à tesoura.

### O corpo e os braços

**A pele e os braços são o barro, medido.** Quem precisa da forma pergunta ao campo; a malha só a leva à placa, e mede-se contra ele (`malha.py MESA mede`: o contorno de oito lados e os graus da pele, por lugar do rosto): perto, 0,3 mm no contorno (95 em cem) e, com o relevo, um grau na testa, na maçã e no maxilar. O que achata um rosto nesta mesa é a luz ou a tinta, não o corte. Nas dobras (o pé do nariz, a orelha) a rede procura sozinha o seu lugar (`procura`): levar cada ponto à dobra mais próxima deixava dentes. Na bola do nariz os fios são a dobrar, só na malha de perto (`Gaiola._fina`): com fios de cinco milímetros o contorno era um polígono. O relevo sai amaciado de dois terços de um ponto: lido em seco, a borda do lábio era uma serra. A linha da boca morre na covinha do canto (`boca_fim`), e debaixo da sobrancelha dela não há fio nenhum cortado na pele: os fios são da mão do cabelo. **Os braços** (`bracos.py`, `prova/bracos.js`) são uma gaiola só para os quatro (o direito é o esquerdo num espelho), no formato da cabeça, com as zonas da unha, da lua, da palma, das costas, do nó e da veia; pedem-se por `GP.malhaDe(c, 'bracos')`, porque a `malhaDaPele` é só da cabeça (a `vida.js` põe-lhe o sorriso por cima). A pele deles é pintada com os pigmentos do rosto e tem o mesmo material (`GP.materialDaPele(c, 'braco')`); sem as figuras na mesa vêm em barro, ou com uma demão lisa do tom da pele; a figura `ceu` é a sombra de uma pele na outra. Duas peles que se tocam pousam uma na outra pelos triângulos, não pelos cantos (`toca`): pelos cantos, a mão dela flutuava meio milímetro. A teia do polegar vai do tear ao gesto pelo seu lugar na própria teia (`desdobra`, `dobra`), não pelos ossos: pelos ossos dava um nó. E um ponto que fique debaixo da sua própria pele sai para fora (`acomoda`): deixado lá, apagava os triângulos à volta, e via-se um caracol escuro na raiz do mindinho. **Os braços viram com os ombros** (`c.vida.ombros`, a parte «ombros»): vão com a manga até ao cotovelo e daí com a sua mão; as duas que se tocam não saem do lugar, e a caneca vai com a dele. O busto ainda não vira. **A caneca** é a do jogo, no torno: a mão dele foi feita para ela, e quem mexer no braço leva-a pelo pulso. **Debaixo da lã, ao longe, não há pele**: `malha.py MESA sob PANO…` tira dos dois níveis de longe o que de lado nenhum se vê, cada um contra a lã do seu nível (a manga de longe acaba um dedo mais acima, e a pele que a de perto escondia era um buraco no cotovelo); corre-se no fim de tudo, com a roupa definitiva, porque só tira.

### A roupa

- **A roupa é cortada, cosida e deixada cair.** Cada túnica são dois panos direitos, cosidos no ombro, debaixo do braço e ao lado (`PANO`, no `pano.py`), que caem pelo próprio peso (`pano.c`) num manequim de barro que nunca vai para o jogo, de pé sobre uma perna. Nenhuma prega é desenhada. `python arte/gente/pano.py MESA --pele MESA --bracos MAOS pai filha` faz tudo (seis a dez minutos cada um); com `so=veste`, só o acabamento (um minuto os dois), sobre o `caimento-<pessoa>.npz` que já lá está; `so=conta` diz em números o que está mal. Mudou o pescoço, o ombro ou um braço: apaga-se esse arquivo, e o pano cai outra vez.
- **A manga é posta ao longo do braço, e larga-se com um quarto do peso.** Largada de uma vez, voltava a abrir-se em asa.
- **A gola corta-se depois de vestida** (`corte`, `tesoura`). Cortada direita no molde, a beira caía escondida atrás da primeira dobra.
- **A beira é redonda, a malha não.** Na gola e na boca das mangas põe-se outra vez a linha verdadeira entre dois pontos da malha leve, de dedo em dedo (`arredonda`): dar mais peso à beira ao aliviar a malha não chegava. A bainha virada assenta debaixo da malha que se desenha (`leve`), e não da verdadeira: senão vinha ao de cima em riscos pretos.
- **Os pontos, a costura, a bainha e o lugar da faixa são conta, não imagem** (`prova/pano.js`): seguem o molde, e por isso torcem-se com o pano.
- **Um pano mais largo não dá mais pregas.** Ficou preso entre o braço e o tronco e embaraçou-se todo. Por tentar: franzi-lo no cordão.
- **O pano respira e vira com os ombros** (`c.vida.respira`; `c.vida.ombros`, em radianos, positivo para a esquerda da pessoa): inteiro no alto do peito, nada no cordão, e as duas sombras com ele. Os braços e a caneca já dão a mesma volta; o busto ainda não: até lá, não passar de 0,04.
- (Para quem junta: «O alto do ombro da túnica…» e «A bainha virada do decote…» falam da roupa da 1.ª volta e saem. Fica deles uma regra: a sombra do pano continua a ser lançada de sete milímetros para dentro, menos a da beira virada. Na ordem da junção, o `pano.py` ganha `--bracos MAOS`.)

### As miudezas

Cada coisa é esculpida inteira, vestida por uma malha leve e cozida no forno dos palácios; um material só, com três imagens (a cor; o relevo com o céu que cada ponto vê; a aspereza, o metal e a poeira).
- **Cada coisa pergunta o seu lugar ao barro**: `lugares` acha o dedo, os furos dos lóbulos, o coque e o pescoço, e guarda-os em `lugares.json`. Esse arquivo só se apaga quando um deles muda — e então coze-se outra vez.
- **O fio de contas tem comprimento de verdade.** Era um arco que boiava à volta do pescoço novo: agora uma tensão só corre por todo ele, descansa na pele (`pousa_fio`), e cada conta assenta pela sua grossura (`contas`).
- **O vidro não tem malha nem imagem**: de cada conta vai um disco virado para quem olha, e a luz atravessa-o, tinge-se e junta-se do lado de lá (`mzJunta`, no `miudezas.js`).
- **O anel é um sinete gasto** (`anel`): com degraus era de relojoeiro, e com uma pedra pequena numa face larga olhava como um olho. O aro alarga devagar, e a cornalina quase enche a face.
- **O gasto tem causa.** A correia é escura e lustrosa dos dedos que a atam; a ponta e o calcanhar, claros da estrada; a poeira mora no debrum; o prego brilha onde pisa; o ferro, onde os outros dedos o esfregam; o osso bebeu o óleo do cabelo.
- **As solas pousam no chão que se vê.** Numa sala nobre o mosaico está 21 mm acima do andar: posto no nível do andar, o par ficava com as solas enterradas (`GP.chaoQueSeVe`).
- **De longe é a mesma coisa com menos linhas**: a malha da rua e a da praça leem as mesmas imagens. Na praça só ficam os calçados.
- **Para cozer outra vez**: `miudezas.py faz PASTA pai lado=2048 ns=.7 saia=…` (cerca de 3 min) e `… filha lado=1536 …` (1 min). Uma bainha que muda milímetros não pede forno: o `miudezas.js` pergunta-a à lã.

## As leis

- Tudo por código nosso: nenhuma malha, foto, cor ou movimento baixado (D-549).
- **Só três matérias**: pele, pano, fio (o olho é da pele).
- Nada de laranja: a pele certa é a do sangue sob a melanina; ao fogo quem doura é o fogo.
- Os adultos vestidos, sempre.
- O que é bom de perto e custa pouco vence o que é perfeito e caro: o teto do degrau «perto» é 68 mil triângulos por pessoa, da raiz do cabelo à sola, e 8 a 10 mil no corpo leve que faz a sombra dela; 1,5 ms na Alta.
