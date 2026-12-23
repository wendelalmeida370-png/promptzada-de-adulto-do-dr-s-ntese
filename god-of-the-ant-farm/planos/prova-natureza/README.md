# A prova do mar e do céu (fora do jogo)

O desenho de prova do patch N (`planos/natureza-sublime.md`): as imagens do plano em PDF saíram daqui. Nada disto é carregado pelo jogo; é a semente das frentes F2 (o céu, o ar, a tempestade) e F3 (o mar e a cena do convés).

- `mar.js` — o mar nascido do vento: o espectro das ondas (o vento, a distância que ele correu, a ondulação velha), somado na placa em quatro tamanhos; a mesma conta em JavaScript diz a altura da água a quem boia.
- `ceu.js` — o ar: a luz do sol espalhada, pela altura e pela neblina.
- `nuvens.js` — as nuvens em volume: o chão delas, a torre da tempestade, a bigorna, a cortina de chuva, o clarão por dentro.
- `navio.js` — o convés de prova (o navio de verdade de cada povo é da F3).
- `cena.js`, `cenas.js` — a cena inteira e as que foram fotografadas (`capa`, `ga` o amanhecer, `gb` a torre ao longe).

Uma foto: `W=960 H=540 bash qa/navegador.sh node planos/prova-natureza/foto.js planos/prova-natureza/cenas.js PASTA capa` (a placa daqui é de programa: minutos por foto).
