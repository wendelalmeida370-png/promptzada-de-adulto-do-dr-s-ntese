'use strict';
// The clouds: a body of air marched by rays, but never before the eye. The whole sky is kept in a panorama (its light, and what it lets
// through), renewed a tile at a time over some seconds and cross-faded, the wind carrying it in between; beside it a second one, what the
// clouds answer to a flash in each of four places inside them, so that a lightning costs one addition.
(function (X) {
  const THREE = window.THREE, Pass = X.Pass;
  const RUI = `
uvec3 h3(uvec3 v) { v = v * 1664525u + 1013904223u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; v ^= v >> 16u; v.x += v.y * v.z; v.y += v.z * v.x; v.z += v.x * v.y; return v; }
vec3 r3(ivec3 p, int n) { p = (p + n) % n; return vec3(h3(uvec3(p) + uvec3(uint(n) * 7u, 11u, 3u))) / 4294967295.0; }
float worley(vec3 p, int n) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p); float d = 1.0; for (int k = 0; k < 27; k++) { ivec3 o = ivec3(k % 3, (k / 3) % 3, k / 9) - 1; vec3 q = vec3(o) + r3(i + o, n) - f; d = min(d, dot(q, q)); } return 1.0 - sqrt(d); }
float perlin(vec3 p, int n) { p *= float(n); ivec3 i = ivec3(floor(p)); vec3 f = fract(p), u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0); float r = 0.0;
  for (int c = 0; c < 8; c++) { ivec3 o = ivec3(c & 1, (c >> 1) & 1, (c >> 2) & 1); vec3 w = mix(1.0 - u, u, vec3(o)); r += w.x * w.y * w.z * dot(r3(i + o, n) * 2.0 - 1.0, f - vec3(o)); } return r; }
`;
  // the noise of three dimensions, a few slices at a time (n a side); a generator: the page takes a breath at each yield
  X.ruido = function* (r, n) {
    const T = new THREE.WebGL3DRenderTarget(n, n, n, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat, depthBuffer: false }), t = T.texture; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
    const p = X.progRuido.u; p.n.value = n; for (let i = 0; i < n; i++) { p.z.value = i; X.progRuido.run(r, T, i); if (i % 6 === 5) { r.setRenderTarget(null); yield i / n; } } r.setRenderTarget(null); return T;
  };
  // the way of a direction in the panorama: twice as fine towards the bow (+x) as abeam, its lines crowded at the horizon; and back
  X.PANO = `
vec2 uvPan(vec3 d) { float h = length(d.xz); return vec2(atan(d.z, 0.5 * (h + d.x) + 1e-6) * 0.31830989 + 0.5, sqrt(max(0.0, asin(clamp(d.y, 0.0, 1.0))) * 0.63661977)); }
vec3 dirPan(vec2 u) { float a = 2.0 * atan(0.5 * tan((u.x - 0.5) * 3.1415926)), e = u.y * u.y * 1.5707963; return vec3(cos(e) * cos(a), sin(e), cos(e) * sin(a)); }
`;
  const DENS = `
uniform sampler3D rui; uniform sampler2D cobre; uniform vec4 nv, torre, cortina, vao; uniform vec3 deriva; uniform float bigorna; uniform vec4 bolha[12];
float remapa(float v, float a, float b) { return (v - a) / max(b - a, 1e-3); }
float topoN() { return max(nv.z, torre.w); }
// the cloud at a point (metres, y up); fino: looked at closely
float densidade(vec3 p, bool fino) {
  float h = remapa(p.y, nv.y, nv.z), d = 0.0; vec3 q = p + deriva;
  if (h > 0.0 && h < 1.0) {
    float cb = clamp(nv.x + (textureLod(cobre, q.xz / 39000.0, 0.0).r - 0.5) * 0.9, 0.0, 1.0); if (vao.w > 0.0) { vec2 e = (p.xz - vao.xy) / vao.z; cb *= 1.0 - vao.w * smoothstep(1.0, 0.7, length(e)); }
    if (cb > 0.02) { vec4 s = textureLod(rui, q / 5200.0, 0.0); float b = remapa(s.r, 1.0 - (s.g * 0.625 + s.b * 0.25 + s.a * 0.125), 1.0); d = clamp(remapa(b * clamp(h * 9.0, 0.0, 1.0) * clamp((1.0 - h) * 2.2, 0.0, 1.0), 1.0 - cb, 1.0), 0.0, 1.0) * cb; }
  }
  // the storm's tower: bubbles that rose one over the other, swollen by the noise; and its anvil, blown thin down the wind
  vec3 t = p - vec3(torre.x, 0.0, torre.y), qt = p + deriva * 0.08; float d0 = d; bool fina = false; // (the tower stands where it is: only its own slow boiling moves)
  if (torre.w > 0.0 && p.y > nv.y * 0.8 && p.y < torre.w && dot(t.xz, t.xz) < torre.z * torre.z * 30.0) {
    float f = 0.0, H = torre.w; for (int i = 0; i < 12; i++) { vec3 e = (t - bolha[i].xyz) / bolha[i].w; f += max(0.0, 1.0 - dot(e, e)); }
    float y = remapa(p.y, 0.64 * H, 0.99 * H); vec4 s2 = textureLod(rui, qt / 3300.0, 0.0);
    if (f > 0.0) { float w = textureLod(rui, (qt + vec3(0.0, 900.0, 0.0)) / 9400.0, 0.0).g * 0.55 + s2.g * 0.3 + s2.b * 0.15; d = max(d, clamp((min(f, 1.25) - (1.0 - w) * 1.35 + 0.32) * 3.2, 0.0, 1.0) * smoothstep(nv.y * 0.8, nv.y * 1.05, p.y)); }
    if (bigorna > 0.0 && y > 0.0 && y < 1.0) { float al = t.z * 0.98 - t.x * 0.18, tr = t.x * 0.98 + t.z * 0.18, es = smoothstep(0.0, 0.9, y); es *= es; float rr = length(vec2(al / (torre.z * mix(0.5, al > 0.0 ? 3.4 * bigorna : 0.95, es)), tr / (torre.z * mix(0.5, 1.45, es))));
      if (rr < 1.5) { vec4 s3 = textureLod(rui, vec3(al / 26000.0, p.y / 9000.0, tr / 7000.0), 0.0); float ln = clamp(al / (torre.z * 1.6), 0.0, 1.0), w3 = mix(s2.g * 0.7 + s2.b * 0.3, s3.g * 0.5 + s3.r * 0.5, ln);
        float dA = clamp((1.0 - rr + (w3 - 0.62) * (0.9 + 0.5 * ln)) * 2.4, 0.0, 1.0) * smoothstep(1.0, 0.84, y) * mix(0.7, 0.035, smoothstep(0.25, 1.0, rr)); if (dA > d) { d = dA; fina = true; } } }
  }
  float ch = 0.0; if (cortina.w > 0.0 && p.y < nv.y * 1.15) { vec2 e = p.xz - cortina.xy - vec2(-0.45, 0.12) * (nv.y - p.y); float r = length(e) / cortina.z; if (r < 1.25) { float s = textureLod(rui, vec3(e / 2600.0, 0.15), 0.0).g * 0.6 + textureLod(rui, vec3(e / 900.0, 0.55), 0.0).g * 0.4; ch = (1.25 - r) * clamp((s - 0.34) * 3.4, 0.0, 1.0) * cortina.w; } }
  if (d <= 0.0) return ch;
  if (fino) { vec4 s = textureLod(rui, ((d > d0 ? qt : q) + vec3(0.0, 0.0, 300.0)) / 860.0, 0.0); float f = s.g * 0.5 + s.b * 0.3 + s.a * 0.2; f = mix(f, 1.0 - f, clamp(h * 6.0, 0.0, 1.0)); d = clamp(remapa(d, fina ? min(f * 0.38, d * 0.6) : f * 0.38, 1.0), 0.0, 1.0); } // (the anvil is ice: it thins out, it is not bitten into hairs)
  return d * nv.w + ch;
}
`;
  const MARCHA = `
uniform vec3 solDir, solCor, ceuAlto, ceuBaixo; uniform vec4 fonte[4]; uniform float solN; uniform vec2 passos;
float hg(float c, float g) { return (1.0 - g * g) / (12.566 * pow(1.0 + g * g - 2.0 * g * c, 1.5)); }
// along a ray: the light gathered and what is let through; the mean distance; and how much each of the four places would light it
vec4 marcha(vec3 o, vec3 d, float jit, out float longe, out vec4 fl) {
  const float RG = 6360000.0; float topoY = topoN(), baseY = cortina.w > 0.0 ? 0.0 : nv.y * 0.8; longe = 1e6; fl = vec4(0.0); vec3 L = vec3(0.0); float T = 1.0;
  float b = d.y * RG, t0 = -b + sqrt(b * b + 2.0 * RG * baseY), t1 = min(-b + sqrt(b * b + 2.0 * RG * topoY), t0 + 30000.0); if (t0 > 90000.0) return vec4(0.0, 0.0, 0.0, 1.0);
  int N = int(passos.x); float dM = (t1 - t0) / passos.x, dG = dM * 0.45, dt = dG / 5.0, t = t0 + dG * jit, c = dot(d, solDir), wd = 0.0, ws = 0.0; int vazio = 0; bool dentro = false;
  for (int i = 0; i < 320; i++) {
    if (t > t1 || i >= N * 4) break; dG = dM * (0.45 + 1.1 * (t - t0) / (t1 - t0)); dt = dG / 5.0; // (short steps near, long ones far)
    vec3 p = o + d * t; p.y += (t * t) / (2.0 * RG); float r = densidade(p, dentro);
    if (!dentro) { if (r > 1e-5) { dentro = true; vazio = 0; t = max(t0, t - dG) + dt * jit; } else t += dG; continue; }
    if (r > 1e-5) {
      vazio = 0; float ta = 0.0, ls = 36.0 + 0.0045 * t; vec3 q = p; for (int j = 0; j < 6; j++) { if (float(j) >= passos.y) break; q += solDir * ls; ta += densidade(q, false) * ls; ls *= 1.9; }
      vec3 lum = vec3(0.0); float a = 1.0, b2 = 1.0, g = 1.0; for (int n = 0; n < 4; n++) { lum += solCor * (solN * a * exp(-ta * b2) * mix(hg(c, 0.8 * g), hg(c, -0.22 * g), 0.35)); a *= 0.54; b2 *= 0.32; g *= 0.5; }
      float h = clamp((p.y - baseY) / (topoY - baseY), 0.0, 1.0), cim = densidade(p + vec3(0.0, 260.0, 0.0), false) * 500.0;
      lum = lum * (1.0 - 0.5 * exp(-ta * 2.2)) * 2.7 + mix(ceuBaixo * 0.7, ceuAlto * 1.15, sqrt(h)) * (0.16 + 0.5 * exp(-cim * 0.1));
      float st = 1.0 - exp(-r * dt); L += T * st * lum; for (int k = 0; k < 4; k++) { vec3 e = (p - fonte[k].xyz) / fonte[k].w; float e2 = dot(e, e); fl[k] += T * st * exp(-sqrt(e2) * 1.1) / (1.0 + 6.0 * e2); }
      ws += T * st; wd += T * st * t; T *= 1.0 - st; if (T < 0.012) { T = 0.0; break; }
    } else { vazio++; if (vazio > 7) dentro = false; }
    t += dt;
  }
  if (ws > 0.0) longe = wd / ws; return vec4(L, T);
}
`;
  const CEUV = 'uniform sampler2D tabV; vec3 ceu(vec3 d) { float e = asin(clamp(d.y, 0.0, 1.0)); return textureLod(tabV, vec2(atan(d.z, d.x) / 6.2831853 + 0.5, max(sqrt(e / 1.5707963), 0.006)), 0.0).rgb * 20.0; }\n';
  // between two panoramas the wind carries each from the hour it was drawn (vA, vB: metres gone over the clouds' height); what stands still in the
  // world — the tower, the rim of the gap it is seen through — is not carried, or it would be seen twice while one gives way to the other
  X.OLHA = X.PANO + `
uniform sampler2D panA, panB, claA, claB; uniform vec4 vA, vB; uniform float virada; uniform vec4 clarao, vaoV; uniform vec3 claraoCor;
vec4 ceuVivo(vec3 d) {
  float k = d.y; if (vaoV.w > 0.0) { float tr = dot(d.xz, normalize(vaoV.xy)) / max(length(d.xz), 1e-4); k *= smoothstep(0.7, 1.2, length((d.xz * 1000.0 / max(d.y, 0.02) - vaoV.xy) / vaoV.z)) * (1.0 - smoothstep(0.88, 0.96, tr) * smoothstep(0.66, 0.52, d.y)); }
  vec2 a = uvPan(normalize(vec3(d.x + vA.x * k, d.y, d.z + vA.y * k))), b = uvPan(normalize(vec3(d.x + vB.x * k, d.y, d.z + vB.y * k)));
  vec4 c = mix(textureLod(panA, a, 0.0), textureLod(panB, b, 0.0), virada); float f = dot(clarao, mix(textureLod(claA, a, 0.0), textureLod(claB, b, 0.0), virada)); c.rgb += claraoCor * f; return c;
}
`;
  // the light of the sky read by whoever is lit: the mirror (all the sky, small, with its smaller pictures) and the light that falls on a face
  X.LUZ = X.PANO + `
uniform sampler2D esp, irr;
vec3 espelho(vec3 d, float lod) { return textureLod(esp, uvPan(vec3(d.x, max(d.y, 0.0), d.z)), lod).rgb; }
vec3 doCeu(vec3 n) { return textureLod(irr, vec2(atan(n.z, n.x) * 0.15915494 + 0.5, asin(clamp(n.y, -1.0, 1.0)) * 0.31830989 + 0.5), 0.0).rgb; }
float lobo(float nh, float a2) { float k = nh * nh * (a2 - 1.0) + 1.0; return a2 / (3.14159 * k * k); }
`;
  X.programasCeu = function () {
    const V4 = (...a) => new THREE.Vector4(...a), v0 = () => ({ value: null });
    X.progRuido = new Pass('o ruído', RUI + `uniform float z, n; out vec4 o;
void main() { vec3 q = vec3(gl_FragCoord.xy, z + 0.5) / n; float P = 0.0, a = 0.5; int f = 4; for (int i = 0; i < 4; i++) { P += a * perlin(q, f); a *= 0.5; f *= 2; } P = clamp(P * 1.1 + 0.5, 0.0, 1.0);
  float a1 = worley(q, 4), a2 = worley(q, 8), a3 = worley(q, 16), a4 = worley(q, 32), w1 = a1 * 0.625 + a2 * 0.25 + a3 * 0.125; o = vec4(mix(w1, 1.0, P), w1, a2 * 0.625 + a3 * 0.25 + a4 * 0.125, a3 * 0.6 + a4 * 0.4); }`, { z: { value: 0 }, n: { value: 64 } });
    // how much of the sky the clouds take, over the land (39 km a tile)
    X.progCobre = new Pass('a cobertura', 'uniform sampler3D rui; out vec4 o; void main() { vec2 p = gl_FragCoord.xy / 512.0; float a = textureLod(rui, vec3(p, 0.37), 0.0).r, b = textureLod(rui, vec3(p * 3.0, 0.71), 0.0).g; o = vec4(clamp(a * 0.75 + b * 0.45 - 0.12, 0.0, 1.0)); }', { rui: v0() });
    // the foam's lace, its bubbles, the streaks of a gale, a soft noise (which is also the grain of the wood)
    X.progRenda = new Pass('a renda', RUI + `uniform float n; out vec4 o;
vec2 w2(vec2 p, int n, int z) { p *= float(n); ivec2 i = ivec2(floor(p)); vec2 f = fract(p); float a = 9.0, b = 9.0; for (int k = 0; k < 9; k++) { ivec2 q = ivec2(k % 3, k / 3) - 1; vec3 h = r3(ivec3(i + q, z), n); vec2 e = vec2(q) + h.xy - f; float d = dot(e, e); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return sqrt(vec2(a, b)); }
float per(vec2 p, int n, float z) { return perlin(vec3(p, z / float(n)), n); }
void main() {
  vec2 q = gl_FragCoord.xy / n, d = vec2(per(q, 6, 1.5) * 0.6 + per(q, 14, 2.5) * 0.35, per(q + 0.37, 6, 3.5) * 0.6 + per(q + 0.21, 14, 4.5) * 0.35) * 0.055, u = q + d;
  vec2 a = w2(u, 9, 3), b = w2(u, 21, 5), c = w2(q + d * 0.5, 47, 7), e = w2(q, 96, 9); float rA = 1.0 - smoothstep(0.0, 0.34, a.y - a.x), rB = 1.0 - smoothstep(0.0, 0.36, b.y - b.x), rC = 1.0 - smoothstep(0.0, 0.42, c.y - c.x), rD = 1.0 - smoothstep(0.0, 0.5, e.y - e.x);
  float renda = max(rA * 0.95, max(rB * 0.78, rC * 0.55)) * 0.75 + (1.0 - c.x) * 0.12 + (per(q + 0.5, 5, 11.5) * 0.5 + 0.5) * 0.13, es = 0.0, am = 0.5, fi = 0.0, af = 0.55; int f = 4;
  for (int i = 0; i < 5; i++) { fi += af * (per(q + float(i) * 0.27, f, 30.5 + float(i)) + 0.5); af *= 0.5; if (i < 4) es += am * (1.0 - abs(per(q + float(i) * 0.13, f * 2, 20.5 + float(i))) * 2.4); am *= 0.55; f *= 2; }
  o = clamp(vec4(renda, rC * 0.5 + rD * 0.3 + (1.0 - e.x) * 0.2, es, fi), 0.0, 1.0);
}`, { n: { value: 512 } });
    const U = X.uCeu = { rui: v0(), cobre: v0(), tabV: v0(), nv: { value: V4() }, torre: { value: V4() }, cortina: { value: V4() }, vao: { value: V4() }, deriva: { value: new THREE.Vector3() }, bigorna: { value: 0 }, bolha: { value: [...Array(12)].map(() => V4(0, 0, 0, 1)) },
      solDir: { value: new THREE.Vector3(1, 0, 0) }, solCor: { value: new THREE.Vector3() }, ceuAlto: { value: new THREE.Vector3() }, ceuBaixo: { value: new THREE.Vector3() }, fonte: { value: [...Array(4)].map(() => V4(0, 0, 0, 1)) }, solN: { value: 1 }, passos: { value: new THREE.Vector2(32, 4) }, tam: { value: new THREE.Vector2(1, 1) }, teto: { value: new THREE.Vector3() }, orig: { value: new THREE.Vector2() } };
    X.progPano = new Pass('as nuvens', DENS + MARCHA + CEUV + X.PANO + `uniform vec2 tam, orig; uniform vec3 teto; layout(location = 0) out vec4 o; layout(location = 1) out vec4 c;
void main() { vec2 uv = gl_FragCoord.xy / tam; vec3 d = dirPan(uv); d.y = max(d.y, 0.0004); float l, j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))); vec4 f; vec4 n = marcha(vec3(orig.x, 10.0, orig.y), d, j, l, f);
  vec3 s = ceu(d); if (teto.x > 0.0) { float a = smoothstep(0.60, 0.985, dot(normalize(d.xz), normalize(solDir.xz))); s *= mix(teto * 3.2, vec3(1.05, 0.56, 0.27), a * a) * mix(vec3(1.0), teto, smoothstep(0.0, 0.13, d.y)); } // (under the storm the day comes in by one slit only)
  float k = 1.0 - exp(-l / 56000.0); o = vec4(s * n.a + mix(n.rgb, s * (1.0 - n.a), l < 9e5 ? k : 0.0), n.a); c = f * (1.0 - k); }`, U);
    // the grain of the march, taken out: nine neighbours in four looks
    X.progAlisa = new Pass('as nuvens lisas', 'uniform sampler2D a, b; uniform vec2 tam; layout(location = 0) out vec4 o; layout(location = 1) out vec4 c; void main() { vec2 u = gl_FragCoord.xy / tam, h = 0.667 / tam, k = vec2(h.x, -h.y); o = (textureLod(a, u + h, 0.0) + textureLod(a, u - h, 0.0) + textureLod(a, u + k, 0.0) + textureLod(a, u - k, 0.0)) * 0.25; c = (textureLod(b, u + h, 0.0) + textureLod(b, u - h, 0.0) + textureLod(b, u + k, 0.0) + textureLod(b, u - k, 0.0)) * 0.25; }', { a: v0(), b: v0(), tam: U.tam });
    // the shade of the clouds on the sea (28 km round the ship)
    X.progSombra = new Pass('a sombra', DENS + `uniform vec3 solDir; uniform vec2 orig; out vec4 o;
void main() { vec2 p = (gl_FragCoord.xy / 128.0 - 0.5) * 28000.0 + orig; float ta = 0.0; for (int i = 0; i < 8; i++) { float y = mix(nv.y, nv.z, (float(i) + 0.5) / 8.0); ta += densidade(vec3(p.x, 0.0, p.y) + solDir * (y / max(solDir.y, 0.02)), false) * (nv.z - nv.y) / 8.0 / max(solDir.y, 0.02); } o = vec4(exp(-min(ta, 40.0) * 0.35)); }`, U);
    const W = X.uVivo = { panA: v0(), panB: v0(), claA: v0(), claB: v0(), vA: { value: V4() }, vB: { value: V4() }, virada: { value: 0 }, clarao: { value: V4() }, claraoCor: { value: new THREE.Vector3(.70, .80, 1) }, vaoV: { value: V4() }, esp: v0(), irr: v0(), tamE: { value: new THREE.Vector2(256, 64) }, marCor: { value: new THREE.Vector3() } };
    X.progEsp = new Pass('o espelho', X.OLHA + 'uniform vec2 tamE; out vec4 o; void main() { o = vec4(min(ceuVivo(dirPan(gl_FragCoord.xy / tamE)).rgb, vec3(60.0)), 1.0); }', W);
    X.progIrr = new Pass('a luz do céu', X.PANO + `uniform sampler2D esp; uniform vec3 marCor; out vec4 o;
void main() { float a = (gl_FragCoord.x / 32.0 - 0.5) * 6.2831853, e = (gl_FragCoord.y / 16.0 - 0.5) * 3.1415926; vec3 n = vec3(cos(e) * cos(a), sin(e), cos(e) * sin(a)), s = vec3(0.0); float w = 0.0;
  for (int j = 0; j < 4; j++) for (int i = 0; i < 12; i++) { float sy = (float(j) + 0.5) / 4.0, b = (float(i) + 0.5) * 0.5235988, c = sqrt(1.0 - sy * sy); vec3 d = vec3(c * cos(b), sy, c * sin(b)); vec3 l = textureLod(esp, uvPan(d), 3.0).rgb; s += l * max(0.0, dot(n, d)); s += marCor * l * max(0.0, dot(n, vec3(d.x, -d.y, d.z))); }
  o = vec4(s * 6.2831853 / 48.0, 1.0); }`, W);
  };
  X.Ceu = class {
    constructor(r, n, rendaN) { this.r = r; this.n = n; this.rendaN = rendaN; this.esp = null; }
    *faz() {
      const r = this.r, g = X.ruido(r, this.n); let s; while (!(s = g.next()).done) yield s.value * .8; this.rui = s.value; X.uCeu.rui.value = X.progCobre.u.rui.value = this.rui.texture;
      const by = (n, m) => X.alvo(n, n, { type: THREE.UnsignedByteType, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, generateMipmaps: !!m, minFilter: m ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, anisotropy: m ? X.aniso || 2 : 1 });
      this.cobre = by(512); X.progCobre.run(r, this.cobre); X.uCeu.cobre.value = this.cobre.texture; yield .85; this.renda = by(this.rendaN, true); X.progRenda.u.n.value = this.rendaN; X.progRenda.run(r, this.renda); yield .95;
      this.sombra = X.alvo(128, 128, { type: THREE.UnsignedByteType, wrapS: THREE.ClampToEdgeWrapping }); this.sombra2 = this.sombra.clone(); this.irr = X.alvo(32, 16, { wrapS: THREE.RepeatWrapping }); X.uVivo.irr.value = this.irr.texture; r.setRenderTarget(null); this.b = [null, null, null]; this.andou = new THREE.Vector2(); this.ho = [0, 0, 0]; yield 1;
    }
    // the sky of a moment (its numbers in momentos.js): first what the march asks, for a panorama to be born aside; then the moment itself takes the place
    momento(m) { this.prepara(m); this.assume(m); }
    prepara(m) {
      const U = X.uCeu, c = X.CEUS[m.ceu]; this.nasce = null; if (!c.tex) { const s = atob(c.d), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); const q = new Uint16Array(u.buffer), d = new Uint16Array(128 * 96 * 4); for (let i = 0; i < 128 * 96; i++) { d[i * 4] = q[i * 3]; d[i * 4 + 1] = q[i * 3 + 1]; d[i * 4 + 2] = q[i * 3 + 2]; d[i * 4 + 3] = 15360; }
        const t = c.tex = new THREE.DataTexture(d, 128, 96, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; }
      const n = m.nuvens; U.tabV.value = c.tex; U.nv.value.set(n.cobre, n.base, n.topo, n.dens); U.torre.value.set(...(n.torre || [0, 0, 1, 0])); U.cortina.value.set(...(n.cortina || [0, 0, 1, 0])); U.vao.value.set(...(n.vao || [0, 0, 1, 0])); U.bigorna.value = n.bigorna || 0; U.bolha.value.forEach((v, i) => v.set(...((n.bolhas || [])[i] || [0, -9e4, 0, 1])));
      U.solDir.value.set(...c.sol); U.solCor.value.set(...c.solAlto.map((q, i) => q * (m.solTom ? m.solTom[i] : 1))); U.solN.value = m.solN; const cor = (a, b, k) => a.map((q, i) => (b ? b[i] : q) * k); U.ceuAlto.value.set(...cor(c.alto, m.ceuAlto, m.ambK)); U.ceuBaixo.value.set(...cor(c.baixo, m.ceuBaixo, m.ambK)); U.teto.value.set(...(m.teto || [0, 0, 0])); m.fontes.forEach((f, i) => U.fonte.value[i].set(...f));
    }
    assume(m) { const c = X.CEUS[m.ceu]; this.m = m; X.uVivo.vaoV.value.set(...(m.nuvens.vao || [0, 0, 1, 0])); X.uVivo.marCor.value.set(...m.corpo).multiplyScalar(2); this.sol = new THREE.Vector3(...c.sol); this.luzSol = new THREE.Vector3(...c.solAqui.map((q, i) => q * (m.solTom ? m.solTom[i] : 1))).multiplyScalar(m.luzSol); this.t = 0; this.andou.set(0, 0); this.prontos = 0; this.f = 0; }
    // begins a new panorama, w x h, with these many steps
    comeca(o, x, z, adiante) {
      let i = this.b.findIndex(q => q !== this.A && q !== this.B); let q = this.b[i]; if (!q || q.width !== o.panW || q.height !== o.panH) { if (q) q.dispose(); q = X.alvo(o.panW, o.panH, { count: 2, wrapS: THREE.RepeatWrapping }); this.b[i] = q; }
      const u = this.cru; if (!u || u.width !== o.panW) { if (u) u.dispose(); this.cru = X.alvo(o.panW, o.panH, { count: 2, wrapS: THREE.RepeatWrapping }); }
      const n = this.nasce = { q, o: Object.assign({}, o), i: 0, d: this.andou.clone().addScaledVector(this.vel, adiante || 0), x, z }; n.lado = o.lado; n.nx = Math.ceil(o.panW / o.lado); n.n = n.nx * Math.ceil(o.panH / o.lado); return n;
    }
    // draws k tiles of the one being born; true when it is whole
    pinta(k) {
      const n = this.nasce, U = X.uCeu, r = this.r; U.passos.value.set(n.o.passos, n.o.luzes); U.tam.value.set(n.o.panW, n.o.panH); U.deriva.value.set(-n.d.x, 0, -n.d.y); U.orig.value.set(0, 0); const c = this.cru; c.scissorTest = true;
      for (; k > 0 && n.i < n.n; k--, n.i++) { const l = n.lado, x = (n.i % n.nx) * l, y = Math.floor(n.i / n.nx) * l; c.scissor.set(x, y, Math.min(l, n.o.panW - x), Math.min(l, n.o.panH - y)); X.progPano.run(r, c); }
      c.scissorTest = false; r.setRenderTarget(null); if (n.i < n.n) return false; X.progAlisa.u.a.value = c.textures[0]; X.progAlisa.u.b.value = c.textures[1]; X.progAlisa.run(r, n.q); r.setRenderTarget(null); return true;
    }
    fazSombra() { X.uCeu.deriva.value.set(-this.nasce.d.x, 0, -this.nasce.d.y); X.progSombra.run(this.r, this.sombra); this.sombraD = this.nasce.d.clone(); }
    // the finished one takes its place: what was coming is now here, and the new one begins to come
    troca() { const n = this.nasce; if (!this.A) { this.A = this.B = n.q; this.dA = this.dB = n.d; } else { this.A = this.B; this.dA = this.dB; this.B = n.q; this.dB = n.d; } this.f = 0; this.nasce = null; this.prontos++; }
    // the first of a moment, a slice at a time (a generator; k() tiles each): one is enough, it is both what is and what comes until the wind asks for the next.
    // The old sky goes on being seen meanwhile; estreia() puts the new one in its place
    *nascente(o, k) { this.comeca(o, 0, 0, 0).d.set(0, 0); while (!this.pinta(typeof k === 'function' ? k() : k)) yield this.nasce.i / this.nasce.n; }
    estreia() { this.fazSombra(); this.A = this.B = null; this.troca(); r0(this.r); }
    *primeiro(o, k) { this.nasce = null; yield* this.nascente(o, k); this.estreia(); yield 1; }
    // one frame of the sky: the wind's way, the tiles of this frame, the turn from one to the next
    anda(dt, o) {
      this.andou.addScaledVector(this.vel, dt); this.t += dt; const P = this.periodo; this.f = Math.min(1, this.f + dt / P);
      if (!this.nasce) this.comeca(o, 0, 0, P * 1.0 + P * (1 - this.f)); const n = this.nasce, alvo = Math.min(n.n, Math.ceil(n.n * Math.min(1, this.f * 1.15))); if (n.i < alvo) this.pinta(Math.min(alvo - n.i, Math.max(1, Math.ceil(n.n * dt / P * 3)))); if (n.i >= n.n && this.f >= 1) { this.fazSombra(); this.troca(); }
    }
    luz() { const W = X.uVivo, H = this.m.alturaV, e = this.esp; W.panA.value = this.A.textures[0]; W.claA.value = this.A.textures[1]; W.panB.value = this.B.textures[0]; W.claB.value = this.B.textures[1]; W.virada.value = X.suave(.6, 1, this.f); W.vA.value.set((this.dA.x - this.andou.x) / H, (this.dA.y - this.andou.y) / H, 0, 0); W.vB.value.set((this.dB.x - this.andou.x) / H, (this.dB.y - this.andou.y) / H, 0, 0);
      W.tamE.value.set(e.width, e.height); W.esp.value = null; X.progEsp.run(this.r, e); W.esp.value = e.texture; X.progIrr.run(this.r, this.irr); this.r.setRenderTarget(null); }
    tamEsp(w) { if (this.esp && this.esp.width === w) return; if (this.esp) this.esp.dispose(); this.esp = X.alvo(w, w / 4, { wrapS: THREE.RepeatWrapping, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); }
  };
  const r0 = r => r.setRenderTarget(null);
})(window.X = window.X || {});
