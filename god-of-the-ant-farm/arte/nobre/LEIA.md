# O ateliê do escultor (V3)

As peças nobres dos salões — a coluna, o trono, o leão, os bronzes, os móveis, a edícula — são **esculpidas pelo programa**: uma
escultura com milhões de faces (a alta), um modelo leve que o jogo desenha, e o relevo, a sombra e as máscaras gravados de uma na
outra. A cor vem depois, pintada por máscaras. Nada é baixado, nada é copiado de uma obra, nada sorteia fora de uma semente fixa.

| arquivo | o que faz |
|---|---|
| `forma.py` | a biblioteca de esculpir (numpy + Blender como módulo) |
| `forno.py` (e `forno.c`) | o forno: o relevo, as sombras e as máscaras da escultura no modelo leve, com todos os fios da máquina |
| `visto.py` | o que nenhum olho alcança sai da peça antes do pacote, e a figura fica quieta onde já não há face; e o que um olho veria do avesso fecha-se ou forra-se (a prova: `visto.py`) |
| `atelie.py` | a máquina comum de todo povo: os conjuntos (`@feito`), o rascunho, a gravação guardada, o peso das figuras, o pacote, a linha de comando |
| `tinta.py` | a `Tela`: as máscaras gravadas viram mármore, bronze, madeira, marfim, ouro, pano, tinta |
| `ver.py` (e `ver.c`) | a olhada honesta, em segundos: dia, noite, de perto; a mesma conta de luz do jogo, sem navegador |
| `pacote.py` | o pacote que o jogo lê (V1) |
| `avesso.py` | os buracos que só o jogo mostra: cada modelo do pacote visto a toda a volta, e de onde se vê uma face do avesso |
| `povos/grego.py` | o conjunto grego: só as peças dele — o molde das peças dos outros |

A arte plana (molduras, frisos, mosaicos, pinturas) é outra oficina: `LEIA-desenho.md`.

## Fazer

```
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego.py bronze ver     # esculpe, grava, pinta e põe as folhas em /tmp/x
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego.py bronze tinta   # só pinta de novo (a gravação fica em bronze.assado)
NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego.py pacote         # escreve js/nobre-grego.js com o que há no rascunho
VENV/bin/python arte/nobre/povos/grego.py mais     # chegou outro nobre-grego-N.js (a arte plana, a fachada): só refaz a lista dos arquivos
```

(o VENV pede `bpy` 4.x, numpy, scipy, scikit-image, Pillow; o `ver.c` e o `forno.c` se compilam sozinhos com o `gcc`)

**O forno** (`forno.py` e `forno.c`, D-1284) grava o relevo, as sombras e as máscaras sem o Blender — o Cycles de antes levava de 3 a 15 minutos. A
prova dele: `VENV/bin/python arte/nobre/forno.py`. **Quanto demora** (com a máquina meio ocupada, três fios): um conjunto de móveis ou de bronzes, cerca de um minuto — metade a esculpir, 10 s de relevo,
20 s de sombras, o resto a pintar —; o leão, dois minutos (as mechas da juba); o trono em 2048, três a quatro minutos e 2 GB. Pintar de novo (`tinta`):
de dez segundos a um minuto. O pacote inteiro, um minuto. Os trabalhos grandes vão pela fila da máquina (`qa/navegador.sh comando…`).

## Um modelo, passo a passo

1. **Metros, Y para cima, a frente para +Z, a origem no meio do pé.** Escreva `_nome(tam)`: ela monta uma lista de `Peca`.
2. **Uma `Peca`** é `Peca(nome, alta, leve, vezes, modelo=…, id=…, gaiola=…, peso=…)`: a escultura, o modelo leve **com o uv em metros**,
   as matrizes de onde ela fica (uma perna é gravada uma vez e posta quatro), o número da matéria (`T.id(n)` na pintura), a gaiola —
   até onde a gravação procura a escultura, em metros: pouco mais que o relevo mais alto — e o quanto da tela ela merece.
3. **A forma alta**, conforme a peça:
   - torneada: `perfil(('p', r, y), ('r', …) convexo, ('c', …) côncavo, ('s', …) em S)` → `torno(P, 360, relevo)` e, com os cantos do mesmo
     perfil, `torno_leve(C, 12)`; `relevo(u, v, ang, y)` devolve metros para fora e as máscaras (`dict(ouro=…, azul=…)`);
   - chapa e caixa: `placa`, `caixa_alta` (leve: `caixa`); os desenhos são figuras lidas por `le_img`: `ovos`, `contas`, `meandro`, `antemio`,
     `palmeta`, `roseta`, `ondas_v`, `folhas_agua`, `cordao`, `tranca`; o traço que afina é o `risco`, a voluta é a `espiral`;
   - corpo de bicho e de gente: `barro([...], passo)` — elipsoides, `Tubo`, `u`/`corta`/`tira` com o raio da junta —, depois `mecha`/`juba`
     para o pelo, `asa` para as asas, `veste` e `dobras` para o pano; o leve sai do `leve_de(alta, triângulos, voxel)`;
   - recorte (uma palmeta de bronze vazada): `recorte(H, D, …)` dá as duas de uma vez;
   - o que corre num caminho (um braço, uma haste): `varre(seção, linha)`, alta e leve.
4. **`empacota(lista, tela)`** arruma os uv e diz a densidade (peça 256 pontos/m; o trono, 512); **`grava(lista, tela, máscaras)`** grava.
5. **A pintura:** `T = Tela(m, dens)`, a matéria inteira primeiro (`T.poe(marmore(T, …))`), depois cada máscara, `T.suja` (a poeira nos fundos),
   `T.gasta` (as quinas lustradas), e o ouro por último; `T.fim()` devolve a cor, o relevo e o ORM. O metal sai 0 ou 1.
6. **`guarda(conjunto, figuras, modelos)`** no rascunho — `lods(peças)` faz o nível de longe — e, na hora, `pacote`.

**Um povo novo** não copia nada: um `povos/<povo>.py` com as suas cores e as suas `_nome`/`nome`, e a máquina do `atelie.py`:

```python
from atelie import Atelie
A = Atelie('nordico', herois=('trono',), Q=dict(trono=dict(a=60, n=58)))   # herois: os conjuntos que só o Ultra lê inteiros; Q: a qualidade de um conjunto
feito, assado, guarda = A.feito, A.assado, A.guarda

@feito
def trono(tam=2048):
    p, m, dens = assado('trono', lambda: _trono(tam))      # esculpe e grava (com `tinta` na linha de comando, lê a gravação guardada)
    T = t.Tela(m, dens); …; guarda('trono', dict(trono=dict(t=T.fim())), {'trono': dict(lods=f.lods(p), anc=…)})

if __name__ == '__main__': A.main()
```

## Olhar

`ver.folha(saida, [(modelo, figuras)], vistas=((giro, altura, zoom), …), perto=[((x, y, z), distância, giro, altura), …], noite=True)`. Olhe **o leve
sozinho, no barro**, antes de gravar: o que a gravação não conserta é o contorno. Depois a folha pintada, de longe, de perto **e por trás**.
O que se cobra: o contorno de longe já diz o que é; nada liso em mais de 1,5 m²; toda junta tem moldura; o fundo é escuro e a quina, clara;
o ouro é um décimo; as proporções são de gente (assento a 45–50 cm).

## Armadilhas (todas já custaram uma gravação)

- **Um buraco que só o jogo mostra:** `ver.folha` desenha os dois lados de uma face; o jogo, só o que está virado para o olho. `python arte/nobre/avesso.py POVO [modelo…]`
  olha cada modelo do pacote a toda a volta, nos dois níveis, e diz que parte dele mostra uma face do avesso, e de onde. Na festa das primeiras
  cidades havia-os de cinco feitios, e nenhuma folha os mostrava: a tira da beira de uma tábua recortada cosida ao contrário (a travessa do tear sem
  tampo), as duas folhas de um pano viradas uma para a outra, a beira do assento, o tampo que não chegava à quina, a pilha de copinhos aberta entre um
  bordo e o outro. Antes de entregar, nada acima de 0,3 % sem explicação (as costas de um relevo de parede são uma:
  com `frente` no fim, olha-se só da frente, que é o que ele mostra).
- **Uma estante funda não tem 7 cm para dar:** o rodapé, as lajes e as faixas de uma parede saem dela até 7 cm, e quem se encosta ao reboco tem-nos dentro das
  prateleiras. A parede das mil taças precisa do fundo inteiro (duas linhas de copinhos): em vez de encolher por dentro, fica afastada (`afasta`, em
  `classico_festa_mao.py`: a origem continua a do plano, as costas ficam a 6,5 cm, e a beira delas segue até à parede). Nenhuma folha o mostrava: foi a sala do jogo.
- **Preto onde devia haver ouro:** a sombra (AO) saiu zero. Quase sempre a face da alta está do avesso (`m.normais()` aponta para dentro) ou é uma
  folha de um lado só vista por trás. Pano, pena e folha precisam de dois lados: `grosso(m, forma, espessura)`, `folha(…, esp=…)`.
- **O modelo leve perde pedaços:** o `leve_de` estende uma pele de voxels, e a pele não segura uma forma aberta. Feche o pano (`veste(…, tampa=True)`).
  Triângulos pretos no meio do pelo são o forro: um busto cortado aberto é forrado por dentro, e o lado de dentro aparece pelo de fora. Tampe o corte (`tampa(m)`).
- **Serrilha e borrões na borda de uma matéria:** a máscara é cortada no meio de uma rampa larga. A rampa tem de caber em dois ou três pontos da tela.
- **O relevo falha em riscas:** a gaiola é menor que o relevo, ou o leve corta para dentro da curva. Mais lados, ou gaiola maior — mas a gaiola que
  alcança a peça do lado grava a do lado.
- **Contorno que se fecha sozinho num recorte:** o triângulo passava por cima do vão; a costura (`_costura`) parte a borda até nenhum cruzar.
- **Um desenho comprido fica borrado:** uma cornija de quatro metros inteira na tela leva os pontos de tudo. Grave **um comprimento** (uma repetição do desenho) e
  ponha-o ponta a ponta nas `vezes` — as quinas são outra peça (`volta(…, retas=…)`). Uma veia, uma mancha ou uma sombra que só está num deles vira escada: pinte-o sem veias.
- **De longe o desenho some:** o `lods` corta triângulos e a dobra da figura vai junto. Uma peça de linhas compridas leva o seu nível de longe feito à mão, com
  pontos do próprio leve: `volta(…, tol=…)` e `Peca.de_longe(m)`.
- **O que nenhum olho alcança também pesa:** a ponta de uma tábua dentro de outra, a barriga de um braço deitado na tampa, as costas de um colchão no junco. `visto.enxuga(d, SOBRE)`,
  antes do `guarda`, tira essas faces dos dois níveis: a superfície propõe (nenhum raio dela sai da peça) e os olhos têm a última palavra (de umas centenas de lugares, de perto e de longe,
  nenhum a encontrou). `SOBRE` diz em que é que uma peça se deita. No cofre das primeiras cidades foi um terço dos triângulos; na estante, um quinto; à vista não muda nada.
- **Uma caixa sem um dos lados, um pano sem avesso:** o jogo só desenha a face que está virada para o olho, e a `ver.folha` desenha as duas — o buraco só se vê no jogo (as travessas do pé da arca, o lado
  da cama ao pé do junco, a fresta da porta do armário). `visto.fecha(q)`, antes de fazer os níveis, devolve à tábua leve o lado que lhe tiraram, dobrado da vizinha e com a beira dela, sem assar outra vez; e o
  `enxuga` forra do avesso as poucas faces de um pano que o olho do jogo encontra por trás — de toda a volta e em três rodas, a mais baixa rente ao chão, que debaixo de uma bainha só se olha de frente. O nível
  de longe leva primeiro os buracos maiores, até ao que o `pacote.confere` lhe consente. Onde já há outra tábua nesse mesmo lugar a nova sai: duas no mesmo plano lutam, e a placa mostra ora uma, ora outra
  (`visto.rentes`; o `enxuga` conta as que ficam a lutar). O que se deita numa coisa mede-se com ela por baixo (`SOBRE`).
- **A faixa da parede atravessa a estante:** o que se encosta fica a meio centímetro da parede, e as lajes e as faixas de um salão saem dela até sete. O fundo de uma peça aberta (uma estante, um
  oratório) fica a 7 cm das costas da peça, e a parede passa por trás. No rascunho não se vê: foi o estúdio, com a sala de verdade, que mostrou a espiral no meio do jardim do oratório.
- **O ouro sai metade tinta:** o metal é 0 ou 1; uma figura de metal com metade do lado mistura os dois na borda (D-1214). O `atelie.py` guarda-o inteiro, no alfa da `o`; só a
  sombra e o polimento vão com metade do lado.
- **Um corte escuro no meio de uma forma lisa:** a ilha do uv dobrou-se sobre si mesma e dois lugares da peça leem os mesmos pontos. O `decima` e o `abre`
  recortam sozinhos os triângulos que caem uns sobre os outros (`desdobra`, L-2610).
- **Uma estrela de vincos num prato, num pé, numa tampa:** o `torno_leve` desenrola tudo como uma parede; num anel deitado cada quadrado vira dois triângulos com a figura posta de
  outro modo, e a quina entre eles vê-se no brilho. `f.torneado(perfil, lados)` deita na figura, vistos de cima, os anéis deitados, e só desenrola as paredes (A3).
- **Pedaços de um desenho no meio de outro:** duas faces com o mesmo lugar e o mesmo uv num canto são cosidas numa ilha só, e caem uma sobre a outra. Afaste no uv as que são outra
  folha (`+ [k, 0]`: as seis faces da bola, no `povos/bens_miudo.py`).
- **Uma coisa que some quando se passa por trás dela:** o jogo só desenha a face virada para quem vê. Uma folha só — um pano pendurado, uma pluma, uma concha — pede `duplo=True` no
  `b.monta(…)` da `banca.py`, e a marca tem de chegar ao pacote (`duplo` no `Pacote.modelo`); a a17 do `qa/dentro-poder.js` olha cada bem por onde um olho pode estar (T-2245).
- **Um lado preto numa coisa sozinha:** a sombra de uma peça é tirada no primeiro lugar em que ela está; se é o meio de um monte, a mesma peça sozinha traz a sombra das vizinhas
  (uma barra de ouro de frente preta: T-2247). `assa(…, casas=4)` tira-a em quatro dos lugares, um de cada coisa em que a peça entra; o `guarda_` do `povos/bens.py` olha cada coisa
  de dezesseis lados e recusa a que tem um às escuras.
- **Uma haste redonda (um cordão, uma borda, um braço) com a figura toda manchada:** a tira que fecha a seção lê a figura inteira ao contrário, e o forno grava-a por cima. A leve de
  uma varredura fechada leva `varre(…, emenda=True)`: a tira tem o seu lugar (L-2689).
- **Uma face com a cor da peça ao lado, ou lida da sua própria beira:** nenhum raio lhe chegou, e o ponto foi enchido com o vizinho do atlas. O forno diz quais são («sem raio: chifre 61 %»): a gaiola (`g=`)
  não alcança a escultura — uma tábua grossa, um casco curvo com poucos lados —, ou a peça está aberta (T-2534).
- **Um ponto claro entre o ouro e a tinta:** a tinta parava antes da borda do ouro, e a pedra aparecia no meio. A tinta passa por baixo: `T.sob(tinta, ouro)` (L-2611).
- **Asa, folha e pena grossas ou rasgadas:** o `leve_de` não segura uma chapa fina. Desenhe a frente (`asa_plana` no `grego.py`) e corte-a pelo contorno das pontas (`recorte(…, verso=True)`).
- **Nada de sorteio solto:** só `np.random.default_rng(semente)` (o `guard.js`, regra 708). A mesma receita dá o mesmo pacote.
- **As ordens dos triângulos contam:** a face vista é a anti-horária; depois de espelhar, `f.ESPELHO` nas `vezes` já vira a face sozinho.

## O grego — «o marfim e o mar»

| modelo | o que é | triângulos |
|---|---|---|
| `coluna-base` `coluna-fuste` `coluna-capitel` | a jônica: a base ática com a trança dourada, vinte e quatro caneluras, a gola de palmetas, as volutas | 8,9 mil |
| `trono` | ébano, marfim e ouro: os cavalos do mar no encosto, as vitórias sobre os montantes, as esfinges sob os braços | ≤ 20 mil |
| `estatua` | o leão sentado, a juba em três camadas de mechas douradas até o peito e as costas, no pedestal da onda | 12 mil |
| `edicula` | a frente de templo atrás do trono, com o campo da pintura (`anc.campo`) e o sol de dezesseis raios | ≤ 6 mil |
| `braseiro` `lampadario` | a trípode dos grifos; o candelabro da hera, com três bicos | ≤ 6 mil |
| `mesa-conselho` `cadeira-alta` `banco-corte` `escabelo` | a mesa dos seis leões e os assentos da corte | 2 a 5,5 mil |
| `cratera-suporte` | o herói do banquete (grupo `corte`, `povos/grego_festa.py`): o vaso de bronze dos cavaleiros, as leoas nas alças, as três patas | 9 mil |
| `leito-banquete` `mesinha-banquete` `aparador-tacas` `estrado-musico` | a sala da festa: o leito listrado (a cabeceira em +X), a mesinha que entra debaixo dele, o aparador vazio, o estrado com o banco (grupo `corte`) | 1,8 a 6 mil |
| `taca` `jarra` `prato` `grinalda` | a louça preta e vermelha e a coroa de hera (grupo `corte`) | ≤ 900 |

## O egípcio — «a noite de estrelas sobre o papiro»

`povos/egipcio.py` (a coluna, o trono, o escabelo, o dossel, o estrado) e `povos/egipcio_canon.py`, a mão que risca: `E = Estela(largura, altura, pontos por metro)`, `E.forma(contorno, cor, alto, …)`, `E.risca(linha, …)`, `Gente(E, x, y, altura, veste=, cabeca=, bracos=, maos=)`, `asa`, `cobra`, `papiro`, `lotus`, `sinal`… e `E.campos()` devolve a altura, a cor, a aspereza, o metal e a máscara do que foi riscado. Uma folha riscada vai a um volume pelo `le(campos, x, y, w, h)` dentro do relevo de um `torno`, de uma `caixa_alta` ou de uma `placa`; num contorno recortado, pelo `vazado`. Uma peça de barro cortada aberta não vai ao `leve_de`: simplifique-a inteira e corte depois (L-2558).

A festa (`povos/egipcio_festa.py`, o grupo «corte»), peças vazias, com as âncoras do que se põe nelas:

| modelo | o que é | triângulos |
|---|---|---|
| `harpa` | um falcão pousado: a cabeça dourada, o colar de seis fiadas, o olho no flanco, onze cordas nas suas cravelhas | 7,8 mil |
| `cadeira-leao` `mesinha-banquete` | o assento do convidado sobre quatro patas de leão; a mesinha de cana atada | 5,7 e 3,1 mil |
| `jarros-pe` `aparador-tacas` | os três jarros pintados de azul com a sua grinalda; o aparador da parreira, com duas prateleiras | 5,8 e 4,2 mil |
| `taca` `jarra` `prato` `grinalda` | a taça que é um lótus aberto, a jarra de bico, o prato, o colar de pétalas | ≤ 900 |

A âncora de um lugar diz sempre o CHÃO dele: `apoio` [x, y do tampo, z, largura, fundo], `nicho` [x, y do chão do vão, z, largura, altura, fundo] — o que se
põe num ou noutro pousa em y (L-2335). O acabamento (`povos/egipcio_vivido.py`): a parreira em volume (`ramo`, `ramo-2`, `cacho`, `cacho-2`, no atlas
`videira`), os murais `pomar`, `jogo` e `chacais`, o junco e a lã; o `longe(m)` dele refaz o segundo nível de um móvel por tábuas inteiras, e o
`--acerta` leva isso, os nichos e o relevo recomprimido aos arquivos do grupo — rode-o depois de assar de novo as peças do `egipcio_estado.py`.

## O romano — «a púrpura e o acanto» (os heróis: `povos/romano.py`)

| modelo | o que é | triângulos |
|---|---|---|
| `coluna-base` `coluna-fuste` `coluna-capitel` | a coríntia: a base com a coroa de louro atada, o fuste de pavonazzetto com vinte e quatro caneluras cheias no terço de baixo, o capitel das duas ordens de oito folhas soltas do cesto | 9 mil |
| `trono` | mármore branco e pórfiro: os dois grifos que são braço e perna, a coroa de louro no encosto, a águia de bronze dourado sobre o globo | ≤ 20 mil |
| `escabelo` | mármore e pórfiro sobre quatro patas de leão | 1,2 mil |
| `abside` | o arco sobre duas colunas de mármore amarelo, a concha de vinte gomos, as Vitórias nos cantos; aberta por baixo (`anc.campo`) | ≤ 6 mil |

A folha de acanto é uma só: `acanto(largura, altura, lobos=)` desenha, `folha_solta(…, linha)` corta-a e curva-a pela linha `[(raio, altura)]`.

### A festa do romano — o triclínio de verão (`povos/romano_festa.py` → `js/nobre-romano-corte.js`)

Mede-se em metros, a frente em +Z, a origem no chão, no meio da base. Todo móvel sai vazio: o que está sobre ele é de outro.

| modelo | o que é | caixa |
|---|---|---|
| `leito-banquete` | as pernas de sinos e discos torneados, a madeira escura com estrelas e losangos de osso, a cabeceira das duas mulas coroadas de hera com o jovem na medalha, o colchão listrado com os lugares de três, as duas almofadas de púrpura | 2,2 × 0,9 × 0,65; a cabeceira em +x |
| `mesa-banquete` | o mármore de veio roxo aberto como um livro, sobre três panteras de bronze que saem do acanto | 1,0 × 0,7 × 0,5; vê-se toda em volta |
| `aparador-tacas` (o herói) | dois grifos de costas um para o outro carregam o mármore; dois degraus de pórfiro, a videira dourada, a concha no alto | 1,4 × 0,45 × 1,1; as costas na parede |
| `estrado-musico` | o degrau de mármore com rodas de pórfiro e de serpentina, o banco de dobrar de bronze | 1,6 × 1,2 × 0,25, e o banco por cima |
| `taca` `prato` `jarra` `grinalda` | o barro vermelho lustroso com a hera em relevo, o bronze de bico, o louro com rosas | ≤ 900 triângulos |

Desta mão, para as outras: `laje` (um quarto de qualquer placa de cantos redondos, de um tampo a um colchão, a borda com o seu perfil e o seu relevo; três espelhos a fecham), `meia` (o leve de uma escultura igual dos dois lados, cortado no plano do meio: a figura rende o dobro), `coxim` (a almofada que repuxa dos cantos, o cordel à parte), `pantera`, `mula`, `patada` (os bichos pelo crânio e pelos dedos). A cor de um `varre` de seção 1 pede a `uv` vezes o raio: sem isso uma vareta toma a folha inteira.

## As primeiras cidades — «o salão do grifo» (os heróis: `povos/classico.py`)

| modelo | o que é | triângulos |
|---|---|---|
| `coluna-base` `coluna-fuste` `coluna-capitel` | a coluna vermelha que afina para baixo: o pé de pedra raiada com o colar da espiral corrida, o fuste enxó, o capitel das folhas pendentes, da corda de ouro, da almofada preta e do ábaco azul das rosetas | 6 mil |
| `pilar-cones` | no lugar da `coluna-base`: o pé alto (2,62 m) vestido de cones de barro pintados | 3,3 mil |
| `trono` | alabastro: o encosto é uma folha de borda ondulada com o lírio dentro, os braços descem numa onda e enrolam-se, o arco de duas curvas na frente | ≤ 20 mil |
| `grifo` `grifo-esq` | o grifo deitado, sem asas, a crista de plumas, o colar de flores; um olha para +x, o outro para −x, com as mesmas figuras | 5,8 mil |
| `moldura-gruta` | a rocha pintada em ondas, aberta por baixo (`anc.campo`) | 2,7 mil |

O Estado e o aposento (`povos/classico_estado.py`, o terceiro arquivo do grupo «corte»): marcenaria de cipreste pintada de vermelho, creme e azul entre colunas vermelhas que
afinam para o pé, com o mar e o jardim dos afrescos do salão nas faces. Tudo vazio, com as âncoras do que se põe em cada coisa; as medidas estão no `planos/vitrine-pecas.md` §5.

| modelo | o que é | triângulos |
|---|---|---|
| `estante-arquivo` `tabletes-prateleira` `tabletes` | o herói do gabinete: entre quatro colunas, nove vãos inclinados para as tabuinhas, os três cestos de junco com o seu selo de barro, a crista de ondas; as tabuinhas de um vão; as que estão numa mesa, na sua bandeja | 3,2 · 0,7 · 0,6 mil |
| `cofre` `estante-tesouro` `folha-tesouro` `pithos` `lingote` `sinete` | o tesouro: o polvo que dorme sobre a tampa selada; os nove nichos pintados; a porta forte, com a roseta de bronze e o laço selado; o jarro grande; a pele de cobre; o selo na sua corda | 4,2 · 0,1 · 2,5 · 2,7 · 0,2 · 0,7 mil |
| `mesa-gabinete` `mesa-mapa` `mesa-escriba` | as três mesas de quem governa: a do gabinete com os pés em voluta, a do mapa com o mar em volta, a de quem escreve com a sua tigela de água | 4,1 · 0,6 · 1,0 mil |
| `cama-casal` `cama` `berco` `banco-cama` e as suas `-roupa` | as camas, e à parte a roupa delas: o colchão, a coberta que cai pelo seu peso, as almofadas | ≤ 2,9 mil |
| `oratorio` `armario` `arca` `mesa-casa` | o altar dos chifres com a senhora de mãos erguidas; o resto da casa | 3,6 · 1,5 · 0,4 · 0,9 mil |

**A roupa de uma cama** é de todos os povos (`arte/nobre/roupas.py`): `cobre(…)` faz a coberta cair sobre a meia cama, fio a fio e sem esticar — a barra é cortada mais larga, por isso tem dobras —, com a
cabeça virada (`Pano.vira`) e os cantos do pé cortados para os postes (`corta=`); `almofada(…)` é um saco cheio, franzido na costura, com a cova da cabeça. A alta e a leve vêm do mesmo pano.

**O desenho e o grão da figura**: um risco traçado a 900 pontos por metro e lido por uma figura de 430 sai em dentes; o `grao_de(D, r)` do `classico_estado.py` leva o desenho ao grão de quem o recebe antes de o deitar (a `Tinta.papel` dele já o faz, e abranda a beira das máscaras). Um cordão tem três fios torcidos no assado (`cordao`) e o escuro entre eles na tinta (`Tinta.corda`).

A espiral corrida deste povo é uma só, `espirais()` (a altura, o olho e a folha dos cantos), e o lírio também, `lirio(X, Y, ox, oy, tamanho, H, M)`: desenham-se num campo de alturas e passam a um `torno`, a uma `caixa_alta` ou a um `recorte` com as suas máscaras.

A festa (`povos/classico_festa.py`, com a bancada dela em `classico_festa_mao.py` e a parede em `classico_festa_tacas.py`; o primeiro arquivo do grupo «corte»), «a sala das mil taças».
Os móveis vão vazios; as medidas, as âncoras e como se veste a parede estão no `planos/vitrine-pecas.md` §5:

| modelo | o que é | triângulos |
|---|---|---|
| `parede-tacas` | o herói: entre quatro colunas vermelhas que afinam para o pé, seis fileiras de fundos de cor com as sombras das taças pintadas neles, as tábuas de beira em bicos, a gruta do polvo no meio e a crista dourada das ondas, dos pássaros e do lírio | 9 mil |
| `taca` `copinho` `pilha-copinhos` `jarra` `rhyton` `prato` | a louça de barro claro: a taça do polvo, o copinho molhado de vermelho, cinco deles um dentro do outro, a jarra dos juncos, a cabeça de touro de pedra escura com os chifres dourados, o prato da roseta | ≤ 900 |
| `mesa-banquete` `banquinho` `banquinho-almofada` | a mesinha oval de três pés, o friso das espirais em volta e o mar dentro; o banquinho de dobrar; a almofada, à parte, só com a lã | 2,4 · 2,5 · 1,2 mil |
| `aparador-tacas` `estrado-musico` | a bancada das garças com os seus dois poços e o sol que sai das ondas; o estrado do músico, com o banquinho dele | 4,2 · 2,8 mil |
| `cadeira` `banco` `esteira-comer` `tear` `tear-pano` | o resto da casa; o pano do tear, à parte, só com a lã | ≤ 2,5 mil |

O desenho é pintado em metros e lido pelo lugar na peça (`Mao.cola`). A densidade de um atlas é a da sua faixa mais comprida: uma cornija de 2,4 m vai em
três compridos iguais, uma beira redonda em duas metades — inteira, a mesa saía a 168 pontos por metro; em metades, a 506. O que o pintor precisa de saber de
cada ponto (a que altura da linha do vaso ele está) tem de sobreviver ao corte: `meio` leva as máscaras com ele, senão o friso da beira some em silêncio. Um vaso costura
a sua figura atrás (`volta(…, gira=PI)`), e uma tábua pintada dos dois lados tem uma metade só: a outra é ela ao espelho. Um fio que a escultura faz em curva
e a malha leve em reta foge da gaiola, e onde nenhum raio chega a figura fica com a cor da peça ao lado: fio esticado é reto nas duas.

## O peso do pacote

O pacote inteiro de um povo tem um teto (`TOTAL` no `pacote.py`), e a escultura divide-o com a arte plana e a fachada. As figuras no peso de sempre passam dele: no `atelie.py`, `leva` tira do relevo o grão menor que um ponto e guarda a sombra e o polimento com metade do detalhe (em WebP) — o metal, inteiro, no alfa da mesma figura, e `Q` diz a qualidade de cada jogo — um relevo de fios finos (a juba) pede mais. O relevo em WebP (`n=('webp', 50)`) pesa o mesmo que um JPEG de qualidade 15, erra menos (3,9 graus contra 5,3, medidos no cofre das primeiras cidades) e não tem blocos: no ouro liso e no bronze cada bloco do JPEG vira uma faceta. **A prensa fina** (`a=('fino', 50)`, `n=('fino', 50)`): o WebP guarda a cor com metade do lado, e um lírio vermelho da grossura de um fio voltava magenta do azul; a figura é dobrada antes, para que o leitor a devolva certa. Na mesma qualidade pesa 6 % mais e perde um décimo menos da cor (num fio de um ponto, um quarto); um relevo sai 7 % mais leve e com as encostas mais certas. A `o` não vai por ela (o metal tem de ficar inteiro). Quem não a pede recebe os bytes de sempre. Olhe-se sempre a peça lida **do pacote escrito**, e não a do rascunho: é a que o jogo recebe. Mexeu num número: `grego.py pacote`, `pacote.py confere grego`, e olhe a peça de perto antes de guardar.
