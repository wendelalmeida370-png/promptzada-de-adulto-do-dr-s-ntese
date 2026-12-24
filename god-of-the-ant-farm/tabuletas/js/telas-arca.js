'use strict';
// ============================================================
//  A arca. Ela cai na mesa, treme no dedo, abre; as três tabuletas
//  sobem de costas e a borda de cada uma já conta a raridade. Um toque
//  vira uma. A última é sempre a melhor. No fim, o que foi para o Álbum.
//  (a arca em 3D da mão dos efeitos entra por T.Efeitos.arca, se existir:
//   arca(tipo) → { treme(k), abre() → Promise, sai() }; sem ela, a daqui)
// ============================================================
(function (T) {
  const S = T.Telas, A = T.TelasArte, K = T.Colecao, g = () => T.Guarda.g, R = id => K.RARIDADES.indexOf(T.CARTAS[id].rar);
  const COR = ['#d9b98c', '#e8935a', '#cfe4ff', '#ffcf5e', '#ff8a4a'];
  // as faíscas da arca e do virar: uma tela só de pontos, que dorme quando não há nenhum
  const faiscas = no => {
    const cv = no.querySelector('canvas.fagulhas'), c = cv.getContext('2d'); let l = [], roda = false, vivo = true, ant = 0;
    const mede = () => { const d = Math.min(2, devicePixelRatio || 1); cv.width = no.clientWidth * d; cv.height = no.clientHeight * d; c.setTransform(d, 0, 0, d, 0, 0); };
    const quadro = n => {
      if (!vivo) return; const dt = Math.min(.05, (n - ant) / 1000 || .016); ant = n; c.clearRect(0, 0, no.clientWidth, no.clientHeight); c.globalCompositeOperation = 'lighter';
      l = l.filter(p => (p.t += dt) < p.v); for (const p of l) { p.vy += p.g * dt; p.vx *= 1 - 1.2 * dt; p.x += p.vx * dt; p.y += p.vy * dt; const k = 1 - p.t / p.v; c.globalAlpha = k * p.a;
        c.fillStyle = p.c; const r = p.r * (.4 + .6 * k); c.beginPath(); c.arc(p.x, p.y, r * 2.6, 0, 7); c.globalAlpha *= .22; c.fill(); c.globalAlpha = k * p.a; c.beginPath(); c.arc(p.x, p.y, r, 0, 7); c.fill(); }
      if (l.length) requestAnimationFrame(quadro); else roda = false;
    };
    mede(); return { solta(x, y, n, cor, f, o) { if (S.calmo()) n = Math.ceil(n / 5); o = o || {}; for (let i = 0; i < n && l.length < 420;
      i++) { const a = o.cima ? -Math.PI / 2 + (Math.random() - .5) * 1.5 : Math.random() * 6.283, v = f * (.25 + Math.random()); l.push({ x: x + (Math.random() - .5) * (o.larg || 0),
      y: y + (Math.random() - .5) * (o.alto || 0), vx: Math.cos(a) * v, vy: Math.sin(a) * v, g: o.g == null ? 240 : o.g, r: .8 + Math.random() * 2.2, v: .5 + Math.random() * 1.1, t: 0, a: .9,
      c: Math.random() < .3 ? '#fff3cf' : cor }); } if (!roda && l.length) { roda = true; ant = performance.now(); requestAnimationFrame(quadro); } }, fim() { vivo = false; } };
  };

  // o: { arca (n; sem ele, a primeira da fila) }
  S.registra('arca', { fundo: 'cena', titulo: 'A arca', musica: 'arca' }, ({ no, o, ac, fim, limpa, q, qq, t }) => {
    const e = g(), a = e.arcas.find(x => x.n === (o && o.arca)) || e.arcas[0]; if (!a) { fim({ ir: 'segue' }); return; }
    let fase = 'fechada', toques = 0, saiu = null, viradas = 0; const calmo = S.calmo(), tm = [], depois = (ms, f) => { tm.push(setTimeout(f, calmo ? Math.min(ms, 60) : ms)); };
    no.innerHTML += `<i class="escuro"></i><i class="a-luz" aria-hidden="true"></i><div class="a-tit"><h1 class="nome ouro-batido">${K.ARCAS[a.tipo].nome}</h1><p class="miudo">${T.esc(K.promessa(a.tipo))}</p></div>
      <div class="a-palco"><button class="a-arca arca-${a.tipo}" data-ac="toca" data-som="arca.toque" aria-label="Abrir a arca">${
        A.arca(a.tipo)}<i class="fresta"></i></button><div class="a-tres"></div></div><canvas class="fagulhas" aria-hidden="true"></canvas>
      <div class="a-pe"><p class="a-dica nome">Toque na arca</p><div class="pe-bts"></div></div>`;
    const f = faiscas(no); limpa(() => { f.fim(); tm.forEach(clearTimeout); }); const arca = q('.a-arca'), dica = q('.a-dica'), palco = q('.a-palco'), meio = el => {
      const r = el.getBoundingClientRect(), n = no.getBoundingClientRect(); return [r.left + r.width / 2 - n.left, r.top + r.height / 2 - n.top]; };
    depois(420, () => { S.som('arca.cai'); S.vibra(30); const [x, y] = meio(arca); f.solta(x, y + 60, 40, '#b98d5a', 190, { larg: 180, g: 60 }); });
    const abre = () => {
      if (fase !== 'fechada') return; fase = 'abrindo'; saiu = K.abreArca(e, a.n); T.Guarda.grava({ ja: true }); arca.classList.add('abrindo');
        S.som('arca.abre', { raridade: Math.max(...saiu.cartas.map(c => R(c.id))) }); S.vibra([20, 40, 60]); no.style.setProperty('--luz', COR[Math.max(...saiu.cartas.map(c => R(c.id)))]);
      depois(360, () => { const [x, y] = meio(arca); f.solta(x, y - 20, 130, COR[Math.max(...saiu.cartas.map(c => R(c.id)))], 420, { cima: 1, larg: 120, g: 320 }); no.classList.add('aberta'); }); dica.textContent = '';
      q('.a-tres').innerHTML = saiu.cartas.map((c, i) => { const r = R(c.id); return `<button class="a-carta raro-${r} ${c.ouro ? 'ouro' : ''}" data-ac="vira" data-i="${
        i}" data-som="arca.pega" style="--i:${i};--luz:${COR[r]}" aria-label="Virar a tabuleta ${i + 1}"><span class="vira"><span class="costas">${
        A.verso(T.CARTAS[c.id].povo)}</span><span class="frente">${A.peq(c.id, 220, { ouro: c.ouro, ja: 1 })}</span></span></button><div class="a-leg" style="--i:${i}"></div>`; }).join(''); A.liga(q('.a-tres'));
      depois(980, () => { palco.classList.add('saem'); S.som('arca.sobem'); }); depois(1900, () => { fase = 'virar'; arca.classList.add('foi'); dica.textContent = 'Toque para virar';
        q('.pe-bts').innerHTML = '<button class="botao menor" data-ac="todas">Virar todas</button>'; });
    };
    const vira = i => {
      const b = qq('.a-carta')[i]; if (fase !== 'virar' || !b || b.classList.contains('virou')) return; const c = saiu.cartas[i], r = R(c.id); b.classList.add('virou'); viradas++;
        S.som('arca.vira', { raridade: r }); S.vibra(r > 2 ? [15, 30, 50] : 12); delete e.novas[c.id];
      depois(300, () => { const [x, y] = meio(b); f.solta(x, y, [16, 26, 46, 90, 140][r] + (c.ouro ? 60 : 0), COR[r], 150 + r * 70, { larg: 70, alto: 100, g: 130 });
        if (r > 2) { no.classList.remove('clarao'); void no.offsetWidth; no.classList.add('clarao'); } });
      const d = T.CARTAS[c.id], leg = qq('.a-leg')[i]; leg.innerHTML = `<b class="nome">${T.esc(d.nome)}</b><small class="r-${d.rar}">${K.NOME_RAR[d.rar]}${c.ouro ? ' · dourada' : ''}</small><em>${
        c.nova ? 'Nova!' : c.dourou ? 'Virou ouro' : '+' + c.po + ' de pó'}</em>`; depois(420, () => leg.classList.add('veio'));
      if (viradas === saiu.cartas.length) depois(700, () => { fase = 'fim'; palco.classList.add('pronto'); dica.textContent = 'Toque numa para ver de perto'; const n = e.arcas.length;
        q('.pe-bts').innerHTML = `${n ? `<button class="botao" data-ac="mais">Outra arca (${n})</button>` : ''}<button class="botao ouro" data-ac="segue">Guardar no Álbum</button>`; S.som('arca.fim');
        T.Guarda.grava(); });
    };
    ac({ toca: () => { if (fase !== 'fechada') return; toques++; arca.classList.remove('treme'); void arca.offsetWidth; arca.style.setProperty('--f', toques); arca.classList.add('treme');
      const [x, y] = meio(arca); f.solta(x, y - 8, 10 + toques * 12, COR[toques], 130, { cima: 1, larg: 110, g: 200 }); if (toques >= 2) abre(); else dica.textContent = 'Mais uma vez!'; },
      vira: b => { const i = +b.dataset.i; if (fase === 'fim' || b.classList.contains('virou')) { if (fase === 'fim') S.carta(saiu.cartas[i].id, { ids: saiu.cartas.map(c => c.id) }); } else vira(i);
        }, todas: () => { q('.pe-bts').innerHTML = ''; saiu.cartas.forEach((_, i) => tm.push(setTimeout(() => vira(i), i * (calmo ? 40 : 460)))); },
      mais: () => fim({ ir: 'arca' }), segue: () => fim({ ir: 'segue' }), voltar: () => { if (fase === 'fechada') fim({ ir: 'segue' }); else if (fase === 'fim') fim({ ir: 'segue' });
        else if (fase === 'virar') saiu.cartas.forEach((_, i) => vira(i)); } });
    t.tecla = x => { if (x.key !== 'Enter' && x.key !== ' ') return; const b = q('.pe-bts .botao.ouro') || q('.pe-bts .botao') || (fase === 'fechada' ? arca : null); if (b) b.click(); };
  });
})(typeof window !== 'undefined' ? (window.T = window.T || {}) : (globalThis.T = globalThis.T || {}));
