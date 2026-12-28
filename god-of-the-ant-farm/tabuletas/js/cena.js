'use strict';
// ============================================================
//  T.Cena: o desenhista, o relógio, a câmera, os toques na mesa.
//  O lugar (o tampo, as chamas, o salão) está em cena-lugar.js; a luz
//  que o ouro reflete e o acabamento da imagem, em cena-luz.js.
//
//  AS MEDIDAS DA MESA (para quem põe coisas nela)
//   · y = 0 é o tampo; +x é a direita; +z vem para você; o altar fica em marcas().altar.
//   · uma tabuleta tem 1 × 1,4; deitada na mesa com a cara para cima: rotation.x = -PI/2, y = 0,0375 (+ a altura da passadeira, marcas().chao).
//   · T.Cena.marcas() → onde cabe cada coisa NESTA tela (em pé, deitada, PC); muda de forma quando a tela muda: T.ouve('cena:medida', …).
//
//  AS PORTAS (CONTRATO §7) e o que há a mais, para quem precisar:
//   abre(canvas) · cena, camera, renderer, rel · lugar(povo) · cadaQuadro(fn(dt, t)) → desfaz · anima(s, fn(k), curva) · curvas
//   camara(pose, s) · treme(f, s) · clarao(cor, f, s) · escurece(k, s) · tempo(k) · brasas(k) · ponto(x, y) · pega(x, y, objs) · naTela(v)
//   qualidade (0, 1, 2; escrever fixa) · pausa(bool)
//   a mais: marcas() · chama({ alto, cor, luz }) → { obj, forca(k), solta() } · onda(p, { dura, raio, larg, f }) · quadro(dt) e manual (as provas andam quadro a quadro) · conta()
// ============================================================
(function (T) {
  const Ce = T.Cena = { cena: null, camera: null, renderer: null, rel: 1, manual: false, larg: 390, alt: 700, t: 0, pouco: false };
  const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

  // ------------------------------ as curvas ------------------------------
  const C = Ce.curvas = {
    reta: k => k,
    suave: k => k * k * (3 - 2 * k),
    sai: k => 1 - Math.pow(1 - k, 3),                       // chega devagar
    entra: k => k * k * k,                                    // ganha velocidade: uma coisa que cai
    entraSai: k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
    mola: k => k <= 0 ? 0 : k >= 1 ? 1 : 1 + Math.pow(2, -9 * k) * Math.sin((k * 9 - .75) * 2.0944) * 1,
    passa: k => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2),   // passa um pouco do lugar e volta
    quica: k => { const n = 7.5625, d = 2.75; return k < 1 / d ? n * k * k : k < 2 / d ? n * (k -= 1.5 / d) * k + .75 : k < 2.5 / d ? n * (k -= 2.25 / d) * k + .9375 : n * (k -= 2.625 / d) * k + .984375; },
    vaiVolta: k => Math.sin(k * Math.PI),
  };

  // um tremor liso, sem sorteio: três ondas que nunca se encontram
  Ce.ruido = (t, s) => .5 * Math.sin(t * 1.0 + s * 12.9) + .3 * Math.sin(t * 2.17 + s * 7.3) + .2 * Math.sin(t * 4.63 + s * 3.1);

  // ------------------------------ os níveis ------------------------------
  const NIVEL = [
    { dpr: 1.25, posta: 0, amostras: 0, sombra: 1024, nome: 'leve' },
    { dpr: 1.6, posta: 1, amostras: 4, sombra: 1024, nome: 'média' },
    { dpr: 2, posta: 1, amostras: 4, sombra: 2048, nome: 'alta' },
  ];
  let nivel = 1, fixo = false, tentou = false, amostra = [], esperaAte = 0;
  Object.defineProperty(Ce, 'qualidade', { get: () => nivel, set: n => { fixo = n !== 'auto'; if (fixo) poeNivel(T.prende(n | 0, 0, 2)); } });
  Ce.nivel = () => NIVEL[nivel];

  function poeNivel(n) {
    nivel = n; amostra = []; esperaAte = agora() + 2500;
    if (!Ce.renderer) return;
    if (Ce.luz && Ce.luz.shadow.mapSize.x !== NIVEL[n].sombra) { const s = Ce.luz.shadow; s.mapSize.set(NIVEL[n].sombra, NIVEL[n].sombra); if (s.map) { s.map.dispose(); s.map = null; } }
    mede(true); T.diz('cena:qualidade', n);
  }
  function pesaQuadro(ms) {                                   // o tempo do quadro escolhe o nível: desce logo, sobe uma vez só
    if (fixo || Ce.manual || agora() < esperaAte || ms > 400) return;
    amostra.push(ms); if (amostra.length < 70) return;
    const o = amostra.slice().sort((a, b) => a - b), p = o[Math.floor(o.length * .7)]; amostra = [];
    if (p > 24 && nivel > 0) { tentou = true; poeNivel(nivel - 1); }
    else if (p < 17.6 && nivel < 2 && !tentou) { tentou = true; poeNivel(nivel + 1); }
  }
  const agora = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());

  // ------------------------------ abrir ------------------------------
  Ce.abre = async function (canvas) {
    if (Ce.renderer) return Ce;
    const mm = q => { try { return window.matchMedia(q).matches; } catch (e) { return false; } };
    Ce.pouco = mm('(prefers-reduced-motion: reduce)'); Ce.dedo = mm('(pointer: coarse)');
    const q = /[?&]q=([012])/.exec(location.search); nivel = q ? +q[1] : Ce.dedo ? 1 : 2; fixo = !!q;
    let r; try { r = new THREE.WebGLRenderer({ canvas, antialias: nivel === 0, alpha: false, powerPreference: 'high-performance', stencil: false }); }
    catch (e) { T.diz('cena:sem', e); throw new Error('este aparelho não consegue desenhar a mesa (WebGL 2)'); }
    Ce.renderer = r; Ce.canvas = canvas; r.setClearColor(0x070504, 1); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
    r.toneMapping = THREE.CustomToneMapping; r.toneMappingExposure = 1; r.info.autoReset = false; r.debug.checkShaderErrors = /[?&]prova/.test(location.search);
    const c = Ce.cena = new THREE.Scene(); c.background = new THREE.Color(0x070504);
    Ce.camera = new THREE.PerspectiveCamera(34, 1, .1, 60); c.add(Ce.camera);
    // a luz que manda: uma chama alta, à esquerda e um pouco à frente (o que se segura de pé também a recebe); o cone dela morre antes da beira da mesa e o altar fica o mais claro
    const L = Ce.luz = new THREE.SpotLight(0xffc98a, 230, 0, .50, .95, 2); L.position.set(-3.7, 7.6, 1.9); L.target.position.set(.1, 0, -.1); L.castShadow = true;
    L.shadow.mapSize.set(NIVEL[nivel].sombra, NIVEL[nivel].sombra); L.shadow.camera.near = 3; L.shadow.camera.far = 16; L.shadow.bias = -.0006; L.shadow.normalBias = .02; L.shadow.radius = 3; c.add(L, L.target);
    const F = Ce.fria = new THREE.DirectionalLight(0x86a9ea, 1.05); F.position.set(5.5, 3.6, -5.5); c.add(F);
    if (Ce.Luz) Ce.Luz.abre(r, c);
    if (Ce.Lugar) Ce.Lugar.abre(c);
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); perdido = true; T.diz('cena:perdeu'); }, false);
    canvas.addEventListener('webglcontextrestored', () => { perdido = false; T.tenta('cena:voltou', () => { if (Ce.Luz) Ce.Luz.refaz(); mede(true); }); T.diz('cena:voltou'); liga(); }, false);
    addEventListener('resize', () => mede()); if (window.ResizeObserver) new ResizeObserver(() => mede()).observe(canvas);
    document.addEventListener('visibilitychange', liga); addEventListener('pageshow', liga);
    if (!Ce.dedo) addEventListener('pointermove', e => { if (e.pointerType === 'mouse') { rato.x = e.clientX / innerWidth * 2 - 1; rato.y = e.clientY / innerHeight * 2 - 1; } mexeu = agora(); }, { passive: true });
    addEventListener('pointerdown', () => { mexeu = agora(); }, { passive: true });
    mede(true); poePose('titulo', 0); liga(); return Ce;
  };
  let perdido = false, mexeu = 0; const rato = { x: 0, y: 0, sx: 0, sy: 0 };

  function mede(forca) {
    const c = Ce.canvas; if (!c || !Ce.renderer) return;
    const w = Math.max(1, c.clientWidth || innerWidth), h = Math.max(1, c.clientHeight || innerHeight), d = Math.min(window.devicePixelRatio || 1, NIVEL[nivel].dpr);
    if (!forca && w === Ce.larg && h === Ce.alt && d === Ce.dpr) return;
    Ce.larg = w; Ce.alt = h; Ce.rel = w / h; Ce.dpr = d; Ce.renderer.setPixelRatio(d); Ce.renderer.setSize(w, h, false);
    Ce.camera.aspect = Ce.rel; Ce.camera.updateProjectionMatrix(); if (Ce.Luz) Ce.Luz.medida(Math.round(w * d), Math.round(h * d), NIVEL[nivel]);
    if (cam.nome) poePose(cam.nome, .001); T.diz('cena:medida', { larg: w, alt: h, rel: Ce.rel }); if (!rodando) Ce.quadro(0);
  }

  // ------------------------------ as marcas: onde cabe cada coisa ------------------------------
  // em pé, a mesa é comprida: o outro em cima, você embaixo. Deitada (e no PC), os dois lutam lado a lado com o altar no meio.
  Ce.marcas = function (rel) {
    const pe = (rel || Ce.rel) < 1, y = .012;
    return pe ? { pe, chao: y, altar: V3(0, y, -.35), minha: V3(0, y, 1.12), dela: V3(0, y, -1.82), mao: V3(0, .55, 3.05), maoDela: V3(0, .5, -3.35), braseiro: V3(-1.42, y, 2.05),
      monte: V3(1.42, y, 1.95), monteDela: V3(-1.42, y, -2.75), submundo: V3(1.46, y, .55), submundoDela: V3(-1.46, y, -1.3), caminho: V3(-1.5, y, -.35), ganhas: V3(-1.45, y, .85), ganhasDela: V3(1.45, y, -1.75) }
      : { pe, chao: y, altar: V3(0, y, -.35), minha: V3(-1.45, y, -.3), dela: V3(1.45, y, -.3), mao: V3(0, .5, 2.35), maoDela: V3(0, .5, -2.75), braseiro: V3(-2.6, y, 1.35),
        monte: V3(3.0, y, 1.3), monteDela: V3(-3.0, y, -1.75), submundo: V3(2.1, y, 1.25), submundoDela: V3(-2.1, y, -1.75), caminho: V3(0, y, -1.75), ganhas: V3(-3.3, y, .35), ganhasDela: V3(3.3, y, -.9) };
  };

  // ------------------------------ a câmera ------------------------------
  // cada pose diz o que tem de caber (o centro, a largura, a altura) e de que inclinação se olha; a distância sai da tela.
  const POSES = {
    titulo: pe => pe ? { c: [0, .75, -.2], w: 3.5, h: 3.6, inc: 17, fov: 36 } : { c: [0, .72, -.2], w: 6.2, h: 2.9, inc: 14, fov: 32 },
    mesa: pe => pe ? { c: [0, .1, -.05], w: 3.72, h: 6.3, inc: 58, fov: 36 } : { c: [0, .1, -.1], w: 7.2, h: 4.75, inc: 54, fov: 32 },
    escolha: pe => pe ? { c: [0, .1, .25], w: 3.6, h: 6.1, inc: 60, fov: 36 } : { c: [0, .1, .1], w: 7.0, h: 4.55, inc: 55, fov: 32 },
    duelo: pe => pe ? { c: [0, .1, -.35], w: 2.6, h: 4.55, inc: 56, fov: 36 } : { c: [0, .1, -.3], w: 5.0, h: 2.75, inc: 50, fov: 32 },
    altar: pe => pe ? { c: [0, .28, -.35], w: 2.0, h: 2.6, inc: 42, fov: 36 } : { c: [0, .28, -.35], w: 3.6, h: 1.9, inc: 38, fov: 32 },
    carta: pe => pe ? { c: [0, .9, .6], w: 1.5, h: 2.7, inc: 12, fov: 34 } : { c: [0, .9, .6], w: 4.2, h: 1.9, inc: 10, fov: 32 },
    arca: pe => pe ? { c: [0, .7, .1], w: 3.1, h: 3.8, inc: 26, fov: 36 } : { c: [0, .7, .1], w: 5.4, h: 2.8, inc: 22, fov: 32 },
    fim: pe => pe ? { c: [0, .5, -.6], w: 4.2, h: 5.2, inc: 32, fov: 38 } : { c: [0, .5, -.6], w: 7.6, h: 4.1, inc: 28, fov: 34 },
  };
  Ce.poses = POSES;
  const cam = { nome: '', v: [0, 0, 0, 8, 58, 34], a: [0, 0, 0, 8, 58, 34], d: [0, 0, 0, 0, 0, 0], om: 6 };   // valor, alvo, velocidade: x, y, z, distância, inclinação, abertura
  function alvoDe(pose) {
    const pe = Ce.rel < 1, P = typeof pose === 'string' ? (POSES[pose] || POSES.mesa)(pe) : pose, f = (P.fov || 34) * Math.PI / 360, tv = Math.tan(f), th = tv * Ce.rel;
    const d = Math.max(P.h / 2 / tv * (P.inc ? Math.max(.55, Math.sin(P.inc * Math.PI / 180) * .35 + .65) : 1), P.w / 2 / th); return [P.c[0], P.c[1], P.c[2], d, P.inc || 0, P.fov || 34];
  }
  function poePose(pose, s) { if (typeof pose === 'string') cam.nome = pose; else cam.nome = pose; cam.a = alvoDe(pose); if (!s || s <= .001) { cam.v = cam.a.slice(); cam.d.fill(0);
    } else cam.om = 5.2 / Math.max(.12, s); }
  // pose: um nome, ou { c: [x, y, z], w, h, inc (graus acima da mesa), fov }
  Ce.camara = function (pose, s) { s = s == null ? .9 : s; if (Ce.pouco) s = Math.min(s, .5); poePose(pose, s); agita(s + .5); return s ? Ce.anima(s, () => { }, C.reta) : Promise.resolve(); };

  const treme = { f: 0, t: 0, d: 1 };
  Ce.treme = function (f, s) { f = (f == null ? .5 : f) * (Ce.pouco ? .12 : 1); if (f >= treme.f * (1 - treme.t / treme.d)) { treme.f = f; treme.t = 0; treme.d = s || .45; } agita(1); };
  const mira = new THREE.Vector3();
  function moveCamera(dt) {
    const n = Math.max(1, Math.ceil(dt / .02)), h = dt / n, w = cam.om;
    for (let k = 0; k < n; k++) for (let i = 0; i < 6; i++) { const x = cam.v[i] - cam.a[i]; cam.d[i] += (-w * w * x - 2 * w * cam.d[i]) * h; cam.v[i] += cam.d[i] * h; }
    const t = Ce.t, r = Ce.pouco ? 0 : 1, K = 1 - Math.exp(-dt * 4); rato.sx += (rato.x - rato.sx) * K; rato.sy += (rato.y - rato.sy) * K;
    const v = cam.v, az = (Ce.ruido(t * .21, 1) * .35 + rato.sx * 1.6) * r, inc = T.prende(v[4] + (Ce.ruido(t * .17, 2) * .3 - rato.sy * .9) * r, 2, 88), a = inc * Math.PI / 180, b = az * Math.PI / 180,
      d = v[3] * (1 + Ce.ruido(t * .13, 3) * .004 * r);
    const c = Ce.camera; mira.set(v[0], v[1], v[2]); c.position.set(v[0] + Math.sin(b) * Math.cos(a) * d, v[1] + Math.sin(a) * d, v[2] + Math.cos(b) * Math.cos(a) * d); c.up.set(0, 1, 0); c.lookAt(mira);
    if (treme.f > 0) { treme.t += dt; const k = 1 - treme.t / treme.d; if (k <= 0) treme.f = 0; else { const f = treme.f * k * k * .06, q = treme.t * 46; c.position.x += Ce.ruido(q, 5) * f;
      c.position.y += Ce.ruido(q * 1.1, 6) * f; c.rotation.z += Ce.ruido(q * .9, 7) * f * .16; } }
    if (Math.abs(c.fov - v[5]) > .001) { c.fov = v[5]; c.updateProjectionMatrix(); } c.updateMatrixWorld();
  }

  // ------------------------------ o relógio ------------------------------
  const quadros = new Set(), animas = new Set(); let rodando = false, pausado = false, ult = 0, vel = 1, agitado = 0, pulou = false;
  Ce.cadaQuadro = fn => { const o = { fn }; quadros.add(o); agita(3); return () => quadros.delete(o); };
  Ce.anima = function (s, fn, curva) {
    const f = typeof curva === 'function' ? curva : C[curva] || C.suave;
    return new Promise(ok => { if (!(s > 0)) { T.tenta('anima', () => fn(1)); return ok(); } animas.add({ t: 0, s, fn, f, ok }); T.tenta('anima', () => fn(f(0))); });
  };
  Ce.espera = s => Ce.anima(s, () => { }, C.reta);
  Ce.tempo = k => { vel = k == null ? 1 : Math.max(.02, k); };
  Ce.pausa = b => { pausado = !!b; liga(); };
  const agita = Ce.agita = s => { agitado = Math.max(agitado, agora() + (s || 1) * 1000); };
  function liga() { const deve = !!Ce.renderer && !pausado && !perdido && !document.hidden && !Ce.manual; if (deve && !rodando) { rodando = true; ult = 0; requestAnimationFrame(bate); } }
  Ce.liga = liga;
  function bate(ts) {
    if (pausado || perdido || document.hidden || Ce.manual) { rodando = false; return; }
    requestAnimationFrame(bate); if (!ult) { ult = ts - 16; }
    const ms = ts - ult;
    // quando só as chamas se mexem, metade dos quadros basta: o telefone não esquenta
    if (Ce.dedo && !animas.size && ts > agitado && agora() - mexeu > 2500 && ms < 24) { pulou = true; return; }
    ult = ts; if (!pulou) pesaQuadro(ms); pulou = false; Ce.quadro(Math.min(ms / 1000, .1));
  }
  // um quadro: o mundo anda dt segundos e é desenhado. As provas chamam à mão (Ce.manual = true).
  Ce.quadro = function (dt) {
    if (!Ce.renderer || perdido) return; const real = dt; dt *= vel; Ce.t += dt; Ce.dt = dt;
    for (const a of [...animas]) { a.t += dt; const k = Math.min(1, a.t / a.s); T.tenta('anima', () => a.fn(a.f(k))); if (k >= 1) { animas.delete(a); a.ok(); } }
    for (const o of [...quadros]) { try { o.fn(dt, Ce.t); } catch (e) { quadros.delete(o); T.erro('cadaQuadro', e); } }
    moveCamera(real); if (Ce.Lugar) T.tenta('lugar', () => Ce.Lugar.quadro(dt, Ce.t));
    Ce.renderer.info.reset(); if (Ce.Luz) Ce.Luz.desenha(real); else Ce.renderer.render(Ce.cena, Ce.camera);
  };
  Ce.conta = () => { const i = Ce.renderer.info; return { desenhos: i.render.calls, triangulos: i.render.triangles, imagens: i.memory.textures, programas: i.programs.length, nivel,
    mb: Math.round((T.Tabuleta && T.Tabuleta.Arte ? T.Tabuleta.Arte.peso() : 0) + Ce.Lugar.peso()), alvosMb: Math.round(Ce.Luz.peso()) }; };

  // ------------------------------ a luz da hora: clarões e sombras ------------------------------
  Ce.clarao = function (cor, forca, s) { const L = Ce.Luz; if (!L) return Promise.resolve(); const c = new THREE.Color(cor || '#ffe9c0'), f = (forca == null ? .6 : forca) * (Ce.pouco ? .35 : 1), o = L.clarao(c);
    return Ce.anima(s || .35, k => { o.k = f * (1 - k) * (1 - k); }, C.reta).then(() => o.fim()); };
  // a onda de um golpe: a imagem se dobra num anel que nasce no ponto p da mesa (só no acabamento inteiro)
  Ce.onda = (p, o) => { if (Ce.Luz && !Ce.pouco) Ce.Luz.onda(p, o || {}); };
  let escuro = 0, passoEsc = 0;
  Ce.escurece = function (k, s) { const de = escuro, n = ++passoEsc; return Ce.anima(s == null ? .4 : s, q => { if (n !== passoEsc) return; escuro = de + (T.prende(k, 0, 1) - de) * q;
    if (Ce.Luz) Ce.Luz.escuro = escuro; }); };
  Ce.brasas = k => { if (Ce.Lugar) Ce.Lugar.brasas(k); };
  let ultLugar = 0;
  Ce.lugar = async function (povo) { const n = ++ultLugar; if (Ce.Lugar) await Ce.Lugar.poe(povo, () => n !== ultLugar); };
  Ce.chama = o => Ce.Lugar ? Ce.Lugar.chama(o || {}) : { obj: new THREE.Group(), forca() { }, solta() { } };

  // ------------------------------ o dedo ------------------------------
  const raio = new THREE.Raycaster(), pt = new THREE.Vector2(), plano = new THREE.Plane(V3(0, 1, 0), 0);
  function mirar(x, y) { const r = Ce.canvas.getBoundingClientRect(); pt.set((x - r.left) / r.width * 2 - 1, 1 - (y - r.top) / r.height * 2); raio.setFromCamera(pt, Ce.camera); return raio; }
  Ce.raio = (x, y) => mirar(x, y).ray;
  Ce.ponto = (x, y, alto) => { plano.constant = -(alto || 0); return mirar(x, y).ray.intersectPlane(plano, V3(0, 0, 0)); };
  Ce.pega = function (x, y, objs) {
    const R = mirar(x, y); let m = null, md = 1e9;
    for (const o of objs || []) { const g = o && (o.obj || o); if (!g || !g.visible) continue; const h = R.intersectObject(g, true).find(i => !i.object.userData.semToque);
      if (h && h.distance < md) { md = h.distance; m = o; } } return m;
  };
  Ce.naTela = function (v) { const p = (v.isObject3D ? v.getWorldPosition(V3(0, 0, 0)) : v.clone()).project(Ce.camera), r = Ce.canvas.getBoundingClientRect();
    return { x: r.left + (p.x + 1) / 2 * r.width, y: r.top + (1 - p.y) / 2 * r.height, atras: p.z > 1 }; };
})(window.T = window.T || {});
