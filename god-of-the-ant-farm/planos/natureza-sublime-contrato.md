# A natureza sublime — o contrato da equipe (o patch N)

O plano para o dono é o [`natureza-sublime.md`](natureza-sublime.md) (a máxima, as cenas, as decisões que são dele). Este arquivo é o
contrato das frentes que constroem: quem faz o quê, quem é dono de cada arquivo, as portas entre elas com as assinaturas, o orçamento
somado, o que muda o mundo e como se mede, as provas, os números reservados, as fotos e os riscos.

**Leia antes de começar:** o `CLAUDE.md` da raiz (o protocolo e as fundações valem para cada linha), o `NATUREZA.md` (o contrato da
primeira atualização da natureza: as fontes puras, as portas do §8, 8b e 8c), o plano do dono inteiro e o `arte/BIBLIA.md`.

**De onde veio:** sete estudos (vento, céu, mar, rios e cavernas, mata, terra, fogo) e duas críticas (engenharia e direção de arte).
Onde o estudo e a crítica divergiam, **vale a crítica**, e o que está aqui já é o resultado. As linhas citadas são do código de 23/12/2026.
**Todo custo em milissegundos é estimativa**: nada foi medido numa placa de vídeo. O primeiro trabalho é medir (F8, onda 0).

## 1. As leis do patch

1. **Um dono por verdade.** O vento é do `G.Vento`; a altura da água, do `G.Agua.alturaEm` (que pergunta ao `G.Mar` ou à face do rio); a
   secura, do `G.Nature.secura`; as marcas no chão, do `G.Marcas3D`; o chão desenhado, do `G.Space.drawY`; a luz, o ar e o olho, do céu.
   Ninguém refaz a conta de outro.
2. **Um dono por arquivo.** Quem precisa de uma linha no arquivo de outro pede a porta; não edita.
3. **Uma conta, duas línguas.** O que o JavaScript e o sombreador respondem (o vento, a onda) sai dos **mesmos números**, no molde do
   `Ag.waveY` / `Ag.waveGLSL` (`js/agua.js:284-300`), e uma prova em Node compara as duas em mil pontos.
4. **O que só se vê não escreve no mundo**, não tira do `G.R` e não guarda memória que dependa de quando a vista olhou. Memória de dias
   (o mar, a secura) é do mundo, escrita no passo, no save.
5. **O mundo só lê o que é do mundo.** O abrigo fino do vento, a copa, o telhado e o relevo desenhado são só do desenho (regras 169, 176
   e 182 continuam). O vento do mundo lê a altura do chão, as árvores vivas da casa e o tempo.
6. **Nada vem do nada.** Um raio só onde o mundo o fez cair; um incêndio só de uma causa do mundo; um feixe de luz só com o que o mostre.
7. **Um relógio só** para tudo o que se vê e ondula: `G.Realm.U.time` (`js/realm3d.js:774`), que para com a pausa. O que anda com a força
   do vento **integra um caminho**; nunca multiplica o relógio pela força (é o defeito de hoje: `js/grass3d.js:99-100`,
   `js/mata3d.js:202-203`, `js/arvore3d.js:39,180,202`, `js/body3d.js:148-149`, `js/render.js:2396`).
8. **Toda memória do tempo em fração do dia**, por uma porta só (`G.Estacao.dura`): o calendário faz do dia uma estação.
9. **Cada peça grande tem o seu interruptor** (`G.Medidor.liga(nome, 0|1)`): desligada, volta a imagem de antes.
10. **Cada peça diz o que se vê na Média**, onde não há pós-processamento (`ao: 0, bloom: 0`, `js/realm3d.js:41-46`), antes de ser aceita.
11. **Todo sombreador novo é fotografado na Alta e na Ultra** com o console limpo: o `e11` do encarna só compila a Leve e a Média
    (T-1840), e o navegador das provas não tem placa (T-1560).
12. Nada de WebGPU, WASM, código ou arte com licença fechada. Arte: o nosso Blender e o que é CC0 (Poly Haven, ambientCG), com a linha no
    `arte/LICENCAS.md`. **Worker** não é garantido na página publicada: tudo funciona pela fila; o Worker só acelera onde existir.

## 2. As frentes

| Frente | Nome | O que entrega |
|---|---|---|
| **F1** | O vento e a física | o conserto da rajada, `G.Vento`, o abrigo, os sopros, os toldos, as bandeiras, as velas, as cordas, o casco que boia; herda `G.Fisica` e `G.Pano3D` do patch G |
| **F2** | O céu, o ar e a tempestade | o céu físico, as nuvens, a sombra delas, a marcha única do ar, o olho, a chuva, o raio, a noite, a frente do tempo |
| **F3** | O mar e a praia | a memória do mar, a onda, a malha, a cor, a espuma, a costa, a areia molhada, o olho debaixo d'água, **a vista do convés** |
| **F4** | A mata, o capim e a paleta | a árvore crescida, as distâncias, a copa, o chão da mata, o campo de capim, `G.Paleta` |
| **F5** | A terra | a erosão, o chão, o relevo pequeno, as marcas, a rocha, **a falésia inteira**, o horizonte, areia e neve, o fundo do mar, **o gerador** |
| **F6** | Os rios e as cavernas | duas mãos: **6a** o rio, a cachoeira, a água no chão; **6b** as cavernas por dentro, a entrada do corpo, a gruta azul |
| **F7** | O fogo e a secura | a lei do fogo, a secura, a frente, a fumaça, as brasas, a terra preta; **os bichos e as pessoas** diante do fogo e do temporal |
| **F8** | As portas, as medidas e a costura | o medidor, a fila, os limites, a pilha, a estação, **a mistura do som**, **a vista do deus**, as fotos, o pacote do mundo |

**Decisões de fronteira** (as disputas dos estudos, resolvidas):

- **A água que cai é do céu; a água no chão é do rio.** A F2 dá as gotas, o respingo, o telhado que protege e a goteira, e responde
  dois números: quanto chove aqui e se este ponto está coberto. A F6 dá a poça, a enxurrada e o brilho do molhado.
- **A falésia tem uma dona só, a F5**: a beira, o vento que sobe (lido da F1), a pedra molhada até o borrifo (lido da F3), o capim deitado.
- **O fundo do mar é da F5** (`G.Geo.fundoMar`), entregue **antes** de qualquer onda acima de 50 cm: o mar do mundo tem no máximo 2,55 m,
  e a onda mostraria o chão.
- **O olho debaixo d'água é da F3.** O corpo que mergulha com fôlego é do Patch 26, que já o tem no roteiro; a F6 deixa pronta a forma da
  passagem alagada e **não** a abre. A gruta azul se entra com a cabeça de fora.
- **O convés e os navios:** o casco, a vela e as cordas de cada povo são da **F1** (a peça que boia, o pano e a corda já são dela): o navio
  de hoje (`js/fx3d.js:178-200, 499-640`: um casco só para todos, um convés de caixa, um mastro de cilindro) não pode ficar ao lado de um
  mar assim. A cena do convés — o olho a 1,9 m sobre as tábuas de um navio do mundo, em alto-mar, e o filme de 40 s — é da **F3**. Andar no
  convés é dos Patches 35 e 36 (`navios.md`): a forma já diz onde ficam as tábuas em que se pisa, e ninguém as usa ainda.
- **Os bichos na tempestade:** a crina, a cauda e o pelo já vêm soltos do patch G e leem o `G.Vento` da F1 (só se vê); dar as costas ao vento, calar e
  voltar à terra são da F7 (o mundo).
- **O que passou para o patch G** (23/12/2026, D-1195, [`gente-e-bichos-contrato.md`](gente-e-bichos-contrato.md) §2), porque ele entra antes e
  esculpe os corpos em que o vento sopra: o pano do `body3d.js` e do `people3d.js`, a cauda e a crina do `fauna-anim.js`, o `anim-porte.js`,
  os cabelos (D-1316), as crinas (D-1317) e a parada da folha dos cabelos. O `js/fisica.js` e o `js/pano3d.js` nascem lá com as assinaturas da
  §4.8, e a F1 os herda e só troca o vento de hoje pelo `G.Vento`; o `js/medidor.js`, o `js/fila3d.js` e o `js/pilha3d.js` também nascem lá,
  com as assinaturas da F8. **Em cena de cidade a natureza cede**: gente e bichos somam até 4,5 ms na Alta e 9 na Ultra.

## 3. Quem é dono de cada arquivo

| Dono | Arquivos novos | Arquivos de hoje |
|---|---|---|
| **F1** | `js/vento.js`, `js/vento3d.js`; `js/navio-forma.js` (pura), `js/navio3d.js`, `js/naviomesh.js` (só os enfeites) | `js/fisica.js`, `js/pano3d.js` (feitos no patch G), os navios do `fx3d.js` (o casco, a vela, o `shipRide`) |
| **F2** | `js/ceu-ar.js`, `js/ceu-ar-tab.js`, `js/ceu-tempo.js`, `js/nuvem3d.js`, `js/ar3d.js`, `js/raio3d.js`, `js/chuva3d.js` | **`ceu.js`, `ceu3d.js`, `post3d.js`, `sky.js`**, a chuva e o raio do `fx3d.js` / `fx.js`, `updateWeather` do `nature.js`, `events.js` (o tempo) |
| **F3** | `js/mar.js`, `js/mar3d.js`, `js/praia3d.js`, `js/praiamesh.js` | `sea.js` (só leituras), a esteira do `fx3d.js`; o mar sai do `agua3d.js` para o `mar3d.js` |
| **F4** | `js/arvore-cresce.js`, `arvore-especies.js`, `arvore-retrato.js`, `arvore-vento.js`, `copas3d.js`, `chao-mata3d.js`, `flores3d.js`, `paleta.js`, `mata-tex-*.js` | `mata.js`, `mata3d.js`, `arvore3d.js`, `grass3d.js`, `planta-formas.js`, as cores do `biomes.js` |
| **F5** | `js/geo-micro.js`, `erosao3d.js`, `chao3d.js`, `rocha3d.js`, `serra3d.js`, `areia3d.js`, `espalha3d.js`, `marcas3d.js`, `vistas.js`, `relief-formas.js`, `tex3d-chao-*.js`, `rochamesh-*.js` | **`ground3d.js`**, `geo.js`, `geo3d.js`, o `drawY` do `space.js`, `relief.js`, o terreno do `world.js` |
| **F6** | `js/aguaviva3d.js`, `js/queda3d.js`; `js/gruta.js`, `js/gruta3d.js`, `js/morcego3d.js`, `js/grutamesh.js` | **`agua.js`, `agua3d.js`**, `caves.js`, `cave-art.js`; a corrente no `avatar.js` |
| **F7** | `js/fogo.js`, `js/fumaca3d.js` | `fogo3d.js`, o fogo do `nature.js` e do `fx3d.js`, o `S.veg` do `animals.js`, `runFire` do `villagers.js`, `fauna-meio.js` |
| **F8** | `js/estacao.js`, `js/porque.js` | `js/medidor.js`, `js/fila3d.js`, `js/pilha3d.js` (feitos no patch G), **`realm3d.js`**, `audio.js`, `audio-src.js`, `render.js` e `art.js` (a natureza vista de cima), `qa/visual/natureza.js` |

- **Os quatro arquivos em disputa** — `ceu3d.js`, `ground3d.js`, `realm3d.js`, `fx3d.js`. Os três primeiros têm um dono só (em negrito); no
  `fx3d.js` cada um **tira o seu trecho para o seu arquivo** e deixa uma linha que o chama; a F8 confere o que sobra.
- **`nature.js`** tem dois trechos: o tempo (F2) e o fogo (F7). As duas mãos nunca abertas ao mesmo tempo.
- **`space.js` e o relevo que os pés sentem** (`drawY`) são feitos por **uma pessoa sozinha**, sem outra frente aberta em `people3d.js`,
  `avatar.js`, `grass3d.js`, `mata3d.js`, `arvore3d.js`, `fx3d.js`, `things3d.js` e `cam3d.js` naquele momento.
- **`index.html`, `qa/guard.js`, `qa/AUDIT.md`, `qa/README.md`**: cada frente só abaixo da sua marca (`N-F1` … `N-F8`). `qa/qa.js` só pelo
  `qa/junta-inv.js`. `CLAUDE.md` e `worlds/`: só o supervisor.
- **Os pacotes de arte** (`mata-tex-*`, `tex3d-chao-*`, `rochamesh-*`, `grutamesh`, `praiamesh`) **nunca pelo `index.html`** (o molde das
  regras 320 e 510): vêm em segundo plano, por lugar, e até chegarem desenha o de hoje.

## 4. As portas (as assinaturas são o contrato)

Quem é dono pode acrescentar, nunca tirar nem mudar o sentido. **Na onda 0 toda porta existe, vazia e provada** (devolve o valor de hoje);
depois cada frente enche a sua. `X, Z` em metros (o quadro do 3D); `x, y` em casas; `i` o índice da casa; `t` o `G.Realm.U.time`.

### 4.1 O vento — a primeira porta de todas (F1)

```js
// js/vento.js — puro; roda em Node; não lê three.js nem relógio de parede
G.Vento.U10(windS)                    // m/s a 10 m, em terra: 16 * Math.pow(windS, 1.2)  → 0,3: 3,8 · 0,45: 6,1 · 0,95: 15
G.Vento.MAR                           // 1.35: o mesmo vento sobre água aberta            → 5,1 · 8,2 · 20,3
G.Vento.CLIMA                         // { calmo, seca, chuva, tempestade: { base, golpe, inconstancia, brisaDia, brisaNoite } }
G.Vento.novo()                        // → st = { a, u, dx, dz, f1, f2, f3 }: rumo, força, o caminho já andado e as três fases
G.Vento.passo(st, tempo, dt)          // anda o estado (só o realm3d.js chama, uma vez por quadro); tempo = S.weather
G.Vento.at(X, Y, Z, st, out)          // → out = { x, z, v, frente, turb }: m/s em x e z; v o módulo; frente 0..1; turb 0..1
G.Vento.medio(X, Z, st, out)          // o mesmo sem a rajada, com o abrigo e a pista de água aberta (as ondas, as dunas, a nuvem baixa)
G.Vento.chega(X, Z, st)               // → { s, x, z }: em quantos segundos a próxima frente alcança o ponto, e de que lado
G.Vento.sopro({ X, Z, raio, forca, rumo, tipo, vida }) // tipo: 'jato' | 'roda' | 'puxao' | 'anel'; no máximo 24 vivos; só se vê
G.Vento.mundo(x, y)                   // DO MUNDO: → { x, y, s } só do S.weather, da altura do chão e das árvores vivas; sem rajada
```
```glsl
// a gêmea, escrita por G.Vento.glsl() com os mesmos números (o quadro perto do olho; fora dele, a conta direta)
uniform vec4 vtRumo;   // cos, sin, força U10 (m/s), o relógio parado na pausa
uniform vec4 vtFase;   // dx, dz (o caminho andado, m), f1, f2
uniform sampler2D vtQuadro; // 128² RGBA16F, 1 m por ponto em volta do olho: x, z (m/s), frente, turb — lida no vértice
vec4 vtAt(vec3 p);     // → xy = velocidade em x e z (m/s), z = frente 0..1, w = turb 0..1
```
- O perfil com a altura: `v(y) = v10 · (y/10)^α`, com α 0,11 no mar, 0,16 no campo, 0,30 na mata e na cidade.
- A rajada é um ladrilho de 256² lido em ≈ 160 m e ≈ 42 m, com a frente mais viva que a cauda; **nunca corre a mais de 1,3 vez o vento**.
- O abrigo: um mapa N² RGBA8 (força 0..2, desvio ±40°, turbulência, aspereza), 14 passos até 160 m, refeito quando o rumo muda 6°, os dois
  últimos misturados em 2 s. Sombra funda a ≈ 4 alturas do obstáculo, 20 % de perda ainda a 20 alturas.
- `G.Ceu.wind()` (`js/ceu.js:240`) continua a dar `{ a, x, y, s, k }`, o vento do mundo sentido pelos bichos; quem **desenha** passa ao
  `G.Vento`.

### 4.2 A onda e a altura da água (F3 dona da onda; F6 dona da pergunta)

```js
// js/mar.js — puro
G.Mar.estado()                        // → { hs, tp, rumo, swell: [{ hs, tp, rumo, nasceu }], causa: 'ondulação de sul, da tempestade de ontem' }
G.Mar.anda(S, dt)                     // DO MUNDO: anda o S.mar pelo relógio lento (só o passo chama)
G.Mar.height(X, Z, t)                 // → m acima do nível do mar do mundo: a mesma que se vê
G.Mar.normal(X, Z, t, out)            // → out = { x, y, z } unitária
G.Mar.vel(X, Z, t, out)               // → out = { x, y, z } m/s da água na face
G.Mar.abrigo(x, y, rumo)              // → 0..1: quanto da onda daquele rumo chega ali (oito rumos prontos, os dois vizinhos misturados)
G.Mar.corrente(x, y)                  // → { x, z, v } m/s, com a maré e o vento (0,1 a 0,4; até 1,2 num estreito)
G.Mar.mare()                          // → { y, sobe }: o nível desenhado da maré, da Sea.shift (js/sea.js:245)
G.Mar.eventos(X, Z, raio, t0, t1)     // → [{ X, Z, t, h, jeito: 'desliza' | 'mergulha' | 'bate', n }]: as ondas que quebram perto
G.Mar.lamina(X, Z, t)                 // → { y, borda, espuma } da água que sobe a areia
// js/agua.js — a única pergunta de quem boia, nada ou pousa
G.Agua.alturaEm(X, Z, t)              // → { y, tipo: 'mar' | 'praia' | 'foz' | 'rio' | 'lago' | null, k }: k a mistura na foz (mar 1, rio 0)
```
```glsl
// a gêmea, por G.Mar.glsl(): os dois retratos (15 por segundo) já misturados numa passada, lidos com 4 leituras por curva, 8 por ponto
vec3 marAt(vec2 p);                   // → o deslocamento do ponto da malha: x, altura, z (m), já com o abrigo e o teto do lugar
vec4 marPele(vec2 p);                 // → normal.xz da onda fina, a espuma, a crista (só a luz; o JavaScript não a conhece)
```
- As grades do JavaScript: 128² em 620 m e 64² em 113 m, a transformada **partida em quatro fatias, uma por quadro** (o pico de 5,7 ms do
  estudo não cabe num quadro); máquina lenta, 64² a 10 por segundo.
- **O teto antigo de 15 cm** vale a menos de 60 m de cais, ponte e vau, com a transição ali, e em todo rio e lago (`Ag.WAVE.cap`, `:287`).
- `Ag.waveY` / `waveGLSL` ficam para o rio e o lago; no mar perguntam ao `G.Mar`. **A regra 183 é reescrita** («uma conta só por lugar: o
  mar do `G.Mar`, o rio do `G.Agua`; o sombreador e o JavaScript dos mesmos números»), nunca apagada.
- Alturas: calma 0,5–0,7 m · seca 1,2–1,6 · tempestade 4–5 (período 9 a 11 s) · uma vaga de 8 m só a mais de 150 m de um casco e da costa.

### 4.3 O céu, o ar, a chuva e o raio (F2)

```js
G.Ceu.light(t, tempo, nNuvens, botoes, L) // a de hoje, com os mesmos nomes; os números saem do ar; o meio-dia a ±5 % do de hoje
G.Ceu.tempo(x, y)                     // → { cobre, tipo, base, topo, chuva }: o mapa do tempo naquele lugar (puro)
G.Ceu.chuva(x, y)                     // → 0..1: quanto cai agora ali (as chuvas pequenas têm lugar desde já; a tempestade, na onda 5)
G.Ceu.frente(S, x, y)                 // → { ato: 0..6, d, chuva, rajada, rumo, s }: d os metros até a parede (< 0: já passou), s os segundos
G.Ceu.olho(escuro)                    // quem está num lugar escuro diz quanto (0..1); o olho é um só: 4 s para o escuro, 1,5 para a luz
G.Ceu3D.panorama                      // { tex, ver }: o céu com as nuvens, 256² (512² na Média) — o mar, as poças, os metais
G.Chuva3D.teto(X, Z)                  // → Y da primeira coisa que a gota encontra; G.Chuva3D.coberto(X, Y, Z) → true | false
G.Raio3D.agora                        // null | { X, Y, Z, k, idade }: o clarão vivo (nunca mais de três por segundo)
G.Ar3D.fonte(nome, { glsl, uniforms, caixa, prio }) // quem põe algo no ar: a marcha é uma só, em meia resolução
```
```glsl
// peças que todo material aceso ganha do ceu3d.js (abertas vazias na onda 0; ninguém mais edita o arquivo)
float gxNuvem(vec3 p);                // F2: a parte do sol que a nuvem deixa passar (no lugar do gxCloud de hoje, dentro do gxLightAt)
vec4  gxAr(vec3 p);                   // F2: rgb a luz do ar até o ponto, a o que passa (no lugar da conta do GXHAZE)
float gxNeblina(vec3 p);              // F2: a densidade da névoa com causa
float gxChuva(vec3 p);                // F2: a chuva que chega ao ponto, já com o telhado e a copa
vec3  gxClarao(vec3 p, vec3 n);       // F2: a luz do raio, com direção
vec4  gxCopa(vec3 p);                 // F4 enche: x o sol que atravessa, y a base e z o alto das copas (m), w o balanço
vec3  gxFogo(vec3 p, vec3 n);         // F7 enche: a claridade do incêndio
vec4  gxMarca(vec2 xz);               // F5 enche: x fundura da pegada, y capim deitado, z molhado da onda, w espuma
uniform float gxOlho;                 // F2: a abertura do olho
// uma fonte da marcha do ar: void NOME(vec3 p, inout float dens, inout vec3 emite, inout vec3 cor)
```

### 4.4 A mata e a paleta (F4)

```js
G.Paleta.de(i)                        // → 14 papéis: { copa, copaLuz, folhaNova, casca, cascaMolhada, capim, capimSeco, terra, areia, rocha,
                                      //   musgo, flor, fruto, sombra }: cor linear [r, g, b], já misturada entre biomas. SÓ a cor da coisa:
                                      //   a hora é da luz do céu (nada de tingir duas vezes)
G.Paleta.ano(i)                       // → { folha, broto, tinta, flor, fruto, palha, neve }: 0..1, da linha da estação
G.Mata.tree(t)                        // a de hoje: a medida da árvore é dela; o tronco duro não muda quando a árvore desenhada cresce
G.Arvore3D.anchor / perchY            // as de hoje, lendo os pontos do modelo crescido; + G.Arvore3D.galhos(t) → [{ X, Y, Z, r }]
G.Copas3D.luz(X, Y, Z)                // → 0..1: o mesmo que o gxCopa(p).x
```

### 4.5 A terra (F5)

```js
G.Space.drawY(x, y)                   // → m: a altura do chão DESENHADO = Sp.footAt + o relevo pequeno (≤ 0,12 m; começa em 0,05); zero em
                                      //   rua, porta, prédio, cais, margem e ponte. Todo pé, tronco, coisa e câmera assenta nela
G.Geo.crista(x, y) / G.Geo.sulco(x, y)// → { k: -1..1, dx, dy }: com o rumo da descida
G.Geo.neve(x, y) / G.Geo.seco(x, y)   // → m de neve / 0..1 (o seco lê o G.Nature.secura)
G.Geo.talus(x, y)                     // → { k, bloco }: o cascalho ao pé de uma face
G.Geo.fundoMar(X, Z)                  // → m abaixo do nível: o fundo desenhado, até ≈ 30 m a 200 m da costa; no raso, o do mundo
G.Geo.vistas()                        // → [{ x, y, alvo: [x, y], hora, nota, porque }]: os mirantes, alcançáveis a pé
G.Marcas3D.carimba({ X, Z, ry, forma, fundo, capim, molha, espuma }) // forma: 'pe' | 'casco' | 'pata' | 'roda' | 'casco-barco' | 'lamina'
G.Marcas3D.le(X, Z)                   // → { fundo, capim, molha, espuma }; dura: a areia até a onda, a neve até nevar, o capim 20 a 60 s
G.Espalha.peca(nome, { geo, de, dens, dono }) // o espalhador único de folhas, seixos e pedras; dens(i) → 0..1
```

### 4.6 Os rios e as cavernas (F6)

```js
G.Agua.faceAt(X, Z)                   // → Y da face alisada do rio (nunca abaixo do leito; em cais e ponte, a do mundo)
G.Agua.leitoFino(X, Z)                // → m sobre o leito do mundo; zero nos nós do mundo
G.Agua.cheia(i)                       // → -1..1: seco, normal, cheio (−20 a +15 cm; só se vê)
G.Agua.margem(X, Z)                   // → { tipo: 'junco' | 'lama' | 'seixo' | 'rocha' | 'grama', k }
G.Agua.enxurrada(X, Z)                // → { q, x, z }: a chuva que escorre
G.AguaViva.empurra(X, Z, raio, vx, vz, forca) // só na Ultra, até 30 m, no rio e no lago; nunca no mar; teto de 20 cm
// js/gruta.js — puro, da semente, DO MUNDO desde o primeiro dia: os pés e o desenho leem a mesma forma
G.Gruta.de(cid)                       // → { rocha, saloes, galerias, bocas, fendas, agua }
G.Gruta.chao(cid, X, Z) / teto(cid, X, Z) / luz(cid, X, Y, Z) / eco(cid, X, Z)
G.Caves.entra(v, cv, boca) / sai(v)   // as mesmas para as pessoas e para o corpo; G.Caves.discover(f, cv, v)
```

### 4.7 O fogo e a secura (F7)

```js
G.Nature.secura(i)                    // DO MUNDO → 0..1, por quadra de 8×8 casas. Antes da onda 5, a mesma função sobre S.wet e a seca de hoje
G.Fogo.idade(x, y)                    // → s desde que o fogo chegou (negativo: quanto falta); do S.fireT e do S.burnt de hoje
G.Fogo.focos()                        // → até 24 { X, Y, Z, k, chave }: a luz e o som; G.Fogo.colunas() → até 4 colunas de fumaça
G.Fogo.fumaca(p, d)                   // → 0..1 entre o ponto e a direção (o sol vermelho); G.Fogo.sopro(X, Z) → o ar que ele puxa
G.Fogo.risco(x, y, s)                 // DO MUNDO → null | segundos até a frente chegar
```

### 4.8 A física (feita no patch G com estas assinaturas; a F1 a herda)

```js
G.Fisica.pano({ nu, nv, w, h, presos, peso, dureza })  // → P: P.p (Float32Array x, y, z), P.passo(dt, vento, capsulas), P.dorme
G.Fisica.corda({ n, comp, presos, peso })  G.Fisica.corpo({ X, Y, Z, peso, vela, vida })
G.Fisica.boia(casco, onda, dt, estado)     // casco: 12 pontos { x, y, z, vol } e a massa; onda = (X, Z) => G.Agua.alturaEm(X, Z, t);
                                           // estado = { y, vy, pitch, roll, … }. É a peça que os Patches 26, 35 e 36 levam
G.Fisica.TETO                              // ms por QUADRO: { baixa: 0, media: 0.5, alta: 1.5, ultra: 2.5 }
G.Pano3D.pede({ cantos, presos, cor, pano, peso, porque }) // → { grupo, larga() }: escolhe sozinha entre a física e o balanço barato
```
Passos de 1/60 partidos em 4 a 8, no máximo três por quadro (um só, quando o quadro atrasa); ligações longas que não deixam esticar: **até
6 % na capa do corpo, 12 % nas outras**. Sentado, deitado ou longe: o pano de hoje. Ensaio: `…/scratchpad/natureza/vento/xpbd.js`, `opt.js`.

**Os navios** (o ensaio é o do convés, `…/scratchpad/natureza/prova/navio.js`: um casco de tábuas sobrepostas de 32 mil triângulos, feito só por contas):
```js
G.NavioForma.de(tipo, povo, materiais)     // pura → { L, B, D, balizas, tabuas, conves: [polígonos em que se pisa], mastros, remos, proa, popa,
                                           //   volume: 12 pontos para a Fisica.boia }: o casco nasce das balizas, como na vida; tipo é o do
                                           //   mundo (pesca, canoa, jangada, explorador, mercante, guerra, transporte), nunca um tipo novo
G.Navio3D.pede(s)                          // o navio do mundo `s` (só lê: s.crew, a carga, a vela pelo rumo e pelo vento) → o grupo que boia
```
Casco ≤ 14 mil triângulos de perto (até 40 m), 1.500 ao longe, uma figura além de 400 m; a vela e os cabos pela `G.Fisica`; o interior do
casco tapa a água (uma tampa que só escreve a profundidade); a esteira e a espuma da proa são da F3 (`mar3d.js`). Os materiais são os que o povo
tem (`G.Origem.matOK`: o esporão de bronze, a vela de lã ou de linho). Só os enfeites (a cabeça da proa, a popa em flor, o esporão) vêm do
Blender: ≤ 1 MB.

### 4.9 As medidas, a fila, a pilha, a estação e a causa (F8)

```js
G.Medidor.abre(nome) / fecha(nome)    // o tempo da placa por passada (EXT_disjoint_timer_query_webgl2); quadro() → { nome: ms }
G.Medidor.liga(nome, k)               // o interruptor de cada peça; G.Medidor.freio: baixa a escala da imagem antes de travar
G.Fila.pede(nome, { prio, perto, passo }) // passo(ms) → true quando acabou; 2 ms por quadro para TODOS; perto e à vista primeiro
G.Pilha3D.camada(nome)                // → a camada da imagem em pilha em volta do olho (512² RGBA8): copa (128 m), marcas (51 m), fogo
                                      //   (128 m), teto da chuva (64 m, a altura em dois canais)
G.Estacao.n(nome, x, y)               // → o número de agora: 'sol', 'ar', 'umidade', 'cobertura', 'base', 'vento', 'golpe', 'secura',
                                      //   'chuva', 'agua', 'cheia', 'folha', 'neve'. Hoje uma linha só ('hoje'); o calendário põe quatro
G.Estacao.dura(nome)                  // → s do mundo: 'ondulacao', 'secura', 'queimado', 'cheia', 'molhado' (em fração do dia)
G.Porque.diz(nome, fn)                // fn(v) → null | { texto, k }: a causa que a pessoa poderia saber; a tela lê pelo G.Possess.knows.where
G.Audio.natureza(nome, fn)            // fn(ouvido) → [{ som, X, Z, k, t }]: pura; a F8 mistura (e segura o silêncio do 2.º ato)
```

## 5. O limite que quebra tudo: 16 imagens por material

No Windows, o navegador costuma dar **16 imagens lidas por fragmento**. O chão já lê 15 (`uMap, uDet, uFMap, uCN, uGeo, uStrata, uTex3`, o
molhado e mais 7 do `ceu3d.js`); com a sombra do sol, 16; com a sombra das chamas, 17 na Alta e 18 na Ultra. O material que passa fica
preto. **É a primeira obra do patch**, antes de qualquer beleza:

1. Medir num PC com Windows se a Alta e a Ultra de hoje já passam (o compilador pode descartar alguma).
2. O chão, a água, a mata e o relevo sem os volumes de dentro (`GX_NOVOL`, `js/ceu3d.js:285`, como o material da cidade): **−2**. Perto de
   um interior aberto, a outra versão do material.
3. As duas luzes das chamas numa imagem de duas camadas: **−1**. A sombra das chamas de dentro fora do chão e da água: **−1 ou −2**.
4. O ruído das nuvens lido uma vez (hoje `uCN` e `gxCloudN`): **−1**.
5. O que é novo em volta do olho entra como **camadas de uma imagem só** (`G.Pilha3D`): **+1** no total, em vez de 4 ou 5.
6. **O teto: 14 por material**, contado por uma regra em Node que lê os uniformes de cada material montado (regra 830). O `vtQuadro` é
   lido no vértice, que tem a sua própria conta; o total das duas fica em 28.

## 6. O orçamento do quadro (1080p, placa média; em ms; estimativas)

Para 60 quadros por segundo há 16,7; **paramos em 14**. A Alta de hoje gasta de 5 a 7, dos quais ≈ 2 (vegetação e ar) serão trocados.

| | Leve | Média | Alta, em terra | Alta, no mar | Ultra, em terra | Ultra, no mar |
|---|---|---|---|---|---|---|
| base (cidade, gente, sombra, acabamento) | a de hoje | a de hoje | 4,5 | 4,5 | 10 | 10 |
| céu, nuvens, ar e vento | +0,3 | +0,8 | 2 | 2 | 4,5 | 4,5 |
| vegetação (árvore, capim, chão da mata) | 0 | +0,8 | 3 | 1,5 | 6 | 4 |
| terra (chão, rocha, marcas, serras) | +0,1 | 0 | 1,5 | 1 | 3,5 | 3,5 |
| água (rio em terra, mar no mar) | +0,1 | +0,5 | 1,5 | 3 | 4 | 6 |
| a vaga do evento: tempestade **ou** incêndio | 0 | +0,4 | 1,5 | 1,5 | 3 | 3 |
| **soma** | **+0,5** | **+2,5** | **14** | **13,5** | **31** | **31** |

(Desde o patch G, a base da cidade traz a gente e os bichos novos: em cena de cidade a natureza cede, na Alta até ≈ 3,5 ms ao todo e na Ultra até ≈ 7 —
a tabela por cena é a §5.2 do contrato dele.)

- **A Ultra é para placa forte** (≈ 14 ms nela) e o menu diz isso. **Na Média vale o menor dos dois:** +2,5 ms ou +10 % (D-468).
- **A caverna:** na boca, com o mundo de fora recortado pela abertura (`portalCull`), 4 ms; lá dentro o de fora não é desenhado.
- **Dentro da linha do céu, na Alta:** céu 0,2 · nuvens 0,8 (1,5 na tempestade, o resto da vaga) · **a marcha do ar 1,0, para tudo**
  (neblina, luz, fumaça, frente de fogo perto, facho da caverna). Ultra: a marcha 2,0.
- **Processador, Alta:** física 1,5 + ondas 1,0 + escolha das árvores e luzes 1,0 = **3,5 ms**; e a fila única, **2 ms** para todos.
- **Imagens de precisão alta: 10 novas**, nem uma a mais — vento 1, céu 1, nuvens 2, ar e fumaça 2, sombra da nuvem 1, marcas 1, espuma 2.

| O teto da natureza | Alta | Ultra | A repartição |
|---|---|---|---|
| triângulos à vista | 0,9 milhão | 2 milhões | árvores 45 %, água 14 %, espalhador 13 %, terra 13 %, capim 12 %, resto 3 % |
| chamadas de desenho a mais | 90 | 140 | árvores 40, terra 15, mar 12, chuva e fogo 13, resto 10 (Alta) |
| o espalhador único | 120 mil | 300 mil | folhas, seixos, pedras, cascalho, conchas |
| memória na placa | 300 MB | 550 MB | ao ar livre saem as texturas altas dos interiores; na caverna, as das árvores |
| **arquivos** | **28 MB** | — | chão 9,5, rocha 6, mata 6, cavernas 4, praia 1, navios 1, resto 0,5 |

**O teto absoluto dos arquivos é 40 MB**, e passar de 28 pede as duas fotos que o justifiquem e o sim do dono. O jogo pesa hoje ≈ 125 MB
(88 de programa e arte).

**O que cede, nesta ordem:** (1) a profundidade falsa do chão só na Ultra e até 12 m; (2) dois materiais de chão por ponto; (3) um
espalhador; (4) uma marcha; (5) na Alta, uma grade fina de mar; (6) a árvore inteira só até 18 m; (7) metade das peças de penhasco; (8) a
água viva só na Ultra; (9) com fogo na tela, as nuvens perdem passos. **Na chuva forte o longe some a ≈ 300 m:** o capim distante, o
detalhe fino, as folhas soltas e parte dos panos se desligam.

**O corte, se faltar fôlego:** a água viva → a profundidade do chão → os seixos por toda parte → o gelo e a gruta azul → a física das
crinas.

## 7. As ondas

| Onda | F1 | F2 | F3 | F4 | F5 | F6 | F7 | F8 |
|---|---|---|---|---|---|---|---|---|
| **0** | o conserto | as portas do `ceu3d` | — | a folha da paleta | — | — | — | fotos, medidor, 14 imagens, fila, pilha |
| **1 A luz** ● | campo e abrigo | céu, nuvens, sombra, ar | `S.mar`, a altura | paleta; o carvalho começa | erosão, horizonte, `fundoMar` | 6b a forma | `G.Fogo` | sons do vento |
| **2 A paisagem** ● | o quadro, `boia` | noite, névoa | malha, cor, espuma, praia | **carvalho** → 12, capim | `drawY`, marcas, chão | 6a rio, cachoeira | fogos pequenos | som da praia |
| **3 A força** ● | os panos da cidade, **os navios** | chuva, raio, cortina | mar grande, **o filme do convés** | chão da mata | rocha, **a falésia** | 6a enxurrada, cheia | frente, fumaça, casa | som da tempestade |
| **4 Debaixo** ● | — | o olho na caverna | olho sob a água | — | areia, neve, mirantes | **6b a entrada** | terra preta | o eco |
| **5 O mundo** | `Vento.mundo` | **a frente que vem** | o mar regula a pesca | — | **o gerador** | a corrente no corpo | **a lei**, brasas, bichos | o pacote, as medidas |
| **6 A costura** ● | ajuste | a tempestade em 6 atos | — | a imagem quieta | — | a gruta azul | — | **a mistura, o deus, 20 fotos** |

● = publica.

- **A onda 0 não tem beleza nenhuma e não se pula.** Sem ela, sete partes viram sete jogos.
- **As paradas do dono:** a folha da paleta (seis terras por seis horas) antes de pintar qualquer coisa; **o carvalho** de ponta a ponta
  (três distâncias, sombra, vento, na cena mais cheia; se passar de 2 ms ou pular, muda-se o método antes das outras onze); o filme da
  madrugada na praia; o filme do convés. (A folha dos cabelos passou para o patch G.)
- **Antes da onda 5, a parede da tempestade não é desenhada:** a chuva da tempestade do mundo é um número só para o mapa inteiro
  (`js/nature.js:204-235`), e a gente se abrigaria antes de a parede chegar. Na onda 3, a cortina é a das chuvas pequenas (`S.clouds`),
  que já têm lugar.
- **A 6b anda sozinha desde a onda 1** (a forma se prova em Node) e entra quando estiver boa; não segura a publicação das outras.
- **O fogo que se vê vem antes da lei nova**, sobre a lei de hoje, lendo o `S.fireT` e o `S.burnt` que já existem.
- **A cada onda publicada**, a F8 entrega ao dono um filme na Ultra: ele testa pelo celular.

## 8. O que muda o mundo (cada linha com a sua medida)

**Um pacote só, na onda 5**, nesta ordem interna: o vento do mundo → a frente do tempo → a secura → a lei do fogo → o mar e a corrente →
os bichos → o gerador; e **só então se mede**. Os mundos prontos são gerados de novo **uma vez**, pelo supervisor (de preferência a mesma
vez do calendário). O save de antes abre sem nenhum campo novo e vive.

| A regra | Dona | O que muda | Como se mede |
|---|---|---|---|
| **o vento do lugar** | F1 | `G.Vento.mundo`: o morro e a mata pesam no vento que o fogo lê | a média no mapa a ±5 % do `S.weather`; det3 |
| **a frente que vem** | F2 | `S.weather.vem = { tipo: 'chuva' \| 'seca', rumo, em, forca, causa }`: 28 s do mundo de aviso, 20 para cruzar | `qa/tempestade.js`: 10 sementes × 100 dias; chuva, molhado, raios, casas queimadas, safra a ±10 % |
| **a causa da tempestade** | F2 | o calor e a umidade dos dias pesam na chance, com a mesma média | o número de tempestades por 100 dias a ±10 % |
| **a secura** | F7 | um número por quadra, no save; a trovoada seca | savana > 0,7 em três dias secos, selva não; dois loads iguais |
| **a lei do fogo** | F7 | `R = R0 · vento · encosta · secura · hora`, em passos fixos de 0,2 s; a rua não queima | ver abaixo |
| **o capim e a idade do fogo no save** | F7 | `S.veg` (o load de hoje o apaga: `js/animals.js:1947`) e a idade | det3 **antes** da lei; `qa/fauna.js` |
| **as brasas** | F7 | `S.brasas`, no máximo 8; podem cruzar um rio | chão úmido: nunca passam; o save com uma no ar cai no mesmo lugar |
| **o pasto depois do fogo** | F7 | volta × 1,5 na primeira parte | `qa/fauna.js` nas faixas de hoje |
| **quem foge e quem luta** | F7 | os flancos, o corte; o rebanho de costas para o vento, as gaivotas na terra | menos casas perdidas e não mais mortos, em 10 sementes; medo, meio, fauna, fome |
| **o mar regula** | F3 | a pesca e a partida esperam o mar deitar | 10 mundos × 40 anos: naufrágios, peixe e viagens a ±10 % |
| **a corrente no corpo** | F6 | quem nada deriva; sai do poço; nunca em cima de ponte | `qa/movimento.js`, um caso novo; o mundo sem corpo igual |
| **o gerador que compõe** | F5 | temas, praias de 20 a 40 m, bacias, planaltos, cânions, dunas, o salto de 20 a 30 m | 200 sementes nos tetos; 10 mundos × 40 anos a ±10 %; terra fértil a −2 % no máximo |
| **o passo contra a ventania** | F1 | no máximo 8 %, só no corpo, só na ventania forte; **entra desligado** | `qa/movimento.js`; decisão do dono |

**Fora do pacote:** o `S.mar` entra na onda 1 (**muda o save, não o mundo**: até a onda 5 nenhuma regra o lê; relógio lento, sem sorteio;
provas: `qa/salto-igual.js`, `qa/det3.js`), e a entrada nas cavernas na onda 4 (só acontece com o corpo; o mundo sem corpo é igual byte a
byte).

**A lei do fogo em números:** R0 capim 1,0 · arbusto 0,6 · folhas 0,3 · casa 0,12 · pedra 0,03. Vento `1 + 6,5·v·cos^1,5` (até 0,25
contra). Encosta `2^(graus/10)`. Noite × 0,45. **As metas:** um incêndio de 30 casas de chão ou mais a cada 6 a 10 dias num mapa de 160;
menos de 1,5 % da terra por dia em média; nenhum foco vivo depois de cinco dias; em 10 sementes × 40 anos, **no máximo 1,5 vez** as casas,
a mata e os mortos de hoje. O medidor roda **primeiro no jogo de antes**. Nada de teto inventado do tipo «para em 200 casas»: se queima
demais, a causa está errada.

**O gerador, por mundo:** ao menos uma planície de 40 × 40 casas, um planalto com beira de 12 m ou mais e uma bacia, medidos pela mesma
função em dez sementes; de 3 a 6 praias largas onde há mar; os começos e as docas iguais em número. As alturas não passam das de hoje (os
100 a 150 m ficam para o mundo grande). As vistas (`G.Geo.vistas`) todas alcançáveis pelo `W.reaches`.

## 9. As frentes, uma a uma

Cada frente: o que entrega, as regras do guard que reserva (as que se leem no código), as decisões, as provas. **As provas curtas, só as
da parte mexida** (D-666); as longas marcadas «antes da versão». Cada `qa/X-inv.js` novo entra pelo `node qa/junta-inv.js` (regra 21).

### F1 — O vento e a física (regras 760–769 · D-1310–1319 · L-2700–2711 · T-2560–2569)

- **Regras:** 760 nenhum sombreador nem desenho multiplica o relógio pela força do vento · 761 `windA` e `windS` só no `nature.js`, no
  `ceu.js`, no `vento.js` e no `fauna-meio.js` · 762 o `vento.js` e o `fisica.js` são puros · 763 só o `realm3d.js` chama o `Vento.passo`
  · 764 os números do GLSL do vento saem da tabela do JavaScript · 765 nenhum pano, bandeira, toldo ou vela novo fora do `Pano3D.pede` ·
  766 o que boia só pela `Fisica.boia` · 767 nenhum módulo do mundo lê o vento desenhado, só o `Vento.mundo` · 768 o
  `navio-forma.js` é puro, e um navio só é desenhado pelo `Navio3D.pede` · 769 reserva.
- **Decisões:** D-1310 a fórmula única (16 · s^1,2; × 1,35 no mar) · 1311 o caminho integrado · 1312 o abrigo só no desenho · 1313 a
  física nossa, sem motor pronto · 1314 o teto por quadro · 1315 quem ganha pano físico (o corpo e 5 vizinhos a 12 m; 11 a 18 m na Ultra)
  · 1316 e 1317 passaram para o patch G (os cabelos, as crinas) · 1318 a postura antes do passo · 1319 os navios de
  cada povo (o casco pelas balizas, os enfeites do Blender, os materiais que o povo tem).
- **Provas:** `qa/vento.js` (30 min de jogo e a tempestade entrando: a frente ≤ 1,3 × o vento, o balanço ≤ 3 Hz; JavaScript e GLSL a 1 %;
  a média em 600 m a ±5 %; o muro, a crista, a brisa às 15 h e às 3 h) · `qa/fisica.js` (30, 60 e 144 quadros a 1 cm; 2 mm na cápsula; 6 %
  e 12 %; parado, tremor de menos de 1 mm; o casco que assenta) · `qa/navio-forma.js` (os sete tipos nos seis povos: o casco fechado, o
  convés acima da linha d'água com a carga cheia, os tetos de triângulos, o esporão só com bronze; o mundo igual com os navios desenhados) · `qa/visual/corpo-rig.js`, `gestos-vida.js`, `andar.js`,
  `bichos-pose.js`, `bichos-olhos.js`, `vida-custo.js` ≤ 4 ms.
- **Na Média:** o conserto, o capim e as copas na rajada certa, as bandeiras no balanço barato **cada uma na sua hora**, a capa física só
  no corpo.

### F2 — O céu, o ar e a tempestade (regras 770–779 · D-1320–1329 · L-2712–2724 · T-2570–2579)

- **Regras:** 770 o `ceu-ar.js` e o `ceu-tempo.js` são puros · 771 só o `ceu3d.js` define as portas `gx…` · 772 uma marcha do ar: nenhum
  outro arquivo anda pelo volume · 773 a chuva desenhada só pergunta ao `Ceu.chuva` e ao `Chuva3D.teto` · 774 o raio só do `FX.lightning`
  (reforça a 192) · 775 o limite de três clarões por segundo e a opção suave · 776 um olho só (`gxOlho`) · 777 só o `nature.js` e o
  `events.js` escrevem o `S.weather.vem` · 778 todo feixe com causa (umidade, poeira, fumaça) · 779 reserva.
- **Decisões:** D-1320 o céu de Hillaire, a tabela gerada (`qa/gera-ar.js`, ≈ 25 KB) · 1321 o meio-dia travado a ±5 % · 1322 as nuvens
  (base 350 m, cúmulo até 900, torre até 2.200; 48 passos na Alta, 80 na Ultra; panorama na Média) · 1323 a sombra das nuvens 256² em 1,6
  km com a borda pelo ruído · 1324 o aviso de 28 s · 1325 o raio **sem** tomar a sombra do sol (sombra dura só na Ultra, a menos de 300 m,
  1024 própria) · 1326 as gotas (20 mil / 40 mil / 6 mil / 1.500) · 1327 os clarões suaves · 1328 a névoa que anda · 1329 a causa da
  tempestade.
- **Provas:** `qa/ceu.js` com as partes do ar (a tabela contra a conta direta a 3 %; nenhum salto acima de 2 % entre passos de 0,0025 do
  dia; a névoa a 1.600 m da cor do céu atrás dela) · `qa/tempestade.js` · Node: zero gotas sob telhado, ponte e salão em 200 prédios · o
  giro de 180° em meio segundo sem rastro · `ONLY=e11` e as fotos na Alta e na Ultra · as salas dos palácios de novo ao nascer, ao pôr e à
  noite.
- **Na Média:** as cores novas, o panorama de nuvens, a sombra delas, a chuva com telhado, o raio em galhos.
- **Herdado (achado com a L-2629, regra 739), já na onda 0:** na Média o 3D desenha direto na tela, com a curva de tom dentro de cada
  material. Os cartões de luz sob a copa (`shafts`, `js/ceu3d.js`) somam a sua luz pequena **depois** dela e ficam claros demais nas bordas
  finas: a cor entra inteira na curva e só então é multiplicada pela transparência, e a força deles é reafinada com a luz nova.

### F3 — O mar e a praia (regras 780–789 · D-1330–1339 · L-2725–2736 · T-2580–2589)

- **Regras:** 780 o `mar.js` é puro fora do `Mar.anda` · 781 só o `Mar.anda` escreve o `S.mar` · 782 a regra 183 reescrita · 783 quem
  boia, nada ou pousa pergunta ao `Agua.alturaEm` · 784 o mar não faz conta própria de vento · 785 o teto de 15 cm junto de cais, ponte e
  vau · 786 o som de onda só do `Mar.eventos` · 787 a areia molhada e a espuma só pelo `Marcas3D` · 788 nada escreve o nível do mar do
  mundo · 789 reserva.
- **Decisões:** D-1330 a memória (vento de ontem; não «anteontem», pelo calendário) · 1331 as alturas por tempo · 1332 a transformada em
  quatro fatias · 1333 a malha em anéis (125 mil / 220 mil / 50 mil / 9 mil) · 1334 oito rumos de costa prontos · 1335 a quebra a 0,78 da
  fundura, em séries de 5 a 8 · 1336 a corrente e a maré que se veem · 1337 a vista e o filme do convés · 1338 o que regula na onda 5 ·
  1339 o tubo fica para depois.
- **Provas:** `qa/mar.js` (m1 a lei e o save no meio; m2 a altura do estado a 5 %, JavaScript e GLSL a 1 cm, o teto sob ponte e cais; m3 a
  crista que vira para a areia, a sombra da ilha, a quebra; m4 a lâmina nunca chega a casa nem a rua em sete mundos; m5 a espuma; m6 a cor
  por fundura; m7 a corrente que não some; m8 nenhum casco no ar em 60 s de tempestade) · `qa/visual/mar3d.js` · `corpo-mundo.js`,
  `estiva.js`, `pontes.js`, `qa/aboard.js`.
- **Na Média:** uma malha, a forma e a cor novas, a lâmina na areia; sem espuma com memória.

### F4 — A mata, o capim e a paleta (regras 790–799 · D-1340–1349 · L-2737–2748 · T-2590–2599)

- **Regras:** 790 o `paleta.js`, o `arvore-cresce.js` e o `arvore-especies.js` são puros · 791 nenhuma cor de planta escrita fora da
  paleta · 792 a paleta não lê a hora · 793 a árvore desenhada no máximo num nível (ou em dois, na troca, com pesos que somam 1) · 794 o
  tronco duro é o do `Mata.tree` · 795 o sol sob a copa só pelo `gxCopa` · 796 toda fotografia de folha e casca com a sua licença · 797 as
  estações só pela `Paleta.ano` · 798–799 reserva.
- **Decisões:** D-1340 a árvore crescida por colonização do espaço · 1341 um carvalho primeiro, depois 12 formas · 1342 as distâncias
  (inteira até 18 m, 70, 160, o retrato) · 1343 o recorte por amostras só na Alta e na Ultra; na Média, a folha que engorda ao longe ·
  1344 a copa numa camada da pilha · 1345 o capim até 60 m na Alta e 90 na Ultra · 1346 a paleta aprovada · 1347 as alturas (15 a 18 m; 22
  só as emergentes) num passo próprio · 1348 o vento em quatro tempos · 1349 a imagem quieta (nada fino pisca ao andar).
- **Provas:** Node: a mesma semente, o mesmo modelo; o topo e o raio a ±10 % do `Mata.tree`; todo cartão a 25 cm de um galho; nenhuma
  árvore a mais nem a menos que o `S.trees` · a paleta com saturação ≤ 65 nas áreas grandes · `qa/mata.js`, `qa/visual/mata3d.js`,
  `corpo-mundo.js`, `forma-deus.js` · a aproximação de 200 m até 5 m, um quadro por metro, sem salto.
- **Na Média:** a forma nova das árvores (≤ 3 mil triângulos de perto), a paleta, o capim em cartões com a rajada.

### F5 — A terra (regras 800–809 · D-1350–1359 · L-2749–2761 · T-2600–2609)

- **Regras:** 800 o `geo-micro.js`, o `relief-formas.js` e o `vistas.js` são puros · 801 quem assenta uma coisa no 3D pergunta ao
  `Space.drawY` · 802 o relevo desenhado ≤ 12 cm e zero em rua, porta, prédio, cais e ponte · 803 nenhum módulo do mundo lê o `drawY` ·
  804 as marcas só pelo `Marcas3D.carimba` · 805 as coisinhas do chão só pelo `Espalha` · 806 nenhuma pedra acima de 6 cm onde se anda sem
  estar no `Sp.stones` · 807 o fundo do mar só pelo `Geo.fundoMar` · 808 nenhuma terra além da borda onde o mapa acaba em mar (reforça a
  180) · 809 reserva.
- **Decisões:** D-1350 a erosão assada (0,5 m por ponto) · 1351 o relevo pequeno, começando em 5 cm · 1352 dez materiais e três rochas ·
  1353 as peças de rocha · 1354 a serra do horizonte (≤ 20 mil triângulos e uma figura 2048 × 512) · 1355 a falésia · 1356 areia, neve e
  barro · 1357 os mirantes e a primeira vista (o molde do passeio) · 1358 o gerador que compõe · 1359 as bordas sem régua.
- **Provas:** Node: zero ao milímetro em toda porta e rua; todo pé a 1 cm do chão desenhado; a ravina a menos de 25° da descida; nenhuma
  neve acima de 55°; toda vista alcançável · `qa/geo.js`, `qa/visual/relevo3d.js`, `andar.js`, `soleira.js`, `pe-da-escada.js`,
  `pontes.js`, `corpo-mundo.js` · o gerador: a tabela do §8.
- **Na Média:** a erosão na cor e na luz, o horizonte, as bordas macias; sem fotografia nova do chão.

### F6 — Os rios (6a) e as cavernas (6b) (regras 810–819 · D-1360–1369 · L-2762–2774 · T-2610–2619)

A **6a** usa 810–814, D-1360–1364, L-2762–2767, T-2610–2614; a **6b**, o resto.
- **Regras:** 810 a face do rio só pelo `Agua.faceAt` · 811 a água viva nunca no mar · 812 a água no chão só do `agua3d.js`, a que cai só
  do `chuva3d.js` · 813 a cheia e a enxurrada são puras · 814 reserva · 815 o `gruta.js` é puro, e o desenho e os pés leem a mesma forma ·
  816 só o `Caves.entra` / `sai` põem e tiram alguém de uma caverna · 817 dentro de uma caverna o céu, a chuva e o vento são zero · 818
  toda pintura, todo morcego e toda gota têm dono · 819 reserva.
- **Decisões:** D-1360 a face alisada · 1361 as três perdas de cor da água · 1362 a cheia só se vê · 1363 a queda que troveja · 1364 a
  água viva só na Ultra · 1365 a forma pela rocha (cinco) · 1366 as peças (≈ 45 modelos, 4 MB com as texturas) · 1367 a entrada do corpo
  (hoje recusada: `js/possess.js:61`) · 1368 a descoberta com o nome de quem entrou · 1369 a gruta azul de cabeça de fora; a passagem
  alagada espera o Patch 26.
- **Provas:** `qa/agua.js` (a face contínua a cada 50 cm e nunca abaixo do leito; a bacia onde chove é a que enche; os 200 filetes que
  acabam em água) · `qa/gruta.js` nos sete mundos (1,9 m livres; a pé desde a boca; a malha fechada; igual num save aberto) ·
  `qa/gruta-corpo.js` (entra e sai, o save no meio, a cidade atacada, a caverna que desaba, o corpo trocado lá dentro) · `qa/det3.js`,
  `qa/combate.js` c12 · `qa/visual/malhas.js`.
- **O custo:** 1 a 3 s de forma em fatias, **a partir de 60 m da boca**; a sombra da tocha a 20 por segundo, só quando ela se move; 70 a
  130 mil triângulos.
- **Na Média:** o rio com a face e a cor novas; a caverna com a tocha sem sombra que se mexe e sem facho.

### F7 — O fogo e a secura (regras 820–829 · D-1370–1379 · L-2775–2786 · T-2620–2629)

- **Regras:** 820 o `fogo.js` é puro · 821 só o `nature.js` escreve o fogo, a secura e as brasas · 822 o fogo do mundo só lê o
  `Vento.mundo` · 823 toda ignição tem a sua causa escrita · 824 a chama grande só pelo `G.Fogo3D` e a cor pela abertura do olho (reforça
  a 737) · 825 a fumaça só como fonte da marcha do ar ou o cartão da Média · 826 quem quer saber se está seco pergunta ao `Nature.secura`
  · 827 os bichos e o temporal só pelas portas do `fauna-meio.js` · 828–829 reserva.
- **Decisões:** D-1370 a lei · 1371 a secura por quadra · 1372 o `S.veg` no save · 1373 a frente em volume até 60 m, em meia resolução,
  fitas até o horizonte · 1374 a casa que arde de cima para baixo · 1375 a coluna e o sol vermelho · 1376 as oito brasas · 1377 a terra
  preta e o verde · 1378 quem foge, quem luta · 1379 gente que começa fogo sem querer: fora.
- **Provas:** `qa/incendio.js` (a velocidade no plano, no morro e contra o vento; a rua e o rio param; o save no meio; o salto e o passo;
  nenhum foco depois de cinco dias; o medidor em 10 sementes × 40 anos, antes da versão) · fotos com 1, 20 e 100 casas acesas a quase o
  mesmo preço · `qa/fogo-pedra.js`, `qa/medo.js`, `ONLY=m1,m2,m3 node qa/meio.js`, `qa/fauna.js`, `qa/fome.js`, `qa/visual/fogo.js`.
- **Na Média:** a frente e a fumaça em cartões melhores, a luz no chão, a terra preta; a fogueira e a tocha no vento.

### F8 — As portas, as medidas e a costura (regras 830–839 · D-1380–1389 · L-2787–2799 · T-2630–2639)

- **Regras:** 830 no máximo 14 imagens por fragmento em cada material · 831 todo trabalho em fatias pela `G.Fila` · 832 as qualidades
  novas só pelo `qualAdd` · 833 nenhum número de estação fora do `estacao.js` · 834 nenhuma duração de memória escrita em dias fora do
  `Estacao.dura` · 835 todo som da natureza pelo `Audio.natureza` · 836 a vista do deus lê as mesmas portas (vento, nuvem, mar, fogo) ·
  837 toda peça grande no `Medidor.liga` · 838 os pacotes fora do `index.html` · 839 reserva.
- **Decisões:** D-1380 os tetos do §6 · 1381 a pilha de camadas · 1382 a fila de 2 ms · 1383 a tabela das estações com uma linha só · 1384
  a mistura e o silêncio · 1385 a vista do deus · 1386 a causa na tela · 1387 as 20 vistas · 1388 o freio automático · 1389 o pacote do
  mundo.
- **Provas:** a soma das passadas a 15 % do quadro inteiro · desligar uma peça devolve a imagem de antes · `qa/som.js` (o vento de cada
  lugar, o trovão atrasado pela distância, a onda do lado certo, sem fogo sem ronco) · `qa/visual/agua-deus.js`, `forma-deus.js`,
  `gente-deus.js` · o pacote: `qa/det3.js`, `qa/salto-igual.js`, `qa/oldsave.js`, `qa/corrupt.js`, `qa/mundos.js`, `qa/invariancia.sh`, e
  as medidas do §8.

**Os sons:** o vento por folha, a chuva por superfície (palha, telha, tenda, água, folha), o trovão em `d / 343` s, a onda, a cachoeira ao
longe, o fogo, o eco. **Só a F8 mexe no `audio.js` e no `audio-src.js`.**

## 10. A tabela das estações (o que o calendário vai trocar)

Um arquivo (`js/estacao.js`), uma linha hoje (`hoje`), quatro depois. Os valores são a proposta dos estudos:

| | primavera | verão | outono | inverno |
|---|---|---|---|---|
| vento: base (`windS`) · golpe | 0,38 · 1,3 | 0,26 · súbito | 0,45 · 1,5 | 0,50 · constante |
| ar: umidade · cobertura · base (m) | 0,6 · 0,45 · 350 | 0,4 · 0,2 na seca · 350 | 0,7 · 0,6 · 350 | — · 0,7 · 250 |
| mar: altura comum (m) | 0,6–1,2, cruzado | 0,3–0,6 | 1–2, longo | 2–5 |
| rio: cheia | alta | baixa | em enchentes | baixa, gelo na beira |
| fogo: secura | baixa | alta (na selva, ao contrário) | média | baixa |
| folha · tinta · palha · neve | brotos | cheia · 0 · na seca · 0 | cai · 1 · 0 · 0 | 0 nas caducas · 0 · 0 · pela encosta |

## 11. As vinte vistas (a mesma semente, o mesmo lugar, a mesma câmera, a mesma hora, o mesmo tempo)

Pelo `qa/visual/natureza.js` (a F8 acrescenta os lugares e fixa as sementes), na Média, na Alta e na Ultra, **antes** da onda 1 e depois
de cada onda publicada. `t` é a hora do mundo (0 a 1; o sol nasce em 0,985 e se põe em 0,735; o meio-dia é 0,36). **(f)** também em filme
de 8 s.

| Nome | O lugar | `t` | O tempo |
|---|---|---|---|
| `ns-01-praia-madrugada` (f) | a praia, olhando ao longo da beira, do escuro ao sol | 0,96 → 0,00 | calmo, depois de vento |
| `ns-02-praia-manha` · `ns-03-praia-por` | a mesma | 0,24 · 0,71 | limpo |
| `ns-04-praia-noite` (f) | a mesma, com e sem raio | 0,85 | tempestade |
| `ns-05-conves` (f) | o olho a 1,9 m sobre as tábuas de um navio do mundo, longe da costa, outro navio à vista | 0,72 · 0,85 | tempestade |
| `ns-06-falesia` · `ns-07-falesia-tempestade` (f) | a beira do penhasco sobre o mar | 0,30 · 0,60 | limpo · tempestade |
| `ns-08-serra` | a serra em camadas | 0,72 | limpo |
| `ns-09-planalto` | a beira do planalto (num mundo de hoje, o paredão mais alto) | 0,17 | nuvens boas |
| `ns-10-bacia` | o vale ou a depressão, com névoa | 0,00 | calmo |
| `ns-11-savana` (f) | a rajada no capim | 0,62 | vento |
| `ns-12-savana-fogo` (f) | o incêndio de noite; e a fumaça, de dia | 0,85 · 0,36 | seca |
| `ns-13-carvalho` | uma árvore só, a 12 m e a 3 m | 0,17 | limpo |
| `ns-14-selva-dentro` | depois da chuva | 0,30 | o sol de volta |
| `ns-15-copas` | o mar de copas visto do alto | 0,985 | névoa |
| `ns-16-cachoeira` (f) | a maior do mundo montanhoso | 0,62 | limpo |
| `ns-17-rio` | o rio claro; e o mesmo, depois da tempestade | 0,30 | limpo · barrento |
| `ns-18-caverna` | da boca ao salão do lago, cinco passos | 0,36 | — |
| `ns-19-praca` (f) | a praça na calma e na rajada; e a noite sem lua | 0,50 · 0,88 | os dois |
| `ns-20-deus` | a mesma tempestade e o mesmo fogo, de cima | 0,60 | tempestade · seca |

- A 1, a 9, a 11 e a 13 voltam nas quatro estações, com o calendário.
- **Faltam na ferramenta:** o convés, a bacia, o fogo, a madrugada na praia, a caverna por dentro. Das fotos de
  «antes», só a da savana (`b-savana`) tinha saído quando este contrato foi escrito, e ela confirma o diagnóstico: copas em bolas
  lisas, nuvens riscadas, a mata fechada colada à areia, o verde ácido do chão. Quem tirar as outras corrige as notas.
- **O julgamento é do diretor de arte e do dono**, lado a lado. O que denuncia: placa ou bola no lugar da árvore, nuvem riscada, a tarde
  toda rosa, a linha de régua entre dois chãos, o morro de papelão, a repetição, o que pisca quando a câmera anda.

## 12. Os riscos

| O risco | O que se faz |
|---|---|
| os custos são contas, e a placa do dono é desconhecida | o medidor primeiro; o dono o roda; os tetos descem, a ordem não muda |
| o chão preto no Windows (as 16 imagens) | o §5 é a primeira obra; a regra 830 |
| seis mãos no `ceu3d.js` | um dono e uma entrega de portas vazias, antes de todos |
| a árvore pula ao trocar de distância | um carvalho, julgado, antes de onze; a troca mais longe e com a mesma cor média |
| gente flutuando sobre o relevo novo | `drawY` por uma pessoa só; começa em 5 cm; um interruptor que o zera |
| a onda mostra o fundo do mar | `Geo.fundoMar` antes de qualquer onda acima de 50 cm |
| o fogo desequilibra o mundo | a lei por último, 10 sementes × 40 anos, o freio de 1,5 vez |
| a Média sem graça, e o dono testa nela | a linha «Na Média» de cada frente; o filme da Ultra a cada onda |
| clarões que fazem mal | três por segundo no máximo, a opção suave, uma prova em Node |
| a luz nova estraga os palácios | o meio-dia a ±5 %; as salas refotografadas ao nascer, ao pôr e à noite |
| o save cresce ou tem dois futuros | todo campo novo com `qa/det3.js` antes da regra que o lê |
| o calendário parte as memórias | `Estacao.dura`, e nenhum «dias» escrito à mão (regra 834) |
| a página publicada pesa demais | os pacotes por lugar, 28 MB, a conta na prova dos pacotes |

## 13. Como cada frente trabalha

Como no contrato das fundações ([`interiores-3-contrato.md`](interiores-3-contrato.md) §5): o ramo a partir do ponto do supervisor,
commits pequenos com as linhas de autoria, **nunca push**; antes de cada commit, `node qa/guard.js` e `node qa/soak.js 103 continente 128
4 normal 5 1 1` e as provas rápidas da parte; o navegador só pela fila (`bash qa/navegador.sh …`); toda coisa nova com a sua invariante, o
seu cenário (o save no meio, a pessoa que morre, a mão do deus, o chão que muda) e a sua regra; todo defeito reproduzido, consertado na
causa e escrito no `qa/AUDIT.md`. **A prova de que o que só se vê não mexe no mundo**: o save igual byte a byte antes e depois de
desenhar, e o `qa/det3.js`.

**O relatório de cada frente:** o que se vê agora (em português simples), as fotos lado a lado nas três qualidades, o custo medido, as
provas e os números, a linha «Na Média», o que não deu, o que precisa de outra frente, e as linhas propostas para o `CLAUDE.md`.

**O que não se faz:** água, ar ou fogo como fluido no mapa inteiro; motor de física pronto; ler a altura da onda de volta da placa; fotos
de céu ou árvores baixadas; esticar a altura só no desenho; onda grande no porto; feixes permanentes; gota na tela; a vela, o toldo ou o
cabelo com vento próprio; um raio a mais pela beleza.

### 13b. O que foi aparecendo depois do contrato (23/12/2026)

- **A lua cheia vista por uma janela, de noite, estoura** numa mancha branca de borda dura (o filme dos palácios, o salão nórdico às 21h30): o halo e o
  brilho dela não passam pela abertura do olho como os do sol. É da frente do céu (F2).
- **A luz de fora tem pouco contraste:** nas fotos das fachadas, a sombra e o sol quase se igualam ao meio-dia. É da mesma frente, com a curva de tom.
- **O linho e o algodão** (`js/fibra3d.js`, D-979) nasceram no estilo de hoje, de poucas faces; entram com o trigo e o capim na frente das plantas.
- **O vento das nuvens pula logo depois de abrir um jogo** (tarefa aberta: S4): some com o relógio único do vento.
- **A ladeira calçada (28/12/2026, a rua dos astecas da vitrine às 10 h; é da terra, F5).** Duas coisas num lugar só. (1) *A malha de pontinhos:* o relevo do
  chão sai da derivada da tela da altura (`dFdx(gHgt)`, `js/ground3d.js`), e a altura vem de imagens de oito bits: de perto, um ponto da imagem cobre vários da
  tela, a derivada anda aos saltos e a pedra ganha uma trama fina e bordas em ziguezague. A cura é ler a inclinação na própria imagem (a diferença entre dois
  pontos dela, com um passo nunca menor do que um ponto da imagem), ou guardá-la já pronta nos dois canais livres, e não na tela. (2) *A pedra esticada:* o calçamento
  é posto de cima, e num barranco de quarenta graus a laje estica até ao dobro. Numa rua de verdade o barranco calçado é escada, rampa de lajes atravessadas ou
  muro de arrimo com um patamar: a forma vem do chão, e a laje segue-a. As duas já eram assim na versão 31.

## 14. As referências (as que os estudos usaram)

- O céu: Hillaire 2020 (https://diglib.eg.org/handle/10.1111/cgf14050); as nuvens: https://www.npmjs.com/package/@takram/three-clouds (a
  ideia, não o código); a chuva: Tatarchuk 2006
  (https://advances.realtimerendering.com/s2006/Chapter3-Artist-Directable_Real-Time_Rain_Rendering_in_City_Environments.pdf).
- O mar: Tessendorf (https://jtessen.people.clemson.edu/reports/papers_files/coursenotes2004.pdf); a lâmina na areia: Stockdon
  (https://pubs.usgs.gov/publication/70030520).
- O vento: Ghost of Tsushima (https://gdcvault.com/play/1027350/Blowing-from-the-West-Simulating); o pano: XPBD
  (https://matthias-research.github.io/pages/publications/XPBD.pdf) e os passos pequenos
  (https://diglib.eg.org/handle/10.1145/3309486-3340247).
- A árvore: Runions 2007 (https://algorithmicbotany.org/papers/colonization.egwnp2007.html); o retrato de longe:
  https://discourse.threejs.org/t/a-forest-of-octahedral-impostors/85735.
- O chão sem repetição: https://jcgt.org/published/0011/03/05/paper.pdf; as cavernas:
  https://perso.liris.cnrs.fr/aparis/public_html/projects/paris2021_Karsts.html; o fogo que anda:
  https://www.cse.unr.edu/~fredh/papers/journal/28-viwsav/paper.pdf.

**Antes de usar um código de fora, leia a licença na fonte.** O nosso é escrito do zero.
