// porta-fotos: alguém do mundo entra num cômodo pela porta de dentro (os interiores 3, a frente Q — D-1041), no desenho do próprio jogo,
// quadro a quadro: a porta fechada com a pessoa chegando, a folha aberta com ela no vão, ela do outro lado e a porta fechada atrás. No
// Modo Encarnado, com o mundo andando no tempo do corpo; o corpo de outra pessoa num canto do cômodo, o olho olhando a porta. A mão da
// prova só põe a cena (os dois à porta do prédio, a hora) numa cópia do mundo que não se salva; quem anda, anda pelo jogo (G.Vg.goIn).
//   bash qa/navegador.sh node qa/visual/porta-fotos.js PASTA      env: WORLD (metropole), Q (media), HOUR (11), TIPO (sobrado,house: os
//   tipos de casa onde procurar a porta, na ordem; um palácio, com a sua folha nobre: TIPO=grande_palacio,palacio), CASOS (1: quantos prédios, os que o olho vê melhor: nenhuma folha aberta entre ele e a porta)
// FALHA: um erro de página, um aviso ou erro no console, um erro de módulo, a porta que não abre com a pessoa no vão ou não fecha depois
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const path = require('path'); const fs = require('fs'); const OUT = path.resolve(process.argv[2] || '.'); fs.mkdirSync(OUT, { recursive: true });
const ROOT = path.join(__dirname, '..', '..');
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 320, height: 180 } }); const errs = []; page.on('pageerror', e => errs.push(e.message));
  page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 600)); });
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(900);
  await page.waitForFunction(() => !(window.G && G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 240000 });
  await page.waitForFunction(() => !(window.G && G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200, timeout: 240000 }); // (T-2164)
  const W = process.env.WORLD || 'metropole'; await page.addScriptTag({ path: path.join(ROOT, 'worlds', W + '.js') });
  const cases = await page.evaluate(env => {
    G.Realm.setQuality(env.Q); G.Save.apply(JSON.parse(G.Ready.data[env.W])); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true;
    const S = G.S, In = G.Interiors, P = G.Portas, C = In.CELL; const out = [];
    // (the body first: the leaves are asked of the 3D once it is on)
    const livres = [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 55 && !o.aboard && !o.jail && !o.captive && !o.inside && G.Possess.can(o).ok).sort((a, c) => a.id - c.id); window.__v = [livres[0].id, livres[1].id];
    G.Modes.enter(livres[0]); for (let k = 0; k < 300 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); G.Cam3D.OPT.follow = false;
    // (a building with a leaf inside on the way to a place, and a spot of the floor with the door before it, two metres and more off, clear of the way)
    for (const tipo of env.TIPO) for (const b of [...S.buildings.values()].filter(q => q.type === tipo && q.built && q.ip && In.has(q) && G.Village.livable(q) /* (the scene sends someone home from the storm) */).sort((a, c) => a.id - c.id)) {
      const p = G.Space.planNow(b); if (!p || !p.ok || (In.insideOf(b.id).length && !G.Casa.isSeat(b))) continue; /* (a palace is never empty) */ let bom = null, folhas = null;
      for (const [use, L] of In.table(b).byUse) { for (const pl of L) { const w = In.pathIn(b, pl); if (!w) continue; const z = P.cruza(p, w.pts).filter(q => !p.doors[q.id].outer); if (z.length !== 1 || w.len - z[0].d < 1.2) continue;
        const d = p.doors[z[0].id], q = P.ponto(p, d); const r = p.rooms.filter(m => d.rooms.includes(m.id)); const chega = r.find(m => pl.x >= m.r[0] - 0.1 && pl.x <= m.r[2] + 0.1 && pl.z >= m.r[1] - 0.1 && pl.z <= m.r[3] + 0.1); if (!chega) continue;
        // (no leaf, open, comes between the eye and the door — this one's or another's —: each as the drawing hangs it, its hinge and its edge turned)
        folhas = folhas || G.Build3D.interior(p, b, { part: 'shell' }).leaf.map(f => { const a = f.yaw + f.swing * 1.45, x = f.at[0] - b.x * G.Space.TILE, z = f.at[2] - b.y * G.Space.TILE; return { lv: f.lv, s: [0, 0.25, 0.5, 0.75, 1].map(k => [x + Math.cos(a) * f.w * k, z - Math.sin(a) * f.w * k]) }; });
        const longe = (x1, z1) => folhas.every(f => f.lv !== (q.lv || 0) || f.s.every(([fx, fz]) => { const ux = q.x - x1, uz = q.z - z1, L2 = ux * ux + uz * uz || 1, a = Math.max(0, Math.min(1, ((fx - x1) * ux + (fz - z1) * uz) / L2)); return Math.hypot(x1 + ux * a - fx, z1 + uz * a - fz) > 0.3; }));
        for (const m of r) {
        let best = null; for (let z1 = m.r[1] + 0.4; z1 < m.r[3] - 0.3; z1 += 0.25) for (let x1 = m.r[0] + 0.4; x1 < m.r[2] - 0.3; x1 += 0.25) { if (In.cell(b, q.lv || 0, x1, z1) !== C.FLOOR) continue; const dd = Math.hypot(x1 - q.x, z1 - q.z); if (dd < 2 || !longe(x1, z1)) continue; const frente = Math.abs((x1 - q.x) * -q.tz + (z1 - q.z) * q.tx) / dd; if (frente < 0.5) continue;
          let livre = true; for (let k = 1; k < 10 && livre; k++) { const a = k / 10; if (dd * (1 - a) > 0.5 && In.cell(b, q.lv || 0, x1 + (q.x - x1) * a, z1 + (q.z - z1) * a) !== C.FLOOR) livre = false; } if (!livre) continue; // (nothing stands between the eye and the door)
          let perto = 9; for (const o of w.pts) perto = Math.min(perto, Math.hypot(o[0] - x1, o[1] - z1)); if (perto < 0.7) continue; const n = Math.min(dd, 3.4) + frente; if (!best || n > best.n) best = { n, x: x1, z: z1 }; }
        if (best && (!bom || best.n > bom.n)) { bom = { n: best.n, id: b.id, tipo, use, item: pl.item, q: pl.q, porta: z[0].id, px: q.x, pz: q.z, lv: q.lv || 0, eye: [best.x, best.z] }; } } } }
      if (bom) out.push(bom); }
    out.sort((a, c) => c.n - a.n || a.id - c.id); out.length = Math.min(out.length, env.CASOS); // (the best seen first)
    document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => e.style.visibility = 'hidden');
    return out;
  }, { Q: process.env.Q || 'media', W, TIPO: (process.env.TIPO || 'sobrado,house').split(','), CASOS: +(process.env.CASOS || 1) });
  console.log('CASOS ' + JSON.stringify(cases)); if (!cases.length) errs.push('nenhuma porta de dentro para a cena');
  for (const c of cases) {
    await page.setViewportSize({ width: 320, height: 180 });
    await page.evaluate(o => {
      window.dispatchEvent(new Event('resize')); const S = G.S, In = G.Interiors, TL = G.Space.TILE, Vg = G.Vg; const b = S.buildings.get(o.id), body = S.villagers.get(window.__v[0]), v = S.villagers.get(window.__v[1]);
      G.Modes.menu(true); G.inSim++; try { body.sleeping = false; body.inside = b.id; body.x = b.x + o.eye[0] / TL; body.y = b.y + o.eye[1] / TL; body.tx = body.x; body.ty = body.y; body.path = null; body.moving = false; } finally { G.inSim--; }
      G.Avatar.attach(body, o.lv); G.Cam3D.attach(G.Avatar.pos(), 0); S.time = o.hour / 24; if (G.Atmos.flush) G.Atmos.flush();
      // (a palace: its noble rooms, and the leaves of its people, made whole first — the packs come in files of their own, and with nothing on the
      // screen meanwhile the works may take more of each frame: Realm.folga)
      window.__veste = () => { const Sa = G.Sala3D, pr = () => !Sa || !Sa.pronta || Sa.pronta(b, G.Space.planNow(b), true); if (pr()) return true; const r0 = G.Post3D.render, t0 = performance.now(); G.Post3D.render = () => true; try { while (!pr() && performance.now() - t0 < 4000) { G.Realm.folga = 30; G.Main.frameFor(33); } } finally { G.Post3D.render = r0; } return pr(); };
      const LZ = G.Luz3D, b0 = LZ.BUDGET; LZ.BUDGET = 250; const baked = () => { const st = LZ.state(b.id); return !!(st && st.sig && !st.jsig); }; try { for (let k = 0; k < 160 && (k < 30 || !baked()); k++) G.Main.frameFor(33); } finally { LZ.BUDGET = b0; }
    }, Object.assign({ hour: +process.env.HOUR || 11 }, c));
    await page.waitForFunction(() => window.__veste(), null, { polling: 60, timeout: 900000 });
    await page.evaluate(o => {
      const S = G.S, Vg = G.Vg, b = S.buildings.get(o.id);
      // (in a palace one of the court goes in: a stranger with a bed in it is moved out by the game's own hand, G.Casa.reign)
      const mora = G.Casa.isSeat(b) && [...S.villagers.values()].filter(q => q.home === b.id && q.id !== window.__v[0] && q.age >= 16 && !q.aboard && !q.ug && !q.captive).sort((a, c) => a.id - c.id)[0]; if (mora) window.__v[1] = mora.id;
      const v = S.villagers.get(window.__v[1]);
      // (the other at the door of the building, sent in by the world's own door to the place behind the leaf: from here the game walks them)
      G.inSim++; try { const [dx, dy] = Vg.door(b); Vg.endTask(v); if (v.inside) Vg.putOut(v, 'deus'); v.x = dx; v.y = dy; v.path = null; v.home = b.id; /* (home from the storm: the errand that stays) */ Vg.setTask(v, { type: 'shelter', pri: 2.9, kind: 'shelter', st: 2 }); S.weather.storm = 200; S.weather.rain = 0.25; } finally { G.inSim--; }
      // (seen on the street first, the world held: who is first seen inside is drawn at their place, with no way)
      for (let k = 0; k < 20; k++) G.Main.frameFor(33);
      G.inSim++; try { Vg.goIn(v, b, v.task, [o.use], { choose: L => L.find(q => q.item === o.item && q.q === o.q) || L[0] }); } finally { G.inSim--; }
      G.Modes.menu(false); window.__c = o; window.__foi = {};
    }, c);
    // (the frames run in the small window till each moment of the way; the photo of it in the big one)
    const quando = [['1-chega', -1.5], ['2-abre', -0.55], ['3-no-vao', 0], ['4-passou', 0.75], ['5-fechou', 9]]; const st = [];
    for (const [nome, d] of quando) {
      await page.setViewportSize({ width: 320, height: 180 });
      const r = await page.evaluate(([d, nome]) => {
        window.dispatchEvent(new Event('resize')); const o = window.__c, b = G.S.buildings.get(o.id), v = G.S.villagers.get(window.__v[1]); const onde = () => { const s = G.People3D.visOf(v.id), w = s && s.way; if (!w || !w.len) return null; const q = (G.People3D.nasPortas(b), w.dz || []).find(z => z.id === o.porta); return q ? w.d - q.d : null; };
        let n = 0, x = onde(); while (n < 1000) { /* (a walk of WALK_MAX seconds, in frames) */ x = onde(); if (d < 5 ? x !== null && x >= d : x === null && n > 60) break; G.Main.frameFor(33); n++; if (d >= 5 && x !== null) n = Math.min(n, 60); if (d >= 5 && n > 100) break; }
        return { nome, onde: x === null ? 'parado' : +x.toFixed(2), estado: G.Interiors.doorState(b, o.porta), folha: (q => q ? Math.abs(q.leaves[q.portas.indexOf(o.porta)]) : -1)(G.Build3D.opened().find(q => q.id === b.id)), quadros: n };
      }, [d, nome]);
      await page.setViewportSize({ width: 1280, height: 720 });
      await page.evaluate(() => { window.dispatchEvent(new Event('resize')); const o = window.__c, TL = G.Space.TILE, b = G.S.buildings.get(o.id), p = G.Space.planNow(b), l = p.levels.find(q => q.lv === o.lv); const X0 = b.x * TL, Z0 = b.y * TL, Y0 = G.Space.plinth(b).y0 + (l ? l.y : 0), cam = G.Realm.camera();
        cam.position.set(X0 + o.eye[0], Y0 + 1.7, Z0 + o.eye[1]); cam.lookAt(X0 + o.px, Y0 + 1.05, Z0 + o.pz); cam.fov = 66; cam.updateProjectionMatrix(); G.Realm.renderer().render(G.Realm.scene(), cam); });
      const f = path.join(OUT, `porta-${c.tipo}-${c.id}-${nome}.png`); await page.screenshot({ path: f, timeout: 480000 }); st.push(r); console.log('foto ' + f + ' ' + JSON.stringify(r));
    }
    if (st.some((q, i) => i < 4 && q.onde === 'parado')) errs.push('quem devia andar não andou'); if (st[2].folha < 1) errs.push(`a folha a ${st[2].folha} rad com ela no vão`); if (st[2].estado.state !== 'aberta') console.log('(o mundo já a tinha fechado quando o olho a viu no vão: a folha segue quem se vê)'); if (st[4].estado.state === 'aberta' && st[4].estado.by === 'passagem') errs.push('a porta ficou aberta depois da passagem');
  }
  const me = await page.evaluate(() => JSON.stringify(G.modErr || {})); await browser.close(); if (me !== '{}') errs.push('erros de módulo: ' + me);
  console.log(errs.length ? 'FALHOU:\n' + errs.slice(0, 10).join('\n') : 'PASSOU | porta-fotos | as fotos tiradas, nenhum erro nem aviso'); process.exit(errs.length ? 1 : 0);
})();
