// miudezas: o que os dois usam e levam além da lã (o pacote é do miudezas.py) — dele, as botas de vaca com as correias, as faixas das canelas e o
// anel de ferro; dela, os sapatos de cabra, a agulha de osso no coque, os brincos e o fio de contas. Um material só para tudo, com três imagens (a
// cor; o relevo com o céu que cada ponto vê; a aspereza, o metal e a poeira). O vidro não tem imagem nem malha: de cada conta (e de cada gota) vai um disco
// virado para quem olha, e o programa atravessa-a como a luz faz — entra, tinge-se pelo caminho e junta-se do lado de lá: uma meia-lua acesa na beira.
// A barra da túnica faz sombra no pé (a segunda sombra do palco não chega ao chão): a sua forma é perguntada à própria lã. No chão, por baixo das
// solas, uma folha que só escurece. Os brincos balançam: um pêndulo que responde à cabeça do instante — e de há pouco —, sem guardar nada.
//   malhas: 'miudezas' (o que assenta no corpo: calçado, faixas, contas), 'miudezas-anel', 'miudezas-cabeca' (rígida: agulha e brincos), 'miudezas-chao'
//   y = 0 é o chão que se vê, onde as solas pousam. Numa sala nobre o mosaico está 21 mm acima do andar (e os pés do jogo, a 12: Space.FLOOR_UP): quem põe o
//   par no nível do andar enterra-lhe as solas
(function () {
  const GP = window.__GP, CONTA = 13, GOTA = 14, FIO = 15;   // (the ids of the matters are those of miudezas.py: 1 to 12 painted, 13 to 15 made here)
  const nova = () => GP.GLSL.sombra.includes('vec3 gpCeu(');   // (the light of people, prova/luz.js, on the table: asked of the very text that goes into the program)
  // each glass: what a metre of it takes from the light; how much of it is milk; the colour of the milk
  const VIDROS = [[[820, 560, 150], 0], [[60, 70, 110], 1], [[330, 118, 78], 0.10], [[250, 128, 205], 0]], LEITE = [0.66, 0.62, 0.54];

  // the net: a bead is a disc turned to whoever looks at it (the eye, or the lamp that draws the shade); an earring turns about its hole
  const VPARS = `
attribute float mzQ;
attribute vec2 mzF;
attribute vec4 mzE;
attribute vec4 mzR;
uniform vec4 mzBal[ 2 ];
uniform vec3 mzFuro[ 2 ];
varying float vMq;
varying vec2 vMu;
varying vec2 vMf;
varying vec3 vMp;
varying vec4 vMe;
varying vec4 vMr;
varying vec3 vMd;
uniform float mzSop;
${GP.GLSL.sopro}
vec3 mzVira( vec3 v, vec4 q ) { return v + 2.0 * cross( q.xyz, cross( q.xyz, v ) + q.w * v ); }
void mzBase( vec3 d, vec3 a, float r, float h, out vec3 e, out vec3 f1, out vec3 f2 ) { e = normalize( d / r + a * dot( a, d ) * ( 1.0 / h - 1.0 / r ) ); f1 = normalize( cross( abs( e.y ) < 0.9 ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 ), e ) ); f2 = cross( e, f1 ); }
`;
  const VERT = `
	vMu = uv; vMq = mzQ; vMf = mzF; vMp = position; vMe = vec4( 0.0 ); vMr = vec4( 0.0 ); vMd = vec3( 0.0, 0.0, 1.0 );
	#ifdef MZ_CABECA
	if ( mzQ > 7.5 ) { int k = mzF.x > 0.0 ? 0 : 1; transformed = mzFuro[ k ] + mzVira( transformed - mzFuro[ k ], mzBal[ k ] ); }
	#else
	if ( mzQ > 12.5 ) transformed += gpSopro( position, 1.05 ) * mzSop;   // (the beads breathe with the skin they lie on)
	#endif
	if ( mzQ > 12.5 ) {
		mat3 mv = mat3( modelViewMatrix ); float s = length( mv[ 0 ] ); vec3 a = mv * mzE.xyz / s, d = isOrthographic ? vec3( 0.0, 0.0, 1.0 ) : normalize( - ( modelViewMatrix * vec4( transformed, 1.0 ) ).xyz );
		#ifdef MZ_CABECA
		if ( mzQ > 13.5 && mzQ < 14.5 ) a = mv * mzVira( mzE.xyz, mzBal[ mzF.x > 0.0 ? 0 : 1 ] ) / s;
		#endif
		#ifdef MZ_SOMBRA
		if ( mzQ < 14.5 ) {
		#else
		if ( mzQ < 13.5 ) {
		#endif
			vec3 e, f1, f2; mzBase( d, a, mzR.x, mzR.y, e, f1, f2 ); vec3 o = f1 * mzR.z + f2 * mzR.w; o = o * mzR.x + a * dot( a, o ) * ( mzR.y - mzR.x ); vMe = vec4( a, mzE.w ); vMd = d; transformed += ( ( o + d * mzR.x * 0.45 ) * mv ) / s;   // (a little before its middle: the skin it rests on would cut it)
		}
		else if ( mzQ < 14.5 ) { vec3 f1 = normalize( cross( abs( d.y ) < 0.9 ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 ), d ) ), o = ( f1 * mzR.z + cross( d, f1 ) * mzR.w ) * mzR.y * 1.02; transformed += ( ( o + d * mzR.x * 0.45 ) * mv ) / s; vMe = vec4( a, mzE.w ); vMd = o; }
		else if ( mzQ > 14.5 ) { vec3 l = normalize( cross( a, d ) ); transformed += ( l * mzR.x * mzR.z * mv ) / s; vMe = vec4( l, mzE.w ); vMd = d; }
		vMr = mzR;
	}
	#ifdef MZ_SOMBRA
	#ifdef MZ_CABECA
	if ( mzQ > 13.5 && mzQ < 14.5 ) transformed = mzFuro[ 0 ];   // (a drop of glass lets the sun through: its whole shade lay on her neck like a bruise)
	#endif
	#endif
`;
  const PARS = `
varying float vMq;
varying vec2 vMu;
varying vec2 vMf;
varying vec3 vMp;
varying vec4 vMe;
varying vec4 vMr;
varying vec3 vMd;
uniform sampler2D mzCor;
uniform sampler2D mzMat;
uniform vec2 mzHem[ 24 ];
uniform vec4 mzHc;
uniform mat3 mzMundo3;
uniform vec4 mzVd[ 4 ];
uniform vec3 mzLeite;
uniform vec4 mzGt;
// mzGt: the drop — its ball, how far over its middle that ball is, the small ball of its neck, and where. mzHem: the hem of the tunic, by the hour of its circle: how far out, how high; mzHc: its middle (x, z), 1 where there is one, how high the ground is. mzMundo3: from the world's ways to the person's. mzVd: the glasses
float mzAO, mzRug, mzMet, mzPel, mzPed, mzLit, mzCam, mzGl;
vec3 mzS, mzNo;
vec3 mzAbs;
float mzH3( vec3 p ) { p = fract( p * 0.3183099 + vec3( 0.71, 0.113, 0.419 ) ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float mzR3( vec3 x ) { vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mix( mzH3( i ), mzH3( i + vec3( 1, 0, 0 ) ), f.x ), mix( mzH3( i + vec3( 0, 1, 0 ) ), mzH3( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( mzH3( i + vec3( 0, 0, 1 ) ), mzH3( i + vec3( 1, 0, 1 ) ), f.x ), mix( mzH3( i + vec3( 0, 1, 1 ) ), mzH3( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
float mzH2( vec2 p ) { return fract( sin( dot( p, vec2( 127.1, 311.7 ) ) ) * 43758.5453 ); }
void mzBase( vec3 d, vec3 a, float r, float h, out vec3 e, out vec3 f1, out vec3 f2 ) { e = normalize( d / r + a * dot( a, d ) * ( 1.0 / h - 1.0 / r ) ); f1 = normalize( cross( abs( e.y ) < 0.9 ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 ), e ) ); f2 = cross( e, f1 ); }
// (from the grain of glass to the ball it was drawn out of, where every way is easy)
vec3 mzBola( vec3 v ) { return v / vMr.x + vMe.xyz * dot( vMe.xyz, v ) * ( 1.0 / vMr.y - 1.0 / vMr.x ); }
// (how far a point is from the skin of the drop: a ball, a small one over it, the cone that touches the two; n: its way out)
float mzGota( vec3 p, vec3 a, out vec3 n ) {
	float h = mzGt.w - mzGt.y, b = ( mzGt.x - mzGt.z ) / h, c = sqrt( 1.0 - b * b ), y = dot( p, a ) - mzGt.y; vec3 q = p - a * dot( p, a ); float x = max( length( q ), 1e-7 ), k = y * c - x * b;
	if ( k < 0.0 ) { n = normalize( q + a * y ); return length( vec2( x, y ) ) - mzGt.x; }
	if ( k > c * h ) { n = normalize( q + a * ( y - h ) ); return length( vec2( x, y - h ) ) - mzGt.z; }
	n = q / x * c + a * b; return x * c + y * b - mzGt.x;
}
// how much of a light that comes the way l (the person's own) gets under the hem to this foot: up through the hem's round it meets the wool, outside of it the day
float mzBarra( vec3 l ) {
	if ( mzHc.z < 0.5 || l.y < 0.02 || vMq > 12.5 ) return 1.0;
	vec2 q = vMp.xz - mzHc.xy; float h = mzHem[ 0 ].y, t, r = 1.0, an; vec2 c;
	for ( int i = 0; i < 2; i ++ ) { t = max( h - vMp.y, 0.0 ) / l.y; c = q + l.xz * t; an = fract( atan( c.x, c.y ) / 6.2831853 ) * 24.0; int a = int( an ); vec2 b = mix( mzHem[ a % 24 ], mzHem[ ( a + 1 ) % 24 ], fract( an ) ); r = b.x; h = b.y; }
	if ( vMp.y > h ) return 0.0; return smoothstep( - 0.004 - 0.045 * t, 0.004 + 0.045 * t, length( c ) - r );
}
// (a ball of glass gathers what comes the way l on the side away from it: a crescent along its edge; what comes from behind goes straight through)
float mzJunta( vec3 n, vec3 v, vec3 l ) { float c = dot( l, v ); vec3 p = l - v * c; float s = length( p ); return smoothstep( 0.66, 1.36, length( n - v * dot( n, v ) - p / max( s, 0.05 ) * 0.42 ) ) * s + max( - c, 0.0 ) * 0.8 * saturate( dot( n, v ) ); }
float mzDeixa( vec3 L ) { return mzBarra( mzMundo3 * ( vec4( L, 0.0 ) * viewMatrix ).xyz ); }
`;
  // the matter, before the light
  const MAPA = `
	vec4 mzT = texture2D( mzCor, vMu ), mzM = texture2D( mzMat, vMu ); vec3 mzN3 = texture2D( normalMap, vMu ).xyz; vec2 mzInc = vec2( 0.0 ); float mzPx = length( fwidth( vMp ) ); mzAO = mzN3.z; mzRug = mzM.r; mzMet = mzM.g > 0.5 ? 1.0 : 0.0; mzPel = mzM.b; mzPed = 0.0; mzGl = 0.0; mzNo = vec3( 0.0 ); mzLit = 0.0; vec3 mzC = mzT.rgb;
	if ( vMq > 14.5 ) {
		// (linen thread, two strands)
		float b = fract( vMf.x * 900.0 + vMr.z * 0.5 ); mzC = vec3( 0.40, 0.33, 0.235 ) * ( 0.6 + 0.5 * sin( b * 3.1416 ) ); mzNo = normalize( vMe.xyz * vMr.z + vMd * sqrt( max( 1.0 - vMr.z * vMr.z, 0.05 ) ) ); mzAO = 0.6; mzRug = 0.9; mzMet = 0.0; mzPel = 0.3;
	} else if ( vMq > 12.5 ) {
		vec3 P; if ( vMq < 13.5 ) { float q2 = dot( vMr.zw, vMr.zw ); if ( q2 > 1.0 ) discard; vec3 e, f1, f2; mzBase( vMd, vMe.xyz, vMr.x, vMr.y, e, f1, f2 ); vec3 u = f1 * vMr.z + f2 * vMr.w + e * sqrt( max( 1.0 - q2, 0.0 ) ); mzNo = normalize( mzBola( u ) ); P = u * vMr.x + vMe.xyz * dot( vMe.xyz, u ) * ( vMr.y - vMr.x ); } else { vec3 rd = - normalize( vViewPosition ); float d = 1.0, s = 0.0; P = vMd - rd * vMr.y * 1.5; for ( int i = 0; i < 24; i ++ ) { d = mzGota( P, vMe.xyz, mzNo ); if ( d < 4e-6 || s > vMr.y * 3.2 ) break; P += rd * d; s += d; } if ( d > 4e-5 ) discard; }
		int k = int( vMe.w + 0.5 ); vec4 vd = mzVd[ k ]; mzAbs = vd.xyz; mzLit = vd.w; mzGl = 1.0; mzAO = 0.9; mzRug = 0.16; mzMet = 0.0; mzPel = 0.0;
		// (the grain is of the wheel: it is a hair out of true, and its skin has gone a little dull in the ground of a pocket)
		vec3 V = normalize( vViewPosition ), t = refract( - V, mzNo, 0.66 ), u = mzBola( P ), w = mzBola( t ); float A = dot( w, w ), B = dot( u, w ), C = min( dot( u, u ) - 1.0, 0.0 ); mzCam = max( ( - B + sqrt( max( B * B - A * C, 0.0 ) ) ) / A, 0.0 ); vec3 sa = normalize( mzBola( normalize( u + w * mzCam ) ) ); mzC = mzLeite;
		if ( vMq > 13.5 ) { vec3 n; float s = 0.0; P -= mzNo * 2e-5; for ( int i = 0; i < 12; i ++ ) { float d = - mzGota( P + t * s, vMe.xyz, n ); if ( d < 4e-6 ) break; s += d; } mzCam = s; sa = n; }
		// (and out on the other side, bent once more: a ball of glass shows the day at its foot and the ground at its head)
		mzS = refract( t, - sa, 1.515 ); if ( dot( mzS, mzS ) < 0.5 ) mzS = reflect( t, sa );
	} else if ( vMq > 3.5 && vMq < 4.5 || vMq > 11.5 ) {
		// (the band: a plain web of thick yarn, each thread its own shade of sheep; the sock is of a finer one)
		vec2 pas = vMq > 11.5 ? vec2( 0.85 ) : vec2( 2.15, 1.70 ), g = vMf / pas + 0.55 * vec2( mzR3( vec3( vMf.x * 0.16, vMf.y * 0.9, 3.0 ) ), mzR3( vec3( vMf.x * 0.9, vMf.y * 0.16, 9.0 ) ) ), gi = floor( g ), e = fract( g ) - 0.5; float px = 1.0 / max( length( fwidth( g ) ), 1e-4 ), vz = smoothstep( 1.3, 3.2, px ), k = step( 0.5, fract( ( gi.x + gi.y ) * 0.5 ) ), a = k > 0.5 ? e.x : e.y, b = k > 0.5 ? e.y : e.x, to = mzH2( k > 0.5 ? vec2( gi.x, 1.7 ) : vec2( gi.y, 6.1 ) );
		mzInc = ( k > 0.5 ? vec2( a * 1.35, b * 0.75 ) : vec2( b * 0.75, a * 1.35 ) ) * 0.95 * vz; mzC *= mix( 1.0, ( 1.18 - 1.75 * a * a - 0.75 * b * b ) * ( 0.76 + 0.48 * to ), vz ); mzAO *= mix( 1.0, 1.0 - 1.5 * a * a - 0.6 * b * b, vz * 0.7 );
	} else if ( vMq > 4.5 && vMq < 5.5 ) { mzPed = smoothstep( 0.55, 0.85, mzPel ); mzPel = 0.0;   // (iron; and the stone in it, that is not wool: its number is how much light goes in)
	} else if ( vMq < 3.5 || vMq > 8.5 ) {
		// (the grain of the hide: small cushions with a crease between them, that open where it was bent; it is there from an arm's length in)
		float vz = smoothstep( 1.1, 2.6, 0.00085 / max( mzPx, 1e-6 ) ); if ( vz > 0.0 ) { vec3 p = vMp * 1150.0; float d = 0.35, n0 = mzR3( p ) + 0.45 * mzR3( p * 2.3 + 7.0 ); vec3 g = vec3( mzR3( p + vec3( d, 0, 0 ) ), mzR3( p + vec3( 0, d, 0 ) ), mzR3( p + vec3( 0, 0, d ) ) ) - mzR3( p ); mzNo = g / d * 0.30 * vz * ( 1.0 - 0.65 * mzPel ); float cr = smoothstep( 0.62, 0.38, n0 / 1.45 ); mzC *= 1.0 - 0.20 * cr * vz; mzRug = clamp( mzRug + ( cr - 0.4 ) * 0.10 * vz, 0.1, 1.0 ); }
	}
	diffuseColor.rgb = mzC;
`;
  const RELEVO = `
	if ( vMq > 12.5 ) normal = mzNo;
	else {
		vec3 m = vec3( mzN3.xy * 2.0 - 1.0, 0.0 ); if ( mzPed > 0.02 ) m.xy *= 1.0 + 0.7 * mzPed; m.z = sqrt( max( 1.0 - dot( m.xy, m.xy ), 0.02 ) ); normal = normalize( tbn * normalize( vec3( m.xy + mzInc * m.z, m.z ) ) );
		if ( vMq < 3.5 || vMq > 8.5 ) { vec3 g = normalize( normal ), k = ( viewMatrix * vec4( mzNo * mzMundo3, 0.0 ) ).xyz; normal = normalize( g - ( k - g * dot( g, k ) ) ); }
	}
`;
  // each light: leather is a dull skin with a shine that is grease; wool drinks it and gives some back at the edge; glass lets it in
  const DIRETA = `
	vec3 mzL = directLight.color * mzDeixa( directLight.direction ); float mzNL = dot( geometryNormal, directLight.direction ), mzNV = saturate( dot( geometryNormal, geometryViewDir ) );
	#ifndef MZ_LUZ
	if ( gpLuz.w > 0.5 && mzMet < 0.5 ) mzL = mix( mzL, vec3( dot( mzL, vec3( 0.30, 0.59, 0.11 ) ) ) * 0.94, 0.32 );
	#endif
	if ( mzGl > 0.5 ) {
		// (it goes in on the lamp's side, and the glass gathers it on the other: that is where a bead burns)
		vec3 den = exp( - mzAbs * ( vMr.x * 1.6 + 0.35 * mzCam ) ) * ( 0.10 + 2.3 * mzJunta( geometryNormal, geometryViewDir, directLight.direction ) ) * 0.27;
		float dw = saturate( ( mzNL + 0.35 ) / 1.35 ); vec3 lei = mzLeite * dw * dw * 0.92 * RECIPROCAL_PI; reflectedLight.directDiffuse += mzL * mix( den, lei, mzLit );
	} else {
		float w = mzPel > 0.02 ? 0.10 + 0.14 * mzPel : 0.08, d = saturate( ( mzNL + w ) / ( 1.0 + w ) ); d *= d * mix( 1.0, 1.0 / max( d, 0.25 ), 0.55 );
		#ifdef MZ_LUZ
		d = gpLarga( mzNL );
		#endif
		mzL *= mix( 1.0, smoothstep( 0.04, 0.5, mzAO ), 0.7 ); reflectedLight.directDiffuse += mzL * d * ( 1.0 - 0.04 ) * BRDF_Lambert( material.diffuseColor );
		if ( mzPed > 0.02 ) { vec3 ax = normalize( vNormal ), lt = directLight.direction - ax * dot( ax, directLight.direction ); reflectedLight.directDiffuse += mzPed * mzL * vec3( 0.150, 0.0150, 0.0040 ) * ( 0.25 + 1.6 * smoothstep( 0.02, -0.30, dot( geometryNormal, lt ) ) ) * smoothstep( -0.1, 0.4, dot( ax, directLight.direction ) ); }   // (a carnelian: what goes in on one side burns on the other)
		reflectedLight.directSpecular += mzL * vec3( 0.42, 0.36, 0.28 ) * mzPel * pow( 1.0 - mzNV, 3.0 ) * ( 0.06 + 0.35 * pow( saturate( - dot( directLight.direction, geometryViewDir ) ), 2.0 ) ) * smoothstep( - 0.6, 0.3, mzNL );
	}
	reflectedLight.directSpecular += mzL * saturate( mzNL ) * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material ) * ( mzGl > 0.5 ? 1.0 : 1.0 - 0.75 * mzPel );
`;
  // the light of the place: what the hollows see of it, and — for what shines — what stands before it: a bright sky, a line, the ground
  const SALA = `
	{
		vec3 irr = reflectedLight.indirectDiffuse / max( material.diffuseColor, vec3( 0.0002 ) );
		#ifndef MZ_LUZ
		if ( gpLuz.w > 0.5 ) irr = mix( irr, vec3( dot( irr, vec3( 0.30, 0.59, 0.11 ) ) ), 0.30 );
		#endif
		float nv = saturate( dot( geometryNormal, geometryViewDir ) ), fr = 0.04 + ( mzGl > 0.5 ? 0.40 : 0.96 ) * pow( 1.0 - nv, 5.0 );
		vec3 r = ( vec4( reflect( - geometryViewDir, geometryNormal ), 0.0 ) * viewMatrix ).xyz; float la = mzGl > 0.5 ? 0.30 : 0.03 + 0.55 * mzRug * mzRug + 0.25 * mzRug, li = 0.06 + 0.05 * sin( atan( r.x, r.z ) * 3.0 + 1.0 ); vec3 em = irr;
		#ifdef MZ_LUZ
		em = gpCeu( r ) * RECIPROCAL_PI;
		#endif
		vec3 mu = em * mix( vec3( 0.42, 0.38, 0.34 ), vec3( 1.55 ) + 1.1 * pow( saturate( 1.0 - abs( r.y - 0.25 ) ), 6.0 ), smoothstep( li - la, li + la, r.y ) );
		if ( mzGl > 0.5 ) {
			// (what is seen through it: the neck, if the way through meets it — a drop hangs free of it, and takes the day from behind —, the shoulders below, the day)
			vec3 f = ( vec4( mzS, 0.0 ) * viewMatrix ).xyz, q = mzMundo3 * f, dia = irr, alto = irr, dz = normalize( vec3( 0.0, 1.0, 0.0 ) + ( gpLuz.w < 0.5 ? gpLuz.xyz * 0.8 : vec3( 0.0 ) ) );   // (dz: where the sky is brightest, over the side of the sun)
			#ifdef MZ_LUZ
			dia = gpCeu( f ) * RECIPROCAL_PI; alto = gpCeu( dz ) * RECIPROCAL_PI;
			#endif
			vec2 o = vMp.xz + vec2( 0.0, 0.015 ); float a = max( dot( q.xz, q.xz ), 1e-4 ), b = dot( o, q.xz ), pe = b < 0.0 ? smoothstep( -0.0022, 0.0022, b * b / a - dot( o, o ) + 0.0034 ) * smoothstep( 0.95, 0.55, f.y ) * 0.7 : 0.0; pe = max( pe, vMq > 13.5 ? 0.75 * smoothstep( 0.05, -0.75, q.y ) : smoothstep( 0.35, -0.25, q.y ) );
			vec3 at = mix( dia * 0.62, irr * vec3( 0.50, 0.36, 0.28 ), pe ) * exp( - mzAbs * mzCam ) * 0.70;
			at += alto * exp( - mzAbs * ( vMr.x * 1.8 + 0.35 * mzCam ) ) * 2.1 * mzJunta( mzNo, geometryViewDir, ( viewMatrix * vec4( dz, 0.0 ) ).xyz ); at *= 1.0 - 0.45 * pow( 1.0 - nv, 3.0 );   // (the sky comes in by its head and is gathered along its foot; and the very edge shows the dark of the sides)
			reflectedLight.indirectDiffuse = mix( at, irr * mzLeite * 0.95 * mix( 1.0, 0.72, smoothstep( 0.6, - 0.8, ( vec4( mzNo, 0.0 ) * viewMatrix ).y ) ), mzLit ); reflectedLight.indirectSpecular = mu * fr;
		} else {
			vec3 al = min( material.diffuseColor, vec3( 0.9 ) ), mb = max( vec3( 0.06 + 0.94 * mzAO ), ( ( mzAO * ( 2.0404 * al - 0.3324 ) + ( - 4.7951 * al + 0.6417 ) ) * mzAO + ( 2.7552 * al + 0.6903 ) ) * mzAO ); reflectedLight.indirectDiffuse = irr * material.diffuseColor * mb;
			if ( mzPed > 0.02 ) reflectedLight.indirectDiffuse = mzPed * irr * mzAO * mix( vec3( 0.062, 0.0075, 0.0045 ), vec3( 0.34, 0.040, 0.010 ), smoothstep( -0.22, 0.34, dot( geometryNormal - normalize( vNormal ), ( viewMatrix * vec4( 0.0, -1.0, 0.0, 0.0 ) ).xyz ) ) );   // (the stone: dark where the sky goes in, and lit from within on the side below)
			float so = saturate( pow( nv + mzAO, 1.0 + 2.0 * ( 1.0 - mzRug ) ) - 1.0 + mzAO ); vec3 f0 = mix( vec3( 0.04 ), material.specularColor, mzMet ); reflectedLight.indirectSpecular = mu * so * ( f0 + ( max( vec3( 1.0 - mzRug ), f0 ) - f0 ) * pow( 1.0 - nv, 5.0 ) ) * ( 1.0 - 0.8 * mzPel ) * mix( 0.75, 1.0, mzMet ) + irr * vec3( 0.42, 0.36, 0.28 ) * mzPel * pow( 1.0 - nv, 3.0 ) * 0.22 * mzAO;
		}
	}
`;
  // (what throws a shade: the same net, turned to the lamp)
  const vira = (m, chave, U, cabeca) => { m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U); sh.vertexShader = '#define MZ_SOMBRA\n' + (cabeca ? '#define MZ_CABECA\n' : '') + sh.vertexShader; GP.remenda(sh, [['v', '#include <common>', '#include <common>\n' + VPARS], ['v', '#include <begin_vertex>', '#include <begin_vertex>\n{ vec2 uv = vec2( 0.0 );\n' + VERT + '}\n']]); }; m.customProgramCacheKey = () => chave + (cabeca ? ':cabeca' : ''); return m; };

  function material(c, d, cabeca) {
    const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 1, metalness: 1, normalMap: d.t.relevo }), U = d.U;
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, GP.U, U); if (cabeca) sh.vertexShader = '#define MZ_CABECA\n' + sh.vertexShader; if (nova()) sh.fragmentShader = '#define MZ_LUZ\n' + sh.fragmentShader; GP.remenda(sh, [
        ['v', '#include <common>', '#include <common>\n' + VPARS], ['v', '#include <begin_vertex>', '#include <begin_vertex>\n' + VERT],
        ...(cabeca ? [['v', '#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nif ( mzQ > 7.5 ) objectNormal = mzVira( objectNormal, mzBal[ mzF.x > 0.0 ? 0 : 1 ] );\n']] : []),
        ['f', '#include <common>', '#include <common>\n' + PARS], ['f', '#include <map_fragment>', MAPA], ['f', '#include <roughnessmap_fragment>', 'float roughnessFactor = mzRug;\n'], ['f', '#include <metalnessmap_fragment>', 'float metalnessFactor = mzMet * 0.92;\n'], ['f', '#include <normal_fragment_maps>', RELEVO],
        ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe,
        ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', DIRETA],
        ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', ''],
        ['f', '#include <aomap_fragment>', SALA],
      ]);
    }; m.customProgramCacheKey = () => 'gp:miudezas' + (cabeca ? ':cabeca' : '') + (nova() ? ':luz' : ''); m.userData.U = U; return m;
  }

  // a level of the pack → { p, n, u, q, f, i }: plain numbers
  function abre(k) {
    const n = k.nv, v = GP.abre(k.v, Uint16Array), N = GP.abre(k.n, Int16Array), w = GP.abre(k.uv, Uint16Array), t = GP.abre(k.t, Int16Array), p = new Float32Array(n * 3), nn = new Float32Array(n * 3), u = new Float32Array(n * 2), f = new Float32Array(n * 2);
    for (let j = 0; j < 3; j++) { const a = k.caixa[j], s = (k.caixa[j + 3] - a) / 65535; for (let i = 0; i < n; i++) { p[i * 3 + j] = a + v[i * 3 + j] * s; nn[i * 3 + j] = N[i * 3 + j] / 32767; } } for (let i = 0; i < n * 2; i++) { u[i] = w[i] / 65535; f[i] = t[i] / 10; }
    return { n, p, nn, u, f, q: new Float32Array(GP.abre(k.k)), e: new Float32Array(n * 4), r: new Float32Array(n * 4), i: Array.from(GP.abre(k.i, Uint16Array)) };
  }
  // the string of beads: a disc of eight sides each (at the street, four), and between them the thread
  function contas(L, nivel) {
    const M = nivel ? 4 : 8, S = 1 / Math.cos(Math.PI / M), p = [], q = [], f = [], e = [], r = [], I = []; const poe = (P, Q, F, E, R) => { p.push(...P); q.push(Q); f.push(...F); e.push(...E); r.push(...R); return q.length - 1; };
    for (const b of L) { const k0 = q.length; for (let j = 0; j < M; j++) { const a = (j + 0.5) / M * Math.PI * 2; poe(b.slice(0, 3), CONTA, [0, 0], [b[3], b[4], b[5], b[8]], [b[7], b[6], Math.cos(a) * S, Math.sin(a) * S]); } for (let j = 2; j < M; j++) I.push(k0, k0 + j - 1, k0 + j); }
    if (!nivel) for (let i = 0; i < L.length; i++) { const a = L[i], b = L[(i + 1) % L.length], v = [0, 1, 2].map(j => b[j] - a[j]), l = Math.hypot(...v), g = l - a[6] - b[6]; if (g < 0.0004) continue; const t = v.map(x => x / l), k0 = q.length; for (const [o, d] of [[a, a[6] * 0.9], [b, -b[6] * 0.9]]) for (const s of [-1, 1]) poe([0, 1, 2].map(j => o[j] + t[j] * d), FIO, [d > 0 ? 0 : g, 0], [...t, 0], [0.00042, 0.00042, s, 0]); I.push(k0, k0 + 1, k0 + 2, k0 + 2, k0 + 1, k0 + 3); }
    const n = q.length, F = a => new Float32Array(a), nn = F(n * 3); for (let i = 0; i < n; i++) nn[i * 3 + 1] = 1; return { n, p: F(p), nn, u: F(n * 2), f: F(f), q: F(q), e: F(e), r: F(r), i: I };
  }
  // many nets as one
  function soma(X, L) {
    const n = L.reduce((a, l) => a + l.n, 0), g = new X.BufferGeometry(), J = (k, z) => { const o = new Float32Array(n * z); let a = 0; for (const l of L) { o.set(l[k], a); a += l.n * z; } return new X.BufferAttribute(o, z); }, I = []; let a = 0; for (const l of L) { for (const i of l.i) I.push(i + a); a += l.n; }
    g.setAttribute('position', J('p', 3)); g.setAttribute('normal', J('nn', 3)); g.setAttribute('uv', J('u', 2)); g.setAttribute('mzF', J('f', 2)); g.setAttribute('mzQ', J('q', 1)); g.setAttribute('mzE', J('e', 4)); g.setAttribute('mzR', J('r', 4)); g.setIndex(I); return g;
  }

  // the hem, asked of the wool: for each hour of its circle, how far out and how high the lowest of it is. What the wool's hand says of its net may change: without it, the bell that the shades were baked with
  function barra(c, d) {
    const h = d.hem || { c: [0, 0], r: [0.21, 0.19], y: 0.2 }, H = new Float32Array(48), C = [h.c[0], h.c[1], 1, d.chao.y]; for (let k = 0; k < 24; k++) { const a = k / 24 * Math.PI * 2; H[k * 2] = 1 / Math.hypot(Math.sin(a) / h.r[0], Math.cos(a) / h.r[1]); H[k * 2 + 1] = h.y; }
    const la = c.pac('pano:' + c.quem), k = la && la.niveis && la.niveis[0]; if (!k || !k.v || !k.caixa || k.caixa[1] > 0.7) return { H, C };   // (no wool on the table, or a bust's: the bell of the oven)
    const q = GP.abre(k.v, Uint16Array), P = (i, j) => k.caixa[j] + q[i * 3 + j] * (k.caixa[j + 3] - k.caixa[j]) / 65535, B = []; for (let i = 0; i < k.nv; i++) { const y = P(i, 1); if (y > 0.7) continue; const x = P(i, 0) - C[0], z = P(i, 2) - C[1], n = (Math.round(Math.atan2(x, z) / (Math.PI * 2) * 24) + 24) % 24; if (!B[n] || y < B[n][1]) B[n] = [Math.hypot(x, z), y]; }
    for (let n = 0; n < 24; n++) { let a = B[n]; for (let j = 1; !a && j < 6; j++) a = B[(n + j) % 24] || B[(n + 24 - j) % 24]; if (a) { H[n * 2] = a[0]; H[n * 2 + 1] = a[1]; } } return { H, C };
  }

  // the ground under the soles, and the skin under the string: a sheet that only darkens what lies behind it
  function sombra(c, d, nivel) {
    const X = c.THREE, [x0, z0, x1, z1] = d.chao.caixa, y = d.chao.y, p = [x0, y, z0, x1, y, z0, x0, y, z1, x1, y, z1], u = [0, 0, 1, 0, 0, 1, 1, 1], k = [0, 0, 0, 0], I = [0, 2, 1, 2, 3, 1];
    if (d.colo && nivel < 2) { const n = d.colo.length, b = k.length; for (const q of d.colo) for (const s of [0, 1]) { p.push(...q.slice(s * 3, s * 3 + 3)); u.push(s, 0); k.push(1); } for (let i = 0; i < n; i++) { const a = b + i * 2, e = b + (i + 1) % n * 2; I.push(a, a + 1, e, e, a + 1, e + 1); } }
    const g = new X.BufferGeometry(); g.setAttribute('position', new X.BufferAttribute(new Float32Array(p), 3)); g.setAttribute('uv', new X.BufferAttribute(new Float32Array(u), 2)); g.setAttribute('mzK', new X.BufferAttribute(new Float32Array(k), 1)); g.setIndex(I);
    const m = new X.MeshBasicMaterial({ map: GP.imagem(d.chao.img, {}), transparent: true, depthWrite: false, fog: false, toneMapped: false, side: X.DoubleSide, blending: X.CustomBlending, blendEquation: X.AddEquation, blendSrc: X.ZeroFactor, blendDst: X.SrcColorFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
    m.onBeforeCompile = sh => GP.remenda((sh.uniforms.mzSop = d.U.mzSop, sh), [['v', '#include <common>', '#include <common>\nattribute float mzK;\nvarying float vMk;\nvarying float vMl;\nuniform float mzSop;\n' + GP.GLSL.sopro], ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvMk = mzK; vMl = uv.x; if ( mzK > 0.5 ) transformed += gpSopro( position, 1.05 ) * mzSop;\n'], ['f', '#include <common>', '#include <common>\nvarying float vMk;\nvarying float vMl;\n'],
      ['f', '#include <map_fragment>', 'float mzS0 = texture2D( map, vMapUv ).r; if ( vMk > 0.5 ) { float a = abs( vMl * 2.0 - 1.0 ); mzS0 = 1.0 - 0.62 * exp( - a * a * 7.0 ) * smoothstep( 1.0, 0.6, a ); } diffuseColor.rgb = mix( vec3( 1.0 ), vec3( mzS0 ) * vec3( 1.0, 0.985, 0.97 ), 0.92 );\n']]);
    m.customProgramCacheKey = () => 'gp:miudezas-chao'; const o = new X.Mesh(g, m); o.name = 'miudezas-chao'; o.userData.semSombra = true; o.renderOrder = 2; o.castShadow = false; return o;
  }

  GP.parte('miudezas', {
    ordem: 35,
    faz(c) {
      const d = c.pac('miudezas:' + c.quem); if (!d) return null; const X = c.THREE, nv = c.nivel || 0, T = a => a[Math.min(nv, a.length - 1)], v3 = a => new X.Vector3(...a);
      d.t = { cor: GP.imagem(d.cor, { cor: 1, vira: 1 }), relevo: GP.imagem(d.relevo, { vira: 1 }), mat: GP.imagem(d.materia, { vira: 1 }) }; const B = barra(c, d), b = d.brincos || { e: { furo: [0, 0, 0] }, d: { furo: [0, 0, 0] } };
      d.U = { mzSop: { value: 0 }, mzCor: { value: d.t.cor }, mzMat: { value: d.t.mat }, mzHem: { value: Array.from({ length: 24 }, (_, i) => new X.Vector2(B.H[i * 2], B.H[i * 2 + 1])) }, mzHc: { value: new X.Vector4(...B.C) }, mzMundo3: { value: new X.Matrix3() }, mzVd: { value: VIDROS.map(([a, l]) => new X.Vector4(...a, l)) }, mzLeite: { value: v3(LEITE) }, mzGt: { value: new X.Vector4(...(d.gota || [0.0038, -0.0026, 0.0008, 0.0056])) }, mzBal: { value: [new X.Vector4(0, 0, 0, 1), new X.Vector4(0, 0, 0, 1)] }, mzFuro: { value: [v3(b.e.furo), v3(b.d.furo)] } };
      const m = material(c, d, false), O = [], malha = (nome, L, mt, leve) => { const o = new X.Mesh(soma(X, L), mt); o.name = nome; if (leve && !nv) o.userData.dobro = soma(X, leve); const s = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); s.colorWrite = false; o.userData.sombra = vira(s, 'gp:miudezas-sombra', d.U, mt !== m); O.push(o); return o; };
      const corpo = [abre(T(d.malhas.pes))]; if (d.contas && nv < 2) corpo.push(contas(d.contas, nv)); malha('miudezas', corpo, m, nv ? null : [abre(d.malhas.pes[2] || d.malhas.pes[1])].concat(d.contas ? [contas(d.contas, 1)] : [])); if (d.malhas.anel && nv < 2) malha('miudezas-anel', [abre(T(d.malhas.anel))], m, nv ? null : [abre(d.malhas.anel[1])]);   // (the last of each: the light double that throws its shade, pele-malha.js)
      if (d.malhas.cabeca && nv < 2) {
        const L = [abre(T(d.malhas.cabeca))]; L[0].f.fill(0); for (const [k, s] of [['e', 1], ['d', -1]]) { const a = abre(T(d.malhas['brinco-' + k])); for (let i = 0; i < a.n; i++) a.f[i * 2] = s; const q = b[k], z = contas([[...q.meio, 0, 1, 0, q.raio[1], q.raio[0], 3, 0]], nv); for (let i = 0; i < z.n; i++) { z.f[i * 2] = s; if (!nv) z.q[i] = GOTA; } L.push(a, z); }   // (from the street the drop is a bead like the others)
        malha('miudezas-cabeca', L, material(c, d, true)).userData.rigida = true;
      }
      O.push(sombra(c, d, nv)); c.miudezas = { U: d.U, b: d.brincos }; return O;
    },
    cada(c) {
      const K = c.miudezas; if (!K) return; const X = c.THREE; K.U.mzSop.value = (c.vida && c.vida.respira) || 0; c.grupo.updateWorldMatrix(true, false); K.U.mzMundo3.value.setFromMatrix4(c.grupo.matrixWorld).transpose(); if (!K.b) return;
      // the earrings: where the hole of each lobe has been in the last second, and what a drop of glass on a hook does with it — a pendulum of 17 mm, that forgets in half a second
      const E = new X.Euler(), Q = new X.Quaternion(), rad = Math.PI / 180, gira = v => Q.setFromEuler(E.set(-v[1] * rad, v[0] * rad, -v[2] * rad, 'YXZ')), eixo = new X.Vector3(0, 1.600, -0.012), solta = GP.vive && !GP.pose, cab = t => (solta ? GP.vive(c, t).cabeca : (c.vida && c.vida.cabeca) || [0, 0, 0]), H = 1 / 90, N = solta ? 72 : 0, P = []; const t = c.t || 0; for (let i = -1; i <= N + 1; i++) P.push(cab(t - (N - i) * H));
      for (const [j, k] of [[0, 'e'], [1, 'd']]) {
        const f = new X.Vector3(...K.b[k].furo).sub(eixo), W = P.map(v => f.clone().applyQuaternion(gira(v))), l = 0.017, w2 = 9.81 / l, a = [0, 0], v = [0, 0]; for (let i = 1; i + 1 < W.length && N; i++) { const q = [0, 2].map((e, n) => -(W[i + 1].getComponent(e) - 2 * W[i].getComponent(e) + W[i - 1].getComponent(e)) / (H * H) / l); for (let n = 0; n < 2; n++) { v[n] += (q[n] - w2 * a[n] - 2 * 0.11 * Math.sqrt(w2) * v[n]) * H; a[n] += v[n] * H; } }
        const pende = new X.Vector3(Math.max(-0.45, Math.min(0.45, a[0])), -1, Math.max(-0.45, Math.min(0.45, a[1]))).normalize().applyQuaternion(gira(P[P.length - 2]).clone().invert()), q = new X.Quaternion().setFromUnitVectors(new X.Vector3(0, -1, 0), pende); K.U.mzBal.value[j].set(q.x, q.y, q.z, q.w);
      }
    },
  });
})();
