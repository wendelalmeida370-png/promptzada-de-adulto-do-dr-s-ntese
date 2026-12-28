'use strict';
// ============================================================
//  Os efeitos (T.Efeitos): a caixa de ferramentas e a porta. Só se vê: nada aqui muda a partida.
//   toca(nome, { de, para, forca, povo, cor, tabuletas, … }) → { contato, fim, para() }
//      de / para: uma tabuleta (T.Tabuleta), um Object3D ou um ponto { x, y, z }; quem joga e quem recebe
//      contato: o instante em que o número muda · fim: acabou e já não deixou nada · nome sem desenho cai no 'padrao'
//   poe(nome, objeto, opcoes) → desfaz(): os que ficam (chama, brasas, aura, neve, poeira, firme, molhada, ferida)
//   prepara() → Promise (as duas texturas e os programas da placa) · limpa(): nada fica
//  Os arquivos, nesta ordem: efeitos.js · -forma · -pecas · -poderes · -poderes2 · -grandes · -arca, e depois oferendas.js · oferendas-coisas.js
//  Os arquivos, nesta ordem: efeitos.js · efeitos-forma.js · efeitos-pecas.js · efeitos-poderes.js · efeitos-grandes.js · efeitos-arca.js
//  Tudo o que voa sai numa chamada de desenho só (os grãos), os cartões de luz noutra, as fitas noutra, as marcas na mesa noutra.
//  Medidas: a tabuleta tem 1 de largura e 1,4 de altura; a mesa é o plano y = E.chao.
// ============================================================
(function (T) {
  const E = T.Efeitos = {};
  const V3 = THREE.Vector3, Cor = THREE.Color;
  E.chao = 0; E.contaErros = 0; E.lento = 1;
  const PASTA = E.PASTA = (T.RAIZ || '') + 'arte/efeitos/';
  const lisa = E.lisa = (a, b, x) => { const t = T.prende((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const mix = T.entre, TAU = Math.PI * 2;

  // o acaso do que só se vê (à parte do da partida)
  let sem = 20261223;
  const r = E.r = () => { sem ^= sem << 13; sem ^= sem >>> 17; sem ^= sem << 5; return (sem >>> 0) / 4294967296; };
  const rr = E.rr = (a, b) => a + (b - a) * r();
  const pm = E.pm = a => (r() * 2 - 1) * a;
  E.semente = s => { sem = (s | 0) || 1; };

  // ---------------------------------------------------------------- as cores de cada povo (em luz linear; mais que 1 é luz)
  const c3 = (h, k) => new Cor(h).multiplyScalar(k == null ? 1 : k);
  const PAL = E.PALETA = {
    romano: { luz: '#ffcf6b', cor: '#8e1f3d', funda: '#2a0712', brilho: '#fff0c4', metal: '#e0a63e', petalas: [[8, '#c22743'], [29, '#e8b9b0'], [10, '#5f8a3c'], [18, '#ffce5e']], folha: 10,
      corFolha: '#6f9a45' },
    grego: { luz: '#ffa35a', cor: '#c4552a', funda: '#1c0c08', brilho: '#ffe9d0', metal: '#d98b45', petalas: [[11, '#8aa06a'], [9, '#fff3e4'], [11, '#b9c79a'], [18, '#ffc36a']], folha: 11,
      corFolha: '#97ab6e' },
    egipcio: { luz: '#ffd25a', cor: '#1f63b8', funda: '#061430', brilho: '#d8fbff', metal: '#f0b93c', petalas: [[23, '#8fc7ff'], [23, '#f4f2ff'], [23, '#3fb7b0'], [18, '#ffd45c']], folha: 23,
      corFolha: '#58c3bd' },
    nordico: { luz: '#9fd4ff', cor: '#3c6ea8', funda: '#0a1420', brilho: '#eef8ff', metal: '#c3cdd8', petalas: [[13, '#eaf6ff'], [13, '#ffffff'], [3, '#ff9b4a'], [18, '#e6d29a']], folha: 13,
      corFolha: '#dcefff' },
    asteca: { luz: '#5ff0c0', cor: '#c22d1f', funda: '#1c0805', brilho: '#f4ffd8', metal: '#edb53a', petalas: [[24, '#ff9a1c'], [24, '#ffb938'], [12, '#1fae7c'], [12, '#d8362a']], folha: 12,
      corFolha: '#25b483' },
    classico: { luz: '#ffbf62', cor: '#2447a6', funda: '#0b0d26', brilho: '#fff2d6', metal: '#dca544', petalas: [[9, '#c74a2c'], [28, '#7f9443'], [8, '#f0e2c6'], [18, '#ffcb62']], folha: 28,
      corFolha: '#8ea04c' },
    formigas: { luz: '#ffb347', cor: '#a8641c', funda: '#160d06', brilho: '#ffe6b0', metal: '#cc8f36', petalas: [[21, '#8a5a30'], [18, '#ffbf55'], [10, '#7fa03e'], [21, '#c08a4a']], folha: 10,
      corFolha: '#84a043' },
  };
  E.corDe = (povo, chave, k) => c3((PAL[povo] || PAL.romano)[chave], k);

  // ---------------------------------------------------------------- a cena onde se desenha
  let lig = null, grupo = null, desl = null; const U = E.uniformes = {
    uT: { value: 0 }, uR: { value: null }, uG: { value: null }, uChao: { value: 0 }, uLin: { value: 0 }, uFr: { value: 1 }, uSol: { value: new V3(.35, .85, .4).normalize() }, uSolV: { value: new V3() },
      uTela: { value: null }, uRes: { value: new THREE.Vector2(1, 1) },
  };
  const cam = E.eixos = { p: new V3(0, 5, 4), cima: new V3(0, 1, 0), lado: new V3(1, 0, 0), frente: new V3(0, 0, 1) };   // os eixos da tela, no mundo
  const mede = () => { const c = lig.camera; c.updateMatrixWorld(); const m = c.matrixWorld.elements; cam.lado.set(m[0], m[1], m[2]); cam.cima.set(m[4], m[5], m[6]);
    cam.frente.set(m[8], m[9], m[10]); cam.p.set(m[12], m[13], m[14]); U.uSolV.value.copy(U.uSol.value).transformDirection(c.matrixWorldInverse); };
  E.liga = o => {                                                              // (sem nada: a cena do jogo; a bancada passa a sua)
    if (lig && !o) return lig; if (lig) E.desliga();
    if (!o) { const C = T.Cena; if (!C || !C.cena || !C.camera || !C.cadaQuadro) return null;
      o = { get cena() { return C.cena; }, get camera() { return C.camera; }, get renderer() { return C.renderer; }, cadaQuadro: f => C.cadaQuadro(f) }; }
    lig = o; grupo = E.grupo = new THREE.Group(); grupo.name = 'efeitos'; o.cena.add(grupo); for (const l of LOTES) { l.monta(grupo); if (l !== loteOnda) l.malha.onBeforeRender = E.vePano;
      } desl = o.cadaQuadro(passo); mede(); return lig;
  };
  E.desliga = () => { if (!lig) return; E.limpa(); if (desl) desl(); for (const l of LOTES) l.solta(); if (grupo.parent) grupo.parent.remove(grupo); lig = grupo = desl = null; };
  E.ligado = () => lig;
  let calmo = null; Object.defineProperty(E, 'calmo', { get: () => { if (calmo == null) { try { calmo = !!matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { calmo = false;
    } } return calmo; }, set: v => { calmo = v; } });
  E.nivel = null;                                                               // (0, 1, 2; sem ele, o da cena)
  const nivel = E.nivelDe = () => { let q = E.nivel != null ? E.nivel : T.Cena && T.Cena.qualidade; if (q && typeof q === 'object') q = q.nivel;
    if (typeof q === 'string') q = { baixa: 0, leve: 0, media: 1, alta: 2 }[q]; return typeof q === 'number' ? T.prende(q, 0, 2) : 2; };
  const quanto = E.quanto = n => { const k = [.42, .72, 1][Math.round(nivel())] * (E.calmo ? .4 : 1); return Math.max(1, Math.round(n * k)); };

  // ---------------------------------------------------------------- as texturas
  const vazia = (a, b, c, d) => { const t = new THREE.DataTexture(new Uint8Array([a, b, c, d]), 1, 1); t.needsUpdate = true; return t; };
  let pronta = null;
  const carrega = (f, rep) => new Promise(ok => new THREE.TextureLoader().load(f, t => { t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 2; ok(t); }, undefined, () => { T.erro('efeitos', 'falta ' + f); ok(null); }));
  E.prepara = () => pronta || (pronta = (async () => {
    const [a, b] = await Promise.all([carrega(PASTA + 'graos.webp'), carrega(PASTA + 'ruido.webp', 1)]); if (a) U.uG.value = a; if (b) U.uR.value = b;
    if (E.liga()) await T.tenta('efeitos.compila', () => compila());
  })());
  U.uG.value = vazia(255, 255, 255, 120); U.uR.value = vazia(128, 128, 128, 255);
  const compila = () => { const antes = LOTES.map(l => l.malha.visible); LOTES.forEach(l => { l.malha.visible = true; }); const g = new THREE.Group(); grupo.add(g);
    for (const f of E.aquece) g.add(f()); try { lig.renderer.compile(lig.cena, lig.camera); } finally { grupo.remove(g); LOTES.forEach((l, i) => { l.malha.visible = antes[i]; }); } };
  E.aquece = [];                                                                // o que os outros arquivos querem ver compilado antes da primeira vez

  // ---------------------------------------------------------------- a saída da cor: luz linear → a tela, com a alfa já multiplicada; soma 1 é só luz
  const SAI = E.GLSL_SAI = `
uniform float uLin;
vec4 sai(vec3 lin, float a, float soma) {
  a = clamp(a, 0., 1.);
  float alto = max(lin.r, max(lin.g, lin.b));
  lin /= 1. + max(alto - .8, 0.) * .5 * uLin;                 // (o brilho da cena soma por cima: o que passa do claro dobra-se, e a cor fica)
  gl_FragColor = vec4(max(lin, 0.), 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  float al = mix(a, pow(a, mix(1., 2., soma)), uLin);
  return vec4(gl_FragColor.rgb * al, a * (1. - soma));
}
`;
  const RUI = E.GLSL_RUIDO = `
uniform sampler2D uR;
uniform float uT;
vec3 rui(vec2 p) { return texture2D(uR, p).rgb; }
`;
  const lote = E.material = o => { const m = new THREE.ShaderMaterial(Object.assign({ transparent: true, depthWrite: false, depthTest: true, side: THREE.DoubleSide, blending: THREE.CustomBlending,
    blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor }, o)); return m; };
  const prende = (alvo, nomes) => { for (const n of nomes) alvo[n] = U[n]; return alvo; };
  E.U = (extra, ...nomes) => prende(Object.assign({}, extra), ['uT', 'uR', 'uLin', ...nomes]);

  // ================================================================ os grãos
  const MAXG = 4000, G = { v: [], pool: [] }; let gN = 0;
  const gA = [0, 1, 2, 3].map(() => new Float32Array(MAXG * 4));
  const SV_G = `
attribute vec4 a0;
attribute vec4 a1;
attribute vec4 a2;
attribute vec4 a3;
uniform float uChao;
uniform vec3 uSol;
varying vec2 vUv;
varying vec4 vC;
varying vec4 vM;
varying vec2 vR;
void main() {
  vec2 q = position.xy;
  float tam = a0.w * clamp(-(viewMatrix * vec4(a0.xyz, 1.)).z / 6.5, .24, 1.), id = floor(a3.x + .5);
  float fum = step(3.5, id) * step(id, 7.5);
  float brilho = 1.;
  vec4 mv;
  vR = vec2(1., 0.);
  if (a3.z < -.5) {
    float c = cos(a1.w), s = sin(a1.w), cv = cos(a3.w), sv = sin(a3.w);
    vec3 X = vec3(c, 0., s), Y = vec3(-s * cv, sv, c * cv), N = cross(Y, X);
    vec3 P = a0.xyz + (X * q.x + Y * q.y) * tam;
    vec3 D = normalize(cameraPosition - P);
    float f = dot(N, D) < 0. ? -1. : 1.;
    float h = max(dot(N * f, normalize(uSol + D)), 0.);
    brilho = .42 + .62 * max(dot(N * f, uSol), 0.) + (id > 17.5 && id < 19.5 || id > 30.5 ? 5. * pow(h, 26.) : .35 * pow(h, 10.));
    mv = viewMatrix * vec4(P, 1.);
  } else {
    mv = viewMatrix * vec4(a0.xyz, 1.);
    vec2 d = (viewMatrix * vec4(a1.xyz, 0.)).xy;
    float l = length(d);
    if (a3.z > 0. && l > .001) {
      d /= l;
      mv.xy += vec2(d.y, -d.x) * q.x * tam + d * q.y * (tam + a3.z * l);
    } else {
      vR = vec2(cos(a1.w), sin(a1.w));
      mv.xy += vec2(vR.x * q.x - vR.y * q.y, vR.y * q.x + vR.x * q.y) * tam;
    }
  }
  float sua = mix(.12, .75, fum) * tam;
  float alto = a0.y - uChao + (a3.z < -.5 ? 1. : 0.);
  vM = vec4(a3.y, fum, brilho, smoothstep(-sua, sua, alto + q.y * tam * .6));
  vC = a2;
  float col = mod(id, 8.), lin = floor(id / 8.);
  vUv = (vec2(col, lin) + vec2(q.x + .5, .5 - q.y)) / vec2(8., 4.);
  gl_Position = projectionMatrix * mv;
  vec4 fr = projectionMatrix * vec4(mv.xy, mv.z + tam * (a3.z < -.5 ? .1 : .6), 1.);
  gl_Position.z = fr.z / fr.w * gl_Position.w;
}
`;
  const SF_G = `
uniform sampler2D uG;
uniform vec3 uSolV;
varying vec2 vUv;
varying vec4 vC;
varying vec4 vM;
varying vec2 vR;
${SAI}
void main() {
  vec4 g = texture2D(uG, vUv);
  float a = g.a * vC.a * vM.w;
  if (a < .003) discard;
  vec3 c;
  if (vM.y > .5) {
    vec2 n = g.rg * 2. - 1.;
    n = vec2(vR.x * n.x - vR.y * n.y, vR.y * n.x + vR.x * n.y);
    float l = dot(vec3(n, sqrt(max(1. - dot(n, n), 0.))), uSolV) * .5 + .5;
    c = vC.rgb * (.25 + 1.1 * l * l) * (.55 + .6 * g.b);
  } else {
    c = vC.rgb * g.rgb * vM.z;
    float m = max(c.r, max(c.g, c.b));
    c = mix(c, vec3(m * 1.15), smoothstep(.55, 1., g.a) * .75 * vM.x);
  }
  gl_FragColor = sai(c, a, vM.x);
}
`;
  const loteGraos = {
    malha: null,
    monta(g) {
      const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3));
        geo.setIndex([0, 1, 2, 0, 2, 3]);
      this.at = gA.map((a, i) => { const b = new THREE.InstancedBufferAttribute(a, 4); b.setUsage(THREE.DynamicDrawUsage); geo.setAttribute('a' + i, b); return b; }); geo.instanceCount = 0;
      this.mat = this.mat || lote({ uniforms: prende({}, ['uG', 'uChao', 'uSol', 'uSolV', 'uLin']), vertexShader: SV_G, fragmentShader: SF_G });
      this.malha = new THREE.Mesh(geo, this.mat); this.malha.frustumCulled = false; this.malha.renderOrder = 1040; this.malha.visible = false; this.malha.name = 'grãos'; g.add(this.malha);
    },
    solta() { if (this.malha) { this.malha.geometry.dispose(); this.malha = null; } },
    quadro(dt, t) { passoGraos(dt, t); const m = this.malha; m.visible = gN > 0; if (!gN) return; m.geometry.instanceCount = gN;
      for (const b of this.at) { b.clearUpdateRanges(); b.addUpdateRange(0, gN * 4); b.needsUpdate = true; } },
  };
  // uma receita: s (grão ou lista), t [de, a] tamanho, vida [de, a], cor [c0, c1, c2] ao longo da vida, alfa, sobe / desce (partes da vida em que aparece e some),
  //  soma (1 luz, 0 matéria), g (peso), ar (freio), onda (redemoinho do ar) e of (a miudeza dele), estica (segundos de rasto), gira, vira (tomba em 3D), quica, pousa (s que fica na mesa), cresce
  const BASE = { s: 1, t: [.03, .06], vida: [.4, .8], alfa: 1, sobe: .08, desce: .5, soma: 1, g: 0, ar: 0, onda: 0, of: 2, estica: 0, gira: 0, vira: 0, quica: 0, pousa: 0, cresce: 1, chega: 0 };
  const BR = [c3('#ffffff'), c3('#ffffff'), c3('#ffffff')];
  E.receita = o => { const x = Object.assign({}, BASE, o); let c = x.cor || BR; if (!Array.isArray(c)) c = [c, c, c]; c = c.map(y => y && y.isColor ? y : new Cor(y));
    if (c.length === 1) c = [c[0], c[0], c[0]]; if (c.length === 2) c = [c[0], c[0], c[1]]; x.cor = c; x.lista = Array.isArray(x.s); return x; };
  const novoGrao = () => G.pool.pop() || { x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, i: 0, v: 1, t: 1, s: 0, rot: 0, gir: 0, vir: 0, dv: 0, chao: 0, q: null, ato: null, alvo: null, cor: null, al: 1,
    f: 0, ch: null };
  // põe n grãos; poe(p, i, n) diz onde e com que passo
  E.graos = (rec, n, poe, ato, exato) => {
    n = exato ? n : quanto(n); const q = rec.vida ? rec : E.receita(rec);
    for (let i = 0; i < n; i++) {
      if (G.v.length >= MAXG) return; const p = novoGrao(); p.x = p.y = p.z = p.vx = p.vy = p.vz = 0; p.q = q; p.i = 0; p.v = rr(q.vida[0], q.vida[1]); p.t = rr(q.t[0], q.t[1]);
        p.s = q.lista ? q.s[(r() * q.s.length) | 0] : q.s; p.rot = r() * TAU; p.gir = pm(q.gira); p.vir = r() * TAU; p.dv = q.vira ? rr(.5, 1.2) * q.vira * (r() < .5 ? -1 : 1) : 0; p.chao = 0;
        p.ato = ato || null; p.alvo = null; p.cor = null; p.al = 1; p.f = r() * 9; p.ch = null; poe(p, i, n); G.v.push(p);
    }
  };
  const solta1 = i => { const p = G.v[i], u = G.v.pop(); if (i < G.v.length) G.v[i] = u; p.q = p.ato = p.alvo = p.cor = p.ch = null; if (G.pool.length < 1500) G.pool.push(p); };
  const alvoV = new V3();
  const passoGraos = (dt, t) => {
    const ch = E.chao; dt = Math.min(dt, .05); let n = 0; const [A0, A1, A2, A3] = gA;
    for (let i = G.v.length - 1; i >= 0; i--) {
      const p = G.v[i], q = p.q; p.i += dt; let k = p.i / p.v;
      if (k >= 1) { if (p.ch) T.tenta('efeitos.chega', p.ch); solta1(i); continue; }
      if (p.alvo) {                                                              // vai a um ponto e chega na hora certa: a curva puxa cada vez mais
        const a = typeof p.alvo === 'function' ? p.alvo(p, k, alvoV) || alvoV : p.alvo; const f = Math.min(1, dt * (2 + 22 * k * k * k)); const res = Math.max(p.v - p.i, dt);
        const pu = k * k; p.vx += ((a.x - p.x) / res - p.vx) * Math.min(1, f + pu * .5); p.vy += ((a.y - p.y) / res - p.vy) * Math.min(1, f + pu * .5);
          p.vz += ((a.z - p.z) / res - p.vz) * Math.min(1, f + pu * .5);
      }
      if (!p.chao) {
        if (q.g) p.vy -= q.g * dt; if (q.ar) { const f = Math.exp(-q.ar * dt); p.vx *= f; p.vy *= f; p.vz *= f; }
        if (q.onda) {                                                            // o ar que rodopia (um campo sem fontes: nada se junta nem some)
          const f = q.of, w = q.onda * dt, X = p.x * f, Y = p.y * f - t * .7, Z = p.z * f + t * .4; const f2 = 2.3;
          p.vx += (Math.sin(Z) + Math.cos(Y * 1.1) + .6 * (Math.sin(Z * f2 + 1.7) + Math.cos(Y * f2))) * w;
            p.vy += (Math.sin(X * 1.2) + Math.cos(Z) + .6 * (Math.sin(X * f2) + Math.cos(Z * f2 + .9))) * w;
            p.vz += (Math.sin(Y) + Math.cos(X * 1.1) + .6 * (Math.sin(Y * f2 + 2.1) + Math.cos(X * f2))) * w;
        }
        p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.rot += p.gir * dt; p.vir += p.dv * dt;
        const pe = q.vira ? .012 : p.t * .3;
        if ((q.quica || q.pousa) && p.y < ch + pe && p.vy < 0) {
          if (q.quica && p.vy < -.5) { p.y = ch + pe; p.vy *= -q.quica * rr(.7, 1.1); p.vx *= .7; p.vz *= .7; p.gir *= .6; p.dv *= .6;
            } else if (q.pousa) { p.y = ch + .006 + (i % 40) * .0004; p.chao = 1; p.vx = p.vy = p.vz = 0; p.vir = Math.round(p.vir / Math.PI) * Math.PI + pm(.12); p.v = p.i + q.pousa * rr(.7, 1.2);
            k = 0; } else { p.y = ch + pe; p.vy = 0; p.vx *= .8; p.vz *= .8; }
        }
      }
      const o = n * 4; k = p.i / p.v; const j = p.chao ? 1 : 1 + (q.cresce - 1) * k * (2 - k);
      A0[o] = p.x; A0[o + 1] = p.y; A0[o + 2] = p.z; A0[o + 3] = p.t * j; A1[o] = p.vx; A1[o + 1] = p.vy; A1[o + 2] = p.vz; A1[o + 3] = p.rot;
      const cs = p.cor || q.cor, m = k < .5 ? 0 : 1, a = cs[m], b = cs[m + 1], f = k * 2 - m; A2[o] = mix(a.r, b.r, f); A2[o + 1] = mix(a.g, b.g, f); A2[o + 2] = mix(a.b, b.b, f);
      A2[o + 3] = q.alfa * p.al * Math.min(1, q.sobe ? k / q.sobe : 1) * (k > 1 - q.desce ? lisa(0, 1, (1 - k) / q.desce) : 1);
      A3[o] = p.s; A3[o + 1] = q.soma; A3[o + 2] = q.vira ? -1 : q.estica; A3[o + 3] = p.vir; n++;
    }
    gN = n;
  };
  E.contaGraos = () => G.v.length;

  // ================================================================ os cartões de luz (e as marcas na mesa): retângulos com um desenho feito na hora
  const TIPOS = E.TIPOS = { brilho: 0, anel: 1, raios: 2, coluna: 3, chama: 4, nevoa: 5, redemoinho: 6, queimado: 7, molhado: 8, poeiraouro: 9, disco: 10, sombra: 11, corte: 12, rachas: 13,
    geada: 14, nuvem: 15, ondas: 16, borda: 17, olho: 18, sol: 19, boca: 20, veu: 21, lua: 22, moeda: 23 };
  const SV_C = `
attribute vec3 cP;
attribute vec3 cX;
attribute vec3 cY;
attribute vec4 cK;
attribute vec4 cE;
attribute vec4 c1;
attribute vec4 c2;
varying vec2 q;
varying vec4 vK;
varying vec4 vE;
varying vec4 v1;
varying vec4 v2;
varying float vH;
varying vec3 vMd;
varying vec2 vPr;
void main() {
  q = position.xy * 2.;
  vec3 P = cP + cX * q.x + cY * q.y;
  vK = cK;
  vE = cE;
  v1 = c1;
  v2 = c2;
  vH = P.y;
  vMd = P;
  vPr = vec2(1. - projectionMatrix[2][2], projectionMatrix[3][2]) * .5;
  gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.);
}
`;
  const SF_C = `
uniform float uFr;
varying vec2 q;
varying vec4 vK;
varying vec4 vE;
varying vec4 v1;
varying vec4 v2;
varying float vH;
varying vec3 vMd;
varying vec2 vPr;
uniform float uChao;
${RUI}
${SAI}
#define PI 3.14159265
float faixa(float x, float a, float w) { return exp(-(x - a) * (x - a) / (w * w)); }
float traco(float d, float l) { float f = fwidth(d) + .0001; return 1. - smoothstep(l - f, l + f, abs(d)); }
void main() {
  int tipo = int(floor(vK.x + .5));
  float k = vK.y, se = vK.z, soma = vK.w;
  float ra = length(q), an = atan(q.y, q.x);
  vec3 c = v1.rgb;
  float a = 0.;
  if (tipo == 0) {
    a = exp(-ra * ra * 4.2) - .015;
    c = mix(c, v2.rgb, smoothstep(.35, .95, a));
  } else if (tipo == 1) {
    vec3 n = rui(vec2(an / 6.2832 * 3. + se, ra * .35 - k * .4));
    float R = vE.x * .92, d = ra - R - (n.x - .5) * vE.z;
    float w = max(vE.y, .004);
    a = exp(-d * d / (w * w)) + .34 * exp(min(d, 0.) / (w * 5.)) * smoothstep(w * 1.6, -w * 1.2, d);   // (o rasto de dentro nasce liso: sem degrau na crista)
    a *= (.3 + .95 * n.y * n.y) * smoothstep(1., .9, ra);
    c = mix(c, v2.rgb, faixa(d, 0., w * .5));
  } else if (tipo == 2) {
    float s = an / 6.2832 * vE.x;
    float n = texture2D(uR, vec2(s + se, .13 + uT * .035 + se)).r * .6 + texture2D(uR, vec2(s * 2. - se, .61 - uT * .05)).g * .55;
    a = pow(clamp(n * 1.15, 0., 1.), vE.y) * pow(max(1. - ra, 0.), 1.3) * smoothstep(0., max(vE.z, .01), ra);
    c = mix(c, v2.rgb, a);
  } else if (tipo == 3) {
    float y = q.y * .5 + .5;
    vec3 n = rui(vec2(q.x * .35 + se, y * .5 - uT * .12 * vE.z));
    float w = mix(1., vE.x, y);
    float x = q.x / w, pe = smoothstep(.05 * min(x * x, 1.), max(vE.y, .2), y), ceu = smoothstep(1., .5, y) * smoothstep(1., .4, abs(q.x));   // (some aos poucos nas duas pontas e dos lados: um feixe não tem beira)
    a = exp(-x * x * 4.) * (.35 + .9 * n.x * n.x * 1.6) * pe * ceu;
    a += .5 * exp(-x * x * 40.) * pe * pe * ceu * smoothstep(1., .3, y);
    c = mix(c, v2.rgb, clamp(a * a, 0., 1.));
  } else if (tipo == 4) {
    float y = q.y * .5 + .5, t = uT * vE.x;
    float n1 = texture2D(uR, vec2(q.x * .2 + se, y * .3 - t * .55)).r, n2 = texture2D(uR, vec2(q.x * .42 - se, y * .55 - t * .95)).g;
    float x = q.x + ((n1 - .5) * 1.7 * y + (n2 - .5) * .7) * min(y * 2.2, 1.);
    float pf = .64 * pow(max(1. - y, 0.), .8) * sqrt(smoothstep(-.03, .22, y)) * (.75 + .5 * n1);
    float h = clamp(1. - abs(x) / max(pf, .005), 0., 1.) * (1.15 - y * .75);
    h *= .62 + .75 * n2;
    a = smoothstep(.02, .3, h);
    c = mix(v2.rgb * .55, v1.rgb, smoothstep(.05, .42, h));
    c = mix(c, vec3(1.7, 1.15, .55) * max(v1.r, max(v1.g, v1.b)) * .5, smoothstep(.55, 1.15, h));
    a *= smoothstep(0., .1, y) * smoothstep(1., .8, y) * smoothstep(1., .8, abs(q.x));
  } else if (tipo == 5) {
    vec2 p = q * vE.x;
    vec3 w = rui(p * .22 + vec2(se, -uT * .02)), n = rui(p * .4 + w.xy * .25 + vec2(uT * .03 * vE.y, se - uT * .04 * vE.y));
    float d = n.x * .65 + w.x * .5;
    a = smoothstep(.38, .85, d * (1.25 - ra * ra * 1.25)) * smoothstep(1., .5, ra);
    c = mix(v2.rgb, v1.rgb, smoothstep(.35, .8, n.y * .5 + w.x * .5 + q.y * .15));
  } else if (tipo == 6) {
    float s = an + vE.x * log(ra + .08) - uT * vE.y;
    vec3 n = rui(vec2(s / 6.2832 * 2. + se, ra * .55 + uT * .1)), m = rui(vec2(s / 6.2832 * 5. - se, ra * 1.3 + uT * .2));
    float b = pow(n.x * .7 + m.y * .5, 2.2);
    a = b * smoothstep(1., .55, ra) * smoothstep(vE.z * .3, vE.z + .15, ra) * 1.5;
    c = mix(c, v2.rgb, smoothstep(.35, .9, b));
  } else if (tipo == 7) {
    vec3 n = rui(q * .33 + se), m = rui(vec2(an / 6.2832 * 6., ra * .25 + se));
    float d = ra + (n.x - .5) * .5 + (m.x - .5) * .4;
    a = (1. - smoothstep(.2, .88, d)) * .88;
    vec3 o = rui(q * .75 + se * 2.);
    float v = smoothstep(.7, .95, o.y) * (1. - smoothstep(.1, .72, d)) * vE.x * (.6 + .6 * rui(q + uT * .05).x);
    c = mix(vec3(.012, .008, .006), vec3(.05, .035, .025), n.y);
    c = c + v1.rgb * v * 3.;
    a = max(a, v);
  } else if (tipo == 8) {
    vec3 n = rui(q * .28 + se), m = rui(q * .2 + se * 2.3 + uT * .012);
    float h = n.x * .75 + m.x * .35 - ra * ra * .75 + vE.x - .22;
    a = smoothstep(.0, .06, h);
    vec2 g = vec2(rui(q * .2 + vec2(.03, 0.) + se * 2.3 + uT * .012).x - m.x, rui(q * .2 + vec2(0., .03) + se * 2.3 + uT * .012).x - m.x) * 3.;
    g += normalize(q + .001) * smoothstep(.09, .0, h) * .8;
    float br = pow(clamp(1. - abs(g.x * .8 - g.y * 1.1 - .32) * 1.8, 0., 1.), 9.);
    c = mix(v2.rgb, v1.rgb, br * .8);
    a *= .62 + .35 * br;
  } else if (tipo == 9) {
    vec3 n = rui(q * .3 + se), m = rui(q * 1.9 + se), o = rui(q * 3.1 - se);
    float d = smoothstep(.0, .5, n.x + vE.x - .35 - ra * .8);
    float g = smoothstep(.52, .8, m.x * .6 + o.y * .5);
    float ci = pow(max(sin((m.z + o.x) * 20. + uT * 2.5 + q.x * 6.), 0.), 12.);
    a = d * g * .9;
    c = c * (.5 + .8 * o.x) + v2.rgb * ci * 1.6;
  } else if (tipo == 10) {
    float gi = an + vE.y * uT, u = fract(gi / 6.2832), al = step(fract((an + PI * .5) / 6.2832 + 1.), k);
    float nd = max(vE.x, 4.), w = fract(u * nd) - .5;
    float b = 0.;
    b += traco(ra - .95, .008) + traco(ra - .9, .004) + traco(ra - .62, .006);
    float y = (ra - .66) / .2;
    float in1 = step(0., y) * step(y, 1.);
    int mo = int(vE.z + .5);
    float aw = fwidth(y) * 1.2 + .02, g = 0.;
    if (mo == 0) { float f = abs(w) - .34 * sin(clamp(y, 0., 1.) * PI); g = (1. - smoothstep(0., aw, abs(f) - .05)) + (1. - smoothstep(0., aw, abs(w) - .025)) * step(y, .8); }
    else if (mo == 1) { vec2 p = abs(vec2(w * 2.2, y * 2. - 1.)); float f = max(p.x, p.y); g = max(1. - smoothstep(0., aw, abs(f - .85) - .1), (1. - smoothstep(0., aw, abs(f - .38) - .1)) * step(w, .3)); }
    else if (mo == 2) { vec2 p = vec2(w * 2., y - .1); float f = length(vec2(p.x * 1.6, (p.y - .25) * .8)) - .55; g = (1. - smoothstep(0., aw, abs(f) - .05)) + (1. - smoothstep(0., aw, abs(p.x) - .04)) * step(.1, y); }
    else if (mo == 3) { float s1 = sin(w * 6.2832) * .32 + .5, s2 = -sin(w * 6.2832) * .32 + .5;
      g = max(1. - smoothstep(0., aw, abs(y - s1) - .09), (1. - smoothstep(0., aw, abs(y - s2) - .09)) * step(.0, sin(w * 12.566))); }
    else if (mo == 4) { float f = floor(clamp(y, 0., .999) * 4.) / 4.; g = 1. - smoothstep(0., aw, abs(abs(w) - .42 + f * .38) - .06); g = max(g, 1. - smoothstep(0., aw, length(vec2(w * 1.6, y - .3)) - .12)); }
    else { float f = abs(w) - .3 * clamp(y, 0., 1.); g = 1. - smoothstep(0., aw, abs(f) - .06); g = max(g, (1. - smoothstep(0., aw, abs(y - .92) - .07)) * step(abs(w), .33)); }
    b += clamp(g, 0., 1.) * in1 * .9;
    float cont = fract((an + PI * .5) / 6.2832 + 1.);
    float pt = exp(-abs(cont - k) * 60.) * step(.6, ra) * step(ra, .97) * step(k, .995);
    a = clamp(b, 0., 1.) * al + pt + .1 * smoothstep(.98, .6, ra) * smoothstep(.5, .62, ra) * al;
    c = mix(c, v2.rgb, clamp(b * .5 + pt, 0., 1.));
  } else if (tipo == 11) {
    vec3 n = rui(q * .3 + vec2(se, uT * .05)), m = rui(vec2(an / 6.2832 * 2., ra * .4 - uT * .06) + se);
    a = 1. - smoothstep(.25, .95, ra + (n.x - .5) * .5 + (m.x - .5) * .5);
    c = mix(c, v2.rgb, smoothstep(.45, .8, n.y) * smoothstep(.2, .7, ra));
  } else if (tipo == 12) {
    float d1 = length(q - vec2(0., -.45)) - .98, d2 = length(q - vec2(0., -.45 - vE.x)) - (.98 + vE.x * .55);
    float m = smoothstep(.0, .03, -d1) * smoothstep(.0, .35, d2 + .12);
    float s = q.x * .5 + .5, fr = k * 1.5;
    float vis = smoothstep(fr, fr - .06, s) * smoothstep(fr - .95, fr - .15, s);
    float n = texture2D(uR, vec2(s * .3 + se, d1 * 1.6)).r;
    float fio = exp(-d1 * d1 * 900.);
    a = (m * (.35 + .8 * n) * .8 + fio) * vis * smoothstep(1., .8, abs(q.x));
    c = mix(c, v2.rgb, clamp(fio + m * n * .5, 0., 1.));
  } else if (tipo == 13) {
    vec3 n = rui(q * .16 + se), m = rui(q * .42 + n.xy * .1 - se), o = rui(q * 1.1 + se);
    float fio = (.012 + .03 * n.z) * (1.15 - ra), nb = (n.x - .5) * .3;
    float r1 = abs(n.x - n.y) * .42 + .004 * o.x, r2 = abs(m.x - m.z) * .5;
    float g1 = 1. - smoothstep(fio * .5, fio * 1.4, r1), g2 = (1. - smoothstep(fio * .4, fio * 1.2, r2)) * smoothstep(.95, .25, ra + nb);
    float perto = smoothstep(vE.x, vE.x - .45, ra + nb) * smoothstep(1., .75, ra);
    a = clamp(max(g1, g2 * .8) + .16 * exp(-r1 * 30.), 0., 1.) * perto;
    c = mix(c, v2.rgb, g1 * smoothstep(.7, 0., ra) * .7);
  } else if (tipo == 14) {
    vec3 n = rui(q * .35 + se), m = rui(vec2(an / 6.2832 * 8., ra * .3) + se), o = rui(q * 1.3 + se);
    float d = ra + (n.x - .5) * .35 + (m.y - .5) * .35;
    float b = smoothstep(vE.x, vE.x - .3, d);
    float f = pow(m.y, 3.) * .8 + pow(o.y, 4.) * .9 + .12;
    a = smoothstep(1., .8, ra) * b * clamp(f * 1.2 + exp(-pow((d - vE.x + .06) / .05, 2.)) * .5, 0., .95);
    c = mix(c, v2.rgb, clamp(f, 0., 1.));
  } else if (tipo == 15) {
    vec2 p = q * vec2(1.1, 1.6);
    vec3 w = rui(p * .16 + vec2(se + uT * .02, 0.)), n = rui(p * .34 + w.xy * .3 + vec2(-uT * .035, se));
    float d = n.x * .7 + w.x * .55 - dot(p * vec2(.75, .62), p * vec2(.75, .62)) * .7;
    a = smoothstep(.12, .5, d) * smoothstep(1., .78, max(abs(q.x), abs(q.y)));
    float lu = vE.x * smoothstep(.75, .1, length(q - vec2(vE.y, vE.z)));
    c = mix(v1.rgb * .35, v1.rgb, smoothstep(.3, .85, n.y + q.y * .3)) + v2.rgb * lu * (.3 + 1.5 * n.x * n.x);
  } else if (tipo == 16) {
    float d = 0.;
    for (int i = 0; i < 3; i++) { float R = k * 1.25 - float(i) * .17; if (R > 0.) d += faixa(ra, R, .03 + .03 * k) * (1. - float(i) * .25) * smoothstep(1., .5, R); }
    a = d * (.6 + .6 * rui(q * .3 + se).x) * smoothstep(1., .85, ra);
    c = mix(c, v2.rgb, clamp(d * .7 + q.y * .3, 0., 1.));
  } else if (tipo == 17) {
    vec2 h = vec2(vE.x, vE.x * 1.4), p = q * vec2(1., vE.w);
    vec2 d2 = abs(p) - h + .06 * vE.x;
    float d = length(max(d2, 0.)) + min(max(d2.x, d2.y), 0.) - .06 * vE.x;
    vec3 n = rui(p * .4 + vec2(se, -uT * .15));
    a = (d > 0. ? exp(-d / vE.y) : exp(d / (vE.y * .5)) * .45) * (.35 + .75 * n.x) + faixa(d, 0., .009) * vE.z;
    c = mix(c, v2.rgb, faixa(d, .0, vE.y * .35));
    a *= smoothstep(1., .75, max(abs(q.x), abs(q.y)));
  } else if (tipo == 18) {
    float ab = vE.x;
    float palp = .62 * ab * (1. - pow(abs(q.x) / .92, 2.));
    float dp = abs(q.y) - palp;
    float dentro = smoothstep(.02, -.02, dp) * step(abs(q.x), .92);
    vec2 iq = q - vec2(vE.y, vE.z) * .22;
    float ir = length(iq), ia = atan(iq.y, iq.x);
    float fi = texture2D(uR, vec2(ia / 6.2832 * 6., ir * .4 + se)).r, f2 = texture2D(uR, vec2(ia / 6.2832 * 14., ir * .7)).g;
    float iris = smoothstep(.42, .39, ir), pup = smoothstep(.17, .145, ir * (1. + .06 * sin(uT * 3.)));
    vec3 cor = v2.rgb * (.12 + .1 * (1. - abs(q.x)));
    vec3 ci = mix(v1.rgb * .35, v1.rgb * 1.5, smoothstep(.12, .36, ir) * (.4 + .9 * fi * fi) + pow(f2, 4.) * .8);
    ci = mix(ci, v1.rgb * .12, smoothstep(.33, .41, ir));
    ci += v1.rgb * 1.8 * faixa(ir, .18, .025);
    cor = mix(cor, ci, iris);
    cor = mix(cor, vec3(.005), pup);
    cor += vec3(1.6) * faixa(length(iq - vec2(-.12, .13)), 0., .045);
    cor *= .45 + .55 * smoothstep(.0, -.22, dp);
    float cont = exp(-dp * dp * 900.) * step(abs(q.x), .94);
    float cil = 0.;
    { float ca = an / 6.2832 * 40.; float fora = max(dp, 0.); cil = smoothstep(.35, .1, abs(fract(ca) - .5)) * exp(-fora * 9.) * step(0., dp) * step(abs(q.x), .86) * ab; }
    a = max(dentro, max(cont, cil * .7));
    c = mix(v1.rgb * 1.6, cor, dentro * (1. - cont));
    float hal = exp(-max(dp, 0.) * 5.) * .3 * smoothstep(1., .6, ra) * ab;
    a = max(a, hal);
    soma = mix(soma, 1., step(a, hal + .001));
  } else if (tipo == 19) {
    float n = texture2D(uR, vec2(an / 6.2832 * 4., ra * .22 - uT * .09 + se)).r, m = texture2D(uR, vec2(an / 6.2832 * 9. + se, ra * .3 - uT * .16)).g;
    float R = vE.x, co = max(ra - R, 0.);
    float cr = exp(-co * (9. - 5. * n) / max(1. - R, .1)) * (.35 + 1.1 * n * m * 1.6) * smoothstep(1., .7, ra);
    float di = smoothstep(R + .01, R - .01, ra);
    vec3 g = rui(q * .5 + uT * .02);
    c = mix(v1.rgb, v2.rgb, di * (.45 + .6 * g.x) + (1. - di) * cr * .8);
    a = max(di * (.8 + .2 * g.y), cr) + faixa(ra, R, .02) * .6;
    c *= mix(1., .55 + .45 * sqrt(max(1. - pow(ra / R, 2.), 0.)), di * vE.y);
  } else if (tipo == 20) {
    float ab = vE.x, lado = sign(q.y), x = q.x;
    float cv = ab * .55 * (1. - x * x * .8);
    float s = x * vE.y + (lado > 0. ? .5 : 0.);
    float de = abs(fract(s) - .5) * 2.;
    float comp = (.34 + .12 * sin(floor(s) * 2.4)) * (1. - x * x * .5);
    float dy = abs(q.y) - cv;
    float dente = smoothstep(.0, .045, (dy + comp) - de * comp * 1.02) * step(dy, .02 + .06 * (1. - x * x)) * step(abs(x), .93);
    float gen = smoothstep(.0, .04, dy) * smoothstep(.34, .1, dy + (rui(q * .5 + se).x - .5) * .25) * step(abs(x), .97);
    float esc = smoothstep(.03, -.03, dy) * step(abs(x), .95);
    float vol = .4 + .6 * smoothstep(1., .1, de) + .3 * (fract(s) - .5);
    c = mix(v2.rgb * (.5 + .8 * rui(q * .8 + se).y), v1.rgb * vol, dente);
    c = mix(c, vec3(.004), esc * (1. - dente));
    a = max(max(gen, dente), esc * .92);
    c += v2.rgb * 1.4 * faixa(dy, .02, .035) * (1. - dente);
  } else if (tipo == 21) {
    float y = q.y * .5 + .5;
    vec3 n = rui(vec2(q.x * .5 + se, y * .08 + uT * .02)), m = rui(vec2(q.x * 1.3 - se, y * .12 - uT * .03));
    float d = pow(n.x, 1.5) * 1.1 + pow(m.y, 3.) * .5;
    a = d * smoothstep(0., .35, y) * smoothstep(1., .6, y) * smoothstep(1., .6, abs(q.x));
    c = mix(v1.rgb, v2.rgb, y);
  } else {
    float d1 = ra - vE.x, d2 = length(q - vec2(vE.y, vE.z)) - vE.x * .96;
    float l = smoothstep(.015, -.015, d1) * smoothstep(-.02, .06, d2);
    a = max(l, exp(-max(d1, 0.) * 7.) * .35 * smoothstep(1., .6, ra));
    c = mix(v1.rgb, v2.rgb, l * (.6 + .4 * rui(q * .6 + se).x));
  }
  if (tipo == 23) {
    float f = fwidth(ra) + .001, aro = smoothstep(.74 - f, .74 + f, ra), lado = abs(q.x), h = 0.;
    vec2 fo = vec2(length(q) - .5, 0.); float t = clamp((an + PI * .5) / PI, -1., 1.), g = fract(abs(t) * 6.5) - .5;   // (os dois ramos do louro, abertos em cima)
    float ab = abs(atan(q.x, -q.y)); if (ab < 2.55) { float s = fract(ab * 3.4) - .5, r1 = ra - .5; h = smoothstep(.11, .03, length(vec2(s * .30, (abs(r1) - .075 - s * .05) * 1.15))); h = max(h, smoothstep(.03, .008, abs(r1))); }
    h = max(h, smoothstep(.17, .13, ra));
    float br = .5 + .5 * dot(q, vec2(-.55, .75)), luzb = exp(-pow((q.x * .8 + q.y * .5 - vE.x) * 2.6, 2.));
    c = v1.rgb * mix(.22, .62, br) * mix(.7, 1.35, h); c = mix(c, v1.rgb * mix(.40, .95, br), aro); c *= 1. - .55 * smoothstep(.09, 0., abs(ra - .74)) * (1. - h);
    c += v1.rgb * luzb * .7; a = smoothstep(1., 1. - 2. * f, ra);
  }
  a *= v1.a;
  if (vE.w < -.5) a *= smoothstep(0., .25, vH - uChao);
  if (a < .003) discard;
  // o que passaria por baixo do tampo fica rente a ele: nada de luz se corta na mesa
  float wF = 1. / gl_FragCoord.w;
  if (vMd.y < uChao + .012 && cameraPosition.y > uChao + .1) wF *= clamp((uChao + .012 - cameraPosition.y) / (vMd.y - cameraPosition.y), 0., 1.);
  gl_FragDepth = clamp(vPr.x + vPr.y / wF, 0., 1.) * uFr;
  gl_FragColor = sai(c, a, soma);
}
`;
  const MAXC = 160;
  const criaCartoes = (ordem, marca) => {
    const tam = { cP: 3, cX: 3, cY: 3, cK: 4, cE: 4, c1: 4, c2: 4 }, dados = {}; for (const k in tam) dados[k] = new Float32Array(MAXC * tam[k]);
    return {
      malha: null, v: [],
      monta(g) {
        const geo = new THREE.InstancedBufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3));
          geo.setIndex([0, 1, 2, 0, 2, 3]); this.at = [];
        for (const k in tam) { const b = new THREE.InstancedBufferAttribute(dados[k], tam[k]); b.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(k, b); this.at.push(b); }
        geo.instanceCount = 0; this.mat = this.mat || lote({ uniforms: prende({}, ['uT', 'uR', 'uLin', 'uFr', 'uChao']), vertexShader: SV_C, fragmentShader: SF_C, polygonOffset: marca,
          polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
        this.malha = new THREE.Mesh(geo, this.mat); this.malha.frustumCulled = false; this.malha.renderOrder = ordem; this.malha.visible = false;
          this.malha.name = marca ? 'marcas' : 'cartões'; g.add(this.malha);
      },
      solta() { if (this.malha) { this.malha.geometry.dispose(); this.malha = null; } this.v.length = 0; },
      quadro() {
        const d = dados; let n = 0; this.v = this.v.filter(c => !c.morto);
        for (const c of this.v) {
          if (n >= MAXC || c.alfa <= .002) continue; let X = c.x, Y = c.y, cx = c.larg, cy = c.alto * c.larg;
          if (!X) { X = cam.lado; Y = cam.cima; if (c.de_pe) { Y = CIMA; X = cam.lado; } if (c.eixo) { ex.copy(c.eixo).normalize(); X = ey.crossVectors(ex, cam.frente).normalize(); Y = ex; } }
          let xx = X.x, xy = X.y, xz = X.z, yx = Y.x, yy = Y.y, yz = Y.z;
            if (c.rot) { const a = Math.cos(c.rot), b = Math.sin(c.rot); const tx = xx * a + yx * b, ty = xy * a + yy * b, tz = xz * a + yz * b; yx = -xx * b + yx * a; yy = -xy * b + yy * a;
            yz = -xz * b + yz * a; xx = tx; xy = ty; xz = tz; }
          const a = n * 3, b = n * 4; let px = c.p.x, py = c.p.y, pz = c.p.z;
          // (vem para perto do olho sem mudar na tela: a mesa não o corta)
          if (!c.x && !c.pe && !marca) { const q = T.Cena && T.Cena.camera && T.Cena.camera.position;
            if (q) { const dx = px - q.x, dy = py - q.y, dz = pz - q.z, e = 1 - Math.min(.4, Math.max(cx, cy) * .45 / Math.hypot(dx, dy, dz)); px = q.x + dx * e; py = q.y + dy * e; pz = q.z + dz * e;
            cx *= e; cy *= e; } }
          if (c.perto) { px += cam.frente.x * c.perto; py += cam.frente.y * c.perto; pz += cam.frente.z * c.perto; } if (c.pe) { px += yx * cy; py += yy * cy; pz += yz * cy; }
          d.cP[a] = px; d.cP[a + 1] = py; d.cP[a + 2] = pz; d.cX[a] = xx * cx; d.cX[a + 1] = xy * cx; d.cX[a + 2] = xz * cx; d.cY[a] = yx * cy; d.cY[a + 1] = yy * cy; d.cY[a + 2] = yz * cy;
          d.cK[b] = c.t; d.cK[b + 1] = c.k; d.cK[b + 2] = c.sem; d.cK[b + 3] = c.soma; const e = c.e; d.cE[b] = e[0] || 0; d.cE[b + 1] = e[1] || 0; d.cE[b + 2] = e[2] || 0; d.cE[b + 3] = e[3] || 0;
          const q1 = c.c1, q2 = c.c2; d.c1[b] = q1.r * c.luz; d.c1[b + 1] = q1.g * c.luz; d.c1[b + 2] = q1.b * c.luz; d.c1[b + 3] = c.alfa; d.c2[b] = q2.r * c.luz;
            d.c2[b + 1] = q2.g * c.luz; d.c2[b + 2] = q2.b * c.luz; d.c2[b + 3] = 1; n++;
        }
        const m = this.malha; m.visible = n > 0; if (!n) return; m.geometry.instanceCount = n; for (const b of this.at) { b.clearUpdateRanges(); b.addUpdateRange(0, n * b.itemSize);
          b.needsUpdate = true; }
      },
    };
  };
  const CIMA = new V3(0, 1, 0), ex = new V3(), ey = new V3();
  const lMarcas = criaCartoes(1005, true), lCartoes = criaCartoes(1034, false);
  E.novoCartao = (tipo, o, marca) => {
    const c = Object.assign({ t: TIPOS[tipo], p: new V3(), x: null, y: null, larg: 1, alto: 1, rot: 0, k: tipo === 'disco' ? 1 : 0, sem: r() * 7, soma: 1, e: [0, 0, 0, 0], c1: BR[0], c2: BR[0],
      luz: 1, alfa: 1, pe: 0, perto: 0, de_pe: 0, eixo: null, morto: 0 }, o);
    if (o.p) c.p = o.p.isVector3 ? o.p.clone() : new V3(o.p.x, o.p.y, o.p.z); (marca ? lMarcas : lCartoes).v.push(c); return c;
  };

  // ================================================================ as fitas: o raio, os rastos, os fios, os sinais riscados
  const MAXF = 7000; const fP = new Float32Array(MAXF * 3), fU = new Float32Array(MAXF * 4), fC = new Float32Array(MAXF * 4), fI = new Uint16Array(MAXF * 3); let fN = 0, iN = 0;
  const SF_F = `
uniform float uFr;
varying vec4 vU;
varying vec4 vC;
varying vec3 vMd;
varying vec2 vPr;
uniform float uChao;
${RUI}
${SAI}
void main() {
  float v = vU.y, av = abs(v), a, soma = 1.;
  vec3 c = vC.rgb;
  int tipo = int(floor(vU.z + .5));
  float se = vU.w;
  float m = max(c.r, max(c.g, c.b));
  if (tipo == 0) {
    a = exp(-v * v * 5.) * .75 + exp(-v * v * 60.) * .6;
    a *= 1. - av;
    c = mix(c, vec3(m), exp(-v * v * 40.) * .7);
  } else if (tipo == 1) {
    a = exp(-v * v * 9.) * .34 + exp(-v * v * 420.) * 1.3 + exp(-av * 5.) * .12 * (1. - av);
    c = mix(c, vec3(m * 1.5), exp(-v * v * 260.));
  } else if (tipo == 2) {
    vec3 n = rui(vec2(vU.x * .35 - uT * .35 + se, v * .3 + se)), o = rui(vec2(vU.x * .12 - uT * .2, v * .85 + se));
    a = (.18 + 1.05 * pow(o.x, 2.) * n.x * 1.5) * pow(1. - v * v, 1.4);
    c = mix(c, vec3(m), smoothstep(.6, 1., a) * .5);
  } else if (tipo == 3) {
    vec3 n = rui(vec2(vU.x * .6 - uT * .12 + se, v * .18 + se));
    a = smoothstep(.25, .8, n.x + .35 - av * .6) * (1. - v * v) * .7;
    c *= .7 + .6 * n.y;
    soma = 0.;
  } else if (tipo == 4) {
    float fio = 1. - smoothstep(.2, .29, av), som = 1. - smoothstep(.27, .62, av), g = exp(-av * 3.6) * .42 * (1. - av);
    vec3 dentro = mix(c * .92, vec3(m), .05 + .3 * smoothstep(.2, -.24, v));
    vec3 P = dentro * fio + c * g * (1. - fio);
    float A = max(fio * .96, som * .6);
    a = max(A, .02 + g);
    c = P / a;
    soma = 1. - A / a;
  } else {
    vec3 n = rui(vec2(vU.x * .5 - uT * .1 + se, v * .22 + uT * .04));
    float d = av + (n.x - .5) * .55;
    a = 1. - smoothstep(.45, .85, d);
    c = c * (.5 + .7 * n.y) + vec3(.09, .035, .16) * smoothstep(.35, .75, d) * 2.2;
    soma = 0.;
  }
  a *= vC.a;
  if (a < .003) discard;
  // o que passaria por baixo do tampo fica rente a ele: nada de luz se corta na mesa
  float wF = 1. / gl_FragCoord.w;
  if (vMd.y < uChao + .012 && cameraPosition.y > uChao + .1) wF *= clamp((uChao + .012 - cameraPosition.y) / (vMd.y - cameraPosition.y), 0., 1.);
  gl_FragDepth = clamp(vPr.x + vPr.y / wF, 0., 1.) * uFr;
  gl_FragColor = sai(c, a, soma);
}
`;
  const loteFitas = {
    malha: null, v: [],
    monta(g) {
      const geo = new THREE.BufferGeometry(); this.at = [[fP, 3, 'position'], [fU, 4, 'aU'], [fC, 4, 'aC']].map(([a, n, k]) => { const b = new THREE.BufferAttribute(a, n);
        b.setUsage(THREE.DynamicDrawUsage); geo.setAttribute(k, b); return b; }); const ix = new THREE.BufferAttribute(fI, 1); ix.setUsage(THREE.DynamicDrawUsage); geo.setIndex(ix); this.ix = ix;
      this.mat = this.mat || lote({ uniforms: prende({}, ['uT', 'uR', 'uLin', 'uFr', 'uChao']),
        vertexShader: 'attribute vec4 aU;\nattribute vec4 aC;\nvarying vec4 vU;\nvarying vec4 vC;\nvarying vec3 vMd;\nvarying vec2 vPr;\n' +
          'void main() { vMd = position; vPr = vec2(1. - projectionMatrix[2][2], projectionMatrix[3][2]) * .5; vU = aU; vC = aC; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }',
        fragmentShader: SF_F });
      this.malha = new THREE.Mesh(geo, this.mat); this.malha.frustumCulled = false; this.malha.renderOrder = 1036; this.malha.visible = false; this.malha.name = 'fitas'; g.add(this.malha);
    },
    solta() { if (this.malha) { this.malha.geometry.dispose(); this.malha = null; } this.v.length = 0; },
    quadro(dt, t) {
      fN = iN = 0; this.v = this.v.filter(f => !f.morto); for (const f of this.v) if (f.alfa > .002) desenhaFita(f, t); const m = this.malha; m.visible = iN > 0; if (!iN) return;
        m.geometry.setDrawRange(0, iN);
      for (const b of this.at) { b.clearUpdateRanges(); b.addUpdateRange(0, fN * b.itemSize); b.needsUpdate = true; } this.ix.clearUpdateRanges(); this.ix.addUpdateRange(0, iN);
        this.ix.needsUpdate = true;
    },
  };
  const TF = { luz: 0, raio: 1, seda: 2, fumaca: 3, risco: 4, sombra: 5 }; const pa = new V3(), pb = new V3(), pc = new V3(), td = new V3(), sd = new V3(), vd = new V3();
  // uma fita: pts (lista de V3) ou fn(u, t, out); a0..a1: a parte à vista; larg: número ou fn(u); plano: a normal do plano dela (sem ele, vira-se para o olho)
  E.novaFita = o => { const f = Object.assign({ tipo: 'luz', n: 24, larg: .06, a0: 0, a1: 1, cor: BR[0], luz: 1, alfa: 1, alfaU: null, plano: null, pts: null, fn: null, sem: r() * 9, comp: 1,
    morto: 0 }, o); loteFitas.v.push(f); return f; };
  const ponto = (f, u, t, o) => { if (f.fn) { f.fn(u, t, o); return o; } const P = f.pts, x = T.prende(u, 0, 1) * (P.length - 1), i = Math.min(x | 0, P.length - 2);
    return o.copy(P[i]).lerp(P[i + 1], x - i); };
  const desenhaFita = (f, t) => {
    let n = f.pts ? Math.max(2, Math.min(f.n || 99, f.nitido ? f.pts.length : Math.max(f.pts.length, 2))) : f.n; if (f.nitido && f.pts) n = f.pts.length;
      if (f.a1 - f.a0 < .001 || fN + n * 2 > MAXF) return; const i0 = fN; const ty = TF[f.tipo], c = f.cor;
    for (let i = 0; i < n; i++) {
      const s = i / (n - 1), u = f.a0 + (f.a1 - f.a0) * s; ponto(f, u, t, pa); ponto(f, Math.min(u + .004, 1), t, pb); ponto(f, Math.max(u - .004, 0), t, pc); td.subVectors(pb, pc);
        if (td.lengthSq() < 1e-12) td.set(0, 1, 0);
      if (f.plano) sd.crossVectors(f.plano, td); else { vd.subVectors(cam.p, pa); sd.crossVectors(td, vd); } const L = sd.length(); if (L < 1e-9) sd.copy(cam.lado);
        else sd.multiplyScalar(1 / L); if (i && sd.dot(pant) < 0 && !f.plano) sd.negate(); pant.copy(sd);
      const pt = f.nitido || ty === 1 || f.dura ? 1 : T.lisa3(Math.min(1, Math.min(s, 1 - s) / .2)), w = (typeof f.larg === 'function' ? f.larg(u, s, t) : f.larg) * (.2 + .8 * pt); let al = f.alfa * pt * (f.alfaU ? f.alfaU(u, s) : 1);
      for (let l = -1; l < 2; l += 2) { const q = fN * 3, e = fN * 4; fP[q] = pa.x + sd.x * w * l; fP[q + 1] = pa.y + sd.y * w * l; fP[q + 2] = pa.z + sd.z * w * l; fU[e] = u * f.comp;
        fU[e + 1] = l; fU[e + 2] = ty; fU[e + 3] = f.sem; fC[e] = c.r * f.luz; fC[e + 1] = c.g * f.luz; fC[e + 2] = c.b * f.luz; fC[e + 3] = al; fN++; }
      if (i) { const a = i0 + (i - 1) * 2; fI[iN++] = a; fI[iN++] = a + 1; fI[iN++] = a + 2; fI[iN++] = a + 1; fI[iN++] = a + 3; fI[iN++] = a + 2; }
    }
  }; const pant = new V3(); T.lisa3 = k => k * k * (3 - 2 * k);

  // ================================================================ a onda na imagem: o que já está desenhado torce num anel (só onde a cena é pintada direto na tela)
  const loteOnda = {
    malha: null, v: [], tex: null,
    monta(g) {
      this.mat = this.mat || new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, blending: THREE.NoBlending, toneMapped: false,
        uniforms: { uTela: { value: null }, uO: { value: [0, 1, 2].map(() => new THREE.Vector4()) }, uF: { value: [0, 0, 0] }, uA: { value: 1 } },
        vertexShader: 'varying vec2 vUv;\nvoid main() { vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }',
        fragmentShader: `
uniform sampler2D uTela;
uniform vec4 uO[3];
uniform float uF[3];
uniform float uA;
varying vec2 vUv;
void main() {
  vec2 d = vec2(0.);
  float s = 0.;
  for (int i = 0; i < 3; i++) {
    vec2 p = (vUv - uO[i].xy) * vec2(uA, 1.);
    float r = length(p), x = (r - uO[i].z) / max(uO[i].w, .001);
    float w = exp(-x * x) * uF[i];
    d -= normalize(p + .00001) / vec2(uA, 1.) * w * sin(clamp(x, -1.5, 1.5) * 2.);
    s += abs(w);
  }
  if (s < .0004) discard;
  gl_FragColor = vec4(texture2D(uTela, vUv + d * .9).r, texture2D(uTela, vUv + d).g, texture2D(uTela, vUv + d * 1.1).b, 1.);
}
` });
      this.malha = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat); this.malha.frustumCulled = false; this.malha.renderOrder = 1060; this.malha.visible = false; this.malha.name = 'onda';
      this.malha.onBeforeRender = R => { if (R.getRenderTarget()) { this.mat.uniforms.uF.value.fill(0); return; } R.getDrawingBufferSize(U.uRes.value); const z = U.uRes.value;
        if (!this.tex || this.tex.image.width !== z.x || this.tex.image.height !== z.y) { if (this.tex) this.tex.dispose(); this.tex = new THREE.FramebufferTexture(z.x, z.y);
        this.mat.uniforms.uTela.value = this.tex; } R.copyFramebufferToTexture(this.tex); }; g.add(this.malha);
    },
    solta() { if (this.tex) { this.tex.dispose(); this.tex = null; } if (this.malha) { this.malha.geometry.dispose(); this.malha = null; } this.v.length = 0; },
    quadro(dt) {
      this.v = this.v.filter(o => (o.i += dt) < o.dura && !o.morto); const m = this.malha;
        m.visible = this.v.length > 0 && nivel() >= 1 && !E.calmo && !(lig.renderer && lig.renderer.getRenderTarget()) && !E.semOnda; if (!m.visible) return; const u = this.mat.uniforms;
        u.uA.value = lig.camera.aspect || 1;
      for (let i = 0; i < 3; i++) { const o = this.v[i]; if (!o) { u.uF.value[i] = 0; continue; } const k = o.i / o.dura; pa.copy(o.p).project(lig.camera);
        u.uO.value[i].set(pa.x * .5 + .5, pa.y * .5 + .5, o.raio * (1 - (1 - k) * (1 - k)), o.larg * (.5 + k)); u.uF.value[i] = o.f * (1 - k) * (1 - k); }
    },
  };
  E.onda = (p, o) => {
    o = Object.assign({}, o); o.f = T.prende((o.f == null ? .03 : o.f) * .32, -.016, .016);                      // (um ar que treme, nunca uma lente)
    if (T.Cena && T.Cena.onda && !E.calmo) { T.tenta('onda', () => T.Cena.onda(p, o)); return; }                    // (a cena que pinta em duas vezes torce no acabamento dela)
    if (loteOnda.v.length < 3) loteOnda.v.push(Object.assign({ p: p.clone(), i: 0, dura: .55, raio: .5, larg: .07, f: .03 }, o));
  };
  const LOTES = [lMarcas, loteFitas, lCartoes, loteGraos, loteOnda];
  // a cena que pinta numa imagem de luz (para o brilho e o acabamento) recebe luz linear; a que pinta direto na tela, a cor já pronta
  // o milagre acontece por cima das duas erguidas: enquanto dura, o que é meu cai na metade da frente da profundidade (e entre si guarda a ordem)
  E.frente = null;
  const devolve = R => { R.getContext().depthRange(0, 1); };
  E.vePano = function (R) { U.uLin.value = R.getRenderTarget() ? 1 : 0; let f = E.frente; if (f && f.morto) f = E.frente = null;
    U.uFr.value = f ? .4 : 1; if (!f) return;                                   // (os cartões e as fitas escrevem a própria profundidade: uFr)
    R.getContext().depthRange(0, .4); this.onAfterRender = devolve; };

  // o que fica atrás das tabuletas mesmo num milagre (o arco): guarda a sua profundidade de verdade
  const veAtras = R => { U.uLin.value = R.getRenderTarget() ? 1 : 0; U.uFr.value = 1; };
  E.atras = m => { m.traverse(q => { if (q.isMesh) { q.onBeforeRender = veAtras; q.onAfterRender = () => { }; } }); return m; };

  // ================================================================ os atos: cada efeito que toca é um, com o seu relógio; ao acabar solta tudo o que pôs
  const FIOS = E.FEITOS = {}, FICAM = E.FICAM = {}, IGUAL = E.IGUAIS = {}; const atos = [];
  E.def = (nome, o) => { FIOS[nome] = o; }; E.defFica = (nome, fn) => { FICAM[nome] = fn; }; E.igual = (nome, a) => { IGUAL[nome] = a; };
  E.nomes = () => Object.keys(FIOS); E.tem = n => !!(FIOS[n] || IGUAL[n]);
  // um lugar com os seus eixos: x para a direita da tabuleta, y para o alto dela, z a cara. Um ponto solto: deitado na mesa, de cabeça para o fundo
  // quanto uma coisa encolhe para se ver do mesmo tamanho estando perto do olho (a mão fica a dois passos dele; a mesa, a sete)
  // o que é alto cabe na tela: desce o pé (no sentido de cima do olho) até o topo ficar abaixo da margem
  E.cabe = (p, alto, topo) => {
    if (!lig || !lig.camera) return p;
    const lim = topo || .86, q = p.clone();
    for (let i = 0; i < 24 && q.clone().addScaledVector(cam.cima, alto).project(lig.camera).y > lim; i++) q.addScaledVector(cam.cima, -.08);
    return q;
  };
  // o ponto que se vê em (x, y) da tela (de -1 a 1), a tantos passos do olho
  E.naTela = (x, y, prof) => { const k = lig.camera, P = k.projectionMatrix.elements; k.updateMatrixWorld(); return new V3(x * prof / P[0], y * prof / P[5], -prof).applyMatrix4(k.matrixWorld); };
  // quanto vale, ali no fundo, um tanto de pontos da tela
  E.pixels = (p, n) => { const k = lig && lig.camera; if (!k) return n * .008; const d = pa.copy(p).sub(k.position).dot(k.getWorldDirection(pb)); return n * 2 * Math.max(.1, d) / ((typeof innerHeight === 'number' ? innerHeight : 800) * k.projectionMatrix.elements[5]); };
  E.longe = p => { const q = lig && lig.camera && lig.camera.position; return q ? T.prende(q.distanceTo(p) / 6.8, .2, 1.15) : 1; };
  // o ponto da mesa que se vê onde este se vê
  E.noTampo = (p, h) => { const y = E.chao + (h || 0), q = lig && lig.camera && lig.camera.position; if (!q || Math.abs(p.y - q.y) < .01 || Math.abs(p.y - y) < .12) return p.clone().setY(y);
    const k = T.prende((y - q.y) / (p.y - q.y), 0, 6); return q.clone().lerp(p, 1).sub(q).multiplyScalar(k).add(q).setY(y); };
  // deitada: de face para cima E perto do tampo (as do duelo também olham para o alto, mas estão no ar, diante do olho)
  const noChao = L => L.z.y > .97 || (L.z.y > .8 && L.p.y - E.chao < .3 * L.esc + .05);
  class Lugar {
    constructor(o) { this.obj = null; this.p = new V3(); this.x = new V3(1, 0, 0); this.y = new V3(0, 0, -1); this.z = new V3(0, 1, 0); this.esc = 1;
      if (o && o.obj && o.obj.isObject3D) { this.tab = o; o = o.obj; } if (o && o.isObject3D) { this.obj = o; this.le(); } else if (o) { this.p.set(o.x || 0, o.y == null ? E.chao : o.y, o.z || 0);
      this.esc = E.longe(this.p); } this.deitada = noChao(this); }
    le() { const o = this.obj; if (!o || !o.parent) return this; o.updateWorldMatrix(true, false); const m = o.matrixWorld; m.extractBasis(this.x, this.y, this.z);
      this.esc = this.x.length() || 1; this.x.normalize(); this.y.normalize(); this.z.normalize(); this.p.setFromMatrixPosition(m);
      // (de costas para nós: os eixos são os da face que se vê)
      this.costas = this.z.dot(cam.frente) < 0; if (this.costas) { this.z.negate(); this.x.negate(); } this.deitada = noChao(this); return this;
    }
    // um ponto da tabuleta: a, b em larguras (−,5 a ,5 e −,7 a ,7), c à frente da cara
    em(a, b, c, o) { const s = this.esc; return (o || new V3()).copy(this.p).addScaledVector(this.x, a * s).addScaledVector(this.y, b * s).addScaledVector(this.z, (c || 0) * s); }
    // debaixo dela: na mesa, o tampo; no ar (o duelo é diante do olho), logo atrás
    sob(h) { return this.deitada ? this.p.clone().setY(E.chao + .006 + (h || 0)) : this.em(0, 0, -.06 + (h || 0)); }
    // na direção de outro lugar, sem sair do plano dela
    rumo(q) { const d = q.clone().sub(this.p); d.addScaledVector(this.z, -d.dot(this.z)); return d.lengthSq() < .01 ? d.copy(this.y) : d.normalize(); }
    naBorda(u, c, o) { const L = 4.8, d = ((u % 1) + 1) % 1 * L; let a, b; if (d < 1) { a = d - .5; b = -.7; } else if (d < 2.4) { a = .5; b = d - 1.7; } else if (d < 3.4) { a = 2.9 - d; b = .7;
      } else { a = -.5; b = 4.1 - d; } return this.em(a, b, c, o); }
  }
  E.Lugar = Lugar;
  class Ato {
    constructor(nome, o, def) {
      this.nome = nome; this.o = o; this.def = def; this.t = 0; this.fila = []; this.sem = []; this.objs = []; this.cart = []; this.fit = []; this.morto = 0;
        const p = o.povo || (o.tabuletas && o.tabuletas[0] && o.tabuletas[0].id && String(o.tabuletas[0].id).split('.')[0]) || (o.de && o.de.id && String(o.de.id).split('.')[0]) || 'romano';
      this.povo = PAL[p] ? p : 'romano'; const P = PAL[this.povo]; this.pal = P; let cp = null;
        try { cp = o.cor || (T.Tabuleta && T.Tabuleta.cor && T.Tabuleta.cor(this.povo)); if (cp && typeof cp === 'object' && !cp.isColor) cp = cp.luz || cp.cor || cp.viva; } catch (e) { cp = null; }
      this.luz = new Cor(P.luz); this.cor = new Cor(P.cor); if (cp) try { this.cor.set(cp); } catch (e) { /* uma cor que não se lê: fica a do povo */ }
      this.funda = new Cor(P.funda); this.brilho = new Cor(P.brilho); this.metal = new Cor(P.metal); this.ouro = new Cor('#ffc24a');
      const tb = o.tabuletas || []; this.A = new Lugar(o.de || tb[0] || { x: 0, z: 1 }); this.B = new Lugar(o.para || tb[1] || o.de || { x: 0, z: -1 });
        this.M = new V3().addVectors(this.A.p, this.B.p).multiplyScalar(.5);
        const perto = L => { if (L.obj) return L; for (const t of tb) if (t && t.obj && t.obj.parent) { const n = new Lugar(t); if (n.p.distanceTo(L.p) < .5 * n.esc + .1) return n; } return L; };
        this.A = perto(this.A); this.B = perto(this.B); const Q = this.B.obj ? this.B : this.A; this.px = Q.x.clone(); this.py = Q.y.clone(); this.pz = Q.z.clone(); this.flutua = !Q.deitada;
        this.altar = o.altar ? new Lugar(o.altar) : null; this.f = o.forca || 1; this.calmo = E.calmo;
      const e = this.calmo ? .75 : 1; this.dura = (typeof def.dura === 'function' ? def.dura(o) : def.dura || 1) * e;
        this.tc = (typeof def.contato === 'function' ? def.contato(o) : def.contato == null ? .4 : def.contato) * e; this.ve = 1 / e;
      this.contato = new Promise(k => { this.okC = k; }); this.fim = new Promise(k => { this.okF = k; });
    }
    // --- o tempo (em segundos do efeito)
    em(t, fn) { this.fila.push({ t, fn }); return this; }
    vai(a, b, fn, curva) { this.sem.push({ a, b, fn, curva: curva || (k => k), dentro: 0 }); return this; }
    sempre(fn) { this.sem.push({ a: 0, b: 1e9, fn: (k, t, dt) => fn(t, dt), curva: k => k }); return this; }
    passo(dt) {
      dt *= this.ve; this.t += dt; const t = this.t; if (this.A.obj) this.A.le(); if (this.B.obj) this.B.le();
      if (this.fila.length) { const v = this.fila.filter(f => f.t <= t).sort((a, b) => a.t - b.t);
        if (v.length) { this.fila = this.fila.filter(f => f.t > t); for (const f of v) T.tenta('efeito ' + this.nome, () => f.fn(this)); } }
      for (const s of this.sem.slice()) { if (t < s.a) continue; if (t >= s.b) { T.tenta('efeito ' + this.nome, () => s.fn(s.curva(1), t, dt)); this.sem.splice(this.sem.indexOf(s), 1);
        continue; } T.tenta('efeito ' + this.nome, () => s.fn(s.curva((t - s.a) / (s.b - s.a)), t, dt)); }
      if (t >= this.tc * this.ve) this.okC(); if (t >= this.dura * this.ve) this.acaba();
    }
    acaba() { if (this.morto) return; this.morto = 1; this.okC(); for (const c of this.cart) c.morto = 1; for (const f of this.fit) f.morto = 1; for (const m of this.objs) solta(m);
      this.objs.length = 0; const i = atos.indexOf(this); if (i >= 0) atos.splice(i, 1); this.okF(); }
    // o ponto entre as duas, à frente (h) do plano delas
    meio(h) { return this.flutua ? this.M.clone().addScaledVector(this.pz, h || 0) : this.M.clone().setY(E.chao + (h || 0)); }
    noPlano(p, a, R, o) { return (o || new V3()).copy(p).addScaledVector(this.px, Math.cos(a) * R).addScaledVector(this.py, Math.sin(a) * R); }
    // --- as ferramentas
    graos(rec, n, poe) { E.graos(rec, n, poe, this); return this; }
    jorra(a, b, rec, porSeg, poe) { let res = 0; const q = E.receita(rec);
      return this.vai(a, b, (k, t, dt) => { res += porSeg * dt; const n = res | 0; res -= n; if (n) E.graos(q, n, (p, i) => poe(p, i, k, t), this, 0); }); }
    cartao(tipo, o) { const c = E.novoCartao(tipo, o, 0); this.cart.push(c);
      // um feixe que chega à mesa deixa nela uma poça de luz redonda
      if (tipo === 'coluna' && o.pe && !o.semPoca && c.p.y < E.chao + .45) { const q = E.novoCartao('brilho', { p: E.noTampo(c.p, .012), x: E.EX, y: E.EMZ, larg: 1, c1: o.c1, c2: o.c2, luz: (o.luz || 1) * .55, alfa: 0 }, 0); this.cart.push(q);
        this.sempre(() => { q.larg = c.larg * 2.6; q.alfa = c.alfa; if (c.morto) q.morto = 1; }); }
      return c; }
    // (só o que está na mesa fica nela)
    marca(tipo, o) { o = Object.assign({}, o); if (o.dura && o.p && o.p.y > E.chao + .1) { const a = this.t, b = this.dura * this.ve, al = o.alfa == null ? 1 : o.alfa; o.dura = 0;
      this.vai(Math.max(a, b - .35), b, k => { c.alfa = al * (1 - k); }); }
      const c = E.novoCartao(tipo, Object.assign({ x: this.px, y: this.py, soma: 0 }, o), 1); if (o.dura) { E.ficaMarca(c, o.dura); } else this.cart.push(c); return c; }
    fita(o) { if (o.tipo === 'fumaca' && !o.alfaU) o.alfaU = u => Math.min(1, u * 7) * Math.min(1, (1 - u) * 2.2); const f = E.novaFita(o); this.fit.push(f); return f; }
    poe(m) { this.objs.push(m); grupo.add(m); return m; }
    // um cartão que nasce, cresce e some sozinho: larg [de, a], alfa o alto dela
    luzinha(t, dura, tipo, o) { this.em(t, () => { const q = Object.assign({}, o), l = q.larg || 1, a = q.alfa == null ? 1 : q.alfa; if (Array.isArray(l)) q.larg = l[0];
      const c = this.cartao(tipo, q); const at = q.ataque == null ? .15 : q.ataque;
      this.vai(t, t + dura, k => { if (Array.isArray(l)) c.larg = mix(l[0], l[1], 1 - Math.pow(1 - k, 3)); c.alfa = a * (k < at ? k / at : lisa(0, 1, (1 - k) / (1 - at))); c.k = k;
      if (q.move) q.move(c, k); if (k >= 1) c.morto = 1; }); }); return this; }
    anel(t, p, o) { o = Object.assign({ dura: .5, larg: 1.2, cor: this.luz, luz: 1.15, grosso: .03, x: this.px, y: this.py, irreg: .035, alfa: 1, tipo: 'anel' }, o);
      o.irreg /= Math.max(1, o.larg * .6); this.em(t, () => { const c = this.cartao('anel',
      { p, x: o.olho ? null : o.x, y: o.olho ? null : o.y, larg: o.larg, c1: o.cor, c2: o.c2 || (o.cor.clone ? o.cor.clone().lerp(BR[0], .45) : BR[0]), luz: o.luz, soma: o.soma == null ? 1 : o.soma,
      e: [0, o.grosso, o.irreg, 0] }); this.vai(t, t + o.dura, k => { const q = 1 - Math.pow(1 - k, 3); c.e[0] = q; c.e[1] = o.grosso * (1 + q); c.alfa = o.alfa * (1 - k) * (1 - k * .3);
      if (k >= 1) c.morto = 1; }); }); return this; }
    // o raio: anda aos saltos, com galhos, e bate de novo umas vezes
    raio(t, de, ate, o) {
      o = Object.assign({ dura: .34, vezes: this.calmo ? 1 : 4, larg: .16, cor: this.luz, luz: 2.2, galhos: 5, torto: .16, segue: 0 }, o); this.em(t, () => {
        let vivas = [], n = 0; const D = () => de.isVector3 ? de : de(), A = () => ate.isVector3 ? ate : ate();
        const bate = () => { for (const f of vivas) f.morto = 1; vivas = []; const a = D(), b = A(), pr = this.risca(a, b, o.torto, 6);
          vivas.push(this.fita({ tipo: 'raio', nitido: 1, pts: pr, larg: u => o.larg * (.75 + .5 * u), cor: o.cor, luz: o.luz })); const L = a.distanceTo(b);
          for (let g = 0; g < (n ? o.galhos - 2 : o.galhos); g++) { const i = (rr(.12, .85) * pr.length) | 0, p = pr[i]; const d = pb.subVectors(b, a).normalize().clone();
          d.addScaledVector(cam.lado, pm(1.1)).addScaledVector(cam.cima, pm(.5)).normalize(); const q = p.clone().addScaledVector(d, L * rr(.12, .34)); if (q.y < E.chao + .02) q.y = E.chao + .02;
          vivas.push(this.fita({ tipo: 'raio', nitido: 1, pts: this.risca(p, q, o.torto * 1.2, 4), larg: u => o.larg * .55 * (1 - u * .8), cor: o.cor, luz: o.luz * .8 })); } n++; };
        const tt = o.dura / o.vezes; for (let i = 0; i < o.vezes; i++) this.em(t + i * tt * rr(.8, 1.1), bate);
          this.vai(t, t + o.dura + .16, (k, tt) => { const pul = this.calmo ? 1 : .72 + .28 * Math.sin(tt * 90); for (const f of vivas) f.alfa = pul * lisa(1, .55, k);
          if (k >= 1) for (const f of vivas) f.morto = 1; });
      }); return this;
    }
    risca(a, b, torto, prof) { let P = [a.clone(), b.clone()], d = a.distanceTo(b) * torto;
      for (let i = 0; i < prof; i++) { const Q = [P[0]]; for (let j = 1; j < P.length; j++) { const m = P[j - 1].clone().lerp(P[j], rr(.42, .58));
      m.addScaledVector(cam.lado, pm(d)).addScaledVector(cam.cima, pm(d * .7)).addScaledVector(cam.frente, pm(d * .3)); Q.push(m, P[j]); } P = Q; d *= .52; } return P; }
    // um sinal riscado que se desenha sozinho: linhas em −1…1, no plano x, y
    sinal(linhas, o) { o = Object.assign({ p: this.B.p, x: cam.lado, y: cam.cima, esc: .4, cor: this.luz, luz: 1.5, larg: .055, tipo: 'risco' }, o); o.larg0 = o.larg;
      if (o.tipo === 'risco') { o.larg *= 1.35; o.luz *= .74; } const s = { k: 0, alfa: 1, esc: o.esc, p: o.p.clone(), x: o.x.clone(), y: o.y.clone(), rot: 0, fitas: [] },
      z = new V3().crossVectors(s.x, s.y).normalize(); const tot = linhas.reduce((a, l) => a + comprimento(l), 0); let ac = 0;
      for (const l of linhas) { const c = comprimento(l) / tot; s.fitas.push({ ini: ac, c,
      f: this.fita({ tipo: o.tipo, nitido: 1, pts: l.map(() => new V3()), larg: o.larg * o.esc / .4, cor: o.cor, luz: o.luz, plano: z, a1: 0 }), l }); ac += c * (o.junto == null ? 1 : o.junto);
      } s.tot = Math.max(...s.fitas.map(w => w.ini + w.c));
      // de perto ele é uma coisa: a luz risca e o ouro velho se forma atrás dela, com espessura; a luz fica só de contorno
      const co = c3(o.cor), so = o.tipo === 'risco' && o.esc >= .2 && E.relevo ? new THREE.Mesh(E.relevo(linhas, T.prende(o.larg0 / .4 * .62, .05, .085)), E.luzida({ k: 0, solido: 1, brilho: .30, aura: co })) : null, M4 = new THREE.Matrix4(), za = new V3();
      if (so) { const m = Math.max(co.r, co.g, co.b) || 1; so.material.uniforms.uCor.value.setRGB(mix(1, co.r / m, .45), mix(1, co.g / m, .45), mix(1, co.b / m, .45)); this.poe(so); }
      this.sempre(() => { if (so) { const a = Math.cos(s.rot), b = Math.sin(s.rot); za.crossVectors(s.x, s.y).normalize(); so.quaternion.setFromRotationMatrix(M4.makeBasis(pa.copy(s.x).multiplyScalar(a).addScaledVector(s.y, b), pb.copy(s.y).multiplyScalar(a).addScaledVector(s.x, -b), za));
        so.position.copy(s.p); so.scale.setScalar(Math.max(.001, s.esc)); const q = T.prende(s.k * 1.25 - .2, 0, 1); so.material.k = 1.1 * q; so.material.alfa = s.alfa; so.visible = q > 0 && s.alfa > .01; s.fino = 1 - .72 * q; } else s.fino = 1; });
      this.sempre(() => { const c = Math.cos(s.rot) * s.esc, d = Math.sin(s.rot) * s.esc; z.crossVectors(s.x, s.y).normalize();
      for (const w of s.fitas) { const P = w.f.pts; w.l.forEach(([a, b], i) => { P[i].copy(s.p).addScaledVector(s.x, a * c - b * d).addScaledVector(s.y, a * d + b * c); });
      w.f.a1 = T.prende((s.k * s.tot - w.ini) / w.c, 0, 1); w.f.alfa = s.alfa * s.fino; } }); return s; }
    // o pó de ouro que voa por uma curva e chega contado: cada chegada chama cai(i)
    voa(de, ate, n, o) { o = Object.assign({ vida: [.5, .8], alto: .6, cor: [c3('#fff2c0', 1.6), c3('#ffc24a', 1.5), c3('#ffb02e', 1.2)], t: [.03, .055], espalha: .28, s: [1, 18, 19] }, o);
      const q = E.receita({ s: o.s, t: o.t, vida: o.vida, cor: o.cor, soma: o.soma == null ? .85 : o.soma, desce: .1, sobe: .06, estica: .05, onda: .8, gira: 6 });
      E.graos(q, n, p => { const a = de.isVector3 ? de : de(p); p.x = a.x + pm(o.espalha); p.y = a.y + r() * o.espalha * .6; p.z = a.z + pm(o.espalha); p.vx = pm(.9); p.vy = rr(.6, 1.6) * o.alto * 2;
      p.vz = pm(.9); p.alvo = ate; }, this, o.exato); return this; }
    // a cena, se ela quiser ouvir
    clarao(cor, f, s) { f *= this.calmo ? .025 : .055; if (T.Cena && T.Cena.clarao) T.tenta('clarão', () => T.Cena.clarao(cor && cor.isColor ? cor : new Cor(cor || '#fff'), f, s || .25)); }
    treme(f, s) { if (!this.calmo && T.Cena && T.Cena.treme) T.tenta('treme', () => T.Cena.treme(f, s || .3)); }
    escurece(k, s) { if (T.Cena && T.Cena.escurece) T.tenta('escurece', () => T.Cena.escurece(k, s || .3)); }
    brasas(k) { if (T.Cena && T.Cena.brasas) T.tenta('brasas', () => T.Cena.brasas(k)); }
    // --- os jeitos de pôr os grãos
    ceu(p, a, b) { return p.clone().addScaledVector(cam.cima, a == null ? 3 : a).addScaledVector(cam.frente, b == null ? .5 : b); }
  }
  E.Ato = Ato; E.BRANCO = BR[0]; E.c3 = c3; const EX = E.EX = new V3(1, 0, 0), EMZ = E.EMZ = new V3(0, 0, -1), EY = E.EY = CIMA;
  const comprimento = l => { let s = 0; for (let i = 1; i < l.length; i++) s += Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1]); return s || .01; };
  const solta = m => { if (m.parent) m.parent.remove(m); m.traverse(x => { if (x.material && !x.material.userData.fica) x.material.dispose();
    if (x.geometry && x.userData.minha) x.geometry.dispose(); }); }; E.soltaObj = solta;
  // onde e com que passo um grão nasce
  E.bola = (c, R, v, cima) => p => { const a = r() * TAU, z = r() * 2 - 1, s = Math.sqrt(1 - z * z), q = R * Math.cbrt(r()), w = Array.isArray(v) ? rr(v[0], v[1]) : v * rr(.3, 1);
    p.x = c.x + Math.cos(a) * s * q; p.z = c.z + Math.sin(a) * s * q; p.y = c.y + z * q; p.vx = Math.cos(a) * s * w; p.vz = Math.sin(a) * s * w; p.vy = Math.abs(z) * w * (cima == null ? 1 : cima); };
  E.leque = (c, dir, aberto, v, R) => { const d = dir.clone().normalize(), x = new V3().crossVectors(d, Math.abs(d.y) > .9 ? EX : CIMA).normalize(), y = new V3().crossVectors(d, x);
    return p => { const a = r() * TAU, s = Math.sqrt(r()) * aberto, w = rr(v[0], v[1]), k = R || 0; const cx = Math.cos(a) * s, cy = Math.sin(a) * s; p.x = c.x + pm(k); p.y = c.y + pm(k) * .3;
    p.z = c.z + pm(k); p.vx = (d.x + x.x * cx + y.x * cy) * w; p.vy = (d.y + x.y * cx + y.y * cy) * w; p.vz = (d.z + x.z * cx + y.z * cy) * w; }; };
  E.daBorda = (L, v, sobe) => { const o = new V3(); return p => { L.naBorda(r(), rr(0, .05), o); p.x = o.x; p.y = o.y; p.z = o.z;
    const dx = o.x - L.p.x, dy = o.y - L.p.y, dz = o.z - L.p.z, n = Math.hypot(dx, dy, dz) || 1, w = rr(.4, 1) * v; p.vx = dx / n * w; p.vy = dy / n * w + rr(.5, 1) * (sobe || 0); p.vz = dz / n * w;
    }; };
  E.daFace = (L, v, z) => { const o = new V3(); return p => { L.em(pm(.47), pm(.67), z || .05, o); p.x = o.x; p.y = o.y; p.z = o.z; const w = rr(.4, 1) * v; p.vx = L.z.x * w + pm(v * .2);
    p.vy = L.z.y * w; p.vz = L.z.z * w + pm(v * .2); }; };
  // as marcas que ficam na mesa e somem devagar (fora do ato: o ato acaba e a queimadura ainda está lá)
  const ficam = []; E.ficaMarca = (c, dura) => { c.vida = 0; c.dura = dura; c.alfa0 = c.alfa; ficam.push(c); if (ficam.length > 14) { const x = ficam.shift(); x.morto = 1; } return c; };

  // ---------------------------------------------------------------- o passo de cada quadro
  let tempo = 0; const postos = new Set();
  const passo = (dt, t) => {
    if (!lig || !(dt > 0)) dt = 1e-4; dt = Math.min(dt, .1) * E.lento; tempo += dt; U.uT.value = tempo % 1000; U.uChao.value = E.chao; mede();
    for (const a of atos.slice()) T.tenta('efeito ' + a.nome, () => a.passo(dt)); for (const p of [...postos]) T.tenta('efeito ' + p.nome, () => p.passo(dt, tempo));
    for (let i = ficam.length - 1; i >= 0; i--) { const c = ficam[i]; c.vida += dt; const k = c.vida / c.dura;
      if (k >= 1 || c.morto) { c.morto = 1; ficam.splice(i, 1); } else { c.alfa = c.alfa0 * lisa(1, .45, k); if (c.apaga) c.e[0] = c.apaga * Math.max(0, 1 - k * 2.2); } }
    for (const l of LOTES) l.quadro(dt, tempo);
  };
  E.passo = passo; E.agora = () => tempo; E.pressa = k => { E.lento = k || 1; };
  E.toca = (nome, o) => {
    o = o || {}; let n = nome; if (!FIOS[n] && IGUAL[n]) { o = Object.assign({}, IGUAL[n].o, o); n = IGUAL[n].n || IGUAL[n]; } if (!FIOS[n]) { (E.faltam = E.faltam || {})[nome] = 1; n = 'padrao'; }
    if (!E.liga() || !FIOS[n]) return { contato: T.espera(250), fim: T.espera(600), para() { }, ato: null };
    if (!pronta) E.prepara(); const a = new Ato(n, o, FIOS[n]); atos.push(a); T.tenta('efeito ' + n, () => { a.r = FIOS[n].faz(a, o); });
      return { contato: a.contato, fim: a.fim, para: () => a.acaba(), ato: a, volta: a.r };
  };
  E.poe = (nome, objeto, o) => {
    o = o || {}; const fn = FICAM[nome] || FICAM.aura; if (!E.liga() || !fn) return () => { }; if (!pronta) E.prepara(); const L = new Lugar(objeto);
      const s = { nome, L, t: 0, k: 0, sai: 0, o, solta: null, passo: null, cart: [], objs: [] }; const pv = o.povo || (objeto && objeto.id && String(objeto.id).split('.')[0]) || 'romano';
      s.povo = PAL[pv] ? pv : 'romano'; s.pal = PAL[s.povo];
    s.cartao = (t, q) => { const c = E.novoCartao(t, q, 0); s.cart.push(c); return c; }; s.poe = m => { s.objs.push(m); grupo.add(m); return m; };
      const quadro = T.tenta('efeito ' + nome, () => fn(s, o)); let feito = 0;
    const fim = () => { postos.delete(s); for (const c of s.cart) c.morto = 1; for (const m of s.objs) solta(m); s.cart.length = s.objs.length = 0; }; s.fim = fim;
    s.passo = (dt, t) => { s.t += dt; if (L.obj && !L.obj.parent && L.obj.type !== 'Scene') { fim(); return; } L.le();
      s.k = T.prende(s.k + dt * (feito ? -1 / (o.sai || .35) : 1 / (o.entra || .35)), 0, 1); if (feito && s.k <= 0) { fim(); return; } quadro(s.k, dt, t); }; postos.add(s);
    const desfaz = agora => { feito = 1; if (agora === true) fim(); }; return desfaz;
  };
  E.limpa = () => { for (const a of atos.slice()) a.acaba(); for (const p of [...postos]) p.fim(); for (const c of ficam) c.morto = 1; ficam.length = 0; while (G.v.length) solta1(G.v.length - 1);
    gN = 0; lMarcas.v.length = lCartoes.v.length = 0; loteFitas.v.length = 0; loteOnda.v.length = 0; for (const l of LOTES) if (l.malha) l.malha.visible = false; };
  E.conta = () => ({ atos: atos.length, postos: postos.size, graos: G.v.length, cartoes: lCartoes.v.length, marcas: lMarcas.v.length, fitas: loteFitas.v.length, vertices: fN,
    objetos: grupo ? grupo.children.length - LOTES.length : 0 });
})(window.T = window.T || {});
