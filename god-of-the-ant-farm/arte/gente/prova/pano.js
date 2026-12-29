// pano: a lã da túnica de cada um, inteira, do pescoço à bainha (o pacote é do pano.py: três malhas leves, para onde o pano verdadeiro está
// virado em cada ponto, o céu que cada ponto vê, o banho, o fio e, na dela, a barra tecida). Lã não tem brilho: tem pelo. A luz entra nela,
// sai tingida e acende a beirada; o fundo de uma dobra é estreito, escuro e QUENTE, com a cor da própria lã; o fio se vê a um metro, e a três
// fica dele a pinta do tecido. Quatro imagens, uma chamada por pessoa. Os números de cada um estão no COR; a forma, no PANO do pano.py.
(function () {
  const GP = window.__GP;
  // cor: the wool (linear); palida: where the sun and the wash took it; fundo: what the light becomes in a fold; pelo: the loose hair against the light; linha: the thread it is sewn with; pinta: how much of the weave is left from afar
  const COR = {
    pai: { cor: [0.580, 0.470, 0.360], palida: [0.70, 0.60, 0.49], fundo: [1.0, 0.80, 0.62], pelo: [0.66, 0.56, 0.44], fio: 0.85, pinta: 0.22, linha: [0.70, 0.60, 0.46], corda: [0.30, 0.215, 0.125], gasto: 1.0, cerzido: [-0.140, 0.110, 0.014, 0.011] },
    filha: { cor: [0.215, 0.054, 0.043], palida: [0.37, 0.175, 0.14], fundo: [1.0, 0.60, 0.52], pelo: [0.60, 0.36, 0.30], fio: 0.8, pinta: 0.24, linha: [0.33, 0.092, 0.070], corda: [0.42, 0.33, 0.22], gasto: 0.35, cerzido: [9, 9, 1, 1] },
  };
  const PARS = `
varying vec2 vCu; varying vec2 vCm; varying vec2 vBo; varying float vGi; uniform sampler2D pnRel; uniform sampler2D pnTom; uniform sampler2D pnFio; uniform sampler2D pnBar; uniform mat3 normalMatrix;
uniform vec4 pnA; uniform vec4 pnB; uniform vec4 pnC; uniform vec4 pnD; uniform vec3 pnCor; uniform vec3 pnPal; uniform vec3 pnFun; uniform vec3 pnPel; uniform vec3 pnLin; uniform vec3 pnCrd;
// vCu: the place on the picture; vCm: on the pattern, in metres (across from the middle, down from the shoulder); vBo: 0 the cloth, 1 its rolled edge, 2 the cord — and the sheet, 0 the front, 1 the back
// pnA: half the width of the cloth, its length, half the neck's slit, the depth of a sleeve; pnB: the side of the square of thread, how deep the thread, how wide a thread, the speckle from afar
// pnC: the border's height and the length of its drawing (0: none), how worn, how far the net is (between two folds a net of few triangles shows a sliver of what lies behind: from afar it is wool like the rest, not a black tear); pnD: the darn
float pnAO; vec3 pnTon; vec2 pnInc; float pnOrla; float pnFora; vec3 pnN0;
float pnH( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
float pnR( float x ) { float i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f ); return mix( pnH( vec2( i, 3.0 ) ), pnH( vec2( i + 1.0, 3.0 ) ), f ); }
`;
  // the matter, before the light: its thread, its bath, its edge
  const MAPA = `
	// (the halo of the nap where a fold turns away within a point or two of the picture is a row of light dots, a seam that is not there: it stays where the picture can hold it)
	pnOrla = 1.0 - smoothstep( 0.12, 0.55, length( fwidth( vNormal ) ) ); pnInc = vec2( 0.0 );
	// (the inside of the cloth is seen only where the TRUE cloth is turned away from the eye: along the outline of a fold the light net hands over, here and there, a point of what goes round behind it, and it drew a dark dotted line round the whole tunic)
	pnN0 = texture2D( pnRel, vCu ).xyz * 2.0 - 1.0; pnN0.xz = mat2( cos( vGi ), - sin( vGi ), sin( vGi ), cos( vGi ) ) * pnN0.xz; pnN0 = vBo.x < 0.5 ? normalize( normalMatrix * pnN0 ) : normalize( vNormal );
	pnFora = gl_FrontFacing ? 1.0 : 1.0 - smoothstep( 0.24, 0.62, - dot( pnN0, normalize( vViewPosition ) ) );
	if ( vBo.x > 1.5 ) {
		// (the cord: three strands that turn round it, spun of undyed wool)
		float s = vCu.x * 62.0 + vCu.y * 3.0, f = fract( s ) - 0.5, h = sqrt( max( 1.0 - f * f * 3.6, 0.05 ) ); pnInc = vec2( f * 1.1, f * 0.7 ); pnAO = 0.72 * mix( 0.45, 1.0, h ); float fb = 0.5 + 0.5 * sin( ( vCu.y * 3.0 - vCu.x * 62.0 ) * 21.0 );
		pnTon = pnCrd * mix( 0.55, 1.12, h ) * mix( 0.9, 1.08, fb ) * ( 0.85 + 0.3 * pnR( vCu.x * 160.0 + floor( s ) * 7.0 ) );
	} else {
		vec3 q3 = texture2D( pnTom, vCu ).rgb; pnAO = q3.r; vec2 cm = vCm; float ax = abs( cm.x ), rolo = step( 0.5, vBo.x );
		float px = mix( min( length( dFdx( cm ) ), length( dFdy( cm ) ) ), max( length( dFdx( cm ) ), length( dFdy( cm ) ) ), 0.3 );   // (how much cloth a point of the picture holds, in metres)
		vec4 fi = texture2D( pnFio, cm / pnB.x ); float tom = exp( ( q3.b - 0.5 ) * 1.05 ), pal = clamp( q3.g, 0.0, 1.0 ), vf = smoothstep( 0.75, 2.3, pnB.z / max( px, 1e-6 ) ), f2 = mix( 1.0, fi.b * 2.0, 0.07 + 0.93 * vf ); vec3 c = mix( pnCor, pnPal, pal * 0.62 ) * tom;
		vec2 inc = ( fi.xy * 2.0 - 1.0 ) * pnB.y * ( 0.12 + 0.88 * vf );
		// (from two metres to four the thread is gone, and the eye still says wool: what is left is its speckle, the thick threads among the thin. The same weave, read four and a half times as large, a few points in a hundred)
		{ float lg = smoothstep( 0.00022, 0.0007, px ) * ( 1.0 - smoothstep( 0.0026, 0.0056, px ) ); if ( lg > 0.0 ) { float p2 = texture2D( pnFio, cm.yx / ( pnB.x * 3.7 ) + 0.37 ).b + texture2D( pnFio, cm.xy * vec2( 1.0, 0.8 ) / ( pnB.x * 2.9 ) + 0.11 ).b - 1.0; f2 *= 1.0 + p2 * pnB.w * lg; } }
		// (how far the edge is: the neck, the sleeves, the foot; and the way along it)
		float dg = ax < pnA.z ? cm.y : length( vec2( ax - pnA.z, cm.y ) ), dm = cm.y < pnA.w + 0.02 ? pnA.x - ax : 9.0, db = pnA.y - cm.y, d = min( dg, min( dm, db ) ), s = dg < min( dm, db ) ? cm.x : dm < db ? cm.y : cm.x;
		if ( rolo > 0.5 && d < - 0.0030 && ! gl_FrontFacing ) discard;   // (what is turned in behind a hem looks inwards: where a tight fold pushes it out through the cloth, it is not there)
		// (the darn: another thread half as thick again, over and under, by a hand in a hurry: a shade paler than the cloth and no more, each thread left off where it liked, and the wool round it drawn in a little. Where its threads are too fine for the picture the cloth's own go on: smooth, it was a stain in the middle of a weave)
		vec2 q = ( cm - pnD.xy ) / pnD.zw, gd = cm / 0.00095, gi = floor( gd ); float re = max( abs( q.x ) + ( pnH( vec2( gi.y, 5.0 ) ) - 0.3 ) * 0.42 + ( pnR( cm.y * 260.0 ) - 0.5 ) * 0.5, abs( q.y ) + ( pnH( vec2( gi.x, 9.0 ) ) - 0.3 ) * 0.46 + ( pnR( cm.x * 260.0 + 31.0 ) - 0.5 ) * 0.5 ), ce = step( re, 1.0 ) * step( vBo.y, 0.5 );
		if ( ce > 0.5 ) { vec2 e = fract( gd ) - 0.5; float k = step( 0.5, fract( ( gi.x + gi.y ) * 0.5 ) ), a = k > 0.5 ? e.x : e.y, b = k > 0.5 ? e.y : e.x, viz = smoothstep( 1.0, 2.6, 0.00095 / max( length( fwidth( cm ) ), 1e-6 ) ); vec2 n = k > 0.5 ? vec2( a * 1.3, b * 0.7 ) : vec2( b * 0.7, a * 1.3 ); inc = mix( inc, n * 0.8, viz ); c *= vec3( 1.11, 1.10, 1.07 ) * ( 0.95 + 0.10 * pnH( k > 0.5 ? vec2( gi.x, 1.0 ) : vec2( gi.y, 2.0 ) ) ); f2 = mix( f2, 1.10 - 1.1 * a * a - 0.4 * b * b, viz ); }
		else if ( vBo.y < 0.5 && re < 2.2 ) inc += q / max( length( q ), 0.2 ) * 0.10 * sin( atan( q.y, q.x ) * 7.0 + 1.3 ) * exp( - ( re - 1.0 ) * 3.2 );
		// (the border: woven on tablets and sewn on outside, its edge laid over the neck's, all round it: along the slit on each sheet, and across the shoulder at its two ends, where it is cut to the corner)
		float dn = max( ax - pnA.z, cm.y ), barra = 0.0;
		if ( pnC.x > 0.0 && dn < pnC.x + 0.0025 && d > - 0.0017 && pnFora > 0.5 ) {
			bool canto = ax - pnA.z > cm.y; float ao = canto ? cm.y * ( 1.0 - 2.0 * vBo.y ) : cm.x, tv = clamp( dn, - 0.0015, pnC.x );
			if ( dn < pnC.x ) { barra = 1.0; vec3 bc = texture2D( pnBar, vec2( ao / pnC.y, tv / pnC.x ) ).rgb; c = mix( bc, pnCor * 1.25, 0.14 ) * mix( 1.0, tom, 0.8 ); c = mix( c, c * 1.25 + 0.012, pal * 0.5 ); f2 = mix( 1.0, f2, 0.22 ); inc *= 0.35; float r = pnC.x - dn, m = abs( ax - pnA.z - cm.y ); vec2 fora = canto ? vec2( sign( cm.x ), 0.0 ) : vec2( 0.0, 1.0 ); inc += fora * 0.55 * ( 1.0 - smoothstep( 0.0, 0.0016, r ) ); pnAO *= mix( 0.8, 1.0, smoothstep( 0.0, 0.0018, r ) ) * mix( 0.72, 1.0, smoothstep( 0.0, 0.0011, m ) ); if ( cm.y < 0.0009 && ax > pnA.z ) pnAO *= 0.72; }
			else pnAO *= 0.66;
		}
		// (the hem turned in: the cloth is double as far as here, then a step down, and the small slanting stitches that hold it, of the cloth's own yarn, each with its own little shade)
		float larg = dg < min( dm, db ) ? 0.0085 : dm < db ? 0.0098 : 0.0128, st = d - larg, vz = smoothstep( 0.55, 1.8, 0.0016 / max( length( fwidth( cm ) ), 1e-6 ) );
		if ( d < 0.03 && rolo < 0.5 && barra < 0.5 ) {
			bool gola = dg < min( dm, db ), manga = ! gola && dm < db; vec2 dd = gola ? vec2( 0.0, 1.0 ) : manga ? vec2( - sign( cm.x ), 0.0 ) : vec2( 0.0, - 1.0 ), ds = manga ? vec2( 0.0, 1.0 ) : vec2( 1.0, 0.0 );
			float pa = s / 0.0072 + st * 150.0, pu = ( fract( pa ) - 0.5 ) * 7.2, pl = 1.0 - smoothstep( 1.6, 2.4, abs( st * 1000.0 ) ), pt = pl * ( 1.0 - smoothstep( 0.45, 0.85, abs( pu ) ) ), pb = pl * ( 1.0 - smoothstep( 0.8, 1.7, abs( pu ) ) ), sulco = exp( - st * st / 1.6e-6 );
			inc += dd * ( 0.90 * exp( - ( st - 0.0009 ) * ( st - 0.0009 ) / 1.3e-6 ) - 0.30 * exp( - ( st + 0.0022 ) * ( st + 0.0022 ) / 2.2e-6 ) ) * vz * ( 1.0 - pt ); inc = mix( inc, ds * clamp( pu, - 0.8, 0.8 ) * 1.1, pt * vz );
			float so = max( sulco * 0.55, pb * 0.75 ) * ( 1.0 - pt ); c *= 1.0 - so * mix( 0.12, 0.30, vz ); pnAO *= 1.0 - 0.4 * so; c = mix( c, pnLin * mix( 1.0, tom, 0.7 ), pt * mix( 0.15, 0.85, vz ) ); f2 = mix( f2, 1.0, pt * 0.8 );
		}
		// (where the two cloths meet, along the shoulder and down the top of the sleeve: a small furrow, and the yarn that goes over it from one to the other)
		if ( ax > pnA.z && barra < 0.5 && rolo < 0.5 && cm.y < 0.006 ) { float sj = cm.y * 1000.0, su = ( fract( cm.x / 0.0062 ) - 0.5 ) * 6.2, sp = ( 1.0 - smoothstep( 0.35, 0.8, abs( su ) ) ) * ( 1.0 - smoothstep( 1.4, 2.1, sj ) ) * vz; inc.y -= 0.5 * sj * exp( - sj * sj / 3.4 ) * vz; pnAO *= 1.0 - 0.45 * exp( - sj * sj / 2.2 ) * ( 0.35 + 0.65 * vz ) * ( 1.0 - sp ); c = mix( c, pnLin * mix( 1.0, tom, 0.7 ), sp * 0.55 ); }
		// (the edge that hands and years have rubbed: paler, its nap gone)
		{ float gg = pnC.z * ( 1.0 - smoothstep( - 0.003, 0.008, d ) ) * ( 0.22 + 0.55 * pnR( s * 60.0 ) ) * step( - 0.0062, d ) * ( 1.0 - barra ); c = mix( c, pnPal * 1.05, clamp( gg, 0.0, 0.55 ) ); }
		// (inside: the same cloth, and the light that comes in by the opening: a palm in, and it is gone. And what is turned in behind an edge is inside already)
		if ( rolo > 0.5 ) pnAO = mix( max( pnAO, 0.45 ), 0.40, smoothstep( 0.0035, 0.0062, - d ) );
		pnAO = max( mix( mix( 0.62, 0.10, smoothstep( 0.0, 0.085, d ) ), pnAO, max( pnFora, pnC.w ) ), 0.42 * pnC.w );
		pnTon = c * f2; pnInc = inc;
	}
	diffuseColor.rgb = pnTon;
`;
  // the way it is turned: of the true cloth, not of the light net (the picture holds it in the person's own frame, the same for the three nets); and the thread on it, along the weft and the warp
  const RELEVO = `
	{
		vec3 pnN = vBo.x < 0.5 ? pnN0 * ( pnFora > 0.5 ? 1.0 : - 1.0 ) : normal * faceDirection * ( pnFora > 0.5 ? 1.0 : - 1.0 ), px1 = dFdx( - vViewPosition ), py1 = dFdy( - vViewPosition ), qa = cross( py1, pnN ), qb = cross( pnN, px1 ); vec2 dx1 = dFdx( vCm ), dy1 = dFdy( vCm );
		vec3 pnT = qa * dx1.x + qb * dy1.x, pnV = qa * dx1.y + qb * dy1.y; float dt = max( dot( pnT, pnT ), dot( pnV, pnV ) ); dt = dt > 0.0 ? inversesqrt( dt ) : 0.0; normal = normalize( pnN + ( pnT * pnInc.x + pnV * pnInc.y ) * dt );
	}
`;
  const DIRETA = `
	float pnNL = dot( geometryNormal, directLight.direction ), pnNV = saturate( dot( geometryNormal, geometryViewDir ) ); vec3 pnLz = directLight.color * mix( 1.0, smoothstep( 0.04, 0.50, pnAO ), 0.75 );
	// (a thing made of hairs is dull: it gives back as much from its side as from its face, and no round fold of it shines. The light goes into the nap and comes out a little past the edge of the shade, with the wool's own colour)
	float pnLV = dot( directLight.direction, geometryViewDir ), pnS = pnLV - pnNL * pnNV, pnM = pnS > 0.0 ? pnS / max( max( saturate( pnNL ), pnNV ), 0.12 ) : pnS, pnD0 = saturate( ( pnNL + 0.20 ) / 1.20 ); pnD0 *= pnD0; pnD0 *= 0.80 + 0.36 * pnM; vec3 pnBd = mix( pnFun * 1.02, vec3( 1.0 ), smoothstep( - 0.05, 0.42, pnNL ) ); reflectedLight.directDiffuse += pnLz * max( pnD0, 0.0 ) * pnBd * BRDF_Lambert( material.diffuseColor );
	// (the hair that stands on it: a pale edge where the eye skims the cloth, strongest when the lamp is behind)
	{ vec3 hh = normalize( directLight.direction + geometryViewDir ); float nh = saturate( dot( geometryNormal, hh ) ), sn = sqrt( max( 1.0 - nh * nh, 0.0 ) ), ch = ( 2.0 + 1.0 / 0.42 ) * pow( sn, 1.0 / 0.42 ) * 0.15915494, nl = saturate( pnNL ), vv = 1.0 / ( 4.0 * ( nl + pnNV - nl * pnNV ) + 0.12 );
	float rim = pow( 1.0 - pnNV, 3.0 ) * pnOrla, tras = pow( saturate( 0.25 - pnLV * 0.75 ), 1.5 ); reflectedLight.directSpecular += pnLz * pnPel * pnFora * ( ch * vv * nl * 0.34 + rim * ( 0.045 + 0.62 * tras ) * smoothstep( - 0.75, 0.25, pnNL ) ); }
`;
  // the light of the room: into the folds with the colour of what it was thrown back by, and on the nap at the edge
  const SALA = `
	{
		vec3 al = min( material.diffuseColor * 1.15, vec3( 0.9 ) ), mb = max( vec3( 0.05 + 0.95 * pnAO ), ( ( pnAO * ( 2.0404 * al - 0.3324 ) + ( - 4.7951 * al + 0.6417 ) ) * pnAO + ( 2.7552 * al + 0.6903 ) ) * pnAO ); float nv = saturate( dot( geometryNormal, geometryViewDir ) );
		vec3 irr = reflectedLight.indirectDiffuse / max( material.diffuseColor, vec3( 0.02 ) ); reflectedLight.indirectDiffuse *= mb * mix( pnFun, vec3( 1.0 ), smoothstep( 0.1, 1.05, pnAO ) );
		reflectedLight.indirectSpecular = irr * pnPel * pow( 1.0 - nv, 3.0 ) * 0.34 * pnAO * pnOrla * pnFora;
	}
`;
  // (it looks at the second shadow from a little off itself, the more the light skims it: its own triangles leave no scratch, and the folds' shade is the sky's, baked)
  const RECEBE = () => GP.recebe.map(([q, a, b]) => [q, a, b.replace('gpManda( gxWP, gxNW, directLight.direction )', 'mix( 1.0, gpManda( gxWP + gxNW * mix( 0.014, 0.003, smoothstep( 0.1, 0.8, dot( normal, directLight.direction ) ) ), gxNW, directLight.direction ), 1.0 - 0.45 * smoothstep( 0.3, 0.8, pnAO ) )')]);
  // how it moves: the breath (the skin's own, pele-malha.js: GP.GLSL.sopro), and a small turn of the shoulders (whole above the breast, nothing at the cord; what hangs under the cord does not turn)
  const GIRA = `
transformed += gpSopro( position, pnCin ) * pnSop;
float pnA0 = pnOmb * smoothstep( pnCin, pnCin + 0.24, position.y ) * ( 1.0 - gpPeso.z ); mat2 pnG = mat2( cos( pnA0 ), - sin( pnA0 ), sin( pnA0 ), cos( pnA0 ) ); transformed.xz = pnG * transformed.xz;
`, MOVE = `
vCu = uv; vCm = pnPt.xy; vBo = gpBo;
${GIRA}
vGi = pnA0; vNormal = normalize( normalMatrix * vec3( pnG * objectNormal.xz, objectNormal.y ).xzy );
`, GIRO = 'attribute vec3 gpPeso;\nuniform float pnSop;\nuniform float pnOmb;\nuniform float pnCin;\n' + GP.GLSL.sopro;
  function material(c, d) {
    const X = c.THREE, k = COR[c.quem], v3 = a => ({ value: new X.Vector3(...a) }), v4 = (...a) => ({ value: new X.Vector4(...a) }), aFig = d.barra ? GP.imagem(d.barra, { cor: 1, repete: 1 }) : new X.DataTexture(new Uint8Array([90, 40, 30, 255]), 1, 1); if (!d.barra) aFig.needsUpdate = true;
    const m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 0, side: X.DoubleSide }), fio = c.quem === 'pai' ? 0.00125 : 0.00085;
    const U = { pnRel: { value: GP.imagem(d.relevo, { aniso: 8 }) }, pnTom: { value: GP.imagem(d.tom, {}) }, pnFio: { value: GP.imagem(d.trama, { repete: 1, aniso: 8 }) }, pnBar: { value: aFig }, pnA: v4(d.larg / 2, d.desce, d.fenda, d.manga), pnB: v4(d.tramaMM / 1000, k.fio, fio, k.pinta), pnC: v4(d.barra ? d.barraMM[0] / 1000 : 0, d.barra ? d.barraMM[1] / 1000 : 1, k.gasto, [0, 0.35, 1][c.nivel || 0]), pnD: v4(...k.cerzido), pnCor: v3(k.cor), pnPal: v3(k.palida), pnFun: v3(k.fundo), pnPel: v3(k.pelo), pnLin: v3(k.linha), pnCrd: v3(k.corda), pnSop: { value: 0 }, pnOmb: { value: 0 }, pnCin: { value: d.cinto || 1.05 } }; m.userData.U = U;
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, U); GP.remenda(sh, [
      ['v', '#include <common>', '#include <common>\nattribute vec2 gpBo;\nattribute vec2 pnPt;\n' + GIRO + 'varying vec2 vCu;\nvarying vec2 vCm;\nvarying vec2 vBo;\nvarying float vGi;'],
      ['v', '#include <begin_vertex>', '#include <begin_vertex>\n' + MOVE],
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
    const v = pele.geometry.attributes.position, L = 0.04, G = new Map(), k = (x, y, z) => Math.floor(x / L) * 73856093 ^ Math.floor(y / L) * 19349663 ^ Math.floor(z / L) * 83492791, quer = new Set();
    for (let i = 0; i < v.count; i++) { const x = v.getX(i), y = v.getY(i), z = v.getZ(i); if (y > 1.62) continue; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let e = -1; e < 2; e++) quer.add(k(x + a * L, y + b * L, z + e * L)); }
    const poe = (x, y, z) => { const c = k(x, y, z); if (!quer.has(c)) return; const l = G.get(c); if (l) l.push(x, y, z); else G.set(c, [x, y, z]); };
    for (let i = 0; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3; for (const [u, q, w] of [[1, 0, 0], [0.5, 0.5, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.333, 0.333, 0.334]]) poe(p[a] * u + p[b] * q + p[c] * w, p[a + 1] * u + p[b + 1] * q + p[c + 1] * w, p[a + 2] * u + p[b + 2] * q + p[c + 2] * w); }
    const o = new Float32Array(v.count); for (let i = 0; i < v.count; i++) { const x = v.getX(i), y = v.getY(i), z = v.getZ(i), l = y > 1.62 ? null : 1; if (!l) continue; let m = 0.0016; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (let e = -1; e < 2; e++) { const g = G.get(k(x + a * L, y + b * L, z + e * L)); if (g) for (let j = 0; j < g.length; j += 3) { const d = (g[j] - x) ** 2 + (g[j + 1] - y) ** 2 + (g[j + 2] - z) ** 2; if (d < m) m = d; } } const d = Math.sqrt(m) / 0.04; o[i] = (1 - d) * (1 - d); }
    return o;
  }
  // one of the three nets of the pack, as a geometry
  function malha(c, d, nivel) {
    const X = c.THREE, k = d.niveis[Math.min(nivel || 0, d.niveis.length - 1)], n = k.nv, g = new X.BufferGeometry(), p = new Float32Array(n * 3), q = GP.abre(k.v, Uint16Array), uv = GP.abre(k.uv, Float32Array), b = GP.abre(k.b), bo = new Float32Array(n * 2), pt = new Float32Array(n * 2);
    for (let j = 0; j < 3; j++) { const a = k.caixa[j], s = (k.caixa[j + 3] - a) / 65535; for (let i = 0; i < n; i++) p[i * 3 + j] = a + q[i * 3 + j] * s; }
    // (the place on the pattern, from the place on the picture: the back is turned half round there)
    for (let i = 0; i < n; i++) { const f = b[i] & 1, s = f ? -1 : 1; bo[i * 2] = b[i] >> 1; bo[i * 2 + 1] = f; pt[i * 2] = s * (uv[i * 2] * d.lados[0] - d.o[f * 2]) / d.S; pt[i * 2 + 1] = s * (uv[i * 2 + 1] * d.lados[1] - d.o[f * 2 + 1]) / d.S; }
    const at = (nome, a, z, nz) => g.setAttribute(nome, new X.BufferAttribute(a, z, nz)); at('position', p, 3); at('normal', GP.abre(k.n, Int16Array), 3, true); at('uv', uv, 2); at('gpBo', bo, 2); at('pnPt', pt, 2); at('gpPeso', GP.abre(k.w), 3, true); g.setIndex(new X.BufferAttribute(GP.abre(k.i, Uint32Array), 1)); return g;
  }
  GP.parte('pano', {
    ordem: 30,
    faz(c) {
      const d = c.pac('pano:' + c.quem); if (!d) return null; const X = c.THREE, g = malha(c, d, c.nivel), p = g.attributes.position.array, o = new X.Mesh(g, material(c, d)); o.name = 'pano'; if (c.nivel !== 2) o.userData.dobro = malha(c, d, 2);   // (dobro: the light double that throws its shade, pele-malha.js)
      if (!c.nivel) for (const m of c.grupo.children) if (/^(pele|bracos)$/.test(m.name)) m.geometry.setAttribute('gpLa', new X.BufferAttribute(encosto(m, p, g.index.array), 1));
      const { pnSop, pnOmb, pnCin } = o.material.userData.U, G = { pnSop, pnOmb, pnCin };   // (its two shades turn and breathe with it)
      // (the shade it throws is thrown from seven millimetres inside: the light mesh is a little proud of the fine cloth here and there, and scratched itself with small dark triangles. Not the hem: what is turned in looks inwards,
      // and moved along its own way out it came up through the cloth — a black band an inch wide on the top of the shoulder)
      const s = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); s.colorWrite = false; s.onBeforeCompile = sh => { Object.assign(sh.uniforms, G); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 gpBo;\n' + GIRO).replace('#include <begin_vertex>', '#include <begin_vertex>\nif ( gpBo.x < 0.5 || gpBo.x > 1.5 ) transformed -= normal * 0.0070;\n' + GIRA); }; s.customProgramCacheKey = () => 'gp:pano-sombra'; o.userData.sombra = s;
      // (and in the sun's own picture of the city, a palm to a point, it stands a hand and a half further from the sun than it is: the ground still has its shade, its folds are not cut by it)
      const z = new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking, side: X.DoubleSide }); z.onBeforeCompile = sh => { Object.assign(sh.uniforms, G); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + GIRO).replace('#include <begin_vertex>', '#include <begin_vertex>\n' + GIRA).replace('#include <project_vertex>', '#include <project_vertex>\nif ( projectionMatrix[ 3 ][ 3 ] > 0.5 ) gl_Position.z += 0.15 * abs( projectionMatrix[ 2 ][ 2 ] );\n'); }; z.customProgramCacheKey = () => 'gp:pano-sol'; o.customDepthMaterial = z;
      return o;
    },
    cada(c) { c.grupo.traverse(o => { if (o.name === 'pano') { const U = o.material.userData.U, v = c.vida || {}; U.pnSop.value = v.respira || 0; U.pnOmb.value = v.ombros || 0; } }); },
  });
})();
