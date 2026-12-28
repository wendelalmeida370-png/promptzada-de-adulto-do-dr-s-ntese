// moeda-jogo: bash qa/navegador.sh node qa/visual/moeda-jogo.js PASTA [romano,grego,…] — o dinheiro de cada povo no próprio jogo, num celular em pé
// (390 × 844, 2 pontos por px), na metrópole pronta: o corpo de uma pessoa de cada povo com moedas em casa — a linha sob o nome (26 px) e «O
// dinheiro» do diário (a moeda viva, D-1075: 176 px, batida em relevo). Prova: a figura à vista é a do dinheiro do povo dela (com o rosto de quem o governa agora, onde se cunha), inteira,
// desenhada e por cima de tudo, ela e o número (nem as palavras do começo da vida por cima); no romano, outro governante é outra figura em um segundo; nenhum erro de página, de console nem de módulo.
// Fotos: ROMANO.png… (a tela), ROMANO-diario.png e a folha moedas-no-jogo.png.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'); const path = require('path'), fs = require('fs'); const ROOT = path.resolve(__dirname, '../..');
const OUT = path.resolve(process.argv[2] || path.join(require('os').tmpdir(), 'moeda-jogo')); fs.mkdirSync(OUT, { recursive: true });
const POVOS = (process.argv[3] || 'romano,grego,egipcio,nordico,asteca').split(',');
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=6144', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); page.setDefaultTimeout(480000);
  const errs = []; page.on('pageerror', e => errs.push(e.message + ' ' + (e.stack || '').split('\n').slice(0, 3).join(' | '))); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver Message|GPU stall/.test(t)) errs.push(t.slice(0, 220)); });
  await page.addInitScript(() => { const r0 = window.requestAnimationFrame.bind(window); window.requestAnimationFrame = cb => (cb && (cb.name === 'loop' || cb.name === 'frame') ? 0 : r0(cb)); try { localStorage.clear(); } catch (e) { /* no store: nothing to clear */ } });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort()); await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(900);
  await page.addScriptTag({ path: path.join(ROOT, 'worlds', 'metropole.js') });
  const E = (f, a) => page.evaluate(f, a), wait = ms => page.waitForTimeout(ms), fails = [], tiras = [];
  const ok = (n, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | moeda-jogo ${n} | ${info}`); if (!c) fails.push(n); };
  const shot = async (n, clip) => { const f = path.join(OUT, n + '.png'), b = await page.screenshot({ path: f, clip, timeout: 480000 }); console.log('foto: ' + f); return b.toString('base64'); };
  await E(() => {
    window.__T = { ui(n) { for (let k = 0; k < n; k++) { G.debug.step(0.02); G.Avatar.frame(1 / 30); G.IncUI.frame(1 / 30); } }, god(f) { G.inSim++; try { return f(); } finally { G.inSim--; } }, pot: v => G.Depot.get(G.Eco.coinRef(v), 'moedas') };
    G.Realm.setQuality('baixa'); G.Save.apply(JSON.parse(G.Ready.data.metropole)); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true;
    const s = G.S.weather; s.rain = 0; if (s.storm) s.storm = 0; window.__T.god(() => G.Politics.divinePeace());
  });
  // (what the line under the name shows: its picture, whose it should be, where it is)
  // (the words of the moment catch no pointer: made to, for the look, or a card of words over the money's number is not seen by it)
  const ve = sel => E(sel => { const v = G.Possess.body(), i = document.querySelector(sel); if (!v || !i) return { falta: 1 }; const bn = document.querySelector('#inc-banner'); if (bn) bn.style.pointerEvents = 'auto'; const meio = e => { const q = e.getBoundingClientRect(); return document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2); };
    const r = i.getBoundingClientRect(), t = meio(i), nu = i.parentNode.querySelector('b'), tn = nu && meio(nu), px = Math.round(r.width), M = G.Moeda.de(v), R = G.Politics.ruler(G.Fac.ofV(v)); if (bn) bn.style.pointerEvents = ''; const viva = i.localName === 'moeda-viva', w = viva && G.CunhoVivo.visto('bolsa'); return { src: viva ? !!w && w.k === G.CunhoVivo.de(v).chave : i.src === G.Moeda.src(v, px), px, feita: viva ? !!w && w.pronta : i.complete && i.naturalWidth > 0, relevo: viva || /^data:image\/png|^blob:/.test(i.src), topo: !!t && (t === i || i.parentNode.contains(t) || t.contains(i)) && (!nu || !!tn && (nu.contains(tn) || i.parentNode.contains(tn) || tn.contains(i))), dentro: r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight, rei: M.rei || 0, governa: R ? R.id : 0, quem: R ? `${R.name}, ${Math.floor(R.age)}` : '—', nome: G.Moeda.quanto(__T.pot(v), v), chave: M.chave }; }, sel);
  // (what is struck comes when it is ready: under this slow page, in a minute or two)
  const bate = f => page.waitForFunction(f, null, { timeout: 420000, polling: 500 }).then(() => true, () => false);
  for (const civ of POVOS) {
    const quem = await E(civ => {
      const T = window.__T; if (G.Possess.body()) { G.Modes.leave('deus'); for (let k = 0; k < 400 && G.Modes.state !== 'GOD'; k++) G.Main.frameFor(100, true); }
      const v = [...G.S.villagers.values()].filter(o => G.Fac.ofV(o) && G.Fac.ofV(o).civ === civ && o.age >= 20 && o.age < 50 && !o.sleeping && !o.inside && o.home && G.Possess.can(o).ok && T.pot(o) >= 2).sort((a, c) => a.id - c.id)[0]; if (!v) return '';
      T.god(() => { G.Vg.endTask(v); v.path = null; }); if (!G.Modes.enter(v)) return ''; for (let k = 0; k < 400 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33, true);
      G.Input3D.touch = true; G.Input3D.device = 'touch'; if (G.IncUI.touchOn) G.IncUI.touchOn(true); G.S.time = 0.42; for (let k = 0; k < 3; k++) G.Main.frameFor(33, true); T.ui(20); return v.name;
    }, civ);
    if (!quem) { ok(civ, false, 'ninguém com moedas para viver'); continue; } await wait(500);
    const pronta = await bate(() => { const v = G.Possess.body(), i = document.querySelector('.bo-chip .mo-fig'); if (!v || !i) return false; G.IncUI.frame(1 / 30); return !!G.CunhoVivo.figura(G.Moeda.de(v), 26) && i.src === G.Moeda.src(v, 26); }); const a = await ve('.bo-chip .mo-fig'), cunha = civ === 'romano' || civ === 'grego'; tiras.push([civ, await shot(civ, { x: 0, y: 0, width: 390, height: 844 }).then(() => shot(civ + '-topo', { x: 0, y: 0, width: 390, height: 210 }))]);
    ok(`${civ} a linha sob o nome`, !a.falta && a.src && a.feita && a.topo && a.dentro && a.px === 26 && pronta && (!cunha || (a.rei && a.rei === a.governa)), `${quem}: ${a.nome}; ${cunha ? 'o rosto de ' + a.quem : 'sem rosto'}${a.src ? '' : '; OUTRA FIGURA'}${a.topo ? '' : '; TAPADA'}; ${a.px} px, ${pronta ? 'em relevo' : 'SEM RELEVO'}`);
    if (civ === 'romano') { // (a new ruler, a new die: in a second, with nothing else changed)
      const o = await E(() => { const T = window.__T, v = G.Possess.body(), f = G.Fac.ofV(v), i = () => document.querySelector('.bo-chip .mo-fig').src, antes = i(), l0 = f.leader; const q = [...G.S.villagers.values()].find(w => G.Fac.idOfV(w) === f.id && w.id !== l0 && w.age >= 30); f.leader = q.id; for (let k = 0; k < 30; k++) G.IncUI.frame(1 / 30); const outro = i(); f.leader = l0; for (let k = 0; k < 30; k++) G.IncUI.frame(1 / 30); return { mudou: outro !== antes, volta: i() === antes, quem: q.name }; });
      ok('romano outro governante, outro cunho', o.mudou && o.volta, `com ${o.quem} no governo a figura ${o.mudou ? 'é outra' : 'É A MESMA'}; com quem governava, ${o.volta ? 'a de antes' : 'NÃO VOLTA'}`); }
    await E(() => { G.IncUI.diary(); window.__T.ui(6); const p = document.querySelector('.bo-pag'); if (p) p.scrollIntoView({ block: 'center' }); }); await wait(500);
    const batida = await bate(() => { const q = G.CunhoVivo.visto('bolsa'); return !!q && q.pronta; }); await bate(() => { const q = G.CunhoVivo.visto('bolsa'); return !q || q.fino || !G.CunhoVivo.casa().mao; }); await wait(700); await bate(() => { const q = G.CunhoVivo.visto('bolsa'); return !q || (!q.voa && Math.abs(q.a) < 0.2); }); await wait(700); // (the page opens and the piece swings into its place: on a slow page, for some seconds)
    const d = await ve('.bo-pag moeda-viva'); const cx = await E(() => { const r = (document.querySelector('.bo-pag') || document.body).getBoundingClientRect(); return { x: Math.max(0, r.left), y: Math.max(0, r.top), width: Math.min(390, r.width), height: Math.min(420, r.height) }; });
    tiras.push([civ + ', o diário', await shot(civ + '-diario', { x: 0, y: 0, width: 390, height: 844 }).then(() => shot(civ + '-dinheiro', cx))]);
    ok(`${civ} o diário`, !d.falta && d.src && d.feita && d.topo && batida && d.px >= 150, `${d.nome}; ${d.px} px${batida ? ', batida' : ', POR BATER'}${d.src ? '' : '; OUTRA FIGURA'}${d.topo ? '' : '; TAPADA'}`);
    if (civ === POVOS[0]) { // (the eye of the proof: the same words put over the page on purpose, as they were before L-2416d, are seen by it)
      const poe = on => E(on => { const b = document.querySelector('#inc-banner'), n = document.querySelector('.bo-pag .bo-topo b'); if (on) { window.__B = [b.className, b.style.top, b.innerHTML, b.nextSibling]; b.className = ''; b.textContent = 'uma pessoa · 48 anos · um ofício · uma cidade'; b.style.top = n.getBoundingClientRect().top + 'px'; document.querySelector('#inc-menu').after(b); } else { const o = window.__B; b.className = o[0]; b.style.top = o[1]; b.innerHTML = o[2]; o[3].before(b); } }, on);
      await poe(true); const o = await ve('.bo-pag moeda-viva'); await poe(false); const q = await ve('.bo-pag moeda-viva'); ok('o olho da prova', !o.topo && q.topo === d.topo, `com as palavras por cima do número: ${o.topo ? 'NÃO AS VÊ' : 'vê-as'}`); }
    await E(() => { G.IncUI.closeAll(); G.Modes.setPanel(null); window.__T.ui(3); });
  }
  const mods = await E(() => JSON.stringify(G.modErr || {})); ok('sem erros', !errs.length && mods === '{}', `${errs.slice(0, 4).join(' || ') || 'nenhum'}; módulos ${mods}`);
  const folha = await browser.newPage({ viewport: { width: 820, height: 600 }, deviceScaleFactor: 2 }); await folha.setContent(`<body style="margin:10px;background:#1d1712;color:#d9c8a6;font:12px sans-serif;display:grid;grid-template-columns:390px 390px;gap:10px 12px;align-items:start">${tiras.map(([r, b]) => `<div>${r}<br><img src="data:image/png;base64,${b}" width="390"></div>`).join('')}</body>`);
  const f = path.join(OUT, 'moedas-no-jogo.png'); await folha.screenshot({ path: f, fullPage: true, timeout: 480000 }); console.log('foto: ' + f);
  await browser.close(); console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'PASSOU'); process.exit(fails.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
