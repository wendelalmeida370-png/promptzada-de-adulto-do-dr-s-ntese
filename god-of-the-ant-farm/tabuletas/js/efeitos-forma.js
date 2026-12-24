'use strict';
// ============================================================
//  As formas feitas por código (T.Efeitos.Forma): torno, tubo, varredura, caixa, bola, placa recortada,
//  tudo numa malha só, com a cor, a aspereza e o metal em cada ponto. Servem às peças dos efeitos e às oferendas.
//   const f = new E.Forma(); f.tinta('#c9963b', .3, 1).torno([[0, 0], [.2, .1]], 24); f.em(0, .2, 0, 0, 0, 0, 1, () => f.bola(.1)); f.geo()
//  E a matéria dos efeitos (E.luzida): uma escultura de luz, ou uma coisa sólida, que se forma e se desfaz em pó.
// ============================================================
(function (T) {
  const E = T.Efeitos, V3 = THREE.Vector3, TAU = Math.PI * 2;
  const corC = new Map();
  const cor = c => {
    if (c && c.isColor) return c;
    let q = corC.get(c);
    if (!q) corC.set(c, q = new THREE.Color(c));
    return q;
  };

  class Forma {
    constructor() {
      this.P = []; this.N = []; this.C = []; this.M = []; this.UV = []; this.I = [];
      this.m = new THREE.Matrix4(); this.nm = new THREE.Matrix3();
      this.c = cor('#ffffff'); this.rug = .6; this.met = 0; this.regiao = null; this.fino = 1;   // (fino: quanto do detalhe pedido se faz nas bolas, nos tubos e no torno)
    }
    menos(n, m) { return Math.max(Math.min(n, m), Math.round(n * this.fino)); }

    // a cor, a aspereza (0 espelho, 1 baço) e o metal (0 ou 1) do que vier a seguir
    tinta(c, rug, met) {
      this.c = cor(c);
      if (rug != null) this.rug = rug;
      if (met != null) this.met = met;
      return this;
    }
    // um pedaço da folha das pinturas [x0, y0, x1, y1] (0 a 1), para o que vier a seguir; null: sem pintura
    pintura(g) { this.regiao = g || null; return this; }

    // o que fn fizer fica posto ali: lugar, giro (em radianos, x depois y depois z) e tamanho
    em(x, y, z, rx, ry, rz, s, fn) {
      if (typeof rx === 'function') { fn = rx; rx = ry = rz = 0; s = 1; }
      const v = this.m.clone();
      const e = Array.isArray(s) ? new V3(...s) : new V3(1, 1, 1).multiplyScalar(s == null ? 1 : s);
      const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(rx || 0, ry || 0, rz || 0, 'YXZ'));
      this.m.multiply(new THREE.Matrix4().compose(new V3(x, y, z), q, e));
      fn(this);
      this.m = v;
      return this;
    }

    // uma malha de nu × nv: fn(u, v, saida) dá o ponto; o.cor(u, v, p) → cor ou [cor, aspereza, metal]
    grade(nu, nv, fn, o) {
      o = o || {};
      const b = this.P.length / 3, W = nu + 1, Q = [], p = new V3();
      for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { fn(i / nu, j / nv, p); Q.push(p.clone()); }
      const Ns = Q.map(() => new V3()), a = new V3(), c = new V3(), n = new V3(), ind = [];
      const tri = (x, y, z) => {
        a.subVectors(Q[y], Q[x]); c.subVectors(Q[z], Q[x]); n.crossVectors(a, c);
        if (n.lengthSq() < 1e-14) return;
        if (o.vira) n.negate();
        Ns[x].add(n); Ns[y].add(n); Ns[z].add(n);
        if (o.vira) ind.push(x, z, y); else ind.push(x, y, z);
      };
      for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const q = j * W + i; tri(q, q + 1, q + W); tri(q + 1, q + W + 1, q + W); }
      if (o.fecha) for (let j = 0; j <= nv; j++) { const x = j * W, y = x + nu; Ns[x].add(Ns[y]); Ns[y].copy(Ns[x]); }
      // os polos: um ponto só, uma normal só
      for (const j of [0, nv]) {
        const x = j * W;
        if (Q[x].distanceToSquared(Q[x + (nu >> 1)]) < 1e-10) { n.set(0, 0, 0); for (let i = 0; i <= nu; i++) n.add(Ns[x + i]); for (let i = 0; i <= nu; i++) Ns[x + i].copy(n); }
      }
      this.nm.getNormalMatrix(this.m);
      const g = o.pintura || this.regiao, rep = o.repete || [1, 1];
      for (let k = 0; k < Q.length; k++) {
        const u = (k % W) / nu, v = Math.floor(k / W) / nv;
        let q = o.cor ? o.cor(u, v, Q[k]) : null, ru = this.rug, me = this.met;
        if (Array.isArray(q)) { ru = q[1] == null ? ru : q[1]; me = q[2] == null ? me : q[2]; q = q[0]; }
        q = q ? cor(q) : this.c;
        const so = o.sombra ? o.sombra(u, v, Q[k]) : 1;
        n.copy(Ns[k]).applyMatrix3(this.nm).normalize();
        p.copy(Q[k]).applyMatrix4(this.m);
        this.P.push(p.x, p.y, p.z); this.N.push(n.x, n.y, n.z);
        this.C.push(q.r * so, q.g * so, q.b * so); this.M.push(ru, me);
        if (g) this.UV.push(T.entre(g[0], g[2], (u * rep[0]) % 1.0001), T.entre(g[1], g[3], (v * rep[1]) % 1.0001)); else this.UV.push(.996, .996);
      }
      const inv = this.m.determinant() < 0;
      for (let k = 0; k < ind.length; k += 3) this.I.push(b + ind[k], b + ind[k + (inv ? 2 : 1)], b + ind[k + (inv ? 1 : 2)]);
      return this;
    }

    // o torno: pontos [raio, altura]; lados; o.de, o.ate: só uma parte da volta; o.liso: a curva passa pelos pontos
    torno(pts, lados, o) {
      o = o || {};
      let P = pts;
      if (o.liso) P = curva(pts.map(([x, y]) => new V3(x, y, 0)), (pts.length - 1) * o.liso).map(p => [Math.max(p.x, 0), p.y]);
      const a0 = o.de || 0, a1 = o.ate == null ? TAU : o.ate, n = P.length - 1;
      return this.grade(this.menos(lados || 24, 8), n, (u, v, p) => {
        const q = P[Math.round(v * n)], a = a0 + (a1 - a0) * u, r = q[0] * (o.raio ? o.raio(u, v) : 1);
        p.set(Math.sin(a) * r, q[1], Math.cos(a) * r);
      }, Object.assign({ fecha: o.ate == null }, o));
    }

    // um tubo por uma lista de pontos: raio número ou fn(u) → r ou [r, r2] (achatado)
    tubo(pts, raio, lados, o) {
      o = o || {};
      const P = o.reto ? pts.map(p => p.isVector3 ? p : new V3(...p)) : curva(pts.map(p => p.isVector3 ? p : new V3(...p)), this.menos(o.n || pts.length * 4, 3), o.anel);
      const n = P.length - 1, Q = quadros(P, o.anel, o.cima);
      const ta = o.tampa !== false && !o.anel;
      const L = ta ? n + 2 : n;
      return this.grade(this.menos(lados || 8, 4), L, (u, v, p) => {
        let j = Math.round(v * L);
        let k = 1;
        if (ta) { if (j === 0) k = .001; if (j === L) k = .001; j = T.prende(j - 1, 0, n); }
        const w = j / n, R = typeof raio === 'function' ? raio(w) : raio, r1 = Array.isArray(R) ? R[0] : R, r2 = Array.isArray(R) ? R[1] : R;
        const a = u * TAU + (o.torce ? o.torce * w : 0), q = Q[j];
        p.copy(P[j]).addScaledVector(q.x, Math.cos(a) * r1 * k).addScaledVector(q.y, Math.sin(a) * r2 * k);
      }, Object.assign({ fecha: 1, vira: 1 }, o, { cor: o.cor && ta ? (u, v, p) => o.cor(u, T.prende((v * L - 1) / n, 0, 1), p) : o.cor }));
    }

    // uma bola (ou um ovo, pelos três raios)
    bola(r, ry, rz, nu, nv, o) {
      const y = ry || r, z = rz || r;
      return this.grade(this.menos(nu || 12, 5), this.menos(nv || 8, 3), (u, v, p) => {
        const a = u * TAU, b = (v - .5) * Math.PI;
        p.set(Math.sin(a) * Math.cos(b) * r, Math.sin(b) * y, Math.cos(a) * Math.cos(b) * z);
      }, Object.assign({ fecha: 1 }, o));
    }

    // uma caixa de quinas tiradas (c: o chanfro); a origem no meio
    caixa(w, h, d, c, o) {
      c = c == null ? Math.min(w, h, d) * .12 : c;
      const g = new THREE.BoxGeometry(1, 1, 1), X = w / 2, Y = h / 2, Z = d / 2;
      g.dispose();
      const F = [[[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]],
        [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
      const T3 = [], S = [X, Y, Z];
      const canto = (s, eixo) => { const q = [s[0] * (X - c), s[1] * (Y - c), s[2] * (Z - c)]; q[eixo] = s[eixo] * S[eixo]; return q; };
      const eixoDe = v => v[0] ? 0 : v[1] ? 1 : 2;
      const lado = (n, a, b, i, j) => n.map((x, k) => x + a[k] * i + b[k] * j);
      for (const [n, a, b] of F) { const e = eixoDe(n), v = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => canto(lado(n, a, b, i, j), e)); T3.push([v[0], v[1], v[2]], [v[0], v[2], v[3]]); }
      if (c > 0) {
        const E3 = [[0, 1, 2], [1, 2, 0], [2, 0, 1]];
        for (const [e, f, g2] of E3) for (const s of [-1, 1]) for (const t of [-1, 1]) {
          const mk = (w3, face) => { const q = [0, 0, 0]; q[e] = s; q[f] = t; q[g2] = w3; return canto(q, face); };
          const v = [mk(-1, e), mk(1, e), mk(1, f), mk(-1, f)]; T3.push([v[0], v[1], v[2]], [v[0], v[2], v[3]]);
        }
        for (const i of [-1, 1]) for (const j of [-1, 1]) for (const k of [-1, 1]) T3.push([canto([i, j, k], 0), canto([i, j, k], 1), canto([i, j, k], 2)]);
      }
      return this.lascas(T3, o);
    }

    // triângulos soltos, de faces chapadas, virados para fora do meio deles
    lascas(L, o) {
      o = o || {};
      const m = new V3(); let k = 0;
      for (const t of L) for (const p of t) { m.x += p[0]; m.y += p[1]; m.z += p[2]; k++; }
      m.divideScalar(k || 1);
      this.nm.getNormalMatrix(this.m);
      const a = new V3(), b = new V3(), c = new V3(), n = new V3(), d = new V3(), inv = this.m.determinant() < 0;
      for (const t of L) {
        a.set(...t[0]); b.set(...t[1]); c.set(...t[2]);
        n.subVectors(b, a).cross(d.subVectors(c, a));
        if (!o.fica && n.dot(d.copy(a).add(b).add(c).divideScalar(3).sub(m)) < 0) { n.negate(); const x = b.clone(); b.copy(c); c.copy(x); }
        n.applyMatrix3(this.nm).normalize();
        const i = this.P.length / 3;
        for (const p of [a, b, c]) {
          const q = o.cor ? cor(o.cor(p, n)) : this.c;
          const w = p.clone().applyMatrix4(this.m);
          this.P.push(w.x, w.y, w.z); this.N.push(n.x, n.y, n.z); this.C.push(q.r, q.g, q.b); this.M.push(this.rug, this.met);
          if (this.regiao && o.uv) { const s = o.uv(p), g = this.regiao; this.UV.push(T.entre(g[0], g[2], s[0]), T.entre(g[1], g[3], s[1])); } else this.UV.push(.996, .996);
        }
        this.I.push(i, i + (inv ? 2 : 1), i + (inv ? 1 : 2));
      }
      return this;
    }

    // uma placa recortada (contorno em x, y; fur: contornos dos furos), de espessura e, com a quina tirada; a origem no meio da espessura
    placa(cont, e, ch, o) {
      o = o || {};
      const s = new THREE.Shape(cont.map(p => new THREE.Vector2(p[0], p[1])));
      for (const f of o.furos || []) s.holes.push(new THREE.Path(f.map(p => new THREE.Vector2(p[0], p[1]))));
      const c = ch || 0;
      const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(e - 2 * c, .001), bevelEnabled: c > 0, bevelThickness: c, bevelSize: c, bevelOffset: -c, bevelSegments: o.voltas || 1,
        curveSegments: 6 });
      g.translate(0, 0, -(e - 2 * c) / 2);
      this.junta(g, o); g.dispose();
      return this;
    }

    // uma geometria pronta do three
    junta(g, o) {
      o = o || {};
      const p = g.attributes.position, nn = g.attributes.normal, b = this.P.length / 3, a = new V3(), n = new V3();
      this.nm.getNormalMatrix(this.m);
      const box = this.regiao ? new THREE.Box3().setFromBufferAttribute(p) : null;
      for (let i = 0; i < p.count; i++) {
        a.fromBufferAttribute(p, i); n.fromBufferAttribute(nn, i);
        const q = o.cor ? cor(o.cor(a, n)) : this.c;
        if (this.regiao) { const r = this.regiao; this.UV.push(T.entre(r[0], r[2], (a.x - box.min.x) / (box.max.x - box.min.x)),
          T.entre(r[1], r[3], (a.y - box.min.y) / (box.max.y - box.min.y))); } else this.UV.push(.996, .996);
        if (o.dobra) o.dobra(a, n);
        a.applyMatrix4(this.m); n.applyMatrix3(this.nm).normalize();
        this.P.push(a.x, a.y, a.z); this.N.push(n.x, n.y, n.z); this.C.push(q.r, q.g, q.b); this.M.push(this.rug, this.met);
      }
      const inv = this.m.determinant() < 0, k = g.index ? g.index.array : null, L = k ? k.length : p.count;
      for (let i = 0; i < L; i += 3) { const x = k ? k[i] : i, y = k ? k[i + 1] : i + 1, z = k ? k[i + 2] : i + 2; this.I.push(b + x, b + (inv ? z : y), b + (inv ? y : z)); }
      return this;
    }

    get triangulos() { return this.I.length / 3; }
    // escurece o que está fundo: a altura e o que fica por baixo (uma sombra barata, assada na cor)
    assenta(k) {
      let a = 1e9, b = -1e9;
      for (let i = 1; i < this.P.length; i += 3) { a = Math.min(a, this.P[i]); b = Math.max(b, this.P[i]); }
      for (let i = 0; i < this.P.length; i += 3) {
        const h = (this.P[i + 1] - a) / Math.max(b - a, .001), s = 1 - k * (1 - Math.min(1, h * 2.6)) * .7 - k * .25 * Math.max(0, -this.N[i + 1]);
        this.C[i] *= s; this.C[i + 1] *= s; this.C[i + 2] *= s;
      }
      return this;
    }
    geo() {
      const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n);
      g.setAttribute('position', f(this.P, 3)); g.setAttribute('normal', f(this.N, 3)); g.setAttribute('color', f(this.C, 3)); g.setAttribute('aM', f(this.M, 2)); g.setAttribute('uv', f(this.UV, 2));
      g.setIndex(this.P.length / 3 > 65535 ? new THREE.BufferAttribute(new Uint32Array(this.I), 1) : new THREE.BufferAttribute(new Uint16Array(this.I), 1));
      g.computeBoundingBox(); g.computeBoundingSphere();
      return g;
    }
  }
  E.Forma = Forma;

  // uma curva lisa que passa pelos pontos, em n pedaços
  const curva = E.curva = (P, n, anel) => {
    if (P.length < 3 && !anel) { const o = []; for (let i = 0; i <= n; i++) o.push(P[0].clone().lerp(P[1], i / n)); return o; }
    return new THREE.CatmullRomCurve3(P, !!anel, 'centripetal').getPoints(n);
  };
  // os eixos ao longo de um caminho, sem torcer
  const quadros = (P, anel, cima) => {
    const n = P.length, O = [], t = new V3(), ta = new V3();
    let x = null;
    for (let i = 0; i < n; i++) {
      t.subVectors(P[Math.min(i + 1, n - 1)], P[Math.max(i - 1, 0)]);
      if (anel && (i === 0 || i === n - 1)) t.subVectors(P[1], P[n - 2]);
      t.normalize();
      if (!x) { x = cima ? new V3(...cima) : Math.abs(t.y) < .9 ? new V3(0, 1, 0) : new V3(1, 0, 0); } else { ta.crossVectors(O[i - 1].t, t); const s = ta.length();
        if (s > 1e-6) x.applyAxisAngle(ta.divideScalar(s), Math.asin(Math.min(s, 1))); }
      x = x.clone().addScaledVector(t, -x.dot(t)).normalize();
      O.push({ x: x.clone(), y: new V3().crossVectors(t, x).normalize(), t: t.clone() });
    }
    return O;
  };

  // ---------------------------------------------------------------- a matéria: luz ou coisa
  const SV = `
attribute vec2 aM;
varying vec3 vN;
varying vec3 vP;
varying vec3 vO;
varying vec3 vC;
varying vec2 vM2;
void main() {
  vO = position;
  vC = color;
  vM2 = aM;
  mat4 M = modelMatrix;
#ifdef USE_INSTANCING
  M = modelMatrix * instanceMatrix;
#endif
  vec4 p = M * vec4(position, 1.);
  vP = p.xyz;
  vN = normalize(mat3(M) * normal);
  gl_Position = projectionMatrix * viewMatrix * p;
}
`;
  const SF = `
varying vec3 vN;
varying vec3 vP;
varying vec3 vO;
varying vec3 vC;
varying vec2 vM2;
uniform vec3 uCor;
uniform vec3 uAura;
uniform vec4 uQ;
uniform vec3 uSol;
uniform float uEsc;
uniform float uPad;
${E.GLSL_RUIDO}
${E.GLSL_SAI}
void main() {
  float k = uQ.x, so = uQ.y, br = uQ.z;
  vec3 N = normalize(vN), V = normalize(cameraPosition - vP);
  if (!gl_FrontFacing) N = -N;
  vec3 o = vO * uEsc;
  vec3 n1 = rui(o.xy * .55 + o.z * vec2(.41, .23)), n2 = rui(o.zy * .8 + o.x * vec2(.3, .7));
  float corte = n1.x * .6 + n2.x * .4, lim = k * 1.12;
  if (corte > lim) discard;
  float bo = k < .999 ? smoothstep(lim - .12, lim, corte) : 0.;
  float nv = max(dot(N, V), 0.), fr = pow(1. - nv, 2.4);
  float ru = vM2.x, me = vM2.y;
  vec3 base = vC * uCor;
  float pad = 0.;
  if (uPad > 1.5) { vec2 p = vec2(atan(vO.x, vO.z) * 3.5, vO.y * 9.);
    p.x += .5 * mod(floor(p.y), 2.);
    vec2 f = vec2(fract(p.x) - .5, fract(p.y)); float e = length(vec2(f.x, f.y - .85) * vec2(1.7, 1.));
    pad = smoothstep(.95, .8, e) * smoothstep(.55, .85, e); base *= .55 + .7 * smoothstep(1., .2, e); }
  else if (uPad > .5) { pad = pow(n2.y, 6.) * 1.5; }
  float d = max(dot(N, uSol), 0.);
  vec3 H = normalize(uSol + V), R = reflect(-V, N);
  float sp = pow(max(dot(N, H), 0.), mix(120., 10., ru)) * mix(1.8, .18, ru);
  float en = exp(-pow((R.y - .62) * 3.2, 2.)) * .95 + exp(-pow((R.x + R.y * .3 - .5) * 5., 2.)) * .5 + .12 + .25 * max(R.y, 0.);
  vec3 amb = mix(vec3(.11, .08, .07), vec3(.34, .3, .28), N.y * .5 + .5);
  vec3 lit = base * (1. - me) * (amb + d * vec3(1.3, 1.08, .84)) + base * me * (en * vec3(1.35, 1.12, .82) + amb * .4) + mix(vec3(.14), base, me) * sp * vec3(1.2, 1., .8);
  vec3 lz = uAura * (fr * 1.9 + .13 + .5 * pow(n1.y, 5.) + sp * .5 + pad * .8);
  vec3 c = mix(lz, lit + uAura * (fr * br + pad * br), so) + uAura * bo * 3.;
  c /= 1. + max(max(c.r, max(c.g, c.b)) - .7, 0.) * .45;
  float a = mix(clamp(fr * 1.1 + .15 + pad * .4 + bo, 0., 1.), 1., so) * uQ.w;
  gl_FragColor = sai(c, a, (1. - so) * .9);
}
`;
  let mae = null;
  // o.k: 0 desfeita … 1 inteira · o.solido: 0 luz … 1 coisa · o.brilho: a luz que a contorna · o.alfa · o.pad: 0 lisa, 1 veios, 2 escamas
  E.luzida = o => {
    o = o || {};
    if (!mae) mae = E.material({ vertexColors: true, depthWrite: true, vertexShader: SV, fragmentShader: SF,
      uniforms: E.U({ uCor: { value: null }, uAura: { value: null }, uQ: { value: null }, uEsc: { value: 1 }, uPad: { value: 0 } }, 'uSol') });
    const m = mae.clone();
    m.uniforms = E.U({ uCor: { value: new THREE.Color(o.cor || '#ffffff') }, uAura: { value: new THREE.Color(o.aura || '#ffd27a').multiplyScalar(o.luz || 1) },
      uQ: { value: new THREE.Vector4(o.k == null ? 1 : o.k, o.solido || 0, o.brilho == null ? .5 : o.brilho, o.alfa == null ? 1 : o.alfa) }, uEsc: { value: o.esc || 1.6 },
      uPad: { value: o.pad || 0 } }, 'uSol');
    const Q = m.uniforms.uQ.value;
    Object.defineProperties(m, { k: { get: () => Q.x, set: v => { Q.x = v; } }, solido: { get: () => Q.y, set: v => { Q.y = v; } }, brilho: { get: () => Q.z, set: v => { Q.z = v; } },
      alfa: { get: () => Q.w, set: v => { Q.w = v; } } });
    return m;
  };
  E.aquece.push(() => new THREE.Mesh(E.pecaGeo('pedra'), E.luzida()));

  // ---------------------------------------------------------------- as peças guardadas pelo nome (a geometria faz-se uma vez)
  const PEC = E.PECAS = {}, GEO = {};
  E.defPeca = (nome, fn) => { PEC[nome] = fn; };
  E.pecaGeo = nome => { let g = GEO[nome]; if (!g) { const f = new Forma(); PEC[nome](f); g = GEO[nome] = f.geo(); } return g; };
  // um sinal feito coisa: as linhas dele viram um relevo de ouro velho (a geometria guarda-se pelo desenho)
  const RELEVO = new Map();
  E.relevo = (linhas, ra) => {
    const ch = ra.toFixed(3) + JSON.stringify(linhas, (k, v) => typeof v === 'number' ? Math.round(v * 100) : v); let g = RELEVO.get(ch); if (g) return g;
    const f = new Forma(); f.tinta('#e6ad48', .30, 1); for (const l of linhas) { const P = l.map(([x, y]) => new V3(x, y, 0)), n = Math.min(40, Math.max(3, P.length * 2)), fe = l.length > 6 && P[0].distanceTo(P[P.length - 1]) < .03;
      f.tubo(P, u => [ra * (fe ? 1 : .72 + .28 * Math.sin(u * Math.PI)), ra * .8], 8, { n, reto: P.length > 18 || P.length === 2 }); }
    g = f.geo(); RELEVO.set(ch, g); if (RELEVO.size > 48) { const v = RELEVO.keys().next().value; RELEVO.get(v).dispose(); RELEVO.delete(v); } return g; };
  E.peca = (nome, o) => {
    const m = new THREE.Mesh(E.pecaGeo(nome), E.luzida(o));
    m.renderOrder = o && o.ordem || 1020; m.onBeforeRender = E.vePano; m.frustumCulled = false; m.name = nome;
    return m;
  };
  E.soltaPecas = () => { for (const k in GEO) { GEO[k].dispose(); delete GEO[k]; } };
  // grãos que nascem na superfície de uma peça (ela a desfazer-se em pó)
  E.daPeca = (m, v, sobe) => {
    const P = m.geometry.attributes.position, N = m.geometry.attributes.normal, a = new V3(), n = new V3(); m.updateWorldMatrix(true, false);
    return p => { const i = (E.r() * P.count) | 0; a.fromBufferAttribute(P, i).applyMatrix4(m.matrixWorld); n.fromBufferAttribute(N, i).transformDirection(m.matrixWorld);
      const w = v * E.rr(.3, 1); p.x = a.x; p.y = a.y; p.z = a.z; p.vx = n.x * w; p.vy = n.y * w + (sobe || 0) * E.rr(.4, 1); p.vz = n.z * w; };
  };
})(window.T = window.T || {});
