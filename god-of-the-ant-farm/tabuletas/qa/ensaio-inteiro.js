// do título à arca, com o dedo, no relógio à mão: ARV=. FOTOS=1 TELA=390x760 node qa/foto.js SAIDA celular qa/ensaio-inteiro.js "qa/bancada-telas.html?jogo=1" (o ensaio do diretor, 24/12: 275 s, sem um erro)
const path = require('path');
module.exports = async c => {
  const { page, foto, toca, T } = c; const QA = path.join(process.env.ARV, 'qa'); const t0 = Date.now(); const diz = m => console.log(((Date.now() - t0) / 1000).toFixed(0) + ' s · ' + m);
  await page.waitForFunction(() => window.T && T.pronta, null, { timeout: 230000 }); diz('pronta');
  await page.evaluate(() => {
    window.passa = async (seg, ate) => {
      const C = T.Cena, R = C.renderer, d = R.render, L = C.Luz, pinta = L.desenha; let mudo = 0; C.manual = true;
      R.render = function (a, b) { if (!mudo) return d.call(R, a, b); }; L.desenha = function (x) { mudo = 1; try { return pinta.call(L, x); } finally { mudo = 0; } };
      let t = 0; try { for (; t < seg; t += 1 / 30) { C.quadro(1 / 30); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
        if (ate && ate(T.Mesa.prova.estado())) break; } } finally { R.render = d; L.desenha = pinta; } return t; };
    window.desenha = () => T.Cena.quadro(1 / 1000); window.pronta = 1; window.fim = null;
    const P0 = T.Mesa.partida; T.Mesa.partida = p => { window.fim = null; window.partidaDe = p; const r = P0(p); r.then(x => { window.fim = x || { saiu: 1 }; }); return r; };
  });
  const passa = s => page.evaluate(s => window.passa(s).then(() => { }), s);
  const ve = async (nome, ms, seg) => { if (seg !== 0) await passa(seg || 1.2); await page.waitForTimeout(ms || 900); await page.evaluate(() => window.desenha()); await foto(nome); diz(nome); };
  const bota = async sel => { const b = await page.evaluate(s => { const e = [...document.querySelectorAll('#telas ' + s)].filter(x => { const r = x.getBoundingClientRect(); return r.width > 4 && r.height > 4;
    }).pop(); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, t: e.textContent.trim().slice(0, 40) }; }, sel);
    if (!b) { diz('NÃO ACHEI ' + sel); return null; } await toca(b.x, b.y); return b; };
  const tela = () => page.evaluate(() => { const n = [...document.querySelectorAll('#telas .tela')].pop();
    return (n && (n.dataset.tela || n.className)) + ' | ' + (n ? n.textContent.replace(/\s+/g, ' ').slice(0, 160) : ''); });
  await ve('01-titulo', 1500, 2.5); await bota('.t-jogar'); await page.waitForTimeout(2500); diz(await tela()); await ve('02-escolha', 1500);
  await bota('[data-ac="vai"][data-p="' + (process.env.POVO || 'asteca') + '"]'); await ve('03-escolha-povo', 1800); await bota('.pe .botao.ouro'); await page.waitForTimeout(2500); diz(await tela());
    await ve('04-arca', 1500);
  for (let i = 0; i < 6; i++) { const s = await tela(); if (!/arca/i.test(s.split('|')[0]) &&
    !(await page.evaluate(() => !!document.querySelector('#telas [data-ac="toca"], #telas [data-ac="todas"], #telas [data-ac="vira"]')))) break;
    if (await page.evaluate(() => !!document.querySelector('#telas [data-ac="toca"]'))) { for (let k = 0; k < 3; k++) { await bota('[data-ac="toca"]'); await passa(.5); await page.waitForTimeout(500);
      } await ve('05-arca-abre-' + i, 900, .8); await page.waitForTimeout(3500); await passa(2.5); await ve('06-costas-' + i, 900); }
    if (await bota('[data-ac="todas"]')) { await page.waitForTimeout(3500); await passa(2); await ve('07-viradas-' + i, 1500); }
    if (!(await bota('[data-ac="segue"]'))) await bota('[data-ac="mais"]'); await page.waitForTimeout(2500); await passa(1); diz(await tela()); }
  await ve('08-terra', 1800);
  const porTexto = async re => { const b = await page.evaluate(r => { const e = [...document.querySelectorAll('#telas button')].filter(x => new RegExp(r).test(x.textContent) &&
    x.getBoundingClientRect().width > 4).pop(); if (!e) return null; const q = e.getBoundingClientRect(); return { x: q.left + q.width / 2, y: q.top + q.height / 2 }; }, re);
      if (!b) { diz('NÃO ACHEI ' + re); return null; } await toca(b.x, b.y); return b; };
  await porTexto('Jogar com'); await page.waitForTimeout(3000); diz(await tela()); await ve('11-antes', 1800); await ve('12-antes', 2500); await bota('[data-ac="joga"]'); diz('a mesa');
  // a mesa se arma: o relógio dela à mão até haver partida
  for (let i = 0; i < 200; i++) { const ok = await page.evaluate(() => { T.Cena.manual = true; T.Cena.quadro(1 / 30); const m = T.Mesa.prova._; return !!(m && m.vivo && m.el && m.el.painel); }); if (ok) break;
    await page.waitForTimeout(250); }
  if (process.env.SO_TELAS) return;
  const nomes = {}; const c2 = Object.assign({}, c, { foto: async n => { diz('mesa ' + n); return foto('m-' + n); } });
  await require(path.join(QA, 'mesa-partida.js'))(c2); diz('fim ' + JSON.stringify(await page.evaluate(() => window.fim)));
  await page.waitForTimeout(4000); await passa(2); diz(await tela()); await ve('20-resultado', 2500); await page.waitForTimeout(2500); await ve('21-resultado', 1500); await bota('[data-ac="segue"]');
    await page.waitForTimeout(3000); diz(await tela()); await ve('22-depois', 2000);
  if (await page.evaluate(() => !!document.querySelector('#telas [data-ac="toca"]'))) { for (let k = 0; k < 3; k++) { await bota('[data-ac="toca"]'); await passa(.5); await page.waitForTimeout(500);
    } await ve('23-arca', 900, .8); await page.waitForTimeout(3500); await passa(2.5); await bota('[data-ac="todas"]'); await page.waitForTimeout(3500); await passa(2); await ve('24-premio', 1500);
    if (!(await bota('[data-ac="segue"]'))) await bota('[data-ac="mais"]'); await page.waitForTimeout(2500); diz(await tela()); await ve('25-de-volta', 2000); }
  diz(JSON.stringify(await page.evaluate(() => ({ erros: T.erros, cena: T.Cena.conta() })))); };
