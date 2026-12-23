// palacio-fotos: as fotos das sedes de quem governa (o paço, o palácio, o grande palácio, o colossal), por dentro e por fora, de dia e
// de noite, pelo desenho do próprio jogo com o pós-processamento — para o dono ver o antes e o depois da onda do palácio (interiores 3,
// a onda A). No Modo Encarnado, com o mundo parado (G.Modes.menu), o corpo de alguém do povo dentro da sala do trono (alguém acordado no
// escuro: a luz acesa); o olho em quatro lugares: da porta para o trono, do trono para a porta, do alto de um canto (a sala inteira) e da
// rua, a fachada. A mão da prova só põe a cena (o corpo, a hora) numa cópia do mundo que não se salva.
//   bash qa/navegador.sh node qa/visual/palacio-fotos.js PASTA [PASTA_DO_JOGO]
//   env: WORLD (mega), CASES (id:civ,… — sem ela, um palácio de cada povo do mundo), Q (alta), HOURS (10,21.5), CAMS (trono,volta,alto,fora),
//        TAG (antes ou depois), FRAMES (os quadros até a luz assada, no máximo), W/H (o tamanho da foto)
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const path = require('path'); const fs = require('fs');
const OUT = path.resolve(process.argv[2] || '.'); fs.mkdirSync(OUT, { recursive: true });
const ROOT = path.resolve(process.argv[3] || path.join(__dirname, '..', '..'));
const TAG = process.env.TAG || 'agora'; const W = process.env.WORLD || 'mega';
const HOURS = (process.env.HOURS || '10,21.5').split(',').map(Number); const CAMS = (process.env.CAMS || 'trono,volta,alto,fora').split(',');
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 240)); });
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(900);
  await page.waitForFunction(() => !(window.G && G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 180000 });
  await page.waitForFunction(() => !(window.G && G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200, timeout: 180000 });
  await page.addScriptTag({ path: path.join(ROOT, 'worlds', W + '.js') });
  const SMALL = { width: 320, height: 180 }, BIG = { width: +process.env.W || 1280, height: +process.env.H || 720 }; await page.setViewportSize(SMALL);
  const info = await page.evaluate(env => {
    G.Realm.setQuality(env.Q); G.Save.apply(JSON.parse(G.Ready.data[env.W]));
    G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true;
    const S = G.S, In = G.Interiors, Sp = G.Space;
    const civOf = b => b.style || ((G.Fac.ofSet(b.set) || {}).civ) || 'classico';
    const SEAT = /^(paco|palacio|grande_palacio|palacio_colossal)$/;
    let list = []; if (env.CASES) for (const c of env.CASES.split(',')) { const [id, civ] = c.split(':'); const b = S.buildings.get(+id); if (b) list.push({ id: b.id, civ: civ || civOf(b) }); }
    else { const seen = new Set(); for (const b of [...S.buildings.values()].filter(q => q.built && SEAT.test(q.type) && In.has(q)).sort((a, c) => c.w - a.w || a.id - c.id)) { const v = civOf(b); if (seen.has(v)) continue; seen.add(v); list.push({ id: b.id, civ: v }); } }
    const body = [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 55 && !o.aboard && !o.jail && !o.captive && !o.inside && G.Possess.can(o).ok).sort((a, c) => a.id - c.id)[0];
    if (!body) return { err: 'ninguém para o corpo' };
    G.Modes.enter(body); for (let k = 0; k < 300 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); G.Modes.menu(true); G.Cam3D.OPT.follow = false;
    G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => []; // (o olho da foto é outro: o corte e a trama do olho do jogo não ficam na foto)
    document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => e.style.visibility = 'hidden');
    window.__body = body.id;
    return { cases: list.map(c => { const b = S.buildings.get(c.id); return Object.assign({ t: b.type, n: b.w }, c); }) };
  }, { Q: process.env.Q || 'alta', W, CASES: process.env.CASES || '' });
  console.log(JSON.stringify(info));
  if (info.err) { await browser.close(); console.log('FALHOU: ' + info.err); process.exit(1); }
  // (the noble art of each people — G.Nobre3D's packs, their pictures decoded — in before the first photo: D-1200)
  await page.waitForFunction(ids => { const N = G.Nobre3D; if (!N || !N.on()) return true; let all = true; for (const id of ids) { const v = G.Sala3D.povoDe(G.S.buildings.get(id)); if (N.FEITOS.includes(v) && !N.want(v)) all = false; } return all; }, info.cases.map(c => c.id), { polling: 200, timeout: 120000 }).catch(() => errs.push('o pacote da arte nobre não chegou'));
  for (const c of info.cases) for (const hour of HOURS) {
    await page.setViewportSize(SMALL);
    const st = await page.evaluate(async o => {
      window.dispatchEvent(new Event('resize'));
      const S = G.S, In = G.Interiors, Sp = G.Space, TL = Sp.TILE; const b = S.buildings.get(o.id); const p = Sp.planNow(b); const body = S.villagers.get(window.__body);
      const th = p.items.find(it => /^trono/.test(it.kind)); const room = p.rooms.find(m => th && m.id === th.room) || p.rooms.find(m => m.fn === 'trono') || p.rooms[0]; const lv = room.lv; const l = p.levels.find(q => q.lv === lv);
      // (the eye's places: the throne's side of the room and the other one, on its axis; a corner up; the street before the front)
      const r = room.r, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2; const tx = th ? (th.r[0] + th.r[2]) / 2 : cx, tz = th ? (th.r[1] + th.r[3]) / 2 : cz;
      const wr = Math.abs(r[2] - r[0]), dr = Math.abs(r[3] - r[1]), ex = Math.abs(tx - cx) / wr, ez = Math.abs(tz - cz) / dr; const along = th && Math.abs(ex - ez) > 0.1 ? (ex > ez ? 'x' : 'z') : wr >= dr ? 'x' : 'z'; // (the axis is the throne's — in a hall wider than deep it stands on a long side —, else the room's longer way)
      const far = along === 'x' ? [tx > cx ? r[0] + 0.7 : r[2] - 0.7, cz] : [cx, tz > cz ? r[1] + 0.7 : r[3] - 0.7];
      const C = In.CELL; const free = q => In.cell(b, lv, q[0], q[1]) === C.FLOOR;
      let door = far; if (!free(door)) { for (let k = 0; k < 40; k++) { const q = [far[0] + (k % 2 ? 1 : -1) * 0.15 * k, far[1]]; if (free(q)) { door = q; break; } } }
      const back = [tx, tz]; let spot = null, sd = 1e9; for (let z = r[1] + 0.3; z <= r[3] - 0.3; z += 0.25) for (let x = r[0] + 0.3; x <= r[2] - 0.3; x += 0.25) { if (!free([x, z])) continue; const d = Math.abs(Math.hypot(x - tx, z - tz) - 2.2) + Math.abs((along === 'x' ? z - cz : x - cx)) * 0.2; if (d < sd) { sd = d; spot = [x, z]; } }
      const at = spot || [cx, cz];
      G.inSim++; try { body.sleeping = false; body.inside = b.id; body.x = b.x + at[0] / TL; body.y = b.y + at[1] / TL; body.tx = body.x; body.ty = body.y; body.path = null; body.moving = false; } finally { G.inSim--; }
      G.Avatar.attach(body, 0); G.Cam3D.attach(G.Avatar.pos(), 0); S.time = o.hour / 24; if (G.Atmos.flush) G.Atmos.flush();
      const LZ = G.Luz3D, b0 = LZ ? LZ.BUDGET : 0; if (LZ) LZ.BUDGET = 400; let nf = 0;
      const baked = () => { const q = LZ && LZ.state ? LZ.state(b.id) : null; return !LZ || !!(q && q.sig && !q.jsig); };
      // (a breath between the frames: the pictures of a pack are opened by the page, never inside one long call — T-2403)
      try { while (nf < o.frames && (nf < 24 || !baked() || !(G.Sala3D && G.Sala3D.pronta ? G.Sala3D.pronta(b, p, true) : true))) { G.Main.frameFor(33); nf++; if (nf % 4 === 0) await new Promise(r => setTimeout(r, 15)); } } finally { if (LZ) LZ.BUDGET = b0; }
      window.__shot = { id: b.id, lv, r, door, th: [tx, tz], at, along, h: l ? l.h : 3, nf, baked: baked(), nobre: G.Sala3D && G.Sala3D.pronta ? G.Sala3D.pronta(b, p) : null, rooms: p.rooms.map(m => m.fn) };
      // (a chuva não cai debaixo de um teto, L-2490: com o temporal posto só no desenho, as gotas — os riscos do FX3D — dentro da sala)
      { const w = S.weather || (S.weather = {}), r0 = w.rain; w.rain = 0.9; try { for (let k = 0; k < 3; k++) G.Main.frameFor(33); } finally { w.rain = r0; }
        const X0 = b.x * TL + r[0], X1 = b.x * TL + r[2], Z0 = b.y * TL + r[1], Z1 = b.y * TL + r[3], Y0 = Sp.plinth(b).y0 + (l ? l.y : 0), Y1 = Y0 + (l ? l.h : 3); let inn = 0, all = 0;
        G.Realm.scene().traverse(q => { if (!q.isLineSegments || !q.visible || q.geometry.attributes.position.count !== 3200) return; const P = q.geometry.attributes.position.array, n = Math.min(3200, q.geometry.drawRange.count);
          for (let k = 0; k < n; k += 2) { const x = P[k * 3] + q.position.x, y = P[k * 3 + 1] + q.position.y, z = P[k * 3 + 2] + q.position.z; all++; if (x > X0 + 0.1 && x < X1 - 0.1 && z > Z0 + 0.1 && z < Z1 - 0.1 && y > Y0 && y < Y1 - 0.1) inn++; } });
        G.Main.frameFor(33); window.__shot.gotas = [inn, all]; }
      return window.__shot;
    }, Object.assign({ hour, frames: +process.env.FRAMES || 200 }, c));
    console.log(JSON.stringify({ civ: c.civ, t: c.t, hour, quadros: st.nf, assada: st.baked, nobre: st.nobre, sala: st.r.map(x => +x.toFixed(1)), pe: st.h, gotas: st.gotas }));
    if (st.gotas && st.gotas[0]) errs.push(`${c.civ} ${c.t}: chove dentro da sala — ${st.gotas[0]} de ${st.gotas[1]} gotas debaixo do teto (L-2490)`);
    await page.setViewportSize(BIG);
    for (const cam of CAMS) {
      const ok = await page.evaluate(o => {
        window.dispatchEvent(new Event('resize'));
        const S = G.S, Sp = G.Space, TL = Sp.TILE; const sh = window.__shot; const b = S.buildings.get(sh.id); const p = Sp.planNow(b); const l = p.levels.find(q => q.lv === sh.lv);
        const X0 = b.x * TL, Z0 = b.y * TL, Y0 = Sp.plinth(b).y0 + (l ? l.y : 0); const cam = G.Realm.camera(); const V = (x, y, z) => [X0 + x, Y0 + y, Z0 + z];
        let e, a, fov = 60; const r = sh.r, cx = (r[0] + r[2]) / 2, cz = (r[1] + r[3]) / 2, h = sh.h;
        if (o.cam === 'trono') { e = V(sh.door[0], 1.75, sh.door[1]); a = V(sh.th[0], 1.6, sh.th[1]); fov = 58; }
        else if (o.cam === 'volta') { const k = sh.along === 'x' ? (sh.th[0] > cx ? 1 : -1) : (sh.th[1] > cz ? 1 : -1); e = V(sh.th[0] + (sh.along === 'x' ? -k * 1.2 : 0), 2.0, sh.th[1] + (sh.along === 'z' ? -k * 1.2 : 0)); a = V(sh.door[0], 1.4, sh.door[1]); fov = 66; }
        else if (o.cam === 'alto') { const kx = sh.th[0] > cx ? 0 : 1, kz = sh.th[1] > cz ? 0 : 1; e = V(kx ? r[2] - 0.35 : r[0] + 0.35, Math.min(h - 0.35, 6.2), kz ? r[3] - 0.35 : r[1] + 0.35); a = V(sh.th[0] * 0.6 + cx * 0.4, 0.8, sh.th[1] * 0.6 + cz * 0.4); fov = 75; }
        else { // (the street before the front: the entrance's side of the lot, a little to one side and over the neighbours' roofs, the whole front in the picture)
          const pl = Sp.plinth(b), n = b.w * TL; const pp = Sp.planNow(b); const [dx, dz] = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[(pp && pp.side) || 'S']; // (the front is the plan's side — T-2441: b.ent does not exist, and every photo was of the south side)
          const D = n * 0.62 + 11; const s = dx ? [dx, 0.42] : [0.42, dz]; const m = Math.hypot(s[0], s[1]); e = [X0 + n / 2 + s[0] / m * D, pl.y0 + 6 + n * 0.22, Z0 + n / 2 + s[1] / m * D]; a = [X0 + n / 2 + dx * n * 0.12, pl.y0 + n * 0.17, Z0 + n / 2 + dz * n * 0.12]; fov = 55; }
        cam.position.set(...e); cam.lookAt(...a); cam.fov = fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
        const scene = G.Realm.scene(); if (!(G.Post3D && G.Post3D.render && G.Post3D.render(scene, cam))) G.Realm.renderer().render(scene, cam); return true;
      }, { cam });
      const f = path.join(OUT, `${c.civ}-${c.t}-${hour}h-${cam}-${TAG}.png`); await page.screenshot({ path: f, timeout: 600000 }); console.log(`foto ${f}`);
    }
  }
  const me = await page.evaluate(() => JSON.stringify(G.modErr || {}));
  await browser.close();
  const bad = errs.slice(); if (me !== '{}') bad.push('erros de módulo: ' + me);
  console.log(bad.length ? 'FALHOU:\n' + bad.slice(0, 10).join('\n') : 'PASSOU | palacio-fotos | as fotos tiradas, nenhum erro nem aviso');
  process.exit(bad.length ? 1 : 0);
})();
