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
})();
