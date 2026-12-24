'use strict';
// ============================================================
//  Os baralhos: a prateleira das caixas e a mesa de montar. Em cima, as
//  vinte; no meio, o molde (quantas de cada raridade ainda cabem) e a
//  escada das forças; embaixo, o que é seu. Tudo se guarda sozinho.
// ============================================================
(function (T) {
  const S = T.Telas, A = T.TelasArte, K = T.Colecao, g = () => T.Guarda.g, C = id => T.CARTAS[id];
  // um baralho pede dezesseis do povo dele (as outras quatro podem vir de fora)
  const MINIMO = K.MOLDE.total - K.MOLDE.viajantes, faltaPovo = (e, p) => { const n = K.conta(e, p).tem, q = T.POVOS[p]; return n < MINIMO ? `Você tem ${n} de ${MINIMO} ${q.de.replace(/^d/, 'd')}. As outras estão nas mesas e nas arcas desse povo.` :
    `As ${n} ${q.de} ainda não enchem o molde: há raras demais e comuns de menos.`; };
  S.registra('baralho', { fundo: 'madeira', titulo: 'Baralhos', musica: 'album' }, ({ no, o, ac, fim, q }) => {
    const e = g(), dep = o.depois; let menu = null;
    const poe = () => {
      no.innerHTML = `${S.topo('Baralhos')}<div class="bl rola">${e.baralhos.map(b => { const c = K.confere(b.cartas) === true, at = b.id === e.ativo;
        return `<article class="tabua bl-b ${at ? 'viva' : ''}" style="--cor:${A.cor(b.povo)}"><button class="bl-abre" data-ac="edita" data-id="${b.id}">${S.leque(b,
        66)}<span class="bl-t"><b class="nome">${T.esc(b.nome)}</b><small class="${c ? '' : 'falta'}">${T.esc(S.estadoDe(b))}</small>${at ? '<em class="fita">Na sua mão</em>' : ''}</span></button>
        <div class="bl-m">${at || !c ? '' : `<button data-ac="usa" data-id="${b.id}">${A.icone('certo')}<span>Usar</span></button>`}<button data-ac="edita" data-id="${b.id}">${
          A.icone('lapis')}<span>Mexer</span></button><button data-ac="copia" data-id="${b.id}">${A.icone('mais')}<span>Copiar</span></button>${e.baralhos.length > 1 ?
          `<button data-ac="apaga" data-id="${b.id}">${A.icone('lixo')}<span>Desmanchar</span></button>` : ''}</div></article>`; }).join('')}
        ${menu ? `<div class="painel bl-novo"><h2 class="nome">De que povo?</h2><div class="bl-povos">${K.SEIS.map(p => { const n = K.conta(e, p).tem, dá = K.confere(K.montaMeu(e, p).cartas) === true;
          return `<button data-ac="cria" data-p="${p}" style="--cor:${A.cor(p)}">${A.medalhao(p, null, { t: 64, classe: dá ? '' : 'ferro' })}<b class="nome">${T.POVOS[p].nome}</b><small>${dá ? S.pl(n,
          'tabuleta', 'tabuletas') : n + ' de ' + MINIMO}</small></button>`; }).join('')}</div></div>` : ''}</div>
        <div class="pe"><button class="botao ${menu ? '' : 'ouro'}" data-ac="novo">${menu ? 'Deixa para depois' : 'Baralho novo'}</button></div>`; A.liga(no);
    };
    ac({ voltar: () => fim(dep || { ir: 'titulo' }), novo: () => { if (e.baralhos.length >= K.MAX_BARALHOS) { S.aviso('A prateleira está cheia: ' + K.MAX_BARALHOS + ' baralhos.'); return;
      } menu = !menu; poe(); const n = q('.bl-novo'); if (n) n.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); },
      cria: b => { const p = b.dataset.p, m = K.montaMeu(e, p); if (K.confere(m.cartas) !== true) { S.aviso(faltaPovo(e, p), { classe: 'baixo' }); return; } const x = K.novoBaralho(e, { povo: p, cartas: m.cartas, hora: Date.now() }); T.Guarda.grava(); fim({ ir: 'edita', id: x.id, depois: dep });
        }, edita: b => fim({ ir: 'edita', id: b.dataset.id, depois: dep }),
      usa: b => { e.ativo = b.dataset.id; T.Guarda.grava(); poe(); }, copia: b => { const d = K.baralho(e, b.dataset.id); if (!K.novoBaralho(e, { povo: d.povo, cartas: d.cartas,
        nome: (d.nome + ' II').slice(0, 24), hora: Date.now() })) S.aviso('A prateleira está cheia: ' + K.MAX_BARALHOS + ' baralhos.'); T.Guarda.grava(); poe(); },
      apaga: async b => { const d = K.baralho(e, b.dataset.id); if (await S.pergunta({ titulo: 'Desmanchar?', texto: '«' + d.nome + '» sai da prateleira. As tabuletas voltam para o Álbum.',
        sim: 'Desmanchar', nao: 'Fica', cera: 1, icone: 'lixo' })) { K.apagaBaralho(e, d.id, Date.now()); T.Guarda.grava(); poe(); } } }); poe();
  });

  // ------------------------------ a mesa de montar ------------------------------
  S.registra('edita', { fundo: 'madeira', titulo: 'Montar o baralho', musica: 'album' }, ({ no, o, ac, fim, q, qq, limpa }) => {
    const e = g(), b = K.baralho(e, o.id), largo = innerWidth > 820; let l = b.cartas.slice(), povo = b.povo, aba = povo, ordem = 'forca';
    const W = largo ? Math.min(92, Math.floor((innerWidth * .46 - 90) / 5)) : Math.floor((innerWidth - 24 - 9 * 4) / 10), cols = largo ? 5 : 4,
      w2 = largo ? Math.floor((innerWidth * .5 - 70 - cols * 8) / cols) : Math.floor((innerWidth - 24 - (cols - 1) * 8) / cols), wp = largo ? W : Math.floor((innerWidth - 24 - 6 * 6) / 6.6);
    no.innerHTML = `<header class="topo"><button class="rodela" data-ac="voltar" aria-label="Voltar">${A.icone('voltar')}</button><label class="ed-nome"><input maxlength="24" value="${
      T.esc(b.nome)}" aria-label="O nome do baralho" enterkeyhint="done" autocomplete="off" spellcheck="false">${A.icone('lapis')}</label><b class="ed-n nome"></b></header>
      <div class="ed"><div class="ed-a tabua"><div class="ed-vinte rola-x"></div><div class="ed-molde"></div></div><div class="ed-b"><nav class="selos rola-x">${
        K.SEIS.concat(K.dePovo('formigas').some(id => K.tem(e, id)) ? ['formigas'] : []).map(p => `<button data-ac="aba" data-p="${p}" data-som="pagina" style="--cor:${A.cor(p)}" aria-label="${
        T.POVOS[p].nome}">${A.selo(p)}</button>`).join('')}</nav><div class="ed-poco rola"></div></div></div>
      <div class="pe ed-pe"><span class="miudo ed-diz"></span><button class="botao menor" data-ac="monta">${A.icone('varinha')}<span>Monta para mim</span></button></div>`;
    const guarda = () => { K.guardaBaralho(e, b.id, { cartas: l, nome: q('.ed-nome input').value }, Date.now()); T.Guarda.grava(); }, poder = x => C(x).f + (K.dourada(e, x) ? 1 : 0);
    const poeCima = () => {
      povo = l.length ? K.povoDe(l) : aba; const c = K.contas(l, povo), M = K.MOLDE, ord = l.slice().sort((x, y) => poder(x) - poder(y) || (x < y ? -1 : 1)), conf = K.confere(l), V = q('.ed-vinte'), roll = V.scrollLeft;
      V.innerHTML = ord.map(id => `<button data-ac="tira" data-id="${id}" data-som="tabuleta" aria-label="Tirar ${T.esc(C(id).nome)}">${A.peq(id, wp, { ouro: K.dourada(e,
        id) })}</button>`).join('') + Array.from({ length: Math.max(0, 20 - l.length) }, () => `<span class="tab-peq vazia" style="--w:${wp}px"></span>`).join(''); A.liga(V); V.scrollLeft = roll;
      const curva = Array.from({ length: 10 }, (_, i) => l.filter(id => (i === 9 ? poder(id) >= 10 : poder(id) === i + 1)).length), mx = Math.max(4, ...curva);
      q('.ed-molde').innerHTML = `<div class="ed-pinos">${[['unica', 'Única'], ['lendaria', 'Lendárias'], ['rara', 'Raras'], ['incomum', 'Incomuns']].map(([r, n]) => `<span class="${c[r] > M[r] ?
        'demais' : ''}">${S.pinos(c[r], M[r], r)}<small>${n}</small></span>`).join('')}<span class="viaj">${S.pinos(c.viajantes, M.viajantes,
        'viaj')}<small>De fora</small></span></div><div class="ed-curva" role="img" aria-label="Quantas de cada força">${curva.map((n, i) => `<span style="--h:${n / mx}"><i></i><small>${
        i + 1}</small></span>`).join('')}<em>força</em></div>`;
      q('.ed-n').innerHTML = `${l.length}<small>/20</small>`; q('.ed-n').classList.toggle('certo', conf === true); q('.ed-diz').textContent = conf === true ? 'Pronto para a mesa.' : conf;
        q('.ed-diz').classList.toggle('falta', conf !== true);
    };
    const poeBaixo = () => {
      qq('.selos button').forEach(x => x.classList.toggle('viva', x.dataset.p === aba)); const v = q('.selos .viva'); if (v) v.scrollIntoView({ inline: 'center', block: 'nearest' });
      const m = K.dePovo(aba).filter(id => K.tem(e, id)).sort((x, y) => K.RARIDADES.indexOf(C(y).rar) - K.RARIDADES.indexOf(C(x).rar) || poder(y) - poder(x)), P = q('.ed-poco');
      P.innerHTML = m.length ? `<p class="miudo ed-regra">Vinte tabuletas, dezesseis ao menos do mesmo povo. Os losangos dizem quantas raras ainda cabem.</p><div class="al-g" style="--w:${w2}px">${m.map(id => `<button class="al-c" data-ac="poe" data-id="${id}" data-som="tabuleta" aria-label="${T.esc(C(id).nome)}">${
        A.peq(id, w2, { ouro: K.dourada(e, id) })}<i class="marcada">${A.icone('certo')}</i></button>`).join('')}</div>` : `<p class="al-nada fala">Nenhuma tabuleta ${
        T.POVOS[aba].de} ainda. A Jornada resolve.</p>`; A.liga(P); marca();
    };
    const marca = () => qq('.ed-poco .al-c').forEach(x => { const id = x.dataset.id, tem = l.includes(id); x.classList.toggle('tem', tem); x.classList.toggle('nao', !tem && K.cabe(l, id,
      l.length ? povo : null) !== true); });
    // um toque põe ou tira; segurar mostra de perto
    let segura = null, segurou = false; const perto = id => { segurou = true; S.vibra(15); S.carta(id, { ids: null }); };
    no.addEventListener('pointerdown', ev => { segurou = false; const x = ev.target.closest('[data-id]'); clearTimeout(segura); if (x) segura = setTimeout(() => perto(x.dataset.id), 420); });
      for (const n of ['pointerup', 'pointercancel', 'pointerleave']) no.addEventListener(n, () => clearTimeout(segura)); for (const s of ['.ed-poco', '.ed-vinte']) q(s).addEventListener('scroll',
      () => clearTimeout(segura), { passive: true }); no.addEventListener('contextmenu', ev => ev.preventDefault()); limpa(() => clearTimeout(segura));
    const nome = q('.ed-nome input'); nome.addEventListener('change', guarda); nome.addEventListener('keydown', ev => { if (ev.key === 'Enter') nome.blur(); });
    ac({ voltar: () => { guarda(); fim(o.direto && o.depois || { ir: 'baralho', depois: o.depois }); }, aba: x => { aba = x.dataset.p; poeBaixo(); q('.ed-poco').scrollTop = 0; },
      tira: x => { if (segurou) return; l = l.filter(id => id !== x.dataset.id); guarda(); poeCima(); marca(); }, poe: x => { if (segurou) return; const id = x.dataset.id;
        if (l.includes(id)) l = l.filter(y => y !== id); else { const c = K.cabe(l, id, l.length ? povo : null); if (c !== true) { S.aviso(c); return; } l.push(id); } guarda(); poeCima(); marca(); },
      monta: () => { const antes = l.slice(), m = K.montaMeu(e, aba === 'formigas' ? povo : aba); if (K.confere(m.cartas) !== true) { S.aviso(faltaPovo(e, m.povo), { classe: 'baixo' }); return; } l = m.cartas; guarda(); poeCima(); marca(); S.som('arca.sobem'); const d = q('.ed-diz');
        if (antes.length && antes.slice().sort().join() !== l.slice().sort().join()) { d.innerHTML = '<button class="desfaz" data-ac="desfaz">Desfazer</button>'; o._antes = antes;
        } }, desfaz: () => { if (o._antes) { l = o._antes; o._antes = null; guarda(); poeCima(); marca(); } } });
    poeCima(); poeBaixo(); if (!e.visto.montar) { e.visto.montar = 1; T.Guarda.grava(); setTimeout(() => S.aviso('Toque para pôr ou tirar. Segure para ver de perto.', { classe: 'baixo' }), 700); }
  });
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
