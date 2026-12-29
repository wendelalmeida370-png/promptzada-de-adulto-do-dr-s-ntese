/* vivo: puts the page's horse into vivo.html, whole in one file that any browser opens, and, if asked, photographs it there: a phone's window and a computer's, the four ways of being, and the head from near (and once without antialiasing).
     node arte/gente/cavalo/vivo.js PASTA SAIDA.html      PASTA: where cavalo-pagina.json, .bin and cavalo-relevo.png are
     bash qa/navegador.sh node arte/gente/cavalo/vivo.js PASTA SAIDA.html PASTA_DAS_FOTOS      (leaves with 1 if the page, the console or WebGL complains) */
const fs = require('fs'), path = require('path'), le = a => fs.readFileSync(a, 'utf8'), aqui = a => le(path.join(__dirname, a)), [pasta, saida, fotos] = process.argv.slice(2);
let h = aqui('vivo.html'); const poe = (a, b) => { if (h.split(a).length !== 2) throw new Error('the mark ' + a + ' is not there once'); h = h.split(a).join(b); };
poe('/*PASSO*/', aqui('passo.js')); poe('/*PAGINA*/', aqui('pagina.js')); poe('/*JSON*/0', le(path.join(pasta, 'cavalo-pagina.json'))); poe('/*BIN*/', fs.readFileSync(path.join(pasta, 'cavalo-pagina.bin')).toString('base64')); { const r = path.join(pasta, 'cavalo-relevo.png'); poe('/*RELEVO*/', fs.existsSync(r) ? fs.readFileSync(r).toString('base64') : ''); } fs.writeFileSync(saida, h); console.log('the page', fs.statSync(saida).size, 'bytes');
if (fotos) (async () => {
  const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'), b = await chromium.launch({ args: ['--enable-unsafe-swiftshader'] }), erros = []; fs.mkdirSync(fotos, { recursive: true });
  for (const [nome, w, hh, d, movel] of [['celular', 390, 780, 2, true], ['computador', 1280, 720, 1, false], ['liso', 1280, 720, 1, false]]) {
    const c = await b.newContext({ viewport: { width: w, height: hh }, deviceScaleFactor: d, isMobile: movel, hasTouch: movel }), p = await c.newPage(); p.on('pageerror', e => erros.push(nome + ': ' + e.message)); p.on('console', m => { if ((m.type() === 'error' || m.type() === 'warning') && !/GPU stall due to ReadPixels/.test(m.text())) erros.push(nome + ' ' + m.type() + ': ' + m.text().slice(0, 200)); });  // (the stall is the photograph's own)
    await p.goto('file://' + path.resolve(saida) + (nome === 'liso' ? '#liso' : '')); await p.waitForFunction(() => window.CENA && CENA.pronto(), null, { timeout: 90000 }); await p.evaluate(() => { CENA.solto = false; });
    for (const [a, v, giro, longe, alvo] of [['passo', 1.7, 62, 1, [0, .98, -.18]], ['trote', 3.6, 90, 1, [0, .98, -.18]], ['galope', 11, 78, 1, [0, .98, -.18]], ['parado', 0, 40, 1, [0, .98, -.18]], ['cabeca', 0, 58, movel ? .16 : .36, [0, 1.80, 1.12]], ['cabeca-galope', 11, 96, movel ? .16 : .36, [0, 1.66, 1.32]]].slice(nome === 'liso' ? 5 : 0)) {
      const bt = `button[data-v="${v}"]`; await (movel ? p.tap(bt) : p.click(bt));
      const r = await p.evaluate(([giro, longe, alvo]) => { Object.assign(CENA, { giro, longe, alvo, cpu: 0, n: 0 }); for (let i = 0; i < 66; i++) CENA.quadro(1 / 30, true); const ms = CENA.cpu / CENA.n; CENA.quadro(1 / 30); return { v: CENA.v, ms, erro: CENA.erro(), abriu: CENA.abriu }; }, [giro, longe, alvo]); if (r.erro || r.v !== v) erros.push(nome + ' ' + a + ': WebGL error ' + r.erro + ', at ' + r.v + ' m/s');
      await p.screenshot({ path: path.join(fotos, `nav-${nome}-${a}.jpg`), type: 'jpeg', quality: 90, timeout: 150000 }); console.log(nome, a, 'at', r.v, 'm/s: movement and skin', r.ms.toFixed(2), 'ms a frame; opened in', r.abriu.toFixed(0), 'ms');
    }
    await c.close();
  }
  await b.close(); console.log(erros.length ? erros.join('\n') + '\nFAILS' : 'passes: no error of the page, of the console nor of WebGL'); process.exit(erros.length ? 1 : 0);
})();
