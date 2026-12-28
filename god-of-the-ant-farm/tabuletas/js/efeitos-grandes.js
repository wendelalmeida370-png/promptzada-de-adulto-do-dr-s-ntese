'use strict';
// ============================================================
//  Os efeitos grandes: virar, bater, a glória que voa, o destino, o conjunto, o dobro, os milagres, a vitória e a derrota.
//  E os que ficam (T.Efeitos.poe): a chama na borda, as brasas, a aura, a neve, a pedra, o molhado, a ferida, o sinal.
// ============================================================
(function (T) {
  const E = T.Efeitos, V3 = THREE.Vector3, TAU = Math.PI * 2, { r, rr, pm, c3, def, defFica, bola, leque, daBorda, daFace, GRAO: K, halo, sinalEm, petalas } = E, mix = T.entre, X = E.EX,
    Z = E.EMZ, U = E.EY;
  const { suave, entra, sai, vaiVolta, mola } = E.curvas, fio = E.fioDeLuz, cam = E.eixos, OURO = c3('#ffc24a'), CLARO = c3('#fff1cf'), tm = new V3(), tn = new V3();
  const pinta = (q, v) => { q.x = v.x; q.y = v.y; q.z = v.z; }, povoDe = t => (t && t.id && E.PALETA[String(t.id).split('.')[0]] ? String(t.id).split('.')[0] : null);
  const base = (x, y, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z)), daTela = () => base(cam.lado, cam.cima, cam.frente);
  // uma chuva que cobre o que a câmera vê, caindo devagar
  const chuva = (c, a, b, rec, porSeg, o) => { o = Object.assign({ larg: 2.6, alto: 3, fundo: 2.2 }, o); const p0 = c.altar ? c.altar.p : c.M;
    c.jorra(a, b, rec, porSeg, p => { p.x = p0.x + pm(o.larg); p.y = rr(o.alto * .7, o.alto); p.z = p0.z + pm(o.fundo); p.vx = pm(.3); p.vz = pm(.3); p.vy = -rr(.1, .6); }); return c; };
  // o fundo do que é grande: um disco de luz atrás de tudo, rente à mesa
  const fundoDe = (c, a, b, tipo, o) => { const p = (c.altar ? c.altar.p : c.M).clone().setY(E.chao + .012),
    q = c.marca(tipo, Object.assign({ p, x: X, y: Z, larg: 2.2, soma: .8, c1: OURO, c2: CLARO, luz: .7, alfa: 0 }, o)), al = (o && o.alfa) || 1; c.vai(a, a + .4, k => { q.alfa = al * suave(k); });
    c.vai(b - .45, b, k => { q.alfa = al * (1 - suave(k)); }); return q; };

  // ================================================================ o que serve a tudo
  def('padrao', { dura: .95, contato: .4, faz(c) { sinalEm(c, 0, .85, E.SINAL_DO_POVO[c.povo] || 'estrela', c.A, { esc: .36 }); halo(c, .3, .6, c.A);
    c.em(.4, () => c.graos(K.po(c.luz), 44, daBorda(c.A, .8, .6))); } });
  def('apaga', { dura: 1.05, contato: .3, faz(c) {                          // a luz se recolhe e some; o fio de fumaça
    const L = c.B, b = c.cartao('borda', { p: L.em(0, 0, .05), x: L.x, y: L.y, larg: L.esc, alto: 1.25, e: [.5, .1, .7, 1.25], c1: c3('#a99bd0'), c2: CLARO, luz: .9 });
      c.vai(0, .3, k => { b.e[0] = .5 * (1 - .55 * entra(k)); b.alfa = .4 + .6 * k; }); c.vai(.3, .42, k => { b.alfa = 1 - k; });
    c.jorra(0, .25, K.po(c3('#c9b9ff')), 110, p => { daBorda(L, 0, 0)(p); p.alvo = L.em(0, 0, .08).clone(); });
      c.em(.3, () => c.graos(K.fumaca(c3('#6b6478'), { t: [.12, .24], alfa: .4, vida: [.4, .7] }), 16, daFace(L, .5))); E.apagou(c, .3, L);
  } });
  def('valor', { dura: 1.1, contato: .3, faz(c) {                           // o altar vale mais: moedas de luz brotam da borda dele, uma por ponto
    const p = (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .16), n = T.prende(c.f, 1, 12); c.anel(.05, p, { x: X, y: Z, larg: 1.3, cor: OURO, dura: .5 });
      c.luzinha(.1, .8, 'coluna', { p: p.clone(), pe: 1, de_pe: 1, larg: .55, alto: 2.6, c1: OURO, c2: CLARO, luz: .8, e: [1.3, .03, 1] });
    for (let i = 0; i < n; i++) { const a = i / n * TAU - Math.PI / 2, t = .08 + i * .035;
      c.em(t, () => { const q = c.cartao('brilho', { p: p.clone(), larg: .14, c1: OURO, c2: CLARO, luz: 1.5 });
      c.vai(t, 1.05, k => { q.p.set(p.x + Math.cos(a) * .62, p.y + .75 * sai(Math.min(1, k * 2)) + .03 * Math.sin(k * 9 + i), p.z + Math.sin(a) * .62); q.alfa = k < .7 ? 1 : (1 - k) / .3; });
      c.graos(K.po(OURO), 5, bola(tm.set(p.x + Math.cos(a) * .62, p.y, p.z + Math.sin(a) * .62), .04, .6)); }); }
  } });
  def('ultima', { dura: 1.6, contato: .5, faz(c) {                          // a última oferenda: o fogo todo se levanta em roda do altar
    const p = (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .03); c.brasas(1);
      for (let i = 0; i < 12; i++) { const a = i / 12 * TAU; c.em(.03 * i,
      () => { const q = c.cartao('chama', { p: p.clone().add(tm.set(Math.cos(a) * 1.02, 0, Math.sin(a) * 1.02)), pe: 1, larg: .17, alto: 2, c1: c3('#ff9a3a'), c2: c3('#c9290a'), luz: 1.3,
      e: [1.2 + r() * .5], alfa: 0 }); c.vai(.03 * i, .5 + .02 * i, k => { q.alfa = k; q.alto = .8 + 1.5 * sai(k); }); c.vai(1.05, 1.55, k => { q.alfa = 1 - k; q.alto = 2.3 * (1 - .6 * k); }); }); }
    c.jorra(.1, 1.2, K.brasa({ g: -1.4 }), 120, q => { const a = r() * TAU; q.x = p.x + Math.cos(a) * 1.02; q.z = p.z + Math.sin(a) * 1.02; q.y = p.y + .1; q.vy = 1; });
      c.em(.5, () => c.treme(.25, .3)); c.anel(.45, p, { x: X, y: Z, larg: 2.4, cor: c3('#ff9a3a'), dura: .7 });
  } });
  def('oferenda-desce', { dura: 1.15, contato: .62, faz(c) {                // a oferenda desce num feixe do céu e pousa: o pó, o anel, a luz que a recebe
    const p = c.B.p.clone(), n = T.prende(c.f, 1, 6), g = .8 + n * .09;
      c.luzinha(0, .95, 'coluna', { p: p.clone(), pe: 1, de_pe: 1, larg: [.34 * g, .5 * g], alto: 5, c1: OURO, c2: CLARO, luz: .75, e: [1.35, .02, 1], ataque: .4 });
      c.jorra(0, .6, K.po(OURO, { g: .8, vida: [.4, .8] }), 50, q => { const a = r() * TAU; q.x = p.x + Math.cos(a) * .3; q.z = p.z + Math.sin(a) * .3; q.y = p.y + rr(.4, 2.4); q.vy = -1; });
    c.em(.62, () => { c.graos(K.poeira(c3('#c9ab82')), 12 + n * 2, q => { const a = r() * TAU, w = rr(.7, 1.6) * g; q.x = p.x + Math.cos(a) * .22; q.z = p.z + Math.sin(a) * .22; q.y = p.y + .04;
      q.vx = Math.cos(a) * w; q.vz = Math.sin(a) * w; q.vy = rr(.1, .4); }); c.graos(K.faisca(OURO), 10 + n * 6, leque(p.clone().setY(p.y + .05), U, 1.3, [.8, 1.8 + n * .3])); });
      c.anel(.62, p.clone().setY(p.y + .015), { x: X, y: Z, larg: 1.1 * g, cor: OURO });
      if (n >= 4) c.luzinha(.62, .5, 'raios', { p: p.clone().setY(p.y + .3), larg: [.4, 1.1], c1: OURO, c2: CLARO, luz: 1.1, e: [6, 2.4, .1] });
  } });
  def('volta', { dura: .9, contato: .4, faz(c) {                            // ela volta para a mão: um laço de luz a levanta
    const L = c.A; for (const s of [0, 1]) { const f = c.fita({ tipo: 'seda', n: 36, cor: s ? c.luz : CLARO, luz: 1.2, larg: (u, q) => .09 * L.esc * Math.sin(q * Math.PI), a1: 0, comp: 2,
      fn: (u, t, o) => { const a = u * TAU * 1.5 + s * Math.PI; L.em(Math.cos(a) * .62, -.75 + 1.6 * u, Math.sin(a) * .35 + .05, o); } });
      c.vai(s * .05, .7, k => { const e = suave(k) * 1.5; f.a1 = Math.min(1, e); f.a0 = Math.max(0, e - .5); }); } c.jorra(0, .5, K.po(c.luz, { g: -1.4 }), 80, daBorda(L, .1, .5));
      halo(c, .1, .6, L);
  } });
  def('milagre-arma', { dura: 1.1, contato: .4, faz(c) { const p = c.B.p, z = c.B.esc; c.escurece(.3, .3); const s = c.sinal(E.sinal(SINAL_MIL[c.povo]), { p, esc: .3 * z, larg: .05 * z });
    c.vai(0, .4, k => { s.k = suave(k); }); c.vai(.75, 1.1, k => { s.alfa = 1 - k; });
    c.luzinha(.2, .8, 'raios', { p, larg: [.3 * z, .75 * z], c1: c.luz, c2: CLARO, luz: 1.1, e: [6, 2.4, .1], perto: -.04 * z });
    c.em(.4, () => { c.graos(K.po(c.luz), 40, bola(p, .12 * z, 1.4 * z)); }); c.anel(.4, p, { olho: 1, larg: .8 * z }); c.em(.75, () => c.escurece(0, .3)); } });
  const SINAL_MIL = { romano: 'coroa', grego: 'serpente', egipcio: 'barca', nordico: 'lobo', asteca: 'sol', classico: 'estrela', formigas: 'formiga' };

  // ================================================================ virar e bater
  def('virar', { dura: 2.1, contato: 1.36, faz(c) {                         // o rufar: a luz cresce e escapa pela beira das duas; e viram
    const P = [c.A, c.B], v = P.map((L, i) => { const pv = povoDe(L.tab) || c.povo, q = E.PALETA[i ? pv : c.povo]; return { L, luz: c3(q.luz), pal: q }; });
    for (const { L, luz } of v) {
      const b = c.cartao('borda', { p: L.em(0, 0, 0), x: L.x, y: L.y, larg: L.esc, alto: 1.25, e: [.5, .03, .6, 1.25], c1: luz, c2: CLARO, luz: .6, alfa: 0 }),
        q = c.cartao('raios', { p: L.em(0, 0, -.12), x: L.x, y: L.y, larg: .8, c1: luz, c2: CLARO, luz: .9, alfa: 0, e: [7, 1.9, .3] });
      c.vai(0, 1.36, (k, t) => { const bate = .82 + .18 * Math.sin(t * (16 + 26 * k)); b.p.copy(L.em(0, 0, .01)); q.p.copy(L.em(0, 0, -.12)); q.x = b.x = L.x; q.y = b.y = L.y;
        b.alfa = k * bate; b.e[1] = mix(.02, .15, k * k); b.luz = .6 + 1.1 * k * k; q.alfa = k * k * bate; q.larg = mix(.7, 1.35, k) * L.esc; });
      c.jorra(.2, 1.3, K.po(luz, { g: 0, vida: [.25, .5] }), 70, p => { daBorda(L, 0, 0)(p); tm.set(p.x - L.p.x, p.y - L.p.y, p.z - L.p.z).multiplyScalar(.7); p.x += tm.x; p.y += tm.y;
        p.z += tm.z; p.alvo = L.em(0, 0, 0).clone(); }); c.vai(1.36, 1.9, k => { b.alfa = 1 - suave(k); b.e[1] = .15 + .2 * k; q.alfa = (1 - k) * (1 - k); q.larg = (1.35 + .7 * sai(k)) * L.esc; });
    }
    const chao = (c.altar ? c.altar.p : c.M).clone().setY(E.chao + .04);
      c.jorra(.1, 1.3, K.poeira(c3('#b99a70'), { t: [.012, .03], alfa: .7, vida: [.2, .4], g: 5 }), 90, p => { const a = r() * TAU, R = rr(.3, 2); p.x = chao.x + Math.cos(a) * R;
      p.z = chao.z + Math.sin(a) * R; p.y = chao.y; p.vy = rr(.4, 1.3); p.vx = p.vz = 0; });
    c.em(1.36, () => { for (const { L, luz, pal } of v) { c.graos(K.faisca(luz), 44, daBorda(L, 2.6, 1)); const g = pal.petalas;
      for (const [s, q] of g) c.graos(K.petala(s, q), 7, daBorda(L, 2, 1.2)); } E.onda(c.M, { f: .025, raio: .6 }); });
      for (const { L, luz } of v) c.anel(1.36, L.em(0, 0, .06), { x: L.x, y: L.y, larg: 1.7, cor: luz, dura: .5 });
  } });

  def('batida', { dura: 1.5, contato: .03, faz(c) {                          // as duas se encontram: o clarão só no ponto, as faíscas, o pó dos dois barros
    // (a força cresce com a diferença: a vitória por um é um estalo; a de sete, um trovão. O clarão nunca passa de um terço da tela)
    const f = T.prende(.72 + c.f * .09, .75, 1.4), z = c.A.esc, p = (c.o.ponto ? new E.Lugar(c.o.ponto).p : c.meio(.25)).clone(), pa = povoDe(c.A.tab) || c.povo, pb = povoDe(c.B.tab) || c.povo,
      ca = c3(E.PALETA[pa].luz).lerp(OURO, .55), cb = c3(E.PALETA[pb].luz).lerp(OURO, .35), n = c.flutua ? cam.frente.clone() : U, x = c.flutua ? cam.lado : X, y = c.flutua ? cam.cima : Z, chao = E.noTampo(p, .014);
    c.em(0, () => { E.onda(p, { f: .035 * f, raio: .6, larg: .08, dura: .5 }); c.treme(.55 * f, .35);
      c.graos(K.faisca(ca, { vida: [.22, .6] }), 46 * f, leque(p, n, 2.4, [1.4 * z, 4.6 * z * f], .05)); c.graos(K.faisca(cb, { vida: [.22, .6] }), 46 * f, leque(p, n, 2.4, [1.4 * z, 4.6 * z * f], .05));
      for (const q of [pa, pb]) c.graos(K.lasca(c3(E.PALETA[q].cor).lerp(c3('#c9a27a'), .35), { t: [.02, .07] }), 14 * f, leque(p, n, 1.7, [1.2, 3.2], .08)); });
    c.luzinha(0, .2, 'brilho', { p, perto: .1, larg: [.30 * z * f, .52 * z * f], c1: c3('#ffdca0'), c2: CLARO, luz: 1.5, ataque: .02 });
      c.luzinha(0, .4, 'raios', { p, perto: .08, larg: [.34 * z * f, .92 * z * f], c1: ca.clone().lerp(cb, .5), c2: CLARO, luz: 1.3, e: [8, 2.1, .05], ataque: .04 });
    c.anel(.02, p.clone().addScaledVector(cam.frente, .14 * z), { x, y, larg: .62 * z * f, cor: ca, dura: .32, grosso: .05, luz: 1 });
    // os anéis correm pela mesa, debaixo das tabuletas
    for (const [t, q, l] of [[.02, ca, 1.9], [.12, cb, 1.4]]) c.anel(t, chao, { x: X, y: Z, larg: l * f, cor: q, dura: .7, grosso: .05, luz: .9 });
    if (!c.flutua) c.em(0, () => c.marca('rachas', { p: p.clone().setY(E.chao + .01), larg: .9, alfa: .6, c1: c3('#ffb35a'), c2: CLARO, luz: .8, e: [1], dura: 1.6 }));
    // depois: a que venceu assenta com um pulinho de pó, e a luz do povo dela fica na beira
    const L = c.o.empate ? null : c.A; if (L) { halo(c, .34, 1, L, { cor: ca }); c.em(.5, () => { c.graos(K.poeira(c3('#d8bb90'), { t: [.02, .05], alfa: .5, vida: [.3, .7] }), 26, q => { const s = pm(.5); pinta(q, L.em(s, -.70, .05, tm)); tn.copy(L.x).multiplyScalar(s * 2.4 * z).addScaledVector(L.y, rr(-.1, .5) * z); q.vx = tn.x; q.vy = tn.y; q.vz = tn.z; });
      petalas(c, 16, daBorda(L, 1.2, 1.1)); }); } c.jorra(.05, .5, K.brasa({ g: -.5, vida: [.5, 1], t: [.01, .022] }), 60, bola(p, .25 * z, .8));
  } });
  E.igual('duelo', 'batida');

  // ================================================================ a glória que voa: um cometa por ponto, e cada um que chega faz soar o seu anel
  // (o.inicio e o.cada: quando chega a primeira e o passo entre elas — o mesmo da conta no marcador, para o número saltar com a moeda)
  def('gloria', { dura: o => (o.inicio == null ? .62 : o.inicio) + T.prende(o.forca || 1, 1, 14) * (o.cada || .17) + .5, contato: .62, faz(c, o) {
    const n = T.prende(Math.round(c.f), 1, 14), a = c.A.p.clone(), b = c.B.p.clone(), za = E.longe(a), zb = E.longe(b), s0 = o.lado ? -1 : 1, t0 = o.inicio == null ? .62 : o.inicio, cada = o.cada || .17, voo = .58;
      c.em(0, () => { c.graos(K.po(OURO, { g: -.6 }), 26, bola(a, .25 * za, 1.4)); }); c.luzinha(0, .5, 'brilho', { p: a, larg: [.3 * za, .7 * za], c1: OURO, c2: CLARO, luz: .9 });
    for (let i = 0; i < n; i++) { const t1 = t0 + i * cada, t = Math.max(.02, t1 - voo), lado = s0 * (.34 + .10 * (i % 3)) * (i % 2 ? .55 : 1), alto = .34 + .08 * ((i * 2) % 3), giro = 2 + (i % 2), fz = r() * 6;
      const p0 = a.clone().add(tm.set(pm(.22), rr(0, .15), pm(.18)).multiplyScalar(za)).clone(), q = c.cartao('moeda', { p: p0, larg: .01, c1: c3('#f0b13c'), c2: CLARO, luz: 1, soma: 0, alfa: 0, perto: .02, x: cam.lado.clone(), y: cam.cima.clone(), e: [0] });
      c.vai(t, t1, (k, tt) => { const e = k * k * (2.2 - 1.2 * k), s = Math.sin(e * Math.PI), z = mix(za, zb, e), w = Math.cos(k * Math.PI * 2 * giro + fz * (1 - k)); q.p.copy(p0).lerp(b, e).addScaledVector(cam.cima, s * alto * z).addScaledVector(cam.lado, s * lado * z);
        q.larg = E.pixels(q.p, 15) * Math.min(1, k * 6) * (1 - .25 * T.prende((k - .85) / .15, 0, 1)); q.x.copy(cam.lado).multiplyScalar(Math.max(.12, Math.abs(w))); q.y.copy(cam.cima); q.alfa = Math.min(1, k * 8); q.e[0] = -1.4 + 2.8 * (((tt * 1.3 + fz) % 1)); if (k >= 1) q.morto = 1;
        if (r() < .5) c.graos(K.po(OURO, { vida: [.15, .4], t: [.008 * z, .02 * z] }), 1, bola(q.p.clone(), .02 * z, .2)); });
      c.em(t1, () => c.graos(K.faisca(OURO, { t: [.012 * zb, .022 * zb] }), 6, bola(b, .02 * zb, 1.4 * zb))); }
  } });
  // as moedas que se ganham fora da mesa
  def('ouro', { dura: 1.4, contato: .6, faz(c) { const a = c.A.p.clone(), b = c.B.p.clone(), n = T.prende(c.f, 6, 60); c.voa(a, b, n, { s: [31, 18], t: [.04, .07], vida: [.6, 1] });
    c.anel(.7, b, { olho: 1, cor: OURO, larg: .6 * E.longe(b) }); } });

  // ================================================================ o destino: a mesa escurece, um fio de ouro ata as duas, e atrás delas se acende a cena
  // [o sinal, a luz, o fundo, os grãos]
  const D = E.CENAS_DO_DESTINO = {
    espelho: ['espelho', '#bfe0ff', 'geada', 'po'], maodeus: ['lobo', '#9cc8ff', 'geada', 'neve'], fimdomundo: ['serpente', '#ff7a3a', 'sol', 'brasa'],
      barca: ['barca', '#ffc24a', 'ondas', 'gota'], doissois: ['sol', '#ffb03a', 'sol', 'ouro'], paisdoceu: ['nuvem', '#ffe08a', 'raios', 'pluma'], amigo: ['mao', '#ffd08a', 'raios', 'petala'],
      floresta: ['arvore', '#a8e07a', 'raios', 'folha'],
    planta: ['serpente', '#8fe0a0', 'ondas', 'folha'], pena: ['balanca', '#ffe2a0', 'raios', 'pluma'], irmao: ['no', '#6ad0b0', 'raios', 'areia'], cofre: ['arvore', '#c9a06a', 'ondas', 'folha'],
      novelo: ['labirinto', '#ff6a7a', 'disco', 'po'], ninguem: ['olho', '#ffb35a', 'raios', 'po'], trabalhos: ['pata', '#ffb03a', 'raios', 'ouro'], calcanhar: ['arco', '#ffd08a', 'raios', 'po'],
      doalto: ['chama', '#ffa04a', 'raios', 'brasa'], pedra: ['muro', '#d8c0a0', 'disco', 'areia'], preco: ['olho', '#9cc8ff', 'ondas', 'po'], visco: ['arvore', '#c8f0a0', 'geada', 'neve'],
      cabocurto: ['martelo', '#9cc8ff', 'raios', 'faisca'], todosdias: ['punho', '#ffc24a', 'raios', 'brasa'], doisespelhos: ['espelho', '#c5a8ff', 'geada', 'po'],
    sopro: ['voluta', '#d6f2ff', 'redemoinho', 'pluma'], muro: ['muro', '#e0c090', 'disco', 'areia'], mesmomar: ['onda', '#7ad0ff', 'ondas', 'gota'],
      mesmaguerra: ['espada', '#ff6a4a', 'raios', 'faisca'], trapaceiros: ['presa', '#ffa04a', 'redemoinho', 'po'], caesdoalem: ['cachorro', '#c5a8ff', 'nevoa', 'sombra'],
      fofoca: ['boca', '#ffc24a', 'disco', 'folha'], saideira: ['taca', '#ff6a8a', 'ondas', 'gota'], jasabiam: ['olho', '#c5a8ff', 'raios', 'po'], porteiros: ['muro', '#c5a8ff', 'nevoa', 'sombra'],
      barqueiros: ['barca', '#8fd0e0', 'ondas', 'gota'],
    trovoada: ['raio3', '#9cc8ff', 'nevoa', 'faisca'], folga: ['pao', '#ffd08a', 'raios', 'petala'], denovo: ['voluta', '#8fe0c0', 'redemoinho', 'po'], futuro: ['estrela', '#c5a8ff', 'disco', 'po'],
    diaruim: ['trevo', '#a8e07a', 'raios', 'folha'], mortos: ['trono', '#c5a8ff', 'nevoa', 'sombra'], belas: ['colar', '#ff8ab0', 'raios', 'petala'], coruja: ['coruja', '#ffe2a0', 'lua', 'pluma'],
    maeloba: ['lobo', '#ffc27a', 'raios', 'po'], montanha: ['montanha', '#cfe4ff', 'geada', 'neve'], crocodilos: ['presa', '#a8d07a', 'ondas', 'gota'], touros: ['touro', '#ff8a5a', 'disco', 'areia'],
    resposta: ['muro', '#ffd08a', 'raios', 'areia'], queda: ['punho', '#ffb35a', 'disco', 'faisca'], essevai: ['asa', '#d8c8ff', 'nevoa', 'pluma'],
    parafuso: ['voluta', '#ffb35a', 'redemoinho', 'faisca'], marpartido: ['onda', '#7ad0ff', 'ondas', 'gota'], roubo: ['mao', '#c5a8ff', 'nevoa', 'sombra'],
      barcopronto: ['barca', '#ffd08a', 'ondas', 'gota'], olhodevolta: ['wedjat', '#7adcff', 'raios', 'ouro'], atetu: ['presa', '#ff8a5a', 'raios', 'po'],
      mordeuodeus: ['presa', '#a8ff7a', 'redemoinho', 'gota'], vidro: ['mao', '#fff1cf', 'geada', 'po'],
  };
  const GR = { po: q => K.po(q, { g: -.3, vida: [.8, 1.6] }),
    neve: () => E.receita({ s: [13, 0], t: [.02, .05], vida: [1.6, 2.6], cor: c3('#eaf4ff'), soma: .4, g: .35, ar: 1, onda: 1.2, vira: 3, pousa: .8 }),
    brasa: () => K.brasa({ g: -1, vida: [1, 1.8] }), gota: () => K.gota(c3('#9fe0ff'), { g: 2 }),
    ouro: () => K.po(OURO, { s: [18, 19, 31, 1], t: [.03, .06], g: 1.4, ar: 1.6, onda: 1.2, vira: 7, soma: .4, pousa: 1, vida: [1.2, 2] }),
    pluma: () => K.petala(12, '#fbf4e2', { t: [.12, .22], g: .5, vida: [1.6, 2.6] }), petala: q => K.petala(8, q), folha: () => K.petala(11, '#a9b86a', { t: [.06, .12] }),
    areia: () => K.poeira(c3('#e0bf8a'), { t: [.01, .024], alfa: .9, g: .4, onda: 1.4, vida: [1, 1.8] }), faisca: q => K.faisca(q, { vida: [.4, .8], g: 1.5 }),
    sombra: () => K.sombra({ t: [.1, .26], vida: [.8, 1.6] }) };
  def('destino', { dura: 3.4, contato: .95, faz(c, o) {
    const S = D[o.chave || o.nome] || ['estrela', '#c5a8ff', 'raios', 'po'], cor = c3(S[1]), zd = c.flutua ? c.A.esc : 1,
      p = c.flutua ? E.cabe(c.meio(-.3).addScaledVector(cam.cima, 1.2 * zd), .62 * zd) : c.meio(.03), x = c.flutua ? cam.lado.clone() : X, y = c.flutua ? cam.cima.clone() : Z, F = 3.4;
    // a cena de luz atrás: o fundo respira, o sinal enorme se risca devagar
    if (!c.o.semEscuro) { c.escurece(.6, .35); c.em(2.7, () => c.escurece(0, .6)); }
    const f = c.marca(S[2] === 'nevoa' ? 'raios' : S[2], { p: p.clone(), x, y, larg: .3, soma: .9, c1: cor.clone().multiplyScalar(.7), c2: cor.clone().lerp(CLARO, .5), luz: .75, alfa: 0,
      e: S[2] === 'sol' ? [.42, 1] : S[2] === 'lua' ? [.5, .16, .1] : S[2] === 'disco' ? [28, .3, E.MOTIVO[c.povo]] : S[2] === 'redemoinho' ? [2.2, 5, .3] : S[2] === 'geada' ? [1, .5]
      : [7, 1.7, .2] }); c.vai(.25, 1, k => { f.alfa = .8 * suave(k); f.larg = mix(.6, c.flutua ? 1.55 * zd : 2.1, sai(k)); });
      c.sempre(t => { f.k = S[2] === 'ondas' ? (t * .5) % 1 : f.k; f.rot = t * .05; }); c.vai(2.8, F, k => { f.alfa = .8 * (1 - k); });
    const s = c.sinal(E.sinal(S[0]), { p: p.clone().addScaledVector(c.flutua ? cam.frente : U, .06), x, y, esc: c.flutua ? .56 * zd : .85, cor: cor.clone().lerp(CLARO, .25), luz: 1.7,
      larg: .046, junto: .5 }); if (c.flutua) c.luzinha(.5, 2.7, 'brilho', { p: p.clone(), x, y, larg: 1.1 * zd, c1: cor, c2: cor, luz: .5, ataque: .3 }); c.vai(.35, 1.25, k => { s.k = suave(k); });
      c.vai(2.8, F, k => { s.alfa = 1 - k; });
    // o fio que as ata: corre de uma à outra, dá um nó no meio
    const A = () => c.A.em(0, .1, .1), B = () => c.B.em(0, .1, .1), a = new V3(), b = new V3(), m = new V3(),
      L = [0, 1].map(i => c.fita({ tipo: 'luz', n: 60, cor: i ? cor : OURO, luz: 1.4, larg: .035, a1: 0, comp: 2, fn: (u, t, q) => { a.copy(A()); b.copy(B());
      m.copy(a).lerp(b, .5).addScaledVector(cam.frente, .22); q.copy(a).lerp(b, u).addScaledVector(cam.frente, .22 * Math.sin(u * Math.PI));
      const w = Math.exp(-Math.pow((u - .5) * 6, 2)), g = (u - .5) * 18 + i * Math.PI;
      q.addScaledVector(cam.lado, Math.sin(g) * .17 * w).addScaledVector(cam.cima, Math.sin(g * 2) * .1 * w - .12 * Math.sin(u * Math.PI)); } }));
    c.vai(.3, .95, k => { for (const q of L) q.a1 = suave(k); }); c.vai(2.8, F, k => { for (const q of L) q.alfa = 1 - k; });
      for (const [i, Q] of [[0, c.A], [1, c.B]]) halo(c, .2, 2.9, Q, { cor: i ? cor : OURO, luz: .9, ataque: .15, pulso: 3 });
    c.em(.95, () => { const w = m.clone(); E.onda(w, { f: .03, raio: .7 }); c.graos(K.faisca(cor), 50, bola(w, .05, 2.8)); c.graos(K.po(OURO), 40, bola(w, .05, 1.8)); });
      c.em(.94, () => { c.luzinha(.95, .7, 'raios', { p: m.clone(), larg: [.4, 1.4], c1: cor, c2: CLARO, luz: 1.4, e: [6, 2.4, .1] }); });
    const g = (GR[S[3]] || GR.po)(cor), sobe = 'po brasa sombra'.includes(S[3]);
      c.jorra(.5, 2.8, g, S[3] === 'sombra' ? 16 : 46, q => { pinta(q, tm.copy(p).addScaledVector(x, pm(1.7)).addScaledVector(y, sobe ? pm(1.3) : rr(.8, 1.9)).addScaledVector(cam.frente,
      rr(0, 1.1))); q.vx = pm(.3); q.vz = pm(.3); q.vy = sobe ? .3 : -.2; });
  } });

  // ================================================================ o conjunto: estrelas que se ligam num desenho, e o desenho vira ouro
  const CJ = E.CENAS_DO_CONJUNTO = { fundacao: ['lobo', '#ffc24a', 3], eneida: ['chama', '#ff9a5a', 3], irmaos: ['raio3', '#9cc8ff', 3], volta: ['barca', '#8fd0e0', 3],
    familia: ['barca', '#ffd45a', 4], tribunal: ['balanca', '#ffe2a0', 3], filhosdeloki: ['serpente', '#9cffb0', 3], valhala: ['taca', '#ffc24a', 3], criadores: ['serpente', '#6affc0', 3],
    soldados: ['espada', '#d8c0a0', 3], cedros: ['arvore', '#a8e07a', 3], segredo: ['estrela', '#c5a8ff', 3] };
  def('conjunto', { dura: 2.6, contato: 1, faz(c, o) {
    const S = CJ[o.chave || o.nome] || ['coroa', '#ffc24a', 3], cor = c3(S[1]), n = (o.ids && o.ids.length) || S[2],
      p = (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .5).addScaledVector(cam.cima, .35), R = .95, P = []; c.escurece(.55, .4);
    for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + i / n * TAU + Math.PI; P.push(p.clone().addScaledVector(cam.lado, Math.cos(a) * R).addScaledVector(cam.cima, Math.sin(a) * R));
      } P.forEach((q, i) => { const t = .08 + i * .16; c.em(t, () => { const d = c.cartao('disco', { p: q, larg: .3, c1: cor, c2: CLARO, luz: 1.1, e: [16, .35, E.MOTIVO[c.povo]] }),
      e = c.cartao('brilho', { p: q, larg: .34, c1: cor, c2: CLARO, luz: 1.4 }); c.vai(t, t + .3, k => { d.larg = .34 * mola(k); }); c.vai(2.1, 2.6, k => { d.alfa = e.alfa = 1 - k; });
      c.graos(K.faisca(cor), 14, bola(q, .04, 1.6)); }); });
    const F = c.fita({ tipo: 'luz', pts: P.concat([P[0]]), nitido: 1, larg: .05, cor, luz: 1.3, a1: 0 }); c.vai(.3, 1, k => { F.a1 = suave(k); }); c.vai(2.1, 2.6, k => { F.alfa = 1 - k; });
      const s = c.sinal(S[0] === 'raio3' ? E.sinal('estrela') : E.sinal(S[0]), { p, esc: .52, cor, larg: .055 }); c.vai(.6, 1.05, k => { s.k = suave(k); });
      c.vai(1.05, 1.4, k => { s.esc = .52 * (1 + .12 * vaiVolta(k)); }); c.vai(2.1, 2.6, k => { s.alfa = 1 - k; });
    c.em(1, () => { c.clarao(cor, .3, .4); c.treme(.35, .3); E.onda(p, { f: .035, raio: .9 }); c.graos(K.faisca(cor), 90, bola(p, .4, 3.4)); petalas(c, 90, bola(p, .4, 3));
      c.graos(GR.ouro(), 70, bola(p, .4, 2.6)); c.escurece(.2, .6); }); c.anel(1, p, { olho: 1, larg: 2.4, cor });
      c.luzinha(1, 1.4, 'raios', { p, larg: [1, 2.1], c1: cor, c2: CLARO, luz: 1, e: [8, 1.8, .15], perto: -.1, ataque: .1 }); c.em(2.1, () => c.escurece(0, .5));
  } });

  // ================================================================ o dobro: um selo cai do alto e a mesa bate
  def('dobra', { dura: 1.5, contato: .42, faz(c) {
    const p = (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .15), n = T.prende(Math.round(Math.log2(Math.max(2, c.f))), 1, 5),
      v = [1, 0].map(i => c.cartao('disco', { p: p.clone(), x: X, y: Z, larg: .9, c1: i ? c3('#ff7a2a') : OURO, c2: i ? c3('#ffc27a') : c3('#ffe2a0'), luz: .72, e: [i ? 32 : 20, .35, 4], alfa: 0 }));
      c.vai(0, .42, k => { v.forEach((d, i) => { d.p.y = p.y + 3 * (1 - entra(k)) + i * .1; d.alfa = Math.min(1, k * 3); d.rot = (1 - k) * (i ? -3 : 3); d.larg = 1.05; }); });
    c.em(.42, () => { c.treme(.8, .45); c.clarao(c3('#ffb04a'), .35, .25); E.onda(p, { f: .05, raio: 1, dura: .7 }); c.graos(K.faisca(OURO), 80, leque(p, U, 1.5, [1.5, 4.6], .5));
      c.marca('rachas', { p: p.clone().setY(E.chao + .008), x: X, y: Z, larg: 1.9, alfa: .9, c1: c3('#ff8a2a'), c2: CLARO, luz: 1.2, soma: .6, e: [1.2], dura: 1.3 });
      c.graos(K.poeira(c3('#c9a878'), { t: [.012, .035], alfa: .9, g: 5, vida: [.3, .6] }), 110, q => { q.x = p.x + pm(2.2); q.z = p.z + pm(2.6); q.y = E.chao + .02; q.vy = rr(.8, 2.2); });
      c.graos(K.poeira(c3('#c9a878')), 26, q => { const a = r() * TAU, w = rr(1.4, 3); q.x = p.x + Math.cos(a) * .9; q.z = p.z + Math.sin(a) * .9; q.y = E.chao + .06; q.vx = Math.cos(a) * w;
      q.vz = Math.sin(a) * w; }); });
    c.anel(.42, p, { x: X, y: Z, larg: 2.4, cor: OURO }); c.anel(.54, p, { x: X, y: Z, larg: 2, cor: c3('#ff7a2a') });
      c.vai(.42, .75, k => { const e = mola(k); v[0].larg = mix(1.05, .72, e); v[1].larg = mix(1.05, 1.35, e); });
      c.vai(1, 1.5, k => v.forEach((d, i) => { d.alfa = 1 - k; d.larg *= 1.004; d.rot += .01 * (i ? 1 : -1); }));
    for (let i = 0; i < n; i++) { const a = -Math.PI / 2 + (i - (n - 1) / 2) * .5;
      c.em(.5 + i * .07, () => { const q = c.cartao('chama', { p: tm.set(p.x + Math.cos(a) * 1.02, p.y, p.z - Math.sin(a) * 1.02).clone(), pe: 1, larg: .14, alto: 2.1, c1: c3('#ff8a2a'),
      c2: c3('#c9290a'), luz: 1.05, e: [1.3] }); c.vai(1.05, 1.5, k => { q.alfa = 1 - k; }); }); }
  } });
  def('destinofinal', { dura: 2.4, contato: 1.3, faz(c) {                   // a tabuleta do destino: três fios vêm do alto, giram juntos, e um é cortado
    const p = c.M.clone().addScaledVector(cam.frente, .3), cor = [c3('#fff1cf'), c3('#ffc24a'), c3('#ff5a6a')], al = c.ceu(p, 2.6, .2),
      f = cor.map((q, i) => c.fita({ tipo: 'risco', nitido: 1, n: 50, cor: q, luz: 1.25, larg: .115, a1: 0,
      fn: (u, t, o) => { const a = u * 12 + i * TAU / 3 - t * 3, w = .16 * Math.sin(Math.min(1, u * 1.2) * Math.PI);
      o.copy(al).lerp(p, u).addScaledVector(cam.lado, Math.cos(a) * w + (i - 1) * .5 * (1 - u)).addScaledVector(cam.frente, Math.sin(a) * w); } })); c.escurece(.65, .5);
      c.vai(0, 1, k => f.forEach(q => { q.a1 = suave(k); }));
    // o nó onde os três se encontram: aperta, e é ali que a lâmina passa
    const no = c.poe(E.peca('no-ouro', { aura: OURO, solido: 1, brilho: .5, k: 0 })); no.position.copy(p); no.scale.setScalar(.24); c.vai(.55, 1.05, k => { no.material.k = 1.1 * suave(k); no.rotation.set(k * 2, k * 5, 0); no.scale.setScalar(.34 - .10 * suave(k)); });
      c.vai(1.3, 1.6, k => { no.material.k = 1.1 * (1 - k); no.position.copy(p).addScaledVector(cam.cima, -.5 * k * k); });
    c.em(1.24, () => { const k1 = c.cartao('corte', { p, larg: .9, c1: CLARO, c2: CLARO, luz: 2, e: [.35], x: cam.lado.clone().addScaledVector(cam.cima, .3).normalize(),
      y: cam.cima.clone().addScaledVector(cam.lado, -.3).normalize() }); c.vai(1.24, 1.5, k => { k1.k = k; }); });
      c.em(1.3, () => { c.graos(K.faisca(CLARO), 50, bola(p, .05, 2.8)); c.treme(.4, .3); E.onda(p, { f: .03, raio: .7 }); c.escurece(0, .7); });
      c.vai(1.3, 1.9, k => f.forEach(q => { q.a1 = 1 - suave(k); q.alfa = 1 - k * k; })); c.anel(1.3, p, { olho: 1, larg: 1.8, cor: CLARO });
      c.luzinha(1.3, .9, 'raios', { p, larg: [.6, 1.8], c1: c3('#c5a8ff'), c2: CLARO, luz: 1.1, e: [7, 2, .1] });
  } });
  def('acende', { dura: 1.15, contato: .45, faz(c, o) {                     // a chama do braseiro salta para a tabuleta, corre a borda dela
    const longe = !c.A.obj, L = c.B, z = L.esc, cor = c3('#ff9a3a');
      if (longe) { const a = c.A.p.clone(), za = E.longe(a), f = c.cartao('chama', { p: a.clone(), pe: .7, larg: .14 * za, alto: 1.9, c1: cor, c2: c3('#d2360a'), luz: 1.6, e: [1.7] }),
      an = a.clone(), v = new V3(); c.vai(0, .45, k => { const e = suave(k), w = mix(za, z, e); f.p.copy(a).lerp(L.em(0, -.6, .05), e).addScaledVector(cam.cima, .35 * w * vaiVolta(k));
      v.copy(f.p).sub(an); an.copy(f.p); f.larg = .14 * w; f.eixo = cam.cima.clone().multiplyScalar(.5).addScaledVector(v, -16 / Math.max(w, .2));
      if (r() < .8) c.graos(K.brasa({ t: [.012, .03], vida: [.25, .5] }), 2, bola(f.p.clone(), .04 * w, .4 * w)); }); c.em(.45, () => { f.morto = 1; }); }
    const t0 = longe ? .42 : .02; if (L.obj) { for (const s of [1, -1]) for (let i = 0; i < 9; i++) { const u = .104 + s * (i + .5) / 18, t = t0 + i * .03;
      c.em(t, () => { const p = L.naBorda(u, .03, new V3()).clone(),
      q = c.cartao('chama', { p, pe: .85, larg: .11 * z, alto: 1.8, c1: cor, c2: c3('#d2360a'), luz: 1.5, e: [1.6 + r() * .4], alfa: 0 });
      c.vai(t, t + .55, k => { q.p.copy(L.naBorda(u, .03, tn)); q.alfa = Math.min(1, k * 5) * (1 - Math.max(0, k - .5) * 2); q.alto = 1.2 + 1.2 * vaiVolta(k); }); });
      } halo(c, t0, .75, L, { cor, luz: 1.5, grosso: .13 }); c.jorra(t0, t0 + .4, K.brasa({ g: -1.6, t: [.014, .035] }), 150, p => { daBorda(L, .3 * z, .7 * z)(p); });
      } else { c.luzinha(t0, .5, 'brilho', { p: L.p, larg: [.5 * z, 1.1 * z], c1: cor, c2: CLARO, luz: 1.4 }); c.em(t0, () => c.graos(K.brasa({ g: -1 }), 40, bola(L.p, .3 * z, 1 * z))); }
  } });

  // ================================================================ os seis milagres
  const erguida = t => { if (!t || !t.obj || !t.obj.parent) return false; return !new E.Lugar(t).deitada; };
  const inicio = (c, cor) => { if ((c.o.tabuletas || []).some(erguida)) E.frente = c;
    c.escurece(.7, .4); c.em(1.9, () => c.escurece(0, .6)); return { p: (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .05), cor }; };
  const grandeSinal = (c, nome, p, esc, t, d, o) => { const s = c.sinal(E.sinal(nome), Object.assign({ p, esc, luz: 1.5, larg: .05, junto: .4 }, o)); c.vai(t, t + d, k => { s.k = suave(k); });
    c.vai(1.95, 2.5, k => { s.alfa = 1 - k; }); return s; };
  def('milagre-romano', { dura: 2.5, contato: 1.3, faz(c) {                 // o Triunfo: um arco de mármore de luz, os estandartes, a coroa que desce, as rosas
    const { p } = inicio(c), y = cam.cima, x = cam.lado, b = E.cabe(p, 1.72), V = [], mk = (n, o) => { const m = c.poe(E.peca(n, Object.assign({ aura: OURO, solido: 1, brilho: .3, k: 0 }, o)));
      V.push(m); return m; };
    // (o arco é de mármore, inteiro, atrás do altar: cresce da mesa, com a sua sombra)
    const ar = mk('arco-triunfo', { brilho: .10, k: 1.1 }), so = c.cartao('sombra', { p: b, larg: 1.5, alto: .5, soma: 0, c1: c3('#080402'), c2: c3('#080402'), alfa: 0, perto: -.1 }); ar.quaternion.setFromUnitVectors(U, y); ar.rotateX(.10); E.atras(ar);
    c.vai(.05, .62, k => { const e = mola(k); ar.scale.set(.98, .98 * Math.max(.02, e), .98); ar.position.copy(b).addScaledVector(cam.frente, -.55).addScaledVector(y, .42); so.alfa = .6 * Math.min(1, k * 2); so.p.copy(b).addScaledVector(y, .02); }); c.em(.40, () => { c.treme(.3, .3); c.graos(K.poeira(c3('#d8c8a8')), 40, bola(b, 1.0, 1.2)); });
    c.vai(1.95, 2.5, k => { so.alfa = .6 * (1 - k); });
    for (const l of [-1, 1]) { const t = .55, pn = E.atras(c.poe(E.bandeira(c3('#a5161c'), OURO))); pn.quaternion.copy(daTela());
      pn.position.copy(b).addScaledVector(x, l * .73).addScaledVector(y, 1.26).addScaledVector(cam.frente, -.22); pn.scale.setScalar(.50);
      c.vai(t, t + .4, k => { pn.material.uniforms.uK.value = mola(k); }); c.vai(1.95, 2.4, k => { pn.material.uniforms.uAl.value = 1 - k; }); }
    const co = mk('coroa-luz'); co.scale.setScalar(1.25); c.vai(.7, 1.3, k => { co.material.k = 1.1 * Math.min(1, k * 2);
      co.position.copy(b).addScaledVector(y, .42 + 1.3 * (1 - suave(k))).addScaledVector(cam.frente, .35); co.rotation.y = k * 5; }); c.sempre((t, dt) => { if (t > 1.3) co.rotation.y += dt * 1.2; });
      fundoDe(c, .3, 2.4, 'raios', { larg: 2.4, e: [9, 1.7, .3] });
    c.em(1.3, () => { c.clarao(OURO, .4, .4); c.treme(.4, .3); c.graos(K.faisca(OURO), 80, bola(co.position.clone(), .2, 3)); });
      c.anel(1.3, b.clone().addScaledVector(y, .5), { olho: 1, larg: 1.9, cor: OURO }); chuva(c, .5, 2.1, K.petala(8, '#c2182e'), 60); chuva(c, .5, 2.1, K.petala(10, '#d8b04a'), 26);
      chuva(c, 1.2, 2.1, GR.ouro(), 60); c.vai(1.95, 2.5, k => V.forEach(m => { m.material.k = 1.1 * (1 - k); }));
  } });
  def('milagre-grego', { dura: 2.5, contato: 1.3, faz(c) {                  // o Oráculo: a trípode fumega, a serpente sobe na fumaça, e um olho se abre no meio dela
    const p = E.cabe(inicio(c).p, 1.7), cor = c3('#7fe0d0'), o0 = p.clone().addScaledVector(cam.cima, .98).addScaledVector(cam.frente, .3);
      c.jorra(0, 1.9, K.fumaca(c3('#7f9aa0'), { t: [.25, .5], alfa: .34, g: -1.2, vida: [.8, 1.5], onda: 1.4 }), 46, q => { bola(p, .3, .4)(q); q.vy = 1; });
      for (let i = 0; i < 4; i++) { const f = c.fita({ tipo: 'fumaca', n: 34, cor: c3(i % 2 ? '#9fb8b8' : '#5f8a90'), larg: (u, s) => .06 + .26 * Math.sin(s * Math.PI * .8), a1: 0, alfa: .55,
      alfaU: u => Math.min(1, u * 6) * Math.pow(1 - u, 1.3), fn: (u, t, q) => { const a = u * 5 + i * 1.57 + t * 1.2;
      q.copy(p).addScaledVector(cam.cima, u * 2.1).addScaledVector(cam.lado, Math.sin(a) * (.12 + .7 * u)).addScaledVector(cam.frente, Math.cos(a) * .3 * u); } });
      c.vai(.05 + i * .05, .8, k => { f.a1 = suave(k); }); c.vai(1.9, 2.5, k => { f.alfa = .55 * (1 - k); }); }
    const sp = c.fita({ tipo: 'risco', n: 80, cor: c3('#ffb83a'), luz: 1.35, larg: u => .1 * Math.min(1, (1.02 - u) * 5) * Math.min(1, .25 + u * 3), a1: 0,
      fn: (u, t, q) => { const a = u * 13 - t * 1.5; q.copy(p).addScaledVector(cam.cima, u * 1.75).addScaledVector(cam.lado, Math.sin(a) * (.5 - .2 * u)).addScaledVector(cam.frente,
      .25 + Math.cos(a) * .3); } }); c.vai(.2, 1.05, k => { sp.a1 = suave(k); }); c.vai(1.95, 2.45, k => { sp.a0 = k; sp.alfa = 1 - k; });
    const e = c.cartao('olho', { p: o0, larg: .75, alto: .62, soma: 0, c1: cor, c2: CLARO, luz: 1.1, e: [0, 0, 0] }); c.vai(1.02, 1.3, k => { e.e[0] = mola(k); });
      c.vai(1.35, 1.9, k => { e.e[1] = .7 * Math.sin(k * TAU); }); c.vai(1.95, 2.2, k => { e.e[0] = 1 - k; }); c.vai(2.15, 2.25, k => { e.alfa = 1 - k; });
      c.luzinha(1.05, 1.2, 'raios', { p: o0, larg: [.8, 1.8], c1: cor, c2: CLARO, luz: 1.1, e: [8, 1.9, .1], perto: -.1 });
      c.em(1.3, () => { c.clarao(cor, .35, .4); c.graos(K.po(cor), 80, bola(o0, .3, 2.6)); c.treme(.25, .3); }); c.anel(1.3, o0, { olho: 1, larg: 1.8, cor });
      chuva(c, .6, 2, K.petala(11, '#a9b86a'), 34); fundoDe(c, .1, 2.4, 'disco', { larg: 1.5, c1: cor, luz: .7, e: [30, .3, 1] });
  } });
  // o papiro do Livro: a trama das fibras, os dois rolos nas pontas, a beira queimada do tempo
  const papiro = () => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(2.3, 1.24, 1, 1), E.material({ depthWrite: true, uniforms: E.U({ uK: { value: .04 }, uAl: { value: 0 }, uB: { value: 0 } }, 'uSol'), vertexShader: `
uniform float uK;
varying vec2 vQ;
void main() {
  vQ = uv * 2. - 1.;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position.x * uK, position.yz, 1.);
}
`, fragmentShader: `
uniform float uK;
uniform float uAl;
uniform float uB;
varying vec2 vQ;
${E.GLSL_RUIDO}
${E.GLSL_SAI}
void main() {
  vec2 p = vec2(vQ.x * uK * 1.85, vQ.y);
  float fb = rui(vec2(p.x * .15, p.y * 5.)).x * .5 + rui(vec2(p.x * 7., p.y * .12)).y * .5;
  vec3 ma = rui(p * .35);
  float da = (1. - abs(vQ.x)) * uK * 1.85;
  float rolo = smoothstep(.13, .125, da), ci = clamp(1. - abs(da - .062) / .064, 0., 1.);
  float be = abs(vQ.y) + (rui(vec2(p.x * 1.4, .3)).x - .5) * .09;
  if (be > .93 && rolo < .5) discard;
  vec3 c = mix(vec3(.5, .29, .11), vec3(.9, .62, .28), fb * .8 + ma.x * .35);
  c *= mix(.55, 1., smoothstep(.95, .74, be)) * mix(.5, 1., smoothstep(.1, .34, da));
  float fr = step(.8, abs(vQ.y)) * step(abs(vQ.y), .83) * step(.2, da);
  c = mix(c, vec3(.12, .09, .05), fr * .8);
  c = mix(c, vec3(.62, .42, .2) * (.25 + 1.1 * sqrt(ci)), rolo);
  c += vec3(1., .62, .2) * uB * (.35 + .5 * ma.y);
  gl_FragColor = sai(c * .8, uAl, 0.);
}
` })); m.userData.minha = 1; m.renderOrder = 1020; m.frustumCulled = false; m.onBeforeRender = E.vePano; return m;
  };
  def('milagre-egipcio', { dura: 2.5, contato: 1.3, faz(c) {                // o Livro da Volta: o papiro se abre em luz, a barca atravessa, e as almas de asa sobem
    const y = cam.cima, x = cam.lado, p = E.cabe(inicio(c).p, 1.62), o0 = p.clone().addScaledVector(y, .8).addScaledVector(cam.frente, .1), pp = c.poe(papiro()), pu = pp.material.uniforms;
    pp.position.copy(o0).addScaledVector(cam.frente, -.05); pp.quaternion.copy(daTela()); c.vai(0, .55, k => { pu.uK.value = Math.max(.04, suave(k)); pu.uAl.value = Math.min(1, k * 4); });
    const G = ['wedjat', 'pata3', 'onda', 'balanca', 'sol', 'mao', 'serpente', 'anfora'];
      G.forEach((g, i) => { const t = .4 + i * .07, q = c.sinal(E.sinal(g),
      { p: o0.clone().addScaledVector(x, -.83 + (i % 4) * .555).addScaledVector(y, i < 4 ? .33 : -.33).addScaledVector(cam.frente, .03), esc: .19, cor: i % 3 ? c3('#123c52') : c3('#8a1f10'), luz: 1.2,
        larg: .11, tipo: 'sombra' }); c.vai(t, t + .3, k => { q.k = k; });
      c.vai(1.3, 1.6, k => { q.fitas.forEach(w => { w.f.cor = OURO; w.f.luz = 2; }); pu.uB.value = vaiVolta(k); q.p.addScaledVector(U, .012); q.alfa = 1 - k; }); });
    const b = c.poe(E.peca('barca', { aura: OURO, solido: .9, brilho: 1, k: 1.1 })); b.scale.setScalar(1.35);
      c.vai(.45, 1.95, (k, t) => { b.position.copy(o0).addScaledVector(x, mix(-1.7, 1.7, k)).addScaledVector(y, -.72 + .03 * Math.sin(t * 6)).addScaledVector(cam.frente, .3);
      b.quaternion.copy(daTela()); b.rotateZ(.05 * Math.sin(t * 5)); b.rotateY(-.25); b.material.k = 1.1 * Math.min(1, Math.min(k, 1 - k) * 7);
      if (r() < .7) c.graos(K.gota(c3('#7ad0ff')), 2, bola(b.position.clone().addScaledVector(y, -.12), .2, .7)); });
    c.em(1.3, () => { c.clarao(OURO, .4, .4); c.graos(K.po(OURO), 110, p2 => { pinta(p2, tm.copy(o0).addScaledVector(x, pm(1.1)).addScaledVector(y, pm(.6))); p2.vy = rr(.4, 1.6); }); });
      for (let i = 0; i < 7; i++) c.em(1.25 + i * .05, () => c.graos(E.receita({ s: 27, t: [.16, .24], vida: [1, 1.2], cor: [c3('#fff1cf', 1.2), OURO, OURO], soma: .7, g: -1.6, onda: .7, gira: 0 }),
      1, q => { pinta(q, tm.copy(o0).addScaledVector(x, -.9 + i * .3)); q.vy = 1; q.vx = pm(.4); })); c.anel(1.3, o0, { olho: 1, larg: 1.8, cor: OURO });
      fundoDe(c, .2, 2.4, 'ondas', { larg: 2.1, c1: c3('#1f6a8a'), c2: c3('#9fe8ff'), luz: .8 });
      c.vai(1.95, 2.5, k => { pu.uK.value = 1 - .96 * suave(k); pu.uAl.value = Math.min(1, (1 - k) * 3); }); chuva(c, .6, 2, K.petala(23, '#7ab8e8', { t: [.09, .15] }), 22);
  } });
  def('milagre-nordico', { dura: 2.5, contato: 1.3, faz(c) {                // o Crepúsculo: neva, o sol sobe vermelho, e a boca do lobo se fecha nele
    const y = cam.cima, p = E.cabe(inicio(c).p, 1.95), o0 = p.clone().addScaledVector(y, .8).addScaledVector(cam.frente, .1),
      sol = c.cartao('sol', { p: o0.clone().addScaledVector(y, -1), larg: .8, soma: .12, c1: c3('#ff6a2a'), c2: c3('#ffd08a'), luz: 1, e: [.46, 1], alfa: 0 });
      c.vai(0, .75, k => { sol.alfa = Math.min(1, k * 2); sol.p.copy(o0).addScaledVector(y, -1 * (1 - sai(k))); });
    const jaw = ['maxila-nordico', 'maxila-nordico-b'].map(n => c.poe(E.peca(n, { aura: c3('#7fb0ff'), solido: 1, brilho: .16, k: 0 }))), X1 = new THREE.Vector3(1, 0, 0), q0 = new THREE.Quaternion(), qg = new THREE.Quaternion();
      const lobo = (ab, es, k) => jaw.forEach((m, i) => { const s = i ? -1 : 1; m.material.k = 1.1 * k; m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(cam.lado, cam.cima, cam.frente)).multiply(q0.setFromAxisAngle(X1, .20 - s * .50 * ab));
        if (i) m.quaternion.multiply(qg.setFromAxisAngle(new THREE.Vector3(0, 0, 1), Math.PI)); m.position.copy(o0).addScaledVector(cam.frente, -.35).addScaledVector(y, .06 + s * (.05 + .34 * ab) * es); m.scale.set(es * 1.05, es, es); });
      c.vai(.55, .95, k => lobo(sai(k) * 1.1, mix(.9, 1.62, mola(k)), Math.min(1, k * 3))); c.vai(.95, 1.18, k => lobo(1.1 + .1 * k, 1.62, 1)); c.vai(1.18, 1.3, k => { lobo(1.2 * (1 - entra(k)), 1.62, 1); sol.larg = .8 * (1 - .4 * k); });
      c.em(1.3, () => { sol.alfa = 0; c.treme(.8, .5); c.clarao(c3('#ff5a2a'), .4, .25); E.onda(o0, { f: -.05, raio: .8 }); c.graos(K.brasa(), 130, bola(o0, .3, 3.4));
      c.graos(K.faisca(c3('#ff8a3a')), 60, bola(o0, .2, 4)); c.escurece(.9, .12); }); c.vai(1.34, 1.6, k => lobo(.10 * vaiVolta(k), 1.62, 1)); c.vai(1.75, 2.1, k => lobo(0, 1.62 * (1 - .12 * k), 1 - k));
    chuva(c, 0, 2.2, GR.neve(), 110);
      c.anel(1.3, o0, { olho: 1, larg: 1.9, cor: c3('#ff6a3a') });
      for (let i = 0; i < 5; i++) c.raio(.75 + i * .12, c.ceu(p, 2.6, .1).addScaledVector(cam.lado, pm(1.3)), p.clone().add(tm.set(pm(1.4), 0, pm(1))).clone(),
      { cor: c3('#8fb8ff'), larg: .09, vezes: 2, dura: .14, galhos: 3 }); c.jorra(1.3, 2.1, K.cinza(), 60, q => { bola(o0, .5, .8)(q); });
      fundoDe(c, .1, 2.3, 'geada', { larg: 1.9, c1: c3('#4f86c8'), c2: c3('#bcd8f4'), luz: .32, e: [.92, .5] });
  } });
  def('milagre-asteca', { dura: 2.5, contato: 1.3, faz(c) {                 // o Quinto Sol: um disco de pedra gravado gira, se acende por dentro e nasce, com plumas em raio e flores
    const y = cam.cima, p = E.cabe(inicio(c).p, 1.9), o0 = p.clone().addScaledVector(y, .85).addScaledVector(cam.frente, .1),
      D = [[1.02, 52], [.72, 36], [.42, 16]].map(([l, n], i) => c.cartao('disco', { p: o0, x: cam.lado, y, larg: .1, c1: [c3('#ff7a2a'), c3('#2fd0b0'), OURO][i], c2: CLARO, luz: .95, e: [n, .3, 4],
      perto: i * .03 })); c.vai(0, .7, k => D.forEach((d, i) => { d.larg = [1.02, .72, .42][i] * mola(Math.min(1, k * 1.3)); }));
      c.sempre((t, dt) => D.forEach((d, i) => { d.rot += dt * (t < 1.3 ? .5 + t : .4) * (i % 2 ? -1 : 1); }));
    const sol = c.cartao('sol', { p: o0, larg: .2, soma: .5, c1: c3('#ff6a1a'), c2: c3('#ffd86a'), luz: .9, e: [.44, 1], alfa: 0, perto: -.05 });
      c.vai(.6, 1.3, k => { sol.alfa = k; sol.larg = mix(.3, 1.35, suave(k)); }); const F = [];
      for (let i = 0; i < 20; i++) { const a = i / 20 * TAU, co = c3(['#1fae7a', '#2fd0b0', '#c2182e', '#1f7ac2'][i % 4]);
      F.push(c.fita({ tipo: 'seda', n: 12, cor: co, luz: 1.35, a1: 0, larg: (u, s) => .13 * Math.sin(Math.min(1, s) * Math.PI) + .01, fn: (u, t, q) => { const w = a + .16 * Math.sin(t * 3 + i) * u;
      q.copy(o0).addScaledVector(cam.lado, Math.cos(w) * (.95 + u * .75)).addScaledVector(y, Math.sin(w) * (.95 + u * .75)).addScaledVector(cam.frente, -.1 + .12 * u); } }));
      } c.vai(.75, 1.25, k => F.forEach(f => { f.a1 = sai(k); }));
    c.em(1.3, () => { c.clarao(c3('#ff9a3a'), .45, .4); c.treme(.45, .4); E.onda(o0, { f: .045, raio: 1 }); c.graos(K.brasa(), 110, bola(o0, .5, 3));
      c.graos(K.petala(24, '#ff9a1a', { t: [.1, .18] }), 60, bola(o0, .5, 3.4)); }); c.anel(1.3, o0, { olho: 1, larg: 1.8, cor: c3('#ffa03a') });
      c.luzinha(1.15, 1.3, 'raios', { p: o0, larg: [1.2, 2.2], c1: c3('#ff9a3a'), c2: CLARO, luz: .9, e: [9, 1.7, .4], perto: -.2, ataque: .15 });
      chuva(c, .4, 2.1, K.petala(24, '#ff9a1a', { t: [.09, .16] }), 46);
      c.vai(1.95, 2.5, k => { D.forEach(d => { d.alfa = 1 - k; }); sol.alfa = 1 - k; F.forEach(f => { f.alfa = 1 - k; f.a0 = k; }); });
  } });
  def('milagre-classico', { dura: 2.5, contato: 1.3, faz(c) {               // as Tábuas do Destino: sete tábuas de barro sobem em roda, as marcas se acendem, o vento da tempestade as gira
    const y = cam.cima, p = E.cabe(inicio(c).p, 1.6), o0 = p.clone().addScaledVector(y, .7).addScaledVector(cam.frente, .2), V = [], cor = c3('#7ad0e8'), M = [];
      for (let i = 0; i < 7; i++) { const m = c.poe(E.peca('sacrificada', { aura: i % 2 ? cor : OURO, solido: 1, brilho: .22, k: 0, cor: ['#8a5630', '#7a4a2a', '#96643c'][i % 3], pad: 0 }));
      m.scale.set(.36, .36, .5); V.push(m); const s = c.sinal(CUNHAS(i), { p: o0, esc: .13, cor: i % 2 ? cor : OURO, luz: 1.4, larg: .06, junto: .2 }); M.push(s);
      c.vai(.5 + i * .05, 1 + i * .05, k => { s.k = k; }); c.vai(1.95, 2.45, k => { s.alfa = 1 - k; }); }
    c.sempre(t => { const g = t < 1.3 ? t * t * 1.6 : 2.7 + (t - 1.3) * .8, R = 1.02 - .25 * Math.exp(-Math.pow((t - 1.3) * 5, 2));
      V.forEach((m, i) => { const a = i / 7 * TAU + g, h = suave(T.prende(t / .6 - i * .06, 0, 1));
      m.position.copy(o0).addScaledVector(cam.lado, Math.cos(a) * R).addScaledVector(y, Math.sin(a) * R * .8 - 1.1 * (1 - h)).addScaledVector(cam.frente, .25 * Math.sin(a * 2));
      m.quaternion.copy(daTela()); m.rotateZ(.12 * Math.sin(t * 3 + i)); m.rotateY(.3 * Math.sin(t * 2 + i * 2)); m.material.k = 1.1 * h * (t > 1.95 ? Math.max(0, 1 - (t - 1.95) / .5) : 1);
      const s = M[i]; s.x.set(1, 0, 0).applyQuaternion(m.quaternion); s.y.set(0, 1, 0).applyQuaternion(m.quaternion); s.p.copy(m.position).add(tm.set(0, 0, .035).applyQuaternion(m.quaternion)); });
      });
    const e = c.cartao('redemoinho', { p: o0, x: cam.lado, y, larg: .2, soma: .8, c1: c3('#2a6a9a'), c2: cor, luz: .8, e: [2.4, 5, .25], perto: -.25 });
      c.vai(.2, 1.1, k => { e.larg = mix(.3, 1.55, suave(k)); }); c.vai(1.9, 2.5, k => { e.alfa = 1 - k; }); const s = grandeSinal(c, 'estrela', o0, .4, .85, .4, { cor: OURO });
      c.vai(1.3, 2.4, k => { s.rot = k * .5; }); c.em(1.3, () => { c.clarao(cor, .4, .35); c.treme(.4, .3); E.onda(o0, { f: .04, raio: .9 }); c.graos(K.faisca(OURO), 70, bola(o0, .3, 3.2));
      c.graos(E.receita({ s: 26, t: [.05, .1], vida: [.7, 1.3], cor: [CLARO, OURO, c3('#c08a58')], soma: .5, g: .6, ar: 1.4, gira: 3 }), 60, bola(o0, .4, 2.6)); });
      c.anel(1.3, o0, { olho: 1, larg: 1.8, cor }); for (let i = 0; i < 3; i++) c.raio(.9 + i * .16, o0.clone().addScaledVector(y, 1.5).addScaledVector(cam.lado, pm(1.2)),
      () => V[(i * 3) % 7].position, { cor, larg: .1, vezes: 2, dura: .16, galhos: 3 });
  } });
  const CUNHAS = i => { const L = []; for (let l = 0; l < 4; l++) for (let j = 0; j < 3; j++) { const x = -.62 + j * .62, y = .9 - l * .6, v = (i * 7 + l * 3 + j * 5) % 4;
    L.push(v === 0 ? [[x - .16, y], [x + .2, y]] : v === 1 ? [[x, y + .2], [x, y - .2]] : v === 2 ? [[x - .14, y + .16], [x + .12, y], [x - .14, y - .16]] : [[x - .14, y + .1], [x + .16, y + .1],
    [x + .02, y - .2]]); } return L; };

  // ================================================================ a vitória: a sala se enche de ouro; e o fim engraçado, o cortejo das formigas
  // a tabuleta que decidiu se levanta do altar: uma poça de ouro, um feixe macio, e o pó que sobe com ela
  def('levanta', { dura: 3.4, contato: .5, faz(c) {
    const L = c.A, p = (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .02), P = c.cartao('brilho', { p, x: X, y: Z, larg: 1.1, c1: OURO, c2: CLARO, luz: .7, alfa: 0 }),
      q = c.cartao('raios', { p: L.em(0, 0, -.12), x: L.x, y: L.y, larg: 1, c1: OURO, c2: CLARO, luz: .55, alfa: 0, e: [9, 1.8, .3] });
    c.sempre(t => { const a = suave(T.prende(t / .7, 0, 1)) * T.prende((3.4 - t) / .8, 0, 1); P.alfa = a * .8; q.p.copy(L.em(0, 0, -.12)); q.x = L.x; q.y = L.y; q.larg = L.esc * 1.25; q.rot = t * .1; q.alfa = a * .8 * T.prende((t - .5) / .8, 0, 1); });
    c.jorra(.05, 1.9, K.po(OURO, { g: -.9, vida: [.5, 1.1], t: [.01, .024] }), 60, q => { const a = r() * TAU, R = rr(.1, .5); q.x = p.x + Math.cos(a) * R; q.z = p.z + Math.sin(a) * R; q.y = p.y + .03; q.vx = q.vz = 0; q.vy = rr(.4, 1.2); });
    // (o ouro sobe pela face: o fio de faíscas vai com ele)
    c.jorra(.7, 1.85, K.faisca(OURO, { t: [.01, .02], vida: [.25, .5] }), 130, (q, i, k) => { pinta(q, L.em(pm(.5), -.72 + 1.44 * k, .06, tm)); q.vx = pm(.25); q.vy = rr(.2, .9); q.vz = pm(.25); });
  } });
  // as oferendas ganhas: cada uma salta do altar, passa pelo louro e pousa nas costas da sua formiga. O relógio é o da mesa (o.agora): um toque salta
  def('trofeus', { dura: 60, contato: .1, faz(c, o) {
    const n = o.chaves.length; if (!n) return; const a = c.B.p.clone(), V = o.chaves.map(k => T.tenta('oferenda', () => T.Oferendas.nova(k)) || new THREE.Group()), foi = V.map(() => 0), o3 = new THREE.Object3D(),
      im = c.poe(new THREE.InstancedMesh(E.pecaGeo('formiga'), E.luzida({ solido: 1, brilho: .8, aura: OURO, k: 1.1, cor: '#ffb060' }), n)), g = V.map((m, i) => c.cartao('brilho', { p: o.lugares[i].clone().setY(E.chao + .012), x: X, y: Z, larg: .3, c1: OURO, c2: CLARO, luz: .5, alfa: 0 }));
    im.frustumCulled = false; im.renderOrder = 1020; im.onBeforeRender = E.vePano; V.forEach(m => { c.poe(m); m.userData.soltaT = 1; m.scale.setScalar(.001); m.visible = false; });
    // (a câmara olha de cima: a coisa se inclina um pouco para trás e se mostra de frente)
    const cai = -.42, esc = n > 5 ? .86 : n > 3 ? 1 : 1.12, tf = n > 5 ? 1.25 : 1.45, m0 = a.clone().setY(E.chao + .32), q = new V3();
    c.sempre(() => { const t = o.agora(), fim = o.sai(), vai = fim ? Math.max(0, t - fim) : 0; for (let i = 0; i < n; i++) {
      const L = o.lugares[i], t0 = o.quando(i), k = T.prende((t - t0) / o.voo, 0, 1), b = T.prende((t - t0 - o.voo) / .3, 0, 1), anda = vai * vai * 1.6 + vai * .5, chega = suave(T.prende((t - t0 + .55) / .5, 0, 1)), lado = L.x < a.x ? -1 : 1;
      // a formiga corre para o seu lugar, espera, dança com o peso, e no fim leva tudo embora
      const dan = t - t0 > o.voo ? Math.abs(Math.sin(t * 5.2 + i * 1.3)) : 0, amassa = Math.sin(Math.PI * b) * (1 - b), x = L.x + lado * (1 - chega) * 1.3 + anda * (L.x < a.x ? -1 : 1), y = E.chao + .03 * dan;
      o3.position.set(x, y, L.z); o3.rotation.set(0, (lado > 0 ? 0 : Math.PI) + (vai || chega < 1 ? (chega < 1 ? Math.PI : 0) : .5 * lado), .10 * Math.sin(t * 5.2 + i)); o3.scale.set(tf, tf * (1 - .4 * amassa), tf).multiplyScalar(chega > 0 ? 1 : .0001); o3.updateMatrix(); im.setMatrixAt(i, o3.matrix);
      const m = V[i]; m.visible = k > 0; if (k > 0) { const e = suave(k), z = o.passa(); q.set(x, y + .10 * (1 - .4 * amassa), L.z - .03); // (a curva passa pelo louro a meio caminho)
        m.position.copy(m0).multiplyScalar((1 - e) * (1 - e)).addScaledVector(z, 2 * e * (1 - e)).addScaledVector(q, e * e); const cres = suave(T.prende(k / .35, 0, 1));
        m.scale.set(esc * (1 + .16 * amassa), esc * (1 - .28 * amassa), esc * (1 + .16 * amassa)).multiplyScalar(Math.max(.01, cres)); m.rotation.set(cai * e, (1 - e) * 5 * lado + .10 * Math.sin(t * 1.4 + i), .05 * Math.sin(t * 5.2 + i) * b); }
      g[i].p.set(x, E.chao + .012, L.z); g[i].alfa = b * .8; g[i].larg = .3 + .5 * amassa;
      if (k >= 1 && !foi[i]) { foi[i] = 1; if (t - t0 < o.voo + .3) c.graos(K.faisca(OURO, { t: [.01, .02] }), 16, leque(q.clone(), U, 1, [.6, 1.9], .05)); } } im.instanceMatrix.needsUpdate = true; });
  } });

  // «Vitória!»: a luz se abre atrás da tabuleta, o ouro chove, as fitas do povo sobem dos dois lados
  def('vitoria', { dura: 8, contato: .7, faz(c, o) {
    const p = (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .02), y = cam.cima, x = cam.lado, D = 8, R = o.retrato ? new E.Lugar(o.retrato) : null, vive = t => suave(T.prende(t / .5, 0, 1)) * T.prende((D - t) / .9, 0, 1);
    c.em(.02, () => { c.clarao(OURO, .4, .6); }); fundoDe(c, .05, D - .1, 'raios', { larg: 2.5, e: [11, 1.6, .25], luz: .34 });
    if (R) { // o halo do povo, atrás dela: os raios macios giram devagar e a roda gravada fica
      const q = c.cartao('raios', { p: R.em(0, 0, -.2), x: R.x, y: R.y, larg: 1, c1: OURO, c2: CLARO, luz: .7, alfa: 0, e: [13, 1.7, .22] }), b = c.cartao('brilho', { p: R.em(0, 0, -.22), x: R.x, y: R.y, larg: 1, c1: OURO, c2: OURO, luz: .34, alfa: 0 }),
        d = c.cartao('disco', { p: R.em(0, 0, -.16), x: R.x, y: R.y, larg: 1, c1: OURO, c2: CLARO, luz: .6, alfa: 0, e: [36, .3, E.MOTIVO[c.povo]] });
      c.sempre(t => { if (R.obj && R.obj.parent) R.le(); const a = vive(t), e = mola(T.prende(t / .7, 0, 1)); for (const [m, l, f] of [[q, 1.75, -.2], [b, 1.5, -.22], [d, 1.02, -.16]]) { m.p.copy(R.em(0, 0, f)); m.x = R.x; m.y = R.y; m.larg = R.esc * l * (.4 + .6 * e); } q.rot = t * .07; d.rot = -t * .05; q.alfa = a; b.alfa = a * .8; d.alfa = a * .7; });
    } else { const dc = fundoDe(c, .2, D - .1, 'disco', { larg: 1.45, luz: .6, e: [36, .3, E.MOTIVO[c.povo]] }); c.sempre(t => { dc.rot = t * .12; }); }
    for (const i of [-1, 1]) { const q = c.cartao('coluna', { p: p.clone().addScaledVector(x, i * .8).add(tm.set(0, 0, -.5)), pe: 1, eixo: y.clone().addScaledVector(x, i * .34).normalize(), larg: .5, alto: 7, c1: OURO, c2: CLARO, luz: .34, alfa: 0, e: [1.6, .2, 1] });
      c.sempre(t => { q.alfa = (.6 + .25 * Math.sin(t * 1.1 + i * 2)) * vive(t); }); }
    // as pétalas do povo saltam dos dois lados e depois só caem; o ouro chove
    c.pal.petalas.forEach(([s, q], i) => { for (const l of [-1, 1]) for (let j = 0; j < 2;
      j++) c.em(.05 + j * 1.1 + i * .08, () => c.graos(K.petala(s, q, { vida: [1.6, 2.8] }), 18,
      leque(p.clone().addScaledVector(x, l * 1.5).addScaledVector(cam.cima, -1), cam.cima.clone().addScaledVector(cam.frente, .7).addScaledVector(x, -l * .55), .5, [2.6, 5.2], .1)));
      chuva(c, .4, 6.6, K.petala(s, q, { vida: [1.8, 3] }), 8, { alto: 2.6 }); }); chuva(c, .05, 6.8, GR.ouro(), 44, { alto: 2.8 });
      chuva(c, .1, 7, K.po(OURO, { g: .12, vida: [1.2, 2.4] }), 24, { alto: 2 });
    // as fitas de seda: nascem curvas, engrossam no meio e somem nas pontas
    for (let i = 0; i < 6; i++) { const l = i % 2 ? 1 : -1, t = .05 + i * .34, q = c3(c.pal.petalas[i % 3][1], 1);
      c.em(t, () => { const a = p.clone().addScaledVector(x, l * rr(1.5, 1.9)).addScaledVector(y, -1.2),
      v = new V3().copy(x).multiplyScalar(-l * rr(.5, 1.2)).addScaledVector(y, rr(2.7, 3.4)).addScaledVector(cam.frente, rr(.1, .5)), fz = r() * 6,
      f = c.fita({ tipo: 'seda', n: 48, cor: q, luz: 1, larg: .085, a1: 0, comp: 3, fn: (u, tt, o2) => { const w = u * 1.35, g = .05 + .10 * u;
      o2.copy(a).addScaledVector(v, w).addScaledVector(y, -1.35 * w * w).addScaledVector(x, g * Math.sin(u * 22 + fz - tt * 4)).addScaledVector(cam.frente, g * Math.cos(u * 22 + fz)); } });
      c.vai(t, t + 2.1, k => { const e = sai(k) * 1.6; f.a1 = Math.min(1, e); f.a0 = Math.max(0, e - .6); f.larg = .085 * suave(Math.min(1, k * 5)); f.alfa = 1 - Math.pow(k, 3); if (k >= 1) f.morto = 1; }); }); }
    if (!o.retrato) cortejo(c, 1.1, 6.6, p.clone().add(tm.set(0, 0, 1.55)).clone());
  } });
  // o cortejo das formigas: uma fila que passa dançando com um grão de ouro na cabeça; a do meio leva a coroa, e a última corre atrás
  const cortejo = (c, a, b, p) => {
    const n = 9, im = c.poe(new THREE.InstancedMesh(E.pecaGeo('formiga'), E.luzida({ solido: 1, brilho: .3, aura: OURO, k: 1.1 }), n)), o3 = new THREE.Object3D(); im.frustumCulled = false;
      im.renderOrder = 1020; im.onBeforeRender = E.vePano; const g = [];
      for (let i = 0; i < n; i++) { if (i === 4) continue; g.push([i, c.cartao('brilho', { p: p.clone(), larg: .1, c1: OURO, c2: CLARO, luz: 1.4 })]);
      } const co = c.poe(E.peca('coroa-luz', { aura: OURO, solido: 1, brilho: .6, k: 1.1 })); co.scale.setScalar(.3);
    c.sempre(t => { const k = (t - a) / (b - a); for (let i = 0; i < n; i++) { let s = k * 5.4 - 2.7 - (i - 4) * .3; if (i === n - 1) s -= .5 * Math.max(0, 1 - k * 1.25);
      const pul = Math.abs(Math.sin(t * 9 + i * .9)), e = i === 4 ? 1.9 : 1.35; o3.position.set(p.x + s, p.y + .09 * pul, p.z + .06 * Math.sin(s * 4));
      o3.rotation.set(0, .14 * Math.sin(t * 9 + i), .22 * Math.sin(t * 9 + i * .9)); o3.scale.setScalar(k > 0 && k < 1 ? e : .0001); o3.updateMatrix(); im.setMatrixAt(i, o3.matrix);
      if (i === 4) { co.visible = k > 0 && k < 1; co.position.copy(o3.position); co.position.y += .27; co.rotation.set(0, t, .15 * Math.sin(t * 9)); } else { const q = g.find(w => w[0] === i)[1];
      q.p.copy(o3.position); q.p.y += .17; q.alfa = k > 0 && k < 1 ? 1 : 0; } } im.instanceMatrix.needsUpdate = true; });
  };
  E.cortejo = cortejo;

  // ================================================================ a derrota: a luz baixa, a cinza cai devagar, uma folha pousa ao lado da última chama
  def('derrota', { dura: 5, contato: .8, faz(c) {
    const p = (c.altar ? c.altar.p : c.B.p).clone().setY(E.chao + .16); c.brasas(.12); c.escurece(.6, 1.2); c.em(4, () => c.escurece(.25, 1));
      chuva(c, .1, 4, K.cinza({ g: .16, vida: [2, 3.4], ar: 2.2 }), 64, { alto: 2.4 }); c.jorra(.4, 4, K.brasa({ g: -.35, vida: [1.4, 2.4], t: [.01, .022] }), 22, q => { bola(p, .3, .3)(q); });
      const f = c.cartao('chama', { p, pe: 1, larg: .12, alto: 2.1, c1: c3('#ff9a4a'), c2: c3('#a8280a'), luz: 1.2, e: [.9], alfa: 0 }),
      g = c.cartao('brilho', { p: p.clone().addScaledVector(U, .16), larg: .9, c1: c3('#c2561a'), c2: c3('#ff9a4a'), luz: .4, alfa: 0 }); c.vai(.1, .9, k => { f.alfa = g.alfa = suave(k); });
      c.sempre(t => { g.larg = .85 + .06 * Math.sin(t * 7) + .04 * Math.sin(t * 13); f.alto = 2.1 + .2 * Math.sin(t * 5); }); c.vai(4.2, 5, k => { f.alfa = g.alfa = 1 - k; });
    for (let i = 0; i < 3; i++) { const q = c.fita({ tipo: 'fumaca', n: 30, cor: c3('#8a8078'), larg: (u, s) => .03 + .16 * s, a1: 0, alfa: .5,
      fn: (u, t, o) => { o.copy(p).add(tn.set((i - 1) * .5, .1 + u * 2, -.15)).addScaledVector(cam.lado, .22 * Math.sin(u * 5 - t * 1.2 + i * 2) * u); } });
      c.vai(.1 + i * .2, 1.7 + i * .2, k => { q.a1 = sai(k); }); c.vai(3.2, 4.8, k => { q.alfa = .5 * (1 - k); }); }
    // a folha: desce balançando e pousa; o reconhecimento de quem lutou
    const lf = c.poe(E.peca('pluma', { aura: c3('#ffe0a0'), solido: .95, brilho: .3, k: 1.1 })), a = p.clone().add(tm.set(.5, 2.4, .35)), b = p.clone().add(tm.set(.42, -.13, .5));
      lf.scale.setScalar(.8); c.vai(.5, 3, k => { lf.position.copy(a).lerp(b, k); lf.position.x += .42 * Math.sin(k * 11) * (1 - k);
      lf.rotation.set(-1.35 + .5 * Math.cos(k * 11) * (1 - k), .6 + k * 2, .8 * Math.sin(k * 11) * (1 - k)); }); c.vai(4.3, 5, k => { lf.material.k = 1.1 * (1 - k); });
  } });

  // ================================================================ os que ficam
  // a chama na borda: línguas em volta da tabuleta, maiores no alto; na mão, do tamanho dela
  defFica('chama', (s, o) => {
    const B = [], cor = c3(o.fria ? '#7ac0ff' : '#ff9a34'), funda = c3(o.fria ? '#1a4ad2' : '#d2340a'), n = [9, 12, 15][Math.round(E.nivelDe())],
      g = s.cartao('borda', { p: s.L.p, larg: 1, alto: 1.25, e: [.5, .09, .5, 1.25], c1: cor, c2: c3('#ffc27a'), luz: .36, alfa: 0 });
      for (let i = 0; i < n; i++) { const u = (i + .5) / n; B.push([u, s.cartao('chama', { p: new V3(), pe: .8, larg: .1, alto: 1.7, c1: cor, c2: funda, luz: 1.1, e: [1.2 + r() * .6], alfa: 0 }),
      rr(.8, 1.2), r() * 6]); } let ac = 0;
    return (k, dt, t) => { const L = s.L, z = L.esc, f = s.forca == null ? 1 : s.forca, y = L.y.clone().multiplyScalar(.75).addScaledVector(L.deitada ? L.z : U, .45); g.p.copy(L.em(0, 0, .02));
      g.x = L.x; g.y = L.y; g.larg = z; g.alfa = k * f * (.65 + .2 * Math.sin(t * 7) + .15 * Math.sin(t * 17));
      for (const [u, q, m, fz] of B) { L.naBorda(u, .03, q.p); const alto = T.prende(q.p.clone().sub(L.p).dot(L.y) / z / 1.4 + .5, 0, 1); q.larg = (.075 + .05 * alto) * m * z * mix(.3, 1, k);
      q.alto = (1.25 + .95 * alto + .3 * Math.sin(t * 5 + fz)) * m * (.4 + .6 * f); q.eixo = y; q.alfa = k * f; } ac += dt * 9 * k * f;
      while (ac > 1) { ac--; E.graos(K.brasa({ t: [.012, .03], g: -.9, vida: [.5, 1.1] }), 1, daBorda(L, .12 * z, .5 * z)); } };
  });
  defFica('brasas', (s, o) => { let ac = 0; const g = s.cartao('brilho', { p: s.L.p, larg: .5, c1: c3('#ff6a1a'), c2: c3('#ffc27a'), luz: 1, alfa: 0 });
    return (k, dt, t) => { const L = s.L, f = o.forca || 1, z = L.esc; g.p.copy(L.p); g.larg = 1.05 * z * f; g.alfa = k * (.6 + .15 * Math.sin(t * 5) + .1 * Math.sin(t * 13)); ac += dt * 26 * f * k;
    while (ac > 1) { ac--; E.graos(K.brasa({ g: -1.1, vida: [.7, 1.5], t: [.012, .032] }), 1, daBorda(L, .1 * z, .4 * z)); } }; });
  // a aura: um sopro de luz do povo em volta (a escolhida, a única)
  defFica('aura', (s, o) => { const cor = c3(o.cor || s.pal.luz), b = s.cartao('borda', { p: s.L.p, larg: 1, alto: 1.25, e: [.5, .13, .5, 1.25], c1: cor, c2: CLARO, luz: .8, alfa: 0 });
    let ac = 0; return (k, dt, t) => { const L = s.L, z = L.esc; b.p.copy(L.em(0, 0, .01)); b.x = L.x; b.y = L.y; b.larg = z; b.e[1] = .1 + .04 * Math.sin(t * 2.2);
    b.alfa = k * (.7 + .2 * Math.sin(t * 2.2)) * (o.forca || 1); ac += dt * 7 * k;
    while (ac > 1) { ac--; E.graos(K.po(cor, { g: -.25, vida: [.8, 1.6], t: [.01, .022] }), 1, daBorda(L, .08 * z, .15 * z)); } }; });
  defFica('neve', (s, o) => { let ac = 0; const b = s.cartao('borda', { p: s.L.p, larg: 1, alto: 1.25, e: [.5, .1, .5, 1.25], c1: c3('#8fc0ff'), c2: c3('#eef6ff'), luz: .8, alfa: 0 });
    return (k, dt) => { const L = s.L, z = L.esc; b.p.copy(L.em(0, 0, .05)); b.x = L.x; b.y = L.y; b.larg = z; b.alfa = k * .75; ac += dt * 26 * k;
    while (ac > 1) { ac--; E.graos(E.receita({ s: 13, t: [.025, .05], vida: [1, 1.8], cor: c3('#eef6ff'), soma: .3, g: .3, onda: .9, vira: 3, pousa: .5 }), 1,
    p => { pinta(p, L.em(pm(.6), rr(.5, .9), rr(.1, .4), tm)); p.vy = -.2; }); } void o; }; });
  defFica('poeira', (s, o) => { let ac = 0; return (k, dt) => { const L = s.L, R = o.raio || 1.4; ac += dt * (o.forca || 1) * 16 * k;
    while (ac > 1) { ac--; E.graos(K.poeira(c3(o.cor || '#ffd9a0'), { t: [.006, .014], alfa: .55, g: -.03, ar: .4, onda: .35, vida: [2.4, 4.4], cresce: 1, soma: .5 }), 1, p => { p.x = L.p.x + pm(R);
    p.y = L.p.y + rr(.1, 1.4); p.z = L.p.z + pm(R); p.vx = pm(.05); p.vz = pm(.05); p.vy = 0; }); } }; });
  defFica('firme', s => { const n = 11, im = s.poe(E.rochas(s.L, n, c3(s.pal.luz), .62)); return k => { for (let i = 0; i < n; i++) im.poe(i, mola(k)); }; });
  defFica('molhada', s => { const b = s.cartao('molhado', { p: s.L.p, larg: .49, alto: 1.4, soma: 0, c1: c3('#d6f2ff'), c2: c3('#0c2430'), alfa: 0, e: [.55] }); let ac = 0;
    return (k, dt) => { const L = s.L; b.p.copy(L.em(0, 0, .045)); b.x = L.x; b.y = L.y; b.larg = .49 * L.esc; b.alfa = .55 * k; ac += dt * 3 * k;
    while (ac > 1) { ac--; E.graos(K.gota(c3('#c9f2ff'), { t: [.014, .026] }), 1, p => { pinta(p, L.em(pm(.45), -.7, .03, tm)); }); } }; });
  // a ferida: rachas que ardem na face
  defFica('ferida', (s, o) => { const b = s.cartao('rachas', { p: s.L.p, larg: .5, alto: 1.4, c1: c3(o.cor || '#ff5a2a'), c2: c3('#ffd9a0'), luz: .8, alfa: 0, e: [1] });
    return (k, dt, t) => { const L = s.L; b.p.copy(L.em(0, 0, .045)); b.x = L.x; b.y = L.y; b.larg = .5 * L.esc; b.alfa = k * (.65 + .25 * Math.sin(t * 4)); }; });
  // o sinal que paira (o presságio à espera sobre o monte)
  defFica('sinal', (s, o) => { const cor = c3(o.cor || s.pal.luz), L = E.sinal(o.sinal || 'estrela'),
    d = s.cartao('raios', { p: s.L.p, larg: .3, c1: cor, c2: CLARO, luz: .7, alfa: 0, e: [6, 2.4, .2] }), P = L.map(l => l.map(() => new V3())),
    F = L.map((l, i) => { const f = E.novaFita({ tipo: 'risco', nitido: 1, pts: P[i], cor, luz: 1.1, larg: .05 }); return f; }); s.cart.push(...F);
    return (k, dt, t) => { const z = s.L.esc * (o.esc || .2), y0 = s.L.p; tn.copy(y0).addScaledVector(cam.cima, (o.alto == null ? .3 : o.alto) * s.L.esc + .03 * s.L.esc * Math.sin(t * 2));
    d.p.copy(tn).addScaledVector(cam.frente, -.02); d.larg = z * 1.9; d.alfa = k * .8; const a = .25 * Math.sin(t * .8), co = Math.cos(a) * z, se = Math.sin(a) * z;
    F.forEach((f, i) => { f.larg = .05 * z / .4; f.alfa = k; f.a1 = k;
    L[i].forEach(([u, v], j) => P[i][j].copy(tn).addScaledVector(cam.lado, u * co - v * se).addScaledVector(cam.cima, u * se + v * co)); }); }; });
  E.igual('acesa', 'chama');
})(window.T = window.T || {});
