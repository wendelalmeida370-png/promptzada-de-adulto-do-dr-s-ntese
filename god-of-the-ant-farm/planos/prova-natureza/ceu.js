'use strict';
// The air as it is: Rayleigh, Mie and ozone, the light scattered once and many times (three small tables: what the air lets through, the
// many times scattered, the sky seen from here) — dawn, noon, dusk and night come out of the sun's height by themselves.
(function (X) {
  const THREE = window.THREE, Pass = X.Pass;
  const AR = X.AR = `
const float RG = 6360e3, RT = 6460e3, PI = 3.141592653589793;
const vec3 BR = vec3(5.802e-6, 13.558e-6, 33.1e-6), OZ = vec3(0.650e-6, 1.881e-6, 0.085e-6);
uniform float neblina; // (how thick the haze is: 1 a clear day)
void meio(float h, out vec3 br, out float bm, out vec3 ext) { br = BR * exp(-h / 8000.); float m = exp(-h / 1200.) * neblina; bm = 3.996e-6 * m; ext = br + vec3(bm + 4.40e-7 * m) + OZ * max(0., 1. - abs(h - 25000.) / 15000.); }
float topo(vec3 o, vec3 d, float R) { float b = dot(o, d), c = dot(o, o) - R * R, D = b * b - c; return D < 0. ? -1. : -b + sqrt(D); }
bool chao(vec3 o, vec3 d) { float b = dot(o, d), c = dot(o, o) - RG * RG, D = b * b - c; return b < 0. && D > 0. && -b - sqrt(D) > 0.; }
float bate(vec3 o, vec3 d) { float b = dot(o, d), c = dot(o, o) - RG * RG, D = b * b - c; return -b - sqrt(max(D, 0.)); }
vec2 uvT(float r, float mu) { float H = sqrt(RT * RT - RG * RG), p = sqrt(max(0., r * r - RG * RG)); float d = max(0., -r * mu + sqrt(max(0., r * r * (mu * mu - 1.) + RT * RT))); float a = RT - r, b = p + H; return vec2((d - a) / (b - a), p / H); }
`;
  const LT = `uniform sampler2D tabT, tabM; vec3 passa(float r, float mu) { return texture(tabT, uvT(clamp(r, RG + 1., RT - 1.), mu)).rgb; }
vec3 passaSol(vec3 p, vec3 s) { float r = length(p); return chao(p, s) ? vec3(0.) : passa(r, dot(p, s) / r); }
vec3 muitas(float r, float mu) { return texture(tabM, vec2(mu * .5 + .5, (r - RG) / (RT - RG))).rgb; }
float fR(float c) { return 3. / (16. * PI) * (1. + c * c); } float fM(float c) { const float g = .8; return 3. / (8. * PI) * (1. - g * g) * (1. + c * c) / ((2. + g * g) * pow(1. + g * g - 2. * g * c, 1.5)); }
`;
  X.LT = LT;
  X.Ceu = class {
    constructor(r) {
      this.r = r; const rt = (w, h, wrap) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, wrapS: wrap || THREE.ClampToEdgeWrapping, depthBuffer: false });
      const U = this.u = { neblina: { value: 1 }, tabT: { value: null }, tabM: { value: null }, sol: { value: new THREE.Vector3(0, 1, 0) }, alt: { value: 10 }, chaoK: { value: 0.1 } };
      this.T = rt(256, 64); this.M = rt(32, 32); this.V = rt(256, 192, THREE.RepeatWrapping);
      this.pT = new Pass(AR + `out vec4 o; void main() { vec2 uv = gl_FragCoord.xy / vec2(256., 64.); float H = sqrt(RT * RT - RG * RG), p = H * uv.y, r = sqrt(p * p + RG * RG), a = RT - r, b = p + H, d = a + uv.x * (b - a); float mu = d == 0. ? 1. : clamp((H * H - p * p - d * d) / (2. * r * d), -1., 1.);
  vec3 P = vec3(0., r, 0.), D = vec3(sqrt(max(0., 1. - mu * mu)), mu, 0.); float L = topo(P, D, RT), dt = L / 40.; vec3 T = vec3(0.); for (int i = 0; i < 40; i++) { vec3 q = P + D * (float(i) + .5) * dt; vec3 br, e; float bm; meio(length(q) - RG, br, bm, e); T += e * dt; } o = vec4(exp(-T), 1.); }`, U);
      this.pM = new Pass(AR + LT.replace(/vec3 muitas[^\n]*\n/, '') + `uniform float chaoK; out vec4 o; void main() { vec2 uv = (gl_FragCoord.xy) / 32.; float cs = uv.x * 2. - 1., r = RG + clamp(uv.y, .001, .999) * (RT - RG); vec3 P = vec3(0., r, 0.), S = vec3(sqrt(1. - cs * cs), cs, 0.), L2 = vec3(0.), F = vec3(0.);
  for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) { float th = PI * (float(i) + .5) / 8., ph = acos(1. - 2. * (float(j) + .5) / 8.); vec3 d = vec3(cos(2. * th) * sin(ph), cos(ph), sin(2. * th) * sin(ph)); bool g = chao(P, d); float len = g ? bate(P, d) : topo(P, d, RT), dt = len / 20.; vec3 T = vec3(1.), l = vec3(0.), f = vec3(0.);
    for (int k = 0; k < 20; k++) { vec3 q = P + d * (float(k) + .3) * dt; float R = length(q); vec3 br, e; float bm; meio(R - RG, br, bm, e); vec3 st = exp(-e * dt), sc = br + bm, inS = sc * passaSol(q, S) / (4. * PI); f += T * (sc - sc * st) / e; l += T * (inS - inS * st) / e; T *= st; }
    if (g) { vec3 q = normalize(P + d * len) * RG; l += T * passaSol(q * 1.0000002, S) * max(0., dot(normalize(q), S)) * chaoK / PI; } L2 += l / 64.; F += f / 64.; }
  o = vec4(L2 / (1. - F), 1.); }`, U);
      const luz = (n, extra) => `uniform vec3 sol; uniform float alt; ${extra || ''}
vec4 olha(vec3 P, vec3 d, float maxd) { bool g = chao(P, d); float len = g ? bate(P, d) : topo(P, d, RT); len = min(len, maxd); float c = dot(d, sol), pr = fR(c), pm = fM(c); vec3 T = vec3(1.), l = vec3(0.); float t0 = 0.;
  for (int k = 0; k < ${n}; k++) { float t1 = len * pow((float(k) + 1.) / ${n}., 1.6), dt = t1 - t0; vec3 q = P + d * (t0 + dt * .5); t0 = t1; float R = length(q); vec3 br, e; float bm; meio(R - RG, br, bm, e); vec3 st = exp(-e * dt), S = passaSol(q, sol), m = muitas(R, dot(q, sol) / R); vec3 inS = S * (br * pr + bm * pm) + m * (br + bm); l += T * (inS - inS * st) / e; T *= st; }
  return vec4(l, dot(T, vec3(.3333))); }
`;
      this.olha = luz;
      // (the sky from here: across, the turn; up, the height with its lines crowded at the horizon)
      this.pV = new Pass(AR + LT + luz(32) + `out vec4 o; void main() { vec2 uv = gl_FragCoord.xy / vec2(256., 192.); float a = (uv.x - .5) * 2. * PI, v = uv.y * 2. - 1., e = sign(v) * v * v * PI * .5; vec3 d = vec3(cos(e) * cos(a), sin(e), cos(e) * sin(a)); vec4 c = olha(vec3(0., RG + alt, 0.), d, 1e9); o = vec4(c.rgb, 1.); }`, U);
      this.feito = false;
    }
    faz() { const r = this.r, U = this.u; U.tabT.value = null; this.pT.run(r, this.T); U.tabT.value = this.T.texture; U.tabM.value = null; this.pM.run(r, this.M); U.tabM.value = this.M.texture; this.pV.run(r, this.V); r.setRenderTarget(null); }
    // the sun's light that reaches the ground, in JavaScript (the same air)
    solAqui(h) { const s = this.u.sol.value, RG = 6360e3, RT = 6460e3, r = RG + (h || 10), mu = s.y; if (mu < -Math.sqrt(1 - (RG / r) ** 2)) return [0, 0, 0]; const L = -r * mu + Math.sqrt(Math.max(0, r * r * (mu * mu - 1) + RT * RT)), n = 60, dt = L / n, T = [0, 0, 0]; for (let i = 0; i < n; i++) { const t = (i + .5) * dt, R = Math.sqrt(r * r + t * t + 2 * r * mu * t) - RG, a = Math.exp(-R / 8000), m = Math.exp(-R / 1200) * this.u.neblina.value, o = Math.max(0, 1 - Math.abs(R - 25000) / 15000); T[0] += (5.802e-6 * a + 4.436e-6 * m + .650e-6 * o) * dt; T[1] += (13.558e-6 * a + 4.436e-6 * m + 1.881e-6 * o) * dt; T[2] += (33.1e-6 * a + 4.436e-6 * m + .085e-6 * o) * dt; } return T.map(q => Math.exp(-q)); }
  };
  X.CEUV = `uniform sampler2D tabV; vec3 ceu(vec3 d) { float e = asin(clamp(d.y, -1., 1.)), v = sign(e) * sqrt(abs(e) / 1.5707963), a = atan(d.z, d.x); return textureLod(tabV, vec2(a / 6.2831853 + .5, v * .5 + .5), 0.).rgb; }
`;
})(window.X = window.X || {});
