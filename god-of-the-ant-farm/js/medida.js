'use strict';
// ============================================================
//  MEDIDA: what this machine can carry, measured on it (D-1078).
//  Every ceiling of what is still to be made — how many people of
//  how many triangles, how much matter on a skin, how much grass and
//  water — was a guess: nobody had asked a real card. The tour of the
//  exhibition asks it: the button «Medir» takes the eye to the same
//  four places on every machine — a street full of people, a hall of
//  the throne by its flames, the town from over the roofs, the open
//  land —, holds it still in each, counts, and gives a sheet one
//  reads at a glance and can photograph.
//    G.Medida.abre()          the sheet of the last measure, or the invitation
//    G.Medida.comeca(quais)   measures (quais: ['alta'], …; none: the Alta, and the
//                             Ultra after it where the Alta is light, the Média where it is not)
//    G.Medida.R               the last measure; Me.texto(R) all its numbers, Me.veredito(R) what they say
//  In each place two counts: three seconds with the gauge off — the
//  pictures as the player has them —, and then the gauge (js/medidor.js)
//  with the card kept awake: whose the time is. At the end three trials
//  of what is not in the game yet: a million triangles moved by bones, a
//  million points of a rich matter, a thing more in the scene.
//  Only seen: it moves the eye by the tour (js/passeio.js), lends itself a
//  quality (Realm.porAgora) and gives all back by one door, devolve():
//  the quality, the gauge, the hour, the place. Nothing leaves the machine.
// ============================================================
(function (G) {
  const Me = G.Medida = { on: false, R: null };
  const Pa = () => G.Passeio, Md = () => G.Medidor, R3 = () => G.Realm;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const V = (x, n) => (Number.isFinite(x) ? x.toFixed(n === undefined ? 1 : n).replace('.', ',') : '—');
  const QUADRO = 1000 / 60, GUARDA = 'gotaf-medida'; // (the milliseconds a picture has where there are sixty a second)
  const ORDEM = ['baixa', 'media', 'alta', 'ultra'], nomeQ = q => ((R3().QNAMES || []).find(x => x[0] === q) || [q, q])[1];

  // ------------------------------ the four places ------------------------------
  // (each for what it asks the most of: people; a hall of art by its flames; the town, near and far; grass, wood and water)
  const parado = q => q && Object.assign({}, q, { s: 1.2, e1: q.e0, a1: q.a0, f1: q.f0 }); // (a shot of the film held where it begins, from the way in: the whole hall)
  const LUGARES = Me.LUGARES = [
    { id: 'rua', nome: 'Uma rua cheia de gente', curto: 'a rua', povo: 'asteca', onde: 'fora', h: 10, plano: b => Pa().planoDaGente(b) },
    { id: 'salao', nome: 'O salão do trono, à noite', curto: 'o salão', povo: 'grego', onde: 'trono', h: 21.6, plano: b => parado(Pa().planos(b).find(q => !q.fora && !q.sala)) },
    { id: 'alto', nome: 'A cidade vista do alto', curto: 'do alto', povo: 'grego', onde: 'fora', h: 10, plano: b => { const q = Pa().planos(b, true)[1]; return q && Object.assign({}, q, { s: 3 }); } },
    { id: 'terra', nome: 'O campo e a mata', curto: 'o campo', povo: 'grego', onde: 'terra', h: 10, plano: () => Pa().planoDaTerra() },
  ];
  // whose the card's time is, in five families (the pieces are the gauge's: Medidor.NOMES) and the rest; always the same order and the same colours
  const FAM = Me.FAM = [['gente', 'gente e bichos', '#e76624', ['gente', 'bichos']], ['luz', 'luz, sombra e acabamento', '#338ced', ['sombra', 'oclusao', 'acabamento']], ['natureza', 'natureza', '#00a888', ['arvores', 'capim', 'agua', 'ceu', 'fogo', 'relevo']], ['cidade', 'cidade e chão', '#d28e05', ['chao', 'cidade', 'coisas']], ['dentro', 'salas por dentro', '#e24d8b', ['interior', 'sala']], ['resto', 'resto', '#8d8478', []]];
  Me.familias = function (placa) { const o = {}, de = {}; for (const [k, , , L] of FAM) { o[k] = 0; for (const n of L) de[n] = k; } for (const n in placa || {}) if (n !== 'inteiro') o[de[n] || 'resto'] += placa[n]; return o; };

  // ------------------------------ measuring ------------------------------
  let corre = null, firme = null, volta = null, indo = false, R = null; // (the walk under way; is the eye held still; what to give back; we are the ones who move the body)
  const povo = b => (Pa().povo ? Pa().povo(b) : b.style);
  // the card's own name, out of what the browser wraps it in
  Me.nomeDaPlaca = function (s) { let t = String(s || '').trim(); const m = t.match(/^ANGLE \([^,]+, (.+)\)$/); if (m) t = m[1]; return t.replace(/^ANGLE [\w ]*Renderer: /, '').replace(/\s*\(0x[0-9a-f]+\)/i, '').replace(/[\s,]*(Direct3D|OpenGL|Vulkan|Unspecified|D3D1|Metal)[^]*$/i, '').replace(/\/PCIe\/SSE2$/i, '').trim() || 'placa sem nome'; };
  function maquina() {
    const n = typeof navigator === 'undefined' ? {} : navigator; const o = { placa: Me.nomeDaPlaca(R3().cardName()), nucleos: n.hardwareConcurrency || 0, memoria: n.deviceMemory || 0, dpr: +(window.devicePixelRatio || 1).toFixed(2), toque: !!G.Input3D.touch, relogio: false, hz: 0, bateria: null };
    try { if (n.getBattery) n.getBattery().then(b => { o.bateria = b.charging ? 0 : 1; }, () => { }); } catch (e) { } return o; // (a machine off its plug holds itself back: the sheet says so)
  }
  // the screen's own pace: some forty frames made and not painted (where a picture takes longer than the screen waits, the pictures' pace says nothing of it)
  function* passo() { R3().cala(true); const D = []; let t = performance.now(); for (let i = 0; i < 46; i++) { yield; const a = performance.now(); if (i > 5) D.push(a - t); t = a; } R3().cala(false); D.sort((a, b) => a - b); const hz = 1000 / D[D.length >> 1]; return [30, 48, 50, 60, 72, 75, 90, 100, 120, 144, 165, 180, 240].find(n => Math.abs(hz - n) < n * 0.04) || Math.round(hz); }
  // the pictures as the player has them: how many a second, and the worst in a hundred. A hole of half a second — another window, the machine asleep — and it is counted again
  function* ritmo(s) {
    for (let vez = 0; ; vez++) {
      const D = [], t0 = performance.now(); let t = t0, furos = 0; while (t - t0 < s * 1000 || D.length < 4) { yield; const a = performance.now(); D.push(a - t); if (a - t > 500) furos++; t = a; }
      if (furos && furos < D.length / 2 && vez < 2) continue; D.sort((a, b) => a - b); return { ips: +(1000 * D.length / (t - t0)).toFixed(1), meio: +D[D.length >> 1].toFixed(2), pior: +D[Math.min(D.length - 1, Math.floor(D.length * 0.99))].toFixed(1) };
    }
  }
  // whose the time is: the gauge on, the card awake, till it has answered for some forty pictures (or nine seconds of it)
  function* partes() {
    const M = Md(); M.liga(false); M.liga(true); M.acorda(true); const sabe = M.placa; let t = 0; while (sabe ? t < 9 && (t < 2.5 || M.lidos < 44) : t < 1.6) t += yield;
    const D = M.desenhos(); let tris = 0, cham = 0; for (const k in D) { tris += D[k].tris; cham += D[k].chamadas; }
    const o = { placa: sabe && M.lidos > 3 ? M.quadro() : null, proc: M.cpu(), tris, cham, gente: G.Niveis && G.Niveis.conta ? G.Niveis.conta() : null, acerto: M.info().acerto }; M.liga(false); return o;
  }
  const quieto = (b, L) => !R3().emFalta() && !(G.Fila && G.Fila.espera().length) && !(G.Build3D.emObra && G.Build3D.emObra()) && (L.onde === 'terra' || (L.onde === 'fora' ? !(G.Fachada3D && G.Fachada3D.pronta && !G.Fachada3D.pronta(b)) : !(G.Sala3D && G.Sala3D.pronta && !G.Sala3D.pronta(b, G.Space.planNow(b), L.onde)))) && !(q => q && q.size && q.in.length < q.of)(G.Ground3D && G.Ground3D.hiState ? G.Ground3D.hiState() : null);
  function* lugar(L, q, i, n) {
    const P = Pa(), S = P.sedes(), k = Math.max(0, S.findIndex(b => povo(b) === L.povo)), b = S[k]; let la = false, t = 0, bons = 0; firme = null;
    indo = true; const ok = P.vai(k, L.onde, { antes: () => { R3().porAgora(q); P.hora(L.h); }, chega: () => { la = true; } }); indo = false; if (!ok) return null; while (!la && t < 60) t += yield; if (!la) return null;
    const p = L.plano(b); firme = p ? P.segura(p, `Medindo · ${L.curto} · ${nomeQ(q)} · ${i} de ${n}`) : null; if (!firme) return null;
    t = 0; while (t < p.s + 0.5 || (bons < 12 && t < 15)) { t += yield; bons = quieto(b, L) ? bons + 1 : 0; } // (till the last thing round the eye is made, and the eye is still)
    const a = yield* ritmo(3), c = yield* partes(), cv = R3().canvas(); return Object.assign(a, c, { tela: cv ? [cv.width, cv.height] : [0, 0], pronto: bons >= 12 });
  }
  const msDe = m => (m.placa && m.placa.inteiro ? Math.max(m.placa.inteiro, (m.proc && m.proc.inteiro) || 0) : 1000 / Math.max(0.1, m.ips)); // (a picture takes as long as the slower of the two that make it)
  const pesada = m => (m.placa ? m.placa.inteiro > 45 : m.ips < 15), leve = Q => LUGARES.every(L => Q[L.id] && (Q[L.id].placa ? Q[L.id].placa.inteiro <= 20 : Q[L.id].ips >= 45));
  function* roteiro(quais, junto) {
    const maq = maquina(); R = junto ? Object.assign({}, junto, { maq, q: Object.assign({}, junto.q) }) : { v: 1, maq, q: {}, ens: null }; const L0 = quais ? quais.slice() : [maq.toque ? R3().q : 'alta']; let i = 0, n = L0.length * LUGARES.length; maq.hz = yield* passo();
    while (L0.length) {
      const q = L0.shift(), Q = {}; let cedo = false; for (const L of LUGARES) { const m = yield* lugar(L, q, ++i, n); if (!m) continue; Q[L.id] = m; if (m.placa) maq.relogio = true; if (!quais && !maq.toque && L === LUGARES[0] && pesada(m)) { cedo = true; break; } }
      if (Object.keys(Q).length) R.q[q] = Q; if (quais || maq.toque || q !== 'alta') continue; if (cedo) { L0.push('media'); n = i + LUGARES.length; } else if (leve(Q)) { L0.push('ultra'); n += LUGARES.length; }
    }
    if (maq.relogio || !R.ens) { Pa().diz('Medindo · três ensaios · falta pouco'); R.ens = yield* ensaios(); }
  }

  // ------------------------------ the trials ------------------------------
  // (what is not in the game yet, on a sheet of its own that nobody sees: a load grown till it takes the card a time one can read, and the slope of its last two
  // readings — what is fixed in it goes away. Without the card's clock only the last one, the processor's, is made)
  function* ensaio(faz, n, teto) {
    const mede = function* (k) { const L = []; for (let j = 0; j < 3; j++) { const ouve = Md().cronometra(() => faz(k)); let r = null; for (let f = 0; f < 240 && (r = ouve()) === null; f++) yield; if (r > 0) L.push(r); yield; } L.sort((a, b) => a - b); return L.length ? L[L.length >> 1] : -1; };
    faz(n); yield; yield; let a = null; for (;;) { const t = yield* mede(n); if (!(t > 0)) return null; if (a && (t > 2.5 || n * 2 > teto)) return Math.max(0, (t - a.t) / (n - a.n)); if (n * 2 > teto) return t / n; a = { t, n }; n *= 2; } // (the first draw makes the program and takes the things to the card)
  }
  function* ensaios() {
    const T = window.THREE, ren = R3().renderer(), out = { ossos: null, materia: null, chamada: null }, LIXO = []; if (!T || !ren) return out; const meu = o => { LIXO.push(o); return o; };
    const pinta = (cena, olho, alvo) => { const a = ren.getRenderTarget(), s = ren.shadowMap.needsUpdate; ren.shadowMap.needsUpdate = false; ren.setRenderTarget(alvo); ren.render(cena, olho); ren.setRenderTarget(a); ren.shadowMap.needsUpdate = s; };
    const LADO = 1024, alvo = meu(new T.WebGLRenderTarget(LADO, LADO, { type: T.HalfFloatType })), olho = new T.Camera(); let h = 7; const acaso = () => { h = (h * 48271) % 2147483647; return h / 2147483647; };
    try {
      if (Md().placa) {
        Md().liga(true); Md().acorda(true);
        // (1) triangles moved by bones: a knot of fourteen thousand, as many as a person seen at ten metres will have, as large as they will be on the screen, four bones a point, from the
        // same table of numbers the people's drawing is planned on (256 numbers a row, a row a person) and one more reading for the mould
        const kg = meu(new T.TorusKnotGeometry(1, 0.34, 500, 14)), nv = kg.attributes.position.count, g = meu(new T.InstancedBufferGeometry()); g.index = kg.index; g.setAttribute('position', kg.attributes.position); g.setAttribute('normal', kg.attributes.normal);
        const OS = new Float32Array(nv * 4), PE = new Float32Array(nv * 4); for (let i = 0; i < nv; i++) { const o = Math.floor(i / nv * 60); for (let j = 0; j < 4; j++) { OS[i * 4 + j] = o + j; PE[i * 4 + j] = [0.5, 0.25, 0.15, 0.1][j]; } } g.setAttribute('osso', new T.BufferAttribute(OS, 4)); g.setAttribute('peso', new T.BufferAttribute(PE, 4));
        const LN = new Float32Array(256 * 96 * 4); for (let i = 0; i < 256 * 96; i++) { const c = (i % 256) % 3; for (let j = 0; j < 4; j++) LN[i * 4 + j] = (j === c ? 1 : 0) + (acaso() - 0.5) * 0.02; } const tab = (D, w, a) => { const t = meu(new T.DataTexture(D, w, a, T.RGBAFormat, T.FloatType)); t.needsUpdate = true; return t; };
        const MO = new Float32Array(256 * 32 * 4); for (let i = 0; i < MO.length; i++) MO[i] = acaso() * 0.02;
        const mo = meu(new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { linhas: { value: tab(LN, 256, 96) }, molde: { value: tab(MO, 256, 32) } }, vertexShader: ['precision highp float;', 'precision highp sampler2D;', 'in vec3 position;', 'in vec3 normal;', 'in vec4 osso;', 'in vec4 peso;', 'uniform sampler2D linhas;', 'uniform sampler2D molde;', 'out vec3 vn;', 'void main() {',
          'int q = gl_InstanceID % 96;', 'vec4 A = vec4(0.0), B = vec4(0.0), C = vec4(0.0);', 'for (int i = 0; i < 4; i++) {', 'int o = int(osso[i]) * 3;', 'A += peso[i] * texelFetch(linhas, ivec2(o, q), 0);', 'B += peso[i] * texelFetch(linhas, ivec2(o + 1, q), 0);', 'C += peso[i] * texelFetch(linhas, ivec2(o + 2, q), 0);', '}',
          'vec3 d = texelFetch(molde, ivec2(gl_VertexID % 256, gl_VertexID / 256), 0).xyz;', 'vec4 p = vec4(position + d, 1.0);', 'vec3 w = vec3(dot(A, p), dot(B, p), dot(C, p));', 'vn = vec3(dot(A.xyz, normal), dot(B.xyz, normal), dot(C.xyz, normal));', 'vec2 e = vec2(float(gl_InstanceID % 11), float((gl_InstanceID / 11) % 11)) / 5.5 - 0.91;', 'gl_Position = vec4(w.xy * 0.055 + e, w.z * 0.1, 1.0);', '}', ''].join('\n'),
          fragmentShader: ['precision highp float;', 'in vec3 vn;', 'out vec4 cor;', 'void main() {', 'cor = vec4(vec3(max(0.0, dot(normalize(vn), vec3(0.3, 0.8, 0.5)))), 1.0);', '}', ''].join('\n') }));
        const m1 = new T.Mesh(g, mo), c1 = new T.Scene(); m1.frustumCulled = false; c1.add(m1); const tn = kg.index.count / 3; const r1 = yield* ensaio(k => { g.instanceCount = k; pinta(c1, olho, alvo); }, 4, 2048); if (r1 !== null) out.ossos = +(r1 / tn * 1e6).toFixed(3);
        // (2) a rich matter — a skin, a silk: twelve readings of four pictures, three lights with their gleam —, over the whole of the sheet, one over the other
        const px = new Uint8Array(512 * 512 * 4); for (let i = 0; i < px.length; i++) px[i] = 96 + acaso() * 96; const FI = [0, 1, 2, 3].map(() => { const t = meu(new T.DataTexture(px, 512, 512, T.RGBAFormat)); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; });
        const chapa = meu(new T.InstancedBufferGeometry()); chapa.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
        const mp = meu(new T.RawShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, transparent: true, blending: T.AdditiveBlending, uniforms: { a: { value: FI[0] }, b: { value: FI[1] }, c: { value: FI[2] }, d: { value: FI[3] } }, vertexShader: 'in vec3 position;\nvoid main() { gl_Position = vec4(position.xy, 0.0, 1.0); }\n',
          fragmentShader: ['precision highp float;', 'uniform sampler2D a, b, c, d;', 'out vec4 cor;', 'vec3 luz(vec3 n, vec3 v, vec3 l, vec3 k, float r) {', 'vec3 h = normalize(l + v);', 'float nl = max(dot(n, l), 0.0), nh = max(dot(n, h), 0.0), nv = max(dot(n, v), 0.02), q = r * r, e = nh * nh * (q - 1.0) + 1.0;', 'float D = q / (3.1416 * e * e), g = 0.5 / (nl * sqrt(nv * nv * (1.0 - q) + q) + nv * sqrt(nl * nl * (1.0 - q) + q) + 1e-4), f = 0.04 + 0.96 * pow(1.0 - max(dot(h, v), 0.0), 5.0);', 'return nl * (k / 3.1416 + D * g * f);', '}', 'void main() {',
            'vec2 u = gl_FragCoord.xy / 512.0;', 'vec4 s = vec4(0.0), t = vec4(0.0), w = vec4(0.0), z = vec4(0.0);', 'for (int i = 0; i < 3; i++) {', 'vec2 q = u * (1.0 + float(i) * 2.7) + float(i) * 0.37;', 's += texture(a, q); t += texture(b, q.yx); w += texture(c, q + 0.21); z += texture(d, q * 1.3);', '}',
            'vec3 n = normalize(vec3(t.xy + z.xy * 0.4 - 2.1, 2.4)), v = normalize(vec3(u - 1.0, 2.0)), k = s.rgb / 3.0;', 'float r = clamp(w.x / 3.0, 0.1, 1.0);', 'vec3 l = luz(n, v, normalize(vec3(0.4, 0.8, 0.6)), k, r) * 3.0 + luz(n, v, normalize(vec3(-0.7, 0.2, 0.7)), k, r) + luz(n, v, normalize(vec3(0.1, -0.5, 0.8)), k, r * 0.7);', 'cor = vec4((l + k * w.y * 0.2) * 0.01, 1.0);', '}', ''].join('\n') }));
        const m2 = new T.Mesh(chapa, mp), c2 = new T.Scene(); m2.frustumCulled = false; c2.add(m2); const r2 = yield* ensaio(k => { chapa.instanceCount = k; pinta(c2, olho, alvo); }, 1, 256); if (r2 !== null) out.materia = +(r2 / (LADO * LADO) * 1e6).toFixed(3); Md().liga(false);
      }
      // (3) a thing more in the scene: eight hundred little ones of two hundred matters, the processor's time of each
      const cx = meu(new T.BoxGeometry(0.02, 0.02, 0.02)), c3 = new T.Scene(), MT = Array.from({ length: 200 }, (_, i) => meu(new T.RawShaderMaterial({ glslVersion: T.GLSL3, uniforms: { k: { value: i / 200 } }, vertexShader: 'precision highp float;\nin vec3 position;\nuniform mat4 modelMatrix;\nvoid main() { gl_Position = modelMatrix * vec4(position, 1.0); }\n', fragmentShader: 'precision highp float;\nuniform float k;\nout vec4 cor;\nvoid main() { cor = vec4(k); }\n' })));
      for (let i = 0; i < 800; i++) { const m = new T.Mesh(cx, MT[(i * 7) % 200]); m.position.set((i % 40) / 20 - 1, Math.floor(i / 40) / 10 - 1, 0); m.frustumCulled = false; c3.add(m); }
      const alvo3 = meu(new T.WebGLRenderTarget(128, 128)); pinta(c3, olho, alvo3); yield; const D = []; for (let j = 0; j < 7; j++) { const t = performance.now(); pinta(c3, olho, alvo3); D.push(performance.now() - t); yield; } D.sort((a, b) => a - b); out.chamada = +(D[3] / 800 * 1000).toFixed(2);
    } finally { for (const o of LIXO) o.dispose(); Md().acorda(false); } return out;
  }

  // ------------------------------ beginning, and giving all back ------------------------------
  Me.comeca = function (quais) {
    const P = Pa(); if (Me.on || !P.on || !P.vitrine() || !G.Modes.inc() || !P.sedes().length) return false; const junto = quais && Me.R && Me.R.q ? Me.R : null; fecha();
    volta = { k: P.k, onde: P.onde === 'terra' ? 'fora' : P.onde, h: G.S.time * 24, mede: Md().on }; Me.on = true; corre = roteiro(quais, junto); corre.next(); return true;
  };
  // the one door by which the measure ends — done, stopped by a key, the body left, another world —: all is as it was. fica: the body is still there to be taken back
  function devolve(fica) {
    const a = volta; corre = null; firme = null; volta = null; Me.on = false; if (!a) return; const P = Pa(), luz = () => { R3().porAgora(null); if (fica) P.hora(a.h); }; R3().cala(false); Md().acorda(false); Md().liga(a.mede); P.larga();
    indo = true; const foi = !!fica && P.on && G.Modes.inc() && P.vai(a.k, a.onde, { antes: luz, chega: mostra }); indo = false; if (!foi) { luz(); if (fica) mostra(); }
  }
  // (what there was time to measure is shown; nothing, one word)
  function mostra() { const tem = R && Object.keys(R.q).length; if (tem) { Me.R = R; guarda(R); } R = null; if (tem && G.Modes.inc()) abre('folha'); else if (G.Modes.inc()) G.IncUI.toast('Medida interrompida: tudo voltou a ser como estava.'); }
  const guarda = r => { try { localStorage.setItem(GUARDA, JSON.stringify(r)); } catch (e) { } };
  const lembra = () => { if (!Me.R) try { const r = JSON.parse(localStorage.getItem(GUARDA) || 'null'); if (r && r.v === 1 && r.q && r.maq) Me.R = r; } catch (e) { } return Me.R; };
  if (G.IncUI && G.IncUI.frames) G.IncUI.frames.push(rdt => {
    if (!corre) return; if (!Pa().on || !G.Modes.inc() || (firme && !firme())) { devolve(true); return; } let fim = true; try { fim = corre.next(rdt).done; } catch (e) { devolve(true); throw e; } if (fim) devolve(true);
  });
  // (the god's view, a death, another body: the panels are asked to shut — and so is this; not when it is the measure itself that takes the body elsewhere)
  if (G.IncUI && G.IncUI.closers) G.IncUI.closers.push(() => { if (indo) return; if (Me.on) devolve(false); if (aberta) fecha(); });
  G.worldHooks.push(() => { if (Me.on) { R = null; devolve(false); } });

  // ------------------------------ what it says ------------------------------
  const inteiras = r => ORDEM.filter(q => r.q[q] && LUGARES.every(L => r.q[q][L.id])); // (measured in the four places)
  const piorDe = Q => LUGARES.filter(L => Q[L.id]).map(L => ({ L, m: Q[L.id], ms: msDe(Q[L.id]) })).sort((a, b) => b.ms - a.ms)[0];
  // in plain words: the best quality that has its sixty pictures a second in the heaviest of the four places; none, what the lightest measured gives
  Me.veredito = function (r) {
    const L = inteiras(r), todas = ORDEM.filter(q => r.q[q]); if (!todas.length) return { q: null, titulo: 'Nada foi medido', frase: '' };
    const rel = q => LUGARES.some(l => r.q[q][l.id] && r.q[q][l.id].placa), cabe = q => (!rel(q) || piorDe(r.q[q]).ms <= QUADRO * 0.92) && Math.min(...LUGARES.map(l => r.q[q][l.id].ips)) >= Math.min(55, (r.maq.hz || 60) * 0.9); // (the card's own time with a little to spare, and the pictures that in truth came: the world's step takes its part of each)
    const boa = L.filter(cabe).pop(); if (boa) { const p = piorDe(r.q[boa]), quem = p.m.placa && p.m.proc && p.m.proc.inteiro > p.m.placa.inteiro ? 'o processador' : 'a placa de vídeo'; const onde = p.L.nome[0].toLowerCase() + p.L.nome.slice(1);
      return { q: boa, titulo: `A ${nomeQ(boa)} cabe nesta máquina${rel(boa) && p.ms <= 10 ? ', com folga' : ''}`, frase: rel(boa) ? `No lugar mais pesado (${onde}), ${quem} gasta ${V(p.ms)} dos ${V(QUADRO)} milésimos de segundo que cada imagem tem para haver sessenta por segundo.` : `No lugar mais pesado (${onde}) são ${V(p.m.ips, 0)} imagens por segundo.` }; }
    const q = (L.length ? L : todas)[0], p = piorDe(r.q[q]), ips = Math.min(p.m.ips, 1000 / p.ms), onde = p.L.nome[0].toLowerCase() + p.L.nome.slice(1), menor = ORDEM[Math.max(0, ORDEM.indexOf(q) - 1)];
    if (ips >= 28) return { q, titulo: `A ${nomeQ(q)} anda bem, sem sobra`, frase: `No lugar mais pesado (${onde}) são ${V(ips, 0)} imagens por segundo. ${menor === q ? '' : `Quem quiser sessenta em toda parte joga na ${nomeQ(menor)}.`}`.trim() };
    return { q: menor, titulo: `A ${nomeQ(q)} pesa nesta máquina`, frase: `No lugar mais pesado (${onde}) são só ${V(ips, 0)} imagens por segundo.${menor === q ? '' : ` A ${nomeQ(menor)} é a melhor para ela.`}` };
  };
  // every number, in words one can paste anywhere
  Me.texto = function (r) {
    const m = r.maq, N = Md() ? Md().NOMES : {}, pecas = (o, n) => Object.keys(o || {}).filter(k => k !== 'inteiro' && o[k] >= 0.05).sort((a, b) => o[b] - o[a]).slice(0, n).map(k => `${N[k] || k} ${V(o[k], 2)}`).join(' + ');
    const T = [`A medida desta máquina · ${m.placa}`, `${m.nucleos || '?'} processadores · ${m.memoria ? m.memoria + ' GB ou mais · ' : ''}tela de ${m.hz} imagens por segundo, ${V(m.dpr, 2)} pontos por ponto · relógio da placa: ${m.relogio ? 'sim' : 'não'}${m.toque ? ' · toque' : ''}${m.bateria ? ' · FORA DA TOMADA' : ''}`];
    for (const q of ORDEM) if (r.q[q]) { T.push('', nomeQ(q).toUpperCase()); for (const L of LUGARES) { const x = r.q[q][L.id]; if (!x) continue;
      T.push(`${L.nome}: ${V(x.ips)} imagens/s (a pior em cem ${V(x.pior)} ms) · ${x.placa ? `placa ${V(x.placa.inteiro, 2)} ms = ${pecas(x.placa, 12)} (acerto ${V(x.acerto, 2)})` : 'a placa não diz'} · processador ${V(x.proc && x.proc.inteiro, 2)} ms (${pecas(x.proc, 6)}) · ${V(x.tris / 1e6, 2)} milhões de triângulos em ${x.cham} chamadas${x.gente ? ` · gente por distância ${x.gente.join('/')}` : ''} · ${x.tela.join('×')}${x.pronto ? '' : ' · AINDA A MONTAR'}`); } }
    const e = r.ens; if (e) T.push('', `ENSAIOS: um milhão de triângulos movidos por ossos ${V(e.ossos === null ? NaN : e.ossos, 3)} ms · um milhão de pontos de matéria rica ${V(e.materia === null ? NaN : e.materia, 3)} ms · uma coisa a mais na cena ${V(e.chamada === null ? NaN : e.chamada, 2)} milionésimos de segundo do processador`); return T.join('\n');
  };
  // the sheet: what it says, then a bar a place — whose the time is —, on one scale for all, with the mark of sixty pictures a second
  Me.folha = function (r) {
    const vd = Me.veredito(r), Q = ORDEM.filter(q => r.q[q]), rel = r.maq.relogio, LX = Q.flatMap(q => LUGARES.map(L => r.q[q][L.id]).filter(Boolean)); const barra = m => (m.placa ? m.placa.inteiro : 1000 / Math.max(0.1, m.ips)); const teto = Math.max(QUADRO * 1.2, ...LX.map(barra)) * 1.02, pc = x => (x / teto * 100).toFixed(2) + '%';
    const linha = (L, m) => { const F = m.placa ? Me.familias(m.placa) : null, s = F ? FAM.reduce((a, f) => a + F[f[0]], 0) : 0, k = F && s ? m.placa.inteiro / s : 1; const seg = F ? FAM.filter(f => F[f[0]] * k >= 0.04) : [];
      return `<div class="md-l"><b>${esc(L.nome)}</b><div class="md-t"><div class="md-b" style="width:${pc(barra(m))}">${F ? seg.map(f => `<i style="flex:${(F[f[0]] * k).toFixed(3)};background:${f[2]}" title="${esc(f[1])}: ${V(F[f[0]] * k)} ms"></i>`).join('') : '<i class="md-so" style="flex:1" title="o tempo entre duas imagens"></i>'}</div><u style="left:${pc(QUADRO)}"></u></div><span>${V(barra(m))}</span><span>${V(m.proc && m.proc.inteiro)}</span><span>${V(m.ips, 0)}</span>
        <p>${seg.map(f => `${esc(f[1].split(',')[0].split(' e ')[0])} ${V(F[f[0]] * k)}`).join(' · ')}${seg.length ? ' · ' : ''}${V(m.tris / 1e6)} milhões de triângulos em ${m.cham} chamadas${m.gente ? ` · ${m.gente.reduce((a, b) => a + b, 0)} pessoas, ${m.gente[0]} de perto` : ''} · a pior imagem ${V(m.pior, 0)} ms</p></div>`; };
    const e = r.ens || {}, falta = ORDEM.filter(q => !r.q[q]), maq = r.maq;
    return `<header><h3>${esc(vd.titulo)}</h3><p>${esc(vd.frase)}</p><small>${esc(maq.placa)}${maq.nucleos ? ` · ${maq.nucleos} processadores` : ''} · tela de ${maq.hz} imagens por segundo${maq.bateria ? ' · <em>fora da tomada: ligada nela, a máquina pode mais</em>' : ''}</small></header>
      ${rel ? `<div class="md-leg">${FAM.map(f => `<span><i style="background:${f[2]}"></i>${esc(f[1])}</span>`).join('')}<span class="md-60"><u></u>${V(QUADRO)} ms: sessenta imagens por segundo</span></div>` : `<div class="md-leg"><span><i class="md-so"></i>o tempo entre duas imagens (este aparelho não diz de quem é o tempo da placa)</span><span class="md-60"><u></u>${V(QUADRO)} ms: sessenta imagens por segundo</span></div>`}
      ${Q.map(q => `<section><div class="md-l md-h"><h4>${esc(nomeQ(q))} <small>${(m => (m ? m.tela.join(' × ') : ''))(LUGARES.map(L => r.q[q][L.id]).find(Boolean))}</small></h4><span>${rel ? 'placa' : 'imagem'},<br>ms</span><span>processador,<br>ms</span><span>imagens<br>por segundo</span></div>${LUGARES.filter(L => r.q[q][L.id]).map(L => linha(L, r.q[q][L.id])).join('')}</section>`).join('')}
      ${r.ens && (e.ossos !== null || e.chamada !== null) ? `<p class="md-e">${e.ossos !== null ? `Um milhão de triângulos de gente em movimento: <b>${V(e.ossos, 2)} ms</b> · um milhão de pontos de pele: <b>${V(e.materia === null ? NaN : e.materia, 2)} ms</b> · ` : ''}uma coisa a mais na cena: <b>${V(e.chamada === null ? NaN : e.chamada)}</b> milionésimos de segundo</p>` : ''}
      <footer>${vd.q && (R3().q !== vd.q) ? `<button class="md-usa" data-m="usa" data-q="${vd.q}">Jogar na ${esc(nomeQ(vd.q))}</button>` : ''}<button data-m="copia">Copiar os números</button><button data-m="outra">Medir outra vez</button>${falta.map(q => `<button data-m="so" data-q="${q}">Medir a ${esc(nomeQ(q))}</button>`).join('')}</footer>
      <p class="md-f">Uma foto desta folha, ou os números copiados, diz a quem faz o jogo até onde ele pode ir. Nada disto sai sozinho desta máquina.</p>`;
  };
  const CONVITE = () => `<header><h3>Quanto do jogo cabe nesta máquina?</h3><p>O olho vai a quatro lugares — uma rua cheia de gente, o salão do trono à noite, a cidade vista do alto e o campo —, para em cada um e conta quanto tempo custa desenhar uma imagem.</p><p>Leva cerca de dois minutos. ${G.Input3D.touch ? 'Um toque' : 'Qualquer tecla'} para a medida, e tudo volta a ser como estava.</p></header><footer><button class="md-usa" data-m="vai">Medir</button><button data-m="fecha">Agora não</button></footer>`;

  // ------------------------------ the panel ------------------------------
  let el = null, aberta = '';
  function monta() {
    const r = G.IncUI && G.IncUI.root && G.IncUI.root(); if (!r) return false; if (el && el.isConnected) return true; el = document.createElement('div'); el.id = 'medida'; el.className = 'md hidden'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-label', 'A medida desta máquina'); el.innerHTML = '<div class="md-folha panel"><button class="x" data-m="fecha" aria-label="Fechar" title="Fechar (Esc)">×</button><div class="md-c"></div></div>'; r.appendChild(el);
    el.addEventListener('click', e => { const t = e.target.closest('[data-m]'); if (!t) { if (e.target === el) fecha(); return; } e.stopPropagation(); if (G.Audio) G.Audio.play('click'); const m = t.dataset.m;
      if (m === 'fecha') fecha(); else if (m === 'vai' || m === 'outra') Me.comeca(); else if (m === 'so') Me.comeca([t.dataset.q]); else if (m === 'usa') { R3().setQuality(t.dataset.q); t.remove(); G.IncUI.toast(`O jogo está na ${nomeQ(t.dataset.q)}.`); } else if (m === 'copia') copia(t); });
    for (const k of ['mousedown', 'touchstart', 'wheel']) el.addEventListener(k, e => e.stopPropagation(), { passive: true }); return true;
  }
  function copia(t) {
    const txt = Me.texto(Me.R), diz = s => { t.textContent = s; setTimeout(() => { if (t.isConnected) t.textContent = 'Copiar os números'; }, 2600); };
    const velho = () => { const a = document.createElement('textarea'); a.value = txt; a.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(a); a.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (e) { } a.remove(); diz(ok ? 'Copiado' : 'Não deu: tire uma foto'); };
    try { if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(() => diz('Copiado'), velho); else velho(); } catch (e) { velho(); }
  }
  function abre(qual) { if (!G.Modes.inc() || !monta()) return false; G.IncUI.closeAll(); G.Modes.setPanel('medida'); G.Input3D.free(); aberta = qual; el.querySelector('.md-c').innerHTML = qual === 'folha' ? Me.folha(Me.R) : CONVITE(); el.classList.toggle('convite', qual !== 'folha'); el.classList.remove('hidden'); el.firstChild.scrollTop = 0; return true; }
  function fecha() { if (!aberta) return; aberta = ''; if (el) el.classList.add('hidden'); if (G.Modes.panelIs('medida')) G.Modes.setPanel(null); }
  Me.abre = () => (Me.on ? false : abre(lembra() ? 'folha' : 'convite')); Me.fecha = fecha; Me.aberta = () => aberta;
})(window.G);
