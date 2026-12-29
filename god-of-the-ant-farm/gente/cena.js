// cena.js: o palco da gente nova, a luz dela e as partes, na ordem do prova.json — feito pelo arte/gente/prova/publica.py: não se escreve à mão.
// palco · luz · pele-malha · pele · bracos · vida · fios · pano · miudezas · olho
window.__GP.lista = {"pc":[["pc-1.js",8364680],["pc-2.js",6754382]],"fone":[["fone-1.js",5893180]]}; window.__GP.selo = "3d642335";
// ================= palco.js ================= 3a5aee05459c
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
// A luz da gente (a segunda sombra, a chave, a sombra que tem cor) é o luz.js, ao lado, que o foto.js manda junto: cada material o recebe
// inteiro com GP.GLSL.sombra, GP.recebe e GP.U. Quem faz sombra diz com que material (o.userData.sombra: um MeshBasicMaterial ou um
// MeshDepthMaterial com o recorte), ou nenhum (o.userData.semSombra).
// O par está como as mãos o puseram (mao.LUGAR, arte/gente/mao.py): lado a lado, ele com x = -0,260 m e virado 0,16 rad para ela, ela o
// espelho; os olhos dos dois a 1,700 m. A mão dela só cai no braço dele assim: quem os quiser mais virados (encara=) fotografa sem os braços.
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
  // the patches of a program, each in its place or said out loud: [['v' | 'f' | 'p' (lights_physical_pars_fragment) | 'l' (lights_fragment_begin) | 'm' (lights_fragment_maps), the place, what goes there], …]
  GP.remenda = function (sh, R) {
    const X = T(); let P = X.ShaderChunk.lights_physical_pars_fragment, L = X.ShaderChunk.lights_fragment_begin, M = X.ShaderChunk.lights_fragment_maps, bad = 0;
    for (const [q, a, b] of R) { const s = q === 'v' ? sh.vertexShader : q === 'f' ? sh.fragmentShader : q === 'l' ? L : q === 'm' ? M : P; if (s.indexOf(a) < 0) { bad++; GP.erros.push('remendo sem lugar (' + q + '): ' + a.slice(0, 80)); continue; } const r = s.replace(a, () => b); if (q === 'v') sh.vertexShader = r; else if (q === 'f') sh.fragmentShader = r; else if (q === 'l') L = r; else if (q === 'm') M = r; else P = r; }
    if (sh.fragmentShader.includes('float gpLonge(')) L = L.replace('getShadow( directionalShadowMap[ i ]', () => 'gpLonge( directionalShadowMap[ i ]');
    sh.fragmentShader = sh.fragmentShader.replace('#include <lights_physical_pars_fragment>', () => P).replace('#include <lights_fragment_begin>', () => L).replace('#include <lights_fragment_maps>', () => M); return bad;
  };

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
    L.push(`na folha da sombra, os que se fotografam: ${Math.round((GP.luz && GP.luz.lanca) || 0)} triângulos, dezasseis vezes de perto, quatro de longe`);
    const px = new Uint8Array(4), t = q => { GP.raiz.visible = q; const V = []; for (let k = 0; k < 7; k++) { luzes(); olha(); const a = performance.now(); r3.frame(0.001, calc, 0); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); V.push(performance.now() - a); } V.sort((a, b) => a - b); return V[3]; };
    const a = t(false), b = t(true), a2 = t(false), b2 = t(true); GP.raiz.visible = true; const i = rr.getContext().getExtension('WEBGL_debug_renderer_info'); L.push(`o quadro (a mediana de 7, duas vezes): sem eles ${a.toFixed(0)} e ${a2.toFixed(0)} ms, com eles ${b.toFixed(0)} e ${b2.toFixed(0)} ms — ${i ? gl.getParameter(i.UNMASKED_RENDERER_WEBGL) : ''}`); return L;
  }

  // ------------------------------ the place ------------------------------
  // LUGAR: where each of the two stands in the pair's own frame, and how far turned (metres, radians): mao.LUGAR of the arms' sculptor
  const LUGAR = GP.LUGAR = { pai: [-0.260, 0.16], filha: [0.260, -0.16] };
  const FR = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }, noQuadro = (ox, oy, oz, y) => (x, z) => [ox + Math.cos(y) * x + Math.sin(y) * z, oy, oz - Math.sin(y) * x + Math.cos(y) * z];
  // (a room of any building of the world — the throne's, if none is named —, or the ground before its front: made whole there by the studio, in a small picture, and again only when it is not there: another hand of the same
  // studio may have gone to another palace since)
  async function vai(o) {
    const g = G(), r3 = R3(), S = g.S, TL = g.Space.TILE, E = window.__E, dentro = o.fundo === 'salao', tipo = o.tipo || 'palacio', b = o.id ? S.buildings.get(+o.id) : [...S.buildings.values()].find(x => x.type === tipo && (x.style || 'classico') === (o.povo || 'grego')); if (!b) throw new Error(`o palco não tem ${tipo} ${o.povo || ''} ${o.id || ''}`);
    const p = g.Space.planNow(b), D = FR[p.side], yaw = Math.atan2(D[0], D[1]), sala = o.sala || (tipo === 'palacio' && !o.id ? 'trono' : ''), room = dentro ? p.rooms.find(m => (sala ? m.fn === sala : true)) : null; if (dentro && !room) throw new Error(`${b.type} #${b.id} não tem «${sala}» (tem ${[...new Set(p.rooms.map(q => q.fn))].join(', ')})`);
    if (o.fundo !== 'cinza') { const chave = [o.fundo, b.id, room && room.fn, o.hora, r3.q].join(), feito = () => GP.feito === chave && (dentro ? (b.type === 'palacio' ? g.Sala3D.vestida(b.id) : g.Build3D.isOpen(b.id)) : b.type !== 'palacio' || g.Fachada3D.pronta(b));
      for (let k = 0; k < 3 && !feito(); k++) { await E.fotos({ id: b.id, povo: b.style || 'classico', tipo: b.type, sala: room ? room.fn : 'trono', horas: [o.hora], cams: [dentro ? 'porta' : 'rua'], w: 320, h: 180, gente: 0, chuva: 0, ss: 1, max: 260 }); GP.feito = chave; } if (!feito()) GP.erros.push('o lugar não ficou vestido por inteiro: ' + chave); }
    if (dentro) { const s = g.Sala3D.sala(b, p, room), L = o.lugar || [0, 1]; return { p: noQuadro(s.o[0], s.o[1], s.o[2], s.yaw)(L[0], L[1]), vira: s.yaw }; }
    const X0 = b.x * TL + b.w * TL / 2, Z0 = b.y * TL + b.h * TL / 2, M = (p.side === 'E' || p.side === 'W' ? b.w : b.h) * TL, L = o.lugar || (b.type === 'palacio' ? [M * 0.1, M / 2 + 9] : [0, M / 2 + 3]), q = noQuadro(X0, 0, Z0, yaw)(L[0], L[1]); q[1] = g.Space.footAt(q[0] / TL, q[2] / TL); return { p: q, vira: yaw };
  }

  // THE GROUND ONE SEES, under a point of the world: the soles stand on it, not on the storey the walls stand on (the mosaic of the Greek throne room lies 21 mm over that, and buried the shoes). The highest solid thing that faces up, from six
  // centimetres over the ground they were told to three under it; null: none there
  GP.chaoQueSeVe = function (x, y, z) {
    const X = T(), rc = new X.Raycaster(new X.Vector3(x, y + 0.06, z), new X.Vector3(0, -1, 0), 0, 0.09), n = new X.Vector3(), c = new X.Box3(), p = new X.Vector3(); let alto = null; rc.layers.enableAll();
    R3().scene().traverseVisible(o => { if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || !o.geometry.attributes.position || !o.geometry.boundingSphere && o.frustumCulled === false) return; const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); c.copy(g.boundingBox).applyMatrix4(o.matrixWorld).expandByScalar(0.001);
      if (!rc.ray.intersectBox(c, p) || c.max.y < y - 0.03) return; for (const h of rc.intersectObject(o, false)) { const m = [].concat(o.material)[h.face.materialIndex || 0] || {}; if (m.transparent || m.depthWrite === false || m.visible === false) continue; n.copy(h.face.normal).transformDirection(o.matrixWorld); if (n.y > 0.7 && (alto === null || h.point.y > alto)) alto = h.point.y; } });
    return alto;
  };

  // ------------------------------ a request ------------------------------
  // o = { arqs: [file URLs], fundo: 'cinza' | 'rua' | 'salao', povo, tipo, id, sala (of which building, and which of its rooms), hora, quem: ['pai', 'filha'], cams: [{ n, quem, grau, dist, fov, alto }], w, h, ss, q, t, manda, lugar: [x, z], gira, sem: [part names] }
  GP.foto = async function (o) { const deles = GP.U; GP.pedido = o; GP.erros = []; GP.preparaLuz(); try { return await fotografa(o); } finally { GP.apagaLuz(); GP.U = deles; } }; // (its own light, and nothing left of it: another version of these files may share the studio)
  async function fotografa(o) {
    // (each request with its own parts and packs, and nothing of the hand before it; and a program is the one of this very text: its name takes the seal of the files)
    GP.partes = {}; GP.pacs = {}; const velhos = GP.usa || []; GP.usa = []; const g = G(), r3 = R3(), X = T(), E = window.__E, S = g.S, TL = g.Space.TILE;
    for (const u of o.arqs || []) await new Promise((r, j) => { const s = document.createElement('script'); s.src = u + '?' + (++GP.n); s.onload = r; s.onerror = () => j(new Error('não abriu ' + u)); document.head.append(s); s.remove(); });
    if (o.q && o.q !== r3.q) r3.setQuality(o.q);
    const { p: lugar, vira } = await vai(o); GP.dentro = o.fundo === 'salao'; S.time = o.hora / 24; if (g.Atmos.flush) g.Atmos.flush();
    // the pair: side by side, or one alone in the middle
    const sc = r3.scene(); if (GP.raiz) { sc.remove(GP.raiz); GP.raiz.traverse(m => { if (m.geometry) m.geometry.dispose(); if (m.userData.dobro) m.userData.dobro.dispose(); }); } GP.raiz = new X.Group(); GP.raiz.name = 'gp:palco'; GP.grupos = {}; sc.add(GP.raiz); GP.raiz.position.set(...lugar); GP.raiz.rotation.y = vira + (o.gira || 0) * Math.PI / 180;
    const quem = o.quem && o.quem.length ? o.quem : ['pai', 'filha']; for (const q of quem) { const m = monta(q); if (quem.length > 1) { m.position.x = LUGAR[q][0]; m.rotation.y = o.encara ? Math.sign(LUGAR[q][1]) * o.encara * Math.PI / 180 : LUGAR[q][1]; } GP.raiz.add(m); }
    if (GP.espera.length) { await Promise.all(GP.espera); GP.espera = []; }
    // (the two stand on one ground: the mean of what is seen under each — they touch, and none may be lifted alone)
    let pisa = ''; if (o.fundo !== 'cinza') { sc.updateMatrixWorld(true); GP.raiz.visible = false; const A = Object.values(GP.grupos).map(c => { const p = new X.Vector3().setFromMatrixPosition(c.grupo.matrixWorld); return GP.chaoQueSeVe(p.x, lugar[1], p.z); }); GP.raiz.visible = true; const B = A.filter(y => y !== null); if (B.length) GP.raiz.position.y = B.reduce((a, y) => a + y, 0) / B.length;
      pisa = `o chão que se vê está ${B.map(y => ((y - lugar[1]) * 1000).toFixed(1)).join(' e ')} mm acima do que o lugar diz${B.length < A.length ? ' (debaixo de um deles não se achou nenhum)' : ''}`; }
    if (o.fundo === 'cinza') GP.raiz.add(ciclorama());
    sc.updateMatrixWorld(true); const cam = r3.camera(), camadas = cam.layers.mask, ren = g.Post3D && g.Post3D.render, cover = g.Ceu.cover, out = []; const calc = { X: lugar[0], Y: lugar[1], Z: lugar[2] };
    let custo = null; const luzes = () => sc.traverse(l => { if (l.isLight) l.layers.enable(CAMADA); });
    // (dry weather for the photograph: a shower that passes over the town drew its streaks round the eye, and one lay on a forehead like a scratch)
    const chove = g.Nature && g.Nature.rainAt, molha = S.weather ? S.weather.rain : 0; if (chove) g.Nature.rainAt = () => 0; if (S.weather) S.weather.rain = 0;
    // (nor any beast about: the world stands still for the photograph, and a goose hung in the air behind his head)
    const bichos = []; for (const a of S.animals.values()) if (!a.held && Math.hypot(a.x * TL - lugar[0], a.y * TL - lugar[2]) < 45) { bichos.push([a, a.held]); a.held = 1; }
    try {
      if (o.fundo === 'cinza') { cam.layers.set(CAMADA); g.Ceu.cover = () => 0; } else cam.layers.enable(CAMADA);
      // (hoje=1: two of the game's people of today, of this very town, stand by the pair for the photograph — put there for the drawing's eyes alone, and given back)
      const vizinhos = []; if (o.hoje) { const ld = GP.raiz.rotation.y, gr = [...S.villagers.values()].filter(v => v.age >= 18 && !v.held && !v.aboard && !v.ug); const h = gr.filter(v => v.g === 'm' && !/guerr|sold|capit/.test(v.role || '')).sort((x, y) => Math.abs(x.age - 58) - Math.abs(y.age - 58))[0] || gr[0], m = gr.filter(v => v !== h && v.g === 'f' && !/guerr|sold|capit/.test(v.role || '')).sort((x, y) => Math.abs(x.age - 30) - Math.abs(y.age - 30))[0] || gr[1];
        for (const [v, x] of [[h, -1.05], [m, 1.05]]) { if (!v) continue; const f = {}; for (const k of ['x', 'y', 'px', 'py', 'inside', 'task', 'act', 'path', 'sleeping', 'z', 'moving', 'fx', 'fy', 'vx', 'vy']) f[k] = v[k]; vizinhos.push([v, f, (lugar[0] + Math.cos(ld) * x) / TL, (lugar[2] - Math.sin(ld) * x) / TL, ld - Math.sign(x) * 0.35]); } GP.erros.push(...(vizinhos.length < 2 ? ['ninguém de hoje para o lado deles'] : [])); }
      // (and they stand still: the little things an idle person does — a hand to the brow — come by the world's clock, and made this photograph another one each time)
      const semG = E.semGente, seguros = [], An = g.Anim3D, rosto = An && An.face, ocio = An && An.ocioAt; if (vizinhos.length) { E.semGente = false; if (ocio) An.ocioAt = () => null; An.face = function (s, v, ...r) { const q = vizinhos.find(k => k[0] === v); if (!q) return rosto.call(this, s, v, ...r); s.yawV = 0; return (s.yaw = Math.PI / 2 - q[4]); }; for (const v of S.villagers.values()) if (!v.held && !vizinhos.some(q => q[0] === v)) { v.held = 1; seguros.push(v); } for (const [v, , x, y, r] of vizinhos) Object.assign(v, { x, y, inside: 0, task: null, act: null, path: null, sleeping: false, z: 0, moving: false, fx: Math.sin(r), fy: Math.cos(r) }); }
      try {
        // (the light of the shade is what is seen round the two, and the game draws only what its own eye has before it: looked at first from twelve paces with a narrow lens, the street had lost its houses and the shade was red. So the first look is always the same one, near and wide, and the photographs keep it)
        if (o.fundo !== 'cinza') { const alvo = new X.Vector3(0, 1.4, 0).applyMatrix4(GP.raiz.matrixWorld), olho = new X.Vector3(0, 1.8, 2.4).applyMatrix4(GP.raiz.matrixWorld), olha = () => { cam.position.copy(olho); cam.lookAt(alvo); cam.fov = 75; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); };
          if (ren) g.Post3D.render = () => true; E.tam(320, 180); for (let j = 0; j < (vizinhos.length ? 24 : 8); j++) { luzes(); olha(); r3.frame(0.033, calc, 4); } if (ren) g.Post3D.render = ren; GP.raiz.updateMatrixWorld(true); GP.acende({ raiz: GP.raiz, corpos: Object.values(GP.grupos).map(c => c.grupo), olho, alvo, fov: 75, cinza: false, dentro: GP.dentro, manda: o.manda, nivel: o.nivel }); }
        for (const [i, c0] of (o.cams || []).entries()) {
        GP.pose = c0.vida || o.vida || '';
        const t0 = performance.now(), so = GP.grupos[c0.quem], alvo = new X.Vector3(0, 1.66 + (c0.alto || 0), 0.02); if (so) alvo.applyMatrix4(so.grupo.matrixWorld); else alvo.applyMatrix4(GP.raiz.matrixWorld);
        const a = (c0.grau || 0) * Math.PI / 180 + GP.raiz.rotation.y + (so ? so.grupo.rotation.y : 0), t = c0.tomba === undefined ? 0.03 : c0.tomba; const olho = alvo.clone().add(new X.Vector3(Math.sin(a) * Math.cos(t), Math.sin(t), Math.cos(a) * Math.cos(t)).multiplyScalar(c0.dist || 1));
        const olha = () => { cam.position.copy(olho); cam.lookAt(alvo); cam.fov = c0.fov || 30; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); };
        for (const c of Object.values(GP.grupos)) { c.t = (o.t || 0) + (c0.t || 0); c.olho = olho; } GP.U.gpT.value = (o.t || 0) + (c0.t || 0);
        for (const [nome, d] of Object.entries(GP.partes)) if (d.cada) for (const c of Object.values(GP.grupos)) try { d.cada(c); } catch (e) { GP.erros.push(`«${nome}».cada: ${e.message}`); }
        if (ren) g.Post3D.render = () => true; E.tam(320, 180); for (let j = 0; j < (i ? 2 : vizinhos.length ? 24 : 8); j++) { luzes(); olha(); r3.frame(0.033, calc, 4); } if (ren) g.Post3D.render = ren; const ss = o.ss || 1; E.tam(o.w * ss, o.h * ss);
        GP.raiz.updateMatrixWorld(true); const luz = GP.acende({ raiz: GP.raiz, corpos: Object.values(GP.grupos).map(c => c.grupo), olho, alvo, fov: c0.fov || 30, cinza: o.fundo === 'cinza', dentro: GP.dentro, manda: o.manda, nivel: o.nivel }); olha(); luzes(); r3.frame(0.001, calc, 0);
        let tela = r3.canvas(); if (ss > 1) { const k = document.createElement('canvas'); k.width = o.w; k.height = o.h; const x = k.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(tela, 0, 0, o.w, o.h); tela = k; }
        const inf = r3.memory(); out.push({ n: c0.n, png: tela.toDataURL('image/png'), ms: Math.round(performance.now() - t0), tris: inf.tris, calls: inf.calls, chave: GP.chave, luz: pisa ? luz.concat(pisa) : luz });
        if (o.mede && !i) custo = mede(calc, luzes, olha);
      } } finally { if (rosto) g.Anim3D.face = rosto; if (ocio) g.Anim3D.ocioAt = ocio; for (const v of seguros) v.held = null; for (const [v, f] of vizinhos) Object.assign(v, f); E.semGente = semG; }
    } finally { for (const m of velhos) if (m !== GP.barro) m.dispose(); cam.layers.mask = camadas; g.Ceu.cover = cover; if (chove) g.Nature.rainAt = chove; if (S.weather) S.weather.rain = molha; for (const [a, k] of bichos) a.held = k; if (ren) g.Post3D.render = ren; E.tam(320, 180); sc.remove(GP.raiz); }
    const me = JSON.stringify(g.modErr || {}); return JSON.stringify({ custo, fotos: out, erros: GP.erros.concat(me === '{}' ? [] : ['módulo: ' + me]) });
  }
  GP.monta = monta; GP.mede = mede; // (publica.py: the game puts the two together itself, js/gente-cena.js)
})();
// ================= luz.js ================= a226a71b9a17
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
  const LADO = 512, FILA = GP.leve ? 2 : 4, LUZES = FILA * FILA, CHAMAS = 3; // (one small picture of the shade's sheet, in points; how many to a side of it; the small lights the key is made of — four of them for who is seen from the street or farther: LUZ.longe; the flames a person is lit by)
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
// ================= pele-malha.js ================= 7202fda4a0c9
// pele-malha: a malha da pele que o malha.py escreveu (pac/pele-<pessoa>.js), pronta para quem lhe dá matéria. Traz duas coisas:
//   GP.malhaDaPele(c)   → a geometria da pessoa no nível de c.nivel: position, normal, uv, tangent, gpZona (0 pele, 1 lábio, 2 borda da
//                         pálpebra, 3 canto rosado, 4 narina, 5 couro cabeludo, 6 orelha, 7 pescoço), e as formas como alvos com nome
//                         (pisca1, pisca2, pisca3: o arco sobre o globo; olha_baixo, sorriso, respira), a posição e a normal, relativas.
//   GP.malhaDe(c, 'bracos')   os braços e as mãos (bracos-<pessoa>.js), do mesmo modo; as formas são só as do giro dos ombros (bracos.js); gpZona: 0 pele, 8 unha, 9 lua da
//                         unha, 10 palma, 11 costas da mão, 12 nó dos dedos, 13 veia; userData.bracos: que triângulos são de cada braço.
//                         (É outra porta porque a vida.js põe o sorriso por cima da malhaDaPele, e essa é só da cabeça.)
//   GP.vidaDaPele(malha, c.vida)   põe nela o piscar, o olhar para baixo, o sorriso e a respiração do momento (chama-se no `cada`).
//   GP.relevoDaPele(c)  → a figura do relevo (a normal na tangente), a que o campo tem e os triângulos não; GP.relevoDe(c, 'bracos') a dos braços.
// O v da uv cresce para baixo no quadro: a linha 0 de uma figura do assado é v = 0, e a textura vai sem virar (flipY = false).
// E a parte «pele» em barro, com o relevo e um globo liso no lugar do olho enquanto ninguém traz o seu: é trocada pela da mão da pele.
(function () {
  const GP = window.__GP, FORMAS = ['pisca1', 'pisca2', 'pisca3', 'olha_baixo', 'sorriso', 'respira'];
  // THE BREATH, for all that lies on the breast — the wool, the string of beads —: the way a point of the skin goes when the breath is taken in (metres, c.vida.respira times), the very sum of formas.py (respira), and under the skin's edge the breast
  // that swells, gone at the cord. With a breath of its own the wool stayed behind the shoulders, and the skin came through it
  GP.GLSL.sopro = `
vec3 gpSopro( vec3 p, float cinto ) {
	vec3 q = ( p - vec3( 0.0, 1.7, 0.0 ) ) / 0.93; float a = abs( q.x ), f = smoothstep( - 0.055, 0.020, q.z ), o = 1.0 - smoothstep( - 0.196, - 0.140, q.y ), c = ( q.y + 0.178 + 0.02 * a ) / 0.013; c = exp( - c * c ) * smoothstep( 0.006, 0.024, a ) * f;
	vec3 e = ( p - vec3( 0.0, 1.36, 0.06 ) ) / vec3( 0.20, 0.17, 0.16 );
	return 0.00093 * smoothstep( cinto, cinto + 0.24, p.y ) * vec3( sign( q.x ) * 0.5 * o * smoothstep( 0.04, 0.13, a ), 1.9 * o * ( 0.55 + 0.45 * smoothstep( 0.02, 0.11, a ) ) + 0.4 * c, 2.3 * ( 1.0 - smoothstep( - 0.225, - 0.172, q.y ) ) * f + 0.9 * c + 1.2 * exp( - dot( e, e ) ) * smoothstep( 0.0, 0.06, 1.46 - p.y ) );
}
`;
  // (the same, for who writes a form by points: gpSopro line by line)
  const lisa = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  GP.sopro = function (p, cinto) {
    const q = [p[0] / 0.93, (p[1] - 1.7) / 0.93, p[2] / 0.93], a = Math.abs(q[0]), f = lisa(-0.055, 0.020, q[2]), o = 1 - lisa(-0.196, -0.140, q[1]), c = Math.exp(-(((q[1] + 0.178 + 0.02 * a) / 0.013) ** 2)) * lisa(0.006, 0.024, a) * f,
      e = Math.exp(-((p[0] / 0.20) ** 2 + ((p[1] - 1.36) / 0.17) ** 2 + ((p[2] - 0.06) / 0.16) ** 2)) * lisa(0, 0.06, 1.46 - p[1]), w = 0.00093 * lisa(cinto, cinto + 0.24, p[1]);
    return [w * Math.sign(p[0]) * 0.5 * o * lisa(0.04, 0.13, a), w * (1.9 * o * (0.55 + 0.45 * lisa(0.02, 0.11, a)) + 0.4 * c), w * (2.3 * (1 - lisa(-0.225, -0.172, q[1])) * f + 0.9 * c + 1.2 * e)];
  };
  GP.malhaDe = function (c, nome) {
    const d = c.pac(nome + ':' + c.quem); if (!d) return null; const X = c.THREE, n = d.nv, g = new X.BufferGeometry(), p = new Float32Array(n * 3), q = GP.abre(d.v, Uint16Array), nn = new Float32Array(n * 3), m = GP.abre(d.n, Int16Array), u = new Float32Array(n * 2), uq = GP.abre(d.uv, Uint16Array), t = new Float32Array(n * 4), tq = GP.abre(d.t, Int16Array);
    for (let k = 0; k < 3; k++) { const a = d.caixa[k], s = (d.caixa[k + 3] - a) / 65535; for (let i = 0; i < n; i++) { p[i * 3 + k] = a + q[i * 3 + k] * s; nn[i * 3 + k] = m[i * 3 + k] / 32767; } }
    for (let i = 0; i < n * 2; i++) u[i] = uq[i] / 65535; for (let i = 0; i < n * 4; i++) t[i] = tq[i] / 32767;
    const nv = d.niveis[Math.min(c.nivel || 0, d.niveis.length - 1)], I = GP.abre(nv.i, Uint32Array), I0 = c.nivel ? GP.abre(d.niveis[0].i, Uint32Array) : I;
    g.setAttribute('position', new X.BufferAttribute(p, 3)); g.setAttribute('normal', new X.BufferAttribute(nn, 3)); g.setAttribute('uv', new X.BufferAttribute(u, 2)); g.setAttribute('tangent', new X.BufferAttribute(t, 4)); g.setAttribute('gpZona', new X.BufferAttribute(new Float32Array(GP.abre(d.zona)), 1)); g.setIndex(new X.BufferAttribute(I, 1)); g.userData.bracos = nv.bracos || null; if (d.bracos && GP.giroDosBracos) GP.giroDosBracos(c, g, d); if (!d.formas.pisca) return g;
    // the forms: the way each moved point goes, and how its normal turns with it — found on the near triangles, only where something moves
    const alvo = (nome, f) => {
      const P = new Float32Array(n * 3), N = new Float32Array(n * 3); if (f) { const k = GP.abre(f.k, Uint32Array), w = GP.abre(f.d, Int16Array), mexe = new Uint8Array(n); for (let i = 0; i < k.length; i++) { mexe[k[i]] = 1; for (let j = 0; j < 3; j++) P[k[i] * 3 + j] = w[i * 3 + j] * f.e; }
        const A = new Float32Array(n * 3), B = new Float32Array(n * 3), soma = (O, a, b, e, por) => { const x = i => p[i] + (por ? P[i] : 0), ux = x(b * 3) - x(a * 3), uy = x(b * 3 + 1) - x(a * 3 + 1), uz = x(b * 3 + 2) - x(a * 3 + 2), vx = x(e * 3) - x(a * 3), vy = x(e * 3 + 1) - x(a * 3 + 1), vz = x(e * 3 + 2) - x(a * 3 + 2), nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz) || 1, an = Math.atan2(l, ux * vx + uy * vy + uz * vz) / l; O[a * 3] += nx * an; O[a * 3 + 1] += ny * an; O[a * 3 + 2] += nz * an; };
        for (let i = 0; i < I0.length; i += 3) { const a = I0[i], b = I0[i + 1], e = I0[i + 2]; if (!(mexe[a] || mexe[b] || mexe[e])) continue; soma(A, a, b, e); soma(A, b, e, a); soma(A, e, a, b); soma(B, a, b, e, 1); soma(B, b, e, a, 1); soma(B, e, a, b, 1); }
        for (let i = 0; i < n; i++) { if (!mexe[i]) continue; const j = i * 3, la = Math.hypot(A[j], A[j + 1], A[j + 2]), lb = Math.hypot(B[j], B[j + 1], B[j + 2]); if (la && lb) for (let k2 = 0; k2 < 3; k2++) N[j + k2] = B[j + k2] / lb - A[j + k2] / la; } }
      const a = new X.BufferAttribute(P, 3), b = new X.BufferAttribute(N, 3); a.name = b.name = nome; return [a, b]; };
    const F = d.formas, L = [alvo('pisca1', F.pisca[0]), alvo('pisca2', F.pisca[1]), alvo('pisca3', F.pisca[2]), ...FORMAS.slice(3).map(f => alvo(f, F[f]))]; g.morphAttributes.position = L.map(a => a[0]); g.morphAttributes.normal = L.map(a => a[1]); g.morphTargetsRelative = true; return g;
  };
  GP.malhaDaPele = c => GP.malhaDe(c, 'pele');
  // THE LIGHT DOUBLE: who is seen near throws her shade with the triangles of a farther level (the sheet of luz.js draws every mesh sixteen times over). The points are the same ones, with their forms: only the list of triangles changes. o.userData.dobro is what the sheet draws
  // in the place of o's own geometry
  GP.dobroDe = function (c, o, d, nivel = 1) {
    const g = o.geometry, q = d && d.niveis && d.niveis[nivel]; if (c.nivel || !q || !q.i) return o; const X = c.THREE, h = new X.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(new X.BufferAttribute(GP.abre(q.i, Uint32Array), 1));
    for (const k in g.morphAttributes) h.morphAttributes[k] = g.morphAttributes[k]; h.morphTargetsRelative = g.morphTargetsRelative; h.boundingBox = g.boundingBox; h.boundingSphere = g.boundingSphere; o.userData.dobro = h; return o;
  };
  // the blink is three pictures on the way, for the lid goes round the globe and not through it: between two of them, a straight line
  GP.vidaDaPele = function (o, v) {
    if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary; if (!w || !D) return; v = v || {}; const baixo = Math.max(0, Math.min(1, -((v.olhar && v.olhar[1]) || 0) / 30)), k = Math.max(0, Math.min(1, v.pisca || 0)) * 3, q = i => Math.max(0, 1 - Math.abs(k - i));
    w[D.pisca1] = q(1); w[D.pisca2] = q(2); w[D.pisca3] = k >= 3 ? 1 : q(3); w[D.olha_baixo] = baixo * (1 - k / 3); w[D.sorriso] = v.sorriso || 0; w[D.respira] = v.respira || 0;
  };
  GP.relevoDe = (c, nome) => GP.imagem(c.pac(nome + ':' + c.quem).relevo, { aniso: 8 }); GP.relevoDaPele = c => GP.relevoDe(c, 'pele');

  // (a globe of clay as a sculptor leaves it: the rim of the iris a groove, the pupil a hole; it looks where the eye rests)
  const globo = (c, e) => {
    const X = c.THREE, g = new X.SphereGeometry(e.r, 48, 64), p = g.attributes.position, q = new X.Vector3(), fi = Math.asin(e.iris_r / e.r), sst = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
    for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i); const f = Math.acos(Math.max(-1, Math.min(1, q.y / e.r))) / fi, r = 1 - 0.012 * (1 - sst(0, 0.1, Math.abs(f - 1))) - 0.085 * sst(0.44, 0.34, f); q.multiplyScalar(r); p.setXYZ(i, q.x, q.y, q.z); } g.computeVertexNormals();
    const m = new X.Mesh(g, c.barro()), a = new X.Vector3(...e.eixo), yaw = Math.atan2(a.x, a.z) + e.olhar[0] * Math.PI / 180, alto = Math.asin(a.y) + e.olhar[1] * Math.PI / 180; m.quaternion.setFromUnitVectors(new X.Vector3(0, 1, 0), new X.Vector3(Math.sin(yaw) * Math.cos(alto), Math.sin(alto), Math.cos(yaw) * Math.cos(alto))); m.position.set(...e.c); return m;
  };

  GP.parte('pele', {
    ordem: 10,
    faz(c) {
      const g = GP.malhaDaPele(c); if (!g) return null; const X = c.THREE, d = c.pac('pele:' + c.quem);
      const m = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0, normalMap: GP.relevoDaPele(c) });
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe]); }; m.customProgramCacheKey = () => 'gp:pele-barro';
      const o = new X.Mesh(g, m); o.name = 'pele'; o.updateMorphTargets(); GP.dobroDe(c, o, d); const S = [o];
      if (!GP.partes.olho && d.olho) for (const k of ['e', 'd']) S.push(globo(c, d.olho[k]));
      return S;
    },
    cada(c) { c.grupo.traverse(o => { if (o.name === 'pele') GP.vidaDaPele(o, c.vida); }); },
  });
})();
// ================= pele.js ================= 22d84dc2a352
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
// ================= bracos.js ================= dc64bcb06db0
// bracos: as mãos do par e a caneca dele, que o bracos.py escreveu (bracos-<pessoa>.js, caneca.js). A parte «bracos» tem a matéria da pele, a mesma do rosto (pele.js, GP.materialDaPele(c, 'braco')), se
// as figuras dela estiverem na mesa (pele-fig-braco-<pessoa>.js, do pele.py); sem elas vem em barro, com o relevo (e com uma
// demão lisa do tom da pele, se a cabeça já vier pintada) — a geometria e a figura são as mesmas portas da cabeça: GP.malhaDe(c, 'bracos') e GP.relevoDe(c, 'bracos') —; a
// «caneca» vem pronta: barro cozido, engobe escuro por fora até onde a mão do oleiro o mergulhou, gasto no lábio por onde ele bebe. As duas estão no
// quadro da pessoa, no gesto: a caneca não segue a mão sozinha — quem mexer o braço leva-a pelo pulso (linhas-braco-pai.json: d.toca).
// A parte «ombros» não desenha nada: a cada quadro vira os braços (e a caneca) com o pano, pelo c.vida.ombros, e o alto deles respira com ele (c.vida.respira); vale para a malha de nome «bracos», seja de quem for a matéria.
(function () {
  const GP = window.__GP;
  const sombra = [['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ...GP.recebe];
  // (a first coat, only so that a painted head does not stand on grey arms before the skin's hand comes: one tone a person — what pele.py says of the quiet skin, a breath more of sun —, turned a little by zone, in the light as skin takes it)
  const TOM = { pai: [184, 142, 120], filha: [206, 167, 148] }, UM = [1, 1, 1], ZONA = { 8: [1.04, 0.95, 0.96], 9: [1.09, 1.07, 1.06], 10: [1.05, 0.95, 0.92], 12: [0.98, 0.84, 0.81], 13: [0.93, 0.97, 1.0] };
  const pele = [sombra[0], ...(GP.acesaCom ? GP.acesaCom('directLight.color *= gpManda( gxWP, gxNW, directLight.direction );') : GP.recebe),
    ['v', '#include <common>', '#include <common>\nattribute float gpLa;\nvarying float vgLa;\n'], ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvgLa = gpLa;\n'], ['f', '#include <common>', '#include <common>\nvarying float vgLa;\n'],
    // (in a hollow — between two fingers, under the other hand, in the mouth of a sleeve — the light has been through flesh: warm and dark, by the law of pele.js)
    ['f', '#include <aomap_fragment>', `{
	float a = 1.0 - 0.6 * vgLa;
#ifdef USE_AOMAP
	a *= texture2D( aoMap, vAoMapUv ).r;
#endif
	a = pow( a, 0.8 ); vec3 al = min( material.diffuseColor * vec3( 1.15, 1.0, 0.95 ), vec3( 0.9 ) );
	vec3 cova = max( vec3( a ), ( ( a * ( 2.0404 * al - 0.3324 ) + ( - 4.7951 * al + 0.6417 ) ) * a + ( 2.7552 * al + 0.6903 ) ) * a );
	reflectedLight.indirectDiffuse *= cova; reflectedLight.directDiffuse *= mix( vec3( 1.0 ), cova, 0.45 ); reflectedLight.indirectSpecular *= a;
}
`]];
  // the turn of the shoulders (c.vida.ombros: radians, toward the person's left) as the clothes take it (pano.js): nothing at the cord, whole a span above it. An arm goes with its sleeve down to the elbow, and from there on with its
  // own hand: the two hands that touch stay where they are, and so does the one that hangs; the one with the mug goes in one piece. Two forms, the first and the second step of a small turn, so that every pass that draws the arms
  // knows them — the shade's too. And a third, the breath: the shoulder and the upper arm rise with the wool that covers them, and it is gone a finger above the elbow — nothing a hand touches breathes.
  const sst = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  const daMao = (c, b) => { const cin = (c.pac('pano:' + c.quem) || {}).cinto || 1.05; return b.gesto === 'caneca' ? sst(cin, cin + 0.24, b.juntas.pulso[1]) : 0; };
  GP.giroDosBracos = function (c, g, d) {
    const L = (d.bracos || []).filter(b => b.juntas); if (!L.length) return; const X = c.THREE, P = g.attributes.position.array, N = g.attributes.normal.array, A = [0, 1, 2, 3, 4, 5].map(() => new Float32Array(P.length)), cin = (c.pac('pano:' + c.quem) || {}).cinto || 1.05;
    // (how near a point is to a bone, and how far along it)
    const osso = (p, a, b) => { const u = b.map((v, k) => v - a[k]), l = u[0] ** 2 + u[1] ** 2 + u[2] ** 2, t = ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1] + (p[2] - a[2]) * u[2]) / l, q = Math.max(0, Math.min(1, t)); return [Math.hypot(...p.map((v, k) => v - a[k] - u[k] * q)), t]; };
    for (const b of L) { const { ombro, cotovelo, pulso } = b.juntas, m = daMao(c, b); for (let i = b.pontos[0]; i < b.pontos[0] + b.pontos[1]; i++) {
      const j = i * 3, p = [P[j], P[j + 1], P[j + 2]], [d1] = osso(p, ombro, cotovelo), [d2, t] = osso(p, cotovelo, pulso), q = d2 < d1 ? sst(0.25, 0.8, t) : 0, w = (1 - q) * sst(cin, cin + 0.24, p[1]) + q * m;
      const r = d2 < d1 && t > 0 ? 0 : sst(cotovelo[1] + 0.01, cotovelo[1] + 0.11, p[1]), s = r ? GP.sopro(p, cin) : p; for (let k = 0; k < 3; k++) A[4][j + k] = r ? r * s[k] : 0;
      for (const [V, k] of [[P, 0], [N, 1]]) { A[k][j] = w * V[j + 2]; A[k][j + 2] = -w * V[j]; A[k + 2][j] = -w * w * V[j] / 2; A[k + 2][j + 2] = -w * w * V[j + 2] / 2; } } }
    const at = (a, nome) => { const o = new X.BufferAttribute(a, 3); o.name = nome; return o; }; g.morphAttributes.position = [at(A[0], 'ombros'), at(A[2], 'ombros2'), at(A[4], 'respira')]; g.morphAttributes.normal = [at(A[1], 'ombros'), at(A[3], 'ombros2'), at(A[5], 'respira')]; g.morphTargetsRelative = true;
  };
  GP.parte('ombros', {
    ordem: 90,
    faz: () => null,
    cada(c) {
      const a = (c.vida && c.vida.ombros) || 0; c.grupo.traverse(o => {
        if (o.name === 'bracos' && o.geometry.morphAttributes.position) { if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary; if (D.ombros !== undefined) { w[D.ombros] = a; w[D.ombros2] = a * a; } }
        if (o.name === 'caneca') { const b = ((c.pac('bracos:' + c.quem) || {}).bracos || []).find(b => b.gesto === 'caneca' && b.juntas); o.rotation.y = b ? a * daMao(c, b) : 0; } });
    },
  });
  GP.parte('bracos', {
    ordem: 12,
    faz(c) {
      const g = GP.malhaDe(c, 'bracos'); if (!g) return null; const X = c.THREE, pintada = GP.materialDaPele && GP.materialDaPele(c, 'braco'); if (pintada) { const o = new X.Mesh(g, pintada); o.name = 'bracos'; return GP.dobroDe(c, o, c.pac('bracos:' + c.quem)); }
      const tom = c.pac('pelefig:' + c.quem) && TOM[c.quem], m = new X.MeshStandardMaterial({ color: 0x9a958c, roughness: 0.85, metalness: 0, normalMap: GP.relevoDe(c, 'bracos') });
      if (tom) { const z = g.attributes.gpZona.array, C = new Float32Array(z.length * 3), t = new X.Color().setRGB(...tom.map(v => v / 255), X.SRGBColorSpace).toArray(); for (let i = 0; i < z.length; i++) for (let k = 0; k < 3; k++) C[i * 3 + k] = t[k] * (ZONA[z[i]] || UM)[k]; g.setAttribute('color', new X.BufferAttribute(C, 3)); m.vertexColors = true; m.color.set(0xffffff); m.roughness = 0.58; const ceu = c.pac('bracos:' + c.quem).ceu; if (ceu) m.aoMap = GP.imagem(ceu, { aniso: 8 }); }
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, tom ? pele : sombra); }; m.customProgramCacheKey = () => (tom ? 'gp:bracos-tom' : 'gp:pele-barro'); const o = new X.Mesh(g, m); o.name = 'bracos'; return GP.dobroDe(c, o, c.pac('bracos:' + c.quem));
    },
  });
  GP.parte('caneca', {
    ordem: 14,
    faz(c) {
      const d = c.pac('caneca'); if (!d || c.quem !== 'pai') return null; const X = c.THREE, g = GP.malhaDe({ THREE: X, quem: 'pai', nivel: c.nivel, pac: () => d }, 'caneca'), f = (k, o) => GP.imagem(d[k], Object.assign({ repete: true }, o));
      const m = new X.MeshStandardMaterial({ map: f('cor', { cor: true }), normalMap: f('relevo'), roughnessMap: f('orm'), roughness: 1, metalness: 0 });
      // (one picture for the sky and for the roughness: the sky is read from the roughness' own reading)
      m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U); GP.remenda(sh, [...sombra, ['f', '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= texelRoughness.r;\nreflectedLight.indirectSpecular *= texelRoughness.r;\n']]); }; m.customProgramCacheKey = () => 'gp:caneca'; const o = new X.Mesh(g, m); o.name = 'caneca'; return GP.dobroDe(c, o, d);
    },
  });
})();
// ================= vida.js ================= ca7d83b552f8
// vida: o rosto que se mexe. Só escreve `c.vida` (a partir de c.t) e leva a cabeça ao olhar; as formas são do formas.py, dentro do pacote da pele.
// Registra-se depois do pele-malha.js: as duas funções dele que tratam das formas passam a ser as daqui, que sabem de todas.
//   c.vida = { pisca 0..1, olhar [graus para a esquerda dela, graus para cima] — em relação à cabeça —, converge (graus que cada olho entra),
//              sorriso 0..1, lados [esquerdo, direito] (quanto do sorriso cabe a cada canto), olhos 0..1 (o sorriso nos olhos), testa 0..1,
//              respira -1..1, rubor 0..1, fala 0..1 (the lips parted), cabeca [guinada para a esquerda dela, para cima, tombo para o ombro esquerdo dela] em graus }
//   GP.pesosDaPele(c.pac('pele:pai'), c.vida)   → { nome da forma: peso }: quem precisa saber onde está a pálpebra (a lágrima, os cílios) usa estes
//   GP.vidaDaPele(malha, c.vida)                 põe os pesos numa malha que tenha as formas (chama-se no `cada`): a pele, ou o que foi preso a ela
//   (o que cresce na pele ou pousa nela — os cílios, a lágrima — leva as mesmas formas, pelo mesmo nome, todas as do pacote; `aberta` é a do repouso)
// A cabeça gira pelo pescoço num pedaço do programa de cada material (o que está abaixo da cova do pescoço fica, o que está acima do queixo vai
// inteiro): a parte «vida» o põe sozinha em tudo o que as outras partes fizeram para a pessoa, na sombra também. GP.semPescoco = true o tira.
(function () {
  const GP = window.__GP, rad = Math.PI / 180, prende01 = x => Math.max(0, Math.min(1, x)), sst = (a, b, x) => { const t = prende01((x - a) / (b - a)); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
  const NOMES = ['aberta', 'pisca1', 'pisca2', 'pisca3', 'olha_cima', 'desce', 'sorriso_e', 'sorriso_d', 'olhos', 'testa', 'respira', 'labios'], SOBE = 0.25;
  const forma = (F, n) => n.startsWith('pisca') ? F.pisca[+n[5] - 1] : F[n];

  // ------------------------------ the skin with every form ------------------------------
  const nua = GP.malhaDaPele, VAZIA = { k: '', d: '', e: 1 };
  // how far each point of the skin goes in a form, and how its normal turns: { P, N } (three numbers a point). ate: the measure at which the normal is asked (a smile is nearly always half a smile:
  // the normal of the whole one, taken by four tenths, lit folds that are not there)
  function caminho(d, g, I0, f, ate = 1) {
    const p = g.attributes.position.array, n = p.length / 3, P = new Float32Array(n * 3), N = new Float32Array(n * 3); if (!f) return { P, N };
    const k = GP.abre(f.k, Uint32Array), w = GP.abre(f.d, Int16Array), mexe = new Uint8Array(n); for (let i = 0; i < k.length; i++) { mexe[k[i]] = 1; for (let j = 0; j < 3; j++) P[k[i] * 3 + j] = w[i * 3 + j] * f.e; }
    // (the normal by the angle of each triangle at the point, before and after; the two sides of a seam of the uv add up as one)
    const A = new Float32Array(n * 3), B = new Float32Array(n * 3), q = new Float32Array(9), soma = (O, a, b, e) => { const ux = q[b] - q[a], uy = q[b + 1] - q[a + 1], uz = q[b + 2] - q[a + 2], vx = q[e] - q[a], vy = q[e + 1] - q[a + 1], vz = q[e + 2] - q[a + 2], x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, l = Math.hypot(x, y, z) || 1e-12, an = Math.atan2(l, ux * vx + uy * vy + uz * vz) / l; O[0] = x * an; O[1] = y * an; O[2] = z * an; }, o = [0, 0, 0], irmao = g.userData.irmao;
    for (let i = 0; i < I0.length; i += 3) { const t = [I0[i], I0[i + 1], I0[i + 2]]; if (!(mexe[t[0]] || mexe[t[1]] || mexe[t[2]])) continue; for (const [O, por] of [[A, 0], [B, 1]]) { for (let c = 0; c < 3; c++) for (let j = 0; j < 3; j++) q[c * 3 + j] = p[t[c] * 3 + j] + (por ? P[t[c] * 3 + j] * ate : 0); for (let c = 0; c < 3; c++) { soma(o, c * 3, ((c + 1) % 3) * 3, ((c + 2) % 3) * 3); const r = irmao[t[c]] * 3; O[r] += o[0]; O[r + 1] += o[1]; O[r + 2] += o[2]; } } }
    for (let i = 0; i < n; i++) { const r = irmao[i] * 3, la = Math.hypot(A[r], A[r + 1], A[r + 2]), lb = Math.hypot(B[r], B[r + 1], B[r + 2]); if (la && lb) for (let j = 0; j < 3; j++) N[i * 3 + j] = (B[r + j] / lb - A[r + j] / la) / ate; } return { P, N };
  }
  GP.malhaDaPele = function (c) {
    const dp = c.pac('pele:' + c.quem), f = c.pac('formas:' + c.quem); if (dp && f && f.de === dp.v.length + ':' + dp.v.slice(4000, 4064)) { dp.formas = f.formas; dp.palpebra = f.palpebra; } // (the forms made apart, on this same skin)
    const d = c.pac('pele:' + c.quem); if (!d) return null; if (!d.formas.sorriso_e) return nua(c); const X = c.THREE;
    const g = nua({ ...c, pac: k => (k === 'pele:' + c.quem ? { ...d, formas: { pisca: [VAZIA, VAZIA, VAZIA], olha_baixo: VAZIA, sorriso: VAZIA, respira: VAZIA } } : c.pac(k)) }), p = g.attributes.position.array, irmao = new Uint32Array(p.length / 3), onde = new Map();
    for (let i = 0; i < irmao.length; i++) { const k = `${Math.round(p[i * 3] * 2e5)},${Math.round(p[i * 3 + 1] * 2e5)},${Math.round(p[i * 3 + 2] * 2e5)}`; if (!onde.has(k)) onde.set(k, i); irmao[i] = onde.get(k); } g.userData.irmao = irmao;
    const I0 = GP.abre(d.niveis[0].i, Uint32Array), F = d.caminhos = d.caminhos || Object.fromEntries(NOMES.map(n => [n, caminho(d, g, I0, forma(d.formas, n), /^(sorriso|olhos)/.test(n) ? 0.45 : 1)])); d.repouso = { p, n: g.attributes.normal.array };
    const at = (a, nome) => { const b = new X.BufferAttribute(a, 3); b.name = nome; return b; }; g.morphAttributes.position = NOMES.map(n => at(F[n].P, n)); g.morphAttributes.normal = NOMES.map(n => at(F[n].N, n)); g.morphTargetsRelative = true; g.userData.palpebra = d.palpebra; return g;
  };

  // ------------------------------ who drives the forms ------------------------------
  // The upper lid has one number, how shut it is, and both the gaze and the blink write it: from where the gaze put it, the blink takes it the rest of the way.
  const naTabela = (T, x) => { const g = T.graus, f = T.fecho; if (x <= g[0]) return f[0]; for (let i = 1; i < g.length; i++) if (x <= g[i]) return mix(f[i - 1], f[i], (x - g[i - 1]) / (g[i] - g[i - 1])); return f[f.length - 1]; };
  GP.pesosDaPele = function (d, v) {
    v = v || {}; const T = d.palpebra || d, alto = (v.olhar && v.olhar[1]) || 0, p = prende01(v.pisca || 0), s = v.sorriso || 0, l = v.lados || [1, 0.8], ol = v.olhos === undefined ? s : v.olhos;
    let u0 = naTabela(T, alto); if (u0 < 0) u0 *= sst(-2, 6, alto) * 0.6 + 0.4; u0 += 0.05 * ol * (1 - u0); const u = u0 + (1 - u0) * p, k = Math.max(0, u) * 3, q = i => Math.max(0, 1 - Math.abs(k - i)), baixo = Math.max(-0.22, Math.min(1.25, -alto / 25));
    return { aberta: u < 0 ? 1 + u / SOBE : q(0), pisca1: q(1), pisca2: q(2), pisca3: k >= 3 ? 1 : q(3), olha_cima: u < 0 ? -u / SOBE : 0, desce: (baixo + Math.max(0, u0) / 2.3) * (1 - p), sorriso_e: s * l[0], sorriso_d: s * l[1], olhos: ol * (1 - 0.6 * p), testa: v.testa || 0, respira: v.respira || 0, labios: 1 - prende01(v.fala || 0),
      // (the names of whoever knows only the first six)
      olha_baixo: 0, sorriso: s };
  };
  GP.vidaDaPele = function (o, v) { if (!o.morphTargetInfluences) o.updateMorphTargets(); const w = o.morphTargetInfluences, D = o.morphTargetDictionary, T = o.geometry.userData.palpebra || (v && v.palpebra); if (!w || !D || !T) return; const P = GP.pesosDaPele(T, v); for (const n in D) w[D[n]] = P[n] || 0; };

  // ------------------------------ the head turns on the neck ------------------------------
  const GIRA = `
// (from the pit of the neck, that stays, to the jaw and the nape, that go whole: the skin between them shares the turn)
uniform vec4 gpCab;
float gpCabQuanto( vec3 p ) { float s = p.y + 0.35 * p.z; return smoothstep( 1.535, 1.612, s ); }
vec3 gpCabGira( vec3 v, float w ) { float a = gpCab.w * w, c = cos( a ), s = sin( a ); return v * c + cross( gpCab.xyz, v ) * s + gpCab.xyz * dot( gpCab.xyz, v ) * ( 1.0 - c ); }
const vec3 gpCabEixo = vec3( 0.0, 1.600, -0.012 );
`;
  function comPescoco(m, U) {
    if (!m || m.isShaderMaterial || !m.isMaterial) return m; if (m.userData.gpPescoco && m.userData.gpPescoco !== U) { const a = m.userData.gpDe, b = m.clone(); b.onBeforeCompile = a.f; b.customProgramCacheKey = a.k; b.userData = { ...m.userData }; m = b; } else if (m.userData.gpPescoco) return m;
    const f = m.onBeforeCompile, k = m.customProgramCacheKey; m.userData.gpDe = { f, k }; m.userData.gpPescoco = U;
    m.onBeforeCompile = function (sh, r) {
      f.call(m, sh, r); Object.assign(sh.uniforms, U); let s = sh.vertexShader; const poe = (a, b) => { if (s.indexOf(a) < 0) { GP.erros.push('o pescoço não achou o seu lugar: ' + a); return; } s = s.replace(a, () => b + '\n' + a); };
      poe('#include <common>', GIRA); if (s.indexOf('#include <defaultnormal_vertex>') >= 0) poe('#include <defaultnormal_vertex>', 'objectNormal = gpCabGira( objectNormal, gpCabQuanto( position ) );\n#ifdef USE_TANGENT\n\tobjectTangent = gpCabGira( objectTangent, gpCabQuanto( position ) );\n#endif'); poe('#include <project_vertex>', 'transformed = gpCabEixo + gpCabGira( transformed - gpCabEixo, gpCabQuanto( position ) );'); sh.vertexShader = s;
    }; m.customProgramCacheKey = () => k.call(m) + ':pescoco'; return m;
  }
  const euler = v => { const [y, p, r] = v.map(a => a * rad); return [-p, y, -r]; }; // (three.js: x tips the face down, y turns it to its left, z leans it to its right)
  function pescoco(c) {
    const X = c.THREE, U = { gpCab: { value: new X.Vector4(0, 1, 0, 0) }, gpFrente: { value: new X.Vector3(0, 0, 1) } }, rigida = new X.Group(), um = new X.Matrix4(), inv = new X.Matrix4(); rigida.name = 'cabeca'; rigida.position.set(0, 1.6, -0.012); const dentro = new X.Group(); dentro.position.set(0, -1.6, 0.012); rigida.add(dentro);
    c.grupo.updateMatrixWorld(true); inv.copy(c.grupo.matrixWorld).invert(); const base = new X.MeshBasicMaterial({ color: 0, side: X.DoubleSide }); base.colorWrite = false; const sombra = comPescoco(base, U), fundo = comPescoco(new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking }), U), longe = comPescoco(new X.MeshDistanceMaterial(), U);
    for (const o of [...c.grupo.children]) { const M = new X.Matrix4().multiplyMatrices(inv, o.matrixWorld), livre = M.elements.some((e, i) => Math.abs(e - um.elements[i]) > 1e-6);
      if (o.userData.rigida || o.name === 'olho' || (livre && M.elements[13] > 1.6)) { dentro.add(o); continue; } // (an eye, whose program places it by itself: it goes whole, with the head)
      o.traverse(m => { if (!m.isMesh && !m.isLine && !m.isPoints) return; m.material = Array.isArray(m.material) ? m.material.map(q => comPescoco(q, U)) : comPescoco(m.material, U); m.customDepthMaterial = m.customDepthMaterial ? comPescoco(m.customDepthMaterial, U) : fundo; m.customDistanceMaterial = longe; if (!m.userData.semSombra) m.userData.sombra = m.userData.sombra ? comPescoco(m.userData.sombra, U) : sombra; }); }
    const E = new X.Euler(), Q = new X.Quaternion(); c.giraCabeca = v => { E.set(...euler(v), 'YXZ'); Q.setFromEuler(E); const a = 2 * Math.acos(Math.min(1, Math.abs(Q.w))), s = Math.sin(a / 2) * Math.sign(Q.w || 1); if (Math.abs(s) < 1e-6) U.gpCab.value.set(0, 1, 0, 0); else U.gpCab.value.set(Q.x / s, Q.y / s, Q.z / s, a); rigida.quaternion.copy(Q); c.grupo.updateWorldMatrix(true, false); U.gpFrente.value.set(0, 0, 1).applyQuaternion(Q).transformDirection(c.grupo.matrixWorld); }; return rigida; // (gpFrente: which way the face looks, in the world — the skin asks it what the cheek and the breast give back)
  }

  // ------------------------------ the life itself: everything a function of the second ------------------------------
  const h = (n, s) => { const x = Math.sin(n * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); }, min = t => t * t * t * (t * (t * 6 - 15) + 10), rampa = (t, a, b) => min(prende01((t - a) / (b - a)));
  const FILME = 20, COMO = { pai: { s: 7, sopro: 14, piscas: [2.6, 6.2] }, filha: { s: 3, sopro: 16, piscas: [2.2, 5.4] } };
  // The little scene, twenty seconds: they look out at the street, or at the fire, each on their own; at 6 she looks at him; at 8 he feels it; at 10 a smile begins in her, at 11 in him; at 15 he looks at the
  // mug in his hand, and she goes on looking at him; at 18 both look out again. Each line: when, at what, how much of the way the head goes, how long it takes, its tilt toward the other, the chin (degrees up).
  const CENA = {
    pai: [[-9, 'fora', .75, .9, 0, 0], [3.1, 'fora2', .6, .8, 0, 0], [8.0, 'outro', .60, 1.25, 2.5, 0], [11.1, 'outro', .60, 1.7, 7, -2.5], [15.0, 'caneca', .52, .9, 4, 0], [18.0, 'fora', .75, 1.1, 0, 0]],
    filha: [[-9, 'fora', .75, .9, 0, 0], [2.2, 'fora2', .5, .8, .5, 0], [4.3, 'fora', .6, .8, 0, 0], [6.0, 'outro', .58, 1.15, 3, 0], [10.0, 'outro', .58, 1.6, 8, -2.5], [13.1, 'outro', .58, 1.4, 5, -.5], [15.5, 'outro', .58, 1.6, 9, -3], [18.35, 'fora', .75, 1.2, 1, 0]],
  };
  // (places seen: of the pair's own frame, or the person's; metres)
  const LUGAR = { pai: { fora: [-0.75, 1.50, 4.0], fora2: [0.35, 1.40, 3.6] }, filha: { fora: [0.65, 1.46, 3.8], fora2: [1.45, 1.55, 4.2] } }, CANECA = [0.05, 1.42, 0.42], OLHO = [0, 1.700, 0.075];
  function rumo(c, alvo) {
    const X = c.THREE, g = c.grupo, p = new X.Vector3(); if (alvo === 'caneca') p.set(...CANECA); else {
      const outro = GP.grupos[c.quem === 'pai' ? 'filha' : 'pai'], pai = g.parent; g.updateMatrix(); if (alvo === 'outro') { if (outro && outro.grupo && outro.grupo.parent === pai) { outro.grupo.updateMatrix(); p.set(...OLHO).applyMatrix4(outro.grupo.matrix); } else p.set(...OLHO).add(new X.Vector3(c.quem === 'pai' ? 0.52 : -0.52, 0, 0.32)).applyMatrix4(g.matrix); } else p.set(...LUGAR[c.quem][alvo]); p.applyMatrix4(new X.Matrix4().copy(g.matrix).invert()); }
    p.sub(new X.Vector3(...OLHO)); const l = p.length(); return [Math.atan2(p.x, p.z) / rad, Math.asin(p.y / l) / rad, l];
  }
  // the eye never slides: it jumps, rests, trembles. The list of the places it rests on (degrees of the body's frame), made once a person
  function olhares(c) {
    const K = COMO[c.quem], L = CENA[c.quem], R = []; let n = 0;
    for (let i = 0; i < L.length; i++) { const [t0, alvo, , , ] = L[i], t1 = i + 1 < L.length ? L[i + 1][0] : FILME + 8, [y, p, d] = rumo(c, alvo); let t = t0, prim = true;
      while (t < t1) { n++; const a = h(n, K.s), b = h(n, K.s + 1), e = h(n, K.s + 2); let dy = 0, dp = 0, dura;
        if (alvo === 'outro') { if (!prim) { const q = a; if (q < .46) dy = 1.7; else if (q < .88) dy = -1.7; else { dp = -4.6; dy = (b - .5) * 2; } } dura = prim ? 1.1 + a * .5 : .55 + 1.5 * b * b; } // (from one of the other's eyes to the other, and now and then the mouth)
        else if (alvo === 'caneca') { if (!prim) { dy = (a - .5) * 5; dp = (b - .5) * 3; } dura = .8 + 1.4 * e; }
        else { if (!prim) { dy = (a - .5) * 11; dp = (b - .55) * 4.5; } dura = .5 + 2.5 * e * e; }
        if (t + dura > t1 - .35) dura = t1 - t; R.push({ t, y: y + dy, p: p + dp, d, cena: prim ? L[i] : null }); prim = false; t += dura; } }
    return R;
  }
  const curvaPisca = (t, cheio) => cheio * (t < 0 ? 0 : t < .10 ? sst(0, 1, t / .10) : t < .14 ? 1 : t < .32 ? 1 - min(Math.pow((t - .14) / .18, .8)) : 0);
  function piscas(c, R) {
    const K = COMO[c.quem], P = []; let t = -8 + 3 * h(1, K.s + 9), n = 0; while (t < FILME + 8) { n++; P.push({ t, k: h(n, K.s + 13) < .2 ? .82 : 1 }); if (h(n, K.s + 11) < .16) P.push({ t: t + .36, k: .9 }); t += mix(K.piscas[0], K.piscas[1], h(n, K.s + 10)); }
    // (and almost always when the gaze jumps far: it goes shut as the eye sets out. What was to come just before or after it does not)
    const saltos = R.filter((r, i) => i && Math.hypot(r.y - R[i - 1].y, r.p - R[i - 1].p) > 11 && h(i, K.s + 12) < .92).map(r => ({ t: r.t - .015, k: 1 })); return P.filter(p => !saltos.some(s => Math.abs(p.t - s.t) < 1.1)).concat(saltos).sort((a, b) => a.t - b.t);
  }
  function memoria(c) { if (c.memoria) return c.memoria; const R = olhares(c), M = { R, P: piscas(c, R), L: CENA[c.quem].map(l => ({ t: l[0], para: rumo(c, l[1]), k: l[2], dura: l[3], tomba: l[4], queixo: l[5], alvo: l[1] })) }; return (c.memoria = M); }
  // the breath: in in two fifths of its time, out in the rest, and a small rest before the next
  const sopro = f => { f -= Math.floor(f); return f < .38 ? -1 + 2 * min(f / .38) : 1 - 2 * Math.pow(sst(.38, .97, f), .85); };

  GP.vive = function (c, t) {
    const K = COMO[c.quem], M = memoria(c), v = { }, el = c.quem === 'pai', lado = el ? 1 : -1;
    // the head: late and soft; a small part of it never still
    let cy = 0, cp = 0, cr = 0, ant = null; for (const l of M.L) { let y = l.para[0] * l.k, p = l.para[1] * l.k + l.queixo; if (l.alvo === 'outro') y = Math.max(Math.abs(y), Math.abs(l.para[0]) - 22) * Math.sign(y); y = Math.max(-39, Math.min(39, y)); const a = l.t + .09, w = rampa(t, a, a + l.dura * (.75 + .012 * Math.abs(y - (ant ? ant[0] : 0)))); if (!ant) { cy = y; cp = p; cr = l.tomba * lado; } else { cy = mix(cy, y, w); cp = mix(cp, p, w); cr = mix(cr, l.tomba * lado, rampa(t, a + .1, a + l.dura * 1.5)); } ant = [y, p]; }
    const on = (f, s) => Math.sin(t * f + s) * .6 + Math.sin(t * f * 1.71 + s * 2.3) * .4; cy += .85 * on(.83, K.s); cp += .65 * on(.67, K.s + 2); cr += .6 * on(.49, K.s + 4);
    // the eye: from the last place to this one in three to six hundredths of a second (longer the longer the way), and in between a trembling of a quarter of a degree in tiny jumps
    let i = M.R.length - 1; while (i > 0 && M.R[i].t > t) i--; const r = M.R[i], a = i ? M.R[i - 1] : r, amp = Math.hypot(r.y - a.y, r.p - a.p), w = sst(0, 1, (t - r.t) / Math.min(.075, .024 + .0016 * amp)), j = Math.floor((t - r.t) * 2.6), tre = (n, s) => (h(i * 31 + n, s) - .5) * .5, wj = sst(0, .02, (t - r.t) - j / 2.6), tr = s => mix(j ? tre(j - 1, s) : 0, tre(j, s), wj);
    const gy = mix(a.y, r.y, w) + tr(21), gp = mix(a.p, r.p, w) + tr(22), d = mix(a.d, r.d, w); v.cabeca = [cy, cp, cr]; const cl = (x, m) => m * Math.tanh(x / m); v.olhar = [cl(gy - cy, 40), Math.max(-32, Math.min(24, gp - cp))]; v.converge = Math.atan(.031 / d) / rad; v.olha_a = d;
    v.pisca = 0; for (const p of M.P) if (t >= p.t && t < p.t + .33) v.pisca = Math.max(v.pisca, curvaPisca(t - p.t, p.k));
    // the smile: first in the eyes, then in one corner, then in the other; it does not go away all at once
    const S = el ? [[11.0, 1.7, .60], [12.9, 1.6, .85], [15.3, 1.5, .50], [18.3, 1.8, .18]] : [[7.0, 1.4, .12], [10.0, 1.5, .62], [11.8, 1.8, .98], [15.6, 1.6, .72], [18.6, 1.9, .25]], ate = (atraso, dura) => { let x = 0; for (const [q, u, k] of S) x = mix(x, k, rampa(t, q + atraso, q + atraso + u * dura)); return x; }, forte = ate(0, 1), fraco = ate(.22, 1.1);
    v.sorriso = Math.max(forte, fraco, 1e-4); v.lados = el ? [.78 * fraco / v.sorriso, forte / v.sorriso] : [forte / v.sorriso, .80 * fraco / v.sorriso]; v.olhos = ate(-.25, 1.3) * (el ? 1.05 : .78);
    // the brow: his goes up a little when he feels her look, and stays a hair; hers, when the smile comes
    v.testa = el ? .55 * rampa(t, 7.95, 8.35) - .33 * rampa(t, 8.6, 9.9) - .22 * rampa(t, 14.9, 15.6) : .30 * rampa(t, 9.9, 10.6) - .18 * rampa(t, 11.4, 13) - .12 * rampa(t, 18.4, 19.4);
    // (and the blood comes up a little in the one who is looked at: slowly, and goes slower)
    v.rubor = el ? .18 * rampa(t, 9, 13) * (1 - .6 * rampa(t, 16, 20)) : .22 * rampa(t, 8.6, 12.5) * (1 - .5 * rampa(t, 16, 20));
    v.respira = sopro(t * K.sopro / 60 + (el ? .15 : .55)) * (el ? .85 : .75); return v;
  };

  // a pose asked for with the photograph («vida=» of the foto.js): the same life, with some of its numbers held. olha: the eyes, and a third of the way the head, go to the camera, to the other, or straight ahead
  function posa(c, txt) {
    const v = { pisca: 0, olhar: [0, 0], converge: 1.2, olha_a: 1.5, sorriso: 0, testa: 0, respira: 0, rubor: 0, cabeca: [0, 0, 0] }, k = {}; for (const a of txt.split(/[;+]/)) { const i = a.indexOf(':'); let n = a.slice(0, i); if (n.includes('.')) { const [q, m] = n.split('.'); if (q !== c.quem) continue; n = m; } const x = a.slice(i + 1).split(',').map(y => (isNaN(+y) ? y : +y)); k[n] = x.length > 1 ? x : x[0]; }
    if (k.olha && k.olha !== 'frente') { let y = 0, p = 0, d = 1.5; if (k.olha === 'outro') [y, p, d] = rumo(c, 'outro'); else if (c.olho) { const q = c.olho.clone().applyMatrix4(c.grupo.matrixWorld.clone().invert()).sub(new c.THREE.Vector3(...OLHO)); d = q.length(); y = Math.atan2(q.x, q.z) / rad; p = Math.asin(q.y / d) / rad; }
      const m = k.vira === undefined ? 0.35 : k.vira, cy = Math.max(-39, Math.min(39, Math.abs(y) - Math.abs(y) * m > 22 ? Math.sign(y) * (Math.abs(y) - 22) : y * m)); v.cabeca = [cy, p * m, 0]; v.olhar = [y - cy, p - p * m]; v.olha_a = d; v.converge = Math.atan(0.031 / d) / rad; }
    for (const n in k) if (n !== 'olha' && n !== 'vira') v[n] = n === 'cabeca' ? v.cabeca.map((x, i) => x + (k[n][i] || 0)) : k[n]; return v;
  }

  // (the stage asks the parts in the order they came: the life first, so that all the others read the c.vida of this very picture)
  const VIDA = {
    ordem: 90,
    faz(c) { c.memoria = null; return GP.semPescoco ? null : pescoco(c); },
    cada(c) { const e = GP.partes.ensaio; c.vida = e && e.pose ? { pisca: 0, olhar: [0, 0], converge: 0, sorriso: 0, testa: 0, respira: 0, cabeca: [0, 0, 0], ...e.pose(c) } : GP.pose ? posa(c, GP.pose) : GP.vive(c, c.t || 0); const d = c.pac('pele:' + c.quem); c.vida.palpebra = d && d.palpebra; if (c.giraCabeca) c.giraCabeca(c.vida.cabeca);
      // (and every mesh that has the forms wears them now: whoever reads the lids in this same picture — the tear, the shade of the lashes — finds them where they are)
      c.grupo.traverse(o => { if (o.isMesh && o.geometry.morphAttributes.position) GP.vidaDaPele(o, c.vida); }); },
  }; const P0 = GP.partes; delete P0.vida; GP.partes = { vida: VIDA, ...P0 };
})();
// ================= fios.js ================= e8075b30089a
// fios: o cabelo, a barba, as sobrancelhas e os cílios — as fitas que o arte/gente/fios.py escreveu (fios-album.js, fios-<pessoa>.js) e a luz do fio.
//   a figura      uma só para todos (o álbum): quanto de cada ponto um fio cobre, o fundo dele na mecha, um número de cada fio, para onde se inclina
//   a borda       duas malhas: a massa, por cobertura (alphaToCoverage na imagem de 4 amostras do js/post3d.js), sem ordenar nada — cada fita com um desvio seu,
//                 de menos de um degrau, para duas não taparem as mesmas amostras —; e o que é fino (a raiz da testa, o fio solto, a sobrancelha, o cílio, a barba)
//                 por cima dela, misturado, na ordem em que o fios.py o escreveu: da pele para fora
//   a luz         o fio é um cilindro lustroso: um brilho branco, estreito, puxado para a raiz; outro da cor do fio, mais largo, para a ponta, quebrado
//                 fio a fio; a luz que atravessa a mecha contra o sol; e a que se espalha entre os fios, na cor deles
//   a sombra      a segunda sombra lida como espessura: a luz morre aos poucos dentro do cabelo, primeiro o azul e por último o vermelho
(function () {
  const GP = window.__GP, cor = a => ({ value: { x: a[0], y: a[1], z: a[2] } });
  // (the album: its smaller versions come made — what the card would make thins the strands)
  function album(c) {
    const X = c.THREE, d = c.pac('fios:album'), t = new X.DataTexture(null, d.largo, d.alto, X.RGBAFormat, X.UnsignedByteType); t.generateMipmaps = false; t.minFilter = X.LinearMipmapLinearFilter; t.magFilter = X.LinearFilter; t.wrapS = t.wrapT = X.ClampToEdgeWrapping; t.anisotropy = 8; t.colorSpace = X.NoColorSpace; t.flipY = false;
    const abre = async s => new Uint8Array(await new Response(new Blob([GP.abre(s)]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
    GP.usa.push(t); GP.espera.push(Promise.all(d.niveis.map(async n => ({ data: await abre(n.z), width: n.w, height: n.h }))).then(M => { t.mipmaps = M; t.image = { data: M[0].data, width: d.largo, height: d.alto }; t.needsUpdate = true; })); return t;
  }
  let guarda = null; const doAlbum = c => { if (!guarda || guarda.p !== GP.pedido) guarda = { p: GP.pedido, t: album(c) }; return guarda.t; };

  function geometria(c, d) {
    const X = c.THREE, n = d.nv, g = new X.BufferGeometry(), q = GP.abre(d.v, Uint16Array), p = new Float32Array(n * 3); for (let k = 0; k < 3; k++) { const a = d.caixa[k], s = (d.caixa[k + 3] - a) / 65535; for (let i = 0; i < n; i++) p[i * 3 + k] = a + q[i * 3 + k] * s; }
    const at = (nome, b, k) => g.setAttribute(nome, new X.BufferAttribute(b, k, true)); g.setAttribute('position', new X.BufferAttribute(p, 3)); at('normal', GP.abre(d.n, Int8Array), 3); at('gpT', GP.abre(d.t, Int8Array), 3); at('uv', GP.abre(d.uv, Uint16Array), 2); at('gpF', GP.abre(d.f, Uint8Array), 4); at('gpG', GP.abre(d.g, Uint8Array), 4); g.setIndex(new X.BufferAttribute(GP.abre(d.i, Uint32Array), 1));
    if (d.formas) { g.morphAttributes.position = Object.keys(d.formas).map(k => { const f = d.formas[k], w = GP.abre(f.d, Int16Array), a = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) a[i] = w[i] * f.e; const b = new X.BufferAttribute(a, 3); b.name = k; return b; }); g.morphTargetsRelative = true; }
    return g;
  }

  const VERT_P = `
attribute vec3 gpT; attribute vec4 gpF; attribute vec4 gpG;
varying vec3 vFT; varying vec2 vFU; varying vec4 vFF; varying vec4 vFG;
`, VERT = `
vFU = uv; vFF = gpF; vFG = gpG;
`, FURO = `
uniform sampler2D fiAlbum; varying vec2 vFU; varying vec4 vFF; varying vec4 vFG;
float fiHash( float a, float b ) { return fract( sin( a * 127.1 + b * 311.7 ) * 43758.5453 ); }
`;
  const FRAG_P = FURO + `
varying vec3 vFT;
uniform vec3 fiRaiz; uniform vec3 fiPonta; uniform vec3 fiAlvo; uniform float fiFino;
vec3 fiTg; vec4 fiA; float fiN; float fiLuz; float fiPara; vec3 fiCor; float fiAlvura; float fiBrilho; float fiRente;
// (light in the hair: what stands before the point, as a thickness — it dies little by little, the blue first)
vec3 fiPassa( vec3 p, vec3 n ) {
	gpPassa = mix( 0.0030, 0.0078, fiAlvura ); gpMole = 1.0; float s = gpSombra( p, n ); gpPassa = 0.0; return pow( vec3( max( s, 1e-4 ) ), mix( vec3( 0.70, 1.0, 1.30 ), vec3( 0.94, 1.0, 1.09 ), fiAlvura ) );
}
vec3 fiManda( vec3 p, vec3 n, vec3 L ) { return gpChave( p, L ) ? fiPassa( p, n ) : vec3( 1.0 ); }
float fiG( float b, float x ) { return exp( - 0.5 * x * x / ( b * b ) ) / ( 2.5066 * b ); }
// (one light on a strand — Marschner's three ways, in Karis's short form: v is the way to the eye, l to the light)
void fiLuzes( vec3 l, vec3 v, vec3 n, vec3 col, inout vec3 dif, inout vec3 esp ) {
	float sl = clamp( dot( fiTg, l ), - 1.0, 1.0 ), sv = clamp( dot( fiTg, v ), - 1.0, 1.0 ), cd = cos( 0.5 * abs( asin( sv ) - asin( sl ) ) );
	vec3 lp = l - fiTg * sl, vp = v - fiTg * sv; float cf = dot( lp, vp ) * inversesqrt( dot( lp, lp ) * dot( vp, vp ) + 1e-4 ), ch = sqrt( saturate( 0.5 + 0.5 * cf ) );
	float j = ( fiN - 0.5 ) * 0.10, nl = dot( n, l ); col *= mix( 1.0, smoothstep( - 0.10, 0.34, nl ), fiRente ); // (a shaven hair stands a millimetre out of the cheek: where the cheek has turned from the light, so has it)
	// the first: white, narrow, toward the root
	float f1 = 0.046 + 0.954 * pow( 1.0 - sqrt( saturate( 0.5 + 0.5 * dot( v, l ) ) ), 5.0 );
	float R = fiG( 0.115, sl + sv + 0.085 + j ) * 0.25 * ch * f1 * ( 1.9 - 0.9 * fiAlvura );
	// the second: the colour of the strand, wider, toward the tip, broken strand by strand
	vec3 c2 = pow( fiCor, vec3( 0.8 / max( cd, 0.3 ) ) ); c2 *= 1.0 / ( 1.0 + 2.5 * dot( c2, vec3( 0.333 ) ) ) * ( 1.0 - 0.35 * fiAlvura );
	float TRT = 0.7 * fiG( 0.21, sl + sv - 0.13 + j * 2.2 ) * exp( 17.0 * cf - 16.78 ) * ( 0.35 + 1.3 * fiHash( floor( fiN * 23.0 ), 3.0 ) ) + fiG( 0.24, sl + sv - 0.12 + j * 2.0 ) * 0.055 * ch;
	// through the lock, against the light
	float TT = fiG( 0.17, sl + sv - 0.04 + j ) * exp( - 3.65 * cf - 3.98 ) * 1.6;
	vec3 ct = pow( fiCor, vec3( 0.55 ) );
	float frente = smoothstep( - 0.35, 0.25, nl );
	esp += col * ( ( vec3( R ) + c2 * TRT * 1.5 ) * frente + ct * TT * ( 1.0 - smoothstep( 0.0, 0.7, nl ) * 0.7 ) * smoothstep( - 0.8, - 0.25, nl ) ) * fiLuz * fiLuz * fiBrilho;
	// what goes from strand to strand: the mass seen as a mass, softer than a skin
	float w = saturate( ( nl + 0.45 ) / 1.45 ); w *= w * 1.1; float kj = sqrt( max( 1.0 - sl * sl, 0.0 ) );
	dif += col * fiCor * RECIPROCAL_PI * mix( w, w * kj, 0.45 ) * fiLuz;
}
`;
  const MAPA = `
fiA = texture2D( fiAlbum, vFU ); float fiTipo = vFG.x * 3.0; bool fiCasco = fiTipo > 0.5 && fiTipo < 1.5;
vec2 fiPx = fwidth( vFU ) * vec2( 2048.0, 1024.0 ); float fiLod = max( 0.0, log2( max( max( fiPx.x, fiPx.y ), 1e-4 ) ) );
fiN = fiA.g; fiPara = vFF.w;
float fiCobre = fiCasco ? 1.0 : saturate( fiA.a * ( 1.0 + 0.10 * min( fiLod, 4.0 ) ) );
if ( fiFino < 0.5 ) { float g = fiHash( floor( vFF.y * 255.0 ), 5.0 ) - 0.5; fiCobre = saturate( fiCobre + g * 0.2 * smoothstep( 0.0, 0.12, fiCobre ) * ( 1.0 - smoothstep( 0.88, 1.0, fiCobre ) ) ); }
if ( fiTipo > 1.5 && fiTipo < 2.5 ) fiCobre = 1.0 - pow( 1.0 - fiCobre, mix( mix( 3.2, 0.9, saturate( fiPara * 3.3 ) ), 1.3, smoothstep( 0.0, 0.5, vFF.z ) ) ); // (a tuft of lashes is a thing, not a veil: the skin does not show through its root, and its tip ends in nothing — but an old man's, thin and grey, are half lost)
if ( fiCobre < 0.02 ) discard;
// the colour of this strand: from the root to the tip, no two alike; and the white ones among the dark
float fiS = fiHash( floor( vFF.y * 255.0 ), 9.0 ); vec3 fiEsc = mix( fiRaiz, fiPonta, smoothstep( 0.05, 1.0, fiPara ) ) * ( 0.72 + 0.56 * mix( fiN, 0.5, saturate( fiLod * 0.25 ) ) ) * ( 0.90 + 0.20 * fiS );
float fiQ = 0.10 + 0.13 * min( fiLod, 4.0 ); fiAlvura = 1.0 - smoothstep( vFF.z - fiQ, vFF.z + fiQ, fract( fiN * 7.0 + vFF.y ) * 0.999 ); fiAlvura = mix( fiAlvura, vFF.z, saturate( fiLod * 0.3 - 0.3 ) ); fiAlvura *= step( 0.004, vFF.z );
fiCor = mix( fiEsc, fiAlvo * ( 0.85 + 0.25 * fiN ), fiAlvura );
fiRente = fiTipo > 2.5 ? 1.0 : 0.0; fiBrilho = 1.0; if ( fiTipo > 1.5 && fiTipo < 2.5 ) { fiCor *= mix( 0.22, 0.6, vFF.z ); fiBrilho = 0.02; } // (a lash is darker than the hair of the head)
// how much light comes to it: its place in the hair, and its place in its lock
fiLuz = ( fiTipo > 2.5 ? 0.8 : fiTipo > 1.5 ? 0.45 : 1.0 ) * vFF.x * mix( 0.34, 1.0, smoothstep( 0.05, 0.85, fiCasco ? fiA.r * 0.6 : fiA.r ) );
diffuseColor = vec4( fiCor, fiCobre );
`;
  const NORMAL = `
normal = normalize( vNormal ); vec3 nonPerturbedNormal2 = normal; fiTg = normalize( vFT );
{ vec3 b = normalize( cross( normal, fiTg ) ); fiTg = normalize( fiTg + b * ( fiA.b - 0.5 ) * 2.4 * ( vFG.y - 0.5 ) * 4.0 ); }
`;
  function remendos() {
    return [
      ['v', '#include <common>', '#include <common>' + VERT_P],
      ['v', '#include <begin_vertex>', '#include <begin_vertex>' + VERT + 'vFT = normalize( normalMatrix * gpT );\n'],
      ['v', '#include <defaultnormal_vertex>', 'vec3 transformedNormal = normalMatrix * objectNormal;'], // (the way out of the mass, on both faces of a ribbon)
      ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra + FRAG_P],
      ['f', '#include <map_fragment>', MAPA],
      ['f', '#include <normal_fragment_maps>', NORMAL],
      ...GP.acesaCom('directLight.color *= fiManda( gxWP, gxNW, directLight.direction );'),
      ['p', 'reflectedLight.directSpecular += irradiance * BRDF_GGX( directLight.direction, geometryViewDir, geometryNormal, material );', 'fiLuzes( directLight.direction, geometryViewDir, geometryNormal, directLight.color, reflectedLight.directDiffuse, reflectedLight.directSpecular );'],
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', ''],
      // (the sky on it: the mass takes it as a mass, and a wide band of it runs across the strands)
      ['p', 'reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', '{ vec3 a = normalize( geometryNormal + ( viewMatrix * vec4( 0.0, 1.0, 0.0, 0.0 ) ).xyz * 0.6 ); float sl = dot( fiTg, a ), sv = dot( fiTg, geometryViewDir ), o = fiLuz * fiLuz * fiBrilho; vec3 ir = irradiance; reflectedLight.indirectDiffuse += ir * fiCor * RECIPROCAL_PI * fiLuz * mix( 0.8, 1.15, fiAlvura ); reflectedLight.indirectSpecular += ir * RECIPROCAL_PI * o * ( 0.020 * fiG( 0.30, sl + sv + 0.06 ) + pow( fiCor, vec3( 0.7 ) ) * 0.10 * fiG( 0.42, sl + sv - 0.12 ) ); }'],
    ];
  }
  function material(c, U, fino) {
    const X = c.THREE, m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6, metalness: 0, side: X.DoubleSide }); if (fino) { m.transparent = true; m.depthWrite = false; } else m.alphaToCoverage = true;
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, U, { fiFino: { value: fino ? 1 : 0 } }); GP.remenda(sh, remendos()); }; m.customProgramCacheKey = () => 'gp:fios'; return m;
  }
  // (its shadow: the strands, not the ribbon — a cut that half a cover passes)
  function sombra(c, U) {
    const X = c.THREE, m = new X.MeshDepthMaterial({ depthPacking: X.RGBADepthPacking, side: X.DoubleSide }); m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U); GP.remenda(sh, [['v', '#include <common>', '#include <common>' + VERT_P], ['v', '#include <begin_vertex>', '#include <begin_vertex>' + VERT], ['f', '#include <common>', '#include <common>' + FURO], ['f', '#include <map_fragment>', 'if ( abs( vFG.x * 3.0 - 1.0 ) > 0.5 && texture2D( fiAlbum, vFU, 1.0 ).a < 0.42 ) discard;\n']]); }; m.customProgramCacheKey = () => 'gp:fios-sombra'; return m;
  }

  // the roots: what is seen of the scalp and of a shaven cheek between the hairs — each root a stroke, and the shadow of those still under the skin. A picture on the skin's own triangles, over them
  function raizes(c, d, U) {
    const X = c.THREE, g = GP.malhaDaPele && GP.malhaDaPele(c); if (!g || !d.raiz) return null; g.setIndex(new X.BufferAttribute(GP.abre(d.raiz.i, Uint32Array), 1));
    const m = new X.MeshStandardMaterial({ color: 0xffffff, roughness: 0.75, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), V = Object.assign({ fiMapa: { value: GP.imagem(d.raiz.img, { aniso: 8 }) }, fiBranco: { value: d.cor.branco } }, U);
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, GP.U, V); GP.remenda(sh, [['v', '#include <common>', '#include <common>\nvarying vec2 vRU;'], ['v', '#include <begin_vertex>', '#include <begin_vertex>\nvRU = uv; transformed += normal * 0.00012;\n'], ['f', '#include <common>', '#include <common>\nvarying vec2 vRU; uniform sampler2D fiMapa; uniform vec3 fiRaiz; uniform vec3 fiAlvo; uniform float fiBranco;'], ['f', '#include <lights_pars_begin>', '#include <lights_pars_begin>\n' + GP.GLSL.sombra], ['f', '#include <map_fragment>', `
vec3 rz = texture2D( fiMapa, vRU ).rgb; float rzB = smoothstep( fiBranco + 0.06, fiBranco - 0.06, rz.g ); float rzS = rz.b * 0.80, rzF = min( rz.r * 1.25, 1.0 );
diffuseColor.a = 1.0 - ( 1.0 - rzS ) * ( 1.0 - rzF ); diffuseColor.rgb = mix( fiRaiz * 1.7 + vec3( 0.012, 0.016, 0.022 ), mix( fiRaiz, fiAlvo * 0.8, rzB ), rzF / max( diffuseColor.a, 1e-3 ) );
`], ...GP.recebe]); }; m.customProgramCacheKey = () => 'gp:fios-raiz'; const o = new X.Mesh(g, m); o.name = 'fios-raiz'; o.userData.semSombra = true; o.updateMorphTargets(); o.renderOrder = 2; return o;
  }

  GP.parte('fios', {
    ordem: 40,
    faz(c) {
      const d = c.pac('fios:' + c.quem); if (!d || !c.pac('fios:album')) return null; const X = c.THREE, U = { fiAlbum: { value: doAlbum(c) }, fiRaiz: cor(d.cor.raiz), fiPonta: cor(d.cor.ponta), fiAlvo: cor(d.cor.alvo) }, s = sombra(c, U), S = [], z = raizes(c, d, U); if (z) S.push(z);
      for (const p of ['cabelo', 'rosto']) { const q = d[p] && d[p][Math.min(c.nivel, d[p].length - 1)]; if (!q) continue; const o = new X.Mesh(geometria(c, q), material(c, U, p === 'rosto')); o.name = 'fios-' + p; if (p === 'rosto') o.renderOrder = 3; o.userData.sombra = s; o.customDepthMaterial = s; if (q.formas) o.updateMorphTargets(); if (c.nivel !== 2 && d[p][2]) o.userData.dobro = geometria(c, d[p][2]); S.push(o); }   // (dobro: the light double that throws its shade, pele-malha.js)
      return S;
    },
    cada(c) { c.grupo.traverse(o => { if ((o.name === 'fios-rosto' || o.name === 'fios-raiz') && GP.vidaDaPele) GP.vidaDaPele(o, c.vida); }); },
  });
})();
// ================= pano.js ================= ac6a8af2cf29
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
		// (the darn: another thread half as thick again, over and under, by a hand in a hurry: a shade paler than the cloth and no more, each thread left off where it liked, and the wool round it drawn in a little)
		vec2 q = ( cm - pnD.xy ) / pnD.zw, gd = cm / 0.00095, gi = floor( gd ); float re = max( abs( q.x ) + ( pnH( vec2( gi.y, 5.0 ) ) - 0.3 ) * 0.42 + ( pnR( cm.y * 260.0 ) - 0.5 ) * 0.5, abs( q.y ) + ( pnH( vec2( gi.x, 9.0 ) ) - 0.3 ) * 0.46 + ( pnR( cm.x * 260.0 + 31.0 ) - 0.5 ) * 0.5 ), ce = step( re, 1.0 ) * step( vBo.y, 0.5 );
		if ( ce > 0.5 ) { vec2 e = fract( gd ) - 0.5; float k = step( 0.5, fract( ( gi.x + gi.y ) * 0.5 ) ), a = k > 0.5 ? e.x : e.y, b = k > 0.5 ? e.y : e.x, viz = smoothstep( 1.0, 2.6, 0.00095 / max( length( fwidth( cm ) ), 1e-6 ) ); vec2 n = k > 0.5 ? vec2( a * 1.3, b * 0.7 ) : vec2( b * 0.7, a * 1.3 ); inc = mix( vec2( 0.0 ), n * 0.8, viz ); c *= vec3( 1.11, 1.10, 1.07 ) * ( 0.95 + 0.10 * pnH( k > 0.5 ? vec2( gi.x, 1.0 ) : vec2( gi.y, 2.0 ) ) ); f2 = mix( 1.0, 1.10 - 1.1 * a * a - 0.4 * b * b, viz ); }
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
// ================= miudezas.js ================= db0cad1896eb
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
// ================= olho.js ================= 7042081a90e8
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
uniform vec4 oR; uniform vec4 oI; uniform vec4 oQ; uniform vec3 oBranco; uniform vec3 oCanto;
// oR: the globe's radius, the height of the cornea's foot, the cornea's radius, the height of its middle · oI: the iris' radius, the pupil's, the height of the iris, where the pupil's edge is in the figure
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
		// (what the wet mirrors is what the skin is lit by: over the person and under her, and the flame that rules)
		vec3 oDf = normalize( gpLuz.xyz - gxWP * gpLuz.w );
		reflectedLight.directSpecular += oMundo( gpCeu( vec3( 0.0, 1.0, 0.0 ) ), gpCeu( vec3( 0.0, - 1.0, 0.0 ) ), gpFogo.rgb * 0.25, oDf, gxIn );
	}`;
  const INDIRETA = `{
		// (the sky's blue half taken off: a part of what reaches the white has crossed the flesh of the lids)
		vec3 oI0 = irradiance, oIr = mix( oI0, dot( oI0, vec3( 0.30, 0.55, 0.15 ) ) * vec3( 1.07, 1.0, 0.90 ), 0.55 ); vec3 oB = oIr * vec3( 0.40, 0.22, 0.17 ) * ( 1.0 - oCeu ) * 0.6;
		reflectedLight.indirectDiffuse += RECIPROCAL_PI * ( oIr * oCeu * mix( oAlb, oIri * 0.85, oMi ) + oB * mix( oAlb, oIri * 0.4, oMi ) );
	}`;
  // (the second shadow asked from three places before the lids, straight ahead of the face — the brow's, the nose's, the hair's; the lids' own is oPalp's —, and what is between them is between them: asked point by point, a shade ended on the white in a step)
  const RECEBE = GP.recebe.map(r => [r[0], r[1], r[2].replace('gpTom * gpManda( gxWP, gxNW,', 'oManda( gxWP,')]), MANDA = `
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
      ['l', 'gxIn = gxVolAt( gxWP, gxNW, gxV, gxVD, gxVS );', 'gxIn = gxVolAt( gxWP, gxNW, gxV, gxVD, gxVS ); oDentro = gxIn;'], ['f', '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + FRAG], ['f', '#include <lights_fragment_maps>', LUZ],
      ['p', 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'reflectedLight.directDiffuse += oDifusa( directLight.direction, directLight.color ) * RECIPROCAL_PI;'],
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
        oR: { value: new X.Vector4(r, f.z0, K.rc, f.zc) }, oI: { value: new X.Vector4(K.ri, 1.9, f.z0 - 0.35, d.pup) }, oQ: { value: new X.Vector4(d.veias, d.ambar, d.arco, 0.075) }, oBranco: { value: v3(d.branco) }, oCanto: { value: v3(d.canto) } };
      const o = new X.Mesh(forma(c, d, K), material(c, d, U)), m4 = new X.Matrix4(); o.name = 'olho'; o.userData.semSombra = true; o.onBeforeRender = (rr, sc, cam) => { U.oV.value.setFromMatrix4(m4.multiplyMatrices(cam.matrixWorldInverse, o.matrixWorld)); };
      c.olhos = { malha: o, U }; return o;
    },
    cada(c) {
      const S = c.olhos, d = c.pac('olho:' + c.quem); if (!S) return; palpebras(c, d, S); olha(c, d, S);
      // (the pupil by the light there is: a pin at noon, wide by a fire; less in the old)
      const v = c.vida || {}, sol = c.G.Realm.sun ? c.G.Realm.sun.intensity : 1, luz = GP.dentro ? Math.min(1, sol) * 0.25 : Math.min(1, sol / 2); S.U.oI.value.y = v.pupila || (2.75 - 1.35 * Math.sqrt(luz)) * d.pupila; S.U.oQ.value.w = GP.dentro ? 0.15 : 0.075;
    },
  });
})();
