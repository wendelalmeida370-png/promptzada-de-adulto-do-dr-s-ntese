'use strict';
// ============================================================
//  A arca em 3D, de cada povo, e o virar de cada raridade.
//   const a = T.Efeitos.arca({ povo, tipo: 'madeira'|'bronze'|'ouro', raridades: ['comum', …], para, tabuletas })
//     a.treme(k) (k de 1 a 3: cada toque escapa mais luz) · a.abre() → Promise · a.saem() → Promise (as três sobem, de costas)
//     a.vira(i) → Promise (a face; o estouro da raridade) · a.lugar(i) → Vector3 · a.sai() → Promise · a.obj
//   toca('arca', { povo, tipo, raridades, tabuletas }) faz tudo sozinha · toca('revela', { para, raridade, povo })
//  (sem tabuletas: a arca faz sair três costas do povo; com elas: põe as que vieram, e quem as fez as solta)
// ============================================================
(function (T) {
  const E = T.Efeitos, V3 = THREE.Vector3, TAU = Math.PI * 2, { r, rr, pm, c3, def, bola, leque, daBorda, GRAO: K, halo } = E, mix = T.entre;
  const { suave, entra, sai, vaiVolta, mola } = E.curvas, cam = E.eixos, U = E.EY, CLARO = c3('#fff1cf'), tm = new V3(), W = 1.3, H = .62, P = .86;
  const RAR = E.RARIDADE = { comum: ['#d9b98c', 0], incomum: ['#e8935a', 1], rara: ['#cfe4ff', 2], lendaria: ['#ffcf5e', 3], unica: ['#ff9a4a', 4] },
    NR = ['comum', 'incomum', 'rara', 'lendaria', 'unica'];
  const raro = x => RAR[typeof x === 'number' ? NR[x] : x] || RAR.comum;

  // ---------------------------------------------------------------- a arca de cada povo: o corpo e a tampa
  const C = c => new THREE.Color(c), JEITO = {
    romano: { reg: 'manto', cor: '#ffffff', orla: '#5e2a1a', tampa: 'redonda' }, grego: { reg: 'anfora', cor: '#ffffff', orla: '#2a1610', tampa: 'frontao' },
      egipcio: { cor: '#1f63b8', orla: '#d9a441', tampa: 'gola' },
    nordico: { reg: 'arca', cor: '#c0a68c', orla: '#4a2c1a', tampa: 'redonda' }, asteca: { cor: '#a89482', orla: '#8a7464', tampa: 'degraus' },
      classico: { cor: '#2447a6', orla: '#c08a58', tampa: 'ameias' }, formigas: { reg: 'palha', cor: '#e0b080', orla: '#6a4018', tampa: 'redonda' },
  };
  const METAL = { madeira: ['#b87a48', .34], bronze: ['#e0a066', .22], ouro: ['#ffc95a', .16] };
  // a pintura das que não vêm da folha: (u, v) → [cor, aspereza, metal, relevo]
  const lados = {
    egipcio(u, v, m) { const n = Math.floor(u * 21.999), k = n % 4, b = v < .16 || v > .84; if (b) return [Math.floor(u * 44) % 2 ? C('#d9402a') : C('#2fa79a'), .3, 0, 0];
      const f = Math.abs((u * 22) % 1 - .5); return k % 2 === 0 ? [C(m), .24, 1, .012] : [k === 1 ? C('#1f4fae') : C('#2fa79a'), .25, 0, f < .2 ? .004 : 0]; },
    asteca(u, v, m) { const x = (u * 5) % 1, y = v * 6, d = Math.floor(x * 6), e = d < 3 ? d : 5 - d, alto = y > 1.2 && y < 1.2 + e * 1.1 + .9;
      if (v < .12 || v > .88) return [Math.floor(u * 30) % 2 ? C('#2fb89a') : C('#c22d1f'), .45, 0, .01];
      return alto ? [C(d === 2 || d === 3 ? m : '#2fb89a'), d === 2 || d === 3 ? .25 : .4, d === 2 || d === 3 ? 1 : 0, .02] : [C('#8a3a2a'), .7, 0, 0]; },
    // tijolo vidrado: cada tijolo o seu azul, a junta de pé mais escura (as rosetas são postas por cima, em relevo)
    classico(u, v) { const l = Math.floor(v * 7.999), x = u * 9 + (l % 2) * .5, a = x % 1; return [a < .12 ? C('#10204c') : C('#2648a4').multiplyScalar(.74 + .38 * ((l * 7 + Math.floor(x) * 5) % 5) / 5), a < .12 ? .8 : .22, 0, 0]; },
  };
  const perfil = { redonda: () => { const L = []; for (let i = 0; i <= 14; i++) { const a = i / 14 * Math.PI; L.push([Math.cos(a) * .5, .05 + Math.sin(a) * .34]);
    } return [[.5, 0], ...L, [-.5, 0]]; }, frontao: () => [[.5, 0], [.54, .05], [.54, .1], [0, .4], [-.54, .1], [-.54, .05], [-.5, 0]],
    gola: () => { const L = [[.5, 0], [.5, .1], [.51, .14], [.56, .2], [.56, .235]]; for (let i = 1; i <= 8; i++) { const k = i / 8; L.push([.5 - k, .25 + .13 * Math.sin((1 - k) * 2.2) + .02]);
    } return [...L, [-.54, .2], [-.5, .1], [-.5, 0]]; }, degraus: () => [[.52, 0], [.52, .12], [.4, .12], [.4, .22], [.27, .22], [.27, .32], [-.27, .32], [-.27, .22], [-.4, .22], [-.4, .12],
    [-.52, .12], [-.52, 0]], ameias: () => [[.5, 0], [.54, .04], [.54, .16], [.42, .2], [-.42, .2], [-.54, .16], [-.54, .04], [-.5, 0]] };
  const geos = new Map(), G = k => T.Oferendas.pedaco(k);
  function malhas(povo, tipo) {
    const ch = povo + '|' + tipo; let g = geos.get(ch); if (g) return g; const J = JEITO[povo] || JEITO.romano, [mc, mr] = METAL[tipo] || METAL.madeira, orla = C(J.orla), F = new E.Forma(),
      pinta = lados[povo];
    const caixa = (f, x, y, z, a, b, c, ch2) => f.em(x, y, z, () => f.caixa(a, b, c, ch2 == null ? .008 : ch2)), metal = f => f.tinta(mc, mr, 1), tabua = f => f.tinta(orla, .55, 0);
    // o corpo: as quatro faces, a moldura, as cantoneiras, os pés, o fundo escuro
    const folheada = tipo !== 'madeira', cedro = C(tipo === 'ouro' ? '#eab04e' : folheada ? '#b06a38' : '#92603c'), junta = C(tipo === 'ouro' ? '#8a5a1c' : folheada ? '#3a1a0a' : '#1c0d06'), meio = tipo === 'ouro' ? .62 : .70;   // (a de madeira é tábua; a de bronze e a de ouro, folheadas; de frente a chapa guarda um pouco da cor dela, ou só refletia o escuro)
    // uma tábua: o veio corrido, uma tira da folha só dela, a beira escura da junta
    const tabuas = (f, w, h, n) => { for (let i = 0; i < n; i++) { const y = (i + .5) / n - .5, a = (i * .37 + .06) % .7; f.tinta(junta, .9, 0); f.em(0, y * h, -.004, () => f.grade(1, 1, (u, v, p) => p.set((u - .5) * w, (v - .5) * h / n, 0)));
        f.tinta(cedro.clone().multiplyScalar(.86 + .28 * ((i * 5 + n) % 4) / 3), folheada ? .34 : .52, folheada ? meio : 0).pintura(G('madeira', [0, a, 1, a + .28])); f.em(0, y * h, 0, () => f.grade(1, 1, (u, v, p) => p.set((u - .5) * w, (v - .5) * (h / n - .012), 0))); f.pintura(null); } };
    const calma = c => (folheada ? c : c.clone().lerp(C('#6a4a34'), .30));
    const face = (f, w, h) => { tabuas(f, w, h, 4); const nor = povo === 'nordico', fh = h * (nor ? .72 : povo === 'grego' ? .50 : .40);
      metal(f); for (const s of [-1, 1]) caixa(f, 0, s * (fh / 2 + .012), .012, w - .1, .024, .024, .006);
      if (J.reg) { f.tinta(C(J.cor).multiplyScalar(folheada ? 1 : .92), .5, 0).pintura(G(J.reg, nor ? [.03, .09, .97, .91] : povo === 'romano' ? [0, .02, w > 1 ? 1 : .66, .24] : w > 1 ? null : [0, 0, .66, 1])); f.em(0, 0, .010, () => f.grade(1, 1, (u, v, p) => p.set((u - .5) * (w - .08), (v - .5) * fh, 0))); f.pintura(null);
      } else {                     // mosaico: cada pedra a sua cor, de beira viva
        const nu = povo === 'asteca' ? 30 : povo === 'egipcio' ? 44 : 54, nv = povo === 'asteca' ? 24 : povo === 'egipcio' ? 12 : 8; f.em(0, 0, .010, () => { for (let i = 0; i < nu; i++) for (let k = 0; k < nv; k++) { const x = pinta((i + .5) / nu, (k + .5) / nv, mc), t = .88 + .24 * (((i * 7 + k * 11) % 5) / 4);
          f.tinta((x[2] ? x[0].clone() : calma(x[0])).clone().multiplyScalar(t), x[1], x[2]).grade(1, 1, (u, v, p) => p.set(((i + u) / nu - .5) * (w - .08), ((k + v) / nv - .5) * fh, x[3] * .4)); } });
        // as rosetas das Primeiras Cidades: oito pétalas de marfim e o botão de metal
        if (povo === 'classico') for (const x of w > 1 ? [-.368, .368] : [-.24, 0, .24]) f.em(x * w, 0, .014, () => { const ra = fh * .40; for (let i = 0; i < 8; i++) f.em(0, 0, 0, 0, 0, i * TAU / 8, 1, () => f.tinta('#efe2c2', .34, 0).em(0, ra * .60, 0, g => g.bola(ra * .17, ra * .38, .012, 8, 6)));
          f.tinta(mc, .24, 1).bola(ra * .24, ra * .24, .018, 10, 6); });
      } };
    F.em(0, .07 + H / 2, 0, () => { for (const s of [0, Math.PI]) F.em(0, 0, s ? -P / 2 : P / 2, 0, s, 0, 1, () => face(F, W, H));
      for (const s of [-1, 1]) F.em(s * W / 2, 0, 0, 0, s * Math.PI / 2, 0, 1, () => face(F, P, H)); });
    for (const y of [.09, .05 + H]) { tabua(F); for (const s of [-1, 1]) { caixa(F, 0, y, s * P / 2, W + .06, .055, .05); caixa(F, s * W / 2, y, 0, .05, .055, P + .06); } } metal(F);
      for (const x of [-1, 1]) for (const z of [-1, 1]) { caixa(F, x * W / 2, .07 + H / 2, z * P / 2, .085, H + .02, .085, .014);
      F.em(x * (W / 2 - .02), .03, z * (P / 2 - .02), () => F.torno([[.001, -.03], [.075, -.03], [.09, 0], [.07, .04], [.05, .055]], 12));
      for (const y of [.14, .07 + H - .07]) F.em(x * (W / 2 + .002), y, z * (P / 2 + .045), () => F.tinta(CLARO, .12, 1).bola(.021, .021, .012, 8, 4)); metal(F); }
    for (const x of [-.27, .27]) caixa(F, x * W, .07 + H / 2, P / 2 + .012, .06, H, .022, .006); F.tinta('#1a0d06', .95, 0);
      F.em(0, .1, 0, () => { for (const [x, z, a, w] of [[0, -P / 2 + .035, 0, W], [0, P / 2 - .035, Math.PI, W], [-W / 2 + .035, 0, Math.PI / 2, P], [W / 2 - .035, 0, -Math.PI / 2, P]]) F.em(x,
      H / 2 - .04, z, 0, a, 0, 1, () => F.grade(1, 1, (u, v, p) => p.set((u - .5) * w, (v - .5) * H, 0))); });
    // as argolas dos lados
    metal(F); for (const s of [-1, 1]) { F.em(s * (W / 2 + .045), .46, 0,
      () => { F.tubo([...Array(12)].map((_, i) => { const a = i * TAU / 12; return [s * .03 * (1 - Math.cos(a)) * .5, -.09 + Math.cos(a) * .09, Math.sin(a) * .11]; }), .0165, 7, { anel: 1, n: 20 });
      F.bola(.035, .035, .035, 8, 6); }); }
    // a placa do fecho com o sinal do povo em relevo
    F.em(0, .4, P / 2 + .03, () => { metal(F); F.em(0, 0, 0, Math.PI / 2, 0, 0, 1, () => F.torno([[.17, -.02], [.18, 0], [.165, .02], [.14, .014], [.001, .014]], 28));
      for (let i = 0; i < 12; i++) { const a = i * TAU / 12; F.em(Math.sin(a) * .152, Math.cos(a) * .152, .02, () => F.tinta(CLARO, .14, 1).bola(.011, .011, .008, 6, 4));
      } F.tinta('#ffe2a0', .16, 1); for (const l of E.sinal(E.SINAL_DO_POVO[povo] || 'coroa')) { const L = []; let u = null;
      for (const [a, b] of l) { const q = new V3(a * .1, b * .1, .022); if (!u || u.distanceTo(q) > .014) { L.push(q); u = q; } } if (L.length > 1) F.tubo(L, .0085, 5, { reto: 1 }); } });
    // a tampa, com a dobradiça na origem (atrás, em cima)
    const A = new E.Forma(), pf = perfil[J.tampa](), LP = P + .05, LW = W + .06; A.em(0, 0, P / 2, () => {
      const sup = J.reg ? 'madeira' : null; A.tinta(J.reg ? J.orla : J.cor, .5, 0);
        if (sup && folheada) A.tinta(cedro, .3, .9);
        else if (sup) A.tinta(cedro, .46, 0);
        const L = [];
        for (let i = 0; i < pf.length - 1; i++) { L.push([pf[i], pf[i + 1]]); }
      let ns = 0; for (const [a, b] of L) { const d = Math.abs(a[1] - b[1]) > Math.abs(a[0] - b[0]);
        if (sup) { const larga = Math.hypot(a[0] - b[0], a[1] - b[1]) > .3, k = larga ? 4 : 1;   // (uma água de telhado é larga: quatro tábuas)
          for (let i = 0; i < k; i++, ns++) { const fr = J.tampa === 'redonda' && (ns === 3 || ns === 4), q = (ns * .31) % .72, tr = folheada ? cedro.clone().multiplyScalar(fr ? 1.12 : .92 + .05 * (ns % 3)) : cedro.clone().multiplyScalar(fr ? 1.25 : .86 + .1 * (ns % 3)), em = v => (i + v) / k;
            const ex = fr ? [0, 1, 2] : [0]; for (const z of ex) { A.tinta(tr, folheada ? .3 : .48, folheada ? .9 : 0).pintura(fr ? G('lavra', [0, ns === 3 ? .5 : 0, 1, ns === 3 ? 1 : .5]) : G('madeira', [0, q, 1, q + .24]));
              A.grade(1, 1, (u, v, p) => { const w = fr ? (z + u) / 3 : u, e = em(v); p.set((w - .5) * LW, mix(a[1], b[1], e), mix(a[0], b[0], e) * LP); }); }
            A.pintura(null); if (!fr && ns % 2 === 0) A.tinta(junta, .9, 0).tubo([[-LW / 2, mix(a[1], b[1], em(0)) + .001, mix(a[0], b[0], em(0)) * LP], [LW / 2, mix(a[1], b[1], em(0)) + .001, mix(a[0], b[0], em(0)) * LP]], .0045, 4, { n: 1 }); }
          continue; }
        const cor = (n, m) => povo === 'egipcio' ? (n % 2 === 0 ? [C(mc), mr, 1] : [calma(C(n % 6 === 3 ? '#1b6f68' : '#1b3f8e')), .28, 0]) : povo === 'asteca'
        ? (d ? (() => { const x = Math.abs(n % 8 - 3.5), y = a[1] < b[1] ? m : 3 - m, t = .86 + .22 * (((n * 7 + m * 5) % 4) / 3); return n % 8 === 7 ? [C('#e8b04a'), .28, 1] : x < 3.4 - y ? (y === 0 && x < 1 ? [C('#e8b04a'), .28, 1] : [C('#a82c1c').multiplyScalar(t), .4, 0]) : [C('#23917c').multiplyScalar(t), .34, 0]; })() : [cedro.clone().multiplyScalar(.9 + .1 * (n % 2)), .6, 0]) : d ? [n % 4 === 1 ? C('#e8dcc0') : calma(C('#2a52b8')), .24, 0] : [cedro.clone().multiplyScalar(.9 + .1 * (n % 2)), .5, 0];
        // (cada pedra é a sua peça: uma cor só por vértice borrava a outra)
        const mo = povo === 'asteca' && d, nm = mo ? 4 : 1, nn = mo ? 63 : povo === 'egipcio' ? 45 : 24; for (let n = 0; n < nn; n++) for (let m = 0; m < nm; m++) { const [cc, ru, me] = cor(n, m); A.tinta(cc, ru, me).grade(1, 1, (u, v, p) => { const q = (m + v) / nm; p.set(((n + u) / nn - .5) * LW, mix(a[1], b[1], q), mix(a[0], b[0], q) * LP); }); }
        }
      for (const s of [-1, 1]) { A.grade(pf.length - 1, 1, (u, v, p) => { const q = pf[Math.round(u * (pf.length - 1))]; p.set(s * LW / 2, mix(q[1], .02, v), mix(q[0], 0, v) * LP); },
        { vira: s < 0 }); } A.pintura(null); A.tinta('#24120a', .95, 0).em(0, .004, 0, Math.PI / 2, 0, 0, 1, () => A.grade(1, 1, (u, v, p) => p.set((u - .5) * W, (v - .5) * P, 0)));
      // as cintas que acompanham a tampa, os cravos, a orla e os remates de cada povo
      metal(A); for (const x of [-.27 * W, .27 * W, -LW / 2 + .03, LW / 2 - .03]) { A.tubo(pf.map(([z, y]) => [x, y + .006, z * LP * 1.004]), w => [.013, .036], 6,
        { reto: 1, cima: [0, 1, 0] }); } for (const s of [-1, 1]) A.em(0, .024, s * LP / 2, () => A.caixa(LW + .02, .05, .04, .01));
        for (const s of [-1, 1]) A.em(s * LW / 2, .024, 0, () => A.caixa(.04, .05, LP + .02, .01));
        A.em(0, -.02, LP / 2 + .022, () => { A.caixa(.13, .13, .03, .01); A.em(0, .0, .02, () => A.tinta('#c21a2a', .1, .2).bola(.03, .036, .016, 10, 6)); }); metal(A);
      if (J.tampa === 'frontao') { for (const s of [-1, 1]) A.em(s * LW / 2, .42, 0,
        () => { for (let i = -2; i < 3; i++) A.em(0, 0, 0, i * .42, 0, 0, 1, () => A.em(0, .06, 0, () => A.bola(.012, .06, .02, 6, 5))); });
        A.tubo([[-LW / 2, .405, 0], [LW / 2, .405, 0]], .024, 8, { n: 2 }); }
      if (J.tampa === 'ameias') for (let i = 0; i < 9; i++) for (const s of [-1, 1]) A.em((i - 4) * .155, .205, s * LP * .5, () => { A.tinta(i % 2 ? '#2a52b8' : '#f4ead0', .3, 0);
        A.caixa(.085, .05, .05, .006); A.em(0, .04, 0, () => A.caixa(.045, .04, .05, .006)); });
      if (povo === 'nordico') for (const s of [-1, 1]) A.em(s * (LW / 2 - .02), .38, 0, 0, s > 0 ? 0 : Math.PI, 0, 1, () => { metal(A);
        A.tubo([[-.05, -.02, 0], [.04, .05, 0], [.1, .13, 0], [.17, .14, 0], [.23, .09, 0]], w => [mix(.055, .022, w), mix(.045, .02, w)], 9, { n: 14 });
        for (const z of [-1, 1]) { A.tubo([[.13, .15, z * .02], [.09, .21, z * .035], [.03, .23, z * .04]], w => .013 * (1 - .8 * w), 5, { n: 6 });
        A.em(.16, .15, z * .03, () => A.tinta('#ff5a2a', .2, 0).bola(.01, .01, .008, 6, 4)); metal(A); } });
      if (povo === 'romano') A.em(0, .4, 0, () => { for (let i = 0; i < 14; i++) { const a = i / 14 * TAU;
        A.em(Math.sin(a) * .13, .01, Math.cos(a) * .13, -1.1, a + 1.3, 0, 1, () => A.tinta(i % 2 ? '#e8c060' : mc, .24, 1).bola(.02, .055, .006, 6, 5)); } });
        if (povo === 'asteca') A.em(0, .33, 0, () => { metal(A); A.torno([[.001, 0], [.14, 0], [.15, .02], [.11, .045], [.001, .05]], 20,
        { raio: (u, v) => (v > .3 && v < .7 ? 1 + .16 * Math.abs(Math.cos(u * TAU * 4)) : 1) }); A.em(0, .05, 0, () => A.tinta('#2fd0b0', .1, .2).bola(.05, .03, .05, 12, 6)); });
        if (povo === 'egipcio') A.em(0, .33, LP * .18, .2, 0, 0, 1, () => { A.tinta('#2fa79a', .16, .1).bola(.075, .04, .1, 12, 7); metal(A);
        for (const s of [-1, 1]) A.tubo([[s * .05, 0, .04], [s * .16, .012, .02], [s * .27, .01, -.05]], w => [.01, .05 * (1 - w * .8)], 6, { n: 8 });
        A.em(0, .01, .12, () => A.tinta('#e8482a', .1, .2).bola(.032, .024, .032, 10, 6)); });
      if (povo === 'formigas') for (let i = 0; i < 5; i++) A.em((i - 2) * .22, .4 - Math.abs(i - 2) * 0, .02 * (i % 2), () => { A.tinta('#7a3a14', .35, 0); A.bola(.05, .034, .034, 9, 6);
        A.em(.06, .008, 0, () => A.bola(.03, .024, .024, 8, 5)); A.em(-.06, .01, 0, () => A.bola(.045, .036, .036, 8, 5)); });
    }); F.assenta(.5); A.assenta(.2); g = { corpo: F.geo(), tampa: A.geo() }; geos.set(ch, g); return g;
  }
  E.arcaGeo = malhas;

  // ---------------------------------------------------------------- o estouro de cada raridade
  def('revela', { dura: o => [1, 1.15, 1.4, 1.9, 3][raro(o.raridade)[1]], contato: o => [.1, .1, .16, .3, 1.15][raro(o.raridade)[1]], faz(c, o) {
    const [h, n] = raro(o.raridade), cor = c3(h), L = c.B, z = L.esc, t = c.tc, p = L.p.clone(), q = L.obj ? L : null; if (n >= 3) c.escurece(n > 3 ? .85 : .5, .25);
    if (n === 4) { c.jorra(0, 1.05, K.po(cor, { g: 0, vida: [.35, .6], t: [.014, .03] }), 190, g => { const a = r() * TAU, R = rr(1.1, 2.2);
      tm.copy(p).addScaledVector(cam.lado, Math.cos(a) * R).addScaledVector(cam.cima, Math.sin(a) * R); g.x = tm.x; g.y = tm.y; g.z = tm.z; g.alvo = p; });
      const b = c.cartao('brilho', { p, larg: .2, perto: -.1, c1: cor, c2: CLARO, luz: 1.2 }); c.vai(0, 1.1, k => { b.larg = mix(.9, .12, entra(k)); b.alfa = k; });
      c.em(1.12, () => { b.morto = 1; }); c.em(.5, () => c.treme(.15, .6)); }
    c.em(t, () => { c.graos(K.faisca(cor), [14, 26, 44, 64, 110][n], bola(p, .5 * z, [1.4, 1.9, 2.5, 3.2, 4.2][n]));
      c.graos(K.po(cor), [20, 34, 50, 90, 150][n], q ? daBorda(q, 1 + n * .4, .4) : bola(p, .4 * z, 1.4));
      if (n >= 1) { c.treme(.08 + n * .13, .3); } if (n >= 2) { E.onda(p, { f: .015 * n, raio: .5 + n * .15 }); c.clarao(cor, Math.min(.22, .10 * n), .3);
      } if (n >= 3) E.petalas(c, 40 * (n - 2) + 20, bola(p, .4 * z, 2.8)); });
    for (let i = 0; i <= Math.min(2, n >> 1); i++) c.anel(t + i * .1, p, { olho: 1, larg: (1 + n * .42) * (1 - i * .2) * z, cor: i ? CLARO : cor, luz: 1.1 });
      if (n >= 1) c.luzinha(t, .5 + n * .25, 'raios', { p, perto: -.12, larg: [.7 * z, (1.1 + n * .3) * z], c1: cor, c2: CLARO, luz: .6 + n * .07, e: [6 + n, 2.4 - n * .15, .15], ataque: .1 });
      if (q) halo(c, t, .6 + n * .25, q, { cor, luz: .9 + n * .15, grosso: .08 + n * .015 });
    if (n >= 3) { const s = c.cartao('sol', { p, perto: -.2, larg: .4, soma: .7, c1: cor, c2: cor.clone().lerp(CLARO, .5), luz: .4, e: [.34, 1], alfa: 0 });
      c.vai(t, t + .3, k => { s.alfa = k; s.larg = mix(.5, 1.25 + (n - 3) * .35, sai(k)) * z; }); c.vai(c.dura * c.ve - .6, c.dura * c.ve, k => { s.alfa = 1 - k; });
      c.em(c.dura * c.ve - .7, () => c.escurece(0, .6)); c.jorra(t, c.dura * c.ve - .5, K.po(c3('#ffc24a'), { s: [18, 19, 31], t: [.03, .055], g: .9, ar: 1.8, onda: 1, vira: 6, soma: .4 }),
      40 + 40 * (n - 3), g => { tm.copy(p).addScaledVector(cam.lado, pm(1.6)).addScaledVector(cam.cima, rr(1, 1.9)).addScaledVector(cam.frente, rr(-.3, .6)); g.x = tm.x; g.y = tm.y; g.z = tm.z;
      g.vy = -.2; }); }
    if (n === 4) for (let i = 0; i < 7; i++) c.em(t + .05 + i * .02,
      () => { const a = i / 7 * TAU, f = c.fita({ tipo: 'seda', n: 26, cor: c3(c.pal.petalas[i % 3][1]), luz: 1, larg: (u, w) => .07 * Math.sin(Math.min(1, w) * Math.PI), a1: 0,
      fn: (u, tt, w) => { const b2 = a + u * 2.4 + tt * .3, R = (.35 + u * 1.25);
      w.copy(p).addScaledVector(cam.lado, Math.cos(b2) * R).addScaledVector(cam.cima, Math.sin(b2) * R).addScaledVector(cam.frente, -.1 + .2 * Math.sin(u * 4)); } });
      c.vai(c.t, c.t + 1.1, k => { const e = sai(k) * 1.6; f.a1 = Math.min(1, e); f.a0 = Math.max(0, e - .6); f.alfa = 1 - k * k * k; }); });
  } });

  // ---------------------------------------------------------------- a arca viva: fica até sai()
  function monta(c, o) {
    const pv = JEITO[c.povo] ? c.povo : 'romano', M = malhas(pv, METAL[o.tipo] ? o.tipo : 'madeira'), g = new THREE.Group(), mt = T.Oferendas.materia(), co = new THREE.Mesh(M.corpo, mt),
      ta = new THREE.Mesh(M.tampa, mt), R = (o.raridades || ['comum', 'comum', 'incomum']).slice(0, 5), nt = R.length, melhor = Math.max(...R.map(x => raro(x)[1])), cor = c3(raro(melhor)[0]);
    for (const m of [co, ta]) { m.castShadow = m.receiveShadow = true; g.add(m); } ta.position.set(0, .07 + H, -P / 2);
      const p0 = (o.para && !o.para.obj ? new E.Lugar(o.para).p : c.altar ? c.altar.p : new V3(0, 0, .1)).clone(); g.position.copy(p0); g.rotation.y = -.0; c.poe(g); const S = o.esc || .82; g.scale.setScalar(S);
    // as três: as que vieram, ou as costas do povo; e onde cada uma para no ar, à frente do olho
    const Tb = T.Tabuleta, minhas = !(o.tabuletas && o.tabuletas.length),
      tabs = minhas ? R.map((_, i) => T.tenta('arca.tabuleta', () => Tb.nova(o.ids ? o.ids[i] : null, { povo: pv }))).filter(Boolean) : o.tabuletas.slice(0, nt), pai = g.parent;
      for (const t of tabs) { t.obj.visible = false; if (t.obj.parent !== pai) pai.add(t.obj); }
    let some = 0;   // (na tela em pé a arca se recolhe quando as três já subiram: o lugar é todo delas)
    const cama = T.Cena && T.Cena.camera, dist = () => (cama ? cama.position.distanceTo(p0) : 7), meia = () => (cama ? Math.tan(cama.fov * Math.PI / 360) * dist() * .8 * cama.aspect : 1.5),
      em_pe = !!cama && cama.aspect < 1, esc = () => Math.min(.86, meia() * 2 / (nt * (em_pe ? 1.16 : 1.24))), lugar = i => p0.clone().addScaledVector(cam.cima,
        (.07 + H) * S + esc() * (.92 - .55 * some)).addScaledVector(cam.frente,
      dist() * .2).addScaledVector(cam.lado, (i - (nt - 1) / 2) * esc() * 1.13).addScaledVector(cam.cima, -.05 * Math.pow(i - (nt - 1) / 2, 2)),
      tri = em_pe && nt === 3, D = () => dist() * .72, mv = () => Math.tan(cama.fov * Math.PI / 360) * D(), mh = () => mv() * cama.aspect,
      // (a largura de cada uma e o lugar, em partes da meia tela: cabem entre o alto e o convite do pé, em qualquer altura de aparelho)
      tam = i => (tri ? Math.min((i === 2 ? 1.02 : .80) * mh(), (i === 2 ? .50 : .395) * mv()) : esc()),
      onde = i => { if (!tri) return lugar(i); const v = mv(); return cama.position.clone().addScaledVector(cam.frente, -D()).addScaledVector(cam.lado, i === 2 ? 0 : (i ? 1 : -1) * Math.min(.47 * mh(), tam(0) * .56)).addScaledVector(cam.cima, i === 2 ? -.235 * v : .90 * v - tam(0) * .72); };
    const boca = (a, b) => g.localToWorld(new V3(a * W * .5, .07 + H, b * P * .5)), dentro = p0.clone().addScaledVector(U, (.05 + H) * S), viva = { obj: g, tabuletas: tabs, lugar: onde, tam, melhor, lado: cam.lado };
      let forca = 0, treme = 0, aberta = 0, saiu = 0, saindo = null;
    // a luz que escapa pela fresta, e a que sobe de dentro
    const fr = c.fita({ tipo: 'luz', nitido: 1, n: 2, pts: [boca(-1, 1), boca(1, 1)], cor, luz: 1.5, larg: .08, alfa: 0, plano: cam.frente }),
      fb = c.cartao('brilho', { p: boca(0, 1.1), x: cam.lado, y: cam.cima, larg: .8 * S, alto: .3, c1: cor, c2: CLARO, luz: 1.1, alfa: 0 }),
      col = c.cartao('coluna', { p: dentro, pe: 1, de_pe: 1, larg: .62 * S, alto: 3.4, c1: cor, c2: CLARO, luz: .9, alfa: 0, e: [1.2, .04, 1] }),
      ra = c.cartao('raios', { p: dentro.clone().addScaledVector(U, .15), larg: 1.2, c1: cor, c2: CLARO, luz: .8, alfa: 0, e: [8, 1.8, .25], perto: -.3 }), po = dentro.clone();
    c.sempre((t, dt) => {
      treme = Math.max(0, treme - dt * 2.2); const w = treme * treme; g.position.set(p0.x + Math.sin(t * 61) * .014 * w, p0.y + Math.abs(Math.sin(t * 47)) * .03 * w, p0.z);
        g.rotation.z = Math.sin(t * 53) * .022 * w; g.rotation.y = Math.sin(t * 38) * .02 * w; if (!aberta) ta.rotation.x = -(.012 * forca + .07 * w * Math.abs(Math.sin(t * 44)));
        const f = forca * (.75 + .25 * Math.sin(t * 9)) * (1 - aberta); fr.pts[0].copy(boca(-1, 1.05)); fr.pts[1].copy(boca(1, 1.05)); fr.alfa = Math.min(1, f * .6 + w * .4); fr.larg = .05 + .05 * f;
        fb.p.copy(boca(0, 1.12)); fb.alfa = Math.min(1, f * .45); col.alfa = aberta * (1 - saiu * .75) * (1 - some * .6) * (.8 + .12 * Math.sin(t * 4)); ra.alfa = aberta * (1 - saiu * .4) * .8;
        ra.larg = 1 + .5 * aberta + .06 * Math.sin(t * 2); if (forca > 0 && !aberta && r() < dt * 14 * forca) c.graos(K.po(cor, { g: -.8 }), 1, q => { bola(boca(pm(1), 1.05), .03, .4)(q); });
      if (saiu) tabs.forEach((x, i) => { if (x.arcaK == null) return; const k = suave(x.arcaK), a = onde(i);
        x.obj.position.copy(po).lerp(a, k).addScaledVector(cam.cima, .35 * vaiVolta(x.arcaK) + .018 * Math.sin(t * 1.7 + i * 2) * k);
        x.obj.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(cam.lado, cam.cima, cam.frente)); x.obj.rotateY(Math.PI * (1 - (x.arcaV || 0)) + (1 - k) * 3);
        x.obj.rotateZ(.02 * Math.sin(t * 1.3 + i) - (tri ? [-.03, .03, 0][i] : (i - (nt - 1) / 2) * .035)); x.obj.scale.setScalar(Math.max(.01, mix(.25, tam(i), k))); x.obj.updateMatrixWorld(true); });
    });
    const depois = (d, fn) => new Promise(ok => { const t = c.t; c.vai(t, t + d, (k) => fn(k)); c.em(t + d + .001, ok); });
    viva.treme = k => { k = Math.max(1, Math.min(3, k || 1)); forca = Math.max(forca, k * .34); treme = .7 + k * .18; c.treme(.08 * k, .2);
      c.graos(K.poeira(c3('#c9a878'), { t: [.05, .11] }), 6 + 4 * k, q => { const a = r() * TAU; q.x = p0.x + Math.cos(a) * W * .5 * S; q.z = p0.z + Math.sin(a) * P * .55 * S; q.y = p0.y + .04;
      q.vx = Math.cos(a) * rr(.4, 1.1); q.vz = Math.sin(a) * rr(.4, 1.1); q.vy = rr(.1, .4); }); c.graos(K.faisca(cor), 6 * k, q => { leque(boca(pm(1), 1.05), cam.frente, .9, [.6, 1.6])(q); }); };
    viva.abre = () => { if (aberta) return Promise.resolve(); forca = 1; treme = 1; c.escurece([.2, .3, .4, .55, .75][melhor], .3);
      const f = depois(.62, k => { const a = k < .35 ? .06 * vaiVolta(k / .35) : mola((k - .35) / .65); ta.rotation.x = -(k < .35 ? a : .06 + 1.9 * a); aberta = k < .35 ? 0 : suave((k - .35) / .65);
      }); c.em(c.t + .24, () => { c.treme(.3 + melhor * .08, .35); c.clarao(cor, Math.min(.30, .16 + melhor * .06), .35); E.onda(dentro, { f: .02 + .008 * melhor, raio: .7 });
      c.graos(K.faisca(cor), 50 + 25 * melhor, leque(dentro, U, .8, [1.6, 4], .4)); c.graos(K.po(cor), 60 + 20 * melhor, leque(dentro, U, .6, [.6, 2.4], .45));
      c.graos(K.po(c3('#ffc24a'), { s: [18, 19, 31], t: [.03, .05], g: 2.4, vira: 6, soma: .4, pousa: 1 }), 34, leque(dentro, U, .7, [1.6, 3.2], .4)); }); return f; };
    viva.saem = () => { if (saiu) return Promise.resolve(); saiu = .001;
      tabs.forEach((x, i) => { x.arcaK = 0; x.arcaV = 0; x.obj.visible = true; const t = c.t + i * .14; c.vai(t, t + .75, k => { x.arcaK = k; });
      c.em(t, () => c.graos(K.po(cor), 18, leque(dentro, U, .5, [.8, 2.2], .2))); const q = c3(raro(R[i])[0]);
      c.em(t + .7, () => { const b = c.cartao('borda', { p: x.obj.position.clone(), larg: 1, alto: 1.25, e: [.5, .07, .55, 1.25], c1: q, c2: CLARO, luz: .7, alfa: 0 }); x.arcaB = b;
      c.sempre(tt => { const l = new E.Lugar(x.obj); b.p.copy(l.em(0, 0, 0)); b.x = l.x; b.y = l.y; b.larg = l.esc;
      b.alfa = (x.arcaV ? .35 : .8) * (.8 + .2 * Math.sin(tt * 3 + i)) * (1 - (x.arcaF || 0)); }); }); }); return depois(.75 + nt * .14, k => { saiu = Math.max(.001, k);
        }).then(() => em_pe ? depois(.5, k => { some = suave(k);
        g.scale.setScalar(Math.max(.001, S * (1 - entra(k)))); if (k >= 1) g.visible = false; }) : null); };
    // (a pintura vem do disco: nenhuma se vira com a face em branco; ao fim de três segundos vira como estiver)
    const prontas = new Set(); for (const x of tabs) { if (x.pronta && x.pronta.then) x.pronta.then(() => prontas.add(x), () => prontas.add(x)); else prontas.add(x); }
    viva.vira = i => { const x = tabs[i]; if (!x || x.arcaV || x.arcaVai) return Promise.resolve(); if (!prontas.has(x)) {
      return Promise.race([x.pronta, T.espera(3000)]).catch(() => { }).then(() => { prontas.add(x); return viva.vira(i); }); } x.arcaVai = 1;
      const n = raro(R[i])[1], sus = n < 4 && i === nt - 1 && nt > 1 && !(T.Cena && T.Cena.pouco) ? .5 : 0, q = () => E.toca('revela', { para: x, raridade: R[i], povo: x.povo || (o.ids && o.ids[i] ? String(o.ids[i]).split('.')[0] : pv) }), s = n === 4 ? 1.02 : .02, t = c.t;
      // a última para de quina: meio segundo, e pela fresta escapa a luz da cor dela
      if (sus) { const cr = c3(raro(R[i])[0]), l = c.fita({ tipo: 'luz', nitido: 1, n: 8, pts: [new V3(), new V3(), new V3()], cor: cr, luz: 1.5, larg: .01, alfa: 0, plano: cam.frente }), b = c.cartao('brilho', { p: x.obj.position.clone(), perto: -.12, x: cam.lado, y: cam.cima, larg: .1, alto: .7 * tam(i), c1: cr, c2: CLARO, luz: 1.1, alfa: 0 });
        c.vai(t, t + .24, k => { x.arcaV = Math.max(.001, .47 * suave(k)); });
        c.vai(t + .12, t + .24 + sus, k => { const w = tam(i), p = x.obj.position; for (let j = 0; j < 3; j++) l.pts[j].copy(p).addScaledVector(cam.cima, (j - 1) * .78 * w).addScaledVector(cam.frente, -.06); l.alfa = Math.min(1, k * 2.4); l.larg = (.16 + .34 * k * k) * w; b.p.copy(p).addScaledVector(cam.frente, -.1); b.alfa = k * .9; b.larg = (.22 + .60 * k * k) * w; });
        c.vai(t + .24 + sus, t + .52 + sus, k => { l.alfa = 1 - k; b.alfa = .8 * (1 - k); x.arcaV = .47 + .53 * suave(k); if (k >= 1) { l.morta = l.morto = 1; b.morto = 1; } }); return new Promise(ok => c.em(t + .2 + sus, ok)).then(() => q().fim); }
      if (n === 4) c.vai(t, t + 1, () => { x.arcaV = 0; }); c.vai(t + s, t + s + .34, k => { x.arcaV = Math.max(.001, suave(k)); }); return q().fim; };
    viva.sai = () => saindo || (saindo = depois(.5, k => { aberta *= 1 - k * .2; if (!some) g.scale.setScalar(Math.max(.001, S * (1 - entra(k)))); g.position.y = p0.y - .2 * k;
      tabs.forEach(x => { x.arcaF = k; if (minhas) x.obj.scale.multiplyScalar(Math.max(.01, 1 - k * .3)); }); }).then(() => { c.escurece(0, .4); c.acaba(); }));
      viva.solta = () => { if (minhas) for (const x of tabs) T.tenta('arca.solta', () => x.solta()); else for (const x of tabs) { delete x.arcaK; delete x.arcaV; delete x.arcaB; delete x.arcaF;
      delete x.arcaVai; } }; c.fim.then(viva.solta); return viva;
  }
  def('arca-viva', { dura: 1e6, contato: .1, faz: monta });
  E.arca = o => { o = typeof o === 'string' ? { tipo: o } : o || {}; const q = E.toca('arca-viva', o);
    return q.volta || { obj: null, tabuletas: [], treme() { }, abre: () => T.espera(600), saem: () => T.espera(600), vira: () => T.espera(400), lugar: () => new V3(), sai: () => T.espera(100) }; };
  def('arca', { dura: 6.6, contato: 1.75, faz(c, o) { const v = monta(c, o), n = v.tabuletas.length; for (const [t, k] of [[.25, 1], [.75, 2], [1.2, 3]]) c.em(t, () => v.treme(k));
    c.em(1.5, () => { v.abre(); }); c.em(2.25, () => { v.saem(); }); for (let i = 0; i < n; i++) c.em(3.55 + i * .5, () => { v.vira(i); }); c.em(6, () => { v.sai(); }); return v; } });
})(window.T = window.T || {});
