# A gente e os bichos sublimes — o contrato das frentes (o patch G)

*Escrito em 23/12/2026. O plano para o dono é o [`gente-e-bichos.md`](gente-e-bichos.md); este é o que as mãos obedecem. Nasceu de sete
estudos (rosto, corpo, cabelo, roupa, movimento, bichos, movimento dos bichos) e de duas críticas — a do engenheiro e a da direção de arte.
Onde um estudo e uma crítica discordaram, vale a crítica; onde as duas discordaram, vale o que está aqui, uma vez, com o porquê.*

**Nada começa antes de os palácios acabarem** (o dono: «não para o que você está fazendo»). Só a onda 0 usa mão livre, e o protótipo,
máquina livre.

## 1. As leis do patch

1. **O jogo sabe quem a pessoa é; este patch só a esculpe, veste e move.** Nada decide pela aparência (regras 194 a 203 e 236 a 245). O
   mundo com o corpo velho e com o novo é o mesmo, byte a byte.
2. **O que só se vê não escreve no mundo nem tira do acaso dele.** As escolhas saem do `G.hash` do id e do genoma; o desenho sorteia do
   `G.VR`, e só partículas.
3. **Nada vem do nada (D-440).** O pano, a tinta, o metal, o óleo, a peruca: do que o povo teve, por `G.Origem.matOK`, `G.Origem.had`,
   `G.Eco.veste` e `G.Atmos.dress`. Sem fonte, a peça não aparece, e o buraco vira pedido à frente Y.
4. **Sem escaneamento, sem malha nem movimento baixado ou licenciado, sem rosto de pessoa real** (D-549). Nada do MakeHuman entra: nem
   forma, nem topologia, nem medida copiada; os textos de licença na pasta de rascunho (`scratchpad/gente/mh-lic`) ficam fora do
   repositório. Só o nosso código: Blender 5 por `bpy`, numpy, scipy, scikit-image, o `arte/nobre/forno.py`. Fotografia CC0 só para
   **trama**, com a sua linha no `arte/LICENCAS.md`.
5. **Dignidade.** Figuras sempre vestidas (a de barro nu é da oficina e não sai dela); a criança com corpo de criança; a velhice, a
   deficiência e a ferida com o mesmo tempo de escultura que a rainha.
6. **O save de hoje abre com o mesmo povo reconhecível.**
7. **O alvo é o PC** (Alta e Ultra), e **a forma e o andar valem em todas as qualidades**. Média só **troca** (o velho sai, o novo entra);
   Leve custa o de hoje.
8. **Nada vai ao ar mais realista que o vizinho.** Corpo, rosto, cabelo e roupa saem juntos; nunca dois tipos de gente na mesma rua.
9. **Quem faz não julga.** Toda peça passa pelo crítico cego, em barro cinza primeiro, e depois **dentro** do salão ou da rua, nunca num
   fundo cinza.
10. **Um dono por arquivo, uma tabela por verdade.** O ombro mora num lugar só.
11. **Sem WebGPU e sem WASM.** WebGL2, three r170, o que o jogo já é.

## 2. As frentes

| Frente | Nome | O que entrega |
|---|---|---|
| **G1** | A fundação e o fecho | o medidor, a fila, os níveis, a chave velho/novo, os blocos comprimidos, a folha das fotos; no fim, a vista do deus, o retrato, o celular, a limpeza |
| **G2** | O corpo | as malhas do corpo, as mãos, os pés, o **molde de cada pessoa**, o sombreador do corpo; quem aluga lugar na linha e na malha passa por ela |
| **G3** | A cabeça | a cabeça-mestra, as onze idades, os eixos, os 20 genes novos, a pele, o olho, a boca, as expressões, a lágrima e o suor |
| **G4** | Os fios | as lâminas, o casco, o cabelo, a barba, a sobrancelha; **a crina, a juba e a cauda dos bichos saem da mesma máquina** |
| **G5** | A roupa e os adornos | o ateliê do pano, as camadas com causa, a matéria do tecido, elmos e joias, os acessórios; a física pequena (`G.Fisica`) |
| **G6** | O movimento da gente | **o esqueleto**, o andar, o jeito de cada um, as mãos que seguram, o tradutor dos clipes (327 gestos e 124 gêmeos), os 60 refeitos, a gramática |
| **G7** | Os bichos | as famílias esculpidas, macho, fêmea e filhote, a pelagem com genes, o pelo em cascas, a pena, a escama, o olho |
| **G8** | O movimento dos bichos | o esqueleto dos bichos, os passos, virar e frear, a manada, a luta, **o cavaleiro e o carro**, o contato da gente com o bicho, o dragão |

**Decisões de fronteira:**

- **O esqueleto tem uma dona: a G6** (gente) e a G8 (bichos). O corpo assina a lista antes de esculpir; depois de congelada, mudar pede o
  sim das oito.
- **A G2 é a única mão no `js/body3d.js` e no `js/molde3d.js`.** A pele (G3), o pano (G5) e o cabelo (G4) entregam pedaços de GLSL por
  funções com nome; a G2 os encaixa.
- **O `js/people3d.js` é partido na onda 0**, antes de qualquer mudança: a parte dos bichos (`beasts()`, linhas ≈ 2050 a 2477) sai inteira
  para o `js/feras3d.js` (G8), com a imagem igual; o resto é da G6. Sem isso, duas frentes brigam no mesmo arquivo de 2.477 linhas.
- **O olhar e a fala:** a G6 decide **para onde e quando** (olhos → cabeça → peito); a G3 desenha (a pálpebra segue o olho, a boca faz o
  som). Uma linha só de acentos alimenta boca, sobrancelha, cabeça e mão.
- **A mão:** a G2 esculpe, a G6 escreve as pegas, e cada coisa diz a sua (`G.ItemArt.pega`). Uma biblioteca, no `js/anim-maos.js`.
- **O que vai na cabeça:** metal (elmo, coroa, diadema) é da G5 com a oficina dos palácios; pano (véu, capuz, turbante) é da G5; a G4 só
  diz como o penteado achata debaixo (`G.Cabelo3D.forro`). A coisa do inventário é a mesma peça, pela porta `G.ItemArt` (regra 136).
- **A luz no rosto** — a volta suave do chão e da parede, e a exposição que não perde a cara — é da G3, dentro do material; o `ceu3d.js`, o
  `luz3d.js` e o `post3d.js` só se tocam com os donos deles.
- **O contato gente-bicho** (a mão no pescoço, o abraço no cão, a ordenha, a tosquia, a corda do boi) é da G8, com as pegas da G6.
- **Os bichos miúdos e os do mar** ganham o conserto da luz e do passo; corpo novo só na onda 8, se sobrar mão.

**O que sai do contrato da natureza (corrigir lá, agora, no mesmo dia em que este entrar):** o pano do `body3d.js` e do `people3d.js`, a
cauda e a crina do `fauna-anim.js`, o `anim-porte.js`, «os cabelos pela folha» (D-1316), «as crinas de seis espécies» (D-1317) e a parada
«a folha dos cabelos» passam da F1 para cá. **A F1 fica** com `G.Vento`, o abrigo, os sopros, os toldos, as bandeiras, as velas, os navios
e o que boia, e **herda** o `js/fisica.js` e o `js/pano3d.js`, que nascem aqui com as assinaturas que ela escreveu (§4.8 de lá). O
`js/medidor.js`, o `js/fila3d.js` e o `js/pilha3d.js` nascem aqui também, com as assinaturas da F8.

## 3. Quem é dono de cada arquivo

| Dono | Arquivos novos | Arquivos de hoje |
|---|---|---|
| **G1** | `js/medidor.js`, `js/fila3d.js`, `js/pilha3d.js`, `js/niveis3d.js`, `js/blocos3d.js`; `qa/visual/gente-fotos.js` | `js/retrato3d.js`, `art.js` e `render.js` (só gente e bichos de cima), a parte das pessoas do `realm3d.js` (`QUAL.npcs`, `lod`) |
| **G2** | `js/molde3d.js`; `arte/gente/corpo*.py`, `maos.py`; `js/gente-corpo-*.js` (pacotes) | **`js/body3d.js`**, `arte/corpo*.py`, `js/bodymesh.js` (até sair) |
| **G3** | `js/eixos.js`, `js/pele3d.js`, `js/olho3d.js`; `arte/gente/cabeca*.py`; `js/gente-rosto-*.js` | **`js/genoma.js`, `js/feicao.js`**, `js/rosto.js`, `js/anim-rosto.js`, `arte/rosto.py` |
| **G4** | `js/laminas3d.js`, `js/cabelo3d.js`, `js/penteado.js`; `arte/gente/cabelo*.py`, `barba.py`; `js/gente-cabelo-*.js` | a cabeça do `js/look3d.js:174-194` |
| **G5** | `js/roupa.js`, `js/pano-mat3d.js`, `js/fisica.js`, `js/pano3d.js`; `arte/roupa/**` (o ateliê, em C e Python); `js/roupa-<povo>.js`, `js/adorno-<povo>.js` | **`js/look3d.js`** (vira índice), `G.Atmos.dress` (com o dono do `atmos.js`), `arte/corpo_roupa.py` |
| **G6** | **`js/esqueleto.js`**, `js/anim-maos.js`, `js/anim-jeito.js`, `js/gesto.js`, `js/tradutor.js`; `arte/gente/gestos/**`; `js/gestos-*.js` | **`js/people3d.js`**, `js/anim-*.js`, `js/*-clips.js`, `js/vida3d.js` |
| **G7** | `js/pelagem.js`, `js/pelo3d.js`, `js/pena3d.js`; `arte/bichos/**`; `js/bicho-<família>.js` | **`js/fauna3d.js`**, `arte/fauna*.py`, `js/faunamesh.js` (até sair); no `animals.js` só o molde do `A.spawn`, no `save.js` só o `Sv.packAnimal` |
| **G8** | **`js/bicho-ossos.js`**, `js/passo.js`, `js/feras3d.js`, `js/manada3d.js`, `js/monta3d.js` | **`js/fauna-anim.js`**, `js/fauna-gesto3d.js`, `js/fauna-receitas.js`, `js/dragon3d.js`, as carroças do `js/things3d.js:134-190`, a pose do cavaleiro |

- **`index.html`, `qa/guard.js`, `qa/AUDIT.md`, `qa/README.md`**: cada frente só abaixo da sua marca (`G-G1` … `G-G8`). `qa/qa.js` só pelo
  `qa/junta-inv.js`. `CLAUDE.md` e `worlds/`: só o supervisor.
- **Os pacotes nunca pelo `index.html`** (o molde das regras 320 e 510): vêm em segundo plano, um de cada vez, só os do mundo aberto; até
  chegar, desenha o de hoje.
- **`js/fauna-corpo.js` (o contorno em que o golpe acerta, `DIM`, linha 40) não muda sozinho**: a escultura nova fica a 5 % dele. Se a
  anatomia exigir mais, a G7 corrige o `DIM` de propósito, roda `node qa/corpo-fera.js`, e registra no AUDIT: é mudança de jogo, não de
  desenho.

## 4. As verdades divididas (a forma exata)

Quem é dono pode acrescentar, nunca tirar nem mudar o sentido. **Na onda 0 toda porta existe, vazia e provada**, e devolve o valor de hoje.
Metros, segundos, radianos; +Z para a frente, +X para a esquerda da pessoa, Y para cima; a pose de repouso é a da malha.

### 4.1 O esqueleto da gente: 96 lugares (`js/esqueleto.js`, G6)

| Índices | Ossos (entre parênteses, o nome de hoje, que continua a valer como apelido) | Quantos |
|---|---|---|
| 0–3 | bacia (`pel`), lombar (`spine`), dorso, peito (`chest`) | 4 |
| 4–7 | pescoço 1 (`neck`), pescoço 2, cabeça (`head`), mandíbula (`jaw`) | 4 |
| 8–9 | olho E, olho D | 2 |
| 10–13 | clavícula E/D, escápula E/D (`shHL/R`) | 4 |
| 14–19 | braço E/D (`shL/R`), torção do braço E/D, ajudante do cotovelo E/D (`elHL/R`) | 6 |
| 20–27 | antebraço E/D (`faL/R`), giro do antebraço E/D, mão E/D (`hdL/R`), palma E/D | 8 |
| 28–42 | dedos da mão E: polegar (`tbL`), indicador, médio (`fgL`), anelar, mínimo, três falanges cada | 15 |
| 43–57 | dedos da mão D, na mesma ordem | 15 |
| 58–65 | ajudante do quadril E/D (`hpHL/R`), coxa E/D (`thL/R`), torção da coxa E/D, joelho E/D (`knHL/R`) | 8 |
| 66–73 | canela E/D (`snL/R`), pé E/D (`ftL/R`), ponta E/D (`toeL/R`), dedão E/D | 8 |
| 74–75 | costelas (o fôlego), barriga | 2 |
| 76–79 | coisa da mão D (`tool`), coisa da mão E (`torch`), carga (`carry`), costas | 4 |
| **0–79** | **o corpo** | **80** |
| 80–85 | alugados, com dono certo: saia frente, trás, E, D (`skF skB skL skR`), capa 1 e 2 (`clk1 clk2`) | 6 |
| 86–95 | alugados pela pessoa: o rabo do cabelo, a ponta do xale, o alforje, o adorno que balança | 10 |

- **A pálpebra não é osso**, é forma (4.3): os quatro ossos `lid*` de hoje (`js/body3d.js:31`) viram os canais `blink`, `wide` e `squint`.
- **Os níveis:** até 10 m, tudo; de 10 a 26 m, 30 ossos (a mão em três grupos); além, 18. Um osso fora do nível repete o pai.
- **Os ajudantes** (torções, joelho, cotovelo, quadril, costelas) são calculados pela `Esqueleto.ajuda`, nunca por clipe. A clavícula e a
  escápula fazem cerca de **um terço** da subida do braço.
- **A pose de repouso é a de hoje: braço a 0,6 rad (34°)** (`js/feicao.js:34`, `ROLL`), cotovelo a 15°, dedos meio abertos. *Os estudos
  pediam 12°, 45° e a direção de arte 25°; fica 34° porque é a pose de todas as malhas, provas e clipes que têm de atravessar a ponte, e a
  axila abre o bastante para esculpir. O protótipo pode contestar **uma vez**, antes de a primeira roupa ser cortada; depois está
  congelada.*
- **As medidas de 1,75 m:**

| Medida | Hoje | Novo |
|---|---|---|
| meia largura dos centros dos ombros | 0,235 (0,47 de lado a lado) | **0,175–0,18** (0,35) |
| altura do quadril | 0,88 | **0,93** |
| coxa / canela / tornozelo | 0,44 / 0,40 / 0,04 | **0,43 / 0,43 / 0,07** |
| braço / antebraço | — | **0,325 / 0,255** |
| cabeça com cabelo | ≈ 0,29 | **7 a 7,5 cabeças** no adulto; cabeça ≤ +5 % do real |
| globo do olho (raio) | 0,0182 | **0,012**; ≤ +8 %, pela folha do dono |

- **Onde o ombro está escrito hoje, à mão** (a primeira obra da G6 é fazer todos lerem o `js/esqueleto.js` **sem mudar o valor**, com a
  imagem igual): `js/people3d.js:663, 1094, 1100, 1101`; `js/feicao.js:34`; `js/body3d.js:452`; `arte/corpo_forma.py:14`; as provas
  `qa/visual/rostos.js:186` e `qa/visual/maos.js:126`.

```js
// js/esqueleto.js — puro; roda em Node; o gerador em Python lê a mesma tabela, exportada em JSON pelo próprio arquivo
G.Esqueleto.N                       // 96
G.Esqueleto.OSSOS                   // [{ i, nome, pai, lado: 0|1|-1, p: [x,y,z], q: [x,y,z,w], nivel: 0|1|2, jeito: 'guiado'|'ajudante'|'coisa'|'alugado' }]
G.Esqueleto.I                       // { bacia: 0, pel: 0, … }: o nome novo e o apelido velho dão o mesmo índice
G.Esqueleto.MED                     // { ombroX, ombroY, quadrilY, coxa, canela, tornozelo, braco, antebraco, roll }: um número, um lugar
G.Esqueleto.juntas(eixos, out)      // Float32Array(96*3): onde ficam as juntas DESTA pessoa (a criança, o gordo, o nanismo)
G.Esqueleto.ajuda(P)                // enche os ajudantes a partir dos guiados
G.Esqueleto.passa(P, juntas, linha) // a pose → as matrizes da linha (4.4): giro em quatérnio, já com a inversa do repouso
G.Esqueleto.aluga(dono, n, nome)    // → { de, ate } dentro de 86..95, ou null; o dono é a pessoa, o nome é o que aluga ('cabelo', 'xale'…): cada nome tem os seus lugares
G.Esqueleto.devolve(dono[, nome])   // devolve quem alugou, quando a pessoa some: não há devolução automática
G.Esqueleto.pendura(P, juntas, i, pai, ponto)   // a única porta que escreve o pai de um osso alugado, com a junta e o repouso dele (regra 909)
G.Esqueleto.EIXOS                   // os eixos do corpo que as juntas leem (feito na onda 0: D-1461 a D-1464)
G.Esqueleto.VERSAO                  // sobe a cada mudança: malha, clipe e pacote de versão diferente são recusados com o nome
```

### 4.2 O esqueleto dos bichos: 72 lugares (`js/bicho-ossos.js`, G8)

| Índices | Quadrúpede | Quantos |
|---|---|---|
| 0–6 | raiz, bacia, lombar 1–3, tórax 1–2 | 7 |
| 7–12 | pescoço 1–4, cabeça, mandíbula | 6 |
| 13–21 | língua 2, pálpebras 2, orelhas 2 × 2, focinho | 9 |
| 22–33 | por perna da frente: escápula (**solta**: desliza, não gira num ponto), úmero, antebraço, canela, quartela, casco | 12 |
| 34–43 | por perna de trás: fêmur, tíbia, canela, quartela, casco | 10 |
| 44–49 | cauda 1–6 | 6 |
| 50–60 | ajudantes: barriga, costelas, papada, corcova, úbere, dobra do flanco 2, músculo do ombro 2, músculo da coxa 2 | 11 |
| 61–71 | da família: tromba 8, galhada, bossa, bolsa; ou alugados (o arreio, a crina que balança) | 11 |

- **Outras famílias, na mesma tabela de 72:** ave (braço, antebraço e mão da asa, com os feixes de primárias, secundárias e o leque da
  cauda), cobra (32 em corrente), peixe (10). A tromba do elefante usa os lugares da família.
- O animador guia ≈ 56; os outros são calculados. **Os 33 nomes de hoje** (`arte/fauna_forma.py:8`) continuam como apelidos: receitas e
  gestos não quebram.
- **As âncoras:** boca, garganta, nuca, cernelha, dorso, garupa, sela, peitoral, canga, coleira, as quatro solas, os olhos.

```js
G.Ossos.of(especie)                 // → { familia, OSSOS, I, ancoras }
G.Passo.passo(a, s, dt)             // anda o estado do desenho do bicho (a fase vai pelo chão andado); s é a memória do desenho
G.Passo.pes(a)                      // → [{ X, Y, Z, plantado, k } × 4]: a marca na areia, a poeira e o som perguntam aqui
G.Passo.ancora(a, nome, out)        // → out = { X, Y, Z, q }: a mão da gente, a sela, a corda
G.Passo.corpo(a, out)               // → { pitch, roll, sobe, freia }: o cavaleiro e o carro leem
G.Fauna3D.modelo(especie, sexo, idade)   // → a malha pronta, ou null (então desenha a de hoje)
G.Fauna3D.want(especie)             // pede o pacote da família, em segundo plano
G.Fauna3D.novo(especie)             // a chave, por espécie
```

### 4.3 O espaço da forma: os eixos (`js/eixos.js`, G3 dona; os do corpo assinados pela G2)

Uma tabela pura, `G.Eixos.LISTA = [{ nome, tipo, min, max, de, onde }]`, no lugar dos 49 alvos de hoje do `js/feicao.js` (`ALVOS`). **Cada
eixo é esculpido, não calculado por bolha**, e só entra se mudar a silhueta ou a luz a 3,4 m.

| Tipo | Os eixos | Quem manda |
|---|---|---|
| **Rosto, 24** | crânio, comprimento do rosto, testa (inclinação), arcada (com o fundo do olho), olho (afastamento, tamanho, giro, dobra do canto, sulco da pálpebra), nariz (comprimento, largura, ponte, giba, ponta, asa), maçãs, bochecha cheia, boca (largura, volume dos lábios, cima contra baixo), mandíbula, queixo (saliência, largura), orelha (abano e lóbulo) | os genes, um a um |
| **Marcas do rosto, 4** (pintura e relevo, não malha) | o sulco sob o nariz, covinha do queixo, covinha da bochecha, sardas | os genes |
| **Corpo, 11** | altura, ombro, bacia, perna contra tronco, gordura (e onde), músculo (e onde), pescoço, costas, mãos e pés, seios, barriga | os genes; a vida: a fome de verdade, o ofício pesado, a idade, a gravidez |
| **Idades, 11** | 0, 2, 5, 9, 13, 16, 20, 35, 50, 65, 80 anos, cabeça **e** corpo na mesma tabela; entre duas, mistura | os anos |
| **Vida** | gravidez de 4, 7 e 9 meses; magro de fome; cotos (os quatro de hoje); costas curvadas; nanismo (corpo próprio) | `v.preg`, `v.hunger`, `v.lost`, a idade e o ofício; o nascimento, pelo hash do id |
| **Assimetria** | um campo pequeno, dos dois lados do rosto e dos ombros | o id |
| **Expressões, 24** | 16 vivas, 6 corretivas (sorriso com mandíbula, bico com aberta…), 2 rugas por relevo; **≤ 12 ativas por quadro** | os canais do `G.Rosto`; os 20 de hoje ficam com o mesmo nome |
| **Boca da fala, 5** | aberta, redonda, larga, fechada, dente no lábio | `G.Rosto.fala` |
| **Corretivas do corpo, 16** | ombro 5, cotovelo 3, punho 2, joelho 3, quadril 2, pescoço 1; ≤ 4 por ponto da malha | os ângulos das juntas |

- **Teto: 2,5 desvios por eixo.** O traço da identidade vale **40 % no recém-nascido** e chega a 100 % aos 16.
- **O traço marcante** (só no desenho): `G.Eixos.marca(v)` acha o eixo do rosto em que a pessoa mais se afasta do meio e o puxa 35 % na
  direção do alelo mais forte. Um só por pessoa. É assim que o nariz do avô se vê no neto.

**Os 20 genes novos, numa extensão só, no fim da lista** (`GENES`, `js/genoma.js`; de 29 para 49, de 58 para **98 letras**), nunca no meio:

> `olhoDobra, olhoSulco, olhoGiro, narizPonta, narizAsa, narizGiba, bocaLarga, labioPar, filtro, queixoCova, bochechaCova, rostoCheio,
> testaCai, orelhaLobo` (rosto) · `bacia, pernaTronco, pescoco, maosPes, gorduraOnde, linhaTesta` (corpo e cabelo)

- Os 29 de hoje **continuam a dizer o que diziam**, e as 58 primeiras letras de cada pessoa ficam iguais: a prova compara.
- **`Ge.short` (`js/genoma.js:61`) hoje só aceita um comprimento** (LEN − 2). Passa a aceitar **56 e 58**, e o `Ge.fill` (l. 206) completa
  pelo fim com a mesma conta de pais e fundadores, na ordem de nascimento. O salto entre versões é um laço, não um caso novo a cada vez.
- **O reconhecimento:** hoje `bocaLarga`, `testa`, `narizPonta`, `olhosFundos`, `queixoLargo` e `bochechas` são **derivados** de outros
  genes (`js/feicao.js`, no `F.of`). Quem vem de um save de antes recebe nos genes novos correspondentes **o valor que a conta de hoje já
  lhe dá** (±2 em 63 pela pessoa); só quem nasce depois os herda livres. Sem isso, o povo do dono acordaria com outra boca.
- **A cor:** o laranja sai no **material** (a tinta da luz), não no gene. Se a superfície `Ge.skinLab` (l. 126) precisar mudar, a de hoje
  fica guardada como a que o `Ge.nearest` (l. 162) usa para saves de antes do genoma.

**A pelagem dos bichos, 12 genes** (`js/pelagem.js`, G7), a mesma conta de dois alelos: `base` (preto ou vermelho), `ondePreto`, `creme`,
`baio`, `tordilho`, `malha`, `malhaOnde`, `pintas`, `marcaCara`, `marcaPata`, `juba`, `lombo`. Cada espécie usa os que tem.

- Escrita **no nascimento**, no molde do `A.spawn` (chave sempre presente) e no `G.Save.packAnimal` (`js/save.js:69`), pelo hash do id e
  pelos alelos dos pais, **sem `G.R`**. A mãe é lida **no nascimento**: o `a.mind.mom` se apaga quando ela morre (`js/fauna-mente.js:367`).
- Save de antes: pelo id, **com a cor que o bicho já tinha** quando ele a tinha.

### 4.4 A linha de números de um corpo (G2; o mesmo desenho para gente e bicho)

Textura `RGBA32F`, **256 pontos por linha, 96 linhas de gente e 48 de bicho**. Uma linha, 4 KB. Hoje sobem 301 KB por quadro, usados ou
não.

| Pontos | O que leva | Escreve |
|---|---|---|
| 0–191 | **96 ossos × 2 pontos**: (1) o giro, em quatérnio; (2) o lugar x, y, z e a escala | G6 |
| 192–215 | aparência, 24: a página do molde, cor da pele, melanina e sangue, íris, cabelo, idade, molhado, suor, sujeira, frio, o quanto está longe | G2, com G3 |
| 216–227 | o rosto, 12: os 24 pesos vivos, o olhar, a pupila, a lágrima, o rubor | G3 |
| 228–239 | a roupa, 12: as três camadas (tecido, tinta, barra, estado), as dobras da pose | G5 |
| 240–247 | o cabelo, 8: o corte, a textura, o volume, o grisalho, o achatado, o balanço | G4 |
| 248–255 | livres | — |

- *A direção de arte pedia três pontos por osso, para cada osso crescer sem deformar. Ficam dois: a proporção de cada um já vai **assada no
  molde**, com as juntas no lugar dela (`Esqueleto.juntas`), e nenhum osso cresce de um quadro para o outro.*
- **Só sobem as linhas usadas, e delas só as faixas que mudaram** (`texSubImage2D` por faixa). Meta: ≤ 500 KB por quadro na Alta para tudo;
  metade no celular.
- A normal e a tangente **giram com o osso** (`mat3` do quatérnio), e o relevo segue a forma: hoje o sombreador usa a normal da cabeça-base
  (`js/body3d.js:524-526`), e por isso a sombra do rosto mente.

### 4.5 O molde: cada pessoa somada uma vez (`js/molde3d.js`, G2)

A malha-mestra mais os eixos, a idade, a vida e a assimetria são somados **uma vez, na placa**, numa página de textura em meia precisão (o
lugar e a normal de cada ponto), quando a pessoa aparece ou muda de verdade (um aniversário de fase, um mês de gravidez, um coto, outra
roupa). Por quadro ficam só os ossos, as ≤ 12 expressões e as corretivas.

```js
G.Molde3D.pede(v, nivel)            // → { pagina, pronto }: pelo id e pela assinatura; nunca bloqueia
G.Molde3D.sig(v, nivel)             // pura: genoma, sexo, idade por quarto de ano, vida, camadas da roupa, corte do cabelo
G.Molde3D.bota(nome, malha, eixos)  // cada frente entrega a sua malha com os deslocamentos: 'corpo', 'cabeca', 'roupa:tunica', 'cabelo:coque'
G.Molde3D.TETO                      // pessoas montadas por quadro: { baixa: 1, media: 1, alta: 1, ultra: 2 }
G.Molde3D.ancora(v, nome, out)      // um ponto da pessoa pronta: o lóbulo, o ombro do broche, o cinto (na CPU, por 24 pontos guardados)
```
```glsl
// js/body3d.js — as portas do sombreador; quem não é a G2 só escreve o corpo da sua função
void gOsso(float linha, float i, out vec4 q, out vec4 ps);            // o osso i da linha
void gMolde(float pagina, int vert, out vec3 p, out vec3 n);          // o ponto e a normal já somados
void gPeso(inout vec3 p, inout vec3 n, inout vec3 t);                 // expressões (≤ 12) e corretivas (≤ 4)
void gAnda(vec4 bi, vec4 bw, inout vec3 p, inout vec3 n, inout vec3 t);
vec3 gPele(vec3 cor, vec3 N, vec3 V, vec3 L, vec3 luz, float esp, float curva);   // G3
vec3 gPano(vec3 cor, vec3 N, vec3 T, vec3 V, vec3 L, vec3 luz, float fibra);      // G5
vec3 gFio(vec3 cor, vec3 T, vec3 N, vec3 V, vec3 L, vec3 luz, float raiz);        // G4: cabelo, barba, crina, cauda
```

- **Três materiais** — pele, pano, fio — e nenhum outro. A pele, a unha, o lábio e a boca dividem uma pilha de imagens; todos os panos
  dividem outra.
- **O anel do pescoço:** 32 pontos no nível de perto, 16 e 8 nos outros, no mesmo lugar, com a mesma normal, a mesma tangente e os mesmos
  pesos dos dois lados, abaixo da linha do colarinho. **Congelado na onda 0.** *(O rosto terminava em 32, o corpo começava em 24.)*
- **O uv da cabeça congelado na onda 2:** o cabelo, a barba e a pintura do rosto assentam nele.

### 4.6 As âncoras do pano e do fio

```js
// js/roupa.js — puro: a causa vira camadas
G.Roupa.camadas(v)                  // → [{ peca, jeito, tecido, tinta, barra, estado, adorno, porque }], de dentro para fora
G.Roupa.peca(nome, def)             // registros: a peça, a roupa de um ofício, o estado (gasto, molhado, remendado)
G.Roupa.oficio(nome, fn)            // fn(v) → a peça que o ofício põe por cima, com a causa
G.Roupa.cobre(v)                    // → 32 bits: as regiões do corpo tapadas (a pele debaixo não se desenha)
G.Roupa.gaiola(v, peca)             // → { nu, nv, w, h, presos, repouso, peso, dureza, capsulas, liga }: o que a física pega
// js/penteado.js — puro
G.Penteado.de(v, dress)             // → { corte, comprimento, textura, risca, volume, barba, adornos, porque }
G.Penteado.silhueta(v)              // o contorno para a multidão e a vista do deus
// js/laminas3d.js — a única máquina de fios
G.Laminas.poe(linha, conjunto, { corte, cor, raiz, ponta, balanco })   // gente e bicho; as crinas e a cauda pedem aqui
G.Cabelo3D.casco(corte)             // a forma cheia de longe (> 8 m) e da Média
G.Cabelo3D.forro(peca)              // como o cabelo achata debaixo do elmo, do véu, do capuz
```

- **No couro:** 24 âncoras na cabeça, 16 na mandíbula, 3 em cada sobrancelha, a borda das quatro pálpebras. São índices de pontos da
  cabeça-mestra: andam com o molde de cada um.
- **No corpo:** ombros, nuca, os dois peitos do broche, cinto (8 em volta), punhos, joelhos, tornozelos; e **uma cápsula por osso** (raio e
  meia altura, do molde), que o pano e o cabelo perguntam.
- **A física** é a pequena, com as assinaturas da natureza: `G.Fisica.pano({ nu, nv, w, h, presos, peso, dureza })` → `P.p`, `P.passo(dt,
  vento, capsulas)`, `P.dorme`; `G.Fisica.corda({ n, comp, presos, peso })`; `G.Fisica.TETO = { baixa: 0, media: 0.5, alta: 1.5, ultra: 2.5
  }` ms por quadro, **para todos**; daqui saem no máximo 0,8 na Alta (o resto espera as velas e os toldos). O `vento` é o `G.Ceu.wind()` de
  hoje até a natureza chegar.

### 4.7 As portas do movimento e do rosto

```js
Anim.jeito(v)                       // → { chave, cadencia, passada, bacia, tronco, braco, pe, cabeca }: o jeito de andar desta pessoa (15 a 20 famílias)
Anim.passos(v)                      // → os pés plantados: { X, Y, Z, lado, t, forca } (o som, a poeira, a marca)
Anim.olha(v, ponto, forca)          // olhos, depois cabeça, depois peito; a G3 desenha
Anim.mao(v, lado, pega, k)          // a pega (16) e o quanto está fechada; o dedo para na forma da coisa
G.ItemArt.pega(coisa)               // → { pega, abre, eixo, folga }: quem faz a coisa diz como se segura
G.Gesto.parte(nome, { fases, forca, corpo, maos, olhar, causa })   // a gramática: um gesto escrito como partitura
G.Tradutor.clipe(def)               // um clipe de hoje (45 ossos) → os 96, com o PONTO de contato guardado, não o ângulo
G.Rosto.fala(sons, tempos)          // a boca; e os acentos: [{ t, forca }], os mesmos da mão e da cabeça
```

- Canais novos, **opcionais**, nos clipes: `mao`, `maoL`, `pronL`, `pronR`, `pulso`, `clavL`, `clavR`, `espinha`. Um clipe de hoje, sem
  eles, continua a valer.
- **A troca de um gesto a outro** é por inércia (Bollo), em quatérnios, com a posição da mão no espaço quando ela segura algo.
- **O desvio na rua** (quem cruza com quem) é **só do desenho**, ≤ 15 cm, e **zero a menos de 3 m do jogador** e para quem luta ou fala com
  ele: senão o golpe acerta o ar.

### 4.7b O que um rosto tem de dizer (o pedido das Vidas à G3 e à G6; 29/12/2026)

A mira do dono é a ilusão de um cérebro em cada pessoa ([`patch23-as-vidas.md`](patch23-as-vidas.md) §0). Um cérebro lê-se num rosto **no
que ele segura, no que ele demora e para onde ele olha**, muito mais do que na alegria e na raiva inteiras. Por isso a lista das expressões
vem daqui, e não de um catálogo de caretas: a cabeça só está pronta quando estas dezesseis se leem.

| O que se lê | Como se vê (e em que ordem) | Pede |
|---|---|---|
| **reconheceu alguém** | as sobrancelhas sobem e descem num quinto de segundo, o queixo sobe um dedo, e só depois vem a cara que essa pessoa merece | `browUp` rápido |
| **está prestando atenção** | os olhos, depois a cabeça, depois o peito; um amigo olha-se três segundos, um estranho menos de um | a escada do `Anim.olha` |
| **está pensando** | o olhar foge para o lado e para baixo, a boca fecha de um lado, uma respiração antes de falar | `press`, `smileSide` |
| **está lembrando** | o olhar sobe e fica parado, sem ver o que tem à frente; volta com um piscar | `gazeY` |
| **duvida** | uma sobrancelha só, a pálpebra de baixo sobe, o queixo recua | **`browOne`**, **`lidLow`** |
| **desconfia** | os olhos estreitam sem sorriso e a cabeça vira um pouco para o lado, sem tirar os olhos | **`lidLow`** |
| **o sorriso de verdade** | os olhos primeiro (a maçã sobe, a pálpebra de baixo sobe), a boca um décimo de segundo depois; desfaz-se devagar, a boca antes dos olhos | **`cheek`** |
| **o sorriso de quem mente ou é só educado** | só a boca, um pouco torto, aparece e some depressa | `smile` sem `cheek` |
| **segura a raiva** | lábios apertados, a asa do nariz abre, o músculo do maxilar mexe; os olhos não saem de quem a causou | `press`, **`nostril`** |
| **segura o choro** | o queixo enruga e treme, os olhos enchem sem cair, olha para cima, engole | **`chin`**, `cry` até a metade |
| **segura o riso** | lábios apertados com a maçã subindo, o ar sai pelo nariz, olha para outro lado | `press` com **`cheek`** |
| **tem vergonha** | o olhar cai, o queixo cai, o rubor sobe do pescoço, a mão vai à nuca | `blush` |
| **tem ternura** | a cabeça inclina, os olhos amolecem (pálpebra de cima mais baixa), o sorriso pequeno | `cheek` a um terço |
| **sente desprezo ou inveja** | um canto só, por um instante, e já passou: aparece meio segundo antes da frase educada | `smileSide`, `sneer` |
| **está aliviada** | tudo se solta junto: a testa, os ombros, o ar | a soltura das outras |
| **está cansada, ou farta da conversa** | pálpebra pesada, o piscar lento, o olhar que vai para a porta | `blink` lento |

- **Cinco canais novos no fim da lista do `G.Rosto`** (os vinte de hoje ficam com o nome e o lugar): `browOne` (uma sobrancelha, com lado),
  `cheek` (a maçã que sobe, com o pé de galinha), `lidLow` (a pálpebra de baixo), `chin` (o queixo que enruga) e `nostril` (a asa do nariz).
- **O tempo é metade da expressão.** Nenhuma cara aparece num instante, salvo o susto; toda emoção tem chegada, sustento e saída, e quem a
  esconde deixa-a **vazar um quinto de segundo** antes de a cobrir. É esse vazamento que faz o jogador dizer «ela está escondendo alguma coisa».
- **O rosto nunca mente ao mundo:** ele mostra o que a pessoa sente de verdade (`G.Indole.humor`, os laços, o que ela sabe) e o que ela
  **quer** que se veja. A diferença entre os dois é uma decisão dela, com causa, nunca um sorteio do desenho.
- **Provas, além das da G3:** as dezesseis caras, no pai e na filha, a 1 m e a 3,4 m, mostradas sem nome a quem não as fez, com a lista das
  dezesseis à mão: onze certas a 3,4 m, treze a 1 m; e um filme de vinte segundos sem som de duas pessoas conversando, em que o leitor diz
  quem esconde alguma coisa.

### 4.8 Os pacotes

```js
// js/gente-corpo-1.js, js/roupa-romano.js, js/bicho-cavalo.js… — o molde do G.Nobre3D.receive e dos decomesh/movelmesh
G.Gente3D.recebe('roupa:romano', { v: 1, esq: 1, malhas: { nome: { n, niveis: [{ p, uv, bi, bw, idx }], eixos: { nome: deslocamentos } } }, tex: { … } })
G.Gente3D.want(nome)                // pede; um de cada vez; nunca pelo index.html
G.Gente3D.pronto(nome)
G.Gente3D.nova                      // a chave: 'velha' | 'nova'
```

- 16 bits por coordenada, a normal em octaedro, os deslocamentos em 8 bits por eixo com a sua faixa; os índices com diferença. `esq` =
  `G.Esqueleto.VERSAO`.
- **As imagens em blocos** (`js/blocos3d.js`, G1): BC1 para a cor, BC5 para o relevo, feitos **no aparelho ao abrir**, na fila; sem a
  extensão (celular), a de 512 sem compressão.
- Um pacote ≤ 8 MB; um povo inteiro (roupa e adornos) ≤ 5 MB.

### 4.9 O medidor e a fila (G1; a F8 herda)

```js
G.Medidor.liga(k)  G.Medidor.abre(nome)  G.Medidor.fecha(nome)   // ms de placa por tarefa, com EXT_disjoint_timer_query_webgl2; sem ela, o quadro inteiro
G.Fila.pede(nome, { prio, perto, passo })                        // passo(ms) → true ao acabar; 2 ms por quadro PARA TODOS: molde perto da câmera → natureza → pacotes
G.Niveis.de(v, d)                                                // → 'perto' | 'rua' | 'praca' | 'longe' | 'multidao', com histerese (e quem acaba de mudar fica 0,6 s: L-2811b); a pessoa INTEIRA troca junta
```

**O que a onda 0 acrescentou a estas portas:** um `perto()` que responde `null` diz que quem pediu já não existe, e o trabalho sai calado; o `G.Niveis.reparte` vem **antes** de toda
pergunta do quadro, com o terceiro valor `false` para quem nenhuma abertura mostra; e na vista do deus a fila só anda o que é da página (`pagina: true`).

**Com o olho numa sala, quem está do lado de fora só conta se uma abertura à vista o mostra**: `G.Realm.vista(x0, y0, z0, x1, y1, z1)` responde (L-2682; `true`
com o olho ao ar livre) — a pessoa, o bicho ou a coisa atrás das paredes não gasta molde, vaga nem triângulo. A sombra do sol continua inteira: o que se esconde
do olho pela porta `G.Realm.fora` volta para a imagem da sombra.

## 5. Os níveis, o orçamento e os tetos

**Aviso: nenhum número de placa foi medido numa placa de verdade.** São somas de estimativas, já cortadas pelas duas críticas. O protótipo
leva o medidor e é aberto no computador do dono: é a primeira medida que vale, e ela corrige esta seção.

### 5.1 A escada, uma só (× `QUAL.lod`: 0,5 Leve · 0,75 Média · 1 Alta · 1,4 Ultra; `js/realm3d.js:42-47`)

| Nível | Até | Corpo + cabeça + roupa + cabelo | Quantos, Alta / Ultra | O que tem |
|---|---|---|---|---|
| **perto** | 3 m | 50 mil triângulos (hoje, 11,7 mil) | 2 / 4 | tudo; **uma** vaga cara no quadro (poro, fio a fio, segunda sombra) |
| **rua** | 10 m | 14 mil | 10 / 16 | todos os ossos, expressões, lâminas até 8 m |
| **praça** | 26 m | 4 mil | 20 / 30 | 30 ossos; cabelo de casco; relevo dividido |
| **longe** | 60 m | 1,2 mil | 28 / 40 | 18 ossos, sem expressão |
| **multidão** | além | 300 | até 320 (hoje) | a postura do estado, o contorno do penteado e da roupa |

- **«Conversa»** é um degrau por cima do «perto» para até quatro pessoas que falam com o jogador ou entre si à frente dele: rosto a todo
  quadro, dedos, olhar.
- **A vaga cara é uma só** (≤ 1,5 ms na Alta, 3 na Ultra): um rosto, **ou** um cavalo, **ou** um urso. Divide a folga com os eventos da
  natureza.
- **Na Média:** cabeça de 2,6 mil, corpo de 4,8 mil, relevo de 512, cabelo de casco com franja, a aba de espessura na gola e na barra, sem
  cascas e sem física além da capa do corpo. Pagam por isso o molde somado uma vez e as **22 ou mais leituras por ponto** da roupa pintada,
  que saem (`js/body3d.js`, `b3paint`, ≈ 395–560).
- **Na Leve:** o corpo de 1,2 a 4 mil no lugar do de hoje, o mesmo custo, e o andar certo.
- **O corte fora da vista:** hoje nada é descartado (`frustumCulled = false`, `js/body3d.js:572`, `js/fauna3d.js:439`,
  `js/people3d.js:71-85`). As linhas fora do olho e da sombra saem da contagem: 30 a 50 % dos pontos.

### 5.2 O quadro, por cena (Alta, 1080p, ms de placa; para-se em 14 de 16,7)

| | Praça da cidade | Salão do palácio | Savana com manada | Conversa ao fogo |
|---|---|---|---|---|
| cidade ou sala, sombras, acabamento | 3,5 | 7,0 | 2,5 | 3,5 |
| **gente** | **4,0** | **4,5** (até 25) | 0,5 | **4,0** |
| **bichos** | **0,5** | — | **3,5** | — |
| céu, nuvens, ar | 1,5 | — | 2,0 | 1,5 |
| árvores e capim | 1,5 | — | 3,0 | 2,0 |
| chão | 1,0 | — | 1,5 | 1,0 |
| água, ou fogo, ou o que se vê pela porta | 0,5 | 1,5 | 0,5 | 1,0 |
| folga | 1,5 | 1,0 | 0,5 | 1,0 |
| **soma** | **14** | **14** | **14** | **14** |

**O teto deste patch (gente e bichos somados):** Leve **0 a mais**; Média **troca** (meta 0, teto +1); Alta **4,5**; Ultra **9**. O
contrato da natureza tem hoje 4,5 (Alta) e 10 (Ultra) para «cidade, gente, sombra e acabamento» juntos: **em cena de cidade, a natureza
cede** (na Alta ≈ 3,5; na Ultra ≈ 7). Escrever isto na tabela 6 de lá.

### 5.3 Os tetos

| | Alta | Ultra | Média |
|---|---|---|---|
| triângulos: gente / sombra dela / bichos / pelo | 450 / 100 / 200 / 120 mil | 700 / 150 / 300 / 360 mil | 160 / 40 / 60 / 0 mil |
| com um salão (350 mil) ou a natureza (900 mil) | ≈ 1,2 a 1,8 milhão | ≈ 3,5 milhões | — |
| chamadas de desenho: gente / bichos | 70 / 40 | 110 / 60 | 40 / 20 |
| bichos com esqueleto vivo / manada | 32 / 200 | 40 / 300 | 16 / 80 |
| processador, ms: gente / bichos / panos e cordas | 1,2 (teto 2,0) / 1,0 / 0,8 | 1,8 (teto 2,0) / 1,5 / 1,4 | 0,8 / 0,5 / 0,3 |
| memória na placa | meta 90 MB, **teto 200** | meta 240 MB, **teto 450** | 45 MB |
| pessoas montadas por quadro | 1 | 2 | 1 |

- **O ritmo por distância paga o processador:** perto a cada quadro (≈ 70 µs por pessoa com um gesto, medido na onda 0; 30 só com a pose), rua a cada dois, praça a cada quatro (≈ 30 e 12
  µs). O pé plantado é sempre do quadro.
- **As imagens por material: ≤ 14** (regra 830 da natureza). As do mundo já gastam oito a dez (a sombra do sol, a das chamas, o volume de
  dentro, o céu, a névoa, o molhado, o quadro do vento). **Restam quatro para nós, em pilhas:** o molde, o relevo, a cor e a matéria, o
  detalhe. Cada material entrega a sua lista **antes** de ser escrito; a conta verdadeira é lida do programa compilado. Ao ar livre, a
  versão sem os volumes de dentro (`GX_NOVOL`, `js/ceu3d.js:285`).
- **Os arquivos: meta 64 MB, e saem ≈ 11** (`bodymesh.js` 2,3 e `faunamesh.js` 9,1): corpo e rosto 12, cabelo e o que vai na cabeça 8,
  roupa 24 (4 por povo), metal 4, bichos 16. *(O engenheiro estimava 80; vale o menor. **Acima de 64, só com o sim do dono e as duas fotos
  que o justifiquem.**)*
- **Na memória, no máximo dois povos vestidos em figura alta** e quatro famílias de bichos; o visitante usa a menor.

**O que cede, nesta ordem:** (1) as camadas do pelo; (2) as segundas imagens da roupa e os panos com física; (3) as figuras grandes de
bicho; (4) as lâminas além de 5 m; (5) as dobras miúdas e a ruga fina; (6) quantos no degrau «conversa»; (7) a natureza dentro da cidade.
**Não cede:** a forma, a proporção, a diferença entre as pessoas, o andar, a luz que segue a forma, a sombra recebida.

## 6. A ponte: como o jogo de hoje atravessa, passo a passo

**O jogo se joga no fim de cada onda, e o corpo novo fica atrás da chave até ganhar em todas as vistas.**

1. **As fotos de «antes»** (as 34, em Média, Alta e Ultra), antes de alguém tocar num arquivo. É a única régua que não mente.
2. **O `people3d.js` partido** (bichos para o `feras3d.js`): só mudança de lugar; a imagem igual, o `vida-custo` igual.
3. **Os números num lugar só:** código, geradores e provas leem `js/esqueleto.js` com os valores **de hoje**; a imagem tem de sair igual
   ponto a ponto. É a metade segura da mudança perigosa.
4. **A tabela dos apelidos** (45 → 96): cada osso velho aponta para um novo; `G.Tradutor` prova com todos os clipes (327 gestos e 124 gêmeos) que a pose traduzida,
   desenhada no **corpo velho**, dá a pose velha (≤ 2 mm, ≤ 1°).
5. **O corpo novo ao lado,** `G.Gente3D.nova = 'nova'`, na **vila de ensaio** (o modo desenvolvedor, F2): o mesmo mundo, a mesma gente, uma
   tecla troca. O jogo publicado continua com o velho.
6. **Os clipes no corpo novo:** o tradutor guarda **o ponto do contato** (a mão no cabo, a testa no chão, o lábio na caneca), não o ângulo,
   e o braço refaz a conta. O que ficar feio entra na lista dos 60 refeitos. **Nenhum some**: regras 116 a 118 e 306 continuam.
7. **As coisas nas mãos:** cada tipo do `G.Itens.KINDS` ganha a sua pega; o `itens-arte` e o `maos.js` passam por todas. **O elmo e a
   couraça foram moldados no ombro largo**: cada um é provado de novo, e a altura do assento, a cama e a sela também (o quadril sobe 5 cm).
8. **As provas** (a lista em 6.1) passam a ler as medidas do `js/esqueleto.js`; onde a medida **era** o defeito (0,235), a prova muda
   junto, com a linha no AUDIT que diz por quê.
9. **O dia da troca** (fim da onda 4): a chave padrão vira «nova» para o **mundo inteiro**. O romano com a sua roupa; os outros cinco no
   corpo novo com **seis peças comuns** — túnica curta, túnica longa, saia, calça, manto, avental — na cor e na barra que o `G.Atmos.dress`
   já diz. O velho fica atrás da chave por uma versão.
10. **O velho sai** no começo da onda 5: `bodymesh.js`, os 49 alvos do `feicao.js`, o `b3paint` da roupa, os ossos `lid*`. **Nunca dois
    corpos para sempre.**
11. **Os bichos trocam por família** (`G.Fauna3D.novo(especie)`), porque uma espécie nova ao lado de outra velha não dói tanto quanto
    gente. A `faunamesh.js` sai na onda 8.
12. **Os saves:** o esqueleto, a malha e a roupa não vão no save, e nada muda. Vão os 20 genes (`Ge.fill`, no load) e a pelagem
    (`packAnimal`). Provas: o `qa/oldsave_7.json`, um save da versão no ar, os sete mundos prontos. Os mundos prontos **não** são gerados
    de novo por isto; a natureza e as fontes já vão gerá-los.

### 6.1 As provas de hoje que atravessam

`qa/visual/corpo-rig.js`, `rostos.js`, `rostos-fotos.js`, `maos.js`, `andar.js`, `gestos-vida.js`, `vestir.js`, `itens-arte.js`,
`folha-vida.js`, `retrato.js`, `gente-deus.js`, `bichos.js`, `bichos-pose.js`, `bichos-olhos.js`, `bichos-gestos.js`, `bichos-pisca.js`,
`dragao.js`; `qa/genoma.js`, `solto.js`, `vida3d.js`, `vida-custo.js` (teto 4 → **2 ms** na Alta), `dentro-gente.js`, `corpo-fera.js`,
`combate.js` (o c12: o mundo sem corpo igual), `interacao.js`. **Nenhuma é apagada**; as que medem o defeito velho mudam de número, com o
porquê.

## 7. O estilo, em regra

**«Escultura pintada viva».**

| A regra | O número que a prova mede |
|---|---|
| A proporção | 7 a 7,5 cabeças já com o cabelo; cabeça ≤ +5 %, olho ≤ +8 % do real; ombros ≤ duas alturas de cabeça |
| O detalhe 10/30/60 | um décimo da figura no máximo; seis décimos lisos; o poro só a menos de 2 m |
| A cor | do rosado e do oliva ao marrom profundo; o matiz fora da faixa do laranja saturado; sangue no nariz, na orelha, nos dedos, no joelho |
| O olho | em repouso a pálpebra cobre a borda de cima da íris; o olho nunca fica parado mais de 1,2 s perto; nenhum branco em volta |
| O rosto agindo | boca, bochecha e pálpebra juntas; pelo menos três regiões em toda expressão |
| O torto | nenhum rosto simétrico; assimetria de 1 a 3 mm |
| O traço | um traço marcante por pessoa; nunca dois eixos no extremo |
| A luz | recebe a sombra e a cor da sala; a trama do pano com a finura da pedra ao lado |

- **As palavras de recusa do crítico:** máscara, susto, inchado, plástico, laranja, «todos irmãos», manequim, boneco. Uma só, e a peça
  volta.
- **O povo se lê pelo corte, pelo cabelo e pelo metal**, com um sinal a 25 m; nunca pela cara. O cocar só para quem o mundo diz que o
  merece.
- **A roupa se destaca do seu próprio salão:** linho branco contra o azul egípcio, lã vermelha contra a madeira nórdica, azul e açafrão
  contra o mármore grego.
- **O bicho:** pupila da espécie, nada de sorriso, tufo onde a natureza põe tufo, a pata que carrega o corpo. Pose de barro com a tabela de
  medidas ao lado.

### 7.1 As trinta e quatro vistas (o mesmo mundo, hora e câmera; Média, Alta, Ultra; (f) = também um filme de 10 s)

| Vista | O quê | Vista | O quê |
|---|---|---|---|
| gb-01 | rosto a 1 m junto ao fogo | gb-18 | abraço e choro num enterro (f) |
| gb-02 | o mesmo rosto ao meio-dia na rua | gb-19 | gente molhada na chuva e tremendo de frio (f) |
| gb-03 | rosto contra o sol | gb-20 | a vista do deus sobre a praça |
| gb-04 | três gerações a 2 m | gb-21 | cavalo parado a 2 m, manhã |
| gb-05 | a mesma pessoa aos 5, 15, 30, 45, 60, 75 | gb-22 | galope de lado (f) |
| gb-06 | os seis povos em fila a 3,4 m, frente e costas | gb-23 | cavalo que freia e vira (f) |
| gb-07 | os corpos: gordo, magro, forte, grávida, muleta, nanismo, curvado | gb-24 | terreiro: galinha, cão, ovelha, porco, a 3 m (f) |
| gb-08 | as idades, do colo aos 80 | gb-25 | vaca que se deita e se levanta (f) |
| gb-09 | mãos: caneca, martelo, pão, a 60 cm | gb-26 | os olhos do lobo, noite, com a tocha (f) |
| gb-10 | quarenta rostos em barro, sem cabelo | gb-27 | urso molhado que se sacode (f) |
| gb-11 | feira ao meio-dia, de 10 a 25 m | gb-28 | leões na caça, no capim (f) |
| gb-12 | festa à noite (f) | gb-29 | manada ao pôr do sol, a 60 m (f) |
| gb-13 | audiência no salão do trono, quem governa sentado | gb-30 | potro com a égua, filhote com a mãe |
| gb-14 | o andar de cinco pessoas: lado, frente, costas (f) | gb-31 | criança com o cão |
| gb-15 | escada com carga (f) | gb-32 | águia contra o céu |
| gb-16 | o martelo do ferreiro (f) | gb-33 | dragão que pousa (f) |
| gb-17 | discussão a dois (f) | **gb-34** | **a conversa na tela do celular, na Média** |

O «novo ganha em todas as vistas» quer dizer: nas gb-01 a gb-20 e na gb-34, quem não fez escolhe o novo às cegas, em cada uma.

## 8. As ondas

| Onda | G1 fundação | G2 corpo | G3 cabeça | G4 fios | G5 roupa | G6 movimento | G7 bichos | G8 mov. bichos |
|---|---|---|---|---|---|---|---|---|
| **0 Os consertos** ● | fotos, medidor, fila, níveis, blocos, a chave | a linha, o anel, o molde vazio; **a criança** | os genes (escritos, desligados); laranja, pálpebra, luz que segue | as âncoras | as portas; a física | `esqueleto.js`, números num lugar só | sombra recebida | `people3d` partido; **patas, galope, filhote** |
| **1 O protótipo** ■ | a página privada | busto, um braço, uma mão, 3 moldes | duas cabeças, pele, olho | o preso e o **curto** | o pedaço, depois a túnica | 5 que andam; a mão na caneca | cavalo em barro | o passo dele |
| **2 O corpo** | a vila de ensaio | **corpo, mãos, pés; os 8 corpos** | o barro das idades | o curto | a túnica em 3 poses | **o andar, o tradutor** | cavalo, cão, lobo | passo, virar, frear |
| **3 A cabeça** | os blocos na Média | bebê e adolescente | **idades, pele, olho, genes, expressões** | 14 cortes comuns, barba | o ateliê do romano | olhar, ficar de pé | pelagem com genes | o cavaleiro |
| **4 O romano** ● | **a troca**, a vista do deus | costuras, elmos | a boca | 8 cortes romanos | **romano inteiro**, 6 peças comuns, 15 acessórios | os jeitos de andar | **cavalo, cão, lobo** | sela, carroça, coleira |
| **5 A vida** ● | o velho sai | os contatos | lágrima, suor, fala | molhado, amassado | molhado, gasto | **60 gestos**, mãos, pares, crianças | **boi, ovelha, cabra, porco, galinha, gatos** | o contato gente-bicho |
| **6 Os povos** ●● | a vista do deus de cada um | — | pintura do rosto | os cortes dos cinco | **grego e nórdico; cidades; egípcio e asteca** | dança e cumprimento de cada povo | o pelo em cascas | a manada |
| **7 As marcas** ● | o celular medido | nanismo, curvado, queimadura | olho leitoso, vitiligo, albinismo | calvas, raspados | armaduras, muletas, manga presa | o corpo que compensa | **urso, elefante, girafa, cervo, aves, cobra** | tromba, asa, luta |
| **8 O fecho** ● | limpeza, os cinco filmes, a soma medida | — | — | — | — | — | **o dragão** | **o dragão** |

● = publica. ■ = a parada do dono: **nada segue sem o sim dele.** (A da onda 1, o pai e a filha: sim, em 29/12/2026.)

- **A onda 0 não se pula.** Tudo que nela se congela (a lista dos ossos, a pose, o anel, as idades, os genes, a escada, a linha, os donos)
  é o que, mudado depois, joga fora a roupa e o cabelo já feitos.
- **A criança vem primeiro de tudo**, no jogo de hoje: abaixo dos 13 anos, sem busto, sem cintura, tronco reto, roupa solta. É uma decisão
  da `F.of` e do desenho da roupa, não uma escultura.
- **Os bichos correm ao lado** desde a onda 1: quase não dividem arquivo com a gente.
- **A cada publicação**: o filme na Ultra **e** a gb-34 na Média; a vista do deus refeita **na mesma leva**, dos corpos novos; as medidas
  de tempo escritas no contrato.
- **Egípcio e asteca esperam a frente Y** (linho, algodão, maguey, garança, pastel, açafrão, múrice, cochonilha; e o cabelo da peruca). Se
  ela atrasar, vestem lã crua, couro e pele, e a onda 6 publica os outros três.

## 9. As frentes, uma a uma

**As provas curtas, só as da parte mexida** (D-666); as longas, «antes da versão». Cada `qa/X-inv.js` novo entra pelo `node
qa/junta-inv.js`. Os números sem dono na lista são a reserva da frente.

### G1 — A fundação e o fecho (regras 850–859 · D-1410–1419 · L-2800–2811 · T-2640–2649)

- **Regras:** 850 nenhum pacote de gente ou bicho no `index.html` · 851 a escada das distâncias só no `niveis3d.js` · 852 trabalho em
  fatias só pela `G.Fila` · 853 a chave `G.Gente3D.nova` lida só nas portas nomeadas · 854 toda imagem de gente e bicho passa pelo
  `blocos3d.js` · 855 a vista do deus lê o corpo, o penteado e a roupa pelas mesmas portas do 3D · 856 o mesmo material nunca passa de 14
  imagens · 857–859 reserva.
- **Decisões:** D-1410 a escada única e a pessoa inteira que troca junta · 1411 o orçamento por cena · 1412 a vaga cara única · 1413 a
  troca do mundo inteiro num dia só · 1414 os blocos feitos no aparelho · 1415 o teto de 64 MB · 1416 a figura do deus refeita a cada leva.
- **Provas:** `qa/visual/gente-fotos.js` (as 34, no molde da `natureza.js`, pela fila `bash qa/navegador.sh`) · `qa/gente-niveis.js`
  (nenhuma troca em pedaços; a histerese; quantos em cada nível) · `qa/gente-igual.js` (**o mesmo mundo com 'velha' e 'nova': o save byte a
  byte igual depois de 3 dias**, no molde do `det3`) · `qa/visual/gente-custo.js` (os tetos de 5.3 contados em Node; os ms pelo medidor na
  placa do dono).

### G2 — O corpo (regras 860–869 · D-1420–1429 · L-2812–2823 · T-2650–2659)

- **Entrega:** o corpo de homem e o de mulher na mesma topologia, as onze idades, os onze eixos, as 16 corretivas; a mão de 15 falanges com
  palma e unha; o pé com arco e dedos; o gordo, o magro, o forte, a grávida, o curvado e o nanismo **esculpidos**, não esticados; os cotos;
  o corpo sem vida.
- **Regras:** 860 só a G2 escreve no `body3d.js` e no `molde3d.js` · 861 o molde só depende da assinatura (`Molde3D.sig`), e ela é pura ·
  862 nenhuma medida do corpo fora do `esqueleto.js` · 863 a normal gira com o osso · 864 a pele coberta (`Roupa.cobre`) não é desenhada ·
  865–869 reserva.
- **Decisões:** D-1420 dois pontos por osso · 1421 o molde somado uma vez · 1422 o anel de 32, 16 e 8 · 1423 a topologia única (homem,
  mulher, criança: os mesmos pontos) · 1424 as onze idades · 1425 os corpos raros são eixos esculpidos.
- **Provas:** `qa/visual/corpo-medidas.js` (as faixas humanas por idade e sexo, nos extremos dos eixos) · `corpo-anel.js` (a costura do
  pescoço e dos ombros ≤ 0,1 mm e a normal ≤ 0,5° em toda idade e todo eixo) · `corpo-dobra.js` (cotovelo a 140°, joelho a 130°, braço ao
  alto: o volume perde ≤ 6 %, nada se atravessa) · **`corpo-silhueta.js`** (gordo, magro, forte, grávida, velho reconhecidos pela sombra
  preta a 10 m; a separação medida).
- **Na Média:** a mesma forma em 4,8 mil triângulos, com o relevo de 512.

### G3 — A cabeça (regras 870–879 · D-1430–1439 · L-2824–2835 · T-2660–2669)

- **Entrega:** a cabeça-mestra em planos, com a boca por dentro (dentes, gengiva, língua) e a orelha de verdade; o olho em duas peças (o
  globo e a córnea molhada), com a pálpebra que segue; a pele com a luz que se espalha por tabela (o ângulo e a curva), o sangue nas
  pontas, a orelha acesa contra o sol, o brilho em dois tamanhos, o suor, a lágrima, a sujeira; a volta suave da luz.
- **Regras:** 870 os genes novos só no fim da lista, e os 58 primeiros caracteres nunca mudam num load · 871 só `eixos.js` e `feicao.js`
  leem o genoma no desenho (reforça a 203) · 872 cada eixo tem o seu gene ou a sua causa escrita · 873 a pálpebra é forma, nunca osso · 874
  nenhuma cor de pele fora da `gPele` · 875 os canais do rosto só os do `G.Rosto` · 876–879 reserva.
- **Decisões:** D-1430 24 eixos em vez de 36 · 1431 os 20 genes de uma vez · 1432 o traço marcante · 1433 o tamanho do olho (**do dono**) ·
  1434 a tabela da pele no lugar de borrar a tela · 1435 as cinco bocas · 1436 os genes novos de um save de antes pela conta de hoje.
- **Provas:** `qa/visual/rosto-gente.js` (olho, cabeça, boca e pálpebra nas faixas do 7; o branco nunca por cima da íris; nenhum eixo sem
  efeito a 3,4 m; as expressões movem três regiões) · **`rosto-gemeos.js`** (40 pessoas: < 3 pares confundidos; a medida em Node e a folha
  para o crítico) · **`rosto-familia.js`** (quatro casais e os filhos: ≥ metade dos observadores acerta) · **`rosto-vida.js`** (a mesma
  pessoa aos 5, 15, 30, 45, 60 e 75, juntada entre outras) · `qa/genoma.js` com 56, 58 e 98 letras.
- **Na Média:** 2,6 mil triângulos, a mesma tabela da pele numa conta curta, sem poro.

### G4 — Os fios (regras 880–889 · D-1440–1449 · L-2836–2847 · T-2670–2679)

- **Entrega:** os fios crescidos no Blender e assados em lâminas; quatro texturas (liso, ondulado, cacheado, crespo) e oito mechas; **24
  cortes de base**, que com o comprimento, a risca, o volume e os adornos dão cerca de **30 penteados** e 15 a 20 silhuetas numa praça;
  barbas, sobrancelhas e cílios; a linha da testa irregular; o grisalho fio a fio; o cabelo que se achata, molha, prende e balança. E o
  mesmo para a crina, a juba e a cauda.
- **O curto é o primeiro.** O ensaio (`scratchpad/gente/cabelo/fios.png`) deixou o comprido, o grisalho e o crespo bons, e o curto em
  riscos. Couro pintado da cor do cabelo, fios em duas camadas, a borda da testa. **Cinco rodadas; senão, casco esculpido em mechas largas
  com franja de fio.**
- **Regras:** 880 toda lâmina de gente e de bicho só pelo `laminas3d.js` · 881 o penteado só pelo `Penteado.de`, com o porquê · 882 o
  `penteado.js` é puro · 883 nenhum adorno sem fonte no povo · 884 além de 8 m, só casco · 885–889 reserva.
- **Decisões:** D-1440 a máquina única · 1441 as lâminas sem ordenar (recorte com cobertura e desvio por lâmina) · 1442 o plano B do curto
  · 1443 24 cortes de base · 1444 a peruca só com o cabelo que alguém deu ou vendeu (até lá, não há) · 1445 a barba trançada, rara.
- **Provas:** `qa/visual/cabelo-careca.js` (nenhum couro à mostra fora da risca e da calva, em 8 ângulos) · `cabelo-longe.js` (a área do
  cabelo não some nem incha entre níveis: ± 5 %) · `cabelo-elmo.js` (nada fura elmo, véu, capuz) · a folha dos 30 para o dono.

### G5 — A roupa e os adornos (regras 890–899 · D-1450–1459 · L-2848–2859 · T-2680–2689)

- **Entrega:** o ateliê (`arte/roupa/`): o molde de cada peça, costurado e assentado por XPBD em C com ligações longas, sobre o corpo de
  cada caimento; a gola, a manga e a barra com espessura; a matéria (lã, linho, algodão, seda, couro, pele, palha), a trama numa pilha
  dividida, a barra e a tinta por cima; elmos, couraças, fíbulas, contas. **15 acessórios simples**: bolsa, alforje, cesto, xale, avental,
  faixa, fita, contas pobres, pulseira de corda, cinto de ferramentas, sacola de pão, chapéu de palha, lenço, manta, a pintura do rosto.
- **O portão do pano:** **uma** túnica romana que o crítico chame de «pano»: esticão médio ≤ 2 %, máximo ≤ 6 %, nenhuma nervura no sentido
  da malha, três ou quatro dobras grandes que nascem do ombro e do cinto. *(O ensaio de hoje estica de 6 a 15 % e tem um risco diagonal
  falso: `scratchpad/gente/roupa/d.png`.)* Se falhar depois de um esforço limitado: as grandes dobras esculpidas com o forno dos palácios,
  e o cálculo só as assenta.
- **O plano por povo:** 24 peças de base × 3 caimentos (magro, médio, gordo ou grávida), o romano com 30 a 35 peças ao todo; a toga, o
  linho plissado e a capa de penas **por regra**, à mão. Meta: 12 a 15 silhuetas de roupa numa praça.
- **Regras:** 890 toda roupa desenhada sai de `Roupa.camadas`, com o porquê · 891 tecido, tinta e metal só pelo que o povo teve · 892 o
  `roupa.js` é puro · 893 `fisica.js` puro, e pano com física só pelo `Pano3D.pede` ou pela `Roupa.gaiola` · 894 o elmo e a couraça são os
  do `G.ItemArt` · 895 a pele coberta diz-se em `Roupa.cobre` · 896 o teto da física é um só · 897–899 reserva.
- **Decisões:** D-1450 o ateliê do pano nosso, em C, fora do jogo · 1451 o portão da túnica · 1452 as seis peças comuns da troca · 1453 a
  figura de 1024 só para as seis peças mais vistas · 1454 a física pequena nasce aqui · 1455 o sinal a 25 m de cada povo · 1456 armadura:
  uma rica e uma pobre por povo.
- **Provas:** `qa/visual/roupa-fura.js` (nenhuma pele atravessa a roupa nos 8 corpos e em 24 poses de clipe) · `roupa-pano.js` (o esticão e
  a nervura, medidos no pacote) · `roupa-causa.js` (cada camada com o seu porquê; nenhuma tinta que o povo não tem) · `qa/fisica.js` (30,
  60 e 144 quadros a 1 cm; parado, tremor < 1 mm; o teto) · `qa/roupa.js` de hoje.

### G6 — O movimento da gente (regras 900–909 · D-1460–1469 · L-2860–2871 · T-2690–2699)

- **O andar, em números** (`js/anim-gait.js:55`; hoje o joelho em apoio fica entre 21° e 31°): joelho **5° no contato**, 16° a 12–15 %, 5°
  a 40 %, 35° na saída da ponta, 60° a 73 %; a bacia que gira e inclina; o ombro em sentido contrário; o pé que rola do calcanhar ao dedão;
  o escorregão < 3 mm. Fukuchi, Fukuchi e Duarte servem de **régua no juiz**, nunca de curva copiada.
- **Virar** (hoje, gira como um poste): os olhos primeiro, a cabeça ≥ 0,15 s à frente do peito, depois a bacia, depois os pés em 2 ou 3
  passos. **Ficar de pé:** o peso numa perna, a troca a cada 8 a 25 s.
- **Os 327 gestos** (e 124 gêmeos, a outra mão): hoje 94 % dos canais têm o seu extremo no mesmo instante, e 12 atos usam o mesmo «talk». O tradutor escalona tronco,
  ombro, cotovelo e punho; **60 são refeitos**, na ordem do dono: tremer, esfregar as mãos, abanar, enxugar a testa, repreender um filho, o
  bêbado, lamentar um morto, comemorar, conversar em pé e sentado, o carinho; depois os de sala e de rua. O gesto de ofício fica para cada
  ofício.
- **As mãos:** 16 pegas em `anim-maos.js` (da taxonomia de Feix), duas quantidades por mão (abrir e enrolar) e o dedo que para na forma da
  coisa: **< 5 mm**.
- **Regras:** 900 a lista dos ossos só no `esqueleto.js`, com a versão · 901 nenhum clipe escreve um ajudante · 902 as pegas só no
  `anim-maos.js`, e cada coisa segurada tem a sua · 903 o jeito de andar é do id e das causas, sem sorteio · 904 o contato de um clipe é um
  ponto, não um ângulo · 905 o desvio só no desenho, e zero a menos de 3 m do jogador · 906 o olhar só pelo `Anim.olha` · 907–909 reserva.
- **Decisões:** D-1460 96 lugares, sem pálpebra · 1461 a pose de repouso a 34° · 1462 os 15 a 20 jeitos · 1463 os 60 gestos e a ordem ·
  1464 a gramática para os ofícios · 1465 três quedas de ensaio por física, um dia; senão, seis por regra.
- **Provas:** `andar.js` (as faixas acima) · `gestos-vida.js` + `gesto-poste.js` (nenhum clipe com mais da metade dos canais no mesmo
  extremo) · `maos.js` (toda coisa do catálogo, < 5 mm) · `tradutor.js` (todos os clipes no corpo velho: ≤ 2 mm) · `virar.js` ·
  `jeito-costas.js` (três conhecidos entre dez, pelas costas) · `vida-custo.js` ≤ 2 ms.

### G7 — Os bichos (regras 910–919 · D-1470–1479 · L-2872–2883 · T-2700–2709)

- **Entrega:** sete famílias primeiro — cavalo · cão e lobo · boi · ovelha e cabra · porco · gatos e leão · galinha —, cada uma do osso
  para fora (osso, músculo, gordura, pele), com macho, fêmea e filhote próprios, quatro níveis, o relevo por família (16 no fim) e a
  pintura por espécie. **20 espécies no primeiro lote.** Depois urso, elefante, girafa, cervo, aves, cobra, crocodilo; por último, o dragão
  (35 mil triângulos).
- **A ordem da feiura de hoje** (`arte/fauna_forma.py:192, 311, 344-440, 481, 593`): a leoa que usa a malha do leão, a juba em massa, o
  rabo-saco, a ovelha sem boca, a galinha com folha por asa.
- **O pelo:** 8 cascas na Alta e 14 na Ultra, **a menos de 6 m, dois bichos por vez**, sobre o nível de 2,5 mil triângulos; urso, lobo,
  ovelha e leão. De 6 a 14 m, quatro; além, a pintura e os tufos na silhueta. Entra **depois** da medida no computador do dono.
- **Regras:** 910 a pelagem só o `pelagem.js` escreve, no nascimento e no load, sem `G.R` · 911 as malhas só por `Fauna3D.modelo` · 912 a
  cor e a marca nunca lidas por um módulo do mundo · 913 `pelo3d.js` só faz cascas (o fio é do `laminas3d.js`) · 914 escultura nova a ≤ 5 %
  do `Co.DIM`, ou o `DIM` muda com a sua linha no AUDIT · 915–919 reserva.
- **Decisões:** D-1470 sete famílias primeiro, as do povoado antes das da caça · 1471 os 12 genes da pelagem · 1472 a leoa e o potro têm
  corpo próprio · 1473 o pelo só perto · 1474 figura de 2048 só no cavalo, leão, lobo e dragão · 1475 os peixes e os miúdos por último.
- **Provas:** `qa/visual/bichos-medidas.js` (as proporções da espécie; o contorno a 5 %) · `bichos.js`, `bichos-olhos.js`,
  `bichos-pisca.js` · `qa/pelagem.js` (potros de cem casais; o save de antes; dois loads iguais; o mundo igual) · `qa/fauna.js` f2 (o
  equilíbrio não se mexe).

### G8 — O movimento dos bichos (regras 920–929 · D-1480–1489 · L-2884–2899 · T-2710–2719)

- **O conserto da onda 0** (`js/fauna-anim.js:56-62`): a ordem do passo é a **lateral** — trás E 0; frente E 0,20–0,25; trás D 0,50; frente
  D 0,70–0,75. Hoje é a diagonal, a do macaco. A girafa e o camelo, 0,10–0,15; o macaco fica na diagonal; **o elefante não trota**; o
  galope com o voo **encolhido** (cavalo, boi), dois voos nos gatos rápidos e na gazela. O filhote anda com o passo da perna **dele**
  (`js/people3d.js:2197` lê a escala; `js/fauna-anim.js:165` mede a perna do adulto).
- **O corpo novo:** passada por perna ≈ 2,4 · F^0,34 e tempo de chão ≈ 0,52 · F^−0,14, com F a velocidade relativa ao tamanho *(conferir na
  fonte antes de usar)*; a sola a ≤ 3 mm na reta e ≤ 10 mm na curva; a patada de socorro quando a perna chega a 97 % do alcance; a troca de
  andar **sem pulo** (hoje o pé salta de 107 a 128 cm); virar com a cabeça primeiro e a espinha depois; frear sentando.
- **A manada:** 24 ossos, 8 ciclos de 24 quadros assados em textura (≈ 110 KB por espécie), o susto que passa de vizinho a vizinho pelo que
  o mundo já diz.
- **A gente e os bichos:** o cavaleiro lê o `Passo.corpo` e a âncora da sela; o boi puxa pela canga e o carro responde
  (`js/things3d.js:134-140`); a coleira do bicho ao desenho cai de 35 para **15 cm a menos de 4 m**; a mão no pescoço, o abraço no cão, a
  ordenha, a tosquia, a corda.
- **Regras:** 920 a lista dos ossos só no `bicho-ossos.js` · 921 a fase dos pés só no `passo.js` · 922 quem monta ou puxa pergunta às
  âncoras · 923 a manada lê só o ciclo assado · 924 nenhum gesto de bicho fora do `G.Gestos` (reforça a 92) · 925–929 reserva.
- **Decisões:** D-1480 72 lugares, 56 guiados · 1481 a ordem lateral · 1482 a manada única (24 × 8 × 24) · 1483 10 a 12 jeitos de família ·
  1484 o contato gente-bicho é daqui · 1485 o dragão por último.
- **Provas:** `bichos-pose.js` (com o escorregão de 25 % a ≤ 3 mm) · `bichos-passo.js` (as fases de cada família, as trocas, o filhote) ·
  `bichos-gestos.js` · `bichos-contato.js` (a mão a < 1 cm do pelo; o cavaleiro assentado) · `corpo-fera.js` · `manada-custo.js`.

## 10. O primeiro protótipo: «O pai e a filha»

**A dúvida que ele responde: sabemos fazer, só com código, um rosto que alguém ache bonito e não chame de boneco?** Todo o resto é
trabalho. Uma mão pode começar amanhã, com a máquina livre, sem esperar a onda 0: ele **não** usa o esqueleto novo, só a cabeça-mestra e as
portas de barro.

**O que é:** duas pessoas da mesma família, da cintura para cima, no jogo de verdade — um homem de 62 anos e a filha de 30, romanos, num
mundo pronto. Ela tem **o nariz e o queixo dele**. As duas cabeças saem da **mesma** cabeça-mestra: prova que é uma máquina de gente, e não
duas esculturas.

**Exatamente o que contém:** as duas cabeças; pescoço, ombros, um braço e uma mão em cada um, a dele fechada na caneca do jogo; a pele e o
olho novos; o cabelo dela longo e preso, o dele **curto, grisalho e ralo** com barba de três dias; um pedaço de túnica de lã com dobras no
ombro; a vida mínima: respirar, piscar, olhar um para o outro, um quase sorriso. **Não contém:** corpo inteiro, andar, outras idades,
outros povos.

**Como começar amanhã:**

1. `arte/gente/cabeca.py`: a cabeça de 20 anos como **campo sólido** com planos (osso, depois músculo, depois pele), em metros, olho em x =
   ±0,032 e y ≈ 1,70, no quadro da malha de hoje (`EYE`, `js/feicao.js:31`), na mesma altura da `head()` de hoje
   (`arte/corpo_forma.py:112-138`). Primeiro o crânio e os planos da máscara; **sem boca aberta, sem poro**.
2. A malha de quatro lados por projeção (o `atelie.py` dos palácios já reduz e assa); a borda do pescoço em 32 pontos.
3. `cabeca_eixos.py`: seis eixos esculpidos que bastem para os dois — comprimento e ponte do nariz, largura e saliência do queixo, maçãs,
   arcada —, e duas idades (30 e 62).
4. O relevo no `arte/nobre/forno.py`, em 1024. **Barro cinza, 8 ângulos, 3 luzes, no estúdio (`qa/visual/estudio.js`).** Aqui para e chama
   o crítico.
5. Só então a pele (a tabela por ângulo e curva), o olho em duas peças, o cabelo, o pedaço de pano.
6. No jogo: as duas figuras postas pela mão no salão grego ao fogo e na rua ao meio-dia, a 1, a 3,4 e a 12 m, na Alta **e na Média**, com
   duas pessoas **de hoje** ao lado, na mesma luz.

**Três portões, cada um só abre se o anterior passar:** (1) barro; (2) pele, olho, cabelo e pano no mesmo fundo; (3) no jogo.

**Passa se:** quem não fez diz a idade de cada um com erro menor que dez anos e o parentesco **sem ajuda**, e nenhuma palavra proibida;
olho, cabeça, boca e ombro nas faixas do 7; o material com ≤ 14 imagens. **O dono recebe** a foto do antes e do depois na mesma luz, o
vídeo de vinte segundos, a cena para abrir no celular, e a folha com o mesmo rosto em três tamanhos de olho (o real, 4 % e 8 % maior).

**Quando parar:** depois de ≈ 20 rodadas de crítica, se ainda parecer boneco, para-se e diz-se ao dono. O caminho de reserva: rostos mais
simplificados, mais perto das estátuas dos palácios, que já convencem. **E se a dúvida for o cabelo ou o pano, eles saem do protótipo e ele
segue:** o rosto é que decide.

**O segundo tempo, só depois do sim do dono — que veio em 29/12/2026, vendo a cena no jogo («Ficou lindo… Ficou incrível, cara. Parabéns»): está livre para abrir** (o que o engenheiro pedia, e que testa o **custo**): o mesmo homem inteiro, no esqueleto novo
— a túnica de lã em três poses (de pé, no passo, sentado), três moldes da mesma malha (magro, gordo, velho), cinco passos, parar, virar, a
mão na caneca a < 5 mm, e **quarenta cópias com moldes diferentes**: ≤ 2 ms na placa do dono, ≤ 1 ms de processador, nenhuma costura de
luz, nenhuma pele que fure.

**Ao lado, duas provas pequenas que não dependem do rosto:** cinco bonecos cinzentos andando (jovem, velha, criança, homem gordo, homem com
carga), de lado, de frente e de costas, contra o andar de hoje; e o cavalo tordilho em barro, parado, no passo, no trote e no galope,
contra o de hoje. Os três juntos respondem às três queixas dele: «feios», «o andar deles tá esquisito», «os animais são bem porcos».

**O que ainda falta nos dois, dito por um leitor que nunca os tinha visto (outro agente, sem saber de nada; 29/12/2026, com a cena já aprovada).** O dono disse sim ao
caminho; antes de estes dois virarem o molde dos romanos, estas faltas são da onda 2 e da onda 3, por esta ordem. Leu a idade dele em 64 anos e a dela em 32 (as pretendidas),
e «na rua» como pessoas de verdade; e viu:

- **Ela, de frente (G3):** os olhos abertos demais, com a íris inteira à mostra e os dois apontando para lados um pouco diferentes; sem expressão, dá ar de boneca. A pálpebra
  cobre a borda de cima da íris (§7) também na cara em repouso, e os dois olhos miram o mesmo ponto.
- **Ele, de perfil (G3):** o nariz vira bico, a boca some para dentro e o olho desaparece numa prega; não parece o mesmo homem da foto de frente. O juiz da cabeça passa a olhar
  o perfil e os três quartos, não só a frente.
- **O pescoço dela** comprido e quase da largura do queixo, por cima de ombros enormes de pano; **a roupa** incha nos ombros como um saco e a gola fica solta (G2, G5). No ombro
  esquerdo dele a prega nasce com um entalhe escuro (`arte/gente/pano.py`).
- **O cabelo dela (G4):** um capacete liso, com a risca aberta como um corte e a borda dura junto da orelha.
- **A pose (G6):** os dois retos, o braço livre caído, só as cabeças se movem; falta o peso numa perna, o ombro que cai, a mão que faz alguma coisa.
- **A mão dele (G2):** dedos compridos e sem osso; o antebraço dela dobra como um toco no cotovelo.
- **O chão da rua** parece de um jogo mais velho do que as pessoas: é do patch N.

E uma da oficina nobre: a folha da porta de bronze atrás deles (figura «guarda» do `js/nobre-grego-3.js`) devolve o fogo em quadrados, porque o relevo foi apertado demais
(L-2899n): refazer essa figura com mais qualidade.

## 11. Os riscos

| O risco | O sinal | O que se faz |
|---|---|---|
| **O rosto continua boneco** | o barro reprovado depois de 20 rodadas | o estilo mais simples; o corpo, o andar e a roupa seguem iguais |
| **O pano parece papel** | nervura diagonal, esticão > 6 % | as grandes dobras esculpidas à mão no forno; a física só as assenta |
| **O curto em riscos** | cinco rodadas sem passar | casco esculpido em mechas com franja de fio |
| **O ombro estreito quebra os gestos de hoje** | mãos que não se encontram, a roupa que fura | o tradutor guarda o ponto; os que falharem entram nos 60 |
| **O povo do save fica irreconhecível** | a `rosto-vida` e a folha do antes e depois | os genes novos começam pela conta de hoje; o traço marcante cede primeiro |
| **O molde de quem chega custa um soluço** | > 4 ms num quadro ao entrar na praça | uma pessoa por quadro, a de longe primeiro no nível baixo, o casco enquanto isso |
| **A Média não vê diferença** | a gb-34 igual ao antes | é reprovação, não detalhe: a forma e o andar são de todas as qualidades |
| **A soma estoura com a natureza** | > 14 ms na praça | a escada do que cede (5.3); a natureza cede na cidade |
| **O Windows recusa o material** (16 imagens) | figura preta | o teto de 14, lido do programa, desde o protótipo |
| **Duas frentes no mesmo arquivo** | conflito no `body3d.js`, no `people3d.js` | uma dona só; as outras entregam por função com nome |
| **O pelo em camadas pesa demais** | > 1,5 ms com um urso na tela | menos camadas, só na Ultra, ou só os tufos |
| **A frente das fontes atrasa** | sem linho nem algodão | egípcio e asteca vestem o que há; publicam-se os outros três |
| **A vista do deus fica no jogo velho** | dois jogos diferentes | a figura de cima é da mesma leva, sempre |
| **Um rosto parecido com alguém real** | qualquer um o diz | o rosto sai; os eixos nascem de tabelas de medida, nunca de retrato |

## 12. Como cada frente trabalha

1. **O ramo** sai do ramo do supervisor, cada frente na sua árvore de trabalho; commits pequenos, com a autoria de sempre; **nunca
   `push`**: quem junta é o supervisor.
2. **Antes de cada commit:** `node qa/guard.js`, a vida curta (`node qa/soak.js 103 continente 128 4 normal 5 1 1`), as provas curtas da
   parte mexida. Sombreador mexido: `ONLY=e11` do `encarna` e uma foto pela fila (`bash qa/navegador.sh …`). **Nunca um navegador fora da
   fila.**
3. **O barro antes da tinta.** Toda peça tem a folha cinza, a medida e o parecer de quem não fez, guardados em `arte/gente/criticas/` ou
   `arte/bichos/criticas/`.
4. **O estúdio** (`qa/visual/estudio.js`) para as rodadas; a `gente-fotos` só nos marcos.
5. **Porta nova ou mudada:** avisa o supervisor antes; as outras frentes leem este contrato, não o seu código.
6. **O relatório da frente:** o que entrou, os números medidos, as fotos do antes e do depois, o que ficou, os L/T/D gastos.

**O que não se faz:** ler o genoma ou a roupa num módulo do mundo; sortear do `G.R` no desenho; pôr pacote no `index.html`; escrever à mão
uma malha que é do gerador; imprimir um pacote na tela; afrouxar uma prova; publicar um corpo novo com roupa pintada; corrigir a câmera ou
a luz para esconder a forma.

## 13. O que este patch entrega aos outros

- **À natureza:** `G.Fisica.pano` e `corda`, `Pano3D`, `Laminas` e a `Roupa.gaiola` já ligados ao vento de hoje: a F1 troca o `vento` por
  baixo (`G.Vento.at`) e nada mais; `Passo.pes` e `Anim.passos` para o `G.Marcas3D.carimba`, a poeira e o som; o medidor, a fila e a pilha;
  o molhado do corpo por parte (`linha 192–215`) para o `G.Agua.wet`.
- **Às Vidas:** `Rosto.fala` com os acentos, `Anim.olha`, os pares com N papéis, o tradutor e a gramática para os 50 clipes de conversa; os
  retratos do painel pelos rostos novos; as cápsulas para o abraço.
- **Aos ofícios:** `G.Gesto.parte`, as 16 pegas, `G.Roupa.oficio`, o suor e a sujeira por causa, a força que sai dos pés; o cavalo com
  arreio, sela, canga e casco (o ferrador, o domador, o carreteiro), a ovelha que se tosquia, o cabelo que se corta (o barbeiro).
- **À guerra e aos navios:** armaduras no corpo certo, a escada das distâncias e a multidão com postura; o corpo que segura uma corda e
  puxa.
- **Aos interiores:** a altura do assento, da cama e da mesa conferida com o quadril novo.

## 14. As referências que ajudaram

Só o que os estudos abriram ou disseram ter lido em resumo; **conferir na fonte antes de usar um número**.

- **Pele, olho e rosto:** Penner
  (https://www.slideshare.net/slideshow/penner-preintegrated-skin-rendering-siggraph-2011-advances-in-realtime-rendering-course/13966747);
  uma fórmula da mesma tabela (https://simonstechblog.blogspot.com/2015/02/pre-integrated-skin-shading.html); a cor e o sangue
  (https://www.iryoku.com/skincolor/); a orelha contra o sol
  (https://ea.com/frostbite/news/approximating-translucency-for-a-fast-cheap-and-convincing-subsurface-scattering-look); os saltos do olhar
  (https://www.cis.upenn.edu/~badler/papers/EyesAlive.pdf); o parentesco no rosto (https://pmc.ncbi.nlm.nih.gov/articles/PMC2817128); a
  distância (https://link.springer.com/content/pdf/10.3758/BF03196348.pdf).
- **Corpo e mão:** ANSUR II (https://ph.health.mil/topics/workplacehealth/ergo/Pages/Anthropometric-Database.aspx); a escápula
  (https://pmc.ncbi.nlm.nih.gov/articles/PMC2730194); as pegas (https://www.eng.yale.edu/grablab/pubs/Feix_THMS2016.pdf); as sinergias da
  mão (https://pmc.ncbi.nlm.nih.gov/articles/PMC6793309); a multidão e as juntas
  (https://www.tara.tcd.ie/items/49fbbfd6-9ad2-49bf-88b7-4a5d2fde3da8).
- **Fios:** Karis (https://blog.selfshadow.com/publications/s2016-shading-course/karis/s2016_pbs_epic_hair.pdf); Marschner
  (https://w1.graphics.cornell.edu/pubs/2003/MJC+03.pdf); o recorte sem ordenar
  (https://bgolus.medium.com/anti-aliased-alpha-test-the-esoteric-alpha-to-coverage-8b177335ae4f); os cabelos que não raleiam de longe
  (https://www.ludicon.com/castano/blog/?p=1218); o crespo (https://www.cs.yale.edu/homes/wu-haomiao/publication/curlyCue.html).
- **Pano:** XPBD (https://matthias-research.github.io/pages/publications/XPBD.pdf); as ligações longas
  (https://matthias-research.github.io/pages/publications/sca2012cloth.pdf); a gaiola com dobras
  (https://matthias-research.github.io/pages/publications/wrinkleMeshes.pdf); o brilho da fibra
  (https://blog.selfshadow.com/publications/s2017-shading-course/imageworks/s2017_pbs_imageworks_sheen.pdf); a toga
  (https://penelope.uchicago.edu/Thayer/E/Roman/Texts/secondary/SMIGRA%2A/Toga.html); o vestido nórdico
  (https://urd.priv.no/viking/smokkr.html); o vestido de Tarkhan
  (https://www.ucl.ac.uk/museums-collections/petrie-museum/highlights/tarkhan-dress).
- **O andar da gente:** as faixas humanas, só como régua (https://peerj.com/articles/4640); a inércia
  (https://gdcvault.com/play/1025165/Inertialization-High-Performance-Animation-Transitions); as molas
  (https://theorangeduck.com/page/spring-roll-call); a cabeça antes da volta (https://link.springer.com/article/10.1007/s00221-008-1525-3);
  passar entre duas pessoas (https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6904335/).
- **Os bichos:** a ordem das patas (https://pmc.ncbi.nlm.nih.gov/articles/PMC4517757); os voos do galope
  (https://www.nature.com/articles/s41598-021-88879-0); a girafa (https://peerj.com/articles/6312); o sacudir-se
  (https://pmc.ncbi.nlm.nih.gov/articles/PMC3481573); Muybridge, em domínio público
  (https://gutenberg.org/files/40215/40215-h/40215-h.htm); a pelagem do cavalo (https://www.vgl.ucdavis.edu/resources/horse-coat-color); o
  pelo em camadas (https://hhoppe.com/proj/fur/); a manada assada (https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch02.html).
- **Aqui dentro:** o ateliê (`arte/nobre/LEIA.md`, `atelie.py`, `forno.py`), o contrato da natureza
  (`planos/natureza-sublime-contrato.md`), o da sociedade (`SOCIEDADE.md`), os roteiros dos ensaios em
  [`prova-gente/`](prova-gente/README.md) (`rosto`, `corpo`, `cabelo`, `roupa`, `movimento`, `bichos`, `bichos-movimento`).
