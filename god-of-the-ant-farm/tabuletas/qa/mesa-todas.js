// cada tabuleta do jogo, jogada pelos dois lados, com e sem chama: node qa/foto.js SAIDA celular qa/mesa-todas.js "qa/bancada-mesa.html?parada=1&para=1"
// PARTE=0 DE=3: um terço delas. Confere, em cada duelo, a cara que se vê, o número da placa e onde a tabuleta está; e, a cada rodada, a mesa contra a regra (mesa.confere)
module.exports = async c => {
  const { page, T } = c, parte = +(process.env.PARTE || 0), de = +(process.env.DE || 1), falhas = new Set(); await page.waitForFunction(() => window.pronta, null, { timeout: 200000 });
  const n = await page.evaluate(([parte, de]) => {
    const M = T._M, todas = Object.keys(T.CARTAS).filter((x, i) => i % de === parte), F = window.F =
      { falta: [new Set(todas), new Set(todas)], acesa: [new Set(), new Set()], falhas: [], partidas: 0, placas: {} };
    const olha = (o, q) => { if (!q) F.falhas.push(o); };
    T.ouve('mesa.passo', p => { if (p.e !== 'duelo') return; for (const l of [0, 1]) { const q = M.duelo[l], id = M.lutam[l]; olha('sem peça ' + id, q); if (!q) continue;
      olha('a cara de ' + id + ' é a de ' + q.t.id, q.t.id === id); olha(id + ' não está no duelo', q.alvo && q.alvo.tela && q.alvo.tela.duelo);
      const v = +M.el['placa' + l].querySelector('b').textContent; olha(`a placa de ${id}: ${v} ≠ ${p.f[l]}`, v === p.f[l]); } });
    // quem joga: a que ainda não foi, acesa quando dá
    const acha = (l, mao) => mao.find(x => F.falta[l].has(x)) || mao[0];
    F.outro = v => { const id = acha(1, v.eu.mao); F.falta[1].delete(id); const a = (v.eu.chamas || 0) >= (T.CARTAS[id].ac || {}).c; if (a) F.acesa[1].add(id); return { id, acesa: a }; };
    F.minha = () => { const id = acha(0, M.mao.map(m => m.id)), m = M.naMao(id); F.falta[0].delete(id); if (M.podeAcender(m) === true) { F.acesa[0].add(id); M.acende(m, true); } M.joga(m); };
    F.nova = i => { const monte = l => { const f = [...F.falta[l]].slice(0, 12), r = T.Acaso ? new T.Acaso(i * 2 + l + 5) : null;
        const x = r.embaralha(Object.keys(T.CARTAS).filter(k => !f.includes(k))); return f.concat(x.slice(0, 20 - f.length)); };
      const a = monte(0), b = monte(1), P = ['romano', 'grego', 'egipcio', 'nordico', 'asteca', 'classico']; F.partidas++; T.Mesa.ajusta({ ligeiro: true });
      comeca({ s: 500 + i, eu: P[i % 6], ele: P[(i + 1 + (i / 6 | 0)) % 6], baralho: a, baralhoDele: b, mais: { casa: null, opcoes: { montes: [a, b] }, roteiro: { semTroca: 1, semDobrar: 1, outro: F.outro } } }); };
    return todas.length; }, [parte, de]);
  for (let i = parte; i < 200; i += de) {
    if (await T('F.falta[0].size + F.falta[1].size') === 0) break; await page.evaluate(i => F.nova(i), i); await page.waitForTimeout(300); let igual = 0;
    for (let k = 0; k < 900; k++) {
      const e = await page.evaluate(async () => { await window.passa(12, e => e.fase === 'escolha' || e.pergunta || window.fim); if (window.fim) return { fim: 1 };
        const e = T.Mesa.prova.estado(); if (e.fase === 'escolha' && !e.pergunta) { F.minha(); return { ok: 1 }; } return e; });
      if (e.fim) break; if (e.ok) { igual = 0; continue; }
      if (e.pergunta) { await page.waitForTimeout(330); const b = e.pergunta[0]; await page.mouse.click(b.x, b.y); } await page.waitForTimeout(250);
      if (++igual > 120) { falhas.add('parou: ' + JSON.stringify(e)); break; }
    }
    console.log('partida', i, 'faltam', await T('[F.falta[0].size, F.falta[1].size].join()'), 'falhas', await T('F.falhas.length'), 'erros', await T('T.erros.length'));
  }
  for (const f of await T('F.falhas')) falhas.add(f); console.log(n, 'tabuletas; acesas', await T('F.acesa.map(s => s.size).join()'), 'sem desenho', JSON.stringify(await T('T._M.semDesenho')));
  if (falhas.size) throw new Error([...falhas].join('\n'));
};
