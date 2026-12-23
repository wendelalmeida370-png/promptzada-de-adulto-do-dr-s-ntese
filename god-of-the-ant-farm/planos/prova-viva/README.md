# A prova viva — «A tempestade»

A prova da natureza sublime (`../prova-natureza/`, que só faz fotos) agora anda: um convés em alto-mar, no temporal, que se abre no celular e no PC. É a semente das frentes F2 e F3 do `../natureza-sublime-contrato.md` e a primeira medida em placas de verdade. **Não está no jogo** e não lê nada dele.

Abre com `index.html`, do disco ou publicada. Nada vem de fora: nenhum pedido à rede, nenhuma fonte, nenhum dado sai da página.

## Os arquivos

| arquivo | o que é |
| --- | --- |
| `index.html`, `pagina.css`, `pagina.js` | a página: o cartão, a barra, a mão que olha em volta, a medida no canto, o retrato de quando a placa não dá |
| `base.js` | os alvos de desenho, os passes, a rajada do vento, os nomes do vento |
| `mar.js` | o mar: o espectro (JONSWAP e a ondulação), a soma na placa (FFT) e as mesmas ondas em JavaScript, para o navio |
| `nuvens.js` | o ruído, a marcha das nuvens, o panorama em ladrilhos com troca macia, o panorama dos clarões, o espelho e a luz do céu |
| `ceu-dados.js` (feito por `assa-ceu.js`) | o céu limpo dos três momentos, assado (meia precisão, 128 × 96) |
| `momentos.js` | os três momentos e os cinco níveis: **é aqui que se afina** |
| `navio.js`, `barco.js` | a forma do navio; a massa, a mola e o amortecimento dele sobre as ondas |
| `cena.js` | os materiais e a cena, uma só (um desenho por quadro, um MSAA resolvido, só a cor); a chuva, o borrifo, o jato da proa, o raio, o filme |
| `viva.js` | o relógio, o vento, o olho, os raios, a troca de nível e a medida de si mesma |
| `som.js` | dois caminhos — o fundo, que baixa quando algo acontece, e os acontecimentos — e um limite no fim: o vento, o corpo do mar, a proa, a chuva na madeira, o rangido, o trovão (tudo sintetizado) |
| `queda.jpg` | o retrato de quando não há WebGL2 |
| `foto.js`, `prova.js` | a ferramenta de fotos e a prova |

## Como se prova

De `god-of-the-ant-farm/`, pela fila:

    VAGAS=4 bash qa/navegador.sh node planos/prova-viva/prova.js SAIDA        (ONLY=p1,p3 para uma parte)
    W=412 H=870 VAGAS=4 bash qa/navegador.sh node planos/prova-viva/foto.js SAIDA '[{"n":"a","t":2,"raio":0.55},{"n":"b","t":1,"tira":6,"de":0.5}]'

p1 os cinco níveis no celular; p2 os momentos e o vento; p3 o navio em dois minutos de temporal e a altura em JavaScript contra a da placa (também com meia precisão); p4 os clarões por segundo; p5 o contexto perdido e o retrato; p6 a página andando sozinha, a barra em quatro telas; p7 a página que se mede (sobe, não cai por um soluço, desce, só volta depois de um minuto) e o vento arrastado; p8 o som, medido sem o ouvir (o trovão, a proa e o estalo contra o fundo, o pico); p9 quanto da imagem em pé é mar; p10 um desenho só por quadro, a luz do convés antes e no raio, a virada do tempo. Na página, `?nivel=0..4` abre num nível, `?momento=torre`, `?semgl` mostra o retrato, `?meio` obriga a meia precisão, `?prova` deixa a cena parada para o `window.VIVA`.

## Quanto custa

Leituras de textura **por ponto da imagem**, contadas no texto dos sombreadores (nível 0–1 / 2 / 3–4):

| passe | leituras | onde |
| --- | --- | --- |
| o mar | 9 / 11 / 12 | só onde há mar à vista: 3 ou 4 inclinações, 3 a 5 da renda da espuma, 2 do espelho, 1 da luz do céu |
| o navio | 5 (o pano 6) | 3 da madeira, 1 do espelho, 1 da luz |
| o céu | 4 | onde não há navio nem mar |
| a chuva | 0 | os riscos |
| o borrifo e o jato | 2 por camada | poucos pontos |
| o filme | 5 | a tela toda |
| o brilho | 5 | de 1/4 do tamanho para baixo: cerca de 0,4 por ponto da imagem |

O maior caminho por ponto é o do mar mais o filme: 14, 16 e 17 leituras.

Fora da tela, por quadro:

| passe | tamanho | leituras |
| --- | --- | --- |
| as ondas (FFT) | N × N por cascata; 3 idas e 3 voltas (N = 64), 4 e 4 (N = 128 e 256) | 8 por ponto e passe (o de base 2, 4), mais 3 na junta |
| as nuvens | uns poucos ladrilhos de 32 × 32 (64 × 64 do nível 2 em diante) | a marcha: 1 a 5 por amostra de densidade; dentro da nuvem, até 5 a 8 amostras por passo |
| o espelho | 128 × 32, 256 × 64 ou 512 × 128 | 4 |
| a luz do céu | 32 × 16 | 48 |

O ponto do mar (o vértice) lê 4: três deslocamentos e a sombra das nuvens.

## Os níveis

| | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| imagem, no máximo (milhões de pontos) | 0,2 | 0,42 | 0,8 | 1,7 | 3,4 |
| ondas | 3 × 64² | 3 × 128² | 3 × 128² | 4 × 128² | 4 × 256² |
| anéis do mar × graus do setor | 130 × 0,9 | 170 × 0,7 | 230 × 0,5 | 300 × 0,4 | 400 × 0,3 |
| panorama das nuvens | 1024 × 320 | 1536 × 512 | 1536 × 512 | 2304 × 768 | 3072 × 1024 |
| passos da marcha / para o sol | 22 / 3 | 28 / 4 | 36 / 4 | 40 / 5 | 48 / 6 |
| gotas / borrifo / jato | 900 / 200 / 300 | 2600 / 420 / 600 | 4200 / 800 / 1100 | 6500 / 1800 / 4000 | 9000 / 3200 / 4000 |
| MSAA | 4× | 4× | 4× | 4× | 4× |

O celular começa no 1 e o PC no 3. A página se mede pela mediana dos últimos 30 quadros: acima do limite, ou seis dos últimos oito quadros acima de 40 ms, e desce na hora; seis segundos de folga, e sobe um. Um soluço sozinho não conta, nem o segundo e pouco depois de mudar o vento, o tempo ou o tamanho da tela. A um nível em que falhou, só volta depois de um minuto calmo (quatro, na segunda vez).

## O olho, o raio, a virada

- **O olho** tem dois lugares por momento (`pe` e `deitado` no `momentos.js`). Com o telefone em pé, ele sobe à arca da proa e olha por cima da borda: sem isso, a imagem estreita era só navio e céu. A p9 cobra o mar — 20% da imagem em média, nunca menos de 8%.
- **O raio** nasce na torre, que se acende uns três décimos de segundo antes. Vêm um golpe e uma ou duas voltas, só do tronco. Um em cada quatro cai perto (500 a 1100 m), e o primeiro que se pede também. Nunca mais de três clarões num segundo; com «Clarões suaves», um só, lento.
- **A virada do tempo**: o céu novo nasce ao lado enquanto o velho continua na tela; depois, meio segundo de escuro. Vale o último botão tocado.
- **O vento arrastado**: a conta das ondas é feita em fatias, e o mar inteiro a toma num instante só.

## O que se sabe e o que não se sabe

A prova roda num navegador sem placa (o desenho é feito pelo processador): ela diz se a imagem está certa, **não diz a velocidade**. Os quadros por segundo numa placa de verdade são o que esta página foi feita para contar: o canto da tela abre a ficha, e o print dela é a medida.
