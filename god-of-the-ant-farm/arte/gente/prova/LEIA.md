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
| **O pano** | `arte/gente/pano.py`, `prova/pano.js` | a túnica de lã de cada um: as dobras, a gola, a costura, a trama, a penugem contra a luz |
| **Quem junta** | `prova/vida.js`, `prova/prova.json` | as quatro partes num corpo só; a vida mínima: respirar, piscar, olhar um para o outro, o quase sorriso |

Os pacotes (as malhas e as imagens) são feitos por comando e **não vão para o git**: cada mão os escreve em `prova/pac/` da sua árvore.

## O quadro e os nomes

Metros; +y para cima; o rosto para +z; o meio dos olhos em (0; 1,700; z do campo). O campo é o do `cabeca.py` (milímetros, a origem entre
os olhos: x/1000, y/1000 + 1,700, z/1000). As pessoas chamam-se `pai` e `filha`. Uma peça de pacote é `<parte>:<pessoa>` (`pele:pai`,
`fios:filha`, `pano:pai`, `olho:filha`).

```js
GP.pacote('pele:pai', { … })                  // no arquivo do pacote
GP.parte('pele', { ordem: 10, faz(c) { … return [malhas] }, cada(c) { … } })
```

Ordem: pele 10, olho 20, pano 30, fios 40, vida 90 (a vida só escreve `c.vida`; quem desenha lê no seu `cada`).

**`c.vida`** — escrito pela `vida.js`; sem ela, tudo em repouso: `{ pisca: 0..1, olhar: [graus para a esquerda dela, graus para cima],
sorriso: 0..1, respira: -1..1 }`.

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
  ...GP.recebe,                                  // a segunda sombra, na luz que manda
  ['p', '…', '…'],                               // a minha resposta à luz, no RE_Direct_Physical (js/nobre3d.js, N.remendos, é o exemplo)
]); }; m.customProgramCacheKey = () => 'gp:pele'; // um nome por programa: sem ele, dois materiais dividem o mesmo
```

Dentro do laço das luzes: `gxWP`, `gxNW` (o ponto e a normal, no mundo), `directLight.direction` (na vista), `gxIn` (0 fora, 1 dentro de
casa). `gpSombra(ponto, normal)` e `gpEspessura(ponto, normal)` são da **segunda sombra**: uma figura só dos dois, vista da luz que manda —
é ela que faz a sombra do nariz, da pálpebra e do cabelo, e que diz quanta carne a luz atravessou (a orelha contra o sol). Uma peça que faz
sombra com recorte diz com que material: `malha.userData.sombra`; a que não faz: `malha.userData.semSombra = true`.

**No máximo 14 imagens num material** (o jogo já gasta oito a dez): as nossas vão empilhadas ou em canais. O laço das luzes do three.js é
desenrolado por texto: um remendo dentro dele é repetido por luz.

## A junção (uma pessoa só, de seis matérias)

Os pacotes nascem numa **mesa** (uma pasta), cada um por um comando, e nesta ordem — quem vem depois lê quem veio antes:

```
python arte/gente/malha.py MESA && python arte/gente/pele.py MESA MESA && python arte/gente/formas.py MESA && python arte/gente/olho.py MESA
python arte/gente/fios.py MESA MESA pai filha album ; python arte/gente/pano.py MESA --pele MESA pai ; python arte/gente/pano.py MESA --pele MESA filha
bash arte/gente/prova/junta.sh ESTUDIO MESA SAIDA "PEDIDO"      (uma fotografia com tudo, as partes na ordem que elas pedem)
bash arte/gente/prova/serie.sh ESTUDIO MESA SAIDA [PARTE …]     (a série inteira do portão, com o filme e a conta do custo)
```

O `junta.sh` fotografa por cima da escultura nova **e** da velha: uma mesa por barro, nunca uma mesa escrita em cima da outra. No pedido, `vida=` dá a
pose à mão (`olha:camera;vira:0.5;pisca:0.5;sorriso:0.4;pai.olha:outro`), ou só a de uma câmera (`cams=pai@15,0.35|pisca:1+sorriso:0.2`);
sem ela, vive a cena de vinte segundos do `vida.js` (`t=`, ou o sexto número da câmera). `hoje=1` põe duas pessoas de hoje do jogo ao lado; `mede=1` conta o custo.
Vários pedidos de uma vez, separados por ` // `, esperam pelo navegador da máquina uma vez só (é o que o `serie.sh` faz com cada parte, e com todas as que se pedem, com `JUNTO=1` à frente do comando); o registro de cada um fica em `SAIDA/<tag>.txt`.

**O par ao fogo fica diante do trono**: `lugar=-2.30,-0.90 gira=-33.4` (o chão da sala: a origem é o meio dela, a porta para `+z`, o trono para `-z`), com a lente perto e
aberta, baixa e a direito (`par@2,1.3,43.5,-0.114,-0.016`). Assim o trono cabe inteiro entre os dois perfis, cada perfil tem a parede vermelha atrás, e o braço do trono passa
por baixo do queixo dela; mais longe, ou mais alta, a lente encosta o nariz dele no cavalo-marinho do espaldar e o braço no nariz dela. O braseiro fica a vinte e cinco graus da
lente, fora do quadro: cada rosto tem o seu fogo e nenhuma chama passa pela frente. Sem `lugar=`, o palco procura
sozinho o chão mais livre em volta da brasa, e a chama pode entrar na fotografia. Nenhum quadro desce abaixo do cordão: os dois ainda acabam ali, sem braços nem pernas.
O quadro é em pé: um quadro largo apanha o leão dourado à esquerda do trono, e ele grita. O filme é este mesmo quadro, vivo. Quem se olha pede `encara=30`: cada corpo volta-se trinta graus para o outro, a cabeça dá o seu giro (até 39°) e ao olho ficam 22°. Sem isso (17°), a íris ia
a 34°, encostada no canto, e ninguém olha assim sem virar a cabeça.

As emendas têm dono aqui, e cada uma já foi um defeito que se via:

- **Não chove na fotografia**: um aguaceiro que passava pela cidade desenhava os seus fios à volta da lente, dentro da sala, e um deles ficava na testa dela como um arranhão (`palco.js`).
- **A sombra que manda é uma só** (a segunda sombra): a do jogo só traz o que está a mais de 60 cm (`gpLonge`) — antes, a sombra larga dele achava a própria
  pele da pessoa e a cobria de areia. A da chama é medida em metros (`gpZ`): a profundidade dela não é igual em toda a figura, e a face escurecia aos pontos.
- **Um toque de fogo por olho**, à mesma altura e do mesmo lado nos dois; o mundo refletido se cala dentro de casa.
- **O cílio não brilha** (é o escuro do olho), e na pálpebra fechada a borda das duas é a linha dos cílios, não um cordão claro. Os dela saem da borda para a frente, um pouco para baixo, e só o
  último terço sobe (`cilios`, no `fios.py`): de frente vê-se a raiz como uma linha escura e, acima dela, só pontas finíssimas — nunca um pente sobre a pálpebra. São tufos de dois ou três,
  nenhum do comprimento do outro, mais longos para fora; em baixo, nela, nenhum: a esta distância eram pontinhos. Os dele, curtos, ralos e cinzentos.
- **A prega da pálpebra dela** é uma linha funda, com a sombra só junto dela, da cor da pele mais escura e mais vermelha (`PREGA`, no `pele.py`): uma faixa larga e castanha lê-se como pintura de festa.
- **A linha da boca** é funda e vermelha no meio, afina a caminho do canto e some antes dele, onde fica só a covinha (`dobras`, no `pele.py`; `gpVa`, no `pele.js`). O mesmo traço
  escuro de ponta a ponta é uma máscara; e o vinco que passava o canto, com a beira clara, era uma cicatriz: a normal da malha (`morre`, no `malha.py`) e o relevo (`sem_cicatriz`, no `pele.py`) morrem ali. **A narina** é pintada, não assada: uma beira redonda e uma sombra macia lá dentro, sem vermelho.
- **O relevo da escultura traz as emendas dela**: o risco entre o nariz e o lábio (`sem_risco`) e o fio que desce do lóbulo da orelha ao canto da mandíbula (`sem_costura`) alisam-se
  quando a pele é pintada; a cova fica, o fio não.
- **A beira da sombra na pele** é macia e é o mais vermelho do rosto: `gpMole` diz quantos pontos da fotografia ela leva, pelo menos (a pele 2,1; o olho 2,8), e assim não mostra os dentes do mapa.
  Dentro da sombra volta a luz que bateu no peito e na roupa, e a pele que olha para baixo (`gpBaixo`, no `pele.js`) recebe-a neutra: nem o roxo do céu, nem o laranja do chão.
  A do sol é mais larga do que ele (`fazSombra`, no `palco.js`), como num dia de névoa fina: a que o queixo dele deita entre as clavículas, um palmo abaixo, não tem borda.
- **Um corpo não tem contorno.** Ao pé do fogo, a beira do queixo e a asa do nariz, vistas de través, viravam-se para o escuro num só ponto da imagem e faziam uma linha de caneta. O peito aceso devolve
  a luz ao queixo, e a maçã do rosto à asa do nariz (`gpVt`, no `pele.js`; o rumo da frente do corpo, `gpFrente`, vem do `vida.js`): a sombra começa em nada na carne e só escurece junto do pescoço.
  Ao sol baixo da tarde, o mesmo: ali a volta do queixo cabe num só ponto da imagem, e quanto mais de través se vê, mais desta luz recebe.
- **O nariz dela são três formas**, a bola e as duas asas (`nariz_dela`, no `cabeca.py`): uma barra só, com um brilho de asa a asa, é de boneca. A parede dele que se vira do fogo tem por céu a face acesa ao lado, e não a noite:
  a sombra é castanha e vermelha, nunca roxa, firme do lado da chama e a morrer em cinco milímetros do lado da face (`vgNz` e `gpPd`, no `pele.js`). De dia, onde o nariz assenta no lábio, a pele
  corre ao longo do sol e a segunda sombra perdoava-lhe tudo: ficava um fio claro à volta. Quem diz se há sol ali é o lugar três milímetros abaixo.
- **O pescoço segura a cabeça**: o músculo de trás da orelha à covinha entre as clavículas, os dois ossos, as pregas deitadas e, nele, as duas cordas e o pomo são relevo pintado (`colo`, no `pele.py`).
  Dão a luz e a sombra, não o contorno: esse é da escultura. A parede ao lado da laringe dele (onze milímetros em oito) abre-se em rampa (`alisa`, no `malha.py`): uma sombra pode ter um lado duro, o do fogo, nunca os dois.
- **O alto do ombro da túnica não tem buraco nem faixa preta.** A dobra que nascia na ponta da fenda virava-se para dentro logo na beira, e via-se o avesso dela, preto: ali abre-se, e só um palmo abaixo volta a ser dobra (`abre`, no `pano.py`).
  A costura vai até onde o pescoço começa (`fecha`): antes, a frente e as costas ficavam a três dedos uma da outra. No ombro em que a gola dela cai aberta, nada disto se faz. A sombra que o pano faz é
  lançada de sete milímetros para dentro (`pano.js`), menos a da bainha: essa olha para dentro, e empurrada saía por cima do ombro numa faixa preta.
- **O sorriso** não dobra a pele debaixo dos olhos: a pálpebra e a maçã sobem juntas (`solta`, no `formas.py`), e a normal de uma forma do sorriso pede-se a meio dele, que é como ele quase sempre está
  (`caminho`, no `vida.js`): a do sorriso inteiro, tomada por quatro décimos, acendia pregas que não existem. Ao esticar, os lábios afinam e os cantos vão para trás e para cima (`estica`).
- **O risco do cabelo** é uma linha de dois a três milímetres até à testa: onde a massa se abre em cunha, os fios curtos dos dois lados, pintados na pele, enchem-na (`cunha`, em `raizes`, no `fios.py`).
- **A bainha virada do decote** é lisa: à volta da beira a imagem da trama é um só lugar esticado, e cada fio era um dente branco (`pano.js`). E segue o pano a que está cosida, com três fileiras de
  pontos entre a beira e o fim (`meio`, em `veste`, no `pano.py`): numa tira direita de três centímetros, as ondas do pano atravessavam-na em manchas com forma de letra.
- **O remendo dele** é outro fio na mesma trama, metade mais grosso e um décimo mais claro, com cada ponta onde calhou: um quadriculado grande e claro lê-se como defeito da imagem.
- **O pelo curto da testa dela não sobe pela massa do cabelo** (`risco`, em `dela`, no `fios.py`): atravessado, ao fogo, era um arranhão claro.

## As leis

- Tudo por código nosso: nenhuma malha, foto, cor ou movimento baixado (D-549).
- **Só três matérias**: pele, pano, fio (o olho é da pele).
- Nada de laranja: a pele certa é a do sangue sob a melanina; ao fogo quem doura é o fogo.
- Os adultos vestidos, sempre.
- O que é bom de perto e custa pouco vence o que é perfeito e caro: o teto do degrau «perto» é 50 mil triângulos e 1,5 ms na Alta.
