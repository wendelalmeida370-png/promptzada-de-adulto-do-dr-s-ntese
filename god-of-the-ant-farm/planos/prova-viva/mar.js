'use strict';
// The sea born of the wind. A spectrum (JONSWAP) made in JavaScript, summed on the card every frame by an FFT of radix four, in three or four
// sizes of wave. The same waves are summed in JavaScript, all of them, for whoever floats: the ship rides the water the eye sees.
(function (X) {
  const THREE = window.THREE, Pass = X.Pass, g = 9.81, TAU = Math.PI * 2, W0 = TAU / 600; // (every wave repeats in 600 s: the time never grows)
  const LADOS = X.LADOS = [900, 131, 19.3, 2.9], FAIXA = 24, AMP = 64;  // (each size carries the waves up to its tile's 24th part; AMP keeps the small ones inside a half float)
  const RUMO = X.RUMO = 2.75, LAM = 1.2, NT = 512, LK0 = Math.log(1e-3), LK1 = Math.log(2e3);
  // the waves of a wind of U m/s, and an old swell under them
  const ondas = U => [{ U: Math.max(U, 2.5), F: 60000 + 90000 * X.suave(6, 24, U), rumo: RUMO, k: 1 + .5 * X.suave(12, 26, U), junto: 0 }, { U: 9.5, F: 260000, rumo: 2.25, k: .32, junto: 14 }];
  const lgam = x => { const c = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, 0.1208650973866179e-2, -0.5395239384953e-5]; let y = x, t = x + 5.5; t -= (x + 0.5) * Math.log(t); let s = 1.000000000190015; for (const q of c) s += q / ++y; return -t + Math.log(2.5066282746310005 * s / x); };
  // (the part of the spectrum that asks only for the length of the wave, in a table: the slider may call this at every touch)
  function tabela(m) {
    const E = new Float32Array(NT + 1), S = new Float32Array(NT + 1), wp = 22 * Math.pow(g * g / (m.U * m.F), 1 / 3), a = 0.076 * Math.pow(m.U * m.U / (m.F * g), 0.22);
    for (let i = 0; i <= NT; i++) { const k = Math.exp(LK0 + (LK1 - LK0) * i / NT), w = Math.sqrt(g * k), s = w <= wp ? 0.07 : 0.09, r = Math.exp(-((w - wp) ** 2) / (2 * s * s * wp * wp));
      const j = a * g * g / w ** 5 * Math.exp(-1.25 * (wp / w) ** 4) * Math.pow(3.3, r);
      const q = Math.min(60, Math.max(0.3, (w <= wp ? 9.77 * Math.pow(w / wp, 4.06) : 6.97 * Math.pow(w / wp, -2.33 - 1.45 * (m.U * wp / g - 1.17))) + m.junto));
      S[i] = q; E[i] = m.k * j * Math.exp((2 * q - 1) * Math.LN2 + 2 * lgam(q + 1) - lgam(2 * q + 1)) / Math.PI * g / (2 * w) / k * Math.exp(-k * k * 0.0004); }
    return { E, S };
  }
  const modelos = U => ondas(U).map(m => Object.assign(tabela(m), { rumo: m.rumo }));
  // a pair of chances for the wave (i, j) of a size, the same whatever the FFT's size: a change of level never changes the waves
  const sorte = (c, i, j) => { const r = X.semente(((c * 7 + 3) * 73856093) ^ ((i + 512) * 19349663) ^ ((j + 512) * 83492791)); r(); const a = Math.sqrt(-2 * Math.log(Math.max(1e-9, r()))), b = TAU * r(); return [a * Math.cos(b) * Math.SQRT1_2, a * Math.sin(b) * Math.SQRT1_2]; };
  const omega = k => Math.max(1, Math.round(Math.sqrt(g * k) / W0)) * W0;
  // how much of the new wind a wave of frequency w has taken after t seconds: the ripples at once, the great waves last
  const dura = X.duraMar = w => 11 - 8 * Math.min(1, w / 2.5);
  const parte = (t, w) => { const f = Math.max(0, Math.min(1, t / dura(w))); return f * f * (3 - 2 * f); };

  // ---- the waves in JavaScript (the two great sizes, whole) ----
  X.Ondas = class {
    constructor() {
      this.t = 0; this.desde = 1e9; this.U = 0; this.A = []; this.lam = LAM;
      this.c = [0, 1].map(c => { const dk = TAU / LADOS[c], kmin = c ? TAU / LADOS[c - 1] * FAIXA : 1e-4, m = []; for (let j = -FAIXA; j <= FAIXA; j++) for (let i = -FAIXA; i <= FAIXA; i++) { const k = Math.hypot(i, j) * dk; if (k >= kmin && k < dk * FAIXA) m.push([i, j, k]); }
        const n = m.length, o = { n, dk, i: new Uint8Array(n), j: new Uint8Array(n), ux: new Float32Array(n), uz: new Float32Array(n), w: new Float32Array(n), gr: new Float32Array(n), gi: new Float32Array(n), a: new Float32Array(n), b: new Float32Array(n), hr: new Float32Array(n), hi: new Float32Array(n), k: new Float32Array(n) };
        m.forEach(([i, j, k], q) => { const s = sorte(c, i, j); o.i[q] = i + FAIXA; o.j[q] = j + FAIXA; o.k[q] = k; o.ux[q] = i * dk / k; o.uz[q] = j * dk / k; o.w[q] = omega(k); o.gr[q] = s[0]; o.gi[q] = s[1]; }); return o; });
      this.cx = new Float64Array(4 * (2 * FAIXA + 1)); this.r = new Float64Array(3);
    }
    // (the heavy part of a new wind, a slice at a time: a generator)
    *contas(U, ja) { const T = modelos(U), R = []; yield; for (const o of this.c) { const b = new Float32Array(o.n); for (let q = 0; q < o.n; q++) { b[q] = amplitude(T, o.k[q], o.ux[q], o.uz[q], o.dk); if (q % 400 === 399) yield; } R.push(b); }
      // (only the waves that carry the sea are summed: all but three parts in ten thousand of its energy)
      let tot = 0; const E = this.c.map((o, c) => { const e = new Float32Array(o.n), b = R[c]; for (let q = 0; q < o.n; q++) { const m = ja ? b[q] : Math.max(o.a[q], o.b[q], b[q]); tot += e[q] = m * m * (o.gr[q] ** 2 + o.gi[q] ** 2); } return e; }); yield; const T1 = new Float32Array(E[0].length + E[1].length); T1.set(E[0]); T1.set(E[1], E[0].length); T1.sort(); let i = 0, s = 0; while (s + T1[i] < tot * .0003) s += T1[i++]; const corte = T1[i]; yield;
      R.v = E.map(e => { const v = []; for (let q = 0; q < e.length; q++) if (e[q] >= corte) v.push(q); return Uint16Array.from(v); }); return R; }
    vento(U, ja) { this.aceita(U, ja, X.inteiro(this.contas(U, ja))); } // (ja: at once)
    aceita(U, ja, B) {
      this.U = U; this.c.forEach((o, c) => { const b = B[c]; for (let q = 0; q < o.n; q++) { if (!ja) o.a[q] += (o.b[q] - o.a[q]) * parte(this.desde, o.w[q]); o.b[q] = b[q]; if (ja) o.a[q] = o.b[q]; } });
      this.c.forEach((o, c) => { o.v = B.v[c]; });
      this.desde = ja ? 1e9 : 0; const e = q => { let m = 0; for (const o of this.c) for (let i = 0; i < o.n; i++) m += 2 * o[q][i] * o[q][i]; return 4 * Math.sqrt(m); }; this.Ha = e('a'); this.Hb = e('b');
    }
    // the height of the great waves now (from trough to crest, the highest third)
    get Hs() { return this.Ha + (this.Hb - this.Ha) * parte(this.desde, .6); }
    // every wave at this instant
    fase(t, dt) { this.t = t; this.desde += dt; for (const o of this.c) for (const q of o.v) { const A = 2 * (o.a[q] + (o.b[q] - o.a[q]) * (this.desde > 12 ? 1 : parte(this.desde, o.w[q]))); const p = o.w[q] * (t % 600), c = Math.cos(p), s = Math.sin(p); o.hr[q] = A * (o.gr[q] * c + o.gi[q] * s); o.hi[q] = A * (o.gi[q] * c - o.gr[q] * s); } }
    // where the water that rests at (x, z) is now: r = [across x, up, across z]
    desloca(x, z) { const T = this.cx, M = 2 * FAIXA + 1, R = this.r; let y = 0, dx = 0, dz = 0; for (const o of this.c) { const a = o.dk * x, b = o.dk * z, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b); let p = Math.cos(a * FAIXA), q = -Math.sin(a * FAIXA), u = Math.cos(b * FAIXA), v = -Math.sin(b * FAIXA); for (let i = 0; i < M; i++) { T[i] = p; T[M + i] = q; T[2 * M + i] = u; T[3 * M + i] = v; let e = p * ca - q * sa; q = p * sa + q * ca; p = e; e = u * cb - v * sb; v = u * sb + v * cb; u = e; }
        const V = o.v, I = o.i, J = o.j, hr = o.hr, hi = o.hi, ux = o.ux, uz = o.uz; for (let m = 0; m < V.length; m++) { const n = V[m], r = hr[n], h = hi[n], e = I[n], f = J[n], c = T[e] * T[2 * M + f] - T[M + e] * T[3 * M + f], s = T[M + e] * T[2 * M + f] + T[e] * T[3 * M + f]; y += r * c - h * s; const k = r * s + h * c; dx -= k * ux[n]; dz -= k * uz[n]; } }
      R[0] = dx * LAM; R[1] = y; R[2] = dz * LAM; return R; }
    // the height of the water at a point of the world (p: { x, z } the last answer's shift, a good first guess)
    altura(x, z, p, voltas) { let a = p ? p.x : 0, b = p ? p.z : 0, R; for (let i = 0; i < (voltas || 5); i++) { R = this.desloca(x - a, z - b); a = R[0]; b = R[2]; } if (p) { p.x = a; p.z = b; } return R[1]; }
  };
  function amplitude(T, k, ux, uz, dk) { const f = Math.max(0, Math.min(NT - 1e-3, (Math.log(k) - LK0) / (LK1 - LK0) * NT)), i = f | 0, r = f - i; let e = 0; for (const t of T) { const c2 = .5 + .5 * (ux * Math.cos(t.rumo) + uz * Math.sin(t.rumo)); if (c2 < 1e-6) continue; e += (t.E[i] * (1 - r) + t.E[i + 1] * r) * Math.pow(c2, t.S[i] * (1 - r) + t.S[i + 1] * r); } return Math.sqrt(e * dk * dk / 2); }

  // ---- the waves on the card ----
  const CX = 'vec2 cm(vec2 a, vec2 b) { return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }\n';
  const FFT = R => CX + `uniform sampler2D ta, tb; uniform int N, Ns, vert; layout(location = 0) out vec4 A; layout(location = 1) out vec4 B;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); int tile = p.x / N, x = p.x - tile * N, i = vert == 1 ? p.y : x, h = Ns / ${R}, j = (i / Ns) * h + i % h, m = N / ${R};
  float a = 6.283185307179586 * float(i % Ns) / float(Ns); vec2 w1 = vec2(cos(a), sin(a)), w = vec2(1.0, 0.0); A = vec4(0.0); B = vec4(0.0);
  for (int r = 0; r < ${R}; r++) {
    int k = j + r * m; ivec2 q = vert == 1 ? ivec2(p.x, k) : ivec2(tile * N + k, p.y); vec4 e = texelFetch(ta, q, 0), f = texelFetch(tb, q, 0);
    A += vec4(cm(w, e.xy), cm(w, e.zw)); B += vec4(cm(w, f.xy), cm(w, f.zw)); w = cm(w, w1);
  }
}`;
  // (the programs are shared by every level: only the tables and the pictures change with the size)
  function programas() {
    return X.progMar || (X.progMar = {
      evolui: new Pass('mar: a hora', CX + `uniform sampler2D gz, am, kw; uniform float t, desde; layout(location = 0) out vec4 A; layout(location = 1) out vec4 B;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); vec4 z = texelFetch(gz, p, 0), m = texelFetch(am, p, 0), q = texelFetch(kw, p, 0);
  float f = clamp(desde / (11.0 - 8.0 * min(1.0, q.w / 2.5)), 0.0, 1.0); f = f * f * (3.0 - 2.0 * f); float ph = q.w * t; vec2 e = vec2(cos(ph), -sin(ph));
  vec2 H = cm(z.xy * mix(m.x, m.z, f), e) + cm(z.zw * mix(m.y, m.w, f), vec2(e.x, -e.y)), iH = vec2(-H.y, H.x); float kx = q.x, kz = q.y, ik = q.z;
  vec2 Dx = iH * kx * ik, Dz = iH * kz * ik, Dxz = -H * kx * kz * ik, Dyx = iH * kx, Dyz = iH * kz, Dxx = -H * kx * kx * ik, Dzz = -H * kz * kz * ik;
  A = vec4(Dx.x - Dz.y, Dx.y + Dz.x, H.x - Dxz.y, H.y + Dxz.x); B = vec4(Dyx.x - Dyz.y, Dyx.y + Dyz.x, Dxx.x - Dzz.y, Dxx.y + Dzz.x);
}`, { gz: { value: null }, am: { value: null }, kw: { value: null }, t: { value: 0 }, desde: { value: 0 } }),
      f4: new Pass('mar: soma de 4', FFT(4), { ta: { value: null }, tb: { value: null }, N: { value: 128 }, Ns: { value: 4 }, vert: { value: 0 } }),
      f2: new Pass('mar: soma de 2', FFT(2), { ta: { value: null }, tb: { value: null }, N: { value: 128 }, Ns: { value: 2 }, vert: { value: 0 } }),
      // the place of the water and its foam (D); its slopes, the foam again and the square of the slopes, whose mean in the small pictures says how rough the far water is (S)
      junta: new Pass('mar: a forma', `uniform sampler2D ta, tb, prev; uniform int N, tile; uniform float lam, dt, limiar, novo, nitido; layout(location = 0) out vec4 D; layout(location = 1) out vec4 S;
void main() {
  ivec2 p = ivec2(gl_FragCoord.xy); float s = (((p.x + p.y) & 1) == 1 ? -1.0 : 1.0) / ${AMP}.0; vec4 a = texelFetch(ta, p + ivec2(tile * N, 0), 0) * s, b = texelFetch(tb, p + ivec2(tile * N, 0), 0) * s;
  float J = (1.0 + lam * b.z) * (1.0 + lam * b.w) - lam * lam * a.w * a.w, f = clamp((limiar - J) * nitido, 0.0, 1.0);
  if (novo < 0.5) { float f0 = textureLod(prev, gl_FragCoord.xy / float(N), 0.0).w; f = max(f, f0 * exp(-dt * 0.22) - dt * 0.015); }
  vec2 z = b.xy / max(vec2(0.35), 1.0 + lam * b.zw); D = vec4(a.x * lam, a.z, a.y * lam, f); S = vec4(z, f, min(dot(z, z), 60.0));
}`, { ta: { value: null }, tb: { value: null }, prev: { value: null }, N: { value: 128 }, tile: { value: 0 }, lam: { value: LAM }, dt: { value: 0 }, limiar: { value: 0.6 }, nitido: { value: 2 }, novo: { value: 1 } }),
    });
  }
  // the foam a wind leaves on the sea (the part of it that is white), and the quantile of a bell for it
  const quantil = p => { const t = Math.sqrt(-2 * Math.log(Math.max(1e-6, Math.min(.5, p)))); return t - (2.30753 + .27061 * t) / (1 + .99229 * t + .04481 * t * t); };
  X.Mar = class {
    constructor(r, N, C, ondasJS, velho, depois) {
      this.r = r; this.N = N; this.C = C; this.js = ondasJS; this.p = programas(); const F = X.meio ? THREE.HalfFloatType : THREE.FloatType;
      const nova = () => X.alvo(N * C, N, { count: 2, type: F, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.a = nova(); this.b = nova();
      this.out = []; for (let c = 0; c < C; c++) this.out.push([0, 1].map(() => { const t = X.alvo(N, N, { count: 2, minFilter: THREE.LinearMipmapLinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: true }); for (const q of t.textures) q.anisotropy = X.aniso || 2; return t; }));
      this.par = 0; const n = N * C * N * 4, tx = d => { const t = new THREE.DataTexture(d, N * C, N, THREE.RGBAFormat, THREE.FloatType); return t; };
      this.gz = tx(new Float32Array(n)); this.am = tx(new Float32Array(n)); this.kw = tx(new Float32Array(n)); const G = this.gz.image.data, K = this.kw.image.data;
      for (let c = 0; c < C; c++) { const dk = TAU / LADOS[c], kmin = c ? TAU / LADOS[c - 1] * FAIXA : 1e-4, kmax = c < C - 1 ? dk * FAIXA : dk * N / 2;
        for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const a = i - N / 2, b = j - N / 2, k = Math.hypot(a, b) * dk, p = (j * N * C + c * N + i) * 4; K[p] = a * dk; K[p + 1] = b * dk; K[p + 2] = k > 0 ? 1 / k : 0; if (!i || !j || k < kmin || k >= kmax) { K[p + 3] = 0; continue; } K[p + 3] = omega(k); const s = sorte(c, a, b), q = sorte(c, -a, -b); G[p] = s[0]; G[p + 1] = s[1]; G[p + 2] = q[0]; G[p + 3] = -q[1]; } }
      this.gz.needsUpdate = this.kw.needsUpdate = true; this.novo = velho ? 0 : 1; this.velho = velho || null; this.desde = 1e9; this.va = new Float32Array(4); this.vb = new Float32Array(4);
      this.u = { mD: { value: [] }, mS: { value: [] }, mL: { value: LADOS.slice(0, C) } };
      if (velho && !depois) { this.vento(velho.U0, true); if (velho.desde < 12) { this.vento(velho.U, false); this.desde = velho.desde; } } // (a change of level keeps the wind that was on its way)
    }
    // (the amplitudes of a wind, a few rows at a time: a generator)
    *contas(U) {
      const N = this.N, C = this.C, K = this.kw.image.data, T = modelos(U), R = []; yield;
      for (let c = 0; c < C; c++) { const dk = TAU / LADOS[c], amp = new Float32Array(N * N); for (let j = 1; j < N; j++) { for (let i = 1; i < N; i++) { const p = (j * N * C + c * N + i) * 4; if (K[p + 3] > 0) amp[j * N + i] = amplitude(T, 1 / K[p + 2], K[p] * K[p + 2], K[p + 1] * K[p + 2], dk) * AMP; } if (j % 4 === 3) yield; } R.push(amp); }
      return R;
    }
    // (the same change of level, prepared beside the picture: the sea of before goes on until this one knows its winds)
    *herda() { const v = this.velho; for (;;) { const a = v.U0, b = v.U, A = yield* this.contas(a), B = b === a ? A : yield* this.contas(b); if (v.U0 !== a || v.U !== b) continue; this.aceita(a, true, A); if (v.desde < 12) { this.aceita(b, false, B); this.desde = v.desde; } return; } }
    vento(U, ja) { this.aceita(U, ja, X.inteiro(this.contas(U))); }
    aceita(U, ja, R) {
      const N = this.N, C = this.C, M = this.am.image.data, K = this.kw.image.data; if (ja) this.U0 = U; else this.U0 = this.U === undefined ? U : this.U;
      for (let c = 0; c < C; c++) { let va = 0, vb = 0; const amp = R[c];
        for (let j = 1; j < N; j++) for (let i = 1; i < N; i++) { const p = (j * N * C + c * N + i) * 4; if (!(K[p + 3] > 0)) continue; const f = ja ? 0 : parte(this.desde, K[p + 3]), e = 1 / (K[p + 2] * K[p + 2] * AMP * AMP); M[p] += (M[p + 2] - M[p]) * f; M[p + 1] += (M[p + 3] - M[p + 1]) * f; M[p + 2] = amp[j * N + i]; M[p + 3] = amp[(N - j) * N + N - i]; if (ja) { M[p] = M[p + 2]; M[p + 1] = M[p + 3]; } va += M[p] * M[p] * e * 2; vb += M[p + 2] * M[p + 2] * e * 2; } this.va[c] = va; this.vb[c] = vb; }
      this.am.needsUpdate = true; this.U = U; this.desde = ja ? 1e9 : 0;
    }
    // one step of the sea: U10 the wind as it blows now (for the foam)
    passo(t, dt, U10) {
      const r = this.r, N = this.N, P = this.p; this.desde += dt; let a = this.a, b = this.b; const e = P.evolui.u; e.gz.value = this.gz; e.am.value = this.am; e.kw.value = this.kw; e.t.value = t % 600; e.desde.value = Math.min(99, this.desde); P.evolui.run(r, a);
      for (let v = 0; v < 2; v++) for (let Ns = 1; Ns < N;) { const R = N / Ns >= 4 ? 4 : 2, F = R === 4 ? P.f4 : P.f2; Ns *= R; const u = F.u; u.ta.value = a.textures[0]; u.tb.value = a.textures[1]; u.N.value = N; u.Ns.value = Ns; u.vert.value = v; F.run(r, b); const q = a; a = b; b = q; }
      const J = P.junta, j = J.u, q = 1 - this.par, cob = Math.min(.25, 3.84e-6 * Math.pow(U10, 3.41)), f = parte(this.desde, .9); this.cob = cob; j.ta.value = a.textures[0]; j.tb.value = a.textures[1]; j.N.value = N; j.dt.value = dt; j.novo.value = this.novo;
      for (let c = 0; c < this.C; c++) { const s = LAM * Math.sqrt(this.va[c] + (this.vb[c] - this.va[c]) * f); j.tile.value = c; j.limiar.value = 1 - s * quantil(cob * [.55, .6, .35, .2][c]); j.nitido.value = 1 / Math.max(.02, s * .55); j.prev.value = this.velho ? this.velho.out[Math.min(c, this.velho.C - 1)][this.velho.par].textures[0] : this.out[c][this.par].textures[0]; J.run(r, this.out[c][q]); }
      this.par = q; this.novo = 0; if (this.velho) { this.velho.larga(); this.velho = null; }
      this.u.mD.value = this.out.map(p => p[q].textures[0]); this.u.mS.value = this.out.map(p => p[q].textures[1]); r.setRenderTarget(null);
    }
    larga() { this.a.dispose(); this.b.dispose(); for (const p of this.out) for (const q of p) q.dispose(); this.gz.dispose(); this.am.dispose(); this.kw.dispose(); }
  };
})(window.X = window.X || {});
