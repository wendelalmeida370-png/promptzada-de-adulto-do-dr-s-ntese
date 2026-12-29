// taverna-luz-fotos: a taverna de um povo à noite, à luz do que ela comprou e queima (I-2, a frente Y: L-2255, D-1180 a D-1182), pelo
// desenho do próprio jogo, para o dono ver o antes e o depois. Em duas idas:
//   node qa/visual/taverna-luz-fotos.js vive SAIDA.json [PASTA_DO_JOGO]      em Node: o mundo pronto (WORLD, metropole) vivido DIAS (4) dias
//      pelo jogo daquela pasta, sem mão nenhuma nele, até à hora da foto (HOUR, 19.2: a taverna cheia, no escuro), e guardado; diz, de
//      cada taverna, o que ela queimou nessas noites, pelo livro. DE=UM.json: a partir de um mundo já guardado. NOITE=asteca,nordico: em vez
//      de parar na hora, guarda para cada povo a primeira noite em que uma taverna sua está aberta, com três pessoas dentro e uma luz
//      acesa — ou aquelas que se dizem, nordico:azeite+vela, os nomes do G.Taverna.luz — (SAIDA-asteca.json, …), até DIAS dias.
//      MANHA=1: o taverneiro desses povos tem a manhã inteira para as compras, pelo afazer do próprio jogo (T.task) — o que ele compra e o
//      que a casa queima é o jogo que diz
//   bash qa/navegador.sh node qa/visual/taverna-luz-fotos.js foto PASTA SAIDA.json [PASTA_DO_JOGO]    no navegador: o mundo guardado, parado
//      (G.Modes.menu), o olho a três metros da luz da sala, na altura de quem está de pé; uma foto por povo (POVOS, asteca,nordico), em JPEG
// env: Q (media), TAG (antes | depois), CASOS (a linha «CASOS …» de outra rodada: as mesmas tavernas, o mesmo olho), DIST (3), ALVO (parede | mesa: a luz
//      para que o olho se vira; sem ele, a mais perto do meio da sala), GENTE (3: quantas pessoas dentro para a noite servir)
// FALHA: um erro de página, um aviso ou um erro no console, um erro de módulo.
'use strict';
const path = require('path'), fs = require('fs'); const MODO = process.argv[2];
if (MODO === 'vive') {
  const ROOT = path.resolve(process.argv[4] || path.join(__dirname, '..', '..')); const M = require(path.join(ROOT, 'qa', 'nodemundo.js')); const G = M.load({ root: ROOT, extra: ['js/space.js'] });
  if (process.env.DE) { G.Save.apply(JSON.parse(fs.readFileSync(process.env.DE, 'utf8'))); G.Main.mode = 'game'; } else M.pronto(process.env.WORLD || 'metropole');
  const H = (+process.env.HOUR || 19.2) / 24, D0 = +process.env.DIAS || 4; const by = {}; const T1 = G.S.day + D0; const Tv = G.Taverna, tav = () => [...G.S.buildings.values()].filter(b => b.type === 'taverna' && b.built);
  G.Depot.onMove.push(e => { if (e[4] === '@uso' && /^(vela|lamparina|ocote|resina-queimada)$/.test(e[8]) && e[3][0] === 'b') { const o = by[e[3].slice(2)] || (by[e[3].slice(2)] = {}); const k = `${e[5]} «${e[8]}»`; o[k] = (o[k] || 0) + e[6]; } });
  const conta = b => { const f = G.Fac.ofSet(b.set); return `taverna #${b.id} ${b.style} em ${G.S.settlements.get(b.set).name}: queimou até aqui ${Object.entries(by[b.id] || {}).map(([k, v]) => `${v.toFixed(2)} ${k}`).join(', ') || 'nada'}; hoje ${JSON.stringify(Tv.luz(b))}; no armazém ${['azeite', 'oleo', 'cera', 'sebo', 'copal', 'incenso'].filter(k => f.stock[k] > 0).map(k => `${k} ${f.stock[k].toFixed(1)}`).join(', ') || 'nada que arda'}; ${[...G.S.villagers.values()].filter(v => v.inside === b.id).length} pessoas dentro`; };
  const fim = () => { const e = M.erros(); console.log(`dia ${G.S.day}, hora ${(G.S.time * 24).toFixed(2)}${M.limpo() ? '' : ' ERROS ' + JSON.stringify(e.mod) + e.console.slice(0, 2).join(' | ')}`); process.exit(M.limpo() ? 0 : 1); };
  if (process.env.NOITE) { const QUAL = Object.fromEntries(process.env.NOITE.split(',').map(q => [q.split(':')[0], (q.split(':')[1] || '').split('+').filter(Boolean)])); const falta = new Set(Object.keys(QUAL));
    const H2 = G.Vg.H; const manha = () => { if (!process.env.MANHA || !(G.S.time > 0.26 && G.S.time < 0.54)) return; for (const b of tav()) { const v = falta.has(b.style) && !Tv.aberta(b) ? Tv.keeperOf(b) : null; if (!v || v.jail || v.held || v.aboard || (v.task && ['abastecer', 'carga', 'deliver'].includes(v.task.type))) continue;
      G.inSim++; try { G.Vg.endTask(v); v.sleeping = false; v.energy = 100; v.hunger = 0; if (G.dist(v.x, v.y, b.x, b.y) > 24) { v.inside = 0; v.x = b.x + b.w / 2; v.y = b.y + b.h + 0.5; v.path = null; } if (v.carry) G.Vg.setTask(v, { type: 'deliver', pri: 1 }); else Tv.task(v, b, G.Fac.ofSet(b.set), H2); } finally { G.inSim--; } } };
    let dito = -1; while (falta.size && G.S.day < T1) { M.viver(0.1); manha(); if (!(G.S.time >= H && G.S.time < H + 0.05)) continue;
      if (dito !== G.S.day) { dito = G.S.day; for (const b of tav()) if (falta.has(b.style)) console.log(`  (dia ${dito}: ${Tv.aberta(b) ? 'aberta' : 'fechada'}; ${conta(b)}; ${JSON.stringify(G.Depot.list('b:' + b.id))}; riqueza ${G.Atmos.rich(b)})`); }
      for (const b of tav()) if (falta.has(b.style) && Tv.aberta(b) && [...G.S.villagers.values()].filter(v => v.inside === b.id).length >= (+process.env.GENTE || 3)) { const L = Tv.luz(b) || {}, q = QUAL[b.style]; if (q.length ? !q.every(k => +L[k] > 0) : !Object.keys(L).some(k => k !== 'lenha' && +L[k] > 0)) continue; falta.delete(b.style); fs.writeFileSync(process.argv[3].replace(/\.json$/, `-${b.style}.json`), G.Save.serialize()); console.log(`${b.style}: dia ${G.S.day}, hora ${(G.S.time * 24).toFixed(2)}: ${conta(b)}`); } }
    for (const c of falta) console.log(`${c}: nenhuma noite de taverna acesa em ${D0} dias`); fim(); }
  let n = 0; while (n++ < 20000 && !(G.S.day >= T1 && G.S.time >= H && G.S.time < H + 0.02)) M.viver(0.1);
  for (const b of tav()) console.log(conta(b)); fs.writeFileSync(process.argv[3], G.Save.serialize()); fim();
}
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const OUT = path.resolve(process.argv[3] || '.'); fs.mkdirSync(OUT, { recursive: true }); const SAVE = path.resolve(process.argv[4]); const ROOT = path.resolve(process.argv[5] || path.join(__dirname, '..', '..')); const TAG = process.env.TAG || 'depois';
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] }); const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 600)); });
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } }); await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(900);
  await page.waitForFunction(() => !(window.G && G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 180000 });
  await page.waitForFunction(() => !(window.G && G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200, timeout: 180000 });
  const SMALL = { width: 320, height: 180 }, BIG = { width: 1280, height: 720 }; await page.setViewportSize(SMALL);
  const info = await page.evaluate(env => {
    G.Realm.setQuality(env.Q); G.Save.apply(JSON.parse(env.save)); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true;
    const S = G.S, In = G.Interiors, Sp = G.Space, C = In.CELL; const LIGHT = ['lamparina', 'lamparina-pires', 'lamparina-pedra', 'lamparina-pe', 'vela', 'ocote']; const cases = [];
    if (env.CASOS) cases.push(...JSON.parse(env.CASOS)); else for (const civ of env.POVOS) {
      const b = [...S.buildings.values()].filter(q => q.type === 'taverna' && q.built && q.style === civ && G.Taverna.keeperOf(q)).sort((p, q) => p.id - q.id)[0]; const p = b && Sp.planNow(b); if (!p || !p.ok) { cases.push({ civ, falta: 1 }); continue; }
      // (the room of the people at the tables; its light nearest to the middle; the eye on the free floor DIST metres from it, the one that sees the most of the room behind it)
      const L = G.Dentro3D.plan(b, p, true).list.filter(q => LIGHT.includes(q.k)); const lv = p.entryLv || 0; const rooms = p.rooms.filter(r => r.lv === lv).sort((r, q) => (q.r[2] - q.r[0]) * (q.r[3] - q.r[1]) - (r.r[2] - r.r[0]) * (r.r[3] - r.r[1])); const r0 = rooms[0].r, mx = (r0[0] + r0[2]) / 2, mz = (r0[1] + r0[3]) / 2;
      const inR = q => q.lv === lv && q.x >= r0[0] - 0.2 && q.x <= r0[2] + 0.2 && q.z >= r0[1] - 0.2 && q.z <= r0[3] + 0.2; const t = L.filter(q => inR(q) && (!env.ALVO || (q.on === 'parede') === (env.ALVO === 'parede'))).sort((q, w) => (w.lit ? 1 : 0) - (q.lit ? 1 : 0) || Math.hypot(q.x - mx, q.z - mz) - Math.hypot(w.x - mx, w.z - mz))[0] || p.items.find(it => it.lv === lv && it.fire) || { x: mx, y: 0.8, z: mz, k: 'sala' };
      let eye = null, bs = -1; for (let z = r0[1] + 0.35; z <= r0[3] - 0.35; z += 0.2) for (let x = r0[0] + 0.35; x <= r0[2] - 0.35; x += 0.2) { if (In.cell(b, lv, x, z) !== C.FLOOR) continue; const d = Math.hypot(x - t.x, z - t.z); if (Math.abs(d - env.DIST) > 0.35) continue; let free = 0; for (let k = 1; k < 12; k++) { const c = In.cell(b, lv, x + (t.x - x) * k / 12, z + (t.z - z) * k / 12); if (c === C.FLOOR) free++; } const behind = ((mx - x) * (t.x - x) + (mz - z) * (t.z - z)) / Math.max(0.1, d); const s = free + behind; if (s > bs) { bs = s; eye = [x, z]; } }
      cases.push({ civ, id: b.id, lv, t: { x: t.x, y: t.y || 0.9, z: t.z, k: t.k || t.kind }, eye: eye || [mx, mz] }); }
    const body = [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 55 && !o.aboard && !o.jail && !o.captive && !o.inside && G.Possess.can(o).ok).sort((a, c) => a.id - c.id)[0]; if (!body) return { err: 'ninguém para o corpo' };
    const hora = S.time; G.Modes.enter(body); for (let k = 0; k < 300 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); G.Modes.menu(true); G.Cam3D.OPT.follow = false; S.time = hora;
    document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => e.style.visibility = 'hidden'); window.__body = body.id; window.__cases = cases; return { hora: hora * 24, corpo: body.id };
  }, { Q: process.env.Q || 'media', save: fs.readFileSync(SAVE, 'utf8'), POVOS: (process.env.POVOS || 'asteca,nordico').split(','), CASOS: process.env.CASOS || '', ALVO: process.env.ALVO || '', DIST: +process.env.DIST || 3 });
  console.log(JSON.stringify(info)); const cases = await page.evaluate(() => window.__cases); console.log('CASOS ' + JSON.stringify(cases));
  for (const c of cases) { if (c.falta) { console.log(`${c.civ}: nenhuma taverna com dono`); continue; } await page.setViewportSize(SMALL);
    await page.evaluate(o => { window.dispatchEvent(new Event('resize')); const S = G.S, TL = G.Space.TILE, b = S.buildings.get(o.id), body = S.villagers.get(window.__body);
      G.inSim++; try { body.sleeping = false; body.inside = b.id; body.x = b.x + o.eye[0] / TL; body.y = b.y + o.eye[1] / TL; body.tx = body.x; body.ty = body.y; body.path = null; body.moving = false; } finally { G.inSim--; } G.Avatar.attach(body, 0); G.Cam3D.attach(G.Avatar.pos(), 0); if (G.Atmos.flush) G.Atmos.flush();
      const LZ = G.Luz3D, b0 = LZ.BUDGET; LZ.BUDGET = 250; let nf = 0; const baked = () => { const st = LZ.state ? LZ.state(b.id) : null; return !!(st && st.sig && !st.jsig); }; try { while (nf < 160 && (nf < 24 || !baked())) { G.Main.frameFor(33); nf++; } } finally { LZ.BUDGET = b0; } }, c);
    await page.setViewportSize(BIG);
    const r = await page.evaluate(o => { window.dispatchEvent(new Event('resize')); const S = G.S, Sp = G.Space, TL = Sp.TILE, b = S.buildings.get(o.id), p = Sp.planNow(b), l = p.levels.find(q => q.lv === o.lv); const X0 = b.x * TL, Z0 = b.y * TL, B0 = Sp.plinth(b).y0, Y0 = B0 + (l ? l.y : 0); const cam = G.Realm.camera();
      cam.position.set(X0 + o.eye[0], Y0 + 1.55, Z0 + o.eye[1]); cam.lookAt(X0 + o.t.x, Y0 + 1.0, Z0 + o.t.z); cam.fov = 62; cam.updateProjectionMatrix(); G.Realm.renderer().render(G.Realm.scene(), cam);
      const W2 = G.Atmos.within(b), D3 = G.Dentro3D.plan(b, p, true); return { civ: o.civ, luz: W2.luz ? W2.luz.why : 'nada que queimar', acesas: D3.fontes.map(q => q.kind).join(' '), luzes: D3.list.filter(q => /lamp|vela|ocote|brase|lantern/.test(q.k)).map(q => q.k + (q.lit ? '*' : '')).join(' ') }; }, c);
    console.log(JSON.stringify(r)); const f = path.join(OUT, `taverna-${c.civ}-${TAG}.jpg`); await page.screenshot({ path: f, type: 'jpeg', quality: 90, timeout: 480000 }); console.log(`foto ${f}`); }
  const me = await page.evaluate(() => JSON.stringify(G.modErr || {})); await browser.close(); const bad = errs.slice(); if (me !== '{}') bad.push('erros de módulo: ' + me);
  console.log(bad.length ? 'FALHOU:\n' + bad.slice(0, 10).join('\n') : 'PASSOU | taverna-luz-fotos | as fotos tiradas, nenhum erro nem aviso'); process.exit(bad.length ? 1 : 0);
})();
