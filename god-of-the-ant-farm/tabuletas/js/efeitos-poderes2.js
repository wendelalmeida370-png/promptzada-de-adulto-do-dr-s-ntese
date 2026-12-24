'use strict';
// ============================================================
//  Os efeitos dos poderes, a segunda parte: os que apagam, os que guardam, os da mão, os que ficam para depois, a chama e a glória.
// ============================================================
(function (T) {
  const E = T.Efeitos, V3 = THREE.Vector3, TAU = Math.PI * 2, { r, rr, pm, c3, def, bola, leque, daBorda, daFace, GRAO: K, halo, sinalEm, cresce, petalas } = E, mix = T.entre, X = E.EX, Z = E.EMZ,
    U = E.EY;
  const { suave, entra, sai, vaiVolta, mola } = E.curvas, fio = E.fioDeLuz, fio2 = E.fioFino, cam = E.eixos, OURO = c3('#ffc24a'), CLARO = c3('#fff1cf'), tm = new V3(),
    pinta = (q, v) => { q.x = v.x; q.y = v.y; q.z = v.z; };
  const base = (x, y, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
  const daTela = () => base(cam.lado, cam.cima, cam.frente);

  // ================================================================ os que apagam
  // a chama da outra se some num sopro: o fio de fumaça que sobra
  const apagou = E.apagou = (c, t, L) => { c.em(t, () => { const a = L.em(rr(-.2, .2), .5, .1).clone();
    for (let i = 0; i < 2; i++) { const f = c.fita({ tipo: 'fumaca', n: 18, cor: c3('#b9b2aa'), larg: (u, s) => .02 + .07 * s, a1: 0, alfa: .55,
    alfaU: (u, s) => Math.sin(Math.min(1, s * 1.02) * Math.PI) * (1 - .5 * u), fn: (u, tt, o) => o.copy(a).addScaledVector(X, (i - .5) * .5).addScaledVector(U, u * .5).addScaledVector(cam.cima,
    u * .8).addScaledVector(cam.lado, .12 * Math.sin(u * 7 - tt * 4 + i * 2) * u) }); c.vai(t, t + .4, k => { f.a1 = sai(k); });
    c.vai(t + .4, t + .85, k => { f.alfa = .55 * (1 - k); f.a0 = k * .4; }); } }); return c; };
  def('egide', { dura: 1.3, contato: .62, faz(c) {                          // um domo de bronze em escamas canta sobre a sua; o poder da outra bate nele e se apaga
    const L = c.A, m = c.poe(E.peca('domo', { aura: c3('#ffb45a'), solido: .12, brilho: .62, k: 0, pad: 2, esc: 1.1 })), h = .78, b0 = L.sob(-.006); m.position.copy(b0);
      m.quaternion.copy(base(L.x, L.z, L.y.clone().negate())); c.vai(0, .38, k => { const e = mola(k); m.material.k = Math.min(1, k * 1.3) * .60; m.scale.set(.92, h * Math.max(.05, e), 1.06); });
    c.anel(.02, L.sob(.02), { cor: c3('#ffb45a'), larg: 1.5, dura: .5 }); const topo = () => L.sob(-.006).addScaledVector(L.rumo(c.B.p), .64).addScaledVector(L.z, h * .72);
    const cor = c3('#c58bff'); fio(c, .22, .4, () => c.B.em(0, 0, .15), topo, { cor, larg: .11, lado: .3, luz: 2 });
      fio(c, .3, .33, () => c.B.em(.2, .3, .15), topo, { cor, larg: .06, lado: -.35 }); halo(c, .05, .55, c.B, { cor, luz: 1.2 });
    c.em(.62, () => { const p = topo(); c.graos(K.faisca(cor), 34, leque(p, p.clone().sub(L.p), 1.3, [1, 3])); c.graos(K.faisca(c3('#ffb45a')), 24, leque(p, p.clone().sub(L.p), 1.5, [.8, 2.4]));
      c.treme(.2, .25); E.onda(p, { f: .025 }); });
    for (let i = 0; i < 3; i++) c.em(.62 + i * .1, () => { const p = topo(), n = L.rumo(c.B.p).addScaledVector(L.z, .7).normalize(), x = new V3().crossVectors(L.z, n).normalize(),
      y = new V3().crossVectors(n, x), q = c.cartao('anel', { p: p.clone().addScaledVector(n, .03), x, y, larg: .8, c1: c3('#ffd08a'), c2: CLARO, luz: 1.8, e: [0, .05, .02] });
      c.vai(.62 + i * .1, 1.06 + i * .1, k => { q.e[0] = sai(k); q.alfa = 1 - k; }); });
    c.vai(.62, .82, k => { m.material.brilho = .62 + 1.3 * vaiVolta(k); m.scale.y = h * (1 - .05 * Math.sin(k * 14) * (1 - k)); }); apagou(c, .66, c.B);
      c.vai(.95, 1.3, k => { m.material.k = .60 * (1 - k); }); c.jorra(.95, 1.2, K.po(c3('#ffb45a')), 100, p => E.daPeca(m, .2, .2)(p));
  } });
  def('escudo', { dura: 1.3, contato: .55, faz(c) {                         // o Ancile cai do céu, gira e assenta
    const L = c.A, m = c.poe(E.peca('escudo-romano', { aura: OURO, solido: .85, brilho: 1.2, k: 1.1 })), a = c.ceu(L.p, 2.2, 1.6), b = L.em(0, 0, .22); m.scale.setScalar(1.35);
      const q1 = base(L.x, L.y, L.z); c.luzinha(0, .75, 'coluna', { p: L.sob(), eixo: a.clone().sub(L.p), pe: 1, larg: .5, alto: 4, c1: OURO, c2: CLARO, luz: 1.2, e: [1.3, .03, 1], ataque: .3 });
    c.vai(0, .55, k => { const e = entra(k) * .7 + k * .3; m.position.copy(a).lerp(b, e); m.quaternion.copy(q1); m.rotateZ((1 - e) * 9); m.rotateX((1 - e) * 1.5); });
      c.vai(.55, .95, k => { m.position.copy(b).addScaledVector(L.z, .1 * Math.abs(Math.cos(k * 9)) * (1 - k)); m.quaternion.copy(q1); }); E.pancada(c, .55, L, { cor: OURO, f: 1.1 });
      halo(c, .55, .6, L, { cor: OURO, luz: 2.2 }); apagou(c, .6, c.B); c.vai(.95, 1.3, k => { m.material.k = 1.1 * (1 - k); }); c.jorra(.95, 1.2, K.po(OURO), 90, p => E.daPeca(m, .3, .2)(p));
  } });
  def('vento', { dura: 1.15, contato: .5, faz(c) {                          // um sopro atravessa a mesa: as fitas do ar, as folhas, e a chama da outra deita e se apaga
    const L = c.B, d = c.A.rumo(L.p), n = c.pz, x = new V3().crossVectors(n, d), cv = c3('#d6f2ff');
    for (let i = 0; i < 7; i++) { const t = i * .045, o0 = (i - 3) * .26, hh = rr(.1, .5), am = rr(.08, .22), f0 = r() * 6;
      c.em(t, () => { const a = c.A.p.clone().addScaledVector(d, -.6),
      f = c.fita({ tipo: 'seda', n: 40, cor: cv, luz: i % 3 === 1 ? 1.5 : 1.1, larg: (u, s) => (i % 3 === 1 ? .52 : .08) * Math.sin(s * Math.PI), a1: 0, comp: 3,
      fn: (u, tt, o) => { o.copy(a).addScaledVector(d, u * 4.6).addScaledVector(x, o0 + am * Math.sin(u * 7 + f0 - tt * 3)).addScaledVector(n, hh + .1 * Math.sin(u * 9 + f0));
      if (i % 3 === 0 && u > .5) { const w = (u - .5) * 11; o.addScaledVector(d, -Math.sin(w) * .2).addScaledVector(n, (1 - Math.cos(w)) * .16); } } });
      c.vai(t, t + .75, k => { const e = suave(k) * 1.5; f.a1 = Math.min(1, e); f.a0 = Math.max(0, e - .5); f.alfa = 1 - k * k; }); }); }
    const pl = c.pal.petalas, v = q => { tm.copy(c.A.p).addScaledVector(d, rr(-1.2, .2)).addScaledVector(x, pm(.8)).addScaledVector(n, rr(.1, .6)); pinta(q, tm); const w = rr(3, 6);
      q.vx = d.x * w + pm(.6); q.vz = d.z * w + pm(.6); q.vy = d.y * w + rr(.2, 1.2); }; c.jorra(0, .4, K.petala(pl[0][0], pl[0][1], { ar: .6, g: .6 }), 50, v);
      c.jorra(0, .4, K.petala(c.pal.folha, c.pal.corFolha, { ar: .6, g: .6 }), 50, v); c.jorra(0, .5, K.poeira(c3('#cbb9a0'), { alfa: .2 }), 40, v);
    const ch = [-.3, 0, .3].map(a => c.cartao('chama', { p: L.em(a, .1, .08), pe: 1, larg: .11, alto: 2, c1: c3('#ff9a3a'), c2: c3('#d2360a'), luz: 1.4, e: [1.5], alfa: 0 }));
      c.vai(0, .15, k => ch.forEach(q => { q.alfa = k; })); c.vai(.25, .52, k => ch.forEach((q, i) => { q.eixo = cam.cima.clone().lerp(d, k * .95); q.alto = 2 * (1 - .6 * k); q.alfa = 1 - entra(k);
      if (k > .8 && !i) q.alfa = 0; })); c.em(.5, () => c.graos(K.brasa({ g: 0 }), 26, q => { bola(L.em(pm(.3), .15, .1), .05, .3)(q); q.vx += d.x * 2; q.vy += d.y * 2; q.vz += d.z * 2; }));
      apagou(c, .52, L);
  } });
  def('vinho', { dura: 1.35, contato: .7, faz(c) {                          // o jarro entorna sobre a outra: o fio de vinho, a poça, a chama afogada
    const L = c.B, m = c.poe(E.peca('jarro', { aura: c3('#ff8a6a'), solido: 1, brilho: .5, k: 0 })), cor = c3('#8e1030'), a = L.em(.42, .42, .75).addScaledVector(cam.cima, .1);
      m.scale.setScalar(1.5); m.position.copy(a); m.quaternion.copy(daTela()); const q0 = m.quaternion.clone();
    c.vai(0, .2, k => { m.material.k = k * 1.1; }); c.vai(.15, .42, k => { m.quaternion.copy(q0); m.rotateZ(suave(k) * 2.05); });
      const boca = () => m.localToWorld(new V3(0, .29, 0)), alvo = L.em(-.02, .02, .05);
    c.em(.34, () => { const f = c.fita({ tipo: 'risco', n: 24, cor: c3('#d8244e'), luz: 1.1, larg: (u) => .05 * (1 - u * .45) * (1 + .18 * Math.sin(u * 22 - c.t * 30)), a1: 0,
      fn: (u, t, o) => { const b = boca(); o.copy(b).lerp(alvo, u); o.addScaledVector(cam.cima, .34 * u * (1 - u)); } }); c.vai(.34, .48, k => { f.a1 = k; });
      c.vai(.85, 1, k => { f.a0 = k; if (k >= 1) f.morto = 1; }); });
    const po = c.marca('molhado', { p: L.em(0, -.05, .042), x: L.x, y: L.y, larg: .5, alto: 1.4, alfa: 0, c1: c3('#ff8aa0'), c2: cor.clone().multiplyScalar(.7), e: [.2] });
      c.vai(.46, .9, k => { po.alfa = .95 * Math.min(1, k * 3); po.e[0] = mix(.12, .85, sai(k)); }); c.vai(1.05, 1.35, k => { po.alfa = .95 * (1 - k); });
    c.jorra(.46, .92, K.gota(c3('#d8244e'), { soma: .2 }), 80, leque(alvo, L.z, 1.2, [.6, 1.9], .05));
      const ch = [-.28, .26].map(b => c.cartao('chama', { p: L.em(b, .1, .08), pe: 1, larg: .11, alto: 1.9, c1: c3('#ff9a3a'), c2: c3('#d2360a'), luz: 1.4, e: [1.5], alfa: 0 }));
      c.vai(0, .15, k => ch.forEach(q => { q.alfa = k; })); c.vai(.5, .72, k => ch.forEach(q => { q.alfa = 1 - k; q.alto = 1.9 * (1 - .7 * k); }));
      c.jorra(.66, .85, K.fumaca(c3('#d9ccd0'), { t: [.08, .16], alfa: .45 }), 70, daFace(L, .4)); apagou(c, .72, L); c.vai(.95, 1.25, k => { m.material.k = 1.1 * (1 - k); });
      c.jorra(.95, 1.2, K.po(c3('#ff9a7a')), 50, p => E.daPeca(m, .2, .2)(p)); for (const p of [0, 1]) c.em(.8 + p * .1, () => c.graos(K.petala(28, '#7f9443'), 6, daFace(L, .8)));
  } });
  def('noite', { dura: 1.4, contato: .7, faz(c) {                           // a noite cai como um pano: as estrelas acendem nele, e as duas ficam só com a força
    const m = c.poe(panoNoite()), M = c.M.clone(); c.escurece(.6, .5); m.position.copy(c.meio(c.flutua ? .05 : 0)); if (c.flutua) m.quaternion.copy(base(c.px, c.pz, c.py.clone().negate()));
      const u = m.material.uniforms; c.vai(0, .7, k => { u.uF.value = suave(k); }); c.vai(.95, 1.4, k => { u.uAl.value = 1 - suave(k); }); c.em(.98, () => c.escurece(0, .4));
    c.luzinha(.15, 1.15, 'lua', { p: c.ceu(M, c.flutua ? 1.2 : 1.35, 1), larg: [.34, .38], c1: c3('#8fb0e8'), c2: c3('#f4f7ff'), luz: 1.3, e: [.62, .3, .16], ataque: .3 });
      c.jorra(.1, 1, E.receita({ s: [2, 2, 1], t: [.04, .13], vida: [.4, .8], cor: [c3('#ffffff', 1.5), c3('#c4d8ff', 1.8), c3('#7c9cff')], soma: 1, sobe: .4 }), 80,
      p => { pinta(p, tm.copy(M).addScaledVector(c.px, pm(1.7)).addScaledVector(c.py, pm(2)).addScaledVector(c.pz, rr(.2, .7))); }); apagou(c, .72, c.A); apagou(c, .72, c.B);
      for (const L of [c.A, c.B]) c.em(.7, () => c.graos(K.sombra(), 14, daBorda(L, .5, .1)));
  } });
  // o pano da noite: uma malha que desce ondeando, azul-negra, com o brilho das estrelas na trama
  const panoNoite = () => {
    const g = new THREE.PlaneGeometry(4.6, 5.8, 46, 56); g.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(g, E.material({ depthWrite: false, uniforms: E.U({ uF: { value: 0 }, uAl: { value: 1 } }, 'uSol'), vertexShader: `
uniform float uF;
uniform float uT;
uniform sampler2D uR;
varying vec3 vP;
varying float vS;
varying float vL;
void main() {
  vec3 p = position;
  vL = p.x;
  float s = clamp((uF * 1.5 - (p.z / 5.8 + .5) * .5) , 0., 1.);
  vec3 n = texture2D(uR, p.xz * .07 + vec2(0., -uT * .05)).rgb;
  p.y = .12 + (1. - s) * (1. - s) * 2.4 + (n.r - .5) * .34 * (.35 + (1. - s)) + .05 * sin(p.x * 5. + uT * 2. + n.g * 5.);
  p.z -= (1. - s) * 1.6;
  vS = s;
  vec4 w = modelMatrix * vec4(p, 1.);
  vP = w.xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}
`, fragmentShader: `
varying vec3 vP;
varying float vS;
varying float vL;
uniform float uAl;
uniform vec3 uSol;
${E.GLSL_RUIDO}
${E.GLSL_SAI}
void main() {
  vec3 N = normalize(cross(dFdx(vP), dFdy(vP)));
  vec3 V = normalize(cameraPosition - vP);
  float f = abs(dot(N, V)), l = pow(1. - f, 1.6);
  vec3 s1 = rui(vP.xz * 1.7 + vP.y), s2 = rui(vP.xz * .23 + uT * .01);
  float es = smoothstep(.93, 1., s1.r * .5 + rui(vP.zx * 2.9).g * .55) * (.6 + .4 * sin(uT * 6. + s1.b * 30.));
  vec3 c = mix(vec3(.004, .006, .022), vec3(.03, .05, .16), s2.r) + vec3(.09, .14, .4) * l + vec3(.9, 1., 1.4) * es;
  float b = smoothstep(2.9, 1.8, abs(vL) * 1.15);
  float a = (.42 + .3 * l + es) * smoothstep(0., .3, vS) * uAl * b;
  gl_FragColor = sai(c, a, 0.);
}
` })); m.userData.minha = 1; m.renderOrder = 1015; m.frustumCulled = false; m.onBeforeRender = E.vePano; return m;
  };
  E.aquece.push(() => panoNoite(), () => aguaDaMare(3, 3));
  def('usurpa', { dura: 1.35, contato: .75, faz(c) {                        // uma mão de luz arranca o sinal da outra, e ele assenta na sua, já com a coroa
    const cor = c3('#c58bff'), a = c.B.em(0, -.1, .12), b = c.A.em(0, -.1, .14), s = c.sinal(E.sinal('estrela'), { p: a, x: c.B.x, y: c.B.y, esc: .3, cor, luz: 1.8 }); s.k = 0;
      c.vai(0, .22, k => { s.k = k; }); maoDe(c, .1, .62, c.A.p, a, { cor: c3('#3a1c5a'), luz: cor, agarra: .3, leva: b });
    c.vai(.36, .72, k => { const e = suave(k); s.p.copy(a).lerp(b, e).addScaledVector(cam.frente, .7 * vaiVolta(k)); s.rot = e * TAU; s.esc = .3 * (1 + .4 * vaiVolta(k)); });
      c.em(.75, () => { for (const f of s.fitas) f.f.cor = OURO; c.graos(K.faisca(OURO), 34, leque(b, c.A.z, 1.3, [.8, 2.6])); }); c.vai(1, 1.35, k => { s.alfa = 1 - k; s.esc = .3 + .1 * k; });
    const m = c.poe(E.peca('coroa-luz', { aura: OURO, solido: .85, brilho: 1, k: 0 })); m.scale.setScalar(.8);
      c.vai(.6, .75, k => { m.material.k = 1.1 * k; m.position.copy(c.A.em(0, .3, .2 + .7 * (1 - entra(k)))); m.rotation.y = 2 * (1 - k); });
      c.vai(1.05, 1.35, k => { m.material.k = 1.1 * (1 - k); }); halo(c, .75, .55, c.A, { cor: OURO, luz: 2 }); apagou(c, .4, c.B);
  } });

  // uma mão de sombra: cinco dedos que se curvam, vindos de quem a manda; agarra (que hora fecha), leva (para onde puxa)
  const maoDe = E.maoDe = (c, t, dura, de, alvo, o) => {
    const ez = E.longe(alvo); o = Object.assign({ cor: c3('#120a1e'), agarra: .4, leva: null, esc: 1, luz: null, n: c.pz }, o); o.esc *= ez; const n = o.n; c.em(t, () => {
      const p = alvo.clone(), D = p.clone().sub(de), dd = D.addScaledVector(n, -D.dot(n)).lengthSq() > .01 ? D.clone().normalize() : cam.cima.clone(),
        x = new V3().crossVectors(dd, n).normalize(), ini = p.clone().addScaledVector(dd, -1.5 * ez), s = { fecha: 0, alfa: 1, chega: 0 }, base0 = new V3();
      const palma = q => { q.copy(ini).lerp(p, s.chega).addScaledVector(dd, -.34 * o.esc).addScaledVector(n, (.24 + .5 * (1 - s.chega)) * ez); return q; }; const F = [];
      for (let i = 0; i < 5; i++) { const w = i === 4 ? -1.15 : (i - 1.5) * .42, comp = i === 4 ? .52 : [.7, .82, .78, .6][i];
        F.push(c.fita({ tipo: 'sombra', n: 16, cor: o.cor, larg: u => (.088 - .05 * u) * o.esc * Math.min(1, .25 + u * 6) * (1 + .13 * Math.sin(u * 9)), fn: (u, tt, q) => { palma(q);
        const a = .35 + 1.75 * s.fecha, cu = a * u, abre = Math.min(1, u * 5);
        q.addScaledVector(dd, -.1 * (1 - abre) * o.esc).addScaledVector(x, (w * .34 * (1 - .3 * s.fecha) * (.35 + .65 * abre) + w * .34 * u * (1 - s.fecha)) * o.esc).addScaledVector(dd,
        Math.sin(cu) / a * comp * o.esc * 1.3).addScaledVector(n, (Math.cos(cu) - 1) * comp * .42 * o.esc + .1 * Math.sin(u * 3));
        if (i === 4) q.addScaledVector(x, .5 * u * o.esc * (.4 + .6 * s.fecha)); } })); }
      const br = c.fita({ tipo: 'sombra', n: 18, cor: o.cor, larg: (u) => (.04 + .2 * Math.sin(Math.min(1, u * 9) * 1.57) - .1 * Math.exp(-Math.pow((u - .3) / .12, 2)) + .14 * u) * o.esc,
        fn: (u, tt, q) => { palma(base0); q.copy(base0).addScaledVector(dd, (.2 - u * 2) * ez).addScaledVector(x, .08 * ez * Math.sin(u * 5 + tt * 3)).addScaledVector(n, u * .3 * ez); },
        alfaU: (u) => 1 - u * u }); F.push(br);
      const e1 = t + dura * o.agarra; c.vai(t, e1, k => { s.chega = sai(k); s.fecha = Math.max(0, (k - .7) / .3) * .9; });
        c.vai(e1, t + dura, k => { s.fecha = .9; if (o.leva) { p.copy(alvo).lerp(o.leva, suave(k)); } else s.chega = 1 - suave(k); });
        c.vai(t + dura * .82, t + dura + .1, k => { for (const f of F) f.alfa = 1 - k; if (k >= 1) for (const f of F) f.morto = 1; });
      c.jorra(t, t + dura, K.sombra({ t: [.08, .2] }), 60, q => { palma(base0); bola(base0, .16 * ez, .3)(q); });
        if (o.luz) c.jorra(t, t + dura, K.po(o.luz, { t: [.012, .03] }), 50, q => { palma(base0); bola(base0, .2 * ez, .3)(q); });
    }); return c;
  };

  // ================================================================ os que guardam
  // pedras em volta de uma tabuleta, todas numa malha só: põe(i, k, afunda) as faz crescer
  const rochas = E.rochas = (L, n, cor, alto) => {
    const im = new THREE.InstancedMesh(E.pecaGeo('pedra'), E.luzida({ solido: 1, aura: cor, brilho: .3, k: 1.1, pad: 1, cor: '#bcae98' }), n), o3 = new THREE.Object3D(),
      D = [...Array(n)].map((_, i) => ({ u: i / n + .02, e: rr(.15, .27) * (alto || 1), h: 1 + .5 * (i % 2), g: new THREE.Euler(r() * 6, r() * 6, r() * 6) }));
    im.frustumCulled = false; im.renderOrder = 1020; im.onBeforeRender = E.vePano; im.pedras = D;
      im.poe = (i, k, fundo) => { const d = D[i], e = Math.max(.001, d.e * k) * L.esc;
      o3.position.copy(L.naBorda(d.u, L.deitada ? 0 : -.05, tm)).addScaledVector(L.z, (-.12 + .14 * k - (fundo || 0)) * L.esc); o3.rotation.copy(d.g); o3.scale.set(e, e * d.h, e); o3.updateMatrix();
      im.setMatrixAt(i, o3.matrix); im.instanceMatrix.needsUpdate = true; }; for (let i = 0; i < n; i++) im.poe(i, 0); return im;
  };
  def('firme', { dura: 1.2, contato: .5, faz(c) {                           // a pedra cresce em volta: rochas brotam da mesa e cerram a borda
    const L = c.A, n = 16, im = c.poe(rochas(L, n, c.luz));
    for (let i = 0; i < n; i++) { const t = .02 + .3 * Math.abs(((i / n + .25) % 1) - .5) * 1.4; c.vai(t, t + .22, k => im.poe(i, mola(k)));
      c.em(t + .05, () => { const p = L.naBorda(im.pedras[i].u, 0, new V3()); c.graos(K.poeira(c3('#a8977e'), { t: [.08, .16] }), 5, bola(p, .05, .8));
      c.graos(K.lasca(c3('#a8977e'), { t: [.02, .05] }), 3, leque(p, L.z, .8, [1, 2.4])); }); }
    c.em(.12, () => c.treme(.3, .4)); c.em(.5, () => c.treme(.35, .2)); c.vai(.5, .8, k => { im.material.brilho = .3 + 2.2 * vaiVolta(k); }); halo(c, .48, .6, L, { luz: 1.3 });
      sinalEm(c, .3, .75, 'muro', L, { esc: .3 });
    c.vai(.85, 1.2, k => { im.material.k = 1.1 * (1 - k); for (let i = 0; i < n; i++) im.poe(i, 1, .06 * k); });
      c.jorra(.85, 1.1, K.poeira(c3('#b5a488'), { t: [.05, .12] }), 60, p => { pinta(p, L.naBorda(r(), pm(.06), tm)); });
  } });
  def('muralha', { dura: 1.35, contato: .65, faz(c) {                       // blocos caem um a um entre as duas e fazem o muro
    const n = 11, L = c.A, up = L.deitada ? U : L.y.clone(), d = L.rumo(c.B.p), x = L.deitada ? new V3().crossVectors(d, U).normalize() : L.x.clone(),
      p0 = L.deitada ? L.sob().addScaledVector(d, Math.abs(d.x) > .7 ? .68 : .84) : L.em(0, -.74, .3),
      im = c.poe(new THREE.InstancedMesh(E.pecaGeo('bloco'), E.luzida({ solido: 1, aura: c.luz, brilho: .25, k: 1.1, pad: 1, cor: '#b08a58' }), n)), o3 = new THREE.Object3D(), B = [];
    im.frustumCulled = false; im.renderOrder = 1020; im.onBeforeRender = E.vePano;
      for (const [linha, q] of [[0, 4], [1, 3], [2, 4]]) for (let i = 0; i < q;
      i++) B.push({ x: (i - (q - 1) / 2) * .345, y: .1 + linha * .2, t: .02 + linha * .16 + i * .035 + r() * .02, g: pm(.06), e: r() });
      const q0 = base(x, up, new V3().crossVectors(x, up)), q1 = new THREE.Quaternion(), eu = new THREE.Euler();
    c.sempre(t => { B.forEach((b, i) => { const k = T.prende((t - b.t) / .15, 0, 1), q = T.prende((t - b.t - .15) / .2, 0, 1);
      o3.position.copy(p0).addScaledVector(x, b.x).addScaledVector(up, b.y + 1.5 * (1 - k * k) + .04 * Math.abs(Math.sin(q * 6)) * (1 - q));
      o3.quaternion.copy(q0).multiply(q1.setFromEuler(eu.set((1 - k) * (b.e - .5) * 2, b.g, (1 - k) * (b.e - .5)))); o3.scale.setScalar(k > 0 ? 1 : .0001); o3.updateMatrix();
      im.setMatrixAt(i, o3.matrix); }); im.instanceMatrix.needsUpdate = true; });
    for (const b of B) c.em(b.t + .15, () => { const p = p0.clone().addScaledVector(x, b.x).addScaledVector(up, b.y - .08);
      c.graos(K.poeira(c3('#cdb893'), { t: [.05, .12] }), 5, bola(p, .1, .7)); c.treme(.09, .1); }); c.anel(.65, p0.clone().addScaledVector(L.z, .02), { larg: 1.6 });
      c.vai(.62, .9, k => { im.material.brilho = .25 + .9 * vaiVolta(k); }); halo(c, .6, .55, c.A); c.vai(1, 1.35, k => { im.material.k = 1.1 * (1 - k); });
      c.jorra(1, 1.25, K.poeira(c3('#cdb893'), { t: [.05, .12] }), 90, p => pinta(p, tm.copy(p0).addScaledVector(x, pm(.7)).addScaledVector(up, rr(0, .6))));
  } });
  def('renasce', { dura: 1.45, contato: .85, faz(c) {                       // cinzas, a brasa, e a tabuleta inteira de novo entre duas asas de fogo
    const L = c.A, p = L.sob(.015); const mq = c.marca('queimado', { p: L.sob(-.003), larg: .85, alto: 1.3, c1: c3('#ff7a2a'), e: [0], alfa: 0 }); c.vai(0, .2, k => { mq.alfa = k; });
      c.vai(.2, .7, k => { mq.e[0] = 1.6 * k; }); c.vai(1.05, 1.45, k => { mq.alfa = 1 - k; });
    c.graos(K.cinza({ vida: [.5, .9], t: [.03, .08], g: .4 }), 60, daFace(L, .5));
      c.jorra(.1, .5, E.receita({ s: [16, 17, 3], t: [.02, .05], vida: [.35, .55], cor: [c3('#5a524c'), c3('#ff8a3a', 1.3), c3('#ffd08a', 2)], soma: .5 }), 120,
      q => { const a = r() * TAU, R = rr(.6, 1.1); c.noPlano(p, a, R, tm); pinta(q, tm); c.noPlano(p, a + .3, R, tm); q.vx = (tm.x - q.x) * 4; q.vy = (tm.y - q.y) * 4; q.vz = (tm.z - q.z) * 4;
      q.alvo = L.em(0, 0, .1).clone(); });
    c.luzinha(.35, .5, 'brilho', { p: L.em(0, 0, .12), larg: [.2, .55], c1: c3('#ff7a2a'), c2: c3('#ffe2a0'), luz: 2.2, ataque: .7 });
      for (const s of [-1, 1]) for (let i = 0; i < 7; i++) c.em(.6 + i * .018,
      () => { const a = .25 + i * .2, R = .95 - i * .07, f = c.fita({ tipo: 'seda', n: 18, cor: c3(i % 2 ? '#ff7a20' : '#ffbc4a'), luz: 1.9,
      larg: (u, q) => .1 * Math.sin(Math.min(1, q * 1.05) * Math.PI) + .004, a1: 0, fn: (u, tt, o) => { const w = u * (1 + .05 * Math.sin(tt * 9 + i));
      o.copy(L.em(s * .12, -.25, .1, tm)).addScaledVector(cam.lado, s * Math.sin(a + w * .5) * R * w).addScaledVector(cam.cima, Math.cos(a * 1.12) * R * w * .95 + .1).addScaledVector(cam.frente,
      .12 * w); } }); c.vai(.6 + i * .018, .95, k => { f.a1 = sai(k); }); c.vai(1.02, 1.42, k => { f.a0 = k; f.alfa = 1 - k; }); });
    c.em(.85, () => { c.clarao(c3('#ff9a3a'), .22, .3); c.graos(K.brasa({ g: -1.6 }), 90, daBorda(L, 1.1, .8)); petalas(c, 10, daFace(L, 1)); });
      c.anel(.85, L.em(0, 0, .05), { x: L.x, y: L.y, cor: c3('#ffa04a'), larg: 1.8 }); halo(c, .8, .6, L, { cor: c3('#ffa04a'), luz: 2.2, grosso: .16 });
  } });
  def('mao', { dura: 1.5, contato: .8, faz(c) {                             // a Mão do outro lado do vidro: a sombra enorme de um dedo, o toque, as ondas no vidro
    const L = c.B, a = L.em(0, 0, .1), cor = c3('#e6c48a'), s = { k: 0, a: 1 }, m = c.poe(E.peca('mao', { aura: cor, solido: 1, brilho: .12, k: 1.15, pad: 1 })); c.escurece(.55, .3);
    c.sempre(t => { const z = L.esc * .92, fora = 1 - s.k; m.position.copy(a).addScaledVector(cam.cima, 3.2 * fora * z).addScaledVector(cam.lado, 1.1 * fora * z).addScaledVector(cam.frente,
      (.9 * fora + .1) * z); m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(cam.lado, cam.cima, cam.frente)); m.rotateZ(-.42); m.rotateX(.42 + .25 * fora + .01 * Math.sin(t * 3));
      m.scale.setScalar(z); m.material.k = 1.15 * s.a; });
    c.vai(0, .8, k => { s.k = k < .75 ? suave(k / .75) * .9 : .9 + .1 * entra((k - .75) / .25); }); c.vai(.8, 1.4, k => { s.k = 1 - suave(k); s.a = 1 - k * k * k; });
      for (let i = 0; i < 3; i++) c.anel(.8 + i * .09, a, { olho: 1, larg: 2.4 - i * .5, cor, dura: .55, grosso: .03, irreg: .01, luz: 1.2 });
      c.em(.8, () => { c.treme(.7, .5); E.onda(a, { f: .05, raio: .8, dura: .8 }); c.escurece(0, .5); c.clarao(c3('#ffe6b0'), .2, .4);
      c.graos(K.poeira(c3('#8a6238')), 40, p => { const g = r() * TAU, w = rr(1, 3) * 2.5; c.noPlano(L.p, g, .4, tm); pinta(p, tm); p.vx = (tm.x - L.p.x) * w; p.vy = (tm.y - L.p.y) * w;
      p.vz = (tm.z - L.p.z) * w; }); c.graos(K.lasca(c3('#6a4524'), { t: [.015, .04] }), 40, leque(L.p, L.z, 1.2, [1.5, 3.5], .4)); }); halo(c, .8, .6, L, { cor });
  } });

  // ================================================================ os da mão
  // (de e para como pontos: o monte, a mão; com uma tabuleta: de onde ela está)
  const mao = c => (c.o.mao ? new E.Lugar(c.o.mao).p : !c.A.obj && c.o.para ? c.B.p : c.A.em(0, -1.2, .4)).clone(),
    monte = c => (c.o.monte ? new E.Lugar(c.o.monte).p : !c.A.obj && c.o.de ? c.A.p : c.A.em(.95, -.95, .2)).clone();
  const maoDela = (c, y) => (c.o.maoDela ? new E.Lugar(c.o.maoDela).p : !c.A.obj && c.o.de ? c.A.p : c.B.em(.2, y, .3)).clone();
  const folhasDe = (c, t0, t1, de, ate, o) => { o = o || {}; const L = c.pal, C = [[L.folha, L.corFolha], L.petalas[0], L.petalas[1]], z = E.longe(de),
    cur = (u, q) => q.copy(de).lerp(ate, u).addScaledVector(cam.frente, Math.sin(u * Math.PI) * .7 * z).addScaledVector(cam.cima, Math.sin(u * Math.PI) * (o.lado || .45) * z);
    C.forEach(([s, cr], i) => c.jorra(t0, t1, K.petala(s, cr, { vida: [.5, .8], g: 0, onda: 1.2, ar: 0, pousa: 0, t: s === 13 ? [.04, .1] : [.06, .13] }), (o.n || 60) / 3 * (i ? 1 : 1.4),
    (p, j, k) => { cur(suave(k) * .7, tm); p.x = tm.x + pm(.16) * z; p.y = tm.y + pm(.12) * z; p.z = tm.z + pm(.16) * z; p.vx = pm(.8) * z; p.vy = pm(.8) * z; p.vz = pm(.8) * z;
    const f = r() * TAU, R = rr(.06, .24) * z; p.alvo = (q, w, out) => { cur(Math.min(1, .25 + suave(k) * .6 + w * .5), out);
    out.addScaledVector(cam.lado, Math.cos(f + w * 9) * R).addScaledVector(cam.cima, Math.sin(f + w * 9) * R); return out; }; }));
    const f = [0, 1, 2].map(i => c.fita({ tipo: 'seda', n: 26, cor: i ? c.luz : CLARO, luz: 1.2, larg: (u, s) => .07 * z * Math.sin(s * Math.PI), a1: 0, comp: 2, fn: (u, t, q) => { cur(u, q);
    const a = u * 14 + i * 2.1 - t * 5; q.addScaledVector(cam.lado, Math.cos(a) * .17 * z).addScaledVector(cam.cima, Math.sin(a) * .17 * z); } }));
    c.vai(t0, t1 + .1, k => f.forEach(w => { const e = suave(k) * 1.45; w.a1 = Math.min(1, e); w.a0 = Math.max(0, e - .45); })); c.em(t1 + .1, () => f.forEach(w => { w.morto = 1; })); };
  def('compra', { dura: 1.05, contato: .6, faz(c) {                         // a tabuleta vem do monte num vento de folhas do povo
    const a = monte(c), b = mao(c), z = E.longe(b); if (c.A.obj) sinalEm(c, 0, .55, 'asa', c.A, { esc: .32, ri: .4 }); c.em(0, () => c.graos(K.po(c.luz), 24, bola(a, .15, 1)));
      folhasDe(c, .05, .5, a, b, { n: 110 }); c.anel(.6, b, { olho: 1, larg: .9 * z, dura: .35, luz: 1.1 });
      c.em(.6, () => { petalas(c, 22, bola(b, .1 * z, 1.8 * z)); c.graos(K.faisca(c.luz, { g: 1 }), 14, bola(b, .1 * z, 1.4 * z)); });
  } });
  def('fio', { dura: 1.35, contato: .8, faz(c) {                            // o novelo rola, e o fio vermelho traz a mais forte do monte
    const a = E.noTampo(monte(c), .1), b = E.noTampo(mao(c), .1), cor = c3('#ff4a62'), m = c.poe(E.peca('novelo', { aura: c3('#ff9a9a'), solido: 1, brilho: .6, k: 0 })),
      P = [b, E.noTampo(c.A.em(-.6, -.7, 0), .1), E.noTampo(c.M, .1), E.noTampo(c.A.em(.8, -.3, 0), .1), a], cv = new THREE.CatmullRomCurve3(P.map(p => p.clone().setY(Math.max(p.y, E.chao + .16))),
      false, 'centripetal'), po = (u, o) => cv.getPoint(u, o); m.scale.setScalar(.8); c.vai(0, .12, k => { m.material.k = 1.1 * k; });
    const f = c.fita({ tipo: 'risco', n: 56, cor, luz: 1.3, larg: .05, a1: 0, fn: (u, t, o) => { po(u, o); o.y = Math.max(E.chao + .03, o.y - .12 + .02 * Math.sin(u * 40)); } });
      c.vai(.05, .5, k => { const e = suave(k); po(e, m.position); m.rotation.set(-e * 12, e * 5, -e * 9); f.a1 = e; m.scale.setScalar(.8 * (1 - .55 * e)); });
      c.em(.5, () => c.graos(K.po(cor), 26, bola(a, .15, 1))); c.vai(.5, .62, k => { m.material.k = 1.1 * (1 - k); });
    c.em(.52, () => { const q = c.cartao('brilho', { p: a, larg: .34, c1: cor, c2: c3('#ffb0a8'), luz: 1.1 });
      c.vai(.52, .8, k => { const e = suave(k); f.a1 = 1 - e; po(1 - e, q.p); if (r() < .7) c.graos(K.po(cor), 2, bola(q.p.clone(), .06, .5)); if (k >= 1) q.morto = 1; }); });
      c.anel(.8, b, { olho: 1, cor, larg: .9, dura: .35 }); c.em(.8, () => c.graos(K.faisca(cor, { g: 1 }), 26, bola(b, .1, 1.8)));
  } });
  def('guia', { dura: 1.5, contato: 1.05, faz(c) {                          // uma barca pequena atravessa a mesa com a tabuleta dentro, a lanterna na proa
    const a = (c.o.submundo ? new E.Lugar(c.o.submundo).p : c.flutua ? c.B.em(-.3, -.5, 0) : c.A.em(1.5, .55, 0)).clone(), b = E.noTampo(mao(c), .12),
      cv = (a.copy(E.noTampo(a, .1)), new THREE.QuadraticBezierCurve3(a, a.clone().lerp(b, .5).addScaledVector(cam.lado, -.75).setY(E.chao + .1), b)), g = new THREE.Group(),
      m = E.peca('barca', { aura: c.luz, solido: .95, brilho: .6, k: 0 }), tb = E.peca('cartinha', { aura: c.luz, solido: 1, brilho: .3, k: 0, cor: c.cor }); tb.scale.setScalar(.27);
      tb.position.set(-.05, .12, 0); tb.rotation.set(0, .4, .12); g.add(m, tb); c.poe(g); g.scale.setScalar(1.12);
    const agua = c.marca('ondas', { p: a.clone(), larg: .8, alto: 1, soma: .6, c1: c3('#3f8fb0'), c2: c3('#d2f4ff'), luz: 1.1 }); c.vai(0, .18, k => { m.material.k = tb.material.k = 1.1 * k; });
      const p = new V3(), q = new V3(), lz = c.cartao('brilho', { p: a, larg: .5, c1: c3('#ffb04a'), c2: CLARO, luz: 1.6 });
    c.vai(0, 1.05, (k, t) => { const e = suave(k); cv.getPoint(e, p); cv.getTangent(Math.min(e + .01, 1), q); g.position.copy(p).setY(p.y + .03 * Math.sin(t * 7));
      g.rotation.set(.09 * Math.sin(t * 6), Math.atan2(-q.z, q.x), .05 * Math.sin(t * 5)); agua.p.copy(p).setY(E.chao + .008); agua.k = (t * 1.6) % 1; agua.alfa = .8;
      lz.p.copy(g.localToWorld(tm.set(.46, .36, 0))); });
    for (const s of [-1, 1]) { const f = c.fita({ tipo: 'seda', n: 30, cor: c3('#a8e4ff'), luz: 1.2, plano: U.clone(), larg: (u, w) => .06 * (1 - w) + .01, a1: 0, comp: 3, alfaU: (u, w) => w,
      fn: (u, t, o) => { cv.getPoint(u, o); cv.getTangent(u, q); const e = Math.max(0, f.a1 - u); o.x += -q.z / q.length() * s * (.1 + e * .5); o.z += q.x / q.length() * s * (.1 + e * .5);
      o.y = E.chao + .012; } }); c.vai(0, 1.05, k => { f.a1 = suave(k); f.a0 = Math.max(0, f.a1 - .4); }); c.vai(1.05, 1.4, k => { f.alfa = 1 - k; }); }
    c.jorra(.05, 1, K.gota(c3('#a8e4ff'), { t: [.012, .03] }), 60, o => { bola(g.localToWorld(tm.set(.5, -.08, 0)).clone(), .05, 1)(o); });
      c.jorra(0, .9, K.fumaca(c3('#8fb0b8'), { alfa: .16, g: 0 }), 24, o => { bola(p.clone().setY(.08), .3, .3)(o); });
      c.vai(1.05, 1.42, k => { m.material.k = tb.material.k = 1.1 * (1 - k); agua.alfa = .8 * (1 - k); lz.alfa = 1 - k; }); c.em(1.05, () => c.graos(K.po(c.luz), 40, bola(b, .2, 1.2)));
      c.anel(1.05, b, { olho: 1, larg: .9, dura: .35 });
  } });
  def('furto', { dura: 1.35, contato: .7, faz(c) {                          // uma mão de sombra entra pela mão do outro e traz uma
    const a = maoDela(c, .75), b = mao(c), za = E.longe(a), zb = E.longe(b), tb = c.poe(E.peca('cartinha', { aura: c3('#b48cff'), solido: 1, brilho: .45, k: 0, cor: '#5a2f52' }));
      tb.scale.setScalar(.34 * za); tb.quaternion.copy(daTela()); tb.position.copy(a); maoDe(c, .02, 1.05, b, a, { agarra: .42, leva: b, esc: 1.15, n: cam.frente.clone() });
      c.vai(.3, .46, k => { tb.material.k = 1.1 * k; }); c.em(.46, () => { c.graos(K.sombra(), 26, bola(a, .15, 1)); c.treme(.15, .15); });
    c.vai(.46, 1.05, k => { const e = suave(k); tb.scale.setScalar(.34 * mix(za, zb, e)); tb.position.copy(a).lerp(b, e).addScaledVector(U, .2 * vaiVolta(k) * zb); tb.quaternion.copy(daTela());
      tb.rotateZ(.5 * Math.sin(k * 5)); }); c.jorra(.46, 1, K.po(c3('#b48cff')), 60, q => bola(tb.position.clone(), .1, .4)(q)); c.vai(1.05, 1.3, k => { tb.material.k = 1.1 * (1 - k); });
      c.em(1.05, () => c.graos(K.faisca(c3('#c9a6ff'), { g: 1 }), 24, bola(b, .1 * zb, 1.6 * zb)));
  } });
  const PECA_DE = { romano: 1, grego: 1, egipcio: 1, nordico: 1, asteca: 1, classico: 1, formigas: 1 };
  def('devora', { dura: 1.2, contato: .6, faz(c) {                          // duas fileiras de dentes fecham na beira da mão do outro
    // as mandíbulas saem de trás de quem devora, abrem no caminho e se fecham na beira da mão do outro: osso, bronze ou madeira pintada, com peso e sombra
    const a = c.flutua ? E.naTela(.30, .70, 4.9) : maoDela(c, .55), z = E.longe(a) * (c.flutua ? .60 : 1.05), de = c.A.em(0, .15, -.25).clone(), mk = l => c.poe(E.peca('maxila-' + (PECA_DE[c.povo] ? c.povo : 'romano') + l, { aura: c3('#ff9a5a'), solido: 1, brilho: .16, k: 1.1 })),
      cima = mk(''), baixo = mk('-b'), so = c.cartao('sombra', { p: a, larg: .2, alto: .2, soma: 0, c1: c3('#0a0402'), c2: c3('#0a0402'), alfa: 0, perto: -.5 * z }), P = de.clone(), qb = new THREE.Quaternion(), qx = new THREE.Quaternion(), X1 = new V3(1, 0, 0); let ab = .05, es = .3, vira = 0;
    const poe = () => { qb.copy(daTela()); for (const [m, s] of [[cima, 1], [baixo, -1]]) { m.position.copy(P).addScaledVector(cam.cima, s * (.05 + .12 * ab) * es); m.quaternion.copy(qb).multiply(qx.setFromAxisAngle(X1, .20 - s * .50 * ab)); if (s < 0) m.rotateZ(Math.PI); m.rotateZ(s * vira); m.scale.set(es * .84, es, es); }
      so.p.copy(P).addScaledVector(cam.cima, -.12 * es); so.larg = .78 * es; so.alto = .62 * es; };
    c.vai(0, .30, k => { P.copy(de).lerp(a, suave(k)).addScaledVector(cam.frente, .5 * vaiVolta(k)); es = mix(.30, 1, suave(k)) * z; ab = mix(.05, 1, sai(k)); vira = -.12 * (1 - k); so.alfa = .5 * k; poe(); });
    c.vai(.30, .50, k => { ab = 1 + .14 * suave(k); vira = .035 * Math.sin(k * 22); P.copy(a).addScaledVector(cam.cima, .07 * z * suave(k)); poe(); });
    c.vai(.50, .60, k => { ab = 1.14 * (1 - entra(k)); vira = 0; P.copy(a).addScaledVector(cam.cima, .07 * z * (1 - entra(k))); poe(); });
    c.em(.60, () => { c.treme(.55, .3); E.onda(a, { f: -.02, raio: .3 }); c.graos(K.lasca(c.cor.clone().lerp(CLARO, .3)), 40, leque(a, cam.frente, 1.5, [1.2, 3.2], .22)); c.graos(K.poeira(c3('#c9b088')), 14, bola(a, .25 * z, .9)); });
    // mastiga duas vezes, com um puxão, e volta para trás da sua dona
    c.vai(.70, .82, k => { ab = .22 * vaiVolta(k); vira = .06 * Math.sin(k * 9); poe(); }); c.vai(.82, .93, k => { ab = .16 * vaiVolta(k); vira = -.05 * Math.sin(k * 9); poe(); });
    c.vai(.93, 1.2, k => { P.copy(a).lerp(de, entra(k)); es = z * (1 - .75 * entra(k)); ab = .04; so.alfa = .5 * (1 - k); poe(); if (k >= 1) cima.visible = baixo.visible = false; });
  } });

  // ================================================================ os que ficam para depois
  def('presagio', { dura: 1.4, contato: .75, faz(c) {                       // uma estrela se risca, sobe e fica pairando sobre o monte
    const a = c.A.em(0, 0, .2), b0 = monte(c), z = E.longe(b0), b = b0.addScaledVector(cam.cima, .3 * z), s = c.sinal(E.sinal('estrela'), { p: a, esc: .36, luz: 1.8 });
      c.luzinha(0, 1, 'disco', { p: a.clone(), larg: [.5, .56], c1: c.luz, c2: CLARO, luz: 1.2, e: [24, .5, MOTIVO[c.povo]] }); c.vai(0, .36, k => { s.k = suave(k); });
      c.vai(.4, .75, k => { const e = suave(k); s.p.copy(a).lerp(b, e).addScaledVector(cam.frente, .5 * vaiVolta(k)); s.esc = mix(.36, .2 * z, e); s.rot = e * TAU; });
      c.jorra(.4, .75, K.po(c.luz), 70, q => bola(s.p.clone(), .06, .4)(q));
    c.em(.75, () => { c.graos(K.faisca(c.luz, { g: .6 }), 26, bola(b, .06 * z, 1.4 * z)); });
      c.luzinha(.75, .6, 'raios', { p: b, larg: [.35 * z, .6 * z], c1: c.luz, c2: CLARO, luz: 1.4, e: [5, 2.6, .1] });
      c.vai(.75, 1.4, (k, t) => { s.p.copy(b).addScaledVector(U, .03 * z * Math.sin(t * 5)); s.rot = TAU + k * .5; s.alfa = 1 - entra(k); });
      c.em(.75, () => { if (c.o.fica !== false && c.o.pousa) c.pousado = E.poe('sinal', c.o.pousa, { sinal: 'estrela', povo: c.povo }); });
  } });
  const MOTIVO = E.MOTIVO = { romano: 0, grego: 1, egipcio: 2, nordico: 3, asteca: 4, classico: 5, formigas: 5 };
  def('estandarte', { dura: 1.35, contato: .55, faz(c) {                    // a haste crava ao lado, o pano se abre e ondeia com o sinal do povo
    const L = c.A, p = L.deitada ? L.em(.68, -.2, -.05).clone() : L.em(-.3, -.5, -.1).clone(), m = c.poe(E.peca('haste', { aura: c.luz, solido: .95, brilho: .8, k: 1.1 })),
      inc = cam.cima.clone().multiplyScalar(.75).add(U.clone().multiplyScalar(.7)).normalize(); const poe = h => { m.quaternion.setFromUnitVectors(U, inc); m.position.copy(p).addScaledVector(inc, h);
      }; m.scale.setScalar(.95); c.vai(0, .26, k => { poe(1.6 * (1 - entra(k))); });
      c.em(.26, () => { c.treme(.25, .2); c.graos(K.poeira(c3('#b89a78')), 10, bola(p, .05, 1.1)); c.graos(K.faisca(c.luz), 16, leque(p, inc, 1.2, [.8, 2.2])); });
    const x = cam.lado.clone(), topo = () => p.clone().addScaledVector(inc, 1.18 * .95); let abre = 0; const pano = [0].map(() => c.poe(bandeira(c.cor, c.luz)))[0];
      pano.quaternion.copy(base(x, inc, new V3().crossVectors(x, inc))); c.sempre(() => { pano.position.copy(topo()); pano.material.uniforms.uK.value = abre; });
      c.vai(.26, .55, k => { abre = mola(k); });
    c.em(.55, () => { const s = c.sinal(E.sinal(SINAL[c.povo]), { p: topo().addScaledVector(inc, -.34).addScaledVector(cam.frente, .07), x, y: inc, esc: .17, luz: 1.6, larg: .045,
      cor: c3('#ffe2a0') }); c.vai(.5, .75, k => { s.k = k; }); c.vai(1.05, 1.35, k => { s.alfa = 1 - k; }); }); cresce(c, .55, L);
      c.vai(1.02, 1.35, k => { m.material.k = 1.1 * (1 - k); pano.material.uniforms.uAl.value = 1 - k; });
      for (let i = 0; i < 2; i++) c.em(.55 + i * .15, () => c.graos(K.po(c.luz), 14, bola(topo().addScaledVector(inc, -.3), .25, .5)));
  } });
  const SINAL = E.SINAL_DO_POVO = { romano: 'coroa', grego: 'espada', egipcio: 'wedjat', nordico: 'no', asteca: 'sol', classico: 'estrela', formigas: 'formiga' };
  const bandeira = E.bandeira = (cor, luz) => {
    const g = new THREE.PlaneGeometry(.56, .78, 14, 18); g.translate(0, -.39, 0);
    const m = new THREE.Mesh(g, E.material({ depthWrite: true,
      uniforms: E.U({ uK: { value: 0 }, uAl: { value: 1 }, uC: { value: cor }, uL: { value: luz } }, 'uSol'), vertexShader: `
uniform float uK;
uniform float uT;
varying vec3 vP;
varying vec2 vQ;
void main() {
  vec3 p = position;
  vQ = uv;
  float d = -p.y / .78;
  p.y *= max(uK, .02);
  p.z += (.05 * sin(p.x * 9. + uT * 5.) + .07 * sin(d * 7. - uT * 6. + p.x * 3.)) * d;
  p.x *= 1. + .05 * sin(d * 5. - uT * 4.) * d;
  vec4 w = modelMatrix * vec4(p, 1.);
  vP = w.xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}
`, fragmentShader: `
varying vec3 vP;
varying vec2 vQ;
uniform float uAl;
uniform vec3 uC;
uniform vec3 uL;
uniform vec3 uSol;
${E.GLSL_RUIDO}
${E.GLSL_SAI}
void main() {
  vec2 q = vQ * 2. - 1.;
  if (vQ.y < .13 && abs(fract(vQ.x * 3.) - .5) * .26 > vQ.y) discard;
  vec3 N = normalize(cross(dFdx(vP), dFdy(vP)));
  if (dot(N, cameraPosition - vP) < 0.) N = -N;
  float l = .3 + .9 * max(dot(N, uSol), 0.) + .25 * pow(1. - abs(dot(N, normalize(cameraPosition - vP))), 2.);
  vec2 b = abs(q);
  float o = step(.82, b.x) * step(b.x, .9) + step(.88, q.y) * step(q.y, .94) + step(q.y, -.62) * step(-.68, q.y);
  vec3 tr = rui(vQ * vec2(5., 7.));
  vec3 c = mix(uC * (.75 + .5 * tr.x), uL * .75, clamp(o, 0., 1.)) * l;
  gl_FragColor = sai(c, uAl, 0.);
}
` })); m.userData.minha = 1; m.renderOrder = 1021; m.frustumCulled = false; m.onBeforeRender = E.vePano; return m; };
  def('maldicao', { dura: 1.5, contato: .85, faz(c) {                       // um corvo de tinta atravessa a mesa e pousa no monte do outro
    const a = c.A.em(0, .1, .3).clone(), b = (c.o.monteDela ? new E.Lugar(c.o.monteDela).p.addScaledVector(U, .2) : !c.B.obj && c.o.para ? c.B.p : c.B.em(.05, .42, .16)).clone(),
      g = new THREE.Group(), mk = n => E.peca(n, { aura: c3('#8f7ad0'), solido: 1, brilho: .32, k: 0 }), co = mk('corvo'), e1 = mk('asa-corvo'), e2 = mk('asa-corvo'); e2.scale.z = -1;
      e1.position.set(.02, .08, .05); e2.position.set(.02, .08, -.05); g.add(co, e1, e2); g.scale.setScalar(1.25); c.poe(g); const P = [co, e1, e2], q = new V3(), ant = a.clone();
    c.graos(E.receita({ s: 25, t: [.1, .3], vida: [.3, .6], cor: c3('#140a20'), soma: 0, gira: 2 }), 16, bola(a, .15, .6)); c.vai(0, .2, k => P.forEach(m => { m.material.k = 1.1 * k; })); let asa = 0;
    c.vai(.05, .85, k => { const e = suave(k); q.copy(a).lerp(b, e).addScaledVector(cam.frente, 1.0 * vaiVolta(e)).addScaledVector(cam.lado, -.8 * vaiVolta(e)); const d = q.clone().sub(ant);
      g.position.copy(q); if (d.lengthSq() > 1e-7) { d.normalize(); const z = new V3().crossVectors(d, cam.cima.clone().add(cam.frente)).normalize();
      g.quaternion.copy(base(d, new V3().crossVectors(z, d), z)); } ant.copy(q); asa = k > .82 ? .5 : .15 + .8 * Math.sin(k * 34); e1.rotation.x = -asa; e2.rotation.x = asa;
      if (r() < .7) c.graos(K.petala(12, '#1c1630', { t: [.07, .13], pousa: .5, vida: [.6, 1] }), 1, bola(q.clone(), .1, .5)); c.graos(K.sombra({ t: [.06, .14] }), 2, bola(q.clone(), .08, .2)); });
    c.vai(.85, 1.2, k => { g.position.copy(b).setY(b.y + .03 * Math.abs(Math.sin(k * 12)) * (1 - k)); g.quaternion.copy(base(cam.lado.clone(), cam.cima.clone(), cam.frente.clone()));
      g.rotateY(-.5); const f = suave(Math.min(1, k * 2.5)); e1.rotation.x = -.5 + 1.75 * f; e2.rotation.x = .5 - 1.75 * f; });
    c.em(.85, () => { c.treme(.15, .2); c.graos(E.receita({ s: 25, t: [.08, .26], vida: [.4, .8], cor: c3('#120822'), soma: 0, gira: 2 }), 14, bola(b, .2, .8));
      c.marca('molhado', { p: c.flutua ? c.B.em(.05, .38, .042) : b.clone().setY(E.chao + .005), larg: .5, alto: 1, alfa: .9, c1: c3('#5a3a9a'), c2: c3('#0a0414'), e: [.7], dura: 2.6 }); });
      c.anel(.85, b, { olho: 1, cor: c3('#8a5cff'), larg: 1.1 }); c.vai(1.18, 1.5, k => P.forEach(m => { m.material.k = 1.1 * (1 - k); }));
      c.jorra(1.18, 1.4, K.sombra({ t: [.05, .13] }), 60, p => E.daPeca(P[(r() * 3) | 0], .2, .3)(p));
  } });
  const olhar = (c, L, o) => { const p = L.em(0, .05, .28), q = c.cartao('olho', { p, larg: .62, alto: .62, soma: 0, c1: o.cor, c2: c3('#fff3dc'), luz: 1.05, e: [0, 0, 0] });
    c.vai(o.t, o.t + .28, k => { q.e[0] = mola(k); q.larg = mix(.4, .62, sai(k)); }); c.vai(o.t + .3, o.t + .75, k => { q.e[1] = Math.sin(k * TAU) * .8; q.e[2] = -.4 * vaiVolta(k); });
    c.vai(o.f, o.f + .2, k => { q.e[0] = 1 - suave(k); q.alfa = k > .8 ? (1 - k) * 5 : 1; });
    c.luzinha(o.t, o.f - o.t + .2, 'raios', { p, larg: [.7, 1.15], c1: o.cor, c2: CLARO, luz: 1.1, e: [7, 2.8, .3], perto: -.05, ataque: .3 }); return q; };
  def('visao', { dura: 1.3, contato: .45, faz(c) {                          // um olho se abre sobre a tabuleta de costas, procura e vê
    olhar(c, c.B, { t: .05, f: 1.02, cor: c.luz.clone().lerp(OURO, .4) });
      c.em(.3, () => { const s = c.cartao('brilho', { p: c.B.em(0, .6, .06), x: c.B.x, y: c.B.y, larg: .52, alto: .07, c1: c.luz, c2: CLARO, luz: 2 });
      c.vai(.3, .9, k => { s.p.copy(c.B.em(0, .64 * Math.cos(k * TAU), .06)); s.alfa = vaiVolta(k); }); }); halo(c, .4, .7, c.B, { luz: 1.3 });
      c.jorra(.1, .9, K.po(c.luz, { g: -.2 }), 50, daBorda(c.B, .2, .3));
  } });
  def('aberta', { dura: 1.5, contato: .6, faz(c) {                          // o Olho de Hórus: riscado em ouro no meio da mesa, enorme, e já não fecha
    const p = c.meio(c.flutua ? .35 : .1), L = maoDela(c, .95); c.escurece(.35, .3); const s = c.sinal(E.sinal('wedjat'), { p, esc: .95, cor: c3('#5ad0ff'), luz: 1.7, larg: .05, junto: .3 }),
      s2 = c.sinal(E.sinal('wedjat'), { p: p.clone().addScaledVector(cam.frente, .02), esc: .95, cor: OURO, luz: 1.4, larg: .022, junto: .3 });
      c.vai(0, .6, k => { s.k = suave(k); s2.k = suave(Math.max(0, k * 1.1 - .1)); }); c.vai(1.05, 1.5, k => { s.alfa = s2.alfa = 1 - k; s.esc = s2.esc = .95 * (1 + .08 * k); });
      c.em(1.1, () => c.escurece(0, .4));
    c.luzinha(.55, .85, 'raios', { p: p.clone().addScaledVector(cam.cima, .12), larg: [.8, 1.9], c1: c3('#7adcff'), c2: CLARO, luz: 1.4, e: [6, 2.4, .1] });
      c.em(.6, () => { c.clarao(c3('#7adcff'), .25, .35); c.graos(K.po(OURO), 70, bola(p.clone().addScaledVector(cam.cima, .12), .3, 2.4)); });
      for (let i = 0; i < 5; i++) fio2(c, .62 + i * .04, .3, () => p, () => L.clone().addScaledVector(cam.lado, (i - 2) * .25), c3('#7adcff'), { lado: .3, larg: .035 });
  } });
  def('primeira', { dura: 1.35, contato: .75, faz(c) {                      // a marca do polegar no barro: o primeiro desenho do mundo, e dele salta o poder
    const L = c.A, p = L.em(0, .05, .06), P = []; for (let i = 0; i < 6; i++) P.push(E.arco(0, -.12 + i * .02, .12 + i * .13, -.35 - i * .03, Math.PI + .35 + i * .03, 26, .16 + i * .15));
      P.push(...[0, 1, 2].map(i => E.arco(0, -.35 - i * .14, .3 + i * .13, Math.PI + .5, TAU - .5, 14, .16 + i * .05)));
      sinalEm(c, .22, 1.05, P, L, { p, esc: .42, cor: c3('#ffb06a'), larg: .036, ri: .4, junto: .15 });
    c.em(.2, () => { c.treme(.25, .2); c.graos(K.poeira(c3('#c58a5a')), 18, daFace(L, .8)); });
      c.luzinha(.2, .4, 'brilho', { p, x: L.x, y: L.y, larg: [.5, .8], c1: c3('#ff9a5a'), c2: CLARO, luz: 1.4 });
      c.jorra(.3, .75, K.petala(26, '#e6b27a', { t: [.03, .07], g: -.8, pousa: 0, vida: [.4, .8] }), 70, daFace(L, .4)); const n = c.o.mao ? new E.Lugar(c.o.mao).p : null;
      if (n) fio(c, .35, .4, n, () => L.em(0, 0, .1), { lado: .4 });
      for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; c.em(.75, () => c.graos(K.faisca(c.pal === 0 ? OURO : [OURO, c3('#5ad0ff'), c3('#ff6a4a'), c3('#8affb0'), c3('#c58bff')][i]), 10,
      leque(p, L.z.clone().addScaledVector(L.x, Math.cos(a)).addScaledVector(L.y, Math.sin(a)), .4, [1, 3]))); } c.anel(.75, p, { x: L.x, y: L.y, larg: 1.5, cor: c3('#ffb06a') });
      halo(c, .72, .55, L, { cor: c3('#ffb06a'), luz: 2 });
  } });

  // ================================================================ a chama
  const brasa = c => (c.o.braseiro ? new E.Lugar(c.o.braseiro).p : c.flutua ? E.noTampo(c.A.em(-.6, -1.15, 0), .1) : c.A.em(-1.15, -.55, .1)).clone();
  def('chama', { dura: 1.05, contato: .55, faz(c) { chamas(c, T.prende(c.f || 1, 1, 5), c3('#ff9a3a'), c3('#d2360a')); } });
  def('graca', { dura: 1.25, contato: .65, faz(c) {                         // a brasa que fica à espera: ouro por fora, branca por dentro
    chamas(c, 1, c3('#ffd05a'), c3('#ff7a1a')); const L = c.A, b = brasa(c), z = E.longe(b);
      c.luzinha(.6, .65, 'raios', { p: b.clone().addScaledVector(U, .15 * z), larg: [.4 * z, .75 * z], c1: OURO, c2: CLARO, luz: 1.5, e: [6, 2.6, .1] });
      sinalEm(c, .45, .8, 'chama', L, { esc: .32, cor: OURO, ri: .35 });
  } });
  function chamas(c, n, c1, c2) {                                           // línguas saltam da tabuleta e pousam no braseiro, uma por chama
    const L = c.A, b = brasa(c), z = E.longe(b); halo(c, 0, .5, L, { cor: c1 }); c.jorra(0, .2, K.brasa(), 80, daFace(L, .6));
    for (let i = 0; i < n; i++) { const t = .06 + i * .07, a = L.em(rr(-.2, .2), rr(-.1, .3), .12).clone(), h = b.clone().addScaledVector(X, (i - (n - 1) / 2) * .1 * z);
      c.em(t, () => { const f = c.cartao('chama', { p: a, pe: .7, larg: .15, alto: 1.8, c1, c2, luz: 1.7, e: [1.7] }), g = c.cartao('brilho', { p: a, larg: .3, c1, c2: CLARO, luz: 1.3 }),
      v = new V3(); let an = a.clone(); c.vai(t, t + .46, k => { const e = suave(k), w = mix(1, z, e); f.larg = .15 * w; g.larg = .3 * w;
      f.p.copy(a).lerp(h, e).addScaledVector(cam.frente, .7 * z * vaiVolta(k)).addScaledVector(cam.cima, .35 * z * vaiVolta(k)); v.copy(f.p).sub(an); an = f.p.clone();
      f.eixo = cam.cima.clone().multiplyScalar(.6).addScaledVector(v, -14 * (1 - k)); g.p.copy(f.p); f.alfa = Math.min(1, k * 6); g.alfa = .8 * f.alfa;
      if (r() < .8) c.graos(K.brasa({ t: [.012, .03], vida: [.3, .6] }), 2, bola(f.p.clone(), .04, .3)); });
      c.em(t + .46, () => { f.eixo = null; c.graos(K.brasa({ g: -1.5 }), 20, bola(h.clone().setY(h.y + .05), .05, 1)); });
      c.vai(t + .46, t + .66, k => { f.larg = (.15 + .08 * vaiVolta(k)) * z; f.alto = 1.8 + .5 * vaiVolta(k); }); c.vai(.85, 1.04, k => { f.alfa = 1 - k; g.alfa = .8 * (1 - k); }); }); }
  }

  // ================================================================ a glória
  // a água da maré: uma lâmina com frente de espuma, que vem e volta
  const aguaDaMare = (w, h) => {
    const g = new THREE.PlaneGeometry(w, h, 44, 112); g.rotateX(-Math.PI / 2);
    const m = new THREE.Mesh(g, E.material({ depthWrite: false,
      uniforms: E.U({ uF: { value: 0 }, uAl: { value: 1 }, uM: { value: new THREE.Vector2(w, h) }, uCo: { value: c3('#0d5a78') }, uDir: { value: 1 } }, 'uSol'), vertexShader: `
uniform float uF;
uniform float uT;
uniform vec2 uM;
uniform sampler2D uR;
varying vec3 vP;
varying float vS;
varying float vH;
varying vec3 vN;
// a altura da água num ponto; a cara dela sai da mesma conta nos vizinhos (uma pele só, sem facetas)
vec2 alt(vec2 q) {
  float n = texture2D(uR, vec2(q.x * .09, uT * .03)).r, n2 = texture2D(uR, q * .11 + vec2(uT * .05, uT * .09)).g;
  float s = uF * 1.18 - (.5 - q.y / uM.y) - (n - .5) * .16, cr = exp(-pow((s - .075) / .05, 2.));
  return vec2(smoothstep(0., .075, s) * (.09 + .07 * (n2 - .5)) + cr * .27 * smoothstep(0., .03, s), s);
}
void main() {
  vec3 p = position;
  vec2 q = p.xz, a = alt(q);
  float e = .07;
  vN = normalize(vec3(alt(q - vec2(e, 0.)).x - alt(q + vec2(e, 0.)).x, 2. * e, alt(q - vec2(0., e)).x - alt(q + vec2(0., e)).x));
  vH = a.x;
  vS = a.y;
  p.y = vH;
  p.z -= exp(-pow((vS - .075) / .05, 2.)) * .12;
  vec4 w = modelMatrix * vec4(p, 1.);
  vP = w.xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}
`, fragmentShader: `
varying vec3 vP;
varying float vS;
varying float vH;
varying vec3 vN;
uniform float uAl;
uniform vec3 uCo;
uniform vec3 uSol;
uniform vec2 uM;
${E.GLSL_RUIDO}
${E.GLSL_SAI}
void main() {
  vec3 n = rui(vP.xz * .45 + vec2(uT * .03, uT * .1)), o = rui(vP.xz * 1.1 - vec2(uT * .06, -uT * .16));
  float bo = vS + (o.x - .5) * .035;
  float lat = smoothstep(uM.x * .5, uM.x * .38, abs(vP.x - modelX()));
  // à frente da onda, a sombra dela no tampo
  if (bo < 0.) { float sb = smoothstep(-.045, 0., bo); if (sb < .01) discard; gl_FragColor = sai(vec3(.012, .010, .008), sb * sb * .55 * uAl * lat, 0.); return; }
  vec3 N = normalize(normalize(vN) + vec3((n.x - .5) * .55 + (o.y - .5) * .3, 0., (n.y - .5) * .55 + (o.x - .5) * .3));
  vec3 V = normalize(cameraPosition - vP), H = normalize(V + uSol), R = reflect(-V, N);
  float fr = .04 + .96 * pow(1. - max(dot(N, V), 0.), 4.), sp = pow(max(dot(N, H), 0.), 90.);
  float ca = pow(o.y, 3.5) * 1.2 + pow(n.y, 6.);
  float es = smoothstep(.1, 0., bo) * (.45 + .8 * o.x) + smoothstep(.5, .8, o.y) * smoothstep(.36, .04, bo) * .55 + smoothstep(.17, .3, vH) * o.x;
  vec3 c = uCo * (.5 + .7 * max(dot(N, uSol), 0.)) + uCo * vec3(.5, 1.5, 1.7) * ca * .9 + vec3(1., .9, .72) * (sp * .8 + fr * exp(-pow((R.y - .6) * 3., 2.)) * .3);
  c = mix(c, vec3(.82, .93, .95), clamp(es, 0., 1.) * .85);
  float a = mix(.62, .97, clamp(es + fr * .4 + sp, 0., 1.)) * smoothstep(0., .02, bo) * uAl * lat;
  gl_FragColor = sai(c, a, 0.);
}
`.replace(/modelX\(\)/g, 'uX').replace('uniform vec2 uM;', 'uniform vec2 uM;\nuniform float uX;') })); m.material.uniforms.uX = { value: 0 };
    m.userData.minha = 1; m.renderOrder = 1016; m.frustumCulled = false; m.onBeforeRender = E.vePano; return m;
  };
  E.agua = aguaDaMare;
  def('mare', { dura: 1.5, contato: .7, faz(c) {                            // a água cobre a mesa e volta; a oferenda molhada brilha em dobro
    const al = (c.altar ? c.altar.p : c.M).clone(), H = 7.6, m = c.poe(aguaDaMare(5.6, H)), u = m.material.uniforms; m.position.set(al.x, E.chao + .015, al.z); u.uX.value = al.x;
      const zF = k => al.z + H / 2 - (k * 1.18 - .09) * H; c.vai(0, .78, k => { u.uF.value = suave(k) * .86; });
      c.vai(.86, 1.5, k => { u.uF.value = .86 * (1 - suave(k)); u.uAl.value = 1 - entra(k); });
    c.jorra(.1, .75, K.gota(c3('#c9f2ff'), { t: [.02, .06], g: 5 }), 190, (p, i, k) => { p.x = al.x + pm(1.8); p.z = zF(suave(k * .83 + .1) * .86) + pm(.1); p.y = .25; p.vy = rr(.8, 2.4);
      p.vz = -rr(.6, 1.8); p.vx = pm(.6); }); c.jorra(.1, .75, E.receita({ s: [15, 0], t: [.02, .06], vida: [.3, .7], cor: c3('#e8fbff'), soma: .7, alfa: .6, g: 1 }), 60,
      (p, i, k) => { p.x = al.x + pm(1.8); p.z = zF(suave(k * .83 + .1) * .86) + pm(.3); p.y = .2; p.vy = rr(0, .8); });
    c.em(.5, () => c.treme(.25, .5)); const pt = al.clone().setY(E.chao + .3);
      c.em(.7, () => { c.clarao(c3('#8fe4ff'), .2, .3); E.onda(pt, { f: .03, raio: .6 }); c.graos(K.gota(c3('#c9f2ff')), 50, leque(pt.clone().setY(.1), U, .9, [1.5, 3.4], .3));
      c.marca('molhado', { p: al.clone().setY(E.chao + .02), larg: 1.5, alto: 1.3, alfa: .8, c1: c3('#ffe2b0'), c2: c3('#0a1c24'), e: [.6], dura: 1.5 }); });
      for (const t of [.7, .92]) { c.luzinha(t, .5, 'raios', { p: pt, larg: [.4, 1.0], c1: OURO, c2: CLARO, luz: 1.0, e: [6, 2.4, .1] });
      c.anel(t, pt.clone().setY(E.chao + .14), { larg: 1.7, cor: c3('#9fe8ff') }); }
    c.luzinha(.72, .7, 'estrela', {}); c.em(.72, () => c.graos(E.receita({ s: 2, t: [.12, .26], vida: [.25, .5], cor: c3('#ffffff', 1.6), soma: 1, sobe: .4 }), 12, bola(pt, .3, 0)));
  } });
  def('oferenda', { dura: 1.35, contato: .6, faz(c) {                       // a glória dobra em chuva de ouro: uma ânfora se risca, transborda, e o altar enche
    const p = (c.altar ? c.altar.p : c.M).clone().setY(E.chao + .1), a = p.clone().addScaledVector(cam.cima, .75).addScaledVector(cam.frente, .35);
      const s = c.sinal(E.sinal('anfora'), { p: a, esc: .36, cor: OURO, luz: 1.6 }); c.vai(0, .3, k => { s.k = suave(k); }); c.vai(.3, .5, k => { s.rot = suave(k) * 2.2; });
      c.vai(1, 1.35, k => { s.alfa = 1 - k; });
    c.jorra(.42, 1.05, K.po(OURO, { s: [18, 19, 31, 1], t: [.03, .075], vida: [.6, .9], g: 5, onda: .3, vira: 9, pousa: 1.1, soma: .35, ar: .3, desce: .3 }), 210,
      q => { q.x = a.x + pm(.1) + .2 * s.x.x; q.y = a.y + pm(.05); q.z = a.z + pm(.1); q.vx = pm(.9); q.vz = pm(.9); q.vy = rr(0, 1); });
      const m = c.marca('poeiraouro', { p: p.clone().setY(E.chao + .09), larg: .7, alto: 1, soma: .3, c1: OURO, c2: CLARO, luz: 1.1, alfa: 0, e: [.1] });
      c.vai(.55, 1, k => { m.alfa = 1; m.e[0] = .1 + .7 * k; }); c.vai(1.05, 1.35, k => { m.alfa = 1 - k; });
    c.luzinha(.6, .7, 'raios', { p, larg: [.5, 1.3], c1: OURO, c2: CLARO, luz: 1.5, e: [6, 2.4, .1] }); halo(c, .55, .6, c.A, { cor: OURO });
  } });
  def('mordida', { dura: 1.15, contato: .5, faz(c) {                        // duas presas cravam no monte de glória do outro, e o ouro escorre
    const p = (c.o.gloria ? new E.Lugar(c.o.gloria).p : !c.B.obj && c.o.para ? c.B.p : c.B.em(.1, .3, .14)).clone(), z = E.longe(p), cor = c3('#a8ff5a');
      for (const s of [-1, 1]) { const f = c.fita({ tipo: 'risco', n: 14, cor: c3('#fff4dc'), luz: 1, larg: u => (.13 * Math.pow(1 - u, .7) + .003) * z,
      fn: (u, t, o) => { o.copy(p).addScaledVector(cam.lado, s * z * (.16 + .1 * Math.sin(u * 1.8))).addScaledVector(cam.cima, (.74 * (1 - u) + d.v) * z).addScaledVector(cam.frente,
      .2 * z * (1 - u)); } }), d = { v: 1 }; c.vai(0, .36, k => { d.v = .55 - .1 * suave(k); f.alfa = Math.min(1, k * 4); }); c.vai(.36, .5, k => { d.v = .45 * (1 - entra(k)); });
      c.vai(.78, 1.1, k => { d.v = .5 * suave(k); f.alfa = 1 - k; }); c.em(.5, () => c.graos(K.faisca(cor), 18, leque(p.clone().addScaledVector(cam.lado, s * .2 * z), cam.frente, 1.4, [.8, 2.6]))); }
    const cobra = c.sinal(E.sinal('serpente'), { p: p.clone().addScaledVector(cam.cima, .92 * z), esc: .34 * z, luz: 1.3, cor, larg: .07 * z }); c.vai(0, .32, k => { cobra.k = suave(k); });
    c.vai(.36, .5, k => { cobra.p.copy(p).addScaledVector(cam.cima, (.92 - .3 * entra(k)) * z); }); c.vai(.85, 1.12, k => { cobra.alfa = 1 - k; });
    c.em(.5, () => { c.treme(.4, .25); c.graos(K.po(OURO, { g: 3.5, onda: .4, vira: 8, pousa: .8, s: [18, 19, 31] }), 40, bola(p, .12, 1.6)); }); c.anel(.5, p, { olho: 1, cor, larg: 1.1 * z });
      c.jorra(.5, .95, K.gota(cor, { t: [.02, .05] }), 40, bola(p, .15, .5)); c.jorra(.5, 1, K.fumaca(c3('#5a8a3a'), { t: [.08, .16], alfa: .3 }), 20, bola(p, .1, .2));
  } });
  E.igual('gloriamenos', 'mordida');
})(window.T = window.T || {});
