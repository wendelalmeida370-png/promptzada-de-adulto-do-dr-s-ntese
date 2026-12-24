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
