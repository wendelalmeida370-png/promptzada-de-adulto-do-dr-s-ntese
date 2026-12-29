'use strict';
// ============================================================
//  MEDIDOR: what a frame costs the graphics card, by pass and by
//  piece (D-1418). Every ceiling of the plan was a sum of guesses:
//  this is what measures them on a real card — the owner's, by a
//  photograph of the line in the corner of the screen.
//    G.Medidor.liga(true)          the meter on (false: off, and it costs nothing)
//    G.Medidor.liga(piece, 0 | 1)  a big piece's switch: off, it is not drawn;
//                                  on again, the picture is the one before, for
//                                  nothing of the world or of the drawing is
//                                  written — or, for a piece that says so
//                                  (Md.peca), the way of before in its place
//    G.Medidor.abre(nome) / fecha(nome)   whose the work between them is
//    G.Medidor.quadro()            → { nome: ms of the card }, smoothed
//  The card answers late and only for what is asked one at a time, so
//  one frame in CADA is measured: one whole, the next cut wherever the
//  piece being drawn changes. The sum of the pieces has to come near
//  the whole (Md.info().acerto) or the numbers are not to be believed.
//  Where the card does not say (EXT_disjoint_timer_query_webgl2 is
//  missing: most telephones), only the time between two frames.
//  Only seen: it reads the clock and the renderer, never the world.
// ============================================================
(function (G) {
  const Md = G.Medidor = { on: false, placa: false };
  Md.CADA = 4; const MAXQ = 380, ESPERA = 8, ALISA = 0.8, agora = () => performance.now();
  // (the pieces by the names the line and the workbench show)
  const NOMES = Md.NOMES = { chao: 'chão', cidade: 'cidade', interior: 'interiores', sala: 'salas e fachadas', gente: 'gente', bichos: 'bichos', coisas: 'coisas', arvores: 'árvores e mata', capim: 'capim', agua: 'água', ceu: 'céu e nuvens', fogo: 'fogo, chuva e fumaça', relevo: 'rochas e horizonte', sombra: 'sombras', acabamento: 'mistura final', fila: 'fila', resto: 'resto' };
  let ren = null, gl = null, EXT = null, original = null, frame = 0, modo = '', aqui = null, usadas = 0;
  const PILHA = [], VAGOS = [], PEND = []; let atual = null; // (whose the work is now; free queries; the frames the card has not answered)
  const PLACA = new Map(), CPU = new Map(), DES = new Map(); let inteiro = 0, soma = 0, entre = 0, cpuT = 0, tCpu = 0, tQuadro = 0;
  const NADA = new Set(), PECAS = new Map(); // (the pieces switched off; those that bring a switch of their own)
  const alisa = (M, k, v) => M.set(k, M.has(k) ? M.get(k) * ALISA + v * (1 - ALISA) : v);

  // ------------------------------ whose is it ------------------------------
  const DONO = new WeakMap(); let MATS = null;
  function mats() { MATS = new Map(); const M = G.Realm && G.Realm.mats ? G.Realm.mats() : {}; const de = { land: 'chao', solid: 'cidade', flora: 'arvores', plant: 'arvores', leaf: 'arvores', water: 'agua', ice: 'agua', fall: 'agua', wallWater: 'agua' }; if (G.Build3D && G.Build3D.glassMat) MATS.set(G.Build3D.glassMat(), 'cidade'); for (const k in M) if (M[k]) { const n = de[k] || (/^inner/.test(k) ? 'interior' : null); if (n) MATS.set(M[k], n); } }
  // (an object's piece: its own word, its material's — the ground, the town and the water share a chunk —, or the nearest word above it: who
  // was at work when it was put in the scene)
  Md.de = function (o, m) {
    let n = DONO.get(o); if (n) return n; if (!MATS) mats(); n = (o.userData && o.userData.peca) || MATS.get(m || o.material) || null; for (let p = o.parent; !n && p; p = p.parent) n = (p.userData && p.userData.peca) || (/^sala/.test(p.name) ? 'sala' : null); if (o.parent) DONO.set(o, n || 'resto'); return n || 'resto';
  };
  // the scene, as it is made: what is put in it from now on carries the name of who put it there
  Md.cena = function (scene) { const add = scene.add; MATS = null; scene.add = function (...L) { const n = PILHA.length ? PILHA[PILHA.length - 1] : null; if (n && n !== 'fila') for (const o of L) if (o && o.userData && !o.userData.peca) o.userData.peca = n; return add.apply(this, L); };
    // (the beasts live in the people's house, the rocks and the land beyond the edge in the ground's, the reflections and the fronts in others': their doors say whose they are — a
    // door that is not there wraps nothing, and what it puts in the scene is said to be another's: rule 858, L-2806)
    for (const [m, n, ...F] of DE) for (const f of F) embrulha(G[m], f, n); };
  const DE = [['Ceu3D', 'ceu', 'init', 'light'], ['Agua3D', 'agua', 'light', 'frame'], ['Build3D', 'interior', 'init', 'insideTick'], ['Sala3D', 'sala', 'make', 'entra'], ['Fachada3D', 'sala', 'tick'], ['People3D', 'gente', 'init', 'update'], ['GenteCena', 'gente', 'poe'], ['Feras3D', 'bichos', 'pecas', 'liga', 'desenha'],
    ['Things3D', 'coisas', 'init', 'update'], ['Combate3D', 'coisas', 'frame'], ['FX3D', 'fogo', 'init', 'update'], ['Dragon3D', 'bichos', 'init', 'update'], ['Geo3D', 'relevo', 'init', 'partInto'], ['Mata3D', 'arvores', 'init', 'update'], ['Grass3D', 'capim', 'init', 'update'], ['Fila', 'fila', 'quadro']];
  function embrulha(M, f, n) { if (!M || typeof M[f] !== 'function' || M[f].medido) return; const g = M[f]; M[f] = function () { Md.abre(n); try { return g.apply(this, arguments); } finally { Md.fecha(n); } }; M[f].medido = true; }

  // ------------------------------ the card's clock ------------------------------
  // (one question at a time: to ask of another piece, the one open is closed)
  function troca(n) {
    if (modo !== 'pecas') return; if (n !== null && usadas >= MAXQ - 1 && n !== 'resto') { n = 'resto'; aqui.cheio = 1; } if (atual === n) return; if (atual !== null) { gl.endQuery(EXT.TIME_ELAPSED_EXT); atual = null; } if (n === null) return;
    const q = VAGOS.pop() || gl.createQuery(); usadas++; gl.beginQuery(EXT.TIME_ELAPSED_EXT, q); aqui.L.push([n, q]); atual = n;
  }
  function solta(F) { for (const e of F.L) VAGOS.push(e[1]); } let tremeu = -1; // (the last frame at which the card said it had changed its pace)
  function le() {
    if (!PEND.length) return; if (gl.getParameter(EXT.GPU_DISJOINT_EXT)) { tremeu = frame; for (const F of PEND) solta(F); PEND.length = 0; return; } // (the card changed its pace in the middle: nothing it says of those frames is true)
    while (PEND.length) { const F = PEND[0]; if (F.L.some(e => !gl.getQueryParameter(e[1], gl.QUERY_RESULT_AVAILABLE))) { if (frame - F.f < 240) return; PEND.shift(); for (const e of F.L) gl.deleteQuery(e[1]); continue; }
      PEND.shift(); let s = 0; const T = new Map(); for (const [n, q] of F.L) { const ms = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; s += ms; T.set(n, (T.get(n) || 0) + ms); } solta(F); Md.lidos++; if (F.cheio) Md.cheios++;
      if (F.modo === 'inteiro') { inteiro = inteiro ? inteiro * ALISA + s * (1 - ALISA) : s; continue; } soma = soma ? soma * ALISA + s * (1 - ALISA) : s; for (const k of new Set([...PLACA.keys(), ...T.keys()])) alisa(PLACA, k, T.get(k) || 0); }
  }
  Md.lidos = Md.cheios = 0; // (cheios: the frames with more changes of piece than questions: what came after them went to «resto»)
  // ------------------------------ a frame ------------------------------
  // (Realm.frame opens and closes it; a picture drawn outside of one — a portrait, a photograph — is not counted)
  Md.comeca = function () {
    PILHA.length = 0; if (Md.dentro) quebrou(); // (a frame that broke in the middle left its pieces open: none of them is the owner of the next — L-2806)
    if (!Md.on || !ren) return; frame++; const t = agora(); if (tQuadro && t - tQuadro < 1000) entre = entre ? entre * 0.92 + (t - tQuadro) * 0.08 : t - tQuadro; tQuadro = t; freia();
    Md.dentro = true; DES.clear(); cpuT = 0; tCpu = t; modo = ''; if (!EXT) return; le(); if (frame % Md.CADA || PEND.length >= ESPERA) return;
    modo = (frame / Md.CADA) & 1 ? 'pecas' : 'inteiro'; usadas = 0; aqui = { f: frame, modo, L: [] }; if (modo === 'pecas') troca('resto'); else { const q = VAGOS.pop() || gl.createQuery(); gl.beginQuery(EXT.TIME_ELAPSED_EXT, q); aqui.L.push(['inteiro', q]); }
  };
  function quebrou() { Md.dentro = false; GASTA.clear(); if (aqui) { if (EXT && (atual !== null || modo === 'inteiro')) gl.endQuery(EXT.TIME_ELAPSED_EXT); solta(aqui); } aqui = atual = null; modo = ''; }
  Md.termina = function () {
    if (!Md.dentro) return; Md.dentro = false; conta(agora()); alisa(CPU, 'inteiro', cpuT); if (modo) { if (modo === 'pecas') troca(null); else gl.endQuery(EXT.TIME_ELAPSED_EXT); PEND.push(aqui); aqui = null; } modo = ''; linha(); if (CARGA.on) carrega();
  };
  // ------------------------------ beside the frame ------------------------------
  // a work that is no part of the picture, timed by the card: only between two frames, one question at a time. → what one asks it: null while the card has
  // not answered, −1 where it cannot say
  Md.cronometra = function (faz) {
    if (!EXT || Md.dentro) { faz(); return () => -1; } const e = EXT, f0 = frame, q = VAGOS.pop() || gl.createQuery(); let r = null; gl.beginQuery(e.TIME_ELAPSED_EXT, q); try { faz(); } finally { gl.endQuery(e.TIME_ELAPSED_EXT); }
    return () => { if (r !== null) return r; if (EXT !== e) return (r = -1); if (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) return null; r = tremeu >= f0 ? -1 : gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6; VAGOS.push(q); return r; };
  };
  // the card awake. One with little to do slows its own clock down and takes twice or three times as long for the same picture: measured so, the game would seem
  // dearer than it is, and what is planned by the measure poorer than it could be. With Md.acorda(true) a load of ours goes after each picture, out of what
  // is counted and on a little sheet nobody sees: as much of it as keeps the card busy three quarters of the time there was between two frames
  const CARGA = Md.CARGA = { on: false, n: 0, ms: 0, parte: 0.75, teto: 4096, passo: 0 }; let CG = null;
  Md.acorda = function (k) {
    k = !!k && !!EXT && Md.on; if (k === CARGA.on) return k; CARGA.on = k; CARGA.n = k ? 1 : 0; CARGA.ms = CARGA.passo = 0; if (!k && CG) { CG.alvo.dispose(); CG.malha.geometry.dispose(); CG.malha.material.dispose(); CG = null; } return k;
  };
  function carrega() {
    if (!CG) {
      const T = window.THREE, g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
      const m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, transparent: true, blending: T.AdditiveBlending, vertexShader: 'in vec3 position;\nvoid main() { gl_Position = vec4(position.xy, 0.0, 1.0); }\n',
        fragmentShader: 'precision highp float;\nout vec4 cor;\nvoid main() { vec2 p = gl_FragCoord.xy * 0.013; float s = 0.0; for (int i = 0; i < 64; i++) { p = fract(p * 1.37 + p.yx * 0.71 + 0.137); s += p.x * p.y; } cor = vec4(s * 0.0001); }\n' });
      CG = { alvo: new T.WebGLRenderTarget(256, 256, { depthBuffer: false }), malha: new T.Mesh(g, m), cena: new T.Scene(), olho: new T.Camera(), ouve: null }; CG.malha.frustumCulled = false; CG.cena.add(CG.malha);
    }
    if (!CARGA.passo) CARGA.passo = Math.min(40, Math.max(4, entre || 16.7)); // (the time between two frames before the load was there: with its own in it, it would ask for ever more)
    if (CG.ouve) { const r = CG.ouve(); if (r !== null) { CG.ouve = null; if (r > 0) { CARGA.ms = r; const quer = Math.max(0, CARGA.passo * CARGA.parte - inteiro); CARGA.n = Math.min(CARGA.teto, Math.max(quer > 0.3 ? 1 : 0, Math.round(CARGA.n * Math.min(2, Math.max(0.5, quer / r))))); } } }
    if (!CARGA.n) { if (CARGA.passo * CARGA.parte - inteiro > 1) CARGA.n = 1; return; } CG.malha.geometry.instanceCount = CARGA.n;
    const faz = () => { const a = ren.getRenderTarget(); ren.setRenderTarget(CG.alvo); ren.render(CG.cena, CG.olho); ren.setRenderTarget(a); }; if (CG.ouve) faz(); else CG.ouve = Md.cronometra(faz);
  }
  // (the processor's: each piece its own time, without what it opens inside)
  const GASTA = new Map(); function conta(t) { const n = PILHA.length ? PILHA[PILHA.length - 1] : 'resto', d = t - tCpu; tCpu = t; GASTA.set(n, (GASTA.get(n) || 0) + d); cpuT += d; if (!Md.dentro) { for (const k of new Set([...CPU.keys(), ...GASTA.keys()])) if (k !== 'inteiro') alisa(CPU, k, GASTA.get(k) || 0); GASTA.clear(); } }
  Md.abre = function (n) { if (Md.dentro) conta(agora()); PILHA.push(n); if (modo) troca(n); };
  Md.fecha = function (n) { if (Md.dentro) conta(agora()); const k = PILHA.lastIndexOf(n); if (k >= 0) PILHA.length = k; if (modo) troca(PILHA.length ? PILHA[PILHA.length - 1] : 'resto'); };
  // each thing three.js draws goes through here while the meter is on or a piece is off: whose it is, whether it is drawn, what it is made of
  function desenha(camera, scene, geometry, material, object, group) {
    // (a picture of the shadows has no scene; a pass over the whole picture, a flat camera)
    const som = scene === null, tela = !som && camera.isOrthographicCamera, n = som ? 'sombra' : tela ? material.userData.peca || 'acabamento' : Md.de(object, material); if (NADA.size && !tela && (NADA.has(n) || (som && NADA.has(Md.de(object, null))))) return;
    if (!Md.dentro) return original.call(ren, camera, scene, geometry, material, object, group); const ant = atual; if (modo) troca(n); const I = ren.info.render, t0 = I.triangles, c0 = I.calls; original.call(ren, camera, scene, geometry, material, object, group);
    let d = DES.get(n); if (!d) DES.set(n, d = [0, 0]); d[0] += I.triangles - t0; d[1] += I.calls - c0; if (tela && modo) troca(ant); }
  function porta() { const quer = Md.on || NADA.size > 0; if (!ren) return; if (quer && !original) { original = ren.renderBufferDirect; ren.renderBufferDirect = desenha; } else if (!quer && original) { ren.renderBufferDirect = original; original = null; } }
  // (the card taken and given back — another tab's game, a driver — makes everything of its context dead: the questions and the extension
  // are the old one's, and asked again they answered nothing but errors, with the last numbers shown as today's — L-2805)
  function toma() { EXT = (gl.getExtension && gl.getExtension('EXT_disjoint_timer_query_webgl2')) || null; Md.placa = !!EXT; }
  function perde() { Md.acorda(false); EXT = null; Md.placa = false; VAGOS.length = PEND.length = 0; aqui = atual = null; modo = ''; PLACA.clear(); inteiro = soma = tQuadro = 0; Md.lidos = Md.cheios = 0; }
  Md.init = function (renderer) { ren = renderer; gl = ren.getContext(); toma(); original = null; porta(); const c = ren.domElement; if (c && c.addEventListener) { c.addEventListener('webglcontextlost', () => { if (ren === renderer) perde(); }); c.addEventListener('webglcontextrestored', () => { if (ren === renderer) { perde(); toma(); } }); } };

  // ------------------------------ the switches ------------------------------
  // a piece with a way of before: Md.peca(nome, { titulo, vale: () => is it on, poe: k => … }) — a new wood that can give back the old one;
  // without a poe, a piece is only left undrawn
  Md.peca = function (nome, o) { PECAS.set(nome, o || {}); if (o && o.titulo) NOMES[nome] = o.titulo; };
  const SEM_CHAVE = new Set(['resto', 'fila', 'acabamento']); // (nothing to switch off: whose nobody's is, the works in slices, and the pass that puts the picture on the screen)
  Md.pecas = () => [...new Set([...Object.keys(NOMES).filter(k => !SEM_CHAVE.has(k)), ...PECAS.keys()])];
  Md.vale = nome => { const p = PECAS.get(nome); return p && p.vale ? !!p.vale() : !NADA.has(nome); };
  Md.liga = function (k, v) {
    if (typeof k === 'string') { if (v === undefined) return Md.vale(k); const p = PECAS.get(k); if (!p && SEM_CHAVE.has(k)) return true; if (p && p.poe) p.poe(v); else { if (v) NADA.delete(k); else NADA.add(k); porta(); } sombras(); return Md.vale(k); }
    const q = !!k; if (q === Md.on) return Md.on; if (ren && EXT && modo) Md.termina(); Md.on = q; for (const F of PEND) if (gl) for (const e of F.L) gl.deleteQuery(e[1]); PEND.length = 0; PLACA.clear(); CPU.clear(); DES.clear(); GASTA.clear(); inteiro = soma = entre = tQuadro = 0; Md.lidos = Md.cheios = 0; if (!q) { Md.freio.poe(0); Md.acorda(false); } porta(); linha(); return Md.on;
  };
  // (a picture of the shadows is kept until it is due: a piece gone or back asks for them again)
  function sombras() { if (!ren) return; ren.shadowMap.needsUpdate = true; const s = G.Realm && G.Realm.scene ? G.Realm.scene() : null; if (s) s.traverse(o => { if (o.isLight && o.castShadow && o.userData.shKey !== undefined) o.userData.shDue = true; }); }
  Md.tudo = function () { for (const n of [...NADA]) NADA.delete(n); for (const [n, p] of PECAS) if (p.poe && !Md.vale(n)) p.poe(1); porta(); sombras(); };

  // ------------------------------ what it says ------------------------------
  Md.quadro = function () { const o = {}; if (EXT) { for (const [k, v] of PLACA) o[k] = +v.toFixed(3); if (inteiro) o.inteiro = +inteiro.toFixed(3); } else if (entre) o.inteiro = +entre.toFixed(3); return o; };
  Md.cpu = () => { const o = {}; for (const [k, v] of CPU) o[k] = +v.toFixed(3); return o; };
  Md.desenhos = () => { const o = {}; for (const [k, v] of DES) o[k] = { tris: v[0], chamadas: v[1] }; return o; };
  // (acerto: the pieces' sum over the whole: from 0,85 to 1,15 it is believed)
  Md.info = () => ({ on: Md.on, placa: !!EXT, lidos: Md.lidos, cheios: Md.cheios, inteiro: +inteiro.toFixed(2), soma: +soma.toFixed(2), acerto: inteiro ? +(soma / inteiro).toFixed(3) : 0, entre: +entre.toFixed(2), espera: PEND.length, escala: Md.escala(), carga: CARGA.on ? +CARGA.ms.toFixed(2) : 0 });
  // what a scene holds, by piece, without a card: the triangles and the calls of what is visible (the proofs' count of the ceilings of §5.3)
  Md.conta = function (scene) {
    const o = {}; (function anda(x, some) { const v = !some && x.visible !== false; if (v && (x.isMesh || x.isPoints || x.isSprite) && x.geometry) { const g = x.geometry, n = g.isInstancedBufferGeometry ? (isFinite(g.instanceCount) ? g.instanceCount : 0) : x.isInstancedMesh ? x.count : 1; const f = x.isMesh && g.attributes.position ? Math.min(g.drawRange.count, g.index ? g.index.count : g.attributes.position.count) / 3 : 2; const k = Md.de(x); const e = o[k] || (o[k] = { tris: 0, chamadas: 0, sombra: 0 }); if (n > 0) { const m = Array.isArray(x.material) ? x.material.length : 1; e.tris += f * n; e.chamadas += m; if (x.castShadow) e.sombra += f * n; } } if (v) for (const c of x.children) anda(c, false); })(scene, false);
    for (const k in o) for (const q in o[k]) o[k][q] = Math.round(o[k][q]); return o;
  };

  // ------------------------------ the brake ------------------------------
  // the picture's scale comes down a tenth before the frames stick, and goes back up when there is room: asked by whoever wants it (the
  // workbench today; the storms of the nature later) — off, the game is drawn as always
  const FREIO = Md.freio = { ligado: false, k: 1, menor: 0.6, alvo: 16.6, lento: 0, folga: 0, espera: 8, prova: 0 };
  Md.escala = () => FREIO.k;
  // ms: what a frame costs; dt: seconds of it; cego: the card does not say, and ms is only the time between two frames — which on a screen
  // of sixty pictures a second is never under 16,6, with room or without: there the brake goes up by trying, a step after some seconds in
  // time; the step that does not hold is taken back, and the next is tried twice as late (L-2804) → the scale changed
  Md.freia = function (ms, dt, cego) {
    if (!FREIO.ligado || !(ms > 0)) return false; const k0 = FREIO.k, lento = ms > FREIO.alvo * 1.12, sobra = cego ? !lento : ms < FREIO.alvo * 0.7;
    if (lento) { FREIO.lento += dt; FREIO.folga = 0; } else if (sobra) { FREIO.folga += dt; FREIO.lento = 0; } else FREIO.lento = FREIO.folga = 0; if (FREIO.prova > 0) FREIO.prova -= dt;
    if (FREIO.lento > 1.2) { FREIO.lento = 0; if (cego && FREIO.prova > 0) { FREIO.k = Math.max(FREIO.menor, +(FREIO.k - 0.05).toFixed(2)); FREIO.espera = Math.min(120, FREIO.espera * 2); FREIO.prova = 0; } else FREIO.k = Math.max(FREIO.menor, +(FREIO.k - 0.1).toFixed(2)); }
    else if (FREIO.folga > (cego ? FREIO.espera : 6)) { if (cego && FREIO.k < 1) FREIO.prova = 4; else if (cego) FREIO.espera = 8; FREIO.folga = 0; FREIO.k = Math.min(1, +(FREIO.k + 0.05).toFixed(2)); } return FREIO.k !== k0;
  };
  function freia() { const cego = !(EXT && inteiro), ms = cego ? entre : inteiro; if (Md.freia(ms, Math.min(0.1, entre / 1000 || 0), cego) && G.Realm.escala) G.Realm.escala(); }
  Md.freio.poe = k => { FREIO.ligado = !!k; FREIO.lento = FREIO.folga = FREIO.prova = 0; FREIO.espera = 8; if (!k && FREIO.k !== 1) { FREIO.k = 1; if (G.Realm && G.Realm.escala) G.Realm.escala(); } if (k && !Md.on) Md.liga(true); };

  // ------------------------------ the line in the corner ------------------------------
  // (big, plain and still enough to be photographed with a telephone: twice a second)
  let el = null, tL = 0; Md.canto = false; const V = (x, n) => x.toFixed(n === undefined ? 1 : n).replace('.', ',');
  Md.texto = function () {
    const i = Md.info(), q = Md.quadro(), c = Md.cpu(), D = Md.desenhos(); let tr = 0, ch = 0; for (const k in D) { tr += D[k].tris; ch += D[k].chamadas; } const L = [];
    L.push(`${entre ? Math.round(1000 / entre) : '—'} quadros/s · placa ${EXT ? (inteiro ? V(inteiro) + ' ms' : 'medindo…') : 'não diz (' + (entre ? V(entre) : '—') + ' ms entre quadros)'} · processador ${c.inteiro ? V(c.inteiro) : '—'} ms · ${Math.round(tr / 1000)} mil triângulos em ${ch} chamadas`);
    const P = Object.keys(q).filter(k => k !== 'inteiro' && q[k] >= 0.05).sort((a, b) => q[b] - q[a]); if (P.length) L.push(P.map(k => `${NOMES[k] || k} ${V(q[k])}`).join(' · ') + ` (soma ${V(i.soma)})`);
    const F = Object.keys(c).filter(k => k !== 'inteiro' && c[k] >= 0.1).sort((a, b) => c[b] - c[a]).slice(0, 6); if (F.length) L.push('processador: ' + F.map(k => `${NOMES[k] || k} ${V(c[k])}`).join(' · '));
    const R = G.Realm, v = ren ? ren.domElement : null, off = Md.pecas().filter(k => !Md.vale(k)); L.push(`${R && R.QNAMES ? (R.QNAMES.find(x => x[0] === R.q) || [0, R.q])[1] : ''} ${v ? v.width + '×' + v.height : ''}${FREIO.ligado ? ' · freio ' + Math.round(FREIO.k * 100) + ' %' : ''}${off.length ? ' · desligado: ' + off.map(k => NOMES[k] || k).join(', ') : ''}${R && R.cardName ? ' · ' + (R.cardName() || '') : ''}`); return L;
  };
  function linha() {
    const quer = Md.on && Md.canto && typeof document !== 'undefined'; if (!quer) { if (el) { el.remove(); el = null; } return; } const t = agora(); if (el && t - tL < 500) return; tL = t;
    if (!el) { el = document.createElement('div'); el.id = 'medidor'; el.style.cssText = 'position:fixed;left:8px;bottom:8px;z-index:60;max-width:calc(100vw - 16px);padding:8px 12px;border-radius:6px;background:#000d;color:#fff;font:600 17px/1.45 ui-monospace,Consolas,Menlo,monospace;pointer-events:none;white-space:pre-wrap'; document.documentElement.appendChild(el); } // (beside the body, not in it: with the player in a body the page hides all of its own but the HUD — L-2802)
    el.textContent = Md.texto().join('\n');
  }
  Md.mostra = k => { Md.canto = !!k; if (k && !Md.on) Md.liga(true); tL = 0; linha(); return Md.canto; };
})(window.G);
