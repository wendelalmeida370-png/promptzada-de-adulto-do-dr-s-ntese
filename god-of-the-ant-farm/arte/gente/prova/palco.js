// palco: o palco do protótipo «O pai e a filha» (planos/gente-e-bichos-contrato.md §10, portões 2 e 3) — duas pessoas dentro do motor do
// jogo, com a luz, as sombras e a curva de tom dele, e, no fundo cinza, mais nada desenhado: uma foto custa segundos. Quem o chama é o
// foto.js, ao lado, por um estúdio aberto (qa/visual/estudio.js): este arquivo roda na página do jogo.
//
// Cada mão traz a sua parte num arquivo que se registra — e que é relido do disco a cada pedido:
//   GP.pacote(nome, dados)          as malhas e as imagens de uma pessoa ou de uma parte (o formato é de quem as faz; GP.abre as lê)
//   GP.parte(nome, { ordem, faz(c), cada(c) })
//        faz(c) → um Object3D (ou uma lista) no quadro da pessoa: metros, +y para cima, o rosto para +z, o meio dos olhos em y = 1.700;
//        cada(c) antes de cada foto (a vida mínima: c.t em segundos). O material é sempre um MeshStandardMaterial remendado por
//        onBeforeCompile — só assim a luz do jogo (o sol, o céu, o volume de dentro, as chamas, o ar) chega nele —, com os remendos no
//        molde do js/nobre3d.js (N.remendos): cada um acha o seu lugar ou reclama (GP.remenda).
//   c = { G, THREE, quem: 'pai' | 'filha', grupo, t, pac: nome => dados, U: os uniformes divididos, nivel: 0 perto · 1 rua · 2 praça }
// A segunda sombra (a do rosto): o sol do jogo desenha a sombra da cidade inteira num quadro de um palmo por ponto, e um nariz não cabe
// nele. GP.sombra é uma figura só das duas pessoas, vista da luz que manda nelas (o sol; ou a chama mais forte), 1024 × 1024 em volta
// delas. Quem quer recebê-la junta GP.GLSL.sombra ao seu programa e os uniformes GP.U: gpSombra(ponto, normal) → quanto da luz que manda
// chega; gpEspessura(ponto, normal) → quantos metros de carne ou de cabelo ela atravessa até ali. Quem faz sombra diz com que material
// (o.userData.sombra: um MeshDepthMaterial com o recorte), ou nenhum (o.userData.semSombra).
(function () {
  const GP = window.__GP = window.__GP || { partes: {}, pacs: {}, grupos: {}, U: null, n: 0 };
  const CAMADA = 9; // (what is drawn on the neutral ground: only this layer — and the lights, that three.js takes by their layers too)
  const G = () => window.G, R3 = () => window.G.Realm, T = () => window.G.Realm.three();
  GP.CAMADA = CAMADA; GP.erros = [];
  GP.pacote = (nome, d) => { GP.pacs[nome] = d; };
  GP.parte = (nome, def) => { GP.partes[nome] = def; };
  // base64 → a typed array of the kind (Float32Array, Int16Array, Uint32Array…)
  GP.abre = (s, Tipo) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return Tipo && Tipo !== Uint8Array ? new Tipo(u.buffer, 0, Math.floor(u.length / Tipo.BYTES_PER_ELEMENT)) : u; };
  // a picture of a pack (a data URL) → a texture, decoded before the photograph is taken
  GP.imagem = (url, o) => { o = o || {}; const X = T(), im = new Image(); const t = new X.Texture(im); t.colorSpace = o.cor ? X.SRGBColorSpace : X.NoColorSpace; t.wrapS = t.wrapT = o.repete ? X.RepeatWrapping : X.ClampToEdgeWrapping; t.anisotropy = o.aniso || 8; t.flipY = !!o.vira; (GP.usa = GP.usa || []).push(t); GP.espera.push(new Promise((r, j) => { im.onload = () => { t.needsUpdate = true; r(); }; im.onerror = () => j(new Error('uma imagem do pacote não abriu')); })); im.src = url; return t; };
  GP.espera = GP.espera || [];
  // the patches of a program, each in its place or said out loud: [['v' | 'f' | 'p' (lights_physical_pars_fragment) | 'l' (lights_fragment_begin), the place, what goes there], …]
  GP.remenda = function (sh, R) {
    const X = T(); let P = X.ShaderChunk.lights_physical_pars_fragment, L = X.ShaderChunk.lights_fragment_begin, bad = 0;
    for (const [q, a, b] of R) { const s = q === 'v' ? sh.vertexShader : q === 'f' ? sh.fragmentShader : q === 'l' ? L : P; if (s.indexOf(a) < 0) { bad++; GP.erros.push('remendo sem lugar (' + q + '): ' + a.slice(0, 80)); continue; } const r = s.replace(a, () => b); if (q === 'v') sh.vertexShader = r; else if (q === 'f') sh.fragmentShader = r; else if (q === 'l') L = r; else P = r; }
    if (sh.fragmentShader.includes('float gpLonge(')) L = L.replace('getShadow( directionalShadowMap[ i ]', () => 'gpLonge( directionalShadowMap[ i ]');
    sh.fragmentShader = sh.fragmentShader.replace('#include <lights_physical_pars_fragment>', () => P).replace('#include <lights_fragment_begin>', () => L); return bad;
  };

  // ------------------------------ the second shadow ------------------------------
  const LADO = 1024;
  GP.GLSL = { sombra: `
uniform sampler2D gpMapa; uniform mat4 gpMat; uniform vec4 gpK; uniform vec4 gpLuz;
// gpK: 1 where there is one, the size of a point of the picture in metres, its depth in metres, how wide the light is (metres of light a metre away)
// gpLuz: the light that rules — its way (w = 0: the sun, or the moon) or its place (w = 1: a flame), of the world
vec3 gpUV( vec3 p ) { vec4 q = gpMat * vec4( p, 1.0 ); return q.xyz / q.w * 0.5 + 0.5; }
float gpGrao( vec2 p ) { return fract( 52.9829189 * fract( dot( p, vec2( 0.06711056, 0.00583715 ) ) ) ); }
// (a depth of the picture in metres: a flame's is not even — near it a hand's breadth is a tenth of the picture, and a cheek turned from it shaded itself in specks)
uniform vec2 gpNF; float gpZ( float q ) { return gpLuz.w > 0.5 ? gpNF.x * gpNF.y / ( gpNF.y - q * ( gpNF.y - gpNF.x ) ) : q * gpK.z; }
float gpMole = 1.0;   // (how wide the edge of a shade is at the least, in points of the picture: one, and its steps were a saw on a lip and a stair across the white of an eye — a skin and an eye ask for more)
float gpSombra( vec3 p, vec3 n ) {
	if ( gpK.x < 0.5 ) return 1.0;
	// (where the light skims a surface it asks from a little nearer to the lamp — by a flame almost a finger's breadth, by the sun a third of it: more, and the light came in under the nose —: the nose, the hair and the other one still stand before it, its own swellings do not)
	vec3 l = gpLuz.w > 0.5 ? normalize( gpLuz.xyz - p ) : gpLuz.xyz; float cs = dot( n, l );
	vec3 u = gpUV( p + n * gpK.y * 1.6 + l * ( gpLuz.w > 0.5 ? 0.009 : 0.0035 ) * ( 1.0 - smoothstep( 0.08, 0.42, cs ) ) ); if ( u.x <= 0.0 || u.y <= 0.0 || u.x >= 1.0 || u.y >= 1.0 || u.z >= 1.0 ) return 1.0;
	float z = gpZ( u.z ), pt = gpLuz.w > 0.5 ? gpK.y * z * 2.0 / ( gpNF.x + gpNF.y ) : gpK.y;   // (how deep it is, and how wide a point of the picture is there: metres)
	float a = gpGrao( gl_FragCoord.xy ) * 6.2831853, px = 1.0 / ${LADO}.0, b = 0.0, nb = 0.0; mat2 R = mat2( cos( a ), sin( a ), - sin( a ), cos( a ) );
	float viz = clamp( gpK.w * 0.12 / pt, max( 2.0, gpMole + 0.7 ), 24.0 );
	// (a neighbour of the picture is nearer to the lamp by the slope alone, and is no shade: each step aside is forgiven what the slope gives it)
	cs = clamp( cs, 0.10, 1.0 ); float rampa = min( sqrt( 1.0 - cs * cs ) / cs, 7.0 ) * pt;
	for ( int i = 0; i < 12; i ++ ) { float f = float( i ) + 0.5, r = sqrt( f / 12.0 ), t = f * 2.3999632; vec2 o = R * vec2( cos( t ), sin( t ) ) * r * viz * px; float d = gpZ( texture2D( gpMapa, u.xy + o ).r ); if ( d < z - 0.002 - r * viz * rampa ) { b += d; nb += 1.0; } }
	if ( nb < 0.5 ) return 1.0;   // (and what one look alone found is a hair or a lash: its shade comes in little by little, or it is a speck)
	float larg = clamp( ( z - b / nb ) * gpK.w / pt, gpMole, 26.0 ), s = 0.0;
	for ( int i = 0; i < 24; i ++ ) { float f = float( i ) + 0.5, r = sqrt( f / 24.0 ), t = f * 2.3999632; vec2 o = R * vec2( cos( t ), sin( t ) ) * r * larg * px; s += step( z - 0.002 - r * larg * max( rampa, pt * 0.35 ), gpZ( texture2D( gpMapa, u.xy + o ).r ) ); }
	return mix( 1.0, s / 24.0, smoothstep( 0.5, 3.5, nb ) );
}
float gpEspessura( vec3 p, vec3 n ) {
	if ( gpK.x < 0.5 ) return 1.0;
	vec3 u = gpUV( p - n * gpK.y * 1.5 ); float a = gpGrao( gl_FragCoord.xy + 17.0 ) * 6.2831853, s = 0.0, z = gpZ( u.z );
	for ( int i = 0; i < 6; i ++ ) { float t = a + float( i ) * 1.0471976; s += max( z - gpZ( texture2D( gpMapa, u.xy + vec2( cos( t ), sin( t ) ) * 2.5 / ${LADO}.0 ).r ), 0.0 ); }
	return s / 6.0;
}
uniform float gpLongo;
// (the game's own sun, over a person: only the shade of what stands more than two feet off — a house, a tree —, gathered from one still ring of soft looks. Its wide disc, turned at each cell of the land,
// found the person herself in the way and laid that turning over the face: a grain combed along the cheek, the sand of the evening)
float gpLonge( sampler2D m, vec2 size, float k, float bias, float radius, vec4 c ) {
	vec3 q = c.xyz / c.w; if ( q.x <= 0.0 || q.y <= 0.0 || q.x >= 1.0 || q.y >= 1.0 || q.z >= 1.0 ) return 1.0; float s = 0.0, z = q.z - gpLongo;
	for ( int i = 0; i < 9; i ++ ) { float r = sqrt( float( i ) / 8.0 ) * 2.6, t = float( i ) * 2.3999632; vec2 g = q.xy * size + vec2( cos( t ), sin( t ) ) * r - 0.5, f = fract( g ), a = ( floor( g ) + 0.5 ) / size, e = 1.0 / size;
		s += mix( mix( step( z, unpackRGBAToDepth( texture2D( m, a ) ) ), step( z, unpackRGBAToDepth( texture2D( m, a + vec2( e.x, 0.0 ) ) ) ), f.x ), mix( step( z, unpackRGBAToDepth( texture2D( m, a + vec2( 0.0, e.y ) ) ) ), step( z, unpackRGBAToDepth( texture2D( m, a + e ) ) ), f.x ), f.y ); }
	return mix( 1.0, s / 9.0, k );
}
// (how much of a light of three.js's own loop reaches the point past the two people themselves: only of the one the picture was drawn from. L: its way, of the view, as directLight.direction gives it)
float gpManda( vec3 p, vec3 n, vec3 L ) { vec3 w = ( vec4( L, 0.0 ) * viewMatrix ).xyz, m = gpLuz.w > 0.5 ? normalize( gpLuz.xyz - p ) : gpLuz.xyz; return dot( w, m ) > 0.996 ? gpSombra( p, n ) : 1.0; }
` };
  // (what every material of the stage joins to receive the second shadow: the patches of three.js's loops, after the game's own — js/ceu3d.js: gxWP, gxNW are the point and its normal in the world)
  GP.recebe = [
    ['l', 'directLight.color *= gxKS;', 'directLight.color *= gxKS * gpManda( gxWP, gxNW, directLight.direction );'],
    ['l', 'UNROLLED_LOOP_INDEX, gxWP, gxNW );', 'UNROLLED_LOOP_INDEX, gxWP, gxNW ) * gpManda( gxWP, gxNW, directLight.direction );'],
  ];
  function prepara() {
    const X = T(); if (GP.U) { GP.U.gpLongo = GP.U.gpLongo || { value: 0 }; GP.U.gpNF = GP.U.gpNF || { value: new X.Vector2(1, 2) }; return; } GP.U = { gpMapa: { value: null }, gpMat: { value: new X.Matrix4() }, gpK: { value: new X.Vector4() }, gpLuz: { value: new X.Vector4() }, gpT: { value: 0 }, gpLongo: { value: 0 }, gpNF: { value: new X.Vector2(1, 2) } };
    const d = new X.DepthTexture(LADO, LADO, X.UnsignedIntType); d.minFilter = d.magFilter = X.NearestFilter; GP.rt = new X.WebGLRenderTarget(LADO, LADO, { depthTexture: d, minFilter: X.NearestFilter, magFilter: X.NearestFilter }); GP.U.gpMapa.value = d;
    GP.cSol = new X.OrthographicCamera(-1, 1, 1, -1, 0.1, 4); GP.cFogo = new X.PerspectiveCamera(60, 1, 0.1, 8); GP.preto = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); GP.preto.colorWrite = false;
    GP.cena = new X.Scene();
  }
  // (drawn from the light that rules: the sun by day; in a hall the flame that gives most at the two faces, or the one named)
  function fazSombra(raiz, manda) {
    const X = T(), c = new X.Vector3(), r = 0.95; raiz.getWorldPosition(c); c.y += 1.5; const sun = R3().sun, U = GP.U; let cam; U.gpLongo.value = 0.6 / Math.max(1, sun.shadow.camera.far - sun.shadow.camera.near);
    let melhor = null, m = 0; if (manda !== 'sol') R3().scene().traverse(o => { if (!o.isPointLight || o.intensity <= 0.001) return; const p = o.getWorldPosition(new X.Vector3()), d2 = p.distanceToSquared(c); const w = o.intensity * o.color.getHSL({}).l / Math.max(0.2, d2); if (w > m) { m = w; melhor = p; } });
    if (melhor && (manda === 'fogo' || R3().sun.intensity < 0.35 || GP.dentro)) { cam = GP.cFogo; const d = Math.max(0.35, melhor.distanceTo(c)); cam.position.copy(melhor); cam.up.set(0, 1, 0); cam.lookAt(c); cam.near = Math.max(0.05, d - r); cam.far = d + r; cam.fov = Math.min(100, 2 * Math.atan(r / d) * 180 / Math.PI); cam.updateProjectionMatrix(); U.gpLuz.value.set(melhor.x, melhor.y, melhor.z, 1); U.gpNF.value.set(cam.near, cam.far); U.gpK.value.set(1, 2 * r / LADO, cam.far - cam.near, 0.40 / d); GP.chave = 'fogo'; }
    else { cam = GP.cSol; const d = new X.Vector3().subVectors(sun.position, sun.target.position).normalize(); cam.left = -r; cam.right = r; cam.top = r; cam.bottom = -r; cam.near = 0.1; cam.far = 4; cam.position.copy(c).addScaledVector(d, 2); cam.up.set(0, Math.abs(d.y) > 0.97 ? 0 : 1, Math.abs(d.y) > 0.97 ? 1 : 0); cam.lookAt(c); cam.updateProjectionMatrix(); U.gpLuz.value.set(d.x, d.y, d.z, 0); U.gpK.value.set(1, 2 * r / LADO, 3.9, 0.075); GP.chave = 'sol'; }   // (wider than the sun is, as a thin haze makes it: the shade a jaw throws a hand below it has no drawn edge)
    cam.updateMatrixWorld(true); U.gpMat.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); cam.layers.set(CAMADA);
    const rr = R3().renderer(), troca = []; raiz.traverse(o => { if (!o.isMesh) return; troca.push([o, o.material, o.visible]); if (o.userData.semSombra) o.visible = false; else o.material = o.userData.sombra || GP.preto; });
    const pai = raiz.parent, rt = rr.getRenderTarget(), ac = rr.shadowMap.autoUpdate; rr.shadowMap.autoUpdate = false; GP.cena.add(raiz); const antes = rr.toneMapping; rr.toneMapping = X.NoToneMapping; rr.setRenderTarget(GP.rt); rr.clear(true, true, false); rr.render(GP.cena, cam); rr.setRenderTarget(rt); rr.toneMapping = antes; rr.shadowMap.autoUpdate = ac; pai.add(raiz);
    for (const [o, mt, v] of troca) { o.material = mt; o.visible = v; }
  }

  // ------------------------------ the two people ------------------------------
  const BARRO = () => { const X = T(); return GP.barro || (GP.barro = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0 })); };
  GP.barroDe = BARRO; // (the clay of the first gate, for a mesh whose matter is not made yet)
  function monta(quem) {
    const X = T(), c = { G: G(), THREE: X, quem, t: 0, nivel: GP.pedido.nivel || 0, U: GP.U, pac: n => GP.pacs[n], barro: BARRO }; const g = c.grupo = new X.Group(); g.name = 'gp:' + quem;
    for (const [nome, d] of Object.entries(GP.partes).sort((a, b) => (a[1].ordem || 0) - (b[1].ordem || 0))) { if ((GP.pedido.sem || []).includes(nome)) continue; try { const o = d.faz(c); for (const m of Array.isArray(o) ? o : o ? [o] : []) g.add(m); } catch (e) { GP.erros.push(`a parte «${nome}» de ${quem} quebrou: ${(e.stack || e).toString().slice(0, 400)}`); } }
    const vistos = new Set(); g.traverse(o => { for (const m of [].concat(o.material || [], (o.userData && o.userData.sombra) || [])) { if (vistos.has(m) || m === GP.barro) continue; vistos.add(m); GP.usa.push(m); const k = m.customProgramCacheKey(), selo = GP.pedido.selo || ''; m.customProgramCacheKey = () => k + ':' + selo; } });
    g.traverse(o => { o.layers.enable(CAMADA); if (o.isMesh) { o.frustumCulled = false; if (!o.userData.semSombra) o.castShadow = true; o.receiveShadow = true; } }); GP.grupos[quem] = c; return g;
  }
  // (the grey sheet behind: a floor that turns up into a wall, the colour of a stone)
  function ciclorama() { const X = T(), P = []; for (let i = 0; i <= 24; i++) { const k = i / 24; let y, z; if (k < 0.35) { y = 0; z = 3 - k / 0.35 * 3.6; } else if (k < 0.6) { const a = (k - 0.35) / 0.25 * Math.PI / 2; y = 1.2 - Math.cos(a) * 1.2; z = -0.6 - Math.sin(a) * 1.2; } else { y = 1.2 + (k - 0.6) / 0.4 * 5; z = -1.8; } P.push([y, z]); }
    const g = new X.PlaneGeometry(14, 1, 1, 24), p = g.attributes.position; for (let i = 0; i <= 24; i++) for (let j = 0; j < 2; j++) { const q = i * 2 + j; p.setXYZ(q, j ? 7 : -7, P[i][0], P[i][1]); } g.computeVertexNormals(); const m = new X.Mesh(g, new X.MeshStandardMaterial({ color: 0x5b5a58, roughness: 0.95, metalness: 0, side: X.DoubleSide })); m.receiveShadow = true; m.layers.set(CAMADA); m.name = 'gp:ciclorama'; return m; }

  // (what the two cost, at the size and before the place of the photograph just taken: counted from the programs themselves, and timed with the last point read back, so that the card has really finished)
  function mede(calc, luzes, olha) {
    const r3 = R3(), rr = r3.renderer(), gl = rr.getContext(), L = [], N = { [gl.SAMPLER_2D]: 1, [gl.SAMPLER_CUBE]: 1, [gl.SAMPLER_2D_ARRAY]: 1, [gl.SAMPLER_3D]: 1, [gl.SAMPLER_2D_SHADOW]: 1, [gl.SAMPLER_CUBE_SHADOW]: 1 };
    for (const c of Object.values(GP.grupos)) { let T = 0, D = 0; c.grupo.traverse(m => { if (!m.isMesh) return; const g = m.geometry, n = (g.index ? g.index.count : g.attributes.position.count) / 3; T += n; D += 1; const p = rr.properties.get([].concat(m.material)[0]).currentProgram; let im = 0; const nomes = []; if (p) for (let k = 0; k < gl.getProgramParameter(p.program, gl.ACTIVE_UNIFORMS); k++) { const u = gl.getActiveUniform(p.program, k); if (N[u.type]) { im += u.size; nomes.push(u.name.replace('[0]', '') + (u.size > 1 ? '×' + u.size : '')); } } L.push(`${c.quem} nível ${c.nivel}  ${m.name || '?'}: ${Math.round(n)} triângulos, ${im} imagens (${nomes.join(' ')})`); }); L.push(`${c.quem} nível ${c.nivel}  AO TODO ${Math.round(T)} triângulos, ${D} desenhos (e outros tantos na sombra)`); }
    const px = new Uint8Array(4), t = q => { GP.raiz.visible = q; const V = []; for (let k = 0; k < 7; k++) { luzes(); olha(); const a = performance.now(); r3.frame(0.001, calc, 0); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); V.push(performance.now() - a); } V.sort((a, b) => a - b); return V[3]; };
    const a = t(false), b = t(true), a2 = t(false), b2 = t(true); GP.raiz.visible = true; const i = rr.getContext().getExtension('WEBGL_debug_renderer_info'); L.push(`o quadro (a mediana de 7, duas vezes): sem eles ${a.toFixed(0)} e ${a2.toFixed(0)} ms, com eles ${b.toFixed(0)} e ${b2.toFixed(0)} ms — ${i ? gl.getParameter(i.UNMASKED_RENDERER_WEBGL) : ''}`); return L;
  }

  // ------------------------------ a request ------------------------------
  // o = { arqs: [file URLs], fundo: 'cinza' | 'rua' | 'salao', hora, quem: ['pai', 'filha'], cams: [{ n, quem, grau, dist, fov, alto }], w, h, ss, q, t, manda, lugar: [x, z], sem: [part names], povo }
  GP.foto = async function (o) {
    // (each request with its own parts and packs, and nothing of the hand before it; and a program is the one of this very text: its name takes the seal of the files)
    GP.pedido = o; GP.erros = []; GP.partes = {}; GP.pacs = {}; const velhos = GP.usa || []; GP.usa = []; const g = G(), r3 = R3(), X = T(), E = window.__E, S = g.S, TL = g.Space.TILE; prepara();
    for (const u of o.arqs || []) await new Promise((r, j) => { const s = document.createElement('script'); s.src = u + '?' + (++GP.n); s.onload = r; s.onerror = () => j(new Error('não abriu ' + u)); document.head.append(s); s.remove(); });
    if (o.q && o.q !== r3.q) r3.setQuality(o.q);
    // (the place: before the palace, on the square; or in its hall, by the brazier. The studio makes the place whole there, in a small picture)
    const b = [...S.buildings.values()].find(x => x.type === 'palacio' && ((x.style || 'classico') === (o.povo || 'grego'))), M = b.w * TL, p = g.Space.planNow(b), D = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side], yaw = Math.atan2(D[0], D[1]), pl = g.Space.plinth(b);
    const noQuadro = (ox, oy, oz, y) => (x, z) => [ox + Math.cos(y) * x + Math.sin(y) * z, oy, oz - Math.sin(y) * x + Math.cos(y) * z]; GP.dentro = o.fundo === 'salao'; let lugar, vira;
    if (o.fundo === 'salao' || o.fundo === 'rua') {
      // (made again only when it is not there: another hand of the same studio may have gone to another palace since)
      const chave = [o.fundo, o.hora, o.povo, r3.q].join(), feito = () => GP.feito === chave && (o.fundo === 'salao' ? g.Sala3D.vestida(b.id) : g.Fachada3D.pronta(b));
      for (let k = 0; k < 3 && !feito(); k++) { await E.fotos({ povo: o.povo || 'grego', tipo: 'palacio', sala: 'trono', horas: [o.hora], cams: [o.fundo === 'rua' ? 'rua' : 'porta'], w: 320, h: 180, gente: 0, chuva: 0, ss: 1, max: 260 }); GP.feito = chave; } if (!feito()) GP.erros.push('o lugar não ficou vestido por inteiro: ' + chave); }
    if (o.fundo === 'salao') { const s = g.Sala3D.sala(b, p, p.rooms.find(m => m.fn === 'trono')), f = noQuadro(s.o[0], s.o[1], s.o[2], s.yaw); const fogo = s.itens.filter(i => /braseiro/.test(i.kind)).sort((a, c) => c.x - a.x)[0]; // (the fire before them and to one side, as a painter sits two people by a hearth: of the places round it, the one the eye sees them from freely, three metres and more away)
      const livre = (q, a, n) => { for (let d = 0; d <= n; d += 0.2) { const x = q[0] + Math.sin(a) * d, z = q[2] + Math.cos(a) * d; for (const l of [-0.45, 0, 0.45]) if (g.Interiors.cell(b, s.lv, x + Math.cos(a) * l - b.x * TL, z - Math.sin(a) * l - b.y * TL) !== g.Interiors.CELL.FLOOR) return d; } return n; };
      let bom = null; if (fogo && !o.lugar) { const F0 = f(fogo.x, fogo.z); for (let k = 0; k < 24; k++) for (const r of [1.15, 1.4]) for (const lado of [-0.85, 0.85]) { const q = f(fogo.x + Math.sin(k * Math.PI / 12) * r, fogo.z + Math.cos(k * Math.PI / 12) * r), a = Math.atan2(F0[0] - q[0], F0[2] - q[2]) + lado, d = livre(q, a, 4.4) - Math.hypot(q[0] - s.o[0], q[2] - s.o[2]) * 0.05; if (!bom || d > bom.d) bom = { d, q, a }; } }
      if (bom) { lugar = bom.q; vira = bom.a; } else { const L = o.lugar || [0, 1]; lugar = f(L[0], L[1]); vira = s.yaw; } }
    else { const f = noQuadro(b.x * TL + M / 2, pl.y0, b.y * TL + M / 2, yaw), L = o.lugar || [M * 0.1, M / 2 + 9]; lugar = f(L[0], L[1]); lugar[1] = g.Space.footAt(lugar[0] / TL, lugar[2] / TL); vira = yaw; }
    S.time = o.hora / 24; if (g.Atmos.flush) g.Atmos.flush();
    // the pair: side by side, a little turned to each other, or one alone in the middle
    const sc = r3.scene(); if (GP.raiz) { sc.remove(GP.raiz); GP.raiz.traverse(m => { if (m.geometry) m.geometry.dispose(); }); } GP.raiz = new X.Group(); GP.raiz.name = 'gp:palco'; GP.grupos = {}; sc.add(GP.raiz); GP.raiz.position.set(...lugar); GP.raiz.rotation.y = vira + (o.gira || 0) * Math.PI / 180;
    const quem = o.quem && o.quem.length ? o.quem : ['pai', 'filha']; quem.forEach((q, i) => { const m = monta(q); if (quem.length > 1) { m.position.x = (i - (quem.length - 1) / 2) * 0.50; m.rotation.y = (i ? -1 : 1) * (o.encara ? o.encara * Math.PI / 180 : 0.30); m.position.y = q === 'filha' ? -0.085 : 0; } GP.raiz.add(m); });
    if (GP.espera.length) { await Promise.all(GP.espera); GP.espera = []; }
    if (o.fundo === 'cinza') { const cic = ciclorama(); GP.raiz.add(cic); cic.rotation.y = -GP.raiz.rotation.y + GP.raiz.rotation.y; }
    sc.updateMatrixWorld(true); const cam = r3.camera(), camadas = cam.layers.mask, ren = g.Post3D && g.Post3D.render, cover = g.Ceu.cover, out = []; const calc = { X: lugar[0], Y: lugar[1], Z: lugar[2] };
    let custo = null; const luzes = () => sc.traverse(l => { if (l.isLight) l.layers.enable(CAMADA); });
    // (dry weather for the photograph: a shower that passes over the town drew its streaks round the eye, and one lay on a forehead like a scratch)
    const chove = g.Nature && g.Nature.rainAt, molha = S.weather ? S.weather.rain : 0; if (chove) g.Nature.rainAt = () => 0; if (S.weather) S.weather.rain = 0;
    try {
      if (o.fundo === 'cinza') { cam.layers.set(CAMADA); g.Ceu.cover = () => 0; } else cam.layers.enable(CAMADA);
      // (hoje=1: two of the game's people of today, of this very town, stand by the pair for the photograph — put there for the drawing's eyes alone, and given back)
      const vizinhos = []; if (o.hoje) { const ld = GP.raiz.rotation.y, gr = [...S.villagers.values()].filter(v => v.age >= 18 && !v.held && !v.aboard && !v.ug); const h = gr.filter(v => v.g === 'm' && !/guerr|sold|capit/.test(v.role || '')).sort((x, y) => Math.abs(x.age - 58) - Math.abs(y.age - 58))[0] || gr[0], m = gr.filter(v => v !== h && v.g === 'f' && !/guerr|sold|capit/.test(v.role || '')).sort((x, y) => Math.abs(x.age - 30) - Math.abs(y.age - 30))[0] || gr[1];
        for (const [v, x] of [[h, -1.05], [m, 1.05]]) { if (!v) continue; const f = {}; for (const k of ['x', 'y', 'px', 'py', 'inside', 'task', 'act', 'path', 'sleeping', 'z', 'moving', 'fx', 'fy', 'vx', 'vy']) f[k] = v[k]; vizinhos.push([v, f, (lugar[0] + Math.cos(ld) * x) / TL, (lugar[2] - Math.sin(ld) * x) / TL, ld - Math.sign(x) * 0.35]); } GP.erros.push(...(vizinhos.length < 2 ? ['ninguém de hoje para o lado deles'] : [])); }
      // (and they stand still: the little things an idle person does — a hand to the brow — come by the world's clock, and made this photograph another one each time)
      const semG = E.semGente, seguros = [], An = g.Anim3D, rosto = An && An.face, ocio = An && An.ocioAt; if (vizinhos.length) { E.semGente = false; if (ocio) An.ocioAt = () => null; An.face = function (s, v, ...r) { const q = vizinhos.find(k => k[0] === v); if (!q) return rosto.call(this, s, v, ...r); s.yawV = 0; return (s.yaw = Math.PI / 2 - q[4]); }; for (const v of S.villagers.values()) if (!v.held && !vizinhos.some(q => q[0] === v)) { v.held = 1; seguros.push(v); } for (const [v, , x, y, r] of vizinhos) Object.assign(v, { x, y, inside: 0, task: null, act: null, path: null, sleeping: false, z: 0, moving: false, fx: Math.sin(r), fy: Math.cos(r) }); }
      try { for (const [i, c0] of (o.cams || []).entries()) {
        GP.pose = c0.vida || o.vida || '';
        const t0 = performance.now(), so = GP.grupos[c0.quem], alvo = new X.Vector3(0, 1.66 + (c0.alto || 0), 0.02); if (so) alvo.applyMatrix4(so.grupo.matrixWorld); else alvo.applyMatrix4(GP.raiz.matrixWorld);
        const a = (c0.grau || 0) * Math.PI / 180 + GP.raiz.rotation.y + (so ? so.grupo.rotation.y : 0), t = c0.tomba === undefined ? 0.03 : c0.tomba; const olho = alvo.clone().add(new X.Vector3(Math.sin(a) * Math.cos(t), Math.sin(t), Math.cos(a) * Math.cos(t)).multiplyScalar(c0.dist || 1));
        const olha = () => { cam.position.copy(olho); cam.lookAt(alvo); cam.fov = c0.fov || 30; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); };
        for (const c of Object.values(GP.grupos)) { c.t = (o.t || 0) + (c0.t || 0); c.olho = olho; } GP.U.gpT.value = (o.t || 0) + (c0.t || 0);
        for (const [nome, d] of Object.entries(GP.partes)) if (d.cada) for (const c of Object.values(GP.grupos)) try { d.cada(c); } catch (e) { GP.erros.push(`«${nome}».cada: ${e.message}`); }
        if (ren) g.Post3D.render = () => true; E.tam(320, 180); for (let j = 0; j < (i ? 2 : vizinhos.length ? 24 : 8); j++) { luzes(); olha(); r3.frame(0.033, calc, 4); } if (ren) g.Post3D.render = ren; const ss = o.ss || 1; E.tam(o.w * ss, o.h * ss);
        GP.raiz.updateMatrixWorld(true); fazSombra(GP.raiz, o.manda); olha(); luzes(); r3.frame(0.001, calc, 0);
        let tela = r3.canvas(); if (ss > 1) { const k = document.createElement('canvas'); k.width = o.w; k.height = o.h; const x = k.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(tela, 0, 0, o.w, o.h); tela = k; }
        const inf = r3.memory(); out.push({ n: c0.n, png: tela.toDataURL('image/png'), ms: Math.round(performance.now() - t0), tris: inf.tris, calls: inf.calls, chave: GP.chave });
        if (o.mede && !i) custo = mede(calc, luzes, olha);
      } } finally { if (rosto) g.Anim3D.face = rosto; if (ocio) g.Anim3D.ocioAt = ocio; for (const v of seguros) v.held = null; for (const [v, f] of vizinhos) Object.assign(v, f); E.semGente = semG; }
    } finally { for (const m of velhos) if (m !== GP.barro) m.dispose(); cam.layers.mask = camadas; g.Ceu.cover = cover; if (chove) g.Nature.rainAt = chove; if (S.weather) S.weather.rain = molha; if (ren) g.Post3D.render = ren; E.tam(320, 180); sc.remove(GP.raiz); }
    const me = JSON.stringify(g.modErr || {}); return JSON.stringify({ custo, fotos: out, erros: GP.erros.concat(me === '{}' ? [] : ['módulo: ' + me]) });
  };
})();
