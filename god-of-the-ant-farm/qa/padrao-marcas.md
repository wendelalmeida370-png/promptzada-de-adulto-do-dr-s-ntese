# As marcas da prova padrão

**Gerado por `node qa/padrao.js todos` — não se edita à mão.** O padrão da taverna medido em cada tipo de prédio com planta (D-1006): `x` passa, `·` não passa, `?` não medido (não conta como passa), `—` nada a medir. É a linha de base das ondas: uma onda acaba quando a linha do seu tipo só tem `x`. O que cada critério pede, e o que ela não mede, está no topo do `qa/padrao.js`; são 6 prédios de amostra por povo e degrau, no «todos» e num tipo só.

| Tipo | Passa | a planta | o corredor de 1 m | o espaço por lugar | a mobília | cresce com o degrau | os arranjos | o assento na peça | os postos | os móveis modelados | a casca de longe | o tempo da planta | a decoração com causa | a luz com causa | a luz não vaza | o custo do desenho | o olho de dentro | quem entra pela porta |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `taverna` | 14 de 17 | x | x | x | x | x | · | x | · | · | x | x | x | x | x | x | x | x |
| `grande_palacio` | 12 de 17 | x | x | x | x | x | x | x | · | · | x | x | · | x | x | x | · | · |
| `palacio` | 12 de 17 | x | x | x | x | x | x | x | · | · | x | x | · | x | x | x | · | · |
| `paco` | 11 de 16 | x | · | x | x | — | · | x | · | · | x | x | x | x | x | x | x | · |
| `sobrado` | 11 de 16 | x | · | · | x | — | x | x | · | · | x | x | x | x | x | x | x | · |
| `biblioteca` | 10 de 16 | x | · | x | x | x | x | x | · | · | x | x | · | · | — | x | x | · |
| `cadeia` | 10 de 15 | x | x | x | x | — | x | x | · | · | x | x | · | · | — | x | x | · |
| `forja` | 10 de 16 | x | x | x | · | — | x | x | · | · | x | x | · | · | x | x | x | · |
| `house` | 10 de 17 | x | · | · | x | · | · | x | · | · | x | x | x | x | x | x | x | · |
| `insula` | 10 de 16 | x | · | · | x | — | x | x | · | · | x | x | · | x | x | x | x | · |
| `ourives` | 10 de 16 | x | x | x | x | — | · | x | · | · | x | x | · | · | x | x | x | · |
| `quarteirao` | 10 de 16 | x | · | · | x | — | x | x | · | · | x | x | · | x | x | x | x | · |
| `quartel` | 10 de 15 | x | · | x | x | — | x | x | · | · | x | x | · | x | — | x | x | · |
| `temple` | 10 de 17 | x | · | x | x | x | · | x | · | · | x | x | · | · | x | x | x | · |
| `hut` | 9 de 16 | x | · | · | x | — | x | x | · | · | x | x | · | · | x | x | x | · |
| `mercado` | 9 de 14 | x | · | x | x | — | · | x | · | x | x | x | · | x | — | x | — | · |
| `olaria` | 9 de 16 | x | · | x | x | — | · | x | · | · | x | x | · | · | x | x | x | · |
| `acougue` | 8 de 15 | x | · | x | x | — | · | x | · | · | x | x | · | · | — | x | x | · |
| `banhos` | 8 de 17 | x | · | · | · | x | · | x | · | · | x | x | · | · | x | x | x | · |
| `celeiro` | 8 de 15 | x | x | x | · | — | · | x | · | · | x | x | · | · | — | x | x | · |
| `feira` | 8 de 14 | x | · | x | · | — | x | x | · | · | x | x | · | x | — | x | — | · |
| `monument` | 8 de 14 | x | — | · | · | x | · | x | · | x | x | x | · | x | — | x | — | · |
| `palacio_colossal` | 8 de 11 | x | x | x | · | x | x | x | · | · | x | x | — | — | — | — | — | — |
| `praca` | 8 de 14 | x | · | x | · | — | · | x | · | x | x | x | · | x | — | x | — | · |
| `storehouse` | 8 de 15 | x | x | x | · | — | · | x | · | · | x | x | · | · | — | x | x | · |
| `tecelagem` | 8 de 15 | x | x | x | · | — | · | x | · | · | x | x | · | · | — | x | x | · |
| `workshop` | 8 de 15 | x | x | x | · | — | · | x | · | · | x | x | · | · | — | x | x | · |
| `armazem` | 7 de 15 | x | · | x | · | — | · | x | · | · | x | x | · | · | — | x | x | · |
| `barraco` | 7 de 10 | x | · | · | x | — | x | x | x | · | x | x | — | — | — | — | — | — |
| `teatro` | 6 de 15 | x | · | · | · | x | · | x | · | · | x | x | · | · | — | x | — | · |
| `maravilha` | 5 de 15 | x | · | · | · | · | · | x | · | · | x | x | · | · | — | x | — | · |

## Os números

### `barraco`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 44% das 233 peças e escadas do cômodo principal — braseiro; esteira; banco-comer
- **não** · o espaço por lugar: 1.2 m² por lugar (o menor 1.0), 55% do chão tomado — romano 4 m: 1.1 m² por lugar; romano 4 m: 57% do chão tomado (e mais 39)
- passa · a mobília: 71 peças por 100 m² (a menor 49)
- — · cresce com o degrau: um degrau só (8 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- passa · os postos: 12 de 12 linhas da lista (povo × degrau)
- **não** · os móveis modelados: 54% de 39 peças — braseiro; banco-comer; prateleira-parede; banco-cama; cesto (e mais 1)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 12 ms (numa máquina ocupada, 4.3 vezes mais lenta: descontado pela planta de referência)
- — · a decoração com causa: nenhum em metropole, mega, vitrine
- — · a luz com causa: nenhum em metropole, mega, vitrine
- — · a luz não vaza: nenhum em metropole, mega, vitrine
- — · o custo do desenho: nenhum em metropole, mega, vitrine
- — · o olho de dentro: nenhum em metropole, mega, vitrine
- — · quem entra pela porta: nenhum em metropole, vitrine, mega

### `hut`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 67% das 242 peças e escadas do cômodo principal — fogareiro; cama-casal; esteira; mesa-casa (e mais 8)
- **não** · o espaço por lugar: 1.3 m² por lugar (o menor 1.0), 57% do chão tomado — romano 4 m: 1.3 m² por lugar; romano 4 m: 57% do chão tomado (e mais 45)
- passa · a mobília: 57 peças por 100 m² (a menor 48)
- — · cresce com o degrau: um degrau só (11 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 18 de 36 linhas da lista (povo × degrau); faltam — aprendiz/dormir; morador/cuidar; morador/oferecer; de fora, à espera de um material sem fonte: doente/deitar (ervas)
- **não** · os móveis modelados: 55% de 40 peças — fogareiro; prateleira-parede; banco-comer; braseiro; esteira-comer (e mais 3)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 4 ms, a mais cara 23 ms (numa máquina ocupada, 3.1 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 18 coisas por 100 m² [metropole]
- **não** · a luz com causa: à noite 2 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo — hut#15607 (asteca, metropole): à noite o cômodo principal às escuras
- passa · a luz não vaza: 862 voxels com fogo
- passa · o custo do desenho: 12 malhas, 1 mil triângulos no pior
- passa · o olho de dentro: a mediana a 1.76 m do ombro, o chão visto 78% no PC e 69% no celular, o verificador 0/714 [metropole]
- **não** · quem entra pela porta: em 60 s do mundo: 269 entradas e 266 saídas em 49 prédio(s); no desenho 1 entradas e 1 saídas, 0 aos saltos; #11851: desenhado dentro de um móvel de hut#17804 (0.58, 1.15; no caminho door-out) · #11851: desenhado dentro de um móvel de hut#17804 (0.60, 0.90; no caminho door-out) [metropole]

### `house`

- passa · a planta: 72 plantas, 2 degrau(s)
- **não** · o corredor de 1 m: 58% das 378 peças e escadas do cômodo principal — braseiro; escada (o pé); banco-comer; banco (e mais 10)
- **não** · o espaço por lugar: 1.6 m² por lugar (o menor 1.0), 40% do chão tomado — romano 4 m: 1.7 m² por lugar; romano 4 m: 1.5 m² por lugar (e mais 35)
- passa · a mobília: 36 peças por 100 m² (a menor 25)
- **não** · cresce com o degrau: romano: 12 → 14 lugares — egipcio: 11 → 11; asteca: 12 → 11
- **não** · os arranjos: 5 diferentes de 6 no pior; 2 de 12 grupos com um par igual — asteca 8 m: 5 de 6; classico 8 m: 5 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 43 de 106 linhas da lista (povo × degrau); faltam — aprendiz/dormir; colecionador/expor; conviva|morador/comer|reclinar@triclinio; mercador/escrever (e mais 4); de fora, à espera de um material sem fonte: doente/deitar (ervas), mercador/escrever (tinta)
- **não** · os móveis modelados: 67% de 105 peças — banco-comer; braseiro; cesto-pendurado; esteira-comer; banco-cama (e mais 5)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 7 ms, a mais cara 108 ms (numa máquina ocupada, 1.4 vezes mais lenta: descontado pela planta de referência)
- passa · a decoração com causa: 32 coisas por 100 m² [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo
- passa · a luz não vaza: 954 voxels com fogo
- passa · o custo do desenho: 15 malhas, 4 mil triângulos no pior
- passa · o olho de dentro: a mediana a 1.89 m do ombro, o chão visto 78% no PC e 70% no celular, o verificador 0/621 [metropole]
- **não** · quem entra pela porta: (300 quadros de um prédio só, sem o dia inteiro) house#14393: 4 dentro ao abrir, 4 no fim; entradas 0, saídas 0, trocas de lugar 1 (0 aos saltos); #7193: desenhado dentro de um móvel de house#14393 (0.93, 1.81; no caminho move) [metropole]

### `sobrado`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 54% das 191 peças e escadas do cômodo principal — esteira-casal; esteira; braseiro; escada-de-mao (o pé) (e mais 7)
- **não** · o espaço por lugar: 1.6 m² por lugar (o menor 1.2), 40% do chão tomado — romano 4 m: 1.5 m² por lugar; romano 4 m: 51% do chão tomado (e mais 12)
- passa · a mobília: 39 peças por 100 m² (a menor 31)
- — · cresce com o degrau: um degrau só (14 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 18 de 48 linhas da lista (povo × degrau); faltam — aprendiz/dormir; mercador|artesao/vender; morador/cuidar; morador/lavar (e mais 1); de fora, à espera de um material sem fonte: doente/deitar (ervas)
- **não** · os móveis modelados: 69% de 54 peças — braseiro; banco-comer; esteira-comer; cesto; cesto-pendurado (e mais 2)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 4 ms, a mais cara 161 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- passa · a decoração com causa: 21 coisas por 100 m² [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (2 fontes), de dia 3 de 3 com céu ou fogo
- passa · a luz não vaza: 1131 voxels com fogo
- passa · o custo do desenho: 10 malhas, 2 mil triângulos no pior
- passa · o olho de dentro: a mediana a 1.67 m do ombro, o chão visto 70% no PC e 61% no celular, o verificador 0/599 [metropole]
- **não** · quem entra pela porta: num dia: 436 entradas e 417 saídas em 26 prédio(s); chamados por outro sistema, à parte: «fest» 24×, «conclave» 5×, «eat» 4×; no desenho 1 entradas e 1 saídas, 0 aos saltos; #4243: desenhado dentro de um móvel de sobrado#16254 (2.58, 0.94; no caminho door-out) · #4243: desenhado dentro de um móvel de sobrado#16254 (2.49, 1.17; no caminho door-out) [metropole]

### `insula`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 54% das 195 peças e escadas do cômodo principal — braseiro; banco-comer; esteira-casal; escada-de-mao (o pé) (e mais 7)
- **não** · o espaço por lugar: 1.6 m² por lugar (o menor 1.1), 41% do chão tomado — romano 4 m: 1.3 m² por lugar; romano 4 m: 1.7 m² por lugar (e mais 18)
- passa · a mobília: 36 peças por 100 m² (a menor 28)
- — · cresce com o degrau: um degrau só (20 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 18 de 48 linhas da lista (povo × degrau); faltam — aprendiz/dormir; mercador|artesao/vender; morador/cuidar; morador/lavar (e mais 1); de fora, à espera de um material sem fonte: doente/deitar (ervas)
- **não** · os móveis modelados: 70% de 73 peças — braseiro; prateleira-parede; cesto-pendurado; banco-comer; esteira-comer (e mais 3)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 22 ms, a mais cara 243 ms (numa máquina ocupada, 1.4 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 16 coisas por 100 m² [metropole]
- passa · a luz com causa: à noite 1 de 1 acesos (1 fontes), de dia 1 de 1 com céu ou fogo
- passa · a luz não vaza: 555 voxels com fogo
- passa · o custo do desenho: 12 malhas, 2 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.12 m do ombro, o chão visto 79% no PC e 61% no celular, o verificador 0/570 [metropole]
- **não** · quem entra pela porta: num dia: 73 entradas e 80 saídas em 2 prédio(s); chamados por outro sistema, à parte: «fest» 6×; no desenho 1 entradas e 1 saídas, 0 aos saltos; #7704: desenhado dentro de um móvel de insula#2946 (0.63, 1.25; no caminho door-out) · #7704: desenhado dentro de um móvel de insula#2946 (0.67, 1.33; no caminho door-out) · #7704: desenhado dentro de um móvel de insula#2946 (1.06, 2.02; no caminho door-out) [metropole]

### `quarteirao`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 46% das 193 peças e escadas do cômodo principal — fogao; escada (o pé); esteira-casal; mesa-casa (e mais 6)
- **não** · o espaço por lugar: 2.4 m² por lugar (o menor 1.7), 32% do chão tomado — romano 8 m: 1.7 m² por lugar
- passa · a mobília: 24 peças por 100 m² (a menor 21)
- — · cresce com o degrau: um degrau só (84 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 18 de 48 linhas da lista (povo × degrau); faltam — aprendiz/dormir; mercador|artesao/vender; morador/cuidar; morador/lavar (e mais 1); de fora, à espera de um material sem fonte: doente/deitar (ervas)
- **não** · os móveis modelados: 62% de 242 peças — braseiro; mesa-casa; esteira-comer; banco-cama; cesto (e mais 1)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 10 ms, a mais cara 30 ms (numa máquina ocupada, 1.7 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 5 coisas por 100 m² [mega]
- passa · a luz com causa: à noite 3 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo
- passa · a luz não vaza: 15493 voxels com fogo
- passa · o custo do desenho: 17 malhas, 21 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.55 m do ombro, o chão visto 62% no PC e 50% no celular, o verificador 0/1133 [mega]
- **não** · quem entra pela porta: (300 quadros de um prédio só, sem o dia inteiro) quarteirao#41251: 13 dentro ao abrir, 16 no fim; entradas 3, saídas 0, trocas de lugar 1 (0 aos saltos); #48707: desenhado dentro de um móvel de quarteirao#41251 (0.66, 3.58; no caminho move) · #48707: desenhado dentro de um móvel de quarteirao#41251 (1.21, 3.78; no caminho move) [mega]

### `storehouse`

- passa · a planta: 36 plantas, 1 degrau(s)
- passa · o corredor de 1 m: 100% das 216 peças e escadas do cômodo principal
- passa · o espaço por lugar: 8.5 m² por lugar (o menor 8.1), 27% do chão tomado
- **não** · a mobília: 12 peças por 100 m² (a menor 11)
- — · cresce com o degrau: um degrau só (6 lugares)
- **não** · os arranjos: 3 diferentes de 6 no pior; 3 de 6 grupos com um par igual — romano 8 m: 5 de 6; asteca 8 m: 5 de 6 (e mais 1)
- passa · o assento na peça: todos na peça
- **não** · os postos: 12 de 24 linhas da lista (povo × degrau); faltam — fiscal/lacrar; guarda/vigiar
- **não** · os móveis modelados: 0% de 36 peças — baia; mesa-conferencia
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 3 ms, a mais cara 16 ms (numa máquina ocupada, 1.3 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo — storehouse#3013 (grego, metropole): à noite o cômodo principal às escuras; storehouse#15605 (nordico, metropole): à noite o cômodo principal às escuras (e mais 1)
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 3 malhas, 4 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.27 m do ombro, o chão visto 57% no PC e 53% no celular, o verificador 0/847 [metropole]
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); chamados por outro sistema, à parte: «conclave» 8×, «eat» 1×, «sleep» 1×; no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `armazem`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 94% das 216 peças e escadas do cômodo principal — estrado
- passa · o espaço por lugar: 8.5 m² por lugar (o menor 8.1), 20% do chão tomado
- **não** · a mobília: 12 peças por 100 m² (a menor 11)
- — · cresce com o degrau: um degrau só (6 lugares)
- **não** · os arranjos: 5 diferentes de 6 no pior; 2 de 6 grupos com um par igual — romano 8 m: 5 de 6; egipcio 8 m: 5 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 18 de 36 linhas da lista (povo × degrau); faltam — capataz/pagar; fiscal/lacrar; guarda/vigiar
- **não** · os móveis modelados: 0% de 36 peças — baia; estrado; mesa-conferencia
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 1 ms, a mais cara 3 ms (numa máquina ocupada, 1.6 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo — armazem#8342 (egipcio, metropole): à noite o cômodo principal às escuras; armazem#18295 (egipcio, metropole): à noite o cômodo principal às escuras (e mais 1)
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.33 m do ombro, o chão visto 59% no PC e 56% no celular, o verificador 0/1056 [metropole]
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `celeiro`

- passa · a planta: 36 plantas, 1 degrau(s)
- passa · o corredor de 1 m: 100% das 162 peças e escadas do cômodo principal
- passa · o espaço por lugar: 11.0 m² por lugar (o menor 10.0), 17% do chão tomado
- **não** · a mobília: 9 peças por 100 m² (a menor 5)
- — · cresce com o degrau: um degrau só (5 lugares)
- **não** · os arranjos: 1 diferentes de 6 no pior; 4 de 6 grupos com um par igual — egipcio 8 m: 1 de 6; asteca 8 m: 1 de 6 (e mais 2)
- passa · o assento na peça: todos na peça
- **não** · os postos: 0 de 16 linhas da lista (povo × degrau); faltam — agricultor/entregar; escriba/escrever; fiscal/medir; de fora, à espera de um material sem fonte: escriba/escrever (tinta)
- **não** · os móveis modelados: 26% de 27 peças — tulha; mesa-conferencia
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 3 ms, a mais cara 8 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 1 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo — celeiro#4255 (grego, metropole): à noite o cômodo principal às escuras; celeiro#18308 (romano, metropole): à noite o cômodo principal às escuras
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.12 m do ombro, o chão visto 63% no PC e 60% no celular, o verificador 0/975 [metropole]
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); chamados por outro sistema, à parte: «conclave» 5×; no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `mercado`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 41% das 246 peças e escadas do cômodo principal — banca
- passa · o espaço por lugar: 7.7 m² por lugar (o menor 7.7), 25% do chão tomado
- passa · a mobília: 37 peças por 100 m² (a menor 28)
- — · cresce com o degrau: um degrau só (6 lugares)
- **não** · os arranjos: 2 diferentes de 6 no pior; 6 de 6 grupos com um par igual — romano 8 m: 4 de 6; grego 8 m: 2 de 6 (e mais 4)
- passa · o assento na peça: todos na peça
- **não** · os postos: 12 de 42 linhas da lista (povo × degrau); faltam — cambista/trocar; cozinheiro/vender; fiscal/medir; mercador/contar (e mais 1)
- passa · os móveis modelados: 100% de 119 peças
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 8 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- — · o olho de dentro: nenhum cômodo coberto em que o corpo caiba
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `workshop`

- passa · a planta: 36 plantas, 1 degrau(s)
- passa · o corredor de 1 m: 100% das 144 peças e escadas do cômodo principal
- passa · o espaço por lugar: 12.3 m² por lugar (o menor 11.4), 7% do chão tomado
- **não** · a mobília: 8 peças por 100 m² (a menor 7)
- — · cresce com o degrau: um degrau só (4 lugares)
- **não** · os arranjos: 4 diferentes de 6 no pior; 2 de 6 grupos com um par igual — romano 8 m: 4 de 6; nordico 8 m: 5 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 12 de 66 linhas da lista (povo × degrau); faltam — alfaiate/cortar; aprendiz/trabalhar; artesao/expor; carpinteiro/tornear (e mais 5); de fora, à espera de um material sem fonte: vidreiro/soprar (vidro)
- **não** · os móveis modelados: 0% de 24 peças — bancada; prateleira; cepo
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 22 ms (numa máquina ocupada, 1.3 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 2 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 2 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo — workshop#4038 (nordico, metropole): à noite o cômodo principal às escuras
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 3 malhas, 1 mil triângulos no pior
- passa · o olho de dentro: a mediana a 3.08 m do ombro, o chão visto 66% no PC e 48% no celular, o verificador 0/1076 [metropole]
- **não** · quem entra pela porta: num dia: 0 entradas e 2 saídas em 1 prédio(s); no desenho não se olhou (já não passa); «conclave» sai sem andar pela porta (2×) [mega]

### `forja`

- passa · a planta: 36 plantas, 1 degrau(s)
- passa · o corredor de 1 m: 100% das 180 peças e escadas do cômodo principal
- passa · o espaço por lugar: 9.9 m² por lugar (o menor 9.1), 8% do chão tomado
- **não** · a mobília: 10 peças por 100 m² (a menor 9)
- — · cresce com o degrau: um degrau só (5 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 24 de 48 linhas da lista (povo × degrau); faltam — aprendiz/soprar; armeiro/expor; ferreiro/fundir; fregues/encomendar
- **não** · os móveis modelados: 0% de 30 peças — forja-fogo; bancada; prateleira; bigorna; tina
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 1 ms, a mais cara 6 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 2 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo — forja#9465 (asteca, metropole): à noite o cômodo principal às escuras; forja#11155 (grego, metropole): à noite o cômodo principal às escuras (e mais 1)
- passa · a luz não vaza: 2217 voxels com fogo
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- passa · o olho de dentro: a mediana a 3.2 m do ombro, o chão visto 68% no PC e 53% no celular, o verificador 0/1185 [metropole]
- **não** · quem entra pela porta: num dia: 2 entradas e 2 saídas em 1 prédio(s); no desenho não se olhou (já não passa); «oficio» entra sem andar pela porta (2×) · «oficio» sai sem andar pela porta (2×) [vitrine]

### `tecelagem`

- passa · a planta: 36 plantas, 1 degrau(s)
- passa · o corredor de 1 m: 100% das 144 peças e escadas do cômodo principal
- passa · o espaço por lugar: 12.3 m² por lugar (o menor 11.4), 8% do chão tomado
- **não** · a mobília: 8 peças por 100 m² (a menor 7)
- — · cresce com o degrau: um degrau só (4 lugares)
- **não** · os arranjos: 5 diferentes de 6 no pior; 1 de 6 grupos com um par igual — nordico 8 m: 5 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 6 de 18 linhas da lista (povo × degrau); faltam — tecelao/guardar; tecelao|mercador/vender; de fora, à espera de um material sem fonte: tecelao/fiar (linho), tecelao/tingir (tintura)
- **não** · os móveis modelados: 0% de 24 peças — tear; secador
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 1 ms, a mais cara 8 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo — tecelagem#6099 (nordico, metropole): à noite o cômodo principal às escuras; tecelagem#17159 (nordico, metropole): à noite o cômodo principal às escuras (e mais 1)
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 3 malhas, 1 mil triângulos no pior
- passa · o olho de dentro: a mediana a 3.27 m do ombro, o chão visto 64% no PC e 49% no celular, o verificador 0/908 [metropole]
- **não** · quem entra pela porta: num dia: 1 entradas e 1 saídas em 1 prédio(s); no desenho não se olhou (já não passa); «oficio» entra sem andar pela porta (1×) · «oficio» sai sem andar pela porta (1×) [metropole]

### `olaria`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 43% das 67 peças e escadas do cômodo principal — roda-oleiro; bancada
- passa · o espaço por lugar: 3.4 m² por lugar (o menor 2.5), 22% do chão tomado
- passa · a mobília: 130 peças por 100 m² (a menor 108)
- — · cresce com o degrau: um degrau só (9 lugares)
- **não** · os arranjos: 5 diferentes de 6 no pior; 1 de 6 grupos com um par igual — nordico 8 m: 5 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 27 de 36 linhas da lista (povo × degrau); faltam — oleiro/trabalhar; oleiro/vender; de fora, à espera de um material sem fonte: oleiro/pintar (tinta)
- **não** · os móveis modelados: 0% de 53 peças — secador; roda-oleiro; forno-olaria; pilha-tijolos; eira (e mais 2)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 6 ms
- **não** · a decoração com causa: 32 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 1 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo — olaria#16978 (egipcio, metropole): à noite o cômodo principal às escuras; olaria#19849 (egipcio, metropole): à noite o cômodo principal às escuras
- passa · a luz não vaza: 316 voxels com fogo
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- passa · o olho de dentro: a mediana a 1.45 m do ombro, o chão visto 53% no PC e 50% no celular, o verificador 0/894 [metropole]
- **não** · quem entra pela porta: num dia: 3 entradas e 3 saídas em 3 prédio(s); no desenho não se olhou (já não passa); «oficio» entra sem andar pela porta (3×) · «oficio» sai sem andar pela porta (3×) [metropole]

### `acougue`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 84% das 74 peças e escadas do cômodo principal — ganchos; cepo
- passa · o espaço por lugar: 4.9 m² por lugar (o menor 3.7), 11% do chão tomado
- passa · a mobília: 20 peças por 100 m² (a menor 16)
- — · cresce com o degrau: um degrau só (2 lugares)
- **não** · os arranjos: 4 diferentes de 6 no pior; 2 de 6 grupos com um par igual — grego 4 m: 4 de 6; classico 4 m: 5 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 12 de 30 linhas da lista (povo × degrau); faltam — acougueiro/abater; acougueiro/defumar; acougueiro/vender; de fora, à espera de um material sem fonte: acougueiro/separar (sebo)
- **não** · os móveis modelados: 0% de 12 peças — cepo; ganchos
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 9 ms
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo — acougue#3471 (romano, metropole): à noite o cômodo principal às escuras; acougue#13111 (romano, metropole): à noite o cômodo principal às escuras (e mais 1)
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.21 m do ombro, o chão visto 77% no PC e 63% no celular, o verificador 0/720 [metropole]
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `ourives`

- passa · a planta: 36 plantas, 1 degrau(s)
- passa · o corredor de 1 m: 100% das 108 peças e escadas do cômodo principal
- passa · o espaço por lugar: 3.3 m² por lugar (o menor 2.9), 15% do chão tomado
- passa · a mobília: 30 peças por 100 m² (a menor 24)
- — · cresce com o degrau: um degrau só (3 lugares)
- **não** · os arranjos: 5 diferentes de 6 no pior; 5 de 6 grupos com um par igual — grego 4 m: 5 de 6; egipcio 4 m: 5 de 6 (e mais 3)
- passa · o assento na peça: todos na peça
- **não** · os postos: 12 de 30 linhas da lista (povo × degrau); faltam — ourives/comprar; ourives/guardar; ourives/pesar; de fora, à espera de um material sem fonte: ourives/lapidar (gemas)
- **não** · os móveis modelados: 0% de 18 peças — bancada-ourives; cofre; fornalha
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 1 ms, a mais cara 4 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 18 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 2 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo — ourives#9230 (egipcio, metropole): à noite o cômodo principal às escuras
- passa · a luz não vaza: 966 voxels com fogo
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- passa · o olho de dentro: a mediana a 1.53 m do ombro, o chão visto 72% no PC e 67% no celular, o verificador 0/712 [metropole]
- **não** · quem entra pela porta: num dia: 1 entradas e 1 saídas em 1 prédio(s); no desenho não se olhou (já não passa); «oficio» entra sem andar pela porta (1×) · «oficio» sai sem andar pela porta (1×) [mega]

### `taverna`

- passa · a planta: 108 plantas, 3 degrau(s)
- passa · o corredor de 1 m: 100% das 602 peças e escadas do cômodo principal
- passa · o espaço por lugar: 2.8 m² por lugar (o menor 2.1), 19% do chão tomado
- passa · a mobília: 27 peças por 100 m² (a menor 21)
- passa · cresce com o degrau: romano: 22 → 47 → 76 lugares
- **não** · os arranjos: 4 diferentes de 6 no pior; 1 de 18 grupos com um par igual — nordico 8 m: 4 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 162 de 296 linhas da lista (povo × degrau); faltam — carrasco/beber; fregues/conversar@fundos; fregues/riscar; guarda/vigiar (e mais 5); de fora, à espera de um material sem fonte: recrutador/recrutar (tinta), pescador/registrar (tinta), taverneiro/hospedar (tinta)
- **não** · os móveis modelados: 95% de 714 peças — lenha; cesto; banco-cama; forno
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 89 ms, a mais cara 350 ms
- passa · a decoração com causa: 27 coisas por 100 m² [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (4 fontes), de dia 3 de 3 com céu ou fogo
- passa · a luz não vaza: 7313 voxels com fogo
- passa · o custo do desenho: 40 malhas, 10 mil triângulos no pior
- passa · o olho de dentro: a mediana a 3.4 m do ombro, o chão visto 52% no PC e 37% no celular, o verificador 0/1958 [metropole]
- passa · quem entra pela porta: num dia: 42 entradas e 22 saídas em 4 prédio(s); chamados por outro sistema, à parte: «fest» 12×, «conclave» 7×, «eat» 1×; no desenho 1 entradas e 1 saídas, 0 aos saltos [metropole]

### `temple`

- passa · a planta: 144 plantas, 4 degrau(s)
- **não** · o corredor de 1 m: 68% das 3522 peças e escadas do cômodo principal — altar; banco-fieis; esteira-oracao
- passa · o espaço por lugar: 4.4 m² por lugar (o menor 2.0), 18% do chão tomado
- passa · a mobília: 25 peças por 100 m² (a menor 14)
- passa · cresce com o degrau: romano: 8 → 24 → 60 → 132 lugares
- **não** · os arranjos: 2 diferentes de 6 no pior; 11 de 24 grupos com um par igual — egipcio 8 m: 4 de 6; asteca 8 m: 2 de 6 (e mais 9)
- passa · o assento na peça: todos na peça
- **não** · os postos: 107 de 246 linhas da lista (povo × degrau); faltam — astronomo/observar; escriba/arquivar; fiel/rezar; oraculo/responder (e mais 5); de fora, à espera de um material sem fonte: sacerdote/calendario (tinta), curandeiro/curar (ervas), escriba/arquivar (tinta), astronomo/observar (tinta)
- **não** · os móveis modelados: 69% de 947 peças — esteira-oracao; banco-fieis; cofre; idolo; altar
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 10 ms, a mais cara 142 ms
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 3 de 3 acesos (1 fontes), de dia 1 de 3 com céu ou fogo — temple#6985 (nordico, metropole): de dia, nem céu nem fogo; temple#8930 (grego, metropole): de dia, nem céu nem fogo
- passa · a luz não vaza: 8660 voxels com fogo
- passa · o custo do desenho: 4 malhas, 1 mil triângulos no pior
- passa · o olho de dentro: a mediana a 1.8 m do ombro, o chão visto 58% no PC e 48% no celular, o verificador 0/606 [metropole]
- **não** · quem entra pela porta: num dia: 10 entradas e 9 saídas em 5 prédio(s); chamados por outro sistema, à parte: «fest» 1×; no desenho 3 entradas e 1 saídas, 0 aos saltos; #10424: desenhado dentro de um móvel de temple#5113 (5.01, 2.63; no caminho door-out) [metropole]

### `quartel`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 95% das 499 peças e escadas do cômodo principal — catre; armeiro; mesa
- passa · o espaço por lugar: 3.5 m² por lugar (o menor 3.3), 27% do chão tomado
- passa · a mobília: 28 peças por 100 m² (a menor 26)
- — · cresce com o degrau: um degrau só (14 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 20 de 76 linhas da lista (povo × degrau); faltam — cavaleiro/selar; comandante/consultar; comandante/dormir; cozinheiro/cozinhar (e mais 6); de fora, à espera de um material sem fonte: comandante/consultar (tinta)
- **não** · os móveis modelados: 21% de 84 peças — catre; armeiro; manequim; mesa-escriba
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 5 ms, a mais cara 13 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 2 coisas por 100 m², sem a regra do uso [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 9 malhas, 2 mil triângulos no pior
- passa · o olho de dentro: a mediana a 3.4 m do ombro, o chão visto 72% no PC e 53% no celular, o verificador 0/638 [metropole]
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `cadeia`

- passa · a planta: 36 plantas, 1 degrau(s)
- passa · o corredor de 1 m: 100% das 105 peças e escadas do cômodo principal
- passa · o espaço por lugar: 4.8 m² por lugar (o menor 4.2), 7% do chão tomado
- passa · a mobília: 34 peças por 100 m² (a menor 29)
- — · cresce com o degrau: um degrau só (9 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 24 de 92 linhas da lista (povo × degrau); faltam — carcereiro/dormir; carrasco/acoitar; condenado/esperar; cozinheiro|carcereiro/guardar (e mais 8); de fora, à espera de um material sem fonte: guarda/escrever (tinta), recompensas/entregar (tinta)
- **não** · os móveis modelados: 7% de 90 peças — palha; balde; mesa-escriba; chaves
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 3 ms, a mais cara 13 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 3 coisas por 100 m², sem a regra do uso [mega]
- **não** · a luz com causa: à noite 0 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo — cadeia#17681 (asteca, mega): à noite o cômodo principal às escuras; cadeia#31919 (grego, mega): à noite o cômodo principal às escuras (e mais 1)
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 3 malhas, 1 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.31 m do ombro, o chão visto 65% no PC e 60% no celular, o verificador 0/858 [mega]
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [mega]

### `banhos`

- passa · a planta: 72 plantas, 3 degrau(s)
- **não** · o corredor de 1 m: 96% das 252 peças e escadas do cômodo principal — fornalha-banho; piscina; cabide
- **não** · o espaço por lugar: 3.7 m² por lugar (o menor 1.6), 25% do chão tomado — egipcio 8 m: 1.6 m² por lugar; egipcio 8 m: 78% do chão tomado
- **não** · a mobília: 12 peças por 100 m² (a menor 10)
- passa · cresce com o degrau: romano: 12 → 41 → 146 lugares
- **não** · os arranjos: 2 diferentes de 6 no pior; 8 de 12 grupos com um par igual — egipcio 8 m: 4 de 6; asteca 8 m: 5 de 6 (e mais 6)
- passa · o assento na peça: todos na peça
- **não** · os postos: 34 de 60 linhas da lista (povo × degrau); faltam — banhista/banhar; curador/abrir; guarda|servente/guardar; servente/untar
- **não** · os móveis modelados: 42% de 221 peças — cabide; piscina; lenha; fornalha-banho; tina-banho
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 8 ms, a mais cara 21 ms (numa máquina ocupada, 1.3 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 8 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 1 de 3 acesos (1 fontes), de dia 3 de 3 com céu ou fogo — banhos#12941 (grego, metropole): à noite o cômodo principal às escuras; banhos#13620 (grego, metropole): à noite o cômodo principal às escuras
- passa · a luz não vaza: 2141 voxels com fogo
- passa · o custo do desenho: 3 malhas, 2 mil triângulos no pior
- passa · o olho de dentro: a mediana a 1.65 m do ombro, o chão visto 86% no PC e 69% no celular, o verificador 0/555 [metropole]
- **não** · quem entra pela porta: num dia: 14 entradas e 13 saídas em 4 prédio(s); chamados por outro sistema, à parte: «fest» 1×; no desenho não se olhou (já não passa); «fornalha» entra sem andar pela porta (10×) · «termas» entra sem andar pela porta (4×) · «fornalha» sai sem andar pela porta (10×) [metropole]

### `paco`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 32% das 334 peças e escadas do cômodo principal — trono; braseiro; banco; cama-casal (e mais 3)
- passa · o espaço por lugar: 2.2 m² por lugar (o menor 1.8), 34% do chão tomado
- passa · a mobília: 50 peças por 100 m² (a menor 45)
- — · cresce com o degrau: um degrau só (11 lugares)
- **não** · os arranjos: 5 diferentes de 6 no pior; 1 de 6 grupos com um par igual — egipcio 8 m: 5 de 6
- passa · o assento na peça: todos na peça
- **não** · os postos: 15 de 54 linhas da lista (povo × degrau); faltam — conviva/comer; cortesao/corte; cozinheiro/cozinhar; familia/dormir@aposento (e mais 3)
- **não** · os móveis modelados: 96% de 68 peças — braseiro
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 7 ms
- passa · a decoração com causa: 50 coisas por 100 m² [mega]
- passa · a luz com causa: à noite 1 de 1 acesos (3 fontes), de dia 1 de 1 com céu ou fogo
- passa · a luz não vaza: 1278 voxels com fogo
- passa · o custo do desenho: 22 malhas, 4 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.75 m do ombro, o chão visto 67% no PC e 51% no celular, o verificador 0/949 [mega]
- **não** · quem entra pela porta: num dia: 2 entradas e 1 saídas em 1 prédio(s); no desenho 1 entradas e 1 saídas, 0 aos saltos; #24200: desenhado dentro de um móvel de paco#5847 (5.59, 4.64; no caminho door-out) · #24200: desenhado dentro de um móvel de paco#5847 (5.40, 4.78; no caminho door-out) [mega]

### `biblioteca`

- passa · a planta: 72 plantas, 2 degrau(s)
- **não** · o corredor de 1 m: 82% das 832 peças e escadas do cômodo principal — mesa-leitura; mesa-escriba; banco
- passa · o espaço por lugar: 3.6 m² por lugar (o menor 2.5), 27% do chão tomado
- passa · a mobília: 35 peças por 100 m² (a menor 24)
- passa · cresce com o degrau: romano: 8 → 30 lugares
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 12 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 35 de 68 linhas da lista (povo × degrau); faltam — bibliotecario/catalogar; copista/raros; decifrador/decifrar; leitor/ler (e mais 2); de fora, à espera de um material sem fonte: bibliotecario/catalogar (tinta), arqueologo/restaurar (cal), naturalista/desenhar (tinta)
- **não** · os móveis modelados: 33% de 269 peças — estante; mesa-leitura; mesa-escriba; idolo
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 6 ms, a mais cara 39 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 1 acesos (0 fontes), de dia 1 de 1 com céu ou fogo — biblioteca#11483 (egipcio, metropole): à noite o cômodo principal às escuras
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 3 malhas, 0 mil triângulos no pior
- passa · o olho de dentro: a mediana a 2.18 m do ombro, o chão visto 53% no PC e 41% no celular, o verificador 0/700 [metropole]
- **não** · quem entra pela porta: num dia: 185 entradas e 184 saídas em 18 prédio(s); chamados por outro sistema, à parte: «eat» 1×; no desenho não se olhou (já não passa); «copiar» entra sem andar pela porta (56×) · «copiar» sai sem andar pela porta (56×) [mega]

### `praca`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 0% das 96 peças e escadas do cômodo principal — banco; escada (o pé); fonte; tribuna
- passa · o espaço por lugar: 3.6 m² por lugar (o menor 3.2), 13% do chão tomado
- **não** · a mobília: 15 peças por 100 m² (a menor 10)
- — · cresce com o degrau: um degrau só (18 lugares)
- **não** · os arranjos: 1 diferentes de 6 no pior; 6 de 6 grupos com um par igual — romano 8 m: 1 de 6; grego 8 m: 1 de 6 (e mais 4)
- passa · o assento na peça: todos na peça
- **não** · os postos: 17 de 58 linhas da lista (povo × degrau); faltam — arauto/arauto; escriba/contar; escriba/gravar; fiscal/medir (e mais 4); de fora, à espera de um material sem fonte: escriba/contar (tinta)
- passa · os móveis modelados: 100% de 54 peças
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 9 ms
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- — · o olho de dentro: nenhum cômodo coberto em que o corpo caiba
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `palacio`

- passa · a planta: 72 plantas, 2 degrau(s)
- passa · o corredor de 1 m: 100% das 414 peças e escadas do cômodo principal
- passa · o espaço por lugar: 5.9 m² por lugar (o menor 2.2), 20% do chão tomado
- passa · a mobília: 19 peças por 100 m² (a menor 18)
- passa · cresce com o degrau: romano: 12 → 105 lugares
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 12 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 94 de 406 linhas da lista (povo × degrau); faltam — acusado/ouvir|esperar; arauto/arauto; astronomo/observar; comandante/consultar (e mais 31); de fora, à espera de um material sem fonte: medico/curar (ervas), escriba|secretario/escrever@conselho (tinta), governante/selar (tinta), comandante/consultar (tinta), escriba|arquivista/arquivar (tinta), escriba/escrever@escritorio (tinta), astronomo/observar (tinta), escriba|secretario/escrever@audiencia (tinta), mensageiro/entregar (tinta)
- **não** · os móveis modelados: 91% de 474 peças — mesa-escriba; armeiro; catre; cofre
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 19 ms, a mais cara 91 ms
- **não** · a decoração com causa: 3 coisas por 100 m² [mega]
- passa · a luz com causa: à noite 3 de 3 acesos (13 fontes), de dia 3 de 3 com céu ou fogo
- passa · a luz não vaza: 90319 voxels com fogo
- passa · o custo do desenho: 34 malhas, 34 mil triângulos no pior
- **não** · o olho de dentro: a mediana a 3.4 m do ombro, o chão visto 41% no PC e 26% no celular, o verificador 0/1536 [mega]
- **não** · quem entra pela porta: num dia: 30 entradas e 37 saídas em 4 prédio(s); chamados por outro sistema, à parte: «sleep» 2×, «fest» 2×, «embark» 1×; no desenho não se olhou (já não passa); «assembly» entra sem andar pela porta (6×) · «assembly» sai sem andar pela porta (12×) [vitrine]

### `grande_palacio`

- passa · a planta: 72 plantas, 2 degrau(s)
- passa · o corredor de 1 m: 100% das 369 peças e escadas do cômodo principal
- passa · o espaço por lugar: 6.5 m² por lugar (o menor 2.2), 20% do chão tomado
- passa · a mobília: 16 peças por 100 m² (a menor 14)
- passa · cresce com o degrau: romano: 27 → 162 lugares
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 12 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 78 de 406 linhas da lista (povo × degrau); faltam — acusado/ouvir|esperar; arauto/arauto; astronomo/observar; comandante/consultar (e mais 31); de fora, à espera de um material sem fonte: medico/curar (ervas), escriba|secretario/escrever@conselho (tinta), governante/selar (tinta), comandante/consultar (tinta), escriba|arquivista/arquivar (tinta), escriba/escrever@escritorio (tinta), astronomo/observar (tinta), escriba|secretario/escrever@audiencia (tinta), mensageiro/entregar (tinta)
- **não** · os móveis modelados: 91% de 740 peças — mesa-escriba; armeiro; catre; fonte; cofre (e mais 1)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 36 ms, a mais cara 162 ms
- **não** · a decoração com causa: 2 coisas por 100 m² [metropole]
- passa · a luz com causa: à noite 1 de 1 acesos (25 fontes), de dia 1 de 1 com céu ou fogo
- passa · a luz não vaza: 49759 voxels com fogo
- passa · o custo do desenho: 33 malhas, 53 mil triângulos no pior
- **não** · o olho de dentro: a mediana a 3.4 m do ombro, o chão visto 42% no PC e 26% no celular, o verificador 0/1506 [metropole]
- **não** · quem entra pela porta: num dia: 35 entradas e 35 saídas em 1 prédio(s); chamados por outro sistema, à parte: «eat» 1×; no desenho 1 entradas e 2 saídas, 0 aos saltos; #12390: desenhado dentro de um móvel de grande_palacio#15381 (12.17, 29.95; no caminho door-out) · #23081: desenhado dentro de um móvel de grande_palacio#15381 (18.20, 6.18; no caminho door-out) · #23081: desenhado dentro de um móvel de grande_palacio#15381 (18.24, 6.37; no caminho door-out) [metropole]

### `palacio_colossal`

- passa · a planta: 72 plantas, 2 degrau(s)
- passa · o corredor de 1 m: 100% das 372 peças e escadas do cômodo principal
- passa · o espaço por lugar: 9.6 m² por lugar (o menor 2.2), 20% do chão tomado
- **não** · a mobília: 12 peças por 100 m² (a menor 9)
- passa · cresce com o degrau: romano: 27 → 205 lugares
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 12 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 76 de 406 linhas da lista (povo × degrau); faltam — acusado/ouvir|esperar; arauto/arauto; astronomo/observar; comandante/consultar (e mais 31); de fora, à espera de um material sem fonte: medico/curar (ervas), escriba|secretario/escrever@conselho (tinta), governante/selar (tinta), comandante/consultar (tinta), escriba|arquivista/arquivar (tinta), escriba/escrever@escritorio (tinta), astronomo/observar (tinta), escriba|secretario/escrever@audiencia (tinta), mensageiro/entregar (tinta)
- **não** · os móveis modelados: 90% de 861 peças — mesa-escriba; armeiro; cofre; catre; fonte (e mais 1)
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 46 ms, a mais cara 162 ms (numa máquina ocupada, 1.3 vezes mais lenta: descontado pela planta de referência)
- — · a decoração com causa: nenhum em metropole, mega, vitrine
- — · a luz com causa: nenhum em metropole, mega, vitrine
- — · a luz não vaza: nenhum em metropole, mega, vitrine
- — · o custo do desenho: nenhum em metropole, mega, vitrine
- — · o olho de dentro: nenhum em metropole, mega, vitrine
- — · quem entra pela porta: nenhum em metropole, vitrine, mega

### `feira`

- passa · a planta: 36 plantas, 1 degrau(s)
- **não** · o corredor de 1 m: 0% das 546 peças e escadas do cômodo principal — banca
- passa · o espaço por lugar: 8.6 m² por lugar (o menor 7.7), 15% do chão tomado
- **não** · a mobília: 12 peças por 100 m² (a menor 6)
- — · cresce com o degrau: um degrau só (16 lugares)
- passa · os arranjos: 6 diferentes de 6 no pior; 0 de 6 grupos com um par igual
- passa · o assento na peça: todos na peça
- **não** · os postos: 5 de 54 linhas da lista (povo × degrau); faltam — cambista/trocar; caravaneiro/descarregar; cozinheiro/vender; fiscal/medir (e mais 5)
- **não** · os móveis modelados: 0% de 88 peças — banca
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 3 ms, a mais cara 7 ms (numa máquina ocupada, 1.6 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- — · o olho de dentro: nenhum cômodo coberto em que o corpo caiba
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `teatro`

- passa · a planta: 144 plantas, 4 degrau(s)
- **não** · o corredor de 1 m: 65% das 1086 peças e escadas do cômodo principal — escada (o pé); cena; lar; banco (e mais 1)
- **não** · o espaço por lugar: 7.3 m² por lugar (o menor 1.1), 9% do chão tomado — asteca 12 m: 52% do chão tomado
- **não** · a mobília: 18 peças por 100 m² (a menor 0)
- passa · cresce com o degrau: romano: 18 → 317 → 432 → 819 lugares
- **não** · os arranjos: 1 diferentes de 6 no pior; 22 de 24 grupos com um par igual — romano 12 m: 1 de 6; grego 12 m: 1 de 6 (e mais 20)
- passa · o assento na peça: todos na peça
- **não** · os postos: 45 de 116 linhas da lista (povo × degrau); faltam — apostador/apostar; atleta/esperar; ator/vestir; bestiario/soltar (e mais 4); de fora, à espera de um material sem fonte: medico/curar (ervas)
- **não** · os móveis modelados: 96% de 486 peças — cabide; trono
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 21 ms, a mais cara 150 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 1 acesos (0 fontes), de dia 1 de 1 com céu ou fogo — teatro#20332 (grego, metropole): à noite o cômodo principal às escuras
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 3 malhas, 3 mil triângulos no pior
- — · o olho de dentro: nenhum cômodo coberto em que o corpo caiba
- **não** · quem entra pela porta: num dia: 114 entradas e 109 saídas em 4 prédio(s); chamados por outro sistema, à parte: «eat» 4×; no desenho não se olhou (já não passa); «atuar» entra sem andar pela porta (6×) · «teatro» entra sem andar pela porta (108×) · «atuar» sai sem andar pela porta (6×) · «teatro» sai sem andar pela porta (69×) [mega]

### `maravilha`

- passa · a planta: 108 plantas, 3 degrau(s)
- **não** · o corredor de 1 m: 98% das 932 peças e escadas do cômodo principal — escada (o pé); mesa
- **não** · o espaço por lugar: 7.3 m² por lugar (o menor 1.3), 0% do chão tomado — asteca 12 m: 1.3 m² por lugar
- **não** · a mobília: 13 peças por 100 m² (a menor 0)
- **não** · cresce com o degrau: romano: 20 → 809 → 1493 lugares — grego: 6 → 11 → 11; egipcio: 5 → 10 → 10 (e mais 2)
- **não** · os arranjos: 1 diferentes de 6 no pior; 17 de 18 grupos com um par igual — romano 12 m: 4 de 6; grego 12 m: 1 de 6 (e mais 15)
- passa · o assento na peça: todos na peça
- **não** · os postos: 22 de 48 linhas da lista (povo × degrau); faltam — apostador/apostar; bestiario/soltar; gladiador/esperar; governante/trono (e mais 4); de fora, à espera de um material sem fonte: medico/curar (ervas)
- **não** · os móveis modelados: 99% de 489 peças — trono
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 15 ms, a mais cara 282 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- **não** · a luz com causa: à noite 0 de 2 acesos (0 fontes), de dia 2 de 2 com céu ou fogo — maravilha#12061 (romano, metropole): à noite o cômodo principal às escuras; maravilha#13676 (egipcio, metropole): à noite o cômodo principal às escuras
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- — · o olho de dentro: nenhum cômodo coberto em que o corpo caiba
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]

### `monument`

- passa · a planta: 72 plantas, 2 degrau(s)
- — · o corredor de 1 m: nada que se use no cômodo principal
- **não** · o espaço por lugar: 12.2 m² por lugar (o menor 1.5), 0% do chão tomado — asteca 8 m: 1.5 m² por lugar
- **não** · a mobília: 0 peças por 100 m² (a menor 0)
- passa · cresce com o degrau: romano: 5 → 17 lugares
- **não** · os arranjos: 1 diferentes de 6 no pior; 12 de 12 grupos com um par igual — romano 8 m: 1 de 6; grego 8 m: 1 de 6 (e mais 10)
- passa · o assento na peça: todos na peça
- **não** · os postos: 24 de 54 linhas da lista (povo × degrau); faltam — escriba/gravar; guarda/vigiar; morto/jazer
- passa · os móveis modelados: 100% de 28 peças
- passa · a casca de longe: a mesma
- passa · o tempo da planta: mediana 2 ms, a mais cara 10 ms (numa máquina ocupada, 1.2 vezes mais lenta: descontado pela planta de referência)
- **não** · a decoração com causa: 0 coisas por 100 m², sem a regra do uso [metropole]
- passa · a luz com causa: à noite 3 de 3 acesos (0 fontes), de dia 3 de 3 com céu ou fogo
- — · a luz não vaza: nenhuma chama na planta, ou um prédio aberto
- passa · o custo do desenho: 0 malhas, 0 mil triângulos no pior
- — · o olho de dentro: nenhum cômodo coberto em que o corpo caiba
- **não** · quem entra pela porta: ninguém — num dia: 0 entradas e 0 saídas em 0 prédio(s); no desenho 0 entradas e 0 saídas, 0 aos saltos [metropole]
