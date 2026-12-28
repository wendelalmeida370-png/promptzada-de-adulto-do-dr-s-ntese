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
//   2. UMA SOMBRA SÓ. A figura da segunda sombra (vista da chave) tira a chave e mais nada: o fundo dela é o da própria forma. Ela é lida já
//      amaciada — a largura vem da distância ao que tapa —, sem sorteio e sem grão; e, onde a luz só roça, o que tapa de perto cala-se: ali manda a forma.
//   3. A SOMBRA É UMA COR. O que se vê em volta da pessoa (o lugar desenhado seis vezes, muito pequeno, do ponto dos olhos) é a luz da sombra: a parede
//      vermelha devolve vermelho, o céu azul, o chão claro o calor do sol. Ao pé de uma chama o fundo guarda de 15 a 20 em cem da chave.
//   4. O OLHO HABITUA-SE AO FOGO. Na gente a chama perde um terço da cor; o mármore ao lado fica como o jogo o faz.
(function () {
  const GP = window.__GP, R3 = () => window.G.Realm, T = () => window.G.Realm.three(), RAD = Math.PI / 180;
  const LADO = 1024, GPC = 40, FATIAS = 7, PASSO = 2.2, CHAMAS = 3; // (the shade's picture; how steep its depths are written; the slices of a shade, and how much wider each is looked at than the one before: gpSombra; the flames a person is lit by)
  const LUZ = GP.LUZ = {
    altura: 26,          // the lowest a key comes, in degrees over the eyes (tried in clay from -14 to 32: at 8 the neck is as light as the chin and the cheek has no bone; at 24 both are there)
    chao: 0.33,          // what a flame at the feet weighs against one as high as the head; and the most a second flame gives, against the key: that is the rim of fire of who has it behind
    lado: 0.10,          // and the most it gives from before or from the side, where it would only fill the shade the key has made
    cor: [0.80, 0.63],   // how much of a flame's colour the eye takes away: of its red, of its want of blue (so that a skin by the fire reads L 82, chroma 35, hue 69, as a painter lays it; with a third of both gone it read chroma 50, hue 62: orange)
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
    alvo: 1.05,          // what a white card held to the face by a flame reads, before the tone curve, when the eye is used to it
    mole: 0.45,          // and how much of a stronger or a weaker flame is still felt (0: all faces alike, 1: as the game has it)
    frio: 0.025,         // the cold light of the night, from the side away from the fire, against the key
    peito: 0.11,         // what the breast and the wool give back upwards, against the key
  };
  GP.GLSL = GP.GLSL || {};
  GP.GLSL.sombra = `
uniform sampler2D gpMapa; uniform mat4 gpMat; uniform vec4 gpK; uniform vec4 gpLuz; uniform vec2 gpNF; uniform float gpLongo; uniform vec4 gpPl[ ${CHAMAS} ]; uniform vec4 gpPc[ ${CHAMAS} ]; uniform vec3 gpSh[ 9 ]; uniform vec3 gpSol; uniform vec4 gpFogo; uniform vec3 gpTom; uniform float gpAbre; uniform vec3 gpVl; uniform vec3 gpVc;
// gpK: 1 where there is a picture, the size of one of its points in metres (half way through it), its depth in metres, how wide the light is (metres to each side, a metre away)
// gpLuz: the key — its way (w = 0: the sun, or the moon) or its place, already lifted (w = 1: a flame), of the world · gpNF: the nearest and the farthest of the picture, from the light (m)
// gpPl, gpPc: the flames a person is lit by, the key first: its place, already lifted, and the square of how wide it burns; its light at the eyes, and the square of its way there (0: no more of them)
// gpSh: what is seen round the person, as the light it gives to each way a surface can face · gpSol: what the eye leaves of the sun's colour · gpFogo: the key's light at the eyes, and 1 if it is a flame · gpTom: how much more of its colour a flame keeps on what is not skin, eye or hair · gpAbre: how many times more of what is round it a person has in the shade of a house · gpVl, gpVc: what the lit breast and the wool give back upwards: whence, and how much
float gpVir = 0.05;   // (how far past its edge the light in hand goes round a form: the width of the flame, or of the sun)
float gpMole = 1.0;   // (the softest edge a matter can bear, in points of the picture: whoever needs more says it)
float gpAqui = 1.0;   // (how much of the sun comes to where the person stands, past the houses and the trees)
float gpAberta = 0.0;   // (how wide the edge of the shade is where it was last asked: metres)
bool gpEla = false;   // (is the light in hand the key?)
vec3 gpUV( vec3 p ) { vec4 q = gpMat * vec4( p, 1.0 ); return q.xyz / q.w * 0.5 + 0.5; }
float gpGrao( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }
float gpZ( float q ) { return gpLuz.w > 0.5 ? gpNF.x * gpNF.y / ( gpNF.y - q * ( gpNF.y - gpNF.x ) ) : gpNF.x + q * ( gpNF.y - gpNF.x ); }   // (a depth of the picture, in metres from the light)
float gpX( float z ) { return clamp( ( z - gpNF.x ) / gpK.z * 2.0 - 1.0, - 1.0, 1.0 ); }
float gpB( float z ) { return exp( - ${GPC}.0 * gpX( z ) ); }   // (as the picture writes a depth: the nearer, the greater — so that a softened point still tells how much of it stands before)
// (what stands first at a point of the picture, in metres from the light: for who asks of a thickness)
float gpProf( vec2 u ) { return gpNF.x + ( 0.5 - 0.5 / ${GPC}.0 * log( max( textureLod( gpMapa, u, 0.0 ).r, 1e-30 ) ) ) * gpK.z; }
// (how much of a softened point of the picture, m, stands nearer to the light than b)
float gpTapa( vec2 m, float b ) { float d = max( m.x - b, 0.0 ); return d * d / ( max( m.y - m.x * m.x, 1e-5 * b * b ) + d * d + 1e-36 ); }
// how much of the key reaches a point past the two people themselves. n: how the form lies there, of the world.
// (what stands before the point is cut in slices by its distance, and each slice is looked at as wide as the light makes the edge of a thing that far off: a nose's shade is sharp, a head's on a shoulder is not. Four looks a slice at the
// picture already softened to that width: no dice, so no grain. No slice begins nearer than the form itself can stand under its own look: where the light only skims, the form's turn rules.
// How near that is, is the whole of it: a hair more, and a thread of light runs round the wing of a nose and along a jaw — the seam of a mask; a hair less, and the form darkens itself)
float gpSombra( vec3 p, vec3 n ) {
	gpAberta = 0.0; if ( gpK.x < 0.5 ) return 1.0;
	vec3 l = gpLuz.w > 0.5 ? normalize( gpLuz.xyz - p ) : gpLuz.xyz; float c = dot( n, l );
	vec3 u = gpUV( p + n * gpK.y * 1.5 ); if ( u.x <= 0.0 || u.y <= 0.0 || u.x >= 1.0 || u.y >= 1.0 || u.z >= 1.0 ) return 1.0;
	float z = gpZ( u.z ), pt = gpLuz.w > 0.5 ? gpK.y * z * 2.0 / ( gpNF.x + gpNF.y ) : gpK.y, t = 0.8 + 1.4 * sqrt( max( 1.0 - c * c, 0.0 ) ) / max( c, 0.15 ), r = pt * max( gpMole, 1.2 ), b = gpB( z - r * t ), s = 0.0, a = 0.0; vec2 g = vec2( 0.55, 0.0 );
	for ( int i = 0; i < ${FATIAS}; i ++ ) {
		float q = r / pt, e = log2( q ), r1 = r * ${PASSO}, d1 = r1 * max( 1.0 / gpK.w, t ); vec2 o = g * q / ${LADO}.0;
		vec2 m = ( textureLod( gpMapa, u.xy + o, e ).xy + textureLod( gpMapa, u.xy - o, e ).xy + textureLod( gpMapa, u.xy + vec2( - o.y, o.x ), e ).xy + textureLod( gpMapa, u.xy + vec2( o.y, - o.x ), e ).xy ) * 0.25;
		bool fim = i == ${FATIAS - 1} || d1 > 0.9; float f = gpTapa( m, b ); if ( ! fim ) f = max( f - gpTapa( m, gpB( z - d1 * 1.6 ) ), 0.0 );   // (the slices lie a little over each other: between two of them no light leaks)
		s += f; a += f * r * 2.0; if ( fim ) break; r = r1; b = gpB( z - d1 ); g = vec2( g.x * 0.82 - g.y * 0.5724, g.y * 0.82 + g.x * 0.5724 );
	}
	gpAberta = a / max( s, 1e-4 ); return 1.0 - min( s, 1.0 );
}
// (how much flesh or hair the key goes through to a point: metres)
float gpEspessura( vec3 p, vec3 n ) { if ( gpK.x < 0.5 ) return 1.0; vec3 u = gpUV( p - n * gpK.y * 1.5 ); return max( gpX( gpZ( u.z ) ) + log( max( textureLod( gpMapa, u.xy, 1.6 ).r, 1e-30 ) ) / ${GPC}.0, 0.0 ) * gpK.z * 0.5; }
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
  // the red of a wall is the colour of the shade before it, though a pale floor gives far more light)
  // (a lawn in the sun gives its light to a chin and not its green, which on a face is a bruise: the colour of straw)
  const PALHA = [1.18, 0.98, 0.68];
  function sonda(O, camadas, teto, chama) {
    const X = T(), rr = R3().renderer(), sc = R3().scene(), N = 12, M = GP.luz; if (!M.sonda) { M.sonda = new X.WebGLRenderTarget(N, N, { type: X.HalfFloatType, minFilter: X.NearestFilter, magFilter: X.NearestFilter }); M.cSonda = new X.PerspectiveCamera(90, 1, 0.2, 900); }
    const S = vazio(), V = vazio(), w = chama ? habitua(chama, [1, 1]).map((x, j) => x / Math.max(chama[j], 1e-6)) : [1, 1, 1], b = new Uint16Array(N * N * 4), f = X.DataUtils.fromHalfFloat, cam = M.cSonda, rt = rr.getRenderTarget(), ac = rr.shadowMap.autoUpdate, tm = rr.toneMapping; cam.layers.mask = camadas; rr.shadowMap.autoUpdate = false; rr.toneMapping = X.NoToneMapping; let cheio = 0;
    try {
      for (const [F, U] of [[[1, 0, 0], [0, 1, 0]], [[-1, 0, 0], [0, 1, 0]], [[0, 0, 1], [0, 1, 0]], [[0, 0, -1], [0, 1, 0]], [[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, 1]]]) {
        cam.position.copy(O); cam.up.set(...U); cam.lookAt(O.x + F[0], O.y + F[1], O.z + F[2]); cam.updateMatrixWorld(true); rr.setRenderTarget(M.sonda); rr.clear(true, true, true); rr.render(sc, cam); rr.readRenderTargetPixels(M.sonda, 0, 0, N, N, b);
        const D = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]];
        for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const u = (i + 0.5) / N * 2 - 1, v = (j + 0.5) / N * 2 - 1, q = 1 + u * u + v * v, l = 1 / Math.sqrt(q), o = (j * N + i) * 4; let c = [f(b[o]), f(b[o + 1]), f(b[o + 2])].map((x, a) => (x > 0 ? x * w[a] : 0)); const y = lum(c), k = y > teto ? teto / y : 1, g = suave(0.08, 0.35, 1 - Math.max(c[0], c[2]) / Math.max(c[1], 1e-6)); if (g > 0) c = c.map((x, a) => x + (y * PALHA[a] - x) * g);
          const n = 4 / (N * N) / (q * Math.sqrt(q)), a = chama && y > 1e-6 ? suave(0.20, 0.55, 1 - Math.min(...c) / Math.max(...c)) : 0, m = [0, 1, 2].map(e => (F[e] + D[e] * u + U[e] * v) * l); cheio += n * a * a / 12.566; if (a < 1) soma(S, m, c, k * n * (1 - a)); if (a > 0) { const e = c.map(x => Math.pow(Math.max(x, 1e-4) / y, LUZ.parede[2])); soma(V, m, e, n * a * a / lum(e)); } }
      }
    } finally { rr.setRenderTarget(rt); rr.shadowMap.autoUpdate = ac; rr.toneMapping = tm; }
    const yS = lum(S), yV = lum(V); M.cor = cheio; if (yV > 1e-6 && yS > 1e-6) { const a = LUZ.parede[0] * suave(0, LUZ.parede[1], cheio), y = yS; for (let i = 0; i < 27; i++) S[i] = y * (S[i] / yS * (1 - a) + V[i] / yV * a * (i < 3 ? 1 : i < 12 ? 0.2 : 0)); }   // (the colour of a hall is everywhere in it)
    return S;
  }

  // (made anew for each request and given back after it: GP.preparaLuz, GP.apagaLuz)
  GP.preparaLuz = function () {
    const X = T(), M = GP.luz = {}, v4 = () => ({ value: new X.Vector4() }), rr = R3().renderer(); if (!rr.extensions.has('OES_texture_float_linear') || !rr.extensions.has('EXT_color_buffer_float')) GP.erros.push('a placa não amacia uma imagem de números inteiros: a sombra da gente sai em degraus');
    const d = new X.DepthTexture(LADO, LADO, X.UnsignedIntType); d.minFilter = d.magFilter = X.NearestFilter; M.rt = new X.WebGLRenderTarget(LADO, LADO, { depthTexture: d, minFilter: X.NearestFilter, magFilter: X.NearestFilter });
    M.mapa = new X.WebGLRenderTarget(LADO, LADO, { type: X.FloatType, format: X.RGFormat, minFilter: X.LinearMipmapLinearFilter, magFilter: X.LinearFilter, generateMipmaps: true, depthBuffer: false }); M.preto = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); M.preto.colorWrite = false; M.cam = new X.Camera(); M.cena = new X.Scene();
    M.U = { gpMapa: { value: M.mapa.texture }, gpMat: { value: new X.Matrix4() }, gpK: v4(), gpLuz: v4(), gpNF: { value: new X.Vector2(1, 2) }, gpT: { value: 0 }, gpLongo: { value: 0 }, gpPl: { value: new Float32Array(CHAMAS * 4) }, gpPc: { value: new Float32Array(CHAMAS * 4) }, gpSh: { value: new Float32Array(27) }, gpSol: { value: new X.Vector3(1, 1, 1) }, gpTom: { value: new X.Vector3(1, 1, 1) }, gpAbre: { value: 1 }, gpFogo: v4(), gpVl: { value: new X.Vector3(0, -1, 0) }, gpVc: { value: new X.Vector3() } };
    // (the depths written as gpTapa reads them, each with its square; where there is nobody, as far as the picture goes)
    M.passa = new X.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { d: { value: d }, gpNF: M.U.gpNF, gpLuz: M.U.gpLuz }, vertexShader: 'void main() { gl_Position = vec4( position.xy, 0.0, 1.0 ); }', fragmentShader: `uniform sampler2D d; uniform vec2 gpNF; uniform vec4 gpLuz;
void main() { float q = texelFetch( d, ivec2( gl_FragCoord.xy ), 0 ).r, z = gpLuz.w > 0.5 ? gpNF.x * gpNF.y / ( gpNF.y - q * ( gpNF.y - gpNF.x ) ) : mix( gpNF.x, gpNF.y, q ), x = q >= 1.0 ? 1.0 : clamp( ( z - gpNF.x ) / ( gpNF.y - gpNF.x ) * 2.0 - 1.0, - 1.0, 1.0 ), b = exp( - ${GPC}.0 * x ); gl_FragColor = vec4( b, b * b, 0.0, 1.0 ); }` });
    M.tela = new X.Scene(); const q = new X.Mesh(new X.PlaneGeometry(2, 2), M.passa); q.frustumCulled = false; q.layers.enable(GP.CAMADA); M.tela.add(q); GP.U = M.U;
  };
  GP.apagaLuz = function () { const M = GP.luz; if (!M) return; for (const t of [M.rt, M.mapa, M.sonda]) if (t) { if (t.depthTexture) t.depthTexture.dispose(); t.dispose(); } M.passa.dispose(); M.preto.dispose(); M.tela.children[0].geometry.dispose(); GP.luz = null; };

  // the picture of the two from the key: just as wide as they are seen from there. L: its place or its way; de: how low the bodies are drawn (metres over the ground: a face near takes the whole picture for itself)
  function figura(raiz, corpos, L, flama, larg, de) {
    const X = T(), M = GP.luz, U = M.U, cam = M.cam, P = []; for (const c of corpos) for (const y of [de, 1.92]) for (let k = 0; k < 8; k++) P.push(new X.Vector3(Math.cos(k * Math.PI / 4) * 0.36, y, Math.sin(k * Math.PI / 4) * 0.36).applyMatrix4(c.matrixWorld));
    const m = P.reduce((a, p) => a.add(p), new X.Vector3()).divideScalar(P.length), d = flama ? new X.Vector3().subVectors(L, m).normalize() : L.clone(); cam.position.copy(flama ? L : m.clone().addScaledVector(d, 4)); cam.up.set(0, Math.abs(d.y) > 0.97 ? 0 : 1, Math.abs(d.y) > 0.97 ? 1 : 0); cam.lookAt(m); cam.updateMatrixWorld(true);
    // (three.js's Camera looks the other way of its own objects: lookAt turned it by the light's back)
    const V = new X.Matrix4().lookAt(cam.position, m, cam.up).setPosition(cam.position); cam.matrixAutoUpdate = false; cam.matrix.copy(V); cam.matrixWorld.copy(V); cam.matrixWorldInverse.copy(V).invert(); let x0 = 9, x1 = -9, y0 = 9, y1 = -9, n = 1e9, f = 0;
    for (const p of P) { const q = p.clone().applyMatrix4(cam.matrixWorldInverse), z = -q.z; n = Math.min(n, z); f = Math.max(f, z); const w = flama ? 1 / Math.max(z, 0.2) : 1; x0 = Math.min(x0, q.x * w); x1 = Math.max(x1, q.x * w); y0 = Math.min(y0, q.y * w); y1 = Math.max(y1, q.y * w); }
    n = Math.max(0.15, n - 0.12); f += 0.12; const px = (x1 - x0) * 0.02, py = (y1 - y0) * 0.02; x0 -= px; x1 += px; y0 -= py; y1 += py; if (flama) cam.projectionMatrix.makePerspective(x0 * n, x1 * n, y1 * n, y0 * n, n, f); else cam.projectionMatrix.makeOrthographic(x0, x1, y1, y0, n, f); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
    const meio = flama ? (n + f) / 2 : 1, passo = Math.max(x1 - x0, y1 - y0) * meio / LADO; U.gpMat.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); U.gpNF.value.set(n, f); U.gpK.value.set(1, passo, f - n, larg); U.gpLuz.value.set(L.x, L.y, L.z, flama ? 1 : 0);
    const rr = R3().renderer(), troca = []; raiz.traverse(o => { if (!o.isMesh) return; troca.push([o, o.material, o.visible]); if (o.userData.semSombra) o.visible = false; else o.material = o.userData.sombra || M.preto; }); cam.layers.set(GP.CAMADA);
    const pai = raiz.parent, rt = rr.getRenderTarget(), ac = rr.shadowMap.autoUpdate, tm = rr.toneMapping; rr.shadowMap.autoUpdate = false; rr.toneMapping = X.NoToneMapping; M.cena.add(raiz);
    try { rr.setRenderTarget(M.rt); rr.clear(true, true, false); rr.render(M.cena, cam); rr.setRenderTarget(M.mapa); rr.render(M.tela, cam); } finally { rr.setRenderTarget(rt); rr.toneMapping = tm; rr.shadowMap.autoUpdate = ac; pai.add(raiz); for (const [o, mt, v] of troca) { o.material = mt; o.visible = v; } }
  }

  // o: { raiz: the pair's group, corpos: each person's (her own frame, metres, the feet at 0), olho: the eye of the picture (Vector3), cinza: nothing round them but the grey sheet, manda: 'sol' | 'fogo' }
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
    if (!porSol && !janela) { const q = Math.hypot(dc[0], dc[2]) || 1, e = 45 * RAD; soma(S, [-dc[0] / q * Math.cos(e), Math.sin(e), -dc[2] / q * Math.cos(e)], [0.62, 0.95, 1.55], LUZ.frio * chave); }   // (from the other side, over the head: the night's — on the hair, the temple, the shoulder; the cheek under them keeps the red of the wall)
    { const c = porSol ? sE.map((x, i) => x * U.gpSol.value.getComponent(i)) : forte.c, q = Math.hypot(dc[0], dc[2]) || 1, k = LUZ.peito * Math.max(0.3, Math.min(1, dc[1] + 0.6)); U.gpVl.value.set(dc[0] / q * 0.45, -0.893, dc[2] / q * 0.45); U.gpVc.value.set(c[0] * k, c[1] * k * 0.80, c[2] * k * 0.66); }   // (under the chin)
    U.gpSh.value.set(S); { const v = lum(lê(S, [Math.sin(frente), 0, Math.cos(frente)])) * ex, [a, m, x] = LUZ.abrigo; U.gpAbre.value = porSol && !o.cinza ? prende(Math.pow(a / Math.max(v, 1e-4), 1 - m), 1, x) : 1; }   // (before the faces: what they look at, when no sun comes to them)
    const perto = o.olho ? o.olho.distanceTo(O) : 3, de = 1.12 * (1 - suave(1.0, 2.2, perto)); if (porSol) figura(o.raiz, o.corpos, d, false, LUZ.solLargo, de); else figura(o.raiz, o.corpos, forte.L, true, forte.janela ? LUZ.janela : LUZ.fogoLargo, de);
    if (porSol) R.unshift(`o sol: ${sE.map(x => (x * ex).toFixed(3)).join(' ')}`); GP.chave = porSol ? 'sol' : janela ? 'dia' : 'fogo'; M.relato = [`a chave é ${porSol ? 'do sol' : 'de ' + forte.nome}, a ${Math.round(Math.asin(dc[1]) / RAD)}° de altura e ${Math.round(Math.asin(Math.sin(Math.atan2(dc[0], dc[2]) - o.raiz.rotation.y)) / RAD)}° do lado${Math.cos(Math.atan2(dc[0], dc[2]) - o.raiz.rotation.y) < 0 ? ', por trás' : ''}, ${(chave * ex).toFixed(2)} (exposição ${rr.toneMappingExposure.toFixed(2)}); a sombra tinha ${(r0 * 100).toFixed(0)} em cem dela, tem ${(r * 100).toFixed(0)}${chama ? `, o que tem cor enche ${((M.cor || 0) * 100).toFixed(0)} em cem do que se vê` : ''}: ${lê(S, [-dc[0], 0, -dc[2]]).map(x => (x * ex).toFixed(3)).join(' ')} do lado de lá${U.gpAbre.value > 1 ? `; à sombra de uma casa, ${U.gpAbre.value.toFixed(2)} vezes mais` : ''}`, ...R]; return M.relato;
  };
})();
