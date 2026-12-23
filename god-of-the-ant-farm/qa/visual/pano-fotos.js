// pano-fotos: o pano de cada povo no mundo do jogo (I-2, a frente V; D-1060 a D-1063) — para o dono ver, antes e depois. Um mundo novo
// (a mesma semente, os egípcios e os astecas cada um na sua terra), no Modo Encarnado e parado: seis pessoas do povo em fila, de pé,
// diante do campo de fibra do povo delas — o linhal na beira do rio, o algodoal no chão quente — com o pano dele no armazém. A mão da
// prova só põe a cena (o lugar, o campo maduro, o tear e o pano: o código «teste») numa cópia do mundo que não se salva. Numa cópia do
// jogo de antes não há fibra nem campo: a mesma fila, no mesmo lugar, vestida como aquele povo se vestia na mesma idade do mundo.
//   bash qa/navegador.sh node qa/visual/pano-fotos.js PASTA [PASTA_DO_JOGO_DE_ANTES]     env: Q (alta), HOUR (10.5), POVOS (egipcio,asteca)
// FALHA: um erro de página, um aviso ou um erro no console, um erro de módulo, um povo sem chão para o seu campo
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const path = require('path'), fs = require('fs');
const OUT = path.resolve(process.argv[2] || '.'); fs.mkdirSync(OUT, { recursive: true });
const GAMES = [['depois', path.resolve(__dirname, '..', '..')]]; if (process.argv[3]) GAMES.push(['antes', path.resolve(process.argv[3])]);
const POVOS = (process.env.POVOS || 'egipcio,asteca').split(',');
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=6144', '--enable-unsafe-swiftshader'] });
  const errs = [], where = {};
  for (const [tag, ROOT] of GAMES) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
    page.on('pageerror', e => errs.push(tag + ': ' + e.message));
    page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push(tag + ' console: ' + t.slice(0, 600)); });
    await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } });
    await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
    await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(900);
    await page.waitForFunction(() => !(window.G && G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 240000 });
    for (const civ of POVOS) {
      const info = await page.evaluate(env => {
        const CROP = { egipcio: ['flax', 'linho'], asteca: ['cotton', 'algodao'] }[env.civ];
        if (G.Modes.state === 'INC' && G.Modes.exit) { G.Modes.menu(false); G.Modes.exit(); for (let k = 0; k < 200 && G.Modes.state !== 'GOD'; k++) G.Main.frameFor(33); }
        let r = 11; Math.random = () => { r = (r * 16807) % 2147483647; return r / 2147483647; }; // (the same world in both games)
        G.Realm.setQuality(env.Q); G.Main.newGame({ seed: 11, type: 'continente', size: 96, tribes: 2, civs: [env.civ, 'nordico'], clima: 'variado', temper: 'normal' }); G.Main.mode = 'game'; const mn = document.querySelector('#menu'); if (mn) mn.classList.add('hidden'); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true;
        for (let k = 0; k < 60; k++) G.Main.frameFor(33);
        const S = G.S, W = G.W, N = G.N; const f = [...S.factions.values()].find(q => q.civ === env.civ), set = G.Fac.capitalOf(f.id);
        const pos = env.at || (G.Estates.fibraSite && G.Estates.fibraSite(set, CROP[0], false)); if (!pos) return { err: 'sem chão para o campo de ' + CROP[1] };
        const until = (c, m) => { for (let k = 0; k < m; k++) { if (c()) return k; G.Main.frameFor(33); } return -1; };
        let campo = 'nenhum';
        if (G.Estates.fibraSite) { G.inSim++; try { const b = G.Village.addBuilding('plantacao', pos[0], pos[1], set.id, true); b.crop = CROP[0]; b.pl = Array.from({ length: 9 }, () => ({ g: 1, f: 1.6 })); campo = G.Village.nameOf('plantacao', b);
          G.Depot.make('f:' + f.id, 'tecido', 8, { code: 'teste', of: CROP[1] }); const e = f.eco || (f.eco = {}); (e.last || (e.last = {})).veste = null; e.last.veste = G.Eco.veste(f); G.Atmos.flush(); } finally { G.inSim--; } }
        // (the row stands on whichever side of the field is the most open and dry; the eye beyond it, so the field is behind the people)
        const side = env.side || [[0, 1], [1, 0], [0, -1], [-1, 0]].map(d => { let bad = 0; for (let a = 2; a < 5; a += 0.5) for (let l = -1.5; l <= 1.5; l += 0.5) { const i = W.idx(pos[0] + 1.5 + d[0] * a + d[1] * l, pos[1] + 1.5 + d[1] * a + d[0] * l); if (S.type[i] <= G.T.RIVER || !W.walkable(i)) bad += 3; if (S.treeAt[i] || S.objAt[i]) bad += 1; } return [bad, d]; }).sort((a, b) => a[0] - b[0])[0][1];
        const cx = pos[0] + 1.5 + side[0] * 2.1, cy = pos[1] + 1.5 + side[1] * 2.1;
        const people = [...S.villagers.values()].filter(o => o.fac === undefined ? G.Fac.ofV(o) === f : o.fac === f.id).filter(o => o.age >= 18 && !o.aboard).sort((a, b) => a.id - b.id);
        const body = people.find(o => G.Possess.can(o).ok); if (!body) return { err: 'sem corpo' };
        body.x = cx + side[0] * 2.6 + side[1] * 1.6; body.y = cy + side[1] * 2.6 + side[0] * 1.6; body.tx = body.x; body.ty = body.y; G.Modes.enter(body); until(() => G.Modes.state === 'INC', 300); for (let k = 0; k < 6; k++) G.Main.frameFor(33); S.time = env.HOUR / 24;
        document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => e.style.visibility = 'hidden'); G.Cam3D.OPT.follow = false;
        const rest = people.filter(o => o !== body); const men = rest.filter(o => o.g === 'm').slice(0, 3), wom = rest.filter(o => o.g !== 'm').slice(0, 3); const row = []; for (let i = 0; i < 3; i++) { if (men[i]) row.push(men[i]); if (wom[i]) row.push(wom[i]); }
        G.inSim++; try { row.forEach((o, i) => { G.Vg.endTask(o); o.sleeping = false; o.inside = 0; o.held = false; o.hunger = 5; o.energy = 100; const l = (i - (row.length - 1) / 2) * 1.15 / G.Space.TILE; o.x = cx + side[1] * l; o.y = cy + side[0] * l; o.tx = o.x; o.ty = o.y; o.path = null; o.moving = false; o.fx = side[0]; o.fy = side[1]; o.act = ''; }); } finally { G.inSim--; }
        G.Modes.menu(true); for (let k = 0; k < 40; k++) G.Main.frameFor(33);
        const TL = G.Space.TILE; window.__show = { X: cx * TL, Z: cy * TL, Y: W.groundH(cx, cy) * G.Space.HM, side };
        const v = f.eco && f.eco.last && f.eco.last.veste;
        return { at: pos, side, campo, povo: f.name, dia: S.day, veste: v, fila: row.map(o => { const O = G.People3D.outfit(o), D = G.Atmos.dress(o); return `${o.name} (${o.g}, ${o.role}) ${O.cloth} trama ${O.fab}${O.raw ? ' cru' + O.raw : ''} ${D.fibra || ''}`; }) };
      }, { civ, Q: process.env.Q || 'alta', HOUR: +process.env.HOUR || 10.5, at: where[civ] && where[civ].at, side: where[civ] && where[civ].side });
      console.log(tag, civ, JSON.stringify(info)); if (info.err) { errs.push(`${tag} ${civ}: ${info.err}`); continue; } if (tag === 'depois') where[civ] = info;
      for (const [name, D, up, off, look] of [['fila', 6.2, 1.7, 0.6, 0.95], ['perto', 3.1, 1.35, -1.1, 1.0]]) {
        await page.evaluate(o => { for (let k = 0; k < 6; k++) G.Main.frameFor(33); const s = window.__show, d = s.side; const cam = G.Realm.camera(); const px = s.X + d[1] * o.off, pz = s.Z + d[0] * o.off; cam.position.set(px + d[0] * o.D, s.Y + o.up, pz + d[1] * o.D); cam.lookAt(px, s.Y + o.look, pz); cam.fov = 46; cam.updateProjectionMatrix(); G.Realm.renderer().render(G.Realm.scene(), cam); }, { D, up, off, look });
        const file = path.join(OUT, `pano-${civ}-${name}-${tag}.png`); await page.screenshot({ path: file, timeout: 300000 }); console.log('foto ' + file);
      }
    }
    const me = await page.evaluate(() => JSON.stringify(G.modErr || {})); if (me !== '{}') errs.push(tag + ' erros de módulo: ' + me); await page.close();
  }
  await browser.close(); console.log(errs.length ? 'FALHOU:\n' + errs.slice(0, 10).join('\n') : 'PASSOU | pano-fotos | as fotos tiradas, nenhum erro nem aviso'); process.exit(errs.length ? 1 : 0);
})();
