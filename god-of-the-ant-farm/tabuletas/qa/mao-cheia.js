// a mão cheia, nas telas todas: TELA=390x700 node qa/foto.js SAIDA celular|deitado|pc qa/mao-cheia.js "qa/bancada-mesa.html?prova=1&parada=1&para=1"
// com 5, 6 e 7 tabuletas: a força, o sinal e uma palavra de cada uma na tira à vista, letra de 13 px ou mais, nada cortado pela beira; e o painel de várias, com o que ele diz
module.exports = async c => {
  const D = await require(__dirname + '/mesa-dedo.js')(c), { T, page } = c; const falha = [], certo = (q, o) => { console.log((q ? 'ok   ' : 'NÃO  ') + o); if (!q) falha.push(o); };
  for (const [eu, ele, s] of [['romano', 'grego', 21], ['asteca', 'nordico', 22]]) {
    await T(`comeca({ s: ${s}, eu: '${eu}', ele: '${ele}' })`); await page.waitForFunction(() => T._M.rolo || T._M.fase === 'troca', null, { timeout: 90000 }); let e = await D.ate(x => x.fase === 'troca'); await D.passa(1.2); await D.ve(eu + '-troca'); e = await D.est(); await D.toca(e.trocar.x, e.trocar.y); await D.ate(x => x.fase === 'escolha', 90); await D.passa(1);
    for (const n of [5, 6, 7]) {
      await page.evaluate(n => { const M = T._M, l = M.s.lados[0]; while (l.mao.length < n) { const id = l.monte.shift(); l.mao.push(id); M.compraUma(id, 0); } M.arruma(); }, n); await D.passa(1.6); await page.waitForTimeout(1500); await D.passa(1.6); await D.ve(eu + '-mao-' + n);
      const m = await page.evaluate(() => { const M = T._M, q = [...document.querySelectorAll('.mz-etq')].map(e => { const r = e.getBoundingClientRect(), t = [...e.querySelectorAll('b, em')].map(x => parseFloat(getComputedStyle(x).fontSize)); return { some: e.classList.contains('some'), x: r.left, d: r.right, b: r.bottom, px: Math.min(...t), txt: e.textContent }; });
        return { q, W: innerWidth, H: innerHeight, baixo: Math.max(...M.mao.map(m => m.p.cur.y + m.p.cur.w * .7)) }; });
      certo(m.baixo <= m.H + 6, eu + ', ' + n + ': a mão inteira na tela (' + Math.round(m.baixo) + ' de ' + m.H + ')'); const v = m.q.filter(x => !x.some);
      certo(v.every(x => x.px >= 13 && x.x > -4 && x.d < m.W + 4 && x.txt.length > 1), eu + ', ' + n + ': ' + v.length + ' etiquetas, todas legíveis: ' + v.map(x => x.txt).join(' | '));
    }
    e = await D.est(); for (const i of [1, 4, 6]) { await T(`T._M.escolheSel(T._M.mao[${i}])`); await D.passa(.7); await D.ve(eu + '-painel-' + i); const p = await page.evaluate(() => { const r = T._M.el.painel.getBoundingClientRect(); return { a: r.top, b: r.bottom, d: r.right, H: innerHeight, W: innerWidth, txt: T._M.el.painel.textContent }; });
      certo(p.a >= 0 && p.b <= p.H && p.d <= p.W + 1, eu + ': o painel cabe: ' + p.txt.slice(0, 130)); await T('T._M.escolheSel(null)'); }
    await T('T.Mesa.sai()'); await D.passa(.1);
  }
  if (falha.length) throw new Error(falha.length + ' falharam');
};
