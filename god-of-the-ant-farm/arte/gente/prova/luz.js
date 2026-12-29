// luz: a luz da gente — como uma pessoa responde à luz do lugar, num arquivo só. A pele, o olho, o cabelo, a lã e o couro pegam-na inteira, e cada
// matéria guarda só o que é dela (o sangue da pele, o molhado do olho, o pelo da lã). O lugar fica como o jogo o faz: nem um ponto de um palácio muda.
//   GP.GLSL.sombra  o texto que entra no programa, logo depois de <lights_pars_begin>
//   GP.recebe       os remendos que dão a luz inteira a um MeshStandardMaterial; GP.acesaCom(texto), os mesmos com a sombra lida do jeito da matéria (texto: o que ela faz a directLight antes de ele lhe cair em cima)
//   GP.U            os uniformes, os mesmos para todos
//   GP.acende(o)    antes de cada quadro: das fontes do jogo — as chamas, o sol, o que se vê em volta — à luz da pessoa. Daqui saem todos os números; o programa só os lê
// As regras, para qualquer pessoa em qualquer lugar:
//   1. A CHAVE VEM DE CIMA DOS OLHOS. A chama que mais pesa no rosto é a chave, vista do seu próprio lado e com a sua força, mas nunca mais baixa que LUZ.altura
//      graus acima dos olhos: uma brasa no chão modela um rosto ao contrário. Um lampadário pesa por inteiro; uma brasa, um terço. As outras chamas
//      ficam a um terço da chave, e são a beira de fogo de quem as tem por trás.
//   2. UMA SOMBRA SÓ. A sombra que cai tira a chave e mais nada: o fundo dela é o da própria forma. A chama é larga: são dezasseis luzes pequenas, cada uma com o
//      seu retrato nítido das pessoas, todos numa folha só (figura). Um ponto pergunta às dezasseis, e a média é a sombra de uma chama de verdade: nítida ao pé do que
//      tapa, larga longe dele, sem sorteio e sem grão; e, onde a luz só roça, contam só as que estão acima do horizonte da pele: ali manda a forma.
//   3. A SOMBRA É UMA COR. O que se vê em volta da pessoa (o lugar desenhado seis vezes, muito pequeno, do ponto dos olhos) é a luz da sombra: a parede
//      vermelha devolve vermelho, o céu azul, o chão claro o calor do sol. Ao pé de uma chama o fundo guarda de 15 a 20 em cem da chave.
//   4. O OLHO HABITUA-SE AO FOGO. Na gente a chama perde um terço da cor; o mármore ao lado fica como o jogo o faz.
//   5. NINGUÉM BOIA. O chão debaixo deles lê a mesma folha: a mancha dos pés, que é a do jogo, e, ao pé de uma chama, a sombra que os dois lhe fazem (chao).
// Uma peça que não deve fazer sombra diz userData.semSombra; a que tem furos (o cabelo, a trama) traz o material da sombra dela em userData.sombra.
(function () {
  const GP = window.__GP, R3 = () => window.G.Realm, T = () => window.G.Realm.three(), RAD = Math.PI / 180;
  const LADO = 512, FILA = 4, LUZES = FILA * FILA, CHAMAS = 3; // (one small picture of the shade's sheet, in points; how many to a side of it; the small lights the key is made of — four of them for who is seen from the street or farther: LUZ.longe; the flames a person is lit by)
  const LUZ = GP.LUZ = {
    altura: 26,          // the lowest a key comes, in degrees over the eyes (tried in clay from -14 to 32: at 8 the neck is as light as the chin and the cheek has no bone; at 24 both are there)
    chao: 0.33,          // what a flame at the feet weighs against one as high as the head; and the most a second flame gives, against the key: that is the rim of fire of who has it behind
    lado: 0.10,          // and the most it gives from before or from the side, where it would only fill the shade the key has made
    cor: [0.65, 0.525],   // how much of a flame's colour the eye takes away: of its red, of its want of blue (half-way to the cloth's: with four fifths gone a face was whiter than the wall and the wool beside it, as if by another lamp; with a third gone it was orange)
    corPano: [0.50, 0.42], // the same, on what is not a face: a wool beside a marble that the fire gilds is gilded too, or it is a cut-out
    corSol: 0.45,        // and of the sun's, the more the lower it is: nothing of an afternoon's, half of a sunset's
    parede: [0.60, 0.06, 1.8], // in the shade the flame's own colour is gone whole (an eye used to it sees there the things'). What has a colour — a red wall — gives this much of that light once it fills this much of all that is seen (of a hall of pale columns, the red is no more), and this many times its own colour; the pale things give the rest
    ceu: 1.55,           // by day, what the eye gives back to the shade of a face (its own hollows have taken as much away)
    abrigo: [0.60, 0.30, 2.2], // in the shade of a house the eye opens too: what a white card held before the face reads there when it is used to it, how much of a deeper or a paler shade is still felt, and the most it opens
    sombra: [0.11, 0.15], // the light left in the shade against the key's, by a flame: with the second flame's and the night's, a fifth of it
    dia: [0.20, 0.55],   // and by the sun
    fogoLargo: 0.25,     // how wide a flame is, seen from a face: metres to each side, a metre away
    janela: 0.45,        // and a window
    solLargo: 0.020,     // and the sun: four times what it is — an edge of under a centimetre at a hand's breadth, as the air of a street makes it
    alvo: 1.28,          // what a white card held to the face by a flame reads, before the tone curve, when the eye is used to it
    mole: 0.45,          // and how much of a stronger or a weaker flame is still felt (0: all faces alike, 1: as the game has it)
    longe: 4,            // the small lights of the key at the levels of the street and of the square: a sixteenth of a finger's edge is not seen from there
    volta: [0.50, 0.30], // how much of the shade's light comes back from the side away from the key, by a flame and by day: light from everywhere has no form in it — with this the far cheek is lifted, the deepest of the shade is beside the light, and a fold is still a fold
    frio: 0.025,         // the cold light of the night, from the side away from the fire, against the key
    peito: 0.11,         // what the breast and the wool give back upwards, against the key
  };
  // (the small lights of the key, over a disc one wide, as the seeds of a sunflower lie; and how deep each goes into hair, against the mean: together they die as light does in it)
  const PONTOS = [...Array(LUZES)].map((_, i) => { const r = Math.sqrt((i + 0.5) / LUZES), a = i * 2.3999632; return [Math.cos(a) * r, Math.sin(a) * r]; }), SORTE = PONTOS.map((_, i) => -Math.log(1 - (i * 7 % LUZES + 0.5) / LUZES));
  const DISCO = `const vec2 gpDisco[ ${LUZES} ] = vec2[ ${LUZES} ]( ${PONTOS.map(p => `vec2( ${p.map(x => x.toFixed(4)).join(', ')} )`).join(', ')} );
const float gpSorte[ ${LUZES} ] = float[ ${LUZES} ]( ${SORTE.map(x => x.toFixed(4)).join(', ')} );`;
  GP.GLSL = GP.GLSL || {};
  const FOLHA = `
uniform sampler2DShadow gpMapa; uniform vec2 gpN; uniform mat4 gpMat; uniform vec4 gpJan; uniform vec4 gpK; uniform vec4 gpLuz; uniform vec2 gpNF; uniform float gpLongo; uniform vec4 gpPl[ ${CHAMAS} ]; uniform vec4 gpPc[ ${CHAMAS} ]; uniform vec3 gpSh[ 9 ]; uniform vec3 gpSol; uniform vec4 gpFogo; uniform vec3 gpTom; uniform float gpAbre; uniform vec3 gpVl; uniform vec3 gpVc;
${DISCO}
// gpMapa: the sheet of the small pictures · gpN: how many there are, and how much wider apart they stand than the sixteen (a sunflower of four is one of sixteen seen from nearer) · gpMat: from the world to the key's own frame (to its right, up, back) · gpJan: what each of them takes of the plane through the people — its corner, and one over its sides (metres)
// gpK: 1 where there is a sheet, the size of a point of it (metres, at that plane), how far the plane is from the key, how wide the key is (metres to each side, a metre away)
// gpLuz: the key — its way (w = 0: the sun, or the moon) or its place, already lifted (w = 1: a flame), of the world · gpNF: the nearest and the farthest of the pictures, from the light (m)
// gpPl, gpPc: the flames a person is lit by, the key first: its place, already lifted, and the square of how wide it burns; its light at the eyes, and the square of its way there (0: no more of them)
// gpSh: what is seen round the person, as the light it gives to each way a surface can face · gpSol: what the eye leaves of the sun's colour · gpFogo: the key's light at the eyes, and 1 if it is a flame · gpTom: how much more of its colour a flame keeps on what is not skin, eye or hair · gpAbre: how many times more of what is round it a person has in the shade of a house · gpVl, gpVc: what the lit breast and the wool give back upwards: whence, and how much
float gpVir = 0.05;   // (how far past its edge the light in hand goes round a form: the width of the flame, or of the sun)
float gpMole = 0.6;   // (the softest edge a matter can bear, in points of the picture: whoever needs more says it)
float gpPassa = 0.0;   // (how far the key goes into a matter before two thirds of it are lost, in metres: hair says it, and is then lit from all its sides; 0: nothing passes)
bool gpQuer = false;   // (whoever wants gpAberta says it before asking)
float gpAqui = 1.0;   // (how much of the sun comes to where the person stands, past the houses and the trees)
float gpAberta = 0.0;   // (how wide the edge of the shade is where it was last asked: metres)
bool gpEla = false;   // (is the light in hand the key?)
// (a depth as the pictures write it, z metres from the light. The ground goes on past the farthest of the people: it is asked at the end of the pictures, or all of it there would be in the shade)
float gpFundura( float z ) { return clamp( gpLuz.w > 0.5 ? gpNF.y * ( z - gpNF.x ) / ( ( gpNF.y - gpNF.x ) * z ) : ( z - gpNF.x ) / ( gpNF.y - gpNF.x ), 0.0, 1.0 ); }
// (a point of the world in the key's frame; and where the small lights see it: at a, and b more for each step across the flame)
vec3 gpOnde( vec3 p, float mole, out vec2 a, out vec2 b ) {
	vec3 q = ( gpMat * vec4( p, 1.0 ) ).xyz; q.z = - q.z; float k = gpLuz.w > 0.5 ? gpK.z / q.z : 1.0;
	a = ( q.xy * k - gpJan.xy ) * gpJan.zw; b = gpN.y * ( gpK.w * ( gpLuz.w > 0.5 ? gpK.z * ( 1.0 - k ) : q.z - gpK.z ) + mole * gpK.y ) * gpJan.zw; return q;
}
// (does the small light i see what lies f deep? The card itself takes the mean of four points)
float gpVe( int i, vec2 a, vec2 b, float f ) { vec2 u = a + b * gpDisco[ i ], h = step( abs( u - 0.5 ), vec2( 0.5 ) ); return mix( 1.0, textureLod( gpMapa, vec3( ( clamp( u, ${(0.6 / LADO).toFixed(5)}, ${(1 - 0.6 / LADO).toFixed(5)} ) + vec2( i % ${FILA}, i / ${FILA} ) ) * ${(1 / FILA).toFixed(5)}, f ), 0.0 ), h.x * h.y ); }
// how much of the key reaches a point past the people themselves. n: how the form lies there, of the world.
// (a flame is wide: sixteen small lights, each with its own sharp picture; each counts as much as the surface is turned to it, and one under its horizon not at all. Their mean is the shade as a wide flame makes it — sharp beside what throws it,
// wide far from it —, with no dice, so no grain. One picture alone, softened as wide as each thing is far, was tried first: it knows only what stands nearest to the light, and left patches of it under a nose and a torn edge under a jaw)
float gpSombra( vec3 p, vec3 n ) {
	gpAberta = 0.0; if ( gpK.x < 0.5 ) return 1.0;
	vec3 l = gpLuz.w > 0.5 ? normalize( gpLuz.xyz - p ) : gpLuz.xyz; float c = dot( n, l ), s = 0.0, t = 0.0; vec2 a, b, g = gpN.y * gpK.w * ( mat3( gpMat ) * n ).xy;
	vec3 q = gpOnde( p + n * gpK.y * ( 0.35 + 0.65 * sqrt( max( 1.0 - c * c, 0.0 ) ) ) * ( 0.2 + gpMole ), gpMole, a, b ); float z = q.z - 0.0005, f = gpFundura( z );   // (off the form as far as a point of the picture is wide, or it would find itself in the way)
	for ( int i = 0; i < ${LUZES}; i ++ ) { if ( float( i ) >= gpN.x ) break; float o = gpPassa > 0.0 ? 1.0 : max( c + dot( g, gpDisco[ i ] ), 0.0 ); s += o * gpVe( i, a, b, gpPassa > 0.0 ? gpFundura( z - gpPassa * gpSorte[ i ] ) : f ); t += o; }
	s = t > 1e-4 ? s / t : 0.0;
	if ( gpQuer ) { float v = 0.0; f = gpFundura( z - 0.045 ); for ( int i = 0; i < 4; i ++ ) v += 0.25 - 0.25 * gpVe( gpN.x > 15.0 ? i * 4 + 2 : i, a, b, f ); gpAberta = 2.0 * gpK.w * mix( 0.012, 0.090, clamp( v / max( 1.0 - s, 0.05 ), 0.0, 1.0 ) ); }   // (is what throws it near, or more than two fingers away?)
	return s;
}
// (how much flesh the key goes through to a point: metres. What stands before it more than so much, and so much, and so much)
float gpEspessura( vec3 p, vec3 n ) {
	if ( gpK.x < 0.5 ) return 1.0; vec2 a, b; vec3 q = gpOnde( p - n * gpK.y * 0.5, 0.6, a, b ); float e = 0.0, d = 0.0012;
	for ( int j = 0; j < 5; j ++ ) { float f = gpFundura( q.z - d ); for ( int i = 1; i < 4; i ++ ) e += ( 1.0 - gpVe( gpN.x > 15.0 ? i * 5 - 4 : i, a, b, f ) ) * d * 0.33; d *= 2.1; }
	return e;
}
`;
  GP.GLSL.sombra = FOLHA + `
// (the game's own sun, over a person: only the shade of what stands more than two feet off — a house, a tree —, gathered from one still ring of soft looks. Its wide disc, turned at each cell of the land,
// found the person herself in the way and laid that turning over the face: a grain combed along the cheek, the sand of the evening)
float gpLonge( sampler2D m, vec2 size, float k, float bias, float radius, vec4 c ) {
	vec3 q = c.xyz / c.w; if ( q.x <= 0.0 || q.y <= 0.0 || q.x >= 1.0 || q.y >= 1.0 || q.z >= 1.0 ) return 1.0; float s = 0.0, z = q.z - gpLongo;
	for ( int i = 0; i < 9; i ++ ) { float r = sqrt( float( i ) / 8.0 ) * 2.6, t = float( i ) * 2.3999632; vec2 g = q.xy * size + vec2( cos( t ), sin( t ) ) * r - 0.5, f = fract( g ), a = ( floor( g ) + 0.5 ) / size, e = 1.0 / size;
		s += mix( mix( step( z, unpackRGBAToDepth( texture2D( m, a ) ) ), step( z, unpackRGBAToDepth( texture2D( m, a + vec2( e.x, 0.0 ) ) ) ), f.x ), mix( step( z, unpackRGBAToDepth( texture2D( m, a + vec2( 0.0, e.y ) ) ) ), step( z, unpackRGBAToDepth( texture2D( m, a + e ) ) ), f.x ), f.y ); }
	gpAqui = mix( 1.0, s / 9.0, k ); return gpAqui;
}
// (is the light in hand, L of the view, the one the picture was drawn from? The loop of the flames knows; of three.js's own suns, by its way)
bool gpChave( vec3 p, vec3 L ) { return gpEla && gpK.x > 0.5; }
bool gpESol( vec3 L ) { return gpLuz.w < 0.5 && dot( ( vec4( L, 0.0 ) * viewMatrix ).xyz, gpLuz.xyz ) > 0.9995; }
float gpManda( vec3 p, vec3 n, vec3 L ) { return gpChave( p, L ) ? gpSombra( p, n ) : 1.0; }
// a flame as a person has it: from where it was lifted to, as strong at the eyes as it is there, and falling from the eyes down (as slowly as the game's wide fires fall: js/fx3d.js)
void gpChama( int i, vec3 p, inout IncidentLight d ) {
	vec3 v = gpPl[ i ].xyz - p; float q = dot( v, v ); d.direction = ( viewMatrix * vec4( v * inversesqrt( max( q, 1e-6 ) ), 0.0 ) ).xyz; d.color = gpPc[ i ].rgb * pow( ( gpPc[ i ].w + gpPl[ i ].w ) / ( q + gpPl[ i ].w ), 0.68 ); d.visible = true; gpVir = ${LUZ.fogoLargo}; gpEla = i == 0 && gpLuz.w > 0.5;
}
// the light of all that is round the person, on a face turned to n (of the world); and, from below, of her own breast — as much as the key gives it
vec3 gpCeu( vec3 n ) { float v = saturate( 0.5 + 0.5 * dot( n, gpVl ) ), a = gpLuz.w > 0.5 ? 1.0 : gpAqui; return gpVc * v * v * a + mix( gpAbre, 1.0, a ) * max( gpSh[ 0 ] + gpSh[ 1 ] * n.y + gpSh[ 2 ] * n.z + gpSh[ 3 ] * n.x + gpSh[ 4 ] * ( n.x * n.y ) + gpSh[ 5 ] * ( n.y * n.z ) + gpSh[ 6 ] * ( 3.0 * n.z * n.z - 1.0 ) + gpSh[ 7 ] * ( n.x * n.z ) + gpSh[ 8 ] * ( n.x * n.x - n.y * n.y ), vec3( 0.0 ) ); }
vec3 gpCeuV( vec3 n ) { return gpCeu( ( vec4( n, 0.0 ) * viewMatrix ).xyz ); }   // (the same, of a way of the view)
// (a wide light on a round form: it goes on past the edge as far as it is wide, and the edge is a slope, never a line)
float gpLarga( float c ) { float b = gpVir, q = clamp( c + b, 0.0, 2.0 * b ); return max( q * q / ( 4.0 * b ), c * step( b, c ) ); }
`;
  // the patches of three.js's loops, over the game's own (js/ceu3d.js: gxWP, gxNW are the point and its normal in the world). What the game adds to every thing round it — the baked fire, the painted flames, the sky inside — a person has already, seen from her own eyes;
  // and of its flames she has her own few (gpPl), not the scene's eight. `manda`: what the material does with the light in hand, directLight, before it falls on it — the shade of the two —, for the flames and the sun alike
  GP.acesaCom = manda => [
    ['l', '#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )', `#if defined( RE_Direct )
	for ( int gpI = 0; gpI < ${CHAMAS}; gpI ++ ) {
		if ( gpPc[ gpI ].w <= 0.0 ) break;
		gpChama( gpI, gxWP, directLight ); ${manda}
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
#endif
#if 0`],
    ['l', 'getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= gpSol; gpVir = 0.04; gpEla = gpESol( directLight.direction );'],
    ['l', 'directLight.color *= gxKS;', `directLight.color *= gxKS; ${manda}`],
    ['l', 'vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );', 'vec3 irradiance = vec3( 0.0 );'],
    ['l', 'irradiance += getHemisphereLightIrradiance( gxH, geometryNormal ) * gxSK;', 'irradiance += gpCeu( gxNW );'],
    ['m', 'if ( gxLMB.w > 0.0 ) {', 'if ( false ) {'],
    ['m', 'if ( gxIn > 0.004 ) {', 'if ( false ) {'],
  ];
  GP.acesa = GP.acesaCom('');
  GP.recebe = GP.acesaCom('directLight.color *= gpTom * gpManda( gxWP, gxNW, directLight.direction );').concat([
    ['p', 'float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', 'float dotNL = gpLarga( dot( geometryNormal, directLight.direction ) );'],
    ['p', 'return 0.5 / max( gv + gl, EPSILON );', 'return 0.5 / max( gv + gl, 0.05 );'], // (a light that goes past the edge met the eye along the skin there, and the shine of the two was without end: white sparks round a head)
  ]);

  // ------------------------------ from the game's light to the person's ------------------------------
  const lum = c => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2], suave = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, prende = (x, a, b) => Math.max(a, Math.min(b, x));
  // (the eye used to a coloured light: as strong, k of its colour gone — k[0] of what its red is over the green, k[1] of what its blue is under it)
  const habitua = (c, k) => { const y = lum(c), v = Math.max(c[1], 1e-6); if (y < 1e-6) return c.slice(); const g = [Math.pow(Math.max(c[0] / v, 1e-3), 1 - k[0]), 1, Math.pow(Math.max(c[2] / v, 1e-3), 1 - k[1])], s = y / lum(g); return g.map(x => x * s); };
  // (as the game makes it reach a place — js/ceu3d.js: a body of fire near half a metre wide; in a noble hall a wider one, with a shoulder)
  function chega(l, P, O, nobre) { const d2 = P.distanceToSquared(O); let a = Math.pow(d2 + 0.2, -l.decay / 2); if (l.distance > 0) a *= Math.max(0, 1 - Math.pow(d2 / (l.distance * l.distance), 2)) ** 2; if (nobre) a *= d2 / (d2 + 0.8); const c = [l.color.r, l.color.g, l.color.b].map(x => x * l.intensity * a); return nobre ? c.map(x => x / Math.sqrt(1 + Math.max(...c) ** 2 * 0.3)) : c; }
  // (its place, lifted: on its own side, as high as a key must be; a flame higher than that stays where it is)
  function ergue(P, O) { const X = T(), x = P.x - O.x, z = P.z - O.z, r = Math.max(Math.hypot(x, z), 1e-3), h = Math.max(r, 0.9), m = LUZ.altura * RAD, s = 0.10, q = (Math.atan2(P.y - O.y, h) - m) / s, e = Math.min(m + s * (q > 20 ? q : Math.log1p(Math.exp(q))), 58 * RAD); return new X.Vector3(O.x + x / r * h, O.y + Math.tan(e) * h, O.z + z / r * h); }
  // (which inside a place is in, as the shader finds it: its slot, or -1 — and whether it is a noble hall)
  function dentroDe(O) { const g = R3().GX; if (!g || g.gxVolK.value.x < 0.5) return { s: -1, nobre: false }; const A = g.gxVolA.value, B = g.gxVolB.value; for (let k = 0; k < 3; k++) { const o = k * 4; if (B[o] < 0.5) continue; const p = [(O.x - A[o]) * A[o + 3], (O.y - A[o + 1]) * B[o + 3], (O.z - A[o + 2]) * A[o + 3]]; if (p.every((v, i) => v >= 0 && v <= B[o + i])) return { s: k, nobre: [g.gxTeto.value.x, g.gxTeto.value.y, g.gxTeto.value.z][k] > 0.5 }; } return { s: -1, nobre: false }; }

  // every flame that burns round them, as strong at their eyes as the game has it. Its real lights: the wide fires, the torches, the campfires, the lit doorways. And, of the inside they are in, the flames it keeps no real light for — the lamps of a
  // hall where a basin of fire burns (js/fx3d.js, `largos`) —, each as it would have made it. A flame behind a wall gives nothing
  function chamas(O, eu) {
    const X = T(), g = window.G, Lz = g.Luz3D, TL = g.Space.TILE, k = g.FX3D && g.FX3D.LAMP ? g.FX3D.LAMP.k : 1.4, R = [], tem = new Set(), pts = [], msk = R3().GX ? R3().GX.gxLamp.value : null;
    const mesma = (bid, s) => { const b = g.S.buildings.get(bid), p = b && g.Space.planNow(b); if (!p) return 0; const c = (x, z) => p.rooms.find(m => m.lv === s.lv && x > m.r[0] && x < m.r[2] && z > m.r[1] && z < m.r[3]), a = c(O.x - b.x * TL, O.z - b.y * TL); return a && a === c(s.x, s.z) ? 1 : 0; };
    const ve = (bid, key, s) => { const v = bid && Lz && Lz.ve ? Lz.ve(bid, key, O.x, O.y, O.z) : null; return v === null ? (s ? mesma(bid, s) : 1) : Math.min(1, v * 1.5); };
    const poe = (nome, P, l, v) => { const E = chega(l, P, O, eu.nobre).map(x => x * v), y = lum(E); if (y > 1e-4) R.push({ nome, P, E, y, peso: y * (LUZ.chao + (1 - LUZ.chao) * suave(-0.45, -0.05, P.y - O.y)) }); };
    R3().scene().traverseVisible(l => { if (l.isPointLight) pts.push(l); }); pts.sort((a, b) => (b.castShadow ? 1 : 0) - (a.castShadow ? 1 : 0)); // (three.js's own order: FX3D's masks are in the same)
    pts.slice(0, 8).forEach((l, i) => { const u = l.userData || {}, fora = msk && msk[i * 4] > -0.5 ? Math.abs(msk[i * 4] - eu.s) > 0.5 : eu.s >= 0, I = u.cur === undefined ? l.intensity : u.cur * k; if (u.key) tem.add(u.key); if (I > 1e-3 && !fora) poe(u.key || 'luz', l.getWorldPosition(new X.Vector3()), { color: l.color, intensity: I, decay: l.decay, distance: l.distance }, ve(u.bid, u.key)); }); // (without its flicker)
    if (eu.s >= 0 && Lz && Lz.state) for (const q of (g.Build3D && g.Build3D.flames) || []) { if (tem.has(q[5]) || Lz.slotOf(q[4]) !== eu.s) continue; const st = Lz.state(q[4]), id = String(q[5]).slice(String(q[4]).length + 2), s = st && st.src && st.src.find(z => String(z.id) === id); if (!s) continue;
      const lt = s.leito, c = !s.fire && s.chama > 0 ? s.chama : q[3], cor = { r: s.cor[0], g: s.cor[1], b: s.cor[2] }; poe(q[5], new X.Vector3(q[0], q[1] + (lt ? (s.fire ? 0.3 : 0.06) + lt.y + lt.alto * 0.5 : eu.nobre ? 0.1 : 0.35), q[2]), { color: cor, intensity: (lt ? lt.real : Math.min(8, 9 * c)) * k, decay: lt ? lt.queda : 2, distance: lt ? 18 : 14 }, ve(q[4], q[5], s)); }
    return R.sort((a, b) => b.peso - a.peso);
  }

  // what is seen from the eyes, as light: nine numbers of each colour (the harmonics of the sphere up to the second), in the order gpCeu reads them
  const BASE = (x, y, z) => [1, y, z, x, x * y, y * z, 3 * z * z - 1, x * z, x * x - y * y], K2 = [0.282095, 0.488603, 0.488603, 0.488603, 1.092548, 1.092548, 0.315392, 1.092548, 0.546274].map((k, i) => k * k * (i ? i < 4 ? 2.094395 : 0.785398 : 3.141593));
  const vazio = () => new Float64Array(27), soma = (S, d, c, k) => { const b = BASE(d[0], d[1], d[2]); for (let i = 0; i < 9; i++) for (let j = 0; j < 3; j++) S[i * 3 + j] += K2[i] * b[i] * c[j] * k; };
  const lê = (S, n) => { const b = BASE(n[0], n[1], n[2]), o = [0, 0, 0]; for (let i = 0; i < 9; i++) for (let j = 0; j < 3; j++) o[j] += S[i * 3 + j] * b[i]; return o.map(x => Math.max(x, 0)); };
  // (the place drawn from the eyes to its six sides, twelve points across: the walls as the game lights them, the sky, the ground in the sun. Nothing of it is kept but the nine numbers. A flame seen there is cut down: its light comes by its own way.
  // chama: the colour of the key, if it is a flame: it is taken out of what is seen, and what is left is the things' own. The coloured ones — each as much as it fills, not as it shines — and the pale ones are gathered apart and given their parts (LUZ.parede):
  // the red of a wall is the colour of the shade before it, though a pale floor gives far more light. Only the warm ones: a flame has no blue to give, and what is blue as it is seen — the night in a window — it does not light: that keeps its own colour and gives what
  // light it has. Counted by how much it fills, a window made faces violet. A pixel of the place that is not a number — there are some in the street — gives nothing)
  // (a lawn in the sun gives its light to a chin and not its green, which on a face is a bruise: the colour of straw)
  const PALHA = [1.18, 0.98, 0.68];
  function sonda(O, camadas, teto, chama) {
    const X = T(), rr = R3().renderer(), sc = R3().scene(), N = 12, M = GP.luz; if (!M.sonda) { M.sonda = new X.WebGLRenderTarget(N, N, { type: X.HalfFloatType, minFilter: X.NearestFilter, magFilter: X.NearestFilter }); M.cSonda = new X.PerspectiveCamera(90, 1, 0.2, 900); }
    const S = vazio(), V = vazio(), w = chama ? habitua(chama, [1, 1]).map((x, j) => x / Math.max(chama[j], 1e-6)) : [1, 1, 1], b = new Uint16Array(N * N * 4), f = X.DataUtils.fromHalfFloat, cam = M.cSonda, rt = rr.getRenderTarget(), ac = rr.shadowMap.autoUpdate, tm = rr.toneMapping; cam.layers.mask = camadas; rr.shadowMap.autoUpdate = false; rr.toneMapping = X.NoToneMapping; let cheio = 0;
    try {
      for (const [F, U] of [[[1, 0, 0], [0, 1, 0]], [[-1, 0, 0], [0, 1, 0]], [[0, 0, 1], [0, 1, 0]], [[0, 0, -1], [0, 1, 0]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, 1]]]) {
        cam.position.copy(O); cam.up.set(...U); cam.lookAt(O.x + F[0], O.y + F[1], O.z + F[2]); cam.updateMatrixWorld(true); rr.setRenderTarget(M.sonda); rr.clear(true, true, true); rr.render(sc, cam); rr.readRenderTargetPixels(M.sonda, 0, 0, N, N, b);
        const D = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]];
        for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const u = (i + 0.5) / N * 2 - 1, v = (j + 0.5) / N * 2 - 1, q = 1 + u * u + v * v, l = 1 / Math.sqrt(q), o = (j * N + i) * 4; const z = [0, 1, 2].map(e => { const x = f(b[o + e]); return x > 0 ? Math.min(x, 1e4) : 0; }), noite = chama ? suave(0.8, 1.25, z[2] / Math.max(z[0], 1e-6)) : 0; let c = z.map((x, e) => x * (w[e] + (1 - w[e]) * noite)); const y = lum(c), k = y > teto ? teto / y : 1, g = suave(0.08, 0.35, 1 - Math.max(c[0], c[2]) / Math.max(c[1], 1e-6)); if (g > 0) c = c.map((x, a) => x + (y * PALHA[a] - x) * g);
          const n = 4 / (N * N) / (q * Math.sqrt(q)), a = chama && y > 1e-6 ? suave(0.20, 0.55, 1 - Math.min(...c) / Math.max(...c)) * (1 - suave(0.7, 1.1, c[2] / Math.max(c[0], 1e-6))) : 0, m = [0, 1, 2].map(e => (F[e] + D[e] * u + U[e] * v) * l); cheio += n * a * a / 12.566; if (a < 1) soma(S, m, c, k * n * (1 - a)); if (a > 0) { const e = c.map(x => Math.pow(Math.max(x, 1e-4) / y, LUZ.parede[2])); soma(V, m, e, n * a * a / lum(e)); } }
      }
    } finally { rr.setRenderTarget(rt); rr.shadowMap.autoUpdate = ac; rr.toneMapping = tm; }
    const yS = lum(S), yV = lum(V); M.cor = cheio; if (yV > 1e-6 && yS > 1e-6) { const a = LUZ.parede[0] * suave(0, LUZ.parede[1], cheio), y = yS; for (let i = 0; i < 27; i++) S[i] = y * (S[i] / yS * (1 - a) + V[i] / yV * a * (i < 3 ? 1 : i < 12 ? 0.2 : 0)); }   // (the colour of a hall is everywhere in it)
    return S;
  }

  // (made anew for each request and given back after it: GP.preparaLuz, GP.apagaLuz)
  GP.preparaLuz = function () {
    const X = T(), M = GP.luz = {}, v4 = () => ({ value: new X.Vector4() }), d = new X.DepthTexture(LADO * FILA, LADO * FILA, X.UnsignedIntType); d.minFilter = d.magFilter = X.LinearFilter; d.compareFunction = X.LessEqualCompare;
    M.rt = new X.WebGLRenderTarget(LADO * FILA, LADO * FILA, { format: X.RedFormat, depthTexture: d, minFilter: X.NearestFilter, magFilter: X.NearestFilter }); M.preto = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); M.preto.colorWrite = false; M.cam = new X.Camera(); M.cena = new X.Scene();
    M.U = { gpMapa: { value: d }, gpJan: v4(), gpCai: { value: 0 }, gpN: { value: new X.Vector2(LUZES, 1) }, gpMat: { value: new X.Matrix4() }, gpK: v4(), gpLuz: v4(), gpNF: { value: new X.Vector2(1, 2) }, gpT: { value: 0 }, gpLongo: { value: 0 }, gpPl: { value: new Float32Array(CHAMAS * 4) }, gpPc: { value: new Float32Array(CHAMAS * 4) }, gpSh: { value: new Float32Array(27) }, gpSol: { value: new X.Vector3(1, 1, 1) }, gpTom: { value: new X.Vector3(1, 1, 1) }, gpAbre: { value: 1 }, gpFogo: v4(), gpVl: { value: new X.Vector3(0, -1, 0) }, gpVc: { value: new X.Vector3() } };
    GP.U = M.U;
  };
  GP.apagaLuz = function () { const M = GP.luz; if (!M) return; if (M.chao) { M.chao.removeFromParent(); M.chao.geometry.dispose(); M.chao.material.dispose(); } for (const t of [M.rt, M.sonda]) if (t) { if (t.depthTexture) t.depthTexture.dispose(); t.dispose(); } M.preto.dispose(); GP.luz = null; };

  // (whoever throws a shade is drawn sixteen times in one go: each small light in its own square of the sheet. Out of that pass — the game's own sun draws with some of these matters too — nothing changes)
  const caem = new WeakSet();
  function cai(m) {
    if (caem.has(m)) return m; caem.add(m); const f = m.onBeforeCompile, k = m.customProgramCacheKey() + ':cai', U = GP.U;
    m.onBeforeCompile = function (sh, r) {
      f.call(m, sh, r); for (const n of ['gpCai', 'gpN', 'gpJan', 'gpK', 'gpNF', 'gpLuz']) sh.uniforms[n] = U[n];
      GP.remenda(sh, [['v', '#include <common>', `#include <common>
uniform float gpCai; uniform vec2 gpN; uniform vec4 gpJan; uniform vec4 gpK; uniform vec2 gpNF; uniform vec4 gpLuz; flat varying vec2 gpQd;
${DISCO}
`], ['v', '#include <project_vertex>', `#include <project_vertex>
	gpQd = vec2( - 1.0 );
	if ( gpCai > 0.5 ) {
		bool gpFl = gpLuz.w > 0.5; float gpZz = - mvPosition.z, gpW = gpFl ? gpZz : 1.0; gpQd = vec2( gl_InstanceID % ${FILA}, gl_InstanceID / ${FILA} );
		vec2 gpH = mvPosition.xy * ( gpFl ? gpK.z : 1.0 ) + gpK.w * ( gpFl ? gpK.z : 1.0 ) * ( gpZz - gpK.z ) * gpN.y * gpDisco[ gl_InstanceID ];
		gl_Position = vec4( ( ( gpH - gpJan.xy * gpW ) * gpJan.zw + gpQd * gpW ) * ${(2 / FILA).toFixed(5)} - gpW, gpFl ? ( ( gpNF.y + gpNF.x ) * gpZz - 2.0 * gpNF.x * gpNF.y ) / ( gpNF.y - gpNF.x ) : ( gpZz - gpNF.x ) / ( gpNF.y - gpNF.x ) * 2.0 - 1.0, gpW );
	}
`], ['f', 'void main() {', `uniform float gpCai; flat varying vec2 gpQd;
void main() {
	if ( gpCai > 0.5 && any( greaterThan( abs( floor( gl_FragCoord.xy / ${LADO}.0 ) - gpQd ), vec2( 0.5 ) ) ) ) discard;
`]]);
    }; m.customProgramCacheKey = () => k; m.needsUpdate = true; return m;
  }

  // what they take from the ground they stand on. The game lays a soft dark spot under every body (js/fx3d.js, `blob`: its own numbers here), and by the fires of a room nobody throws a shade: whole figures, shoes and all, floated over the mosaic.
  // One sheet laid on the ground reads the same small pictures as they do: their shade away from the key, sharp at the shoes, wide and lost three paces off; it takes away the key and nothing else (tira: how much of the ground's light the key is). By the sun the
  // game's own shade is there already, and only the spot is laid. It is drawn after the world and before the people, so no sole is darkened by it; and it counts as near to the eye as if it lay three centimetres higher — a mosaic stands a little
  // over the height the feet are told, and hid the sheet wherever one looks steeply down
  const PES = 4;
  function chao(o, tira) {
    const X = T(), M = GP.luz, rr = R3().renderer(); if (!M.chao) {
      const g = new X.PlaneGeometry(7, 7); g.rotateX(-Math.PI / 2); M.pes = { gpPes: { value: [...Array(PES)].map(() => new X.Vector4()) }, gpTira: { value: 0 } };
      const m = new X.ShaderMaterial({ blending: X.MultiplyBlending, depthWrite: false, uniforms: { ...M.U, ...M.pes }, vertexShader: `
varying vec3 gpP;
void main() { vec4 w = modelMatrix * vec4( position, 1.0 ); gpP = w.xyz; w = viewMatrix * w; w.xyz *= 1.0 - 0.03 / max( cameraPosition.y - gpP.y, 0.1 ); gl_Position = projectionMatrix * w; }
`, fragmentShader: `${FOLHA}
varying vec3 gpP; uniform vec4 gpPes[ ${PES} ]; uniform float gpTira;
void main() {
	float a = 1.0, d = 9.0; for ( int i = 0; i < ${PES}; i ++ ) { if ( gpPes[ i ].w <= 0.0 ) continue; vec2 q = gpP.xz - gpPes[ i ].xz; d = min( d, length( q ) ); a *= 1.0 - gpPes[ i ].w * exp( - dot( q, q ) * 15.0 ); }
	if ( gpTira > 0.0 && d < 3.2 ) a *= 1.0 - gpTira * ( 1.0 - gpSombra( gpP, vec3( 0.0, 1.0, 0.0 ) ) ) * ( 1.0 - smoothstep( 0.8, 3.2, d ) );
	if ( a > 0.996 ) discard; gl_FragColor = vec4( vec3( a ), 1.0 );
}
` }); M.chao = new X.Mesh(g, m); M.chao.name = 'gp:chao'; M.chao.userData.semSombra = true; M.chao.frustumCulled = false; M.chao.renderOrder = 0.5; M.chao.layers.set(GP.CAMADA);
    }
    if (M.chao.parent !== o.raiz) o.raiz.add(M.chao); o.raiz.traverse(c => { if (c.isMesh && c !== M.chao && c.renderOrder < 1) c.renderOrder = 1; }); M.chao.visible = !o.cinza; M.chao.position.y = 0.008; M.chao.updateMatrixWorld(true); const k = rr.shadowMap.enabled ? (R3().Q().ao ? 0.16 : 0.26) : 0.5;
    M.pes.gpPes.value.forEach((v, i) => { const c = o.corpos[i]; if (c) { v.setFromMatrixPosition(c.matrixWorld); v.w = k; } else v.w = 0; }); M.pes.gpTira.value = tira;
  }

  // (between which heights the picture sees the people, in metres over their own ground: the nearer one looks — at a face, at a hand — the finer the shade there)
  function vistos(o) {
    if (!o.alvo) return [0, 9]; const v = new (T().Vector3)().subVectors(o.alvo, o.olho), inc = Math.atan2(v.y, Math.hypot(v.x, v.z)), m = (o.fov || 40) / 2 * RAD, tg = x => Math.tan(prende(x, -1.45, 1.45)); let a = 9, b = 0;
    for (const c of o.corpos) { const e = c.matrixWorld.elements, s = Math.hypot(e[12] - o.olho.x, e[14] - o.olho.z), y = o.olho.y - e[13]; for (const z of [Math.max(s - 0.45, 0.05), s + 0.45]) { a = Math.min(a, y + z * tg(inc - m)); b = Math.max(b, y + z * tg(inc + m)); } }
    return [Math.max(0, a - 0.04), b + 0.04];
  }
  // the sheet of the pictures of the people from the key: each just as wide as what is seen of them. L: its place or its way; de, ate: the heights seen (vistos); nl: how many small lights. What throws a shade from out of the picture — a head, on a hand — stands on the light's way to it, so it is in the sheet too
  function figura(raiz, corpos, L, flama, larg, [de, ate], nl) {
    const X = T(), M = GP.luz, U = M.U, cam = M.cam, P = [], Q = [], b = new X.Box3(), inv = new X.Matrix4(), cantos = (c, y0, y1, onde) => { for (const x of [b.min.x, b.max.x]) for (const y of [y0, y1]) for (const z of [b.min.z, b.max.z]) onde.push(new X.Vector3(x, y, z).applyMatrix4(c.matrixWorld)); };
    for (const c of corpos) c.traverse(o => { if (!o.isMesh) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); b.copy(g.boundingBox).applyMatrix4(inv.copy(c.matrixWorld).invert().multiply(o.matrixWorld)).expandByScalar(0.015); cantos(c, b.min.y, b.max.y, Q); const y0 = Math.max(b.min.y, de), y1 = Math.min(b.max.y, ate); if (y1 > y0) cantos(c, y0, y1, P); });
    if (!P.length) { U.gpK.value.x = 0; return; }
    const m = P.reduce((a, p) => a.add(p), new X.Vector3()).divideScalar(P.length), d = flama ? new X.Vector3().subVectors(L, m).normalize() : L.clone(); cam.position.copy(flama ? L : m.clone().addScaledVector(d, 4)); cam.up.set(0, Math.abs(d.y) > 0.97 ? 0 : 1, Math.abs(d.y) > 0.97 ? 1 : 0); cam.lookAt(m); cam.updateMatrixWorld(true);
    // (three.js's Camera looks the other way of its own objects: lookAt turned it by the light's back)
    const V = new X.Matrix4().lookAt(cam.position, m, cam.up).setPosition(cam.position); cam.matrixAutoUpdate = false; cam.matrix.copy(V); cam.matrixWorld.copy(V); cam.matrixWorldInverse.copy(V).invert(); let x0 = 9, x1 = -9, y0 = 9, y1 = -9, n = 1e9, f = 0; const D = flama ? L.distanceTo(m) : 4, es = Math.sqrt(LUZES / nl), w = new X.Vector3(); U.gpN.value.set(nl, es);
    for (const p of Q) { const z = Math.max(-w.copy(p).applyMatrix4(cam.matrixWorldInverse).z, 0.2); n = Math.min(n, z); f = Math.max(f, z); }
    for (const p of P) { const q = p.clone().applyMatrix4(cam.matrixWorldInverse), z = Math.max(-q.z, 0.2), k = flama ? D / z : 1, r = larg * (flama ? D * (1 - k) : z - D); for (const [a, e] of PONTOS.slice(0, nl)) { const u = q.x * k + r * a * es, v = q.y * k + r * e * es; x0 = Math.min(x0, u); x1 = Math.max(x1, u); y0 = Math.min(y0, v); y1 = Math.max(y1, v); } }
    n = Math.max(0.15, n - 0.12); f += 0.12; const px = (x1 - x0) * 0.02, py = (y1 - y0) * 0.02, q = flama ? n / D : 1; x0 -= px; x1 += px; y0 -= py; y1 += py; if (flama) cam.projectionMatrix.makePerspective(x0 * q, x1 * q, y1 * q, y0 * q, n, f); else cam.projectionMatrix.makeOrthographic(x0, x1, y1, y0, n, f); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    U.gpMat.value.copy(cam.matrixWorldInverse); U.gpJan.value.set(x0, y0, 1 / (x1 - x0), 1 / (y1 - y0)); U.gpNF.value.set(n, f); U.gpK.value.set(1, Math.max(x1 - x0, y1 - y0) / LADO, D, larg); U.gpLuz.value.set(L.x, L.y, L.z, flama ? 1 : 0);
    const rr = R3().renderer(), troca = [], G = new Set(); let n3 = 0; raiz.traverse(o => { if (!o.isMesh) return; troca.push([o, o.material, o.visible, o.frustumCulled, o.geometry]); o.frustumCulled = false; if (o.userData.semSombra) { o.visible = false; return; } o.material = cai(o.userData.sombra || M.preto); if (o.userData.dobro) o.geometry = o.userData.dobro; G.add(o.geometry); n3 += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; }); M.lanca = n3; cam.layers.set(GP.CAMADA);
    for (const g of G) { g.isInstancedBufferGeometry = true; g.instanceCount = g._maxInstanceCount = nl; }   // (three.js draws it so many times over, as one call)
    const pai = raiz.parent, rt = rr.getRenderTarget(), ac = rr.shadowMap.autoUpdate, tm = rr.toneMapping; rr.shadowMap.autoUpdate = false; rr.toneMapping = X.NoToneMapping; M.cena.add(raiz); U.gpCai.value = 1;
    try { rr.setRenderTarget(M.rt); rr.clear(true, true, false); rr.render(M.cena, cam); } finally { U.gpCai.value = 0; for (const g of G) { delete g.isInstancedBufferGeometry; delete g.instanceCount; delete g._maxInstanceCount; } rr.setRenderTarget(rt); rr.toneMapping = tm; rr.shadowMap.autoUpdate = ac; pai.add(raiz); for (const [o, mt, v, k, g] of troca) { o.material = mt; o.visible = v; o.frustumCulled = k; o.geometry = g; } }
  }

  // o: { raiz: the pair's group, corpos: each person's (her own frame, metres, the feet at 0), olho, alvo, fov: the eye of the picture, what it looks at (Vector3) and how wide (degrees, up and down), nivel: the level of detail they are drawn at, cinza: nothing round them but the grey sheet, manda: 'sol' | 'fogo' }
  GP.acende = function (o) {
    const X = T(), M = GP.luz, U = M.U, sc = R3().scene(), rr = R3().renderer(), sun = R3().sun, O = o.corpos.reduce((a, c) => a.add(new X.Vector3(0, 1.70, 0).applyMatrix4(c.matrixWorld)), new X.Vector3()).divideScalar(o.corpos.length), eu = dentroDe(O), dentro = eu.s >= 0 || o.dentro, ex = rr.toneMappingExposure / Math.PI, R = [];
    U.gpLongo.value = 0.6 / Math.max(1, sun.shadow.camera.far - sun.shadow.camera.near); const sE = [sun.color.r, sun.color.g, sun.color.b].map(x => x * sun.intensity), d = new X.Vector3().subVectors(sun.position, sun.target.position).normalize();
    { const k = LUZ.corSol * suave(1.4, 3, sE[0] / Math.max(sE[2], 1e-6)), w = habitua(sE, [k, k]); U.gpSol.value.set(...w.map((x, i) => x / Math.max(sE[i], 1e-6))); }
    // whose is the key: the sun's (or the moon's); the flame that weighs the most; or, in a room by day, the window's — the side the daylight comes from
    const h = sc.children.find(l => l.isHemisphereLight), ceu = h ? [h.color.r, h.color.g, h.color.b].map(x => x * h.intensity) : [0, 0, 0], terra = h ? [h.groundColor.r, h.groundColor.g, h.groundColor.b].map(x => x * h.intensity) : [0, 0, 0], Lz = window.G.Luz3D, aqui = eu.s >= 0 && Lz && Lz.at ? Lz.at(O.x, O.y, O.z) : null, F = chamas(O, eu);
    let forte = F[0] || null; const porSol = o.manda === 'sol' || (o.manda !== 'fogo' && !dentro && (!forte || lum(sE) > forte.peso)), janela = !porSol && dentro && o.manda !== 'fogo' && lum(ceu) * Math.min(1, aqui ? aqui.ceu * Lz.SKY_GAIN + aqui.rebate : 1) > (forte ? forte.peso : 0);
    // what is seen round the person — and never the person: the light of the shade
    const S = vazio(), chama = porSol || janela || !forte ? null : forte; let base;
    if (o.cinza) { base = vazio(); for (let j = 0; j < 3; j++) { base[j] = (ceu[j] + terra[j]) / 2; base[3 + j] = (ceu[j] - terra[j]) / 2; } }
    else if (M.visto && M.visto.O.distanceTo(O) < 0.05 && M.visto.de === (chama ? chama.nome : '')) base = M.visto.S; // (looked at once for each spot, not for each picture: the photographer walks round, they stand still)
    else { const vis = o.corpos.map(c => c.visible); o.corpos.forEach(c => { c.visible = false; }); try { base = sonda(O, R3().camera().layers.mask & ~(1 << GP.CAMADA), 1.6 / ex, chama && chama.E); M.visto = { O: O.clone(), S: base, de: chama ? chama.nome : '' }; } finally { o.corpos.forEach((c, i) => { c.visible = vis[i]; }); } }
    if (janela) { // (the part of it that comes from one side is a light of its own, with its edge and its shade; the rest stays)
      const g = [0, 1, 2].map(j => [base[9 + j], base[3 + j], base[6 + j]]), v = new X.Vector3(...[0, 1, 2].map(i => 0.2126 * g[0][i] + 0.7152 * g[1][i] + 0.0722 * g[2][i])), n = v.length(); if (n > 1e-4) { v.divideScalar(n); const E = g.map(q => Math.max(0, 1.7 * (q[0] * v.x + q[1] * v.y + q[2] * v.z))); base = base.slice(); soma(base, [v.x, v.y, v.z], E, -1); F.unshift(forte = { nome: 'a janela', P: O.clone().addScaledVector(v, 4), E, y: lum(E), peso: lum(E), janela: 1 }); }
    }
    // the key's strength at the eyes, as an eye used to the place would have it; the others against it
    let chave = lum(sE), dc = [d.x, d.y, d.z]; const Pl = U.gpPl.value, Pc = U.gpPc.value; Pl.fill(0); Pc.fill(0); if (!porSol && !forte) { forte = { nome: 'nada', P: O.clone().add(new X.Vector3(0, 1, 2)), E: [1e-3, 1e-3, 1e-3], y: 1e-3, peso: 1e-3 }; F.push(forte); }
    if (!porSol) chave = LUZ.alvo / ex * Math.pow(Math.max(forte.y * ex, 1e-4) / LUZ.alvo, LUZ.mole);
    const frente = o.raiz.rotation.y; F.slice(0, CHAMAS).forEach((f, i) => { const L = ergue(f.P, O), tras = 1 - suave(-0.85, -0.25, Math.cos(Math.atan2(f.P.x - O.x, f.P.z - O.z) - frente)), mais = porSol ? f.y : f === forte ? chave : Math.min((LUZ.lado + (LUZ.chao - LUZ.lado) * tras) / i, f.peso / forte.peso) * chave, c = habitua(f.E, f.janela ? [0, 0] : LUZ.cor).map(x => x * mais / f.y); Pl.set([L.x, L.y, L.z, 0.35], i * 4); Pc.set([...c, L.distanceToSquared(O)], i * 4); if (f === forte && !porSol) { f.L = L; f.c = c; dc = [L.x - O.x, L.y - O.y, L.z - O.z]; const n = Math.hypot(...dc); dc = dc.map(x => x / n); }
      R.push(`${f.nome} ${f.P.distanceTo(O).toFixed(2)} m, ${(f.P.y - O.y).toFixed(2)} m dos olhos: ${(f.y * ex).toFixed(2)} → ${(mais * ex).toFixed(2)}${f === forte && !porSol ? ' (a chave)' : ''}`); });
    U.gpFogo.value.set(...(porSol ? [0, 0, 0] : forte.c), porSol ? 0 : 1); { const a = porSol || janela ? null : habitua(forte.E, LUZ.cor), b = a && habitua(forte.E, LUZ.corPano); U.gpTom.value.set(...(a ? b.map((x, i) => x / a[i]) : [1, 1, 1])); }
    // (how much of the shade's light there is, against the key: by a flame it keeps its part of it, no more and no less; in the open or by a window, what is seen, between two bounds)
    const meio = lum([base[0], base[1], base[2]]), r0 = meio / Math.max(chave, 1e-5), lim = porSol || janela ? LUZ.dia : LUZ.sombra, r = prende(porSol || janela ? r0 * LUZ.ceu : r0, lim[0], lim[1]); for (let i = 0; i < 27; i++) S[i] = base[i] * (r0 > 1e-6 ? r / r0 : 0);
    if (!o.cinza) { const lado = dc[0] * Math.cos(frente) - dc[2] * Math.sin(frente), k = LUZ.volta[porSol || janela ? 1 : 0] * suave(0.15, 0.6, Math.abs(lado)), s = -Math.sign(lado) || 1, D = [Math.cos(frente) * s * 0.966, 0.259, -Math.sin(frente) * s * 0.966], c = lê(S, D); for (let i = 0; i < 27; i++) S[i] *= 1 - k; soma(S, D, c, k / 1.0625); }   // (as much as was there before, on the face turned to it; less on all the others)
    if (!porSol && !janela) { const q = Math.hypot(dc[0], dc[2]) || 1, e = 45 * RAD; soma(S, [-dc[0] / q * Math.cos(e), Math.sin(e), -dc[2] / q * Math.cos(e)], [0.62, 0.95, 1.55], LUZ.frio * chave); }   // (from the other side, over the head: the night's — on the hair, the temple, the shoulder; the cheek under them keeps the red of the wall)
    { const c = porSol ? sE.map((x, i) => x * U.gpSol.value.getComponent(i)) : forte.c, q = Math.hypot(dc[0], dc[2]) || 1, k = LUZ.peito * Math.max(0.3, Math.min(1, dc[1] + 0.6)); U.gpVl.value.set(dc[0] / q * 0.45, -0.893, dc[2] / q * 0.45); U.gpVc.value.set(c[0] * k, c[1] * k * 0.80, c[2] * k * 0.66); }   // (under the chin)
    U.gpSh.value.set(S); { const v = lum(lê(S, [Math.sin(frente), 0, Math.cos(frente)])) * ex, [a, m, x] = LUZ.abrigo; U.gpAbre.value = porSol && !o.cinza ? prende(Math.pow(a / Math.max(v, 1e-4), 1 - m), 1, x) : 1; }   // (before the faces: what they look at, when no sun comes to them)
    const nl = o.nivel ? LUZ.longe : LUZES, alto = vistos(o); if (porSol) figura(o.raiz, o.corpos, d, false, LUZ.solLargo, alto, nl); else figura(o.raiz, o.corpos, forte.L, true, forte.janela ? LUZ.janela : LUZ.fogoLargo, alto, nl);
    const tira = porSol || o.cinza ? 0 : forte.y / Math.max(F.reduce((s, f) => s + f.y, 0) + meio, 1e-6); chao(o, tira); if (tira > 0) R.push(`no chão a chave é ${(tira * 100).toFixed(0)} em cem da luz: é o que a sombra deles lhe tira`);
    if (porSol) R.unshift(`o sol: ${sE.map(x => (x * ex).toFixed(3)).join(' ')}`); GP.chave = porSol ? 'sol' : janela ? 'dia' : 'fogo'; M.relato = [`a chave é ${porSol ? 'do sol' : 'de ' + forte.nome}, a ${Math.round(Math.asin(dc[1]) / RAD)}° de altura e ${Math.round(Math.asin(Math.sin(Math.atan2(dc[0], dc[2]) - o.raiz.rotation.y)) / RAD)}° do lado${Math.cos(Math.atan2(dc[0], dc[2]) - o.raiz.rotation.y) < 0 ? ', por trás' : ''}, ${(chave * ex).toFixed(2)} (exposição ${rr.toneMappingExposure.toFixed(2)}); a sombra tinha ${(r0 * 100).toFixed(0)} em cem dela, tem ${(r * 100).toFixed(0)}${chama ? `, o que tem cor enche ${((M.cor || 0) * 100).toFixed(0)} em cem do que se vê` : ''}: ${lê(S, [-dc[0], 0, -dc[2]]).map(x => (x * ex).toFixed(3)).join(' ')} do lado de lá${U.gpAbre.value > 1 ? `; à sombra de uma casa, ${U.gpAbre.value.toFixed(2)} vezes mais` : ''}`, ...R]; return M.relato;
  };
})();
