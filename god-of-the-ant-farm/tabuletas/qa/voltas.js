// as voltas que o caminho principal não faz: a pausa, entregar, De novo, fechar a página e voltar, e a lição de novo pelos Ajustes. Tudo pelo dedo.
//   node qa/foto.js SAIDA celular|deitado|pc qa/voltas.js      TELA=390x700 · SO=fecha só a página fechada no meio da partida
module.exports = async ({ page, foto, toca, T, qual }) => {
  const t0 = Date.now(), diz = m => console.log(((Date.now() - t0) / 1000).toFixed(0) + ' s · ' + m), tela = process.env.TELA || (qual === 'celular' ? '390x700' : '');
  if (tela) { const [w, h] = tela.split('x').map(Number); await page.setViewportSize({ width: w, height: h }); }
  const pronta = () => page.waitForFunction(() => window.T && T.pronta, null, { timeout: 200000 }), nome = () => T('T.Telas.nome');
  const onde = (s, re) => page.evaluate(([s, re]) => { const e = [...document.querySelectorAll(s)].filter(x => { const r = x.getBoundingClientRect(), o = getComputedStyle(x);
    return r.width > 4 && o.visibility !== 'hidden' && o.pointerEvents !== 'none' && (!re || new RegExp(re, 'i').test(x.textContent)); }).pop(); if (!e) return null; const r = e.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height }; }, [s, re || '']);
  const bota = async (s, re) => { for (let i = 0; i < 80; i++) { const p = await onde(s, re); if (p) { if (p.h < 43 || p.w < 43) diz('PEQUENO ' + s + ' ' + (re || '') + ' ' + p.w + '×' + p.h);
    await page.waitForTimeout(700); const q = await onde(s, re) || p; await toca(q.x, q.y); await page.waitForTimeout(900); return; } await page.waitForTimeout(500);
      } throw new Error('não achei ' + s + ' ' + (re || '')); };
  const espera = async n => { for (let i = 0; i < 160; i++) { if (await nome() === n) return diz(n); await page.waitForTimeout(500); } throw new Error('não chegou a ' + n + ' (está em ' + await nome() + ')'); };
  // o relógio do jogo, sem desenhar os quadros do meio (só o dele: a página segue no seu)
  const adianta = seg => page.evaluate(async seg => { const C = T.Cena, R = C.renderer, d = R.render, L = C.Luz, pinta = L.desenha; C.manual = true; R.render = function () { }; L.desenha = function () { };
    try { for (let t = 0; t < seg; t += 1 / 30) { C.quadro(1 / 30); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); }); } } finally { R.render = d;
      L.desenha = pinta; }
    C.quadro(1 / 30); }, seg);
  const fimDaMesa = async () => { for (let i = 0; i < 40 && await nome() !== 'resultado'; i++) await adianta(1); await page.evaluate(() => { T.Cena.manual = false; }); await espera('resultado'); };
  const naMesa = async () => { for (let i = 0; i < 240; i++) { if (await page.evaluate(() => T._M.vivo && T._M.fase === 'escolha' && !T._M.perguntando)) return diz('na mesa');
    if (await onde('button', '^Ficar com')) await bota('button', '^Ficar com'); await adianta(.7); }
    throw new Error('a mesa não abriu: ' + await T('T._M.fase')); };
  await pronta(); await bota('.t-pula'); await espera('escolha'); await bota('button', '^Jogar com'); await espera('arca');
  await page.evaluate(() => { const g = T.Guarda.g; g.arcas.length = 0; T.Guarda.grava({ ja: true }); T.Telas.atual.fim({ ir: 'jornada' }); }); await espera('jornada');
  await bota('button', '^Jogar com'); await espera('antes'); await bota('[data-ac="joga"]'); await naMesa(); await foto('1-mesa');
  // fechada no meio da segunda rodada: a capa oferece a mesa, e ela volta como estava
  const mesa = () => page.evaluate(() => { const s = T._M.s; return JSON.stringify([s.r, s.lados[0].gloria, s.lados[1].gloria, s.lados[0].chamas, s.lados[0].mao.slice().sort(), T._M.mao.length]); });
  const r0 = await T('T._M.s.r'); await page.evaluate(() => T._M.joga(T._M.mao[0])); for (let i = 0; i < 90 && await T('T._M.s.r') === r0; i++) await adianta(.7);
  await naMesa(); const la = await mesa(); await page.reload({ waitUntil: 'load' }); await pronta(); await page.waitForTimeout(4000); await foto('1b-capa-que-espera'); diz('na capa: ' + await T('document.querySelector(".t-volta").textContent.trim().replace(/\\s+/g, " ")'));
  await bota('[data-ac="volta"]'); await naMesa(); const ca = await mesa(); await foto('1c-de-volta'); if (la !== ca) throw new Error('a mesa voltou outra:\n' + la + '\n' + ca); diz('fechada no meio, volta igual: ' + ca); if (process.env.SO === 'fecha') return;
  await bota('.mz-menu'); await foto('2-pausa'); await bota('button', 'Entregar'); await foto('3-entregar'); await bota('button', '^Entregar$'); await fimDaMesa(); await page.waitForTimeout(3000);
    await foto('4-resultado');
  await bota('[data-ac="outra"]'); await naMesa(); diz('de novo: a mesma mesa'); await bota('.mz-menu'); await bota('button', 'Entregar'); await bota('button', '^Entregar$'); await fimDaMesa();
  await bota('[data-ac="segue"]'); await espera('jornada');
  // fechar e voltar: o progresso está guardado
  const antes = await page.evaluate(() => JSON.stringify([T.Guarda.g.jornada.povo, T.Guarda.g.contas.derrotas, T.Guarda.g.baralhos.length])); await page.reload({ waitUntil: 'load' }); await pronta();
    await espera('titulo');
  const depois = await page.evaluate(() => JSON.stringify([T.Guarda.g.jornada.povo, T.Guarda.g.contas.derrotas, T.Guarda.g.baralhos.length]));
    if (antes !== depois) throw new Error('perdeu-se: ' + antes + ' → ' + depois);
  diz('voltou igual: ' + depois); await page.waitForTimeout(5000); await foto('5-volta'); await bota('.t-ajustes'); await foto('6-ajustes'); await bota('button', 'Como se joga'); await foto('7-como');
  await page.evaluate(() => { const e = [...document.querySelectorAll('button')].filter(b => /Aprender jogando/i.test(b.textContent)).pop(); e.scrollIntoView(); }); await bota('button', 'Aprender jogando');
  for (let i = 0; i < 120 && !(await onde('.mz-pula')); i++) await adianta(.5); diz('a lição de novo'); await foto('8-licao'); await bota('.mz-pula'); for (let i = 0; i < 30 && await nome() !== 'jornada';
    i++) await adianta(.5);
  await espera('jornada'); await foto('9-jornada');
};
