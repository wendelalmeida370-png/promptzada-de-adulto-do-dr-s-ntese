// O Quinto Sol pelo dedo: a que vai ao fogo, na ponta da mão, não rouba o toque da vizinha; tocar nela tira-a de lá, e a frase não fica a mentir.
//   node qa/foto.js SAIDA celular qa/mesa-fogo.js "qa/bancada-mesa.html?prova=1&parada=1&para=1&eu=asteca&s=5"
module.exports = async c => {
  const D = await require(__dirname + '/mesa-dedo.js')(c), { T, page } = c; const falha = [], certo = (q, o) => { console.log((q ? 'ok   ' : 'NÃO  ') + o); if (!q) falha.push(o); };
  let e = await D.ate(x => x.fase === 'troca'); await D.passa(1); e = await D.est(); await D.toca(e.trocar.x, e.trocar.y);
  e = await D.ate(x => x.fase === 'escolha', 90); await D.passa(.9);
  const convite = () => T('T._M.convite'), alvo = () => T('T._M.armado && T._M.armado.alvo');
  const arma = async i => { const m = await T('T.Mesa.prova.onde("milagre")'); await D.toca(m.x, m.y); await page.waitForTimeout(350); e = await D.est();
    const b = e.pergunta.find(x => x.id === 'sim'); await D.toca(b.x, b.y); await page.waitForTimeout(350); await D.passa(.6); e = await D.est(); await D.toca(e.mao[i].x, e.mao[i].y); await D.passa(.7); e = await D.est(); };
  for (const [i, viz] of [[0, 1], [4, 3]]) {
    await arma(i); const id = e.mao[i].id; certo(await alvo() === id, `a ${i}.ª vai ao fogo`); await D.ve('fogo-' + i);
    await D.toca(e.mao[viz].x, e.mao[viz].y); await D.passa(.7); e = await D.est();
    certo(e.sel === e.mao[viz].id && await alvo() === id, 'tocar na vizinha escolhe a vizinha, e a outra continua no fogo'); await D.ve('fogo-' + i + '-escolhida');
    e = await D.est(); await D.toca(e.mao[i].x, e.mao[i].y); await D.passa(.7); certo(!await alvo() && !/ganha/.test(await convite()), 'tocar nela tira-a do fogo: «' + await convite() + '»');
    await T('T._M.escolheSel(null)'); await D.passa(.5); }
  if (falha.length) throw new Error(falha.length + ' falharam');
};
