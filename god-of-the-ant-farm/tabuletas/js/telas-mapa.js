'use strict';
// ============================================================
//  A Jornada: o mapa em que se anda (arte/telas/mapa.webp, pintado pela
//  oficina/telas_mapa.py com as mesmas medidas: 1000 × 1500) e a tela de
//  antes da partida. De longe, o mar e as seis terras; de perto, as quatro
//  tavernas de uma. O dedo arrasta; a roda e a pinça aproximam.
// ============================================================
(function (T) {
  const S = T.Telas, A = T.TelasArte, K = T.Colecao, J = T.Jornada, g = () => T.Guarda.g;
  const PAR = { romano: [[130, 1120], [290, 1170], [160, 1290], [330, 1345]], grego: [[640, 1345], [800, 1270], [650, 1180], [850, 1120]], egipcio: [[880, 980], [740, 905], [890, 820], [770, 720]],
    nordico: [[850, 540], [700, 480], [860, 380], [700, 270]], asteca: [[400, 215], [215, 190], [340, 330], [150, 370]], classico: [[120, 560], [270, 640], [120, 750], [250, 860]] };
  const NOME = { romano: [225, 1235], grego: [745, 1225], egipcio: [820, 850], nordico: [785, 395], asteca: [270, 285], classico: [185, 700] }, ILHA = [505, 660], VIDRO = [505, 455];
  // a mesma curva da pintura (passa por todas as paradas), em pedaços de Bézier: um por trecho de estrada
  const trechos = p => { const q = PAR[p], a = i => q[T.prende(i, 0, 3)]; return [0, 1, 2].map(i => { const [p0, p1, p2, p3] = [a(i - 1), a(i), a(i + 1), a(i + 2)], c = (u, v, w,
    s) => [u[0] + s * (w[0] - v[0]) / 6, u[1] + s * (w[1] - v[1]) / 6], c1 = c(p1, p0, p2, 1), c2 = c(p2, p1, p3, -1); return `M${p1}C${c1} ${c2} ${p2}`; }); };
  const RACHA = 'M505 455L470 400 482 372 452 318M470 400 430 392 398 402M505 455 556 420 566 372 604 340M556 420 598 430 640 415M505 455 520 508 502 548 530 590M520 508 562 526 588 566M505 455 452 ' +
    '474 432 512 392 528M452 474 418 458M482 372 510 348M566 372 552 330M502 548 474 566';

  S.registra('jornada', { fundo: 'mapa', titulo: 'A Jornada', musica: 'titulo' }, p => {
    const { no, o, ac, fim, q, qq, limpa, t } = p, e = g(), j = e.jornada, on = J.onde(e); let terra = null;
    const estr = J.ORDEM.map(k => trechos(k).map((d, i) => { const f = j.terras[k] || 0; return `<path class="estrada ${i < f - (o.andou === k ? 1 : 0) ? 'acesa' : ''} ${o.andou === k && i === f - 1 ?
      'acende' : ''}" d="${d}" pathLength="1"/>`; }).join('')).join('');
    const par = k => J.rivais(k).map((r, i) => {
      const s = J.estado(e, r.k), [x, y] = PAR[k][i];
      return `<button class="ponto parada ${s} ${r.campeao ? 'campeao' : ''}" data-terra="${k}" data-ac="rival" data-som="tabuleta" data-r="${r.k}" style="left:${x}px;top:${y}px;--cor:${
        A.cor(k)}" aria-label="${r.nome}, ${r.titulo}"><i class="monu" style="--c:${J.ORDEM.indexOf(k)};--l:${i}"></i><span class="fixa">${A.medalhao(k, r.k, { t: r.campeao ? 66 : 56, classe: s === 'feita' ? '' : s === 'vez' ? 'bronze' : 'ferro',
        mais: s === 'feita' ? `<i class="lacre feito">${A.icone('certo')}</i>` : s === 'fechada' ? `<i class="tranca">${A.icone('cadeado')}</i>` : '' })}${s === 'vez' ?
        '<i class="chaminha voce"></i>' : ''}<b class="nome">${r.nome}</b><small>${r.campeao ? 'guarda a relíquia' : r.titulo}</small></span></button>`;
    }).join('');
    const aqui = on.povo || (on.rival && J.RIVAIS[on.rival] && J.RIVAIS[on.rival].povo), mesaEm = e.onde && J.RIVAIS[e.onde.partida.rival] ? J.RIVAIS[e.onde.partida.rival].povo : null;
    const placa = k => { const ab = J.terraAberta(e, k), f = j.terras[k] || 0, c = f >= 4; return `<button class="ponto placa-terra ${c ? 'feita' : ab ? 'aberta' :
      'fechada'}" data-ac="terra" data-p="${k}" style="left:${NOME[k][0]}px;top:${NOME[k][1]}px;--cor:${A.cor(k)}"><span class="fixa"><span class="medalhao ${c ? '' : ab ? 'bronze' :
      'ferro'}" style="--t:58px"><span class="cara" style="--cor:${A.cor(k)}">${A.selo(k)}</span>${c ? A.selo('louro', 'class="coroa"') : ''}</span><b class="nome">${J.TERRAS[k].curto}</b>${ab ?
      `<em class="passos">${[0, 1, 2, 3].map(i => `<i class="${i < f ? 'cheio' : ''}"></i>`).join('')}</em>` : ''}${mesaEm === k ? '<span class="aqui-estou espera">Mesa à espera</span>' : aqui === k && !on.nova ? '<span class="aqui-estou"><i class="chaminha"></i>Você está aqui</span>' : ''}</span></button>`; };
    // o sol chega aonde se chegou: a mesma terra pintada de dia, só em volta das paradas abertas; sobre as fechadas, névoa
    const luzes = () => { const sol = [], nev = []; for (const k of J.ORDEM) for (const [i, r] of J.rivais(k).entries()) { const [x, y] = PAR[k][i], s = J.estado(e, r.k);
        if (s === 'fechada') nev.push(`radial-gradient(ellipse 104px 78px at ${x}px ${y - 6}px, rgba(172, 188, 212, .34), rgba(150, 168, 196, .16) 55%, transparent)`); else sol.push(`radial-gradient(circle ${s === 'vez' ? 150 : 170}px at ${x}px ${y}px, #000 38%, transparent)`); }
      const m = sol.join(','); return (m ? `<img alt="" class="dia" draggable="false" src="arte/telas/mapa-dia.webp" style="-webkit-mask-image:${m};mask-image:${m}">` : '') + `<i class="nevoa" style="background:${nev.join(',') || 'none'}"></i>`; };
    const nl = J.jogosFeitos(e), ja = J.jogosAbertos(e), va = J.vidroAberto(e);
    no.innerHTML += `<div class="mapa"><div class="mundo"><img alt="" draggable="false" src="arte/telas/mapa.webp">${luzes()}<svg class="caminhos" viewBox="0 0 1000 1500">${estr}${va ?
      `<g class="racha"><path d="${RACHA}"/><path class="fina" d="${RACHA}"/></g>` : ''}</svg>
      ${J.ORDEM.map(placa).join('')}${J.ORDEM.map(par).join('')}
      <button class="ponto ilha ${ja ? 'aberta' : 'fechada'}" data-ac="ilha" style="left:${ILHA[0]}px;top:${ILHA[1]}px"><span class="fixa"><em class="louros">${J.ORDEM.map(k => `<i class="${
        j.jogos[k] ? 'cheio' : ''}" style="--cor:${A.cor(k)}"></i>`).join('')}</em><b class="nome">Jogos dos Povos</b></span></button>
      ${va ? `<button class="ponto vidro ${j.vidro ? 'feita' : 'vez'}" data-ac="rival" data-r="deus" style="left:${VIDRO[0]}px;top:${
        VIDRO[1]}px" aria-label="Quem olha pelo vidro"><span class="fixa"><i class="olho"></i><b class="nome">${j.vidro ? 'O Outro Lado' : 'Quem está aí?'}</b></span></button>` : ''}</div></div>
      <header class="topo mapa-topo"><button class="rodela" data-ac="voltar" aria-label="Voltar">${A.icone('voltar')}</button><div class="mt-meio"><h1 class="nome ouro-batido">A Jornada</h1>${
        j.volta > 1 ? `<span class="miudo">${j.volta}ª roda, a de ouro</span>` : ''}</div>${S.po(e.po)}</header>
      <div class="mapa-pe tabua"></div>`;

    // ---------- a câmera do mapa ----------
    const mapa = q('.mapa'), mundo = q('.mundo'), pe = q('.mapa-pe'); let vw = 1, vh = 1, sob = 0, c = { x: 500, y: 750, z: .4 }, alvo = null, z0 = .4, vivo = true; limpa(() => { vivo = false; });
    // deitado e no PC o cartão fica à direita: o mapa vive no que sobra (sob = a largura dele)
    const mede = () => { vw = mapa.clientWidth || 390; vh = mapa.clientHeight || 700;
      sob = vw > vh ? (vw > 1000 ? 430 : 330) : 0; z0 = sob ? Math.max(vh / 1500 * 1.02, (vw - sob) * .92 / 1000) : vw / 1000;
      mapa.classList.toggle('largo', sob > 0); mapa.classList.toggle('alto', !sob && vh > 1500 * z0 + 90); };
    const poe = () => { mundo.style.transform = `translate(${((vw - sob) / 2 - c.x * c.z).toFixed(1)}px, ${(vh / 2 - c.y * c.z).toFixed(1)}px) scale(${c.z.toFixed(4)})`;
      mundo.style.setProperty('--iz', (1 / c.z).toFixed(4)); };
    const cabe = v => { if (v.solta) return v; const mx = (vw - sob) / 2 / v.z, my = vh / 2 / v.z, fr = 60 / v.z; v.x = mx * 2 >= 1000 ? 500 : T.prende(v.x, mx - 8, 1008 - mx);
      v.y = my * 2 >= 1500 + fr * 2 ? 750 + (sob ? 0 : 48 / v.z) : T.prende(v.y,
      my - (sob ? 12 / v.z : fr), 1500 + (sob ? 12 / v.z : fr * 2.6) - my); return v; };
    const voa = (v, s) => { v = cabe(v); if (S.calmo() || !s) { c = v; poe(); return Promise.resolve(); } const a = Object.assign({}, c), t0 = performance.now(), meu = alvo = {};
      return new Promise(r => { const f = n => { if (!vivo || alvo !== meu) return r(); const k = Math.min(1, (n - t0) / 1000 / s), u = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      c = { x: T.entre(a.x, v.x, u), y: T.entre(a.y, v.y, u), z: a.z * Math.pow(v.z / a.z, u) }; poe(); if (k < 1) requestAnimationFrame(f); else r(); }; requestAnimationFrame(f); }); };
    const visao = k => { const l = PAR[k], x0 = Math.min(...l.map(a => a[0])), x1 = Math.max(...l.map(a => a[0])), y0 = Math.min(...l.map(a => a[1])), y1 = Math.max(...l.map(a => a[1])),
      lar = sob > 0, larg = vw - sob, alto = vh - (lar ? 120 : 285), z = Math.min(1.5, larg / (x1 - x0 + 200), alto / (y1 - y0 + 110)); return { x: (x0 + x1) / 2,
      y: (y0 + y1) / 2 + (lar ? 10 : 62) / z, z }; };
    // ---------- o pé: o que dá para fazer daqui ----------
    const poePe = () => {
      let h; if (!terra) {
        const r = on.rival && J.RIVAIS[on.rival];
        h = `<div class="mp-linha">${r ? A.medalhao(r.povo, r.k, { t: 60 }) : ''}<div><b class="nome">${T.esc(on.fase === 'terra' ? (on.nova ? 'Para onde agora?' : r.nome + ', ' + r.titulo) :
          on.fase === 'jogos' ? 'Os Jogos dos Povos' : on.fase === 'vidro' ? 'Há alguém atrás do vidro' : 'Todas as mesas vencidas')}</b><p class="miudo">${T.esc(on.fase === 'terra' ? (on.nova ?
          'Toque numa terra do mapa' : 'Ganhe e leve ' + (j.volta > 1 ? 'uma tabuleta de ouro' : T.CARTAS[r.premio] ? T.CARTAS[r.premio].nome : 'uma tabuleta') + ' e uma arca') : on.fase === 'jogos' ? S.pl(nl, 'louro', 'louros') + ' de 6 · melhor de três' : on.fase === 'vidro' ? 'Está olhando desde a primeira partida' :
          'E há uma roda mais difícil, com prêmios de ouro')}</p></div></div>
          ${on.fase === 'fim' ? `<button class="botao ouro" data-ac="roda">Começar a roda de ouro</button>` : on.nova ? '' : `<button class="botao ouro" data-ac="segue">${on.fase === 'terra' ?
            'Ir até lá' : on.fase === 'jogos' ? (j.serie ? 'Continuar a disputa' : 'Escolher o campeão') : 'Olhar de volta'}</button>`}`;
      } else {
        const f = j.terras[terra] || 0, ab = J.terraAberta(e, terra), r = J.rivais(terra)[Math.min(3, f)];
        const pr = ab && f < 4 && T.CARTAS[r.premio];
        h = `<div class="mp-terra ${pr ? 'premio' : ''}">${pr ? A.peq(r.premio, 62, { ja: 1 }) : ''}<div><b class="nome">${J.TERRAS[terra].nome}</b><p class="fala">${
          J.TERRAS[terra].linha}</p>${pr ? `<p class="mp-leva">Ganhe de ${T.esc(r.nome)} e leve <b>${T.esc(pr.nome)}</b></p>` : ''}</div></div><div class="lado-a-lado"><button class="botao menor" data-ac="longe">Ver o mar</button>${!ab ?
          `<button class="botao menor" disabled>Primeiro, ${J.TERRAS[J.porta(e)].curto}</button>` : f < 4 ? `<button class="botao ouro menor" data-ac="rival" data-r="${r.k}">Jogar com ${r.nome}</button>` :
          `<button class="botao menor" disabled>Terra vencida</button>`}</div>`;
      }
      pe.innerHTML = h;
    };
    const entra = (k, s) => { terra = k; no.dataset.terra = k; mapa.classList.add('perto'); qq('.parada').forEach(b => b.classList.toggle('aqui', b.dataset.terra === k)); poePe(); return voa(visao(k), s); };
    const longe = s => { terra = null; delete no.dataset.terra; mapa.classList.remove('perto'); poePe(); 
      const k = on.povo || (on.rival && J.RIVAIS[on.rival].povo), l = sob && PAR[k] ? PAR[k].map(a => a[1]) : [750];   // o mundo não cabe inteiro de alto quando a tela é larga: começa onde se está
      if (sob) return voa({ x: 500, y: l.reduce((a, b) => a + b, 0) / l.length, z: z0 }, s);
      // em pé: do selo da primeira terra (y 285) às letras da última (1235), tudo entre o título e o cartão; as placas têm sempre o mesmo tamanho na tela (34 px acima do ponto, 104 abaixo)
      const topo = q('.mapa-topo').offsetHeight - 26, livre = Math.max(260, pe.getBoundingClientRect().top - mapa.getBoundingClientRect().top - topo), z = Math.min(z0, Math.max(z0 * .985, (livre - 138) / 950)), sobra = livre - 138 - 950 * z; return voa({ x: 500, y: 285 + (vh / 2 - topo - 34 - sobra / 2) / z, z, solta: 1 }, s); };
    // ---------- o dedo ----------
    const dedos = new Map(); let andou = 0, dist = 0;
    mapa.addEventListener('pointerdown', ev => { alvo = null; dedos.set(ev.pointerId, [ev.clientX, ev.clientY]); andou = 0; dist = 0; });
    const move = ev => { const d = dedos.get(ev.pointerId); if (!d) return; const dx = ev.clientX - d[0], dy = ev.clientY - d[1]; andou += Math.abs(dx) + Math.abs(dy); d[0] = ev.clientX;
      d[1] = ev.clientY; if (andou < 7) return; const n = dedos.size; const v = { x: c.x - dx / c.z / n, y: c.y - dy / c.z / n, z: c.z }; if (n === 2) { const [a, b] = [...dedos.values()],
      q2 = Math.hypot(a[0] - b[0], a[1] - b[1]); if (dist) v.z = T.prende(c.z * q2 / dist, z0, 1.6); dist = q2; } c = cabe(v); poe(); };
    const solta = ev => { if (!dedos.delete(ev.pointerId)) return; dist = 0; if (terra && c.z < z0 * 1.25) longe(.4); }; window.addEventListener('pointermove', move, { passive: true });
      window.addEventListener('pointerup', solta); window.addEventListener('pointercancel', solta); limpa(() => { window.removeEventListener('pointermove', move);
      window.removeEventListener('pointerup', solta); window.removeEventListener('pointercancel', solta); });
    mapa.addEventListener('wheel', ev => { ev.preventDefault(); alvo = null; if (ev.ctrlKey || !terra) { const z = T.prende(c.z * Math.exp(-ev.deltaY * .0016), z0, 1.6);
      c = cabe({ x: c.x, y: c.y, z }); } else c = cabe({ x: c.x + ev.deltaX / c.z, y: c.y + ev.deltaY / c.z, z: c.z }); poe(); if (terra && c.z < z0 * 1.2) longe(.4); }, { passive: false });
    const arrastou = () => andou > 9; const med = () => { mede(); (terra ? entra(terra, 0) : longe(0)); }; window.addEventListener('resize', med); limpa(() => window.removeEventListener('resize', med));

    const rival = (k, tipo) => { const s = J.estado(e, k), r = J.RIVAIS[k]; if (s === 'fechada') { S.aviso(J.terraAberta(e, r.povo) ? 'Antes, vença ' + J.rivais(r.povo)[r.parada - 1].nome :
      'Primeiro, ' + J.TERRAS[J.porta(e)].curto); return; } fim({ ir: 'antes', alvo: { rival: k, tipo: tipo || (k === 'deus' ? 'vidro' : s === 'feita' ? 'livre' : 'jornada') }, terra: r.povo }); };
    ac({
      voltar: () => { if (terra) longe(.8); else fim({ ir: 'titulo' }); }, longe: () => longe(.8), terra: b => { if (!arrastou()) entra(b.dataset.p, 1); }, rival: b => { if (!arrastou()) rival(b.dataset.r); },
      segue: () => { if (on.fase === 'terra') entra(on.povo, 1); else if (on.fase === 'jogos') jogos(); else rival(on.rival); }, ilha: () => { if (arrastou()) return; if (ja) jogos();
        else S.aviso('Os seis campeões primeiro. Faltam ' + (6 - J.terrasFeitas(e)) + '.'); },
      roda: async () => { if (await S.pergunta({ titulo: 'A roda de ouro?', texto: 'As mesmas mesas, adversários mais fortes, e cada vitória nova traz uma tabuleta dourada. O que é seu continua seu.',
        sim: 'Rodar!', nao: 'Ainda não', icone: 'estrela' })) { J.viraRoda(e); T.Guarda.grava(); fim({ ir: 'jornada' }); } },
    });
    const jogos = async () => { const k = await S.sobre('jogos'); if (k) fim({ ir: 'antes', alvo: { rival: J.campeao(k).k, tipo: 'jogos' }, terra: null }); };
    mede(); const ini = o.terra || (o.andou && !o.abriu ? o.andou : null); if (ini) { mapa.classList.add('perto'); entra(ini, 0); if (o.andou) setTimeout(() => S.som('estrada'), 700); } else longe(0);
    requestAnimationFrame(() => { if (vivo) { mede(); if (terra) entra(terra, 0); else longe(0); if (o.abriu) S.aviso(o.abriu); } });
    t.tecla = ev => { if (ev.key === 'Enter') { const b = pe.querySelector('.botao.ouro'); if (b) b.click(); } };
  });

  // ------------------------------ os Jogos dos Povos: que campeão? ------------------------------
  S.registra('jogos', { fundo: 'veu', titulo: 'Jogos dos Povos' }, ({ no, ac, fim }) => {
    const e = g(), j = e.jornada;
    no.innerHTML += `<div class="painel jg rola"><button class="rodela aj-x" data-ac="voltar" aria-label="Fechar">${
      A.icone('fechar')}</button><h2 class="nome">Os Jogos dos Povos</h2><p>Seis campeões, melhor de três, na ordem que você quiser.</p>
      <div class="jg-l">${J.ORDEM.map(k => { const r = J.campeao(k), f = j.jogos[k], s = j.serie && j.serie.povo === k ? j.serie : null;
        return `<button data-ac="vai" data-p="${k}" class="${f ? 'feita' : ''}" ${f || (j.serie && !s) ? 'disabled' : ''}>${A.medalhao(k, r.k, { t: 76, classe: f ? '' : 'bronze' })}<b class="nome">${
        r.nome}</b><small>${f ? 'louro ganho' : s ? s.v + ' a ' + s.d : T.POVOS[k].nome}</small></button>`; }).join('')}</div>${j.serie ? `<p class="miudo">Termine a disputa com ${
        J.campeao(j.serie.povo).nome} antes de chamar outro.</p>` : ''}</div>`;
    ac({ voltar: () => fim(null), vai: b => fim(b.dataset.p) });
  });

  // ------------------------------ antes da partida ------------------------------
  // um prêmio na mesa, em figura
  S.premio = (x, w) => {
    w = w || 62; const id = x.id; if (x.t === 'tabuleta' || x.t === 'reliquia' || (x.t === 'dourada' && id)) return A.peq(id, w, { ouro: x.t === 'dourada', ja: 1 });
    if (x.t === 'dourada') return `<span class="tab-peq verso ouro" style="--w:${w}px">${A.verso(x.povo)}</span>`; if (x.t === 'arca') { const tp = x.tipo || (x.arca && x.arca.tipo) || 'madeira'; return `<img class="fig-arca" src="arte/telas/arca-${tp}.webp" alt="" draggable="false">`; }   // (a própria arca da mesa, fotografada)
    if (x.t === 'caixa') return A.caixa(x.povo); if (x.t === 'louro') return A.louro(x.povo); if (x.t === 'colar') return `<span class="fig-colar">${S.colar(2, 2)}</span>`;
      return `<span class="fig-po">${A.icone('po')}</span>`;
  };
  S.registra('antes', { fundo: 'madeira', titulo: 'Antes da partida' }, ({ no, o, ac, fim, q, t }) => {
    const e = g(); let alvo = Object.assign({}, o.alvo), p = J.partida(e, alvo); const r = J.RIVAIS[alvo.rival], casa = J.regraDaCasa(p.casa), s = e.jornada.serie, perdeu = e.jornada.venceu[r.k] > 0;
    no.style.setProperty('--cor', A.cor(r.povo)); if (r.k === 'deus') no.classList.add('do-vidro'); S.musica(r.k === 'deus' ? 'vidro' : r.campeao ? 'campeao' : r.povo);
    const dz = r.k === 'velho' ? null : J.dizem(e, p);
    const conf = () => { const b = K.baralho(e, p.baralho), c = b ? K.confere(b.cartas) : 'Você ainda não tem um baralho.'; return { b, c }; };
    const deck = () => { const { b, c } = conf(); return `<span class="sel-povo" style="--cor:${A.cor(b ? b.povo : 'romano')}">${A.selo(b ? b.povo :
      'romano')}</span><span class="sel-txt"><b class="nome">${T.esc(b ? b.nome : 'Sem baralho')}</b><small>${c === true ? T.POVOS[b.povo].nome + ' · toque para trocar' : T.esc(c)}</small></span>${
      A.icone('adiante')}`; };
    no.innerHTML += `<i class="aura" aria-hidden="true"></i><button class="rodela an-volta" data-ac="voltar" aria-label="Voltar">${A.icone('voltar')}</button>
      <div class="an-corpo rola"><div class="an-quem">${A.medalhao(r.povo, r.k, { t: 156 })}<h1 class="nome ouro-batido">${T.esc(r.nome)}</h1>${r.titulo ? `<p class="an-tit">${T.esc(r.titulo)}</p>` :
        ''}<p class="miudo">${T.esc(r.taverna)}</p></div>
      <blockquote class="balao"><p>${T.esc(T.Falas.diz(r.k, perdeu ? 'volta' : 'ola'))}</p></blockquote>
      <div class="an-dados"><div><small>Força</small>${S.forca(p.forca)}</div>${p.tipo === 'jogos' ? `<div><small>Melhor de três</small><b class="nome">${s ? s.v + ' a ' + s.d : '0 a 0'}</b></div>` :
        `<div class="an-jeito"><p>${T.esc(r.linha)}</p></div>`}</div>
      ${casa ? `<div class="an-casa"><span class="fita">${T.esc(casa.nome)}</span><p>Regra da casa: ${T.esc(casa.texto)}</p></div>` : ''}
      ${dz ? `<p class="an-dizem"><i></i>${T.esc(dz.txt)}</p>` : ''}
      <div class="an-aposta tabua"><small class="nome">${p.primeira ? 'Se você vencer' : 'Cada partida deixa'}</small><div>${p.aposta.map(x => `<figure>${S.premio(x)}<figcaption>${
        T.esc(x.txt)}</figcaption></figure>`).join('')}</div></div></div>
      <div class="pe an-pe"><button class="seletor" data-ac="deck">${deck()}</button><button class="botao ouro" data-ac="joga">Sentar à mesa</button></div>`;
    const joga = () => { const { c } = conf(); if (c !== true) { S.aviso(c + ' Ajuste o baralho antes.'); return; } fim({ ir: 'mesa', partida: p, alvo }); };
    ac({ voltar: () => fim({ ir: o.volta || 'jornada', terra: r.k === 'deus' || alvo.tipo === 'jogos' ? null : r.povo }), joga, deck: async () => { const x = await S.sobre('qualbaralho', {
      id: p.baralho }); if (!x) return; if (x.ir) return fim(Object.assign({ depois: { ir: 'antes', alvo, volta: o.volta } }, x)); alvo.baralho = x.id; e.ativo = x.id; T.Guarda.grava();
      p = J.partida(e, alvo); q('.seletor').innerHTML = deck(); } });
    t.tecla = ev => { if (ev.key === 'Enter') joga(); };
  });
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
