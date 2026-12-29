// cena: o pai e a filha ao pé do fogo, dezasseis segundos que se fecham sobre si mesmos. É uma partitura: lê-se de cima para baixo e muda-se aqui; quem a toca é o vida.js (as leis do olhar, do sorriso e do fôlego são dele).
//   Uma linha é [quem, quando (segundos), o quê, quanto, em quanto tempo (segundos), …]. O segundo zero vem depois do dezasseis: o que uma linha deixou fica até à linha seguinte da mesma coisa, dando a volta.
//     olha       para onde: 'fogo', 'outro', 'caneca' ou [graus para a esquerda dela, graus para cima]; o número a seguir é a pressa: 1 como quem quer ver, 1,3 devagar, 1,6 sem querer
//     sorri      0 a 1 (uma ternura é um quarto: dali para cima o canto da boca salta, e lê-se troça); depois do tempo, quanto os olhos sorriem por cada pouco da boca (1). Os olhos vêm um quarto de segundo antes e ficam depois
//     dentro     0 a 1, as pontas de dentro das sobrancelhas: bondade            mole      0 a 1, a pálpebra de cima que amolece (menos que 0: mais acordada)
//     testa      0 a 1, a sobrancelha inteira mais alta: quem recebe, em vez de quem julga
//     reconhece  1: a sobrancelha sobe e desce num quinto de segundo, e o queixo com ela        acena     graus: um sim pequeno, e o eco dele
//     sopra      1: o ar que sai pelo nariz                                      engole    engole em seco
//     tomba      graus: a cabeça inclina-se para o outro                         queixo    graus: o queixo para cima
//     peso       milímetros: o peso passa para o pé esquerdo (menos: para o direito)            polegar   milímetros que o polegar dela anda no braço dele, para lá e para cá
//     caneca     graus: até onde a caneca está rodada na mão, os dedos com ela (nove, não mais)                     pisca     1: um piscar de um terço de segundo (nunca os dois ao mesmo tempo)
//   `repouso`: como cada um é quando não acontece nada (a boca não sorri em repouso: os dois cantos estão à altura do meio, que é a forma `paz` do formas.py, e o que puxa para um lado é só o gesto; a bondade está nos olhos e na testa, e as pálpebras vão abertas: a meio da íris, pareciam cansados de quem os via. `visto`: o que muda quando olha para quem chega, e num retrato: um fio de sorriso). `fotos`: o segundo de cada retrato, pelo nome (foto.js: vida=segundo:encontro). `lugares`: para onde se olha, em metros, no quadro do par (os olhos a 1,700).
(function () {
  const GP = window.__GP;
  GP.cena = {
    dura: 16,
    lugares: { fogo: [0.62, 1.40, 2.3] },
    repouso: {
      pai: { dentro: 0, testa: 0.38, sorriso: 0, olhos: 0.50, mole: -0.2, folego: { ciclos: 3, fase: 0.34, alto: 0.80 }, visto: { dentro: 0, testa: 0.48, olhos: 0.74, mole: -0.4, sorriso: 0.11 } },
      filha: { dentro: 0.04, testa: 0.22, sorriso: 0, olhos: 0.46, mole: -0.5, folego: { ciclos: 4, fase: 0.05, alto: 0.80 }, visto: { dentro: 0, testa: 0.40, olhos: 0.68, mole: -0.75, sorriso: 0.12 } },
    },
    linhas: [
      // the two are in the fire. He is somewhere else: his eyes leave it, down and aside, and his fingers turn the mug
      ['pai', 0.70, 'pisca', 1],
      ['pai', 1.05, 'olha', [-9, -17], 1.5],
      ['pai', 1.30, 'caneca', 9, 1.4],
      ['filha', 1.90, 'pisca', 1],
      ['pai', 2.00, 'peso', 5, 1.7],
      ['pai', 2.55, 'olha', 'fogo', 1.4],
      ['pai', 2.75, 'engole'],
      ['pai', 3.35, 'caneca', -2, 1.7],
      // she looks at him, and it is her eyes that begin to smile
      ['filha', 3.18, 'pisca', 1],
      ['filha', 3.24, 'olha', 'outro', 1.15],
      ['pai', 3.75, 'pisca', 1],
      ['filha', 4.20, 'sorri', 0.13, 1.3, 2.6],
      // he feels it: his eyes come off the fire toward her side, and he is in no hurry to turn
      ['pai', 4.75, 'olha', [24, -12], 1.6],
      ['pai', 5.42, 'pisca', 1],
      ['pai', 5.50, 'olha', 'outro', 1.3],
      ['pai', 6.10, 'caneca', 0, 1.6],
      ['filha', 6.15, 'sorri', 0.27, 1.1, 1.9],
      ['filha', 6.20, 'queixo', -1.6, 1.0],
      // there she is. The brow of one who knows her, and half of her smile
      ['pai', 6.55, 'reconhece', 0.65],
      ['filha', 6.95, 'pisca', 1],
      ['pai', 6.70, 'sorri', 0.25, 1.3, 2],
      ['pai', 6.80, 'testa', 0.50, 1.0],
      ['pai', 7.10, 'dentro', 0.32, 1.4],
      ['pai', 7.10, 'mole', 0.15, 1.3],
      ['pai', 7.20, 'queixo', -3, 1.5],
      // tenderness: her head goes toward him, her lids soften, her thumb goes along his arm and comes back
      ['filha', 7.40, 'tomba', 4.6, 1.7],
      ['filha', 7.60, 'mole', 0.35, 1.2],
      ['filha', 7.60, 'dentro', 0.45, 1.4],
      ['filha', 8.00, 'polegar', 10, 2.7],
      ['pai', 8.35, 'pisca', 1],
      ['pai', 8.75, 'sopra', 1],
      ['filha', 9.30, 'peso', -4, 1.6],
      ['pai', 9.45, 'acena', 3.6],
      ['filha', 9.95, 'pisca', 1],
      // he keeps it for himself: his eyes go down, toward the hand on his arm, and only then back to the fire. The mouth lets go before the eyes do
      ['pai', 10.52, 'pisca', 1],
      ['pai', 10.60, 'olha', [26, -26], 1.35],
      ['pai', 10.70, 'queixo', 0, 1.6],
      ['pai', 11.75, 'peso', 0, 1.8],
      ['pai', 12.30, 'olha', 'fogo', 1.45],
      ['pai', 12.35, 'testa', 0.38, 1.8],
      ['pai', 12.45, 'mole', -0.2, 1.6],
      ['pai', 12.50, 'sorri', 0.10, 1.6, 2.6],
      ['pai', 12.70, 'dentro', 0, 2],
      // she stays on him a moment more, and goes last
      ['filha', 12.60, 'tomba', 0, 1.9],
      ['filha', 12.90, 'mole', -0.5, 1.4],
      ['filha', 13.10, 'sorri', 0.13, 1.7, 2.3],
      ['filha', 13.32, 'pisca', 1],
      ['filha', 13.40, 'olha', 'fogo', 1.25],
      ['filha', 13.60, 'queixo', 0, 1.2],
      ['filha', 13.60, 'dentro', 0.04, 2],
      ['filha', 14.00, 'peso', 0, 1.7],
      ['pai', 14.20, 'sorri', 0, 1.7],
      ['pai', 14.60, 'pisca', 1],
      ['filha', 14.90, 'sorri', 0, 2.2],
      ['filha', 15.30, 'pisca', 1],
    ],
    // between one time and the next, as long as the scene and with the same breath: the two by the fire, and nothing happens. (The game's scene plays it, js/gente-cena.js; the stage does not)
    descanso: [
      ['pai', 0, 'olha', 'fogo', 1.4],
      ['pai', 2.30, 'pisca', 1],
      ['pai', 4.40, 'caneca', 5, 1.8],
      ['pai', 5.60, 'peso', 3, 1.9],
      ['pai', 6.70, 'pisca', 1],
      ['pai', 8.60, 'olha', [7, -11], 1.6],
      ['pai', 9.90, 'caneca', 0, 1.9],
      ['pai', 10.80, 'pisca', 1],
      ['pai', 11.00, 'olha', 'fogo', 1.5],
      ['pai', 11.90, 'engole'],
      ['pai', 12.20, 'peso', 0, 1.8],
      ['pai', 14.70, 'pisca', 1],
      ['filha', 0, 'olha', 'fogo', 1.4],
      ['filha', 1.30, 'pisca', 1],
      ['filha', 3.30, 'peso', -3, 1.8],
      ['filha', 5.10, 'pisca', 1],
      ['filha', 6.30, 'olha', [-8, -10], 1.5],
      ['filha', 8.90, 'olha', 'fogo', 1.4],
      ['filha', 9.40, 'pisca', 1],
      ['filha', 10.20, 'polegar', 6, 2.4],
      ['filha', 12.40, 'peso', 0, 1.9],
      ['filha', 13.40, 'pisca', 1],
    ],
    // the second of each portrait
    fotos: { fogo: 0.30, caneca: 1.75, ela_olha: 5.15, chega: 7.20, encontro: 7.95, ternura: 9.10, sim: 9.75, guarda: 11.60, ela_fica: 13.10, volta: 14.90 },
  };
  GP.parte('cena', { ordem: 0, faz: () => null }); // (nothing to draw: the score is only read)
})();
