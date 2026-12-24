'use strict';
// ============================================================
//  Um efeito para cada poder da regra: reconhece-se sem ler. Todos têm três tempos — a espera, o contato, o que fica —
//  e a cor do povo de quem joga. A: a tabuleta de quem usa o poder. B: a outra.
// ============================================================
(function (T) {
  const E = T.Efeitos, V3 = THREE.Vector3, TAU = Math.PI * 2, { r, rr, pm, lisa, c3, def, bola, leque, daBorda, daFace } = E, mix = T.entre, X = E.EX, Z = E.EMZ, U = E.EY;
  const suave = k => k * k * (3 - 2 * k), entra = k => k * k * k, sai = k => 1 - Math.pow(1 - k, 3), vaiVolta = k => Math.sin(k * Math.PI);
  const mola = k => (k <= 0 ? 0 : k >= 1 ? 1 : 1 + Math.pow(2, -9 * k) * Math.sin((k * 9 - .75) * 2.0944));
  const cam = E.eixos, OURO = c3('#ffc24a'), CLARO = c3('#fff1cf');
  E.curvas = { suave, entra, sai, vaiVolta, mola };

  // ------------------------------ as receitas dos grãos que servem a muitos
  const K = E.GRAO = {
    faisca: (cor, o) => E.receita(Object.assign({ s: 1, t: [.012, .03], vida: [.25, .7], cor: [CLARO.clone().multiplyScalar(2), cor.clone().multiplyScalar(2), cor.clone().multiplyScalar(.6)],
      g: 5, ar: 1.2, estica: .05, quica: .45, desce: .5, sobe: 0 }, o)),
    po: (cor, o) => E.receita(Object.assign({ s: [1, 1, 18, 19, 31], t: [.018, .045], vida: [.5, 1.1],
      cor: [CLARO.clone().multiplyScalar(1.4), cor.clone().multiplyScalar(1.3), cor.clone().multiplyScalar(.5)], ar: 2.2, onda: 2.4, of: 2.4, g: .3, gira: 6, soma: .85, desce: .6 }, o)),
    fumaca: (cor, o) => E.receita(Object.assign({ s: [4, 5, 6], t: [.2, .34], vida: [.7, 1.3], cor: [cor, cor.clone().multiplyScalar(.8), cor.clone().multiplyScalar(.6)], soma: 0, alfa: .5,
      ar: 1.8, onda: .5, of: 1.6, g: -.5, gira: .9, cresce: 2.3, sobe: .14, desce: .7 }, o)),
    poeira: (cor, o) => E.receita(Object.assign({ s: 7, t: [.12, .26], vida: [.5, 1], cor: [cor, cor, cor], soma: 0, alfa: .42, ar: 4, g: .1, gira: 1, cresce: 2.6, sobe: .05, desce: .8 }, o)),
    brasa: o => E.receita(Object.assign({ s: [3, 1, 1], t: [.018, .042], vida: [.6, 1.4], cor: [c3('#ffe9a8', 2.2), c3('#ff8a24', 2), c3('#c22a08', .9)], ar: 1, onda: 2.2, of: 2.6, g: -.9,
      gira: 5, desce: .4 }, o)),
    lasca: (cor, o) => E.receita(Object.assign({ s: [20, 21, 22, 30], t: [.03, .09], vida: [.7, 1.2], cor: [cor, cor, cor], soma: 0, g: 7, ar: .4, vira: 14, gira: 4, quica: .35, pousa: .5,
      desce: .3, sobe: 0 }, o)),
    petala: (s, cor, o) => E.receita(Object.assign({ s, t: [.08, .15], vida: [1, 1.9], cor: [c3(cor), c3(cor), c3(cor, .8)], soma: 0, g: 1.1, ar: 2.2, onda: 2.2, of: 1.8, vira: 7, gira: 3,
      pousa: 1.2, desce: .25, sobe: .06 }, o)),
    gota: (cor, o) => E.receita(Object.assign({ s: [14, 1, 0], t: [.02, .05], vida: [.4, .8], cor: [CLARO, cor, cor.clone().multiplyScalar(.6)], soma: .55, g: 6, ar: .5, estica: .03, desce: .4,
      sobe: 0 }, o)),
    cinza: o => E.receita(Object.assign({ s: [16, 17], t: [.025, .06], vida: [1, 2], cor: [c3('#8a8078'), c3('#5a524c'), c3('#3a3430')], soma: 0, g: -.25, ar: 1.6, onda: 1.6, of: 2, vira: 6,
      gira: 3, desce: .5 }, o)),
    sombra: o => E.receita(Object.assign({ s: [4, 5, 6], t: [.12, .3], vida: [.4, .9], cor: [c3('#1a0c26'), c3('#120820'), c3('#0a0512')], soma: 0, alfa: .75, ar: 2, onda: 1.8, of: 2.2,
      gira: 1.6, cresce: 1.8, desce: .7 }, o)),
  };
  // as pétalas do povo (três tipos e a folha de ouro), jorradas de um lugar
  const petalas = E.petalas = (c, n, poe, o) => { const L = c.pal.petalas;
    for (let i = 0; i < L.length; i++) c.graos(K.petala(L[i][0], L[i][1],
    Object.assign(L[i][0] === 18 ? { t: [.04, .07] } : L[i][0] === 12 ? { t: [.14, .24] } : L[i][0] === 24 ? { t: [.09, .16] } : L[i][0] === 13 ? { t: [.05, .11], g: .7 } : {}, o)), n / L.length,
    poe); };
  // um punhado de coisas que muitos usam: a pancada numa tabuleta
  const nA = new V3(), pinta = (q, v) => { q.x = v.x; q.y = v.y; q.z = v.z; };
  const pancada = E.pancada = (c, t, L, o) => {
    o = Object.assign({ cor: c.luz, f: 1, poeira: '#b89a78', faiscas: 46 }, o); const p = L.em(0, 0, .06);
    c.em(t, () => {
      c.clarao(o.cor, .28 * o.f, .18); c.treme(.35 * o.f, .28); E.onda(p, { f: .022 * o.f, raio: .42, dura: .5 });
      c.graos(K.faisca(o.cor), o.faiscas * o.f, leque(p, L.z, 1.5, [1.2, 4.2], .08));
        c.graos(K.poeira(c3(o.poeira)), 16 * o.f, q => { const a = r() * TAU, w = rr(.8, 2.4); c.noPlano(p, a, .3, nA); q.x = nA.x; q.y = nA.y; q.z = nA.z; q.vx = (nA.x - p.x) * w * 3.3;
        q.vy = (nA.y - p.y) * w * 3.3 + rr(.1, .5); q.vz = (nA.z - p.z) * w * 3.3; });
    });
    c.luzinha(t, .3, 'brilho', { p, perto: .15, larg: [.5, .9].map(x => x * Math.sqrt(o.f)), c1: o.cor, c2: o.cor.clone().lerp(CLARO, .5), luz: .85, alfa: .8, ataque: .05 });
    c.anel(t, p.clone().addScaledVector(L.z, .02), { x: L.x, y: L.y, larg: 1.4 * Math.sqrt(o.f), cor: o.cor, dura: .42, luz: 1.2 });
    return c;
  };
  // um fio de luz que corre de um lugar a outro, com pó atrás (os números que voam)
  const fio = E.fioDeLuz = (c, t, dura, de, ate, o) => {
    o = Object.assign({ cor: c.luz, larg: .05, alto: .7, lado: 0, tipo: 'luz', rabo: .45, luz: 1.8, po: 1 }, o); const D = () => de.isVector3 ? de : de(), A = () => ate.isVector3 ? ate : ate(),
      m = new V3();
    const curva = (u, out) => { const a = D(), b = A(), s = Math.sin(u * Math.PI); out.copy(a).lerp(b, u); const z = E.longe(out);
      out.addScaledVector(cam.frente, s * o.alto * z).addScaledVector(cam.lado, s * o.lado * z); return out; }; const e0 = E.longe(D()), e1 = E.longe(A());
    c.em(t, () => {
      const f = c.fita({ tipo: o.tipo, n: 20, fn: (u, tt, out) => curva(u, out), cor: o.cor, luz: o.luz, larg: (u, s) => mix(e0, e1, u) * o.larg * (.12 + .88 * Math.pow(s, 1.4)), a1: 0,
        alfaU: (u, s) => s });
      const g = c.cartao('brilho', { p: D(), larg: o.larg * 4.4, c1: o.cor, c2: CLARO, luz: 1.8 }), q = K.po(o.cor, { vida: [.25, .6], t: [.012, .032] });
      c.vai(t, t + dura, (k, tt, dt) => { const e = suave(k); f.a1 = Math.min(1, e); f.a0 = Math.max(0, e - o.rabo * (1 - k * .4)); curva(e, m); g.p.copy(m);
        g.larg = o.larg * 4.4 * mix(e0, e1, e); if (o.po && k < 1 && r() < dt * 70) c.graos(q, 1, bola(m.clone(), .03, .5));
        if (k >= 1) { g.morto = 1; c.vai(tt, tt + .12, w => { f.a0 = mix(f.a0, 1, w); f.alfa = 1 - w; if (w >= 1) f.morto = 1; }); } });
    });
    return c;
  };
  const chuvaDeLuz = (c, t, L, cor, n) => c.em(t, () => c.graos(K.po(cor, { g: -.9, vida: [.6, 1.1] }), n || 40, daFace(L, .4)));
  // o halo na borda da tabuleta, no ritmo que se quer
  const halo = E.halo = (c, t, dura, L, o) => { o = Object.assign({ cor: c.luz, luz: 1.1, grosso: .09, fio: .7, alfa: 1, ataque: .2 }, o);
    c.em(t, () => { const h = c.cartao('borda', { p: L.em(0, 0, .045), x: L.x, y: L.y, larg: L.esc, alto: 1.25, e: [.5, o.grosso, o.fio, 1.25], c1: o.cor, c2: o.c2 || CLARO, luz: o.luz,
    soma: o.soma == null ? 1 : o.soma }); c.vai(t, t + dura, k => { h.p.copy(L.em(0, 0, .045)); h.x = L.x; h.y = L.y;
    h.alfa = o.alfa * (k < o.ataque ? k / o.ataque : lisa(1, .5, k)) * (o.pulso ? .65 + .35 * Math.sin(k * o.pulso * TAU) : 1); if (k >= 1) h.morto = 1; }); }); return c; };
  // um sinal que se risca sobre uma tabuleta, brilha e se vai
  const sinalEm = E.sinalEm = (c, t, dura, nome, L, o) => { o = Object.assign({ esc: .4, luz: 1.7, larg: .05, cor: c.luz, alto: .1, ri: .45, gira: 0, cresce: .06, x: L.x, y: L.y, b: .05 }, o);
    c.em(t, () => { const s = c.sinal(typeof nome === 'string' ? E.sinal(nome) : nome, { p: o.p || L.em(0, o.b, o.alto), x: o.x, y: o.y, esc: o.esc * L.esc, cor: o.cor, luz: o.luz,
    larg: o.larg * L.esc, junto: o.junto || .35 }); c.vai(t, t + dura, k => { s.k = suave(Math.min(1, k / o.ri)); s.alfa = lisa(1, .72, k); s.esc = o.esc * L.esc * (1 + o.cresce * k);
    s.rot = o.gira * k; if (o.move) o.move(s, k); }); }); return c; };

  // ================================================================ os que ferem
  def('raio', { dura: 1.3, contato: .42, faz(c) {
    const cor = c.povo === 'nordico' || c.povo === 'romano' ? c3('#9cc8ff') : c.povo === 'asteca' ? c3('#8ff5d8') : c3('#ffe08a'), P = () => c.B.em(0, 0, .05), ceu = c.ceu(c.B.p, 2.3, .4);
    c.escurece(.45, .35); const nv = c.cartao('nuvem', { p: c.ceu(c.B.p, 1.75, .5), larg: 2.6, alto: .5, soma: 0, c1: c3('#39414f'), c2: cor.clone().multiplyScalar(2.2), alfa: 0, e: [0, 0, .1] });
    c.vai(0, .4, k => { nv.alfa = .95 * suave(k); nv.larg = mix(3.4, 2.6, k); nv.e[0] = r() < .12 ? 1.2 * k : nv.e[0] * .8; nv.e[1] = pm(.5); });
    c.jorra(.08, .4, K.faisca(cor, { g: 0, vida: [.12, .3], t: [.01, .02] }), 60, daBorda(c.B, .4, .5)); halo(c, .1, .34, c.B, { cor, luz: .9, ataque: .9 });
    c.raio(.4, ceu, P, { cor, larg: .24, galhos: 7, dura: .36, vezes: 5, luz: 2.6 }); pancada(c, .42, c.B, { cor, f: 1.5, faiscas: 60, poeira: '#6b6470' });
    c.em(.42, () => { nv.e = [2.2, 0, -.3]; c.clarao(cor, .55, .22);
      c.marca('queimado', { p: c.B.sob(-.002), larg: 1.25, alto: 1.2, alfa: .95, e: [1.1], c1: c3('#ff7a2a'), dura: 5, apaga: 1.1 });
      c.marca('queimado', { p: c.B.em(0, 0, .042), x: c.B.x, y: c.B.y, larg: .46, alto: 1.3, alfa: .85, e: [1.6], c1: cor.clone().lerp(c3('#ff9a4a'), .5) }); });
    c.vai(.42, 1.3, k => { nv.e[0] = 2.2 * Math.pow(1 - k, 3); nv.alfa = .95 * (1 - suave(k)); });
    // o que fica: uns fios que ainda correm na borda, a fumaça que sobe
    for (let i = 0; i < 4; i++) { const u = r(); c.raio(.6 + i * .1, c.B.naBorda(u, .05), c.B.naBorda(u + rr(.08, .2), .05), { cor, larg: .06, galhos: 1, vezes: 2, dura: .1, torto: .3, luz: 1.6 }); }
    c.jorra(.5, 1.1, K.fumaca(c3('#8f8a92'), { t: [.1, .2], alfa: .32, vida: [.4, .8] }), 34, p => { bola(c.B.em(pm(.25), pm(.35), .06), .05, .1)(p); p.vy = .5; });
      c.jorra(.45, .8, K.brasa(), 40, daFace(c.B, .5));
  } });

  // o golpe do povo: a arma sobe do lado de quem joga e desce por cima da mesa (a lança vem de ponta). [o ponto que bate, na arma; a volta do cabo]
  const DEITA = { nordico: .95, egipcio: .9, asteca: .5 }, BATE = { romano: [.27, -.1], grego: null, egipcio: [.21, -.12], nordico: [.4, .0], asteca: [.15, -.2], classico: [.18, -.08], formigas: [.18, -.08] };
  def('golpe', { dura: 1.15, contato: .44, faz(c) {
    const m = c.poe(E.peca('arma-' + c.povo, { aura: c.luz, solido: 1, brilho: .22, k: 0 })), g = 1.12, cor = c.luz, bat = c.B.em(0, 0, .09), n = c.B.z.clone(), h = c.B.rumo(c.A.p),
      pb = BATE[c.povo]; let rasto = null;
    m.scale.setScalar(g); const ei = new V3().crossVectors(n, h), q = new THREE.Quaternion(), M4 = new THREE.Matrix4();
    if (!pb) {                                                              // a lança: voa de ponta
      const d = h.clone().multiplyScalar(.75).addScaledVector(n, .8).normalize(); q.setFromUnitVectors(U, d); m.quaternion.copy(q);
        const poe = s => m.position.copy(bat).addScaledVector(d, .3 * g + s);
      rasto = c.fita({ tipo: 'luz', n: 12, cor, luz: 1.4, alfa: 0, larg: (u, s) => .1 * (1 - s), fn: (u, t, o) => o.copy(m.position).addScaledVector(d, u * 2.4 - .4), alfaU: (u, s) => 1 - s });
      c.vai(0, .28, k => { m.material.k = suave(k) * 1.1; poe(1.1 + .5 * suave(k)); }); c.vai(.28, .44, k => { poe(1.6 * (1 - entra(k))); rasto.alfa = k; });
      c.vai(.44, .7, k => { poe(0); m.quaternion.copy(q); m.rotateZ(.06 * Math.sin(k * 40) * (1 - k)); rasto.alfa = 1 - k; });
    } else {
      const d = h.clone().multiplyScalar(.86).addScaledVector(n, .5).normalize(), base = new THREE.Quaternion(), tg = new V3().crossVectors(d, ei).normalize(); if (tg.dot(n) > 0) tg.negate();
        M4.makeBasis(tg, d, new V3().crossVectors(tg, d)); base.setFromRotationMatrix(M4);
        // a lâmina entra enviesada: de topo, o machado e a espada curva eram só um risco cinzento
        if (DEITA[c.povo]) base.multiply(q.setFromAxisAngle(U, DEITA[c.povo]));
      const L0 = new V3(pb[0], pb[1], 0).multiplyScalar(g), pivL = new V3(0, 1.05 * g, 0), o0 = bat.clone().sub(L0.clone().applyQuaternion(base)),
        piv = o0.clone().add(pivL.clone().applyQuaternion(base)), w = new V3();
      const sg = new V3().crossVectors(ei, d.clone().negate()).dot(n) > 0 ? 1 : -1, ALTO = 2.6;
      const pos = (a, l, o) => { q.setFromAxisAngle(ei, a * sg); return o.copy(l).sub(pivL).applyQuaternion(base).applyQuaternion(q).add(piv); }, poe = a => { q.setFromAxisAngle(ei, a * sg);
        m.quaternion.copy(q).multiply(base); pos(a, w.set(0, 0, 0), m.position); };
      rasto = c.fita({ tipo: 'seda', n: 24, cor, luz: 1.7, alfa: 0, larg: (u, s) => .3 * g * Math.pow(s, .6), plano: null, fn: (u, t, o) => pos(ALTO * (1 - u), L0, o), alfaU: (u, s) => s * s });
      c.vai(0, .3, k => { m.material.k = suave(k) * 1.1; poe(mix(ALTO - .6, ALTO, suave(k))); });
        c.vai(.3, .44, k => { const e = entra(k); poe(ALTO * (1 - e)); rasto.a1 = e; rasto.a0 = Math.max(0, e - .75); rasto.alfa = k; });
      c.vai(.44, .64, k => { rasto.alfa = 1 - k; poe(.12 * Math.abs(Math.sin(k * 7)) * (1 - k)); });
    }
    // a sombra dela corre pela tabuleta e se aperta debaixo do golpe
    const so = c.cartao('sombra', { p: c.B.em(0, 0, .055), x: c.B.x, y: c.B.y, larg: .7, alto: .7, soma: 0, c1: c3('#080402'), c2: c3('#080402'), alfa: 0 }); c.vai(.05, .44, k => { so.alfa = .62 * k * k; so.larg = so.alto = mix(.95, .30, entra(k)); }); c.vai(.5, .7, k => { so.alfa = .62 * (1 - k); });
    pancada(c, .44, c.B, { f: 1.35, faiscas: 60 });
    c.em(.44, () => { const ra = c.cartao('rachas', { p: c.B.em(0, 0, .05), x: c.B.x, y: c.B.y, larg: .5, alto: 1.35, c1: cor, c2: CLARO, luz: 1.6, e: [1.05] });
      c.vai(.44, 1.1, k => { ra.alfa = 1 - suave(k); }); c.graos(K.lasca(c3('#b9a184')), 16, leque(bat, c.B.z, 1.1, [1.2, 3], .1)); });
    c.vai(.62, 1.02, k => { m.material.k = 1 - suave(k); m.material.solido = 1 - .4 * k; }); c.jorra(.62, .97, K.po(cor), 110, p => E.daPeca(m, .25, .35)(p));
  } });

  def('martelo', { dura: 1.35, contato: .5, faz(c) {
    const m = c.poe(E.peca('raio-ouro', { aura: c3('#a8d4ff'), solido: 1, brilho: .45, k: 0 })), a = c.A.em(0, 0, .5), b = c.B.em(0, 0, .2), cor = c3('#9fd0ff'), h = new V3(); m.scale.setScalar(.9);
    const ida = (k, o) => o.copy(a).lerp(b, k).addScaledVector(cam.lado, Math.sin(k * Math.PI) * .75).addScaledVector(cam.frente, Math.sin(k * Math.PI) * .5),
      volta = (k, o) => o.copy(b).lerp(a, k).addScaledVector(cam.lado, -Math.sin(k * Math.PI) * .75).addScaledVector(cam.frente, Math.sin(k * Math.PI) * .6);
    const f = c.fita({ tipo: 'luz', n: 26, cor, luz: 1.6, larg: (u, s) => .13 * s * s, a1: 0, alfaU: (u, s) => s, fn: (u, t, o) => ida(u, o) }),
      f2 = c.fita({ tipo: 'luz', n: 26, cor, luz: 1.3, larg: (u, s) => .1 * s * s, a1: 0, alfaU: (u, s) => s, fn: (u, t, o) => volta(u, o) });
    m.position.copy(a); c.sempre((t, dt) => { m.rotation.z -= dt * (t > .22 && t < 1.1 ? 24 : 3); m.rotation.x = -.6;
      if (t > .22 && t < 1.05 && r() < dt * 60) c.graos(K.faisca(cor, { g: 1 }), 2, bola(m.position.clone(), .15, 1)); });
    c.vai(0, .22, k => { m.material.k = k * 1.1; m.position.copy(a).addScaledVector(cam.cima, -.25 * suave(k)); });
      c.vai(.22, .5, k => { const e = Math.pow(k, 1.7); ida(e, h); m.position.copy(h); f.a1 = e; f.a0 = Math.max(0, e - .6); });
    pancada(c, .5, c.B, { cor, f: 1.6, faiscas: 60 }); for (let i = 0; i < 5; i++) c.raio(.5 + i * .02, () => c.B.em(0, 0, .1), c.B.em(pm(.9), pm(1.1), .02),
      { cor, larg: .1, galhos: 2, vezes: 3, dura: .2, luz: 2 });
    c.vai(.5, .66, k => { f.alfa = 1 - k; m.position.copy(b).addScaledVector(cam.cima, .12 * vaiVolta(k)); });
      c.vai(.66, 1.08, k => { const e = suave(k); volta(e, h); m.position.copy(h); f2.a1 = e; f2.a0 = Math.max(0, e - .5); });
    c.vai(1.08, 1.35, k => { m.material.k = 1 - k; f2.alfa = 1 - k; m.scale.setScalar(.9 * (1 - .4 * k)); }); halo(c, 1.05, .3, c.A, { cor });
  } });

  def('queda', { dura: 1.2, contato: .55, faz(c) {                          // o abismo: a mesa se abre debaixo dela
    const cor = c3('#6d3bd6'), p = c.B.sob(), s = c.marca('redemoinho', { p, larg: .1, alto: 1.1, c1: c3('#090412'), c2: cor.clone().multiplyScalar(.7), soma: 0, e: [3.2, 3, .05] }),
      l = c.cartao('redemoinho', { p: p.clone().addScaledVector(c.pz, .015), x: c.px, y: c.py, larg: .1, alto: 1.1, c1: cor, c2: c3('#d9b8ff'), luz: 1.6, e: [3.2, 4, .5] });
    c.vai(0, .5, k => { s.larg = l.larg = mix(.2, 1.25, sai(k)); }); c.vai(.75, 1.2, k => { s.alfa = l.alfa = 1 - suave(k); s.larg = l.larg = mix(1.25, .5, suave(k)); });
    c.jorra(0, .7, E.receita({ s: [1, 18, 20], t: [.02, .05], vida: [.35, .6], cor: [c3('#e6d2ff', 1.5), cor.clone().multiplyScalar(1.6), c3('#1a0c30')], estica: .06, soma: .7, desce: .2 }), 90,
      q => { const a = r() * TAU, R = rr(.9, 1.35); c.noPlano(p, a, R, nA); nA.addScaledVector(c.pz, rr(.05, .4)); pinta(q, nA); c.noPlano(p, a + .3, R, nA); q.vx = (nA.x - q.x) * 5;
      q.vy = (nA.y - q.y) * 5; q.vz = (nA.z - q.z) * 5; q.alvo = p; });
    for (let i = 0; i < 7; i++) { const u = i / 7; c.em(.1 + i * .04,
      () => { const a = c.B.naBorda(u, .05).clone(), f = c.fita({ tipo: 'sombra', n: 14, cor: c3('#1c0d2e'), larg: (w, s2) => .05 * (1 - s2 * .8), a1: 0,
      fn: (w, t, o) => o.copy(p).lerp(a, w).addScaledVector(c.pz, Math.sin(w * 2.6) * .22 + .02).addScaledVector(c.px, .05 * Math.sin(w * 9 + t * 7 + i)) });
      c.vai(.1 + i * .04, .5, k => { f.a1 = sai(k); }); c.vai(.6, .95, k => { f.a1 = 1 - suave(k); if (k >= 1) f.morto = 1; }); }); }
    halo(c, .4, .6, c.B, { cor, luz: 1.8 }); c.em(.55, () => { c.treme(.3, .3); c.graos(K.sombra(), 26, daBorda(c.B, .8, .2)); E.onda(c.B.p, { f: -.03, raio: .4 }); });
      c.anel(.55, c.B.em(0, 0, .06), { x: c.B.x, y: c.B.y, cor, larg: 1.3 });
  } });

  def('provoca', { dura: 1.1, contato: .4, faz(c) {                         // a boca do fofoqueiro: três riscos de voz que picam, e uma folha volta
    const a = c.A.em(0, .1, .14); sinalEm(c, 0, .95, 'boca', c.A, { esc: .34, b: .1, ri: .3, larg: .05 });
    for (let i = 0; i < 3; i++) { c.em(.12 + i * .07, () => { const d = (i - 1) * .28,
      f = c.fita({ tipo: 'risco', n: 34, cor: i === 1 ? c.luz : OURO, luz: 1.6, larg: .035, a1: 0,
      fn: (u, t, o) => { o.copy(a).lerp(c.B.em(d, -.1, .1), u).addScaledVector(cam.lado, d * Math.sin(u * Math.PI) + .06 * Math.sin(u * 20 - t * 14) * (1 - u)).addScaledVector(cam.frente,
      Math.sin(u * Math.PI) * .35); } }); c.vai(.12 + i * .07, .4 + i * .05, k => { f.a1 = k; f.a0 = Math.max(0, k - .5); });
      c.vai(.4 + i * .05, .6 + i * .05, k => { f.a0 = .5 + .5 * k; f.alfa = 1 - k; }); c.em(.4 + i * .05, () => c.graos(K.faisca(c.luz), 16, leque(c.B.em(d, -.1, .1), c.B.z, 1.4, [.8, 2.4]))); }); }
    pancada(c, .42, c.B, { f: .6, faiscas: 14 }); fio(c, .62, .4, c.B.em(0, 0, .1), () => c.A.em(.2, -.6, .1), { lado: .5 });
  } });

  // ================================================================ os que viram o jogo
  def('troca', { dura: 1.35, contato: .72, faz(c) {
    const m = c.meio(c.flutua ? -.12 : .24), v = [0, 1].map(i => c.cartao('redemoinho', { p: m, x: c.px, y: c.py, larg: .1, alto: 1, rot: i * Math.PI, c1: i ? c.luz : c3('#b48cff'),
      c2: i ? OURO : c3('#d9b8ff'), luz: .8, e: [2.4, i ? 5 : 4, .28] })); c.vai(.1, .6, k => v.forEach(w => { w.larg = 1.15 * sai(k); }));
      c.vai(.8, 1.3, k => v.forEach(w => { w.alfa = 1 - suave(k); w.larg = mix(1.15, .3, suave(k)); }));
    halo(c, 0, .8, c.A, { cor: c.luz, pulso: 2 }); halo(c, 0, .8, c.B, { cor: c3('#b48cff'), pulso: 2 }); const n = (L, i) => () => L.em(-.375, .565, .1);
    fio(c, .16, .56, n(c.A), n(c.B), { lado: 1.05, alto: .7, larg: .1, cor: c.luz }); fio(c, .16, .56, n(c.B), n(c.A), { lado: -1.05, alto: .7, larg: .1, cor: c3('#b48cff') });
    c.jorra(.1, .7, K.po(c.luz, { onda: 0, vida: [.4, .7], g: 0 }), 90, p => { const a = r() * TAU, R = rr(.3, .7); c.noPlano(m, a, R, nA); pinta(p, nA); c.noPlano(m, a + .3, R, nA);
      p.vx = (nA.x - p.x) * 9; p.vy = (nA.y - p.y) * 9; p.vz = (nA.z - p.z) * 9; p.alvo = m; });
    for (const L of [c.A, c.B]) { c.em(.72, () => c.graos(K.faisca(L === c.A ? c3('#b48cff') : c.luz), 26, leque(L.em(-.375, .565, .08), L.z, 1.2, [.6, 2.2])));
      } c.anel(.72, c.A.em(-.375, .565, .08), { larg: .7, x: c.A.x, y: c.A.y, cor: c3('#b48cff') }); c.anel(.72, c.B.em(-.375, .565, .08), { larg: .7, x: c.B.x, y: c.B.y });
      c.em(.72, () => E.onda(m, { f: .02 }));
  } });

  def('balanca', { dura: 1.4, contato: .7, faz(c) { balanca(c, { iguala: 1 }); } });
  def('pesagem', { dura: 1.4, contato: .75, faz(c) { balanca(c, { pena: 1 }); } });
  def('juiz', { dura: 1.25, contato: .6, faz(c) {                           // o cetro bate no chão: um risco de luz divide a mesa, e pende para quem o tem
    const cy = c.flutua ? cam.cima.clone() : U, p = c.flutua ? c.meio(.4).addScaledVector(cy, -.75) : c.meio(.02), co = c.poe(E.peca('coluna', { aura: OURO, solido: .7, brilho: .8, k: 0 }));
      co.quaternion.setFromUnitVectors(U, cy); co.position.copy(p).addScaledVector(cy, .7); co.scale.set(1.35, 1.45, 1.35);
    c.vai(0, .4, k => { co.material.k = k * 1.1; }); c.vai(.4, .58, k => { co.position.copy(p).addScaledVector(cy, .7 * (1 - entra(k))); });
    c.em(.58, () => { c.treme(.4, .3); c.graos(K.poeira(c3('#b89a78')), 18, bola(p, .08, 2)); c.graos(K.faisca(OURO), 30, leque(p, cy, 1.6, [1, 3])); });
    c.luzinha(.58, .7, 'coluna', { p: p.clone(), pe: 1, eixo: cy, larg: [.2, .34], alto: 4, c1: OURO, c2: CLARO, luz: 1.5, e: [1.2, .02, 1] });
      c.anel(.58, p, { larg: 2.4, cor: OURO, dura: .6, luz: 1.5 });
      c.luzinha(.58, .8, 'disco', { p: c.flutua ? c.meio(-.1) : p.clone(), x: c.px, y: c.py, larg: [.5, .95], c1: OURO, c2: CLARO, luz: 1.4, e: [20, .4, 4] });
    c.vai(.9, 1.25, k => { co.material.k = 1 - k; }); halo(c, .6, .6, c.A, { cor: OURO, luz: 2 }); fio(c, .62, .3, p.clone().addScaledVector(cy, .5), () => c.A.em(0, 0, .1), { cor: OURO, larg: .08 });
  } });
  // uma balança de ouro sobe do altar: os pratos oscilam e param no meio; um fio de cada tabuleta pesa num prato
  function balanca(c, o) {
    const s = c.flutua ? .86 : 1.02, cy = c.flutua ? cam.cima.clone() : U, p0 = c.flutua ? c.meio(.6).addScaledVector(cy, -.62) : c.meio(0), g = new THREE.Group(),
      mt = q => E.peca(q, { aura: OURO, solido: .82, brilho: .9, k: 0 }), co = mt('coluna'), tr = mt('trave'), p1 = mt('prato'), p2 = mt('prato'), pe = [co, tr, p1, p2]; g.add(...pe);
      const pl = o.pena ? E.peca('pluma', { aura: c3('#fff3d0'), solido: .7, brilho: 1, k: 0 }) : null; if (pl) { g.add(pl); pe.push(pl); }
    c.poe(g); g.position.copy(p0); g.scale.setScalar(s); if (c.flutua) g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(cam.lado, cam.cima, cam.frente)); tr.position.y = 1;
      const a0 = .42;
    c.sempre(t => { const k = Math.min(1, t / .7), a = a0 * Math.cos(t * 9) * Math.pow(1 - k, 1.3) * (t > .1 ? 1 : 0); tr.rotation.z = a;
      for (const [p, d] of [[p1, -1], [p2, 1]]) p.position.set(d * .62 * Math.cos(a), 1 - .52 + d * .62 * Math.sin(a), 0);
      if (pl) { pl.position.copy(p1.position); pl.position.y += .15; pl.rotation.set(-.3, t * 2, .5); } });
    c.vai(0, .34, k => pe.forEach(m => { m.material.k = k * 1.12; })); c.vai(0, .36, k => { g.position.copy(p0).addScaledVector(cy, -.5 * (1 - sai(k))); });
      if (!c.flutua) c.anel(.02, p0.clone().setY(E.chao + .02), { cor: OURO, larg: 1.3 }); c.jorra(0, .4, K.po(OURO, { g: -1.4 }), 80, p => { bola(p0, .25, .6)(p); });
    const pr = m => () => m.getWorldPosition(new V3()); fio(c, .12, .42, () => c.A.em(0, 0, .1), pr(p1), { lado: -.3, cor: c.luz });
      fio(c, .12, .42, () => c.B.em(0, 0, .1), pr(p2), { lado: .3, cor: c3('#ff9a6a') });
    const T0 = o.iguala ? .7 : .75; c.em(T0, () => { const y = pr(tr)(); c.clarao(OURO, .2, .2); c.graos(K.faisca(OURO, { g: 1 }), 34, bola(y, .1, 2.2)); });
      c.luzinha(T0, .5, 'raios', { p: pr(tr)(), larg: [.6, 1.3], c1: OURO, c2: CLARO, luz: 1.6, e: [5, 2.6, .1] });
    if (o.iguala) for (const L of [c.A, c.B]) { fio(c, T0 - .16, .22, pr(tr), () => L.em(-.375, .565, .1), { cor: OURO });
      c.anel(T0 + .06, L.em(-.375, .565, .08), { x: L.x, y: L.y, larg: .8, cor: OURO }); halo(c, T0, .5, L, { cor: OURO }); } else halo(c, T0, .6, c.A, { cor: OURO });
    c.vai(T0 + .28, T0 + .62, k => { pe.forEach(m => { m.material.k = 1 - k; }); });
      c.jorra(T0 + .28, T0 + .55, K.po(OURO), 110, p => { const m = pe[(r() * pe.length) | 0]; E.daPeca(m, .3, .3)(p); });
  }
  E.balanca = balanca;

  def('avesso', { dura: 1.25, contato: .6, faz(c) {                         // a Saturnália: o de cima vai para baixo — a coroa salta de cabeça para a mais comum
    const m = c.poe(E.peca('coroa-luz', { aura: OURO, solido: .85, brilho: .9, k: 0 })), a = c.B.em(0, .2, .25), b = c.A.em(0, .2, .22); m.scale.setScalar(.95);
      c.vai(0, .2, k => { m.material.k = k * 1.1; m.position.copy(a); });
    c.vai(.2, .6, k => { const e = suave(k); m.position.copy(a).lerp(b, e).addScaledVector(cam.frente, .9 * vaiVolta(k)).addScaledVector(cam.cima, .3 * vaiVolta(k));
      m.rotation.set(e * TAU * 1.5, 0, e * Math.PI); }); c.vai(.6, .8, k => { m.rotation.set(TAU * 1.5 + Math.PI, 0, Math.PI);
      m.position.copy(b).addScaledVector(U, .08 * Math.abs(Math.cos(k * 8)) * (1 - k)); });
    c.em(.6, () => { petalas(c, 60, leque(b, cam.frente.clone().add(cam.cima), 1.3, [1.2, 3.2], .1)); c.graos(K.faisca(OURO), 24, bola(b, .1, 2)); c.treme(.15, .2); });
      for (let i = 0; i < 6; i++) { const a2 = i / 6 * TAU, d = cam.lado.clone().multiplyScalar(Math.cos(a2)).addScaledVector(cam.cima, Math.sin(a2));
      c.em(.6 + i * .012, () => { const L = c.pal.petalas[i % 3], q = c3(L[1], 1.1),
      f = c.fita({ tipo: 'seda', n: 20, cor: q, luz: 1.2, larg: .035, a1: 0,
      fn: (u, t, o) => o.copy(b).addScaledVector(d, u * 1.1).addScaledVector(cam.frente, .5 * u - .9 * u * u).addScaledVector(cam.lado, .08 * Math.sin(u * 14 + i)) });
      c.vai(.6, 1.2, k => { f.a1 = sai(k); f.a0 = Math.max(0, k * 1.1 - .2); f.alfa = 1 - k; }); }); }
    halo(c, .6, .55, c.A, { cor: OURO }); c.vai(.95, 1.25, k => { m.material.k = 1 - k; });
  } });

  def('eco', { dura: 1.3, contato: .7, faz(c) {                             // o espelho fumegante: a outra aparece na face da sua, e a fumaça a cobre
    const L = c.A, e = c.cartao('brilho', { p: L.em(0, 0, .06), larg: .01, alfa: 0 }); void e; sinalEm(c, 0, 1.2, 'espelho', L, { esc: .5, b: .05, cor: c3('#c9e6ff'), ri: .4 });
    c.jorra(0, .7, K.fumaca(c3('#5a5570'), { t: [.14, .26], alfa: .5, g: -.2, vida: [.5, .9] }), 60, p => { L.naBorda(r(), .06, tm); p.x = tm.x; p.y = tm.y; p.z = tm.z;
      p.vx = (L.p.x - tm.x) * 1.4; p.vz = (L.p.z - tm.z) * 1.4; p.vy = .2; });
    for (let i = 0; i < 26; i++) { const a = pm(.45), b = pm(.62); fio2(c, .12 + i * .013, .42, () => c.B.em(a, b, .08), () => L.em(a, b, .08), i % 3 ? c3('#a9d4ff') : c.luz); }
    c.luzinha(.68, .6, 'borda', { p: L.em(0, 0, .06), x: L.x, y: L.y, larg: 1, alto: 1.25, e: [.5, .2, 1, 1.25], c1: c3('#bfe0ff'), c2: CLARO, luz: 2 });
      c.anel(.7, L.em(0, 0, .06), { x: L.x, y: L.y, cor: c3('#bfe0ff'), larg: 1.4 });
      c.em(.7, () => { E.onda(L.p, { f: .03 }); c.graos(K.faisca(c3('#bfe0ff'), { g: .5 }), 30, daBorda(L, 1.4, .4)); });
  } });
  const tm = new V3();
  // um fio fino e barato, só a linha (para quando são muitos)
  const fio2 = E.fioFino = (c, t, dura, de, ate, cor, o) => { o = o || {}; const la = pm(o.lado || .25), al = (o.alto || .45) * rr(.6, 1.2);
    c.em(t, () => { const f = c.fita({ tipo: 'luz', n: 14, cor, luz: o.luz || 1.5, larg: (u, s) => (o.larg || .022) * s, a1: 0, alfaU: (u, s) => s,
    fn: (u, tt, q) => q.copy(de()).lerp(ate(), u).addScaledVector(cam.frente, Math.sin(u * Math.PI) * al).addScaledVector(cam.lado, Math.sin(u * Math.PI) * la) });
    c.vai(t, t + dura, k => { const e = suave(k); f.a1 = e; f.a0 = Math.max(0, e * 1.35 - .35); if (k >= 1) f.morto = 1; }); }); return c; };

  // ================================================================ os que crescem
  const cresce = E.cresce = (c, t, L, o) => {                              // a força que sobe: a borda acende, o pó sobe, o número recebe
    o = Object.assign({ cor: c.luz, n: 40, luz: 1.3 }, o); halo(c, t, .6, L, { cor: o.cor, luz: o.luz }); chuvaDeLuz(c, t, L, o.cor, o.n);
      c.anel(t, L.em(-.375, .565, .08), { x: L.x, y: L.y, larg: .5, cor: o.cor, grosso: .05, luz: 1, dura: .4 });
      c.luzinha(t, .4, 'brilho', { p: L.em(-.375, .565, .1), larg: [.22, .4], c1: o.cor, c2: CLARO, luz: 1.3 }); return c;
  };
  def('forca', { dura: .9, contato: .3, faz(c) { sinalEm(c, 0, .8, 'punho', c.A, { esc: .36 }); cresce(c, .3, c.A); } });
  def('furia', { dura: 1.1, contato: .42, faz(c) {                          // vermelho por dentro: três garras rasgam a face, e o pulso bate duas vezes
    const cor = c3('#ff3418'), L = c.A; halo(c, 0, 1, L, { cor, luz: 2.2, pulso: 2.5, grosso: .16 });
      for (const [i, t] of [[0, .18], [1, .22], [2, .26]]) c.em(t,
      () => { const x = -.28 + i * .26, f = c.fita({ tipo: 'risco', n: 16, cor, luz: 2.4, plano: L.z.clone(), a1: 0, larg: (u, s) => .055 * Math.sin(Math.min(1, u * 1.02) * Math.PI) + .004,
      fn: (u, tt, o) => L.em(x + .2 * (1 - u) - .06 * Math.sin(u * 3), .56 - u * 1.12, .06, o) }); c.vai(t, t + .13, k => { f.a1 = k; }); c.vai(.6, 1.05, k => { f.alfa = 1 - k; }); });
    c.em(.2, () => c.graos(K.faisca(c3('#ff6a2a')), 44, daFace(L, 1.6)));
      for (const t of [.42, .7]) { c.anel(t, L.em(0, 0, .05), { x: L.x, y: L.y, larg: 1.7, cor, dura: .4, luz: 1.8, grosso: .08 });
      c.luzinha(t, .3, 'brilho', { p: L.em(0, 0, .08), x: L.x, y: L.y, larg: [.6, .85], alto: 1.35, c1: cor, c2: c3('#ff9a5a'), luz: 1.3, alfa: .7 }); }
    c.jorra(.2, .9, K.brasa({ cor: [c3('#ffb08a', 2), c3('#ff3a18', 2), c3('#7a0a08', .8)], g: -1.6 }), 60, daBorda(L, .3, .5)); c.em(.42, () => c.treme(.25, .4));
  } });
  def('virada', { dura: 1.15, contato: .55, faz(c) {                        // a Arrancada: a roda que se soltou dispara em volta da tabuleta
    const L = c.A, m = c.poe(E.peca('roda', { aura: c.luz, solido: 1, brilho: .5, k: 0 })); m.scale.setScalar(.52 * L.esc); const cam0 = k => { L.naBorda(.12 + k, .1, tm);
      return tm.addScaledVector(fo.copy(tm).sub(L.p).addScaledVector(L.z, -.1 * L.esc).normalize(), .2 * L.esc); }, fo = new V3();
    c.vai(0, .2, k => { m.material.k = k * 1.1; }); c.vai(0, .95, k => { const e = k < .15 ? 0 : Math.pow((k - .15) / .85, 1.5) * 1.75; cam0(e); m.position.copy(tm);
      const q = L.naBorda(.12 + e + .01, .1, new V3()).sub(tm).normalize(); m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(q, new V3().crossVectors(L.z, q), L.z));
      m.rotateZ(e * 24); if (k > .15 && r() < .8) c.graos(K.faisca(c.luz, { g: 3 }), 3, leque(m.position.clone().addScaledVector(L.z, -.18), q.clone().negate().addScaledVector(L.z, .5), .5,
      [1.5, 3.5])); });
    c.em(.14, () => { const f = c.fita({ tipo: 'seda', n: 40, cor: c.luz, luz: 1.8, larg: (u, s) => .3 * s * L.esc, a1: 0, fn: (u, t, o) => L.naBorda(.12 + u * 1.75, .1, o), plano: null,
      alfaU: (u, s) => s }); c.vai(.14, .95, k => { const e = Math.pow(k, 1.5); f.a1 = e; f.a0 = Math.max(0, e - .42); }); c.vai(.95, 1.1, k => { f.alfa = 1 - k; }); }); cresce(c, .55, L);
      c.vai(.92, 1.12, k => { m.material.k = 1 - k; });
  } });
  // os escudos de luz do povo, um por ponto, que se encostam em volta da tabuleta com um baque cada
  const escudos = (c, o) => {
    const n = T.prende(o.n || c.f, 1, 6), L = c.A, V = []; for (let i = 0; i < n;
      i++) { const t = .06 + i * .09, m = c.poe(E.peca('escudo-' + c.povo, { aura: c.luz, solido: .75, brilho: 1, k: 0 })); const u = (i - (n - 1) / 2) * Math.min(.42, 1.5 / n); V.push(m);
      const fim = () => L.em(u, -.36 + (o.arco || 0) * -Math.abs(u), .2 + (i % 2) * .03); m.scale.setScalar(.8);
      c.vai(t, t + .2, k => { m.material.k = Math.min(1, k * 1.6) * 1.1; m.position.copy(fim()).addScaledVector(L.z, .8 * (1 - entra(k))).addScaledVector(L.y, -.5 * (1 - k));
        m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(L.x, L.y, L.z)); m.rotateX(.25 * (1 - k)); m.rotateZ(-u * .25); });
      c.em(t + .2, () => { const p = fim(); c.graos(K.faisca(c.luz), 12, leque(p, L.z, 1.4, [.8, 2.2], .1)); c.treme(.12, .12); });
        c.anel(t + .2, fim().addScaledVector(L.z, .06), { x: L.x, y: L.y, larg: .7, cor: c.luz, dura: .3, luz: 1.2 }); }
    const T0 = o.t0 || .26 + n * .09; c.vai(T0 + .1, T0 + .24, k => V.forEach(m => { m.material.brilho = 1 + 2 * vaiVolta(k); })); cresce(c, T0, L);
      c.vai(T0 + .34, T0 + .66, k => V.forEach(m => { m.material.k = 1 - k; m.position.addScaledVector(L.z, .003); }));
      c.jorra(T0 + .34, T0 + .6, K.po(c.luz), 80, p => E.daPeca(V[(r() * V.length) | 0], .3, .2)(p));
  };
  def('legiao', { dura: o => 1.0 + T.prende(o.forca || 1, 1, 6) * .09, contato: o => .28 + T.prende(o.forca || 1, 1, 6) * .09, faz(c) { escudos(c, {}); } });
  def('bando', { dura: 1.25, contato: .5, faz(c) {                          // as lanças do bando caem em volta, uma ao lado da outra, e ficam de pé
    const L = c.A, n = T.prende(c.f + 2, 3, 7), V = []; for (let i = 0; i < n;
      i++) { const s = i % 2 ? 1 : -1, j = (i / 2) | 0, t = .04 + i * .06, m = c.poe(E.peca('arma-grego', { aura: c.luz, solido: .55, brilho: 1.1, k: 0 })); V.push(m); m.scale.setScalar(.62);
      const w = n > 1 ? i / (n - 1) * 2 - 1 : 0, p = c.flutua ? L.em(w * .4, .52 - .1 * w * w, -.1).clone() : L.em(s * (.62 + j * .03), .5 - j * .42, 0).clone(),
      inc = c.flutua ? L.y.clone().addScaledVector(L.x, w * .5).normalize() : cam.cima.clone().multiplyScalar(.5).add(U).addScaledVector(cam.lado, s * .16).normalize();
      m.quaternion.setFromUnitVectors(U, inc);
      c.vai(t, t + .17, k => { m.material.k = Math.min(1, k * 2) * 1.1; m.position.copy(p).addScaledVector(inc, .16 + 1.6 * (1 - entra(k))); });
        c.vai(t + .17, t + .45, k => { m.quaternion.setFromUnitVectors(U, inc); m.rotateZ(.09 * Math.sin(k * 30) * (1 - k)); });
        c.em(t + .17, () => { c.graos(K.poeira(c3('#b89a78'), { t: [.06, .12] }), 5, bola(p, .03, .7)); c.graos(K.faisca(c.luz), 9, leque(p, inc, 1.3, [.8, 2])); c.treme(.1, .1); }); }
    cresce(c, .5, L); c.vai(.88, 1.2, k => V.forEach(m => { m.material.k = 1 - k; })); c.jorra(.88, 1.12, K.po(c.luz), 80, p => E.daPeca(V[(r() * V.length) | 0], .2, .3)(p));
  } });
  def('alto', { dura: 1.25, contato: .5, faz(c) {                           // a Grandeza: um sol nasce atrás dela
    const L = c.A, p = L.sob(.02).addScaledVector(L.y, .1), s = c.marca('sol', { p, larg: .2, soma: .5, c1: c.povo === 'asteca' ? c3('#ff7a2a') : OURO, c2: c3('#ffe2a0'), luz: .8, e: [.42, 1],
      alfa: 0 }); c.vai(0, .5, k => { s.alfa = k; s.larg = mix(.5, 1.75, sai(k)); }); c.vai(.8, 1.25, k => { s.alfa = 1 - k; });
    c.luzinha(.08, 1.1, 'raios', { p: L.sob(.03), x: L.x, y: L.y, larg: [.8, 1.9], c1: OURO, c2: CLARO, luz: .8, alfa: .7, e: [6, 2.4, .35], ataque: .35 });
      cresce(c, .5, L, { cor: OURO, n: 60 }); c.em(.5, () => c.clarao(OURO, .22, .3));
  } });
  def('cacada', { dura: 1.15, contato: .5, faz(c) {                         // a corda do arco se tende, e as flechas vão do submundo para ela
    const L = c.A, n = T.prende(c.f, 1, 5); sinalEm(c, 0, 1, 'arco', L, { esc: .42, ri: .35, b: .05 }); const de = c.o.origem ? new E.Lugar(c.o.origem).p : L.em(1.1, -.3, .1).clone();
    for (let i = 0; i < n; i++) { fio(c, .1 + i * .06, .3, de.clone().addScaledVector(cam.cima, i * .05), (P => () => L.em(P[0], P[1], .1))([pm(.2), .1 + pm(.3)]),
      { cor: c3('#b6ff9a').lerp(c.luz, .5), larg: .035, lado: .25 - i * .1, alto: .5 }); c.em(.4 + i * .06, () => c.graos(K.faisca(c.luz), 10, leque(L.em(0, .1, .1), L.z, 1.4, [.8, 2])));
      } cresce(c, .5, L);
  } });
  const contra = (sin, cor) => ({ dura: 1.1, contato: .45, faz(c) {          // o Matador e o Desafio: o alvo marcado na outra, a lâmina na sua
    const q = c3(cor); sinalEm(c, .0, .9, sin, c.B, { cor: q, esc: .34, ri: .3 });
      c.em(.05, () => { const d = c.cartao('disco', { p: c.B.em(0, .05, .1), x: c.B.x, y: c.B.y, larg: 1.2, c1: q, c2: CLARO, luz: 1.4, e: [6, .8, 0] });
      c.vai(.05, .4, k => { d.k = k; d.larg = mix(1.1, .52, suave(k)); }); c.vai(.4, .85, k => { d.alfa = 1 - k; }); });
    c.em(.36, () => { const f = c.cartao('corte', { p: c.B.em(0, .05, .14), x: L2(c.B.x, c.B.y, 1), y: L2(c.B.y, c.B.x, -1), larg: .75, c1: c.luz, c2: CLARO, luz: 2.2, e: [.34] });
      c.vai(.36, .62, k => { f.k = k; }); }); c.em(.45, () => c.graos(K.faisca(q), 30, leque(c.B.em(0, .05, .1), c.B.z, 1.5, [1, 3])));
      fio(c, .42, .3, () => c.B.em(0, .05, .1), () => c.A.em(-.375, .565, .1), { lado: -.4 }); sinalEm(c, .1, .9, 'espada', c.A, { esc: .4 }); cresce(c, .5, c.A);
  } });
  const L2 = (a, b, s) => a.clone().addScaledVector(b, s * .6).normalize();
  def('matador', contra('pata', '#ff5a2a')); def('desafia', contra('estrela', '#ffd84a'));
  def('sacrificio', { dura: 1.4, contato: .85, faz(c) {                     // a outra da mão vai ao fogo: arde de baixo para cima, e o que ela era sobe para esta
    const L = c.A.obj ? c.A : c.B, z = c.A.obj ? 1 : c.A.esc, f = (c.o.fogo ? new E.Lugar(c.o.fogo).p : c.A.obj ? L.em(0, -.95, .3) : c.A.p).clone(), ch = [];
      for (let i = 0; i < 5; i++) ch.push(c.cartao('chama', { p: f.clone().addScaledVector(cam.lado, (i - 2) * .15 * z).addScaledVector(cam.frente, pm(.08) * z), pe: 1, larg: .2 * z, alto: 1.9,
      c1: c3('#ff8a2a'), c2: c3('#c2260a'), luz: 1.6, e: [1.2 + r() * .5], alfa: 0 }));
    const cinz = c.poe(E.peca('sacrificada', { aura: c3('#ff7a2a'), solido: 1, brilho: .25, k: 1.1, cor: '#6b2a18', pad: 1 })); cinz.scale.setScalar(.62 * z);
      c.vai(0, .35, k => { cinz.position.copy(f).addScaledVector(cam.frente, 1.2 * z * (1 - suave(k))).addScaledVector(cam.cima, (.2 - .5 * (1 - k)) * z);
      cinz.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(cam.lado, cam.cima, cam.frente)); cinz.rotateX(-.5 * k); cinz.rotateZ(.2 * (1 - k)); });
    c.vai(.15, .4, k => ch.forEach(h => { h.alfa = k; h.larg = mix(.1, .24, k) * z; })); c.vai(.34, .8, k => { cinz.material.k = 1.05 * (1 - k); });
      c.jorra(.34, .85, K.brasa({ g: -2 }), 130, p => E.daPeca(cinz, .2, .8)(p)); c.vai(.85, 1.3, k => ch.forEach(h => { h.alfa = 1 - k; h.larg = .24 * z * (1 - k * .6); }));
    for (let i = 0; i < 4; i++) fio(c, .52 + i * .07, .3, f.clone().addScaledVector(U, .25 * z), () => L.em(-.375 + (i % 2) * .05, .565 - i * .05, .1),
      { cor: c3('#ff9a3a'), lado: (i - 1.5) * .35, larg: .06 }); cresce(c, .85, L, { cor: c3('#ff9a3a'), n: 60, luz: 2.2 }); c.em(.85, () => { c.treme(.2, .3); c.brasas(1); });
      c.jorra(.5, 1.1, K.cinza(), 30, bola(f.clone().addScaledVector(U, .3 * z), .2 * z, .4));
  } });
  E.defPeca('sacrificada', f => f.tinta('#ffffff', .7, 0).caixa(1, 1.4, .075, .03));
  // uma tabuleta de costas, em ponto pequeno: a moldura de ouro e o olho no meio
  E.defPeca('cartinha', f => { f.tinta('#ffffff', .75, 0).caixa(1, 1.4, .07, .03); f.tinta('#d9a441', .35, 1);
    for (const s of [-1, 1]) { f.em(.45 * s, 0, 0, g => g.caixa(.07, 1.36, .1, .02)); f.em(0, .65 * s, 0, g => g.caixa(.94, .07, .1, .02));
      f.em(0, 0, .036 * s, g => g.bola(.17, .17, .035, 14, 6)); f.em(0, 0, .04 * s, s > 0 ? 0 : Math.PI, 0, 0, 1, g => g.tubo([...Array(12)].map((_, i) => [Math.sin(i / 12 * TAU) * .27,
        Math.cos(i / 12 * TAU) * .27, 0]), .018, 5, { anel: 1, n: 24 })); } });
  def('roda', { dura: 1.4, contato: .85, faz(c) {                           // a roda da Fortuna gira, desacelera, e o ponteiro para
    const L = c.A, m = c.poe(E.peca('roda', { aura: OURO, solido: .88, brilho: .7, k: 0 })), p = L.em(0, .05, .28); m.position.copy(p); m.scale.setScalar(.88);
      m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(L.x, L.y, L.z)); const q0 = m.quaternion.clone(); c.vai(0, .22, k => { m.material.k = k * 1.1; });
      c.vai(0, .85, k => { m.quaternion.copy(q0); m.rotateZ(-(1 - Math.pow(1 - k, 2.4)) * 15);
      if (k < .7 && r() < .6) c.graos(K.faisca(OURO, { g: 2 }), 2, q => { const a = r() * TAU; L.em(Math.cos(a) * .5, .05 + Math.sin(a) * .5, .3, tm); q.x = tm.x; q.y = tm.y; q.z = tm.z;
      q.vx = L.x.x * -Math.sin(a) * 2 + L.y.x * Math.cos(a) * 2; q.vz = L.x.z * -Math.sin(a) * 2 + L.y.z * Math.cos(a) * 2; q.vy = .3; }); });
    c.anel(.85, L.em(0, .56, .32), { x: L.x, y: L.y, larg: .7, cor: OURO });
      c.luzinha(.85, .5, 'raios', { p: p.clone(), x: L.x, y: L.y, larg: [.6, 1.4], c1: OURO, c2: CLARO, luz: 1.8, e: [6, 2.4, .1] });
      fio(c, .85, .22, L.em(0, .56, .32), () => L.em(-.375, .565, .1), { cor: OURO, alto: .2 }); cresce(c, .98, L, { cor: OURO }); c.vai(1.05, 1.38, k => { m.material.k = 1 - k; });
      c.jorra(1.05, 1.3, K.po(OURO), 90, p2 => E.daPeca(m, .3, .2)(p2));
  } });
  def('enxame', { dura: 1.35, contato: .7, faz(c) {                         // as formigas sobem pelas beiradas, em fila, com grãos de ouro
    const mE = new THREE.Matrix4(), L = c.A, n = quantas(12), g = E.pecaGeo('formiga'), mt = E.luzida({ solido: 1, brilho: .25, aura: OURO, k: 1.1 }), im = new THREE.InstancedMesh(g, mt, n),
      o3 = new THREE.Object3D(); im.frustumCulled = false; im.renderOrder = 1020; im.onBeforeRender = E.vePano; c.poe(im);
      const F = [...Array(n)].map((_, i) => ({ u: i / n, d: rr(0, .25), s: rr(.75, 1.15), v: rr(.18, .3) }));
    c.sempre(t => { F.forEach((f, i) => { const k = T.prende((t - f.d) / .4, 0, 1), u = f.u + t * f.v, p = L.naBorda(u, .05, new V3()), q = L.naBorda(u + .02, .05, new V3()),
      fora = p.clone().sub(L.p).multiplyScalar(1.1 * (1 - suave(k))); o3.position.copy(p).add(fora).addScaledVector(L.z, .005 * Math.abs(Math.sin(t * 30 + i)) - (L.deitada ? .06 * (1 - k) : 0));
      const d = (k < 1 ? fora.clone().negate() : q.sub(p)).normalize(); o3.quaternion.setFromRotationMatrix(mE.makeBasis(d, L.z, nA.crossVectors(d, L.z)));
      o3.scale.setScalar(f.s * 1.1 * Math.min(1, k * 4) * (t > 1.1 ? Math.max(0, 1 - (t - 1.1) / .24) : 1)); o3.updateMatrix(); im.setMatrixAt(i, o3.matrix); }); im.instanceMatrix.needsUpdate = true;
      });
    c.jorra(.2, 1, K.po(OURO, { s: [18, 19], g: 0, onda: .3 }), 40, daBorda(L, .1, .1));
      c.jorra(0, .5, K.poeira(c3('#7a5230'), { t: [.05, .1] }), 26, p => { const a = r() * TAU; c.noPlano(L.p, a, 1, nA); pinta(p, nA); }); cresce(c, .7, L, { cor: OURO });
  } });
  const quantas = n => [Math.ceil(n * .6), Math.ceil(n * .8), n][Math.round(E.nivelDe())];
})(window.T = window.T || {});
