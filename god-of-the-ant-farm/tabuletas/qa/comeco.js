// o começo da página: a barra que anda, os bocados do fio principal, o que veio pela rede até ao título e até à primeira escolha; e a luz da placa apagada e acesa no meio de uma mesa.
//   TELA=390x700 node qa/foto.js SAIDA celular qa/comeco.js
// (os milissegundos dependem da máquina: com ela ocupada, compare-se o maior bocado com os de antes, medidos na mesma hora)
module.exports = async ({ page, foto, T, base }) => {
  const [w, h] = (process.env.TELA || '390x700').split('x').map(Number); await page.setViewportSize({ width: w, height: h });
  await page.addInitScript(() => { window.LONGAS = []; window.BARRA = []; new PerformanceObserver(l => { for (const e of l.getEntries()) LONGAS.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ entryTypes: ['longtask'] });
    const o = setInterval(() => { const a = document.getElementById('abertura'); if (!a) return; const k = +a.style.getPropertyValue('--k') || 0; if (!BARRA.length || BARRA[BARRA.length - 1][1] !== k) BARRA.push([Math.round(performance.now()), k]); if (window.T && T.pronta) clearInterval(o); }, 20); });
  let mb = 0, n = 0; page.on('response', async r => { try { const b = await r.body(); mb += b.length / 1048576; n++; } catch (_) { } });
  await page.goto(base + (process.env.PAG || 'index.html'), { waitUntil: 'commit' }); await page.waitForTimeout(1200); await foto('c0-abrindo'); await page.waitForFunction(() => window.T && T.pronta, null, { timeout: 230000 });
  const m1 = mb, n1 = n; const r = await page.evaluate(() => ({ t: T.Principal.t, barra: BARRA, longas: LONGAS.slice().sort((a, b) => b[1] - a[1]).slice(0, 10), total: Math.round(performance.now()) })); console.log('até ao título: ' + m1.toFixed(2) + ' MB em ' + n1 + ' pedidos', JSON.stringify(r.t)); console.log('a barra: ' + r.barra.map(x => x[0] + ' ms ' + Math.round(x[1] * 100) + '%').join(' · '));
  console.log('os maiores bocados (quando, quanto): ' + JSON.stringify(r.longas)); const pula = r.barra.slice(1).map((x, i) => x[1] - r.barra[i][1]); if (Math.max(...pula.slice(3)) > .25) console.log('FALHOU: a barra pula ' + Math.max(...pula).toFixed(2)); await page.waitForTimeout(2500); await foto('c1-titulo');
  await page.waitForFunction(() => { window.QUIETO = (window.QUIETO || 0) + 1; return QUIETO > 60; }, null, { polling: 500, timeout: 60000 }).catch(() => {}); console.log('meio minuto de título depois: mais ' + (mb - m1).toFixed(2) + ' MB em ' + (n - n1) + ' pedidos');
  // a placa larga a página e devolve
  const luz = await page.evaluate(async () => { const x = T.Cena.renderer.getContext().getExtension('WEBGL_lose_context'); if (!x) return 'sem a extensão'; x.loseContext(); await new Promise(r => setTimeout(r, 1500)); const d = document.querySelector('.escuro'), ha = !!d && !d.firstChild.hidden; x.restoreContext(); await new Promise(r => setTimeout(r, 2500)); return { avisou: ha, saiu: !document.querySelector('.escuro') }; });
  console.log('a luz da placa: ' + JSON.stringify(luz)); if (luz.avisou !== true || luz.saiu !== true) throw new Error('a luz que se apaga não avisou ou não voltou: ' + JSON.stringify(luz)); await page.waitForTimeout(3000); await foto('c2-luz-voltou');
};
