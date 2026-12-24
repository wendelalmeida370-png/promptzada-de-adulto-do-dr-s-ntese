'use strict';
// ============================================================
//  tabuleta-pele: o material da tábua. A cara é composta no sombreador: a
//  moldura do povo, a pintura na janela (com a sombra que a moldura deita
//  nela), a folha escrita, o metal da raridade, a pedra, o sinal do tipo; e o
//  que lhe acontece: acende, brilha, racha, se desfaz, escurece, vira sombra.
// ============================================================
(function (T) {
  const Tb = T.Tabuleta, Pl = Tb.Pele = {};
  Pl.tempo = { value: 0 };                                    // um relógio só para todas
  const um = (r, g, b, srgb) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, 255]), 1, 1); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
  const lisos = {}; Pl.liso = (k, r, g, b, s) => lisos[k] || (lisos[k] = um(r, g, b, s));

  const VERT_PARS = `
attribute float lado;
varying vec2 vTab;
varying float vLado;
varying vec3 vTg;
varying vec3 vBt;
varying vec3 vPo;
#ifdef CACOS
attribute float caco;
uniform vec4 uCq[ 24 ];
uniform vec4 uCp[ 24 ];
varying float vCaco;
vec3 giraQ( vec4 q, vec3 v ) { return v + 2. * cross( q.xyz, cross( q.xyz, v ) + q.w * v ); }
#endif
`;
  const NORMAL_V = `
#include <beginnormal_vertex>
vTab = uv; vLado = lado;
vec3 tgO = vec3( lado > .5 && lado < 1.5 ? - 1. : 1., 0., 0. ), btO = vec3( 0., 1., 0. );
#ifdef CACOS
int iC = int( caco + .5 );
vCaco = caco;
objectNormal = giraQ( uCq[ iC ], objectNormal ); tgO = giraQ( uCq[ iC ], tgO ); btO = giraQ( uCq[ iC ], btO );
#endif
vTg = normalMatrix * tgO; vBt = normalMatrix * btO;
`;
  const BEGIN_V = `
#include <begin_vertex>
vPo = vec3( uv.x - .5, ( uv.y - .5 ) * 1.4, position.z );
#ifdef CACOS
transformed = giraQ( uCq[ int( caco + .5 ) ], position * uCp[ int( caco + .5 ) ].w ) + uCp[ int( caco + .5 ) ].xyz;
#endif
`;
  const FRAG_PARS = `
varying vec2 vTab;
varying float vLado;
varying vec3 vTg;
varying vec3 vBt;
varying vec3 vPo;
#ifdef CACOS
varying float vCaco;
uniform float uPoC[ 24 ];
#endif
uniform sampler2D uMol, uMolR, uMolM, uPin, uPinR, uPinZ, uTex, uVer, uVerR, uRac;
uniform vec3 uMetal, uPedra, uLadoC, uCampo, uBriC;
uniform vec4 uJeito;
uniform float uMao, uDoura, uRar, uOuro, uAcesa, uBrilho, uPerto, uRacha, uDiss, uEsc, uSom, uT, uFase, uTemTex;
uniform vec2 uImp; uniform vec4 uMaoM;
vec3 gAlb, gEmi, gNor; float gMet, gRug, gApaga;
float h21( vec2 p ) { p = fract( p * vec2( 123.34, 345.45 ) ); p += dot( p, p + 34.345 ); return fract( p.x * p.y ); }
vec2 h22( vec2 p ) { float n = h21( p ); return vec2( n, h21( p + n + 7.31 ) ); }
float vn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h21( i ), h21( i + vec2( 1., 0. ) ), f.x ), mix( h21( i + vec2( 0., 1. ) ), h21( i + vec2( 1., 1. ) ), f.x ), f.y ); }
#ifdef POBRE
float fb( vec2 p ) { return vn( p ) * .62 + vn( p * 2.9 + 3.7 ) * .38; }
#else
float fb( vec2 p ) { return vn( p ) * .55 + vn( p * 2.13 + 3.7 ) * .28 + vn( p * 4.41 + 9.1 ) * .17; }
#endif
float luz3( vec3 c ) { return dot( c, vec3( .3, .59, .11 ) ); }
vec3 rampaFogo( float k ) { return vec3( 1., .30, .045 ) * smoothstep( 0., .45, k ) * 1.6 + vec3( 1., .55, .14 ) * smoothstep( .4, 1.1, k ) * 2.2 + vec3( 1., .9, .6 ) * smoothstep( 1., 1.9, k ) * 1.6; }
vec3 luzTg() {
#if NUM_SPOT_LIGHTS > 0
  vec3 L = normalize( spotLights[ 0 ].position + vViewPosition );
  return vec3( dot( L, normalize( vTg ) ), dot( L, normalize( vBt ) ), dot( L, normalize( cross( vTg, vBt ) ) ) );
#else
  return normalize( vec3( - .4, .6, .7 ) );
#endif
}
void frente( vec2 uv ) {
  vec2 m = vec2( uv.x * 1000., ( 1. - uv.y ) * 1400. );
  vec3 mol = texture2D( uMol, uv ).rgb, mr = texture2D( uMolR, uv ).rgb, mm = texture2D( uMolM, uv ).rgb;
  vec2 p = vec2( ( m.x - 60. ) / 880., 1. - ( m.y - 60. ) / 990. ), dx = dFdx( p ), dy = dFdy( p ), mx = dFdx( m ), my = dFdy( m );
  vec3 vd = normalize( vViewPosition ), N = normalize( cross( vTg, vBt ) );
  vec3 V = normalize( vec3( dot( vd, normalize( vTg ) ), dot( vd, normalize( vBt ) ), dot( vd, N ) ) );
  float j = mm.r, solo = 1., alt = .3, sob = uv.y + ( vn( uv * vec2( 7., 5. ) ) - .5 ) * .10, oV = smoothstep( uOuro * 1.36 + .001, uOuro * 1.36 - .16, sob );   // (oV: até onde o ouro já subiu; inteiro, 1 em toda parte)
  // ---- a pintura: de perto, ela tem fundo e as figuras saem da moldura
  if ( uPerto > .01 && j > .01 ) {
    vec2 dir = V.xy / max( V.z, .4 ) * .085 * uPerto / vec2( .88, .99 );
    float ha = 1.04, hb = ha, a = 1., b = 1.; vec2 q = p;
    for ( int i = 0; i < 14; i ++ ) {
      hb = ha; b = a; ha = 1. - float( i ) / 13.; q = p + dir * ( ha - .30 );
      float z = textureLod( uPinZ, clamp( q, 0., 1. ), 0. ).r; a = ha - z; if ( a <= 0. ) break;
    }
    float k = clamp( b / max( b - a, 1e-4 ), 0., 1. ); alt = mix( hb, ha, k ); p = clamp( p + dir * ( alt - .30 ), .002, .998 );
    vec3 L = luzTg(); vec2 ld = L.xy / max( L.z, .3 ) * .085 / vec2( .88, .99 ); float s = 0.;
    for ( int i = 1; i < 6; i ++ ) { float t = float( i ) / 5.; s = max( s, ( textureLod( uPinZ, clamp( p + ld * t * .5, 0., 1. ), 0. ).r - alt - t * .5 ) * ( 1.25 - t ) ); }
    solo = mix( 1., 1. - .62 * smoothstep( .02, .20, s ), uPerto );
  } else if ( uOuro > .01 || uSom > .01 ) alt = texture2D( uPinZ, p ).r;
  vec3 pin = textureGrad( uPin, p, dx, dy ).rgb, pr = textureGrad( uPinR, p, dx, dy ).rgb;
  pin *= solo * ( 1. - mm.b * .72 * ( 1. - .6 * smoothstep( .3, .8, alt ) * uPerto ) );
  float pm = smoothstep( .25, .75, pr.b ), prg = mix( uJeito.y, .34, pm );
  // ---- a folha de ouro: pousa no que sobressai, com as suas rugas e as falhas
  float folha = 0.;
  if ( uOuro > .01 ) {
    float r = fb( p * vec2( 9., 10. ) ), c = abs( fb( p * vec2( 26., 30. ) + 4. ) - .5 );
    folha = j * oV * smoothstep( .36, .58, alt + ( r - .5 ) * .20 ) * mix( .75, 1., smoothstep( .012, .03, c ) );
    float l = luz3( pin ); pin = mix( pin, mix( vec3( 1., .64, .20 ) * ( .26 + 1.14 * sqrt( l ) ), pin * 1.5, .22 ), folha * .92 ); pm = max( pm, folha * .94 ); prg = mix( prg, .36 + r * .20, folha );
  }
  // ---- a moldura: onde a máscara diz ouro, o metal da raridade
  float mo = smoothstep( .3, .7, mr.b ), l = luz3( mol ), gasto = fb( uv * vec2( 21., 29. ) + uFase );
  vec3 tinta = mol * mix( 1., .82, mo ) * mix( vec3( 1. ), vec3( .92, .86, .78 ), mo );
  vec3 metal = mix( uMetal, vec3( 1., .62, .20 ), uOuro > .01 ? oV * .8 : 0. ) * ( .30 + 1.05 * pow( l, .6 ) );
  float tem = max( step( .5, uRar ), uOuro > .01 ? oV : 0. );
  if ( uDoura > .5 ) { float d = ( sob - uOuro * 1.36 + .06 ) / .05; gEmi += vec3( 1., .62, .18 ) * exp( - d * d ) * 1.5; }
  gAlb = mix( mix( tinta, metal, mo * tem ), pin, j );
  gMet = mix( mo * tem, pm, j ); gRug = mix( mix( uJeito.x + ( gasto - .5 ) * .22, mix( .44, .27, clamp( uRar / 3., 0., 1. ) ) + ( gasto - .5 ) * .16, mo * tem ), prg, j );
  vec2 nx = mix( mr.xy, pr.xy, j ) * 2. - 1.; nx *= mix( 1.15, 1.25, j ); if ( folha > .01 ) { vec2 e = vec2( .004, 0. ), g = p * vec2( 17., 19. ); nx += vec2( fb( g + e.xy * 17. ) - fb( g - e.xy * 17. ), fb( g + e.yx * 17. ) - fb( g - e.yx * 17. ) ) * .9 * folha * j; }
  // ---- a folha escrita: a letra é cavada na placa
  if ( m.y > 1048. && m.y < 1340. && m.x > 60. && m.x < 940. ) {
    vec2 t = vec2( ( m.x - 60. ) / 880., 1. - ( m.y - 1048. ) / 292. * .6640625 ); vec2 et = vec2( 1. / 880., - .6640625 / 292. ); vec4 x = textureGrad( uTex, t, mx * et, my * et ); float a = x.a * uTemTex * ( 1. - uSom );
    if ( uPerto > .01 ) { vec2 e = vec2( 1.3 / 1024., 1.3 / 512. ); nx += vec2( texture2D( uTex, t + vec2( e.x, 0. ) ).a - texture2D( uTex, t - vec2( e.x, 0. ) ).a, texture2D( uTex, t + vec2( 0., e.y ) ).a - texture2D( uTex, t - vec2( 0., e.y ) ).a ) * .55 * uPerto; }
    gAlb = mix( gAlb, x.rgb, a ); gMet *= 1. - a; gRug = mix( gRug, .5, a );
  }
  // ---- na mão, a vizinha tapa o lado direito: o que importa vai grande, para a esquerda; o preço em chamas desce da medalha
  if ( uMao > .01 && m.x > 34. && ( m.y > 960. || m.x < 190. ) ) {
    vec2 b = vec2( abs( m.x - 500. ) - 438., abs( m.y - 1166. ) - 176. ); float d = max( b.x, b.y ), dc = 1e3, n = uMaoM.w; vec4 x = vec4( 0. );
    if ( n > .5 ) { vec2 k = vec2( m.x - 112., m.y - clamp( m.y, 372., 372. + ( n - 1. ) * 116. ) ); dc = length( k ) - 66.; }
    float dentro = smoothstep( 3., - 3., min( d, dc ) ) * uMao, aro = smoothstep( - 13., - 8., min( d, dc ) );
    vec2 q = vec2( - 1. );
    if ( d < 0. ) { if ( uMaoM.z > .5 ) { q = m.y < 1164. ? vec2( 160. + ( m.x - 88. ) / 1.12, 356. + ( m.y - 1002. ) / 1.12 ) : vec2( 400. + ( m.x - 90. ) / uMaoM.y, 428. + ( m.y - 1246. ) / uMaoM.y );
        if ( m.y < 1164. ? q.x < 160. || q.x > 164. + uMaoM.x || q.y < 354. || q.y > 500. : q.x < 400. || q.x > 890. || q.y < 354. || q.y > 510. ) q = vec2( - 1. ); }
      else { q = vec2( 160. + ( m.x - 90. ) / uMaoM.y, 428. + ( m.y - 1166. ) / uMaoM.y ); if ( q.x < 160. || q.x > 164. + uMaoM.x || q.y < 354. || q.y > 500. ) q = vec2( - 1. ); } }
    else if ( dc < 0. ) { float i = clamp( floor( ( m.y - 314. ) / 116. ), 0., n - 1. ); q = vec2( 958., 426. ) + ( m - vec2( 112., 372. + i * 116. ) ) * 1.08; if ( q.x < 894. || q.y < 360. || q.y > 494. ) q = vec2( - 1. ); }
    float s = d < 0. ? ( uMaoM.z > .5 && m.y < 1164. ? 1. / 1.12 : 1. / uMaoM.y ) : 1.08; vec2 gx = mx * s / vec2( 1024., - 512. ), gy = my * s / vec2( 1024., - 512. );
    if ( q.x > 0. ) x = textureGrad( uTex, vec2( q.x / 1024., 1. - q.y / 512. ), gx, gy ); x.a *= uTemTex;
    vec3 fundo = uCampo * .16 * ( .8 + .4 * gasto ) + vec3( .012, .008, .005 ), bd = tem > .5 ? uMetal * .9 : vec3( .50, .36, .17 );
    gAlb = mix( gAlb, mix( mix( fundo, bd, aro ), x.rgb, x.a ), dentro ); gMet = mix( gMet, aro * .8, dentro ); gRug = mix( gRug, mix( .7, .36, aro ), dentro ); nx = mix( nx, vec2( 0. ), dentro ); gEmi += x.rgb * x.a * dentro * .10;
  }
  // ---- o sinal do tipo: um botão redondo no canto
  vec2 bt = ( m - vec2( 885., 115. ) ) / 46.; float bd = length( bt );
  if ( bd < 1.3 && uSom < .5 ) {
    float dentro = smoothstep( 1.02, .96, bd ), aro = smoothstep( .74, .80, bd ) * dentro; gAlb *= mix( 1., .45, smoothstep( 1.3, 1., bd ) );
    vec2 t = vec2( ( 14. + ( bt.x * .72 + .5 ) * 132. ) / 1024., 1. - ( 352. + ( bt.y * .72 + .5 ) * 132. ) / 512. ); float ic = abs( bt.x ) < .69 && abs( bt.y ) < .69 ? textureGrad( uTex, t, mx * vec2( .72 * 132. / 46. / 1024., - .72 * 132. / 46. / 512. ), my * vec2( .72 * 132. / 46. / 1024., - .72 * 132. / 46. / 512. ) ).a * uTemTex : 0.;
    vec3 mt = tem > .5 ? uMetal : vec3( .42, .33, .22 ); vec3 c = mix( mix( uCampo * .55, mt, aro ), vec3( .98, .82, .52 ), ic );
    gAlb = mix( gAlb, c, dentro ); gMet = mix( gMet, aro * ( 1. - ic ) * max( tem, .35 ), dentro ); gRug = mix( gRug, .36, dentro );
    vec2 bn = vec2( bt.x, - bt.y ) / max( bd, .001 ) * ( smoothstep( .86, 1., bd ) - smoothstep( .86, .72, bd ) * smoothstep( .6, .74, bd ) ) * .75; nx = mix( nx, bn, dentro );
  }
  // ---- a pedra da raridade
  vec2 gt = ( m - vec2( 500., 1368. ) ) / 24.; float gd = length( gt );
  if ( gd < 1.4 ) {
    float d = smoothstep( 1.04, .96, gd ), aro = smoothstep( 1.4, 1.32, gd ) * ( 1. - d ); vec3 mt = tem > .5 ? uMetal : vec3( .30, .23, .15 );
    gAlb = mix( gAlb, mt, aro ); gMet = mix( gMet, .9 * tem, aro ); gAlb = mix( gAlb, uPedra * ( .55 + .6 * smoothstep( .8, - .6, gt.y + gt.x * .4 ) ), d ); gMet *= 1. - d; gRug = mix( mix( gRug, .34, aro ), .07, d );
    nx = mix( nx, vec2( gt.x, - gt.y ) * .72, d ); nx = mix( nx, - vec2( gt.x, - gt.y ) / gd * .5 * ( gd - 1.2 ) * 5., aro );
    gEmi += uPedra * d * ( .22 + .9 * smoothstep( 2.5, 3.5, uRar ) * ( .7 + .3 * sin( uT * 1.7 + uFase * 9. ) ) ) * smoothstep( 1., .1, gd ) * ( 1. - uSom );
  }
  // a sombra que a moeda da força deita na moldura
  gAlb *= 1. - .62 * smoothstep( 134., 96., length( m - vec2( 133., 147. ) - uMao * 24. ) / ( 1. + .36 * uMao ) ) * ( 1. - uSom );
  // as quinas gastas
  float bx = min( min( m.x, 1000. - m.x ), min( m.y, 1400. - m.y ) ), g2 = smoothstep( 22., 12., bx + ( gasto - .35 ) * 26. ); gAlb = mix( gAlb, uLadoC * 1.15, g2 * .75 ); gMet *= 1. - g2 * .8; gRug = mix( gRug, .75, g2 );
  // ---- o brilho que corre no ouro: devagar, um por vez
  if ( uRar > 2.5 || uOuro > .5 ) {
    float s = uv.x * .8 + uv.y * .9 + ( gasto - .5 ) * .05, q = fract( uT * .085 + uFase ) * 3.6 - .8, w = ( s - q ) * 9., b = exp( - w * w );
    gEmi += ( gAlb * vec3( 1., .86, .62 ) * 1.5 + vec3( .10, .055, .012 ) ) * b * gMet * ( 1. - uSom );
  }
  if ( folha > .01 ) {
    vec3 H = normalize( luzTg() + V ); vec2 k = p * vec2( 84., 94. ), id = floor( k ), r = h22( id ); float d = length( fract( k ) - .5 - ( r - .5 ) * .7 );
    float a = fract( r.x * 5.3 + dot( H.xy * 5.5 + V.xy * 4., vec2( cos( r.y * 6.28 ), sin( r.y * 6.28 ) ) ) ); gEmi += gAlb * vec3( 1., .82, .58 ) * folha * .16; gEmi += vec3( 1., .70, .26 ) * folha * smoothstep( .93, 1., a ) * smoothstep( .20, .0, d ) * 2.6 * step( .72, r.y );
  }
  // ---- a única tem luz própria: a janela transborda e um pó de luz sobe nela
  if ( uRar > 3.5 ) {
    float e = max( abs( p.x - .5 ) * .88, abs( p.y - .5 ) * .99 ), pulso = .75 + .25 * sin( uT * 1.1 + uFase * 7. ); float fora = 1. - smoothstep( 1.4, 1., bd ); gEmi += j * fora * vec3( 1., .42, .07 ) * pow( smoothstep( .34, .50, e ), 2.6 ) * .20 * pulso * ( 1. - uSom );
    for ( int i = 0; i < 2; i ++ ) {
      float f = float( i ); vec2 k = p * ( 7. + f * 5. ) + V.xy * ( .9 + f * .8 ) + vec2( sin( uT * .3 + f ) * .3, - uT * ( .16 + f * .09 ) ), id = floor( k ), r = h22( id + f * 17. ); vec2 c = .5 + ( r - .5 ) * .7;
      gEmi += j * vec3( 1., .62, .18 ) * smoothstep( .06, 0., length( fract( k ) - c ) ) * step( .74, r.x ) * ( .5 + .5 * sin( uT * ( 1. + r.y * 2. ) + r.x * 40. ) ) * 1.5 * fora * ( 1. - uSom );
    }
  }
  // ---- acesa: as brasas respiram nos sulcos e a luz delas entra na pintura
  if ( uAcesa > .01 ) {
    float n = fb( uv * vec2( 7., 9.8 ) + vec2( 0., - uT * .55 ) ), sopro = .8 + .2 * sin( uT * 2.3 + uFase * 5. ), fio = clamp( j * ( 1. - j ) * 4., 0., 1. );
    gEmi += rampaFogo( ( .22 + n * n * 2.6 ) * max( mm.g, fio * .55 ) * sopro ) * uAcesa * .55;
    float e = max( abs( uv.x - .5 ), abs( uv.y - .5 ) * 1.4 - .2 ); gEmi += gAlb * vec3( 1., .36, .08 ) * smoothstep( .16, .5, e ) * ( .8 + n ) * uAcesa * .55 * sopro;
  }
  // ---- quem falta no Álbum: só o vulto
  if ( uSom > .01 ) {
    float v = smoothstep( .13, .26, alt ); vec3 c = mix( vec3( .012, .009, .007 ), uCampo * .10 + vec3( .02, .016, .012 ), v ); gAlb = mix( gAlb, mix( vec3( luz3( mol ) ) * .16, c, j ), uSom ); gMet *= 1. - uSom; gRug = mix( gRug, .8, uSom ); nx *= 1. - uSom * .6 * j;
  }
  gNor = vec3( nx, 0. );
}
void costas( vec2 uv ) {
  uv.x = 1. - uv.x; vec3 c = texture2D( uVer, uv ).rgb, r = texture2D( uVerR, uv ).rgb; float g = smoothstep( .3, .7, r.b ), n = fb( uv * vec2( 19., 27. ) + uFase );
  gAlb = c * ( .86 + .28 * n ); gMet = g; gRug = mix( uJeito.x, .34, g ) + ( n - .5 ) * .2; gNor = vec3( ( r.xy * 2. - 1. ) * 1.15, 0. );
  vec2 m = uv * vec2( 1000., 1400. ); float bx = min( min( m.x, 1000. - m.x ), min( m.y, 1400. - m.y ) ), g2 = smoothstep( 22., 12., bx + ( n - .35 ) * 26. ); gAlb = mix( gAlb, uLadoC * 1.1, g2 * .75 ); gMet *= 1. - g2 * .8;
  if ( uAcesa > .01 ) gEmi += rampaFogo( g * ( .2 + 2. * pow( fb( uv * 9. - vec2( 0., uT * .5 ) ), 2. ) ) ) * uAcesa * .8;
}
void beira( vec3 o, float quebrado ) {
  vec2 k = abs( o.x ) > .485 ? o.yz : o.xz; float veio = uJeito.z, n = mix( fb( k * vec2( 34., 60. ) ), fb( k * vec2( 5., 150. ) ), veio ), n2 = vn( k * vec2( 90., 120. ) );
  gAlb = uLadoC * ( .62 + .62 * n ) * ( 1. - .25 * n2 ) * mix( 1., 1.22, quebrado ); gMet = 0.; gRug = .72 + .2 * n2 - uJeito.w * .5; gNor = vec3( n - .5, n2 - .5, 0. ) * mix( .35, .9, quebrado );
  if ( uJeito.w > .5 ) gEmi += vec3( 1., .5, .14 ) * .10 * ( 1. - quebrado );
  if ( uAcesa > .01 ) gEmi += rampaFogo( ( .3 + 1.7 * n * n + .5 * sin( uT * 2.1 + o.x * 5. + o.y * 4. ) * n ) * exp( - o.z * o.z * 2500. ) ) * uAcesa * 1.2;
}
void compoe() {
  gEmi = vec3( 0. ); gNor = vec3( 0. ); gApaga = 1.;
  if ( vLado < .5 ) frente( vTab ); else if ( vLado < 1.5 ) costas( vTab ); else beira( vPo, vLado > 2.5 ? 1. : 0. );
  if ( uRacha > .001 && vLado < 1.5 ) {
    vec2 u = vTab; vec3 r = texture2D( uRac, u ).rgb; float d = length( ( u - uImp ) * vec2( 1., 1.4 ) ) + ( vn( u * 14. ) - .5 ) * .22, a = smoothstep( uRacha * 1.32 + .03, uRacha * 1.32 - .16, d );
    float c = smoothstep( .62 - .42 * uRacha, .86 - .3 * uRacha, r.r ) * a, l = r.g * 4. * a * step( .42, vn( u * 46. ) ) * uRacha; gAlb = mix( gAlb, uLadoC * 1.2, clamp( l, 0., .8 ) ); gMet *= 1. - clamp( c + l, 0., 1. ); gAlb *= 1. - c * .96; gEmi *= 1. - c; gRug = mix( gRug, .9, c );
    gEmi += rampaFogo( .9 ) * c * uAcesa * .6;
  }
  if ( uBrilho > .001 ) { float b = max( abs( vPo.x ) - .5, abs( vPo.y ) - .7 ); gEmi += uBriC * uBrilho * ( smoothstep( - .07, 0., b ) * .9 + ( vLado > 1.5 ? .5 : 0. ) ); }
  float dis = uDiss;
#ifdef CACOS
  dis = uPoC[ int( vCaco + .5 ) ];
#endif
  if ( dis > .001 ) {
    float n = smoothstep( .22, .78, fb( vPo.xy * 5. + vPo.z * 9. + uFase ) ) * .86 + vn( vPo.xy * 60. ) * .14, k = dis * 1.2 - .06; if ( n < k ) discard;
#ifdef CACOS
    gAlb = mix( gAlb, uLadoC * .8, smoothstep( k + .22, k, n ) ); gMet *= smoothstep( k, k + .2, n );
#else
    gAlb *= .15 + .85 * smoothstep( k, k + .16, n ); gEmi *= smoothstep( k, k + .16, n ); gEmi += rampaFogo( 1.05 * smoothstep( k + .09, k, n ) );
#endif
  }
}
`;
  const NORMAL_F = `
#include <normal_fragment_maps>
{ vec3 Nf = normalize( cross( vTg, vBt ) ); if ( vLado > .5 ) Nf = vLado < 1.5 ? Nf : normal; vec2 q = clamp( gNor.xy, - .92, .92 ); float qz = sqrt( max( .06, 1. - dot( q, q ) ) );
  if ( vLado < 1.5 ) normal = normalize( normalize( vTg ) * q.x + normalize( vBt ) * q.y + Nf * qz ); else normal = normalize( normal + ( normalize( vTg ) * q.x + normalize( vBt ) * q.y ) * .5 ); }
`;
  // o que reflete a chama em cheio chega ao branco sem perder o ouro: aperta o excesso guardando a cor
  const MACIO = 'outgoingLight -= totalSpecular * ( 1. - metalnessFactor ) * .62;\nvec3 semLuz = outgoingLight - totalEmissiveRadiance; float mx = max( semLuz.r, max( semLuz.g, semLuz.b ) ); outgoingLight = semLuz * ( mx > .55 ? ( .55 + ( 1. - exp( - ( mx - .55 ) * .55 ) ) * 1.0 ) / mx : 1. ) + totalEmissiveRadiance;\n';
  const LER = k => `#include <lights_fragment_begin>
{ IncidentLight li; li.direction = normalize( vec3( - .42, .62, .66 ) ); vec3 nf = normalize( cross( vTg, vBt ) ), lc = li.direction;
#if NUM_SPOT_LIGHTS > 0
  lc = normalize( spotLights[ 0 ].position + vViewPosition );
#endif
  li.color = vec3( 1., .85, .66 ) * ( 1. - .55 * metalnessFactor ) * ${ k } * ( 1. - .86 * smoothstep( .1, .85, dot( nf, lc ) ) ) * ( 1. - uSom * .5 ); li.visible = true; RE_Direct( li, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); }
`;
  Pl.fragPars = FRAG_PARS;
  const JEITO = { romano: [.40, .46, 0, 0], grego: [.44, .40, 0, 0], egipcio: [.55, .58, .8, 0], nordico: [.64, .62, 1, 0], asteca: [.74, .66, 0, 0], classico: [.62, .50, 0, 0],
    formigas: [.16, .22, 0, 1] };   // a aspereza da moldura, a da pintura, o veio, o vidro
  const PEDRA = ['#8a7a62', '#2f9a5c', '#2b62d8', '#e0483a', '#a86bff'];
  const cor = c => new THREE.Color(c);

  Pl.pobre = () => !!(T.Cena && T.Cena.renderer && T.Cena.qualidade === 0);
  // o material de uma tabuleta: os seus uniformes são só dela; o programa é um só para todas
  Pl.nova = function (povo, cacos) {
    const q = Tb.cor(povo), j = JEITO[povo] || JEITO.romano, c = cor(q.campo), t = cor(q.tabua), b = x => Math.round(x * 255), sr = x => { const y = x.clone().convertLinearToSRGB(); return [b(y.r), b(y.g), b(y.b)]; };
    const u = {
      uMol: { value: Pl.liso('t' + povo, ...sr(t), true) }, uMolR: { value: Pl.liso('n', 128, 128, 0) }, uMolM: { value: Pl.liso('m', 0, 0, 0) }, uPin: { value: Pl.liso('c' + povo, ...sr(c), true) },
        uPinR: { value: Pl.liso('n', 128, 128, 0) }, uPinZ: { value: Pl.liso('z', 26, 26, 26) },
      uTex: { value: Pl.liso('m', 0, 0, 0) }, uVer: { value: Pl.liso('c' + povo, ...sr(c), true) }, uVerR: { value: Pl.liso('n', 128, 128, 0) }, uRac: { value: Pl.liso('m', 0, 0, 0) },
      uMetal: { value: cor('#d9b25c') }, uPedra: { value: cor(PEDRA[0]) }, uLadoC: { value: cor(q.lado) }, uCampo: { value: c }, uBriC: { value: cor('#ffd58a') }, uJeito: { value: new THREE.Vector4(...j) },
      uRar: { value: 0 }, uOuro: { value: 0 }, uAcesa: { value: 0 }, uBrilho: { value: 0 }, uPerto: { value: 0 }, uRacha: { value: 0 }, uDiss: { value: 0 }, uEsc: { value: 0 }, uSom: { value: 0 }, uDoura: { value: 0 }, uMao: { value: 0 }, uMaoM: { value: new THREE.Vector4() }, uT: Pl.tempo,
        uFase: { value: 0 }, uTemTex: { value: 0 }, uImp: { value: new THREE.Vector2(.5, .5) },
    };
    if (cacos) { u.uCq = { value: [] }; u.uCp = { value: [] }; u.uPoC = { value: new Array(24).fill(0) }; for (let i = 0; i < 24; i++) { u.uCq.value.push(new THREE.Vector4(0, 0, 0, 1));
      u.uCp.value.push(new THREE.Vector4(0, 0, 0, 1)); } }
    return u;
  };
  Pl.poeRaridade = function (u, rar, ouro) { const n = { comum: 0, incomum: 1, rara: 2, lendaria: 3, unica: 4 }[rar] || 0; u.uRar.value = ouro ? Math.max(n, 3) : n; u.uOuro.value = ouro ? 1 : 0;
    u.uMetal.value.set(ouro ? Tb.RARO.unica : Tb.RARO[rar] || Tb.RARO.comum); u.uPedra.value.set(PEDRA[n]); };
  Pl.material = function (u, cacos) {
    const m = new THREE.MeshStandardMaterial({ roughness: .5, metalness: 0 }); m.defines = Object.assign({}, m.defines, cacos ? { CACOS: 1 } : {}); m.shadowSide = THREE.FrontSide; if (Pl.pobre()) m.defines.POBRE = 1;
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + VERT_PARS).replace('#include <beginnormal_vertex>', NORMAL_V).replace('#include <begin_vertex>', BEGIN_V);
      s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_pars_fragment>', '#include <lights_physical_pars_fragment>\n' + FRAG_PARS)
        .replace('#include <map_fragment>', 'compoe();\ndiffuseColor.rgb = gAlb * mix( vec3( 1. ), clamp( gAlb * 1.35 + .42, 0., 1.12 ), .8 );\n').replace('#include <roughnessmap_fragment>',
          'float roughnessFactor = clamp( gRug, .05, 1. );\n').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = clamp( gMet, 0., 1. );\n')
        .replace('#include <normal_fragment_maps>', NORMAL_F).replace('#include <lights_fragment_begin>', LER('3.7')).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += gEmi;\n')
        .replace('#include <opaque_fragment>', MACIO + 'outgoingLight = mix( outgoingLight, vec3( luz3( outgoingLight ) ) * vec3( .34, .30, .27 ), uEsc * .82 );\n#include <opaque_fragment>');
    };
    m.customProgramCacheKey = () => 'tabuleta' + (cacos ? 1 : 0) + (m.defines.POBRE || 0); return m;
  };
  // quem faz a sombra dos cacos (e do que se desfaz)
  Pl.fundo = function (u) {
    const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking });
    m.onBeforeCompile = s => { Object.assign(s.uniforms, { uCq: u.uCq, uCp: u.uCp, uPoC: u.uPoC });
      s.vertexShader = s.vertexShader.replace('#include <common>',
        '#include <common>\nattribute float caco;\nuniform vec4 uCq[ 24 ];\nuniform vec4 uCp[ 24 ];\nuniform float uPoC[ 24 ];\nvec3 giraQ( vec4 q, vec3 v ) { return v + 2. * cross( q.xyz, cross( q.xyz, v ) + q.w * v ); }\n').replace('#include <begin_vertex>', 'int iC = int( caco + .5 );\nvec3 transformed = giraQ( uCq[ iC ], position * uCp[ iC ].w * ( 1. - smoothstep( .25, .8, uPoC[ iC ] ) ) ) + uCp[ iC ].xyz;\n'); };
    m.customProgramCacheKey = () => 'tabuleta-sombra'; return m;
  };

  // ------------------------------ a moeda da força ------------------------------
  Pl.moeda = function (u) {
    const m = new THREE.MeshStandardMaterial({ roughness: .4, metalness: 0, side: THREE.FrontSide });
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, u);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float lado;\nvarying vec2 vTab;\nvarying float vLado;\nvarying vec3 vTg;\nvarying vec3 vBt;\n').replace(
        '#include <begin_vertex>', '#include <begin_vertex>\nvTab = uv; vLado = lado; vTg = normalMatrix * vec3( normal.z < - .5 ? - 1. : 1., 0., 0. ); vBt = normalMatrix * vec3( 0., 1., 0. );\n');
      s.fragmentShader = s.fragmentShader.replace('#include <common>',
        '#include <common>\nvarying vec2 vTab;\nvarying float vLado;\nvarying vec3 vTg;\nvarying vec3 vBt;\nuniform sampler2D uMed, uMedR, uNum;\nuniform vec3 uCorN, uMetal, uBeiraN;\nuniform float uRar, uAcesa, uEsc, uSom, uPulso;\n')
        .replace('#include <map_fragment>', `vec4 me = texture2D( uMed, vTab ); vec3 mr = texture2D( uMedR, vTab ).rgb; if ( vLado < 1. && me.a < .5 ) discard;
vec2 nu = texture2D( uNum, ( vTab - .5 ) * 1.62 + .5 ).rg; float ou = smoothstep( .3, .7, mr.b ), tr = smoothstep( .35, .62, nu.r ), be = smoothstep( .28, .6, nu.g );
vec2 sm = texture2D( uNum, ( vTab - .5 + vec2( - .018, .024 ) ) * 1.62 + .5 ).rg;
vec3 mc = me.rgb; float l = dot( mc, vec3( .3, .59, .11 ) ); if ( uRar > .5 ) mc = mix( mc, uMetal * ( .3 + 1.05 * pow( l, .6 ) ), ou ); 
mc *= 1. - .45 * smoothstep( .3, .6, max( sm.r, sm.g ) );
mc = mix( mc, uBeiraN, be * .94 ); mc = mix( mc, uCorN, tr );
if ( vLado > 1. ) mc = ( uRar > .5 ? uMetal : vec3( .45, .36, .24 ) ) * .8;
diffuseColor.rgb = mc;
`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( mix( .55, .3, ou ), .42, max( tr, be ) );\n').replace('#include <metalnessmap_fragment>',
          'float metalnessFactor = vLado > 1. ? .85 : ou * ( 1. - max( tr, be ) ) * mix( .5, 1., step( .5, uRar ) );\n')
        .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif ( vLado < 1. ) { vec2 q = clamp( ( mr.xy * 2. - 1. ) * 1.2 * ( 1. - max( tr, be ) ), - .9, .9 ); normal = normalize( normalize( vTg ) * q.x + normalize( vBt ) * q.y + normal * sqrt( 1. - dot( q, q ) * .9 ) ); }\n')
        .replace('#include <lights_fragment_begin>', LER('3.2'))
        .replace('#include <emissivemap_fragment>', 'if ( vLado < 1. ) totalEmissiveRadiance += uCorN * tr * ( .32 + uPulso * 2.6 ) + vec3( 1., .4, .08 ) * uAcesa * ou * .25 + uCorN * uPulso * .35 * ( 1. - be );\n')
        .replace('#include <opaque_fragment>', MACIO + 'outgoingLight = mix( outgoingLight, vec3( dot( outgoingLight, vec3( .3, .59, .11 ) ) ) * .3, uEsc * .82 );\n#include <opaque_fragment>');
    };
    m.customProgramCacheKey = () => 'moeda'; return m;
  };

  // ------------------------------ o halo: a luz (e o fogo) que passa da beira ------------------------------
  Pl.halo = function (u) {
    return new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: 'varying vec2 vH;\nvarying vec2 vP;\nvoid main() { vH = uv; vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1. ); }',
      fragmentShader: `varying vec2 vH;
varying vec2 vP;
uniform float uAcesa, uBrilho, uT, uFase, uEsc;
uniform vec3 uBriC;
float h21( vec2 p ) { p = fract( p * vec2( 123.34, 345.45 ) ); p += dot( p, p + 34.345 ); return fract( p.x * p.y ); }
float vn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( h21( i ), h21( i + vec2( 1., 0. ) ), f.x ), mix( h21( i + vec2( 0., 1. ) ), h21( i + vec2( 1., 1. ) ), f.x ), f.y ); }
void main() {
  float y = max( vH.y, 0. ), d = 1. - y, macio = smoothstep( - .25, 0., vH.y );
  vec3 c = uBriC * uBrilho * ( d * d * d * .42 + exp( - y * 24. ) * .6 );
  vec2 q = vP * 11. + vec2( sin( uT * 1.3 + vP.y * 5. ) * .5, - uT * 3.2 ); float n = vn( q ) * .62 + vn( q * 2.1 + vec2( 3., - uT * 2. ) ) * .38, f = smoothstep( y * 1.15, y * 1.15 + .42, n * ( 1. - y * .35 ) ) * d;
  c += ( vec3( 1., .22, .02 ) * f * 1.15 + vec3( 1., .50, .10 ) * f * f * f * 1.5 + vec3( 1., .26, .04 ) * d * d * .16 ) * uAcesa * .48;
  c *= macio * ( 1. - uEsc );
#ifdef TONE_MAPPING
  c = 1. - exp( - c * .9 );
#endif
  gl_FragColor = vec4( c, 1. );
}` });
  };
})(window.T = window.T || {});
