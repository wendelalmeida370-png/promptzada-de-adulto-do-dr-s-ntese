// os casos ruins da mesa: node qa/foto.js SAIDA celular|pc qa/mesa-robusta.js "qa/bancada-mesa.html?prova=1&parada=1&s=5"
// dois dedos, o toque dobrado, a tela que vira no meio, a página escondida com uma na mão, os toques durante o espetáculo, um painel aberto quando o outro joga, entregar, outra logo em seguida.
module.exports = async c => {
  const D = await require(__dirname + '/mesa-dedo.js')(c), { T, page, qual } = c; const falha = [], certo = (q, o) => { console.log((q ? 'ok   ' : 'NÃO  ') + o); if (!q) falha.push(o); };
  const escolha = async () => { const e = await D.ate(x => x.fase === 'escolha', 90); await D.passa(.9); return D.est(); }; const tam = page.viewportSize();
  await page.evaluate(() => { window.PASSOS = []; T.ouve('mesa.passo', p => PASSOS.push(p.e + (p.lado == null ? '' : p.lado))); });
  const jogadas = () => T('T._M.jogadasMinhas.length');
  let e = await D.ate(x => x.fase === 'troca'); await D.passa(1); e = await D.est();
  for (const i of [0, 1, 2]) await D.toca(e.mao[i].x, e.mao[i].y); await D.passa(.3);
  certo(await T('T._M.mao.filter(m => m.marcada).length') === 2, 'na troca, a terceira marcada é recusada');
  const antes = e.mao.map(m => m.id); e = await D.est(); await D.toca(e.trocar.x, e.trocar.y); await D.toca(e.trocar.x, e.trocar.y); e = await escolha();
  certo(e.mao.length === 5 && e.mao.filter(m => !antes.includes(m.id)).length === 2, 'trocou duas, uma vez só');
  if (D.cdp) {   // dois dedos: o segundo não rouba nem joga
    const a = e.mao[1], b = e.mao[3]; await D.dedo('touchStart', [{ x: a.x, y: a.y, id: 1 }]); await D.passa(.05);
    await D.dedo('touchStart', [{ x: a.x, y: a.y, id: 1 }, { x: b.x, y: b.y, id: 2 }]); await D.passa(.05);
    for (let i = 1; i <= 6; i++) { await D.dedo('touchMove', [{ x: a.x + i * 6, y: a.y - i * 22, id: 1 }, { x: b.x, y: b.y - i * 40, id: 2 }]); await D.passa(.04);
      } const perto = await T('Math.round(T._M.L.mao.y + T._M.L.y0 - T._M.L.carta * .95)');
    await D.dedo('touchMove', [{ x: a.x + 20, y: perto, id: 1 }]); await D.passa(.1);
    certo(await jogadas() === 0 && (await D.est()).fase === 'escolha', 'o segundo dedo levado ao altar não joga'); await D.dedo('touchEnd', []); await D.passa(.8);
    e = await D.est(); certo(e.mao.length === 5 && e.sel === a.id, 'o primeiro, largado fora do altar, deixa a dele escolhida'); await T('T._M.escolheSel(null)');
    await D.passa(.6); e = await D.est();
  }
  // a página some com uma na mão
  await D.arrasta(e.mao[2], { x: e.altar.x, y: e.altar.y }, { fica: 1 });
  await page.evaluate(() => { Object.defineProperty(document, 'hidden', { value: true, configurable: true }); document.dispatchEvent(new Event('visibilitychange')); });
  certo(await T('!T._M.dedo'), 'escondida a página, a mão larga');
  await page.evaluate(() => { delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); T.Cena.manual = true; }); await D.solta(); await D.passa(.7);
  certo(await jogadas() === 0, 'e nada foi jogado'); await T('T._M.escolheSel(null)');
  // a tela vira com uma escolhida, e volta
  e = await D.est(); await D.toca(e.mao[1].x, e.mao[1].y); await D.passa(.3); await page.setViewportSize({ width: tam.height, height: tam.width });
  await page.waitForTimeout(300); await D.passa(1); e = await D.est();
  certo(e.sel && e.jogar && e.jogar.x < tam.height && e.jogar.y < tam.width, 'virado o telefone, a escolhida e o botão continuam à vista'); await D.ve('virado');
  // o toque dobrado no botão
  await page.waitForTimeout(300); e = await D.est(); const p = (x, y) => D.cdp ? page.touchscreen.tap(x, y) : page.mouse.click(x, y);
  await p(e.jogar.x, e.jogar.y); await p(e.jogar.x, e.jogar.y); await D.passa(.5); certo(await jogadas() === 1, 'dois toques em Jogar jogam uma vez');
  // a tela vira no meio do espetáculo, e dedos impacientes
  await D.ate(x => x.passo === 'vira', 40); await page.setViewportSize(tam); await page.waitForTimeout(300);
  for (let i = 0; i < 12; i++) { await D.toca(tam.width / 2, tam.height * .45); await D.passa(.15); } await D.ve('impaciente'); e = await escolha();
  certo(e.r === 2 && e.mao.length === await T('T._M.s.lados[0].mao.length'), 'os toques apressam e não pulam: a rodada 2 começa com a mão da regra (' + e.r + ', ' + e.mao.length + ')');
  // um painel aberto quando o outro joga; e a oferenda que se toca
  const o = await T('T.Mesa.prova.onde(".mz-of[data-i=\\"3\\"]")'); await D.toca(o.x, o.y); await page.waitForTimeout(350); await D.ve('oferenda');
  certo((await D.est()).pergunta, 'a oferenda do caminho se explica'); await D.passa(5); e = await D.est(); certo(e.pergunta, 'o painel não some quando o outro joga');
  await D.toca(e.pergunta[0].x, e.pergunta[0].y); await D.passa(.4);
  // de perto, e a que gira
  e = await D.est(); await D.toca(e.mao[0].x, e.mao[0].y); await D.passa(.6); e = await D.est(); const q = e.mao.find(m => m.id === e.sel); await D.toca(q.x, q.y);
  await D.passa(.7); const L = await T('({ x: T._M.L.olha.x + T._M.L.x0, y: T._M.L.olha.y + T._M.L.y0, w: T._M.L.olha.w })'); await page.waitForTimeout(350);
  await D.arrasta({ x: L.x, y: L.y }, { x: L.x + L.w * .45, y: L.y }, { meio: async () => { await D.passa(.2); await D.ve('girando'); } }); await D.passa(1);
  const f = await T('T.Mesa.prova.onde("fechar")'); await D.toca(f.x, f.y); await D.passa(.5); certo(!(await D.est()).olhando, 'de perto se fecha');
  // entregar: pergunta uma vez
  const m = await T('T.Mesa.prova.onde("menu")'); await page.waitForTimeout(300); await D.toca(m.x, m.y); await page.waitForTimeout(350); await D.ve('pausa');
  e = await D.est(); let b = e.pergunta.find(x => x.id === 'entrega'); await D.toca(b.x, b.y); await page.waitForTimeout(350); await D.passa(.2); e = await D.est();
  b = e.pergunta.find(x => x.id === 'sim'); await D.toca(b.x, b.y); for (let i = 0; i < 12 && !await T('window.fim'); i++) await D.passa(1);
  const r = await T('window.fim'); certo(r && r.vence === 1 && r.por === 'desiste', 'entregue: a partida responde ' + JSON.stringify(r)); await D.ve('entregue');
  // outra logo em seguida; e sai sem deixar nada
  await T('comeca({ s: 9, eu: "nordico", ele: "romano" })'); await page.waitForFunction(() => T._M.rolo, null, { timeout: 60000 }); e = await D.ate(x => x.fase === 'troca', 60);
  certo(e.mao.length === 5 && e.r === 1, 'outra partida começa do zero'); await T('T.Mesa.sai()'); await D.passa(.2);
  const resto = await T('({ camera: T.Cena.camera.children.length, tabuletas: T.Cena.cena.children.filter(x => x.name === "tabuleta").length + ' +
    'T.Cena.camera.children.filter(x => x.name === "tabuleta").length, dom: document.getElementById("mesa").children.length })');
    certo(resto.tabuletas === 0 && resto.dom === 0, 'sai() não deixa nada: ' + JSON.stringify(resto));
  if (falha.length) throw new Error(falha.length + ' falharam');
};
