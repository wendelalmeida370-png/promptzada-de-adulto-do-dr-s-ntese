'use strict';
// ============================================================
//  O Álbum: as 179, por povo; as que faltam são vultos com a pista de
//  onde se ganham; os destinos e os conjuntos descobertos. E a tabuleta
//  de perto (T.Telas.carta), que gira no dedo e pega a luz.
// ============================================================
(function (T) {
  const S = T.Telas, A = T.TelasArte, K = T.Colecao, J = T.Jornada, g = () => T.Guarda.g, C = id => T.CARTAS[id];
  const dests = () => (T.Regra && T.Regra.DESTINOS) || [], conjs = () => (T.Regra && T.Regra.CONJUNTOS) || [], lista = x => (Array.isArray(x) ? x : x ? [x] : []);
  let onde = { povo: null, filtro: 'todas', rola: {} };
  // o vulto de uma que falta: a tábua escura, a moldura da raridade, o selo apagado
  S.vulto = (id, w) => `<span class="tab-peq vulto r-${C(id).rar}" data-face="${id}" data-vulto="1" data-w="${w}" style="--w:${w}px;--cor:${A.cor(C(id).povo)}">${A.selo(C(id).povo)}<b class="nome">?</b></span>`;
  S.registra('album', { fundo: 'madeira', titulo: 'Álbum', musica: 'album' }, ({ no, ac, fim, q, qq, limpa }) => {
    const e = g(), larg = Math.min(innerWidth, 1100), cols = larg < 560 ? 3 : larg < 820 ? 4 : 6, w = Math.floor((larg - 32 - (cols - 1) * 10) / cols), POVOS = [...K.SEIS, 'formigas'];
      if (!onde.povo) onde.povo = e.jornada.povo || 'romano';
    const tot = K.conta(e);
    no.innerHTML += `${S.topo('Álbum', { dir: S.po(e.po) })}<nav class="selos rola-x">${POVOS.map(p => { const c = K.conta(e, p), n = Object.keys(e.novas).some(id => C(id).povo === p);
      return `<button data-ac="povo" data-p="${p}" data-som="pagina" style="--cor:${A.cor(p)};--k:${c.tem / c.de}" aria-label="${T.POVOS[p].nome}, ${c.tem} de ${c.de}">${A.selo(p)}${n ?
      '<i class="novo"></i>' : ''}</button>`; }).join('')}<button data-ac="povo" data-p="destinos" data-som="pagina" style="--cor:#a8641c;--k:${dests().length ?
      Object.keys(e.destinos).length / dests().length : 0}" aria-label="Destinos">${A.icone('estrela')}</button></nav>
      <div class="al rola"></div>`;
    const al = q('.al');
    const carta = id => { const tem = K.tem(e, id), n = K.quantas(e, id); return `<button class="al-c ${tem ? '' : 'falta'}" data-ac="ver" data-id="${id}" data-som="tabuleta" aria-label="${tem ?
      T.esc(C(id).nome) : 'Ainda não é sua'}">${tem ? A.peq(id, w, { ouro: K.dourada(e, id) }) : S.vulto(id, w)}${e.novas[id] ? '<i class="fitinha">Nova</i>' : ''}${n > 1 ? `<i class="vezes">×${
      n}</i>` : ''}</button>`; };
    const paginaPovo = p => {
      const c = K.conta(e, p), l = K.dePovo(p).filter(id => onde.filtro === 'todas' || (onde.filtro === 'minhas') === K.tem(e, id)), nomes = { unica: ['Única', 'Únicas'], lendaria: ['Lendária',
        'Lendárias'], rara: ['Rara', 'Raras'], incomum: ['Incomum', 'Incomuns'], comum: ['Comum', 'Comuns'] };
      return `<div class="al-cab"><div><h2 class="nome">${T.POVOS[p].nome}</h2><p class="miudo">${c.tem} de ${c.de}${c.ouro ? ' · ' + S.pl(c.ouro, 'dourada', 'douradas') : ''} · no Álbum todo, ${
        tot.tem} de ${tot.de}</p></div><div class="fichas">${[['todas', 'Todas'], ['minhas', 'Minhas'], ['faltam', 'Faltam']].map(([k, t]) => `<button class="ficha ${onde.filtro === k ? 'viva' :
        ''}" data-ac="filtro" data-f="${k}">${t}</button>`).join('')}</div></div>
        ${K.RARIDADES.slice().reverse().map(r => { const m = l.filter(id => C(id).rar === r); return m.length ? `<h3 class="al-rar r-${r}"><i class="pino cheio"></i><span class="nome">${
          nomes[r][m.length > 1 ? 1 : 0]}</span></h3><div class="al-g" style="--w:${w}px">${m.map(carta).join('')}</div>` : ''; }).join('') || `<p class="al-nada fala">${onde.filtro === 'faltam' ?
          'Não falta nenhuma. O Velho Taverneiro mandou emoldurar esta página.' : 'Nenhuma ainda. A prateleira está limpa e à espera.'}</p>`}`;
    };
    const par = d => { const a = lista(d.a), b = lista(d.b); return b.length ? [a[0], b[0]] : [a[0], a[1]]; };
    const paginaDest = () => {
      const D = dests(), S2 = conjs(), fd = D.filter(d => e.destinos[d.k]).length, fc = S2.filter(d => e.conjuntos[d.k]).length, W = Math.min(78, Math.floor((larg - 60) / 5));
      return `<div class="al-cab"><div><h2 class="nome">Destinos</h2><p class="miudo">${fd} de ${
        D.length}. Duas que têm história se encontram na mesa, e a história acontece.</p></div></div><div class="ds">${D.map(d => { const f = e.destinos[d.k], [x, y] = par(d), v = id => (K.tem(e,
        id) ? A.peq(id, W, { ouro: K.dourada(e, id) }) : S.vulto(id, W)); return `<article class="${f ? 'painel' : 'tabua nao'}"><div class="ds-par">${v(x)}${v(y)}</div><div><b class="nome">${f ?
        T.esc(d.nome) : '?'}</b><p>${f ? T.esc(d.linha) : K.tem(e, x) || K.tem(e, y) ? 'Uma das duas já é sua: ' + T.esc(C(K.tem(e, x) ? x : y).nome) + '. Quem será a outra?' :
        'Ninguém contou esta história ainda.'}</p></div></article>`; }).join('')}</div>
        <div class="al-cab"><div><h2 class="nome">Conjuntos</h2><p class="miudo">${fc} de ${S2.length}. Jogue as três na mesma partida e ganhe ${(T.Regra && T.Regra.CONJUNTO_PONTOS) ||
          2} de glória.</p></div></div><div class="ds">${S2.map(d => { const f = e.conjuntos[d.k]; return `<article class="${f ? 'painel' : 'tabua'}"><div class="ds-par tres">${d.ids.slice(0,
          3).map(id => (K.tem(e, id) ? A.peq(id, Math.round(W * .82), { ouro: K.dourada(e, id) }) : S.vulto(id, Math.round(W * .82)))).join('')}</div><div><b class="nome">${T.esc(d.nome)}</b><p>${f ?
          T.esc(d.linha) : d.ids.map(id => (K.tem(e, id) ? T.esc(C(id).nome) : '?')).join(' · ')}</p></div></article>`; }).join('')}</div>`;
    };
    // a página virada foi vista: o ponto da aba e as fitas de «Nova» saem dela
    let aberta = null; const vista = () => { if (!aberta || aberta === onde.povo) return; for (const id of Object.keys(e.novas)) if (C(id).povo === aberta) K.viu(e, id); const n = q('.selos [data-p="' + aberta + '"] .novo'); if (n) n.remove(); };
    const poe = () => { vista(); aberta = onde.povo; qq('.selos button').forEach(b => b.classList.toggle('viva', b.dataset.p === onde.povo)); const v = q('.selos .viva');
      if (v) v.scrollIntoView({ inline: 'center', block: 'nearest' }); al.innerHTML = onde.povo === 'destinos' ? paginaDest() : paginaPovo(onde.povo); al.scrollTop = onde.rola[onde.povo] || 0;
      al.classList.remove('vira-pag'); void al.offsetWidth; al.classList.add('vira-pag'); A.liga(al); };
    al.addEventListener('scroll', () => { onde.rola[onde.povo] = al.scrollTop; }, { passive: true }); limpa(() => { onde.povo = null; vista(); onde.povo = aberta; T.Guarda.grava(); });
    ac({ voltar: () => fim({ ir: 'titulo' }), povo: b => { onde.povo = b.dataset.p; poe(); }, filtro: b => { onde.filtro = b.dataset.f; onde.rola = {}; poe(); }, ver: async b => {
      const id = b.dataset.id, ids = qq('.al-c').map(x => x.dataset.id); K.viu(e, id); await S.carta(id, { ids, muda: i => { const el = al.querySelector('.al-c[data-id="' + i + '"]');
        if (el) { K.viu(e, i); el.outerHTML = carta(i); A.liga(al); } q('.moeda-po').outerHTML = S.po(e.po); } });
    } }); poe();
    // o dedo de lado vira a página
    let x0 = null, y0 = 0; al.addEventListener('touchstart', ev => { x0 = ev.touches[0].clientX; y0 = ev.touches[0].clientY; }, { passive: true });
      al.addEventListener('touchend', ev => { if (x0 == null) return; const dx = ev.changedTouches[0].clientX - x0, dy = ev.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) < 70 || Math.abs(dx) < Math.abs(dy) * 1.8) return; const l = [...POVOS, 'destinos'], i = l.indexOf(onde.povo) + (dx < 0 ? 1 : -1); if (l[i]) { onde.povo = l[i]; S.som('pagina');
      poe(); } }, { passive: true });
  });

  // ------------------------------ a tabuleta de perto ------------------------------
  // o: { ids (para folhear), muda(id) (avisa quem abriu que ela mudou), so (sem folhear nem dourar: na mesa) }
  S.registra('carta', { fundo: 'veu', titulo: 'A tabuleta de perto' }, ({ no, o, ac, fim, q, limpa, t }) => {
    let id = o.id; const e = g(), ids = o.ids && o.ids.length > 1 ? o.ids : null;
      no.innerHTML += `<div class="ct-palco"><div class="ct-3d"></div></div><button class="rodela ct-x" data-ac="voltar" aria-label="Fechar">${A.icone('fechar')}</button>${ids ?
      `<button class="rodela ct-e" data-ac="antes" data-som="pagina" aria-label="A de antes">${
      A.icone('voltar')}</button><button class="rodela ct-d" data-ac="depois" data-som="pagina" aria-label="A seguinte">${A.icone('adiante')}</button>` : ''}<div class="painel ct-info"></div>`;
    const palco = q('.ct-palco'), d3 = q('.ct-3d'), info = q('.ct-info'); let ry = -28, rx = 8, vy = 0, vx = 0, alvoY = 0, dedo = null, vivo = true, ant = 0, parado = 0; limpa(() => { vivo = false; });
    const estrela = d => { const f = e.destinos[d.k], l = [...lista(d.a), ...lista(d.b)].filter(x => x !== id), nomes = l.map(x => C(x).nome).join(' ou ');
      return `<li class="${f ? '' : 'nao'}">${A.icone('estrela')}<span><b class="nome">${f ? T.esc(d.nome) : 'Um destino por descobrir'}</b>${f ? ' com ' + T.esc(nomes) + '. ' + T.esc(d.linha) :
      '. Ela tem história com alguém. Jogue as duas e veja.'}</span></li>`; };
    const texto = () => {
      const c = C(id), tem = K.tem(e, id), Rg = T.Regra, P = Rg && Rg.PODERES || {};
      if (!tem) return `<div class="ct-cab"><small>${K.NOME_RAR[c.rar]} · ${T.POVOS[c.povo].nome}</small><h2 class="nome">Ainda um vulto</h2></div><p class="ct-pista">${T.esc(J.dica(e, id))}</p>`;
      const pod = c.p ? `<div class="ct-poder"><b class="nome">${A.poder(c.p)}${T.esc((P[c.p] || {}).palavra || c.p)}${c.n && (P[c.p] || {}).num ? ' ' + c.n : ''}</b><p>${T.esc(Rg && Rg.texto ?
        Rg.texto(id) : '')}</p></div>` : '<div class="ct-poder"><p class="fala">Sem poder: só a força, e às vezes basta.</p></div>', ac2 = Rg && Rg.acesa && Rg.acesa(id);
      const ds = dests().filter(d => [...lista(d.a), ...lista(d.b)].includes(id)), cs = conjs().filter(d => d.ids.includes(id));
      return `<div class="ct-cab"><small>${K.NOME_TIPO[c.tipo] || c.tipo} · ${T.POVOS[c.povo].nome} · <span class="ct-rar">${K.NOME_RAR[c.rar]}</span></small><h2 class="nome">${
        T.esc(c.nome)}</h2></div><p class="fala ct-mito">${T.esc(c.mito)}</p>
        ${pod}${ac2 ? `<div class="ct-poder acesa"><b class="nome">${'<i class="chaminha"></i>'.repeat(ac2.chamas)}${T.esc(ac2.nome)}</b><p>${T.esc(ac2.texto)}</p></div>` : ''}${ds.length ||
          cs.length ? `<ul class="ct-ds">${ds.map(estrela).join('')}${cs.map(d => `<li>${A.icone('tabuletas')}<span><b class="nome">${T.esc(d.nome)}</b> com ${
          T.esc(d.ids.filter(x => x !== id).map(x => C(x).nome).join(' e '))}: as três na mesma partida dão ${Rg.CONJUNTO_PONTOS || 2} de glória.</span></li>`).join('')}</ul>` : ''}
`; };
    const pe = () => { const c = C(id), our = K.dourada(e, id), n = K.quantas(e, id), pd = K.podeDourar(e, id); return !K.tem(e, id) ? '' : `${o.so ? '' : `<div class="ct-pe"><span class="miudo">${n > 1 ? 'Você achou ' + n + ' destas' : 'Você tem uma'}${e.jogadas[id] ? ' · jogou ' + e.jogadas[id] + '×' : ''}${e.venceram[id] ?
          ' · venceu ' + e.venceram[id] + '×' : ''}</span>${our ? '<span class="ct-our nome">Dourada, +1 de força</span>' : `<button class="botao menor ${pd === true ? 'ouro' :
          'apagado'}" data-ac="doura">${A.icone('po')}<span>Dourar por ${K.PRECO[c.rar]}</span></button>`}</div>`}`;
    };
    const monta = (dir) => {
      const c = C(id), tem = K.tem(e, id) || o.so, our = K.dourada(e, id) || o.ouro; palco.style.setProperty('--cor', A.cor(c.povo)); no.classList.toggle('dourada', !!our);
      const W = Math.round(Math.min(innerWidth * (innerWidth > innerHeight ? .3 : .6), (innerHeight * (innerWidth > innerHeight ? .82 : .385)) / 1.4, 420)); palco.style.setProperty('--w', W + 'px');
      d3.innerHTML = `<div class="ct-giro">${[0, 1, 2, 3, 4, 5].map(i => `<i class="fatia" style="--z:${i}"></i>`).join('')}<div class="ct-costas">${A.verso(c.povo)}</div><div class="ct-frente r-${
        c.rar}">${tem ? A.peq(id, W, { ouro: our, ja: 1, nitida: 1 }) : S.vulto(id, W)}<i class="brilho"></i>${our ? '<i class="folha"></i>' : ''}</div></div>`; A.liga(d3); info.innerHTML = `<div class="ct-rola rola">${texto()}</div>${pe()}`; const rl = info.firstChild, ve = () => info.classList.toggle('mais', rl.scrollHeight - rl.clientHeight - rl.scrollTop > 6);
        rl.addEventListener('scroll', ve, { passive: true }); requestAnimationFrame(ve); if (dir != null) { ry = dir * 100; vy = 0; }
    };
    S.som('tabuleta.perto');
    const quadro = n => { if (!vivo) return; const dt = Math.min(.05, (n - ant) / 1000 || .016); ant = n; if (!document.hidden) { if (!dedo) { parado += dt;
      const bal = S.calmo() ? 0 : Math.sin(n / 1500) * 9, a = alvoY + bal; vy += ((a - ry) * 26 - vy * 6.2) * dt; vx += ((Math.cos(n / 1900) * 4 - rx) * 26 - vx * 6.2) * dt; ry += vy * dt;
      rx += vx * dt; } d3.style.transform = `rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg)`; d3.style.setProperty('--bx', (50 + Math.sin(ry * .01745) * 95).toFixed(1) + '%');
      d3.style.setProperty('--by', (42 - rx * 2.2).toFixed(1) + '%'); d3.style.setProperty('--bk', (.25 + Math.min(1, Math.abs(Math.sin(ry * .01745)) * 1.7) * .75).toFixed(2));
      } requestAnimationFrame(quadro); }; requestAnimationFrame(quadro);
    palco.addEventListener('pointerdown', ev => { dedo = { x: ev.clientX, y: ev.clientY, t: performance.now(), x0: ev.clientX, y0: ev.clientY }; try { palco.setPointerCapture(ev.pointerId);
      } catch (_) { /* o dedo já saiu */ } }); palco.addEventListener('pointermove', ev => { if (!dedo) return; const dx = ev.clientX - dedo.x, dy = ev.clientY - dedo.y; ry += dx * .55;
      rx = T.prende(rx - dy * .25, -30, 30); vy = dx * 30; dedo.x = ev.clientX; dedo.y = ev.clientY; });
    const solta = ev => { if (!dedo) return; const quieto = Math.hypot(ev.clientX - dedo.x0, ev.clientY - dedo.y0) < 8; dedo = null; if (quieto) { const r = d3.getBoundingClientRect();
      if (ev.clientX < r.left - 20 || ev.clientX > r.right + 20) { fim(null); return; } alvoY += 180; S.som('tabuleta.gira'); } else alvoY = Math.round((ry + vy * .12) / 180) * 180; };
      palco.addEventListener('pointerup', solta); palco.addEventListener('pointercancel', () => { dedo = null; });
    const passa = d => { if (!ids) return; id = ids[(ids.indexOf(id) + d + ids.length) % ids.length]; alvoY = 0; if (o.muda) K.viu(e, id); monta(d); };
    ac({ voltar: () => fim(null), antes: () => passa(-1), depois: () => passa(1), doura: async () => {
      const p = K.podeDourar(e, id); if (p !== true) { S.aviso(p); return; } if (!await S.pergunta({ titulo: 'Folha de ouro',
        texto: C(id).nome + ' ganha a folha de ouro e +1 de força, por ' + K.PRECO[C(id).rar] + ' de pó. Restam ' + (e.po - K.PRECO[C(id).rar]) + '.', sim: 'Dourar', nao: 'Agora não', icone: 'po' })) return;
      K.doura(e, id); T.Guarda.grava({ ja: true }); S.som('dourar'); S.vibra([20, 30, 60]); monta(); no.classList.add('dourando'); alvoY = 360; ry = 0; setTimeout(() => { alvoY = 0; ry -= 360;
        no.classList.remove('dourando'); }, 1700); if (o.muda) o.muda(id);
    } }); t.tecla = ev => { if (ev.key === 'ArrowRight') passa(1); if (ev.key === 'ArrowLeft') passa(-1); }; monta(); no.addEventListener('click', ev => { if (ev.target === no) fim(null); });
      limpa(() => { if (o.muda) o.muda(id); });
  });
  S.carta = (id, o) => S.sobre('carta', Object.assign({}, o, { id }));
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
