'use strict';
// ============================================================
//  mesa-lugar: onde cada coisa fica e como ela anda até lá.
//  A tela é medida em pixels (M.L, refeita quando o telefone vira); uma peça
//  (uma tabuleta) ou acompanha a tela (a mão, o duelo) ou está pousada na mesa.
//  O tempo da mesa é o dos quadros da cena: página escondida, nada anda;
//  M.vel() é a pressa (o toque durante o espetáculo) vezes o ritmo escolhido.
// ============================================================
(function (T) {
  const M = T._M = T._M || {};
  const V = (x, y, z) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion();

  // ------------------------------ o tempo ------------------------------
  M.ritmo = 1; M.pressa = 1; M.vel = () => M.ritmo * M.pressa;
  const lidas = []; M.t = 0;
  M.curva = {
    reta: k => k, sai: k => 1 - Math.pow(1 - k, 3), entra: k => k * k * k, vem: k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
    passa: k => { const c = 1.45; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); }, cai: k => k * k,
    quica: k => k < .72 ? Math.pow(k / .72, 2) : 1 - Math.sin((k - .72) / .28 * Math.PI) * .09,
  };
  // anda: chama fn(k) a cada quadro, por tantos segundos do tempo da mesa. real: não se apressa (as mãos)
  M.anda = (seg, fn, curva, real) => new Promise(fim => { if (!(seg > 0)) { if (fn) fn(1); return fim(); } lidas.push({ t: 0, seg, fn, c: curva || M.curva.vem, fim, real, vez: M.vez }); });
  M.dorme = seg => M.anda(seg, null, M.curva.reta);
  // sempre: roda a cada quadro até ser desfeito
  const sempre = new Set(); M.sempre = fn => { sempre.add(fn); return () => sempre.delete(fn); };
  M.vez = 0;                                                  // a partida de agora: o que é de uma partida largada não anda mais
  M.quadro = (dt, t, vel) => {
    const dr = dt / (vel || 1); if (M.parada) { for (const p of pecas) T.tenta('mesa.peca', () => p.anda(dr, dt)); return; }   // (na pausa, o que se conta espera; as peças acabam de chegar)
    M.t += dr;                     // dt: o tempo da cena (já com a pressa); dr: o das mãos
    for (let i = lidas.length - 1; i >= 0; i--) {
      const l = lidas[i]; if (l.vez !== M.vez) { lidas.splice(i, 1); continue; }
      l.t += l.real ? dr : dt; const k = Math.min(1, l.t / l.seg);
      if (l.fn) T.tenta('mesa.anda', () => l.fn(l.c(k), k)); if (k >= 1) { lidas.splice(i, 1); l.fim(); }
    }
    for (const f of [...sempre]) T.tenta('mesa.sempre', () => f(dr, M.t));
    for (const p of pecas) T.tenta('mesa.peca', () => p.anda(dr, dt));
  };
  M.limpaTempo = () => { lidas.length = 0; sempre.clear(); };

  // ------------------------------ as medidas da tela ------------------------------
  // tudo em pixels, a partir do canto de cima; a mesma conta serve à peça em três dimensões e ao que é letra
  M.mede = () => {
    const r = M.raiz.getBoundingClientRect(); const W = Math.max(280, r.width), H = Math.max(280, r.height);
    const deitado = W > H * 1.15 && H < 560, pe = !deitado && W < H * 1.05; const L = { W, H, x0: r.left, y0: r.top, modo: deitado ? 'deitado' : pe ? 'pe' : 'pc' };
    if (pe) {
      const u = Math.min(W / 390, H / 700), larga = Math.min(W, 560 * u); L.u = u; const cx = W / 2;
      L.carta = Math.min(102 * u, larga * .262); L.mao = { x: cx, y: H - L.carta * .7 - 17 * u, larg: larga - 12 * u, w: L.carta, arco: 1 };
      L.sel = { x: cx - larga / 2 + 122 * u, y: L.mao.y - L.carta * .7 - 92 * u, w: 118 * u };
      L.painel = { x: cx - larga / 2 + 188 * u, y: L.sel.y - 84 * u, w: larga - 194 * u, h: 168 * u, pe: L.mao.y - L.carta * .7 - 7 * u };
      L.duelo = [{ x: cx + larga * .245, y: H * .425, w: larga * .42 }, { x: cx - larga * .245, y: H * .38, w: larga * .42 }];
      L.leque = { x: cx + 28 * u, y: 25 * u, w: 40 * u, passo: 15 * u }; L.altar = { x: cx, y: H * .345 };
      L.braseiro = { x: cx - larga / 2 + 42 * u, y: L.mao.y - L.carta * .7 - 60 * u, w: 78 * u };
      L.olha = { x: cx, y: H * .275, w: Math.min(W * .62, H * .36) };
      L.monte = [{ x: cx + larga * .5 - 32 * u, y: L.mao.y - L.carta * .7 - 34 * u }, { x: cx + 30 * u, y: -60 * u }];
    } else if (deitado) {
      const u = Math.min(H / 390, W / 760); L.u = u; const cx = W * .47;
      L.carta = 92 * u; L.mao = { x: cx, y: H - L.carta * .7 - 7 * u, larg: Math.min(W * .5, 420 * u), w: L.carta, arco: 1, sobe: 8 * u };
      L.sel = { x: W - 226 * u, y: H * .5 + 16 * u, w: 112 * u }; L.painel = { x: W - 172 * u, y: H * .5 - 70 * u, w: 164 * u, h: 180 * u, pe: H - 14 * u };
      L.duelo = [{ x: cx + 88 * u, y: H * .45, w: 148 * u }, { x: cx - 88 * u, y: H * .41, w: 148 * u }];
      L.leque = { x: cx, y: 12 * u, w: 40 * u, passo: 17 * u }; L.altar = { x: cx, y: H * .345 };
      L.braseiro = { x: cx - L.mao.larg / 2 - 52 * u, y: H - 62 * u, w: 80 * u };
      L.olha = { x: W * .25, y: H * .5, w: H * .62 };
      L.monte = [{ x: W - 40 * u, y: H - 40 * u }, { x: cx, y: -60 * u }];
    } else {
      const u = Math.min(H / 810, W / 1100); L.u = u; const cx = W / 2;
      L.carta = 150 * u; L.mao = { x: cx, y: H - L.carta * .7 - 12 * u, larg: Math.min(W * .5, 720 * u), w: L.carta, arco: 1, sobe: 10 * u };
      L.sel = { x: cx + L.mao.larg / 2 + 128 * u, y: H - 250 * u, w: 190 * u }; L.painel = { x: cx + L.mao.larg / 2 + 238 * u, y: H - 378 * u, w: 236 * u, h: 256 * u };
      if (L.painel.x + L.painel.w > W - 8) { L.sel = { x: W - 366 * u, y: H - 330 * u, w: 176 * u }; L.painel = { x: W - 262 * u, y: H - 450 * u, w: 250 * u, h: 250 * u }; }
      L.duelo = [{ x: cx + 180 * u, y: H * .42, w: 280 * u }, { x: cx - 180 * u, y: H * .385, w: 280 * u }];
      L.leque = { x: cx, y: 34 * u, w: 78 * u, passo: 34 * u }; L.altar = { x: cx, y: H * .365 };
      L.braseiro = { x: cx - L.mao.larg / 2 - 100 * u, y: H - 110 * u, w: 150 * u };
      L.olha = { x: W * .33, y: H * .5, w: Math.min(W * .28, H * .56) };
      L.monte = [{ x: cx - L.mao.larg / 2 - 240 * u, y: H - 100 * u }, { x: cx, y: -90 * u }];
    }
    M.L = L; return L;
  };

  // ------------------------------ da tela para o mundo ------------------------------
  const v1 = V(), v2 = V(), q1 = Q(), q2 = new THREE.Matrix4(), e1 = new THREE.Euler();
  M.PROF = 2.2;                                               // a que distância do olho anda o que acompanha a tela
  // naTela: a pose (no quadro da câmera) de uma peça de 1 de largura que se vê em (x, y) com w pixels; duelo: bem à frente do altar, onde a câmera estiver
  M.naTela = (o, out) => {
    const P = T.Cena.camera.projectionMatrix.elements, W = M.L.W, H = M.L.H; let d = o.prof || M.PROF, s;
    if (o.duelo) { d = M.aoAltar() * .66; s = o.w * 2 * d / (W * P[0]); } else s = o.w * 2 * d / (W * P[0]);
    out.p.set((2 * o.x / W - 1 + P[8]) * d / P[0], (1 - 2 * o.y / H + P[9]) * d / P[5], -d);
    out.q.setFromEuler(e1.set(o.rx || 0, o.ry || 0, o.rz || 0, 'ZYX')); out.s = s; return out;
  };
  // da câmera para o mundo e de volta
  M.aoMundo = o => { const c = T.Cena.camera; o.p.applyMatrix4(c.matrixWorld); o.q.premultiply(c.getWorldQuaternion(q1)); return o; };
  M.aCamera = o => { const c = T.Cena.camera; o.p.applyMatrix4(q2.copy(c.matrixWorld).invert()); o.q.premultiply(c.getWorldQuaternion(q1).invert()); return o; };
  // pontoTela: um ponto do mundo visto em (x, y), à distância d do olho (o lugar de um efeito que sai de uma letra)
  M.pontoTela = (x, y, d) => { const o = { p: V(), q: Q(), s: 1 }; M.aoMundo(M.naTela({ x, y, w: 10, prof: d || 4 }, o)); return o.p; };
  M.pxDe = v => { const r = T.Cena.naTela(v); return { x: r.x - M.L.x0, y: r.y - M.L.y0 }; };
  // pousada: deitada na mesa, no lugar que se vê em (x, y); costas: a cara para baixo
  M.pousada = (x, y, o) => {
    o = o || {}; const p = T.Cena.ponto(x + M.L.x0, y + M.L.y0) || V(); const q = Q().setFromEuler(new THREE.Euler(o.costas ? Math.PI / 2 : -Math.PI / 2, o.costas ? Math.PI : 0, 0, 'YXZ'));
    q.premultiply(Q().setFromAxisAngle(V(0, 1, 0), o.gira || 0)); return { p: V(p.x, (p.y || 0) + (o.alto || .045), p.z), q, s: o.s || 1 };
  };

  // ------------------------------ o olho ------------------------------
  // a câmera se põe de modo que o altar caia onde a medida da tela o quer, com tantos pixels por unidade da mesa
  M.olho = (qual, seg) => {
    const L = M.L, W = L.W, H = L.H, pe = L.modo === 'pe', fov = pe ? 36 : 32; const base = (pe ? Math.min(W, 560 * L.u) / 390 * 118 : L.u * (L.modo === 'pc' ? 205 : 104));
    const J = { mesa: [1, 58, 0], escolha: [1.05, 60, 0], duelo: [.98, 54, 0], batida: [1.16, 50, 0], altar: [1.62, 44, 40], fim: [.92, 46, 0], vitoria: L.modo === 'deitado' ? [1, 44, 150] : L.modo === 'pc' ? [.9, 44, 268] : [1.14, 47, 232] }[qual] || [1, 58, 0];
    const S = base * J[0], inc = J[1], a = inc * Math.PI / 180;
    const tv = Math.tan(fov * Math.PI / 360), F = H / 2 / tv, D = F / S, A = M.altarV(); const f = V(0, -Math.sin(a), -Math.cos(a)), up = V(0, Math.cos(a), -Math.sin(a));
    const dx = (L.altar.x - W / 2) / F * D, dy = (H / 2 - L.altar.y - J[2] * L.u) / F * D; const p = A.clone().addScaledVector(f, -D).addScaledVector(up, -dy); p.x -= dx;
    const c = p.addScaledVector(f, D); const fator = Math.max(.55, Math.sin(a) * .35 + .65);
    M.olhoAgora = qual; return T.Cena.camara({ c: [c.x, c.y, c.z], w: .01, h: D * 2 * tv / fator, inc, fov }, seg == null ? .8 : seg);
  };
  // a que distância do olho está o altar, agora (a câmera anda, e as duas que se batem andam com ela)
  M.aoAltar = () => { const c = T.Cena.camera; c.getWorldDirection(v1); return Math.max(2.5, v2.copy(M.altarV()).sub(c.position).dot(v1)); };
  M.altarV = () => { const m = T.tenta('mesa.marcas', () => T.Cena.marcas && T.Cena.marcas()); return m && m.altar ? m.altar.clone() : V(0, 0, 0); };

  // ------------------------------ as peças ------------------------------
  const pecas = M.pecas = [];
  class Peca {
    constructor(t, id) { this.t = t; this.id = id; this.obj = t.obj; this.alvo = null; this.cur = null; this.viagem = null; this.mola = 15;
      this.pose = { p: V(), q: Q(), s: 1 }; this.loc = { p: V(), q: Q(), s: 1 }; pecas.push(this); T.Cena.cena.add(this.obj); this.obj.visible = false; }
    // vai: o novo lugar. { tela: {x, y, w, rx, ry, rz, prof, inteira} } ou { mundo: {p, q, s} }; com seg, uma viagem (arco: quanto sobe no caminho)
    vai(alvo, o) {
      o = o || {}; const antes = this.alvo, cur = this.cur; if (this.viagem) { const f = this.viagem.fim; this.viagem = null; f(); }
      const de = o.seg && antes ? { p: this.pose.p.clone(), q: this.pose.q.clone(), s: this.pose.s } : null; this.alvo = alvo; this.pai(alvo.tela ? T.Cena.camera : T.Cena.cena);
      if (alvo.tela) { if (!cur || o.seg || o.ja) this.cur = Object.assign({ rx: 0, ry: 0, rz: 0 }, alvo.tela); } else this.cur = null;
      this.obj.visible = true; if (!de) { this.anda(0); return Promise.resolve(); } if (alvo.tela) M.aCamera(de);
      return new Promise(fim => { this.viagem = { t: 0, seg: o.seg, c: o.curva || M.curva.vem, de, arco: o.arco || 0, volta: o.volta || 0, real: o.real, fim }; });
    }
    pai(p) { if (this.obj.parent !== p) p.add(this.obj); }
    anda(dt, dc) {
      if (!this.alvo || !this.vive) return; const P = this.loc, tela = this.alvo.tela;
      if (tela) {
        const c = this.cur, k = 1 - Math.exp(-dt * this.mola); for (const n of ['x', 'y', 'w', 'rx', 'ry', 'rz']) c[n] += ((tela[n] || 0) - c[n]) * k;
        const p0 = c.prof || tela.prof; c.prof = tela.prof ? p0 + (tela.prof - p0) * Math.min(1, k * 1.4) : undefined; c.inteira = tela.inteira; c.max = tela.max;
        M.naTela(this.extra ? Object.assign({}, c, this.extra(c)) : c, P);
      } else { P.p.copy(this.alvo.mundo.p); P.q.copy(this.alvo.mundo.q); P.s = this.alvo.mundo.s || 1; }
      const v = this.viagem;
      if (v) {
        v.t += v.real || dc == null ? dt : dc; const k0 = Math.min(1, v.t / v.seg), k = v.c(k0); P.p.lerpVectors(v.de.p, v1.copy(P.p), k); q1.copy(P.q);
        P.q.copy(v.de.q).slerp(q1, k); P.s = v.de.s + (P.s - v.de.s) * k;
        if (v.arco) P.p.y += Math.sin(k0 * Math.PI) * v.arco; if (v.volta) P.q.multiply(Q().setFromAxisAngle(v2.set(0, 1, 0), v.volta * Math.PI * 2 * (1 - k)));
        if (k0 >= 1) { this.viagem = null; v.fim(); }
      }
      this.obj.position.copy(P.p); this.obj.quaternion.copy(P.q); this.obj.scale.setScalar(Math.max(1e-4, P.s)); this.pose.p.copy(P.p); this.pose.q.copy(P.q);
      this.pose.s = P.s; if (tela) M.aoMundo(this.pose);
      const perto = !!tela && !tela.duelo; if (perto !== this.perto) {
        this.perto = perto; this.obj.traverse(m => {
            if (m.isMesh) { if (m.userData.sombra0 === undefined) m.userData.sombra0 = m.castShadow; m.castShadow = perto ? false : m.userData.sombra0; } }); }
    }
    get vive() { return !this.foi; }
    // o meio dela na tela, em pixels da mesa
    px() { const r = M.pxDe(this.pose.p); return r; }
    tira(seg) {
      if (this.foi) return Promise.resolve(); this.saindo = 1; const some = () => { this.foi = 1; const i = pecas.indexOf(this); if (i >= 0) pecas.splice(i, 1);
        if (this.apagaFogo) T.tenta('mesa.fogo', this.apagaFogo); if (this.obj.parent) this.obj.parent.remove(this.obj); T.tenta('mesa.solta', () => this.t.solta && this.t.solta()); };
      if (!seg) { some(); return Promise.resolve(); } T.tenta('mesa.some', () => this.t.some && this.t.some(seg)); return M.dorme(seg).then(some);
    }
  }
  M.Peca = Peca;
  // um baralho tem as costas todas iguais, mesmo com tabuletas de fora: não se adivinha nada, e não se traz da rede um verso que ninguém vê
  M.nova = (id, o) => new Peca(T.Tabuleta.nova(id, Object.assign({ verso: id && M.voce ? M.voce.povo : null }, o)), id);
  M.limpaPecas = () => { while (pecas.length) pecas[0].tira(0); };
})(window.T = window.T || {});
