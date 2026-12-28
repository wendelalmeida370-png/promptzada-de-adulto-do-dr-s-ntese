'use strict';
// ============================================================
//  cena-luz: a sombra que se desfaz com a altura, a curva de tom, o quarto
//  de chamas que o ouro reflete, o brilho, a vinheta e o grão.
//  Remenda pedaços do THREE antes de qualquer material nascer: tem de vir
//  logo depois do lib/three.min.js e do cena.js.
// ============================================================
(function (T) {
  const Ce = T.Cena, Lz = Ce.Luz = { escuro: 0 }, SC = THREE.ShaderChunk;

  // ------------------------------ a curva de tom ------------------------------
  // o escuro com corpo, o claro que não estoura em branco: o ouro guarda a sua cor até quase o fim.
  const CURVA = `
vec3 gCurva( vec3 x ) { return clamp( ( x * ( 2.43 * x + .05 ) ) / ( x * ( 2.32 * x + .62 ) + .13 ), 0., 1. ); }
vec3 gTom( vec3 c ) {
  c = max( c, vec3( 0. ) );
  vec3 porCanal = gCurva( c );
  float l = max( dot( c, vec3( .2627, .678, .0593 ) ), 1e-5 );
  vec3 porLuz = c / l * gCurva( vec3( l ) ).x;
  porLuz = mix( porLuz, vec3( 1. ), smoothstep( .75, 2.4, max( porLuz.r, max( porLuz.g, porLuz.b ) ) ) * .55 );
  vec3 r = mix( porCanal, min( porLuz, vec3( 1. ) ), .38 );
  return r;
}
`;
  Lz.CURVA = CURVA;
  SC.tonemapping_pars_fragment = SC.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',
    CURVA + 'vec3 CustomToneMapping( vec3 color ) { return gTom( color * toneMappingExposure ); }\n');

  // ------------------------------ a sombra ------------------------------
  // quem está longe da mesa faz sombra larga e mole; quem encosta, sombra firme: é o que dá peso à tabuleta.
  // seis olhadas acham quem tampa, dez a desenham; o nível leve (que pinta direto na tela) usa só quatro.
  const pcf = SC.shadowmap_pars_fragment, ini = pcf.indexOf('float getShadow('), fimS = pcf.indexOf('vec2 cubeToUV');
  if (ini > 0 && fimS > ini) SC.shadowmap_pars_fragment = pcf.slice(0, ini) + `
float gGrao( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( .06711056, .00583715 ) ) ) ); }
vec2 gGira( int i, float n, float f ) { float r = sqrt( ( float( i ) + .5 ) / n ), a = float( i ) * 2.39996323 + f; return vec2( cos( a ), sin( a ) ) * r; }
float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
  float shadow = 1.0;
  shadowCoord.xyz /= shadowCoord.w;
  shadowCoord.z += shadowBias;
  bool dentro = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0 && shadowCoord.z <= 1.0;
  if ( dentro ) {
    vec2 px = vec2( 1.0 ) / shadowMapSize;
#ifdef TONE_MAPPING
    float s = 0.0;
    s += texture2DCompare( shadowMap, shadowCoord.xy + px * vec2( - .9, - .5 ), shadowCoord.z );
    s += texture2DCompare( shadowMap, shadowCoord.xy + px * vec2( .5, - .9 ), shadowCoord.z );
    s += texture2DCompare( shadowMap, shadowCoord.xy + px * vec2( .9, .5 ), shadowCoord.z );
    s += texture2DCompare( shadowMap, shadowCoord.xy + px * vec2( - .5, .9 ), shadowCoord.z );
    shadow = s * .25;
#else
    float f = gGrao( gl_FragCoord.xy ) * 6.2831853, soma = 0.0, n = 0.0;
    for ( int i = 0; i < 6; i ++ ) {
      float d = unpackRGBAToDepth( texture2D( shadowMap, shadowCoord.xy + gGira( i, 6., f ) * .017 ) );
      if ( d < shadowCoord.z ) { soma += d; n += 1.; }
    }
    if ( n > .5 ) {
      float zr = soma / n;
      float raio = clamp( ( shadowCoord.z - zr ) * .30, .0011, .017 );
      float s = 0.0;
      for ( int i = 0; i < 10; i ++ ) s += texture2DCompare( shadowMap, shadowCoord.xy + gGira( i, 10., f ) * raio, shadowCoord.z );
      shadow = s * .1;
    }
#endif
  }
  return mix( 1.0, shadow, shadowIntensity );
}
` + pcf.slice(fimS);

  // ------------------------------ o quarto que o ouro reflete ------------------------------
  // sete chamas mornas e uma janela fria, numa sala escura. O metal só é metal quando tem o que refletir.
  function quarto(tom) {
    const s = new THREE.Scene(), E = new THREE.SphereGeometry(1, 12, 8), B = new THREE.BoxGeometry(1, 1, 1), lixo = [E, B];
    const luz = (g, cor, f, p, e, gira) => { const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(cor).multiplyScalar(f) }); m.toneMapped = false; m.side = THREE.DoubleSide; const o = new THREE.Mesh(g, m);
      o.position.set(...p); o.scale.set(...e); if (gira) o.lookAt(0, 0, 0); s.add(o); lixo.push(m); };
    luz(B, tom || '#2b170c', .32, [0, 0, 0], [22, 13, 22]);
    luz(B, '#3a2010', .5, [0, -5.9, 0], [21, .2, 21]);
    luz(B, '#ff9a4a', .11, [0, 6.2, 0], [15, .2, 15]);
    const q = '#ffab58';
    luz(E, q, 95, [-6.5, 4.6, -4.5], [.62, .95, .62]); luz(E, q, 70, [6.6, 3.0, -5.6], [.45, .75, .45]); luz(E, q, 80, [-7.6, 2.6, 3.8], [.4, .7, .4]);
    luz(E, q, 60, [2.2, 5.6, -7.6], [.42, .62, .42]); luz(E, '#ffc27a', 45, [7.6, 4.8, 3.2], [.5, .7, .5]); luz(E, q, 42, [-2.6, 5.4, 6.6], [.5, .7, .5]); luz(E, '#ff8a3a', 34, [0, -2.2, -8.4], [1.7, .5, .5]);
    luz(B, '#86aef0', 5.5, [9.2, 4.6, -1.6], [.1, 4.4, 1.9], false); luz(B, '#6c93dd', 1.6, [-3.5, 2.6, 10], [2.2, 3.4, .1]);
    return { s, fim: () => lixo.forEach(l => l.dispose()) };
  }

  // ------------------------------ o acabamento ------------------------------
  const TELA = `out vec2 vUv;
void main() { vUv = vec2( ( gl_VertexID << 1 ) & 2, gl_VertexID & 2 ); gl_Position = vec4( vUv * 2. - 1., 0., 1. ); }`;
  const mat = (frag, u, o) => new THREE.RawShaderMaterial(Object.assign({ glslVersion: THREE.GLSL3, vertexShader: TELA, fragmentShader: 'precision highp float;\nin vec2 vUv;\nout vec4 cor;\n' + frag, uniforms: u,
    depthTest: false, depthWrite: false, toneMapped: false }, o || {}));
  const olho = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3));
  const folha = new THREE.Mesh(tri); folha.frustumCulled = false; const palco = new THREE.Scene(); palco.add(folha);
  let R, cena, env = null, A = null, B = [], N = null, W = 1, H = 1, larg0 = 0;
  const passa = (m, alvo) => { folha.material = m; R.setRenderTarget(alvo); R.render(palco, olho); };

  const mDesce = mat(`uniform sampler2D t; uniform vec2 px; uniform float corte;
vec3 le( vec2 d ) { vec3 c = min( texture( t, vUv + d * px ).rgb, vec3( 24. ) ); return c; }
void main() {
  vec3 c = le( vec2( 0. ) ) * .25;
  c += ( le( vec2( - 1., - 1. ) ) + le( vec2( 1., - 1. ) ) + le( vec2( - 1., 1. ) ) + le( vec2( 1., 1. ) ) ) * .125;
  c += ( le( vec2( 0., - 2. ) ) + le( vec2( 0., 2. ) ) + le( vec2( - 2., 0. ) ) + le( vec2( 2., 0. ) ) ) * .0625;
  if ( corte > 0. ) { float b = max( c.r, max( c.g, c.b ) ); float s = clamp( b - corte * .5, 0., corte ); s = s * s / ( 2. * corte + 1e-4 ); c *= max( s, b - corte ) / max( b, 1e-4 ); }
  cor = vec4( c, 1. );
}`, { t: { value: null }, px: { value: new THREE.Vector2() }, corte: { value: 0 } });
  const mSobe = mat(`uniform sampler2D t; uniform vec2 px; uniform float f;
void main() {
  vec3 c = texture( t, vUv ).rgb * 4.;
  c += ( texture( t, vUv + vec2( px.x, 0. ) ).rgb + texture( t, vUv - vec2( px.x, 0. ) ).rgb + texture( t, vUv + vec2( 0., px.y ) ).rgb + texture( t, vUv - vec2( 0., px.y ) ).rgb ) * 2.;
  c += texture( t, vUv + px ).rgb + texture( t, vUv - px ).rgb + texture( t, vUv + px * vec2( 1., - 1. ) ).rgb + texture( t, vUv + px * vec2( - 1., 1. ) ).rgb;
  cor = vec4( c / 16. * f, 1. );
}`, { t: { value: null }, px: { value: new THREE.Vector2() }, f: { value: 1 } }, { blending: THREE.AdditiveBlending, transparent: true });
  const luzes = { clarao: new THREE.Color(0, 0, 0) };
  const mFim = mat(CURVA + `uniform sampler2D t; uniform sampler2D b; uniform float fb; uniform float exp0; uniform float vin; uniform float esc; uniform float tp; uniform float rel; uniform vec3 clarao; uniform vec4 onda[ 3 ]; uniform float ondaF[ 3 ];
float r21( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
void main() {
  // as ondas de um golpe: a imagem se dobra num anel que cresce
  vec2 uv = vUv; float cromo = 0.;
  for ( int i = 0; i < 3; i ++ ) if ( ondaF[ i ] > .0001 ) { vec2 d = ( vUv - onda[ i ].xy ) * vec2( rel, 1. ); float l = length( d ), k = ( l - onda[ i ].z ) / onda[ i ].w, a = max( 0., 1. - k * k ) * ondaF[ i ]; uv -= d / max( l, .001 ) * a * sign( k + .0001 ) * abs( k ) * 2. / vec2( rel, 1. ); cromo += a; }
  vec3 c = texture( t, uv ).rgb, br = texture( b, uv ).rgb;
  if ( cromo > .0002 ) { vec2 e = ( uv - .5 ) * cromo * .6; c.r = texture( t, uv + e ).r; c.b = texture( t, uv - e ).b; }
  c = mix( c, br, .035 ) + br * fb;
  vec2 q = ( vUv - vec2( .5, .52 ) ) * vec2( min( 1., rel * .92 + .18 ), min( 1., .72 / rel + .34 ) );
  float v = 1. - vin * smoothstep( .16, .92, length( q ) * 1.25 );
  c *= v * mix( 1., .13 + .22 * smoothstep( .62, .1, length( q ) ), esc );
  c += clarao;
  c = gTom( c * exp0 );
  float l = dot( c, vec3( .3, .59, .11 ) );
  c = mix( c, c * mix( vec3( .90, .97, 1.14 ), vec3( 1.03, 1., .95 ), smoothstep( .02, .5, l ) ), .55 );
  c = mix( c * 12.92, 1.055 * pow( max( c, vec3( 0. ) ), vec3( 1. / 2.4 ) ) - .055, step( vec3( .0031308 ), c ) );
  c += ( r21( gl_FragCoord.xy * .713 + tp ) - .5 ) * mix( .030, .012, l );
  cor = vec4( c, 1. );
}`, { t: { value: null }, b: { value: null }, fb: { value: .5 }, exp0: { value: 1 }, vin: { value: .62 }, esc: { value: 0 }, tp: { value: 0 }, rel: { value: 1 }, clarao: { value: luzes.clarao },
  onda: { value: [0, 1, 2].map(() => new THREE.Vector4(.5, .5, 0, .1)) }, ondaF: { value: [0, 0, 0] } });
  // o caminho barato: a vinheta, o escuro e o clarão num véu só, por cima de tudo
  const mVeu = mat(`uniform float vin; uniform float esc; uniform float rel; uniform vec3 clarao;
void main() {
  vec2 q = ( vUv - vec2( .5, .52 ) ) * vec2( min( 1., rel * .92 + .18 ), min( 1., .72 / rel + .34 ) );
  float v = 1. - vin * .85 * smoothstep( .16, .92, length( q ) * 1.25 );
  v *= mix( 1., .22 + .3 * smoothstep( .62, .1, length( q ) ), esc );
  vec3 c = clamp( clarao, 0., 1. ); float m = max( c.r, max( c.g, c.b ) );
  cor = vec4( c, 1. - v * ( 1. - m * .7 ) );
}`, { vin: mFim.uniforms.vin, esc: mFim.uniforms.esc, rel: mFim.uniforms.rel, clarao: mFim.uniforms.clarao }, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor,
  blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation });
  const veu = new THREE.Mesh(tri, mVeu); veu.frustumCulled = false; veu.renderOrder = 1e6; veu.userData.semToque = true; veu.raycast = () => { }; veu.visible = false;

  function solta() { if (A) { A.dispose(); A = null; } for (const b of B) b.dispose(); B = []; }
  Lz.abre = function (r, c) { R = r; cena = c; if (T.Cena.renderer) c.add(veu); Lz.refaz(); };
  Lz.refaz = function () {                                    // (também quando a placa devolve a tela)
    const g = new THREE.PMREMGenerator(R), q = quarto(Lz.tom), v = env; env = g.fromScene(q.s, .012, .1, 60); q.fim(); g.dispose(); cena.environment = env.texture; cena.environmentIntensity = Lz.forcaEnv || .62;
      if (v) v.dispose(); T.diz('cena:env', env.texture);
  };
  Lz.ambiente = function (tom, f) { Lz.tom = tom; Lz.forcaEnv = f; if (R) Lz.refaz(); };
  Lz.alvo = () => A;
  Lz.env = () => env && env.texture;
  Lz.medida = function (w, h, n) {
    W = w; H = h; N = n; solta(); if (!n.posta) { veu.visible = true; return; } veu.visible = false;
    const o = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false };
    A = new THREE.WebGLRenderTarget(w, h, Object.assign({ samples: n.amostras, depthBuffer: true }, o));
    let bw = w >> 1, bh = h >> 1; for (let i = 0; i < 5 && Math.min(bw, bh) > 8; i++) { B.push(new THREE.WebGLRenderTarget(bw, bh, Object.assign({ depthBuffer: false }, o))); bw >>= 1; bh >>= 1; }
  };
  Lz.peso = () => (A ? W * H * (8 + 8 * A.samples + 4 * A.samples) + B.reduce((a, b) => a + b.width * b.height * 8, 0) : 0) / 1048576;
  const flashes = new Set(); Lz.clarao = c => { const o = { c, k: 0, fim: () => flashes.delete(o) }; flashes.add(o); return o; };
  Lz.exposicao = 1; Lz.vinheta = .62; Lz.halo = .34;
  const ondas = [], po = new THREE.Vector3(); Lz.onda = (p, o) => { if (A && ondas.length < 3) ondas.push(Object.assign({ p: p.clone(), i: 0, dura: .55, raio: .5, larg: .07, f: .03 }, o)); };
  Lz.desenha = function (dt) {
    for (let i = ondas.length - 1; i >= 0; i--) if ((ondas[i].i += dt || 0) >= ondas[i].dura || ondas[i].morto) ondas.splice(i, 1);
    for (let i = 0; i < 3; i++) { const o = ondas[i]; if (!o) { mFim.uniforms.ondaF.value[i] = 0; continue; } const k = o.i / o.dura; po.copy(o.p).project(Ce.camera);
      mFim.uniforms.onda.value[i].set(po.x * .5 + .5, po.y * .5 + .5, o.raio * (1 - (1 - k) * (1 - k)), o.larg * (.5 + k)); mFim.uniforms.ondaF.value[i] = o.f * (1 - k) * (1 - k); }
    luzes.clarao.setRGB(0, 0, 0); for (const f of flashes) { luzes.clarao.r += f.c.r * f.k; luzes.clarao.g += f.c.g * f.k; luzes.clarao.b += f.c.b * f.k; }
    const u = mFim.uniforms; u.esc.value = Lz.escuro; u.vin.value = Lz.vinheta; u.rel.value = Ce.rel; u.exp0.value = Lz.exposicao; u.fb.value = Lz.halo; u.tp.value = (u.tp.value + .618) % 7;
    if (!A) { R.toneMappingExposure = Lz.exposicao; R.setRenderTarget(null); R.render(cena, Ce.camera); return; }
    R.setRenderTarget(A); R.render(cena, Ce.camera); const auto = R.autoClear; R.shadowMap.autoUpdate = false;
    let de = A.texture, w = W, h = H;
    for (let i = 0; i < B.length; i++) { mDesce.uniforms.t.value = de; mDesce.uniforms.px.value.set(1 / w, 1 / h); mDesce.uniforms.corte.value = i ? 0 : .95; passa(mDesce, B[i]); de = B[i].texture; w = B[i].width;
      h = B[i].height; }
    R.autoClear = false; for (let i = B.length - 1; i > 0; i--) { mSobe.uniforms.t.value = B[i].texture; mSobe.uniforms.px.value.set(1 / B[i].width, 1 / B[i].height); mSobe.uniforms.f.value = .85;
      passa(mSobe, B[i - 1]); }
    R.autoClear = auto; u.t.value = A.texture; u.b.value = B[0].texture; passa(mFim, null); R.shadowMap.autoUpdate = true;
  };
  Lz.folha = { mat, passa: (m, alvo) => { const v = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; passa(m, alvo); R.shadowMap.autoUpdate = v; }, passa2: (r, m, alvo) => { folha.material = m;
    r.setRenderTarget(alvo); r.render(palco, olho); } };
})(window.T = window.T || {});
