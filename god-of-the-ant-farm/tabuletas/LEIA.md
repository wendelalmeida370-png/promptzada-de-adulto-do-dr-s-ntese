# Tabuletas

Um jogo de cartas de uma pessoa, filho de «God of the Ant Farm»: 179 tábuas pintadas de sete povos, uma mesa de verdade, vinte e cinco rivais. HTML e JavaScript puro, sem montagem.
As regras escritas para gente estão no `REGRAS.md`; o acordo entre as peças, no `CONTRATO.md`; o que se decidiu e o que quebrou, no `DIARIO.md`.

## Rodar

- Sirva a pasta por HTTP (`python3 -m http.server` aqui dentro) e abra `index.html`. Tudo o que ela pede está na pasta: nada vem de fora.
- `?prova=1` liga as conferências (os erros dos sombreadores, a página sem espera de toque para as provas); `?q=0`, `1` ou `2` prende a beleza da imagem na Leve, na Média ou na Alta.
- Para publicar: a pasta inteira menos `oficina/` e `qa/`. A página usa, se houver, o banco (`db`) e o nome (`user`) do artefato para guardar o progresso entre aparelhos; sem eles, guarda no navegador; sem ele, na memória.

## O mapa da pasta

| arquivos | o que são |
|---|---|
| `js/base.js` | o chão de todos: o acaso com semente, `T.tenta` (uma peça que quebra conta em `T.erros` e não derruba as outras), os recados `T.diz` / `T.ouve` |
| `js/cartas-dados.js`, `js/regra-tabelas.js`, `js/regra.js` | as tabuletas; os poderes, as oferendas, os destinos, os milagres; quem joga. Puros: rodam no Node |
| `js/ia.js` | os rivais: só leem a vista deles (`T.Regra.vista`) |
| `js/colecao.js`, `js/jornada.js`, `js/falas.js`, `js/guarda.js` | o Álbum e as arcas; as terras, os rivais e os prêmios; o que eles dizem; o guardado |
| `js/cena*.js`, `js/tabuleta*.js`, `js/oferendas*.js`, `js/efeitos*.js` | o 3D: a mesa e a luz, a tábua, o que está no altar, os efeitos |
| `js/mesa*.js`, `css/mesa.css` | uma partida: os dedos, as letras, a fila do que acontece (a regra diz tudo de uma vez; a mesa conta uma coisa por vez) |
| `js/telas*.js`, `css/telas.css` | a capa, o mapa, o Álbum, os baralhos, a arca, o resultado |
| `js/som.js`, `js/som-indice.js`, `som/` | os sons e as músicas |
| `js/capa.js`, `js/ensina.js`, `js/principal.js`, `index.html` | a mesa por trás do título, a primeira partida que ensina, o fio de tudo |
| `arte/` | as pinturas (`.webp`, a cor; `-r.jpg`, o relevo e o ouro; `-z.jpg`, a altura), as pequenas (`arte/mini`), as molduras, os versos, os rostos |
| `oficina/` | quem fez as pinturas, os sons e as figuras (Python e Node). Não vai para a página |
| `qa/` | as provas |

## Pôr uma tabuleta nova

1. Uma linha no povo dela, em `js/cartas-dados.js`: `k`, `nome`, `tipo` (deus, criatura, heroi, pressagio), `rar`, `exp`, a força `f`, o poder `p` e o número `n`, o que faz acesa (`ac`), o `mito` e a `cena`.
2. A pintura: uma função com o nome da chave em `oficina/povos/` (o topo do `oficina/carta.py` ensina). Sem pintura ela não cai das arcas.
3. `node oficina/indice.js` (diz ao jogo que a pintura existe) e `SO=povo node qa/foto.js /tmp/m pc oficina/minis.js` (a figura pequena).
4. Se ela tem história com outra, uma linha nos destinos do `js/regra-tabelas.js`.
5. `node qa/regra.js`, `node qa/equilibrio.js` (cada par de povos entre 43 e 57 em cem) e `node qa/jornada.js`.

## Pôr um poder novo

1. O nome, o desenho e a frase: uma linha em `P`, no `js/regra-tabelas.js`. O que ele faz: um caso no `js/regra.js`.
2. Quanto vale para o rival: uma linha em `VAL`, no `js/ia.js`. Sem ela o rival o ignora.
3. O sinal: um `D('chave', …)` no `js/tabuleta-sinais.js`. O efeito: um `def('chave', …)` no `js/efeitos-poderes.js` (sem ele a mesa toca o da família). O som: `oficina/som_poderes.py`.
4. `node qa/regra.js` e `node qa/som.js` cobram o que faltar.

## Pôr um rival novo

Uma linha no `poe('povo', …)` do `js/jornada.js` (o nome, a taverna, o jeito de jogar, a tabuleta que ele põe na mesa), as falas dele no `js/falas.js` (`quem('chave', …)`) e o rosto em `arte/gente/<povo>/`.
O jeito são quatro números de 0 a 1: `ousado` (acende e arrisca), `avaro` (guarda a chama), `blefe` (dobra sem ter), `paciente` (espera a rodada boa). `node qa/jornada.js` confere.

## Pôr uma oferenda nova

O nome, o valor e a frase em `R.OFERENDAS` (`js/regra-tabelas.js`); o que ela muda, no `js/regra.js`; a forma dela, um `M.chave` no `js/oferendas-coisas.js`, e a chave na lista `O.CHAVES` do `js/oferendas.js`.

## Mudar a lição

`js/ensina.js`: a partida é sempre a mesma (o baralho, a mão, as oferendas do `CAMINHO`), e cada passo diz o que aponta, a frase e o que espera. `node qa/foto.js SAIDA celular qa/licao.js` a joga inteira pelo dedo.

## As provas

As de navegador passam pelo `qa/foto.js` (`node qa/foto.js SAIDA celular|deitado|pc ROTEIRO.js [página]`): sai com erro se a página, o console ou o `T.erros` disser qualquer coisa.

| prova | o que diz | demora |
|---|---|---|
| `node qa/regra.js` | cada poder, cada destino, vinte mil partidas ao acaso | segundos |
| `node qa/equilibrio.js 400` | quem ganha de quem, quanto uma partida vira | minutos |
| `node qa/jornada.js` | vidas inteiras: tudo se alcança, nada trava, o guardado aguenta | segundos |
| `node qa/som.js` | todo som que a página pede existe e está na altura certa | um minuto |
| `node qa/foto.js SAIDA celular qa/partida.js` | do título à arca, pelo dedo, com uma foto de cada momento (ou `pc`, `deitado`; `SEMLICAO=1`, `POVO=grego`) | cinco minutos |
| `qa/mesa-robusta.js`, `qa/mesa-medidas.js`, `qa/mesa-todas.js` (a linha de cada uma está no topo do arquivo) | a mesa: os casos ruins, os tamanhos, as 179 dos dois lados | minutos |
| `node qa/retoma.js` | uma partida cortada em qualquer lance volta igual | segundos |
| `node qa/escada.js 200` | quanto ganha cada força de rival; o nó puxado e recusado | minutos |
| `node qa/foto.js SAIDA celular qa/mesa-volta.js "qa/bancada-mesa.html?prova=1&parada=1&para=1"` | a mesa cortada e retomada, a entrega em cada pé, a qualidade que muda no meio, a seguinte que nasce | cinco minutos |
| `node qa/foto.js SAIDA celular qa/mao-cheia.js "qa/bancada-mesa.html?prova=1&parada=1&para=1"` | a mão com cinco, seis e sete: inteira na tela, legível; o painel que cabe | minutos |
| `node qa/foto.js SAIDA celular qa/telas-fotos.js "qa/bancada-telas.html?para=1"` | uma foto de cada tela, e nela: nenhuma letra abaixo de 13, nenhum botão abaixo de 44, nada fora (`TELA=360x640`, `SO=mapa,vitoria`) | um minuto |
| `node qa/foto.js SAIDA celular qa/comeco.js` | a barra que anda, os bocados do fio principal, os megas de cada pasta, a luz da placa apagada e acesa | minutos |

## Refazer as figuras das telas e das mesas

| o quê | como |
|---|---|
| as miniaturas da Jornada (uma por parada) | `oficina/telas_paradas.py` (o jogo de peças delas: `paradas_kit.py`); `--junta` só cola de novo → `arte/telas/paradas.webp` |
| o mapa, de noite e de dia | depois das miniaturas: `oficina/telas_mapa.py` e `oficina/telas_mapa.py dia` (uns quatro minutos cada) |
| os vultos do Álbum | `oficina/telas_vultos.py`, sempre que mudar uma pintura ou entrar uma tabuleta |
| a mesa grega | `oficina/mesa.py` primeiro, `oficina/mesa_grega.py` depois (uma vez só por cima do tapete original) |
| as arcas dos prêmios | `arte/telas/arca-*.webp` são fotografias da arca do jogo, recortadas: mudou a arca (`js/efeitos-arca.js`), fotografe-a de novo |

## O que vem: o jogo

Pensado, medido e ainda não feito. Cada um com o caminho.

- **Ver de novo o golpe.** A mesa guarda os lances, não os quadros: `R.refaz` até ao lance anterior ao que decidiu, `T.Mesa.partida({ retoma })` sem dedos, e a fita da rodada tocada uma vez com `T.Cena.tempo(.5)`. O botão mora no resultado, ao lado d'«A tabuleta da partida».
- **As minhas glórias.** Uma folha por vitória (a tabuleta, o rival, o placar, a frase), feita pelo `T.TelasArte.face` numa folha que se olha e se mostra. Guardar no máximo doze, só os dados: a figura se refaz. Sem botão de baixar.
- **O livro dos encontros.** Uma página do Álbum com os sessenta destinos: os vistos com os dois rostos, o nome e a linha; os outros, dois vultos e o fio. `g.destinos` já guarda os vistos, e o `T.Jornada.pares` diz os que as suas tabuletas podem fazer.
- **A última rodada valendo 5.** Não se fez de propósito: a Coroa já decide 28 % das partidas com 4, e com 5 o começo da mesa pesa menos. Para experimentar: `R.OFERENDAS.coroa.v`, `node qa/equilibrio.js 400`, e só fica se todo povo continuar entre 47 e 53.
- **Astecas contra gregos.** O único par fora da promessa (59,7 a 40,3 em 201 partidas; a promessa é de 43 a 57): a causa ainda não se mediu. O caminho: trocar uma tabuleta de cada vez nos dois baralhos do `equilibrio.js`, achar a que faz a diferença, mexer num número só, e medir os quinze pares outra vez.
- **A arca que diz onde a nova entrou.** Quando uma tabuleta da arca entra sozinha no baralho, dizer «entrou no lugar de…» no pé dela (`js/telas-arca.js`).

## O que vem: a beleza

1. **O bloco de gelo do golpe do Thor** ainda é cortado pela borda do cartão do efeito: fazer dele uma peça (`E.defPeca`, seis faces irregulares, branco-azulado, `solido: .6`), como o martelo.
2. **Os vultos de luz que ainda são riscos**: o disco asteca, as sete tábuas e a barca egípcia já são coisas; a onda do milagre grego merece a pele lisa da Maré (`alt()` em `js/efeitos-poderes2.js`).
3. **As velas se deitam com o Vento**: a mesa sabe apagar a luz do altar (`T.Cena.apaga`), não sabe inclinar a chama do braseiro. Falta uma porta `T.Cena.sopra(dir, forca)` lida pelo sombreador da chama.
4. **A beira dos cacos** é reta: duas alturas só (`F.cacos`, `js/tabuleta-forma.js`). Pôr uma terceira volta de pontos, recuada de 0 a 12 milésimos pelo acaso de cada corte, dá a lasca.
5. **Os prêmios ganhos, ao lado do louro**: já maiores; falta o valor de cada um e o toque que abre a lista (`M.dizGanhos`, `js/mesa-letras.js`).
6. **A mão do rival**: descer uns 8 pontos o leque dele (`L.leque.y`, `js/mesa-lugar.js`) e juntar os três pontinhos do pensar à moldura do retrato, que hoje moram onde o leque iria.
7. **Os dois reflexos queimados do tampo romano**, no PC: baixar a aspereza mínima do mármore em `oficina/mesa.py` (nunca abaixo de .34) e refazer `arte/mesa/romano-tampo-r.jpg`.
8. **O ponto vermelho das abas do Álbum** devia sair quando a página foi vista, não quando cada tabuleta foi tocada (`K.viu`, `js/telas-album.js`).
