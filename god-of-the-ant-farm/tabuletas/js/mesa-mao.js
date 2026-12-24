'use strict';
// ============================================================
//  mesa-mao: a mão em leque, o braseiro das chamas e tudo o que o dedo, o mouse
//  e as teclas fazem com eles. A conta do toque é a do leque, em pixels (nunca um
//  raio na cena): a tabuleta que se vê debaixo do dedo é a que ele pega.
//  Um dedo por vez manda; o segundo não faz nada até o primeiro sair.
// ============================================================
(function (T) {
  const M = T._M = T._M || {}; const esc = T.esc;
  M.mao = []; M.sel = null; M.acesa = false; M.dedo = null; M.sobre = -1; M.fase = 'fora'; M.teclado = false;

  // ------------------------------ o leque ------------------------------
  // (enquanto se batem, a mão desce um pouco: o meio é delas)
  const lugarNoLeque = (i, n, o) => {
    const L = M.L.mao, w = L.w, meio = (n - 1) / 2, d = i - meio; const passo = n > 1 ? Math.min(w * .9, (L.larg - w) / (n - 1)) : 0; const a = Math.min(.075, .30 / Math.max(3, n));
    let x = L.x + d * passo, y = L.y + (M.baixa ? w * (M.L.modo === 'pe' ? .55 : .3) : 0) + d * d * w * .020 * Math.min(1, 5 / n); const s = o && o.sobre;
    if (s != null && s >= 0 && s !== i && passo < w * .86) x += Math.sign(i - s) * w * .10 / Math.abs(i - s);
    return { x, y, w, rz: -d * a, rx: -.10, ry: 0, prof: M.PROF - i * .014 };
  };
  M.arruma = (o) => {
    o = o || {}; const n = M.mao.length; M.mao.forEach((m, i) => {
      if (m === (M.dedo && M.dedo.arrasta && M.dedo.m)) return; let a;
      if (m === M.sel && M.fase === 'escolha') { const s = M.L.sel; a = { x: s.x, y: s.y, w: s.w, rz: 0, rx: 0, ry: 0, prof: M.PROF - .30 }; }
      else { a = lugarNoLeque(i, n, { sobre: M.sobre }); if (i === M.sobre && M.fase !== 'mostra' && M.fase !== 'fora') {
          a.y -= a.w * (M.L.modo === 'pe' ? .30 : .36) + (M.L.mao.sobe || 0); a.w *= 1.16; a.rz *= .3; a.prof -= .16; a.rx = 0; } if (m.marcada) { a.y -= a.w * .28; } }
      // o molde da mão: grande e à esquerda (a escolhida e a que se levanta mostram a cara inteira); e quem ainda não tem a pintura espera de costas
      const t = m.p.t, viz = i + 1 < n ? (lugarNoLeque(i + 1, n, {}).x - lugarNoLeque(i, n, {}).x) / M.L.carta : 1;
      if (t.mao) t.mao(m !== M.sel && i !== M.sobre && (M.L.modo !== 'pc' || viz < .85), viz * 1000, M.L.carta); if (t.temCara === false) { a.ry = Math.PI; t.aoTerCara = () => { if (m.p.vive && M.mao.includes(m)) M.arruma(); }; }
      m.p.mola = m === M.sel ? 11 : 15; m.p.vai({ tela: a }, { seg: o.seg && (!o.so || o.so === m) ? o.seg : 0, arco: o.arco || 0, ja: o.ja });
    });
    M.L.leito = null;
  };
  // o fio roxo no alto da que tem história com uma do outro: a mesa só diz que há; qual é, descobre-se jogando
  M.poeFios = () => { for (const m of M.mao) { const ha = !!(M.fios && M.fios[m.id]); if (ha === !!m.fio) continue; if (!ha) { m.fio.remove(); m.fio = null; continue; } m.fio = document.createElement('div'); m.fio.className = 'mz mz-fio'; m.fio.setAttribute('aria-hidden', 'true'); M.el.fios.appendChild(m.fio); m.fioT = ''; } };
  M.fiosSeguem = () => { M.mao.forEach((m, i) => { const e = m.fio, c = m.p.cur; if (!e || !c || c.x == null) return; const viz = M.mao[i + 1], alta = m === M.sel || i === M.sobre, w = c.w * (alta || !viz || !viz.p.cur || viz === M.sel ? 1 : T.prende((viz.p.cur.x - c.x) / c.w, .2, 1));
      const s = Math.sin(-c.rz), k = Math.cos(c.rz), u = -c.w * .5, v = -c.w * .7, t = Math.abs(c.ry || 0) > .6 || M.olhando ? 'scale(0)' : `translate(${(c.x + u * k - v * s).toFixed(1)}px,${(c.y + u * s + v * k).toFixed(1)}px) rotate(${(-c.rz).toFixed(3)}rad)`; if (t === m.fioT && Math.abs(w - m.fioW) < .5) return; m.fioT = t; m.fioW = w; e.style.transform = t; e.style.width = w.toFixed(1) + 'px'; }); };
  // a que está debaixo do ponto (a de cima primeiro); folga: quantos pixels em volta ainda valem
  M.debaixo = (x, y) => {
    const n = M.mao.length; if (M.sel && M.fase === 'escolha') { const s = M.L.sel; if (Math.abs(x - s.x) < s.w * .54 && Math.abs(y - s.y) < s.w * .76) return M.mao.indexOf(M.sel); }
    for (let i = n - 1; i >= 0; i--) {
      if (M.mao[i] === M.sel && M.fase === 'escolha') continue; const a = lugarNoLeque(i, n, {}), c = Math.cos(a.rz), s = Math.sin(a.rz), dx = x - a.x, dy = y - a.y;
      const u = dx * c - dy * s, v = dx * s + dy * c, cima = i === M.sobre ? a.w * .6 + (M.L.mao.sobe || 0) : M.mao[i].marcada ? a.w * .28 : 10;
      if (Math.abs(u) <= a.w * .52 && v > -a.w * .7 - cima && v < a.w * .9) return i;
    } return -1;
  };
  M.naMao = id => M.mao.find(m => m.id === id);
  M.poeNaMao = (id, peca, ouro) => { const m = { id, p: peca, ouro }; peca.id = id; M.mao.push(m); M.dizMao(); return m; };
  M.tiraDaMao = m => { if (m.fio) { m.fio.remove(); m.fio = null; } const i = M.mao.indexOf(m); if (i >= 0) M.mao.splice(i, 1); if (m.p.t.mao) m.p.t.mao(0); if (M.sel === m) { M.sel = null; M.acesa = false; } M.dizMao(); };
  // a mão também em palavras, para quem ouve a tela
  M.dizMao = () => { if (!M.el.mao) return; T.tenta('mesa.fios', M.poeFios); M.el.mao.innerHTML = M.mao.map((m, i) => { const c = T.CARTAS[m.id]; return c ? `<button role="listitem" ` +
    `tabindex="${M.fase === 'escolha' ? 0 : -1}" data-m="${i}">${esc(c.nome)}, força ${M.forcaDe(m)}</button>` : ''; }).join(''); };
  M.forcaDe = m => { const c = T.CARTAS[m.id] || {}; return (c.f || 0) + (m.ouro ? 1 : 0); };

  // ------------------------------ pegar e largar ------------------------------
  M.escolheSel = (m, o) => {
    if (M.fase !== 'escolha') return; if (m && M.armado && M.armado.alvo === m.id) return o && o.passou ? M.nega('Esta vai ao fogo. Toque nela para tirá-la de lá', m) : M.apertaMilagre(); const antes = M.sel; if (antes === m) return; if (antes && M.acesa) { M.poeFogo(antes, 0); } M.sel = m || null; M.acesa = false; if (m) M.frase('');
    M.sobre = -1; M.som(m ? 'pega' : 'larga', { de: m ? m.p.px().x / M.L.W * 2 - 1 : 0 }); M.arruma(); M.dizPainel(); M.dizMao(); T.diz('mesa.sel', m && m.id);
    if (o && o.teclado) M.teclado = true;
  };
  M.podeAcender = m => { const c = T.CARTAS[m.id]; if (!c || !c.ac) return 'Esta tabuleta não tem o que acender';
    const r = T.tenta('mesa.pode', () => T.Regra.pode(M.s, 0, M.jogada(m, true))); return r === true || r == null ? true : r; };
  M.jogada = (m, acesa) => { const j = { id: m.id, acesa: !!acesa }; if (M.armado) { j.milagre = true; if (M.armado.alvo) j.alvo = M.armado.alvo; } return j; };
  // acende (ou apaga) a que está na mão: as chamas saem do braseiro para a borda dela
  M.poeFogo = (m, k) => { m.acesa = k; if (!m.p.apagaFogo && k) {
      m.p.apagaFogo = T.tenta('mesa.fogo', () => T.Efeitos.poe('chama', m.p.obj, { povo: (T.CARTAS[m.id] || {}).povo, tabuleta: m.p.t })) || (() => { });
      } if (m.p.apagaFogo && !k) { T.tenta('mesa.fogo', m.p.apagaFogo); m.p.apagaFogo = null; } M.anda(.35, q => m.p.t.acende && m.p.t.acende(k ? q : 1 - q), M.curva.sai, true); };
  M.acende = (m, quer) => {
    if (!m || M.fase !== 'escolha') return false; const vai = quer == null ? !m.acesa : quer; if (!!m.acesa === !!vai) return true;
    if (vai) { const r = M.podeAcender(m); if (r !== true) { M.nega(r, m); return false; } if (M.sel && M.sel !== m && M.sel.acesa) M.poeFogo(M.sel, 0); }
    M.poeFogo(m, vai ? 1 : 0); M.acesa = vai; const custo = M.custo(m); M.som(vai ? 'acende' : 'apaga'); M.reserva = vai ? custo : 0; if (vai) M.voaChama(custo, m);
    M.dizPainel(); T.diz('mesa.acende', { id: m.id, acesa: vai }); return true;
  };
  M.custo = m => { const c = T.CARTAS[m.id]; if (!c || !c.ac) return 0; const r = M.s && T.Regra.custo ? T.tenta('mesa.custo', () => T.Regra.custo(M.s, 0, m.id)) : null;
    return r == null ? c.ac.c : r; };
  // «não pode» nunca é mudo: balança e diz por quê
  M.nega = (porque, m) => { M.som('nega'); M.aviso(porque);
    if (m) { const a = m.p; const t0 = M.t; a.extra = c => ({ x: c.x + Math.sin((M.t - t0) * 46) * 7 * M.L.u * Math.max(0, 1 - (M.t - t0) / .4) });
      M.anda(.42, null, null, true).then(() => { a.extra = null; }); } };
  let avisoVez = 0; M.aviso = (txt, seg) => { const e = M.el.convite; if (!e) return; e.innerHTML = `<span class="aviso">${esc(txt)}</span>`;
    e.classList.add('viva', 'nao'); const v = ++avisoVez; M.anda(seg || 2.6, null, null, true).then(() => { if (v === avisoVez) { e.classList.remove('nao'); M.convida(); } }); };
  // o que se espera de você agora
  M.convida = txt => { const e = M.el.convite; if (!e || e.classList.contains('nao')) return; if (txt !== undefined) M.convite = txt;
    const v = M.convite && !M.sel && M.fase !== 'mostra'; const ja = v && M.fase === 'escolha' && M.decidida && M.decidida(); e.innerHTML = ja ? '<button class="mz-verfim">Ver o fim</button>' : v ? `<span>${esc(M.convite)}</span>` : ''; e.classList.toggle('viva', !!v); };

  // o painel da que está escolhida: o que ela faz aqui e agora, e os dois botões
  M.dizPainel = () => {
    const e = M.el.painel, m = M.sel; const v = m && M.fase === 'escolha' && !(M.dedo && M.dedo.arrasta); e.classList.toggle('viva', !!v);
    M.raiz.classList.toggle('com-sel', !!v); M.convida(); if (!v) return;
    const c = T.CARTAS[m.id], ac = c.ac, custo = M.custo(m), pode = ac ? M.podeAcender(m) : false; const tenho = M.chamas[0];
    // o que a chama muda, no botão; e as cinco chaminhas, com as que se vão piscando
    const ch = ac ? M.comAChama(m) : null, muda = ch && ch.f !== ch.sem, dado = custo === 0;
    const cinco = ac ? `<span class="mz-cinco" aria-hidden="true">${[0, 1, 2, 3, 4].map(i => `<i class="${i < tenho ? (i >= tenho - custo && (m.acesa || pode === true) ? 'vai' : 'tem') : ''}">${M.fig.chama}</i>`).join('')}</span>` : '';
    e.innerHTML = (M.L.modo === 'pe' ? '' : `<h3>${esc(c.nome)}</h3>`) + `<p class="aqui">${M.aqui(m)}</p>${cinco}<div class="mz-botoes"><button class="botao ouro ` +
      `mz-joga">Jogar</button>` + (ac ? `<button class="botao menor mz-acende ${m.acesa ? 'acesa' : ''} ${pode !== true && !m.acesa ? 'apagado' : ''} ${pode === true && !m.acesa && dado ? 'dado' : ''} ${pode === true && !m.acesa && ch && ch.vira ? 'vira' : ''}" ` +
        `aria-pressed="${!!m.acesa}" aria-label="${m.acesa ? 'Apagar' : 'Acender por ' + custo + ' chamas; você tem ' + tenho}"><span>${m.acesa ? 'Apagar' : dado ? 'Acender de graça' : 'Acender'}${dado && !m.acesa ? '' : ` <span class="custo">${M.fig.chama}${custo}</span>`}${muda ? `<small>${m.acesa ? 'sem ela, força ' + ch.sem : 'força ' + ch.f}</small>` : ''}</span></button>` : '') + '</div>';
    if (M.L.modo === 'pe') {   // o que está no altar sobe até o painel não o cobrir: a oferenda pesa na escolha
      const a = M.el.altar, sobra = a.offsetTop + a.offsetHeight - (M.L.painel.pe - e.offsetHeight) + 4; a.style.setProperty('--sobe', -T.prende(sobra, 14, 74) + 'px'); }
  };
  M.aqui = m => { const t = T.tenta('mesa.aqui', () => M.textoAqui(m.id, !!m.acesa, m.ouro)); return t || ''; };

  // ------------------------------ jogar ------------------------------
  M.joga = (m) => {
    if (M.fase !== 'escolha' || !m || M.jogando) return false; const j = M.jogada(m, m.acesa); const r = T.tenta('mesa.pode', () => T.Regra.pode(M.s, 0, j));
    if (r !== true) { M.nega(r || 'Agora não dá', m); M.volta(m); return false; }
    const q = M.limite && M.limite(j); if (q && q !== true) { M.nega(q, m); M.volta(m); return false; }
    M.jogando = 1; if (M.el.fogoAlvo) { M.el.fogoAlvo.remove(); M.el.fogoAlvo = null; } const f = M.aoJogar; M.aoJogar = null; M.fase = 'mostra'; M.el.painel.classList.remove('viva'); M.raiz.classList.remove('com-sel'); if (f) f({ j, m }); return true;
  };
  M.volta = m => { M.arruma(); M.dizPainel(); };

  // ------------------------------ o dedo ------------------------------
  const pos = ev => ({ x: ev.clientX - M.L.x0, y: ev.clientY - M.L.y0 });
  const noBraseiro = p => { const b = M.L.braseiro; return Math.abs(p.x - b.x) < b.w * .72 && Math.abs(p.y - b.y) < b.w * .8; };
  const noAltar = p => p.y < M.L.mao.y - M.L.carta * (M.L.modo === 'pe' ? 1.15 : 1.05) && !noBraseiro(p) && Math.abs(p.x - M.L.altar.x) < M.L.W * .46;
  M.baixou = ev => {
    if (M.dedo || (ev.pointerType === 'mouse' && ev.button !== 0)) return; if (ev.target.closest('button, .mz-pergunta, .mz-olha, .mz-painel')) return; const p = pos(ev); M.teclado = false;
    if (M.olhando) { M.dedo = { id: ev.pointerId, olha: 1, x0: p.x, y0: p.y, x: p.x, y: p.y, t: M.t, ry: M.olhando.ry, rx: M.olhando.rx }; prende(ev); return; }
    if (M.perguntando) return;
    if (M.fase === 'mostra' || M.fase === 'fora') { M.apressa(); const i = M.debaixo(p.x, p.y);
      if (i >= 0 && M.mao[i]) { M.dedo = { id: ev.pointerId, m: M.mao[i], i, x0: p.x, y0: p.y, x: p.x, y: p.y, t: M.t, soolha: 1 }; prende(ev); } return; }
    const i = M.debaixo(p.x, p.y); if (i < 0) { if (M.sel && M.fase === 'escolha' && p.y < M.L.mao.y - M.L.carta) M.escolheSel(null); return; }
    ev.preventDefault(); M.dedo = { id: ev.pointerId, m: M.mao[i], i, x0: p.x, y0: p.y, x: p.x, y: p.y, vx: 0, vy: 0, t: M.t, eraSel: M.mao[i] === M.sel }; prende(ev);
    if (!M.dedo.eraSel) { M.sobre = i; M.arruma(); M.som('passa', { de: p.x / M.L.W * 2 - 1, vol: .6 }); }
  };
  const prende = ev => { try { M.raiz.setPointerCapture(ev.pointerId); } catch (_) { } };
  M.moveu = ev => {
    const p = pos(ev), d = M.dedo; if (!d) { if (ev.pointerType === 'mouse') M.passa(p, ev); return; } if (d.id !== ev.pointerId) return;
    const dx = p.x - d.x0, dy = p.y - d.y0; d.vx = p.x - d.x; d.vy = p.y - d.y; d.x = p.x; d.y = p.y; const longe = Math.hypot(dx, dy);
    if (d.olha) { M.olhando.ry = T.prende(d.ry + dx / M.L.olha.w * 2.4, -9, 9); M.olhando.rx = T.prende(d.rx + dy / M.L.olha.w * 1.1, -.7, .7); return;
      } if (longe > 9) d.andou = 1; if (d.soolha || M.fase === 'troca' || M.fase === 'alvo') return;
    if (d.arrasta) { const b = noBraseiro(p); if (b && !d.fogo) { d.fogo = 1; M.acende(d.m); M.raiz.classList.remove('no-braseiro'); } else if (!b && d.fogo) d.fogo = 0;
      const a = noAltar(p); if (a !== d.altar) { d.altar = a; M.raiz.classList.toggle('no-altar', a); T.tenta('mesa.brasas', () => T.Cena.brasas(a ? 1 : M.brasas || .4));
        if (a) M.som('altar', { vol: .5 }); } leva(d); return; }
    if (dy < -24 * M.L.u && Math.abs(dy) > Math.abs(dx) * .75 || d.eraSel && longe > 12) { pega(d); return; }
    if (!d.eraSel && d.andou) { const i = M.debaixo(p.x, Math.max(p.y, M.L.mao.y - M.L.carta * .5));
      if (i >= 0 && i !== d.i && M.mao[i] !== M.sel) { d.i = i; d.m = M.mao[i]; d.t = M.t; M.sobre = i; M.arruma(); M.som('passa', { de: p.x / M.L.W * 2 - 1, vol: .5 }); } }
  };
  const pega = d => { if (M.armado && M.armado.alvo === d.m.id) { d.soolha = 1; return M.nega('Esta vai ao fogo. Toque nela para tirá-la de lá', d.m); } d.arrasta = 1; if (M.sel !== d.m) { if (M.sel && M.sel.acesa) M.poeFogo(M.sel, 0); M.sel = d.m; M.acesa = !!d.m.acesa; } M.sobre = -1;
    M.som('pega', { de: d.x / M.L.W * 2 - 1 }); M.raiz.classList.add('arrasta'); M.dizPainel(); M.arruma(); leva(d); T.diz('mesa.pega', d.m.id); };
  // a que vai no dedo: um pouco acima dele (para se ver), inclinada para onde ele corre
  const leva = d => { const L = M.L, w = L.modo === 'pe' ? L.carta * 1.32 : L.carta * 1.12; const toque = L.modo !== 'pc'; d.m.p.mola = 24;
    d.m.p.vai({ tela: { x: d.x, y: d.y - (toque ? w * .42 : 0), w, ry: T.prende(d.vx * .035, -.55, .55), rx: T.prende(d.vy * .03, -.5, .5),
          rz: T.prende(-d.vx * .012, -.22, .22), prof: M.PROF - .5 } }); linhaDoDedo(d); };
  const linhaDoDedo = d => { const e = M.el.acao, t = d.altar ? 'Solte para jogar' : d.m.acesa ? 'Acesa. Leve ao altar' : M.podeAcender(d.m) === true ?
    'Ao altar para jogar, pelo braseiro para acender' : 'Leve ao altar para jogar'; const h = `<p>${M.aqui(d.m)}</p><small>${t}</small>`;
    if (d.dito !== h) { d.dito = h; e.innerHTML = h; } e.classList.add('viva'); desvia(d, e); };
  // a linha nunca fica por cima da que vai no dedo: em pé, foge para a direita quando ela vai ao braseiro; e se ainda assim se cruzam, a linha some
  const desvia = (d, e) => { const L = M.L, t = d.m.p.alvo && d.m.p.alvo.tela; if (!t) return; const u = L.u, meia = t.w * .5 + 8 * u, s = e.style; if (!d.linha || d.linha[2] !== L) d.linha = [parseFloat(s.left), parseFloat(s.width), L];
    let [a, w] = d.linha, b = a + w; const alto = t.w * .74, cruza = () => { const topo = e.offsetTop; return t.y + alto > topo && t.y - alto < topo + e.offsetHeight; };
    if (L.modo === 'pe') { a = Math.max(a, 56 * u); if (t.x < L.braseiro.x + 40 * u && cruza()) { a = Math.max(a, t.x + meia); b = L.W - 8 * u; } } s.left = a.toFixed(0) + 'px'; s.width = (b - a).toFixed(0) + 'px';
    e.classList.toggle('tapa', t.x + meia > a + 2 && t.x - meia < b && cruza()); };
  const semDesvio = d => { const e = M.el.acao; e.classList.remove('tapa'); if (d.linha && d.linha[2] === M.L) { e.style.left = d.linha[0] + 'px'; e.style.width = d.linha[1] + 'px'; } };
  // (na troca, a linha é a pergunta: fica)
  M.calaLinha = () => { if (M.fase !== 'troca') M.el.acao.classList.remove('viva'); };
  M.soltou = (ev, cancela) => {
    const d = M.dedo; if (!d || d.id !== ev.pointerId) return; M.dedo = null; const p = pos(ev);
    try { M.raiz.releasePointerCapture(ev.pointerId); } catch (_) { } M.raiz.classList.remove('arrasta', 'no-altar'); M.calaLinha(); semDesvio(d);
    T.tenta('mesa.brasas', () => T.Cena.brasas(M.brasas || .4));
    if (d.olha) { if (!cancela && Math.hypot(p.x - d.x0, p.y - d.y0) < 9) {
        const o = M.L.olha; if (Math.abs(p.x - o.x) > o.w * .55 || Math.abs(p.y - o.y) > o.w * .75) M.fechaOlha(); } return; }
    if (d.soolha) { if (!cancela && !d.andou && M.t - d.t > .4) M.olhaPerto(d.m.id, d.m); return; } M.sobre = -1;
    if (cancela) { M.volta(d.m); return; }
    if (d.arrasta) { if (noAltar(p)) { M.joga(d.m); } else { M.som('larga'); M.volta(d.m); } return; }
    if (d.olhou) return; if (M.fase === 'troca') { M.marca(d.m); M.arruma(); return; } if (M.fase === 'alvo') { M.arruma(); if (M.aoAlvo) M.aoAlvo(d.m); return; }
    if (d.eraSel) { if (!d.andou) M.olhaPerto(d.m.id, d.m); else M.volta(d.m); return; } M.escolheSel(d.m, { passou: d.andou });
  };
  // o dedo parado em cima de uma: ela vem à cara
  M.sempreMao = () => { const d = M.dedo; if (d && !d.olha && !d.arrasta && !d.andou && d.m && !d.olhou && M.t - d.t > .42) {
      d.olhou = 1; M.sobre = -1; M.olhaPerto(d.m.id, d.m); M.dedo = null; } };
  // o mouse que passa por cima
  M.passa = (p, ev) => { if (M.fase === 'mostra' || M.fase === 'fora' || M.perguntando || M.olhando) { if (M.sobre >= 0) { M.sobre = -1; M.arruma(); } return;
      } const fora = ev.target.closest && ev.target.closest('button, .mz-painel'); const i = fora ? -1 : M.debaixo(p.x, p.y);
      const j = i >= 0 && M.mao[i] === M.sel ? -1 : i;
      if (j !== M.sobre) { M.sobre = j; M.arruma(); if (j >= 0) { M.som('passa', { de: p.x / M.L.W * 2 - 1, vol: .4 }); dica(j); } else M.calaLinha();
        } M.raiz.style.cursor = i >= 0 ? 'grab' : ''; };
  const dica = i => { const m = M.mao[i]; if (M.L.modo !== 'pc' || M.fase !== 'escolha') return;
    M.el.acao.innerHTML = `<p><b>${esc(T.CARTAS[m.id].nome)}</b> · ${M.aqui(m)}</p>`; M.el.acao.classList.add('viva'); };

  // ------------------------------ as teclas ------------------------------
  M.tecla = ev => {
    if (ev.ctrlKey || ev.metaKey || ev.altKey) return; if (!M.raiz || !M.vivo || document.querySelector('#telas .tela.viva, #telas [data-modal]')) return;
    const k = ev.key.length === 1 ? ev.key.toLowerCase() : ev.key; const noBotao = document.activeElement && document.activeElement.matches && document.activeElement.matches('#mesa button');
    const feito = () => { ev.preventDefault(); M.teclado = true; };
    if (k === 'Escape') { feito(); if (M.olhando) return M.fechaOlha(); if (M.perguntando) { if ('fecha' in M.perguntando) M.fechaPergunta(M.perguntando.fecha); return;
        } if (M.cancelaAlvo) return M.cancelaAlvo(); if (M.sel) return M.escolheSel(null); return M.pausa(); }
    if (M.perguntando) return; if (M.olhando) { if (k === ' ' || k === 'Enter') { feito(); M.fechaOlha(); } return; }
    if (M.fase === 'mostra' || M.fase === 'fora') { if (k === ' ' || k === 'Enter') { feito(); M.apressa(); } return; }
    if (/^[1-9]$/.test(k)) { const m = M.mao[+k - 1]; if (!m) return; feito(); if (M.fase === 'troca') { M.marca(m); M.arruma(); return; } if (M.fase === 'alvo') {
        if (M.aoAlvo) M.aoAlvo(m); return; } if (M.sel === m) M.olhaPerto(m.id, m); else M.escolheSel(m, { teclado: 1 }); return; }
    if (k === 'ArrowLeft' || k === 'ArrowRight') { if (M.fase !== 'escolha' || !M.mao.length) return; feito();
      const i = M.sel ? M.mao.indexOf(M.sel) : (k === 'ArrowRight' ? -1 : 0);
      const passo = k === 'ArrowRight' ? 1 : -1, n = M.mao.length; let j = (i + passo + n) % n; if (M.armado && M.mao[j].id === M.armado.alvo) j = (j + passo + n) % n;
      M.escolheSel(M.mao[j], { teclado: 1 }); return; }
    if (k === ' ' || k === 'Enter') { if (k === 'Enter' && noBotao) return; if (M.fase === 'troca') { feito(); return M.prontoTroca && M.prontoTroca(); } if (M.sel) {
        feito(); M.joga(M.sel); } return; }
    if (k === 'f' && M.sel) { feito(); M.acende(M.sel); return; } if (k === 'm') { feito(); M.apertaMilagre(); return; } if (k === 'd') {
      feito(); M.apertaNo(); } if (k === 'o' && M.sel) { feito(); M.olhaPerto(M.sel.id, M.sel); }
  };

  // ------------------------------ o braseiro ------------------------------
  const VS = 'attribute float quem;\nattribute vec2 canto;\nuniform float uT;\nuniform float uN[6];\nvarying vec2 vU;\nvarying float vQ;\nvarying float vK;\nvoid main() {\n ' +
    ' int q = int(quem + .5);\n  float k = uN[q];\n  vU = canto;\n  vQ = quem;\n  vK = k;\n' +
    '  float a = quem * 2.4 + .6;\n  float r = q == 5 ? 0. : .19;\n  vec3 p = vec3(cos(a) * r * 1.25, .16 - abs(sin(a)) * .02, sin(a) * r * .7);\n  float h = (.62 + .10 * ' +
      'sin(quem * 5.1)) * k;\n  float s = sin(uT * 5.3 + quem * 2.1 + canto.y * 2.6) * .045 * canto.y;\n' +
    '  p.x += (canto.x - .5) * .34 * (.5 + .5 * k) + s;\n  p.y += canto.y * h;\n  gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.);\n}\n';
  const FS = 'uniform float uT;\nvarying vec2 vU;\nvarying float vQ;\nvarying float vK;\nfloat h2(vec2 p) {\n  return fract(sin(dot(p, vec2(41.3, 289.1))) * ' +
    '43758.5);\n}\nfloat rd(vec2 p) {\n  vec2 i = floor(p), f = fract(p);\n  f = f * f * (3. - 2. * f);\n  return mix(mix(h2(i), h2(i + vec2(1., 0.)), f.x), mix(h2(i + ' +
      'vec2(0., 1.)), h2(i + vec2(1., 1.)), f.x), f.y);\n}\n' +
    'void main() {\n  if (vK < .02) discard;\n  vec2 u = vU;\n  float n = rd(vec2(u.x * 3. + vQ * 7., u.y * 3.2 - uT * 2.6)) * .6 + rd(vec2(u.x * 7. + vQ * 3., u.y * 7. - ' +
      'uT * 4.4)) * .4;\n  float x = (u.x - .5) * 2. + (n - .5) * .75 * u.y;\n' +
    '  float larg = .78 * pow(max(0., 1. - u.y), .62) * smoothstep(-.06, .20, u.y);\n  float d = larg - abs(x);\n  float a = smoothstep(0., .34, d);\n  float q = clamp(d * ' +
      '1.7 + (1. - u.y) * .55 - .18 + (n - .5) * .3, 0., 1.);\n' +
    '  vec3 c = mix(vec3(.85, .13, .02), vec3(1., .46, .07), smoothstep(0., .45, q));\n  c = mix(c, vec3(1., .85, .42), smoothstep(.45, .95, q));\n  gl_FragColor = vec4(c * ' +
      '(1. + q * .9) * a, a * .55);\n  #include <colorspace_fragment>\n}\n';
  M.montaBraseiro = () => {
    const g = new THREE.Group(); const perfil = [[.0, .0], [.17, .0], [.19, .025], [.08, .055], [.07, .09], [.20, .12], [.34, .20], [.385, .285], [.41, .29], [.40, .31],
      [.36, .30], [.30, .22], [.0, .17]].map(p => new THREE.Vector2(p[0], p[1]));
    const bronze = new THREE.MeshStandardMaterial({ color: 0x9a6431, metalness: .82, roughness: .38, emissive: 0x3a1604, emissiveIntensity: .6 });
    const bacia = new THREE.Mesh(new THREE.LatheGeometry(perfil, 36), bronze); g.add(bacia);
    const brasa = new THREE.Mesh(new THREE.CircleGeometry(.33, 28), new THREE.MeshBasicMaterial({ color: 0x5a1503 })); brasa.rotation.x = -Math.PI / 2; brasa.position.y = .235; g.add(brasa);
    const n = 6, geo = new THREE.BufferGeometry(), c = [], q = [], ix = [], pp = []; const ordem = [1, 3, 5, 0, 2, 4];
    ordem.forEach((f, i) => { for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { c.push(a, b); q.push(f); pp.push(0, 0, 0);
          } ix.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3); });
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pp, 3)); geo.setAttribute('canto', new THREE.Float32BufferAttribute(c, 2));
    geo.setAttribute('quem', new THREE.Float32BufferAttribute(q, 1)); geo.setIndex(ix);
    const u = { uT: { value: 0 }, uN: { value: [0, 0, 0, 0, 0, 0] } };
    const mat = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, blending: THREE.CustomBlending,
        blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, side: THREE.DoubleSide });
    const f = new THREE.Mesh(geo, mat); f.frustumCulled = false; f.renderOrder = 6; f.position.y = .06; g.add(f); g.traverse(m => { m.castShadow = false; });
    const pose = { p: new THREE.Vector3(), q: new THREE.Quaternion(), s: 1 }, alvo = [0, 0, 0, 0, 0, 0]; let sopro = 0; T.Cena.camera.add(g);
    M.braseiro = { g, u, sopra: () => { sopro = 1; } };
    // a luz de quem segura as tabuletas: vai com o olho e só chega ao que está perto dele
    const luz = new THREE.PointLight(0xffe2ba, 5.2, 3.4, 1.5); luz.position.set(.15, .35, -.75); g.userData.luz = luz; T.Cena.camera.add(luz);
    M.sempre((dt, t) => { const b = M.L.braseiro; luz.intensity += ((M.olhando ? .55 : 4.4) - luz.intensity) * Math.min(1, dt * 9); u.uT.value = t;
        sopro = Math.max(0, sopro - dt * 1.6); const tem = Math.max(0, M.chamas[0] - (M.reserva || 0));
        for (let i = 0; i < 6; i++) { const q = i < tem ? 1 : 0; alvo[i] = q;
          u.uN.value[i] += (q * (1 + sopro * .6 + .06 * Math.sin(t * 7 + i * 2)) - u.uN.value[i]) * Math.min(1, dt * 7);
          } brasa.material.color.setRGB(.10 + .13 * tem + sopro * .3, .02 + .024 * tem, .005);
          M.naTela({ x: b.x, y: b.y + b.w * .36, w: b.w * 1.18, rx: .42, prof: M.PROF + .25 }, pose); g.position.copy(pose.p); g.quaternion.copy(pose.q); g.scale.setScalar(pose.s); });
  };
  // as chamas que se gastam saem do braseiro e entram na borda da tabuleta
  M.voaChama = (n, m) => { const b = M.L.braseiro; const de = M.pontoTela(b.x, b.y, M.PROF);
    for (let i = 0; i < Math.max(1, n); i++) {
      T.tenta('mesa.voa', () => T.Efeitos.toca('acende', { de, para: m.p.pose.p.clone(), forca: n, povo: (T.CARTAS[m.id] || {}).povo, tabuletas: [m.p.t] })); break; } };

  // ------------------------------ os ouvidos ------------------------------
  M.ouveDedo = () => {
    const R = M.raiz, on = (a, f, o) => { const g = ev => T.tenta('mesa.' + a, () => f(ev)); (o && o.em || R).addEventListener(a, g, o);
      M.desfaz.push(() => (o && o.em || R).removeEventListener(a, g, o)); };
    on('pointerdown', M.baixou, { passive: false }); on('pointermove', M.moveu); on('pointerup', ev => M.soltou(ev, false)); on('pointercancel', ev => M.soltou(ev, true));
    on('lostpointercapture', ev => { if (M.dedo && M.dedo.id === ev.pointerId) M.soltou(ev, true); }); on('contextmenu', ev => ev.preventDefault());
    on('touchmove', ev => { if (!ev.target.closest('.mz-olha, .mz-folha')) ev.preventDefault(); }, { passive: false }); on('keydown', M.tecla, { em: window });
    on('blur', () => { if (M.dedo) { M.soltou({ pointerId: M.dedo.id, clientX: 0, clientY: 0 }, true); } }, { em: window });
    // (um toque que abriu um painel não aperta o botão que nasceu debaixo do dedo: o botão tem de ser o mesmo onde o dedo desceu)
    let onde = ''; const nome = b => b ? b.className.split(' ').filter(c => /^mz-/.test(c)).join() + (b.dataset.i || '') + (b.dataset.m || '') : '';
    on('pointerdown', ev => { onde = nome(ev.target.closest('button')); }, { capture: true });
    on('click', ev => { const b = ev.target.closest('button'); if (!b || !R.contains(b) || ev.detail && nome(b) !== onde) return; M.aperta(b, ev); });
  };
  // quem batia na tela para apressar o espetáculo não queria a folha da oferenda: o altar só responde com a vez já começada
  // (e o segundo toque em «Jogar» caía no milagre, que aparece debaixo do dedo)
  const espetaculo = () => M.fase === 'mostra' || M.fase === 'fora';
  M.apressado = () => espetaculo() || M.t - (M.tVez || 0) < .9;
  M.aperta = b => {
    if (b.closest('.mz-pergunta')) return; const tem = c => b.classList.contains(c);
    if (b.dataset.m != null) { const m = M.mao[+b.dataset.m]; if (M.fase === 'troca') { M.marca(m); M.arruma(); } else if (M.fase === 'alvo') {
        if (M.aoAlvo) M.aoAlvo(m); } else M.escolheSel(m); return; }
    if (tem('mz-joga')) return M.joga(M.sel); if (tem('mz-acende')) return M.acende(M.sel); if (tem('mz-milagre')) return espetaculo() ? 0 : M.apertaMilagre();
    if (tem('mz-aofogo')) return M.apertaMilagre(); if (tem('mz-no')) return espetaculo() ? 0 : M.apertaNo(); if (tem('mz-menu')) return M.pausa();
    if (tem('mz-of')) return M.contaOferenda(+b.dataset.i); if (tem('mz-altar')) return M.apressado() ? 0 : M.contaOferenda(M.rodada - 1); if (tem('mz-monte')) return M.abreMonte();
    if (tem('mz-verfim')) return espetaculo() ? 0 : M.verFim(); if (tem('mz-sub')) return M.abreSub(); if (tem('mz-rosto')) return M.cutuca(); if (tem('mz-fechaolha')) return M.fechaOlha();
    if (tem('mz-pronto')) return M.prontoTroca && M.prontoTroca();
  };
})(window.T = window.T || {});
