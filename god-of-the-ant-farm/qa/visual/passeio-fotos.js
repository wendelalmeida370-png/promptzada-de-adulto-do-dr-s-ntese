// passeio-fotos: o passeio pelos palácios (js/passeio.js, D-1241) no navegador — a barra, os lugares de cada palácio, o filme —, no PC e no
// celular, pelas portas do próprio jogo: o passeio começa na vista do deus (o voo até a fachada), vai de lugar em lugar e de palácio em
// palácio, e fecha. Confere: o corpo no lugar pedido e olhando para ele, a barra sem cobrir os painéis do alto nem o pé da tela, o filme
// andando e a tecla que o acaba, nenhum erro nem aviso.
//   bash qa/navegador.sh node qa/visual/passeio-fotos.js PASTA [pc|celular]
//   env: LUGARES=trono,conselho,… (o conselho leva também ao mapa do reino, D-1308); SAVE (um save .json) ou WORLD (um mundo pronto; vitrine), Q (media), N (quantos palácios; 2), FILME (segundos do filme; 6), FRAMES
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const path = require('path'), fs = require('fs');
const OUT = path.resolve(process.argv[2] || '.'); fs.mkdirSync(OUT, { recursive: true }); const ROOT = path.resolve(__dirname, '..', '..');
const CEL = process.argv[3] === 'celular'; const TAG = CEL ? 'celular' : 'pc';
const W = process.env.WORLD || 'vitrine'; const N = +process.env.N || 2, FILME = process.env.FILME === undefined ? 6 : +process.env.FILME, FR = +process.env.FRAMES || 60;
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] });
  const ctx = await browser.newContext(CEL ? { viewport: { width: 412, height: 870 }, hasTouch: true, isMobile: true } : { viewport: { width: 1280, height: 720 } });
  const page = await ctx.newPage(); const errs = []; page.on('pageerror', e => errs.push(e.message));
  page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 240)); });
  // (the page's own fades run on the real clock, the frames here on none: a title already gone stayed over four shots of the film — T-2445)
  await page.addInitScript(() => document.addEventListener('DOMContentLoaded', () => { const st = document.createElement('style'); st.textContent = '.ps-card, .ps-film { transition: none !important; animation: none !important; }'; document.head.appendChild(st); }));
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(700);
  await page.waitForFunction(() => !(G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 180000, polling: 200 });
  await page.waitForFunction(() => !(G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200, timeout: 180000 }); // (T-2164)
  let str = process.env.SAVE ? fs.readFileSync(process.env.SAVE, 'utf8') : null;
  if (!str) { await page.addScriptTag({ path: path.join(ROOT, 'worlds', W + '.js') }); str = await page.evaluate(w => G.Ready.data[w], W); }
  const foto = async nome => { const f = path.join(OUT, `${nome}-${TAG}.png`); await page.screenshot({ path: f, timeout: 600000 }); console.log('foto ' + f); };
  // (the frames walked are not drawn — a software card spends seconds on each —, only the last ones before a look at the page. The page breathes
  // between them, as a browser's own frames let it: walked in one go, no file of a people's art ever came, and the pictures showed the palace
  // bare — T-2502)
  const anda = (ate, max, ver) => page.evaluate(async ([a, m, ver]) => { let k = 0; const t0 = Date.now(); const f = new Function('return ' + a);
    const quiet = on => { if (!G.Post3D) return; if (!window.__draw) window.__draw = G.Post3D.render; G.Post3D.render = on ? () => true : window.__draw; }; // (never the renderer's own: the hall's reflection is drawn by it)
    while (k < m && !f()) { quiet(true); G.Main.frameFor(33); k++; await new Promise(z => setTimeout(z, 0)); if (Date.now() - t0 > 900000) break; } quiet(false); for (let i = 0; i < (ver === undefined ? 2 : ver); i++) G.Main.frameFor(33); return { k, ok: !!f(), s: G.Modes.state, ms: Date.now() - t0 }; }, [ate, max, ver]);
  const bad = [];
  await page.evaluate(([s, q, cel]) => { G.Realm.setQuality(q); if (G.Audio) G.Audio.mute = true; if (cel) { G.Input3D.touch = true; G.Input3D.device = 'touch'; } G.Main.openSave(JSON.parse(s), ''); }, [str, process.env.Q || 'media', CEL]);
  const comeco = await page.evaluate(() => { G.Main.frameFor(33); return G.Passeio.comeca(); }); if (!comeco) bad.push('o passeio não começou');
  let r = await anda("G.Modes.state === 'INC'", 1500); console.log('o voo', JSON.stringify(r)); if (!r.ok) bad.push('o voo não chegou: ' + JSON.stringify(r));
  // (the first sight of a place — D-1282 —: a look in the middle of it; then to its end, or cut short by a key: the eye back at the body's shoulders)
  const vista = async (nome, corta) => {
    r = await anda('G.Passeio.filmando() && G.Passeio.filmando().um && G.Passeio.filmando().t > 3.4', 1400); if (!r.ok) { bad.push(`${nome}: a primeira vista não veio (${r.k} quadros, ${(r.ms / 1000).toFixed(0)} s)`); return; } await foto(`${nome}-vista`);
    if (corta) await page.evaluate(() => G.Input3D.press('interagir')); r = await anda('!G.Passeio.filmando()', corta ? 60 : 320); if (!r.ok) bad.push(`${nome}: a primeira vista não acabou${corta ? ' com a tecla' : ''}`);
    const c = await page.evaluate(() => { const q = G.Realm.camera().position, p = G.Avatar.pos(); return [Math.hypot(q.x - p.X, q.z - p.Z), !!document.querySelector('#inc-root.ps-on-film')]; }); if (c[0] > 6 || c[1]) bad.push(`${nome}: depois da primeira vista o olho a ${c[0].toFixed(1)} m do corpo${c[1] ? ', as faixas do filme na tela' : ''}`);
  };
  await vista('passeio-0-fachada', false); await anda('false', FR);
  const confere = async nome => {
    const q = await page.evaluate(() => {
      const Pa = G.Passeio, b = G.S.buildings.get(Pa.b), v = G.Possess.body(), at = Pa.ponto(b, Pa.onde), T = G.Space.TILE; const B = at.b ? G.S.buildings.get(at.b) : b, X = at.b ? B.x * T + at.x : at.x * T, Z = at.b ? B.y * T + at.z : at.y * T; const p = G.Avatar.pos(); // (B: the palace, or the house of the people)
      let d = p.yaw - at.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      const R = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden' ? [r.left, r.top, r.right, r.bottom] : null; };
      const cor = [...document.querySelectorAll('.ps-chips button')].map(e => e.getBoundingClientRect().height);
      // (the hour, the film and the way out always whole in the bar, whatever the length of the list of places — L-2633)
      const dona = e => { const r = e.getBoundingClientRect(), o = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2); return !!o && e.contains(o); }; const some = [...document.querySelectorAll('.ps-atos button')].filter(e => !dona(e)).map(e => e.dataset.p), on = document.querySelector('.ps-chips .on'); if (on && !dona(on)) some.push(on.dataset.l);
      return { onde: Pa.onde, dentro: v.inside === B.id, longe: +Math.hypot(p.X - X, p.Z - Z).toFixed(2), rumo: +d.toFixed(2), bar: R('.ps-bar'), who: R('.ih-who'), clock: R('.ih-clock'), compass: R('.ih-compass'), hot: R('.ih-hotbar'), corner: R('.ih-corner'), ban: R('#inc-banner'), tb: [...document.querySelectorAll('.ih-tbtn')].map(e => { const r = e.getBoundingClientRect(); return r.width > 0 && getComputedStyle(e).display !== 'none' ? [r.left, r.top, r.right, r.bottom] : null; }).filter(Boolean), W: innerWidth, H: innerHeight, some, atos: document.querySelectorAll('.ps-atos button').length, alt: Math.min(...cor) }; });
    const cruza = (a, c) => a && c && a[0] < c[2] - 1 && a[2] > c[0] + 1 && a[1] < c[3] - 1 && a[3] > c[1] + 1;
    console.log(nome, JSON.stringify({ onde: q.onde, dentro: q.dentro, longe: q.longe, rumo: q.rumo, bar: q.bar && q.bar.map(Math.round) }));
    if (q.longe > 0.6) bad.push(`${nome}: o corpo a ${q.longe} m do lugar`); if (Math.abs(q.rumo) > 0.35) bad.push(`${nome}: o corpo olha para outro lado (${q.rumo})`); if ((q.onde !== 'fora') !== q.dentro) bad.push(`${nome}: dentro ${q.dentro}`);
    if (q.some.length || q.atos < 2) bad.push(`${nome}: na barra não se vê ${q.some.join(', ') || 'o filme e o fechar'}`);
    if (!q.bar) bad.push(`${nome}: a barra não aparece`); else { for (const k of ['who', 'clock', 'compass', 'hot', 'corner', 'ban']) if (cruza(q.bar, q[k])) bad.push(`${nome}: a barra cobre ${k} ${q.bar.map(Math.round)} × ${q[k].map(Math.round)}`); if (q.tb.some(t => cruza(q.bar, t))) bad.push(`${nome}: a barra cobre um botão do toque`); if (q.bar[0] < 0 || q.bar[2] > q.W) bad.push(`${nome}: a barra sai da tela`); }
  };
  await confere('fachada-0'); await foto('passeio-0-fachada');
  const total = await page.evaluate(() => G.Passeio.sedes().length);
  for (let k = 0; k < Math.min(N, total); k++) {
    for (const lugar of (process.env.LUGARES || 'trono').split(',')) {
      await page.evaluate(l => { const e = document.querySelector(`.ps-chips button[data-l="${l}"]`); if (e) e.click(); }, lugar);
      await anda('false', 4); if (k === 0) await foto('passeio-titulo');
      // (the front was seen on the way in: a first view comes once a place, and never again — T-2530)
      if (lugar === 'fora') { r = await anda('G.Passeio.filmando()', 90); if (r.ok) bad.push(`passeio-${k}-fora: a primeira vista veio outra vez`); } else await vista(`passeio-${k}-${lugar}`, k > 0 || lugar === 'casa'); /* (na casa do povo o olho fica à porta até uma tecla) */ r = await anda("!document.querySelector('.ps-card:not(.hidden)') && +document.querySelector('#inc-fade').style.opacity === 0", 400); await anda('false', FR); await confere(`${lugar}-${k}`);
      if (lugar === 'casa' && !(await page.evaluate(() => { const C = G.Cam3D, q = C.vistaPose(); return C.vistaOn() || !!(q && q.none); }))) bad.push(`casa-${k}: depois da porta, a sala não ficou à vista do seu canto`);
      await foto(`passeio-${k}-${lugar}`);
      // (the realm's map, D-1308: asked for in the bar, close over the sheet, then the whole of it; a key and the eye is back)
      if (lugar === 'conselho') { const tem = await page.evaluate(() => { const e = document.querySelector('.ps-chips [data-p="mapa"]'); if (!e) return false; e.click(); return true; }); if (!tem) { bad.push(`${lugar}-${k}: sem o «Ver o mapa»`); continue; }
        r = await anda('G.Passeio.filmando() && G.Passeio.filmando().t > G.Passeio.filmando().planos[0].s * 0.66', 500); if (!r.ok) bad.push(`${lugar}-${k}: o olho não chegou ao mapa`); await foto(`passeio-${k}-mapa-de-perto`);
        r = await anda('G.Passeio.filmando() && G.Passeio.filmando().t > G.Passeio.filmando().planos[0].s + 0.3', 500); if (!r.ok) bad.push(`${lugar}-${k}: o olho não ficou sobre o mapa`); await foto(`passeio-${k}-mapa`);
        await page.evaluate(() => G.Input3D.press('interagir')); r = await anda('!G.Passeio.filmando()', 90); if (!r.ok) bad.push(`${lugar}-${k}: a tecla não trouxe o olho de volta`); await anda('false', 10); }
    }
    if (k + 1 < Math.min(N, total)) { await page.evaluate(() => document.querySelector('.ps-b[data-p="prox"]').click()); await anda('false', 14); await foto(`passeio-${k + 1}-titulo`); await vista(`passeio-${k + 1}-fachada`, true); await anda("!document.querySelector('.ps-card:not(.hidden)') && +document.querySelector('#inc-fade').style.opacity === 0", 400); await anda('false', FR); await confere(`fachada-${k + 1}`); await foto(`passeio-${k + 1}-fachada`); }
  }
  if (FILME > 0) {
    await page.evaluate(() => G.Passeio.filme(true)); r = await anda('G.Modes.olho && G.Passeio.filmando() && G.Passeio.filmando().planos', 500); if (!r.ok) bad.push('o filme não começou'); let i = 0;
    const n = await page.evaluate(() => G.Passeio.filmando().planos.length);
    for (let q = 0; q < n && q * 7 < FILME; q++) { await page.evaluate(q2 => { const f = G.Passeio.filmando(); f.i = q2; f.t = f.planos[q2].s * 0.45; }, q); await anda('false', 3); await foto(`filme-${q}`); i++; }
    await page.evaluate(() => G.Input3D.press('interagir')); r = await anda('!G.Passeio.filmando()', 30); if (!r.ok) bad.push('a tecla não acabou o filme'); await anda('false', 60); void i;
  }
  await page.evaluate(() => G.Passeio.fim()); await anda('false', 10); if (await page.evaluate(() => !!document.querySelector('.ps-bar:not(.hidden)'))) bad.push('a barra ficou depois do fim');
  const me = await page.evaluate(() => JSON.stringify(G.modErr || {})); await browser.close();
  if (me !== '{}') bad.push('erros de módulo: ' + me); bad.push(...errs);
  console.log(bad.length ? 'FALHOU:\n' + bad.slice(0, 14).join('\n') : `PASSOU | passeio-fotos ${TAG} | os lugares, a barra, o filme`); process.exit(bad.length ? 1 : 0);
})();
