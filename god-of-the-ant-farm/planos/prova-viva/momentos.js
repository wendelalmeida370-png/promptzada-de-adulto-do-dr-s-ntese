'use strict';
// The three moments of the proof: the sun and the air (baked in ceu-dados.js), the clouds, the sea's colour, the film, the wind each opens with.
(function (X) {
  const torre = [[0, 1800, 0, 3900], [-2600, 1900, 1800, 2900], [2300, 2000, -2300, 3000], [300, 4300, 300, 3500], [-1500, 4200, -1700, 2500], [900, 6500, 500, 3300], [-900, 7300, 900, 2700], [1500, 8300, -900, 2900], [300, 9700, 200, 3000], [3000, 3600, 2600, 2100], [-4700, 1700, -900, 1900], [700, 11300, 300, 1900]];
  const vezes = (b, k) => b.map(q => q.map(x => x * k));
  X.MOMENTOS = {
    tempestade: { nome: 'Tempestade', ceu: 'tempestade', vento: 24, chuva: 1, raios: 1, solN: .042, solTom: [.95, .92, 1.0], ambK: 1, ceuAlto: [.017, .030, .039], ceuBaixo: [.028, .049, .058], teto: [.10, .15, .15], luzSol: .22, corpo: [.018, .108, .104], ex: 2.9, nevoa: 6500, alturaV: 1150, vel: [-24, 9], tom: [.97, 1.0, 1.02],
      nuvens: { cobre: .82, base: 760, topo: 2600, dens: .05, cortina: [5600, 2600, 3400, .0005], vao: [7930, -4040, 7000, 1], torre: [13680, -7120, 4300, 9400], bolhas: vezes(torre, .74), bigorna: .9 },
      pe: [4.3, 2.3, -1.0, -.48, -.04, 76], deitado: [-1.4, 1.64, -.5, -.04, .12, 56],
      fontes: [[12520, 3000, -6100, 2600], [13290, 5800, -7040, 2600], [1900, 1450, -1900, 1500], [3000, 1450, 900, 1500]] },
    torre: { nome: 'A torre ao longe', ceu: 'torre', vento: 9, passosK: 1.5, chuva: 0, raios: .8, solN: 1, ambK: .85, luzSol: 1, corpo: [.005, .03, .042], ex: .62, nevoa: 60000, alturaV: 7000, vel: [-3, 6], tom: [1, 1, 1],
      nuvens: { cobre: .20, base: 1100, topo: 2500, dens: .045, cortina: [22060, -10520, 5000, .0006], torre: [23040, -10740, 6000, 12600], bolhas: torre, bigorna: 1.1 },
      pe: [4.3, 2.3, -1.0, -.42, .06, 76], deitado: [-1.4, 1.64, -.5, -.16, .14, 56],
      fontes: [[20820, 4300, -9270, 1900], [22060, 7400, -10520, 2000], [21270, 2600, -11550, 1900], [23570, 9700, -10690, 2000]] },
    amanhecer: { nome: 'Amanhecer', ceu: 'amanhecer', vento: 6, chuva: 0, raios: 0, solN: .78, ambK: .42, luzSol: 1, corpo: [.005, .034, .048], ex: .56, nevoa: 26000, alturaV: 1900, vel: [-5, 7], tom: [1, 1, 1],
      pe: [4.3, 2.3, 1.0, .34, .02, 76], deitado: [-1.4, 1.64, -.5, .04, .12, 56],
      nuvens: { cobre: .42, base: 1300, topo: 3200, dens: .035 }, fontes: [[0, 0, 0, 1], [0, 0, 0, 1], [0, 0, 0, 1], [0, 0, 0, 1]] },
  };
  // (pe, deitado: where the eye stands in the ship, the way it first looks — to starboard, up — and how wide it sees, in an upright picture and in a lying one:
  // upright, it stands on a chest by the bow and looks over the low rail, or there would be boards and cloud and hardly any sea)
  // the levels: pix the inner picture's size (million points), N and C the sea's sum, rings and the angle of a sector, the panorama, the drops…
  X.NIVEIS = [
    { pix: .20, N: 64, C: 3, aneis: 130, setor: .9, panW: 1024, panH: 320, passos: 22, luzes: 3, esp: 128, gotas: 900, borrifo: 200, jato: 300, aa: 4, brilho: 3, fino: 0, periodo: 9 },
    { pix: .42, N: 128, C: 3, aneis: 170, setor: .7, panW: 1536, panH: 512, passos: 28, luzes: 4, esp: 256, gotas: 2600, borrifo: 420, jato: 600, aa: 4, brilho: 4, fino: 0, periodo: 8 },
    { pix: .80, N: 128, C: 3, aneis: 230, setor: .5, panW: 1536, panH: 512, passos: 36, luzes: 4, esp: 256, gotas: 4200, borrifo: 800, jato: 1100, aa: 4, brilho: 4, fino: 1, periodo: 7 },
    { pix: 1.7, N: 128, C: 4, aneis: 300, setor: .4, panW: 2304, panH: 768, passos: 40, luzes: 5, esp: 256, gotas: 6500, borrifo: 1800, jato: 4000, aa: 4, brilho: 5, fino: 1, periodo: 7 },
    { pix: 3.4, N: 256, C: 4, aneis: 400, setor: .3, panW: 3072, panH: 1024, passos: 48, luzes: 6, esp: 512, gotas: 9000, borrifo: 3200, jato: 4000, aa: 4, brilho: 5, fino: 1, periodo: 7 },
  ];
  X.NIVEIS.forEach((n, i) => { n.lado = i < 2 ? 32 : 64; });
})(window.X = window.X || {});
