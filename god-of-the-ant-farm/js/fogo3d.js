'use strict';
// ============================================================
//  FOGO3D: the body of a wide fire — a basin of burning wood, a
//  hearth one walks round, the campfire of a town (G.Luz3D.LEITO,
//  D-1247) —, drawn as what it is: burning air. A box stands over
//  the bed and, at each point of the picture, the eye walks through
//  it: the tongues rise where the bed burns stronger, lean together
//  as the air is drawn in, flutter, tear and let go of their tips;
//  thin it is red and orange, deep it is gold. It is as bright as
//  the eye sees it, whatever the hour opened the eye to (uK): gold
//  at noon and gold at midnight (L-2600). Where the quality is low,
//  and until the noise it is made of is ready, fx3d.js draws the
//  tongues of cards it always did.
//  Only seen: nothing here reads or writes the world, and nothing
//  is drawn from its chance.
// ============================================================
(function (G) {
  const Fg = G.Fogo3D = { n: 0 };
  const MAXQ = Fg.MAX = 28, LADO = Fg.LADO = 48;
  let THREE = null, R3 = null, malha = null, tex = null, dados = null, fatia = 0, quer = false, U = null, M = null;
  const ONDE = [0, 0, 0]; // (the fire that asked for the noise)
  const aA = new Float32Array(MAXQ * 4), aS = new Float32Array(MAXQ * 4);
  // ------------------------------ the noise ------------------------------
  // (four noises in one picture of LADO³, each two sizes of a noise that comes round — the same on a face and on the one across
  // from it —, made a few slices a frame when the first wide fire comes near)
  const OIT = [[0, 4, 1], [0, 8, 0.5], [1, 4, 1], [1, 8, 0.5], [2, 6, 1], [2, 12, 0.5], [3, 8, 1], [3, 16, 0.5]]; // which noise, how many cells a side, how strong
  let GR = null;
  function sementes() {
    GR = OIT.map(([, P], o) => { const n = P * P * P, g = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { const z = G.hash(i * 3 + o * 7919 + 11) * 2 - 1, a = G.hash(i * 5 + o * 6271 + 3) * Math.PI * 2, r = Math.sqrt(1 - z * z); g[i * 3] = Math.cos(a) * r; g[i * 3 + 1] = Math.sin(a) * r; g[i * 3 + 2] = z; } return g; });
    dados = new Uint8Array(LADO * LADO * LADO * 4);
  }
  const sua = t => t * t * t * (t * (t * 6 - 15) + 10), mix = (a, b, k) => a + (b - a) * k;
  function assa(k) {
    const V = new Float32Array(LADO * LADO * 4);
    OIT.forEach(([c, P, w], o) => { const g = GR[o], q = P / LADO, z = k * q, k0 = Math.floor(z) % P, k1 = (k0 + 1) % P, fz = z - Math.floor(z), uz = sua(fz);
      for (let j = 0; j < LADO; j++) { const y = j * q, j0 = Math.floor(y) % P, j1 = (j0 + 1) % P, fy = y - Math.floor(y), uy = sua(fy);
        for (let i = 0; i < LADO; i++) { const x = i * q, i0 = Math.floor(x) % P, i1 = (i0 + 1) % P, fx = x - Math.floor(x), ux = sua(fx);
          const d = (a, b, e, X, Y, Z) => { const n = (a + (b + e * P) * P) * 3; return g[n] * X + g[n + 1] * Y + g[n + 2] * Z; };
          V[(j * LADO + i) * 4 + c] += w * mix(mix(mix(d(i0, j0, k0, fx, fy, fz), d(i1, j0, k0, fx - 1, fy, fz), ux), mix(d(i0, j1, k0, fx, fy - 1, fz), d(i1, j1, k0, fx - 1, fy - 1, fz), ux), uy),
            mix(mix(d(i0, j0, k1, fx, fy, fz - 1), d(i1, j0, k1, fx - 1, fy, fz - 1), ux), mix(d(i0, j1, k1, fx, fy - 1, fz - 1), d(i1, j1, k1, fx - 1, fy - 1, fz - 1), ux), uy), uz); } } });
    const at = k * LADO * LADO * 4; for (let i = 0; i < V.length; i++) dados[at + i] = Math.max(0, Math.min(255, Math.round((0.5 + V[i] * 0.72) * 255)));
  }
  // (as much of it as the queue gives this frame — true when it is all there and the body in the scene; it took four milliseconds of its own, D-1417)
  function faz(ms) {
    if (malha) return true; if (!dados) { sementes(); return false; } const t0 = performance.now(); while (fatia < LADO && performance.now() - t0 < ms) assa(fatia++); if (fatia < LADO) return false; GR = null;
    if (!tex) { tex = new THREE.Data3DTexture(dados, LADO, LADO, LADO); tex.format = THREE.RGBAFormat; tex.type = THREE.UnsignedByteType; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.wrapS = tex.wrapT = tex.wrapR = THREE.RepeatWrapping; tex.unpackAlignment = 1; tex.needsUpdate = true; }
    monta(); return true;
  }
  // ------------------------------ the burning air ------------------------------
  const VERT = `attribute vec4 aA; attribute vec4 aS; uniform float uFogN; uniform float uFogF;
    varying vec3 vP; flat varying vec3 vC; flat varying vec4 vA; flat varying vec4 vS; varying float vFog;
    void main() {
      vA = aA; vS = aS; vP = position * vec3(aA.x * 2.0, aA.z, aA.y * 2.0) * 1.3;
      vec4 mv = modelViewMatrix * instanceMatrix * vec4(vP, 1.0); gl_Position = projectionMatrix * mv; vFog = smoothstep(uFogN, uFogF, -mv.z);
      vC = (inverse(modelMatrix * instanceMatrix) * vec4(cameraPosition, 1.0)).xyz;
    }`;
  const FOGO = `
    // (the fire at a point of its box, in metres from the middle of the bed: x how thick the flame is there, y how hot, z how far in — less
    // than nothing outside it)
    vec3 fogo(vec3 p) {
      float H = vA.z, v = p.y / H, t = uT + vS.x * 37.0, f = vS.y;
      // the air that rises through it: a slow lean, and a flutter that climbs with the flame and opens as it climbs
      vec3 s = vec3(vS.x * 3.7, vS.x * 7.3, vS.x * 1.9);
      vec4 a = texture(uN, vec3(p.x * f, p.y * f * 0.42 - t * vS.z * f * 0.42, p.z * f) * 0.5 + s);
      vec2 w = (a.xy - 0.5) * 2.0;
      vec4 b = texture(uN, vec3((p.x + w.x * 0.10 * H) * f, p.y * f * 0.5 - t * vS.z * f * 0.62, (p.z + w.y * 0.10 * H) * f) * 1.35 + s.zxy);
      vec2 w2 = (b.xy - 0.5) * 2.0;
      vec2 q = p.xz + w * H * (0.04 + 0.34 * v) + w2 * H * (0.02 + 0.13 * v);
      // (drawn together as they rise)
      q /= 1.0 - 0.42 * smoothstep(0.0, 1.0, v);
      vec2 e = q / vA.xy; float r = vA.w > 0.5 ? length(e) : max(abs(e.x), abs(e.y));
      // where the bed burns stronger, wandering: the ridges of a noise, so each tongue comes to an edge
      vec4 c = texture(uN, vec3(q.x * f, t * 0.16, q.y * f) * 0.62 + s.yzx);
      float cr = max(0.0, 1.0 - abs(c.z * 2.0 - 1.0) * 2.7), cr2 = max(0.0, 1.0 - abs(c.w * 2.0 - 1.0) * 2.4);
      float h = 0.92 * pow(cr, 0.8) + 0.34 * cr2 * cr2;
      h *= 1.0 - smoothstep(0.10, 1.0, r) * 0.86;
      float g = h - v + (b.z - 0.5) * (0.10 + 0.80 * v) + (b.w - 0.5) * (0.04 + 0.30 * v);
      // (its edge sharp at the foot, softer as it thins; the sheet of flame bright, the gas inside it half clear)
      float d = smoothstep(0.0, 0.10 + 0.16 * v, g) * (1.0 - 0.55 * smoothstep(0.2, 0.7, g)) * (1.0 - smoothstep(0.88, 1.04, r));
      return vec3(d, clamp(g * 1.7 + 0.06, 0.0, 1.0), g);
    }`;
  // (over a finished picture — the Média: no post-processing — the card sums a light in the screen's own scale, where two half-lights make white: the same fire came out
  // yellow beside the Alta's, and a small glow a disc with an edge — L-2319k. There, where uDireto says so, a glow — it hides nothing — is given as what it adds to a
  // picture of that much brightness (meio), and the card lays it on as a screen — blendDst: one less the colour —, never past white: TELA, after the curve, in fx3d.js)
  Fg.TELA = `
      if (uDireto > 0.5) { const float meio = 0.25; gl_FragColor.rgb = max(sqrt(gl_FragColor.rgb * gl_FragColor.rgb + meio * meio * (1.0 - gl_FragColor.a)) - meio, 0.0) / (1.0 - meio); }
`;
  // (a flame hides some of what is behind it: laid on as a screen it let the green of a pale floor through, and stood there yellow. It is worked out through the curve as
  // the Alta would see it, before a pale wall and before none, and given as the one light and the one veil that make both: the red and the green to the point, the blue
  // near. By night its own glow lights the wall behind it, and that wall is a pale one; by day it does not: there, where the flame is thin, the blue is no more than a dark
  // wall leaves of it, or its edges stand salmon before every wall of a hall — L-2319al. CORPO before the main, FIM in place of the curve; the tongues and the wicks of fx3d.js too)
  Fg.CORPO = `
#if defined( TONE_MAPPING )
    uniform float uNoite;
    vec3 curva(vec3 l) { return linearToOutputTexel(vec4(gxGrade(gxTone(l * toneMappingExposure)), 1.0)).rgb; }
    vec4 naTela(vec4 luz, vec3 so) {
      vec3 P = vec3(0.64, 0.43, 0.26) / toneMappingExposure, E = vec3(0.06, 0.04, 0.03) / toneMappingExposure, d = curva(P), r = curva(luz.rgb + P * (1.0 - luz.a)); float k = clamp((r.g - so.g) / d.g, 0.0, 1.0);
      float claro = r.b - d.b * k, escuro = curva(luz.rgb + E * (1.0 - luz.a)).b - curva(E).b * k;
      return vec4(so.rg, max(mix(min(claro, escuro), mix(so.b, claro, 0.75), clamp(luz.a / 0.62, uNoite, 1.0)), 0.0), 1.0 - k);
    }
#endif
`;
  Fg.FIM = `
      vec4 luz = gl_FragColor;
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
#if defined( TONE_MAPPING )
      if (uDireto > 0.5) gl_FragColor = naTela(luz, gl_FragColor.rgb);
#endif
`;
  const FRAG = `precision highp sampler3D; uniform float uDireto; uniform sampler3D uN; uniform float uT; uniform float uK; uniform vec3 uFogC; uniform float uPassos;
    varying vec3 vP; flat varying vec3 vC; flat varying vec4 vA; flat varying vec4 vS; varying float vFog;
    ${FOGO}
    ${Fg.CORPO}
    void main() {
      vec3 M = vec3(vA.x, vA.z * 0.5, vA.y) * 1.3; vec3 c0 = vec3(0.0, M.y, 0.0); vec3 rd = normalize(vP - vC);
      // (in through one face, out through another; with the eye inside the box, from the eye)
      vec3 iv = 1.0 / (sign(rd) * max(abs(rd), vec3(1e-5))); vec3 a = (c0 - M - vC) * iv, b = (c0 + M - vC) * iv; vec3 lo = min(a, b), hi = max(a, b);
      float t0 = max(max(lo.x, lo.y), lo.z), t1 = min(min(hi.x, hi.y), hi.z); bool dentro = t0 < 0.0; if (gl_FrontFacing == dentro) discard; t0 = max(t0, 0.02); if (t1 <= t0) discard;
      // (long steps through the clear air, short ones in the flame and by it)
      float n = max(5.0, floor(uPassos * vS.w)), dg = 1.3 * (vA.x + vA.y) / n, df = dg * 0.5, T = 1.0; vec3 L = vec3(0.0);
      float j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))) + uT * 61.7), x = t0 + j * df; // (another start at every frame: what grain is left never stands still)
      for (float i = 0.0; i < n * 2.0; i += 1.0) {
        vec3 p = vC + rd * x; float v = p.y / vA.z; vec3 f = fogo(p); float dt = mix(df, dg * 1.6, smoothstep(0.03, 0.4, -f.z)); x += dt;
        if (f.x > 0.003) {
          // (thin and red over the wood, where the air is still half clear; gold where it has caught)
          float al = 1.0 - exp(-f.x * mix(0.12, 1.0, smoothstep(0.0, 0.26, v)) * 6.5 / vA.z * dt);
          float q = f.y * (0.35 + 0.65 * smoothstep(-0.02, 0.24, v)) * (1.0 - 0.45 * smoothstep(0.4, 1.1, v));
          vec3 cor = mix(vec3(0.85, 0.11, 0.006), vec3(1.20, 0.30, 0.02), smoothstep(0.02, 0.30, q)); cor = mix(cor, vec3(1.50, 0.68, 0.10), smoothstep(0.26, 0.62, q)); cor = mix(cor, vec3(1.80, 1.15, 0.36), smoothstep(0.62, 1.0, q));
          L += T * al * cor; T *= 1.0 - al;
        }
        if (T < 0.03 || x > t1) break;
      }
      float A = 1.0 - T; if (A < 0.004) discard;
      L = mix(L * uK, uFogC * A, vFog * 0.6);
      gl_FragColor = vec4(L, A * 0.62); // (it adds its light, and hides some of what is behind it: seen by day, glowing by night)
      ${Fg.FIM}
    }`;
  Fg.GLSL = { VERT, FRAG };
  function monta() {
    const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, 0.5, 0);
    g.setAttribute('aA', new THREE.InstancedBufferAttribute(aA, 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aS', new THREE.InstancedBufferAttribute(aS, 4).setUsage(THREE.DynamicDrawUsage));
    U.uN.value = tex;
    malha = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: U, vertexShader: VERT, fragmentShader: FRAG }), MAXQ);
    malha.count = 0; malha.frustumCulled = false; malha.renderOrder = 4; malha.instanceMatrix.setUsage(THREE.DynamicDrawUsage); R3.scene().add(malha); malha.userData.peca = 'fogo';
  }
  // ------------------------------ the doors ------------------------------
  // (pu: the shared uniforms of fx3d.js — the fog's, the grade's)
  Fg.init = function (three, realm, pu) { THREE = three; R3 = realm; M = new THREE.Matrix4(); malha = null; quer = false; Fg.n = 0;
    U = { uN: { value: null }, uT: pu.uT || R3.U.time, uK: { value: 1 }, uPassos: { value: 24 }, uFogN: pu.uFogN, uFogF: pu.uFogF, uFogC: pu.uFogC, uDireto: pu.uDireto || { value: 0 }, uNoite: pu.uNoite || { value: 0 }, gxGr: pu.gxGr, gxTn: pu.gxTn }; };
  // (how many steps the eye takes through a fire, by the quality: none on the lightest)
  Fg.PASSOS = [0, 14, 28, 42];
  Fg.nivel = q => (!q || !q.lights ? 0 : q.lights >= 4 ? 3 : q.lights >= 3 ? 2 : 1);
  // (a new frame: none asked for yet; where one was asked for in the last, a few slices more of the noise)
  Fg.comeca = function () { if (quer && !malha) G.Fila.pede('fogo:ruido', { prio: 'natureza', perto: ONDE, pagina: true, passo: faz }); quer = false; Fg.n = 0; };
  // a fire asked for this frame: its bed (lt: w × d, round when it has a r, ry, alto; fino, a house's small bowl has more tongues for its size), where, whose, how near the eye (1 at hand, less far off);
  // false while it cannot be drawn so — the tongues of cards, then
  Fg.poe = function (X, Y, Z, lt, seed, perto) {
    if (!R3 || !Fg.nivel(R3.Q()) || Fg.n >= MAXQ) return false; quer = true; if (!malha) { ONDE[0] = X; ONDE[1] = Y; ONDE[2] = Z; return false; }
    const i = Fg.n++, H = lt.alto * 1.25; M.makeRotationY(lt.ry || 0); M.setPosition(X, Y, Z); malha.setMatrixAt(i, M);
    aA[i * 4] = lt.w / 2; aA[i * 4 + 1] = lt.d / 2; aA[i * 4 + 2] = H; aA[i * 4 + 3] = lt.r > 0 ? 1 : 0;
    aS[i * 4] = G.hash(seed * 13 + 7); aS[i * 4 + 1] = 1.15 * (lt.fino || 1) / Math.pow(H, 0.75); aS[i * 4 + 2] = 1.9 * Math.sqrt(H); aS[i * 4 + 3] = perto === undefined ? 1 : perto;
    return true;
  };
  // (the frame's fires handed over: exp, how far the hour has opened the eye)
  Fg.fecha = function (exp) {
    if (!malha) return; malha.count = Fg.n; U.uPassos.value = Fg.PASSOS[Fg.nivel(R3.Q())]; U.uK.value = Fg.claro(exp);
    if (Fg.n) { malha.instanceMatrix.needsUpdate = true; malha.geometry.attributes.aA.needsUpdate = true; malha.geometry.attributes.aS.needsUpdate = true; }
  };
  // (a flame as bright as the eye sees it: held against the opening of the eye at night, or it burns to white)
  // (and what the eye is held open past its own — a hall alive taking the light its photograph had, G.Ceu3D.recem — makes up for light the hall has not got, and a flame
  // has all of its own: taken off whole. The Norse and the Egyptian fires leapt by a sixth as the photograph gave way to them — L-2319ak)
  Fg.aMais = () => (G.Ceu3D && G.Ceu3D.EYE && G.Ceu3D.EYE.abre) || 1;
  Fg.claro = exp => { const a = Fg.aMais(); return 1 / (a * Math.pow(Math.max(0.7, (exp || 1) / a), 0.88)); };
})(window.G);
