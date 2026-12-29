// fios: o cabelo, a barba, as sobrancelhas e os cílios — as fitas que o arte/gente/fios.py escreveu (fios-album.js, fios-<pessoa>.js) e a luz do fio.
//   a figura      uma só para todos (o álbum): quanto de cada ponto um fio cobre, o fundo dele na mecha, um número de cada fio, para onde se inclina
//   a borda       duas malhas: a massa, por cobertura (alphaToCoverage na imagem de 4 amostras do js/post3d.js), sem ordenar nada — cada fita com um desvio seu,
//                 de menos de um degrau, para duas não taparem as mesmas amostras —; e o que é fino (a raiz da testa, o fio solto, a sobrancelha, o cílio, a barba)
//                 por cima dela, misturado, na ordem em que o fios.py o escreveu: da pele para fora
//   a luz         o fio é um cilindro lustroso: um brilho branco, estreito, puxado para a raiz; outro da cor do fio, mais largo, para a ponta, quebrado
//                 fio a fio; a luz que atravessa a mecha contra o sol; e a que se espalha entre os fios, na cor deles
//   a sombra      a segunda sombra lida como espessura: a luz morre aos poucos dentro do cabelo, primeiro o azul e por último o vermelho
(function () {
  const GP = window.__GP, cor = a => ({ value: { x: a[0], y: a[1], z: a[2] } });
  // (a picture of strands: its smaller versions come made — what the card would make thins the strands —, one channel after the other, each row as what it differs from the one above)
  const abre = async (s, w, h) => { const q = new Uint8Array(await new Response(new Blob([GP.abre(s)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()), n = w * h, a = new Uint8Array(n * 4); for (let k = 0; k < 4; k++) for (let i = 0, j = k, c = n * k; i < n; i++, j += 4, c++) a[j] = i < w ? q[c] : q[c] + a[j - w * 4]; return a; };
  function quadro(c, d) {
    const X = c.THREE, t = new X.DataTexture(null, d.largo, d.alto, X.RGBAFormat, X.UnsignedByteType), um = d.niveis.length < 2; t.generateMipmaps = um; t.minFilter = X.LinearMipmapLinearFilter; t.magFilter = X.LinearFilter; t.wrapS = t.wrapT = X.ClampToEdgeWrapping; t.anisotropy = 8; t.colorSpace = X.NoColorSpace; t.flipY = false; GP.usa.push(t);
    GP.espera.push(Promise.all(d.niveis.map(async n => ({ data: await abre(n.z, n.w, n.h), width: n.w, height: n.h }))).then(M => { if (!um) t.mipmaps = M; t.image = { data: M[0].data, width: d.largo, height: d.alto }; t.needsUpdate = true; })); return t;
  }
  const liso = c => { const X = c.THREE, t = new X.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1, X.RGBAFormat, X.UnsignedByteType); t.needsUpdate = true; GP.usa.push(t); return t; }; // (who has no relief of his own)
  let guarda = null; const doAlbum = c => { if (!guarda || guarda.p !== GP.pedido) guarda = { p: GP.pedido, t: quadro(c, c.pac('fios:album')) }; return guarda.t; };

  function geometria(c, d) {
    const X = c.THREE, n = d.nv, g = new X.BufferGeometry(), q = GP.abre(d.v, Uint16Array), p = new Float32Array(n * 3); for (let k = 0; k < 3; k++) { const a = d.caixa[k], s = (d.caixa[k + 3] - a) / 65535; for (let i = 0; i < n; i++) p[i * 3 + k] = a + q[i * 3 + k] * s; }
    const at = (nome, b, k) => g.setAttribute(nome, new X.BufferAttribute(b, k, true)); g.setAttribute('position', new X.BufferAttribute(p, 3)); at('normal', GP.abre(d.n, Int8Array), 3); at('gpT', GP.abre(d.t, Int8Array), 3); at('uv', GP.abre(d.uv, Uint16Array), 2); at('gpF', GP.abre(d.f, Uint8Array), 4); at('gpG', GP.abre(d.g, Uint8Array), 4); g.setIndex(new X.BufferAttribute(GP.abre(d.i, Uint32Array), 1));
    return g;
  }
  const afunda = (g, m) => { const p = g.attributes.position.array, n = g.attributes.normal; for (let i = 0; i < n.count; i++) { p[i * 3] -= n.getX(i) * m; p[i * 3 + 1] -= n.getY(i) * m; p[i * 3 + 2] -= n.getZ(i) * m; } return g; };
  // WHAT GROWS ON THE SKIN GOES WITH IT, in every form the skin has, by the same name: nothing of it is written in the pack, so that whoever makes the face move in another way need not make the hair again. S: the geometry of that skin; each point goes
  // as the four points of the skin beside it (d.segue.k, w; from d.segue.de on). A lash is stiff: it goes with its root and turns with its lid, round the globe (olhos: their middles) — more than the lid's edge walks, for the edge itself rolls under
  function segue(c, g, d, S, olhos) {
    const q = d.segue, M = S && S.morphAttributes.position; if (!q || !M) return g; const X = c.THREE, p = g.attributes.position.array, p0 = S.attributes.position.array, K = GP.abre(q.k, Uint16Array), W = GP.abre(q.w, Uint8Array), m = K.length / 4, L = q.cilios || [], onde = i => { let x = 0, y = 0, z = 0, t = 0; for (let j = i * 4; j < i * 4 + 4; j++) { const k = K[j] * 3, w = W[j]; x += p0[k] * w; y += p0[k + 1] * w; z += p0[k + 2] * w; t += w; } return [x / t, y / t, z / t]; };
    g.morphAttributes.position = M.map(A => {
      const D = A.array, P = new Float32Array(p.length); for (let i = 0; i < m; i++) { let x = 0, y = 0, z = 0, t = 0; for (let j = i * 4; j < i * 4 + 4; j++) { const k = K[j] * 3, w = W[j]; x += D[k] * w; y += D[k + 1] * w; z += D[k + 2] * w; t += w; } const o = (i + q.de) * 3; P[o] = x / t; P[o + 1] = y / t; P[o + 2] = z / t; }
      if (olhos && /^(pisca|olha_cima|aberta)/.test(A.name)) {
        const G = [], maior = {}; for (let i = 0; i < L.length; i += 3) { const v = L[i], o = (v + q.de) * 3, a = onde(v), C = olhos[L[i + 2]], u = a.map((x, k) => x - C[k]), w = u.map((x, k) => x + P[o + k]), lu = Math.hypot(...u), lw = Math.hypot(...w), e = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], s = Math.hypot(...e), f = Math.atan2(s, u[0] * w[0] + u[1] * w[1] + u[2] * w[2]), lado = L[i + 2] + (a[1] < C[1] ? 'b' : 'a'); sinal = Math.sign(e[0]) || 1; G.push({ o, n: L[i + 1], a, f: f * sinal, lado }); if (!maior[lado] || f > Math.abs(maior[lado])) maior[lado] = f * sinal; }
        for (const { o, n, a, f, lado } of G) { const r = 1.5 * (0.45 * f + 0.55 * maior[lado]), co = Math.cos(r), se = Math.sin(r); for (let j = o; j < o + n * 3; j += 3) { const y = p[j + 1] - a[1], z = p[j + 2] - a[2]; P[j + 1] += y * co - z * se - y; P[j + 2] += y * se + z * co - z; } } }
      const b = new X.BufferAttribute(P, 3); b.name = A.name; return b; });
    g.morphTargetsRelative = true; return g;
  }

  const VERT_P = `
attribute vec3 gpT; attribute vec4 gpF; attribute vec4 gpG;
varying vec3 vFT; varying vec2 vFU; varying vec4 vFF; varying vec4 vFG;
`, VERT = `
vFU = uv; vFF = gpF; vFG = gpG;
`, FURO = `
uniform sampler2D fiAlbum; uniform sampler2D fiManto; varying vec2 vFU; varying vec4 vFF; varying vec4 vFG;
float fiHash( float a, float b ) { return fract( sin( a * 127.1 + b * 311.7 ) * 43758.5453 ); }
`;
  const FRAG_P = FURO + `
varying vec3 vFT;
uniform vec3 fiRaiz; uniform vec3 fiPonta; uniform vec3 fiAlvo; uniform float fiFino; uniform sampler2D fiRelevo;
vec3 fiTg; vec4 fiA; vec4 fiR; bool fiDele; float fiN; float fiLuz; float fiPara; vec3 fiCor; float fiAlvura; float fiBrilho; float fiRente;
// (light in the hair: what stands before the point, as a thickness — it dies little by little, the blue first)
vec3 fiPassa( vec3 p, vec3 n ) {
	gpPassa = mix( 0.0030, 0.0078, fiAlvura ); gpMole = 1.0; float s = gpSombra( p, n ); gpPassa = 0.0; return pow( vec3( max( s, 1e-4 ) ), mix( vec3( 0.70, 1.0, 1.30 ), vec3( 0.94, 1.0, 1.09 ), fiAlvura ) );
}
vec3 fiManda( vec3 p, vec3 n, vec3 L ) { return gpChave( p, L ) ? fiPassa( p, n ) : vec3( 1.0 ); }
float fiG( float b, float x ) { return exp( - 0.5 * x * x / ( b * b ) ) / ( 2.5066 * b ); }
// (one light on a strand — Marschner's three ways, in Karis's short form: v is the way to the eye, l to the light)
void fiLuzes( vec3 l, vec3 v, vec3 n, vec3 col, inout vec3 dif, inout vec3 esp ) {
	float sl = clamp( dot( fiTg, l ), - 1.0, 1.0 ), sv = clamp( dot( fiTg, v ), - 1.0, 1.0 ), cd = cos( 0.5 * abs( asin( sv ) - asin( sl ) ) );
	vec3 lp = l - fiTg * sl, vp = v - fiTg * sv; float cf = dot( lp, vp ) * inversesqrt( dot( lp, lp ) * dot( vp, vp ) + 1e-4 ), ch = sqrt( saturate( 0.5 + 0.5 * cf ) );
	float j = ( fiN - 0.5 ) * 0.15, nl = dot( n, l ), qb = 1.0 - abs( 2.0 * fiN - 1.0 ); col *= mix( 1.0, smoothstep( - 0.10, 0.34, nl ), fiRente ); // (a shaven hair stands a millimetre out of the cheek: where the cheek has turned from the light, so has it)
	// the first: white, narrow, toward the root
	float f1 = 0.046 + 0.30 * pow( 1.0 - sqrt( saturate( 0.5 + 0.5 * dot( v, l ) ) ), 5.0 ); // (less than glass at a grazing light: a whole head turned white)
	float R = fiG( 0.125, sl + sv + 0.085 + j ) * 0.25 * ch * f1 * mix( 1.25, 1.0, fiAlvura ) * ( 0.45 + 1.1 * qb );
	// the second: the colour of the strand, wider, toward the tip, broken strand by strand
	vec3 c2 = pow( fiCor, vec3( 0.8 / max( cd, 0.3 ) ) ); c2 *= 1.0 / ( 1.0 + 2.5 * dot( c2, vec3( 0.333 ) ) ) * ( 1.0 - 0.35 * fiAlvura );
	float TRT = 0.7 * fiG( 0.21, sl + sv - 0.13 + j * 2.2 ) * exp( 17.0 * cf - 16.78 ) * ( 0.35 + 1.3 * qb ) + fiG( 0.24, sl + sv - 0.12 + j * 2.0 ) * 0.055 * ch;
	// through the lock, against the light
	float TT = fiG( 0.17, sl + sv - 0.04 + j ) * exp( - 3.65 * cf - 3.98 ) * 1.6 * mix( 0.10, 1.0, smoothstep( 0.80, 0.12, abs( dot( n, v ) ) ) ); // (only where little hair stands in the way: the edge of the outline is gold, the back of the head stays brown)
	vec3 ct = pow( fiCor, vec3( 0.55 ) );
	float frente = smoothstep( - 0.35, 0.25, nl );
	esp += col * ( ( vec3( R ) + c2 * TRT * 1.5 ) * frente + ct * TT * ( 1.0 - smoothstep( 0.0, 0.7, nl ) * 0.7 ) * smoothstep( - 0.8, - 0.25, nl ) ) * fiLuz * fiLuz * fiBrilho;
	// what goes from strand to strand: the mass seen as a mass, softer than a skin
	float w = saturate( ( nl + 0.45 ) / 1.45 ); w *= w * 1.1; float kj = sqrt( max( 1.0 - sl * sl, 0.0 ) );
	dif += col * fiCor * RECIPROCAL_PI * mix( w, w * kj, 0.45 ) * fiLuz;
}
`;
  const MAPA = `
fiA = texture2D( fiAlbum, vFU ); fiR = texture2D( fiManto, vFU ); fiDele = vFG.w > 0.5; if ( fiDele ) fiA = fiR; // (the ribbons read the album; the mass and the brow, the picture that is the person's own)
float fiTipo = vFG.x * 3.0; bool fiCasco = fiTipo > 0.5 && fiTipo < 1.5; fiR = texture2D( fiRelevo, vFU ); if ( ! fiCasco ) fiR = vec4( 0.5, 0.5, 0.5, 1.0 );
vec2 fiPx = fwidth( vFU ) * vec2( 2048.0, 1024.0 ); float fiLod = max( 0.0, log2( max( max( fiPx.x, fiPx.y ), 1e-4 ) ) );
fiN = fiA.g; fiPara = vFF.w;
float fiCobre = saturate( fiA.a * ( 1.0 + 0.10 * min( fiLod, 4.0 ) ) );
if ( fiFino < 0.5 ) { float g = fiHash( floor( vFF.y * 255.0 ), 5.0 ) - 0.5; fiCobre = saturate( fiCobre + g * 0.2 * smoothstep( 0.0, 0.12, fiCobre ) * ( 1.0 - smoothstep( 0.88, 1.0, fiCobre ) ) ); }
if ( fiTipo > 1.5 && fiTipo < 2.5 ) fiCobre = 1.0 - pow( 1.0 - fiCobre, mix( mix( 3.2, 0.9, saturate( fiPara * 3.3 ) ), 1.3, smoothstep( 0.0, 0.5, vFF.z ) ) ); // (a tuft of lashes is a thing, not a veil: the skin does not show through its root, and its tip ends in nothing — but an old man's, thin and grey, are half lost)
if ( fiCobre < 0.02 ) discard;
// the colour of this strand: from the root to the tip, no two alike; and the white ones among the dark
float fiS = fiHash( floor( vFF.y * 255.0 ), 9.0 ); vec3 fiEsc = mix( fiRaiz, fiPonta, smoothstep( 0.05, 1.0, fiPara ) ) * ( 0.72 + 0.56 * mix( fiN, 0.5, saturate( fiLod * 0.25 ) ) ) * ( 0.90 + 0.20 * fiS );
float fiQ = 0.10 + 0.13 * min( fiLod, 4.0 ); fiAlvura = 1.0 - smoothstep( vFF.z - fiQ, vFF.z + fiQ, fract( fiN + vFF.y * 7.0 ) * 0.999 ); fiAlvura = mix( fiAlvura, vFF.z, saturate( fiLod * 0.3 - 0.3 ) ); fiAlvura *= step( 0.004, vFF.z );
if ( fiDele && vFF.z > 0.0 ) fiAlvura = saturate( ( fiN - 0.10 ) / 0.82 ); // (in the picture of one who has white hair the number says how white: between two strands it is a grey, not a third number)
fiCor = mix( fiEsc, fiAlvo * ( 0.85 + 0.25 * fiN ), fiAlvura );
if ( fiDele ) { float so = 1.0 - smoothstep( 0.12, 0.80, texture2D( fiManto, vFU, 4.0 ).a ); fiCor = mix( fiCor, pow( fiCor, vec3( 0.74, 0.76, 0.80 ) ), so ); } // (a hair alone lets the light through: where they are few they are lighter than in the mass)
fiRente = fiTipo > 2.5 ? 1.0 : 0.0; fiBrilho = fiTipo > 2.5 ? 0.35 : 1.0; if ( fiTipo > 1.5 && fiTipo < 2.5 ) { fiCor *= mix( 0.22, 0.6, vFF.z ); fiBrilho = 0.02; } // (a lash is darker than the hair of the head)
// how much light comes to it: its place in the hair, and its place in its lock
fiLuz = ( fiTipo > 2.5 ? 0.8 : fiTipo > 1.5 ? 0.45 : 1.0 ) * vFF.x * fiR.a * mix( vFF.z > 0.0 && fiTipo < 1.5 ? 0.50 : 0.34, 1.0, smoothstep( 0.05, 0.85, fiA.r ) ); // (short white hair is not deep: less dark between the locks)
diffuseColor = vec4( fiCor, fiCobre );
`;
  const NORMAL = `
normal = normalize( vNormal ); vec3 nonPerturbedNormal2 = normal; fiTg = normalize( vFT );
{ vec3 b = normalize( cross( normal, fiTg ) ); vec3 i = ( fiR.xyz - 0.5 ) * 2.4; float k = ( fiA.b - 0.5 ) * 2.4;
if ( fiDele ) { k += i.z; vec3 t = fiTg, n = normal; fiTg = normalize( t + b * k - n * ( i.x * k + i.y ) ); normal = normalize( n + b * i.x + t * i.y ); } // (the clay's own slopes: across, along, and the way its waves send the strands)
else fiTg = normalize( fiTg + b * k * ( vFG.y - 0.5 ) * 4.0 ); }
`;
  function remendos() {
    return [
      ['v', '#include <common>', '#include <common>' + VERT_P],
      ['v', '#include <begin_vertex>', '#include <begin_vertex>' + VERT + 'vFT = normalize( normalMatrix * gpT );\n'],
      ['v', '#include <defaultnormal_vertex>', 'vec3 transformedNormal = normalMatrix * objectNormal;'], // (the way out of the mass, on both faces of a ribbon)
      ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra + FRAG_P],
      ['f', '#include <map_fragment>', MAPA],
      ['f', '#include <normal_fragment_maps>', NORMAL],
      ...GP.acesaCom('directLight.color *= fiManda( gxWP, gxNW, directLight.direction );'),
      ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', 'fiLuzes( directLight.direction, geometryViewDir, geometryNormal, directLight.color, reflectedLight.directDiffuse, reflectedLight.directSpecular );'],
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', ''],
      // (the sky on it: the mass takes it as a mass, and a wide band of it runs across the strands — under an open sky, blue and from above, brighter than between walls. White hair takes less of the colour of what is round it: he is the same grey man in every light)
      ['p', 'reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', '{ vec3 a = normalize( geometryNormal + ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz * 0.6 ); float sl = dot( fiTg, a ), sv = dot( fiTg, geometryViewDir ), o = fiLuz * fiLuz * fiBrilho; vec3 ir = mix( irradiance, vec3( dot( irradiance, vec3( 0.3333 ) ) ), 0.45 * fiAlvura ); float ar = smoothstep( 0.75, 1.15, ir.b / max( ir.r, 1e-4 ) ), ce = mix( 0.012, 0.032, ar ); reflectedLight.indirectDiffuse += ir * fiCor * RECIPROCAL_PI * fiLuz * mix( 1.4 + 0.65 * ar, 1.15, fiAlvura ); reflectedLight.indirectSpecular += ir * RECIPROCAL_PI * o * ( ce * fiG( 0.24, sl + sv + 0.06 ) + pow( fiCor, vec3( 0.8 ) ) * 0.110 * fiG( 0.42, sl + sv - 0.12 ) ); }'],
    ];
  }
  function material(c, U, fino) {
    const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0, side: X.DoubleSide }); if (fino) { m.transparent = true; m.depthWrite = false; } else m.alphaToCoverage = true;
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, U, { fiFino: { value: fino ? 1 : 0 } }); GP.remenda(sh, remendos()); }; m.customProgramCacheKey = () => 'gp:fios'; return m;
  }
  // (its shadow: as much of it as there is hair — where hair is thin, some of the points pass and some do not, always the same ones, and the light's own softness makes of them a thin shade)
  function sombra(c, U) {
    const X = c.THREE, m = new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking, side: X.DoubleSide }); m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U); GP.remenda(sh, [['v', '#include <common>', '#include <common>' + VERT_P], ['v', '#include <begin_vertex>', '#include <begin_vertex>' + VERT], ['f', '#include <common>', '#include <common>' + FURO], ['f', '#include <map_fragment>', 'if ( ( vFG.w > 0.5 ? texture2D( fiManto, vFU, 1.0 ).a : texture2D( fiAlbum, vFU, 1.0 ).a ) < 0.10 + 0.72 * fiHash( floor( vFU.x * 1024.0 ), floor( vFU.y * 512.0 ) ) ) discard;\n']]); }; m.customProgramCacheKey = () => 'gp:fios-sombra'; return m;
  }

  // the roots: what is seen of the scalp and of a shaven cheek between the hairs — each root a stroke, and the shadow of those still under the skin. A picture on the skin's own triangles, over them
  function raizes(c, d, U, S) {
    const X = c.THREE; if (!S || !d.raiz) return null; const g = new X.BufferGeometry(); for (const k in S.attributes) g.setAttribute(k, S.attributes[k]); for (const k in S.morphAttributes) g.morphAttributes[k] = S.morphAttributes[k]; g.morphTargetsRelative = S.morphTargetsRelative; g.userData = S.userData; g.setIndex(new X.BufferAttribute(GP.abre(d.raiz.i[Math.min(c.nivel, d.raiz.i.length - 1)], Uint32Array), 1));
    const m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), V = Object.assign({ fiMapa: { value: GP.imagem(d.raiz.img, { aniso: 8 }) }, fiBranco: { value: d.cor.branco } }, U);
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, V); GP.remenda(sh, [['v', '#include <common>', '#include <common>\nvarying vec2 vRU;'], ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvRU = uv; transformed += normal * 0.00012;\n'], ['f', '#include <common>', '#include <common>\nvarying vec2 vRU; uniform sampler2D fiMapa; uniform vec3 fiRaiz; uniform vec3 fiAlvo; uniform float fiBranco;'], ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ['f', '#include <map_fragment>', `
vec3 rz = texture2D( fiMapa, vRU ).rgb; float rzB = smoothstep( fiBranco + 0.06, fiBranco - 0.06, rz.g ); float rzS = rz.b * 0.80, rzF = min( rz.r * 1.25, 1.0 );
diffuseColor.a = 1.0 - ( 1.0 - rzS ) * ( 1.0 - rzF ); diffuseColor.rgb = mix( fiRaiz * 1.7 + vec3( 0.012, 0.016, 0.022 ), mix( fiRaiz, fiAlvo * 0.8, rzB ), rzF / max( diffuseColor.a, 1e-3 ) );
`], ...GP.recebe]); }; m.customProgramCacheKey = () => 'gp:fios-raiz'; const o = new X.Mesh(g, m); o.name = 'fios-raiz'; o.userData.semSombra = true; o.updateMorphTargets(); o.renderOrder = 2; return o;
  }

  GP.parte('fios', {
    ordem: 40,
    faz(c) {
      const d = c.pac('fios:' + c.quem), dp = c.pac('pele:' + c.quem); if (!d || !c.pac('fios:album')) return null; const X = c.THREE, olhos = dp && dp.olho && ['e', 'd'].map(k => dp.olho[k].c), daPele = GP.malhaDaPele && GP.malhaDaPele(c), U = { fiAlbum: { value: doAlbum(c) }, fiManto: { value: quadro(c, d.manto) }, fiRelevo: { value: d.relevo ? quadro(c, d.relevo) : liso(c) }, fiRaiz: cor(d.cor.raiz), fiPonta: cor(d.cor.ponta), fiAlvo: cor(d.cor.alvo) }, s = sombra(c, U), S = [], z = raizes(c, d, U, daPele); if (z) S.push(z);
      for (const p of ['cabelo', 'rosto']) { const q = d[p] && d[p][Math.min(c.nivel, d[p].length - 1)]; if (!q) continue; const feita = q => segue(c, geometria(c, q), q, daPele, olhos), o = new X.Mesh(feita(q), material(c, U, p === 'rosto')); o.name = 'fios-' + p; if (p === 'rosto') o.renderOrder = 3; o.userData.sombra = s; o.customDepthMaterial = s; if (c.nivel !== 2 && d[p][2]) o.userData.dobro = p === 'cabelo' ? afunda(feita(d[p][2]), 0.0025) : feita(d[p][2]); S.push(o); }   // (dobro: the light double that throws its shade, pele-malha.js; that of the mass stands a little inside it, or its few flat pieces would cut the round one here and there)
      const daMao = !c.nivel && d.braco && GP.malhaDe(c, 'bracos'); if (daMao) { const o = new X.Mesh(segue(c, geometria(c, d.braco), d.braco, daMao), material(c, U, true)); o.name = 'fios-braco'; o.renderOrder = 3; o.userData.semSombra = true; S.push(o); }
      return S;
    },
    cada(c) {
      const a = (c.vida && c.vida.ombros) || 0; c.grupo.traverse(o => {
        if ((o.name === 'fios-rosto' || o.name === 'fios-raiz') && GP.vidaDaPele) GP.vidaDaPele(o, c.vida);
        if (o.name === 'fios-braco' && o.geometry.morphAttributes.position) { if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary; if (D.ombros !== undefined) { w[D.ombros] = a; w[D.ombros2] = a * a; } if (D.respira !== undefined) w[D.respira] = (c.vida && c.vida.respira) || 0; } }); // (as the arm itself, bracos.js)
    },
  });
})();
