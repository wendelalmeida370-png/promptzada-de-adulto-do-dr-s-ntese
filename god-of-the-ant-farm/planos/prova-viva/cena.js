'use strict';
// What is drawn: the ship first, then the sea (which the lid of the hull keeps out of her, by the stencil), then the sky behind them, the bolt, the spray, the
// rain, all in one scene and one render (a phone's card pays for each: it would write and read back its whole many-sampled picture); then the film. Every material reads the same mirror of the sky.
(function (X) {
  const THREE = window.THREE, Pass = X.Pass, V3 = THREE.Vector3, V4 = THREE.Vector4;
  const CAMERA = 'uniform mat4 projectionMatrix, viewMatrix; uniform vec3 cam;\n';
  const CUNHA = 16; // (sectors in one wedge of the sea)
  const RAIO = 'uniform vec4 raio; const vec3 RC = vec3(0.70, 0.80, 1.0);\n'; // (the bolt as a lamp: its place, its strength here and now)

  // ---- the sea ----
  function marMat(C, fino, U) {
    const k = [1, .8, .45, .3], C2 = Math.min(C, 3);
    return X.material({ name: 'o mar ' + C + fino, side: THREE.DoubleSide, stencilWrite: true, stencilRef: 1, stencilFunc: THREE.NotEqualStencilFunc, uniforms: U, vertexShader: `in vec3 position; ${CAMERA} uniform sampler2D mD[${C}]; uniform float mL[${C}]; uniform float mN, giro, setor, raioR; uniform sampler2D sombra; uniform vec2 sombraD; uniform mat4 aoNavio; out vec3 w; out vec2 q; out vec2 xs;
${X.BOCA}
void main() {
  float a = giro + (float(gl_InstanceID * ${CUNHA}) + position.x) * setor, R = position.y, esp = R * max(position.z, setor); vec2 p = cam.xz + vec2(cos(a), sin(a)) * R; q = p; vec3 D = vec3(0.0);
${[...Array(C2)].map((_, c) => `  D += textureLod(mD[${c}], p / mL[${c}] + 0.5 / mN, log2(max(1.0, esp * mN / mL[${c}]))).xyz;`).join('\n')}
  w = vec3(p.x, 0.0, p.y) + D; xs.y = D.y; if (R < 40.0) { vec3 l = (aoNavio * vec4(w, 1.0)).xyz; if (abs(l.x) < 11.0 && abs(l.z) < boca(l.x) * 0.98 + 0.02) w.y -= max(0.0, l.y + 0.45); }
  w.y -= R * R / 12720000.0; xs.x = textureLod(sombra, clamp((w.xz - cam.xz + sombraD) / 28000.0 + 0.5, 0.01, 0.99), 0.0).r; gl_Position = projectionMatrix * viewMatrix * vec4(w, 1.0);
}`, fragmentShader: `in vec3 w; in vec2 q; in vec2 xs; out vec4 o; uniform sampler2D mS[${C}], renda; uniform float mL[${C}]; uniform float mN, Hs, nevoa, rumoV, estria, fumo; uniform vec3 cam, solDir, luzSol, corpo; ${RAIO} ${X.LUZ}
void main() {
  vec3 v = cam - w; float dist = length(v); v /= dist; vec2 dx = dFdx(q), dy = dFdy(q); float px = sqrt(max(1e-8, length(dx) * length(dy))), var = 2e-4, esp = 0.0; vec2 sl = vec2(0.0); vec4 t;
  vec2 vd = vec2(cos(rumoV), sin(rumoV)), qv = vec2(dot(q, vd), dot(q, vec2(-vd.y, vd.x))); vec4 rj = texture(renda, vec2(qv.x / 150.0, qv.y / 97.0) + 0.13); float lufa = mix(0.62, 1.38, smoothstep(0.28, 0.78, rj.a));
${[...Array(C)].map((_, c) => `  t = texture(mS[${c}], q / mL[${c}] + 0.5 / mN); ${c >= 2 ? 't.xy *= lufa; t.w *= lufa * lufa; ' : ''}sl += t.xy; var += max(0.0, t.w - dot(t.xy, t.xy)) * 0.5; esp += t.z * ${k[c].toFixed(2)};`).join('\n')}
  vec3 n = normalize(vec3(-sl.x, 1.0, -sl.y)); float nv0 = dot(n, v); if (nv0 < 0.02) n = normalize(n + v * (0.03 - nv0)); float nl = clamp(dot(n, v), 0.0, 1.0), a2 = clamp(var, 1.5e-4, 0.12), rg = sqrt(a2);
  float F = 0.02 + 0.98 * pow(1.0 - nl, 5.0 * exp(-2.69 * rg)) / (1.0 + 22.7 * pow(rg, 1.5)); vec3 r = reflect(-v, n); r.y = abs(r.y); vec3 cR = espelho(r, clamp(log2(rg * 40.0 + 0.6), 0.0, 5.0));
  vec3 h = normalize(v + solDir), sol = luzSol * xs.x; float ns = max(0.0, dot(n, solDir)), vh = max(0.0, dot(v, h)), Fs = 0.02 + 0.98 * pow(1.0 - vh, 5.0), vis = 1.0 / (4.0 * max(0.08, mix(nl, 1.0, 0.15)) * max(0.12, ns)); vec3 sp = sol * (min(60.0, lobo(max(0.0, dot(n, h)), a2 * 1.4 + 3e-5) * vis) * Fs * ns);
  // the body of the water: what comes back from below, and the light behind a crest
  float cr = clamp(xs.y / max(0.3, Hs * 0.5), 0.0, 1.6), sss = 2.4 * cr * pow(max(0.0, dot(solDir, -v)), 4.0) * pow(0.5 - 0.5 * dot(solDir, n), 2.0) + 0.25 * nl * nl; vec3 irr = doCeu(n), hz = espelho(vec3(-v.x, 0.02, -v.z), 3.0);
  vec3 c = corpo * (irr * (0.32 + 0.3 * cr) + sol * max(0.0, solDir.y)) + corpo * vec3(1.1, 1.5, 1.15) * sol * sss + corpo * 5.5 * hz * cr * cr * pow(1.0 - nl, 1.3) * (0.35 + 0.65 * clamp(0.5 + dot(n, v) * 0.8, 0.0, 1.0)); vec3 col = mix(c, cR, F) + sp;
  // the foam: where the crests fold, broken by its own lace; in a gale, streaks down the wind
  vec2 ql = mix(q, vec2(qv.x * 0.22, qv.y), estria * 0.35); vec4 e1 = texture(renda, ql / 11.0), e2 = texture(renda, ql / 3.7 + 0.31); float ma = ${fino ? 'texture(renda, vec2(qv.x / 46.0, qv.y / 30.0) + 0.13).b' : 'rj.b'}, bo = ${fino ? 'texture(renda, ql / 1.3 + 0.7).g' : 'e2.g'};
  float nova = smoothstep(0.15, 0.6, esp), cob = clamp(esp, 0.0, 1.25) * mix(0.55, 1.1, rj.a) * mix(0.72, 1.1, nova) + estria * smoothstep(0.62, 0.95, ma) * smoothstep(0.35, 0.7, rj.a) * 0.42, rn = e1.r * 0.48 + e2.r * 0.32 + bo * 0.20, li = 0.82 - 0.46 * min(cob, 1.0), jn = 0.07 + clamp(px * 0.25, 0.0, 0.35), fo = smoothstep(li, li + jn, rn) * smoothstep(0.02, 0.14, cob) * mix(0.55, 1.0, smoothstep(li, li + 0.34, rn));
  // (foam has a body: its threads stand in the light, what lies between them and down in the hollows is in the shade; thin on a crest, the sun comes through it)
  float gr = smoothstep(li, li + 0.42, rn), alto = clamp(0.5 + xs.y / max(0.6, Hs), 0.0, 1.0); vec3 fc = (irr * (0.35 + 1.5 * gr) * mix(0.45, 1.15, alto) + sol * ((max(0.0, dot(n, solDir)) * 1.5 + 0.02) * (0.35 + 0.9 * gr) + 0.8 * cr * pow(max(0.0, dot(solDir, -v)), 6.0) * (1.0 - 0.6 * gr))) / 3.14159;
  if (raio.w > 0.0) { vec3 L = normalize(raio.xyz - w), hr = normalize(L + v), e = RC * raio.w; col += e * (min(9.0, lobo(max(0.0, dot(n, hr)), a2 + 0.01) * 0.25) * (0.02 + 0.98 * pow(1.0 - max(0.0, dot(v, hr)), 5.0)) + corpo * (0.10 + 0.35 * max(0.0, dot(n, L)))); fc += e * 0.12 * (max(0.0, dot(n, L)) * 0.9 + 0.1) * (0.4 + 0.8 * gr); }
  col = mix(col, fc, fo * mix(0.45, 0.92, nova)); 
  // the sea smoke: in a gale the wind tears the crests into a low mist that runs in streaks
  float br = fumo * dist / 900.0 * smoothstep(0.30, 0.72, ma * 0.6 + rj.a * 0.5) * (0.45 + 0.55 * cr); o = vec4(mix(col, hz, 1.0 - exp(-dist / nevoa - min(br * 0.7, 0.8))), 1.0);
}` });
  }
  function marGeo(aneis) { const P = [], I = [], R = [], R0 = .3, R1 = 45000; for (let i = 0; i <= aneis; i++) { const t = i / aneis; R.push(R0 * Math.exp(Math.log(R1 / R0) * (.80 * t + .20 * t * t * t))); } for (let i = 0; i <= aneis; i++) for (let j = 0; j <= CUNHA; j++) P.push(j, R[i], (i < aneis ? R[i + 1] - R[i] : R[i] - R[i - 1]) / R[i]);
    for (let i = 0; i < aneis; i++) for (let j = 0; j < CUNHA; j++) { const a = i * (CUNHA + 1) + j, b = a + CUNHA + 1; I.push(a, a + 1, b, b, a + 1, b + 1); } const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.instanceCount = 1; return g; }

  // ---- the ship ----
  const BALANCA = `uniform float tempo, forca; uniform mat4 modelMatrix;
vec3 solta(vec3 p, vec4 k) { if (k.z > -8.0 || k.z < -12.5) return p; float s = sin(tempo * 7.3 + p.x * 0.8 + p.y * 0.5) * 0.6 + sin(tempo * 12.7 + p.y * 1.3 + p.z * 0.9) * 0.4; if (k.z > -11.0) return p + vec3(-0.5, 0.0, 0.4) * (k.w * forca * (0.05 + 0.035 * s));
  float o = sin(tempo * 9.1 - k.y * 2.6 + p.z * 1.1) * 0.6 + sin(tempo * 14.3 - k.y * 3.9 - p.z * 1.9) * 0.4; return p + vec3(-0.30 * forca + 0.26 * o * forca, 0.10 * o * forca, 0.05 * o) * k.w; }
`;
  function navioMat(fino, U) {
    return X.material({ name: 'o navio ' + fino, side: THREE.DoubleSide, uniforms: U, vertexShader: `in vec3 position, normal, cor; in vec4 veio; ${CAMERA} ${BALANCA} out vec3 w, n, c, lo; out vec4 k; void main() { vec4 p = modelMatrix * vec4(solta(position, veio), 1.0); w = p.xyz; n = mat3(modelMatrix) * normal; c = cor; k = veio; lo = position; gl_Position = projectionMatrix * viewMatrix * p; }`,
      fragmentShader: `in vec3 w, n, c, lo; in vec4 k; out vec4 o; uniform sampler2D renda; uniform vec3 cam, solDir, luzSol; uniform float chuva, tempo; ${RAIO} ${X.LUZ}
void main() {
  vec3 v = normalize(cam - w); bool ferro = k.z < -4.0 && k.z > -6.0, corda = k.z < -8.0 && k.z > -11.0, pano = k.z < -11.0; vec3 N = normalize(n); if (pano) { vec3 fg = texture(renda, vec2(k.x * 0.055, k.y * 0.13)).rga - 0.5; N = normalize(N + vec3(0.0, fg.z * 0.9, (fg.z + fg.x * 0.35) * 1.3) * clamp(0.35 + k.y * 0.4, 0.0, 1.0)); } if (dot(N, v) < 0.0) N = -N;
  // the wood: long fibres, each board its own; the wet in the low places
  vec4 f1 = texture(renda, vec2(k.x * 0.045, k.y * 1.15) + vec2(k.z * 0.37, k.z * 0.13)), f2 = texture(renda, vec2(k.x * 0.19, k.y * 3.7) + vec2(k.z * 0.71, k.z * 0.29)); float f3 = texture(renda, lo.xz * 0.21 + lo.y * 0.13).a, fi = clamp((f1.a - 0.28) * 1.5, 0.0, 1.0) * 0.55 + clamp((f2.a - 0.28) * 1.5, 0.0, 1.0) * 0.45; vec3 al = c;
  if (corda) { float tr = sin(k.x * 160.0 + k.y * 60.0); al *= 0.75 + 0.35 * tr; } else if (pano) al *= (0.55 + 0.75 * f3) * mix(0.75, 1.15, fi) * mix(1.0, 0.72, clamp(k.y * 0.3, 0.0, 1.0)); else if (!ferro) { al *= mix(0.5, 1.45, fi) * mix(0.75, 1.2, f3); N = normalize(N + vec3(f2.a - 0.5, f1.a - 0.5, f3 - 0.5) * 0.22); }
  float mo = ferro ? 0.3 : pano ? 0.25 : clamp(k.w * (0.5 + 1.0 * smoothstep(0.38, 0.62, f3)) * mix(0.55, 1.0, chuva), 0.0, 1.0); if (corda) mo = 0.4;
${fino ? `  // the drops: rings that open on the wet boards
  if (chuva > 0.0 && n.y > 0.7 && lo.y < 0.6) { vec2 g = lo.xz * 7.0; float ti = tempo * 2.1; for (int i = 0; i < 2; i++) { vec2 e = g + float(i) * vec2(3.7, 1.9), id = floor(e); float s = fract(sin(dot(id, vec2(127.1, 311.7)) + float(i) * 7.7) * 43758.545), a = fract(ti + s), ci = floor(ti + s); vec2 ce = fract(sin(vec2(dot(id, vec2(269.5, 183.3)) + ci, dot(id, vec2(113.5, 271.9)) + ci * 1.7)) * 43758.545) * 0.5 + 0.25, d = fract(e) - ce; float l = length(d), on = sin((l - a * 0.42) * 55.0) * exp(-abs(l - a * 0.42) * 26.0) * (1.0 - a) * chuva; N = normalize(N + vec3(d.x, 0.0, d.y) / max(l, 0.02) * on * 0.45 * mo); } }` : ''}
  al *= mix(1.0, 0.55, mo); float rg = ferro ? 0.34 : pano ? 0.8 : mix(0.62, 0.17, mo), a2 = max(rg * rg * rg * rg, 4e-4);
  // (inside the hull the sky is what the rail lets in)
  float ao = lo.y < 1.2 ? mix(0.48, 1.0, clamp((lo.y + 0.35) / 1.6, 0.0, 1.0)) : 1.0; if (lo.y < 0.6 && n.y > 0.7) ao = max(ao, 0.62); vec3 irr = doCeu(N) * ao; if (pano) irr = irr * 0.6 + doCeu(-N) * 0.4; float nl = max(0.02, dot(N, v)), F0 = ferro ? 0.5 : 0.04, F = F0 + (1.0 - F0) * pow(1.0 - nl, 5.0) * (1.0 - rg * 0.7); vec3 r = reflect(-v, N); float ab = smoothstep(-0.35, 0.05, r.y);
  vec3 col = al * irr / 3.14159 + espelho(r, clamp(log2(rg * rg * 60.0 + 0.6), 0.0, 5.0)) * mix(0.10, 1.0, ab) * F * mix(ao, 1.0, 0.2) * (ferro ? c * 6.0 : vec3(1.0)), h = normalize(v + solDir); float ns = max(0.0, dot(N, solDir)); col += luzSol * ((0.35 * ns + (pano ? 0.12 * max(0.0, -dot(N, solDir)) : 0.0)) * ao) * (al / 3.14159 + min(12.0, lobo(max(0.0, dot(N, h)), a2)) * 0.25 * F);
  if (raio.w > 0.0) { vec3 L = normalize(raio.xyz - w), hr = normalize(L + v), e = RC * (raio.w * mix(0.35, 1.0, ao)); col += e * (al * 0.16 * (0.6 + 0.4 * N.y)); col += e * max(0.0, dot(N, L)) * (al / 3.14159 * 1.9 + min(16.0, lobo(max(0.0, dot(N, hr)), a2)) * 0.25 * (F0 + (1.0 - F0) * pow(1.0 - max(0.0, dot(v, hr)), 5.0))); }
  o = vec4(col, 1.0);
}` });
  }

  // ---- what flies: the crests' smoke, the bow's splash, the rain. One table of chances for the three ----
  const PLUMA = `in vec2 u; in float k, sd; in vec3 lu; out vec4 o; uniform sampler2D renda; void main() { float r2 = dot(u, u); if (r2 > 1.0) discard; if (sd < 0.0) { float b = (1.0 - r2) * k; o = vec4(lu * b * 1.4, b); return; } float f = textureLod(renda, u * vec2(0.11, 0.10) + vec2(sd, sd * 0.37), 1.0).a, g = textureLod(renda, u * vec2(0.55, 0.42) + vec2(sd * 0.7, sd * 0.13), 0.0).a; float a = smoothstep(0.42, 0.74, f * 0.55 + g * 0.6 - r2 * 0.30) * (1.0 - r2) * k; o = vec4(lu * a, a); }`;
  const DEITA = 'vec3 dv = normalize(c - cam), ax = vw - dv * dot(vw, dv); ax = normalize(ax + vec3(0.0, 1e-3, 0.0)); vec3 ay = normalize(cross(ax, dv)); if (ay.y < 0.0) ay = -ay;';
  function borrifoMat(U) { return X.material({ name: 'o borrifo', side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: U, fragmentShader: PLUMA,
    vertexShader: `in vec3 position; in vec4 gota; ${CAMERA} ${RAIO} ${X.LUZ} uniform vec3 vw; uniform float tempo, fumo, mN; uniform sampler2D mD[2]; uniform float mL[2]; out vec2 u; out float k, sd; out vec3 lu;
void main() {
  float vida = fract(tempo / 1.6 + gota.w), ci = floor(tempo / 1.6 + gota.w); vec2 s = fract(gota.xz + ci * vec2(0.618, 0.382)), B = vec2(gota.y < 0.45 ? 90.0 : 320.0), p = mod(s * B - cam.xz, B) - B * 0.5 + cam.xz; vec4 a = textureLod(mD[0], p / mL[0] + 0.5 / mN, 0.0), b = textureLod(mD[1], p / mL[1] + 0.5 / mN, 0.0);
  float f = a.w + b.w * 0.8 - 0.22 - gota.y * 0.2; u = position.xy; k = 0.0; sd = gota.w * 17.3; lu = vec3(0.0); if (f <= 0.0 || fumo <= 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vec3 c = vec3(p.x + a.x + b.x, a.y + b.y, p.y + a.z + b.z) + vw * (vida * 0.75) + vec3(0.0, 0.15 + 1.5 * vida * (1.0 - 0.5 * vida), 0.0); float R = length(c - cam); ${DEITA}
  float sz = (0.5 + 1.3 * gota.y) * (0.6 + 1.9 * vida) * (1.0 + R / 160.0); c += ax * position.x * sz * 2.4 + ay * position.y * sz * 0.7; k = clamp(f * 2.6, 0.0, 1.0) * smoothstep(5.0, 16.0, R) * smoothstep(0.0, 0.12, vida) * (1.0 - vida) * 1.25 * fumo; lu = espelho(vec3(dv.x, 0.10, dv.z), 3.0) * 0.7 + doCeu(vec3(0.0, 1.0, 0.0)) * 0.16 + RC * raio.w * 0.04; gl_Position = projectionMatrix * viewMatrix * vec4(c, 1.0);
}` }); }
  function jatoMat(U) { return X.material({ name: 'o jato da proa', side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: U, fragmentShader: PLUMA,
    vertexShader: `in vec3 position; in vec4 gota; ${CAMERA} ${RAIO} ${X.LUZ} uniform vec3 vw; uniform vec4 jato[3], jatoK[3]; out vec2 u; out float k, sd; out vec3 lu;
void main() {
  int j = gl_InstanceID % 3; vec4 b = jato[j], q = jatoK[j]; float t = b.w - gota.y * 0.34, m = gota.w; u = position.xy; k = 0.0; sd = m * 17.3; lu = vec3(0.0); if (t <= 0.0 || t > 2.6 || q.x <= 0.0) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  float lado = gota.x < 0.5 ? -1.0 : 1.0, ab = fract(gota.x * 2.0), kd = mix(0.7, 2.4, m); vec3 v0 = vec3(2.5 - 3.0 * ab, (4.5 + 11.0 * gota.z * gota.z + 3.0 * (1.0 - ab)) * (0.6 + 0.4 * q.x), lado * (0.8 + 5.5 * ab)) * (0.6 + 0.5 * q.x), vt = vw * 0.62 + vec3(0.0, -9.8 / kd * 0.55, 0.0); float e = (1.0 - exp(-kd * t)) / kd;
  vec3 c = b.xyz + vec3(-2.6 * gota.y, 0.0, lado * (0.35 + gota.y * 1.0)) + vt * t + (v0 - vt) * e; float R = length(c - cam); ${DEITA} bool pingo = m < 0.72; float sz = pingo ? max(0.006 + 0.016 * gota.z * gota.z, R * 0.0012) : (0.10 + 0.42 * m * fract(m * 13.0)) * (0.7 + 2.2 * t); c += ax * position.x * sz * (pingo ? 2.2 : 1.7) + ay * position.y * sz; if (pingo) sd = -1.0;
  k = q.x * smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(0.9, 2.5, t)) * smoothstep(0.5, 2.2, R) * (pingo ? 1.0 : 0.42); lu = espelho(vec3(dv.x, 0.12, dv.z), 3.0) * 0.8 + doCeu(vec3(0.0, 1.0, 0.0)) * 0.18 + RC * raio.w * 0.05; lu *= 0.55 + 0.9 * fract(m * 41.0); gl_Position = projectionMatrix * viewMatrix * vec4(c, 1.0);
}` }); }
  function chuvaMat(U) { return X.material({ name: 'a chuva', side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: U,
    vertexShader: `in vec3 position; in vec4 gota; ${CAMERA} ${RAIO} ${X.LUZ} uniform vec3 vc, camV, andouC; uniform float px, chuva; out float u, k; out vec3 lu;
void main() { vec3 B = gota.w < 0.5 ? vec3(9.0, 8.0, 9.0) : vec3(30.0, 22.0, 30.0), p = mod(gota.xyz * B + andouC * (0.85 + 0.3 * gota.w) - cam, B) - B * 0.5 + cam, d = (vc - camV) * (1.0 / 40.0) * (0.7 + 0.6 * gota.w); float R = length(p - cam); vec3 a = p + d * position.y, e = normalize(cross(normalize(d), normalize(a - cam))); float w0 = 0.0013, l = max(w0, px * R * 0.6);
  k = chuva * min(1.0, w0 / l * 3.4) * smoothstep(0.7, 1.8, R) * (1.0 - smoothstep(0.32, 0.5, R / B.x)) * 0.5; u = position.x; vec3 dv = normalize(a - cam); lu = espelho(vec3(dv.x, max(dv.y, 0.05), dv.z), 3.0) * 1.5; lu /= 1.0 + 2.5 * max(lu.r, max(lu.g, lu.b)); lu += doCeu(vec3(0.0, 1.0, 0.0)) * 0.30 + RC * raio.w * 0.10; gl_Position = projectionMatrix * viewMatrix * vec4(a + e * position.x * l, 1.0); }`,
    fragmentShader: 'in float u, k; in vec3 lu; out vec4 o; void main() { float a = k * max(0.0, 1.0 - u * u); o = vec4(lu * a, a * 0.5); }' }); }
  const quadro = (y0) => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, y0, 0, 1, y0, 0, -1, 1, 0, 1, 1, 0], 3)); g.setIndex([0, 1, 2, 2, 1, 3]); g.setAttribute('gota', X.acaso); g.instanceCount = 1; return g; };

  // ---- the film ----
  const DESCE = 'uniform sampler2D a; uniform vec2 px; uniform float prim; out vec4 o; vec3 L(vec2 u) { vec3 c = min(textureLod(a, u, 0.0).rgb, vec3(300.0)); return prim > 0.5 ? c / (1.0 + max(c.r, max(c.g, c.b)) * 0.02) : c; }\nvoid main() { vec2 u = gl_FragCoord.xy * px; vec2 h = px * 0.25; o = vec4(L(u) * 0.2 + (L(u + h * vec2(1.6, 0.6)) + L(u + h * vec2(-0.6, 1.6)) + L(u + h * vec2(-1.6, -0.6)) + L(u + h * vec2(0.6, -1.6))) * 0.2, 1.0); }';
  const FILME = `uniform sampler2D a, b0, b1, b2, b3; uniform vec2 px; uniform float ex, bl, grao, preto; uniform vec3 tom; out vec4 o;
vec3 aces(vec3 v) { v = mat3(0.59719, 0.07600, 0.02840, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777) * v; vec3 p = v * (v + 0.0245786) - 0.000090537, q = v * (0.983729 * v + 0.4329510) + 0.238081; return clamp(mat3(1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602) * (p / q), 0.0, 1.0); }
void main() { vec2 u = gl_FragCoord.xy * px; vec3 c = min(textureLod(a, u, 0.0).rgb, vec3(300.0)), g = textureLod(b0, u, 0.0).rgb * 0.34 + textureLod(b1, u, 0.0).rgb * 0.28 + textureLod(b2, u, 0.0).rgb * 0.22 + textureLod(b3, u, 0.0).rgb * 0.16; c = mix(c, g, bl); vec2 e = u - 0.5; c *= ex * (1.0 - dot(e, e) * 0.55) * tom; c = pow(aces(c * 1.6), vec3(0.4545));
  float r = fract(52.9829189 * fract(dot(gl_FragCoord.xy + grao, vec2(0.06711056, 0.00583715)))) - 0.5; o = vec4(max(c * preto + r * (0.018 * (1.0 - c) + 0.004) * preto, 0.0), 1.0); }`;

  X.Cena = class {
    constructor(r) {
      this.r = r; const nul = () => ({ value: null }); this.cam = new THREE.PerspectiveCamera(60, 1, .08, 120000); this.cam.matrixAutoUpdate = false;
      const U = this.U = Object.assign({}, X.uVivo, { mD: { value: [] }, mS: { value: [] }, mL: { value: [] }, mN: { value: 128 }, cam: { value: new V3() }, renda: nul(), sombra: nul(), sombraD: { value: new THREE.Vector2() }, giro: { value: 0 }, setor: { value: .01 }, aoNavio: { value: new THREE.Matrix4() }, solDir: { value: new V3(1, 0, 0) }, luzSol: { value: new V3() }, corpo: { value: new V3() }, Hs: { value: 1 }, nevoa: { value: 1e4 }, rumoV: { value: X.RUMO }, estria: { value: 0 }, raio: { value: new V4() }, tempo: { value: 0 }, forca: { value: 0 }, chuva: { value: 0 }, vw: { value: new V3(-1, 0, 0) }, fumo: { value: 0 }, jato: { value: [0, 1, 2].map(() => new V4(0, 0, 0, 99)) }, jatoK: { value: [0, 1, 2].map(() => new V4()) }, vc: { value: new V3() }, camV: { value: new V3() }, andouC: { value: new V3() }, px: { value: .001 }, iPV: { value: new THREE.Matrix4() }, brilho: { value: 0 }, ramos: { value: 1 }, fio: { value: 1 } });
      // (what is drawn when: the sky is last of the solid things, or the sea would be shaded under the ship and the sky under both)
      const M = 9000, a = new Float32Array(M * 4), rd = X.semente(991); for (let i = 0; i < a.length; i++) a[i] = rd(); X.acaso = new THREE.InstancedBufferAttribute(a, 4);
      this.tudo = new THREE.Scene(); const so = (g, m) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; this.tudo.add(o); return { o, s: o }; };
      this.forma = X.navio(); this.mats = {}; this.navio = so(this.forma.g, null); this.navio.o.matrixAutoUpdate = false;
      this.tampa = so(this.forma.tampa, X.material({ name: 'a tampa', side: THREE.DoubleSide, colorWrite: false, depthWrite: false, stencilWrite: true, stencilRef: 1, stencilZPass: THREE.ReplaceStencilOp, uniforms: U, vertexShader: 'in vec3 position; uniform mat4 projectionMatrix, viewMatrix, modelMatrix; void main() { gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0); }', fragmentShader: 'out vec4 o; void main() { o = vec4(0.0); }' })); this.tampa.o.matrixAutoUpdate = false;
      this.mar = so(new THREE.BufferGeometry(), null); this.borrifo = so(quadro(-1), borrifoMat(U)); this.jato = so(quadro(-1), jatoMat(U)); this.chuva = so(quadro(0), chuvaMat(U));
      this.ceu = so(X.geoTri, X.material({ name: 'o céu', depthWrite: false, uniforms: U, vertexShader: 'in vec3 position; uniform mat4 iPV; uniform vec3 cam; out vec3 d; void main() { vec4 a = iPV * vec4(position.xy, 1.0, 1.0); d = a.xyz / a.w - cam; gl_Position = vec4(position.xy, 1.0, 1.0); }', fragmentShader: `in vec3 d; out vec4 o; uniform vec3 solDir, luzSol; ${X.OLHA}\nvoid main() { vec3 e = normalize(d); vec4 c = ceuVivo(vec3(e.x, max(e.y, 0.0), e.z)); float a = acos(clamp(dot(e, solDir), -1.0, 1.0)); o = vec4(c.rgb + luzSol * (smoothstep(0.0062, 0.0050, a) * 60.0 + exp(-a * 60.0) * 0.35) * c.a * c.a, 1.0); }` }));
      const gr = this.gRaio = new THREE.BufferGeometry(), MR = 4096; gr.setAttribute('position', new THREE.BufferAttribute(new Float32Array(MR * 12), 3)); gr.setAttribute('outro', new THREE.BufferAttribute(new Float32Array(MR * 12), 3)); gr.setAttribute('dado', new THREE.BufferAttribute(new Float32Array(MR * 12), 3)); { const I = []; for (let i = 0; i < MR; i++) I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3); gr.setIndex(I); } gr.setDrawRange(0, 0);
      this.raio = so(gr, X.material({ name: 'o raio', side: THREE.DoubleSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: U, vertexShader: `in vec3 position, outro, dado; ${CAMERA} uniform float px, brilho, fio, ramos; out float k; out float s; void main() { vec3 d = normalize(outro - position) * sign(dado.z), e = normalize(cross(d, normalize(position - cam))); float R = length(position - cam); s = dado.x; k = dado.y * brilho * (abs(dado.z) > 1.5 ? 1.0 : ramos); gl_Position = projectionMatrix * viewMatrix * vec4(position + e * dado.x * px * R * fio * (0.55 + 1.5 * dado.y), 1.0); }`, fragmentShader: 'in float k; in float s; out vec4 o; void main() { o = vec4(vec3(0.75, 0.84, 1.0) * k * max(0.0, 1.0 - s * s * 0.8), 1.0); }' }));
      [this.navio, this.tampa, this.mar, this.ceu, this.raio, this.borrifo, this.jato, this.chuva].forEach((q, i) => { q.o.renderOrder = i; });
      this.desce = new Pass('o brilho', DESCE, { a: nul(), px: { value: new THREE.Vector2() }, prim: { value: 1 } }); this.filme = new Pass('o filme', FILME, { a: nul(), b0: nul(), b1: nul(), b2: nul(), b3: nul(), px: { value: new THREE.Vector2() }, ex: { value: 1 }, bl: { value: .085 }, grao: { value: 0 }, preto: { value: 1 }, tom: { value: new V3(1, 1, 1) } }); this.b = [];
    }
    // the materials that change with the level (made once each)
    par(n) { const k = n.C + '' + n.fino; return this.mats[k] || (this.mats[k] = { mar: marMat(n.C, n.fino, this.U), navio: navioMat(n.fino, this.U) }); }
    usa(n) { const m = this.par(n); this.mar.o.material = m.mar; this.navio.o.material = m.navio; }
    malha(n) { this.mar.o.geometry.dispose(); this.mar.o.geometry = marGeo(n.aneis); this.setor = n.setor * Math.PI / 180; this.U.setor.value = this.setor; this.aneis = n.aneis; }
    quantos(n) { this.nGotas = n.gotas; this.nBorrifo = n.borrifo; this.nJato = n.jato; }
    tamanho(w, h, aa, nb) {
      if (this.w === w && this.h === h && this.aa === aa && this.nb === nb) return; this.w = w; this.h = h; this.aa = aa; this.nb = nb; if (this.cheio) this.cheio.dispose(); for (const q of this.b) q.dispose(); this.b = []; this.cheio = X.alvo(w, h, { depthBuffer: true, stencilBuffer: true, resolveDepthBuffer: false, resolveStencilBuffer: false, samples: Math.min(aa, this.r.capabilities.maxSamples) });
      let a = Math.max(4, w >> 2), b = Math.max(4, h >> 2); for (let i = 0; i < nb; i++) { this.b.push(X.alvo(a, b)); a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); }
    }
    // the bolt, from the cloud to the sea: a line broken in halves again and again, with its branches
    risca(de, ate, seed, fundo) {
      const rn = X.semente(seed), seg = []; const quebra = (a, b, d, w, n) => { if (n === 0) { seg.push([a, b, w]); return; } const m = a.clone().lerp(b, .5), L = a.distanceTo(b); m.x += (rn() - .5) * L * d; m.z += (rn() - .5) * L * d; m.y += (rn() - .5) * L * d * .5; quebra(a, m, d, w, n - 1); quebra(m, b, d, w, n - 1);
        if (n > (w > .9 ? 3 : 4) && rn() < (w > .9 ? .5 : .3)) { const e = b.clone().sub(a), k = w > .9 ? 1.5 : 1, f = m.clone().add(new V3(e.x * .3 + (rn() - .5) * L * 1.7 * k, e.y * (.4 + rn() * .6) * k, e.z * .3 + (rn() - .5) * L * 1.7 * k)); quebra(m, f, d * 1.1, w * .4, n - 1); } }; // (dado: the side; how strong, fading up into the cloud it comes from; the way along it, twice as long for the trunk)
      quebra(de, ate, .36, 1, fundo || 8); const n = Math.min(4096, seg.length), P = this.gRaio.attributes.position.array, O = this.gRaio.attributes.outro.array, D = this.gRaio.attributes.dado.array;
      for (let i = 0; i < n; i++) { const [a, b, w] = seg[i]; for (let q = 0; q < 4; q++) { const p = q < 2 ? a : b, u = q < 2 ? b : a, j = (i * 4 + q) * 3; P[j] = p.x; P[j + 1] = p.y; P[j + 2] = p.z; O[j] = u.x; O[j + 1] = u.y; O[j + 2] = u.z; D[j] = q & 1 ? 1 : -1; D[j + 1] = w * (.12 + .88 * X.suave(de.y, de.y - (de.y - ate.y) * .3, p.y)); D[j + 2] = (q < 2 ? 1 : -1) * (w > .9 ? 2 : 1); } }
      for (const k of ['position', 'outro', 'dado']) this.gRaio.attributes[k].needsUpdate = true; this.gRaio.setDrawRange(0, n * 6);
    }
    // the eye is set: which wedges of the sea it sees
    olha() {
      const c = this.cam, U = this.U; c.updateMatrixWorld(true); c.matrixWorldInverse.copy(c.matrixWorld).invert(); c.updateProjectionMatrix(); U.iPV.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse).invert(); U.cam.value.setFromMatrixPosition(c.matrixWorld); U.px.value = 2 * Math.tan(c.fov * Math.PI / 360) / this.h;
      const d = new V3(0, 0, -1).transformDirection(c.matrixWorld), vv = c.fov * Math.PI / 360, vh = Math.atan(Math.tan(vv) * c.aspect), diag = Math.hypot(vh, vv * .55), incl = Math.abs(Math.asin(d.y)), lado = CUNHA * this.setor, meia = incl + vv > 1.45 ? Math.PI : Math.min(Math.PI, Math.atan(Math.tan(Math.min(1.5, diag)) / Math.max(.05, Math.cos(incl + vv * .7))) + .12), a = Math.atan2(d.z, d.x);
      const i0 = Math.floor((a - meia) / lado), tot = Math.ceil(2 * Math.PI / lado - 1e-6), n = Math.min(tot, Math.ceil((a + meia) / lado) - i0); this.U.giro.value = i0 * lado; this.mar.o.geometry.instanceCount = n; this.tri = n * CUNHA * this.aneis * 2 + this.forma.tri;
    }
    desenha(mede) {
      const r = this.r, U = this.U, c = this.cam, F = this.filme.u, B = this.b; mede && mede('a cena'); this.raio.o.visible = U.brilho.value > 0; const g = (o, n, sim) => { o.o.geometry.instanceCount = n; o.o.visible = sim && n > 0; }; g(this.borrifo, this.nBorrifo, U.fumo.value > 0); g(this.jato, this.nJato, U.jato.value.some(j => j.w < 3)); g(this.chuva, this.nGotas, U.chuva.value > 0);
      r.setRenderTarget(this.cheio); r.clear(true, true, true); r.render(this.tudo, c); mede && mede();
      mede && mede('o filme'); const D = this.desce; let src = this.cheio.texture; for (let i = 0; i < B.length; i++) { D.u.a.value = src; D.u.px.value.set(1 / B[i].width, 1 / B[i].height); D.u.prim.value = i ? 0 : 1; D.run(r, B[i]); src = B[i].texture; } const n = B.length; F.a.value = this.cheio.texture; F.b0.value = B[0].texture; F.b1.value = B[1].texture; F.b2.value = B[2].texture; F.b3.value = B[n - 1].texture; F.px.value.set(1 / this.w, 1 / this.h); this.filme.run(r, null); mede && mede();
    }
  };
})(window.X = window.X || {});
