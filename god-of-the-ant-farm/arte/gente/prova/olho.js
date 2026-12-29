// olho: o olho de cada pessoa — o globo com a córnea saltada, a íris atrás dela vista por um raio que se dobra na água do olho, o branco que
// não é branco, o canto rosado e, por cima, a borda molhada das pálpebras com o fio de lágrima. As figuras (a íris, o branco, e como um feixe de luz
// se junta na íris, medido num olho traçado) e os números dos pontos das pálpebras são do olho.py (olho-<pessoa>.js: «olho:pai», «olho:filha»).
// Duas malhas por pessoa (o olho, opaco; a borda, um véu por cima da pele e do globo, só de perto), um texto só, duas imagens nossas.
//   O que ele lê da vida:  c.vida.olhar [graus para a esquerda dela, graus para cima] e c.vida.olha_a (metros até o que se olha, 1,5: os dois
//   olhos convergem ali); c.vida.pupila (mm de raio; sem ela, pela luz). As pálpebras, da malha da pele como ela está neste quadro (as suas
//   formas, quaisquer que sejam): quem escreve a vida registra-se antes, e o olho, depois da pele.
// How it is made. The eye's frame: millimetres, the globe's middle at the origin, z the way the eye looks («de dentro»); the socket's frame: the
// same middle, the person's own axes («da órbita»). A light is asked two things — does the lid let it reach this point (oPalp: the ray goes out by
// the opening between the two curves of the lids, or not); how it falls on the white, a soft thing, or, bent at the cornea, on the threads of the
// iris (oGota: a table of a traced eye). What the wet mirrors is of two kinds, as painters have it: a veil — the sky over the roofs, the dark of a
// hall —, weak, cut by the brow, the lids and the lashes; and one clear light, the picture of what rules (oClarao): a flame upright, or the bright
// piece of sky; it stands where the cornea would show it, kept on the open eye, in the same place in both.
(function () {
  const GP = window.__GP;
  const VERT_PARS = `
attribute float oQual;
uniform mat3 oGiro[ 2 ]; uniform vec3 oCentro[ 2 ]; uniform float oAtras;
varying vec3 vOd; varying vec3 vOs; varying vec3 vOq; varying vec3 vOn;
#ifdef BEIRA
attribute vec3 oFio; varying vec3 vOf;
#endif
`;
  const VERT = `
	int oE = int( mod( oQual, 2.0 ) + 0.01 ); vOq = vec3( float( oE ), floor( oQual * 0.5 + 0.01 ), oQual > 5.5 ? fract( oQual ) * 2.5 : 0.0 );
	if ( oQual < 1.5 ) { vOd = position * 1000.0; vec3 oS = oGiro[ oE ] * position; vOs = oS * 1000.0; transformed = oCentro[ oE ] + oS; }
	else { vOs = ( position - oCentro[ oE ] ) * 1000.0; vOd = vOs; }
	#ifdef BEIRA
	vOf = oFio;
	#endif
`;
  const FRAG_PARS = `
uniform sampler2D oTI; uniform sampler2D oTB; uniform mat3 oGiro[ 2 ]; uniform mat3 oV; uniform float oLid[ 24 ];
uniform vec4 oR; uniform vec4 oI; uniform vec4 oQ; uniform vec4 oX; uniform vec3 oBranco; uniform vec3 oCanto; uniform vec3 oBeira; uniform vec3 oFogo; uniform vec4 oLuz[ 2 ]; uniform vec4 oModo; uniform float oPonto;
// oR: the globe's radius, the height of the cornea's foot, the cornea's radius, the height of its middle · oI: the iris' radius, the pupil's, the height of the iris' root, how much its cone rises
// oQ: how much of the veins, of the amber, of the old man's ring, and how far the light that rules is spread (its half angle) · oX: where the pupil's edge is in the figure, the brightest of the table of the beams, how wide the cloudy edge of the cornea is, how much water he has
// oLuz: the way the cornea faces where it shows the light that rules, in the socket's frame, and how much of it is shown · oModo: 1 by day, 0 by a flame; the half breadth and the half height of that picture, as turns of the cornea; how much of a flame's light a white gives back · oPonto: how many of its own points the picture has for each of a screen of 1080 lines, one at the least
varying vec3 vOd; varying vec3 vOs; varying vec3 vOq; varying vec3 vOn;
#ifdef BEIRA
varying vec3 vOf;
#endif
int oE; float oS1; vec3 oP; vec3 oPb; vec3 oN; vec3 oNb; vec3 oVi; vec3 oAlb; vec3 oIri; vec3 oNi; vec2 oU; float oMi; float oUp; float oLo; float oSee; float oLarg; float oMole; float oFr; float oVala; float oFora; float oGasto; float oLonge; float oPe; vec3 oEb = vec3( 0.0 ); vec3 oEi = vec3( 0.0 ); float oSomb = 1.0;
float oQuad( float x ) { return x * x; }   // (a pow of a number below zero is no number at all on many cards)
// (the height of a lid over the middle of the globe. k: 0 the upper, 1 the lower)
float oCurva( int k, float x ) { float t = clamp( x, - 15.5, 15.5 ) / 14.0; int b = ( oE * 2 + k ) * 6; return oLid[ b ] + t * ( oLid[ b + 1 ] + t * ( oLid[ b + 2 ] + t * ( oLid[ b + 3 ] + t * ( oLid[ b + 4 ] + t * oLid[ b + 5 ] ) ) ) ); }
// (a ray from a point of the globe, of the socket's frame: how much of it goes out between the lids. m: how soft their edge is, in millimetres. The lashes let a part of it by)
float oPalp( vec3 p, vec3 d, float m, out float pestana ) {
	float rs = oR.x + 1.6, b = dot( p, d ), c = dot( p, p ) - rs * rs, t = c > 0.0 ? 0.0 : - b + sqrt( b * b - c ); vec3 q = p + d * t; float yu = oCurva( 0, q.x ) + 0.2;
	vec3 q2 = p + d * ( t + 4.5 ); pestana = smoothstep( - 0.6, 1.4, q2.y - yu - 0.9 ) * ( 1.0 - smoothstep( 9.0, 14.0, abs( q2.x ) ) );
	return smoothstep( - m, m, yu - q.y ) * smoothstep( - m, m, q.y - oCurva( 1, q.x ) + 0.25 ) * smoothstep( 0.5, 3.0, q.z );
}
float oPalp( vec3 p, vec3 d, float m ) { float e; float v = oPalp( p, d, m, e ); v = mix( v, ( 0.3 + 0.35 * v ) * ( 1.0 - 0.6 * exp( - max( oUp, 0.0 ) * 0.9 ) ), smoothstep( 9.5, 14.0, abs( p.x ) ) ); return v * ( 1.0 - 0.45 * e ); }
// how much of all that is round the face the lids leave to a point of the globe: measured on the traced eye, between the table's own lids
float oVe( float xs, float du, float dl ) { float a = xs - 3.2; return 0.92 / ( 1.0 + a * a / 205.0 ) * ( 1.0 - 0.82 * exp( - max( du, 0.0 ) * 0.88 ) ) * ( 1.0 - 0.60 * exp( - max( dl, 0.0 ) * 0.885 ) ); }
// how a beam lies on the iris (u, its rim at 1), of a light that comes from l, of the eye's frame: sixteen halves of the disc, seven degrees apart, in the alpha of the white's figure
float oTelha( float i, vec2 q ) { i = min( i, 15.0 ); return textureLod( oTB, ( vec2( mod( i, 4.0 ), floor( i / 4.0 ) ) + clamp( q, vec2( 0.006 ), vec2( 0.994 ) ) ) * 0.25, 0.0 ).a; }
float oGota( vec2 u, vec3 l ) {
	float t = acos( clamp( l.z, - 1.0, 1.0 ) ) * 8.18511; if ( t > 15.9 ) return 0.0; vec2 d = l.xy / max( length( l.xy ), 1e-4 ), q = vec2( dot( u, d ) * 0.5 + 0.5, abs( u.x * d.y - u.y * d.x ) );
	float v = max( ( mix( oTelha( floor( t ), q ), oTelha( floor( t ) + 1.0, q ), fract( t ) ) - 0.12 ) / 0.88, 0.0 ); return v * v * oX.y * ( 1.0 - smoothstep( 14.5, 15.9, t ) );
}
// a light, on the matter of the eye: gathered apart for the white and for the iris (oEb, oEi). Lv: its way, of the view
void oJunta( vec3 Lv, vec3 cor ) {
	vec3 L = Lv * oV; float md = 0.30 + 5.0 * oQ.w, n = dot( oNb, L );
	#ifdef BEIRA
	oEb += cor * smoothstep( - 0.95, 1.05, n ) * mix( vec3( 1.0 ), vec3( 1.12, 0.92, 0.84 ), saturate( 0.8 - n ) );
	#else
	// (a wet cloud a millimetre deep: the light goes on in it past the edge, the red the farthest)
	vec3 w = saturate( ( n + vec3( 0.30, 0.21, 0.17 ) ) / vec3( 1.30, 1.21, 1.17 ) ); if ( oMi < 0.998 ) oEb += cor * w * oPalp( oPb, L, md );
	if ( oMi > 0.002 ) {
		// (it comes in by a place of the cornea turned toward it: there it is asked whether the lids let it)
		vec3 l = L * oGiro[ oE ], li = vec3( l.xy * 0.7485, sqrt( max( 1.0 - 0.5602 * dot( l.xy, l.xy ), 0.2 ) ) ); vec2 e = oU * oI.x + li.xy / li.z * 2.3; e *= min( 1.0, oI.x / max( length( e ), 1e-3 ) ); vec3 en = oGiro[ oE ] * vec3( e, oR.w + sqrt( oR.z * oR.z - dot( e, e ) ) );
		oEi += cor * oGota( oU, l ) * max( 1.0 - 0.55 * dot( oU, l.xy ), 0.0 ) * mix( 1.0, saturate( dot( oNi, li ) ) / li.z, 0.75 ) * oPalp( en, L, md );
	}
	#endif
}
// the glint of a light on the wet that is not the cornea: broad and broken, for the skin of the white is not even
vec3 oBrilho( vec3 Lv, vec3 cor ) {
	if ( oMole < 0.02 ) return vec3( 0.0 ); vec3 L = Lv * oV, r = reflect( - oVi, oN ); float a2 = oQ.w * oQ.w * 1.6 + 0.012 + oLarg * oLarg + 0.03 * smoothstep( 0.02, 0.25, vOq.z ), x = 2.0 * ( 1.0 - dot( r, L ) ) / a2; if ( x > 9.0 ) return vec3( 0.0 );
	float e = 0.0, p = 1.0;
	#ifndef BEIRA
	p = oPalp( oP, L, 0.35, e );
	#endif
	return min( cor * exp( - x ) / a2 / PI * oFr * oMole * p * ( 1.0 - 0.6 * e ), cor * 0.22 ) * oPe;
}
// what stands before the face, as the wet mirrors it: a veil. ceu, chao: the light of over the person and of under her; K: the light that rules, df the way it comes from
vec3 oMundo( vec3 ceu, vec3 chao, vec3 K, vec3 df, float dentro ) {
	vec3 r = reflect( - oVi, oN ), w = normalize( ( vec4( oV * r, 0.0 ) * viewMatrix ).xyz ); float az = atan( w.x, w.z ), larg = 0.015 + oLarg * 1.2 + 0.30 * oMole;
	// (out of doors the sky over a line of roofs: gables and gaps)
	float g = az * 1.3 + 0.35, linha = 0.13 + 0.12 * ( 1.0 - 2.0 * abs( fract( g ) - 0.5 ) ) + 0.10 * step( 0.5, fract( g * 0.5 + 0.2 ) ) - 0.07 * smoothstep( 0.42, 0.48, abs( fract( g + 0.5 ) - 0.5 ) );
	vec3 cinza = vec3( dot( ceu, vec3( 0.30, 0.55, 0.15 ) ) ), f = mix( chao * 0.60, mix( ceu, cinza, 0.75 ) * ( 0.40 + 0.62 * pow( saturate( 1.0 - w.y ), 3.0 ) ) + K * oModo.x * 0.25 * pow( saturate( dot( w, df ) ), 6.0 ), smoothstep( linha - larg, linha + larg, w.y ) );
	// (a hall by night: dark, the lit floor under, the warm of the fire on its side; by day, what comes in by its door)
	vec3 s = mix( chao, ceu, 0.5 + 0.5 * w.y ); s = mix( s, vec3( dot( s, vec3( 0.33 ) ) ) * vec3( 1.10, 0.98, 0.84 ), 0.6 ) * 0.7 + K * ( 0.05 + 0.10 * ( 1.0 - smoothstep( - 0.6, 0.0, w.y ) ) + 0.35 * pow( saturate( dot( w, df ) ), 5.0 ) );
	// (and the door of the hall, cold, on the side away from the fire)
	vec3 fr = normalize( ( vec4( oV[ 2 ], 0.0 ) * viewMatrix ).xyz ), lx = cross( vec3( 0.0, 1.0, 0.0 ), fr ), pt = fr * 0.37 - lx * 0.93 * sign( dot( lx, df ) ); float da = atan( w.x * pt.z - w.z * pt.x, w.x * pt.x + w.z * pt.z ); s += dot( K, vec3( 0.33 ) ) * vec3( 0.86, 0.93, 0.98 ) * 1.5 * smoothstep( 0.19 + larg, 0.01 - larg, abs( da ) ) * smoothstep( 0.45 + larg, 0.25 - larg, w.y ) * smoothstep( - 0.34 - larg, - 0.14 + larg, w.y ) * ( 1.0 - 0.8 * oMole ); f = mix( f, s, dentro );
	// (the brow and the nose are before the eye too: dark, the colour of flesh in the shade; and the lids with their lashes)
	float e = 0.0, p = 1.0, fio = 0.62 + 0.38 * sin( r.x * 46.0 + 3.0 * sin( r.x * 9.0 ) );
	#ifndef BEIRA
	p = oPalp( oP, r, 0.28 + larg, e ); e *= mix( 0.5, fio, 1.0 - smoothstep( 0.03, 0.10, oLarg ) );
	#endif
	float testa = smoothstep( 0.60, 0.86, r.y + 0.10 * r.x * r.x ), lado = max( smoothstep( 0.55, 0.95, r.x * oS1 * - 1.0 ) * ( 1.0 - smoothstep( - 0.1, 0.5, r.y ) ), 1.2 * smoothstep( 0.45, 0.0, r.z ) * smoothstep( 0.1, 0.5, r.x * oS1 * - 1.0 ) ); vec3 carne = ( ceu * 0.10 + chao * 0.22 + K * 0.10 ) * vec3( 1.0, 0.66, 0.52 );
	f = mix( f, carne, max( testa, lado * 0.8 ) ); f = mix( f, carne * 0.35, e * 0.85 ); return mix( carne * mix( 0.5, 1.3, step( r.y, 0.0 ) ), f, p ) * RECIPROCAL_PI;
}
// the one clear light of the look. n: the way the wet faces here. → how much of it lies here, how much of that is its heart, and how high in it (- 1 its foot, 1 its head)
vec3 oClarao( vec3 n ) {
	vec4 o = oLuz[ oE ]; if ( o.w < 0.01 ) return vec3( 0.0 ); vec3 X = normalize( cross( vec3( 0.0, 1.0, 0.0 ), o.xyz ) ), Y = cross( o.xyz, X ), d = n - o.xyz; if ( dot( n, o.xyz ) < 0.4 ) return vec3( 0.0 );
	// (a flame there is half a millimetre wide, and at a metre and a half less than a point of the picture: the look died with it. So it is never less than a point and a half wide, as a picture of 1080 lines has them, nor more than a quarter of the iris; and its light goes down as it is spread, or it would be a lamp)
	vec2 m = max( oModo.yz, min( vec2( 0.53, mix( 1.03, 0.45, oModo.x ) ) * oLarg * oPonto, vec2( 0.20, mix( 0.34, 0.17, oModo.x ) ) ) ), q = vec2( dot( d, X ), dot( d, Y ) ) / m; float lume = max( pow( oModo.y * oModo.z / ( m.x * m.y ), 0.4 ), 0.42 ); float s = min( mix( 0.10, 0.16, oModo.x ) + 0.55 * oLarg / m.x, 0.9 );
	if ( oModo.x < 0.5 ) { // (a flame: a drop with its point up, leaning a little)
		float y = q.y, w = y < - 0.35 ? sqrt( max( 1.0 - ( y + 0.35 ) * ( y + 0.35 ) / 0.4225, 0.0 ) ) : pow( max( 1.0 - ( y + 0.35 ) / 1.35, 0.0 ), 0.75 ), b = w - abs( q.x - 0.14 * sin( y * 2.4 + 0.6 ) ); b = min( b, ( 1.0 - abs( y ) ) * 1.6 ); return vec3( smoothstep( - s, s, b ) * lume, smoothstep( 0.05, 0.45 + s, b ), y );
	}
	// (by day: a soft oblong of bright sky, round at its corners, bowed by the cornea; its foot goes out over the roofs, one house taller than the rest)
	float pe = - 0.62 + 0.10 * q.x + 0.42 * smoothstep( 0.05 - s, 0.30 + s, q.x ), teto = smoothstep( pe - 0.26 - s, pe + 0.26 + s, q.y );
	vec2 a = abs( q + vec2( 0.12 * q.y, 0.24 * q.x * q.x ) ); float b = 1.0 - pow( pow( a.x, 3.0 ) + pow( a.y, 3.0 ), 0.3333 ); return vec3( smoothstep( - s, s, b ) * mix( 0.22, 1.0, teto ) * lume, smoothstep( 0.0, 0.5 + s, b ) * teto, q.y );
}
`;
  // the matter of the point, before any light: written where three.js makes its normal
  const FRAG = `
	#ifdef BEIRA
	{
	// the edge of a lid: two millimetres of moist flesh from the row of the lashes to the globe, paler than the skin, redder where it touches the eye; and the water that lies in that corner.
	// vOf: millimetres past the place where lid and globe meet (under 0: on the lid); 1 on the lower lid, 0 on the upper; how much of it is there (0 where the eye is shut)
	oE = int( vOq.x + 0.5 ); oS1 = oE == 0 ? 1.0 : - 1.0; oP = vOs; oVi = normalize( vViewPosition ) * oV; oLonge = max( smoothstep( 0.7, 2.6, length( fwidth( vOs ) ) * 0.7 ), 0.7 * smoothstep( 1.5, 3.4, length( vViewPosition ) ) ); oPe = 1.0; float x = vOf.x, px = fwidth( x ), baixo = vOf.y; oUp = 9.0; oLo = 9.0; oMi = 0.0; oVala = 0.0; oFora = 0.0; oU = vec2( 0.0 ); oIri = vec3( 0.0 ); oNi = vec3( 0.0, 0.0, 1.0 );
	vec3 n = normalize( vOn ); float lg = oP.x * 6.1 + oS1, ond = sin( lg ) + 0.6 * sin( lg * 2.7 + 1.3 ); oNb = n; float agua = smoothstep( - 0.45, 0.05, x );
	oN = normalize( n + vec3( 0.10 * sin( lg * 1.9 ), 0.07 * ond, 0.0 ) * mix( 1.0, 0.35, agua ) ); oMole = 1.0;
	oAlb = oBeira * mix( vec3( 1.0 ), vec3( 0.97, 0.76, 0.72 ), smoothstep( - 1.0, - 0.05, x ) ) * ( 1.0 + 0.045 * ond * smoothstep( - 0.2, - 0.8, x ) ); oAlb *= mix( 0.70, 1.0, max( baixo, smoothstep( - 1.7, - 0.9, x ) ) );
	float a = smoothstep( mix( - 1.60, - 2.30, baixo ), mix( - 0.70, - 1.35, baixo ), x ) * ( 1.0 - smoothstep( 0.10 - px * 0.2, 0.48 + px * 0.4, x ) ); diffuseColor.a = max( a, 0.12 * smoothstep( - 0.5, 0.0, x ) * ( 1.0 - smoothstep( 0.30, 0.55, x ) ) ) * vOf.z * ( 1.0 - 0.75 * oLonge );
	oSee = mix( 0.55, 0.92, baixo ) * mix( 1.0, 0.72, smoothstep( - 0.6, 0.2, x ) ); oLarg = length( fwidth( oN ) ); float nv = saturate( dot( oN, oVi ) ); oFr = ( 0.028 + 0.18 * pow( 1.0 - nv, 5.0 ) ) * smoothstep( - 1.55, - 0.85, x ) * mix( 0.45, 1.0, baixo );
	// (the thread of water: it stands higher here and lower there, and its light breaks; wider than a point of the picture, or it is a chalk line, so from afar it dims)
	float larg = max( 0.13, px * 0.75 ), fio = exp( - oQuad( ( x - 0.10 ) / larg ) ) * 0.13 / larg * smoothstep( - 0.55, 1.0, sin( oP.x * 1.25 + 1.0 + oS1 ) + 0.55 * sin( oP.x * 3.3 + 0.7 ) + 0.25 * oX.w ); oGasto = fio * baixo * oX.w * ( 1.0 - 0.6 * smoothstep( 8.0, 13.0, abs( oP.x ) ) );
	normal = normalize( oV * ( n + vec3( 0.0, 0.0, 1.2 ) ) ); diffuseColor.rgb = oAlb; gpMole = 2.8;   // (a shelf that looks up has the globe behind it and a lid and a brow over it: the light of all round comes to it from the front)
	}
	#else
	{
	oE = int( vOq.x + 0.5 ); oS1 = oE == 0 ? 1.0 : - 1.0; oP = vOs; oVi = normalize( vViewPosition ) * oV; oLonge = max( smoothstep( 0.7, 2.6, length( fwidth( vOs ) ) * 0.7 ), 0.7 * smoothstep( 1.5, 3.4, length( vViewPosition ) ) ); mat3 G = oGiro[ oE ]; vec3 pd = vOq.y > 2.5 ? vOs * G : vOd, vg = oVi * G;
		// (the sheet of a corner stands before the globe, with the lids: what is seen there is the globe behind it, as far as there is one)
		vec3 pl = pd; float ante = 0.0, solto = 0.0; if ( vOq.y > 2.5 ) { float h = dot( pd, vg ), dd = h * h - dot( pd, pd ) + oR.x * oR.x, v = 1.0 - smoothstep( 0.03, 0.16, vOq.z ); vec3 g = pd + vg * ( sqrt( max( dd, 6.0 ) ) - h ); pl = mix( pd, g, smoothstep( 4.0, 24.0, dd ) * v ); pd = mix( pd, g, v ); ante = dd < 0.0 ? 99.0 : sqrt( max( dd, 6.0 ) ) - sqrt( dd ); solto = smoothstep( 0.0, 4.0, - dd ); }   // (past the edge of the globe its figure goes on, drawn out; the light there is the sheet's own)
		// (and where the look meets the ball of the cornea itself: a mesh is flat between its points, and a sheet lies under the cornea when it comes there. Only its cap, past its foot: the rest of that ball is inside the globe, and drew a second iris in the far corner)
		{ vec3 q = pd - vec3( 0.0, 0.0, oR.w ); float h = dot( q, vg ), dd = h * h - dot( q, q ) + oR.z * oR.z; if ( dd > 0.0 ) { float k = sqrt( dd ) - h; q = pd + vg * k; k = ( 1.0 - smoothstep( oI.x - 0.05, oI.x + 0.45, length( q.xy ) ) ) * smoothstep( oR.y - 1.2, oR.y - 0.75, q.z ) * smoothstep( - 1.4, - 0.7, k + ante ) * ( 1.0 - smoothstep( 0.03, 0.16, vOq.z ) ); pd = mix( pd, q, k ); solto *= 1.0 - k; } }
	{ float b2 = oR.x * oR.x - dot( oP.xy, oP.xy ); oPb = vec3( oP.xy, min( oP.z, mix( oP.z, sqrt( max( b2, 0.0 ) ), smoothstep( 4.0, 30.0, b2 ) ) ) ); }   // (the point of the globe behind a sheet: a lid throws the same shade on both)
	oUp = oCurva( 0, oP.x ) - oP.y; oLo = oP.y - oCurva( 1, oP.x ); oMi = 0.0; oFora = 0.0; oGasto = 0.0; oU = vec2( 0.0 ); oNi = vec3( 0.0, 0.0, 1.0 ); oIri = vec3( 0.0 );
	// (a look that goes past the globe and past the cornea too meets nothing of either: its figure, drawn out before the eye, was a dark thread down the corner, a pupil a hair wide)
	float ro = length( pd.xy ) + 9.0 * solto; vec3 nb = normalize( pd ), nc = normalize( pd - vec3( 0.0, 0.0, oR.w ) ); float kc = ( 1.0 - smoothstep( oI.x - 0.30, oI.x + 0.70, ro ) ) * ( 1.0 - smoothstep( 0.03, 0.16, vOq.z ) );   // (none on the flesh of the corner: with the eye turned hard to the nose the grain carried pieces of a flame)
	vec2 bu = pd.xy / max( ro, 1e-4 ) * acos( clamp( nb.z, - 1.0, 1.0 ) ) * 0.358099 + 0.5; if ( oE == 1 ) bu.x = 1.0 - bu.x; vec4 b = texture2D( oTB, bu ); if ( vOq.y > 2.5 ) nb = normalize( pl );
	// the wet lies on a skin that is not even: outside the cornea its mirror breaks into soft pieces
	vec3 on = vec3( sin( pd.y * 1.9 + b.b * 9.0 ), sin( pd.x * 2.3 + b.b * 11.0 ), 0.0 ) * 0.055 * ( 1.0 - kc ); oMole = 1.0 - kc; oPe = smoothstep( oI.x + 0.2, oI.x + 2.8, ro ); oVala = 4.0 * kc * ( 1.0 - kc ); oN = G * normalize( mix( nb, nc, kc ) + on ); oNb = G * nb;
	if ( vOq.y > 2.5 ) { float pz = smoothstep( 0.0, 0.42, vOq.z ); oNb = normalize( mix( oNb, normalize( vOn ), pz ) ); oN = normalize( mix( oN, oNb + G * on, pz ) ); }   // (the fold of the corner grows out of the globe: its rim was a step of light down the white)
	// the white: hardly a colour; pinker to the inner corner and where the lids lie on it, amber where the sun and the years were, a few veins near the corners, grey-blue at the foot of the cornea
	float lado = saturate( ( abs( oP.x ) - 6.0 ) / 8.0 ), nasal = saturate( ( - oP.x * oS1 - 6.0 ) / 6.5 ), junto = exp( - max( min( oUp, oLo ), 0.0 ) * 1.5 ); oAlb = oBranco;
	oAlb *= mix( vec3( 1.0 ), vec3( 0.95, 0.80, 0.50 ), oQ.y * b.g ); oAlb = mix( oAlb, oCanto, saturate( nasal * nasal * 0.40 + 0.10 * lado * lado + 0.16 * junto ) );
	oAlb *= mix( vec3( 1.0 ), vec3( 0.82, 0.38, 0.32 ), saturate( oQ.x * b.r * ( 0.30 + 0.9 * lado ) ) ); oAlb *= mix( vec3( 1.0 ), vec3( 0.80, 0.83, 0.87 ), smoothstep( oI.x + 1.4, oI.x - 0.1, ro ) );
	// the pink corner: a small wet grain of flesh, a little uneven, and the fold beside it, half flesh half white
	if ( vOq.z > 0.02 ) { float cz = vOq.z + 0.05 * sin( oP.y * 2.6 + 1.0 ) + 0.35 * ( b.b - 0.5 ), lu = smoothstep( 0.26, 0.56, cz ), pr = smoothstep( 0.0, 0.40, cz ); oAlb = mix( oAlb, oCanto * vec3( 1.10, 1.02, 0.98 ), pr * 0.55 ); oAlb = mix( oAlb, oCanto * ( 0.92 + 0.16 * b.g ), lu ); oAlb *= mix( vec3( 1.0 ), vec3( 0.80, 0.56, 0.52 ), 0.75 * exp( - oQuad( ( cz - 0.27 ) / 0.055 ) ) );   // (the furrow between the grain and the fold)
		vec3 q = oP * 3.1; oN = normalize( oN + 0.22 * lu * vec3( sin( q.y * 2.3 + q.z ) + 0.6 * sin( q.x * 3.9 ), sin( q.x * 1.9 + 2.0 ) + 0.6 * sin( q.y * 4.3 + 1.0 ), 0.0 ) ); }
	// the iris: where the ray, bent at the cornea, meets its cone; the cloudy edge of the cornea lies over its root
	oMi = ( 1.0 - smoothstep( oI.x - oX.z, oI.x + 0.02, ro + 0.10 * ( b.b - 0.5 ) ) ) * ( 1.0 - smoothstep( 0.03, 0.16, vOq.z ) );
	if ( oMi > 0.001 ) {
		vec3 rf = refract( - vg, nc, 0.7485 ); float zi = oI.z + oI.w * 0.5; vec2 u = vec2( 0.0 ); for ( int i = 0; i < 4; i ++ ) { u = ( pd.xy + rf.xy * ( ( zi - pd.z ) / min( rf.z, - 0.05 ) ) ) / oI.x; zi = oI.z + oI.w * max( 1.0 - length( u ), 0.0 ); }
		float l = length( u ); oFora = smoothstep( 0.99, 1.06, l ); if ( l > 0.995 ) { u *= 0.995 / l; l = 0.995; } float pu = oI.y / oI.x, k = saturate( ( l - pu ) / ( 1.0 - pu ) );
		vec2 dir = u / max( l, 1e-4 ), tu = dir * mix( oX.x, 1.0, k ) * 0.48; if ( oE == 1 ) tu.x = - tu.x; tu += 0.5; vec2 gx = dFdx( u ) * 0.48, gy = dFdy( u ) * 0.48; vec4 i0 = textureGrad( oTI, tu, gx, gy );
		float pas = max( 0.006, length( gx ) ), hx = textureGrad( oTI, tu + vec2( pas, 0.0 ), gx, gy ).a - i0.a, hy = textureGrad( oTI, tu + vec2( 0.0, pas ), gx, gy ).a - i0.a; if ( oE == 1 ) hx = - hx;
		oU = u; oNi = normalize( vec3( vec2( - hx, - hy ) * 0.0075 / pas - dir * 0.05, 1.0 ) );
		// (the edge of the pupil, soft by half a tenth of a millimetre)
		float bp = max( 0.018, fwidth( l ) * 0.7 ); oIri = i0.rgb * smoothstep( pu - bp, pu + bp, l ) * ( 1.0 - 0.9 * oFora );
		// (the old man's ring: a clouding of the cornea itself, at its foot, so it does not move with the iris; torn, and more of it above and below)
		float ar = oQ.z * smoothstep( oI.x - 2.1, oI.x - 0.5, ro ) * ( 0.45 + 0.55 * abs( pd.y ) / max( ro, 1e-3 ) ) * ( 0.75 + 0.8 * ( b.b - 0.5 ) ); oIri = mix( oIri, vec3( 0.250, 0.262, 0.258 ), ar * 0.75 );
	}
	oSee = oVe( oP.x * oS1, oUp, oLo ); oSee += max( 0.46 * ( 1.0 - 0.55 * exp( - max( oUp, 0.0 ) * 0.9 ) ) - oSee, 0.0 ) * smoothstep( 0.05, 0.85, vOq.z ); float nv = saturate( dot( oN, oVi ) ); oLarg = length( fwidth( oN ) ); oFr = ( 0.0207 + 0.9793 * pow( 1.0 - nv, 5.0 ) * mix( 0.75, 0.25, oMole ) ) * ( 1.0 - 0.85 * oVala ) * ( vOq.y > 2.5 ? mix( smoothstep( 0.35, 0.85, oNb.z ), 1.0, kc ) : 1.0 );   // (the furrow round the cornea turns the mirror so fast that a light there would be a chip on the edge of the iris: the tear fills it)
	normal = normalize( oV * oNb ); diffuseColor.rgb = mix( oAlb, oIri, oMi ); gpMole = 2.8;   // (the brow's and the nose's shade crosses the white as a dusk, not as a step)
	}
	#endif
`;
  // the sum: the light of all round, as the lids leave it, and what the lids throw back, pink; by day, what a lit face gives its own eyes; the veil; and the clear light over all
  const LUZ = `#include <lights_fragment_maps>
	{
		vec3 K = gpFogo.rgb, up = normalize( oV[ 1 ] ), c0 = irradiance, cu = gpCeuV( up ), cd = gpCeuV( - up ), df = normalize( gpLuz.xyz - gxWP * gpLuz.w );
		#if ( NUM_DIR_LIGHTS > 0 )
		if ( gpLuz.w < 0.5 ) K = directionalLights[ 0 ].color * gpSol * gpAqui;
		#endif
		float dia = oModo.x; vec3 carne = oBeira * 0.72;
		// (the sky's blue half taken off: a part of what reaches the white has crossed the flesh of the lids)
		vec3 a = mix( c0, dot( c0, vec3( 0.30, 0.55, 0.15 ) ) * vec3( 1.05, 1.0, 0.94 ), 0.55 ), E = ( oEb * mix( oModo.w * mix( 0.52, 1.0, saturate( oSee / 0.78 ) ), 1.0, dia ) + a * oSee + a * ( 1.0 - oSee ) * carne * 0.8 ) * mix( oFogo, vec3( 1.0 ), dia );   // (by a flame a white is warmer than its light: a part of it has gone through the lids)
		// (by day the white is held between two bounds of what the cheek under it receives: never a hole, never a lamp)
		vec3 rosto = a + K * 0.72 * mix( 0.85, 1.0, oSomb ); float yr = max( dot( rosto, vec3( 0.2126, 0.7152, 0.0722 ) ), 1e-5 ), yE = dot( E, vec3( 0.2126, 0.7152, 0.0722 ) ), forma = oSee / 0.86; vec3 cor = mix( mix( rosto / yr, E / max( yE, 1e-6 ), 0.5 ), vec3( 1.06, 0.985, 0.975 ), 0.70 );
		E = mix( E, cor * yr * mix( 0.42, 0.58, smoothstep( 0.05, 0.95, yE / yr ) ) * mix( 0.30, 1.0, saturate( forma ) ), dia * 0.9 );
		E *= mix( 1.0, 0.80 * ( 1.0 - 0.45 * exp( - max( oUp, 0.0 ) * 0.35 ) ), oLonge );   // (from three metres on an eye is a dark form under the brow: the lashes, which no point of the picture can hold there, take a third of the white, the most under the upper lid)
		vec3 sai = oAlb * E;
		#ifndef BEIRA
		// (the iris: wide light comes to it as to the bottom of a cup — from the front, and the more from above the more it lies below)
		if ( oMi > 0.001 ) {
			float r = length( oU ), v = ( oGiro[ oE ] * vec3( oU, 0.0 ) ).y, vi = 1.0 - 0.85 * exp( - max( oUp - 0.1, 0.0 ) * 0.72 ); vec3 g = ( cu - cd ) * 0.5, Ei = oEi * mix( 1.4, 1.0, dia ) + 1.2 * ( 1.0 - 0.45 * smoothstep( 0.55, 0.98, r ) ) * vi * max( mix( a, vec3( dot( a, vec3( 0.33 ) ) ), 0.75 * dia ) * 0.9 - vec3( dot( g, vec3( 0.33 ) ) ) * v * 0.7, vec3( 0.0 ) ) * mix( 1.0, 0.55 + 0.60 * smoothstep( 0.55, - 0.70, v ), dia );
			Ei += dia * K * vi * ( 0.04 + 0.86 * smoothstep( 0.20, - 0.85, v ) ); sai = mix( sai, max( mix( vec3( dot( oIri, vec3( 0.33 ) ) ), oIri, mix( mix( 0.85, 1.3, smoothstep( - 0.02, 0.02, oIri.r - oIri.b ) ), 1.0, dia ) ), vec3( 0.0 ) ) * Ei * ( 1.0 - 0.3 * oLonge ), oMi );
		}
		#endif
		reflectedLight.indirectDiffuse += sai * RECIPROCAL_PI * ( 1.0 - oFr );
		reflectedLight.directSpecular += oMundo( cu, cd, K, df, gxIn ) * oFr;
		vec3 cl = vec3( 0.0 ); vec3 ouro = K / max( max( K.r, K.g ), max( K.b, 1e-5 ) ), claro = mix( ouro, vec3( 1.0, 0.90, 0.70 ), 0.55 ) * max( K.r, K.g ), beirada = ouro * vec3( 1.0, 0.52, 0.20 ) * K.r;
		if ( dia > 0.5 ) { float y = dot( mix( cu, a, 0.4 ), vec3( 0.33 ) ) + 0.35 * dot( K, vec3( 0.33 ) ); claro = y * vec3( 0.97, 1.0, 1.04 ); beirada = claro * 0.45; }
		#ifdef BEIRA
		// (the thread of water shows a crumb of whatever light there is)
		reflectedLight.directSpecular += ( claro * mix( 0.55, 0.38, dia ) * mix( 0.35, 1.0, oSomb ) + ( cu + cd ) * mix( 0.20, 0.10, dia ) ) * oGasto * RECIPROCAL_PI;
		reflectedLight.directSpecular /= max( diffuseColor.a, 0.04 ); irradiance = vec3( 0.0 );
		#else
		if ( oMole < 0.5 ) cl = oClarao( oN ) * vec3( smoothstep( 0.5, 0.95, 1.0 - oMole ), 1.0, 1.0 ); if ( cl.x > 0.0 ) { claro *= mix( 1.0 - 0.35 * smoothstep( 0.1, 0.9, cl.z ), 0.70 + 0.35 * smoothstep( - 0.6, 0.6, cl.z ), dia ); float e; float p = oPalp( oP, reflect( - oVi, oN ), 0.25, e ); reflectedLight.directSpecular += mix( beirada * 0.9, claro * 2.6, cl.y ) * cl.x * mix( 0.62, 1.0, p * ( 1.0 - 0.55 * e ) ) * oLuz[ oE ].w * mix( 0.62, 1.0, oSomb ) * ( 1.0 - 0.3 * dia * oLonge ) * RECIPROCAL_PI; }
		irradiance = vec3( 0.0 );
		#endif
	}`;
  // (the second shadow asked from three places before the lids, straight ahead of the face — the brow's, the nose's, the hair's; the lids' own is oPalp's —, and what is between them is between them: asked point by point, a shade ended on the white in a step)
  const RECEBE = GP.recebe.map(r => [r[0], r[1], r[2].replace('gpTom * gpManda( gxWP, gxNW,', 'oManda( gxWP,')]), MANDA = `
float oManda( vec3 p, vec3 L ) {
	if ( gpK.x < 0.5 ) return 1.0;
	vec3 f = normalize( ( vec4( oV[ 2 ], 0.0 ) * viewMatrix ).xyz ); float s[ 3 ];
	for ( int i = 0; i < 3; i ++ ) s[ i ] = gpManda( p + ( vec4( oV * ( vec3( float( i - 1 ) * 8.0, 0.5, 13.5 ) - oP ) * 0.001, 0.0 ) * viewMatrix ).xyz, f, L );
	float x = clamp( oP.x / 8.0, - 1.0, 1.0 ), r = mix( s[ 1 ], x < 0.0 ? s[ 0 ] : s[ 2 ], abs( x ) ); if ( gpEla ) oSomb = r; return r;
}
`;

  function material(c, U, beira) {
    const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3, metalness: 0 }); if (beira) { m.defines = Object.assign(m.defines || {}, { BEIRA: '' }); m.transparent = true; m.depthWrite = false; m.side = X.DoubleSide; m.forceSinglePass = true; }
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, U); GP.remenda(sh, [
      ['v', '#include <common>', '#include <common>\n' + VERT_PARS], ['v', '#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n\tvOn = normal; if ( oQual < 1.5 ) objectNormal = oGiro[ int( oQual + 0.5 ) ] * normal;'], ['v', '#include <begin_vertex>', '#include <begin_vertex>\n' + VERT],
      // (the lids lie over the bulge of the cornea, which the mesh of the skin does not know: in depth alone, the bulge stands a millimetre behind where it is seen — the globe hardly, or the dark wall behind the lower lid shows as a row of dashes —; and the wet edge a little before the skin it lies on)
      ['v', '#include <project_vertex>', '#include <project_vertex>\n\t{ vec4 oz = projectionMatrix * vec4( mvPosition.xyz * ( 1.0 + ( oQual < 1.5 ? oAtras * mix( 0.25, 1.0, smoothstep( 7.2, 5.2, length( position.xy ) * 1000.0 ) * step( 0.0, position.z ) ) : oQual < 5.5 ? - 0.00045 : 0.0 ) / length( mvPosition.xyz ) ), 1.0 ); gl_Position.z = oz.z / oz.w * gl_Position.w; }'],
      ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra + FRAG_PARS + MANDA], ...RECEBE,
      ['f', '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + FRAG], ['f', '#include <lights_fragment_maps>', LUZ],
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'oJunta( directLight.direction, directLight.color );'],
      ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', 'reflectedLight.directSpecular += oBrilho( directLight.direction, directLight.color );'],
    ]); }; m.customProgramCacheKey = () => 'gp:olho'; return m;
  }

  // ------------------------------ the shape ------------------------------
  // (the globe from the front of it to where the lids hide it, the cornea's own ball on it; the corners a sheet each, that goes with the lids. N: rings and turns by the level; columns of each corner's sheet, rows across it; columns of the wet edge)
  const PERFIL = (r, rc, ri) => { const z0 = Math.sqrt(r * r - ri * ri), zc = z0 - Math.sqrt(rc * rc - ri * ri); return { z0, zc, z: q => { const a = Math.sqrt(Math.max(r * r - q * q, 0)); if (q > ri + 0.6) return a; const b = zc + Math.sqrt(Math.max(rc * rc - q * q, 0)), k = Math.max(0, Math.min(1, (q - ri + 0.3) / 0.9)), t = k * k * (3 - 2 * k); return b * (1 - t) + a * t; } }; };
  const NIV = [[13, 32, 8, 6, 64], [8, 22, 5, 4, 0], [5, 14, 3, 2, 0]], FILAS = 7;
  function forma(c, d) {
    const X = c.THREE, L = c.pac('pele:' + c.quem).olho, [NR, NT, CR, CT] = NIV[Math.min(c.nivel || 0, 2)], P = [], N = [], Q = [], I = [], at = {};
    ['e', 'd'].forEach((s, e) => {
      const r = L[s].r * 1000, f = PERFIL(r, d.cornea.rc, d.iris_r), b0 = P.length / 3, vira = e ? 1 : 0; P.push(0, 0, f.z(0) / 1000); N.push(0, 0, 1); Q.push(e);
      // (rings close where something happens: the foot of the cornea)
      for (let i = 1; i <= NR; i++) { const t = i / NR, th = 1.22 * (0.62 * t + 0.38 * t * t * t), q = r * Math.sin(th), z = f.z(q), l = Math.hypot(q, z); for (let j = 0; j < NT; j++) { const a = j / NT * 2 * Math.PI, x = Math.cos(a) * q, y = Math.sin(a) * q; P.push(x / 1000, y / 1000, z / 1000); N.push(x / l, y / l, z / l); Q.push(e); } }
      for (let i = 0; i < NR; i++) for (let j = 0; j < NT; j++) { const j2 = (j + 1) % NT; if (!i) { I.push(b0, b0 + 1 + j, b0 + 1 + j2); continue; } const A = b0 + 1 + (i - 1) * NT + j, B = b0 + 1 + (i - 1) * NT + j2, C = b0 + 1 + i * NT + j, D = b0 + 1 + i * NT + j2; I.push(A, C, D, A, D, B); }
      // the sheet of each corner: columns from the corner in, each across from the lower lid to the upper; the inner one carries the pink grain (in the quality: 1 at the corner, 0 four millimetres in)
      for (let l = 0; l < 2; l++) { const f0 = at['folha' + e + l] = P.length / 3; for (let i = 0; i <= CR; i++) for (let j = 0; j <= CT; j++) { P.push(0, 0, 0); N.push(0, 0, 1); Q.push(6 + e); }
        for (let i = 0; i < CR; i++) for (let j = 0; j < CT; j++) { const A = f0 + i * (CT + 1) + j, B = A + 1, C = A + CT + 1, D = C + 1; if (vira ^ l) I.push(A, B, D, A, D, C); else I.push(A, D, B, A, C, D); } }
    });
    const g = new X.BufferGeometry(); g.setAttribute('position', new X.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new X.Float32BufferAttribute(N, 3)); g.setAttribute('oQual', new X.Float32BufferAttribute(Q, 1)); g.setIndex(I); g.userData = { at, CR, CT }; return g;
  }
  // (the wet edge: a ribbon round each opening, seven rows from the skin outside the lashes to half a millimetre up the globe)
  function fita(c) {
    const X = c.THREE, M = NIV[Math.min(c.nivel || 0, 2)][4], n = 2 * M * FILAS, I = [], Q = []; if (!M) return null; for (let e = 0; e < 2; e++) for (let k = 0; k < FILAS; k++) for (let i = 0; i < M; i++) { Q.push(2 + e); if (k < FILAS - 1) { const a = (e * FILAS + k) * M, b = a + M, j = (i + 1) % M; I.push(a + i, b + i, b + j, a + i, b + j, a + j); } }
    const g = new X.BufferGeometry(); for (const [k, z] of [['position', 3], ['normal', 3], ['oFio', 3]]) g.setAttribute(k, new X.Float32BufferAttribute(new Float32Array(n * z), z)); g.setAttribute('oQual', new X.Float32BufferAttribute(Q, 1)); g.setIndex(I); return g;
  }

  // ------------------------------ the lids as they are now ------------------------------
  // (of the skin the eye knows only the numbers of the points round each opening, six rings of forty-eight; where they are it reads from the mesh itself, as its
  // forms leave it this very moment: whatever clay the head is of, whatever forms the face learns)
  function pele(c) {
    let o = null; c.grupo.traverse(m => { if (m.name === 'pele' && m.isMesh) o = m; }); const g = o ? o.geometry : (c.peleNua || (c.peleNua = GP.malhaDaPele(c))); return { p: g.attributes.position, M: (g.morphAttributes && g.morphAttributes.position) || [], w: (o && o.morphTargetInfluences) || [] };
  }
  // (the least squares of a curve through the points of a lid, t = x / 14; g: how many numbers it has, six at the most)
  function curva(p, out, b, g = 6) {
    const M = Array.from({ length: 6 }, () => new Float64Array(7)); for (const [x, y] of p) { const t = x / 14, q = [1, t, t * t, t ** 3, t ** 4, t ** 5]; for (let i = 0; i < 6; i++) { for (let j = 0; j < 6; j++) M[i][j] += q[i] * q[j]; M[i][6] += q[i] * y; } } for (let i = 0; i < 6; i++) M[i][i] += i < g ? 1e-5 : 1e9;
    for (let i = 0; i < 6; i++) { let k = i; for (let j = i + 1; j < 6; j++) if (Math.abs(M[j][i]) > Math.abs(M[k][i])) k = j; [M[i], M[k]] = [M[k], M[i]]; for (let j = i + 1; j < 6; j++) { const f = M[j][i] / M[i][i]; for (let l = i; l < 7; l++) M[j][l] -= f * M[i][l]; } }
    for (let i = 5; i >= 0; i--) { let s = M[i][6]; for (let j = i + 1; j < 6; j++) s -= M[i][j] * out[b + j]; out[b + i] = s / M[i][i]; }
  }
  const altura = (L, e, k, x) => { const t = Math.max(-15.5, Math.min(15.5, x)) / 14, b = (e * 2 + k) * 6; return L[b] + t * (L[b + 1] + t * (L[b + 2] + t * (L[b + 3] + t * (L[b + 4] + t * L[b + 5])))); };
  const suave = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, mais = (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k], menos = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cruz = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], um = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }, entre = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

  function palpebras(c, d, S) {
    const K = pele(c), L = c.pac('pele:' + c.quem).olho, sinal = K.w.map(x => x.toFixed(4)).join(), olhar = S.U.oGiro.value.map(m => m.elements.map(x => x.toFixed(4)).join()).join('|'), novas = S.sinal !== sinal; if (!novas && S.olhar === olhar) return; S.sinal = sinal; S.olhar = olhar;
    const g = S.malha.geometry, p = g.attributes.position, n = g.attributes.normal, { at, CR, CT } = g.userData;
    ['e', 'd'].forEach((s, e) => {
      const C = L[s].c.map(x => x * 1000), r = L[s].r * 1000; if (novas) S.aneis[e] = d.aneis[s].map(a => { const q = new Float64Array(144); a.forEach((v, i) => { for (let k = 0; k < 3; k++) { let x = K.p.array[v * 3 + k]; for (let j = 0; j < K.M.length; j++) if (K.w[j]) x += K.w[j] * K.M[j].array[v * 3 + k]; q[i * 3 + k] = x * 1000 - C[k]; } }); return q; });
      const A = S.aneis[e], v3 = (i, k = 3) => [A[k][i * 3], A[k][i * 3 + 1], A[k][i * 3 + 2]];
      if (novas) { const bx = [], cm = []; for (let i = 0; i < 48; i++) (i < d.nb ? bx : cm).push(v3(i)); cm.push(bx[0], bx[bx.length - 1]); curva(cm, S.U.oLid.value, e * 12); curva(bx, S.U.oLid.value, e * 12 + 6); curva(bx, S.mansa, e * 12 + 6, 4); }
      if (S.fita) borda(c, d, S, e, C, r, A);
      if (!novas) return;
      // the white goes on to the corners, where a ball that turns has left the lids (they stand a millimetre before it there, and the inner end seven): a sheet between the two lids that
      // runs into the ball and is one surface with it; at the inner end it swells into the pink grain, with the fold beside it
      const lid = (x, l, K2 = 3) => { let a = null; for (let i = 0; i < 24; i++) { const j = l ? (48 - i) % 48 : i, k = l ? 48 - i - 1 : i + 1, A2 = v3(j, K2), B2 = v3(k, K2), u = (x - A2[0]) / ((B2[0] - A2[0]) || 1e-6); if (u >= -1e-6 && u <= 1 + 1e-6) { a = entre(A2, B2, u); break; } } return a; };
      for (let l = 0; l < 2; l++) { const f0 = at['folha' + e + l], ponta = v3(l ? 24 : 0), x0 = ponta[0], x1 = Math.sign(x0) * 5.6, W1 = CT + 1, G = [], cr = [], colunas = []; let ulo = ponta, uhi = ponta;
        for (let i = 0; i <= CR; i++) { const x = x0 + (x1 - x0) * Math.pow(i / CR, 1.15), lo = (i && lid(x, 0)) || ulo, hi = (i && lid(x, 1)) || uhi; ulo = lo; uhi = hi; const ab = Math.abs(hi[1] - lo[1]), cheio = Math.min(0.7, 0.13 * ab), faixa = [lid(x, 0, 4), lid(x, 0, 5), lid(x, 1, 4), lid(x, 1, 5)].filter(q => q && ab > 0.3);
          // (and before the strip by which the skin closes the corner, whatever way that one takes)
          let sobe = 0; for (const q of faixa) { const t = Math.max(0.12, Math.min(0.88, (q[1] - lo[1]) / (hi[1] - lo[1]))), h = 4 * t * (1 - t); sobe = Math.max(sobe, (q[2] + 0.15 - (lo[2] + (hi[2] - lo[2]) * t - 0.12 + h * cheio)) / Math.min(1, 2.2 * h)); } colunas.push([x, lo, hi, ab, cheio, Math.min(sobe, l ? 1.4 : 2.2)]); }
        // (what it rises for the strip, spread along the corner: one swelling, not a lump by each column)
        const S0 = i => { const f = k => colunas[Math.max(0, Math.min(CR, k))][5]; return Math.max(f(i - 1), f(i), f(i + 1)); };
        for (let i = 0; i <= CR; i++) { const [x, lo, hi, ab, cheio] = colunas[i], sobe = 0.25 * S0(i - 1) + 0.5 * S0(i) + 0.25 * S0(i + 1);
          // (its first and last rows go a third of a millimetre in under the lids: laid on their very edge, it left a hair's breadth open where two of their points fall between two of its own)
          for (let j = 0; j <= CT; j++) { const t = j / CT, h = 4 * t * (1 - t), X2 = i ? x : x0, por = j && j < CT ? 0 : Math.min(0.35, ab * 0.5), y = lo[1] + (hi[1] - lo[1]) * t + (j ? por : -por), dc = Math.hypot(X2 - x0, 1.25 * (t - 0.45) * ab + 0.10 * (X2 - x0)), b2 = r * r - X2 * X2 - y * y, bola = b2 > 0 ? Math.sqrt(b2) : -9, fl = lo[2] + (hi[2] - lo[2]) * t - 0.12 + h * cheio + sobe * Math.min(1, 2.2 * h), kk = 0.15 + 0.75 * h;
            let z = 0.5 * (fl + bola + Math.sqrt((fl - bola) * (fl - bola) + kk * kk)); if (!l) z += h * (0.66 * Math.exp(-Math.pow((dc - 1.9) / 1.0, 2)) - 0.20 * Math.exp(-Math.pow((dc - 3.6) / 0.6, 2))); z += (bola - 0.02 - z) * Math.max(0, Math.min(1, (6.8 - Math.abs(X2)) / 1.0)); z -= 1.4 * Math.max(0, 1 - ab / 1.2) * Math.min(1, i) + 0.6 * por; G.push([X2, y, z]); cr.push(l ? 0 : Math.max(0, 1 - dc / 5)); } }
        for (let i = 0; i <= CR; i++) for (let j = 0; j <= CT; j++) { const at2 = (a, b) => G[Math.min(CR, a) * W1 + b], i2 = Math.max(i, 1); let nn = um(cruz(menos(at2(i2 + 1, j), at2(i2 - 1, j)), menos(at2(i2, Math.min(CT, j + 1)), at2(i2, Math.max(0, j - 1))))); if (nn[2] < 0) nn = nn.map(x => -x);
          const q = G[i * W1 + j], m = f0 + i * W1 + j; nn = um(entre(nn, um(q), Math.max(0, Math.min(1, (8.6 - Math.abs(q[0])) / 1.8)))); p.setXYZ(m, (q[0] + C[0]) / 1000, (q[1] + C[1]) / 1000, (q[2] + C[2]) / 1000); n.setXYZ(m, ...nn); g.attributes.oQual.setX(m, 6 + e + cr[i * W1 + j] * 0.4); } }
    });
    if (novas) p.needsUpdate = n.needsUpdate = g.attributes.oQual.needsUpdate = true; if (S.fita) for (const k of ['position', 'normal', 'oFio']) S.fita.geometry.attributes[k].needsUpdate = true;
  }
  // the wet edge of one eye, laid on the lids and on the eye as both are now: from half a millimetre outside the lashes, over the two millimetres of the edge, to the globe — or the cornea, where it has come
  // under the lid — and half a millimetre up it, hollow, as water is in a corner. Where the lids have left the ball it ends on the sheet of the corner; where they are shut there is none
  function borda(c, d, S, e, C, r, A) {
    const g = S.fita.geometry, p = g.attributes.position, n = g.attributes.normal, f = g.attributes.oFio, M = p.count / 2 / FILAS, U = S.U, m = U.oGiro.value[e].elements, rc = U.oR.value.z, zc = U.oR.value.w, ri = U.oI.value.x, lids = U.oLid.value, G = [], Fx = [], pos = [];
    // (how far out the eye is, that way: its globe, or its cornea)
    const casca = u => { const z = u[0] * m[6] + u[1] * m[7] + u[2] * m[8], s2 = Math.max(0, 1 - z * z); return z > 0 && r * r * s2 < ri * ri ? zc * z + Math.sqrt(rc * rc - zc * zc * s2) : r; };
    const anel = (k, t) => { const i = Math.floor(t), u = t - i, q = j => { j = ((i + j) % 48 + 48) % 48 * 3; return [A[k][j], A[k][j + 1], A[k][j + 2]]; }, a = q(-1), b = q(0), c2 = q(1), e2 = q(2); return [0, 1, 2].map(z => 0.5 * (2 * b[z] + (c2[z] - a[z]) * u + (2 * a[z] - 5 * b[z] + 4 * c2[z] - e2[z]) * u * u + (3 * b[z] - a[z] - 3 * c2[z] + e2[z]) * u * u * u)); };
    const base = []; for (let i = 0; i < M; i++) { const t = i / M * 48; base.push([0, 1, 2, 3].map(k => anel(k, t))); }
    const meio = base[Math.round(M * 12 / 48)][3], sent = Math.sign(cruz(menos(base[Math.round(M * 13 / 48)][3], base[Math.round(M * 11 / 48)][3]), um(meio))[1]) || 1;
    for (let i = 0; i < M; i++) {
      const [p7, p8, p9, p10] = base[i], t = i / M * 48, ta = menos(base[(i + 1) % M][3], base[(i + M - 1) % M][3]), nb = um(p10), dentro = um(cruz(ta, nb).map(x => x * sent)), baixo = suave(-1, 1, t) * (1 - suave(23, 25, t)) + suave(47, 49, t), x = p10[0], yu = altura(lids, e, 0, x), yl = altura(lids, e, 1, x), abre = yu - yl;
      // (toward the other lid, where the ball is gone)
      const alvo = [x * 0.94, (yu + yl) / 2, p10[2] + 0.5], ao = um(menos(alvo, p10)), larg = 0.34 + baixo * (0.22 + Math.max(-0.12, Math.min(0.55, altura(S.mansa, e, 1, x) - p10[1]))), vao = Math.hypot(...p10) - casca(nb), solto = suave(0.10, 0.45, vao), fora = Math.min(1, 0.5 / Math.max(Math.hypot(...menos(p7, p8)), 1e-3));
      const naBola = (k, sobe) => { const u = um(mais(p10, dentro, k)), q = casca(u) + sobe; return entre(u.map(z => z * q), mais(mais(p10, ao, k), nb, sobe + 0.10), solto); };
      const L2 = [mais(p8, menos(p7, p8), fora), p8, entre(p8, p9, 0.55), entre(p9, p10, 0.25), mais(p10, um(menos(p9, p10)), 0.28), naBola(larg * 0.33, 0.07), naBola(larg, 0.02)], ha = suave(0.25, 1.4, abre);
      G.push(L2); Fx.push([[-2.5, baixo, ha], [-2.0, baixo, ha], [-1.45, baixo, ha], [-0.75, baixo, ha], [-0.28, baixo, ha], [0.18, baixo, ha], [0.55, baixo, ha]]);
    }
    const b0 = e * FILAS * M; for (let i = 0; i < M; i++) for (let k = 0; k < FILAS; k++) { const a = G[(i + 1) % M], b = G[(i + M - 1) % M]; let nn = um(cruz(menos(G[i][Math.min(FILAS - 1, k + 1)], G[i][Math.max(0, k - 1)]), menos(a[k], b[k])).map(x => x * sent)); const q = mais(G[i][k], nn, k < 5 ? 0.05 : 0), j = b0 + k * M + i;
      p.setXYZ(j, (q[0] + C[0]) / 1000, (q[1] + C[1]) / 1000, (q[2] + C[2]) / 1000); n.setXYZ(j, ...nn); f.setXYZ(j, ...Fx[i][k]); }
  }

  // ------------------------------ where it looks ------------------------------
  // (a point of the world, not an angle: the two eyes meet there. And the axis of the pupil is not the axis of sight — it stands two or three degrees out
  // of it in everyone, and without that the eyes of a statue seem to squint)
  const KAPA = 2.2, GRAU = Math.PI / 180;
  function olha(c, d, S) {
    const X = c.THREE, v = c.vida || {}, o = v.olhar || d.olhar || [0, 0], h = o[0] * GRAU, a = (o[1] + (v.olhar ? d.olhar[1] : 0)) * GRAU, D = v.olha_a || 1.5, P = c.pac('pele:' + c.quem).olho, m = [0, 1, 2].map(k => (P.e.c[k] + P.d.c[k]) / 2), T = [m[0] + Math.sin(h) * Math.cos(a) * D, m[1] + Math.sin(a) * D, m[2] + Math.cos(h) * Math.cos(a) * D];
    ['e', 'd'].forEach((s, e) => { const q = P[s].c, x = T[0] - q[0], y = T[1] - q[1], z = T[2] - q[2], yaw = Math.atan2(x, z) + (e ? -1 : 1) * KAPA * GRAU, alto = Math.atan2(y, Math.hypot(x, z)); S.U.oGiro.value[e].setFromMatrix4(new X.Matrix4().makeRotationFromEuler(new X.Euler(-alto, yaw, 0, 'YXZ'))); });
  }
  // where the clear light of the look stands: on the cornea the way that faces half between who looks and the light, as in any eye — brought back, softly, to within thirty-four degrees of the pupil, out of the narrow of the corners and under the edge of the
  // upper lid: a painter does not let it fall behind a lid. Of the flames, the one that is most before the face; by day the bright piece of sky on the sun's side
  function clarao(c, S, cam, o) {
    const X = c.THREE, U = S.U, Y = GP.U, inv = S.inv.copy(o.matrixWorld).invert(), olho = new X.Vector3().setFromMatrixPosition(cam.matrixWorld).applyMatrix4(inv).multiplyScalar(1000), dia = GP.chave === 'sol', R = U.oR.value; let L = null, forca = 1;
    if (dia) { L = new X.Vector3(Y.gpLuz.value.x, Y.gpLuz.value.y, Y.gpLuz.value.z).transformDirection(inv); L.set(Math.max(-0.55, Math.min(0.55, L.x)), 0.60, 0.76).normalize(); }
    else { let bom = -1; const Pl = Y.gpPl.value, Pc = Y.gpPc.value, lum = i => 0.2126 * Pc[i * 4] + 0.7152 * Pc[i * 4 + 1] + 0.0722 * Pc[i * 4 + 2]; for (let i = 0; i < 3; i++) { if (Pc[i * 4 + 3] <= 0) break; const q = new X.Vector3(Pl[i * 4], Pl[i * 4 + 1], Pl[i * 4 + 2]).applyMatrix4(inv).multiplyScalar(1000), z = q.clone().sub(U.oCentro.value[0].clone().multiplyScalar(1000)).normalize().z, k = Math.pow(lum(i) / Math.max(lum(0), 1e-6), 0.35) * suave(-0.6, 0.15, z); if (k > bom) { bom = k; L = q; } } forca = bom; }
    U.oModo.value.set(GP.chave === 'fogo' ? 0 : 1, ...(GP.chave === 'fogo' ? [0.036, 0.088] : [0.132, 0.100]), 0.63);
    for (let e = 0; e < 2; e++) {
      const G = U.oGiro.value[e], C = U.oCentro.value[e].clone().multiplyScalar(1000), K = new X.Vector3(0, 0, R.w).applyMatrix3(G), V = olho.clone().sub(C).sub(K).normalize(), l = dia ? L : L.clone().sub(C).sub(K).normalize(), h = V.add(l).normalize().applyMatrix3(new X.Matrix3().copy(G).transpose());
      const g = Math.acos(Math.max(-1, Math.min(1, h.z))), g2 = 0.60 * Math.tanh(g / 0.60), k = Math.sin(g2) / Math.max(Math.hypot(h.x, h.y), 1e-5); h.set(h.x * k, h.y * k, Math.cos(g2)).applyMatrix3(G);
      const abre = q => altura(U.oLid.value, e, 0, q) - altura(U.oLid.value, e, 1, q); let u0 = 0.2, u1 = 1; if (abre(K.x + h.x * R.z) < 4.6) { for (let i = 0; i < 7; i++) { const u = (u0 + u1) / 2; if (abre(K.x + h.x * R.z * u) < 4.6) u1 = u; else u0 = u; } u1 = u0; }
      const x = K.x + h.x * R.z * u1, yu = altura(U.oLid.value, e, 0, x), yl = altura(U.oLid.value, e, 1, x), y = Math.max(yl + 1.2, Math.min(yu - 0.85, K.y + h.y * R.z)), a = x - K.x, b = y - K.y; U.oLuz.value[e].set(a / R.z, b / R.z, Math.sqrt(Math.max(R.z * R.z - a * a - b * b, 1)) / R.z, forca * suave(1.6, 4.2, yu - yl));
    }
  }

  // (the pupil by the light there is, asked when the picture is drawn: a pin at noon, wide by a fire; less in the old)
  function pupila(c, d, U) {
    const v = c.vida || {}, sol = c.G.Realm.sun ? c.G.Realm.sun.intensity : 1, luz = GP.dentro ? Math.min(1, sol) * 0.25 : Math.min(1, sol / 2); U.oI.value.y = v.pupila || (2.5 - 1.15 * Math.sqrt(luz)) * d.pupila; U.oQ.value.w = GP.dentro ? 0.15 : 0.075;
  }

  GP.parte('olho', {
    ordem: 20,
    faz(c) {
      const d = c.pac('olho:' + c.quem), pe = c.pac('pele:' + c.quem); if (!d || !pe) return null; const X = c.THREE, P = pe.olho, r = P.e.r * 1000, k = d.cornea, f = PERFIL(r, k.rc, d.iris_r), v3 = a => new X.Vector3(...a), v4 = (...a) => ({ value: new X.Vector4(...a) });
      const U = { oTI: { value: GP.imagem(d.iris, { cor: true }) }, oTB: { value: GP.imagem(d.branca) }, oGiro: { value: [new X.Matrix3(), new X.Matrix3()] }, oCentro: { value: [v3(P.e.c), v3(P.d.c)] }, oAtras: { value: [0.0009, 0.0014, 0.0022][Math.min(c.nivel || 0, 2)] }, oV: { value: new X.Matrix3() }, oLid: { value: new Float32Array(24) },
        oR: v4(r, f.z0, k.rc, f.zc), oI: v4(d.iris_r, 1.9, f.z0 - k.fundo, k.cone), oQ: v4(d.veias, d.ambar, d.arco, 0.075), oX: v4(d.pup, d.gota, k.borda, d.agua), oBranco: { value: v3(d.branco) }, oCanto: { value: v3(d.canto) }, oBeira: { value: v3(d.beira) }, oFogo: { value: v3(d.fogo) }, oLuz: { value: [new X.Vector4(0, 0, 1, 0), new X.Vector4(0, 0, 1, 0)] }, oModo: v4(0, 0.036, 0.088, 0.63), oPonto: { value: 1 } };
      const o = new X.Mesh(forma(c, d), material(c, U, false)), S = c.olhos = { malha: o, U, aneis: [], mansa: new Float64Array(24), inv: new X.Matrix4() }, m4 = new X.Matrix4(), antes = (rr, sc, cam) => { const alvo = rr.getRenderTarget(); U.oPonto.value = Math.max(1, (alvo ? alvo.height : rr.domElement.height) / 1080); pupila(c, d, U); U.oV.value.setFromMatrix4(m4.multiplyMatrices(cam.matrixWorldInverse, o.matrixWorld)); clarao(c, S, cam, o); }; o.name = 'olho'; const R = [o], g = fita(c);
      if (g) { const b = S.fita = new X.Mesh(g, material(c, U, true)); b.name = 'olho'; b.renderOrder = 1.5; R.push(b); }   // (over the skin, under the lashes)
      for (const x of R) { x.userData.semSombra = true; x.onBeforeRender = antes; x.frustumCulled = false; } return R;
    },
    cada(c) {
      const S = c.olhos, d = c.pac('olho:' + c.quem); if (!S) return; olha(c, d, S); palpebras(c, d, S);
    },
  });
})();
