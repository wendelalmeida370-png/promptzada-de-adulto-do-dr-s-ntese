// a mesa em todas as medidas, numa partida só: node qa/foto.js SAIDA celular qa/mesa-medidas.js "qa/bancada-mesa.html?prova=1&parada=1&s=4"
// a cada rodada a tela muda de tamanho (é também a prova do telefone que vira). Mede: nenhuma letra abaixo de 13, nenhum alvo abaixo de 44,
// nada que se toca fora da tela, nenhuma letra cortada; e fotografa a escolha, a escolhida, a de perto, o duelo.
const TAM = [[390, 700], [360, 640], [430, 930], [844, 390], [1440, 810], [820, 1100], [740, 360]];
module.exports = async c => {
  const D = await require(__dirname + '/mesa-dedo.js')(c), { T, page } = c; const falha = [];
  const mede = async onde => { const l = await page.evaluate(() => {
      const W = innerWidth, H = innerHeight, m = document.getElementById('mesa'), ruim = [];
      const vista = e => { for (let x = e; x && x !== document.body; x = x.parentElement) {
          const s = getComputedStyle(x); if (+s.opacity < .3 || s.visibility === 'hidden' || s.display === 'none') return false; } return true; };
      const diz = (e, o) => ruim.push(o + ' «' + (e.textContent || '').trim().slice(0, 30) + '» .' + String(e.className.baseVal || e.className).split(' ').join('.'));
      for (const e of m.querySelectorAll('*')) { if (e.closest('svg') || !vista(e)) continue; const r = e.getBoundingClientRect(); if (!r.width) continue;
        const texto = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
        if (texto) { const f = parseFloat(getComputedStyle(e).fontSize); if (f < 12.9) diz(e, 'letra de ' + f.toFixed(1));
          if (r.left < -1 || r.right > W + 1 || r.top < -1 || r.bottom > H + 1) diz(e, 'letra fora da tela'); }
        if (texto && e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflow !== 'visible') diz(e, 'letra cortada');
        if (e.tagName === 'BUTTON' && getComputedStyle(e).pointerEvents !== 'none') {
          const s = getComputedStyle(e, '::before'), a = Math.max(r.width, parseFloat(s.width) || 0), b = Math.max(r.height, parseFloat(s.height) || 0);
          if (a < 43.5 || b < 43.5) diz(e, 'alvo de ' + a.toFixed(0) + '×' + b.toFixed(0));
          if (r.left < -2 || r.right > W + 2 || r.top < -2 || r.bottom > H + 2) diz(e, 'botão fora da tela'); } }
      return [...new Set(ruim)]; }); for (const x of l) falha.push(onde + ': ' + x); };
  for (let i = 0; i < TAM.length; i++) {
    const [w, h] = TAM[i], n = w + 'x' + h; await page.setViewportSize({ width: w, height: h }); await page.waitForTimeout(350);
    let e = await D.ate(x => x.fase === 'troca' || x.fase === 'escolha' || x.pergunta || window.fim, 120);
    if (await T('window.fim')) break; for (let k = 0; k < 4 && e.pergunta; k++) { await page.waitForTimeout(350); await D.ve(n + '-0pergunta'); await mede(n + ' pergunta');
      e = await D.est(); const b = e.pergunta.find(x => x.id === 'sim') || e.pergunta[0];
      await D.toca(b.x, b.y); e = await D.ate(x => x.fase === 'escolha' || x.pergunta || window.fim, 60); }
    if (e.fase === 'troca') { await D.passa(1.2); await D.toca(e.mao[1].x, e.mao[1].y); await D.passa(.5); await D.ve(n + '-0troca'); await mede(n + ' troca');
      e = await D.est(); await D.toca(e.trocar.x, e.trocar.y); await D.ate(x => x.fase === 'escolha'); }
    await D.passa(1.6); await D.ve(n + '-1escolha'); await mede(n + ' escolha'); e = await D.est(); const m = e.mao[Math.min(e.mao.length - 1, 2)]; await D.toca(m.x, m.y);
    await D.passa(.9); await D.ve(n + '-2escolhida'); await mede(n + ' escolhida');
    e = await D.est(); const q = e.mao.find(x => x.id === e.sel); await D.toca(q.x, q.y); await D.passa(1); await D.ve(n + '-3perto'); await mede(n + ' de perto');
    const f = await T('T.Mesa.prova.onde("fechar")'); await D.toca(f.x, f.y); await D.passa(.5);
    e = await D.est(); await D.toca(e.jogar.x, e.jogar.y); await D.ate(x => x.passo === 'vira' || x.fim, 60); await D.passa(2.6); await D.ve(n + '-4duelo');
    await mede(n + ' duelo'); await D.passa(2.2); await D.ve(n + '-5duelo'); await mede(n + ' duelo 2');
  }
  for (let i = 0; i < 40 && !await T('window.fim'); i++) { await D.passa(2); const e = await D.est();
    if (e.pergunta) { const b = e.pergunta.find(x => x.id === 'nao') || e.pergunta[0]; await D.toca(b.x, b.y); } }
  await D.ve('fim'); await mede('fim'); await T('desenha()'); console.log(await T('JSON.stringify([window.fim, T.Cena.conta(), T.Som.faltam])'));
  console.log(falha.length ? 'NÃO\n  ' + [...new Set(falha)].join('\n  ') : 'todas as medidas servem');
};
