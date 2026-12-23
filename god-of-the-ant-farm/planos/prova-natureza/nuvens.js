'use strict';
// Clouds with a body: a slab of the air marched by rays through a noise of three dimensions; the sun's light eaten on its way in, scattered
// forward at the rims (the silver lining) and many times inside; the lightning a light within the cloud.
(function (X) {
  const THREE = window.THREE, Pass = X.Pass;
  const RUI = `
uvec3 h3(uvec3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v; }
vec3 r3(ivec3 p, int n) { p = ((p % n) + n) % n; return vec3(h3(uvec3(p) + uvec3(n * 7, 11, 3))) / 4294967295.; }
float worley(vec3 p, int n) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p); float d = 1.; for (int z = -1; z <= 1; z++) for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { ivec3 o = ivec3(x, y, z); vec3 q = vec3(o) + r3(i + o, n) - f; d = min(d, dot(q, q)); } return 1. - sqrt(d); }
float grad(ivec3 i, vec3 f, int n) { return dot(r3(i, n) * 2. - 1., f); }
float perlin(vec3 p, int n) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p), u = f * f * f * (f * (f * 6. - 15.) + 10.); float r = 0.;
  for (int c = 0; c < 8; c++) { ivec3 o = ivec3(c & 1, (c >> 1) & 1, (c >> 2) & 1); vec3 w = mix(1. - u, u, vec3(o)); r += w.x * w.y * w.z * grad(i + o, f - vec3(o), n); } return r; }
float re(float v, float a, float b, float c, float d) { return c + clamp((v - a) / (b - a), 0., 1.) * (d - c); }
`;
  X.Nuvens = class {
    constructor(r, n) {
      this.r = r; n = n || 96; this.n = n;
      const T = this.tex = new THREE.WebGL3DRenderTarget(n, n, n, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat, depthBuffer: false }); const t = T.texture; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter;
      const p = new Pass(RUI + `uniform float z, n; out vec4 o; void main() { vec3 q = vec3(gl_FragCoord.xy, z + .5) / n; float P = 0., a = .5; for (int i = 0; i < 4; i++) { P += a * perlin(q, 4 << i); a *= .5; } P = clamp(P * 1.1 + .5, 0., 1.);
  float w1 = worley(q, 4) * .625 + worley(q, 8) * .25 + worley(q, 16) * .125, w2 = worley(q, 8) * .625 + worley(q, 16) * .25 + worley(q, 32) * .125, w3 = worley(q, 16) * .6 + worley(q, 32) * .4; o = vec4(re(P, 0., 1., w1, 1.), w1, w2, w3); }`, { z: { value: 0 }, n: { value: n } });
      for (let i = 0; i < n; i++) { p.u.z.value = i; p.run(r, T, i); } r.setRenderTarget(null);
    }
  };
  X.rendaTex = function (r, n) { n = n || 1024; const T = new THREE.WebGLRenderTarget(n, n, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: Math.min(16, r.capabilities.getMaxAnisotropy()) });
    const p = new Pass(RUI + `uniform float n; out vec4 o; vec2 w2(vec2 p, int n, float z) { p *= float(n); ivec2 i = ivec2(floor(p)); vec2 f = fract(p); float a = 9., b = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { ivec2 q = ivec2(x, y); vec3 h = r3(ivec3(i + q, int(z)), n); vec2 e = vec2(q) + h.xy - f; float d = dot(e, e); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return sqrt(vec2(a, b)); }
float per(vec2 p, int n, float z) { return perlin(vec3(p, z / float(n)), n); }
void main() { vec2 q = gl_FragCoord.xy / n; vec2 d = vec2(per(q, 6, 1.5) * .6 + per(q, 14, 2.5) * .35, per(q + .37, 6, 3.5) * .6 + per(q + .21, 14, 4.5) * .35) * .055; vec2 u = q + d;
  vec2 a = w2(u, 9, 3.), b = w2(u, 21, 5.), c = w2(q + d * .5, 47, 7.), e = w2(q, 96, 9.); float rA = 1. - smoothstep(.0, .34, a.y - a.x), rB = 1. - smoothstep(.0, .36, b.y - b.x), rC = 1. - smoothstep(.0, .42, c.y - c.x), rD = 1. - smoothstep(0., .5, e.y - e.x);
  float lar = per(q + .5, 5, 11.5) * .5 + .5; float renda = max(rA * .95, max(rB * .78, rC * .55)) * .75 + (1. - c.x) * .12 + lar * .13; float bolha = rC * .5 + rD * .3 + (1. - e.x) * .2; vec2 s = vec2(q.x, q.y); float es = 0., am = .5; for (int i = 0; i < 4; i++) { int f = 8 << i; vec2 z = vec2(s.x, s.y); es += am * (1. - abs(per(z + float(i) * .13, f, 20.5 + float(i))) * 2.4); am *= .55; }
  float fi = 0.; am = .55; for (int i = 0; i < 5; i++) { fi += am * (per(q + float(i) * .27, 4 << i, 30.5 + float(i)) + .5); am *= .5; } o = vec4(clamp(renda, 0., 1.), clamp(bolha, 0., 1.), clamp(es, 0., 1.), clamp(fi, 0., 1.)); }`, { n: { value: n } }); p.run(r, T); r.setRenderTarget(null); return T; };
  // the density at a point (metres, y up). What the sky is today: cobre (how much of it), base and topo (m), dens; the storm's towers: torre (x, z, radius, k)
  X.DENS = `
uniform sampler3D rui; uniform vec4 nv; uniform vec4 torre; uniform vec3 deriva; uniform float bigorna; uniform vec4 cortina; uniform vec4 bolha[12]; uniform vec2 vento; // (x, z, radius, k)
float remapa(float v, float a, float b, float c, float d) { return c + (v - a) / (b - a) * (d - c); }
float cobertura(vec2 p) { float a = texture(rui, vec3(p / 42000., .37)).r, b = texture(rui, vec3(p / 13000., .71)).g; return clamp(a * .75 + b * .45 - .12, 0., 1.); }
// (thick below 1 where the ray looks at it finely)
float densidade(vec3 p, bool fino) {
  float h = (p.y - nv.y) / (nv.z - nv.y); vec3 q = p + deriva; float d = 0.;
  if (h > 0. && h < 1.) { float cb = clamp(nv.x + (cobertura(q.xz) - .5) * .9, 0., 1.); float pf = clamp(h * 9., 0., 1.) * clamp((1. - h) * 2.2, 0., 1.); vec4 s = texture(rui, q / 5200.); float b = remapa(s.r, 1. - (s.g * .625 + s.b * .25 + s.a * .125), 1., 0., 1.); d = clamp(remapa(b * pf, 1. - cb, 1., 0., 1.), 0., 1.) * cb; }
  // (the storm's towers: bubbles that rose one over the other, swollen by the noise like a cauliflower; and its anvil, blown thin down the wind)
  if (torre.w > 0.) { vec3 t = p - vec3(torre.x, 0., torre.y); float H = torre.w; if (p.y > nv.y * .8 && p.y < H && dot(t.xz, t.xz) < torre.z * torre.z * 30.) {
      float f = 0.; for (int i = 0; i < 12; i++) { vec4 b = bolha[i]; if (b.w <= 0.) break; vec3 e = (t - b.xyz) / b.w; float k = 1. - dot(e, e); if (k > 0.) f += k; }
      vec4 s1 = texture(rui, (q + vec3(0., 900., 0.)) / 9400.), s2 = texture(rui, q / 3300.); float w = s1.g * .55 + s2.g * .3 + s2.b * .15; float bo = clamp(smoothstep(nv.y * .8, nv.y * 1.05, p.y), 0., 1.);
      d = max(d, clamp((min(f, 1.25) - (1. - w) * 1.35 + .32) * 3.2, 0., 1.) * step(.001, f) * bo);
      if (bigorna > 0.) { float y = (p.y - .64 * H) / (.35 * H); if (y > 0. && y < 1.) { vec2 v = vec2(cos(vento.x), sin(vento.x)); float al = dot(t.xz, v), tr = dot(t.xz, vec2(-v.y, v.x)), es = smoothstep(0., .9, y); es *= es; float r = length(vec2(al / (torre.z * mix(.5, al > 0. ? 3.4 * bigorna : .95, es)), tr / (torre.z * mix(.5, 1.45, es))));
        if (r < 1.5) { vec4 s3 = texture(rui, vec3(al / 26000., p.y / 9000., tr / 7000.) + deriva / 26000.), s4 = texture(rui, q / 4100.); float ln = clamp(al / (torre.z * 1.6), 0., 1.), w3 = mix(s4.g * .7 + s4.b * .3, s3.g * .5 + s3.r * .5, ln); float t2 = clamp((1. - r + (w3 - .62) * (.9 + .5 * ln)) * 2.4, 0., 1.) * smoothstep(1., .84, y); d = max(d, t2 * mix(.7, .035, smoothstep(.25, 1., r))); } } } } }
  float ch = 0.; if (cortina.w > 0. && p.y < nv.y * 1.15) { vec2 e = p.xz - cortina.xy + deriva.xz * 0. - vec2(.35, -.1) * (nv.y - p.y); float r = length(e) / cortina.z; float s = texture(rui, vec3(e / 2600., .15)).g * .6 + texture(rui, vec3(e / 900., .55)).g * .4; ch = clamp(1.25 - r, 0., 1.) * clamp((s - .34) * 3.4, 0., 1.) * cortina.w * clamp((p.y + 40.) / 60., 0., 1.); }
  if (d <= 0.) return ch; if (fino) { vec4 s = texture(rui, (q + vec3(0., 0., 300.)) / 860.); float f = s.g * .5 + s.b * .3 + s.a * .2; f = mix(f, 1. - f, clamp(h * 6., 0., 1.)); d = clamp(remapa(d, f * .38, 1., 0., 1.), 0., 1.); }
  return d * nv.w + ch; }
`;
  X.LUZN = `
uniform vec3 solDir, solCor, ceuAlto, ceuBaixo; uniform vec4 clarao; uniform float ambK, solN, funda; uniform vec3 claraoCor; uniform vec2 passos;
float hg(float c, float g) { return (1. - g * g) / (12.566 * pow(1. + g * g - 2. * g * c, 1.5)); }
// (the way: the light gathered and what is let through; w: the mean distance)
vec4 marcha(vec3 o, vec3 d, float jit, out float longe) {
  float topoY = max(nv.z, torre.w), baseY = cortina.w > 0. ? 0. : nv.y * .8; longe = 1e6; vec3 L = vec3(0.); float T = 1.; float t0, t1; const float RG = 6360000.;
  // (the slab bends with the earth: the far clouds sink to the horizon)
  float b = d.y * (RG + o.y), k = sqrt(max(0., b * b + 2. * RG * (baseY - o.y))), m = sqrt(max(0., b * b + 2. * RG * (topoY - o.y))); if (d.y < -.004) return vec4(0., 0., 0., 1.); t0 = max(0., -b + k); t1 = -b + m; t1 = min(t1, t0 + 26000.); if (t0 > 90000.) return vec4(0., 0., 0., 1.);
  int N = int(passos.x); float dG = (t1 - t0) / float(N), dt = dG / 6., t = t0 + dG * jit, c = dot(d, solDir), wd = 0., ws = 0.; int vazio = 0; bool dentro = false;
  for (int i = 0; i < N * 4; i++) { if (t > t1) break; vec3 p = o + d * t; p.y += (t * t) / (2. * RG);
    if (!dentro) { if (densidade(p, false) > 1e-5) { dentro = true; vazio = 0; t = max(t0, t - dG) + dt * jit; } else t += dG; continue; }
    float r = densidade(p, true);
    if (r > 1e-5) { vazio = 0; float ta = 0., ls = 34. + .0045 * t; vec3 q = p; for (int j = 0; j < int(passos.y); j++) { q += solDir * ls; ta += densidade(q, j < 2) * ls; ls *= 1.8; }
      vec3 lum = vec3(0.); float a = 1., b2 = 1., g = 1.; for (int n = 0; n < 4; n++) { float ph = mix(hg(c, .8 * g), hg(c, -.22 * g), .35); lum += solCor * solN * a * exp(-ta * b2) * ph; a *= .54; b2 *= funda; g *= .5; }
      float h = clamp((p.y - baseY) / (topoY - baseY), 0., 1.); float po = 1. - .5 * exp(-ta * 2.2); float cim = densidade(p + vec3(0., 130., 0.), false) * 130. + densidade(p + vec3(0., 520., 0.), false) * 420.; vec3 amb = mix(ceuBaixo * .7, ceuAlto * 1.15, sqrt(h)) * (.16 + .5 * exp(-cim * .1)) * ambK; lum = lum * po * 2.7 + amb;
      if (clarao.w > 0.) { float e = distance(p, clarao.xyz); lum += claraoCor * clarao.w * exp(-e / 1500.) / (1. + e * e / 160000.); }
      float st = exp(-r * dt); vec3 s = lum * (1. - st); L += T * s; ws += T * (1. - st); wd += T * (1. - st) * t; T *= st; if (T < .012) { T = 0.; break; } }
    else { vazio++; if (vazio > 8) dentro = false; }
    t += dt; }
  if (ws > 0.) longe = wd / ws; return vec4(L, T); }
`;
})(window.X = window.X || {});
