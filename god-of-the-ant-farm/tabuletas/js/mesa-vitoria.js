'use strict';
// ============================================================
//  mesa-vitoria: a mesa conta a sua vitória. Quatro segundos, em cinco tempos:
//   1 tudo cala e a luz baixa · 2 a tabuleta que decidiu se levanta do altar ·
//   3 o ouro sobe por ela, da base ao alto · 4 as oferendas ganhas, uma a uma,
//   passam pelo louro (cada nota mais alta) e pousam nas costas das formigas ·
//   5 «Vitória!», o acorde, a chuva de ouro e o porquê. O último quadro fica
//  parado, composto como um retrato em pé. Um toque salta para o quinto tempo.
//  Tudo é conta de um relógio só (t): por isso o salto não deixa nada no meio.
// ============================================================
(function (T) {
  const M = T._M = T._M || {}, V = (x, y, z) => new THREE.Vector3(x, y, z), k01 = (t, a, b) => T.prende((t - a) / (b - a), 0, 1);
  const sai = k => 1 - Math.pow(1 - k, 3), suave = k => k * k * (3 - 2 * k), mola = k => k >= 1 ? 1 : 1 + 2.2 * Math.pow(k - 1, 3) + 1.2 * Math.pow(k - 1, 2);

  // onde cada coisa fica no retrato, para cada jeito de tela
  const medidas = () => { const L = M.L, H = L.H, W = L.W, u = L.u;
    if (L.modo === 'deitado') return { x: W * .5, y: H * .405, w: H * .40, titulo: H * .02, louro: 58 * u, yl: H * .705, larg: 1.95, fundo: .55 };
    if (L.modo === 'pc') return { x: W / 2, y: H * .40, w: H * .335, titulo: H * .02, louro: 108 * u, yl: H * .675, larg: 1.75, fundo: .62 };
    const w = Math.min(W * .52, H * .29); return { x: W / 2, y: H * .125 + w * .7, w, titulo: H * .024, louro: 84 * u, yl: H * .125 + w * 1.4 + 18 * u, larg: 1.02, fundo: .80 }; };

  // quem decidiu: a da última, se foi minha; senão a que mais me deu; senão a melhor que tenho à mão
  const heroina = () => { const d = M.decidiu && M.decidiu.lado === 0 ? M.decidiu : (M.maior || [])[0]; if (d && d.id) return d.id; if (M.melhor) return M.melhor.id;
    const m = M.mao.map(q => q.id).filter(id => T.CARTAS[id]); return m.sort((a, b) => (T.CARTAS[b].f || 0) - (T.CARTAS[a].f || 0))[0] || M.voce.povo + '.' + Object.keys(T.CARTAS).filter(i => i.startsWith(M.voce.povo + '.'))[0].split('.')[1]; };

  M.contaVitoria = async (p, porque) => {
    const id = heroina(), of = ((M.ganhas && M.ganhas[0]) || []).slice(0, 7), total = (p.gloria || M.glorias)[0], n = of.length, vale = of.map(k => (T.Regra.oferenda(k) || {}).v || 1), soma = vale.reduce((a, b) => a + b, 0) || 1;
    const D = medidas(), a = M.altarV(), calmo = T.Cena.pouco, cada = n ? Math.min(.27, 1.45 / n) : 0, t3 = 2.05, t5 = t3 + (n ? n * cada + .45 : .1); let t = 0, pula = 0, feitos = 0, dito = -1, fim = 0;
    // o que está na mesa sai de cena: as minhas tabuletas descem, as dele sobem
    T.tenta('vitoria.musica', () => T.Som.musica(null, .5)); T.Cena.escurece(.55, .5); T.Cena.brasas(.12); M.olho('vitoria', 1.5);
    for (const q of [...M.mao.map(m => m.p), M.topoSub]) if (q && q.alvo && q.alvo.tela) q.vai({ tela: Object.assign({}, q.alvo.tela, { y: M.L.H + M.L.carta }) }, { seg: .5 });
    if (M.monte3) M.monte3.obj.visible = false; M.raiz.classList.add('venci'); for (const x of M.of) x.g.visible = false; for (const q of M.dela) if (q && q.alvo && q.alvo.tela) q.vai({ tela: Object.assign({}, q.alvo.tela, { y: -120 * M.L.u }) }, { seg: .5 });
    const ouro = !!(M.voce.ouro || {})[id], q = M.nova(id, { ouro }); q.obj.visible = false; if (!ouro) q.t.doura(0); const pronta = Promise.race([q.t.pronta, M.anda(1.4, null, null, true)]); await Promise.race([pronta, M.dorme(.55)]);
    // o louro com o número, ao pé da tabuleta
    const e = document.createElement('div'); e.className = 'mz mz-coroa'; e.innerHTML = M.fig.louro + '<b>0</b>'; const s = e.style; s.width = s.height = D.louro + 'px'; s.left = D.x - D.louro / 2 + 'px'; s.top = D.yl - D.louro / 2 + 'px';
    e.setAttribute('aria-hidden', 'true'); M.raiz.appendChild(e); const num = e.querySelector('b');
    // as oferendas ganhas e as formigas que as esperam, em arco à frente do altar
    const lugares = of.map((k, i) => { const u = n > 1 ? i / (n - 1) * 2 - 1 : 0, x = u * Math.min(D.larg, .26 * n); return V(a.x + x, a.y, a.z + D.fundo - .30 * (x / D.larg) * (x / D.larg)); });
    const y0 = { v: M.L.altar.y }, f = M.efeito('trofeus', { para: a, povo: M.voce.povo, chaves: of, lugares, agora: () => t, quando: i => t3 + i * cada, voo: .46, sai: () => fim, passa: () => M.pontoTela(D.x, D.yl + D.louro * .3, M.aoAltar() * .62) });
    const diz = i => { const v = i >= n - 1 ? total : Math.round(total * vale.slice(0, i + 1).reduce((x, y) => x + y, 0) / soma); num.textContent = v; e.classList.remove('salta'); void e.offsetWidth; e.classList.add('salta'); };
    const quadro = () => {
      const s1 = sai(k01(t, .0, .95)), b = t > .95 ? Math.sin((t - .95) * .9) : 0, c = { x: D.x, y: y0.v + (D.y - y0.v) * s1, w: D.w * (.34 + .66 * s1), rx: -1.15 * (1 - s1) - .03, ry: calmo ? 0 : .10 * b * k01(t, .95, 2.2), rz: 0, duelo: 1 };
      if (q.alvo) { Object.assign(q.alvo.tela, c); Object.assign(q.cur, c); } const g = k01(t, .7, 1.85); if (!ouro) q.t.doura(suave(g)); q.t.brilho(Math.sin(Math.PI * g) * .8 + k01(t, t5, t5 + .3) * .10, '#ffcf6a');
      e.style.opacity = k01(t, t3 - .35, t3 - .1); };
    q.vai({ tela: { x: D.x, y: y0.v, w: D.w * .3, rx: -1.15, ry: 0, rz: 0, duelo: 1 } }, { ja: 1 }); quadro(); M.som('luz-escapa', { vol: .8 }); M.efeito('levanta', { para: a, povo: M.voce.povo, tabuletas: [q.t] });
    const apressa = M.apressa; M.apressa = () => { if (t < t5) { pula = 1; } else if (t > t5 + .7) fim = fim || t; };
    let grande = 0; const passo = dt => { const antes = t; t = pula && t < t5 ? t5 : t + dt; const salto = pula === 1; pula = pula ? 2 : 0;
      while (feitos < n && t >= t3 + feitos * cada + .46) { if (!salto) M.som(feitos === n - 1 ? 'gloria-fim' : 'gloria', { nota: feitos }); feitos++; if (!salto || feitos === n) diz(feitos - 1); }
      if (!n && t >= t3 && dito < 0) { dito = 0; diz(0); }
      if (antes < t5 && t >= t5 && !grande) { grande = 1; quinto(); } quadro(); };
    const quinto = () => { num.textContent = total; T.Cena.escurece(.12, .7); T.Cena.brasas(.45); M.som('vitoria', { povo: M.voce.povo }); T.tenta('mesa.musica', () => T.Som.musica('vitoria', .6)); T.Cena.treme(.3, .4);
      M.efeito('vitoria', { para: a, povo: M.voce.povo, forca: p.vale, retrato: q.t }); M.raiz.style.setProperty('--ytitulo', D.titulo + 'px'); M.grande('Vitória!', porque, 'vitoria retrato', 0); };
    const para = M.sempre(passo), vez = M.vez;
    // (o velocímetro da mesa volta ao passo dela: aqui o toque salta, não apressa)
    M.acalma(); await new Promise(ok => { const f = M.sempre(() => { if (vez !== M.vez) { f(); ok(); return; } if (!fim && t > t5 + 3.6) fim = t; if (fim && t > fim + .75) { f(); ok(); } }); });
    M.raiz.classList.remove('venci'); M.reage('perdeuPartida', 1);   // (a fala dele, só depois do retrato)
    M.apressa = apressa; if (vez !== M.vez) { para(); e.remove(); } else { M.semGrande(); M.anda(1.2, k => { e.style.opacity = 1 - k; }).then(() => { para(); e.remove(); }); }
  };
})(window.T = window.T || {});
