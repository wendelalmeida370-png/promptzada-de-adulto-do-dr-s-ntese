// do nome à escolha do povo, pelo dedo: a capa, e as sete rodadas da primeira partida, cada passo onde a luz aponta. O relógio do jogo vai à mão (só o dele).
//   node qa/foto.js SAIDA celular qa/licao.js      TELA=390x700 a medida da tela · ATE=n para na rodada n · SECO=1 só as fotos dos passos
module.exports = async c => {
  const { page, foto, toca, T } = c; const t0 = Date.now(), diz = m => console.log(((Date.now() - t0) / 1000).toFixed(0) + ' s · ' + m); let n = 0; const ate = +(process.env.ATE || 9);
  if (process.env.TELA) { const [w, h] = process.env.TELA.split('x').map(Number); await page.setViewportSize({ width: w, height: h }); }
  if (!c.semCapa) { await page.waitForTimeout(300); await foto('00-abertura'); }
  await page.waitForFunction(() => window.T && T.pronta, null, { timeout: 200000 }); diz('pronta ' + JSON.stringify(await T('T.Principal.t')));
  await page.evaluate(() => {
    window.passa = async (seg, ate) => {
      const C = T.Cena, R = C.renderer, d = R.render, L = C.Luz, pinta = L.desenha; let mudo = 0; C.manual = true;
      R.render = function (a, b) { if (!mudo) return d.call(R, a, b); }; L.desenha = function (x) { mudo = 1; try { return pinta.call(L, x); } finally { mudo = 0; } };
      let t = 0; try { for (; t < seg; t += 1 / 30) { C.quadro(1 / 30); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
        if (ate && ate(T.Mesa.prova.estado())) break; } } finally { R.render = d; L.desenha = pinta; } window.contaT = (window.contaT || 0) + t; return t; };
    window.pede = () => { const N = T.Ensina, e = document.querySelector('#mesa .mz-mestre'), M = T._M; if (T.Telas.nome) return { tela: T.Telas.nome }; if (!e || !M.vivo) return null;
      const viva = e.classList.contains('viva'), b = viva && e.querySelector('button:not(.mz-pula)'), txt = viva ? e.querySelector('p').textContent : '';
        const meio = r => r && { x: Math.round(r.x + r.w / 2), y: Math.round(r.y + r.h / 2) };
      if (b) { const r = b.getBoundingClientRect(); return { k: 'certo', txt, r: M.rodada, ...meio({ x: r.left, y: r.top, w: r.width, h: r.height }) }; }
      if (viva && N.passo === 'conta') return { k: 'conta', txt, r: M.rodada };
      if (M.perguntando && /2$/.test(N.passo)) { const r = document.querySelector(N.alvo).getBoundingClientRect(); return { k: N.passo, txt: '', r: M.rodada, ...meio({ x: r.left, y: r.top, w: r.width, h: r.height }) }; }
      if (viva && ['pega', 'acende', 'joga', 'armar', 'arma2', 'dobro', 'dobro2'].includes(N.passo)) { const e = T.Mesa.prova.estado(); let p = null; const x = N.alvo;
        if (T.CARTAS[x]) p = e.mao.find(m => m.id === x); else if (x === 'mao') p = e.mao.find(m => T.CARTAS[m.id].f >= 7); else p = meio(T.Mesa.onde(x));
          return p ? { k: N.passo, txt, r: M.rodada, x: p.x, y: p.y } : null; }
      return null; };
  });
  const quadro = () => page.evaluate(() => T.Cena.quadro(1 / 1000));
  if (!c.semCapa) { await page.evaluate(() => window.passa(3)); await page.waitForTimeout(700); await quadro(); await foto('01-titulo');
    const b = await page.evaluate(() => { const r = document.querySelector('#telas .t-jogar').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }); await toca(b.x, b.y); }
  let ult = '', parado = 0; const passos = [];
  for (let i = 0; i < 900; i++) {
    const q = await page.evaluate(async () => { let q = null; await window.passa(1, () => { q = window.pede(); return q; }); return q; });
    if (!q) { if (++parado > 140) throw new Error('a lição parou: ' + JSON.stringify(await page.evaluate(() => T.Mesa.prova.estado()))); if (parado % 6 === 0) { await page.waitForTimeout(120);
      } if (process.env.FOTOS && parado % 2 === 0) { await quadro(); await foto('m' + String(++n).padStart(3, '0')); } continue; }
    if (q.tela) { if (q.tela !== 'titulo') { diz('chegou a ' + q.tela); break; } await page.waitForTimeout(150); continue; }
    parado = 0; if (q.r > ate) break; const ch = q.k + q.txt; if (ch !== ult) { ult = ch; passos.push(q.txt); diz(`r${q.r} ${q.k}: ${q.txt} (${q.txt.length}) t=${(await T('contaT')).toFixed(1)}`);
      await page.evaluate(() => window.passa(.9)); await page.waitForTimeout(60); await quadro(); if (q.r <= ate) await foto('p' + String(++n).padStart(2, '0') + '-r' + q.r + '-' + q.k); }
    if (q.k === 'conta') { await page.evaluate(() => window.passa(1)); continue; }
    const p = await page.evaluate(() => window.pede()); if (p && p.x) { await toca(p.x, p.y); await page.waitForTimeout(90); await page.evaluate(() => window.passa(.35)); }
  }
  const longas = passos.filter(t => t.length > 80); if (longas.length) throw new Error('frase comprida: ' + longas.join(' / ')); diz('segundos de jogo ' + (await T('contaT')).toFixed(0)); return passos;
};
