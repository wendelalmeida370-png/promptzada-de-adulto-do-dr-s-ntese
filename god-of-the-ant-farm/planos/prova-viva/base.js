'use strict';
// The small things every part stands on: a pass over a whole picture, a picture to draw on, a seeded chance.
(function (X) {
  const THREE = window.THREE;
  X.PREC = 'precision highp float;\nprecision highp int;\nprecision highp sampler2D;\nprecision highp sampler3D;\n';
  const VS = X.PREC + 'in vec3 position;\nvoid main() { gl_Position = vec4(position.xy, 0.0, 1.0); }';
  const tri = () => { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); return q; };
  // (every material made goes on this list: the page compiles them one by one before the first picture)
  X.materiais = [];
  X.material = (o) => { const m = new THREE.RawShaderMaterial(Object.assign({}, o, { glslVersion: THREE.GLSL3, vertexShader: X.PREC + o.vertexShader, fragmentShader: X.PREC + o.fragmentShader })); X.materiais.push(m); return m; };
  X.Pass = class {
    constructor(nome, fs, u, x) {
      this.mat = X.material(Object.assign({ name: nome, vertexShader: VS.slice(X.PREC.length), fragmentShader: fs, uniforms: u, depthTest: false, depthWrite: false }, x || {}));
      X.geoTri = X.geoTri || tri(); this.mesh = new THREE.Mesh(X.geoTri, this.mat); this.mesh.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.mesh); this.u = u;
    }
    run(r, rt, layer) { r.setRenderTarget(rt || null, layer || 0); r.render(this.sc, X.camNula || (X.camNula = new THREE.Camera())); }
  };
  X.alvo = (w, h, x) => new THREE.WebGLRenderTarget(w, h, Object.assign({ type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, generateMipmaps: false }, x || {}));
  X.semente = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  // a generator run to its end, at once
  X.inteiro = g => { let s; do s = g.next(); while (!s.done); return s.value; };
  X.suave = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  X.mistura = (a, b, t) => a + (b - a) * t;
  // a slow chance over the time: smooth, always the same for the same instant
  const sn = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  X.onda = (t, k) => { const x = t + k * 57.3, i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return (sn(i + k * 13) * (1 - u) + sn(i + 1 + k * 13) * u) * 2 - 1; };
  // the gusts: one number for the sail, the rain, the ropes, the sound (about 1)
  X.rajada = t => 1 + .16 * X.onda(t * .23, 1) + .12 * X.onda(t * .61, 2) + .07 * X.onda(t * 1.7, 3);
  // the names of the winds, in the slider's words
  X.nomeVento = u => u < 8 ? 'brisa' : u < 14 ? 'vento fresco' : u < 22 ? 'vento forte' : 'temporal';
})(window.X = window.X || {});
