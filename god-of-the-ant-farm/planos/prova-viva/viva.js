'use strict';
// The scene that lives: the clock, the wind, the ship on her waves, the eye on her deck, the lightning, and the level the card can bear.
(function (X) {
  const THREE = window.THREE, V3 = THREE.Vector3, V4 = THREE.Vector4, H = 1 / 30;
  const respira = () => new Promise(f => { let foi = 0; const g = () => { if (!foi) { foi = 1; f(); } }; requestAnimationFrame(g); setTimeout(g, 120); });
  X.Viva = class {
    constructor(tela, o) { this.tela = tela; this.o = o || {}; this.t = 40; this.nivel = this.o.nivel === undefined ? 1 : this.o.nivel; this.yaw = this.pitch = 0; this.vyaw = this.vpitch = 0; this.zoom = 1; this.preto = 0; this.pretoAlvo = 1; this.alvoU = this.U = 24; this.suaves = !!this.o.suaves; this.lampejo = null; this.proximo = 5; this.fila = []; this.ruins = {}; this.anel = []; this.ladrilhos = 5; this.nPedidos = 0; this.usado = 24; this.ouve = null; this.med = null; this.tempos = {}; this.jatoN = 0; this.L = []; this.q = new THREE.Quaternion(); }
    // everything made, a piece at a time: diz(0..1, words) tells how far
    async monta(diz) {
      const gl = this.tela.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!this.o.guarda }); if (!gl) throw new Error('sem WebGL2'); this.gl = gl;
      const f32 = gl.getExtension('EXT_color_buffer_float'); X.meio = !f32 || !!this.o.meio; if (!f32 && !gl.getExtension('EXT_color_buffer_half_float')) throw new Error('sem pintura em meia precisão'); gl.getExtension('OES_texture_float_linear');
      const r = this.r = new THREE.WebGLRenderer({ canvas: this.tela, context: gl, antialias: false }); r.setPixelRatio(1); r.autoClear = false; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = true;
      let falha = null; r.debug.onShaderError = (g, p, vs, fs) => { falha = falha || (g.getProgramInfoLog(p) || '') + ' ' + (g.getShaderInfoLog(vs) || '') + ' ' + (g.getShaderInfoLog(fs) || ''); }; this.falhou = () => falha;
      const dbg = gl.getExtension('WEBGL_debug_renderer_info'); this.placa = String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER)); X.aniso = Math.min(this.nivel >= 3 ? 8 : 2, r.capabilities.getMaxAnisotropy()); this.cron = gl.getExtension('EXT_disjoint_timer_query_webgl2'); this.fila3 = [];
      diz(.02, 'as contas do mar'); await respira(); X.materiais = []; X.progMar = null; X.geoTri = null; const n = X.NIVEIS[this.nivel]; X.programasCeu(); this.ondas = new X.Ondas(); await respira(); this.mar = new X.Mar(r, n.N, n.C, this.ondas, null); await respira(); this.cena = new X.Cena(r); this.cena.usa(n); this.cena.malha(n); this.cena.quantos(n); await respira();
      // the shaders: all asked for at once, then waited for one by one
      const c = this.cena, P = Object.values(X.progMar).concat([X.progRuido, X.progCobre, X.progRenda, X.progPano, X.progAlisa, X.progSombra, X.progEsp, X.progIrr, c.desce, c.filme]).map(p => p.sc).concat([c.navio, c.tampa, c.mar, c.borrifo, c.jato, c.chuva, c.ceu, c.raio].map(q => q.s)); const esperas = []; diz(.05, 'as luzes'); for (const s of P) { esperas.push(this.compila(s, c.cam)); await respira(); } for (let i = 0; i < esperas.length; i++) { await esperas[i]; diz(.08 + .32 * i / esperas.length, 'as luzes'); await respira(); }
      const anda = async (g, a, b, w) => { let s, i = 0; while (!(s = g.next()).done) { if (falha) throw new Error(falha.slice(0, 900)); diz(a + (b - a) * s.value, w); if (i++ % (this.o.pressa || 1) === 0) await respira(); } };
      this.ceu = new X.Ceu(r, this.nivel >= 2 ? 96 : 64, this.nivel >= 2 ? 1024 : 512); this.ceu.tamEsp(n.esp); await anda(this.ceu.faz(), .4, .62, 'as nuvens'); c.U.renda.value = this.ceu.renda.texture; c.U.sombra.value = this.ceu.sombra.texture;
      this.barco = new X.Barco(this.ondas, c.forma); this.poe(this.o.momento || 'tempestade'); await anda(this.ceu.primeiro(this.pano(), this.o.pressa ? 12 : 6), .62, .96, 'a tempestade'); this.mede(); this.passa(0); this.preto = 1; this.desenha(); if (falha) throw new Error(falha.slice(0, 900)); await respira(); diz(1, ''); this.pronta = true; this.relogio = 0; this.calmo = 0; this.lento = 0; this.media = 0;
    }
    // (where the card can compile aside, wait for it; where it cannot, the asking is the compiling)
    compila(s, c) { const onde = s.isMesh ? this.cena.tudo : s; if (this.gl.getExtension('KHR_parallel_shader_compile')) return this.r.compileAsync(s, c, onde); this.r.compile(s, c, onde); return Promise.resolve(); }
    pano(m) { m = m || this.m; const n = X.NIVEIS[this.nivel]; return { panW: n.panW, panH: n.panH, passos: Math.round(n.passos * (m && m.passosK || 1)), luzes: n.luzes, lado: n.lado }; }
    // a moment takes the stage: its sky is asked for, or (nascido) is there already
    poe(k, guardaVento, nascido) { const m = this.m = X.MOMENTOS[k], c = this.ceu, U = this.cena.U; this.momento = k; c.vel = new THREE.Vector2(...m.vel); c.periodo = X.NIVEIS[this.nivel].periodo; if (!nascido) c.prepara(m); c.assume(m); U.solDir.value.copy(c.sol); U.luzSol.value.copy(c.luzSol); U.corpo.value.set(...m.corpo); U.nevoa.value = m.nevoa; this.cena.filme.u.tom.value.set(...m.tom); this.lampejo = null; this.proximo = this.t + 4; this.mira(); if (!guardaVento) this.vento(m.vento, true); }
    // where the eye stands in this moment, and the first way it looks
    get olho() { return this.cena.cam.aspect < 1 ? this.m.pe : this.m.deitado; }
    mira() { this.cena.cam.aspect = this.pw / this.ph || 1; const o = this.olho; this.yaw = o[3]; this.pitch = o[4]; this.vyaw = this.vpitch = 0; this.olhou = false; this.camAnt = null; }
    vento(u, ja) { this.alvoU = u; this.adia(); if (ja) { this.prep = null; this.U = u; this.ondas.vento(u, true); this.mar.vento(u, true); this.usado = u; this.ondas.fase(this.t, 0); for (let i = 0; i < 60; i++) this.barco.passo(H / 2, u, 1, i < 40); this.barco.surto = null; } }
    // a new wind is a long sum: a few thousandths of a second of it each frame, and all the waves take it at one instant
    *novoVento(u) { const O = yield* this.ondas.contas(u); let m, M; do { m = this.mar; M = yield* m.contas(u); } while (m !== this.mar); this.ondas.aceita(u, false, O); m.aceita(u, false, M); this.usado = u; this.mudouU = this.t; }
    // the picture's size, from the page's and the level's
    mede(w, h, dpr) { if (w) { this.pw = w; this.ph = h; this.dpr = dpr; } const n = X.NIVEIS[this.nivel], W = this.pw * this.dpr, A = this.ph * this.dpr, k = Math.min(1, Math.sqrt(n.pix * 1e6 / (W * A))), iw = Math.max(16, Math.round(W * k)), ih = Math.max(16, Math.round(A * k)); if (this.tela.width !== iw || this.tela.height !== ih) this.r.setSize(iw, ih, false); this.cena.tamanho(iw, ih, n.aa, n.brilho); const deitou = (this.cena.cam.aspect < 1) !== (iw < ih); this.cena.cam.aspect = iw / ih; if (deitou && this.m && !this.olhou) this.mira(); this.adia(); }
    // ---- the level ----
    async sobe(k, ja) { // to level k: what is seen last changes first, one thing a frame
      if (k === this.nivel || this.mudando || k < 0 || k >= X.NIVEIS.length) return; this.mudando = true; const a = X.NIVEIS[this.nivel], n = X.NIVEIS[k], c = this.cena; if (a.C !== n.C || a.fino !== n.fino) { const p = c.par(n); for (const [o, m] of [[c.mar, p.mar], [c.navio, p.navio]]) { const v = o.o.material; o.o.material = m; const e = this.compila(o.s, c.cam); o.o.material = v; await e; } if (this.falhou()) { this.mudando = false; this.ruins[k] = 9; return; } }
      let mar = null; if (a.N !== n.N || a.C !== n.C) { mar = new X.Mar(this.r, n.N, n.C, this.ondas, this.mar, true); const g = mar.herda(); while (!g.next().done) if (!ja) await respira(); }
      this.nivel = k; const f = [() => c.quantos(n), () => { this.ceu.periodo = n.periodo; this.ceu.tamEsp(n.esp); }, () => c.malha(n), () => { if (mar) { if (this.mar.desde < 12) mar.desde = this.mar.desde; this.mar = mar; } c.usa(n); }, () => this.mede(), () => { this.mudando = false; this.adia(); }]; if (ja) { for (const g of f) g(); } else this.fila.push(...f);
    }
    // (what the hand has just asked for, or a change of size, is no measure of the card)
    adia() { this.espera = (this.relogio || 0) + 1.2; this.anel.length = 0; }
    // the page measures itself by the middle one of its last thirty frames, so that a hiccup from outside is not taken for a slow card: down at once when most
    // of the last frames are slow, up after six calm seconds; to a level that failed, only after a whole calm minute (then four, then nine)
    julga(ms) {
      if (!(ms < 5000)) return; this.media = this.media ? this.media * .94 + ms * .06 : ms; if (this.preso || this.mudando || this.trocando) return; this.relogio += ms / 1000; if (this.relogio < (this.espera || 1)) return; const A = this.anel; A.push(ms); if (A.length > 30) A.shift(); if (A.length < 8) return;
      const meio = q => q.slice().sort((a, b) => a - b)[q.length >> 1], m = meio(A), lim = this.celular ? 36 : 21; if (this.nivel > 0 && (A.slice(-8).filter(q => q > 40).length >= 6 || (A.length >= 30 && m > lim))) { this.ruins[this.nivel] = (this.ruins[this.nivel] || 0) + 1; this.calmo = 0; A.length = 0; this.sobe(this.nivel - 1); return; }
      const folga = this.gpu ? this.gpu < (this.celular ? 13 : 7) : m < (this.celular ? 21 : 17.6), r = this.ruins[this.nivel + 1] || 0; this.calmo = folga ? this.calmo + ms / 1000 : 0; if (this.calmo > (r ? 60 * r * r : 6) && this.nivel < 4) { this.calmo = 0; this.sobe(this.nivel + 1); }
    }
    // the time of each pass, where the card tells it
    cronos(nome) { const g = this.gl, e = this.cron; if (!e || !this.cronAgora) return; if (this.qAberta) { g.endQuery(e.TIME_ELAPSED_EXT); this.fila3.push(this.qAberta); this.qAberta = null; } if (nome) { const q = g.createQuery(); g.beginQuery(e.TIME_ELAPSED_EXT, q); this.qAberta = { q, nome }; } }
    leCronos() { const g = this.gl, e = this.cron; if (!e) return; while (this.fila3.length && g.getQueryParameter(this.fila3[0].q, g.QUERY_RESULT_AVAILABLE)) { const { q, nome } = this.fila3.shift(); if (!g.getParameter(e.GPU_DISJOINT_EXT)) { const ms = g.getQueryParameter(q, g.QUERY_RESULT) / 1e6; this.tempos[nome] = this.tempos[nome] ? this.tempos[nome] * .8 + ms * .2 : ms; } g.deleteQuery(q); } const v = Object.values(this.tempos); if (v.length >= 4) this.gpu = v.reduce((a, b) => a + b, 0); }
    // ---- the lightning ----
    raio(pedido) {
      if (!this.m.raios || (this.lampejo && this.t - this.lampejo.t0 < 1.7)) return false; const F = this.m.fontes, longe = this.momento === 'torre', s = this.nRaio = (this.nRaio || 0) + 1, rd = X.semente(s * 977 + 13), cam = this.cena.U.cam.value; rd(); if (pedido) this.nPedidos++;
      // (one in four falls near, and the first the hand asks for: the crack that frightens; every bolt is born of a light inside the tower)
      const perto = !longe && (pedido ? this.nPedidos % 4 === 1 : s % 4 === 3), risco = perto || pedido || rd() < (longe ? .5 : .72), torre = longe ? (rd() < .5 ? 0 : 1) : rd() < .6 ? 0 : 1, L = this.lampejo = { t0: this.t, torre, k: torre, risco, perto, golpes: risco ? [[.42, 1], [.60 + rd() * .1, .7]].concat(rd() < .5 ? [[1.55, .5]] : []) : [[.45 + rd() * .2, .9], [.95 + rd() * .2, .7]] };
      let x, z; if (longe || !risco) { const f = F[longe && risco ? 2 : torre]; x = f[0] + (rd() - .5) * f[3] * .35; z = f[2] + (rd() - .5) * f[3] * .35; if (risco) L.k = 2; }
      else { const d = perto ? 500 + 600 * rd() : 2600 + 1900 * rd(), a = pedido ? this.yaw + this.barco.rumo + (rd() - .5) * .42 : Math.atan2(F[0][2], F[0][0]) + (rd() - .5) * 1.3; x = Math.cos(a) * d; z = Math.sin(a) * d; const az = i => { const q = Math.atan2(F[i][2], F[i][0]) - a; return Math.abs(Math.atan2(Math.sin(q), Math.cos(q))); }; L.k = az(2) < az(3) ? 2 : 3; }
      L.p = new V3(cam.x + x, 0, cam.z + z); L.d = Math.hypot(x, z); L.fio = longe ? .3 : perto ? 1.7 : 1; L.forca = longe ? .10 : perto ? 1.1 : .55; if (risco) { const top = longe ? 1900 : perto ? 820 : 1000; this.cena.risca(new V3(L.p.x + 150 * (rd() - .3) * (longe ? 4 : 1), top, L.p.z), new V3(L.p.x, longe ? -45 : -3, L.p.z), s * 31 + 7, longe ? 5 : 8); }
      this.proximo = this.t + 5 + rd() * 9; if (this.ouve) this.ouve.trovao(L.d, risco ? 1 : .5, L.golpes[0][0]); return true;
    }
    brilha() { // how bright it is now, from the strike's clock: g the clouds over the bolt, n the inside of the tower, b the bolt itself
      const U = this.cena.U, L = this.lampejo, C = U.clarao.value; C.set(0, 0, 0, 0); U.brilho.value = 0; U.raio.value.w = 0; if (!L) return; const t = this.t - L.t0; if (t > 3.2) { this.lampejo = null; return; } let g = 0, b = 0, n = 0, rm = 0; const longe = this.momento === 'torre';
      if (this.suaves) { const e = Math.sin(Math.PI * Math.min(1, t / 2.4)) ** 2; n = e * .9; g = e * .8; rm = b = L.risco ? e * .2 : 0; }
      else { const ini = L.golpes[0][0]; n = 1.5 * X.suave(0, .24, t) * (.72 + .28 * X.onda(t * 9, L.torre + 3)) * Math.exp(-Math.max(0, t - ini) / .4); L.golpes.forEach(([q, k], i) => { if (t < q) return; const d = t - q, r = k * Math.exp(-d / .085) * (1 - X.suave(.12, .32, d)); /* (one part in a hundred of it is still white: it must end) */ g += k * (Math.exp(-d / .11) * 2.0 + Math.exp(-d / .4) * .45); b += r; if (!i) rm = r; }); if (!L.risco) b = 0; }
      const v = [0, 0, 0, 0]; v[L.k] += g; v[L.torre] = Math.max(v[L.torre], n); C.set(...v).multiplyScalar(longe ? 14 : 1.15); U.brilho.value = b > .004 ? b * (longe ? 12 : 70) : 0; U.ramos.value = b > 0 ? Math.min(1, rm / b) : 0; U.fio.value = L.fio * (.45 + .55 * Math.min(1, b)); U.raio.value.set(L.p.x, Math.max(560, L.d * .4), L.p.z, b * L.forca);
    }
    // ---- one step of the world ----
    passa(dt) {
      const U = this.cena.U, B = this.barco, O = this.ondas; const u = this.alvoU - this.U; this.U += u * (1 - Math.exp(-dt / 3.2)); if (this.usado !== this.alvoU && !this.prep && !this.mudando && !(this.t - (this.mudouU || -9) < .4)) this.prep = this.novoVento(this.alvoU);
      if (this.prep && !this.mudando && dt > 0) { const a = performance.now(); let f; do f = this.prep.next().done; while (!f && (this.o.pressa || performance.now() - a < 2.5)); if (f) this.prep = null; }
      let resto = dt; while (resto > 1e-6) { const h = Math.min(H, resto); resto -= h; this.t += h; O.fase(this.t, h); B.passo(h, this.U, X.rajada(this.t)); if (B.surto) { const s = B.surto, i = this.jatoN++ % 3; U.jato.value[i].set(s.x, s.y, s.z, 0); U.jatoK.value[i].set(s.k, 0, 0, 0); if (this.ouve) this.ouve.proa(s.k); } } if (dt === 0) O.fase(this.t, 0);
      for (const j of U.jato.value) j.w += dt; const raj = X.rajada(this.t), V = this.U * raj, cr = Math.cos(X.RUMO), sr = Math.sin(X.RUMO); U.tempo.value = this.t % 600; U.forca.value = Math.min(1.4, V / 22); U.vw.value.set(cr * V * .55, .4, sr * V * .55); U.fumo.value = X.suave(11, 21, this.U); U.estria.value = Math.max(0, Math.min(1, (this.U - 12) / 11)); U.Hs.value = O.Hs;
      const ch = this.m.chuva * (.55 + .45 * X.suave(8, 22, this.U)) * (.8 + .2 * X.onda(this.t * .13, 21)); U.chuva.value = ch; U.vc.value.set(cr * V * .5, -9, sr * V * .5); U.andouC.value.addScaledVector(U.vc.value, dt);
      if (this.t >= this.proximo && this.m.raios) this.raio(false); this.brilha(); this.eye(dt); if (this.ouve) this.ouve.mexe({ U: this.U, raj, chuva: ch, vbal: B.vbal, bal: B.bal, Hs: O.Hs }); this.preto += Math.max(-dt * 2.2, Math.min(dt * 1.1, this.pretoAlvo - this.preto));
    }
    eye(dt) {
      const B = this.barco, U = this.cena.U, c = this.cena.cam, M = new THREE.Matrix4(), R = (e, a) => new THREE.Matrix4()['makeRotation' + e](a), t = this.t; const N = M.makeTranslation(B.x, B.y, B.z).multiply(R('Y', -B.rumo)).multiply(R('Z', B.arf)).multiply(R('X', B.bal)); this.cena.navio.o.matrix.copy(N); this.cena.tampa.o.matrix.copy(N); this.cena.navio.o.matrixWorldNeedsUpdate = this.cena.tampa.o.matrixWorldNeedsUpdate = true; U.aoNavio.value.copy(N).invert();
      if (!this.seguro) { this.yaw += this.vyaw * dt; this.pitch += this.vpitch * dt; const a = Math.exp(-dt / .32); this.vyaw *= a; this.vpitch *= a; } const lo = -.95, hi = 1.2; if (this.pitch < lo) this.pitch += (lo - this.pitch) * Math.min(1, dt * 9); if (this.pitch > hi) this.pitch += (hi - this.pitch) * Math.min(1, dt * 9);
      const o = this.olho, e = new V3(o[0], o[1], o[2]); e.y += .010 * Math.sin(t * 1.35) + .006 * Math.sin(t * .57); e.z += .012 * Math.sin(t * .41); e.applyMatrix4(N); const ant = this.camAnt || e.clone(); if (dt > 0) U.camV.value.copy(e).sub(ant).divideScalar(dt).clampLength(0, 8); this.camAnt = e.clone();
      c.matrix.makeTranslation(e.x, e.y, e.z).multiply(R('Y', -B.rumo)).multiply(R('Z', B.arf * .42)).multiply(R('X', B.bal * .34)).multiply(R('Y', -Math.PI / 2 - this.yaw)).multiply(R('X', this.pitch + .005 * Math.sin(t * 1.35))); const base = o[5]; c.fov = Math.max(18, Math.min(88, base * this.zoom));
    }
    desenha() {
      const c = this.cena, U = c.U, F = c.filme.u, s = this.ceu, m = n => this.cronos(n); this.cronAgora = this.cron && (this.nq = (this.nq || 0) + 1) % 8 === 0; m('o mar'); this.mar.passo(this.t, this.dtMar || 0, this.U); this.dtMar = 0; U.mD.value = this.mar.u.mD.value; U.mS.value = this.mar.u.mS.value; U.mL.value = this.mar.u.mL.value; U.mN.value = this.mar.N; m('as nuvens'); if (!this.trocando && this.dtCeu > 0) { s.anda(this.dtCeu, this.pano()); } this.dtCeu = 0; s.luz(); m(); U.sombraD.value.set(s.sombraD.x - s.andou.x, s.sombraD.y - s.andou.y);
      F.ex.value = this.m.ex; F.preto.value = Math.max(0, Math.min(1, this.preto)); F.grao.value = (this.t * 61) % 64; c.olha(); c.desenha(this.cronAgora ? m : null); this.leCronos();
    }
    quadro(dt) {
      if (this.fila.length) this.fila.shift()(); this.passa(dt); this.dtMar = (this.dtMar || 0) + dt; this.dtCeu = (this.dtCeu || 0) + dt; if (this.trocando) this.vira(dt); this.desenhaSe();
    }
    // another moment on its way: its sky is born beside the one that is seen, as many tiles a frame as the page bears; then half a second of dark, and it is there
    vira(dt) {
      const q = this.trocando; if (q.pronto) { if (this.preto <= .001) { this.trocando = null; this.poe(q.k, false, true); this.ceu.estreia(); this.pretoAlvo = 1; if (q.depois) this.vai(q.depois); } return; }
      this.ladrilhos = Math.max(2, Math.min(40, this.ladrilhos * (dt > .042 ? .7 : dt < .036 ? 1.12 : 1))); if (!q.g) { this.ceu.prepara(X.MOMENTOS[q.k]); q.g = this.ceu.nascente(this.pano(X.MOMENTOS[q.k]), () => this.o.pressa ? 24 : Math.ceil(this.ladrilhos * (this.nivel >= 2 ? .4 : 1))); } if (q.g.next().done) { q.pronto = true; this.pretoAlvo = 0; }
    }
    desenhaSe() { if (this.ceu.A && this.ceu.B) this.desenha(); }
    // to another moment: the last one asked for is the one that comes
    vai(k) {
      const q = this.trocando; if (k === (q ? q.depois || q.k : this.momento)) return false; this.adia(); if (q && q.pronto) { q.depois = k; return true; } if (k === this.momento) { this.trocando = null; this.ceu.prepara(this.m); return true; } this.trocando = { k, g: null }; return true;
    }
    larga() { try { this.r.dispose(); } catch (e) { console.info('a placa já tinha ido embora: ' + e.message); } }
  };
})(window.X = window.X || {});
