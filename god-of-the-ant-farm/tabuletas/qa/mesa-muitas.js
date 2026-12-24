// muitas partidas seguidas pelos dedos, cada uma com outros povos, outra casa e outra semente: node qa/foto.js SAIDA celular|deitado|pc qa/mesa-muitas.js "qa/bancada-mesa.html?parada=1&para=1"
// N=8 partidas a partir de DE=0 · CALMA=1: com «menos movimento». Confere que cada uma acaba, que a conta da mesa bate com a da regra e que nada se acumula
module.exports = async c => {
  const { page, T } = c; if (+process.env.CALMA) await page.emulateMedia({ reducedMotion: 'reduce' }); const D = await require(__dirname + '/mesa-dedo.js')(c);
  const n = +(process.env.N || 8), de = +(process.env.DE || 0), falha = [], POVOS = ['romano', 'grego', 'egipcio', 'nordico', 'asteca', 'classico'];
  const casas = await T('Object.keys(T.Regra.CASAS)'); console.log('casas', casas.join(' '));
  for (let i = de; i < de + n; i++) {
    const eu = POVOS[i % 6], ele = POVOS[(i * 5 + 2 + (i / 6 | 0)) % 6], casa = casas[i % (casas.length + 1)] || null, quem = `${i}: ${eu} × ${ele}, ${casa || 'sem casa'}`;
    await page.evaluate(o => comeca(o), { s: 100 + i, eu, ele, mais: { casa, forca: 1 + i % 3 } }); await page.waitForFunction(() => T._M.rolo, null, { timeout: 90000 });
    let v = 0, preso = 0; const t0 = Date.now();
    for (let k = 0; k < 500; k++) {
      let e = await page.evaluate(async () => { await window.passa(8, e => e.fase !== 'mostra' && e.fase !== 'fora' || e.pergunta || window.fim); return Object.assign(T.Mesa.prova.estado(), { acabou: !!window.fim }); });
      if (e.acabou) break; if ((e.fase === 'mostra' || e.fase === 'fora') && !e.pergunta) { if (preso > 3) await page.waitForTimeout(700); if (++preso > 40)   // (com o tempo parado, as pinturas ainda chegam no relógio de verdade)
          { falha.push(quem + ': a mesa parou em ' + JSON.stringify(e)); break; } continue; } preso = 0;
      if (e.pergunta) { await page.waitForTimeout(330); e = await D.est(); if (e.pergunta) { const b = e.pergunta[k % 2 ? 0 : e.pergunta.length - 1], s = e.pergunta.find(x => x.id === 'sim');
        const x = s && k % 3 ? s : b; await D.toca(x.x, x.y); } continue; }
      if (e.fase === 'troca') { await D.passa(1); e = await D.est(); await D.toca(e.mao[i % 5].x, e.mao[i % 5].y); await D.toca(e.trocar.x, e.trocar.y); continue; }
      if (e.fase === 'alvo') { await D.toca(e.mao[0].x, e.mao[0].y); await D.passa(.3); continue; }
      const ruim = await page.evaluate(() => { const M = T._M, L = M.s.lados[0], r = []; const a = M.mao.map(m => m.id).sort().join(), b = L.mao.slice().sort().join();
        if (a !== b) r.push('mão ' + a + ' ≠ ' + b); if (M.glorias[0] !== L.gloria && L.gloria != null) r.push('glória ' + M.glorias[0] + ' ≠ ' + L.gloria);
        if (M.chamas[0] !== L.chamas) r.push('chamas ' + M.chamas[0] + ' ≠ ' + L.chamas); if (M.dela.length !== M.s.lados[1].mao.length && !M.duelo[1]) r.push('a mão dela');
        return r; }); if (ruim.length) falha.push(quem + ', rodada ' + e.r + ': ' + ruim.join('; '));
      await D.passa(.6); e = await D.est(); if (e.fase !== 'escolha' || e.pergunta || !e.mao.length) continue; const m = e.mao[v++ % e.mao.length];
      if (v % 2) await D.arrasta(m, e.altar); else { await D.toca(m.x, m.y); await D.passa(.5); e = await D.est(); if (e.acender && v % 4) { await D.toca(e.acender.x, e.acender.y); await D.passa(.3); }
        e = await D.est(); if (e.jogar) await D.toca(e.jogar.x, e.jogar.y); } await D.passa(.2);
    }
    const r = await T('({ f: window.fim && [window.fim.vence, window.fim.gloria, window.fim.por, window.fim.vale], c: T.Cena.conta(), e: T.erros.length, d: T._M.semDesenho, p: T._M.pecas.length })');
    if (!r.f) falha.push(quem + ': não acabou'); if (Object.keys(r.d).length) falha.push(quem + ': passos sem desenho ' + JSON.stringify(r.d));
    console.log(quem, JSON.stringify(r.f), 'desenhos', r.c.desenhos, 'triângulos', r.c.triangulos, 'imagens', r.c.imagens, 'MB', r.c.mb, 'erros', r.e, ((Date.now() - t0) / 1000).toFixed(0) + ' s');
  }
  if (falha.length) throw new Error(falha.join('\n'));
};
