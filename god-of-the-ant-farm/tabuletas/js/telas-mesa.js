'use strict';
// ============================================================
//  Em volta da mesa: o resultado, a partida livre e a troca de baralho.
// ============================================================
(function (T) {
  const S = T.Telas, A = T.TelasArte, K = T.Colecao, J = T.Jornada, g = () => T.Guarda.g;

  // por que acabou assim, numa linha
  const POR = {
    gloria: ['A sua glória foi maior no fim da mesa.', 'A glória de % foi maior no fim da mesa.'],
    destino: ['Empatou, e a tabuleta do destino ficou do seu lado.', 'Empatou, e a tabuleta do destino ficou do lado de %.'],
    recusa: ['Você dobrou, e % preferiu a porta.', '% dobrou, e você preferiu a porta.'],
    desiste: ['% se levantou antes do fim.', 'Você se levantou antes do fim.'],
  };
  const NOVA = { tabuleta: 'Tabuleta nova', reliquia: 'Uma relíquia', caixa: 'A caixa de um povo', dourada: 'Folha de ouro', arca: 'Uma arca', louro: 'Um louro' };
  const legenda = x => {
    if (x.t === 'caixa') return ['A caixa ' + T.POVOS[x.povo].de, S.pl(x.novas.length, 'tabuleta nova', 'tabuletas novas') + ' e um baralho'];
    if (x.t === 'louro') return ['O louro ' + T.POVOS[x.povo].de, J.jogosFeitos(g()) + ' de 6']; if (x.t === 'arca') return [K.ARCAS[x.arca.tipo].nome, x.arca.de === 'colar' ? 'O colar se fechou' : 'Para abrir agora'];
    const c = T.CARTAS[x.id]; return [c.nome, x.t === 'dourada' ? 'Agora em ouro: +1 de força' : x.nova ? NOVA[x.t] : 'Repetida: +' + x.po + ' de pó'];
  };
  // o: { partida, res: { vence, gloria, por, conta }, r: o que o T.Jornada.recebe devolveu }
  S.registra('resultado', { fundo: 'cena', titulo: 'O resultado' }, ({ no, o, ac, fim, limpa, q, qq, t }) => {
    const { partida: p, res, r } = o, v = r.venceu, riv = J.RIVAIS[p.rival], [a, b] = res.gloria || [0, 0], cx = res.conta || {}, grandes = r.premios.filter(x => NOVA[x.t]),
      po = r.premios.filter(x => x.t === 'po').reduce((s, x) => s + x.n, 0);
    const colar = r.premios.find(x => x.t === 'colar'), serie = r.premios.find(x => x.t === 'serie'), abre = r.premios.filter(x => x.t === 'abre'), mel = cx.melhor && T.CARTAS[cx.melhor.id ||
      cx.melhor] ? (cx.melhor.id ? cx.melhor : { id: cx.melhor }) : null, arcas = g().arcas.length;
    const nos = r.nos > 1 && v ? r.nos : 0, medida = v ? '' : J.medida(p, res), prox = v && p.tipo === 'jornada' ? J.proximo(g()) : null;
    S.musica(v ? 'vitoria' : 'derrota'); no.classList.add(v ? 'venceu' : 'perdeu');
    const feito = mel && (mel.txt || (mel.pontos ? 'levou ' + mel.pontos + ' de glória' : mel.f ? 'chegou a ' + mel.f + ' de força' : 'a melhor da partida'));
    no.innerHTML += `<i class="r-raios" aria-hidden="true"></i><div class="r-corpo rola"><div class="r-topo"><h1 class="nome ouro-batido">${v ? 'Vitória!' : 'Hoje não'}</h1>
      <div class="r-placar">${A.medalhao(p.voce.povo, null, { t: 62, classe: v ? '' : 'bronze' })}<b class="nome" data-conta="${a}">${a}</b><i class="risco"></i><b class="nome" data-conta="${b}">${b}</b>${A.medalhao(p.outro.povo,
        p.rival, { t: 62, classe: v ? 'bronze' : '' })}</div><p class="r-por">${T.esc(res.porque ? res.porque + '.' : (POR[res.por] || POR.gloria)[v ? 0 : 1].replace('%', riv.nome).replace('de O ', 'do '))}</p>${medida ? `<p class="r-medida">${T.esc(medida)}</p>` : ''}</div>
      <blockquote class="balao"><p>${T.esc(T.Falas.diz(p.rival, v ? 'perde' : 'vence'))}</p><cite>${T.esc(riv.nome)}</cite></blockquote>
      <div class="tabua r-ganhos">${serie ? `<p class="r-serie nome">${serie.acabou ? 'A disputa foi de ' + riv.nome + ': ' + serie.d + ' a ' + serie.v + '. Pode tentar de novo.' :
        'Melhor de três: ' + serie.v + ' a ' + serie.d}</p>` : ''}
        ${grandes.length ? `<div class="r-premios">${grandes.map((x, i) => { const [n, s] = legenda(x); return `<figure style="--i:${i}">${S.premio(x, 78)}<figcaption><b class="nome">${
          T.esc(n)}</b><small>${T.esc(s)}</small></figcaption></figure>`; }).join('')}</div>` : ''}
        <div class="r-miudos">${po ? `<span class="r-po">${S.po(po)}<small>${po} de pó${nos ? ` <b class="r-nos">×${nos}</b>` : ''}</small></span>` : ''}<span class="r-colar">${S.colar(colar ? Math.max(0, colar.total - colar.n) : 0, K.COLAR)}<small>${colar &&
          colar.total >= K.COLAR ? 'Colar fechado: uma arca!' : colar ? `Colar: ${colar.total} de ${K.COLAR} contas${nos ? ` <b class="r-nos">×${nos}</b>` : ''}` : 'Saiu cedo: a mesa não paga'}</small></span></div></div>
      ${abre.map(x => `<p class="r-abre"><span class="lacre">${A.icone('estrela')}</span><span>${T.esc(x.txt)}</span></p>`).join('')}
      ${mel ? `<button class="r-melhor painel" data-ac="melhor" data-id="${mel.id}" data-som="tabuleta">${A.peq(mel.id, 58, { ja: 1, ouro: K.dourada(g(),
        mel.id) })}<span><small>A tabuleta da partida</small><b class="nome">${T.esc(T.CARTAS[mel.id].nome)}</b><em>${T.esc(feito)}</em></span></button>` : ''}</div>
      <div class="pe"><div class="lado-a-lado">${prox && arcas ? `<button class="botao" data-ac="prox">Contra ${T.esc(prox.nome)}</button><button class="botao ouro" data-ac="segue">${arcas > 1 ? 'Abrir as arcas' : 'Abrir a arca'}</button>` : prox ? `<button class="botao" data-ac="segue">Ver o mapa</button><button class="botao ouro" data-ac="prox">${A.medalhao(prox.povo, prox.k, { t: 34 })}<span>Contra ${T.esc(prox.nome)}</span></button>` :
        `<button class="botao ${v || arcas ? '' : 'ouro'}" data-ac="outra">${v ? 'Outra' : 'Outra vez'}</button>${!v && !arcas ? '<button class="botao r-mexe" data-ac="mexe">Mexer no baralho</button>' : `<button class="botao ouro" data-ac="segue">${arcas ?
        (arcas > 1 ? 'Abrir as arcas' : 'Abrir a arca') : 'Seguir'}</button>`}`}</div>${!v && !arcas ? '<button class="r-sai" data-ac="segue">Voltar ao mapa</button>' : ''}</div>`;
    // o que se ganhou chega um por um; um toque mostra tudo
    const fig = qq('.r-premios figure'), mostra = i => { if (fig[i] && !fig[i].classList.contains('veio')) { fig[i].classList.add('veio');
      S.som(grandes[i].t === 'arca' ? 'arca.cai' : grandes[i].t === 'dourada' ? 'dourar' : 'arca.pega'); S.vibra(12); } }; const rel = [], ms = S.calmo() ? 0 : 1;
    fig.forEach((f, i) => rel.push(setTimeout(() => mostra(i), ms * (900 + i * 520)))); rel.push(setTimeout(() => { const l = q('.r-colar .colar'); if (l && colar) { [...l.children].forEach((x,
      i) => x.classList.toggle('cheia', i < colar.total)); l.classList.add('novas'); } }, ms * (1000 + fig.length * 520)));
    // o placar conta até onde chegou
    if (ms) for (const el of qq('[data-conta]')) { const n = +el.dataset.conta; if (n < 2) continue; el.textContent = '0'; for (let i = 1; i <= n; i++) rel.push(setTimeout(() => { el.textContent = i; }, 250 + 700 * Math.sqrt(i / n))); }
    limpa(() => rel.forEach(clearTimeout)); no.addEventListener('pointerdown', () => fig.forEach((_, i) => mostra(i)), { once: true });
    const segue = () => fim({ ir: arcas ? 'arca' : 'segue' }); ac({ outra: () => fim({ ir: 'outra' }), prox: () => fim({ ir: 'prox' }), mexe: () => fim({ ir: 'mexe' }), segue, voltar: segue, melhor: x => S.carta(x.dataset.id) }); t.tecla = e => { if (e.key === 'Enter') { const b = q('.pe .botao.ouro'); if (b) b.click(); } };
  });

  // ------------------------------ com que baralho? ------------------------------
  S.leque = (b, w) => { const l = b.cartas.slice().sort((x, y) => K.nota(y, g()) - K.nota(x, g())).slice(0, 3); return `<span class="leque">${[l[1], l[0], l[2]].map((id, i) => (id ? A.peq(id, w || 46,
    { classe: 'l' + i, ouro: K.dourada(g(), id) }) : `<span class="tab-peq vazia l${i}" style="--w:${w || 46}px"></span>`)).join('')}</span>`; };
  S.estadoDe = b => { const c = K.confere(b.cartas); return c === true ? T.POVOS[b.povo].nome + ' · pronto' : c; };
  S.registra('qualbaralho', { fundo: 'veu', titulo: 'Com que baralho?' }, ({ no, o, ac, fim }) => {
    no.innerHTML += `<div class="painel qb rola"><button class="rodela aj-x" data-ac="voltar" aria-label="Fechar">${A.icone('fechar')}</button><h2 class="nome">Com que baralho?</h2>
      ${g().baralhos.map(b => { const c = K.confere(b.cartas) === true; return `<button class="qb-l ${b.id === o.id ? 'viva' : ''}" data-ac="esse" data-id="${b.id}" style="--cor:${A.cor(b.povo)}">${
        S.leque(b)}<span><b class="nome">${T.esc(b.nome)}</b><small class="${c ? '' : 'falta'}">${T.esc(S.estadoDe(b))}</small></span>${b.id === o.id ? A.icone('certo') : ''}</button>`; }).join('')}
      <button class="botao menor" data-ac="monta">Montar um baralho</button></div>`;
    ac({ voltar: () => fim(null), esse: b => fim({ id: b.dataset.id }), monta: () => fim({ ir: 'baralho' }) });
  });

  // ------------------------------ a partida livre ------------------------------
  const lembra = { rival: null, forca: 2, casa: null };
  const RIVAIS = () => { const e = g(); return [...J.ORDEM.flatMap(p => J.rivais(p)), J.RIVAIS.velho, ...(e.contas.vidro || e.jornada.vidro || e.jornada.volta > 1 ? [J.RIVAIS.deus] : [])]; };
  S.registra('livre', { fundo: 'madeira', titulo: 'Partida livre', musica: 'album' }, ({ no, ac, fim, q, qq, t }) => {
    const e = g(), l = RIVAIS(); let k = lembra.rival && l.find(r => r.k === lembra.rival) ? lembra.rival : l[0].k, f = lembra.forca, casa = lembra.casa, bar = e.ativo, povo = J.RIVAIS[k].povo;
    const POVOS = [...J.ORDEM, ...(l.some(r => r.k === 'deus') ? ['formigas'] : [])], NF = ['Calmo', 'Esperto', 'Terrível'], casas = [null, ...J.ORDEM.map(p => J.TERRAS[p].casa)];
    no.innerHTML += `${S.topo('Partida livre')}<div class="lv rola"><nav class="selos rola-x">${POVOS.map(p => `<button data-ac="povo" data-p="${p}" data-som="pagina" style="--cor:${
      A.cor(p)}" aria-label="${T.POVOS[p].nome}">${A.selo(p)}</button>`).join('')}</nav>
      <div class="lv-gente"></div><div class="painel lv-quem"></div>
      <div class="lv-forca"><small class="nome">Como joga</small><div class="tres">${NF.map((n, i) => `<button data-ac="forca" data-f="${i + 1}">${S.forca(i + 1)}<b class="nome">${
        n}</b></button>`).join('')}</div></div>
      <div class="lv-casa"><small class="nome">Regra da casa</small><div class="fichas rola-x">${casas.map(c => `<button class="ficha" data-ac="casa" data-c="${c || ''}">${c ?
        T.esc(J.regraDaCasa(c).nome) : 'Sem regra'}</button>`).join('')}</div><p class="miudo"></p></div><p class="lv-paga"></p></div>
      <div class="pe an-pe"><button class="seletor" data-ac="deck"></button><button class="botao ouro" data-ac="joga">Jogar</button></div>`;
    const poe = () => {
      const r = J.RIVAIS[k], b = K.baralho(e, bar); qq('.selos button').forEach(x => x.classList.toggle('viva', x.dataset.p === povo));
        const gente = l.filter(x => x.povo === povo || (povo === 'romano' && x.k === 'velho')), tm = Math.min(70, Math.floor((Math.min(innerWidth, 560) - 28) / gente.length) - 12); q('.lv-gente').innerHTML = gente.map(x => `<button data-ac="rival" data-r="${x.k}" class="${x.k === k ? 'viva' : ''}">${
        A.medalhao(x.povo, x.k, { t: tm, classe: x.k === k ? '' : 'bronze' })}<b class="nome">${x.k === 'velho' ? 'O Velho' : x.nome}</b></button>`).join('');
      q('.lv-quem').innerHTML = `<b class="nome">${T.esc(r.nome)}${r.titulo ? ', ' + T.esc(r.titulo) : ''}</b><p>${T.esc(r.linha)}</p>`; qq('.tres button').forEach(x => x.classList.toggle('viva',
        +x.dataset.f === f)); qq('.lv-casa .ficha').forEach(x => x.classList.toggle('viva', (x.dataset.c || null) === casa));
        q('.lv-casa p').textContent = casa ? J.regraDaCasa(casa).texto.replace(/^./, c => c.toUpperCase()) : 'A mesa como ela é.'; { const m = J.miudos({ rival: k, tipo: 'livre', forca: f }); q('.lv-paga').textContent = `Vencendo: ${m.po} de pó e 2 contas do colar`; }
      q('.seletor').innerHTML = `<span class="sel-povo" style="--cor:${A.cor(b.povo)}">${A.selo(b.povo)}</span><span class="sel-txt"><b class="nome">${T.esc(b.nome)}</b><small>${
        T.esc(S.estadoDe(b))}</small></span>${A.icone('adiante')}`;
    };
    const joga = () => { const b = K.baralho(e, bar), c = K.confere(b.cartas); if (c !== true) { S.aviso(c + ' Ajuste o baralho antes.'); return; } Object.assign(lembra, { rival: k, forca: f, casa });
      const alvo = { rival: k, tipo: 'livre', forca: f, casa, baralho: bar }; fim({ ir: 'mesa', partida: J.partida(e, alvo), alvo }); };
    ac({ voltar: () => fim({ ir: 'titulo' }), povo: x => { povo = x.dataset.p; k = (l.find(r => r.povo === povo) || l[0]).k; poe(); }, rival: x => { k = x.dataset.r; poe();
      }, forca: x => { f = +x.dataset.f; poe(); }, casa: x => { casa = x.dataset.c || null; poe(); x.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' }); },
      deck: async () => { const x = await S.sobre('qualbaralho', { id: bar }); if (!x) return; if (x.ir) return fim(Object.assign({ depois: { ir: 'livre' } }, x)); bar = e.ativo = x.id;
        T.Guarda.grava(); poe(); }, joga });
    t.tecla = x => { if (x.key === 'Enter') joga(); }; poe();
  });
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
