// olho: o olho de cada pessoa — o globo com a córnea saltada, a íris atrás dela vista por um raio que se dobra na água do olho, o branco que
// não é branco, a lágrima na borda das pálpebras e o canto rosado. As figuras (a íris, o branco) e a linha das pálpebras são do olho.py
// (pac/olho-<pessoa>.js: «olho:pai», «olho:filha»). Uma malha só por pessoa, um material só, duas imagens nossas.
//   O que ele lê da vida:  c.vida.olhar [graus para a esquerda dela, graus para cima] e c.vida.olha_a (metros até o que se olha, 1,5: os dois
//   olhos convergem ali); c.vida.pupila (mm de raio; sem ela, pela luz). As pálpebras, da malha da pele como ela está neste quadro (as suas
//   formas, quaisquer que sejam): quem escreve a vida registra-se antes, e o olho, depois da pele.
// How it is made. The eye's frame: millimetres, the globe's middle at the origin, z the way the eye looks («de dentro»); the socket's frame: the
// same middle, the person's own axes («da órbita»). Every light is asked three things — does the lid let it reach this point (oPalp: the ray goes
// out by the opening between the two curves of the lids, or not); how it falls on the white, a soft thing, or, bent at the cornea, on the threads
// of the iris, where it gathers on the side away from it; and what glint it leaves on the wet. The mirror of the cornea — the sky over the ground
// with its uneven line, the windows of a hall, its fire — is written, not photographed: at the size it has on an eye nobody reads a photograph,
// and everybody reads its cut by the lid and by the lashes.
(function () {
  const GP = window.__GP;
  const VERT_PARS = `
attribute float oQual;
uniform mat3 oGiro[ 2 ]; uniform vec3 oCentro[ 2 ]; uniform float oAtras;
varying vec3 vOd; varying vec3 vOs; varying vec3 vOq; varying vec3 vOn;
`;
  const VERT = `
	int oE = int( mod( oQual, 2.0 ) + 0.01 ); vOq = vec3( float( oE ), floor( oQual * 0.5 + 0.01 ), oQual > 5.5 ? fract( oQual ) * 2.5 : 0.0 );
	if ( oQual < 1.5 ) { vOd = position * 1000.0; vec3 oS = oGiro[ oE ] * position; vOs = oS * 1000.0; transformed = oCentro[ oE ] + oS; }
	else { vOs = ( position - oCentro[ oE ] ) * 1000.0; vOd = vOs; }
`;
  const FRAG_PARS = `
uniform sampler2D oTI; uniform sampler2D oTB; uniform mat3 oGiro[ 2 ]; uniform mat3 oV; uniform float oLid[ 24 ];
uniform vec4 oR; uniform vec4 oI; uniform vec4 oQ; uniform vec3 oBranco; uniform vec3 oCanto; uniform vec2 oPuxa;
// oR: the globe's radius, the height of the cornea's foot, the cornea's radius, the height of its middle · oI: the iris' radius, the pupil's, the height of the iris, where the pupil's edge is in the figure
// oPuxa: how far towards its light the game's own shadows are read (in the depth of the sun's picture, in metres): past the heads, whose shades the stage's fine picture throws — as the skin does
// oQ: how much of the veins, of the amber, of the old man's ring, how far the light that rules is spread (its half angle)
varying vec3 vOd; varying vec3 vOs; varying vec3 vOq; varying vec3 vOn;
int oE; float oS1; vec3 oP; vec3 oN; vec3 oNb; vec3 oVi; vec3 oAlb; vec3 oIri; vec3 oNi; vec2 oU; float oMi; float oMc; float oUp; float oLo; float oCeu; vec3 oNvd; float oLarg; float oPup; float oMole; vec3 oFr; float oVala; float oGota; float oDentro = 0.0;
float oCurva( int k, float x ) { float t = clamp( x, - 15.5, 15.5 ) / 14.0; int b = ( oE * 2 + k ) * 6; return oLid[ b ] + t * ( oLid[ b + 1 ] + t * ( oLid[ b + 2 ] + t * ( oLid[ b + 3 ] + t * ( oLid[ b + 4 ] + t * oLid[ b + 5 ] ) ) ) ); }
// (a ray from a point of the globe, of the socket's frame: how much of it goes out between the lids. m: how soft their edge is, in millimetres. The lashes let a part of it by)
float oPalp( vec3 p, vec3 d, float m, out float pestana ) {
	float rs = oR.x + 1.6, b = dot( p, d ), c = dot( p, p ) - rs * rs, t = c > 0.0 ? 0.0 : - b + sqrt( b * b - c ); vec3 q = p + d * t; float yu = oCurva( 0, q.x ) + 0.2;
	vec3 q2 = p + d * ( t + 4.5 ); pestana = smoothstep( - 0.6, 1.4, q2.y - yu - 0.9 ) * ( 1.0 - smoothstep( 9.0, 14.0, abs( q2.x ) ) );
	return smoothstep( - m, m, yu - q.y ) * smoothstep( - m, m, q.y - oCurva( 1, q.x ) + 0.25 ) * smoothstep( 0.5, 3.0, q.z );
}
float oPalp( vec3 p, vec3 d, float m ) { float e; float v = oPalp( p, d, m, e ); v = mix( v, 0.3 + 0.35 * v, smoothstep( 8.5, 13.0, abs( p.x ) ) ); return v * ( 1.0 - 0.52 * e ); }
// (by a flame the white is still a white: the part of the orange that the skin round it leaves out of the light, the eye leaves too, or it stands yellow in a face of gold)
vec3 oOuro( vec3 e ) { float y = dot( e, vec3( 0.2126, 0.7152, 0.0722 ) ); if ( y < 1e-5 ) return e; vec3 g = y * pow( max( e / y, vec3( 0.02 ) ), vec3( 0.60, 0.45, 0.62 ) ); g *= y / max( dot( g, vec3( 0.2126, 0.7152, 0.0722 ) ), 1e-5 ); return mix( e, g, smoothstep( 1.15, 2.6, e.r / max( e.b, 1e-5 ) ) ); }
// a light, on the matter of the eye. L: its way, of the view
vec3 oDifusa( vec3 Lv, vec3 cor ) {
	vec3 L = Lv * oV; float md = 0.30 + 5.0 * oQ.w;
	float n = dot( oNb, L ), w = saturate( ( n + 0.22 ) / 1.22 ); vec3 br = oAlb * w * mix( vec3( 1.0 ), vec3( 1.10, 0.96, 0.90 ), saturate( 1.0 - w * 2.2 ) ) * oPalp( oP, L, md );
	if ( oMi < 0.002 ) return br * cor;
	// (bent at the cornea, the light goes down to the threads: from where it came in, and gathered away from it)
	vec3 l = L * oGiro[ oE ]; if ( l.z < - 0.2 ) return br * ( 1.0 - oMi ) * cor; vec3 li = normalize( vec3( l.xy * 0.72, max( l.z, 0.0 ) + 0.55 ) ); float lt = length( l.xy );
	vec2 e = oU * oI.x + li.xy / li.z * 2.4; float fora = smoothstep( oI.x + 1.6, oI.x - 0.6, length( e ) ); vec3 en = oGiro[ oE ] * vec3( e, sqrt( max( oR.x * oR.x - dot( e, e ), 1.0 ) ) );
	float junta = dot( oU, - l.xy / max( lt, 1e-3 ) ), c = mix( 1.0, 0.30 + 2.3 * smoothstep( - 0.75, 1.0, junta ), smoothstep( 0.05, 0.75, lt ) );
	float ni = saturate( dot( oNi, li ) ) * smoothstep( - 0.2, 0.25, l.z ); return ( br * ( 1.0 - oMi ) + oIri * oMi * ni * c * mix( 0.25, 1.0, fora ) * oPalp( en, L, md ) ) * cor;
}
// the glint: the picture of the light itself on the wet, as wide as the light is
vec3 oBrilho( vec3 Lv, vec3 cor ) {
	vec3 L = Lv * oV; vec3 r = reflect( - oVi, oN ); float a = oQ.w * ( 1.0 + 1.6 * oMole ), f2 = oLarg * oLarg, a2 = a * a + f2 + 0.040 * oMole, x = 2.0 * ( 1.0 - dot( r, L ) ) / a2;
	float d = mix( 1.0 - smoothstep( 0.35, 1.55, x ), exp( - x * 1.2 ) * 0.8, oMole ) * 1.05 / a2 / PI; if ( d <= 0.0 ) return vec3( 0.0 ); float e; float p = oPalp( oP, L, 0.22, e );
	// (in a hall the one touch of light is the painter's, below: the flame's own picture beside it was a second button)
	return min( cor * d * oFr * p * ( 1.0 - 0.75 * e ), vec3( 9.0 ) ) * ( 1.0 - 0.9 * oVala ) * oGota * ( 1.0 - 0.97 * oDentro * ( 1.0 - oMole ) );
}
// what stands before the face, as the wet mirrors it. ceu, chao: the light of the sky and of the ground there; fogo: the light of the room's fire and the way it comes from
vec3 oMundo( vec3 ceu, vec3 chao, vec3 fogo, vec3 df, float dentro ) {
	vec3 toque = vec3( 0.0 ), r = reflect( - oVi, oN ), w = normalize( ( vec4( oV * r, 0.0 ) * viewMatrix ).xyz ); float az = atan( w.x, w.z ), larg = 0.02 + oLarg * 1.5 + 0.35 * oMole;
	float linha = 0.10 + 0.09 * sin( az * 3.0 + 1.0 ) + 0.05 * sin( az * 7.0 + 0.4 ) + 0.03 * sin( az * 17.0 ); vec3 f = mix( chao * 0.55, mix( ceu, vec3( dot( ceu, vec3( 0.33 ) ) ), 0.35 ) * ( 0.75 + 0.75 * pow( saturate( 1.0 - w.y ), 3.0 ) ), smoothstep( linha - larg, linha + larg, w.y ) );
	// (out of doors: the bright piece of the sky by the sun's side, high before the face — the painter's touch of light, there even when the brow keeps the sun itself out)
	#if ( NUM_DIR_LIGHTS > 0 )
	vec3 so = directionalLights[ 0 ].direction * oV, dc = normalize( vec3( clamp( so.x, - 0.50, 0.50 ), 0.72, 0.72 ) ); float ac = acos( clamp( dot( r, dc ), - 1.0, 1.0 ) ); toque = mix( ceu, vec3( dot( ceu, vec3( 0.33 ) ) ), 0.75 ) * ( 26.0 + 60.0 * smoothstep( 0.05, 0.25, oLarg ) ) * ( 1.0 - dentro ) * ( 1.0 - 0.8 * oMole ) * smoothstep( 0.17 + larg, 0.17 - larg - 0.05, ac );
	#endif
	if ( dentro > 0.01 ) {
		// (a hall: dark, with its tall windows where the day comes in, and columns; at night its fire low and wide)
		float j = az * 1.9099, k = abs( fract( j ) - 0.5 ), lj = larg + 0.05, jan = smoothstep( 0.19 + lj, 0.19 - lj, k ) * smoothstep( 0.16 - lj, 0.16 + lj, w.y ) * smoothstep( 0.66 + 2.0 * lj, 0.66 - 2.0 * lj, w.y ) * step( 0.45, fract( sin( floor( j ) * 12.9898 ) * 43758.5453 ) );
		vec3 s = ceu * ( 0.10 + 0.25 * ( 1.0 - smoothstep( - 0.5, 0.2, w.y ) ) + 2.8 * jan ); float q = dot( w, df ); s += fogo * ( 0.22 + 0.30 * ( 1.0 - smoothstep( - 0.6, 0.1, w.y ) ) + 0.8 * pow( saturate( q ), 5.0 ) ); f = mix( f, s, dentro );
		// (and by night the fire's own touch, high on the pupil's edge by its side, as out of doors the sky's)
		vec3 lf = df * oV, dc2 = normalize( vec3( 0.34 * smoothstep( - 0.25, 0.25, lf.x ) - 0.17, 0.44, 0.84 ) ); toque += fogo * dentro * 260.0 * ( 1.0 - oMole ) * smoothstep( 0.138 + larg, 0.138 - larg - 0.05, acos( clamp( dot( r, dc2 ), - 1.0, 1.0 ) ) );
	}
	float e; float p = oPalp( oP, r, 0.28 + larg, e ), fio = 0.62 + 0.38 * sin( r.x * 46.0 + 3.0 * sin( r.x * 9.0 ) ); e *= mix( 0.5, fio, ( 1.0 - smoothstep( 0.03, 0.10, oLarg ) ) );
	// (the brow and the nose are before the eye too: dark, the colour of flesh in shade)
	float testa = smoothstep( 0.62, 0.95, r.y ), lado = smoothstep( 0.55, 0.95, r.x * oS1 * - 1.0 ) * ( 1.0 - smoothstep( - 0.1, 0.5, r.y ) ); vec3 carne = ( ceu * 0.10 + chao * 0.22 + fogo * 0.14 ) * vec3( 1.0, 0.66, 0.52 );
	f = mix( f, carne, max( testa, lado * 0.8 ) ); f = mix( f, carne * 0.35, e * 0.85 ); f = mix( carne * mix( 0.5, 1.3, step( r.y, 0.0 ) ), f, p );
	// (the touch of light of afar: the painter keeps it when the eye is five points wide, or the look dies there)
	f += toque * p * ( 1.0 - 0.5 * e ); return f * oFr * RECIPROCAL_PI * min( 1.0, 0.45 + 2.2 * oGota );
}
`;
  // (the matter of the point, before any light: written where three.js makes its normal)
  const FRAG = `
	{
	oE = int( vOq.x + 0.5 ); oS1 = oE == 0 ? 1.0 : - 1.0; oP = vOs; oVi = normalize( vViewPosition ) * oV; vec3 pd = vOd; mat3 G = oGiro[ oE ];
	oUp = oCurva( 0, oP.x ) - oP.y; oLo = oP.y - oCurva( 1, oP.x ); oMi = 0.0; oVala = 0.0; oGota = 1.0; oMole = 0.0; oMc = 0.0; oU = vec2( 0.0 ); oNi = vec3( 0.0, 0.0, 1.0 ); oIri = vec3( 0.0 );
	float du = max( oUp, 0.0 ), dl = max( oLo, 0.0 );
	// how much of the sky the lids leave: the upper one a wall two millimetres high with its lashes and the brow, the lower one low and of light flesh
	float ab = 0.05 + 0.22 * ( du + dl ) * ( du + dl ); oCeu = ( 0.26 + 0.74 * du / sqrt( du * du + min( 10.0, ab ) ) ) * ( 0.62 + 0.38 * dl / sqrt( dl * dl + min( 1.6, ab ) ) ) * mix( 0.45, 1.0, ( 1.0 - smoothstep( 9.0, 16.5, abs( oP.x ) ) ) );
	if ( vOq.y < 0.5 || vOq.y > 2.5 ) {
		if ( vOq.y > 2.5 ) pd = vOs * G;
		float ro = length( pd.xy ); vec3 nb = pd / length( pd ), nc = normalize( pd - vec3( 0.0, 0.0, oR.w ) ); float kc = 1.0 - smoothstep( oI.x - 0.35, oI.x + 0.75, ro );
		vec2 bu = pd.xy / max( ro, 1e-4 ) * acos( clamp( nb.z, - 1.0, 1.0 ) ) * 0.358099 + 0.5; if ( oE == 1 ) bu.x = 1.0 - bu.x; vec4 b = texture2D( oTB, bu );
		// the wet lies on a skin that is not even: outside the cornea its mirror breaks into soft pieces
		vec3 on = vec3( sin( pd.y * 1.9 + b.b * 9.0 ), sin( pd.x * 2.3 + b.b * 11.0 ), 0.0 ) * 0.055 * ( 1.0 - kc ); vec3 nd = normalize( mix( nb, nc, kc ) + on ); oMole = 1.0 - kc; oVala = 4.0 * kc * ( 1.0 - kc ); oGota = 1.0 - 0.75 * kc * smoothstep( oI.x - 2.2, oI.x - 0.7, ro );   // (a light mirrored at the very rim of the iris is a button sewn to it: it goes down there)
		oN = G * nd; oNb = normalize( G * normalize( mix( nb, nc, 0.25 * kc ) ) );
		if ( vOq.y > 2.5 ) { float pz = smoothstep( 0.0, 0.42, vOq.z ); oNb = normalize( mix( oNb, normalize( vOn ), pz ) ); oN = normalize( mix( oN, oNb + G * on, pz ) ); }   // (the fold of the corner grows out of the globe: its rim was a step of light down the white)
		// the white: warm grey, darker and pinker to the corners, amber where the sun and the years were, its veins, and grey-blue at the foot of the cornea
		float lado = saturate( ( abs( oP.x ) - 5.0 ) / 9.0 ), nasal = saturate( ( - oP.x * oS1 - 5.5 ) / 7.0 ); oAlb = oBranco * mix( 1.0, 0.62, lado * lado );
		oAlb *= mix( vec3( 1.0 ), vec3( 0.97, 0.84, 0.60 ), oQ.y * b.g ); oAlb = mix( oAlb, oCanto, saturate( nasal * nasal * 0.35 + 0.25 * lado * lado + 0.25 * ( 1.0 - smoothstep( 0.0, 1.6, oLo ) ) ) );
		oAlb *= mix( vec3( 1.0 ), vec3( 0.86, 0.36, 0.30 ), saturate( oQ.x * b.r * ( 0.55 + 0.9 * lado ) ) ); oAlb *= mix( vec3( 1.0 ), vec3( 0.80, 0.80, 0.80 ), smoothstep( oI.x + 1.5, oI.x - 0.1, ro ) );
		// the pink corner: a small moist lump of flesh, a little uneven, and the fold beside it, half flesh half white
		if ( vOq.z > 0.02 ) { float lu = smoothstep( 0.24, 0.52, vOq.z + 0.10 * ( b.b - 0.5 ) ), pr = smoothstep( 0.04, 0.34, vOq.z ); oAlb = mix( oAlb, oCanto * vec3( 1.10, 0.95, 0.90 ), pr * 0.55 ); oAlb = mix( oAlb, oCanto * vec3( 1.0, 0.80, 0.76 ) * ( 0.9 + 0.2 * b.g ), lu ); oAlb *= 1.0 - 0.16 * exp( - pow( ( vOq.z - 0.29 ) / 0.07, 2.0 ) );
			vec3 q = oP * 3.1; oN = normalize( oN + 0.10 * lu * vec3( sin( q.y * 1.7 + q.z ), sin( q.x * 1.3 + 2.0 ), 0.0 ) ); }
		// the iris: where the ray, bent at the cornea, meets it
		oMi = 1.0 - smoothstep( oI.x - 0.42, oI.x + 0.16 + 0.12 * ( b.b - 0.5 ), ro );
		if ( oMi > 0.001 ) {
			vec3 v = oVi * G; vec3 rf = refract( - v, nc, 0.7485 ); float t = ( oI.z - pd.z ) / min( rf.z, - 0.12 ); vec2 u = ( pd.xy + rf.xy * t ) / oI.x; float l = length( u ); if ( l > 0.995 ) { u *= 0.995 / l; l = 0.995; }
			float pu = oI.y / oI.x, k = clamp( ( l - pu ) / ( 1.0 - pu ), 0.0, 1.0 ); vec2 dir = u / max( l, 1e-4 ), tu = dir * mix( oI.w, 1.0, k ) * 0.48; if ( oE == 1 ) tu.x = - tu.x; tu += 0.5; vec2 gx = dFdx( u ) * 0.48, gy = dFdy( u ) * 0.48;
			vec4 i0 = textureGrad( oTI, tu, gx, gy ); float pas = max( 0.006, length( gx ) ), hx = textureGrad( oTI, tu + vec2( pas, 0.0 ), gx, gy ).a - i0.a, hy = textureGrad( oTI, tu + vec2( 0.0, pas ), gx, gy ).a - i0.a; if ( oE == 1 ) hx = - hx;
			oU = u; oNi = normalize( vec3( vec2( - hx, - hy ) * 0.0075 / pas - u * 0.10, 1.0 ) ); oIri = i0.rgb * ( 0.62 + 0.5 * i0.a );
			// (the edge of the pupil, soft by half a tenth of a millimetre; and it lies in the shade of the threads)
			float bp = max( 0.018, fwidth( l ) * 0.7 ); oPup = smoothstep( pu - bp, pu + bp, l ); oIri *= oPup * ( 1.0 - 0.42 * smoothstep( 0.78, 1.0, l ) );
			// the old man's ring: a clouding of the cornea itself, so it does not move with the iris
			float ar = oQ.z * smoothstep( oI.x - 1.55, oI.x - 1.0, ro ) * smoothstep( oI.x - 0.30, oI.x - 0.75, ro ) * ( 0.8 + 0.2 * abs( pd.y ) / oI.x ); oIri = mix( oIri, vec3( 0.225, 0.205, 0.168 ), ar );
		}
	} else if ( vOq.y < 1.5 ) {
		// the tear: a thread of water in the corner between the lid and the globe
		oN = normalize( vOn ); oNb = oN; oAlb = mix( oBranco * 0.8, oCanto, 0.62 ); oCeu = max( oCeu, 0.40 ); oMole = 0.30;
		// (it is not a wire: the water stands higher here and lower there, and its light breaks)
		oGota = ( 0.04 + 0.20 * smoothstep( 6.5, 11.0, abs( oP.x ) ) ) * smoothstep( - 0.5, 0.9, sin( oP.x * 1.3 + 1.0 + oS1 ) + 0.5 * sin( oP.x * 3.7 ) );
	}
	// (where the lid lies on the globe no light reaches, whatever its side: the soft dark band under the upper one, a finer one over the lower)
	if ( vOq.y < 0.5 || vOq.y > 2.5 ) { float so = ( 1.0 - 0.74 * exp( - du * 0.66 ) ) * ( 1.0 - 0.30 * exp( - dl * 2.2 ) ); vec3 sc = pow( vec3( so ), vec3( 0.88, 1.05, 1.12 ) ); oAlb *= sc; oIri *= sc; }
	oNvd = oV * oN; float nv = saturate( dot( oN, oVi ) ); oLarg = length( fwidth( oN ) ); oFr = vec3( 0.024 + 0.976 * pow( 1.0 - nv, 5.0 ) * 0.7 ) * ( 1.0 - 0.88 * oVala );   // (the furrow round the cornea turns the mirror so fast that a light there would be a chip on the edge of the iris: the tear fills it)
	if ( vOq.y > 0.5 && vOq.y < 1.5 ) oFr = max( oFr, vec3( mix( 0.10, 0.03, smoothstep( 0.12, 0.45, fwidth( oP.x ) + fwidth( oP.y ) ) ) ) );   // (water in a hollow gathers what is before it: some of the line is always lit. From afar it goes, or it draws the eye with a chalk)
	normal = normalize( oV * oNb ); diffuseColor.rgb = mix( oAlb, oIri, oMi ); gpMole = 2.8;   // (the brow's and the nose's shade crosses the white as a dusk, not as a step)
	}
`;
  // (the rest of the light: the sky and the ground over all of it, as the lids leave them; what the lids throw back, pink; the room's fire; and the mirror)
  const LUZ = `#include <lights_fragment_maps>
	{
		vec3 oCe = vec3( 0.0 ), oCh = vec3( 0.0 );
		#if ( NUM_HEMI_LIGHTS > 0 )
		oCe = hemisphereLights[ 0 ].skyColor * gxSK; oCh = max( hemisphereLights[ 0 ].groundColor, hemisphereLights[ 0 ].skyColor * vec3( 0.38, 0.33, 0.27 ) * gxIn ) * gxSK;
		#endif
		vec3 oFo = vec3( 0.0 ), oDf = vec3( 0.0, 1.0, 0.0 );
		#ifndef GX_NOVOL
		if ( gxIn > 0.004 ) { vec4 F = gxVS < 0.5 ? gxVolF[ 0 ] : gxVS < 1.5 ? gxVolF[ 1 ] : gxVolF[ 2 ]; oFo = F.rgb * F.w * gxV.g * gxV.g * gxIn; vec3 d = gxVD.xyz * 2.0 - 1.0; oDf = d / max( length( d ), 0.05 ); }
		#endif
		reflectedLight.directSpecular += oMundo( oCe + ambientLightColor, oCh + ambientLightColor, oFo, oDf, gxIn );
	}`;
  const INDIRETA = `{
		// (the sky's blue half taken off: a part of what reaches the white has crossed the flesh of the lids)
		vec3 oI0 = oOuro( irradiance ), oIr = mix( oI0, dot( oI0, vec3( 0.30, 0.55, 0.15 ) ) * vec3( 1.07, 1.0, 0.90 ), 0.55 ); vec3 oB = oIr * vec3( 0.40, 0.22, 0.17 ) * ( 1.0 - oCeu ) * 0.6;
		reflectedLight.indirectDiffuse += RECIPROCAL_PI * ( oIr * oCeu * mix( oAlb, oIri * 0.85, oMi ) + oB * mix( oAlb, oIri * 0.4, oMi ) );
	}`;
  // (the second shadow asked from three places before the lids, straight ahead of the face — the brow's, the nose's, the hair's; the lids' own is oPalp's —, and what is between them is between them: asked point by point, a shade ended on the white in a step)
  const RECEBE = GP.recebe.map(r => [r[0], r[1], r[2].replace('gpManda( gxWP, gxNW,', 'oManda( gxWP,')]), MANDA = `
float oManda( vec3 p, vec3 L ) {
	if ( gpK.x < 0.5 ) return 1.0;
	vec3 f = normalize( ( vec4( oV[ 2 ], 0.0 ) * viewMatrix ).xyz ); float s[ 3 ];
	for ( int i = 0; i < 3; i ++ ) s[ i ] = gpManda( p + ( vec4( oV * ( vec3( float( i - 1 ) * 8.0, 0.5, 13.5 ) - oP ) * 0.001, 0.0 ) * viewMatrix ).xyz, f, L );
	float x = clamp( oP.x / 8.0, - 1.0, 1.0 ); return mix( s[ 1 ], x < 0.0 ? s[ 0 ] : s[ 2 ], abs( x ) );
}
`;

  function material(c, d, U) {
    const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3, metalness: 0 });
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, U); GP.remenda(sh, [
      ['v', '#include <common>', '#include <common>\n' + VERT_PARS], ['v', '#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n\tvOn = normal; if ( oQual < 1.5 ) objectNormal = oGiro[ int( oQual + 0.5 ) ] * normal;'], ['v', '#include <begin_vertex>', '#include <begin_vertex>\n' + VERT],
      // (the lids lie over the bulge of the cornea, which the mesh of the skin does not know: in depth alone, the eye stands a millimetre behind where it is seen)
      ['v', '#include <project_vertex>', '#include <project_vertex>\n\t{ vec4 oz = projectionMatrix * vec4( mvPosition.xyz * ( 1.0 + ( oQual < 1.5 ? oAtras : oQual > 5.5 ? - 0.0007 : - 0.0009 ) / length( mvPosition.xyz ) ), 1.0 ); gl_Position.z = oz.z / oz.w * gl_Position.w; }'],
      ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra + FRAG_PARS + MANDA], ...RECEBE,
      ['l', 'directionalLightShadow.shadowBias', 'directionalLightShadow.shadowBias - oPuxa.x'], ['l', 'pointLightShadow.shadowBias', 'pointLightShadow.shadowBias - oPuxa.y / ( pointLightShadow.shadowCameraFar - pointLightShadow.shadowCameraNear )'],
      ['l', 'gxIn = gxVolAt( gxWP, gxNW, gxV, gxVD, gxVS );', 'gxIn = gxVolAt( gxWP, gxNW, gxV, gxVD, gxVS ); oDentro = gxIn;'], ['f', '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + FRAG], ['f', '#include <lights_fragment_maps>', LUZ],
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'reflectedLight.directDiffuse += oDifusa( directLight.direction, oOuro( directLight.color ) ) * RECIPROCAL_PI;'],
      ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', 'reflectedLight.directSpecular += oBrilho( directLight.direction, directLight.color );'],
      ['p', 'reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', INDIRETA],
    ]); }; m.customProgramCacheKey = () => 'gp:olho'; return m;
  }

  // ------------------------------ the shape ------------------------------
  // (the globe from the front of it to where the lids hide it, the cornea's own ball on it; the tear a ribbon round the opening, laid anew at each
  // photograph on the lids as they are; the pink corner a small lump that goes with them. N: rings and turns by the level)
  const PERFIL = (r, rc, ri) => { const z0 = Math.sqrt(r * r - ri * ri), zc = z0 - Math.sqrt(rc * rc - ri * ri); return { z0, zc, z: q => { const a = Math.sqrt(Math.max(r * r - q * q, 0)); if (q > ri + 0.75) return a; const b = zc + Math.sqrt(Math.max(rc * rc - q * q, 0)), k = Math.max(0, Math.min(1, (q - ri + 0.45) / 1.2)), t = k * k * (3 - 2 * k); return b * (1 - t) + a * t; } }; };
  const NIV = [[14, 36, 8, 6, 1], [8, 22, 5, 4, 0], [5, 14, 3, 2, 0]];   // (rings and turns of the globe; columns of each corner's sheet, rows across it; whether the tear is there)
  const TIRA = 48;
  function forma(c, d, K) {
    const X = c.THREE, L = c.pac('pele:' + c.quem).olho, [NR, NT, CR, CT, FIO] = NIV[Math.min(c.nivel || 0, 2)], P = [], N = [], Q = [], I = []; const at = {};
    ['e', 'd'].forEach((s, e) => {
      const r = L[s].r * 1000, f = PERFIL(r, K.rc, K.ri), b0 = P.length / 3; P.push(0, 0, f.z(0) / 1000); N.push(0, 0, 1); Q.push(e);
      // (rings close where something happens: the foot of the cornea)
      for (let i = 1; i <= NR; i++) { const t = i / NR, th = 1.22 * (0.62 * t + 0.38 * t * t * t); const q = r * Math.sin(th); for (let j = 0; j < NT; j++) { const a = j / NT * 2 * Math.PI; const z = f.z(q); P.push(Math.cos(a) * q / 1000, Math.sin(a) * q / 1000, z / 1000); const l = Math.hypot(q, z); N.push(Math.cos(a) * q / l, Math.sin(a) * q / l, z / l); Q.push(e); } }
      for (let i = 0; i < NR; i++) for (let j = 0; j < NT; j++) { const j2 = (j + 1) % NT; if (!i) { I.push(b0, b0 + 1 + j, b0 + 1 + j2); continue; } const A = b0 + 1 + (i - 1) * NT + j, B = b0 + 1 + (i - 1) * NT + j2, C = b0 + 1 + i * NT + j, D = b0 + 1 + i * NT + j2; I.push(A, C, D, A, D, B); }
      const vira = e ? 1 : 0; if (FIO) { const t0 = at['tira' + e] = P.length / 3; for (let i = 0; i < 4 * TIRA; i++) { P.push(0, 0, 0); N.push(0, 0, 1); Q.push(2 + e); }
      for (let k = 0; k < 3; k++) for (let i = 0; i < TIRA; i++) { const i2 = (i + 1) % TIRA, A = t0 + k * TIRA + i, B = t0 + k * TIRA + i2, C = A + TIRA, D = B + TIRA; if (vira) I.push(A, C, D, A, D, B); else I.push(A, D, C, A, B, D); } }
      // the sheet of each corner: columns from the corner in, each across from the lower lid to the upper; the inner one carries the pink lump (in the quality: 1 at the corner, 0 four millimetres in)
      for (let l = 0; l < 2; l++) { const f0 = at['folha' + e + l] = P.length / 3; for (let i = 0; i <= CR; i++) for (let j = 0; j <= CT; j++) { P.push(0, 0, 0); N.push(0, 0, 1); Q.push(6 + e); }
        for (let i = 0; i < CR; i++) for (let j = 0; j < CT; j++) { const A = f0 + i * (CT + 1) + j, B = A + 1, C = A + CT + 1, D = C + 1; if (vira ^ l) I.push(A, B, D, A, D, C); else I.push(A, D, B, A, C, D); } }
    });
    const g = new X.BufferGeometry(); g.setAttribute('position', new X.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new X.Float32BufferAttribute(N, 3)); g.setAttribute('oQual', new X.Float32BufferAttribute(Q, 1)); g.setIndex(I); g.userData = { at, CR, CT, FIO }; return g;
  }

  // ------------------------------ the lids as they are now ------------------------------
  // (of the skin the eye knows only the numbers of the points round each opening, five rings of forty-eight; where they are it reads from the mesh itself, as its
  // forms leave it this very moment: whatever clay the head is of, whatever forms the face learns)
  function pele(c) {
    let o = null; c.grupo.traverse(m => { if (m.name === 'pele' && m.isMesh) o = m; }); const g = o ? o.geometry : (c.peleNua || (c.peleNua = GP.malhaDaPele(c))); return { p: g.attributes.position, M: (g.morphAttributes && g.morphAttributes.position) || [], w: (o && o.morphTargetInfluences) || [] };
  }
  // (the least squares of a curve of the fifth degree through the points of a lid, t = x / 14)
  function curva(p, out, b) {
    const M = Array.from({ length: 6 }, () => new Float64Array(7)); for (const [x, y] of p) { const t = x / 14, q = [1, t, t * t, t ** 3, t ** 4, t ** 5]; for (let i = 0; i < 6; i++) { for (let j = 0; j < 6; j++) M[i][j] += q[i] * q[j]; M[i][6] += q[i] * y; } } for (let i = 0; i < 6; i++) M[i][i] += 1e-5;
    for (let i = 0; i < 6; i++) { let k = i; for (let j = i + 1; j < 6; j++) if (Math.abs(M[j][i]) > Math.abs(M[k][i])) k = j; [M[i], M[k]] = [M[k], M[i]]; for (let j = i + 1; j < 6; j++) { const f = M[j][i] / M[i][i]; for (let l = i; l < 7; l++) M[j][l] -= f * M[i][l]; } }
    for (let i = 5; i >= 0; i--) { let s = M[i][6]; for (let j = i + 1; j < 6; j++) s -= M[i][j] * out[b + j]; out[b + i] = s / M[i][i]; }
  }
  function palpebras(c, d, S) {
    const K = pele(c), L = c.pac('pele:' + c.quem).olho, sinal = K.w.map(x => x.toFixed(4)).join(), g = S.malha.geometry, p = g.attributes.position, n = g.attributes.normal, { at, CR, CT, FIO } = g.userData;
    if (S.sinal === sinal) return; S.sinal = sinal;
    ['e', 'd'].forEach((s, e) => {
      const o = { n: 48, nb: d.nb }, C = L[s].c.map(x => x * 1000), r = L[s].r * 1000, A = d.aneis[s].map(a => { const q = new Float64Array(144); a.forEach((v, i) => { for (let k = 0; k < 3; k++) { let x = K.p.array[v * 3 + k]; for (let j = 0; j < K.M.length; j++) if (K.w[j]) x += K.w[j] * K.M[j].array[v * 3 + k]; q[i * 3 + k] = x * 1000 - C[k]; } }); return q; });
      const bx = [], cm = [], a2 = A[2]; for (let i = 0; i < o.n; i++) (i < o.nb ? bx : cm).push([a2[i * 3], a2[i * 3 + 1]]); cm.push(bx[0], bx[bx.length - 1]); curva(cm, S.U.oLid.value, e * 12); curva(bx, S.U.oLid.value, e * 12 + 6);
      // the tear: from the edge of the lid, a third of a millimetre up it, to the globe, half a millimetre out on it; hollow, as water is in a corner
      const t0 = at['tira' + e], v3 = i => [a2[i * 3], a2[i * 3 + 1], a2[i * 3 + 2]], P9 = i => [A[1][i * 3], A[1][i * 3 + 1], A[1][i * 3 + 2]], un = q => { const l = Math.hypot(...q) || 1; return q.map(x => x / l); };
      const meio = [0, 0, 0]; for (let i = 0; i < o.n; i++) for (let k = 0; k < 3; k++) meio[k] += a2[i * 3 + k] / o.n;
      if (FIO) for (let i = 0; i < o.n; i++) {
        const P0 = v3(i), up = P9(i), ant = v3((i + o.n - 1) % o.n), pos = v3((i + 1) % o.n), ta = un(pos.map((x, k) => x - ant[k])), nb = un(P0); let de = [ta[1] * nb[2] - ta[2] * nb[1], ta[2] * nb[0] - ta[0] * nb[2], ta[0] * nb[1] - ta[1] * nb[0]]; if (de[0] * (meio[0] - P0[0]) + de[1] * (meio[1] - P0[1]) < 0) de = de.map(x => -x); de = un(de);
        const baixo = i < o.nb, fino = Math.max(0, Math.min(1, (10.5 - Math.abs(P0[0])) / 5)), alto = (baixo ? 0.30 : 0.10) * fino, fora = (baixo ? 0.42 : 0.16) * fino, sobe = un(up.map((x, k) => x - P0[k]));
        for (let k = 0; k < 4; k++) { const t = k / 3, a = (1 - t) * (1 - t), b = t * t; let q = P0.map((x, j) => x + sobe[j] * alto * a + de[j] * (fora * b + 0.02 * fino)); const l = Math.hypot(...q); if (k === 3) q = q.map(x => x * (r - 0.03) / l); else if (l < r + 0.02) q = q.map(x => x * (r + 0.02) / l);
          const j = t0 + k * TIRA + i, m = un(de.map((x, z) => x * (1 - t) * 1.0 + nb[z] * (0.25 + t))); p.setXYZ(j, (q[0] + C[0]) / 1000, (q[1] + C[1]) / 1000, (q[2] + C[2]) / 1000); n.setXYZ(j, ...m); }
      }
      // the white goes on to the corners, where a ball that turns has left the lids (they stand a millimetre before it there, and the inner end four): a sheet between the two lids that
      // runs into the ball and is one surface with it; at the inner end it swells into the pink lump, with the fold beside it
      const lid = (x, l, K2 = 2) => { const v3 = i => [A[K2][i * 3], A[K2][i * 3 + 1], A[K2][i * 3 + 2]]; let a = null; for (let i = 0; i < 24; i++) { const j = l ? (o.n - i) % o.n : i, k = l ? o.n - i - 1 : i + 1, A2 = v3(j), B2 = v3(k), u = (x - A2[0]) / ((B2[0] - A2[0]) || 1e-6); if (u >= -1e-6 && u <= 1 + 1e-6) { a = A2.map((q, z) => q + (B2[z] - q) * u); break; } } return a; };
      for (let l = 0; l < 2; l++) { const f0 = at['folha' + e + l], ponta = v3(l ? 24 : 0), x0 = ponta[0], x1 = Math.sign(x0) * 5.6, W1 = CT + 1, G = [], cr = [], colunas = []; let ulo = ponta, uhi = ponta;
        for (let i = 0; i <= CR; i++) { const x = x0 + (x1 - x0) * Math.pow(i / CR, 1.15), lo = (i && lid(x, 0)) || ulo, hi = (i && lid(x, 1)) || uhi; ulo = lo; uhi = hi; const ab = Math.abs(hi[1] - lo[1]), cheio = Math.min(0.7, 0.13 * ab), faixa = [lid(x, 0, 3), lid(x, 0, 4), lid(x, 1, 3), lid(x, 1, 4)].filter(q => q && ab > 0.3);
          // (and before the strip by which the skin closes the corner, whatever way that one takes)
          let sobe = 0; for (const q of faixa) { const t = Math.max(0.12, Math.min(0.88, (q[1] - lo[1]) / (hi[1] - lo[1]))), h = 4 * t * (1 - t); sobe = Math.max(sobe, (q[2] + 0.15 - (lo[2] + (hi[2] - lo[2]) * t - 0.12 + h * cheio)) / Math.min(1, 2.2 * h)); } colunas.push([x, lo, hi, ab, cheio, Math.min(sobe, l ? 1.4 : 2.2)]); }
        // (what it rises for the strip, spread along the corner: one swelling, not a lump by each column)
        const S0 = i => { const f = k => colunas[Math.max(0, Math.min(CR, k))][5]; return Math.max(f(i - 1), f(i), f(i + 1)); };
        for (let i = 0; i <= CR; i++) { const [x, lo, hi, ab, cheio] = colunas[i], sobe = 0.25 * S0(i - 1) + 0.5 * S0(i) + 0.25 * S0(i + 1);
          for (let j = 0; j <= CT; j++) { const t = j / CT, h = 4 * t * (1 - t), X2 = i ? x : x0, y = lo[1] + (hi[1] - lo[1]) * t, dc = Math.hypot(X2 - x0, 1.25 * (t - 0.45) * ab + 0.10 * (X2 - x0)), b2 = r * r - X2 * X2 - y * y, bola = b2 > 0 ? Math.sqrt(b2) : -9, fl = lo[2] + (hi[2] - lo[2]) * t - 0.12 + h * cheio + sobe * Math.min(1, 2.2 * h), kk = 0.15 + 0.75 * h;
            let z = 0.5 * (fl + bola + Math.sqrt((fl - bola) * (fl - bola) + kk * kk)); if (!l) z += h * 0.40 * Math.exp(-Math.pow((dc - 1.9) / 1.05, 2)) - h * 0.12 * Math.exp(-Math.pow((dc - 3.7) / 0.5, 2)); z += (bola - 0.02 - z) * Math.max(0, Math.min(1, (6.8 - Math.abs(X2)) / 1.0)); z -= 1.4 * Math.max(0, 1 - ab / 1.2) * Math.min(1, i); G.push([X2, y, z]); cr.push(l ? 0 : Math.max(0, 1 - dc / 5)); } }
        for (let i = 0; i <= CR; i++) for (let j = 0; j <= CT; j++) { const at2 = (a, b) => G[Math.min(CR, a) * W1 + b], i2 = Math.max(i, 1), a = at2(i2 - 1, j), b = at2(i2 + 1, j), c1 = at2(i2, Math.max(0, j - 1)), d1 = at2(i2, Math.min(CT, j + 1)), dx = b.map((q, k) => q - a[k]), dy = d1.map((q, k) => q - c1[k]); let nn = un([dx[1] * dy[2] - dx[2] * dy[1], dx[2] * dy[0] - dx[0] * dy[2], dx[0] * dy[1] - dx[1] * dy[0]]); if (nn[2] < 0) nn = nn.map(x => -x);
          const q = G[i * W1 + j], m = f0 + i * W1 + j, kb = Math.max(0, Math.min(1, (8.6 - Math.abs(q[0])) / 1.8)), bl = un(q); nn = un(nn.map((x, k) => x + (bl[k] - x) * kb)); p.setXYZ(m, (q[0] + C[0]) / 1000, (q[1] + C[1]) / 1000, (q[2] + C[2]) / 1000); n.setXYZ(m, ...nn); g.attributes.oQual.setX(m, 6 + e + cr[i * W1 + j] * 0.4); } }
    });
    p.needsUpdate = n.needsUpdate = g.attributes.oQual.needsUpdate = true;
  }

  // ------------------------------ where it looks ------------------------------
  // (a point of the world, not an angle: the two eyes meet there. And the axis of the pupil is not the axis of sight — it stands two or three degrees out
  // of it in everyone, and without that the eyes of a statue seem to squint)
  const KAPA = 2.2;
  function olha(c, d, S) {
    const X = c.THREE, v = c.vida || {}, G = Math.PI / 180, o = v.olhar || d.olhar || [0, 0], h = (o[0] + (v.olhar ? 0 : 0)) * G, a = (o[1] + (v.olhar ? d.olhar[1] : 0)) * G, D = v.olha_a || 1.5, P = c.pac('pele:' + c.quem).olho, m = [0, 1, 2].map(k => (P.e.c[k] + P.d.c[k]) / 2), T = [m[0] + Math.sin(h) * Math.cos(a) * D, m[1] + Math.sin(a) * D, m[2] + Math.cos(h) * Math.cos(a) * D];
    ['e', 'd'].forEach((s, e) => { const q = P[s].c, x = T[0] - q[0], y = T[1] - q[1], z = T[2] - q[2], yaw = Math.atan2(x, z) + (e ? -1 : 1) * KAPA * G, alto = Math.atan2(y, Math.hypot(x, z)); S.U.oGiro.value[e].setFromMatrix4(new X.Matrix4().makeRotationFromEuler(new X.Euler(-alto, yaw, 0, 'YXZ'))); });
  }

  GP.parte('olho', {
    ordem: 20,
    faz(c) {
      const d = c.pac('olho:' + c.quem), pe = c.pac('pele:' + c.quem); if (!d || !pe) return null; const X = c.THREE, P = pe.olho, r = P.e.r * 1000, K = { ri: d.iris_r, rc: 7.9 }, f = PERFIL(r, K.rc, K.ri), v3 = a => new X.Vector3(...a);
      const U = { oTI: { value: GP.imagem(d.iris, { cor: true }) }, oTB: { value: GP.imagem(d.branca) }, oGiro: { value: [new X.Matrix3(), new X.Matrix3()] }, oCentro: { value: [v3(P.e.c), v3(P.d.c)] }, oAtras: { value: [0.0009, 0.0014, 0.0022][Math.min(c.nivel || 0, 2)] }, oV: { value: new X.Matrix3() }, oLid: { value: new Float32Array(24) },
        oR: { value: new X.Vector4(r, f.z0, K.rc, f.zc) }, oI: { value: new X.Vector4(K.ri, 1.9, f.z0 - 0.35, d.pup) }, oQ: { value: new X.Vector4(d.veias, d.ambar, d.arco, 0.075) }, oBranco: { value: v3(d.branco) }, oCanto: { value: v3(d.canto) }, oPuxa: { value: new X.Vector2(0, 0.45) } };
      const o = new X.Mesh(forma(c, d, K), material(c, d, U)), m4 = new X.Matrix4(); o.name = 'olho'; o.userData.semSombra = true; o.onBeforeRender = (rr, sc, cam) => { U.oV.value.setFromMatrix4(m4.multiplyMatrices(cam.matrixWorldInverse, o.matrixWorld)); };
      c.olhos = { malha: o, U }; return o;
    },
    cada(c) {
      const S = c.olhos, d = c.pac('olho:' + c.quem); if (!S) return; palpebras(c, d, S); olha(c, d, S);
      // (the pupil by the light there is: a pin at noon, wide by a fire; less in the old)
      const v = c.vida || {}, sol = c.G.Realm.sun ? c.G.Realm.sun.intensity : 1, luz = GP.dentro ? Math.min(1, sol) * 0.25 : Math.min(1, sol / 2); S.U.oI.value.y = v.pupila || (2.75 - 1.35 * Math.sqrt(luz)) * d.pupila; S.U.oQ.value.w = GP.dentro ? 0.15 : 0.075; const s = c.G.Realm.sun; S.U.oPuxa.value.x = s && s.shadow ? 0.45 / Math.max(1, s.shadow.camera.far - s.shadow.camera.near) : 0;
    },
  });
})();
