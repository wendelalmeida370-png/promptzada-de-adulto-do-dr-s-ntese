'use strict';
// ============================================================
//  cena-lugar: a mesa de cada povo e o salão atrás dela. O tampo e o que o
//  cobre são a arte dos palácios dele (oficina/mesa.py assa); as peças em
//  volta (as lamparinas, a taça, as moedas, o altar) são torneadas aqui.
//   Lg.poe(povo) · Lg.brasas(k) · Lg.topo (a altura do prato do altar) · Lg.chama({ alto, cor, luz })
//   T.Cena.altar (o grupo do altar) · T.Cena.fachos: onde ardem as chamas da mesa (Vector3), para as faíscas
// ============================================================
(function (T) {
  const Ce = T.Cena, Lg = Ce.Lugar = {}, V = (x, y, z) => new THREE.Vector3(x, y, z), raiz = () => T.RAIZ || ''; let palco, G = null, povo = null, vez = 0, brasa = .32, brasaA = .32;
  Lg.topo = .085; Ce.fachos = [];
  // a cor da chama que manda, a do ar, quanto o quarto reflete, a sala atrás; e do que são as coisas da mesa
  const POVO = {
    romano: { luz: '#ffc78a', ar: '#2b160c', env: .60, fundo: .95, chao: 3, exp: 1.0, tampo: 1.5, liso: .42, tap: ['q', 3.1], beira: '#3b2a1c',
      lampada: ['bronze', [[0, 0], [.25, 0], [.25, .03], [.20, .05], [.09, .08], [.05, .14], [.045, .34], [.07, .37], [.045, .40], [.04, .62], [.06, .66], [.17, .72], [.235, .80], [.245, .83], [.21, .82],
        [.12, .76], [0, .75]], .86, .30], taca: ['prata', [[0, 0], [.13, 0], [.13, .015], [.05, .05], [.03, .10], [.045, .14], [.03, .18], [.09, .24], [.155, .32], [.165, .44], [.172, .45], [.155, .44], [.145, .33],
          [0, .27]], .40, '#3c0510'], pedra: '#b9aa94', metal: '#c9984c' },
    grego: { luz: '#ffd29c', ar: '#1b1512', env: .58, fundo: .95, exp: 1.04, tinta: '#e6eeff', tampo: 2.3, liso: .8, tap: ['q', 3.1], beira: '#8d8478',
      lampada: ['barro', [[0, 0], [.21, 0], [.22, .03], [.10, .08], [.065, .16], [.06, .38], [.10, .42], [.06, .46], [.07, .54], [.20, .62], [.245, .70], [.23, .73], [.10, .69], [0, .68]], .76, .27],
        taca: ['figura', [[0, 0], [.12, 0], [.125, .02], [.04, .05], [.032, .14], [.10, .20], [.25, .27], [.275, .33], [.282, .335], [.262, .325], [.12, .235], [0, .22]], .265, '#2f0412'], pedra: '#c7bfb2',
          metal: '#c9a05a' },
    egipcio: { luz: '#ffc67c', ar: '#22170d', env: .62, fundo: .92, exp: .98, tinta: '#c4dcff', tampo: 1.35, liso: .8, tap: ['p', 2.25], beira: '#5c3b1a',
      lampada: ['alabastro', [[0, 0], [.20, 0], [.20, .03], [.08, .07], [.055, .14], [.06, .30], [.12, .42], [.20, .56], [.23, .72], [.255, .80], [.235, .80], [.20, .70], [.10, .62], [0, .60]], .74, .28],
        taca: ['faianca', [[0, 0], [.10, 0], [.10, .015], [.04, .05], [.035, .13], [.08, .20], [.135, .32], [.175, .44], [.165, .44], [.12, .32], [0, .24]], .38, '#3a1206'], pedra: '#c79d62', metal: '#dba83e' },
    nordico: { luz: '#ffb06a', ar: '#23130a', env: .55, fundo: .95, exp: 1.05, tampo: 1.35, liso: .4, tap: ['p', 2.25], beira: '#4a2c16',
      lampada: ['ferro', [[0, 0], [.23, 0], [.23, .025], [.06, .05], [.035, .10], [.04, .52], [.065, .55], [.10, .58], [.22, .64], [.265, .74], [.275, .76], [.245, .75], [.12, .67], [0, .66]], .74, .36],
        taca: ['madeira', [[0, 0], [.16, 0], [.165, .02], [.15, .12], [.155, .30], [.17, .40], [.172, .42], [.150, .42], [.14, .30], [0, .28]], .36, '#6b3a0c'], pedra: '#6e675d', metal: '#b98f4c' },
    asteca: { luz: '#ffbf78', ar: '#26120c', env: .56, fundo: .95, exp: 1.0, tampo: 1.25, liso: .55, tap: ['r', 3.2], beira: '#7a6a55',
      lampada: ['barrinho', [[0, .04], [.14, .02], [.20, .04], [.12, .10], [.08, .16], [.075, .28], [.14, .36], [.24, .42], [.285, .54], [.275, .60], [.295, .62], [.255, .61], [.22, .50], [0, .47]], .56, .34],
        taca: ['laca', [[0, 0], [.10, 0], [.10, .02], [.07, .05], [.12, .12], [.16, .24], [.158, .36], [.165, .38], [.145, .38], [.14, .24], [0, .18]], .33, '#2a0f06'], pedra: '#8b7a66', metal: '#d9a441' },
    classico: { luz: '#ffc988', ar: '#1f1614', env: .60, fundo: .95, exp: .96, tinta: '#dde9ff', tampo: 1.2, liso: .7, tap: ['q', 3.1], beira: '#8a7558',
      lampada: ['pedra', [[0, 0], [.23, 0], [.235, .03], [.13, .07], [.08, .14], [.085, .28], [.14, .32], [.08, .36], [.085, .46], [.19, .54], [.28, .60], [.29, .66], [.25, .66], [.12, .61], [0, .60]], .67, .30],
        taca: ['ouro', [[0, 0], [.09, 0], [.095, .02], [.06, .04], [.13, .10], [.165, .20], [.158, .30], [.18, .36], [.168, .36], [.145, .28], [0, .16]], .31, '#43060f'], pedra: '#b7a184', metal: '#d8a645' },
    formigas: { luz: '#ffb45a', ar: '#2c1705', env: .66, fundo: .17, chao: 1.6, exp: 1.0, tinta: '#e2cfc0', tampo: 1.7, liso: .4, tap: null, beira: '#3a220e',
      lampada: ['ambar', [[0, 0], [.10, .01], [.19, .06], [.25, .16], [.27, .27], [.235, .39], [.15, .47], [.06, .50], [0, .505]], 0, 0], taca: null, pedra: '#5b3a1b', metal: '#e8a13c' },
  };
  Lg.POVO = POVO;
  const MAT = { bronze: ['#a8703a', 1, .34], prata: ['#d8d6d0', 1, .24], ouro: ['#eab64e', 1, .24], ferro: ['#4a4540', .85, .52], barro: ['#a9562b', 0, .62], barrinho: ['#8e4a2a', 0, .74],
    figura: ['#1c1210', 0, .30], alabastro: ['#f0d6a4', 0, .38], faianca: ['#1f8a93', 0, .22], madeira: ['#6b4224', 0, .62], laca: ['#a52a1a', 0, .30], pedra: ['#a3957e', 0, .60], ambar: ['#d8730f', 0, .12] };

  // ------------------------------ os materiais ------------------------------
  const G3 = `float cr( vec2 p ) { p = fract( p * vec2( 123.34, 345.45 ) ); p += dot( p, p + 34.345 ); return fract( p.x * p.y ); }
float cn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3. - 2. * f ); return mix( mix( cr( i ), cr( i + vec2( 1., 0. ) ), f.x ), mix( cr( i + vec2( 0., 1. ) ), cr( i + vec2( 1., 1. ) ), f.x ), f.y ); }
float cb( vec2 p ) { return cn( p ) * .55 + cn( p * 2.1 + 3. ) * .29 + cn( p * 4.3 + 7. ) * .16; }
`;
  // o que está deitado na mesa: a figura, o relevo assado (declive em RG, aspereza em B) e o uso (as manchas, o gasto do meio)
  function chato(map, rel, o) {
    const m = new THREE.MeshStandardMaterial({ map, roughness: 1, metalness: 0, transparent: !!o.alfa, alphaTest: o.alfa ? .02 : 0, color: new THREE.Color(o.tinta || '#fff').multiplyScalar(o.k || 1) }),
      u = { uR: { value: rel }, uEixo: { value: new THREE.Vector2(Math.cos(o.gira || 0), Math.sin(o.gira || 0)) }, uL: { value: o.liso == null ? 1 : o.liso }, uF: { value: o.fundo || 1 },
        uGal: { value: o.galerias || 0 }, uT: Lg.uT, uAltar: { value: Lg.ondeAltar } };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vM;\n').replace('#include <project_vertex>',
      '#include <project_vertex>\nvM = ( modelMatrix * vec4( transformed, 1. ) ).xyz;\n');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vM;\nuniform sampler2D uR;\nuniform vec2 uEixo;\nuniform vec3 uAltar;\nuniform float uL, uF, uGal, uT;\n' + G3)
        .replace('#include <map_fragment>', `#include <map_fragment>
vec3 re = texture2D( uR, vMapUv ).rgb; float ma = cb( vM.xz * .55 ), mb = cb( vM.xz * 2.6 + 9. ); diffuseColor.rgb *= ( .70 + .52 * ma ) * ( .86 + .24 * mb );
float da = length( vM.xz - uAltar.xz ); diffuseColor.rgb *= 1. - .62 * uF * smoothstep( .86, .60, da );
`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp( mix( .92, re.b, uL ) * ( .72 + .55 * mb ), .12, 1. );\n')
        .replace('#include <emissivemap_fragment>', `if ( uGal > 0. ) { vec2 g = vM.xz * .9 + vec2( cb( vM.xz * .8 ), cb( vM.xz * .8 + 7. ) ) * 1.6; float v = abs( cn( g ) - .5 ), tu = smoothstep( .060, .018, v ), bo = smoothstep( .10, .055, v ) - tu, pu = .65 + .35 * cn( vM.xz * 1.2 - uT * .25 );
diffuseColor.rgb *= ( 1. - .75 * tu ) * ( 1. + .35 * bo ); totalEmissiveRadiance += uGal * vec3( 1., .28, .03 ) * tu * pu * ( .30 + .5 * smoothstep( .030, .0, v ) ) * smoothstep( .80, 1.1, da ); }
`)
        .replace('#include <normal_fragment_maps>', 'vec2 q = ( re.rg * 2. - 1. ) * 1.4; vec3 tX = mat3( viewMatrix ) * vec3( uEixo.x, 0., - uEixo.y ), tY = mat3( viewMatrix ) * vec3( - uEixo.y, 0., - uEixo.x ); normal = normalize( tX * q.x + tY * q.y + normal );\n'); };
    m.customProgramCacheKey = () => 'chato'; return m;
  }
  // as peças torneadas e a beira: a cor, com a pátina que se junta onde a mão não limpa
  function peca(cor, metal, asp, o) {
    o = o || {}; const m = new THREE.MeshStandardMaterial({ color: cor, metalness: metal, roughness: asp, side: o.dois ? THREE.DoubleSide : THREE.FrontSide }),
      u = { uGr: { value: o.grao || 1 }, uDentro: { value: new THREE.Color(o.dentro || '#000').multiplyScalar(o.dentroK || 0) }, uK: Lg.uBrasa, uFx: { value: o.faixas || 0 },
        uFc: { value: new THREE.Color(o.faixa || cor) }, uT: Lg.uT };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;\n').replace('#include <begin_vertex>',
      '#include <begin_vertex>\nvO = position;\n');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;\nuniform float uGr, uFx, uT;\nuniform vec3 uDentro, uFc;\n' + G3).replace('#include <map_fragment>',
        `float an = atan( vO.z, vO.x ); vec2 gp = vec2( an * 3., vO.y * 14. ) * uGr; if ( uGr > 1.5 ) gp = vO.xz * uGr * 2. + vO.y * 9.; float g1 = cb( gp ), g2 = cb( gp * 5. + 3. );
if ( uFx > .5 ) { float y = vO.y * uFx, f = fract( y ), z = abs( fract( an * 3.1831 + floor( y ) * .5 ) - .5 ) * 2.; diffuseColor.rgb = mix( diffuseColor.rgb, uFc, step( .86, f ) + step( .30, f ) * step( f, .72 ) * step( z, ( f - .30 ) * 2.3 ) * step( .5, fract( floor( y ) * .5 + .25 ) ) ); }
diffuseColor.rgb *= ( .55 + .75 * g1 ) * ( .80 + .36 * g2 );
`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp( roughness + ( g1 - .5 ) * .35 + ( g2 - .5 ) * .2, .08, 1. );\n').replace('#include <emissivemap_fragment>',
  'totalEmissiveRadiance += uDentro * smoothstep( .1, .8, vO.y ) * ( .7 + .3 * g1 ) * ( .92 + .08 * sin( uT * 7. + vO.y * 3. ) );\n'); };
    m.customProgramCacheKey = () => 'peca'; return m;
  }

  // ------------------------------ as chamas ------------------------------
  Lg.uT = { value: 0 }; Lg.uBrasa = { value: .32 };
  const CHAMA_V = `attribute vec3 centro;
attribute vec4 jeito;
varying vec2 vC;
varying vec4 vJ;
void main() {
  vC = position.xy; vJ = jeito; vec3 c = ( modelMatrix * vec4( centro, 1. ) ).xyz, o = cameraPosition - c; float e = length( modelMatrix[ 0 ].xyz ); vec3 d = normalize( cross( vec3( 0., 1., 0. ), o ) ), n = normalize( o ), s = normalize( mix( vec3( 0., 1., 0. ), cross( n, d ), .62 ) );
  vec3 p = c + ( d * position.x * jeito.y * 1.35 + s * ( position.y * 1.5 - .18 ) * jeito.x ) * e + n * .02; gl_Position = projectionMatrix * viewMatrix * vec4( p, 1. );
}`;
  const CHAMA_F = `varying vec2 vC;
varying vec4 vJ;
uniform float uT;
uniform vec3 uCor;
uniform float uForca;
` + G3 + `void main() {
  float y = vC.y * 1.5 - .18, t = uT * ( 1. + vJ.w * .25 ) + vJ.z * 40., alto = .80 + .20 * cn( vec2( t * 2.6, vJ.z * 9. ) ) , yy = y / alto;
  float bal = ( cn( vec2( t * 1.7, 3. + vJ.z * 5. ) ) - .5 ) * .62 * max( y, 0. ) + ( cn( vec2( y * 3.2 - t * 3.6, vJ.z * 7. ) ) - .5 ) * .34 * smoothstep( .1, 1., y );
  float larg = yy < 0. ? sqrt( max( 0., 1. - yy * yy * 36. ) ) * .40 : mix( .40, 0., pow( clamp( yy, 0., 1. ), 1.5 ) ) + .11 * sin( clamp( yy, 0., 1. ) * 3.14 );
  float x = abs( vC.x * 1.35 + bal ), d = x / max( larg, .001 ), corpo = smoothstep( 1., .55, d ) * smoothstep( 1.02, .82, yy ), miolo = smoothstep( .75, .05, d + yy * .55 );
  vec3 c = mix( uCor * vec3( 1., .42, .10 ), uCor * vec3( 1., .78, .36 ), smoothstep( .95, .2, d ) ); c = mix( c, vec3( 1., .93, .74 ), miolo );
  c = mix( c, vec3( .10, .22, .8 ), smoothstep( .16, - .10, yy ) * .85 * ( 1. - miolo * .6 ) ); float f = corpo * ( 1.1 + 1.7 * miolo ) * ( 1. - smoothstep( .1, - .14, yy ) * .75 );
  vec2 q = vec2( vC.x * 1.35, y - .36 ); float h = exp( - dot( q, q ) * 5.5 ) * smoothstep( 1.3, .7, max( abs( vC.x ) * 1.32, abs( y - .5 ) * 1.55 ) ); c = c * f + uCor * vec3( 1., .45, .14 ) * h * .20; c *= uForca;
#ifdef TONE_MAPPING
  c = min( c, vec3( 1.6 ) );
#endif
  gl_FragColor = vec4( c, 1. );
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`;
  const mChama = () => new THREE.ShaderMaterial({ vertexShader: CHAMA_V, fragmentShader: CHAMA_F, uniforms: { uT: Lg.uT, uCor: { value: new THREE.Color(1, .92, .8) }, uForca: { value: 1 } }, transparent: true,
    depthWrite: false, blending: THREE.AdditiveBlending });
  function gChamas(l) {                                      // l: [{ p, alto, larg }]
    const g = new THREE.BufferGeometry(), P = [], C = [], J = [], I = [];
      l.forEach((c, i) => { for (const [x, y] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { P.push(x, y, 0); C.push(c.p.x, c.p.y, c.p.z); J.push(c.alto, c.larg || c.alto * .5, (i * .377 + .13) % 1, (i * .71) % 1);
        } const b = i * 4; I.push(b, b + 1, b + 2, b, b + 2, b + 3); });
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('centro', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('jeito', new THREE.Float32BufferAttribute(J, 4));
      g.setIndex(I); return g;
  }
  const quieta = o => { o.userData.semToque = true; o.raycast = () => { }; o.frustumCulled = false; return o; };
  Lg.chama = function (o) {
    const alto = o.alto || .4, g = gChamas([{ p: V(0, 0, 0), alto, larg: alto * .5 }]), m = mChama(), h = quieta(new THREE.Mesh(g, m)), obj = new THREE.Group(); if (o.cor) m.uniforms.uCor.value.set(o.cor);
      h.renderOrder = 4; obj.add(h); let l = null; if (o.luz) { l = new THREE.PointLight(o.cor || 0xffa04c, 0, 6, 2); l.position.y = alto * .5; obj.add(l); }
    let f = 1; const tira = Ce.cadaQuadro((dt, t) => { if (l) l.intensity = o.luz * f * (.86 + .14 * Ce.ruido(t * 7, 3)); });
    return { obj, forca(k) { f = k; m.uniforms.uForca.value = Math.min(1.5, k); h.scale.setScalar(Math.max(.001, Math.min(1.6, .4 + k * .6))); h.visible = k > .01; }, solta() { tira();
      if (obj.parent) obj.parent.remove(obj); g.dispose(); m.dispose(); } };
  };

  // ------------------------------ o altar ------------------------------
  function altar(q) {
    const g = new THREE.Group(), lixo = [], n = 512, c = document.createElement('canvas'); c.width = c.height = n; const x = c.getContext('2d', { willReadFrequently: true }), Tb = T.Tabuleta; x.fillStyle = '#777';
      x.fillRect(0, 0, n, n);
    x.translate(n / 2, n / 2); const R = n / 2 / .62, anel = (r, l, s) => { x.strokeStyle = s; x.lineWidth = l * R; x.beginPath(); x.arc(0, 0, r * R, 0, 7); x.stroke(); };
    anel(.590, .040, '#b4b4b4'); anel(.505, .105, '#141414'); anel(.448, .014, '#c8c8c8'); for (let i = 0; i < 48; i++) { const a = i / 48 * 6.2832; x.fillStyle = '#e4e4e4'; x.beginPath();
      x.arc(Math.cos(a) * .590 * R, Math.sin(a) * .590 * R, .0085 * R, 0, 7); x.fill(); } if (Tb && Tb.risca) { x.filter = 'blur(1px)'; Tb.risca(x, 'selo-' + povo, -.33 * R, -.33 * R, .66 * R, '#d6d6d6');
        x.filter = 'none'; }
    const alt = new THREE.CanvasTexture(c); alt.anisotropy = 4; lixo.push(alt);
    const m = new THREE.MeshStandardMaterial({ color: q.pedra, roughness: .62 }), u = { uA: { value: alt }, uMe: { value: new THREE.Color(q.metal) }, uK: Lg.uBrasa, uT: Lg.uT };
    m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;\nvarying float vTo;\n').replace(
      '#include <begin_vertex>', '#include <begin_vertex>\nvO = position; vTo = step( .9, normal.y );\n');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;\nvarying float vTo;\nuniform sampler2D uA;\nuniform vec3 uMe;\nuniform float uK, uT;\n' + G3)
        .replace('#include <map_fragment>', `vec2 au = vO.xz / 1.24 + .5; au.y = 1. - au.y; float ah = texture2D( uA, au ).r, ax = texture2D( uA, au + vec2( .003, 0. ) ).r - texture2D( uA, au - vec2( .003, 0. ) ).r, ay = texture2D( uA, au + vec2( 0., .003 ) ).r - texture2D( uA, au - vec2( 0., .003 ) ).r;
float r = length( vO.xz ), an = atan( vO.z, vO.x ), g1 = cb( vO.xz * 9. + vO.y * 20. ), g2 = cb( vO.xz * 44. ), me = max( smoothstep( .60, .70, ah ), smoothstep( .608, .614, r ) * vTo ), canal = smoothstep( .012, 0., abs( r - .505 ) - .048 ) * vTo;
diffuseColor.rgb = mix( diffuseColor.rgb * ( .30 + .55 * g1 ) * ( .8 + .35 * g2 ) * mix( 1., mix( .50, 1., smoothstep( .30, .455, r ) ), vTo ), uMe * ( .45 + .5 * g1 ), me ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( .035, .028, .024 ) * ( .5 + g2 ), canal );
`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix( mix( .55 + g2 * .3, .30 + g1 * .2, me ), .95, canal );\n').replace('#include <metalnessmap_fragment>',
  'float metalnessFactor = me * ( 1. - canal );\n')
        .replace('#include <normal_fragment_maps>', 'if ( vTo > .5 ) normal = normalize( normal - ( mat3( viewMatrix ) * vec3( 1., 0., 0. ) * ax + mat3( viewMatrix ) * vec3( 0., 0., - 1. ) * ay ) * 1.5 * ( 1. - canal ) );\n')
        .replace('#include <emissivemap_fragment>', `float ca = 0., be = 0., so = cb( vO.xz * 5. + vec2( uT * .10, - uT * .07 ) ) + .35 * cb( vO.xz * 26. - uT * .22 );
if ( canal > .01 ) { vec2 bp = vO.xz * 27., bi = floor( bp ); float d1 = 9., d2 = 9.; for ( int i = - 1; i < 2; i ++ ) for ( int j = - 1; j < 2; j ++ ) { vec2 c = bi + vec2( float( i ), float( j ) ), w = c + vec2( cr( c ), cr( c + 17.3 ) ) - bp; float d = dot( w, w ); if ( d < d1 ) { d2 = d1; d1 = d; be = cr( c + 4.7 ); } else d2 = min( d2, d ); } ca = smoothstep( .02, .32, sqrt( d2 ) - sqrt( d1 ) ); }
float q = clamp( uK, 0., 2. ); float ar = smoothstep( .35, 1.15, so * ( .55 + .75 * be ) + q * .22 ); totalEmissiveRadiance += canal * ( vec3( 1., .13, .012 ) * ( 1. - ca * .75 ) * ( .25 + 1.3 * so ) + ca * ( vec3( .9, .20, .03 ) * ar + vec3( 1., .60, .20 ) * ar * ar * ar * 2.4 ) ) * ( .30 + 1.0 * q );
totalEmissiveRadiance += vec3( 1., .33, .06 ) * ( 1. - canal ) * vTo * exp( - abs( r - .505 ) * 15. ) * ( .02 + .30 * q ) * ( .5 + .5 * g1 );
`); };
    m.customProgramCacheKey = () => 'altar'; const gd = new THREE.LatheGeometry([[0, 0], [.80, 0], [.80, .022], [.77, .034], [.68, .036], [.655, .05], [.64, .076], [.625, .085], [.614, .085],
      [0, .085]].map(p => new THREE.Vector2(...p)).reverse(), 72).toNonIndexed(); gd.computeVertexNormals();
    // a normal lisa no torneado, reta no prato
    const N = gd.attributes.normal, P = gd.attributes.position; for (let i = 0; i < P.count; i++) { const y = P.getY(i), r = Math.hypot(P.getX(i), P.getZ(i));
      if (N.getY(i) < 0) N.setXYZ(i, -N.getX(i), -N.getY(i), -N.getZ(i)); if (N.getY(i) < .9 && r > .01) { const h = Math.sqrt(Math.max(0, 1 - N.getY(i) ** 2));
        N.setXYZ(i, P.getX(i) / r * h, N.getY(i), P.getZ(i) / r * h); } void y; }
    const idx = gd.attributes.position.count, arr = gd.attributes.position.array, vv = V(), a = V(), b = V();
      for (let i = 0; i < idx; i += 3) { a.set(arr[i * 3 + 3] - arr[i * 3], arr[i * 3 + 4] - arr[i * 3 + 1], arr[i * 3 + 5] - arr[i * 3 + 2]);
        b.set(arr[i * 3 + 6] - arr[i * 3], arr[i * 3 + 7] - arr[i * 3 + 1], arr[i * 3 + 8] - arr[i * 3 + 2]); vv.crossVectors(a, b);
          if (vv.x * N.getX(i) + vv.y * N.getY(i) + vv.z * N.getZ(i) < 0) for (const A of [gd.attributes.position, N]) { const z = [A.getX(i + 1), A.getY(i + 1), A.getZ(i + 1)];
            A.setXYZ(i + 1, A.getX(i + 2), A.getY(i + 2), A.getZ(i + 2)); A.setXYZ(i + 2, ...z); } }
    const d = new THREE.Mesh(gd, m); d.castShadow = d.receiveShadow = true; g.add(d); lixo.push(gd, m);
    // o anel de fogo baixo: línguas que crescem com as brasas
    const fg = new THREE.CylinderGeometry(.505, .505, 1, 72, 1, true), fm = new THREE.ShaderMaterial({ uniforms: { uT: Lg.uT, uK: Lg.uBrasa }, side: THREE.DoubleSide, transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending, vertexShader: 'varying vec3 vO;\nuniform float uK;\nvoid main() { vO = position; vec3 p = position; p.y = ( p.y + .5 ) * ( .05 + .26 * uK ); gl_Position = projectionMatrix * modelViewMatrix * vec4( p, 1. ); }',
      fragmentShader: 'varying vec3 vO;\nuniform float uT, uK;\n' + G3 + `void main() {
  float y = vO.y + .5; vec2 a = normalize( vO.xz ) * 3.4; float n = cb( a + vec2( 7., uT * .35 ) ) * .55 + cb( a * 3.1 + vec2( uT * .6, - 3. ) + y * .8 - uT * .9 ) * .7, h = smoothstep( .32, .95, n + uK * .16 );
  float f = smoothstep( h, h - .75, y ) * smoothstep( .0, .22, h ); vec3 c = vec3( 1., .26, .03 ) * f * 1.1 + vec3( 1., .62, .18 ) * pow( f * ( 1. - y ), 2. ) * 1.9; c *= ( .10 + uK * 1.1 ) * ( 1. - y * .5 );
  gl_FragColor = vec4( c, 1. );
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` }); const f = quieta(new THREE.Mesh(fg, fm)); f.position.y = .07; f.renderOrder = 4; g.add(f); lixo.push(fg, fm);
    const l = new THREE.PointLight(0xff8a34, 0, 4.6, 1.5); l.position.y = .85; g.add(l); g.userData.luz = l; g.userData.lixo = lixo; return g;
  }

  // ------------------------------ a tábua da mesa ------------------------------
  const medidas = () => Ce.rel < 1 ? { w: 5.0, a: -4.05, b: 4.9 } : { w: 10.2, a: -3.6, b: 4.4 };
  function moldes(q, F) {                                    // o tampo, a tira pintada em volta, a beira torneada
    const m = medidas(), r = .22, L = m.w / 2, B = .30, g = {}, cant = (x0, x1, z0, z1, k) => { const s = []; const o = [[x1 - r, z1 - r, 0], [x0 + r, z1 - r, 1], [x0 + r, z0 + r, 2], [x1 - r, z0 + r, 3]];
      for (const [x, z, i] of o) for (let j = 0; j <= 8; j++) { const a = (i + j / 8) * Math.PI / 2; s.push([x + Math.cos(a) * (r + k), z + Math.sin(a) * (r + k), Math.cos(a), Math.sin(a)]); } return s; };
    const sh = new THREE.Shape(cant(-L, L, m.a, m.b, 0).map(p => new THREE.Vector2(p[0], -p[1]))), t = new THREE.ShapeGeometry(sh); t.rotateX(-Math.PI / 2); const U = t.attributes.uv, P = t.attributes.position;
      for (let i = 0; i < P.count; i++) U.setXY(i, P.getX(i) / 2.5 + .5, -P.getZ(i) / 2.5); g.tampo = t;
    if (F.beira) { const x0 = -L + .16, x1 = L - .16, z0 = m.a + .16, z1 = m.b - .16, y = .004, pp = [], uu = [], nn = [], ii = [], lado = (a, b, dx, dz) => { const c = Math.hypot(b[0] - a[0], b[1] - a[1]),
      n = Math.max(1, Math.round(c / (B * 8))), i = pp.length / 3, ux = (b[0] - a[0]) / c, uz = (b[1] - a[1]) / c;
        for (const [p, s, v] of [[a, 0, 1], [b, 1, 1], [b, 1, 0], [a, 0, 0]]) { const d = v ? 0 : B, rec = v ? 0 : (s ? -B : B); pp.push(p[0] + dx * d + ux * rec, y, p[1] + dz * d + uz * rec);
          uu.push((s ? n : 0) + (v ? 0 : (s ? -1 : 1) * B / c * n), v); nn.push(0, 1, 0); } ii.push(i, i + 1, i + 2, i, i + 2, i + 3); };
      lado([x1, z0], [x0, z0], 0, 1); lado([x0, z0], [x0, z1], 1, 0); lado([x0, z1], [x1, z1], 0, -1); lado([x1, z1], [x1, z0], -1, 0); const b = new THREE.BufferGeometry();
        b.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); b.setAttribute('uv', new THREE.Float32BufferAttribute(uu, 2));
          b.setIndex(ii); g.tira = b; }
    const perfil = [[0, 0, 0, 1], [.035, -.012, .5, .86], [.062, -.04, .87, .5], [.075, -.08, 1, 0], [.062, -.12, .87, -.5], [.02, -.15, .4, -.9], [.02, -.15, 1, 0], [.02, -.60, 1, 0]],
      an = cant(-L, L, m.a, m.b, 0), pp = [], nn = [], ii = [], K = perfil.length, M = an.length;
        an.forEach(p => perfil.forEach(f => { pp.push(p[0] + p[2] * f[0], f[1], p[1] + p[3] * f[0]); nn.push(p[2] * f[2], f[3], p[3] * f[2]); })); for (let i = 0; i < M; i++) for (let j = 0; j < K - 1;
          j++) { const a = i * K + j, b = ((i + 1) % M) * K + j; ii.push(a, b, a + 1, b, b + 1, a + 1); }
    const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); b.setIndex(ii); g.beira = b; return g;
  }
  const torno = (l, n) => new THREE.LatheGeometry(l.map(p => new THREE.Vector2(...p)), n || 36);

  // ------------------------------ o salão ------------------------------
  function salao(q, F, g, lixo) {
    const pe = Ce.rel < 1, e = pe ? .80 : 1, mk = (tex, w, h, x, y, z, k,
      alfa) => { const m = new THREE.ShaderMaterial({ transparent: !!alfa, depthWrite: !alfa, uniforms: { t: { value: tex }, k: { value: k }, uT: Lg.uT, esc: { value: alfa ? 0 : 1 } },
        vertexShader: 'varying vec2 vU;\nvoid main() { vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1. ); }', fragmentShader: `varying vec2 vU;
uniform sampler2D t;
uniform float k, uT, esc;
void main() { vec4 c = texture2D( t, vU ); float l = dot( c.rgb, vec3( .3, .6, .1 ) ), tr = 1. + ( sin( uT * 5.3 ) * .5 + sin( uT * 8.7 + vU.x * 9. ) * .5 ) * .035; c.rgb *= k * tr * ( .62 + 1.1 * l * l + l ); vec2 q = vU - vec2( .5, esc > 1.5 ? .2 : .56 ); c.rgb *= mix( 1., 1. - .75 * smoothstep( .16, .62, length( q * vec2( .9, 1.15 ) ) ), esc );
  gl_FragColor = c;
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` }), o = quieta(new THREE.Mesh(new THREE.PlaneGeometry(w, h), m)); o.position.set(x, y, z); o.renderOrder = alfa ? 1 : -2; g.add(o); lixo.push(o.geometry, m); return o; };
    mk(F.fundo, 21 * e, 11.8 * e, 0, 1.6 * e, -12, q.fundo * 1.7); if (F.perto) mk(F.perto, 19 * e, 10.7 * e, 0, 1.5 * e, -8.2, q.fundo * .55, 1);
    const ch = mk(F.fundo, 24 * e, 10.5, 0, -3.3 * e, -7.6, q.fundo * (q.chao || 1.2)); ch.rotation.x = -Math.PI / 2; const cu = ch.geometry.attributes.uv;
      for (let i = 0; i < 4; i++) cu.setXY(i, cu.getX(i) * .8 + .1, .02 + cu.getY(i) * .22);
    // os fogos longe, fora de foco
    const n = 9, A = new T.Acaso(T.semente(povo)), P = [], S = []; for (let i = 0; i < n; i++) { const l = i % 2 ? 1 : -1; P.push(l * (1.6 + A.um() * 5) * e, .1 + A.um() * 2.4, -7.6 - A.um() * 3.6);
      S.push(.32 + A.um() * .5); } const bg = new THREE.BufferGeometry(); bg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); bg.setAttribute('s', new THREE.Float32BufferAttribute(S, 1));
    const bm = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { px: Lg.uPx, uT: Lg.uT, c: { value: new THREE.Color(q.luz) } },
      vertexShader: 'attribute float s;\nuniform float px, uT;\nvarying float vF;\nvoid main() { vF = .75 + .25 * sin( uT * ( 3. + s * 5. ) + position.x * 7. ); vec4 p = modelViewMatrix * vec4( position, 1. ); gl_Position = projectionMatrix * p; gl_PointSize = min( 120., s * px / - p.z ); }', fragmentShader: 'uniform vec3 c;\nvarying float vF;\nvoid main() { float d = length( gl_PointCoord - .5 ) * 2.; gl_FragColor = vec4( c * vec3( 1., .62, .32 ) * ( smoothstep( 1., .86, d ) * ( .045 + .05 * d * d ) ) * vF, 1. );\n#include <colorspace_fragment>\n}' }), b = quieta(new THREE.Points(bg, bm)); b.renderOrder = 2; g.add(b); lixo.push(bg, bm);
  }
  // na mesa das formigas, elas passam: uma fila que dá a volta ao altar, cada uma com o seu grão
  function fila(M, g, lixo) {
    const bola = (rx, ry, rz, x, y) => { const b = new THREE.IcosahedronGeometry(1, 1); b.scale(rx, ry, rz); b.translate(x, y, 0); return b.toNonIndexed(); },
      pe = (x, l, d) => { const b = new THREE.BoxGeometry(.006, .005, .062).toNonIndexed(); b.translate(0, 0, .034); b.rotateX(-.55); b.rotateY(d); if (l < 0) b.scale(1, 1, -1); b.translate(x, .034, 0); return b; };
    const partes = [bola(.036, .026, .026, -.052, .036), bola(.022, .017, .017, 0, .036), bola(.021, .019, .021, .036, .042), bola(.016, .015, .016, .066, .056),
      ...[-1, 1].flatMap(l => [pe(-.012, l, -.6), pe(0, l, 0), pe(.012, l, .6)])], P = [], N = []; for (const b of partes) { b.deleteAttribute('uv'); P.push(...b.attributes.position.array);
        N.push(...b.attributes.normal.array); b.dispose(); }
    const gf = new THREE.BufferGeometry(); gf.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); gf.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
      const m = new THREE.MeshStandardMaterial({ color: '#2a1008', roughness: .28, side: THREE.DoubleSide }), n = 26, im = new THREE.InstancedMesh(gf, m, n); im.castShadow = true; im.frustumCulled = false;
        im.userData.semToque = true; g.add(im); lixo.push(gf, m, im);
    const mx = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), p = V(), um = V(1.15, 1.15, 1.15), onde = a => { const r = 1.04 + .10 * Math.sin(a * 3 + 1) + .05 * Math.sin(a * 7);
      return [M.altar.x + Math.cos(a) * r, M.altar.z + Math.sin(a) * r]; };
    im.userData.anda = t => { for (let i = 0; i < n; i++) { const vai = i % 5 ? 1 : -1, a = i / n * 6.2832 + vai * t * .085 + .02 * Math.sin(t * 1.3 + i * 4), d = onde(a), f = onde(a + vai * .02),
      lado = vai < 0 ? .09 : 0; p.set(d[0] + Math.cos(a) * lado, .002 + .003 * Math.abs(Math.sin(t * 11 + i)), d[1] + Math.sin(a) * lado);
        e.set(Math.sin(t * 13 + i * 2) * .05, -Math.atan2(f[1] - d[1], f[0] - d[0]) + Math.sin(t * 6 + i) * .10, 0); im.setMatrixAt(i, mx.compose(p, q.setFromEuler(e), um)); } im.instanceMatrix.needsUpdate = true;
          }; im.userData.anda(0); G0 = im;
  }
  let G0 = null;
  Lg.uPx = { value: 700 };
  function poeira(q, g, lixo) {                               // o pó que o facho mostra
    const n = 90, A = new T.Acaso(77), P = [], S = []; for (let i = 0; i < n; i++) { P.push((A.um() - .5) * 7, A.um() * 3.6 + .15, (A.um() - .6) * 7); S.push(A.um()); } const pg = new THREE.BufferGeometry();
      pg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); pg.setAttribute('s', new THREE.Float32BufferAttribute(S, 1));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { px: Lg.uPx, uT: Lg.uT, c: { value: new THREE.Color(q.luz) } },
      vertexShader: `attribute float s;
uniform float px, uT;
varying float vF;
void main() { vec3 p = position; float t = uT * ( .05 + s * .06 ); p += vec3( sin( t * 3. + s * 40. ) * .5, sin( t * 2. + s * 71. ) * .4 + mod( t * .6, 1. ) * .3, cos( t * 2.4 + s * 23. ) * .5 ); vec4 v = modelViewMatrix * vec4( p, 1. ); gl_Position = projectionMatrix * v; gl_PointSize = clamp( ( .010 + .016 * s ) * px / - v.z, 1., 14. ); vec3 a = p - vec3( - 1.8, 1.8, .8 ); vF = exp( - dot( a, a ) * .10 ) * ( .35 + .65 * sin( uT * ( .5 + s ) + s * 60. ) ) * smoothstep( .8, 2.4, - v.z ); }`, fragmentShader: 'uniform vec3 c;\nvarying float vF;\nvoid main() { float d = length( gl_PointCoord - .5 ) * 2.; gl_FragColor = vec4( c * max( vF, 0. ) * ( 1. - smoothstep( .2, 1., d ) ) * .42, 1. );\n#include <colorspace_fragment>\n}' }), o = quieta(new THREE.Points(pg, m)); o.renderOrder = 5; g.add(o); lixo.push(pg, m);
  }

  // ------------------------------ armar ------------------------------
  const figs = new Map();                                     // as figuras deste lugar (só um lugar na placa por vez)
  const traz = (url, srgb, rep) => { let p = figs.get(url); if (!p) { p = new Promise((ok, no) => { const i = new Image();
    i.onload = () => (i.decode ? i.decode().catch(() => { }) : Promise.resolve()).then(() => { const t = new THREE.Texture(Ce.qualidade === 0 && i.width > 900 ? meia(i) : i);
      if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = Ce.qualidade ? 8 : 2; t.needsUpdate = true; ok(t); });
        i.onerror = () => no(new Error('não veio: ' + url)); i.src = raiz() + url; }); figs.set(url, p); p.catch(() => figs.delete(url)); } return p; };
  function meia(i) { const c = document.createElement('canvas'); c.width = i.width >> 1; c.height = i.height >> 1; c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); return c; }
  const FIG = p => { const m = 'arte/mesa/' + p, f = 'arte/fundos/' + p, o = { tampo: [m + '-tampo.webp', 1, 1], tampoR: [m + '-tampo-r.jpg', 0, 1], fundo: [f + '.webp', 1] };
    if (p !== 'formigas') Object.assign(o, { tapete: [m + '-tapete.webp', 1], tapeteR: [m + '-tapete-r.jpg', 0], beira: [m + '-beira.webp', 1, 1], beiraR: [m + '-beira-r.jpg', 0, 1],
      perto: [f + '-perto.webp', 1] }); return o; };
  Lg.abre = c => { palco = c; Lg.ondeAltar = Ce.marcas().altar.clone(); Ce.altar = new THREE.Group(); Ce.altar.position.copy(Lg.ondeAltar); c.add(Ce.altar);
    T.ouve('cena:medida', () => { const pe = Ce.rel < 1; Lg.uPx.value = Ce.alt * Ce.dpr / (2 * Math.tan(17 * Math.PI / 180)); if (G && G.pe !== pe) arma(povo, G.F); }); };
  Lg.poe = async function (p, velho) {
    if (!POVO[p]) p = 'romano'; if (p === povo && G) return; const n = ++vez, F = {}, L = FIG(p),
      r = await Promise.all(Object.entries(L).map(async ([k, a]) => { try { F[k] = await traz(...a); } catch (e) { T.erro('lugar', e); } })); void r;
    if (n !== vez || (velho && velho())) return; const antes = povo; povo = p; arma(p, F); const usa = new Set(Object.values(L).map(a => a[0]));
      for (const [u, q] of [...figs]) if (!usa.has(u) && antes) { figs.delete(u); q.then(t => t.dispose()); }
  };
  function arma(p, F) {
    if (G) { palco.remove(G.g); G.lixo.forEach(l => l.dispose()); Ce.altar.clear(); } G0 = null;
    const q = POVO[p], g = new THREE.Group(), lixo = [], M = Ce.marcas(), pe = M.pe, som = o => { o.castShadow = o.receiveShadow = true; g.add(o); return o; }; Lg.ondeAltar.copy(M.altar); Ce.altar.position.copy(M.altar);
    if (Ce.Luz.tom !== q.ar || Ce.Luz.forcaEnv !== q.env) Ce.Luz.ambiente(q.ar, q.env); Ce.luz.color.set(q.luz); Ce.Luz.exposicao = q.exp;
    const mol = moldes(q, F), falta = Tb1(); lixo.push(...Object.values(mol));
      const mt = chato(F.tampo || null, F.tampoR || falta, { k: q.tampo, liso: q.liso, tinta: q.tinta, galerias: p === 'formigas' ? .55 : 0 }), tampo = new THREE.Mesh(mol.tampo, mt); tampo.receiveShadow = true;
        g.add(tampo); lixo.push(mt); tampo.name = 'tampo';
    if (mol.tira) { const m = chato(F.beira, F.beiraR || falta, { k: 1.1, liso: .8, fundo: 0 }), o = new THREE.Mesh(mol.tira, m); o.receiveShadow = true; g.add(o); lixo.push(m); }
    const mb = peca(q.beira, 0, .55, { grao: 1.6 }), be = som(new THREE.Mesh(mol.beira, mb)); lixo.push(mb); be.castShadow = false;
    if (q.tap && F.tapete) { const [t, l] = q.tap, gira = t === 'p' && !pe ? Math.PI / 2 : 0, w = l * (pe ? 1 : 1.12), h = t === 'p' ? w * 2 : w, gg = new THREE.PlaneGeometry(w, h),
      m = chato(F.tapete, F.tapeteR || falta, { k: 1.12, liso: 1, alfa: 1, gira }), o = new THREE.Mesh(gg, m); o.rotation.set(-Math.PI / 2, 0, gira); o.position.set(M.altar.x, .008, M.altar.z);
        o.receiveShadow = true; o.renderOrder = 1; g.add(o); lixo.push(gg, m); }
    // as lamparinas do povo: duas no fundo, uma ao lado, no limite do que se vê
    const [mm, perf, ya, alt] = q.lampada, gl = torno(perf), mk = MAT[mm],
      ml = peca(mk[0], mk[1], mk[2], { dentro: mm === 'alabastro' ? '#ff9a3c' : '#ff7a10', dentroK: mm === 'alabastro' ? .26 : mm === 'ambar' ? .6 : 0, faixas: mm === 'barrinho' ? 5.2 : mm === 'barro' ? 3.1 : 0,
        faixa: mm === 'barrinho' ? '#d8c49a' : '#1d120d', dois: 1 }), onde = pe ? [[-1.98, -3.30, 1], [1.98, -3.42, 1], [-2.16, .30, .92]] : [[-3.75, -2.45, 1.05], [3.75, -2.45, 1.05], [4.15, .55, 1]], ch = [];
          lixo.push(gl, ml); Ce.fachos = [];
    const il = som(new THREE.InstancedMesh(gl, ml, onde.length)), mx = new THREE.Matrix4(); il.frustumCulled = false; lixo.push(il);
      onde.forEach(([x, z, s], i) => { mx.makeScale(s, s, s); mx.setPosition(x, 0, z); il.setMatrixAt(i, mx); const f = V(x, ya * s, z); Ce.fachos.push(f);
        if (alt) ch.push({ p: f, alto: alt * s * 1.2, larg: alt * s * .50 }); });
    if (alt) { const gc = gChamas(ch), mc = mChama(); mc.uniforms.uCor.value.set(q.luz).lerp(new THREE.Color(1, 1, 1), .5); const o = quieta(new THREE.Mesh(gc, mc)); o.renderOrder = 4; g.add(o); lixo.push(gc, mc); }
    const fogos = onde.slice(pe ? 0 : 0, 2).map(([x, z, s], i) => { const l = new THREE.PointLight(q.luz, 3.4, 5.5, 1.8); l.position.set(x * .97, (ya || .4) * s + .28, z + .1); g.add(l); return l; });
    // a taça
    if (q.taca) { const [tm, tp, nv, vinho] = q.taca, k = MAT[tm], gt = torno(tp),
      mt2 = peca(k[0], k[1], k[2], { faixas: tm === 'figura' ? 6.3 : tm === 'laca' ? 6 : 0, faixa: tm === 'figura' ? '#b4582a' : '#e0b45a', dois: 1 }), t = som(new THREE.Mesh(gt, mt2)),
        w = pe ? [2.02, -.95] : [-3.75, -.75]; t.position.set(w[0], 0, w[1]); const s = pe ? .95 : 1.15; t.scale.setScalar(s);
          const rr = tp.reduce((a, c, i) => i > tp.length / 2 && Math.abs(c[1] - nv) < Math.abs(a[1] - nv) ? c : a, tp[tp.length - 2])[0], gv = new THREE.CircleGeometry(rr * .97, 28),
            mv = new THREE.MeshStandardMaterial({ color: vinho, roughness: .06, metalness: 0 }), v = new THREE.Mesh(gv, mv); v.rotation.x = -Math.PI / 2; v.position.y = nv; t.add(v); lixo.push(gt, mt2, gv, mv); }
    // umas moedas esquecidas
    if (p !== 'formigas') { const A = new T.Acaso(T.semente('moedas' + p)), gm = new THREE.LatheGeometry([[.066, -.017], [.072, -.012], [.072, .012], [.068, .018], [.056, .018], [.052, .012],
      [0, .012]].map(a => new THREE.Vector2(...a)), 28), mo = peca(new THREE.Color(q.metal).multiplyScalar(1.35), 1, .32, { grao: 9 }), n = 11, im = som(new THREE.InstancedMesh(gm, mo, n)), e = new THREE.Euler(),
        qq = new THREE.Quaternion(), c0 = pe ? [1.98, -2.15] : [3.60, -1.10], cc = new THREE.Color(); im.frustumCulled = false; lixo.push(gm, mo, im);
          for (let i = 0; i < n; i++) { const pilha = i < 5, a = A.um() * 6.3, r = .13 + A.um() * .34; e.set(pilha ? (A.um() - .5) * .06 : (A.um() - .5) * .04, a, 0); if (i === 8) e.set(.38, a, 0);
            mx.compose(V(c0[0] + (pilha ? (A.um() - .5) * .025 : Math.cos(a) * r * .8), .018 + (pilha ? i * .035 : i === 8 ? .03 : 0), c0[1] + (pilha ? (A.um() - .5) * .025 : Math.sin(a) * r)), qq.setFromEuler(e),
              V(1, 1, 1).multiplyScalar(1.15)); im.setMatrixAt(i, mx); im.setColorAt(i, cc.setHSL(.1, 0, .72 + A.um() * .28)); } }
    if (p === 'formigas') fila(M, g, lixo);
    salao(q, F, g, lixo); poeira(q, g, lixo); const a = altar(q); Ce.altar.add(a); lixo.push(...a.userData.lixo); palco.add(g); G = { g, lixo, pe, F, fogos, luz: a.userData.luz, q };
  }
  let lisa = null; const Tb1 = () => { if (!lisa) { lisa = new THREE.DataTexture(new Uint8Array([128, 128, 170, 255]), 1, 1); lisa.needsUpdate = true; } return lisa; };
  Lg.peso = () => G ? Object.values(G.F).reduce((a, t) => a + t.image.width * t.image.height * 4 * 1.33 / 1048576, 0) : 0;
  Lg.brasas = k => { brasaA = Math.max(0, k); };
  Lg.quadro = (dt, t) => {
    Lg.uT.value = t % 1000; brasa += (brasaA - brasa) * (1 - Math.exp(-dt * (brasaA < brasa ? 9 : 5))); const br = brasa < .45 ? brasa : .45 + (brasa - .45) * .5; Lg.uBrasa.value = br * (.92 + .16 * Ce.ruido(t * 3.1, 21)); if (!G) return; const calmo = Ce.pouco ? .3 : 1;
    if (G0) G0.userData.anda(t); G.fogos.forEach((l, i) => { l.intensity = 3.6 * (1 + (Ce.ruido(t * 6.5, 30 + i) * .20 + Ce.ruido(t * 14, 40 + i) * .08) * calmo); });
      G.luz.intensity = (.22 + 2.0 * br) * (1 + Ce.ruido(t * 5.2, 50) * .22 * calmo); if (Ce.luz.userData.f0 == null) Ce.luz.userData.f0 = Ce.luz.intensity;
        Ce.luz.intensity = Ce.luz.userData.f0 * (1 + (Ce.ruido(t * 4.4, 60) * .045 + Ce.ruido(t * 11, 61) * .02) * calmo);
  };
})(window.T = window.T || {});
