// pele: a matéria da pele do protótipo — a parte «pele» do palco (palco.js), no lugar da de barro da pele-malha.js. As figuras são do
// arte/gente/pele.py: a cor (o sangue debaixo da melanina), o relevo e a matéria de cada um (uma pilha de três, `pelefig:<pessoa>`) e o
// poro, um só para todos (`peleporo`). Três imagens nossas ao todo, com a da segunda sombra. Os braços e as mãos têm as suas três (`pelefigbraco:<pessoa>`)
// e o mesmo material: GP.materialDaPele(c, 'braco'), que o bracos.js pede.
//
// O que faz disto pele e não plástico, na ordem em que o olho pede:
//   1. a luz ENTRA, o vermelho mais fundo que o verde e o verde que o azul: a virada da luz para a sombra é uma faixa quente, da largura que a
//      curva da carne ali pede (gpBeira: larga no nariz e na orelha, estreita na face); o relevo fino é lido mais macio pelo vermelho; a beira
//      de uma sombra avermelha do lado aceso; a carne fina deixa a luz passar (a orelha contra o sol);
//   2. a cor é de lugar em lugar (do pele.py), e o sangue pode subir (`c.vida.rubor`);
//   3. o brilho tem duas larguras, a do óleo e a seca, que o poro quebra; o buço da face apanha a luz de trás;
//   4. numa cova a luz que chega já atravessou pele: quente e escura, nunca cinza.
// De longe: o poro vira aspereza antes de caber num ponto da tela (gpPx, os milímetros de um ponto).
(function () {
  const GP = window.__GP;
  // the pictures come as pairs of three channels (without loss) and are laid together, four by four, on a stack
  async function pilha(X, t, f, lado, camadas) {
    const D = new Uint8Array(lado * lado * 4 * camadas), n = lado * lado; const abre = async u => { const im = new Image(); im.src = u; await im.decode(); const k = document.createElement('canvas'); k.width = k.height = lado; const x = k.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); return x.getImageData(0, 0, lado, lado).data; };
    const P = await Promise.all(f.map(abre)); for (let c = 0; c < camadas * 4; c++) { const s = P[(c / 3) | 0], k = c % 3, o = ((c / 4) | 0) * n * 4 + c % 4; for (let i = 0; i < n; i++) D[o + i * 4] = s[i * 4 + k]; }
    t.image.data = D; t.needsUpdate = true;
  }
  const figura = (X, d, camadas) => { const t = camadas ? new X.DataArrayTexture(null, d.lado, d.lado, camadas) : new X.DataTexture(null, d.lado, d.lado); t.format = X.RGBAFormat; t.type = X.UnsignedByteType; t.colorSpace = X.NoColorSpace; t.minFilter = X.LinearMipmapLinearFilter; t.magFilter = X.LinearFilter; t.generateMipmaps = true; t.wrapS = t.wrapT = camadas ? X.ClampToEdgeWrapping : X.RepeatWrapping; t.anisotropy = 8; t.flipY = false; GP.usa.push(t); GP.espera.push(pilha(X, t, d.f, d.lado, camadas || 1)); return t; };

  const PARS = `
uniform vec4 gpOlho; varying float gpBorda; varying float vgLa; varying vec3 vgNz; uniform vec3 gpFrente; uniform sampler2DArray gpPele; uniform vec4 gpPv;
// gpPv: the blood that rises (-1 … 1), the oil, the pore, the down — each 1 as painted
vec3 gpNr; vec3 gpNg; vec3 gpNb; vec3 gpNw; vec3 gpBr; vec3 gpSv; float gpFina; float gpMm; float gpCeuK; float gpOleo; float gpVelo; float gpPx; float gpSeco; float gpRlx; float gpEsp; float gpFuro; float gpOco; float gpSs; float gpVinco; float gpVf; vec3 gpNm;
// (a light that has walked under the skin: the cosine of the face with its edge at zero melted over b on each side — b the way the colour walks over the radius of the flesh there)
vec3 gpBeira( vec3 c, vec3 b ) { vec3 q = clamp( c + b, vec3( 0.0 ), 2.0 * b ); return max( q * q / ( 4.0 * b ), c * step( b, c ) ); }
// (between two lips the light walks from flesh to flesh: a crease that narrow is a deep red, never black. What it keeps of the light that falls before it)
const vec3 gpVk = vec3( 0.34, 0.10, 0.065 );
vec3 gpVa() { return mix( gpVk, vec3( 1.15, 0.78, 0.62 ), smoothstep( 0.12, 0.50, gpOco ) ); }   // (deep in the middle of the mouth; toward its corner the line lets the skin's own light in, and is gone before it)
// (what is left of a light after d millimetres of flesh)
vec3 gpCarne( float d ) { return 0.62 * exp( - d * vec3( 0.21, 0.72, 1.25 ) ) + 0.38 * exp( - d * vec3( 0.62, 2.2, 3.6 ) ); }
// what the key's own shade does to a skin
void gpDaLuz( vec3 p, vec3 L ) {
	gpSv = vec3( 1.0 ); gpSs = 1.0; gpMm = 1e3; gpVf = 0.0; if ( ! gpChave( p, L ) ) return;
	gpQuer = true; gpSs = gpSombra( p, gpNw ) * smoothstep( 0.12, 0.45, gpOco ); gpQuer = false;
	// (the edge of a shade is the reddest place of a face: the red has walked furthest under the skin — a few millimetres, whatever the width of the edge. A band at the edge and no more: as a power of the shade it let the red into the deep of it, and the shadow of a nose was a pink stain)
	gpSv = gpSs + gpSs * ( 1.0 - gpSs ) * mix( vec3( 0.70, 0.02, - 0.10 ), vec3( 0.10, 0.0, - 0.01 ), smoothstep( 0.004, 0.030, gpAberta ) );
	gpMm = gpFina > 0.01 ? gpEspessura( p, gpNw ) * 1000.0 : 1e3;
	if ( gpVinco > 0.01 ) gpVf = gpVinco * gpSombra( p + normalize( cameraPosition - p ) * 0.004, gpNw );   // (the lamp as it stands four millimetres before the lips)
}
`;
  // the pictures read once; the colour, the relief, the matter
  const LE = `
	vec4 gpA = texture( gpPele, vec3( vNormalMapUv, 0.0 ) ), gpB = texture( gpPele, vec3( vNormalMapUv, 1.0 ) ), gpC = texture( gpPele, vec3( vNormalMapUv, 2.0 ) );
	gpPx = max( length( dFdx( vViewPosition ) ), length( dFdy( vViewPosition ) ) ) * 1000.0;
	vec4 gpD = texture2D( normalMap, vNormalMapUv * 8.0 ), gpE = texture2D( normalMap, mat2( 0.83, 0.56, -0.56, 0.83 ) * vNormalMapUv * 3.1 );
	diffuseColor.rgb = gpA.rgb * gpA.rgb;
	diffuseColor.rgb *= exp( - gpPv.x * gpA.a * vec3( 0.10, 0.66, 0.52 ) * 0.9 );
	float gpPor = gpC.b * gpPv.z * clamp( 2.2 * gpE.a - 0.2, 0.25, 1.5 ), gpFade = 1.0 - smoothstep( 0.12, 0.44, gpPx );
	diffuseColor.rgb *= 1.0 - vec3( 0.18, 0.28, 0.30 ) * gpD.b * gpD.b * gpPor * gpFade;   // (the pore is felt in the shine: painted, it was a rash)
	// (the mottle of a flesh is as wide as a lentil: read three sizes coarser than the picture has it — grain by grain it was sand, and combed wherever the skin's plan is stretched)
	diffuseColor.rgb *= 1.0 + ( texture2D( normalMap, mat2( 0.83, 0.56, -0.56, 0.83 ) * vNormalMapUv * 3.1, 3.0 ).a - 0.5 ) * vec3( 0.06, 0.16, 0.15 );
	gpOco = gpB.a; gpVinco = max( - gpBorda, 0.0 ) * ( 1.0 - smoothstep( 0.10, 0.85, gpOco ) ); gpCeuK = gpB.a * ( 1.0 - 0.68 * vgLa ); diffuseColor.rgb *= 1.0 - vec3( 0.20, 0.28, 0.31 ) * vgLa;   // (beside the wool: the sky hardly comes in, and what does has been on the cloth)
	gpFuro = 1.0 - 0.7 * gpD.b * gpPor * gpFade; gpOleo = clamp( gpC.g * gpPv.y + ( gpD.a - 0.5 ) * 0.22 * gpFade, 0.0, 1.0 ); gpVelo = gpC.a * gpPv.w; gpFina = 1.0 - smoothstep( 0.22, 0.60, gpC.r ); gpRlx = gpB.b * gpB.b * 0.5; gpEsp = gpC.r * 20.0;`;
  const RELEVO = `
	vec3 gpM = vec3( gpB.xy * 2.0 - 1.0, 0.0 ); gpM.z = sqrt( max( 1.0 - dot( gpM.xy, gpM.xy ), 0.02 ) );
	vec3 gpF = normalize( tbn * gpM ); vec2 gpP = ( gpD.xy * 2.0 - 1.0 ) * gpFade * gpPor * 1.15;
	vec3 gpS = normalize( tbn * vec3( gpM.xy + gpP, gpM.z ) );
	// (each colour its own relief: a fold, wider than three millimetres, is felt whole by all of them — half taken from the red, an old cheek had no fold and no bone —; what is finer, whole by the shine, almost whole by the blue, a third by the red)
	vec3 gpDb = vec3( textureLod( gpPele, vec3( vNormalMapUv, 1.0 ), log2( max( 3.0, gpPx ) * 2.7 ) ).xy * 2.0 - 1.0, 0.0 ); gpDb.z = sqrt( max( 1.0 - dot( gpDb.xy, gpDb.xy ), 0.02 ) ); gpDb = normalize( tbn * gpDb );
	gpNr = normalize( mix( gpDb, gpF, 0.35 ) ); gpNg = normalize( mix( gpDb, mix( gpF, gpS, 0.25 ), 0.75 ) ); gpNb = normalize( mix( gpF, gpS, 0.6 ) );
	normal = gpS; gpNm = nonPerturbedNormal; gpNw = normalize( ( vec4( nonPerturbedNormal, 0.0 ) * viewMatrix ).xyz );
	// (how far the red, the green and the blue walk — mm, a hand wider than nature's, as a painter lays them — over the radius of the flesh)
	gpBr = clamp( vec3( 3.0, 1.15, 0.62 ) * ( gpRlx + 0.008 ), vec3( 0.03, 0.02, 0.015 ), vec3( 0.50, 0.30, 0.20 ) );
	if ( gpOlho.w > 0.0 ) diffuseColor.rgb *= 1.0 - vec3( 0.80, 0.88, 0.90 ) * max( gpBorda, 0.0 ) * gpOlho.w;   // (the edges of two lids that meet have no light between them: they are the dark of the lashes' line, not a pale cord)`;
  const MATERIA = `#include <lights_physical_fragment>
	material.specularColor = vec3( 0.028 ); material.specularF90 = 1.0;
	// (two shines: the skin's own, dry and broad, and the oil's over it; what the pore was when it could be seen is roughness when it cannot)
	gpSeco = clamp( 0.60 - 0.10 * gpOleo + 0.06 * gpPor, 0.3, 0.9 ); material.roughness = clamp( 0.45 - 0.12 * gpOleo + 0.07 * gpPor * ( 1.0 - gpFade ) + min( geometryRoughness, 0.2 ), 0.2, 0.9 );`;
  const DIRETA = `{
		// (the flame is wide, and so is the way the light walks under a skin: the two together are the slope of the edge, the longest for the red)
		vec3 gpC3 = gpBeira( vec3( dot( gpNr, directLight.direction ), dot( gpNg, directLight.direction ), dot( gpNb, directLight.direction ) ), sqrt( gpBr * gpBr + gpVir * gpVir ) );
		float gpNL = dot( geometryNormal, directLight.direction ), gpNl = dot( gpNm, directLight.direction );
		reflectedLight.directDiffuse += max( gpC3 * gpSv, gpVf * gpVa() * saturate( 0.6 + 0.4 * gpNl ) ) * directLight.color * BRDF_Lambert( material.diffuseColor );
		PhysicalMaterial gpS2 = material; gpS2.roughness = gpSeco;
		// (nearly along the skin, the light behind it, a ripple of the relief would shine a hundred times over: there too the form alone)
		float gpRa = 1.0 - saturate( dot( gpNm, geometryViewDir ) ); vec3 gpNd = normalize( mix( geometryNormal, gpNm, 0.9 * gpRa * gpRa ) ); gpNd = normalize( gpNd + geometryViewDir * max( 0.0, 0.10 - dot( gpNd, geometryViewDir ) ) ); gpNL = min( dot( gpNd, directLight.direction ), gpNl + 0.12 );
		vec3 gpSp = BRDF_GGX( directLight.direction, geometryViewDir, gpNd, gpS2 ) * ( 1.0 - 0.45 * gpOleo ) + BRDF_GGX( directLight.direction, geometryViewDir, gpNd, material ) * ( 0.08 + 0.70 * gpOleo );
		reflectedLight.directSpecular += saturate( gpNL ) * directLight.color * gpSs * min( gpSp, vec3( 0.30 ) ) * mix( 1.0, gpCeuK, 0.6 ) * gpFuro;
		// (the down: threads that stand out of the skin and take the light that grazes them, most of all from behind)
		float gpRz = pow( 1.0 - saturate( dot( gpNm, geometryViewDir ) ), 3.5 ); reflectedLight.directSpecular += directLight.color * gpSs * gpRz * smoothstep( - 0.12, 0.5, gpNl ) * ( 0.35 + 0.65 * saturate( - dot( geometryViewDir, directLight.direction ) ) ) * gpVelo * 0.055 * vec3( 1.0, 0.93, 0.84 );
		// (and the light that comes through thin flesh)
		if ( gpFina > 0.01 && gpMm < 40.0 ) { float gpAt = saturate( 0.3 - gpNl ); reflectedLight.directDiffuse += directLight.color * gpCarne( max( 0.55 * gpMm + 0.45 * gpEsp + 0.6, gpEsp * 0.7 ) ) * gpAt * gpFina * vec3( 0.95, 0.44, 0.32 ) * RECIPROCAL_PI; }
	}`;
  // (the light of all that is round the person: with its own shine, by the way it comes from)
  const AMBIENTE = `#include <lights_fragment_maps>
	{
		float gpRas = 1.0 - saturate( dot( nonPerturbedNormal, geometryViewDir ) ); vec3 gpNs = normalize( mix( geometryNormal, nonPerturbedNormal, 0.85 * gpRas * gpRas ) );   // (seen along the skin each ripple of the relief was a white splinter of sky: there the form alone shines)
		gpNs = normalize( gpNs + geometryViewDir * max( 0.0, 0.08 - dot( gpNs, geometryViewDir ) ) );
		vec3 gpR = normalize( mix( reflect( - geometryViewDir, gpNs ), gpNs, 0.35 ) ), gpE2 = gpCeuV( gpR ) * RECIPROCAL_PI;
		vec3 gpDf = EnvironmentBRDF( gpNs, geometryViewDir, material.specularColor, 0.6, gpSeco ) * ( 1.0 - 0.3 * gpOleo ) + EnvironmentBRDF( gpNs, geometryViewDir, material.specularColor, 0.6, material.roughness ) * 0.6 * gpOleo;
		float gpHz = saturate( 1.0 + 1.2 * dot( gpR, nonPerturbedNormal ) ), gpNV = saturate( dot( gpNs, geometryViewDir ) );
		reflectedLight.indirectSpecular += gpE2 * ( gpDf * gpHz * gpCeuK * gpCeuK * gpFuro + pow( 1.0 - gpNV, 3.0 ) * gpVelo * gpCeuK * 0.05 );
		// (thin flesh is lit from behind by what is round it too)
		reflectedLight.indirectDiffuse += gpCeuV( - gpNm ) * RECIPROCAL_PI * gpCarne( gpC.r * 20.0 + 1.0 ) * vec3( 0.8, 0.45, 0.32 ) * gpFina * 0.3;
	}`;
  // (in a hollow the light has bounced from skin to skin: each bounce takes the blue and leaves the red)
  const COVA = `{
		vec3 al = min( material.diffuseColor * vec3( 1.15, 1.0, 0.95 ), vec3( 0.9 ) ); float a = pow( gpCeuK, 0.8 ); vec3 gpM3 = max( vec3( a ), ( ( a * ( 2.0404 * al - 0.3324 ) + ( - 4.7951 * al + 0.6417 ) ) * a + ( 2.7552 * al + 0.6903 ) ) * a );
		gpM3 = max( mix( gpM3, pow( gpM3, vec3( 0.92, 1.0, 1.02 ) ), 0.8 ), gpVinco * gpVa() ); reflectedLight.indirectDiffuse *= gpM3; reflectedLight.directDiffuse *= mix( vec3( 1.0 ), gpM3, 0.45 );
		reflectedLight.directSpecular = min( reflectedLight.directSpecular, vec3( 4.0 ) );
	}`;
  const REMENDOS = [
    ['v', '#include <common>', '#include <common>\nuniform vec4 gpOlho; varying float gpBorda; attribute float gpLa; attribute float gpZona; varying float vgLa; varying vec3 vgNz;\n'],
    ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvgLa = gpLa; { vec3 q = vec3( abs( position.x ), position.yz ) - gpOlho.xyz, w = vec3( normal.x * sign( position.x ), normal.yz ); gpBorda = ( 1.0 - smoothstep( 0.0165, 0.022, length( q ) ) ) * ( 1.0 - smoothstep( 0.0065, 0.0085, abs( q.y ) ) ) * ( 1.0 - smoothstep( 0.45, 0.80, dot( normalize( q ), w ) ) ); } if ( abs( gpZona - 1.0 ) < 0.5 ) gpBorda = - 1.0; { float y = position.y - gpOlho.y, x = abs( position.x ), l = abs( normal.x ), b = smoothstep( - 0.060, - 0.050, y ); vgNz.x = smoothstep( 0.30, 0.75, l ) * ( 1.0 - smoothstep( 0.015, 0.024, x ) ) * b * ( 1.0 - smoothstep( - 0.036, - 0.024, y ) ); vgNz.y = smoothstep( 0.22, 0.60, l ) * ( 1.0 - smoothstep( 0.0155, 0.0210, x ) ) * smoothstep( - 0.040, - 0.030, y ) * ( 1.0 - smoothstep( - 0.014, 0.0, y ) ) * ( 0.30 + 0.70 * smoothstep( 0.005, 0.0125, x ) ); vgNz.z = ( 1.0 - smoothstep( 0.0165, 0.0215, x ) ) * b * ( 1.0 - smoothstep( - 0.038, - 0.030, y ) ); }\n'], // (the edge of a lid: near the globe, and turned to the other lid, not outward. vgNz: the side of the nose's tip and wing; its wall above them, fuller toward the cheek; its base)
    ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra + PARS],
    ['f', '#include <map_fragment>', LE + '\n'],
    ['f', '#include <normal_fragment_maps>', RELEVO + '\n'],
    ['f', '#include <lights_physical_fragment>', MATERIA + '\n'],
    ['f', '#include <lights_fragment_maps>', AMBIENTE + '\n'],
    ['f', '#include <aomap_fragment>', COVA + '\n'],
    ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', ''],
    ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', DIRETA + '\n'],
    // (the light of a person, luz.js; the skin asks for the key's shade in its own way, and for each way it looks at by its softest relief)
    ...GP.acesaCom('gpDaLuz( gxWP, directLight.direction );'),
    ['l', 'irradiance += gpCeu( gxNW );', 'irradiance += gpCeuV( gpNr );'],
  ];
  // (qual: 'braco', the same matter on the arms and the hands, with their own three pictures: one person, one skin. What belongs to a face — the lids, the nose — finds nothing there)
  GP.materialDaPele = function (c, qual) {
    const X = c.THREE, d = c.pac('pelefig' + (qual || '') + ':' + c.quem), po = c.pac('peleporo'); if (!d || !po) return null; const u = { gpPele: { value: figura(X, d, 3) }, gpPv: { value: new X.Vector4(0, 1, c.quem === 'filha' ? 0.6 : 1, 1) }, gpOlho: { value: new X.Vector4(0, -9, 0, 0) }, gpFrente: { value: new X.Vector3(0, 0, 1) } }, ol = qual ? null : (c.pac('pele:' + c.quem) || {}).olho; if (!qual) c.uPele = u; if (ol) u.gpOlho.value.set((Math.abs(ol.e.c[0]) + Math.abs(ol.d.c[0])) / 2, (ol.e.c[1] + ol.d.c[1]) / 2, (ol.e.c[2] + ol.d.c[2]) / 2, 0);
    const m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, metalness: 0, normalMap: GP.poroDaPele || (GP.poroDaPele = figura(X, po, 0)) });
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, u); GP.remenda(sh, REMENDOS); }; m.customProgramCacheKey = () => 'gp:pele'; return m;
  };
  // (a painted globe, only while the eye hand has not brought its own)
  const globo = (c, e) => {
    const X = c.THREE, g = new X.SphereGeometry(e.r, 40, 60), p = g.attributes.position, fi = Math.asin(e.iris_r / e.r), C = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const f = Math.acos(Math.max(-1, Math.min(1, p.getY(i) / e.r))) / fi; const q = f < 0.36 ? [0.004, 0.004, 0.004] : f < 1 ? [0.075, 0.04, 0.02] : f < 1.12 ? [0.2, 0.16, 0.14] : [0.52, 0.46, 0.42]; C.set(q, i * 3); } g.setAttribute('color', new X.BufferAttribute(C, 3));
    const mt = new X.MeshStandardMaterial({ vertexColors: true, roughness: 0.12, metalness: 0 }); mt.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe]); }; mt.customProgramCacheKey = () => 'gp:pele-globo';
    const m = new X.Mesh(g, mt), a = new X.Vector3(...e.eixo), yaw = Math.atan2(a.x, a.z) + e.olhar[0] * Math.PI / 180, alto = Math.asin(a.y) + e.olhar[1] * Math.PI / 180; m.quaternion.setFromUnitVectors(new X.Vector3(0, 1, 0), new X.Vector3(Math.sin(yaw) * Math.cos(alto), Math.sin(alto), Math.cos(yaw) * Math.cos(alto))); m.position.set(...e.c); return m;
  };
  GP.poroDaPele = null;
  GP.parte('pele', {
    ordem: 10,
    faz(c) {
      const g = GP.malhaDaPele(c); if (!g) return null; const m = GP.materialDaPele(c); if (!m) { GP.erros.push('a pele de ' + c.quem + ' não tem as figuras (pele-fig-*.js, pele-poro.js)'); return null; }
      const o = new c.THREE.Mesh(g, m); o.name = 'pele'; o.updateMorphTargets(); const S = [o], d = c.pac('pele:' + c.quem); GP.dobroDe(c, o, d); if (!GP.partes.olho && d.olho) for (const k of ['e', 'd']) S.push(globo(c, d.olho[k])); return S;
    },
    cada(c) {
      const v = c.vida || {}, u = c.uPele; c.grupo.traverse(o => { if (o.name === 'pele') GP.vidaDaPele(o, c.vida); }); if (!u) return;
      u.gpPv.value.x = v.rubor || 0; u.gpOlho.value.w = Math.max(0, Math.min(1, ((v.pisca || 0) - 0.55) / 0.35));
    },
  });
})();
