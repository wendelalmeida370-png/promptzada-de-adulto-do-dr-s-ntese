// as telas, uma a uma, com o guardado de quem já jogou um pouco, e o que cada uma promete: nada fora da tela, nenhum botão menor que o dedo, nenhuma letra abaixo de 13 px, no mapa as seis terras à vista acima do cartão.
//   TELA=390x700 DPR=1 node qa/foto.js SAIDA celular qa/telas-fotos.js "qa/bancada-telas.html?para=1"      SO=mapa,derrota (só essas)
module.exports = async ({ page, foto, T }) => {
  if (process.env.TELA) { const [w, h] = process.env.TELA.split('x').map(Number); await page.setViewportSize({ width: w, height: h }); }
  await page.waitForFunction(() => window.T && T.pronta, null, { timeout: 230000 }); const falha = [], so = (process.env.SO || '').split(',').filter(Boolean);
  await page.evaluate(() => { const J = T.Jornada, G = T.Guarda, g = G.g; if (!g.jornada.licao) J.fezLicao(g); if (!g.jornada.povo) J.escolhe(g, 'asteca'); g.visto.montar = 1;
    window.vence = n => { for (let i = 0; i < n; i++) { const r = J.proximo(g); if (!r) break; const p = J.partida(g, { rival: r.k, tipo: 'jornada' }); window.ULT = { p, r: J.recebe(g, p, { vence: 0, gloria: [13, 6], por: 'gloria', vale: 2, conta: { rodadas: 7, jogadas: p.voce.baralho.slice(0, 7), venceram: p.voce.baralho.slice(0, 4), melhor: { id: p.voce.baralho[0], pontos: 6, f: 8 }, chamas: [1, 0], milagre: 1, acesas: 3 } }) }; } };
    vence(1); });
  const ve = async (nome, faz, ms) => { if (so.length && !so.some(s => nome.includes(s))) return; await page.evaluate(faz); await page.waitForTimeout(ms || 2200); await foto(nome);
    const r = await page.evaluate(() => { const V = innerWidth, H = innerHeight, t = [...document.querySelectorAll('#telas .tela')].pop(), l = []; if (!t) return ['sem tela'];
      const corta = e => { for (let p = e.parentElement; p && p !== t; p = p.parentElement) { const s = getComputedStyle(p); if (/auto|scroll|hidden/.test(s.overflowX + s.overflowY)) return true; } return false; };
      for (const e of t.querySelectorAll('*')) { const q = e.getBoundingClientRect(), s = getComputedStyle(e); if (!q.width || !q.height || s.visibility === 'hidden' || +s.opacity === 0) continue; let op = 1; for (let p = e; p && p !== t; p = p.parentElement) op *= +getComputedStyle(p).opacity; if (op < .1) continue; const n = (e.className && e.className.baseVal === undefined ? e.tagName + '.' + e.className : e.tagName) + ' «' + e.textContent.trim().slice(0, 24) + '»';
        const k0 = q.width / (e.offsetWidth || q.width), k = Math.abs(k0 - 1) < .12 ? 1 : k0, txt = [...e.childNodes].some(c => c.nodeType === 3 && c.textContent.trim()); if (txt && parseFloat(s.fontSize) * k < 12.9) l.push('letra de ' + (parseFloat(s.fontSize) * k).toFixed(1) + ' em ' + n);
        if (e.tagName === 'BUTTON' && !corta(e)) { if (q.height < 43 || q.width < 43) l.push('botão de ' + Math.round(q.width) + '×' + Math.round(q.height) + ' ' + n); if (q.left < -1 || q.right > V + 1 || q.top < -1 || q.bottom > H + 1) l.push('fora da tela ' + n); }
        if (txt && !corta(e) && (q.left < -2 || q.right > V + 2)) l.push('texto fora ' + n); }
      return [...new Set(l)]; }); if (r.length) { falha.push(...r.map(x => nome + ': ' + x)); console.log('NÃO  ' + nome + '\n     ' + r.slice(0, 8).join('\n     ')); } else console.log('ok   ' + nome); };
  const abre = (n, o) => `void T.Telas.abre(${JSON.stringify(n)}, ${o || '{}'})`;
  await ve('mapa', abre('jornada'));
  if (!so.length || so.includes('mapa')) { const r = await page.evaluate(() => { const pe = document.querySelector('.mapa-pe').getBoundingClientRect(), bt = [...document.querySelectorAll('.mapa-topo .rodela, .mapa-topo .moeda-po')].map(e => e.getBoundingClientRect()), largo = innerWidth > innerHeight; return [...document.querySelectorAll('.placa-terra .fixa')].map(e => { const q = e.getBoundingClientRect(); return [e.textContent.trim().slice(0, 20), Math.round(q.top), Math.round(q.bottom), largo || (q.top >= 6 && q.bottom <= pe.top + 1 && !bt.some(b => [...e.children].some(f => { const k = f.getBoundingClientRect(); return b.left < k.right - 4 && b.right > k.left + 4 && b.bottom > k.top + 4; })))]; }); });
    for (const x of r) if (!x[3]) { falha.push('o mapa esconde ' + x[0] + ' (' + x[1] + ' a ' + x[2] + ')'); console.log('NÃO  o mapa esconde', x); } if (r.every(x => x[3])) console.log('ok   as seis terras à vista'); }
  await ve('terra', abre('jornada', `{ terra: T.Jornada.porta(T.Guarda.g) }`));
  await ve('antes', abre('antes', `{ alvo: { rival: T.Jornada.proximo(T.Guarda.g).k, tipo: 'jornada' } }`), 3000);
  await ve('vitoria', `void T.Telas.abre('resultado', { partida: ULT.p, res: { vence: 0, gloria: [13, 6], por: 'gloria', vale: 2, conta: { melhor: { id: ULT.p.voce.baralho[0], pontos: 6, f: 8 }, chamas: [1, 0], milagre: 1, acesas: 3 } }, r: ULT.r })`, 5000);
  await page.evaluate(() => { const J = T.Jornada, g = T.Guarda.g; g.arcas.length = 0; const p = J.partida(g, { rival: J.proximo(g).k, tipo: 'jornada' }), res = { vence: 1, gloria: [6, 13], por: 'gloria', vale: 1, conta: { rodadas: 7, chamas: [5, 1], milagre: 0, acesas: 1, melhor: { id: p.voce.baralho[3], pontos: 3, f: 6 } } }; window.PERDE = { partida: p, res, r: J.recebe(g, p, res) }; });
  await ve('derrota', `void T.Telas.abre('resultado', PERDE)`, 4500);
  await ve('baralhos', abre('baralho')); await ve('edita', `void T.Telas.abre('edita', { id: T.Guarda.g.baralhos[0].id })`); await ve('livre', abre('livre')); await ve('album', abre('album'), 3000);
  await ve('perto', `void T.Telas.carta(T.Guarda.g.baralhos[0].cartas.slice().sort((a, b) => T.CARTAS[b].mito.length - T.CARTAS[a].mito.length)[0], { ids: T.Guarda.g.baralhos[0].cartas })`, 2500);
  await page.evaluate(() => { for (const x of T.Telas.pilha.slice()) x.fim(null); }); await ve('ajuda', `void T.Telas.sobre('ajuda')`); await page.evaluate(() => { for (const x of T.Telas.pilha.slice()) x.fim(null); vence(2); });
  await ve('segundo', `void T.Telas.abre('escolha', { dois: T.Jornada.segundo(T.Guarda.g) || ['grego', 'nordico'] })`, 3000); await ve('titulo', abre('titulo'));
  await ve('titulo-espera', `(T.Mesa = T.Mesa || {}).retomavel = () => true; T.Guarda.g.onde = { r: 3, gloria: [2, 4], partida: { rival: T.Jornada.proximo(T.Guarda.g).k } }; void T.Telas.abre('titulo')`, 3000);
  if (falha.length) throw new Error(falha.length + ' promessas falhadas');
};
