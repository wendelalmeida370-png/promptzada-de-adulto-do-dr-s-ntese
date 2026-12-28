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
  // (the album: its smaller versions come made — what the card would make thins the strands)
  function album(c) {
    const X = c.THREE, d = c.pac('fios:album'), t = new X.DataTexture(null, d.largo, d.alto, X.RGBAFormat, X.UnsignedByteType); t.generateMipmaps = false; t.minFilter = X.LinearMipmapLinearFilter; t.magFilter = X.LinearFilter; t.wrapS = t.wrapT = X.ClampToEdgeWrapping; t.anisotropy = 8; t.colorSpace = X.NoColorSpace; t.flipY = false;
    const abre = async s => new Uint8Array(await new Response(new Blob([GP.abre(s)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
    GP.usa.push(t); GP.espera.push(Promise.all(d.niveis.map(async n => ({ data: await abre(n.z), width: n.w, height: n.h }))).then(M => { t.mipmaps = M; t.image = { data: M[0].data, width: d.largo, height: d.alto }; t.needsUpdate = true; })); return t;
  }
  let guarda = null; const doAlbum = c => { if (!guarda || guarda.p !== GP.pedido) guarda = { p: GP.pedido, t: album(c) }; return guarda.t; };

  function geometria(c, d) {
    const X = c.THREE, n = d.nv, g = new X.BufferGeometry(), q = GP.abre(d.v, Uint16Array), p = new Float32Array(n * 3); for (let k = 0; k < 3; k++) { const a = d.caixa[k], s = (d.caixa[k + 3] - a) / 65535; for (let i = 0; i < n; i++) p[i * 3 + k] = a + q[i * 3 + k] * s; }
    const at = (nome, b, k) => g.setAttribute(nome, new X.BufferAttribute(b, k, true)); g.setAttribute('position', new X.BufferAttribute(p, 3)); at('normal', GP.abre(d.n, Int8Array), 3); at('gpT', GP.abre(d.t, Int8Array), 3); at('uv', GP.abre(d.uv, Uint16Array), 2); at('gpF', GP.abre(d.f, Uint8Array), 4); at('gpG', GP.abre(d.g, Uint8Array), 4); g.setIndex(new X.BufferAttribute(GP.abre(d.i, Uint32Array), 1));
    if (d.formas) { g.morphAttributes.position = Object.keys(d.formas).map(k => { const f = d.formas[k], w = GP.abre(f.d, Int16Array), a = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) a[i] = w[i] * f.e; const b = new X.BufferAttribute(a, 3); b.name = k; return b; }); g.morphTargetsRelative = true; }
    return g;
  }

  const VERT_P = `
attribute vec3 gpT; attribute vec4 gpF; attribute vec4 gpG;
varying vec3 vFT; varying vec2 vFU; varying vec4 vFF; varying vec4 vFG;
`, VERT = `
vFU = uv; vFF = gpF; vFG = gpG;
`, FURO = `
uniform sampler2D fiAlbum; varying vec2 vFU; varying vec4 vFF; varying vec4 vFG;
float fiHash( float a, float b ) { return fract( sin( a * 127.1 + b * 311.7 ) * 43758.5453 ); }
`;
  const FRAG_P = FURO + `
varying vec3 vFT;
uniform vec3 fiRaiz; uniform vec3 fiPonta; uniform vec3 fiAlvo; uniform float fiFino;
vec3 fiTg; vec4 fiA; float fiN; float fiLuz; float fiPara; vec3 fiCor; float fiAlvura; float fiBrilho; float fiRente;
// (light in the hair: what stands before the point, as a thickness — it dies little by little, the blue first)
vec3 fiPassa( vec3 p, vec3 n ) {
	if ( gpK.x < 0.5 ) return vec3( 1.0 );
	vec3 u = gpUV( p + n * gpK.y * 0.8 ); if ( u.x <= 0.0 || u.y <= 0.0 || u.x >= 1.0 || u.y >= 1.0 || u.z >= 1.0 ) return vec3( 1.0 );
	float a = gpGrao( gl_FragCoord.xy ) * 6.2831853; mat2 R = mat2( cos( a ), sin( a ), - sin( a ), cos( a ) ); vec3 s = vec3( 0.0 ); float z = gpZ( u.z );
	vec3 k = mix( vec3( 230.0, 330.0, 430.0 ), vec3( 120.0, 128.0, 140.0 ), fiAlvura );
	for ( int i = 0; i < 12; i ++ ) { float f = float( i ) + 0.5, r = sqrt( f / 12.0 ), t = f * 2.3999632; vec2 o = R * vec2( cos( t ), sin( t ) ) * r * 2.6 / 1024.0; float d = max( z - gpZ( texture2D( gpMapa, u.xy + o ).r ) - 0.0004 * gpK.z, 0.0 ); s += exp( - k * d ) * step( d, 0.09 ); }
	return s / 12.0;
}
vec3 fiManda( vec3 p, vec3 n, vec3 L ) { vec3 w = ( vec4( L, 0.0 ) * viewMatrix ).xyz, m = gpLuz.w > 0.5 ? normalize( gpLuz.xyz - p ) : gpLuz.xyz; return dot( w, m ) > 0.996 ? fiPassa( p, n ) : vec3( 1.0 ); }
// (by a flame a grey hair is still grey: part of the orange is taken out of the light, as the skin takes it)
vec3 fiOuro( vec3 c ) { return gpLuz.w > 0.5 ? mix( c, vec3( dot( c, vec3( 0.30, 0.59, 0.11 ) ) ), 0.42 ) : c; }
float fiG( float b, float x ) { return exp( - 0.5 * x * x / ( b * b ) ) / ( 2.5066 * b ); }
// (one light on a strand — Marschner's three ways, in Karis's short form: v is the way to the eye, l to the light)
void fiLuzes( vec3 l, vec3 v, vec3 n, vec3 col, inout vec3 dif, inout vec3 esp ) {
	float sl = clamp( dot( fiTg, l ), - 1.0, 1.0 ), sv = clamp( dot( fiTg, v ), - 1.0, 1.0 ), cd = cos( 0.5 * abs( asin( sv ) - asin( sl ) ) );
	vec3 lp = l - fiTg * sl, vp = v - fiTg * sv; float cf = dot( lp, vp ) * inversesqrt( dot( lp, lp ) * dot( vp, vp ) + 1e-4 ), ch = sqrt( saturate( 0.5 + 0.5 * cf ) );
	float j = ( fiN - 0.5 ) * 0.10, nl = dot( n, l ); col = fiOuro( col ) * mix( 1.0, smoothstep( - 0.10, 0.34, nl ), fiRente ); // (a shaven hair stands a millimetre out of the cheek: where the cheek has turned from the light, so has it)
	// the first: white, narrow, toward the root
	float f1 = 0.046 + 0.954 * pow( 1.0 - sqrt( saturate( 0.5 + 0.5 * dot( v, l ) ) ), 5.0 );
	float R = fiG( 0.115, sl + sv + 0.085 + j ) * 0.25 * ch * f1 * ( 1.9 - 0.9 * fiAlvura );
	// the second: the colour of the strand, wider, toward the tip, broken strand by strand
	vec3 c2 = pow( fiCor, vec3( 0.8 / max( cd, 0.3 ) ) ); c2 *= 1.0 / ( 1.0 + 2.5 * dot( c2, vec3( 0.333 ) ) ) * ( 1.0 - 0.35 * fiAlvura );
	float TRT = 0.7 * fiG( 0.21, sl + sv - 0.13 + j * 2.2 ) * exp( 17.0 * cf - 16.78 ) * ( 0.35 + 1.3 * fiHash( floor( fiN * 23.0 ), 3.0 ) ) + fiG( 0.24, sl + sv - 0.12 + j * 2.0 ) * 0.055 * ch;
	// through the lock, against the light
	float TT = fiG( 0.17, sl + sv - 0.04 + j ) * exp( - 3.65 * cf - 3.98 ) * 1.6;
	vec3 ct = pow( fiCor, vec3( 0.55 ) );
	float frente = smoothstep( - 0.35, 0.25, nl );
	esp += col * ( ( vec3( R ) + c2 * TRT * 1.5 ) * frente + ct * TT * ( 1.0 - smoothstep( 0.0, 0.7, nl ) * 0.7 ) * smoothstep( - 0.8, - 0.25, nl ) ) * fiLuz * fiLuz * fiBrilho;
	// what goes from strand to strand: the mass seen as a mass, softer than a skin
	float w = saturate( ( nl + 0.45 ) / 1.45 ); w *= w * 1.1; float kj = sqrt( max( 1.0 - sl * sl, 0.0 ) );
	dif += col * fiCor * RECIPROCAL_PI * mix( w, w * kj, 0.45 ) * fiLuz;
}
`;
  const MAPA = `
fiA = texture2D( fiAlbum, vFU ); float fiTipo = vFG.x * 3.0; bool fiCasco = fiTipo > 0.5 && fiTipo < 1.5;
vec2 fiPx = fwidth( vFU ) * vec2( 2048.0, 1024.0 ); float fiLod = max( 0.0, log2( max( max( fiPx.x, fiPx.y ), 1e-4 ) ) );
fiN = fiA.g; fiPara = vFF.w;
float fiCobre = fiCasco ? 1.0 : saturate( fiA.a * ( 1.0 + 0.10 * min( fiLod, 4.0 ) ) );
if ( fiFino < 0.5 ) { float g = fiHash( floor( vFF.y * 255.0 ), 5.0 ) - 0.5; fiCobre = saturate( fiCobre + g * 0.2 * smoothstep( 0.0, 0.12, fiCobre ) * ( 1.0 - smoothstep( 0.88, 1.0, fiCobre ) ) ); }
if ( fiTipo > 1.5 && fiTipo < 2.5 ) fiCobre = 1.0 - pow( 1.0 - fiCobre, mix( mix( 3.2, 0.9, saturate( fiPara * 3.3 ) ), 1.3, smoothstep( 0.0, 0.5, vFF.z ) ) ); // (a tuft of lashes is a thing, not a veil: the skin does not show through its root, and its tip ends in nothing — but an old man's, thin and grey, are half lost)
if ( fiCobre < 0.02 ) discard;
// the colour of this strand: from the root to the tip, no two alike; and the white ones among the dark
float fiS = fiHash( floor( vFF.y * 255.0 ), 9.0 ); vec3 fiEsc = mix( fiRaiz, fiPonta, smoothstep( 0.05, 1.0, fiPara ) ) * ( 0.72 + 0.56 * mix( fiN, 0.5, saturate( fiLod * 0.25 ) ) ) * ( 0.90 + 0.20 * fiS );
float fiQ = 0.10 + 0.13 * min( fiLod, 4.0 ); fiAlvura = 1.0 - smoothstep( vFF.z - fiQ, vFF.z + fiQ, fract( fiN * 7.0 + vFF.y ) * 0.999 ); fiAlvura = mix( fiAlvura, vFF.z, saturate( fiLod * 0.3 - 0.3 ) ); fiAlvura *= step( 0.004, vFF.z );
fiCor = mix( fiEsc, fiAlvo * ( 0.85 + 0.25 * fiN ), fiAlvura );
fiRente = fiTipo > 2.5 ? 1.0 : 0.0; fiBrilho = 1.0; if ( fiTipo > 1.5 && fiTipo < 2.5 ) { fiCor *= mix( 0.22, 0.6, vFF.z ); fiBrilho = 0.02; } // (a lash is darker than the hair of the head)
// how much light comes to it: its place in the hair, and its place in its lock
fiLuz = ( fiTipo > 2.5 ? 0.8 : fiTipo > 1.5 ? 0.45 : 1.0 ) * vFF.x * mix( 0.34, 1.0, smoothstep( 0.05, 0.85, fiCasco ? fiA.r * 0.6 : fiA.r ) );
diffuseColor = vec4( fiCor, fiCobre );
`;
  const NORMAL = `
normal = normalize( vNormal ); vec3 nonPerturbedNormal2 = normal; fiTg = normalize( vFT );
{ vec3 b = normalize( cross( normal, fiTg ) ); fiTg = normalize( fiTg + b * ( fiA.b - 0.5 ) * 2.4 * ( vFG.y - 0.5 ) * 4.0 ); }
`;
  function remendos() {
    return [
      ['v', '#include <common>', '#include <common>' + VERT_P],
      ['v', '#include <begin_vertex>', '#include <begin_vertex>' + VERT + 'vFT = normalize( normalMatrix * gpT );\n'],
      ['v', '#include <defaultnormal_vertex>', 'vec3 transformedNormal = normalMatrix * objectNormal;'], // (the way out of the mass, on both faces of a ribbon)
      ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra + FRAG_P],
      ['f', '#include <map_fragment>', MAPA],
      ['f', '#include <normal_fragment_maps>', NORMAL],
      ['l', 'directLight.color *= gxKS;', 'directLight.color *= gxKS * fiManda( gxWP, gxNW, directLight.direction );'],
      ['l', 'UNROLLED_LOOP_INDEX, gxWP, gxNW );', 'UNROLLED_LOOP_INDEX, gxWP, gxNW ) * fiManda( gxWP, gxNW, directLight.direction );'],
      ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', 'fiLuzes( directLight.direction, geometryViewDir, geometryNormal, directLight.color, reflectedLight.directDiffuse, reflectedLight.directSpecular );'],
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', ''],
      // (the sky on it: the mass takes it as a mass, and a wide band of it runs across the strands)
      ['p', 'reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', '{ vec3 a = normalize( geometryNormal + ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz * 0.6 ); float sl = dot( fiTg, a ), sv = dot( fiTg, geometryViewDir ), o = fiLuz * fiLuz * fiBrilho; vec3 ir = fiOuro( irradiance ); reflectedLight.indirectDiffuse += ir * fiCor * RECIPROCAL_PI * fiLuz * mix( 0.8, 1.15, fiAlvura ); reflectedLight.indirectSpecular += ir * RECIPROCAL_PI * o * ( 0.020 * fiG( 0.30, sl + sv + 0.06 ) + pow( fiCor, vec3( 0.7 ) ) * 0.10 * fiG( 0.42, sl + sv - 0.12 ) ); }'],
    ];
  }
  function material(c, U, fino) {
    const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0, side: X.DoubleSide }); if (fino) { m.transparent = true; m.depthWrite = false; } else m.alphaToCoverage = true;
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, U, { fiFino: { value: fino ? 1 : 0 } }); GP.remenda(sh, remendos()); }; m.customProgramCacheKey = () => 'gp:fios'; return m;
  }
  // (its shadow: the strands, not the ribbon — a cut that half a cover passes)
  function sombra(c, U) {
    const X = c.THREE, m = new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking, side: X.DoubleSide }); m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U); GP.remenda(sh, [['v', '#include <common>', '#include <common>' + VERT_P], ['v', '#include <begin_vertex>', '#include <begin_vertex>' + VERT], ['f', '#include <common>', '#include <common>' + FURO], ['f', '#include <map_fragment>', 'if ( abs( vFG.x * 3.0 - 1.0 ) > 0.5 && texture2D( fiAlbum, vFU, 1.0 ).a < 0.42 ) discard;\n']]); }; m.customProgramCacheKey = () => 'gp:fios-sombra'; return m;
  }

  // the roots: what is seen of the scalp and of a shaven cheek between the hairs — each root a stroke, and the shadow of those still under the skin. A picture on the skin's own triangles, over them
  function raizes(c, d, U) {
    const X = c.THREE, g = GP.malhaDaPele && GP.malhaDaPele(c); if (!g || !d.raiz) return null; g.setIndex(new X.BufferAttribute(GP.abre(d.raiz.i, Uint32Array), 1));
    const m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), V = Object.assign({ fiMapa: { value: GP.imagem(d.raiz.img, { aniso: 8 }) }, fiBranco: { value: d.cor.branco } }, U);
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, V); GP.remenda(sh, [['v', '#include <common>', '#include <common>\nvarying vec2 vRU;'], ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvRU = uv; transformed += normal * 0.00012;\n'], ['f', '#include <common>', '#include <common>\nvarying vec2 vRU; uniform sampler2D fiMapa; uniform vec3 fiRaiz; uniform vec3 fiAlvo; uniform float fiBranco;'], ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ['f', '#include <map_fragment>', `
vec3 rz = texture2D( fiMapa, vRU ).rgb; float rzB = smoothstep( fiBranco + 0.06, fiBranco - 0.06, rz.g ); float rzS = rz.b * 0.80, rzF = min( rz.r * 1.25, 1.0 );
diffuseColor.a = 1.0 - ( 1.0 - rzS ) * ( 1.0 - rzF ); diffuseColor.rgb = mix( fiRaiz * 1.7 + vec3( 0.012, 0.016, 0.022 ), mix( fiRaiz, fiAlvo * 0.8, rzB ), rzF / max( diffuseColor.a, 1e-3 ) );
`], ...GP.recebe]); }; m.customProgramCacheKey = () => 'gp:fios-raiz'; const o = new X.Mesh(g, m); o.name = 'fios-raiz'; o.userData.semSombra = true; o.updateMorphTargets(); o.renderOrder = 2; return o;
  }

  GP.parte('fios', {
    ordem: 40,
    faz(c) {
      const d = c.pac('fios:' + c.quem); if (!d || !c.pac('fios:album')) return null; const X = c.THREE, U = { fiAlbum: { value: doAlbum(c) }, fiRaiz: cor(d.cor.raiz), fiPonta: cor(d.cor.ponta), fiAlvo: cor(d.cor.alvo) }, s = sombra(c, U), S = [], z = raizes(c, d, U); if (z) S.push(z);
      for (const p of ['cabelo', 'rosto']) { const q = d[p] && d[p][Math.min(c.nivel, d[p].length - 1)]; if (!q) continue; const o = new X.Mesh(geometria(c, q), material(c, U, p === 'rosto')); o.name = 'fios-' + p; if (p === 'rosto') o.renderOrder = 3; o.userData.sombra = s; o.customDepthMaterial = s; if (q.formas) o.updateMorphTargets(); S.push(o); }
      return S;
    },
    cada(c) { c.grupo.traverse(o => { if ((o.name === 'fios-rosto' || o.name === 'fios-raiz') && GP.vidaDaPele) GP.vidaDaPele(o, c.vida); }); },
  });
})();
