// uma partida inteira pelos dedos: node qa/foto.js SAIDA celular|deitado|pc qa/mesa-partida.js "qa/bancada-mesa.html?prova=1&parada=1&eu=grego&ele=asteca&s=3"
// joga de todos os jeitos (toque e botão, arrastar, passar pelo braseiro, o milagre, o dobro) e confere que cada gesto fez o que devia, uma vez só.
//   FOTOS=1: uma foto em cada passo novo da fita e em cada estado · PARA=n: só até a rodada n · TELA=360x640 · BOM=1: escolhe como o campeão (para ver a vitória)
module.exports = async c => {
  const D = await require(__dirname + '/mesa-dedo.js')(c), { T, page } = c; const fotos = +(process.env.FOTOS || 0), para = +(process.env.PARA || 99);
  await page.evaluate(() => { window.VISTOS = {}; window.PASSOS = []; T.ouve('mesa.passo', p => { PASSOS.push(p); }); }); let n = 0; const ja = {};
  const ve = async nome => { if (!fotos || ja[nome] >= fotos) return; ja[nome] = (ja[nome] || 0) + 1; await D.ve(String(n++).padStart(3, '0') + '-' + nome); };
  // anda até poder agir, fotografando cada tipo de passo no meio dele
  const anda = async () => { for (let i = 0; i < 400; i++) {
      const e = await page.evaluate(async () => {
          const i = PASSOS.length; await window.passa(6, e => e.fase !== 'mostra' && e.fase !== 'fora' || e.pergunta || PASSOS.length > i || window.fim);
          return Object.assign(T.Mesa.prova.estado(), { acabou: window.fim }); });
    if (e.acabou || e.pergunta || e.fase !== 'mostra' && e.fase !== 'fora') return e;
    if (fotos && e.passo && !(ja[e.passo] >= fotos)) { await D.passa(/vira|destino|milagre|conjunto|fim/.test(e.passo) ? 1.45 : .38); await ve(e.passo);
      } } throw new Error('a mesa parou: ' + JSON.stringify(await D.est())); };
  // a linha que explica nunca fica por cima da que vai no dedo
  const livre = () => T(`(() => { const d = T._M.dedo, e = document.querySelector('#mesa .mz-acao'); if (!d || !d.m || !e.matches('.viva:not(.tapa)')) return ''; const c = d.m.p.cur, L = T._M.L, p = e.querySelector('p').getBoundingClientRect(), x = c.x + L.x0, y = c.y + L.y0;
    const w = Math.min(x + c.w * .5, p.right) - Math.max(x - c.w * .5, p.left), h = Math.min(y + c.w * .7, p.bottom) - Math.max(y - c.w * .7, p.top); return w > 4 && h > 4 ? 'a linha cobre a tabuleta do dedo: ' + w.toFixed(0) + ' x ' + h.toFixed(0) : ''; })()`);
  const falha = []; const certo = (q, o) => { if (!q) falha.push(o); }; let k = 0, jogou = 0; await D.passa(.2);
  for (let volta = 0; volta < 80; volta++) {
    let e = await anda(); if (e.acabou) break; if (e.r > para) break;
    if (e.pergunta) { await page.waitForTimeout(350); await ve('pergunta'); e = await D.est(); const b = e.pergunta.find(x => x.id === 'sim') || e.pergunta[0];
      await D.toca(b.x, b.y); continue; }
    if (e.fase === 'troca') { await D.passa(1.2); e = await D.est(); await D.toca(e.mao[1].x, e.mao[1].y); await D.toca(e.mao[3].x, e.mao[3].y); await D.passa(.4);
      await ve('troca'); e = await D.est(); await D.toca(e.trocar.x, e.trocar.y); continue; }
    if (e.fase === 'alvo') { await ve('alvo'); await D.toca(e.mao[0].x, e.mao[0].y); continue; }
    await D.passa(1); e = await D.est(); await ve('escolha'); const antes = e.mao.length, r = e.r; k++;
    if (k === 2) { const m = await T('T.Mesa.prova.onde("milagre")'); await D.toca(m.x, m.y); await page.waitForTimeout(350); await ve('milagre-pergunta');
      e = await D.est(); if (e.pergunta) { const b = e.pergunta.find(x => x.id === 'sim') || e.pergunta[0]; await D.toca(b.x, b.y); } continue; }
    if (k === 6) { const m = await T('T.Mesa.prova.onde("no")'); if (m && m.w) { await D.toca(m.x, m.y); await page.waitForTimeout(350); await ve('dobro-pergunta');
        e = await D.est(); if (e.pergunta) { const b = e.pergunta.find(x => x.id === 'sim') || e.pergunta[0]; await D.toca(b.x, b.y); } continue; } }
    const jeito = k % 3; let i = (k * 7) % e.mao.length;
    if (process.env.BOM) { const id = await T('T.IA.escolhe(T.Regra.vista(T._M.s, 0), { forca: 3, jeito: {} }).id'), q = e.mao.findIndex(x => x.id === id); if (q >= 0) i = q; } const m = e.mao[i];
    if (jeito === 0) { await D.toca(m.x, m.y); await D.passa(.7); e = await D.est(); certo(e.sel === m.id, `rodada ${r}: o toque escolheu ${e.sel}, não ${m.id}`);
      if (e.acender) { await D.toca(e.acender.x, e.acender.y); await D.passa(.5); await ve('acesa-escolhida'); } else await ve('escolhida'); e = await D.est();
      await D.toca(e.jogar.x, e.jogar.y); }
    else if (jeito === 1) { await D.arrasta(m, e.altar, { meio: async () => { await D.passa(.4); const x = await livre(); certo(!x, x + ' (no altar)'); await ve('no-altar'); } }); }
    else { await D.arrasta(m, e.braseiro, { fica: 1 }); await D.passa(.3); const x = await livre(); certo(!x, x + ' (no braseiro)'); await ve('no-braseiro');
      for (let j = 1; j <= 6; j++) { await D.move(e.braseiro.x + (e.altar.x - e.braseiro.x) * j / 6, e.braseiro.y + (e.altar.y - e.braseiro.y) * j / 6); await D.passa(.05);
        } await D.solta(); }
    await D.passa(.1); e = await D.est(); if (e.fase === 'escolha') { certo(false, `rodada ${r}: a jogada (jeito ${jeito}) não saiu: ${m.id}`);
      const x = await T('T._M.sel && (T._M.escolheSel(null), 1)'); continue; } jogou++; await D.passa(.7); e = await D.est();
      certo(e.mao.length === antes - 1 || e.r !== r, `rodada ${r}: a mão tinha ${antes} e ficou com ${e.mao.length}`);
  }
  await ve('fim-de-tudo'); await T('desenha()'); const r = await T('JSON.stringify({ fim: window.fim, cena: T.Cena.conta(), semDesenho: T.Mesa.prova.estado().semDesenho, ' +
    'passos: PASSOS.reduce((o, p) => (o[p.e] = (o[p.e] || 0) + 1, o), {}) })'); console.log('jogadas', jogou, r); if (falha.length) throw new Error(falha.join('\n'));
};
