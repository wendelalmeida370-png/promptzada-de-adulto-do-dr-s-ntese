// o que as provas da mesa usam: o relógio à mão, a espera por um estado, o dedo que arrasta de verdade (toque no telefone, mouse no PC)
module.exports = async ({ page, foto, qual }) => {
  page.on('response', r => { if (r.status() >= 400) console.log('não achou', r.url().replace(/^.*?\d+\//, '')); });
  const [w, h] = (process.env.TELA || (qual === 'celular' ? '390x700' : '')).split('x').map(Number); if (w) await page.setViewportSize({ width: w, height: h });
  await page.waitForFunction(() => window.pronta, null, { timeout: 200000 });
  const est = () => page.evaluate(() => T.Mesa.prova.estado());
  const passa = seg => page.evaluate(s => window.passa(s).then(() => { }), seg);
  // vive até a condição (uma função do estado, em texto) ou estoura
  const ate = async (cond, max) => { const f = cond.toString();
    for (let i = 0; i < (max || 60) + 80; i += 4) {   // (o tempo da mesa corre depressa; as pinturas chegam no relógio de verdade)
      const e = await page.evaluate(async ([f, s]) => { const g = eval('(' + f + ')'); await window.passa(s, g); const e = T.Mesa.prova.estado(); return g(e) ? e : null; },
        [f, 4]); if (e) return e; await page.waitForTimeout(250); } throw new Error('não chegou a ' + f + ': ' + JSON.stringify(await est())); };
  const ve = async nome => { await page.waitForTimeout(450); await page.evaluate(() => window.desenha()); return foto(nome); };
  const cdp = qual === 'pc' ? null : await page.context().newCDPSession(page);
  const dedo = (tipo, pts) => cdp.send('Input.dispatchTouchEvent', { type: tipo, touchPoints: pts });
  const baixa = (x, y) => cdp ? dedo('touchStart', [{ x, y }]) : page.mouse.move(x, y).then(() => page.mouse.down());
  const move = (x, y) => cdp ? dedo('touchMove', [{ x, y }]) : page.mouse.move(x, y);
  const solta = () => cdp ? dedo('touchEnd', []) : page.mouse.up();
  const toca = async (x, y) => { if (cdp) await page.touchscreen.tap(x, y); else await page.mouse.click(x, y); await passa(.1); };
  // arrasta de a para b em n passos, vivendo um pouco em cada um; meio: o que fazer antes de soltar
  const arrasta = async (a, b, o) => { o = o || {}; const n = o.n || 7; await baixa(a.x, a.y); await passa(.05);
    for (let i = 1; i <= n; i++) { await move(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n); await passa(.04); } if (o.meio) await o.meio(); if (o.fica) return;
    await solta(); await passa(.05); };
  return { est, passa, ate, ve, toca, arrasta, baixa, move, solta, cdp, dedo };
};
