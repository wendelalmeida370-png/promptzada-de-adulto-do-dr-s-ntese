// a mesa que espera: node qa/foto.js SAIDA celular qa/mesa-volta.js "qa/bancada-mesa.html?prova=1&parada=1&para=1"
// a partida cortada em cada pé (na troca, na escolha, no meio de uma rodada, com um nó por responder) volta igual; entregar em qualquer pé deixa a próxima começar; a qualidade que muda no meio não tira nada da mesa.
module.exports = async c => {
  const D = await require(__dirname + '/mesa-dedo.js')(c), { T, page } = c; const falha = [], certo = (q, o) => { console.log((q ? 'ok   ' : 'NÃO  ') + o); if (!q) falha.push(o); };
  const BASE = { s: 5, eu: 'romano', ele: 'nordico' };
  const comeca = (o, volta) => page.evaluate(([o, volta]) => { window.LANCES = volta ? volta.slice() : []; window.PREMIO = null;
    return comeca(Object.assign({}, o, { mais: Object.assign({ retoma: volta || null, aoLance: l => { window.LANCES = l.lances.slice(); }, aoAcabar: r => { window.PREMIO = r; } }, o.mais || {}) })); }, [o, volta || null]);
  // (se a mesa e a regra se desencontram, diz-se logo em que passo: a mão dele contada passo a passo)
  await page.evaluate(() => { window.CONTA = []; T.ouve('mesa.passo', p => { const M = T._M; CONTA.push([M.vez, p.e, p.lado, p.id || '', p.por || '', 'dela ' + M.dela.length + ' regra ' + M.s.lados[1].mao.length].join(' ')); }); const e = T.erro; T.erro = (o, x) => { if (/confere/.test(o)) window.DESVIO = x + '\n' + CONTA.slice(-70).join('\n'); return e(o, x); }; });
  const sinal = () => T('T.Regra.sinal(T._M.s)');
  // (a cena parada não anda sozinha: o letreiro «De volta à mesa» espera pelo relógio do jogo)
  const nasce = async () => { for (let i = 0; i < 400; i++) { if (await T("!!(T._M.rolo || T._M.fase === 'escolha' || T._M.fase === 'troca')")) return; await D.passa(.3); await page.waitForTimeout(250); } throw new Error('a mesa não nasceu'); };
  const joga = async () => { const e = await D.est(); if (e.pergunta) { await page.waitForTimeout(400); const b = e.pergunta.find(x => x.id === 'sim') || e.pergunta[0]; await D.toca(b.x, b.y); return; }
    if (e.fase === 'troca') { await D.toca(e.trocar.x, e.trocar.y); return; } if (e.fase === 'escolha') { await page.evaluate(() => { const M = T._M, m = M.mao[0]; if (M.sel !== m) M.escolheSel(m); M.joga(m); }); } };
  const pede = () => D.ate(e => e.fase === 'troca' || e.fase === 'escolha' || e.pergunta || window.fim, 120);

  // 1. cortada em cada pé, e retomada
  await comeca(BASE); await nasce(); let cortes = 0;
  for (let k = 0; k < 9; k++) {
    const e = await pede(); if (await T('!!window.fim')) break; await D.passa(.6);
    if ([0, 1, 3, 5].includes(k)) {
      const l = await T('window.LANCES'), g = await T('[T._M.s.lados[0].gloria, T._M.s.lados[1].gloria]'), r = e.r, si = await sinal(), mao = await T('T._M.s.lados[0].mao.slice().sort().join()'); if (k === 3) await D.ve('antes-do-corte');
      await T('T.Mesa.sai()'); await D.passa(.1); await comeca(BASE, l); await nasce(); const v = await pede(); await D.passa(.9); cortes++;
      certo(await sinal() === si || k === 0, 'pé ' + k + ' (' + e.fase + ', rodada ' + r + '): a regra volta igual');
      certo(v.r === r && String(await T('T._M.glorias.slice()')) === String(g) && await T('T._M.mao.map(m => m.id).sort().join()') === mao, 'a mesa mostra a rodada ' + r + ', ' + g.join(' a ') + ' e a mesma mão'); if (k === 3) await D.ve('depois-da-volta');
    }
    await joga(); await D.passa(.4);
  }
  certo(cortes === 4, 'cortada quatro vezes');
  // 1b. cortada com uma já escolhida (a dele, e a sua): a tabuleta está no altar e não também na mão, e a rodada acaba sem a mesa ter de se consertar
  for (const quem of [1, 0]) {
    await T('T.Mesa.sai()'); await D.passa(.1); await comeca(BASE); await nasce(); for (let k = 0; k < 4; k++) { const e = await pede(); if (e.fase === 'escolha') break; await joga(); await D.passa(.4); }
    const l = await page.evaluate(quem => LANCES.filter(x => x[0] !== 'escolhe').concat([['escolhe', quem, { id: T._M.s.lados[quem].mao[0] }]]), quem); await T('T.Mesa.sai()'); await D.passa(.1);
    await comeca(BASE, l); for (let i = 0; i < 400 && !await T('!!T._M.duelo[' + quem + ']'); i++) { await D.passa(.03); await page.waitForTimeout(120); } const x = await T('({ mao: T._M.mao.length, dela: T._M.dela.length, altar: [!!T._M.duelo[0], !!T._M.duelo[1]], regra: T._M.s.lados.map(l => l.mao.length - (l.escolha ? 1 : 0)) })');
    certo(x.altar[quem] && x.mao === x.regra[0] && x.dela === x.regra[1], (quem ? 'ele' : 'você') + ' já tinha escolhido: ' + JSON.stringify(x)); await D.ve('escolhida-' + quem);
    if (!quem) await D.ate(e => e.r === 2 && (e.fase === 'escolha' || e.pergunta), 120); const er = await T('T.erros.join(" | ")'); certo(!er, 'e a rodada acaba sem conserto ' + er); if (er) { console.log(await T('(window.DESVIO || CONTA.slice(-60).join("\\n"))')); await T('T.erros.length = 0'); }
  }

  // 2. a qualidade muda no meio: a mesa se rearruma, e nada some
  for (const q of [0, 1, 2]) { await page.evaluate(q => { T.Cena.qualidade = q; T.diz('cena:qualidade', q); T.diz('cena:medida'); }, q); await D.passa(.8);
    const x = await T('({ of: T._M.altarN || T._M.el.altar.textContent.length, L: !!T._M.L.chip, erros: T.erros.length })'); certo(x.L && x.of && !x.erros, 'qualidade ' + q + ': ' + JSON.stringify(x)); }
  await D.ve('qualidade'); await T('T.Mesa.sai()'); await D.passa(.1);

  // 3. entregar em cada pé, e outra em seguida
  const PES = { troca: e => e.fase === 'troca', escolha: e => e.fase === 'escolha', mostra: e => e.fase === 'mostra' && e.r >= 1 };
  for (const pe in PES) {
    await comeca({ s: 11, eu: 'asteca', ele: 'grego' }); await nasce();
    if (pe !== 'troca') { await pede(); await joga(); if (pe === 'mostra') { await D.ate(PES.escolha, 90); await joga(); } } await D.ate(PES[pe], 90);
    // (a pergunta «Entregar?» com a mesa a andar por trás: é a pergunta aberta que prendia a partida seguinte)
    await page.evaluate(() => { T.Mesa.pausa(); }); await page.waitForTimeout(420); let e = await D.est(); let b = e.pergunta && e.pergunta.find(x => x.id === 'entrega'); if (!b) { certo(false, pe + ': a pausa não abriu'); continue; }
    await D.toca(b.x, b.y); await page.waitForTimeout(420); e = await D.est(); b = e.pergunta.find(x => x.id === 'sim'); await D.toca(b.x, b.y); for (let i = 0; i < 14 && !await T('!!window.fim'); i++) await D.passa(1);
    const r = await T('window.fim'), p = await T('window.PREMIO'); certo(r && r.por === 'desiste' && p && p.por === 'desiste', pe + ': entregue, e o prêmio foi dito antes da festa');
    await T('T.Mesa.sai()'); await comeca({ s: 12, eu: 'grego', ele: 'egipcio' }); await nasce(); await pede(); await joga(); e = await D.ate(PES.escolha, 90); await D.passa(.6); await joga(); await D.passa(.5);
    certo(await T('T._M.jogadasMinhas.length') === 1, pe + ': a partida seguinte joga'); await T('T.Mesa.sai()'); await D.passa(.1);
  }
  if (falha.length) throw new Error(falha.length + ' falharam');
};
