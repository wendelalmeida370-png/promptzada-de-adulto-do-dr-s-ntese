// a mão cheia, nas telas todas: TELA=390x700 node qa/foto.js SAIDA celular|deitado|pc qa/mao-cheia.js "qa/bancada-mesa.html?prova=1&parada=1&para=1"
// com 5, 6 e 7 tabuletas: a mão inteira na tela, todas de cara, o fio roxo em quem tem história com uma do outro; e o painel de várias, com o que ele diz
module.exports = async c => {
  const D = await require(__dirname + '/mesa-dedo.js')(c), { T, page } = c; const falha = [], certo = (q, o) => { console.log((q ? 'ok   ' : 'NÃO  ') + o); if (!q) falha.push(o); };
  for (const [eu, ele, s] of [['romano', 'grego', 21], ['asteca', 'nordico', 22]]) {
    await T(`comeca({ s: ${s}, eu: '${eu}', ele: '${ele}' })`); await page.waitForFunction(() => T._M.rolo || T._M.fase === 'troca', null, { timeout: 230000 }); let e = await D.ate(x => x.fase === 'troca'); await D.passa(1.2); await D.ve(eu + '-troca'); e = await D.est(); await D.toca(e.trocar.x, e.trocar.y); await D.ate(x => x.fase === 'escolha', 90); await D.passa(1);
    for (const n of [5, 6, 7]) {
      await page.evaluate(n => { const M = T._M, l = M.s.lados[0]; while (l.mao.length < n) { const id = l.monte.shift(); l.mao.push(id); M.compraUma(id, 0); } M.arruma(); }, n); await D.passa(1.6); await page.waitForTimeout(1500); await D.passa(1.6); await D.ve(eu + '-mao-' + n);
      const m = await page.evaluate(() => { const M = T._M; return { n: M.mao.length, fios: M.mao.filter(m => m.fio).length, devem: M.mao.filter(m => M.fios[m.id]).length, cara: M.mao.every(m => m.p.t.temCara !== false && Math.abs(m.p.cur.ry || 0) < .2),
        W: innerWidth, H: innerHeight, baixo: Math.max(...M.mao.map(m => m.p.cur.y + m.p.cur.w * .7)), esq: Math.min(...M.mao.map(m => m.p.cur.x - m.p.cur.w / 2)), dir: Math.max(...M.mao.map(m => m.p.cur.x + m.p.cur.w / 2)) }; });
      certo(m.n === n && m.baixo <= m.H + 8 && m.esq > -4 && m.dir < m.W + 4, eu + ', ' + n + ': a mão inteira na tela (até ' + Math.round(m.baixo) + ' de ' + m.H + ', de ' + Math.round(m.esq) + ' a ' + Math.round(m.dir) + ' de ' + m.W + ')');
      certo(m.cara && m.fios === m.devem, eu + ', ' + n + ': todas de cara, e ' + m.fios + ' com o fio do destino');
    }
    e = await D.est(); for (const i of [1, 4, 6]) { await T(`T._M.escolheSel(T._M.mao[${i}])`); await D.passa(.7); await D.ve(eu + '-painel-' + i); const p = await page.evaluate(() => { const r = T._M.el.painel.getBoundingClientRect(); return { a: r.top, b: r.bottom, d: r.right, H: innerHeight, W: innerWidth, txt: T._M.el.painel.textContent }; });
      certo(p.a >= 0 && p.b <= p.H && p.d <= p.W + 1, eu + ': o painel cabe: ' + p.txt.slice(0, 130)); await T('T._M.escolheSel(null)'); }
    await T('T.Mesa.sai()'); await D.passa(.1);
  }
  if (falha.length) throw new Error(falha.length + ' falharam');
};
