'use strict';
// ============================================================
//  Os modelos das dezoito oferendas (T.Oferendas.MODELOS[chave] = f => ...): f é a Forma (js/efeitos-forma.js).
//  Cada uma com a sua silhueta e uma coisa a mais para quem olha de perto. Até 2 500 triângulos.
//  Quem arde devolve { chamas: [[x, y, z, largura, altura, à frente]] }.
// ============================================================
(function (T) {
  const O = T.Oferendas, M = O.MODELOS, TAU = Math.PI * 2, { sin, cos, max, min, abs, sqrt, pow, exp } = Math, V = (x, y, z) => new THREE.Vector3(x, y, z), mix = T.entre, G = O.pedaco;
  const C = c => new THREE.Color(c), lisa = (a, b, x) => { x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }, mist = (a, b, k) => a.clone().lerp(b, k),
    sino = (x, a, l) => exp(-pow((x - a) / l, 2));
  const ouro = C('#e8b04a'), ouroV = C('#c98a30'), bronze = C('#c98a4a'), bronzeE = C('#7a4a24'), barro = C('#c2622e'), negro = C('#1c120e'), vinho = C('#5a0a1e'), folhaV = C('#6a9a2a'),
    folhaE = C('#3f7a22'), branco = C('#ffffff');
  // uma folha: duas faces de quatro lados, dobrada no meio
  const folha = (f, c, l, a, rug) => { f.tinta(c, rug || .6, 0).grade(2, 3, (u, v, p) => { const w = sin(pow(v, .75) * Math.PI) * a;
    p.set((u - .5) * 2 * w, v * l, abs(u - .5) * w * .9 + .18 * l * v * v); }, { cor: (u, v) => mist(c, branco, .12 * v + (u === .5 ? .12 : 0)) });
    f.grade(2, 3, (u, v, p) => { const w = sin(pow(v, .75) * Math.PI) * a; p.set((u - .5) * 2 * w, v * l, abs(u - .5) * w * .9 + .18 * l * v * v - .002); },
    { vira: 1, cor: () => mist(c, negro, .3) }); };
  // uma flor: miolo e pétalas em volta
  const flor = (f, c, r, n, mi) => { for (let i = 0; i < n; i++) f.em(0, 0, 0, 0, 0, i * TAU / n, 1,
    () => f.tinta(c, .6, 0).lascas([[[0, .1 * r, .2 * r], [-.42 * r, .7 * r, .3 * r], [0, r, .12 * r]], [[0, .1 * r, .2 * r], [0, r, .12 * r], [.42 * r, .7 * r, .3 * r]]],
    { fica: 1, cor: p => mist(c, branco, .35 * max(0, p.y / r - .3)) })); f.em(0, 0, .2 * r, () => f.tinta(mi || '#f2c04a', .6, 0).bola(.24 * r, .24 * r, .16 * r, 6, 4)); };
  const pedra = (f, c, r, e) => f.tinta(c, .08, .25).bola(r, r, e || r * .7, 8, 5);
  const pe = (f, r, h, c) => f.tinta(c || bronze, .32, 1).torno([[r * .96, 0], [r, h * .3], [r * .92, h * .7], [r * .7, h], [.001, h]], 20);

  M.anfora = f => {
    f.tinta(negro, .3, 0).torno([[.001, 0], [.078, 0], [.082, .012], [.07, .024], [.038, .034], [.032, .046]], 24);
    f.torno([[.032, .046], [.05, .06], [.085, .1], [.12, .15]], 24, { cor: (u, v) => mist(negro, barro, .1 * v) });
    f.tinta(branco, .42, 0).pintura(G('anfora')).torno([[.12, .15], [.147, .2], [.158, .25], [.153, .3], [.128, .345]], 40); f.pintura(null);
    f.tinta(negro, .28, 0).torno([[.128, .345], [.09, .372], [.056, .388], [.05, .4], [.049, .45], [.056, .475], [.082, .488], [.086, .5], [.08, .512], [.066, .51], [.052, .49], [.046, .46]],
      24, { cor: (u, v) => (v > .32 && v < .46 ? barro : negro) }); f.em(0, .47, 0, () => f.tinta(vinho, .06, 0).torno([[.05, 0], [.001, .001]], 16));
    for (const s of [-1, 1]) f.tinta(negro, .28, 0).tubo([[s * .05, .455, 0], [s * .1, .478, 0], [s * .148, .452, 0], [s * .152, .39, 0], [s * .124, .338, 0]],
      w => [.011, .017 - .004 * sin(w * Math.PI)], 7, { n: 14, cima: [0, 0, 1] });
    // a hera em volta do gargalo, e um cacho
    f.tinta(folhaE, .7, 0).tubo([...Array(13)].map((_, i) => { const a = i * TAU / 12; return [sin(a) * .061, .405 + .012 * sin(a * 3), cos(a) * .061]; }).slice(0, 12), .004, 5,
      { anel: 1, n: 24 }); for (let i = 0; i < 9; i++) { const a = i * TAU / 9 + .2;
      f.em(sin(a) * .063, .405 + .014 * sin(a * 3), cos(a) * .063, -.5 - (i % 2) * .5, a, 2.2 + (i % 3) * .7, 1, () => folha(f, i % 2 ? folhaV : folhaE, .045, .016)); }
    for (const [x, y, z] of [[0, 0, 0], [.016, .002, .004], [-.016, .001, .004], [.008, -.014, .006], [-.008, -.014, .006], [0, -.028, .006], [.001, -.005, .016]]) f.em(.03 + x, .386 + y,
      .068 + z, () => f.tinta('#5a1a4a', .25, 0).bola(.0105, .0105, .0105, 7, 5));
  };

  M.pao = f => {
    // a tábua e o pano de linho por baixo
    f.tinta('#8a5430', .7, 0).pintura(G('madeira')).torno([[.001, 0], [.25, 0], [.262, .008], [.262, .02], [.25, .028], [.001, .028]], 28); f.pintura(null);
    f.tinta('#efe2c6', .9, 0).pintura(G('pano')).grade(18, 4, (u, v, p) => { const a = u * TAU, r = mix(.02, .235 + .035 * cos(a * 4) + .012 * sin(a * 9), v);
      p.set(sin(a) * r, .031 + .012 * abs(sin(a * 6 + v * 2)) * v * v - .02 * max(0, r - .235) * 3, cos(a) * r); }, { fecha: 1, vira: 0, cor: (u, v) => (v > .8 ? C('#c2543a') : C('#efe2c6')) });
      f.pintura(null);
    // o pão redondo de oito talhos
    const crosta = C('#b8692a'), claro = C('#f0cf96'), escuro = C('#7a3a12');
      f.tinta(crosta, .62, 0).pintura(G('pao')).grade(48, 11, (u, v, p) => { const a = u * TAU, t = (1 - v) * Math.PI * .5, g = pow(abs(cos(a * 4)), 9),
      dentro = lisa(.05, .5, sin(t)) * (1 - lisa(.93, 1, sin(t)) * .6), r = .2 * pow(sin(t), .86) * (1 - .035 * g) , y = .045 + .135 * pow(cos(t), .8);
      p.set(sin(a) * r, max(.04, y - .034 * g * dentro - .012 * (1 - v)), cos(a) * r); },
      { fecha: 1, repete: [3, 1], cor: (u, v, p) => { const g = pow(abs(cos(u * TAU * 4)), 9) * lisa(.05, .4, 1 - v);
      return [mist(mist(crosta, escuro, .5 * lisa(.6, 1, v) * (1 - g)), claro, g * .95), mix(.5, .9, g)]; } }); f.pintura(null);
    f.em(0, .172, 0, () => f.tinta('#8a4416', .55, 0).torno([[.03, 0], [.026, .01], [.001, .014]], 12));
      for (let i = 0; i < 16; i++) { const a = i * 2.4, r = .06 + (i * 37 % 11) / 11 * .1;
      f.em(sin(a) * r, .176 - r * r * 1.55, cos(a) * r, .3, a, 0, 1, () => f.tinta('#f7ead0', .7, 0).bola(.0035, .0025, .007, 4, 3)); }
    // duas espigas de trigo atadas com fita vermelha
    for (const s of [0, 1]) f.em(.19 - s * .02, .04, .17 - s * .02, 0, -.9 - s * .35, 0, 1,
      () => { f.tinta('#d8a948', .6, 0).tubo([[0, 0, .1], [0, .012, 0], [0, .02, -.09]], .0028, 4, { n: 6 });
      for (let i = 0; i < 12; i++) f.em((i % 2 ? 1 : -1) * .007, .018 + i * .0008, -.02 - i * .0075, -1.2, 0, (i % 2 ? -1 : 1) * .5, 1,
      () => f.tinta(i % 3 ? '#e2b458' : '#c9963c', .55, 0).bola(.005, .0115, .005, 5, 4)); });
    f.em(.176, .052, .188, 0, .6, 0, 1, () => f.tinta('#a5262a', .6, 0).torno([[.012, -.006], [.014, 0], [.012, .006]], 10));
  };

  M.lamparina = f => {
    // o pé de bronze, de três patas; e a lamparina de barro fino com o bico aceso
    for (let i = 0; i < 3; i++) f.em(0, 0, 0, 0, i * TAU / 3 + .5, 0, 1,
      () => { f.tinta(bronze, .3, 1).tubo([[0, .1, .012], [0, .085, .06], [0, .045, .085], [0, .012, .1], [0, .01, .125]], w => mix(.013, .009, w) + .007 * sino(w, 1, .16), 7, { n: 12 }); });
    f.tinta(bronze, .28, 1).torno([[.001, .085], [.026, .088], [.03, .1], [.016, .112], [.013, .15], [.019, .158], [.013, .166], [.012, .24], [.018, .25], [.03, .258], [.07, .272], [.074, .28],
      [.001, .28]], 18);
    const cx = .02; f.em(-cx, .282, 0, () => {
      f.tinta('#c9713a', .4, 0).torno([[.03, 0], [.05, .008], [.088, .03], [.09, .045], [.076, .06], [.066, .064], [.06, .058], [.022, .056], [.016, .05], [.001, .048]], 26,
        { raio: (u, v) => (v > .45 && v < .62 ? 1 + .012 * cos(u * TAU * 16) : 1), cor: (u, v) => mist(C('#b5602e'), C('#e09a5a'), v * .6) });
      f.tinta('#c06a34', .42, 0).tubo([[.066, .034, 0], [.11, .04, 0], [.142, .05, 0], [.156, .054, 0]], w => [.026 - .006 * sin(w * 3) + .004 * w, .02], 10, { n: 8 });
        f.em(.146, .067, 0, () => f.tinta('#1c0e08', .9, 0).bola(.012, .005, .012, 8, 4)); f.tinta('#e8dcc0', .9, 0).tubo([[.144, .06, 0], [.148, .078, 0]], .004, 5, { n: 2 });
      f.tinta('#b85f2c', .42, 0).tubo([...Array(12)].map((_, i) => { const a = i * TAU / 12; return [-.108 + .03 * cos(a), .046 + .03 * sin(a), 0]; }), .0085, 7, { anel: 1, n: 16 });
        f.em(-.14, .074, 0, -.2, -Math.PI / 2, .4, 1, () => folha(f, C('#cf7a40'), .06, .028, .42));
      for (let i = 0; i < 9; i++) { const a = i * TAU / 9; f.em(sin(a) * .042, .06, cos(a) * .042, () => f.tinta('#f0b070', .4, 0).bola(.006, .005, .006, 6, 4));
        } f.em(0, .062, 0, () => f.tinta('#d8b030', .05, 0).torno([[.02, -.004], [.001, -.003]], 12));
    });
    f.tinta(bronzeE, .4, 1).tubo([[-.12, .335, 0], [-.14, .29, .02], [-.115, .24, .03]], .0022, 4, { n: 8 });
      f.em(-.115, .235, .03, 0, 0, -.5, 1, () => f.tinta(bronze, .3, 1).tubo([[0, 0, 0], [0, -.05, 0]], w => .0032 + .003 * w, 5, { n: 3 }));
    return { chamas: [[.128, .355, 0, .062, .19, .012]] };
  };

  M.flauta = f => {
    // a flauta de canas: oito tubos do mais comprido ao mais curto, encerados e atados; encostada num ramo de louro
    f.em(0, 0, 0, -.13, .12, 0, 1, () => {
      const n = 8; for (let i = 0; i < n; i++) { const x = -.154 + i * .044, h = mix(.46, .17, pow(i / (n - 1), .85)), r = mix(.0225, .0185, i / n), y = .48 - h,
        c = C(['#d9a85a', '#cf9a4c', '#e2b56a'][i % 3]), c2 = C('#9a6a2c');
        f.em(x, 0, 0, () => { f.tinta(c, .38, 0).torno([[.001, y], [r * .92, y], [r, y + .006], [r, y + h * .42], [r * 1.12, y + h * .435], [r, y + h * .45], [r * .98, .474], [r * .9, .48],
          [r * .68, .48], [r * .62, .46], [.001, .44]], 12, { cor: (u, v) => (v > .82 ? C('#2a1608') : v > .35 && v < .55 ? c2 : mist(c, c2, .25 * sin(u * TAU * 2 + i))) }); }); }
      for (const [y, dx] of [[.4, 0], [.352, 0]]) for (const s of [-1, 1]) f.tinta(s > 0 ? '#8a2422' : '#7a1c1e', .7, 0).grade(12, 2, (u, v, p) => { const x = mix(-.18, .178, u) + dx;
        p.set(x, y + (v - .5) * .02, s * (.0245 + .003 * abs(sin(u * Math.PI * 8)))); }, { vira: s < 0 });
        f.tinta('#e8c070', .5, 0).tubo([[-.18, .376, .028], [0, .376, .031], [.178, .376, .028]], .005, 5, { n: 8 });
      for (const k of [0, 1]) f.tinta('#a52a28', .65, 0).tubo([[.182, .385, 0], [.215 + k * .012, .36, .02], [.2 + k * .03, .29, .03], [.225 + k * .02, .22 + k * .03, .035]],
        w => [.011, .0025], 5, { n: 12 });
    });
    f.em(-.05, .012, .07, 0, 0, 0, 1, () => { f.tinta('#6a4a22', .7, 0).tubo([[-.17, .008, 0], [-.04, .016, .02], [.1, .014, .012], [.22, .03, -.01]], w => .006 - .003 * w, 5, { n: 10 });
      for (let i = 0; i < 13; i++) { const u = i / 13; f.em(mix(-.15, .22, u), .016 + .008 * sin(u * 3), .016 * sin(u * 3), -1.25 + (i % 3) * .2, i % 2 ? .75 : 2.3, 0, 1,
      () => folha(f, i % 3 ? folhaV : folhaE, .07, .017, .4)); } for (const x of [-.05, .06, .13]) f.em(x, .028, .028, () => f.tinta('#2a1a3a', .25, 0).bola(.0085, .0085, .0085, 7, 5)); });
  };

  M.cesta = f => {
    f.tinta(branco, .75, 0).pintura(G('palha')).torno([[.001, .004], [.12, 0], [.13, .006], [.158, .05], [.186, .1], [.2, .145]], 32, { repete: [2, 1] }); f.pintura(null);
    for (const [r, y, d] of [[.204, .15, 0], [.13, .008, .5]]) f.tinta('#c08a44', .7, 0).grade(d ? 22 : 40, 4,
      (u, v, p) => { const a = u * TAU, b = v * TAU, k = 1 + .22 * cos(b * 2 + a * 22 + d); p.set(sin(a) * (r + cos(b) * .0115 * k), y + sin(b) * .0115 * k, cos(a) * (r + cos(b) * .0115 * k)); },
      { fecha: 1, vira: 1, cor: (u, v) => mist(C('#d8a860'), C('#7a4c20'), .5 + .5 * cos(v * TAU * 2 + u * TAU * 22 + d + 1)) });
      f.em(0, .1, 0, () => f.tinta('#3a2412', .9, 0).torno([[.186, 0], [.001, .01]], 16));
    const maca = (x, y, z, r, c, c2) => f.em(x, y, z, .3, x * 9, .2, 1,
      () => { f.tinta(c, .24, 0).torno([[.001, -r * .78], [r * .4, -r * .86], [r * .86, -r * .5], [r, r * .05], [r * .84, r * .62], [r * .42, r * .84], [r * .1, r * .66], [.001, r * .6]], 11,
      { cor: (u, v) => mist(c, c2, lisa(.2, .9, .5 + .5 * sin(u * TAU + 1)) * .75 + .2 * lisa(.75, 1, v)) });
      f.tinta('#4a2f16', .8, 0).tubo([[0, r * .6, 0], [r * .1, r * 1.1, 0]], .004, 4, { n: 2 }); });
    maca(-.09, .175, .085, .062, C('#b81e1c'), C('#e8a83a')); maca(.03, .18, .115, .058, C('#c93a1e'), C('#e8c04a')); maca(-.05, .17, -.1, .06, C('#9ab03a'), C('#d8c24a'));
      maca(.1, .172, -.075, .06, C('#c2281c'), C('#e2902c'));
    // a romã aberta, a pera, os figos, o cacho que pende
    f.em(-.02, .235, .01, -.15, .3, -.25, 1, () => { f.tinta('#b5342a', .4, 0).torno([[.001, -.062], [.04, -.054], [.066, -.01], [.058, .034], [.026, .056], [.018, .068], [.026, .084]], 14,
      { raio: (u, v) => (v > .9 ? 1 + .3 * cos(u * TAU * 5) : 1), cor: (u, v) => mist(C('#c23a2a'), C('#e2a050'), .3 + .3 * sin(u * 9)) });
      for (let i = 0; i < 9; i++) { const a = i * 2.4, r = .009 * sqrt(i) * 1.35;
      f.em(r * cos(a), r * sin(a) * 1.25, .062 - r * r * 8, () => f.tinta('#e0103a', .08, .1).bola(.0088, .0088, .008, 6, 4)); } });
    f.em(.115, .205, .06, .2, 0, -.7, 1, () => f.tinta('#c9b03c', .42, 0).torno([[.001, -.055], [.036, -.05], [.052, -.015], [.042, .025], [.024, .055], [.015, .08], [.001, .088]], 12,
      { cor: (u, v) => mist(C('#b8b03a'), C('#d88a3a'), lisa(.3, 1, .5 + .5 * sin(u * TAU))) }));
      for (const [x, y, z, k] of [[.075, .25, .0, 1], [.02, .245, -.075, .92]]) f.em(x, y, z, .4, 1, .5, k,
      () => f.tinta('#4a2140', .5, 0).torno([[.001, -.036], [.028, -.026], [.036, .0], [.022, .028], [.008, .044], [.001, .048]], 10,
      { cor: (u, v) => mist(C('#3a1a3a'), C('#8a9a4a'), .6 * lisa(.6, 1, v)) }));
    const uva = [[0, 0, 0]]; for (let j = 0; j < 5; j++) for (let i = 0; i < 5 - j; i++) uva.push([(i - (4 - j) / 2) * .021, -.018 * j - .01, .012 * ((i + j) % 2)]);
      f.em(-.115, .165, .155, .35, -.55, .1, 1, () => { for (const [x, y, z] of uva) f.em(x, y, z,
      () => f.tinta('#4a1f5a', .22, 0).bola(.0135, .0135, .0135, 7, 5, { cor: (u, v) => mist(C('#3a1448'), C('#9a6ab0'), .55 * lisa(.55, 1, v)) })); });
    for (const [x, y, z, rx, ry, k] of [[-.15, .175, .12, -.9, -.8, 1], [-.12, .185, .02, -.7, -1.7, 1.1], [.16, .17, .08, -1.1, 1, 1], [.0, .19, .17, -1.2, .1, .9],
      [.13, .21, -.01, -.5, 1.4, .9], [-.03, .27, -.03, -.4, 2.6, .8]]) f.em(x, y, z, rx, ry, 0, k, () => folha(f, k > 1 ? folhaE : folhaV, .085, .03, .5));
  };

  M.espelho = f => {
    f.em(0, 0, 0, 0, 0, 0, 1, () => { f.tinta(bronzeE, .4, 1).torno([[.001, 0], [.1, 0], [.106, .008], [.098, .02], [.05, .032], [.022, .05], [.014, .066]], 24); });
    f.tinta(bronze, .28, 1).torno([[.014, .066], [.02, .076], [.013, .086], [.0115, .13], [.0145, .165], [.022, .176], [.014, .186], [.02, .2]], 14,
      { raio: (u, v) => (v > .25 && v < .65 ? 1 + .1 * cos(u * TAU * 8) : 1) });
    // as volutas e a palmeta que seguram o disco
    for (const s of [-1, 1]) f.tinta(ouro, .25, 1).tubo([...Array(16)].map((_, i) => { const a = i / 15 * 4.6, r = .034 * (1 - i / 19);
      return [s * (.012 + .034 - r * cos(a)), .2 + r * sin(a) * .9, 0]; }), w => .0075 - .003 * w, 6, { n: 20 });
      for (let i = -2; i < 3; i++) f.em(0, .192, .012, -.15, 0, -i * .5, 1, () => f.tinta(ouro, .25, 1).bola(.008, .03, .006, 6, 5));
    f.em(0, .362, 0, -.07, 0, 0, 1, () => {
      const R = .158; f.tinta('#ffe2b0', .05, 1).grade(40, 5, (u, v, p) => { const a = u * TAU, r = R * .93 * (1 - v); p.set(sin(a) * r, cos(a) * r, .0085 + .007 * (1 - pow(r / R, 2))); },
        { fecha: 1, vira: 1, cor: (u, v) => [mist(C('#e8b878'), C('#fff0d0'), v), .045 + .03 * (1 - v), 1] });
      f.tinta(ouro, .25, 1).grade(48, 6, (u, v, p) => { const a = u * TAU, b = v * TAU, k = 1 + .16 * cos(a * 48 / 2);
        p.set(sin(a) * (R + cos(b) * .0125 * k), cos(a) * (R + cos(b) * .0125 * k), sin(b) * .0125 * k); }, { fecha: 1, cor: (u, v) => (sin(v * TAU) > .3 ? ouro : ouroV) });
      f.tinta(branco, .3, 1).pintura(G('espelho')).em(0, 0, 0, 0, Math.PI, 0, 1, () => f.junta(new THREE.CircleGeometry(R * .97, 32).translate(0, 0, .006))); f.pintura(null);
      for (let i = 0; i < 7; i++) { const a = (i - 3) * .3; f.em(sin(a) * (R + .012), cos(a) * (R + .012), 0, 0, 0, -a, 1,
        () => { f.tinta(i === 3 ? '#b8182a' : ouro, i === 3 ? .08 : .25, i === 3 ? .2 : 1).bola(i === 3 ? .014 : .0085, i === 3 ? .018 : .015, i === 3 ? .01 : .007, 8, 5); }); }
    });
  };

  M.touro = f => {
    const pelo = C('#efe3cc'), sombra = C('#b59a78'), casco = C('#3a2a20'); f.tinta('#7a4a2a', .6, 0).pintura(G('madeira')).caixa(.44, .035, .2, .008); f.pintura(null);
      f.em(0, .0175, 0, () => f.tinta(ouro, .3, 1).caixa(.452, .01, .212, .003));
    f.em(-.015, .02, 0, () => {
      // o corpo de uma ponta à outra: a anca, a barriga, o cupim, o pescoço grosso
      f.tinta(pelo, .55, 0).tubo([[-.17, .215, 0], [-.14, .225, 0], [-.05, .215, 0], [.04, .222, 0], [.1, .25, 0], [.148, .278, 0], [.178, .28, 0]],
        w => { const q = [[0, .03, .03], [.1, .068, .058], [.28, .078, .066], [.5, .08, .067], [.68, .092, .066], [.85, .07, .05], [1, .045, .038]]; let i = 0;
        while (i < q.length - 2 && w > q[i + 1][0]) i++; const k = lisa(q[i][0], q[i + 1][0], w); return [mix(q[i][1], q[i + 1][1], k), mix(q[i][2], q[i + 1][2], k)]; }, 16,
        { n: 22, cor: (u, v, p) => mist(pelo, sombra, .7 * lisa(.2, .13, p.y)) });
      // a papada e a cabeça baixa, o focinho, os olhos, as orelhas, os chifres de ouro
      f.em(.125, .185, 0, 0, 0, .5, 1, () => f.tinta(pelo, .55, 0).bola(.035, .06, .018, 10, 7));
        f.em(.185, .285, 0, 0, 0, -.65, 1, () => { f.tubo([[-.03, 0, 0], [.02, .004, 0], [.055, -.002, 0], [.095, -.006, 0], [.108, -.006, 0]],
        w => [mix(.044, .024, lisa(.1, .8, w)) + .006 * sino(w, .92, .1), mix(.04, .024, lisa(0, .75, w)) + .006 * sino(w, .92, .1)], 12,
        { n: 14, cor: (u, v) => mist(pelo, C('#8a6a58'), lisa(.78, .9, v)) }); for (const s of [-1, 1]) { f.em(.028, .017, s * .036, () => f.tinta('#140c08', .1, 0).bola(.0072, .0072, .005, 7, 5));
        f.em(.106, .004, s * .013, () => f.tinta('#2a1812', .6, 0).bola(.004, .005, .004, 5, 4)); f.em(-.012, .02, s * .042, s * .5, 0, 0, 1, () => f.tinta(pelo, .6, 0).bola(.012, .009, .026, 7, 5));
        f.tinta(ouro, .22, 1).tubo([[-.008, .038, s * .026], [-.004, .052, s * .062], [.02, .082, s * .086], [.042, .115, s * .075]], w => mix(.0135, .002, w), 8, { n: 10 });
        } f.em(.0, .046, 0, () => { for (let i = 0; i < 7; i++) f.em(.012 * cos(i * 2.2) + .008, .003 * (i % 3), .014 * sin(i * 2.2), () => f.tinta('#d8c4a2', .7, 0).bola(.009, .008, .009, 6, 4));
        }); });
      // as pernas: uma da frente dobrada, a andar
      const perna = (x, z, P, r) => { f.tinta(pelo, .55, 0).tubo(P.map(([a, b]) => [x + a, b, z]), w => mix(r, .0125, lisa(0, .55, w)) + .004 * sino(w, .62, .08) + .006 * sino(w, 1, .1), 8,
        { n: 12, cor: (u, v) => mist(pelo, casco, lisa(.86, .9, v)) }); };
      perna(.09, .036, [[0, .2], [.012, .13], [.004, .075], [.006, .035], [.012, .002]], .034); perna(.095, -.036, [[0, .2], [.035, .14], [.055, .1], [.036, .062], [.03, .04]], .034);
        perna(-.12, .036, [[0, .21], [.012, .14], [-.022, .09], [-.014, .04], [-.006, .002]], .042); perna(-.125, -.036, [[0, .21], [-.004, .14], [-.044, .09], [-.04, .04], [-.034, .002]], .042);
      f.tinta(pelo, .6, 0).tubo([[-.165, .245, 0], [-.195, .235, .005], [-.2, .17, .012], [-.192, .11, .016]], w => .0065 - .002 * w, 6, { n: 12 });
        f.em(-.19, .092, .017, () => f.tinta('#8a6a4a', .8, 0).bola(.011, .028, .011, 7, 5));
      // a manta bordada e a grinalda
      f.tinta(branco, .7, 0).pintura(G('manto')).grade(14, 4, (u, v, p) => { const a = mix(-2.0, 2.0, u); p.set(mix(-.1, .04, v), .2195 + .087 * cos(a), sin(a) * .0735); }, {});
        f.pintura(null); for (let i = 0; i < 15; i++) { const a = i / 15 * TAU, x = .128 - .03 * cos(a), y = .246 + .082 * cos(a), z = .062 * sin(a);
        f.em(x, y, z, 0, Math.atan2(sin(a), .5), 0, 1, () => { if (i % 2) flor(f, C(['#d8344a', '#f2b03a', '#f2e6d0'][i % 3]), .019, 5); else folha(f, folhaV, .036, .012, .5); }); }
    });
  };

  M.elmo = f => {
    const b = C('#d09a52'), be = C('#8a5526'); f.em(0, 0, 0, 0, .0, 0, 1, () => {
      // a casca: aberta nos olhos e na boca, com o nariz no meio
      const R = (a, y) => { const t = min(1, y / .32), z = .128 * (y > .17 ? sqrt(max(0, 1 - pow((y - .17) / .165, 2))) : 1) * (y < .17 ? 1 - .1 * pow((.17 - y) / .17, 1.2) : 1),
        frente = cos(a), nuca = max(0, -frente); void t; return [z * .93, z * (1.06 + .1 * nuca * lisa(.1, 0, y) + .05 * max(0, frente))]; };
      const abre = y => (y < .125 ? .1 + .02 * sin(y * 30) : y < .19 ? mix(.14, .86, pow(max(0, 1 - pow((y - .158) / .034, 2)), .5)) : 0),
        Y = [0, .012, .05, .115, .128, .138, .158, .178, .188, .194, .215, .25, .285, .312, .335];
      const casca = (k, vira, cor) => f.grade(vira ? 20 : 32, Y.length - 1, (u, v, p) => { const y = Y[Math.round(v * (Y.length - 1))], a0 = abre(y), a = mix(a0, TAU - a0, u),
        [rx, rz] = R(a, y); p.set(sin(a) * rx * k, y + (y < .03 ? .02 * cos(a) - .012 : 0) * (1 - y / .03) + .0 + .012, cos(a) * rz * k); }, { vira, cor }); f.tinta(b, .2, 1);
        casca(1, 0, (u, v) => { const y = Y[Math.round(v * (Y.length - 1))]; return [mist(b, be, (y < .02 ? .5 : 0) + (u < .03 || u > .97 ? .35 : 0)), .2, 1]; });
        casca(.93, 1, () => [C('#1c0f08'), .9, 0]);
      // a sobrancelha em relevo, o nariz, a beira
      for (const s of [-1, 1]) { f.tinta(ouro, .22, 1).tubo([[s * .008, .2, .141], [s * .05, .213, .128], [s * .095, .206, .088], [s * .117, .186, .035]], w => [.007 * (1 - .5 * w), .0055], 6,
        { n: 10 }); f.tinta(ouro, .22, 1).tubo([[s * .02, .13, .134], [s * .016, .07, .13], [s * .018, .012, .126]], .0036, 5, { n: 6 });
        for (let i = 0; i < 3; i++) f.em(s * .118, .24 - i * .001, -.02 - i * .03, 0, s * (1.45 + i * .2), 0, 1, () => f.tinta(ouro, .22, 1).bola(.0085, .0085, .005, 8, 5)); }
      f.tinta(b, .18, 1).tubo([[0, .212, .139], [0, .17, .147], [0, .125, .148], [0, .098, .143]], w => [.011 - .003 * sin(w * 3.14) + .004 * w, .007], 7, { n: 8 });
        f.em(0, .245, .131, -.35, 0, 0, 1, () => { for (let i = -2; i < 3; i++) f.em(0, 0, 0, 0, 0, -i * .45, 1, () => f.tinta(ouro, .22, 1).bola(.006, .03, .004, 6, 5)); });
    });
    // a crista: o suporte de ouro lavrado e a crina vermelha, em leque da testa à nuca
    const arc = a => [.33 + 0 * a, a]; void arc; f.tinta(ouro, .24,
      1).tubo([...Array(14)].map((_, i) => { const a = mix(-1.1, 2.0, i / 13); return [0, .182 + .168 * cos(a), .012 - .158 * sin(a)]; }), w => [.0085, .012], 6, { n: 22, cima: [1, 0, 0] });
    for (const s of [-1, 1]) f.tinta('#a5141c', .7, 0).grade(36, 2,
      (u, v, p) => { const a = mix(-1.02, 2.12, u), h = (.052 + .03 * sin(min(1, u * 1.15) * Math.PI)) * 1 * (u > .86 ? 1 + (u - .86) * 2.5 : 1), r = .172 + h * v;
      p.set(s * (.018 * (1 - .35 * v) * (v === 1 ? 0 : 1) ), .182 + r * cos(a) * .985, .012 - r * sin(a) * .945); },
      { vira: s < 0, cor: (u, v) => mist(mist(C('#7a0c14'), C('#d8262a'), v), C('#f0d8b0'), abs((u * 6) % 1 - .5) < .1 ? .55 : 0) });
  };

  M.mascara = f => {
    // as duas máscaras do teatro: a que ri, à frente; a que chora, atrás do ombro dela
    const cara = (pele, funda, ri, cabelo) => {
      const W = .118, H = .158, Z = (x, y) => { const X = x / W, Q = y / H; let z = .092 * pow(max(0, 1 - (X * X + Q * Q) * .96), .55);
        for (const s of [-1, 1]) { z += (ri ? .02 : .008) * sino(x, s * .058, .034) * sino(y, ri ? -.02 : -.035, .032); z -= .014 * sino(x, s * .045, .026) * sino(y, .026, .02);
        } return z + .012 * sino(x, 0, .03) * sino(y, .06, .04) + .01 * sino(x, 0, .04) * sino(y, -.14, .03); };
      f.grade(24, 8, (u, v, p) => { const a = u * TAU, r = pow(1 - v, .8), x = sin(a) * W * r * (1 - .1 * max(0, -cos(a)) * r), y = cos(a) * H * r; p.set(x, y, Z(x, y)); },
        { fecha: 1, vira: 1, cor: (u, v, p) => { const c = mist(pele, funda, .5 * lisa(.35, 0, v));
        return [mist(c, C('#d8603c'), .5 * (sino(p.x, .06, .026) + sino(p.x, -.06, .026)) * sino(p.y, ri ? -.02 : -.04, .028)), .34, 0]; } });
      f.tinta(funda, .8, 0).grade(14, 1, (u, v, p) => { const a = u * TAU; p.set(sin(a) * W * (1 - .1 * v), cos(a) * H * (1 - .08 * v), .02 - .03 * v); }, { fecha: 1 });
      // o que se pinta por cima, colado à cara: os olhos e a boca de buraco escuro, com a beira em relevo
      const cola = (n, forma, cor, sobe) => f.tinta(cor, .9, 0).grade(n, 2, (u, v, p) => { const [x, y] = forma(u, 1 - v); p.set(x, y, Z(x, y) + sobe); }, { fecha: 1, vira: 1 }),
        risco = (pts, r, cor, o) => f.tinta(cor, .4, 0).tubo(pts.map(([x, y]) => [x, y, Z(x, y) + r * .35]), w => r * (o && o.anel ? 1 : .35 + .65 * sin(w * Math.PI)), 5, o || { n: 9 });
      const boca = (u, k) => { const a = u * TAU, x = .064 * sin(a) * k, q = cos(a) * k;
        return ri ? [x, -.066 + 7 * x * x + (q > 0 ? .006 : .044) * q * (1 - pow(abs(x) / .068, 3))] : [x, -.07 - 8 * x * x + (q > 0 ? .032 : .004) * q * (1 - pow(abs(x) / .068, 3))]; };
      cola(16, boca, '#1a0608', .0025); risco([...Array(14)].map((_, i) => boca(i / 14, 1.02)), .0075, ri ? '#b8322a' : '#4a5a78', { anel: 1, n: 18 });
        if (ri) f.tinta('#d8504a', .4, 0).grade(8, 1, (u, v, p) => { const [x, y] = boca(.32 + .36 * u, .4 + .5 * v); p.set(x, y, Z(x, y) + .005); }, {});
      for (const s of [-1, 1]) { const olho = (u, k) => { const a = u * TAU, x = .026 * sin(a) * k, q = cos(a) * k;
        return [s * (.046 + x), ri ? .026 - 14 * x * x + (q > 0 ? .016 : .001) * q : .03 - s * 0 - .32 * x - 6 * x * x + (q > 0 ? .006 : .013) * q]; }; cola(12, olho, '#120608', .003);
        risco([[-.034, 0], [-.012, .5], [.012, .5], [.034, 0]].map(([x, b]) => [s * (.047 + x), (ri ? .062 : .06 - .55 * x) + b * (ri ? .03 : .008)]), .0085, cabelo);
        if (!ri) risco([[-.024, 0], [0, -.4], [.022, -.2]].map(([x, b]) => [s * (.046 + x), .008 + b * .02]), .0035, funda);
        else risco([[.05, 0], [.062, -.02], [.058, -.042]].map(([x, b]) => [s * (x + .012), -.02 + b]), .0035, funda); }
      f.tinta(pele, .34, 0).tubo([[0, .052, Z(0, .052) - .004], [0, .02, Z(0, .02) + .008], [0, -.012, Z(0, -.012) + .022], [0, -.026, Z(0, -.026) + .008]],
        w => [.008 + .011 * w * w, .008 + .008 * w], 7, { n: 8, cor: (u, v) => mist(pele, funda, .25 * abs(cos(u * TAU))) });
      // os cachos em volta da testa
      for (let i = 0; i < 7; i++) { const a = mix(-1.45, 1.45, i / 6), x = sin(a) * W * 1.02, y = cos(a) * H * 1.02;
        f.em(x, y, .028, 0, 0, -a, 1, () => f.tinta(cabelo, .5, 0).tubo([...Array(6)].map((_, k) => { const q = k * 1.05;
        return [.017 * sin(q) * (1 - k * .07), .015 * cos(q) * (1 - k * .07), .005 * k]; }), w => .0135 * (1 - .4 * w), 5, { n: 7 })); }
    };
    f.em(.095, .3, -.055, -.14, .26, -.14, .92, () => { cara(C('#a9bccb'), C('#5a7086'), 0, C('#33475e'));
      f.em(.05, -.012, .083, () => f.tinta('#bfe8ff', .05, .1).torno([[.001, -.012], [.007, -.007], [.0065, .0], [.001, .018]], 8)); });
    f.em(-.075, .205, .055, -.1, -.2, .1, 1.08, () => { cara(C('#f0d2a0'), C('#b57a42'), 1, C('#7a3a16'));
      for (let i = 0; i < 8; i++) { const a = mix(-1.05, 1.05, i / 7);
      f.em(sin(a) * .128, cos(a) * .172 + .004, .052, .5, 0, -a + (i % 2 ? .6 : -.6), 1, () => folha(f, i % 2 ? folhaV : folhaE, .058, .021, .45));
      } for (const s of [-1, 1]) f.em(s * .018, .168, .066, () => f.tinta('#5a1a4a', .22, 0).bola(.012, .012, .012, 7, 5)); });
    for (const [s, c] of [[-1, '#c2242c'], [1, '#d8a03a']]) f.tinta(c, .6,
      0).tubo([[s * .2 - .045 * (1 + s), .2, .03], [s * .23 - .045 * (1 + s), .13, .06], [s * .205 - .045 * (1 + s), .07, .08], [s * .235 - .04 * (1 + s), .01, .1]], w => [.0135, .002], 5,
      { n: 12 }); f.em(-.0, .012, .01, () => f.tinta('#6a3c20', .6, 0).pintura(G('madeira')).caixa(.3, .024, .17, .006)); f.pintura(null);
      f.tinta('#6a3c20', .6, 0).tubo([[.09, .02, -.06], [.095, .25, -.07]], .009, 6, { n: 2 }); f.tubo([[-.075, .02, .02], [-.075, .15, .035]], .009, 6, { n: 2 });
  };

  M.lira = f => {
    // o casco de tartaruga, os dois braços de chifre, a trave, sete cordas; de pé num estrado
    f.em(0, .018, 0, () => f.tinta('#7a4526', .6, 0).pintura(G('madeira')).caixa(.24, .036, .13, .008)); f.pintura(null); f.em(0, .034, 0, () => f.tinta(ouro, .28, 1).caixa(.248, .008, .138, .003));
    f.em(0, .15, 0, 0, 0, 0, 1, () => {
      f.tinta('#5a3416', .22, 0).grade(26, 9, (u, v, p) => { const a = u * TAU, r = sin((1 - v) * Math.PI / 2);
        p.set(sin(a) * .122 * r, cos(a) * .112 * r * (1 - .08 * cos(a)), -.012 - .068 * cos((1 - v) * Math.PI / 2)); },
        { fecha: 1, cor: (u, v, p) => { let d = 9, e = 9; for (const [x, y] of [[0, .062], [0, 0], [0, -.062], [.06, .034], [-.06, .034], [.06, -.03], [-.06, -.03], [.1, 0], [-.1, 0], [.05, .09],
        [-.05, .09], [.05, -.085], [-.05, -.085]]) { const q = pow(p.x - x, 2) + pow(p.y - y, 2); if (q < d) { e = d; d = q; } else if (q < e) e = q;
        } return [mist(C('#b87a34'), C('#2a1408'), lisa(.014, .002, sqrt(e) - sqrt(d)) * .9 + lisa(.0, .03, sqrt(d)) * .35), .2]; } });
      f.tinta('#e8d4a8', .7, 0).grade(26, 4, (u, v, p) => { const a = u * TAU, r = 1 - v; p.set(sin(a) * .122 * r, cos(a) * .112 * r * (1 - .08 * cos(a)), -.006 + .006 * (1 - r * r)); },
        { fecha: 1, vira: 1, cor: (u, v) => (v === 0 ? C('#7a3a1c') : v < .3 ? C('#c98a4a') : C('#ecd9b0')) });
        f.tinta(ouro, .25, 1).tubo([...Array(16)].map((_, i) => { const a = i * TAU / 16; return [sin(a) * .123, cos(a) * .113 * (1 - .08 * cos(a)), -.008]; }), .0062, 6, { anel: 1, n: 30 });
        for (const s of [-1, 1]) f.em(s * .052, .03, .001, () => f.tinta('#2a140a', .9, 0).torno([[.014, 0], [.001, .001]], 12, {})) ;
    });
    for (const s of [-1, 1]) { f.tinta('#efdcb4', .3, 0).tubo([[s * .062, .2, -.02], [s * .125, .28, -.012], [s * .15, .37, .0], [s * .118, .45, .004], [s * .112, .5, .0],
      [s * .15, .535, -.012]], w => mix(.0165, .0085, w), 9, { n: 22, cor: (u, v) => mist(mist(C('#8a5a30'), C('#f2e2bc'), lisa(0, .35, v)), C('#3a2214'), lisa(.88, 1, v)) });
      for (const y of [.3, .42]) f.em(s * (y < .4 ? .134 : .13), y, -.004, 0, 0, s * (y < .4 ? -.5 : .35), 1, () => f.tinta(ouro, .24, 1).torno([[.0155, -.01], [.0185, 0], [.0155, .01]], 10)); }
    f.em(0, .472, .002, 0, 0, Math.PI / 2, 1, () => f.tinta('#9a5a2c', .4, 0).torno([[.001, -.165], [.012, -.162], [.014, -.15], [.0085, -.142], [.0095, 0], [.0085, .142], [.014, .15],
      [.012, .162], [.001, .165]], 10, { cor: (u, v) => (v < .3 || v > .7 ? ouro : C('#9a5a2c')) })); f.em(0, .092, .012, () => f.tinta('#5a3018', .5, 0).caixa(.095, .012, .016, .003));
    for (let i = 0; i < 7; i++) { const x = (i - 3); f.tinta(i % 2 ? '#fff0cc' : '#f2cf84', .25, .4).tubo([[x * .0125, .092, .018], [x * .0205, .474, .013]], .0017, 4, { n: 1, tampa: false });
      f.em(x * .0205, .474, .003, 0, 0, Math.PI / 2, 1, () => f.tinta(ouro, .25, 1).torno([[.012, -.004], [.014, 0], [.012, .004]], 8)); }
    for (const k of [0, 1]) f.tinta('#2a7a8a', .6, 0).tubo([[-.142, .34, .012], [-.19 - k * .012, .3, .03], [-.17 - k * .03, .23, .035], [-.2 - k * .01, .16 + k * .03, .04]], w => [.012, .002],
      5, { n: 12 });
  };

  M.colar = f => {
    // o busto de madeira escura e o colar largo de sete voltas, com as gotas na barra
    f.tinta('#4a2816', .4, 0).torno([[.001, 0], [.088, 0], [.092, .012], [.07, .026], [.034, .05], [.03, .085]], 20, { cor: () => C('#5a3018') }); 
    const cores = ['#d9a441', '#2aa79a', '#1f4a9a', '#d9a441', '#c2402a', '#2aa79a', '#1f4a9a', '#e8b850'].map(C), nv = 13,
      sup = (a, w, sobe) => { const fr = cos(a), m = lisa(-.55, 1, fr), rx = mix(.066, .212, pow(w, .92)), rz = mix(.064, fr > 0 ? .118 : .085, w),
      y = mix(.43, mix(.372, .215, m), pow(w, mix(1.5, .95, m))); return [sin(a) * (rx + sobe * .6), y + sobe * .75, fr * rz + sobe * .75 * fr]; };
    f.tinta('#3a2014', .36, 0).grade(20, 9, (u, v, p) => { const a = u * TAU; if (v > .7) { const k = (v - .7) / .3, r = mix(.062, .05, k) + .012 * lisa(.8, 1, k);
      p.set(sin(a) * r, .43 + .06 * k, cos(a) * r); } else if (v > .3) { const [x, y, z] = sup(a, 1 - (v - .3) / .4, -.012); p.set(x, y, z); } else { const [x, y, z] = sup(a, 1, -.012), k = v / .3;
      p.set(mix(.05, x, pow(k, .5)), mix(.085, y, k), mix(sin(a) * 0 + cos(a) * .05, z, pow(k, .5))); if (k < 1) p.x = sin(a) * mix(.05, .2, pow(k, .5)); } },
      { fecha: 1, cor: (u, v) => mist(C('#4a2816'), C('#8a5430'), .3 + .3 * sin(v * 26 + sin(u * TAU) * 2)) }); f.em(0, .492, 0, () => f.tinta('#6a4026', .4, 0).bola(.06, .016, .06, 14, 4));
    f.tinta(branco, .22, 0).grade(52, nv, (u, v, p) => { const a = u * TAU, j = Math.round(v * nv), sobe = j % 2 ? .0085 : -.001; p.set(...sup(a, v, sobe)); },
      { fecha: 1, vira: 1, cor: (u, v) => { const j = min(6, Math.floor(v * 6.999)), i = Math.round(u * 52), q = cores[j], claro = i % 2 === 0;
      return [claro ? mist(q, branco, .22) : mist(q, negro, .42), j === 0 || j === 3 || j === 6 ? .2 : .16, j === 0 || j === 3 || j === 6 ? 1 : .1]; } });
    for (let i = 0; i < 20; i++) { const a = (i + .5) / 20 * TAU, [x, y, z] = sup(a, 1.04, .004);
      f.em(x, y - .012, z, .1, a, 0, 1, () => f.tinta(i % 2 ? '#d9a441' : '#2aa79a', .18, i % 2 ? 1 : .1).torno([[.001, -.024], [.0075, -.013], [.0055, 0], [.001, .012]], 5)); }
    f.em(0, .222, .134, -.1, 0, 0, 1, () => { f.tinta(ouro, .2, 1).torno([[.024, 0], [.028, .004]], 14);
      f.em(0, 0, 0, () => { f.tinta(ouro, .2, 1).bola(.031, .025, .01, 14, 6); f.em(0, .001, .007, () => pedra(f, '#1f9a8a', .019, .009)); }); });
  };

  M.taca = f => {
    const go = (u, k, n) => 1 + k * pow(abs(cos(u * Math.PI * n)), .8);
      f.tinta(ouro, .16, 1).torno([[.001, 0], [.1, 0], [.106, .008], [.1, .018], [.066, .03], [.034, .048], [.021, .072]], 32,
      { raio: (u, v) => (v > .3 && v < .8 ? go(u, .05, 12) : 1), cor: (u, v) => mist(ouro, ouroV, .3 * v) });
    f.torno([[.021, .072], [.017, .09], [.017, .104], [.03, .114], [.036, .126], [.03, .138], [.017, .148], [.018, .166], [.034, .18]], 16);
      for (let i = 0; i < 6; i++) { const a = i * TAU / 6; f.em(sin(a) * .035, .126, cos(a) * .035, 0, a, 0, 1, () => pedra(f, i % 2 ? '#1a6a9a' : '#b8182a', .0085, .006)); }
    // o bojo gomado em baixo, a faixa lavrada no meio, a boca aberta; e o vinho
    f.tinta(ouro, .16, 1).torno([[.034, .18], [.07, .19], [.104, .215], [.124, .25], [.13, .28]], 48, { raio: (u, v) => go(u, .045 * sin(v * Math.PI), 16) - .02 * sin(v * Math.PI) });
      f.tinta('#ffd277', .2, 1).pintura(G('lavra')).torno([[.13, .28], [.1335, .285], [.1335, .345], [.13, .35]], 40, { repete: [2, 1] }); f.pintura(null);
      f.tinta(ouro, .14, 1).torno([[.13, .35], [.131, .37], [.139, .395], [.147, .404], [.145, .41], [.136, .404], [.125, .37], [.122, .35]], 40,
      { cor: (u, v) => mist(ouro, C('#fff0c0'), .4 * sino(v, .55, .15)) });
    f.em(0, .368, 0, () => f.tinta('#6a0a20', .04, 0).grade(28, 3, (u, v, p) => { const r = .1255 * (1 - v), a = u * TAU; p.set(sin(a) * r, .002 * sin(a * 3) * v * (1 - v) * 4, cos(a) * r); },
      { fecha: 1, cor: (u, v) => mist(C('#8a1430'), C('#4a0618'), v) }));
      for (let i = 0; i < 8; i++) { const a = (i + .5) * TAU / 8; f.em(sin(a) * .1355, .315, cos(a) * .1355, 0, a, 0, 1,
      () => pedra(f, ['#b8182a', '#1a8a6a', '#1f4a9a', '#e8dcc8'][i % 4], .012, .008)); }
    for (const s of [-1, 1]) { f.tinta(ouro, .18, 1).tubo([[s * .128, .39, 0], [s * .175, .425, 0], [s * .222, .408, 0], [s * .222, .345, 0], [s * .185, .29, 0], [s * .118, .245, 0]],
      w => [.0115 - .003 * sin(w * 3.14), .0085], 9, { n: 24, cima: [0, 0, 1] });
      f.tubo([...Array(9)].map((_, i) => { const a = i * .7, r = .016 * (1 - i / 11); return [s * (.2 + r * cos(a)), .425 + .012 + r * sin(a), 0]; }), w => .0055 * (1 - .5 * w), 6, { n: 12 }); }
  };

  M.manto = f => {
    // três dobras gordas de púrpura, uma sobre a outra; a barra de ouro à vista; a ponta que cai, com a franja; a fíbula
    const c1 = C('#6a1244'), dobra = (y, w, h, d, gx, s, g) => f.em(gx, y, 0, 0, g || 0, 0, 1, () => {
      f.tinta(branco, .55, 0).pintura(G('manto')).grade(24, 5, (u, v, p) => { const a = u * TAU, ca = cos(a), sa = sin(a), e = .42, X = Math.sign(ca) * pow(abs(ca), e) * w / 2,
        Y = Math.sign(sa) * pow(abs(sa), .8) * h / 2, z = (v - .5) * d;
        p.set(X + .006 * sin(v * 9 + s), Y * (1 + .1 * sin(X * 22 + v * 7 + s)) + .005 * sin(v * 12 + X * 15 + s) + h / 2, z + .006 * sin(X * 18 + s)); },
        { fecha: 1, vira: 1, repete: [1, 1], cor: (u, v, p) => mist(C('#ffffff'), C('#8a6a80'), .55 * lisa(h * .35, 0, p.y)) }); f.pintura(null);
      for (const l of [-1, 1]) for (let k = 0; k < 3; k++) f.tinta(k % 2 ? '#8a1f5a' : '#4a0a30', .7, 0).grade(18, 1,
        (u, v, p) => { const a = u * TAU, q = (1 - k * .3) * (1 - v * .3), ca = cos(a), sa = sin(a);
        p.set(Math.sign(ca) * pow(abs(ca), .42) * w / 2 * q, h / 2 + Math.sign(sa) * pow(abs(sa), .8) * h / 2 * q, l * (d / 2 - .004 + .004 * k)); }, { fecha: 1, vira: l > 0 });
    }); dobra(.0, .46, .078, .3, 0, 0, .03); dobra(.074, .43, .07, .285, -.008, 2, -.05); dobra(.14, .4, .062, .27, .006, 4, .04);
    // a ponta solta: desce pela frente e abre
    f.tinta(branco, .55, 0).pintura(G('manto', [0, 0, .45, 1])).grade(12, 14, (u, v, p) => { const q = v * 1.0, x = (u - .5) * mix(.16, .235, v), ond = sin(u * 14 + v * 2) * .008 * v;
      if (q < .4) p.set(x - .05, .209 + .004 * sin(u * 9), mix(-.09, .142, q / .4));
      else { const k = (q - .4) / .6; p.set(x - .05 - .015 * k, .208 - .185 * lisa(0, 1, k) * (.96 + .04 * k), .142 + .02 * sin(min(1, k * 3) * 1.57) + .035 * k * k + ond); } },
      { vira: 1, cor: (u, v) => mist(branco, C('#a07a92'), .3 * (.5 + .5 * sin(u * 14 + v * 2))) }); f.pintura(null);
      for (let i = 0; i < 15; i++) { const u = (i + .5) / 15; f.tinta(ouro, .4,
      .7).tubo([[(u - .5) * .232 - .065, .03, .196 + sin(u * 14 + 2) * .008], [(u - .5) * .24 - .065, .002, .205 + sin(u * 14 + 2) * .009]], w => .0032 + .003 * w, 4, { n: 1 }); }
    f.em(-.05, .222, .055, -Math.PI / 2, 0, 0, 1, () => { f.tinta(ouro, .18, 1).torno([[.05, -.006], [.052, 0], [.044, .007], [.03, .006]], 24, {});
      f.em(0, 0, 0, Math.PI / 2, 0, 0, 1, () => { f.tinta(ouro, .18, 1).torno([[.05, -.004], [.053, .003], [.046, .01], [.034, .009], [.026, .015], [.001, .018]], 26,
      { raio: (u, v) => (v > .3 && v < .8 ? 1 + .05 * cos(u * TAU * 13) : 1) }); f.em(0, .014, 0, Math.PI / -2, 0, 0, 1, () => pedra(f, '#c21a3a', .019, .012));
      for (let i = 0; i < 8; i++) { const a = i * TAU / 8; f.em(sin(a) * .04, .012, cos(a) * .04, () => f.tinta('#f6efe0', .15, .1).bola(.0062, .0062, .0062, 6, 4)); } }); });
  };

  M.barco = f => {
    // a barca de junco das festas: a proa e a popa em flor de lótus, o toldo, as jarras, o pão, a lamparina à proa
    const L = .285, quilha = x => { const t = x / L; return .035 + .1 * pow(abs(t), 3.2) + .16 * pow(abs(t), 9); }, boca = x => .085 * pow(max(0, 1 - pow(abs(x / L), 2.6)), .6) + .012,
      casco = (u, v, p, k) => { const t = mix(-1, 1, u), x = L * sin(t * 1.35) / sin(1.35), b = boca(x) * k, a = mix(-Math.PI / 2, Math.PI / 2, v),
      h = .058 * pow(max(0, 1 - pow(abs(t), 4)), .5) + .02; p.set(x, quilha(x) + h * (1 - cos(a)) * k + (1 - k) * .055, sin(a) * b); };
    f.tinta(branco, .7, 0).pintura(G('junco')).grade(26, 7, (u, v, p) => casco(u, v, p, 1), { vira: 1, repete: [2, 1] }); f.pintura(null);
      f.tinta('#a57a40', .8, 0).grade(20, 2, (u, v, p) => { const t = mix(-.93, .93, u), x = L * sin(t * 1.35) / sin(1.35);
      p.set(x, quilha(x) + .058 * pow(max(0, 1 - pow(abs(t), 4)), .5) + .008, (v - .5) * 2 * boca(x) * .94); },
      { vira: 1, cor: (u, v) => mist(C('#c99a58'), C('#8a5f2c'), abs((u * 13) % 1 - .5) < .12 ? .9 : .15) });
    for (const s of [-1, 1]) f.tinta('#b5382a', .6, 0).tubo([...Array(12)].map((_, i) => { const t = mix(-.97, .97, i / 11), x = L * sin(t * 1.35) / sin(1.35);
      return [x, quilha(x) + .058 * pow(max(0, 1 - pow(abs(t), 4)), .5) + .021, s * boca(x)]; }), .0062, 6, { n: 26, cor: (u, v) => (abs((v * 16) % 1 - .5) < .14 ? ouro : C('#b5382a')) });
    for (const s of [-1, 1]) f.em(s * (L + .004), quilha(L) + .022, 0, 0, 0, s * -.35, 1, () => { f.tinta('#5f8a5a', .5, 0).torno([[.014, -.02], [.017, .0], [.024, .018]], 10);
      for (let j = 0; j < 2; j++) for (let i = 0; i < 7; i++) f.em(0, .012, 0, 0, (i + j * .5) * TAU / 7, 0, 1,
      () => f.em(0, 0, .013 - j * .004, .42 - j * .25, 0, 0, 1, () => folha(f, C(j ? '#f2e2f0' : '#4a86c2'), .062, .015, .5))); });
    // o toldo curvo sobre quatro colunas, com a franja
    const ty = .235; for (const x of [-.075, .075]) for (const z of [-.05, .05]) f.em(x, .088, z,
      () => f.tinta('#2a7a8a', .45, 0).torno([[.007, 0], [.0052, .02], [.0052, .12], [.011, .135], [.012, .148]], 7, { cor: (u, v) => (v > .7 ? ouro : v < .3 ? C('#b5382a') : C('#2a8a9a')) }));
      f.tinta('#e8d8b0', .7, 0).grade(12, 6, (u, v, p) => { const x = mix(-.1, .1, u), a = mix(-1.05, 1.05, v); p.set(x, ty + .066 * cos(a) - .032, .077 * sin(a)); },
      { vira: 1, cor: (u, v) => (Math.floor(u * 11.99) % 3 === 0 ? C('#b5382a') : Math.floor(u * 11.99) % 3 === 1 ? C('#f0e2bc') : C('#2a6a9a')) });
      f.grade(1, 5, (u, v, p) => { const x = mix(-.1, .1, u), a = mix(-1.05, 1.05, v); p.set(x, ty + .063 * cos(a) - .032, .074 * sin(a)); }, { cor: () => C('#7a5a34') });
      for (const s of [-1, 1]) f.tinta(ouro, .25, 1).tubo([[-.103, ty + .001, s * .067], [.103, ty + .001, s * .067]], .0042, 5, { n: 2 });
      f.em(0, ty + .044, 0, () => f.tinta(ouro, .2, 1).torno([[.018, -.008], [.02, 0], [.001, .02]], 10));
    // a carga: a jarra, o pão, as flores, as frutas
    for (const [x, z, k, c] of [[-.03, .012, 1, '#c9713a'], [.022, -.018, .86, '#2a6a8a'], [.036, .03, .7, '#d8b060']]) f.em(x, .094, z, 0, 0, 0, k,
      () => f.tinta(c, .4, 0).torno([[.001, 0], [.012, 0], [.024, .025], [.022, .045], [.011, .06], [.011, .072], [.016, .078]], 10));
      for (const [x, z, c] of [[-.135, .012, '#c2281c'], [-.122, -.016, '#d8a03a'], [-.147, -.012, '#8aa03a'], [-.133, 0, '#b81e2c']]) f.em(x, c === '#b81e2c' ? .122 : .102, z,
      () => f.tinta(c, .3, 0).bola(.0135, .0135, .0135, 8, 5)); f.em(.135, .1, 0,
      () => { f.tinta(ouro, .22, 1).torno([[.012, -.006], [.014, .006], [.006, .014], [.006, .03], [.022, .04], [.02, .044]], 10); });
    for (const s of [-1, 1]) f.em(.19, .15, s * .052, 0, 0, .75, 1, () => { f.tinta('#a5703a', .6, 0).tubo([[0, .055, 0], [0, -.09, s * .016]], .0042, 5, { n: 2 });
      f.em(0, -.115, s * .02, () => f.tinta('#2a7a8a', .5, 0).bola(.016, .034, .005, 8, 5)); });
      f.em(0, .012, 0, () => { for (const x of [-.11, .11]) f.em(x, 0, 0, () => f.tinta('#6a3c20', .6, 0).pintura(G('madeira')).caixa(.026, .05, .13, .005)); }); f.pintura(null);
    return { chamas: [[.135, .14, 0, .04, .11, .006]] };
  };

  M.arca = f => {
    const w = .43, h = .2, d = .27, mad = '#9a5630'; for (const x of [-1, 1]) for (const z of [-1, 1]) f.em(x * (w / 2 - .035), .024, z * (d / 2 - .035),
      () => f.tinta(bronze, .3, 1).torno([[.02, -.024], [.027, -.012], [.024, .004], [.03, .014]], 10));
    f.em(0, .034 + h / 2, 0, () => { f.tinta(branco, .55, 0).pintura(G('arca'));
      for (const s of [1, -1]) f.em(0, 0, s * d / 2, 0, s < 0 ? Math.PI : 0, 0, 1, () => f.junta(new THREE.PlaneGeometry(w, h))); f.pintura(G('arca', [.24, 0, .76, 1]));
      for (const s of [1, -1]) f.em(s * w / 2, 0, 0, 0, s * Math.PI / 2, 0, 1, () => f.junta(new THREE.PlaneGeometry(d, h))); f.pintura(null); });
    // as cantoneiras, as cintas com cravos, a tampa abaulada um dedo aberta, com ouro a brilhar dentro
    const cinta = (x, y, z, a, b, c) => f.em(x, y, z, () => f.tinta(bronze, .26, 1).caixa(a, b, c, .003));
      for (const x of [-1, 1]) for (const z of [-1, 1]) cinta(x * w / 2, .034 + h / 2, z * d / 2, .022, h + .008, .022);
      for (const y of [.04, .03 + h]) { for (const z of [-1, 1]) cinta(0, y, z * d / 2, w, .016, .012); for (const x of [-1, 1]) cinta(x * w / 2, y, 0, .012, .016, d);
      } f.em(0, .034 + h - .014, 0, () => f.tinta('#ffcf6a', .2, 1).grade(14, 8, (u, v, p) => { p.set((u - .5) * (w - .03), .012 + .012 * sin(u * 31) * sin(v * 23), (v - .5) * (d - .03)); },
      { vira: 1 }));
    f.em(0, .036 + h, -d / 2, -.2, 0, 0, 1, () => f.em(0, 0, d / 2, () => {
      const cor = (u, v) => { const q = abs(u - .5) * w; return abs(q - .115) < .013 || q > w / 2 - .02 ? [bronze, .26, 1] : [branco, .55, 0]; }, H = .095;
        f.tinta(branco, .55, 0).pintura(G('madeira')); f.grade(26, 8, (u, v, p) => { const a = mix(-Math.PI / 2, Math.PI / 2, v), x = (u - .5) * w, q = abs(x),
        rel = abs(q - .115) < .016 || q > w / 2 - .02 ? .005 : 0; p.set(x, .004 + cos(a) * (H + rel), sin(a) * (d / 2 + rel)); },
        { vira: 1, cor: (u, v) => { const c = cor(u, v); return c[2] ? c : [C(mad), .5, 0]; } }); f.pintura(null);
        for (const s of [-1, 1]) f.tinta(mad, .55, 0).grade(12, 2, (u, v, p) => { const a = mix(-Math.PI / 2, Math.PI / 2, u);
        p.set(s * (w / 2 - .001), .004 + cos(a) * H * (1 - v), sin(a) * d / 2 * (1 - v)); }, { vira: s > 0 }); f.tinta(bronze, .26, 1);
        f.em(0, .008, 0, () => { for (const z of [-1, 1]) f.em(0, 0, z * d / 2, () => f.caixa(w + .01, .018, .012, .003));
        for (const x of [-1, 1]) f.em(x * w / 2, 0, 0, () => f.caixa(.012, .018, d, .003)); }); for (const x of [-.115, .115]) for (let i = 0; i < 5; i++) { const a = mix(-1.2, 1.2, i / 4);
        f.em(x, .004 + cos(a) * (H + .007), sin(a) * (d / 2 + .007), () => f.tinta(ouro, .2, 1).bola(.0062, .0062, .0062, 6, 4)); }
      f.em(0, -.012, d / 2 + .012, () => { f.tinta(ouro, .2, 1).caixa(.052, .06, .012, .004); f.em(0, -.006, .008, () => f.tinta('#1a0c06', .8, 0).bola(.007, .011, .003, 8, 5));
        for (const x of [-.018, .018]) f.em(x, .02, .007, () => f.tinta('#b8182a', .1, .2).bola(.0055, .0055, .004, 6, 4)); });
    })); for (const s of [-1, 1]) f.tinta(bronze, .26, 1).tubo([[s * (w / 2 + .012), .16, -.05], [s * (w / 2 + .034), .13, -.035], [s * (w / 2 + .038), .118, 0], [s * (w / 2 + .034), .13, .035],
      [s * (w / 2 + .012), .16, .05]], .0062, 6, { n: 14 });
  };

  M.coroa = f => {
    // a almofada de púrpura, com as quatro borlas; a Coroa, de oito pontas, louro e pedras
    f.tinta(branco, .55, 0).pintura(G('manto', [0, .24, 1, .76])).grade(24, 8, (u, v, p) => { const a = u * TAU, b = (v - .5) * Math.PI, ca = cos(a), sa = sin(a), e = .5, q = pow(cos(b), .42),
      X = Math.sign(sa) * pow(abs(sa), e), Z = Math.sign(ca) * pow(abs(ca), e), canto = abs(X * Z);
      p.set(X * .25 * q * (1 + .06 * canto), .075 + sin(b) * .072 * (1 - .28 * canto * q) - (v > .5 ? .024 * exp(-(X * X + Z * Z) * q * q * 2.6) : 0) + .003 * sin(a * 12) * (1 - abs(v - .5)),
      Z * .225 * q * (1 + .06 * canto)); }, { fecha: 1, repete: [2, 1] }); f.pintura(null);
    f.tinta(ouro, .35, .9).tubo([...Array(32)].map((_, i) => { const a = i * TAU / 32, ca = cos(a), sa = sin(a), X = Math.sign(sa) * pow(abs(sa), .5), Z = Math.sign(ca) * pow(abs(ca), .5),
      k = 1 + .06 * abs(X * Z); return [X * .253 * k, .075, Z * .228 * k]; }), .0065, 6, { anel: 1, n: 40, cor: (u, v) => (Math.round(v * 40) % 2 ? ouro : ouroV) });
      for (const x of [-1, 1]) for (const z of [-1, 1]) f.em(x * .266, .066, z * .24, 0, Math.atan2(x, z), 0, 1,
      () => { f.em(0, 0, 0, .9, 0, 0, 1, () => { f.tinta(ouro, .3, .9).bola(.0135, .0135, .0135, 8, 5);
      f.em(0, .0, .034, Math.PI / 2, 0, 0, 1, () => f.tinta(ouro, .5, .6).torno([[.001, -.024], [.016, -.02], [.0125, .008], [.008, .02], [.001, .022]], 9,
      { raio: (u, v) => 1 + .1 * cos(u * TAU * 9) })); }); });
    f.em(0, .118, 0, .07, 0, 0, 1, () => {
      const R = .142; f.tinta('#ffd277', .18, 1).pintura(G('lavra')).torno([[R, .012], [R + .002, .06]], 48, { repete: [2, 1] }); f.pintura(null);
        for (const y of [.008, .063]) f.tinta(ouro, .16, 1).torno([[R - .004, y - .006], [R + .006, y - .005], [R + .008, y], [R + .006, y + .005], [R - .004, y + .006]], 40);
        f.tinta(ouroV, .3, 1).torno([[R - .005, .07], [R - .005, .004]], 32, {});
      const n = 8; f.tinta(ouro, .16, 1); for (const vi of [0, 1]) f.grade(n * 6, vi ? 1 : 2,
        (u, v, p) => { const a = u * TAU, t = abs(((u * n + .5) % 1) - .5) * 2, h = mix(.022, .118, pow(1 - t, 1.5)), r = R + (vi ? -.004 : 0) + .012 * v * (h / .118);
        p.set(sin(a) * r, .064 + h * v, cos(a) * r); }, { fecha: 1, vira: !!vi, cor: (u, v) => [mist(ouroV, C('#ffe6a0'), v), .16, 1] });
      for (let i = 0; i < n; i++) { const a = i * TAU / n; f.em(sin(a) * (R + .012), .19, cos(a) * (R + .012), () => f.tinta('#fbf2e2', .12, .1).bola(.0125, .0125, .0125, 9, 6));
        f.em(sin(a) * (R + .007), .092, cos(a) * (R + .007), 0, a, 0, 1, () => pedra(f, i % 2 ? '#1f5aa8' : '#c2182e', i ? .0125 : .016, .009)); const b = a + TAU / n / 2;
        f.em(sin(b) * (R + .004), .086, cos(b) * (R + .004), 0, b, 0, 1,
        () => { for (const s of [-1, 1]) f.em(0, 0, .002, 0, 0, s * .75, 1, () => f.tinta(ouro, .2, 1).bola(.0052, .017, .0035, 6, 4)); }); }
    });
  };

  M.fogo = f => {
    // a trípode: três pernas de leão, os aros, a bacia lavrada, as brasas; e o Fogo Sagrado
    for (let i = 0; i < 3; i++) f.em(0, 0, 0, 0, i * TAU / 3, 0, 1,
      () => { f.tinta(bronze, .28, 1).tubo([[0, .245, .118], [0, .19, .13], [0, .12, .104], [0, .06, .112], [0, .022, .132], [0, .012, .158]],
      w => [.0125 + .006 * sino(w, .12, .12) + .005 * sino(w, .97, .1), .011 + .005 * sino(w, .97, .1)], 9, { n: 22, cor: (u, v) => (abs(v - .42) < .035 || abs(v - .2) < .03 ? ouro : bronze) });
      for (const s of [-1, 0, 1]) f.em(s * .0095, .008, .168, () => f.tinta(ouro, .3, 1).bola(.0062, .008, .012, 6, 4));
      f.em(0, .238, .136, .1, 0, 0, 1, () => { f.tinta(ouro, .22, 1).bola(.0225, .025, .014, 12, 7);
      for (const s of [-1, 1]) f.em(s * .008, .005, .0125, () => f.tinta('#1a0c06', .5, 0).bola(.003, .003, .002, 5, 3));
      f.tinta(ouro, .22, 1).tubo([...Array(8)].map((_, k) => { const a = k * TAU / 8; return [sin(a) * .014, -.028 + cos(a) * .014, .008]; }), .0032, 5, { anel: 1, n: 12 }); }); });
    f.tinta(bronzeE, .35, 1).tubo([...Array(18)].map((_, i) => { const a = i * TAU / 18; return [sin(a) * .103, .118, cos(a) * .103]; }), .0062, 6, { anel: 1, n: 30 });
      for (let i = 0; i < 3; i++) { const a = i * TAU / 3 + TAU / 6;
      f.tinta(bronzeE, .35, 1).tubo([[sin(a) * .1, .118, cos(a) * .1], [sin(a) * .04, .15, cos(a) * .04], [0, .172, 0]], .0048, 5, { n: 6 }); }
    f.tinta(bronze, .24, 1).torno([[.001, .17], [.05, .176], [.1, .2], [.126, .232]], 30, { raio: (u, v) => 1 + .02 * sin(v * 3.14) * abs(cos(u * TAU * 10)) });
      f.tinta('#f0b866', .24, 1).pintura(G('lavra')).torno([[.126, .232], [.131, .236], [.134, .268], [.138, .272]], 36, { repete: [2, 1] }); f.pintura(null);
      f.tinta(ouro, .2, 1).torno([[.138, .272], [.149, .278], [.147, .285], [.134, .282], [.118, .262]], 36);
    f.em(0, .262, 0, () => { f.tinta('#2a0e06', .95, 0).grade(16, 4, (u, v, p) => { const a = u * TAU, r = .122 * (1 - v); p.set(sin(a) * r, .018 * v + .006 * sin(a * 5 + v * 7), cos(a) * r); },
      { fecha: 1, cor: (u, v) => C(['#ff5a14', '#3a120a', '#c2300a'][Math.floor(u * 15.99 + v * 7) % 3]).multiplyScalar(1.6) });
      for (let i = 0; i < 6; i++) { const a = i * 1.05; f.em(sin(a) * .05, .022, cos(a) * .05, .5, a, 1.2, 1,
      () => f.tinta('#2a1208', .95, 0).tubo([[0, -.05, 0], [0, .05, 0]], .012, 6, { n: 3, cor: (u, v) => mist(C('#1c0c06'), C('#ff6a1a'), lisa(.55, 1, v) * .9) })); } });
    return { chamas: [[0, .27, 0, .19, .34, 0], [-.045, .272, .02, .1, .2, .03], [.05, .27, .01, .1, .22, .03]] };
  };

  M.trono = f => {
    const cx = (x, y, z, a, b, c, ch) => f.em(x, y, z, () => f.caixa(a, b, c, ch == null ? .004 : ch)), W = .27, D = .23; f.tinta('#e9dcc6', .5, 0); cx(0, .012, .02, .46, .024, .38);
      f.tinta('#d8c8ae', .5, 0); cx(0, .034, .005, .39, .02, .32);
    // as quatro pernas torneadas, o assento, a travessa lavrada
    for (const x of [-1, 1]) for (const z of [-1, 1]) f.em(x * (W / 2 - .008), .044, z * (D / 2 - .012),
      () => f.tinta(ouro, .2, 1).torno([[.017, 0], [.019, .008], [.012, .018], [.0165, .034], [.0165, .052], [.01, .06], [.019, .07], [.019, .1]], 9));
      f.em(0, .152, 0, () => f.tinta('#f2c46a', .22, 1).caixa(W + .02, .022, D + .016, .004)); f.tinta('#ffd277', .22, 1).pintura(G('lavra'));
      f.em(0, .127, D / 2 + .002, () => f.junta(new THREE.PlaneGeometry(W - .03, .034))); f.pintura(null); f.em(0, .127, D / 2 - .008, () => f.tinta(ouroV, .3, 1).caixa(W - .03, .036, .016, .002));
    f.em(0, .163, .008, () => f.tinta('#8a1230', .55, 0).pintura(G('manto', [0, .28, .8, .72])).grade(20, 6,
      (u, v, p) => { const a = u * TAU, b = (v - .5) * Math.PI, q = pow(cos(b), .35), ca = cos(a), sa = sin(a);
      p.set(Math.sign(sa) * pow(abs(sa), .45) * .116 * q, .017 + sin(b) * .019, Math.sign(ca) * pow(abs(ca), .45) * .1 * q); }, { fecha: 1, cor: () => C('#ffd8e0') })); f.pintura(null);
    // o espaldar alto, com o painel do sol, as duas colunas e o frontão em leque
    f.em(0, .163, -D / 2 + .012, -.06, 0, 0, 1, () => { for (const x of [-1, 1]) f.em(x * (W / 2 - .004), 0, 0,
      () => { f.tinta(ouro, .2, 1).torno([[.015, 0], [.017, .01], [.0115, .02], [.0125, .13], [.0115, .245], [.018, .256], [.018, .266], [.008, .272], [.0155, .29], [.001, .31]], 10,
      { raio: (u, v) => (v > .2 && v < .5 ? 1 + .08 * cos(u * TAU * 6) : 1) }); }); f.em(0, .125, 0, () => f.tinta(ouroV, .3, 1).caixa(W - .012, .25, .014, .003));
      f.tinta(branco, .55, 0).pintura(G('trono')); f.em(0, .127, .0082, () => f.junta(new THREE.PlaneGeometry(W - .03, .238))); f.pintura(null);
      f.em(0, .256, 0, () => { f.tinta(ouro, .2, 1).caixa(W + .02, .016, .024, .003);
        const q = [...Array(17)].map((_, i) => { const a = mix(0, Math.PI, i / 16); return [cos(a) * .118, sin(a) * .064 + .006]; }); f.placa(q, .014, .003);
        for (let i = -3; i < 4; i++) f.em(0, .008, .006, 0, 0, -i * .36, 1,
        () => { f.em(0, .05 - abs(i) * .001, 0, () => f.tinta(i % 2 ? '#1f7a8a' : '#b8182a', .16, .3).bola(.008, .025, .006, 7, 5));
        f.em(0, .086 - abs(i) * .0015, -.004, () => f.tinta(ouro, .18, 1).bola(.0085, .011, .008, 7, 5)); }); f.em(0, .02, .011, () => pedra(f, '#f2c23a', .017, .01)); }); });
    // os braços: um leão de ouro em cada ponta
    for (const x of [-1, 1]) { f.em(x * (W / 2 + .004), 0, 0,
      () => { f.tinta(ouro, .2, 1).tubo([[0, .27, -D / 2 + .02], [0, .262, -.02], [0, .25, .06], [0, .252, .098]], w => [.0125, .014], 8, { n: 8 });
      f.torno([[.012, .163], [.009, .175], [.0085, .235], [.013, .246]], 8); f.em(0, .163, .095, () => f.torno([[.012, 0], [.0085, .014], [.0085, .062], [.013, .078]], 8));
      f.em(0, .262, .108, () => { f.tinta(ouroV, .35, 1).bola(.0265, .0275, .016, 12, 7, { cor: (u, v) => mist(ouro, bronzeE, .5 + .5 * sin(u * TAU * 11)) });
      f.em(0, 0, .012, () => f.tinta(ouro, .18, 1).bola(.0165, .0175, .016, 10, 7)); f.em(0, -.007, .026, () => f.tinta(ouro, .18, 1).bola(.0088, .0072, .008, 8, 5));
      for (const s of [-1, 1]) { f.em(s * .0068, .0045, .0255, () => f.tinta('#1a0c06', .2, 0).bola(.0026, .0026, .002, 5, 3));
      f.em(s * .0165, .018, .01, () => f.tinta(ouro, .2, 1).bola(.006, .0065, .004, 6, 4)); } }); }); }
    f.em(0, .062, .165, () => { f.tinta(ouro, .24, 1).caixa(.18, .016, .08, .004); for (const x of [-1, 1]) f.em(x * .075, -.014, 0, () => f.caixa(.016, .016, .064, .003));
      f.em(0, .012, 0, () => f.tinta('#8a1230', .6, 0).caixa(.162, .012, .064, .005)); });
  };
})(window.T = window.T || {});
