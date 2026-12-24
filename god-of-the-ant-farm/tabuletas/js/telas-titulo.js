'use strict';
// ============================================================
//  A abertura: o título por cima da mesa, a escolha do primeiro
//  baralho, os ajustes e a página do «como se joga».
// ============================================================
(function (T) {
  const S = T.Telas, A = T.TelasArte, K = T.Colecao, J = T.Jornada, g = () => T.Guarda.g;

  // ------------------------------ o título ------------------------------
  S.registra('titulo', { fundo: 'cena', titulo: 'Tabuletas', musica: 'titulo' }, ({ no, ac, fim }) => {
    const e = g(), novo = !e.jornada.povo, onde = J.onde(e), novas = Object.keys(e.novas).length;
    const espera = !novo && T.Mesa && T.Mesa.retomavel && T.Mesa.retomavel(e.onde) ? { nome: (J.RIVAIS[e.onde.partida.rival] || {}).nome, r: e.onde.r, gloria: e.onde.gloria } : null;
    if (T.Guarda.recado) { const r = T.Guarda.recado; T.Guarda.recado = ''; setTimeout(() => S.aviso(r), 900); }
    const placa = (ic, ir, txt, selo) => `<button class="placa" data-ac="${ir}">${A.icone(ic)}<span>${txt}</span>${selo ? `<b class="conta">${selo}</b>` : ''}</button>`;
    no.innerHTML += `<div class="t-nome"><h1 class="nome ouro-batido" aria-label="Tabuletas">${[...'TABULETAS'].map((l, i) => `<i style="--i:${i}">${
      l}</i>`).join('')}</h1><div class="risco"></div><p class="fala">Deuses na mão, glória na mesa.</p></div>
      <button class="rodela t-ajustes" data-ac="ajustes" aria-label="Ajustes">${A.icone('ajustes')}</button>
      <div class="t-pe">
        ${espera ? `<button class="botao ouro t-jogar t-volta" data-ac="volta"><span>Voltar à mesa de ${T.esc(espera.nome)}<small>Rodada ${espera.r}, ${espera.gloria[0]} a ${espera.gloria[1]}. O Velho não deixou ninguém mexer.</small></span></button>` : ''}
        <button class="botao ${espera ? 'menor' : 'ouro'} t-jogar" data-ac="jogar"><span>${novo ? 'Jogar' : espera ? 'Jornada' : 'Continuar'}<small>${T.esc(novo ? 'O Velho Taverneiro já puxou o banco' : onde.texto)}</small></span></button>
        ${e.arcas.length ? `<button class="t-arca" data-ac="arca">${A.icone('arca')}<span>${e.arcas.length === 1 ? 'Há uma arca por abrir' : 'Há ' + e.arcas.length + ' arcas por abrir'}</span></button>` : ''}
        ${novo ? `<button class="t-pula" data-ac="pula">Já sei jogar</button>` : `<nav class="t-placas">${placa('mapa', 'jornada', 'Jornada')}${placa('mesa', 'livre', 'Partida livre')}${
          placa('tabuletas', 'album', 'Álbum', novas > 99 ? '99+' : novas)}${placa('baralho', 'baralho', 'Baralho')}</nav>`}
      </div>`;
    const vai = ir => () => fim({ ir }); ac({ jogar: vai('jogar'), volta: vai('volta'), jornada: vai('jornada'), livre: vai('livre'), album: vai('album'), baralho: vai('baralho'), arca: vai('arca'), pula: () => fim({
      ir: 'escolha' }), ajustes: async () => { const r = await S.sobre('ajustes'); if (r && r.ir) fim(r); } });
  });

  // ------------------------------ o primeiro baralho ------------------------------
  const JEITO = {
    romano: ['Marcham juntos', 'Cada rodada vencida deixa a próxima mais forte. Para quem gosta de crescer sem parar.'], grego: ['Enganam com classe',
      'Heróis em bando, truques e o oráculo que espia. Para quem gosta de surpreender.'],
    egipcio: ['Voltam sempre', 'O que cai retorna do submundo. Para quem tem paciência e um plano.'], nordico: ['Batem com força', 'Martelo, lobo e apostas em dobro. Para quem gosta de barulho.'],
    asteca: ['Dão para receber', 'Entregam uma ao fogo e a outra vira um sol. Para quem não tem medo.'], classico: ['Mudam as regras', 'Trocam a oferenda, o poder, o destino. Para quem gosta de mexer na mesa.'],
  };
  J.JEITO = JEITO;
  const ESTRELAS = p => K.primeira(p).filter(id => ['unica', 'lendaria'].includes(T.CARTAS[id].rar)).slice(0, 3);
  S.registra('escolha', { fundo: 'madeira', titulo: 'O seu primeiro baralho', musica: 'album' }, ({ no, o, ac, fim, q, qq, t }) => {
    const L = o.dois || K.SEIS;                                // (o.dois: o segundo povo, na terceira vitória: escolhe-se um de dois)
    no.innerHTML += `<div class="e-topo"><h1 class="nome ouro-batido">${o.dois ? 'Um segundo povo!' : 'Qual povo é o seu?'}</h1><p class="miudo">${o.dois ? 'Três vitórias. O Velho põe duas caixas na mesa: leve uma.' : 'Os outros cinco se ganham na Jornada.'}</p></div>
      <div class="e-fila rola-x ${o.dois ? 'dois' : ''}">${L.map(p => { const [l] = [ESTRELAS(p)], M = T.Regra && T.Regra.MILAGRES && T.Regra.MILAGRES[p]; return `<article class="painel e-povo" data-povo="${p}" style="--cor:${A.cor(p)}">
        <div class="e-leque">${[l[1], l[0], l[2]].map((id, i) => A.peq(id, 112, { classe: 'l' + i })).join('')}</div><span class="fita">${T.POVOS[p].nome}</span><h2 class="nome">${
          JEITO[p][0]}</h2><p>${JEITO[p][1]}</p>${M ? `<p class="e-milagre"><b class="nome">${T.esc(M.nome)}</b>Uma vez por partida, ${T.esc(M.texto.replace(/^em segredo: /, 'em segredo: '))}</p>` :
          ''}</article>`; }).join('')}</div>
      <div class="e-pontos">${L.map(p => `<button data-ac="vai" data-p="${p}" aria-label="${T.POVOS[p].nome}" style="--cor:${A.cor(p)}">${A.selo(p)}</button>`).join('')}</div>
      <div class="pe"><button class="botao ouro" data-ac="quero"><span>${o.dois ? 'Levar os' : 'Jogar com os'} <em></em></span></button></div>`;
    const fila = q('.e-fila'), arts = qq('.e-povo'); let i = 0;
    const marca = k => { i = k; arts.forEach((a, j) => a.classList.toggle('viva', j === k)); qq('.e-pontos button').forEach((b, j) => b.classList.toggle('viva', j === k)); q('.pe ' +
      'em').textContent = T.POVOS[L[k]].nome; };
    // na tela larga os seis cabem lado a lado: escolhe-se tocando, não rolando
    const cabem = () => fila.scrollWidth <= fila.clientWidth + 4, olha = () => {
      if (cabem()) { if (!q('.viva')) marca(0); return; } const m = fila.scrollLeft + fila.clientWidth / 2; let k = 0, d = 1e9;
      arts.forEach((a, j) => { const x = Math.abs(a.offsetLeft + a.offsetWidth / 2 - m); if (x < d) { d = x; k = j; } }); if (k !== i || !q('.viva')) marca(k);
    };
    const ate = k => { k = T.prende(k, 0, L.length - 1); if (cabem()) return marca(k); const a = arts[k]; fila.scrollTo({ left: a.offsetLeft + a.offsetWidth / 2 - fila.clientWidth / 2, behavior: S.calmo() ? 'auto' : 'smooth' }); };
    fila.addEventListener('scroll', olha, { passive: true }); requestAnimationFrame(olha); fila.addEventListener('click', e => { const a = e.target.closest('.e-povo'); if (a) ate(arts.indexOf(a)); });
    ac({ vai: b => ate(L.indexOf(b.dataset.p)), quero: () => fim({ povo: L[i] }) });
    t.tecla = ev => { if (ev.key === 'ArrowRight') ate(i + 1); else if (ev.key === 'ArrowLeft') ate(i - 1); else if (ev.key === 'Enter') fim({ povo: L[i] }); };
  });

  // ------------------------------ os ajustes ------------------------------
  // o que se escolheu passa para quem usa: o som, a cena, as telas
  S.aplica = () => {
    const a = g().ajustes; if (T.Som && T.Som.volume) T.tenta('telas.volume', () => T.Som.volume({ musica: a.musica, efeitos: a.efeitos }));
    if (S.temCena()) T.tenta('telas.qualidade', () => { T.Cena.qualidade = a.qualidade; }); S.raiz().classList.toggle('calmo', S.calmo()); T.diz('ajustes', a);
  };
  S.registra('ajustes', { fundo: 'veu', titulo: 'Ajustes' }, ({ no, ac, fim, qq, q, limpa }) => {
    const guardado = () => (T.Guarda.semLugar ? 'Este aparelho não deixa guardar: o progresso vale só enquanto a página estiver aberta.' : T.Guarda.nuvem === 'tem' ? 'O seu progresso fica neste aparelho e na sua conta: continua onde você abrir.'
      : T.Guarda.nuvem === 'procura' ? 'Guardado neste aparelho. A procurar a sua conta…' : T.Guarda.nuvem === 'falhou' ? 'Guardado só neste aparelho: a conta não respondeu. <button class="liga" data-ac="conta">Tentar de novo</button>' : 'O seu progresso fica guardado neste aparelho.');
    const a = g().ajustes, Q = [['auto', 'Sozinha'], [0, 'Leve'], [1, 'Média'], [2, 'Alta']];
    const corre = (k, ic, txt) => `<label class="corre"><span>${A.icone(ic)}${txt}</span><input type="range" min="0" max="100" step="5" value="${Math.round(a[k] * 100)}" data-k="${k}" style="--v:${
      Math.round(a[k] * 100)}%"></label>`;
    const chave = (k, ic, txt, por) => `<button class="chave" role="switch" aria-checked="${!!a[k]}" data-ac="chave" data-k="${k}"><span>${A.icone(ic)}<em>${txt}<small>${por}</small></em></span><i></i></button>`;
    no.innerHTML += `<div class="painel aj rola"><button class="rodela aj-x" data-ac="voltar" aria-label="Fechar">${A.icone('fechar')}</button><h2 class="nome">Ajustes</h2>
      ${corre('musica', 'musica', 'Música')}${corre('efeitos', 'som', 'Efeitos')}<div class="risco"></div>
      ${chave('rapido', 'raio', 'Espetáculo rápido', 'Tudo acontece, em menos tempo')}${chave('calmo', 'calma', 'Menos movimento', 'A câmera quieta, os brilhos mansos')}
      <div class="aj-q"><span>${A.icone('estrela')}Beleza da imagem</span><div>${Q.map(([v, t]) => `<button data-ac="q" data-v="${v}" class="${String(a.qualidade) === String(v) ? 'viva' : ''}">${
        t}</button>`).join('')}</div></div><div class="risco"></div>
      <div class="lado-a-lado"><button class="botao menor" data-ac="ajuda">Como se joga</button><button class="botao menor cera" data-ac="zera">Começar de novo</button></div>
      <p class="miudo aj-guarda">${guardado()}</p></div>`;
    qq('input[type=range]').forEach(r => { r.addEventListener('input', () => { r.style.setProperty('--v', r.value + '%'); a[r.dataset.k] = r.value / 100; S.aplica(); });
      r.addEventListener('change', () => { T.Guarda.grava(); if (r.dataset.k === 'efeitos') S.som('gloria'); }); });
    const diz = () => { const p = q('.aj-guarda'); if (p) p.innerHTML = guardado(); }; limpa(T.ouve('guarda', diz));
    ac({ conta: () => { T.Guarda.tentaNuvem().then(diz); diz(); }, voltar: () => fim(null), chave: b => { const k = b.dataset.k; a[k] = !a[k]; b.setAttribute('aria-checked', a[k]); S.aplica(); T.Guarda.grava();
      }, q: b => { a.qualidade = b.dataset.v === 'auto' ? 'auto' : +b.dataset.v; qq('.aj-q button').forEach(x => x.classList.toggle('viva', x === b)); S.aplica(); T.Guarda.grava(); },
      ajuda: async () => { const r = await S.sobre('ajuda'); if (r && r.ir) fim(r); },
      zera: async () => {
        if (!await S.pergunta({ titulo: 'Começar de novo?', texto: 'As tabuletas, a Jornada e os baralhos deste jogo se apagam.', sim: 'Quero apagar', nao: 'Deixa como está', cera: 1, icone: 'lixo' })) return;
        const c = K.conta(g()); if (!await S.pergunta({ titulo: 'Tem certeza mesmo?', texto: 'São ' + S.pl(c.tem, 'tabuleta', 'tabuletas') + ' e ' + S.pl(g().contas.vitorias, 'vitória',
          'vitórias') + '. Depois disto não há como voltar.', sim: 'Apagar tudo', nao: 'Não, guarda!', cera: 1, icone: 'lixo' })) return;
        T.Guarda.recomeca(); fim({ ir: 'titulo', novo: 1 });
      } });
  });

  // ------------------------------ como se joga, numa página ------------------------------
  S.registra('ajuda', { fundo: 'veu', titulo: 'Como se joga' }, ({ no, ac, fim }) => {
    const L = [['mesa', 'Uma oferenda no altar', 'Sete rodadas. Em cada uma, os dois escolhem uma tabuleta e viram juntos. A mais forte leva a oferenda e a glória dela.'], ['raio',
      'Cada mito tem um poder', 'O raio corta a outra ao meio, a maré dobra a rodada, a égide apaga o poder. A mesa mostra cada número que muda, e por quê.'],
      ['chama', 'A chama', 'Você ganha uma por rodada. Gaste no braseiro: a tabuleta acesa ganha força ou um poder a mais.'], ['estrela', 'O milagre',
        'Uma vez por partida, o seu povo intervém. Guarde para a hora boa. Só não guarde demais.'], ['taca', 'O nó',
        'Está ganhando? Puxe o nó: quem vencer leva duas vezes o pó e as contas. O outro aceita, ou se levanta e a partida é sua. Quem perde não paga nada.'], ['tabuletas', 'Quem ganha',
        'Quem tem mais glória no fim das sete. Se der igual, cada um vira a de cima do monte: a mais forte resolve.']];
    no.innerHTML += `<div class="painel aj rola"><button class="rodela aj-x" data-ac="voltar" aria-label="Fechar">${A.icone('fechar')}</button><h2 class="nome">Como se joga</h2><ol class="regras">${
      L.map(([i, t, x]) => `<li><span class="lacre">${A.icone(i)}</span><div><b class="nome">${t}</b><p>${x}</p></div></li>`).join('')}</ol>
      <button class="botao ouro menor" data-ac="licao">Aprender jogando</button></div>`;
    ac({ voltar: () => fim(null), licao: () => fim({ ir: 'licao' }) });
  });
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
