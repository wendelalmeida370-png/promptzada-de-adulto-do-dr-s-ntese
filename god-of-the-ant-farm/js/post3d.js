'use strict';
// ============================================================
//  Post3D: what is done to the picture of the body's view after
//  it is drawn, where the quality has it (G.Realm.Q: ao, bloom).
//  The world is drawn first into a picture of linear light (more
//  than white where the light is), then: the shade gathered in
//  the corners and where things touch (ambient occlusion, read
//  from the picture's depth — SAO), the glow of what is brighter
//  than white (lamps and windows at night, the sun's disc, its
//  glitter on the water), and last the exposure of the hour, the
//  tone curve and the grade — the very ones the materials use
//  when the picture goes straight to the screen (R3.GLSL) — and a
//  fine grain so the sky has no bands. Nothing is invented: a
//  shade only where the drawn shapes close in, a glow only round
//  what is that bright. Only seen: it reads the drawn picture.
// ============================================================
(function (G) {
  const P3 = G.Post3D = { on: false, failed: null, passes: 0, ms: 0 };
  let THREE = null, R3 = null, ren = null;
  let rtS = null, rtA = null, rtB = null, BL = [], rtR = [], rtV = [], quad = null, qcam = null, M = null, size = [0, 0], want = { ao: 0, bloom: 0, rays: 0, vl: 0 }, _sp = null;
  const NB = 5; // (the glow's ladder of ever smaller pictures)

  // ------------------------------ the shaders ------------------------------
  const VS = 'varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';
  // (view space from the depth picture: the eye's own frame, metres)
  const VIEW = `uniform sampler2D tDepth; uniform vec4 uProj; uniform vec2 uNF;
float vz(vec2 uv) { float d = texture2D(tDepth, uv).r; return uNF.x * uNF.y / ((uNF.y - uNF.x) * d - uNF.y); }
vec3 vpos(vec2 uv, float z) { return vec3((uv * 2.0 - 1.0 + uProj.zw) / uProj.xy * -z, z); }`;
  // ambient occlusion (scalable ambient obscurance, McGuire et al. 2012): round each point, samples on a spiral in a disc
  // of a metre or so of the world; each one that rises over the point's surface takes away some of the sky it sees
  const AOFS = `varying vec2 vUv; uniform vec2 uTexel; uniform float uR; uniform float uScale; uniform float uFar;
${VIEW}
#ifndef NS
#define NS 8
#endif
// (every place is read at the middle of a point of the depth picture, and stands there: at half the size ours fall where four of its points
// meet, and which one answered was the rounding's to say — one column in five had its neighbour's depth, and a plain wall seen askance came
// out in stripes, L-2699c)
vec3 ponto(vec2 uv) { vec2 s = vec2(textureSize(tDepth, 0)); uv = (floor(uv * s - 0.25) + 0.5) / s; return vpos(uv, vz(uv)); }
void main() {
  vec3 P = ponto(vUv); float z = P.z;
  if (-z > uFar) { gl_FragColor = vec4(1.0, -z, 0.0, 1.0); return; }
  // (the surface's slope from the neighbours: on each axis the side that is nearer, so an edge does not bend it)
  vec2 dx = vec2(uTexel.x, 0.0), dy = vec2(0.0, uTexel.y);
  vec3 Pr = ponto(vUv + dx), Pl = ponto(vUv - dx), Pu = ponto(vUv + dy), Pd = ponto(vUv - dy);
  vec3 ex = abs(Pr.z - P.z) < abs(P.z - Pl.z) ? Pr - P : P - Pl; vec3 ey = abs(Pu.z - P.z) < abs(P.z - Pd.z) ? Pu - P : P - Pd;
  vec3 N = normalize(cross(ex, ey)); if (dot(N, P) > 0.0) N = -N;
  // (the disc on the screen: a world radius seen at this depth; turned a different way at each pixel, the noise blurred later)
  float rs = min(uR * uScale / -z, 48.0); float ang = 6.2831853 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  float sum = 0.0;
  for (int i = 0; i < NS; i++) {
    float a = (float(i) + 0.5) / float(NS); float th = a * 6.2831853 * 2.62 + ang;
    vec2 o = vec2(cos(th), sin(th)) * a * rs;
    vec3 Q = ponto(vUv + o * uTexel); vec3 v = Q - P; float vv = dot(v, v); float vn = dot(v, N);
    // (only what is in front of the surface and within the radius; a far wall behind does not count)
    sum += max(0.0, vn + z * 0.002) / (vv + 0.01) * max(0.0, 1.0 - vv / (uR * uR));
  }
  float ao = max(0.0, 1.0 - 2.0 * 0.28 * sum / float(NS));
  ao = pow(ao, 1.6);
  // (far off the shade fades: the haze has the distance)
  ao = mix(ao, 1.0, smoothstep(uFar * 0.6, uFar, -z));
  gl_FragColor = vec4(ao, -z, 0.0, 1.0);
}`;
  // (the speckle of the samples blurred away, but never across an edge: the weight falls with the difference in depth)
  const BLURFS = `varying vec2 vUv; uniform sampler2D tAO; uniform vec2 uDir;
void main() {
  vec4 c = texture2D(tAO, vUv); float z = c.g; float s = c.r * 0.27, w = 0.27; float tol = 0.04 * z + 0.05;
  for (int i = 1; i <= 3; i++) {
    float k = i == 1 ? 0.217 : i == 2 ? 0.111 : 0.037;
    for (int sd = -1; sd <= 1; sd += 2) { vec4 q = texture2D(tAO, vUv + uDir * float(i * sd)); float wq = k * exp(-abs(q.g - z) / tol); s += q.r * wq; w += wq; }
  }
  gl_FragColor = vec4(s / w, z, 0.0, 1.0);
}`;
  // the glow: what is brighter than white, kept (a soft knee), then down a ladder of halving pictures and back up, each step
  // a small blur — a wide, soft halo for a little work
  const PREFS = `varying vec2 vUv; uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uExp; uniform float uTh;
void main() {
  vec3 c = (texture2D(tSrc, vUv + uTexel * vec2(-1.0, -1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(1.0, -1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(-1.0, 1.0)).rgb + texture2D(tSrc, vUv + uTexel * vec2(1.0, 1.0)).rgb) * 0.25 * uExp;
  if (isnan(c.r + c.g + c.b)) c = vec3(0.0); // (what is no number has no light to spread: a glow of the most there is came out of it, L-2639)
  float br = max(c.r, max(c.g, c.b)); float kn = uTh * 0.35; float sq = clamp(br - uTh + kn, 0.0, 2.0 * kn); sq = sq * sq / (4.0 * kn + 1e-5);
  gl_FragColor = vec4(min(c * max(sq, br - uTh) / max(br, 1e-4), vec3(32.0)), 1.0);
}`;
  const DOWNFS = `varying vec2 vUv; uniform sampler2D tSrc; uniform vec2 uTexel;
void main() { vec2 h = uTexel; gl_FragColor = vec4((texture2D(tSrc, vUv).rgb * 4.0 + texture2D(tSrc, vUv + vec2(-h.x, -h.y)).rgb + texture2D(tSrc, vUv + vec2(h.x, -h.y)).rgb + texture2D(tSrc, vUv + vec2(-h.x, h.y)).rgb + texture2D(tSrc, vUv + vec2(h.x, h.y)).rgb) / 8.0, 1.0); }`;
  const UPFS = `varying vec2 vUv; uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uK;
void main() { vec2 h = uTexel; vec3 c = (texture2D(tSrc, vUv + vec2(-h.x * 2.0, 0.0)).rgb + texture2D(tSrc, vUv + vec2(h.x * 2.0, 0.0)).rgb + texture2D(tSrc, vUv + vec2(0.0, -h.y * 2.0)).rgb + texture2D(tSrc, vUv + vec2(0.0, h.y * 2.0)).rgb) / 6.0
  + (texture2D(tSrc, vUv + vec2(-h.x, -h.y)).rgb + texture2D(tSrc, vUv + vec2(h.x, -h.y)).rgb + texture2D(tSrc, vUv + vec2(-h.x, h.y)).rgb + texture2D(tSrc, vUv + vec2(h.x, h.y)).rgb) / 12.0;
  gl_FragColor = vec4(c * uK, 1.0); }`;
  // the light streaming toward the eye through the gaps round a low sun (crepuscular rays): the sky near the sun, where nothing
  // stands in front of it, smeared toward the sun's place on the screen — shafts between the crowns and the houses when one
  // looks toward the sun (only when it is up and in front of the eye; a quarter of the picture's size: the shafts are soft)
  const RMASKFS = `varying vec2 vUv; uniform sampler2D tScene; uniform sampler2D tDepth; uniform vec2 uSun; uniform float uAsp;
void main() {
  float sky = step(0.99995, texture2D(tDepth, vUv).r);
  vec2 v = (vUv - uSun) * vec2(uAsp, 1.0);
  gl_FragColor = vec4(min(texture2D(tScene, vUv).rgb, vec3(6.0)) * sky * exp(-dot(v, v) * 5.0), 1.0);
}`;
  const RBLURFS = `varying vec2 vUv; uniform sampler2D tSrc; uniform vec2 uSun; uniform float uLen;
void main() {
  vec2 d = (uSun - vUv) * uLen / 20.0; vec2 uv = vUv; vec3 s = vec3(0.0); float w = 1.0, ws = 0.0;
  for (int i = 0; i < 20; i++) { s += texture2D(tSrc, uv).rgb * w; ws += w; w *= 0.94; uv += d; }
  gl_FragColor = vec4(s / ws, 1.0);
}`;
  // the light in the air (21d): from the eye along each pixel to what it shows — 60 m at most — the air lit by the sun where the
  // sun's picture of the shadows says the sun reaches it, and dark where the crowns, the walls, the hills hide it: the shafts of
  // the sun between the trunks of the woods, the low sun through the gaps of a town. The air as thick as the map of the air has
  // it (a little everywhere, more in the mist and under the canopy of the wet woods); the light scattered toward the eye most
  // looking into the sun (a phase of Henyey-Greenstein). A quarter of the picture, or half at the finest; jittered and blurred
  const VLFS = `varying vec2 vUv; uniform sampler2D tShadow; uniform mat4 uShadowM; uniform mat4 uCamW; uniform vec3 uSunDir; uniform vec3 uSunCol; uniform float uMax; uniform float uBase; uniform float uDust; uniform vec2 uDustR;
uniform sampler2D gxAirMap; uniform sampler2D gxShade; uniform vec4 gxAirB; uniform vec4 gxAirK; uniform vec4 gxCanopy;
${VIEW}
#include <packing>
#ifndef NS
#define NS 16
#endif
vec2 gxMapUV( vec2 xz ) { return ( xz * gxAirB.x + 0.5 ) * gxAirB.y; }
void main() {
  float z = vz(vUv); vec3 P = vpos(vUv, z); vec3 E = uCamW[3].xyz; vec3 Pw = (uCamW * vec4(P, 1.0)).xyz;
  vec3 rd = Pw - E; float L = length(rd); rd /= max(L, 1e-4); L = min(L, uMax);
  float jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
  float dt = L / float(NS); vec3 acc = vec3(0.0); float T = 1.0;
  for (int i = 0; i < NS; i++) {
    vec3 w = E + rd * ((float(i) + jit) * dt);
    vec4 sc = uShadowM * vec4(w, 1.0); float lit = 1.0;
    if (sc.x > 0.0 && sc.y > 0.0 && sc.x < 1.0 && sc.y < 1.0 && sc.z < 1.0) lit = step(sc.z - 0.002, unpackRGBAToDepth(texture2D(tShadow, sc.xy)));
    vec2 uv = gxMapUV(w.xz); vec4 a = texture2D(gxAirMap, uv); float gy = texture2D(gxShade, uv).b * 76.5 * gxAirB.w;
    float mist = (a.r * gxAirK.x + a.b * gxAirK.y) * (1.0 - smoothstep(a.a * 76.5 * gxAirB.w - 2.5, a.a * 76.5 * gxAirB.w + 1.0, w.y));
    float under = a.g * gxAirK.z * (1.0 - smoothstep(gy + gxCanopy.w * 0.8 * gxAirB.w, gy + gxCanopy.w * 1.1 * gxAirB.w, w.y));
    float d = uBase + mist * 0.02 + under * 0.012 + uDust * (1.0 - smoothstep(uDustR.x, uDustR.y, (float(i) + jit) * dt));
    acc += vec3(lit * d * dt * T); T *= exp(-d * dt);
  }
  float c = dot(rd, uSunDir); float g = 0.62; float ph = (1.0 - g * g) / pow(1.0 + g * g - 2.0 * g * c, 1.5);
  gl_FragColor = vec4(acc * ph * uSunCol, 1.0);
}`;
  // the last pass: the picture, its shade, its glow; the exposure of the hour, the tone curve, the grade, to the screen's colours
  const COMPFS = () => `varying vec2 vUv; uniform sampler2D tScene; uniform sampler2D tAOt; uniform sampler2D tBloom; uniform sampler2D tRays; uniform sampler2D tVL; uniform float uVLK; uniform vec2 uAOTexel; uniform float uAOK; uniform float uBloomK; uniform float uRayK; uniform float uExp; uniform vec4 uEbrio;
${VIEW}
${R3.GLSL.grade}
vec3 toSRGB(vec3 c) { return mix(c * 12.92, pow(c, vec3(0.41666)) * 1.055 - 0.055, step(0.0031308, c)); }
void main() {
  vec3 c = texture2D(tScene, vUv).rgb;
  // (the drink in the body's eyes — G.EbrioCorpo, T2 D-837: x how much, yz the second image, w the blur's reach — blurred and seen twice)
  if (uEbrio.x > 0.002) {
    vec2 r = vec2(uEbrio.w, uEbrio.w * 1.6);
    vec3 bl = (texture2D(tScene, vUv + vec2(r.x, 0.0)).rgb + texture2D(tScene, vUv - vec2(r.x, 0.0)).rgb + texture2D(tScene, vUv + vec2(0.0, r.y)).rgb + texture2D(tScene, vUv - vec2(0.0, r.y)).rgb) * 0.25;
    c = mix(c, bl, min(1.0, uEbrio.x * 0.9));
    c = mix(c, texture2D(tScene, vUv + uEbrio.yz).rgb, 0.4 * uEbrio.x);
  }
#ifdef AO
  // (the shade, brought up to the full picture without crossing edges: of the four nearest, those at this depth count)
  { float z = -vz(vUv); vec2 p = vUv / uAOTexel - 0.5; vec2 f = fract(p); vec2 b = (floor(p) + 0.5) * uAOTexel;
    vec4 a00 = texture2D(tAOt, b), a10 = texture2D(tAOt, b + vec2(uAOTexel.x, 0.0)), a01 = texture2D(tAOt, b + vec2(0.0, uAOTexel.y)), a11 = texture2D(tAOt, b + uAOTexel);
    float tol = 0.03 * z + 0.05;
    vec4 w = vec4((1.0 - f.x) * (1.0 - f.y), f.x * (1.0 - f.y), (1.0 - f.x) * f.y, f.x * f.y) * exp(-abs(vec4(a00.g, a10.g, a01.g, a11.g) - z) / tol) + 1e-4;
    float ao = dot(vec4(a00.r, a10.r, a01.r, a11.r), w) / (w.x + w.y + w.z + w.w);
    c *= mix(1.0, ao, uAOK); }
#endif
#ifdef BLOOM
  c += texture2D(tBloom, vUv).rgb * uBloomK;
#endif
#ifdef RAYS
  c += texture2D(tRays, vUv).rgb * uRayK;
#endif
#ifdef VL
  c += texture2D(tVL, vUv).rgb * uVLK;
#endif
  c = gxGrade(gxTone(c * uExp)); // (the curve and the grade the materials use straight to the screen: R3.GLSL.grade)
  c = toSRGB(clamp(c, 0.0, 1.0));
  c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
  gl_FragColor = vec4(c, 1.0);
}`;

  // ------------------------------ setting up ------------------------------
  function mk(fs, uniforms, defines) { return new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms, defines: defines || {}, depthTest: false, depthWrite: false, toneMapped: false }); }
  P3.init = function (three, realm) {
    THREE = three; R3 = realm; ren = realm.renderer();
    // (the picture of linear light needs a graphics card that can draw into numbers past one)
    if (!ren.capabilities.isWebGL2 || !(ren.extensions.has('EXT_color_buffer_float') || ren.extensions.has('EXT_color_buffer_half_float'))) { P3.failed = 'sem imagem de ponto flutuante'; return; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2));
    qcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const view = () => ({ tDepth: { value: null }, uProj: { value: new THREE.Vector4(1, 1, 0, 0) }, uNF: { value: new THREE.Vector2(0.1, 1600) } });
    M = {
      ao: null, aoU: Object.assign(view(), { uTexel: { value: new THREE.Vector2() }, uR: { value: 1.1 }, uScale: { value: 500 }, uFar: { value: 120 } }),
      blur: mk(BLURFS, { tAO: { value: null }, uDir: { value: new THREE.Vector2() } }),
      pre: mk(PREFS, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() }, uExp: { value: 1 }, uTh: { value: 1.1 } }),
      down: mk(DOWNFS, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() } }),
      up: mk(UPFS, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() }, uK: { value: 1 } }),
      rmask: mk(RMASKFS, { tScene: { value: null }, tDepth: { value: null }, uSun: { value: new THREE.Vector2() }, uAsp: { value: 1 } }),
      vlb: mk(`varying vec2 vUv; uniform sampler2D tSrc; uniform vec2 uTexel; void main() { vec3 c = texture2D(tSrc, vUv).rgb * 0.36;
        c += (texture2D(tSrc, vUv + vec2(uTexel.x, 0.0)).rgb + texture2D(tSrc, vUv - vec2(uTexel.x, 0.0)).rgb + texture2D(tSrc, vUv + vec2(0.0, uTexel.y)).rgb + texture2D(tSrc, vUv - vec2(0.0, uTexel.y)).rgb) * 0.12;
        c += (texture2D(tSrc, vUv + uTexel).rgb + texture2D(tSrc, vUv - uTexel).rgb + texture2D(tSrc, vUv + vec2(uTexel.x, -uTexel.y)).rgb + texture2D(tSrc, vUv - vec2(uTexel.x, -uTexel.y)).rgb) * 0.04; gl_FragColor = vec4(c, 1.0); }`, { tSrc: { value: null }, uTexel: { value: new THREE.Vector2() } }),
      rblur: mk(RBLURFS, { tSrc: { value: null }, uSun: { value: new THREE.Vector2() }, uLen: { value: 0.5 } }),
      vl: null, vlU: Object.assign(view(), { tShadow: { value: null }, uShadowM: { value: new THREE.Matrix4() }, uCamW: { value: new THREE.Matrix4() }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, uSunCol: { value: new THREE.Color(0) }, uMax: { value: 60 }, uBase: { value: 0.0016 }, uDust: { value: 0 }, uDustR: { value: new THREE.Vector2(6, 12) },
        gxAirMap: R3.GX.gxAirMap, gxShade: R3.GX.gxShade, gxAirB: R3.GX.gxAirB, gxAirK: R3.GX.gxAirK, gxCanopy: R3.GX.gxCanopy }),
      comp: null, compU: Object.assign(view(), { tScene: { value: null }, tAOt: { value: null }, tBloom: { value: null }, tRays: { value: null }, tVL: { value: null }, uVLK: { value: 0 }, uAOTexel: { value: new THREE.Vector2() }, uAOK: { value: 0.85 }, uBloomK: { value: 0.12 }, uRayK: { value: 0 }, uExp: { value: 1 }, uEbrio: { value: new THREE.Vector4(0, 0, 0, 0) }, gxGr: R3.GX.gxGr, gxTn: R3.GX.gxTn }),
    };
    M.up.blending = THREE.AdditiveBlending; M.up.transparent = true;
    quad = new THREE.Mesh(g, M.blur); quad.frustumCulled = false;
    P3.quality(R3.Q());
  };
  // (the shaders that depend on the quality: the samples of the shade, which passes the last one mixes)
  function shaders() {
    if (M.ao) M.ao.dispose(); if (M.comp) M.comp.dispose();
    M.ao = mk(AOFS, M.aoU, { NS: want.ao >= 2 ? 12 : 8 });
    if (M.vl) M.vl.dispose(); M.vl = want.vl ? mk(VLFS, M.vlU, { NS: want.vl >= 2 ? 24 : 16 }) : null;
    const d = {}; if (want.ao) d.AO = 1; if (want.bloom) d.BLOOM = 1; if (want.rays) d.RAYS = 1; if (want.vl) d.VL = 1; M.comp = mk(COMPFS(), M.compU, d);
    for (const [n, L] of [['oclusao', [M.ao, M.blur]], ['brilho', [M.pre, M.down, M.up]], ['raios', [M.rmask, M.rblur]], ['ar', [M.vl, M.vlb]]]) for (const m of L) if (m) m.userData.peca = n; // (whose each pass is: js/medidor.js)
  }
  // (the meter's switches: a pass left out, and given back by the quality it came from — js/medidor.js)
  const SEM = new Set(); const pede = q => ({ ao: SEM.has('oclusao') ? 0 : q.ao | 0, bloom: SEM.has('brilho') ? 0 : q.bloom | 0, rays: SEM.has('raios') ? 0 : q.rays | 0, vl: SEM.has('ar') ? 0 : q.vlight | 0 });
  P3.chaves = function () { for (const [n, titulo] of [['oclusao', 'sombra de contato'], ['brilho', 'brilho'], ['raios', 'raios do sol'], ['ar', 'luz no ar']]) G.Medidor.peca(n, { titulo, vale: () => !SEM.has(n), poe: k => { if (k) SEM.delete(n); else SEM.add(n); P3.quality(R3.Q()); } }); };
  P3.quality = function (q) {
    if (!M) return; const nw = pede(q);
    const changed = nw.ao !== want.ao || nw.bloom !== want.bloom || nw.rays !== want.rays || nw.vl !== want.vl; want = nw;
    P3.on = !P3.failed && (want.ao > 0 || want.bloom > 0);
    if (!P3.on) { free(); return; }
    if (changed || !M.comp) { shaders(); size = [0, 0]; }
    P3.resize();
  };
  function free() { for (const r of [rtS, rtA, rtB, ...BL, ...rtR, ...rtV]) if (r) r.dispose(); rtS = rtA = rtB = null; BL = []; rtR = []; rtV = []; size = [0, 0]; }
  P3.release = free; P3.chaves();
  P3.resize = function () {
    if (!P3.on || !ren) return; const v = ren.getDrawingBufferSize(new THREE.Vector2()); const w = Math.max(1, v.x | 0), h = Math.max(1, v.y | 0);
    if (w === size[0] && h === size[1] && rtS) return; free(); size = [w, h];
    const HF = THREE.HalfFloatType;
    rtS = new THREE.WebGLRenderTarget(w, h, { type: HF, samples: 4, depthBuffer: true, depthTexture: new THREE.DepthTexture(w, h, THREE.UnsignedIntType), minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
    if (want.ao) {
      // (the shade at half the picture's size, or the whole of it at the finest quality)
      const k = want.ao >= 2 ? 1 : 2; const aw = Math.max(1, Math.ceil(w / k)), ah = Math.max(1, Math.ceil(h / k));
      for (const n of ['A', 'B']) { const r = new THREE.WebGLRenderTarget(aw, ah, { type: HF, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); if (n === 'A') rtA = r; else rtB = r; }
    }
    if (want.bloom) { let bw = w, bh = h; for (let k = 0; k < NB; k++) { bw = Math.max(1, bw >> 1); bh = Math.max(1, bh >> 1); BL.push(new THREE.WebGLRenderTarget(bw, bh, { type: HF, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter })); } }
    if (want.vl) { const k = want.vl >= 2 ? 1 : 2; for (let q = 0; q < 2; q++) rtV.push(new THREE.WebGLRenderTarget(Math.max(1, w >> k), Math.max(1, h >> k), { type: HF, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter })); }
    if (want.rays) for (let k = 0; k < 2; k++) rtR.push(new THREE.WebGLRenderTarget(Math.max(1, w >> 2), Math.max(1, h >> 2), { type: HF, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }));
  };
  // (where the sun is on the screen, and how strong its shafts are: up, in front of the eye, low in the sky the most, none in the rain)
  function sunOnScreen(camera) {
    const sk = R3.skyU; if (!sk) return 0; const sd = sk.sunDir.value; const s = sd.y;
    if (!_sp) _sp = { v: new THREE.Vector3(), f: new THREE.Vector3() };
    camera.getWorldDirection(_sp.f); const facing = _sp.f.dot(sd); if (facing < 0.05) return 0;
    _sp.v.copy(camera.position).addScaledVector(sd, 500).project(camera); const u = (_sp.v.x + 1) / 2, v = (_sp.v.y + 1) / 2;
    const out = Math.max(Math.max(-u, u - 1), Math.max(-v, v - 1), 0);
    const w = G.S.weather || {}; const k = G.smooth(-0.02, 0.06, s) * (0.35 + 0.65 * (1 - G.smooth(0.12, 0.6, s))) * G.smooth(0.05, 0.45, facing) * (1 - G.smooth(0.05, 0.45, out)) * (1 - G.clamp(w.rain || 0, 0, 1));
    M.rmask.uniforms.uSun.value.set(u, v); M.rblur.uniforms.uSun.value.set(u, v);
    return k;
  }
  // (the light in the air: only with the sun up and casting its picture of the shadows; as strong as the key light — none at night,
  // little in the rain — and the sun's own colour)
  function vlOn(camera) {
    const sun = R3.sun; if (!sun || !sun.castShadow || !sun.shadow.map) return 0; const sk = R3.skyU; const sd = sk.sunDir.value; if (sd.y < 0.02) return 0;
    const w = G.S.weather || {}; const k = G.smooth(0.02, 0.1, sd.y) * (1 - G.clamp(w.rain || 0, 0, 1) * 0.8);
    const U = M.vlU; U.tShadow.value = sun.shadow.map.texture; U.uShadowM.value.copy(sun.shadow.matrix); U.uSunDir.value.copy(sd); U.uSunCol.value.copy(sun.color).multiplyScalar(sun.intensity);
    // (in a room the air holds its dust, the first metres of it: the sun through a window a beam one sees — the eye in an inside, G.Luz3D)
    const cp = camera.position; const inn = G.Luz3D && G.Luz3D.at ? G.Luz3D.at(cp.x, cp.y, cp.z) : null; const ar = G.Sala3D && G.Sala3D.ar ? G.Sala3D.ar(cp.x, cp.y, cp.z) : null; // (a great hall's air is deeper, and its shafts are its art: D-1203)
    U.uDust.value = ar ? 0.08 * ar : inn && inn.dentro > 0.5 ? 0.012 : 0; U.uDustR.value.set(ar ? 9 : 6, ar ? 20 : 12);
    return k * 0.32;
  }
  function pass(mat, target) { quad.material = mat; ren.setRenderTarget(target); ren.render(quad, qcam); P3.passes++; }
  // the frame through the passes (false: not on — the picture goes straight to the screen)
  P3.render = function (scene, camera) {
    if (!P3.on || !rtS) return false;
    const t0 = performance.now(); P3.passes = 0;
    const info = ren.info; info.autoReset = false; info.reset();
    const prevT = ren.getRenderTarget(); const ac = ren.autoClear;
    try {
      ren.setRenderTarget(rtS); ren.render(scene, camera); P3.sceneCalls = info.render.calls; P3.sceneTris = info.render.triangles;
      const pm = camera.projectionMatrix.elements; const proj = [pm[0], pm[5], pm[8], pm[9]];
      for (const U of [M.aoU, M.compU]) { U.tDepth.value = rtS.depthTexture; U.uProj.value.set(proj[0], proj[1], proj[2], proj[3]); U.uNF.value.set(camera.near, camera.far); }
      const exp = ren.toneMappingExposure;
      if (want.ao && rtA) {
        const aw = rtA.width, ah = rtA.height;
        M.aoU.uTexel.value.set(1 / aw, 1 / ah); M.aoU.uScale.value = proj[1] * ah * 0.5; M.aoU.uR.value = want.ao >= 2 ? 1.2 : 1.1; M.aoU.uFar.value = 110;
        pass(M.ao, rtA);
        M.blur.uniforms.tAO.value = rtA.texture; M.blur.uniforms.uDir.value.set(1 / aw, 0); pass(M.blur, rtB);
        M.blur.uniforms.tAO.value = rtB.texture; M.blur.uniforms.uDir.value.set(0, 1 / ah); pass(M.blur, rtA);
        M.compU.tAOt.value = rtA.texture; M.compU.uAOTexel.value.set(1 / aw, 1 / ah);
      }
      if (want.bloom && BL.length) {
        M.pre.uniforms.tSrc.value = rtS.texture; M.pre.uniforms.uTexel.value.set(0.5 / size[0], 0.5 / size[1]); M.pre.uniforms.uExp.value = exp; pass(M.pre, BL[0]);
        for (let k = 1; k < BL.length; k++) { M.down.uniforms.tSrc.value = BL[k - 1].texture; M.down.uniforms.uTexel.value.set(1 / BL[k - 1].width, 1 / BL[k - 1].height); pass(M.down, BL[k]); }
        ren.autoClear = false;
        for (let k = BL.length - 1; k > 0; k--) { M.up.uniforms.tSrc.value = BL[k].texture; M.up.uniforms.uTexel.value.set(1 / BL[k].width, 1 / BL[k].height); M.up.uniforms.uK.value = 0.85; pass(M.up, BL[k - 1]); }
        ren.autoClear = ac;
        M.compU.tBloom.value = BL[0].texture;
      }
      if (want.rays && rtR.length) {
        const k = sunOnScreen(camera); M.compU.uRayK.value = k * 0.55;
        if (k > 0.01) {
          M.rmask.uniforms.tScene.value = rtS.texture; M.rmask.uniforms.tDepth.value = rtS.depthTexture; M.rmask.uniforms.uAsp.value = size[0] / Math.max(1, size[1]); pass(M.rmask, rtR[0]);
          M.rblur.uniforms.tSrc.value = rtR[0].texture; M.rblur.uniforms.uLen.value = 0.55; pass(M.rblur, rtR[1]);
          M.rblur.uniforms.tSrc.value = rtR[1].texture; M.rblur.uniforms.uLen.value = 0.22; pass(M.rblur, rtR[0]);
        }
        M.compU.tRays.value = rtR[0].texture;
      }
      if (want.vl && rtV.length && M.vl) {
        const k = vlOn(camera); M.compU.uVLK.value = k;
        if (k > 0.001) {
          const U = M.vlU; U.tDepth.value = rtS.depthTexture; U.uProj.value.set(proj[0], proj[1], proj[2], proj[3]); U.uNF.value.set(camera.near, camera.far); U.uCamW.value.copy(camera.matrixWorld);
          pass(M.vl, rtV[0]);
          M.vlb.uniforms.tSrc.value = rtV[0].texture; M.vlb.uniforms.uTexel.value.set(1 / rtV[0].width, 1 / rtV[0].height); pass(M.vlb, rtV[1]);
          M.compU.tVL.value = rtV[1].texture;
        }
      }
      M.compU.tScene.value = rtS.texture; M.compU.uExp.value = exp;
      { const e = G.EbrioCorpo ? G.EbrioCorpo.vista() : null; M.compU.uEbrio.value.set(e ? e[0] : 0, e ? e[1] : 0, e ? e[2] : 0, e ? e[3] : 0); } // (the drink in the eyes: T2)
      pass(M.comp, prevT);
    } finally { ren.autoClear = ac; info.autoReset = true; ren.setRenderTarget(prevT); }
    P3.ms = performance.now() - t0;
    return true;
  };
  // (for the verifier: the passes and their pictures as the quality wants them, and nothing that is not a number)
  P3.check = function () {
    const out = []; if (!M || P3.failed) return out; const q = pede(R3.Q());
    if (P3.on !== (q.ao > 0 || q.bloom > 0)) out.push(`pós-processamento ${P3.on ? 'ligado' : 'desligado'} numa qualidade que ${P3.on ? 'não' : ''} o pede`);
    if (P3.on && rtS) { const v = ren.getDrawingBufferSize(new THREE.Vector2()); if (rtS.width !== v.x || rtS.height !== v.y) out.push(`imagem do pós ${rtS.width}×${rtS.height}, a tela ${v.x}×${v.y}`); if (want.ao && !rtA) out.push('sombra de contato sem imagem'); if (want.bloom && BL.length !== NB) out.push(`brilho com ${BL.length} degraus`); if (want.rays && rtR.length !== 2) out.push(`raios de sol com ${rtR.length} imagens`); if (want.vl && rtV.length !== 2) out.push(`a luz no ar com ${rtV.length} imagens`); }
    for (const k of ['uExp', 'uAOK', 'uBloomK', 'uRayK', 'uVLK']) if (!Number.isFinite(M.compU[k].value)) out.push(`pós: ${k} não é número`);
    return out;
  };
  // (what it holds: for the measures)
  P3.info = () => ({ on: P3.on, failed: P3.failed, ao: want.ao, bloom: want.bloom, rays: want.rays, rayK: +M.compU.uRayK.value.toFixed(2), vl: want.vl, vlK: +M.compU.uVLK.value.toFixed(3), size: size.slice(), targets: [rtS, rtA, rtB, ...BL, ...rtR, ...rtV].filter(Boolean).length, passes: P3.passes, sceneCalls: P3.sceneCalls || 0, ms: +P3.ms.toFixed(1) });
})(window.G);
