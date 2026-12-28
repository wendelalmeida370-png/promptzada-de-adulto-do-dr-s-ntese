// foto: abre as Tabuletas num navegador de verdade, no tamanho pedido, roda um roteiro e fotografa.
//   node qa/foto.js SAIDA [celular|deitado|pc|largo] ROTEIRO.js [página]
// O roteiro é um módulo: module.exports = async ({ page, foto, toca, T }) => { … }
//   foto('nome') grava SAIDA/nome.png · toca(x, y) é o dedo (ou o mouse, no pc) · T('expressão') avalia na página e devolve o valor
// Sem roteiro: abre, espera 6 s e tira uma foto. Sai com 1 se houve erro de página, erro no console ou T.erros.
// PASTA=pasta serve outra pasta: a página feita pela oficina/pagina.js, como ela vai ao ar
// (a página de sempre é index.html; uma peça sozinha se vê numa página dela: qa/bancada-<nome>.html)
const path = require('path'), fs = require('fs'), http = require('http');
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const RAIZ = path.resolve(process.env.PASTA || path.join(__dirname, '..')); const SAIDA = path.resolve(process.argv[2] || '/tmp/tab-fotos'); const QUAL = process.argv[3] || 'celular'; const ROT = process.argv[4];
  const PAG = process.argv[5] || 'index.html?prova=1';
const TELAS = { celular: { viewport: { width: 390, height: 844 }, deviceScaleFactor: +(process.env.DPR || 2), hasTouch: true, isMobile: true }, deitado: { viewport: { width: 844, height: 390 },
  deviceScaleFactor: +(process.env.DPR || 2), hasTouch: true, isMobile: true },
  pc: { viewport: { width: 1440, height: 810 }, deviceScaleFactor: +(process.env.DPR || 1) }, largo: { viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 } };
const TIPO = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.mp3': 'audio/mpeg',
  '.json': 'application/json', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };
(async () => {
  fs.mkdirSync(SAIDA, { recursive: true });
  const srv = http.createServer((q, r) => { const f = path.join(RAIZ, decodeURIComponent(q.url.split('?')[0])); if (!f.startsWith(RAIZ) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404);
    return r.end(); } r.writeHead(200, { 'content-type': TIPO[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise(k => srv.listen(0, '127.0.0.1', k)); const base = 'http://127.0.0.1:' + srv.address().port + '/';
  const nav = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--js-flags=--max-old-space-size=2048'] });
  const page = await (await nav.newContext(TELAS[QUAL] || TELAS.celular)).newPage(); page.setDefaultTimeout(240000); page.setDefaultNavigationTimeout(240000);
  const erros = []; page.on('pageerror', e => erros.push('página: ' + e.message)); page.on('console', m => { if (m.type() === 'error') erros.push('console: ' + m.text().slice(0, 300)); });
  page.on('requestfailed', q => { if (!/^data:|^blob:/.test(q.url())) erros.push('pedido: ' + q.url().replace(base, '') + ' ' + (q.failure() || {}).errorText); });
  const foto = async (nome, o) => { const f = path.join(SAIDA, nome + '.png'); await page.screenshot(Object.assign({ path: f, timeout: 240000 }, o || {})); console.log('foto', f); return f; };
  const toca = (x, y) => (TELAS[QUAL] || {}).hasTouch ? page.touchscreen.tap(x, y) : page.mouse.click(x, y); const T = e => page.evaluate(e);
  let s = 0; const t0 = Date.now();
  try { await page.goto(base + PAG, { waitUntil: 'load' }); if (ROT) await require(path.resolve(ROT))({ page, foto, toca, T, base, qual: QUAL }); else { await page.waitForTimeout(6000); await foto(QUAL);
    } } catch (e) { erros.push('roteiro: ' + (e.stack || e)); try { await foto('erro'); } catch (_) { } }
  try { erros.push(...(await page.evaluate(() => (window.T && window.T.erros) || [])).map(e => 'T.erros: ' + e)); } catch (_) { }
  if (erros.length) { s = 1; console.log('ERROS (' + erros.length + '):\n  ' + [...new Set(erros)].slice(0, 12).join('\n  ')); } else console.log('sem erros');
    console.log(((Date.now() - t0) / 1000).toFixed(0) + ' s'); await nav.close(); srv.close(); process.exit(s);
})();
