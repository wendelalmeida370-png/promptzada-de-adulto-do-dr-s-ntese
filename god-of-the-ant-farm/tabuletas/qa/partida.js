// O jogo inteiro pelo dedo, na página de verdade: capa → lição → escolha do povo → arca → mapa → partida → resultado → arca → mapa.
//   node qa/foto.js SAIDA celular|deitado|pc qa/partida.js     TELA=390x700 · POVO=asteca · SEMLICAO=1 (já sabe jogar) · FOTOS=n (n fotos de cada tipo de passo da partida) · PARTIDAS=3 (segue na Jornada até a n-ésima) · TELAS=1 (no fim, álbum, baralho e mesa livre)
// Só o relógio do jogo vai à mão (T.Cena.manual): os quadros da página são dela. No fim, a mesa diz quantos segundos durou cada parte de uma rodada.
const path = require('path');
module.exports = async c => {
  const { page, foto, toca, T, qual } = c, t0 = Date.now(), diz = m => console.log(((Date.now() - t0) / 1000).toFixed(0) + ' s · ' + m); process.env.TELA = process.env.TELA || (qual === 'celular' ? '390x700' : '');
  if (process.env.TELA) { const [w, h] = process.env.TELA.split('x').map(Number); await page.setViewportSize({ width: w, height: h }); }
  await foto('00-abertura'); await page.waitForFunction(() => window.T && T.pronta, null, { timeout: 200000 }); diz('pronta ' + JSON.stringify(await T('T.Principal.t')));
  await page.evaluate(() => {
    window.passa = async (seg, ate) => {                     // o relógio do jogo, sem desenhar os quadros do meio
      const C = T.Cena, R = C.renderer, d = R.render, L = C.Luz, pinta = L.desenha; let mudo = 0; C.manual = true; const quer = n => R.getRenderTarget() && !n;
      R.render = function (a, b) { if (!mudo) return d.call(R, a, b); }; L.desenha = function (x) { mudo = 1; try { return pinta.call(L, x); } finally { mudo = 0; } };
      let t = 0; try { for (; t < seg; t += 1 / 30) { C.quadro(1 / 30); await new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
        if (ate && ate(T.Mesa.prova.estado())) break; } } finally { R.render = d; L.desenha = pinta; } window.contaT = (window.contaT || 0) + t; return t; };
    window.desenha = () => T.Cena.quadro(1 / 1000); window.pronta = 1; window.fim = null; window.TEMPO = {}; let ant = null;
    T.ouve('mesa.passo', p => { const t = T._M.t; if (ant && t >= ant.t) { const o = TEMPO[ant.e] = TEMPO[ant.e] || { n: 0, s: 0 }; o.n++; o.s += t - ant.t; } ant = { e: p.e, t }; });
    const P0 = T.Mesa.partida; T.Mesa.partida = p => { window.fim = null; const r = P0(p); r.then(x => { window.fim = x || { saiu: 1 }; window.durou = T._M.t; }); return r; };
  });
  const passa = s => page.evaluate(s => window.passa(s).then(() => { }), s);
  const ve = async (nome, ms, seg) => { if (seg !== 0) await passa(seg || 1.2); await page.waitForTimeout(ms || 900); await page.evaluate(() => window.desenha()); await foto(nome); diz(nome); };
  const acha = (sel, re) => page.evaluate(([s, re]) => { const e = [...document.querySelectorAll('#telas ' + s)].filter(x => { const r = x.getBoundingClientRect();
    return r.width > 4 && r.height > 4 && !x.disabled && (!re || new RegExp(re).test(x.textContent)); }).pop(); if (!e) return null;
    const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height, t: e.textContent.trim().slice(0, 60) }; }, [sel, re || '']);
  const bota = async (sel, re) => { for (let i = 0; i < 24; i++) { const b = await acha(sel, re); if (b) { await toca(b.x, b.y); await page.waitForTimeout(60); await passa(.1); return b;
    } await passa(.3); await page.waitForTimeout(200); } throw new Error('não achei ' + sel + ' ' + (re || '') + ' em ' + await nome()); };
  const nome = () => T('T.Telas.nome'), espera = async n => { for (let i = 0; i < 200; i++) { if ((await nome()) === n) return; await passa(.4); await page.waitForTimeout(150);
    } throw new Error('não chegou a ' + n + ', está em ' + await nome()); };
  // a arca: toca até abrir, vira as três, segue
  const arca = async p => { await ve(p + '-arca', 1200); for (let k = 0; k < 14; k++) {
    const e = await page.evaluate(() => ['toca', 'vira', 'todas', 'segue', 'mais'].filter(a => [...document.querySelectorAll(`#telas [data-ac="${a}"]`)].some(x => x.getBoundingClientRect().width > 4 &&
      getComputedStyle(x).visibility !== 'hidden')));
      if (e.includes('segue') || e.includes('mais') && !e.includes('toca')) break; if (e.includes('todas')) { await ve(p + '-arca-tres', 1500, 2); await bota('[data-ac="todas"]');
        await page.waitForTimeout(1500); await passa(2.5); await ve(p + '-arca-viradas', 1500); } else if (e.includes('toca')) await bota('[data-ac="toca"]').catch(() => 0);   // numa máquina cheia ela pode ter-se aberto entre o olhar e o toque: o laço olha outra vez
      await passa(.8); await page.waitForTimeout(500); }
    await bota('[data-ac="segue"], [data-ac="mais"]'); await page.waitForTimeout(800); await passa(1); };
  if (process.env.SEMLICAO) { await ve('01-titulo', 1500, 3); await bota('button', 'Já sei jogar'); }
  else { await ve('01-titulo', 1500, 3); await bota('.t-jogar'); await require('./licao.js')(Object.assign({}, c, { semCapa: 1, foto: n => foto('02-licao-' + n) })); }
  await espera('escolha'); await ve('03-escolha', 2500); if (qual === 'celular' || qual === 'deitado') await bota('[data-ac="vai"][data-p="' + (process.env.POVO || 'asteca') + '"]');
    else await bota('.e-povo[data-povo="' + (process.env.POVO || 'asteca') + '"]');
  await ve('04-escolha-povo', 1800); await bota('[data-ac="quero"]'); await espera('arca'); await arca('05'); await page.waitForTimeout(800); while ((await nome()) === 'arca') await arca('05b');
  const quantas = +(process.env.PARTIDAS || 1); for (let vez = 1; vez <= quantas; vez++) { const pre = vez > 1 ? vez + '-' : '';
  await espera('jornada'); await ve(pre + '06-mapa', 2000); const j = await acha('button', '^(Jogar com|Contra)'); if (j) await bota('button', '^(Jogar com|Contra)'); else { await bota('button', 'Sete Colinas');
    await bota('button', '^Jogar com'); }
  await page.waitForTimeout(500); await passa(.8); await ve(pre + '07-antes', 2000); await bota('[data-ac="joga"]');
  for (let i = 0; i < 200; i++) { if (await page.evaluate(() => { T.Cena.manual = true; T.Cena.quadro(1 / 30); const m = T.Mesa.prova._; return !!(m && m.vivo && m.el && m.el.painel); })) break;
    await page.waitForTimeout(250); }
  await page.evaluate(() => { TEMPO = {}; }); await require(path.join(__dirname, 'mesa-partida.js'))(Object.assign({}, c, { foto: n => foto(pre + '08-mesa-' + n) })); const f = await T('window.fim');
    diz('fim ' + JSON.stringify(f));
  diz('a partida durou ' + (await T('durou')).toFixed(0) + ' s de mesa (sem o tempo de pensar). Por parte: ' +
    await page.evaluate(() => Object.entries(TEMPO).sort((a, b) => b[1].s - a[1].s).map(([k, o]) => `${k} ${o.n}×${(o.s / o.n).toFixed(1)}`).join(' · ')));
  await espera('resultado'); await ve(pre + '09-resultado', 2500, 2.5); await bota('[data-ac="segue"]'); await page.waitForTimeout(800); await passa(1); for (let i = 0; i < 4 && (await nome()) === 'arca';
    i++) await arca(pre + '10-' + i); }
  await espera('jornada'); await ve('11-mapa', 2000);
  if (process.env.TELAS) for (const [n, ac] of [['album', 'album'], ['baralho', 'baralho'], ['livre', 'livre']]) { await page.evaluate(n => { const a = T.Telas.atual; a.fim({ ir: n }); }, n);
    await espera(n); await ve('12-' + n, 3500, 2); }
  const s = await page.evaluate(() => ({ erros: T.erros.length, semDesenho: T._M.semDesenho || {}, faltam: T.Som.faltam || {}, cena: T.Cena.conta() })); diz(JSON.stringify(s));
    if (s.erros) throw new Error('T.erros tem ' + s.erros);
};
