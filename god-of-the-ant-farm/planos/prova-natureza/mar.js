'use strict';
// The sea born of the wind: a spectrum (JONSWAP, attenuated by the depth: TMA) made in JavaScript from the wind, its fetch and the swell,
// evolved and summed on the card by three cascades of FFT; the same spectrum read in JavaScript gives the height to whoever floats.
(function (X) {
  const THREE = window.THREE, g = 9.81, TAU = Math.PI * 2;
  const VS = `precision highp float; in vec3 position; void main() { gl_Position = vec4(position.xy, 0., 1.); }`;
  const tri = () => { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); return q; };
  const Pass = X.Pass = class {
    constructor(fs, u) { this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VS, fragmentShader: 'precision highp float; precision highp int; precision highp sampler2D; precision highp sampler3D;\n' + fs, uniforms: u, depthTest: false, depthWrite: false });
      this.mesh = new THREE.Mesh(Pass.geo || (Pass.geo = tri()), this.mat); this.mesh.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.mesh); this.u = u; }
    run(r, rt, layer) { r.setRenderTarget(rt || null, layer || 0); r.render(this.sc, Pass.cam || (Pass.cam = new THREE.Camera())); }
  };
  // a seeded chance (mulberry32): the same sea for the same wind
  const semente = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const gauss = r => Math.sqrt(-2 * Math.log(Math.max(1e-9, r()))) * Math.cos(TAU * r());

  // the energy of a wave of length 2π/k going towards th: the wind sea (JONSWAP) and the swell of a storm gone by
  function jonswap(w, U, F) { const wp = 22 * Math.pow(g * g / (U * F), 1 / 3), a = 0.076 * Math.pow(U * U / (F * g), 0.22), s = w <= wp ? 0.07 : 0.09, r = Math.exp(-((w - wp) ** 2) / (2 * s * s * wp * wp));
    return [a * g * g / w ** 5 * Math.exp(-1.25 * (wp / w) ** 4) * Math.pow(3.3, r), wp]; }
  const lgam = x => { const c = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, 0.1208650973866179e-2, -0.5395239384953e-5]; let y = x, t = x + 5.5; t -= (x + 0.5) * Math.log(t); let s = 1.000000000190015; for (const q of c) s += q / ++y; return -t + Math.log(2.5066282746310005 * s / x); };
  const cosNorm = s => Math.exp((2 * s - 1) * Math.LN2 + 2 * lgam(s + 1) - lgam(2 * s + 1)) / Math.PI; // (∫ cos^2s(θ/2) over the turn = 1)
  function espalha(w, wp, U, th, extra) { const s = (w <= wp ? 9.77 * Math.pow(w / wp, 4.06) : 6.97 * Math.pow(w / wp, -2.33 - 1.45 * (U * wp / g - 1.17))) + (extra || 0); const S = Math.min(60, Math.max(0.3, s)); return cosNorm(S) * Math.pow(Math.abs(Math.cos(th / 2)), 2 * S); }
  function energia(kx, kz, mar) {
    const k = Math.hypot(kx, kz); if (k < 1e-6) return 0; const d = mar.fundo || 1e9, th = Math.tanh(Math.min(20, k * d)), w = Math.sqrt(g * k * th), dw = g * (th + k * d * (1 - th * th)) / (2 * w), a = Math.atan2(kz, kx); let e = 0;
    const wh = w * Math.sqrt(d / g), phi = wh <= 1 ? 0.5 * wh * wh : wh < 2 ? 1 - 0.5 * (2 - wh) ** 2 : 1; // (TMA)
    for (const m of mar.ondas) { const [S, wp] = jonswap(w, m.U, m.F); let dif = a - m.rumo; dif = Math.atan2(Math.sin(dif), Math.cos(dif)); e += m.k * S * phi * espalha(w, wp, m.U, dif, m.junto) * Math.abs(dw) / k * Math.exp(-k * k * (mar.fino || 0.0004)); }
    return e;
  }
  const Mar = X.Mar = class {
    constructor(r, o) {
      this.r = r; this.N = o.N || 128; this.L = o.L || [900, 131, 19.3, 2.9]; // (each cascade carries the waves of its own size: from its tile's 24th part to the next's)
      this.T = o.T || 600; this.lambda = o.lambda || 1; const N = this.N, C = this.L.length; this.C = C;
      const rt = (w, h, n, type, mips) => new THREE.WebGLRenderTarget(w, h, { count: n, type, format: THREE.RGBAFormat, minFilter: mips ? THREE.LinearMipmapLinearFilter : THREE.NearestFilter, magFilter: mips ? THREE.LinearFilter : THREE.NearestFilter, wrapS: mips ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping, wrapT: mips ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping, generateMipmaps: !!mips, depthBuffer: false });
      this.a = rt(N * C, N, 2, THREE.FloatType); this.b = rt(N * C, N, 2, THREE.FloatType);
      this.out = this.L.map(() => [0, 1].map(() => rt(N, N, 2, THREE.HalfFloatType, true))); this.par = 0;
      for (const p of this.out) for (const q of p) for (const t of q.textures) t.anisotropy = 8;
      this.h0 = new THREE.DataTexture(new Float32Array(N * C * N * 4), N * C, N, THREE.RGBAFormat, THREE.FloatType); this.kw = new THREE.DataTexture(new Float32Array(N * C * N * 4), N * C, N, THREE.RGBAFormat, THREE.FloatType);
      const CX = 'vec2 cm(vec2 a, vec2 b) { return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }\n';
      this.evolui = new Pass(CX + `uniform sampler2D h0, kw; uniform float t; layout(location = 0) out vec4 A; layout(location = 1) out vec4 B;
void main() { ivec2 p = ivec2(gl_FragCoord.xy); vec4 h = texelFetch(h0, p, 0), q = texelFetch(kw, p, 0); float ph = q.w * t; vec2 e = vec2(cos(ph), -sin(ph));
  vec2 H = cm(h.xy, e) + cm(h.zw, vec2(e.x, -e.y)), iH = vec2(-H.y, H.x); float kx = q.x, kz = q.y, ik = q.z;
  vec2 Dx = iH * kx * ik, Dz = iH * kz * ik, Dy = H, Dxz = -H * kx * kz * ik, Dyx = iH * kx, Dyz = iH * kz, Dxx = -H * kx * kx * ik, Dzz = -H * kz * kz * ik;
  A = vec4(Dx.x - Dz.y, Dx.y + Dz.x, Dy.x - Dxz.y, Dy.y + Dxz.x); B = vec4(Dyx.x - Dyz.y, Dyx.y + Dyz.x, Dxx.x - Dzz.y, Dxx.y + Dzz.x); }`, { h0: { value: this.h0 }, kw: { value: this.kw }, t: { value: 0 } });
      this.fft = new Pass(CX + `uniform sampler2D ta, tb; uniform int N, Ns, vert; layout(location = 0) out vec4 A; layout(location = 1) out vec4 B;
void main() { ivec2 p = ivec2(gl_FragCoord.xy); int tile = p.x / N, x = p.x - tile * N, i = vert == 1 ? p.y : x, h = Ns / 2, ev = (i / Ns) * h + i % h, od = ev + N / 2;
  ivec2 pe = vert == 1 ? ivec2(p.x, ev) : ivec2(tile * N + ev, p.y), po = vert == 1 ? ivec2(p.x, od) : ivec2(tile * N + od, p.y); float a = 6.283185307179586 * float(i % Ns) / float(Ns); vec2 w = vec2(cos(a), sin(a));
  vec4 e = texelFetch(ta, pe, 0), o = texelFetch(ta, po, 0), f = texelFetch(tb, pe, 0), q = texelFetch(tb, po, 0);
  A = e + vec4(cm(w, o.xy), cm(w, o.zw)); B = f + vec4(cm(w, q.xy), cm(w, q.zw)); }`, { ta: { value: null }, tb: { value: null }, N: { value: N }, Ns: { value: 2 }, vert: { value: 0 } });
      // the displacement and the slopes of one cascade; the foam where the surface folds over itself, and what is left of it from before
      this.junta = new Pass(`uniform sampler2D ta, tb, prev; uniform int N, tile; uniform float lam, dt, limiar, novo, nitido; layout(location = 0) out vec4 D; layout(location = 1) out vec4 S;
void main() { ivec2 p = ivec2(gl_FragCoord.xy); float s = ((p.x + p.y) & 1) == 1 ? -1. : 1.; vec4 a = texelFetch(ta, p + ivec2(tile * N, 0), 0) * s, b = texelFetch(tb, p + ivec2(tile * N, 0), 0) * s;
  float J = (1. + lam * b.z) * (1. + lam * b.w) - lam * lam * a.w * a.w; float f0 = texelFetch(prev, p, 0).w; float f = clamp((limiar - J) * nitido, 0., 1.);
  D = vec4(a.x * lam, a.z, a.y * lam, novo > .5 ? f : max(f, f0 * exp(-dt * .22) - dt * .015)); S = vec4(b.x, b.y, b.z * lam, b.w * lam); }`, { ta: { value: null }, tb: { value: null }, prev: { value: null }, N: { value: N }, tile: { value: 0 }, lam: { value: this.lambda }, dt: { value: 0 }, limiar: { value: 0.6 }, nitido: { value: 2 }, novo: { value: 1 } });
      this.novo = 1; this.u = { mD: { value: [] }, mS: { value: [] }, mL: { value: this.L.slice() }, mVar: { value: this.L.map(() => 0) }, mLam: { value: this.lambda } };
    }
    // the sea of this wind: mar { ondas: [{ U the wind (m/s), F its fetch (m), rumo, k, junto (how much of one direction) }], fundo, fino }
    vento(mar, seed) {
      this.mar = mar; const N = this.N, C = this.C, H = this.h0.image.data, K = this.kw.image.data, w0 = TAU / this.T; this.forte = []; let m0 = 0;
      for (let c = 0; c < C; c++) { const L = this.L[c], dk = TAU / L, kmin = c ? TAU / this.L[c - 1] * 24 : 1e-4, kmax = c < C - 1 ? dk * 24 : 1e9, r = semente((seed || 7) * 131 + c); const re = new Float32Array(N * N), im = new Float32Array(N * N); let vs = 0;
        for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const kx = (i - N / 2) * dk, kz = (j - N / 2) * dk, k = Math.hypot(kx, kz), a = gauss(r), b = gauss(r), q = (j * N + i), p = (j * N * C + c * N + i) * 4; const E = i && j && k >= kmin && k < kmax ? energia(kx, kz, mar) : 0, A = Math.sqrt(E * dk * dk / 2);
          re[q] = a * A * Math.SQRT1_2; im[q] = b * A * Math.SQRT1_2; const th = Math.tanh(Math.min(20, k * (mar.fundo || 1e9))); const w = Math.max(1, Math.round(Math.sqrt(g * k * th) / w0)) * w0; K[p] = kx; K[p + 1] = kz; K[p + 2] = k > 1e-6 ? 1 / k : 0; K[p + 3] = w; }
        for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const q = j * N + i, n = ((N - j) % N) * N + (N - i) % N, p = (j * N * C + c * N + i) * 4; H[p] = re[q]; H[p + 1] = im[q]; H[p + 2] = i && j ? re[n] : 0; H[p + 3] = i && j ? -im[n] : 0;
          const e = re[q] * re[q] + im[q] * im[q], k2 = K[p] * K[p] + K[p + 1] * K[p + 1]; m0 += 2 * e; vs += 2 * e * k2; if (c < 2 && e > 0) this.forte.push([e, K[p], K[p + 1], K[p + 3], re[q], im[q]]); }
        this.u.mVar.value[c] = vs; }
      this.forte.sort((a, b) => b[0] - a[0]); this.Hs = 4 * Math.sqrt(m0); this.h0.needsUpdate = true; this.kw.needsUpdate = true; this.novo = 1; return this.Hs;
    }
    passo(t, dt) {
      const r = this.r, N = this.N; let a = this.a, b = this.b; this.evolui.u.t.value = t % this.T; this.evolui.run(r, a); const F = this.fft;
      for (let v = 0; v < 2; v++) for (let Ns = 2; Ns <= N; Ns *= 2) { F.u.ta.value = a.textures[0]; F.u.tb.value = a.textures[1]; F.u.Ns.value = Ns; F.u.vert.value = v; F.run(r, b); const q = a; a = b; b = q; }
      const J = this.junta; J.u.ta.value = a.textures[0]; J.u.tb.value = a.textures[1]; J.u.dt.value = dt || 0; J.u.novo.value = this.novo; const q = 1 - this.par; const U10 = Math.max(...this.mar.ondas.map(m => m.U * Math.sqrt(m.k))), cob = Math.min(.5, 3.84e-6 * Math.pow(U10, 3.41)) * (this.mar.espuma === undefined ? 1 : this.mar.espuma); this.cob = cob; const quantil = p => { const t = Math.sqrt(-2 * Math.log(Math.max(1e-6, Math.min(.5, p)))); return t - (2.30753 + .27061 * t) / (1 + .99229 * t + .04481 * t * t); };
      for (let c = 0; c < this.C; c++) { J.u.tile.value = c; J.u.limiar.value = 1 - this.lambda * Math.sqrt(this.u.mVar.value[c]) * quantil(cob * [.55, .6, .35, .2][c]); J.u.nitido.value = 1 / Math.max(.02, this.lambda * Math.sqrt(this.u.mVar.value[c]) * .55); J.u.prev.value = this.out[c][this.par].textures[0]; J.run(r, this.out[c][q]); } this.par = q; this.novo = 0;
      this.u.mD.value = this.out.map(p => p[q].textures[0]); this.u.mS.value = this.out.map(p => p[q].textures[1]); r.setRenderTarget(null); this.t = t;
    }
    // the height at a point of the world, by the n strongest waves (who floats rides these; the ripples pass under)
    altura(x, z, t, n) { const T = (t === undefined ? this.t : t) % this.T; let px = x, pz = z, y = 0; for (let it = 0; it < 3; it++) { let dx = 0, dz = 0; y = 0; for (let i = 0; i < Math.min(n || 64, this.forte.length); i++) { const f = this.forte[i], ph = f[1] * px + f[2] * pz - f[3] * T, c = Math.cos(ph), s = Math.sin(ph), k = Math.hypot(f[1], f[2]); y += 2 * (f[4] * c - f[5] * s); const q = -2 * (f[4] * s + f[5] * c) * this.lambda / k; dx += q * f[1]; dz += q * f[2]; } px = x - dx; pz = z - dz; } return y; }
  };
})(window.X = window.X || {});
