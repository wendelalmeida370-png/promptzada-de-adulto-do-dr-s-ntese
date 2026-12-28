// pano: a lã da túnica de cada um (o pacote é do pano.py: a malha leve, o relevo das dobras com o céu que cada ponto vê, o tom do banho, o fio
// e, na dela, a barra tecida). Lã não tem brilho: tem pelo. A luz entra nela, sai tingida e acende a beirada; o fundo de uma dobra é escuro e
// QUENTE, com a cor da própria lã; o fio se vê a um metro e some sozinho aos três (os níveis da figura). Quatro imagens, uma chamada por pessoa.
// Os números de cada um estão no COR. Quem mexe na pessoa muda-os aqui; a forma, no GENTE do pano.py.
(function () {
  const GP = window.__GP;
  // cor: the wool (linear); palida: where the sun and the wash took it; fundo: what the light becomes in a fold; pelo: the loose hair against the light
  const COR = {
    pai: { cor: [0.192, 0.138, 0.105], palida: [0.325, 0.255, 0.208], fundo: [1.0, 0.765, 0.60], pelo: [0.62, 0.50, 0.37], fio: 0.85, linha: [0.36, 0.29, 0.21], corda: [0.30, 0.215, 0.125], gasto: 1.0, cerzido: [-0.140, 0.070, 0.014, 0.011] },
    filha: { cor: [0.160, 0.044, 0.037], palida: [0.335, 0.168, 0.140], fundo: [1.0, 0.58, 0.52], pelo: [0.58, 0.37, 0.32], fio: 0.7, linha: [0.42, 0.13, 0.08], corda: [0.42, 0.33, 0.22], gasto: 0.35, cerzido: [9, 9, 1, 1] },
  };
  const PARS = `
varying vec2 vCu; varying float vBo; uniform sampler2D pnTom; uniform sampler2D pnFio; uniform sampler2D pnBar;
uniform vec4 pnA; uniform vec4 pnB; uniform vec4 pnC; uniform vec4 pnD; uniform vec3 pnCor; uniform vec3 pnPal; uniform vec3 pnFun; uniform vec3 pnPel; uniform vec3 pnLin; uniform vec3 pnCrd;
// pnA: points of the picture a metre, the width of the cloth, its length, the margin; pnB: half the slit, the depth of the sleeve, the side of the square of thread, how deep the thread
// pnC: the border's height and length (0: none), how worn, 1/side of the picture; pnD: the darn
float pnAO; vec3 pnTon; vec2 pnInc; float pnRol; float pnOrla;
float pnH( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float pnR( float x ) { float i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f ); return mix( pnH( vec2( i, 3.0 ) ), pnH( vec2( i + 1.0, 3.0 ) ), f ); }
`;
  // the matter, before the light: the place on the cloth in metres, its thread, its bath, its edge
  const MAPA = `
	// (the halo of the nap where a fold turns away within a point or two of the picture is a row of light dots, a seam that is not there: it stays where the picture can hold it)
	pnOrla = 1.0 - smoothstep( 0.05, 0.22, length( fwidth( vNormal ) ) );
	vec4 pnRel = texture2D( normalMap, vCu ); vec3 pnT3 = texture2D( pnTom, vCu ).rgb; pnAO = pnRel.b; pnRol = vBo > 0.5 ? 1.0 : 0.0; pnInc = vec2( 0.0 );
	vec2 cm = ( vCu / pnC.w - pnA.w ) / pnA.x; cm.y -= step( 0.5, vCu.y ) * 0.5 / pnC.w / pnA.x; cm.x -= pnA.y * 0.5; float pnAx = abs( cm.x );
	if ( vBo > 1.5 ) {
		// (the cord: three strands that turn round it, spun of the same wool undyed)
		float s = vCu.x * 62.0 + vCu.y * 3.0, f = fract( s ) - 0.5, h = sqrt( max( 1.0 - f * f * 3.6, 0.05 ) ); pnInc = vec2( f * 1.1, f * 0.7 ); pnAO = 0.62 * mix( 0.45, 1.0, h ); float fb = 0.5 + 0.5 * sin( ( vCu.y * 3.0 - vCu.x * 62.0 ) * 21.0 );
		pnTon = pnCrd * mix( 0.55, 1.12, h ) * mix( 0.9, 1.08, fb ) * ( 0.85 + 0.3 * pnR( vCu.x * 160.0 + floor( s ) * 7.0 ) );
	} else {
		vec4 fi = texture2D( pnFio, cm / pnB.z ); float tom = exp( ( pnT3.r - 0.5 ) * 1.05 ), pal = clamp( pnT3.g, 0.0, 1.0 ); vec3 c = mix( pnCor, pnPal, pal * 0.62 ) * tom; float vf = smoothstep( 1.0, 2.9, ( pnC.x > 0.0 ? 0.00085 : 0.00125 ) / max( mix( min( length( dFdx( cm ) ), length( dFdy( cm ) ) ), max( length( dFdx( cm ) ), length( dFdy( cm ) ) ), 0.3 ), 1e-6 ) ), f2 = mix( 1.0, fi.b * 2.0, 0.07 + 0.93 * vf );
		// (how far the hem is: the neck, the sleeves, the foot)
		float dg = pnAx < pnB.x ? cm.y : length( vec2( pnAx - pnB.x, cm.y ) ), dm = cm.y < pnB.y ? pnA.y * 0.5 - pnAx : 9.0, db = pnA.z - cm.y, d = min( dg, min( dm, db ) ), s = dg < min( dm, db ) ? cm.x : dm < db ? cm.y : cm.x;
		vec2 inc = ( fi.xy * 2.0 - 1.0 ) * pnB.w * ( 0.12 + 0.88 * vf );
		// (the darn: another thread half as thick again, over and under, by a hand in a hurry: a shade paler than the cloth and no more, each thread left off where it liked, and the wool round it drawn in a little)
		vec2 q = ( cm - pnD.xy ) / pnD.zw, gd = cm / 0.00095, gi = floor( gd ); float re = max( abs( q.x ) + ( pnH( vec2( gi.y, 5.0 ) ) - 0.3 ) * 0.42 + ( pnR( cm.y * 260.0 ) - 0.5 ) * 0.5, abs( q.y ) + ( pnH( vec2( gi.x, 9.0 ) ) - 0.3 ) * 0.46 + ( pnR( cm.x * 260.0 + 31.0 ) - 0.5 ) * 0.5 ), ce = step( re, 1.0 ) * step( vCu.y, 0.5 );
		if ( ce > 0.5 ) { vec2 e = fract( gd ) - 0.5; float k = step( 0.5, fract( ( gi.x + gi.y ) * 0.5 ) ), a = k > 0.5 ? e.x : e.y, b = k > 0.5 ? e.y : e.x, px = 0.00095 / max( length( fwidth( cm ) ), 1e-6 ), viz = smoothstep( 1.0, 2.6, px ); vec2 n = k > 0.5 ? vec2( a * 1.3, b * 0.7 ) : vec2( b * 0.7, a * 1.3 ); inc = mix( vec2( 0.0 ), n * 0.8, viz ); c *= vec3( 1.11, 1.10, 1.07 ) * ( 0.95 + 0.10 * pnH( k > 0.5 ? vec2( gi.x, 1.0 ) : vec2( gi.y, 2.0 ) ) ); f2 = mix( 1.0, 1.10 - 1.1 * a * a - 0.4 * b * b, viz ); }
		else if ( vCu.y < 0.5 && re < 2.2 ) inc += q / max( length( q ), 0.2 ) * 0.10 * sin( atan( q.y, q.x ) * 7.0 + 1.3 ) * exp( - ( re - 1.0 ) * 3.2 );
		// (the border: tablet woven, sewn on)
		if ( pnC.x > 0.0 && cm.y < pnC.x && pnAx < pnB.x + 0.024 ) { vec3 bc = texture2D( pnBar, vec2( cm.x / pnC.y, cm.y / pnC.x ) ).rgb; c = mix( bc, pnCor * 1.25, 0.16 ) * mix( 1.0, tom, 0.8 ); c = mix( c, c * 1.25 + 0.012, pal * 0.5 ); f2 = mix( 1.0, f2, 0.25 ); inc *= 0.35; float r = min( pnC.x - cm.y, pnB.x + 0.024 - pnAx ); inc.y += - 0.55 * ( 1.0 - smoothstep( 0.0, 0.0016, r ) ); pnAO *= mix( 0.8, 1.0, smoothstep( 0.0, 0.0018, r ) ); }
		else if ( pnC.x > 0.0 && cm.y < pnC.x + 0.0025 && pnAx < pnB.x + 0.026 ) pnAO *= 0.62;
		// (the hem turned in: a low step, and the small slanting stitches that hold it)
		float larg = pnC.x > 0.0 && dg < 0.02 ? 0.0055 : 0.0125, st = d - larg, passo = s / 0.0066 + st * 95.0, vz = smoothstep( 0.9, 2.6, 0.0016 / max( length( fwidth( cm ) ), 1e-6 ) );
		if ( d < 0.03 && pnRol < 0.5 ) { float sulco = exp( - st * st / 1.4e-6 ); float pt = ( 1.0 - smoothstep( 0.0014, 0.0024, abs( st ) ) ) * ( 1.0 - smoothstep( 0.2, 0.34, abs( fract( passo ) - 0.5 ) ) ); pnAO *= 1.0 - 0.30 * sulco; pt *= mix( 0.35, 1.0, vz ); c = mix( c, pnLin * 1.12, pt * 0.8 ); f2 = mix( f2, 1.0, pt * 0.7 ); }
		// (the edge that hands and years have rubbed: paler, its nap gone, here and there almost through)
		float gg = pnC.z * ( 1.0 - smoothstep( 0.0, 0.011, d + pnRol * 0.0 ) ) * ( 0.28 + 0.6 * pnR( s * 60.0 ) ); if ( pnRol > 0.5 ) gg = pnC.z * ( 0.28 + 0.34 * pnR( s * 60.0 ) ); c = mix( c, pnPal * 1.12, clamp( gg, 0.0, 0.62 ) );
		if ( pnRol > 0.5 && ! gl_FrontFacing ) pnAO *= 0.6;
		if ( pnRol > 0.5 ) { f2 = mix( 1.0, f2, 0.22 ); inc *= 0.3; }   // (round the edge the cloth is one place of the picture drawn out: each thread was a white tooth there)
		pnTon = c * f2; pnInc = inc;
	}
	diffuseColor.rgb = pnTon;
`;
  const RELEVO = `
	{
		vec3 m = vec3( pnRel.xy * 2.0 - 1.0, 0.0 ); if ( vBo > 0.5 ) m = vec3( 0.0 ); m.z = sqrt( max( 1.0 - dot( m.xy, m.xy ), 0.02 ) ); m = normalize( vec3( m.xy + pnInc * m.z, m.z ) );
		normal = normalize( tbn * m );
		#ifdef DOUBLE_SIDED
		if ( vBo < 0.5 && ! gl_FrontFacing ) pnAO *= mix( 0.78, 0.35, smoothstep( 0.0, 0.07, length( vec2( max( pnAx - pnB.x, 0.0 ), cm.y ) ) ) );
		#endif
	}
`;
  const DIRETA = `
	float pnNL = dot( geometryNormal, directLight.direction ), pnNV = saturate( dot( geometryNormal, geometryViewDir ) ); vec3 pnLz = directLight.color * mix( 1.0, smoothstep( 0.05, 0.55, pnAO ), 0.65 );
	// (by a flame the wool keeps its own dye: a part of the orange out of the light, as from the skin and the hair — less, so the face stays the warm one)
	if ( gpLuz.w > 0.5 ) pnLz = mix( pnLz, vec3( dot( pnLz, vec3( 0.30, 0.59, 0.11 ) ) ) * 0.94, 0.32 );
	// (the light goes into the nap and comes out a little past the edge of the shade, with the wool's own colour)
	float pnD0 = saturate( ( pnNL + 0.24 ) / 1.24 ); vec3 pnBd = mix( pnFun * 1.02, vec3( 1.0 ), smoothstep( - 0.05, 0.42, pnNL ) ); reflectedLight.directDiffuse += pnLz * pnD0 * pnD0 * 0.96 * pnBd * BRDF_Lambert( material.diffuseColor );
	// (the hair that stands on it: a halo where the eye skims the cloth, strongest when the lamp is behind)
	{ vec3 hh = normalize( directLight.direction + geometryViewDir ); float nh = saturate( dot( geometryNormal, hh ) ), sn = sqrt( max( 1.0 - nh * nh, 0.0 ) ), ch = ( 2.0 + 1.0 / 0.42 ) * pow( sn, 1.0 / 0.42 ) * 0.15915494, nl = saturate( pnNL ), vv = 1.0 / ( 4.0 * ( nl + pnNV - nl * pnNV ) + 0.12 );
	float rim = pow( 1.0 - pnNV, 3.2 ) * pnOrla, tras = pow( saturate( - dot( directLight.direction, geometryViewDir ) ), 2.0 ); reflectedLight.directSpecular += pnLz * pnPel * ( ch * vv * nl * 0.62 + rim * ( 0.055 + 0.42 * tras ) * smoothstep( - 0.75, 0.25, pnNL ) ); }
`;
  // the light of the room: into the folds with the colour of what it was thrown back by, and on the nap at the edge
  const SALA = `
	{
		vec3 al = min( material.diffuseColor * 1.15, vec3( 0.9 ) ), mb = max( vec3( 0.09 + 0.91 * pnAO ), ( ( pnAO * ( 2.0404 * al - 0.3324 ) + ( - 4.7951 * al + 0.6417 ) ) * pnAO + ( 2.7552 * al + 0.6903 ) ) * pnAO ); float nv = saturate( dot( geometryNormal, geometryViewDir ) );
		vec3 irr = reflectedLight.indirectDiffuse / max( material.diffuseColor, vec3( 0.02 ) ); reflectedLight.indirectDiffuse *= mb * mix( pnFun, vec3( 1.0 ), smoothstep( 0.1, 1.15, pnAO ) );
		if ( gpLuz.w > 0.5 ) { vec3 b = reflectedLight.indirectDiffuse / max( material.diffuseColor, vec3( 0.02 ) ); reflectedLight.indirectDiffuse = mix( b, vec3( dot( b, vec3( 0.30, 0.59, 0.11 ) ) ), 0.32 ) * max( material.diffuseColor, vec3( 0.02 ) ); }
		reflectedLight.indirectSpecular = irr * pnPel * pow( 1.0 - nv, 3.0 ) * 0.30 * pnAO * pnOrla;
	}
`;
  // (it looks at the second shadow from a little off itself, the more the light skims it: its own triangles leave no scratch, and the folds' shade is the sky's, baked)
  const RECEBE = () => GP.recebe.map(([q, a, b]) => [q, a, b.replace('gpManda( gxWP, gxNW, directLight.direction )', 'mix( 1.0, gpManda( gxWP + gxNW * mix( 0.014, 0.003, smoothstep( 0.1, 0.8, dot( normal, directLight.direction ) ) ), gxNW, directLight.direction ), 1.0 - 0.45 * smoothstep( 0.3, 0.8, pnAO ) )')]);
  function material(c, d) {
    const X = c.THREE, k = COR[c.quem], v3 = a => ({ value: new X.Vector3(...a) }), v4 = (...a) => ({ value: new X.Vector4(...a) }); const barra = d.barra ? GP.imagem(d.barra, { cor: 1, repete: 1 }) : new X.DataTexture(new Uint8Array([90, 40, 30, 255]), 1, 1); if (!d.barra) barra.needsUpdate = true;
    const m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0, side: X.DoubleSide, normalMap: GP.imagem(d.relevo, { aniso: 8 }) });
    const U = { pnTom: { value: GP.imagem(d.tom, {}) }, pnFio: { value: GP.imagem(d.trama, { repete: 1, aniso: 8 }) }, pnBar: { value: barra }, pnA: v4(d.S, d.larg, d.desce, d.marg), pnB: v4(d.fenda, d.manga, d.tramaMM / 1000, k.fio), pnC: v4(d.barra ? d.barraMM[0] / 1000 : 0, d.barra ? d.barraMM[1] / 1000 : 1, k.gasto, 1 / d.lado), pnD: v4(...k.cerzido), pnCor: v3(k.cor), pnPal: v3(k.palida), pnFun: v3(k.fundo), pnPel: v3(k.pelo), pnLin: v3(k.linha), pnCrd: v3(k.corda), pnSop: { value: 0 } }; m.userData.U = U;
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, U); GP.remenda(sh, [
      ['v', '#include <common>', '#include <common>\nattribute float gpBorda;\nuniform float pnSop;\nvarying vec2 vCu;\nvarying float vBo;'],
      // (it breathes with who wears it: the chest comes out and up by a few millimetres, the shoulders less)
      ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvCu = uv; vBo = gpBorda; { vec3 q = ( position - vec3( 0.0, 1.36, 0.06 ) ) / vec3( 0.20, 0.17, 0.16 ); transformed += vec3( 0.0, 0.35, 1.0 ) * pnSop * exp( - dot( q, q ) ); }'],
      ['f', '#include <common>', '#include <common>\n' + PARS],
      ['f', '#include <map_fragment>', MAPA],
      ['f', '#include <normal_fragment_maps>', RELEVO],
      ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...RECEBE(),
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', DIRETA],
      ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', ''],
      ['f', '#include <aomap_fragment>', SALA],
    ]); }; m.customProgramCacheKey = () => 'gp:pano'; return m;
  }
  // (where the wool lies near the skin, little of the sky comes in between: how near, for each point of the skin — 1 touching, gone at four centimetres. Measured once, at rest)
  function encosto(pele, p, I) {
    const v = pele.geometry.attributes.position, L = 0.03, G = new Map(), k = (x, y, z) => Math.floor(x / L) * 73856093 ^ Math.floor(y / L) * 19349663 ^ Math.floor(z / L) * 83492791, poe = (x, y, z) => { const c = k(x, y, z), l = G.get(c); if (l) l.push(x, y, z); else G.set(c, [x, y, z]); };
    for (let i = 0; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3; if (Math.max(p[a + 1], p[b + 1], p[c + 1]) < 1.38) continue; for (const [u, q, w] of [[1, 0, 0], [0.5, 0.5, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.333, 0.333, 0.334]]) poe(p[a] * u + p[b] * q + p[c] * w, p[a + 1] * u + p[b + 1] * q + p[c + 1] * w, p[a + 2] * u + p[b + 2] * q + p[c + 2] * w); }
    const o = new Float32Array(v.count); for (let i = 0; i < v.count; i++) { const x = v.getX(i), y = v.getY(i), z = v.getZ(i); if (y > 1.62) continue; let m = 0.0016; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let c = -1; c < 2; c++) { const l = G.get(k(x + a * L, y + b * L, z + c * L)); if (l) for (let j = 0; j < l.length; j += 3) { const d = (l[j] - x) ** 2 + (l[j + 1] - y) ** 2 + (l[j + 2] - z) ** 2; if (d < m) m = d; } } const d = Math.sqrt(m) / 0.04; o[i] = (1 - d) * (1 - d); }
    return o;
  }
  GP.parte('pano', {
    ordem: 30,
    faz(c) {
      const d = c.pac('pano:' + c.quem); if (!d) return null; const X = c.THREE, k = d.niveis[Math.min(c.nivel || 0, d.niveis.length - 1)], n = k.nv, g = new X.BufferGeometry(), p = new Float32Array(n * 3), q = GP.abre(k.v, Uint16Array), i16 = (s, z) => { const a = GP.abre(s, Int16Array), o = new Float32Array(n * z); for (let i = 0; i < o.length; i++) o[i] = a[i] / 32767; return o; };
      for (let j = 0; j < 3; j++) { const a = k.caixa[j], s = (k.caixa[j + 3] - a) / 65535; for (let i = 0; i < n; i++) p[i * 3 + j] = a + q[i * 3 + j] * s; }
      const at = (nome, a, z) => g.setAttribute(nome, new X.BufferAttribute(a, z)); at('position', p, 3); at('normal', i16(k.n, 3), 3); at('tangent', i16(k.t, 4), 4); at('uv', GP.abre(k.uv, Float32Array), 2); at('gpBorda', new Float32Array(GP.abre(k.b)), 1); g.setIndex(new X.BufferAttribute(GP.abre(k.i, Uint32Array), 1));
      const o = new X.Mesh(g, material(c, d)); o.name = 'pano'; const pl = c.grupo.children.find(m => m.name === 'pele'); if (pl) pl.geometry.setAttribute('gpLa', new X.BufferAttribute(encosto(pl, p, g.index.array), 1));
      // (the shade it throws is thrown from seven millimetres inside: the light mesh is a little proud of the fine cloth here and there, and scratched itself with small dark triangles. Not the hem: what is turned in looks inwards,
      // and moved along its own way out it came up through the cloth — a black band an inch wide on the top of the shoulder)
      const s = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); s.colorWrite = false; s.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float gpBorda;').replace('#include <begin_vertex>', '#include <begin_vertex>\nif ( gpBorda < 0.5 || gpBorda > 1.5 ) transformed -= normal * 0.0070;\n'); }; s.customProgramCacheKey = () => 'gp:pano-sombra'; o.userData.sombra = s;
      // (and in the sun's own picture of the city, a palm to a point, it stands a hand and a half further from the sun than it is: the ground still has its shade, its folds are not cut by it)
      const z = new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking, side: X.DoubleSide }); z.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\nif ( projectionMatrix[ 3 ][ 3 ] > 0.5 ) gl_Position.z += 0.15 * abs( projectionMatrix[ 2 ][ 2 ] );\n'); }; z.customProgramCacheKey = () => 'gp:pano-sol'; o.customDepthMaterial = z;
      return o;
    },
    cada(c) { c.grupo.traverse(o => { if (o.name === 'pano') o.material.userData.U.pnSop.value = 0.0035 * ((c.vida && c.vida.respira) || 0); }); },
  });
})();
