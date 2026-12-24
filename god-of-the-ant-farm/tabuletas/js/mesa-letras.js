'use strict';
// ============================================================
//  mesa-letras: tudo o que se lê na mesa (nomes, glória, chamas, o caminho das
//  oferendas, a frase do meio, os painéis), em letra de verdade por cima da cena.
//  Só mostra: quem decide é a mesa.js, quem ouve o dedo é a mesa-mao.js.
// ============================================================
(function (T) {
  const M = T._M = T._M || {}; const E = M.el = {}; const esc = T.esc; const px = n => n.toFixed(1) + 'px';
  const el = (cls, tag, dentro) => { const e = document.createElement(tag || 'div'); e.className = cls; if (dentro != null) e.innerHTML = dentro; return e; };
  M.novoEl = el;

  const ROSTOS = { velho: 'romano/velho', deus: 'formigas/deus' };
  // o rosto do adversário no aro; sem pintura, o selo do povo
  M.rosto = (povo, rosto) => {
    const k = ROSTOS[rosto] || povo + '/' + rosto; const tem = rosto && T.ARTE && T.ARTE.gente && T.ARTE.gente[k.replace('/', '.')];
    return `<span class="cara">${tem ? `<img src="${M.raizArte || ''}arte/gente/${esc(k)}.webp" alt="" decoding="sync" draggable="false">` : (M.fig.milagre[povo] || M.fig.selo)}</span>`;
  };

  M.montaLetras = (o) => {
    const R = M.raiz; R.innerHTML = '';
    R.appendChild(el('mz-tintas', 'div', M.fig.tintas()));
    const poe = (nome, cls, tag, dentro, pai) => { E[nome] = el('mz ' + cls, tag, dentro); (pai || R).appendChild(E[nome]); return E[nome]; };
    poe('veu', 'mz-veu');
    // o outro, em cima
    poe('outro', 'mz-outro'); poe('rosto', 'mz-rosto medalhao', 'button', M.rosto(o.outro.povo, o.outro.rosto), E.outro);
    E.rosto.style.setProperty('--cor', `var(--${o.outro.povo})`); E.rosto.setAttribute('aria-label', 'Falar com ' + o.outro.nome);
    poe('nome1', 'mz-nome', 'div', esc(o.outro.nome), E.outro); poe('fogos1', 'mz-fogos', 'div', '', E.outro);
    poe('gloria1', 'mz-gloria outro', 'div', M.fig.louro + '<b>0</b>'); poe('ganhos1', 'mz-ganhos outro');
    poe('menu', 'mz-menu rodela', 'button', M.fig.menu); E.menu.setAttribute('aria-label', 'Pausa e ajustes');
    poe('fala', 'mz-fala', 'div', '<p></p>'); E.fala.setAttribute('role', 'status');
    // o meio
    poe('caminho', 'mz-caminho'); E.caminho.setAttribute('role', 'list'); E.caminho.setAttribute('aria-label', 'O caminho das sete oferendas');
    poe('altar', 'mz-altar', 'button', ''); E.altar.setAttribute('aria-live', 'polite');
    poe('frase', 'mz-frase', 'div', '<span></span>'); E.frase.setAttribute('role', 'status'); E.frase.setAttribute('aria-live', 'polite');
    poe('fitas', 'mz-fitas'); poe('placa1', 'mz-placa', 'div', '<i></i><b></b>'); poe('placa0', 'mz-placa', 'div', '<i></i><b></b>');
    poe('no', 'mz-no', 'button', M.fig.no + '<b></b>');
    poe('prazo', 'mz-prazo', 'div', '<i></i><i></i><i></i>');
    // você, embaixo
    poe('gloria0', 'mz-gloria eu', 'div', M.fig.louro + '<b>0</b>'); poe('ganhos0', 'mz-ganhos eu');
    poe('fogos0', 'mz-fogos eu'); poe('milagre', 'mz-milagre', 'button', (M.fig.milagre[o.voce.povo] || '') + '<i></i>');
    poe('monte0', 'mz-monte', 'button', '<b></b>'); poe('sub0', 'mz-sub', 'button', '<b></b>');
    poe('fios', 'mz-fios'); poe('convite', 'mz-convite', 'div', ''); poe('painel', 'mz-painel painel'); poe('acao', 'mz-acao');
    poe('mao', 'mz-mao'); E.mao.setAttribute('role', 'list'); E.mao.setAttribute('aria-label', 'A sua mão');
    poe('grande', 'mz-grande'); poe('olha', 'mz-olha painel'); poe('pergunta', 'mz-pergunta'); poe('mestre', 'mz-mestre');
    M.dizLugar();
  };

  // põe cada letra no seu lugar (na abertura e quando a tela muda)
  M.dizLugar = () => {
    const L = M.L, u = L && L.u, R = M.raiz; if (!L || !E.outro) return; E.frase.style.bottom = ''; R.dataset.modo = L.modo; R.style.setProperty('--u', u.toFixed(4));
    const em = (e, x, y, w, h) => { const s = e.style; s.left = px(x); s.top = px(y); s.width = w == null ? '' : px(w); s.height = h == null ? '' : px(h); };
    const W = L.W, H = L.H, pe = L.modo === 'pe', de = L.modo === 'deitado';
    if (pe) {
      const x0 = W / 2 - Math.min(W, 560 * u) / 2, x1 = W - x0, base = L.mao.y - L.carta * .7;
      em(E.outro, x0 + 6 * u, 6 * u, 172 * u, 64 * u); em(E.gloria1, x1 - 106 * u, 8 * u, 56 * u, 56 * u); em(E.menu, x1 - 47 * u, 11 * u);
      em(E.fala, x0 + 14 * u, 78 * u, 250 * u); em(E.ganhos1, x1 - 106 * u, 64 * u, 100 * u, 22 * u);
      const n = 7, h = Math.max(44, Math.min(48 * u, (H * .55 - 84 * u) / n)); L.chip = { h, w: 42 * u, vert: 1 }; em(E.caminho, x0 + 5 * u, H * .375 - n * h / 2 + 12 * u, 46 * u, n * h);
      const ya = Math.min(L.altar.y + 70 * u, base - 244 * u); em(E.altar, W / 2 - 124 * u, ya, 248 * u); L.yAltar = ya;
      em(E.frase, x0 + 57 * u, 0, x1 - x0 - 114 * u); E.frase.style.top = 'auto'; E.frase.style.bottom = px(H - base + 75 * u);
      em(E.no, x1 - 52 * u, L.altar.y - 38 * u, 48 * u, 70 * u); em(E.prazo, W / 2 - 30 * u, 62 * u, 60 * u, 16 * u);
      em(E.gloria0, x0 + 84 * u, base - 72 * u, 62 * u, 62 * u); em(E.ganhos0, x0 + 82 * u, base - 96 * u, 110 * u, 22 * u); em(E.fogos0, x0 + 8 * u, base - 38 * u, 68 * u, 26 * u);
      em(E.milagre, x1 - 126 * u, base - 76 * u, 62 * u, 66 * u); em(E.monte0, x1 - 56 * u, base - 66 * u, 48 * u, 58 * u); em(E.sub0, x1 - 56 * u, base - 128 * u, 48 * u, 52 * u);
      em(E.convite, x0 + 150 * u, base - 64 * u, x1 - x0 - 280 * u); em(E.acao, W / 2 - 150 * u, base - 172 * u, 300 * u);
      em(E.olha, x0 + 10 * u, L.olha.y + L.olha.w * .7 + 16 * u, x1 - x0 - 20 * u); E.olha.style.maxHeight = px(H - (L.olha.y + L.olha.w * .7 + 26 * u));
    } else if (de) {
      const cx = L.altar.x; em(E.outro, 56 * u, 6 * u, 172 * u, 64 * u); em(E.gloria1, 60 * u, 74 * u, 54 * u, 54 * u); em(E.ganhos1, 118 * u, 90 * u, 96 * u, 22 * u);
      em(E.menu, W - 54 * u, 6 * u); em(E.fala, 66 * u, 134 * u, 176 * u);
      const h = Math.min(50 * u, (H - 16 * u) / 7); L.chip = { h, w: 40 * u, vert: 1 }; em(E.caminho, 6 * u, (H - 7 * h) / 2, 44 * u, 7 * h);
      L.yAltar = H * .5; em(E.altar, cx - 124 * u, H * .52, 248 * u); em(E.frase, W - 262 * u, H * .36, 250 * u); em(E.no, W - 128 * u, 8 * u, Math.max(44, 46 * u), 66 * u);
      em(E.prazo, cx - 30 * u, 48 * u, 60 * u, 16 * u);
      em(E.gloria0, L.braseiro.x - 32 * u, H - 176 * u, 62 * u, 62 * u); em(E.ganhos0, L.braseiro.x + 32 * u, H - 156 * u, 96 * u, 22 * u);
      em(E.fogos0, L.braseiro.x - 36 * u, H - 30 * u, 72 * u, 26 * u);
      em(E.milagre, W - 142 * u, H - 78 * u, 64 * u, 68 * u); em(E.monte0, W - 64 * u, H - 72 * u, 48 * u, 58 * u); em(E.sub0, W - 64 * u, H - 134 * u, 48 * u, 52 * u);
      em(E.convite, W - 222 * u, H * .5 - 30 * u, 210 * u); em(E.acao, W - 236 * u, H * .42, 228 * u);
      em(E.olha, L.olha.x + L.olha.w / 2 + 24 * u, 12 * u, W - (L.olha.x + L.olha.w / 2 + 40 * u)); E.olha.style.maxHeight = px(H - 24 * u);
    } else {
      const cx = W / 2; em(E.outro, 26 * u, 20 * u, 300 * u, 108 * u); em(E.gloria1, 34 * u, 138 * u, 92 * u, 92 * u); em(E.ganhos1, 134 * u, 168 * u, 190 * u, 32 * u);
      em(E.menu, W - 68 * u, 20 * u); em(E.fala, 60 * u, 244 * u, 280 * u);
      const h = Math.min(74 * u, (H - 300 * u) / 7); L.chip = { h, w: 66 * u, vert: 1 }; em(E.caminho, W - 92 * u, 92 * u, 72 * u, 7 * h);
      L.yAltar = H * .545; em(E.altar, cx - 170 * u, H * .545, 340 * u); em(E.frase, cx - 330 * u, H * .72, 660 * u); em(E.no, cx + 250 * u, H * .30, 72 * u, 104 * u);
      em(E.prazo, cx - 40 * u, 100 * u, 80 * u, 20 * u);
      em(E.gloria0, L.braseiro.x - 62 * u, H - 330 * u, 104 * u, 104 * u); em(E.ganhos0, L.braseiro.x + 46 * u, H - 294 * u, 190 * u, 32 * u);
      em(E.fogos0, L.braseiro.x - 60 * u, H - 44 * u, 120 * u, 34 * u);
      const xe = L.monte[0].x; em(E.monte0, xe - 38 * u, H - 142 * u, 76 * u, 104 * u); em(E.sub0, xe - 38 * u, H - 258 * u, 76 * u, 104 * u);
      em(E.milagre, xe - 48 * u, H - 366 * u, 96 * u, 100 * u);
      em(E.convite, L.mao.x + L.mao.larg / 2 + 40 * u, H - 120 * u, 300 * u); em(E.acao, cx - 200 * u, H * .66, 400 * u);
      em(E.olha, L.olha.x + L.olha.w / 2 + 46 * u, H * .14, Math.min(520 * u, W * .4)); E.olha.style.maxHeight = px(H * .76);
    }
    em(E.painel, L.painel.x, L.painel.y, L.painel.w); E.painel.style.minHeight = px(L.painel.h * .8); E.painel.style.bottom = '';
    if (L.painel.pe) { E.painel.style.top = 'auto'; E.painel.style.bottom = px(H - L.painel.pe); }   // (em pé, o texto cresce para cima: a mão fica livre)
    em(E.fitas, 0, 0, W, H);
  };

  // ------------------------------ o que muda ------------------------------
  M.dizGloria = (lado, n, vivo) => { const e = E['gloria' + lado], b = e.querySelector('b'); b.textContent = n;
    e.setAttribute('aria-label', (lado ? 'Glória do outro: ' : 'A sua glória: ') + n); if (vivo) { e.classList.remove('salta'); void e.offsetWidth; e.classList.add('salta'); } };
  M.dizFogos = (lado, n, max, vivo) => {
    const e = E['fogos' + lado]; max = max || 5; e.setAttribute('aria-label', (lado ? 'Chamas do outro: ' : 'As suas chamas: ') + n);
    if (lado === 0) { e.innerHTML = `<b>${n}</b><span>${n === 1 ? 'chama' : 'chamas'}</span>`; }
    else { let s = ''; for (let i = 0; i < max; i++) s += i < n ? M.fig.chama : M.fig.chamaVazia; e.innerHTML = s; } if (vivo) {
      e.classList.remove('salta'); void e.offsetWidth; e.classList.add('salta'); }
  };
  // (as figuras ficam vivas e já abertas: o caminho refaz-se a cada rodada, e num telefone lento os redondos piscavam vazios)
  const icones = {}, vivas = [];
  M.iconeOf = (chave) => { if (!icones[chave]) { const c = T.tenta('mesa.icone', () => T.Oferendas.icone(chave, 128));
      try { icones[chave] = c && c.toDataURL ? c.toDataURL() : ''; if (icones[chave]) { const v = new Image(); v.src = icones[chave]; vivas.push(v); } } catch (e) { icones[chave] = ''; } } return icones[chave]; };
  // o caminho: a da vez acesa, as duas seguintes à vista, o resto debaixo do pano (o valor se vê sempre)
  M.dizCaminho = () => {
    const c = M.caminho || [], r = M.rodada; E.caminho.innerHTML = c.map((o, i) => {
      const passou = i + 1 < r, agora = i + 1 === r, visto = o.chave && (i + 1 <= r + 2 || M.tudoVisto); const n = o.chave && T.Regra.oferenda ? T.Regra.oferenda(o.chave) : null;
      return `<button class="mz-of ${passou ? 'passou' : agora ? 'agora' : visto ? 'vista' : 'coberta'} ${o.dono != null ? 'de' + o.dono : ''}" ` +
        `style="height:${px(M.L.chip.h)}" data-i="${i}" role="listitem" aria-label="${esc(visto || passou ? (n && n.nome || o.chave) + ', vale ' + o.vale : 'Coberta, vale ' + o.vale)}">` +
        `<span class="of">${visto || passou || agora ? `<img src="${M.iconeOf(o.chave)}" alt="" decoding="sync" draggable="false">` : M.fig.pano}</span><b>${o.vale}</b></button>`;
    }).join('');
  };
  M.dizGanhos = lado => { const g = (M.ganhas && M.ganhas[lado]) || []; E['ganhos' + lado].innerHTML = g.map(k => `<img src="${M.iconeOf(k)}" alt="" decoding="sync" draggable="false">`).join(''); };
  // o altar: o que está em jogo e o jeito dela, sempre à vista enquanto se escolhe
  M.dizAltar = (o) => { if (!o) { E.altar.classList.remove('viva'); return; } E.altar.innerHTML = `<h3>${esc(o.nome)}</h3><p>${esc(o.jeito)}</p><b class="vale" ` +
    `aria-label="vale ${o.vale}">${o.vale}</b>`; E.altar.classList.add('viva'); };
  M.dizMontes = () => { E.monte0.querySelector('b').textContent = M.nMonte[0]; E.monte0.setAttribute('aria-label', 'O seu monte: ' + M.nMonte[0] + ' tabuletas');
    const s = M.sub[0].length; E.sub0.querySelector('b').textContent = s || ''; E.sub0.classList.toggle('vazio', !s);
    E.sub0.setAttribute('aria-label', 'O seu submundo: ' + s + ' tabuletas'); };

  // a frase do meio: o porquê, em poucas palavras. Fica até a próxima
  M.frase = (html, tom) => { const e = E.frase; if (!html) { e.classList.remove('viva'); return; }
    e.firstChild.innerHTML = html.replace(/ de O /g, ' do ').replace(/ de A /g, ' da ').replace(/, O Velho/g, ', o Velho').replace(/^(<b>)?[a-zà-ú]/, q => q.toUpperCase().replace('<B>', '<b>'));
    e.dataset.tom = tom || '';
    e.classList.remove('viva'); void e.offsetWidth; e.classList.add('viva'); };
  // a fita com o nome do poder, em cima da tabuleta de quem o faz
  M.fita = (html, x, y, cor) => { const f = el('mz-fita', 'div', `<span class="fita">${html}</span>`); f.style.left = px(T.prende(x, 96 * M.L.u, M.L.W - 96 * M.L.u));
    f.style.top = px(y); if (cor) f.style.setProperty('--cor', cor); E.fitas.appendChild(f); return () => { f.classList.add('vai'); setTimeout(() => f.remove(), 400); }; };
  // um número que salta de um lugar («+2»)
  M.salta = (txt, x, y, cls) => { const f = el('mz-salta ' + (cls || ''), 'div', esc(txt)); f.style.left = px(x); f.style.top = px(y); E.fitas.appendChild(f);
    setTimeout(() => f.remove(), 1300); };
  M.placa = (lado, f, titulo) => { const e = E['placa' + lado];
    if (f == null) { e.classList.remove('viva', 'vence', 'perde'); return; } e.querySelector('i').textContent = titulo || ''; e.querySelector('b').textContent = f;
    e.classList.add('viva'); };
  // o número anda preso ao canto de cima da tabuleta, onde está a medalha dela
  M.placasSeguem = () => { for (const l of [0, 1]) { const q = M.duelo[l], e = E['placa' + l]; if (!q || !e || !q.alvo || !q.alvo.tela || !e.classList.contains('viva')) continue;
    const c = q.cur, a = c.rz || 0, dx = -c.w * .39, dy = -c.w * .585;
    e.style.transform = `translate(${(c.x + dx * Math.cos(a) + dy * Math.sin(a)).toFixed(1)}px, ${(c.y + dy * Math.cos(a) - dx * Math.sin(a)).toFixed(1)}px)`; } };
  M.placaMuda = (lado, f, sobe) => { const e = E['placa' + lado]; e.querySelector('b').textContent = f; e.classList.remove('sobe', 'desce'); void e.offsetWidth;
    e.classList.add(sobe ? 'sobe' : 'desce'); };
  M.placaPor = (lado, txt) => { E['placa' + lado].querySelector('i').textContent = txt; };

  // o balão do outro
  let calou = null, espera = 0; M.diz = (txt, seg) => { const e = E.fala; if (!e) return; const n = ++espera; if (!txt) { e.classList.remove('viva'); return; }
    // (as letras grandes estão no ar: a fala espera a vez dela, e se demorar demais fica por dizer)
    if (E.grande.classList.contains('viva')) { const vez = M.vez, t = M.t; const f = M.sempre(() => { if (n !== espera || vez !== M.vez || M.t - t > 3.4) return f(); if (!E.grande.classList.contains('viva')) { f(); M.diz(txt, seg); } }); return; } e.firstChild.textContent = txt;
    e.classList.remove('viva'); void e.offsetWidth; e.classList.add('viva'); if (calou) calou(); let vivo = 1; calou = () => { vivo = 0; }; const vez = M.vez;
    M.anda(seg || Math.max(2.4, txt.length * .062), null, null, true).then(() => { if (vivo && vez === M.vez) e.classList.remove('viva'); }); };
  // as letras grandes: «Última rodada», a vitória
  M.grande = async (titulo, linha, cls, seg) => { const e = E.grande; M.frase('');   // (a faixa apaga a frase: nunca duas falas no mesmo lugar)
    e.className = 'mz mz-grande ' + (cls || '');
    e.innerHTML = `<div><h2><span>${esc(titulo)}</span></h2>${linha ? `<p>${esc(linha)}</p>` : ''}</div>`; void e.offsetWidth; e.classList.add('viva');
    if (seg) { await M.dorme(seg); e.classList.remove('viva'); await M.dorme(.25); } };
  M.semGrande = () => E.grande.classList.remove('viva');

  // uma pergunta no pergaminho: { titulo, texto, html, opcoes: [{ id, nome, cls, porque }], fecha: id do Esc } → o id escolhido
  // uma de cada vez: a segunda espera a primeira sair. E a folha que nasce debaixo do dedo não ouve o toque que a abriu, nem o seguinte à pressa (350 ms)
  M.pergunta = async o => { const vez = M.vez; while (M.perguntando) { await M.perguntando.saiu; if (vez !== M.vez) return null; } return folha(o); };
  const SURDA = 350; const folha = o => new Promise(fim => {
    const e = E.pergunta; const antes = document.activeElement, nasceu = performance.now(); let desceu = 0, foi; o.saiu = new Promise(r => { foi = r; });
    e.innerHTML = `<div class="mz-folha painel ${o.cls || ''}" role="dialog" aria-modal="true" ` +
      `aria-label="${esc(o.titulo)}"><h3>${esc(o.titulo)}</h3>${o.texto ? `<p>${esc(o.texto.replace(/^[a-zà-ú]|[.!?] [a-zà-ú]/g, q => q.toUpperCase()))}</p>` : ''}${o.html || ''}<div ` +
        `class="mz-opcoes">${(o.opcoes || []).map(b => `<button class="botao ${b.cls || ''}" data-id="${esc(b.id)}" ` +
          `${b.nao ? 'disabled' : ''}><span>${esc(b.nome)}</span>${b.porque ? `<small>${esc(b.porque)}</small>` : ''}</button>`).join('')}</div></div>`;
    e.classList.add('viva'); M.perguntando = o; const sai = id => { if (!M.fechaPergunta) return; M.fechaPergunta = null; M.perguntando = null; e.classList.remove('viva'); for (const x of e.parentNode.children) x.inert = false; foi();
      if (antes && antes.focus && antes !== document.body) try { antes.focus({ preventScroll: true }); } catch (_) { } fim(id); }; M.fechaPergunta = sai;
    for (const x of e.parentNode.children) x.inert = x !== e; e.onpointerdown = () => { desceu = performance.now(); };   // (o que está atrás não se toca nem se alcança com o Tab)
    e.onclick = ev => { if (ev.detail && desceu - nasceu < SURDA) return; const b = ev.target.closest('[data-id]');
      if (b && !b.disabled) { M.som('botao'); return sai(b.dataset.id); } if (!ev.target.closest('.mz-folha') && 'fecha' in o) sai(o.fecha); };
    if (o.monta) T.tenta('mesa.pergunta', () => o.monta(e, sai)); const b = e.querySelector('.botao:not([disabled])'); if (b && M.teclado) b.focus({ preventScroll: true });
  });
})(window.T = window.T || {});
