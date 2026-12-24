// sonda-fotos: o antes de um tipo de prédio, em fotos (os interiores 3, a frente O — D-1008): um prédio do tipo em cada povo, de dia e de
// noite, pelo desenho do próprio jogo — de perto (os olhos de quem está de pé no cômodo principal, na peça de que ele é), na «Vista da
// sala» do jogo (o canto de cima, o corte de verdade) e a sequência de quem chega pela porta (a rua, a soleira, dois passos, o meio). É a foto
// que a onda tira antes de mexer e de novo depois, com o mesmo nome (TAG=antes, TAG=depois). No Modo Encarnado, com o mundo parado: a mão
// da prova só põe o corpo de alguém do povo lá dentro (alguém acordado no escuro: a luz acesa) e a hora, num mundo que não se salva.
//   bash qa/navegador.sh node qa/visual/sonda-fotos.js PASTA <tipo> [povo,…]      (SÓ pela fila: um navegador com placa por software)
//   env: WORLDS (metropole,mega,vitrine — procurados nessa ordem até achar o tipo em cada povo), IDS (o prédio certo de um mundo só: IDS=812),
//        HOURS (10,21.5), CAMS (perto,vista,porta), Q (media), TAG (agora), W/H (1280×720), FRAMES (600: os quadros até a luz assada e a casa vestida, no máximo),
//        JOGO (a pasta de outra cópia do jogo: o «antes» depois de a onda entrar)
// FALHA: um erro de página, um aviso ou um erro no console, um erro de módulo; e diz os povos em que o tipo não está de pé em mundo nenhum.
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const path = require('path'), fs = require('fs');
const TIPO = process.argv[3]; if (!process.argv[2] || !TIPO) { console.log('uso: bash qa/navegador.sh node qa/visual/sonda-fotos.js PASTA <tipo> [povo,…]'); process.exit(2); }
const OUT = path.resolve(process.argv[2]); fs.mkdirSync(OUT, { recursive: true });
const ROOT = path.resolve(process.env.JOGO || path.join(__dirname, '..', '..')), POVOS = (process.argv[4] || 'romano,grego,egipcio,asteca,nordico,classico').split(',');
const WORLDS = (process.env.WORLDS || 'metropole,mega,vitrine').split(','), HOURS = (process.env.HOURS || '10,21.5').split(',').map(Number), CAMS = (process.env.CAMS || 'perto,vista,porta').split(','), TAG = process.env.TAG || 'agora';
const SMALL = { width: 320, height: 180 }, BIG = { width: +process.env.W || 1280, height: +process.env.H || 720 };
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] });
  const errs = [], falta = new Set(POVOS); let fotos = 0;
  for (const W of WORLDS) {
    if (!falta.size) break; const arq = path.join(ROOT, 'worlds', W + '.js'); if (!fs.existsSync(arq)) { errs.push(`o mundo pronto «${W}» não existe`); continue; }
    const page = await browser.newPage({ viewport: SMALL }); page.setDefaultTimeout(900000); page.setDefaultNavigationTimeout(900000); // (a machine with many hands: the page alone can take minutes to open)
    page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 400)); });
    await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } }); await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
    await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForTimeout(900);
    await page.waitForFunction(() => !(window.G && G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 900000 });
    // (the packs of the insides' models in before the world opens — T-2164)
    await page.waitForFunction(() => !(window.G && G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200, timeout: 900000 });
    await page.addScriptTag({ path: arq });
    const info = await page.evaluate(env => {
      G.Realm.setQuality(env.Q); G.Save.apply(JSON.parse(G.Ready.data[env.W])); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true;
      const S = G.S, In = G.Interiors, Sp = G.Space; const civOf = b => (b.ip && b.ip.c) || b.style || 'classico'; const all = [...S.buildings.values()].filter(b => b.type === env.TIPO && b.built && In.has(b) && (!env.IDS.length || env.IDS.includes(b.id)));
      const cases = []; for (const c of env.POVOS) { const L = all.filter(b => civOf(b) === c).sort((a, d) => d.w - a.w || a.id - d.id); for (const b of L) { const p = Sp.planNow(b); if (p && p.ok && p.entrance) { cases.push({ id: b.id, civ: c, n: b.w }); break; } } }
      if (!cases.length) return { cases };
      const body = [...S.villagers.values()].filter(o => o.age >= 18 && o.age < 55 && !o.aboard && !o.jail && !o.captive && !o.inside && G.Possess.can(o).ok).sort((a, c) => a.id - c.id)[0]; if (!body) return { err: 'ninguém para o corpo', cases: [] };
      G.Modes.enter(body); for (let k = 0; k < 300 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); G.Modes.menu(true); G.Cam3D.OPT.follow = false;
      window.__cut = [G.Cam3D.cutBoxes, G.Cam3D.keepBoxes]; window.__body = body.id;
      document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => { e.style.visibility = 'hidden'; });
      return { cases };
    }, { Q: process.env.Q || 'media', W, TIPO, POVOS: [...falta], IDS: (process.env.IDS || '').split(',').filter(Boolean).map(Number) });
    if (info.err) errs.push(info.err); for (const c of info.cases) falta.delete(c.civ);
    console.log(`${W}: ${info.cases.map(c => `${c.civ} #${c.id} (${c.n * 4} m)`).join(', ') || 'nenhum'}`);
    // (the noble art of the halls that wear it, in before the first photo: D-1200)
    if (info.cases.length) await page.waitForFunction(ids => { const N = G.Nobre3D, Sa = G.Sala3D; if (!N || !Sa || !N.on()) return true; let all = true; for (const id of ids) { const b = G.S.buildings.get(id), v = Sa.povoDe(b); if (Sa.CASAS && Sa.CASAS.has(b.type) && N.FEITOS.includes(v) && !N.want(v)) all = false; } return all; }, info.cases.map(c => c.id), { polling: 200, timeout: 900000 }).catch(() => console.log('(a arte nobre ainda não veio: cada casa a espera de novo, e diz se não se vestiu)'));
    for (const c of info.cases) for (const hour of HOURS) {
      await page.setViewportSize(SMALL);
      const st = await page.evaluate(async o => {
        window.dispatchEvent(new Event('resize')); G.Cam3D.vista(false); G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => []; // (an eye of the photo's own: the game's cut is not in it)
        const S = G.S, In = G.Interiors, Sp = G.Space, TL = Sp.TILE, b = S.buildings.get(o.id), p = Sp.planNow(b), body = S.villagers.get(window.__body), C = In.CELL;
        // (the room the building is of — the largest covered one of the way in's storey, or its open floor —, and the piece it is of: the largest there)
        const lv0 = p.entryLv || 0, on = p.rooms.filter(m => m.lv === lv0), big = L => L.slice().sort((a, d) => In.roomArea(d) - In.roomArea(a))[0]; const room = big(on.filter(m => !m.open)) || big(on) || p.rooms[0], r = room.r, lv = room.lv, l = p.levels.find(q => q.lv === lv);
        const its = p.items.filter(it => it.room === room.id && it.lv === lv && !it.mark && !it.tier); const pe = its.find(it => /^trono|^altar|^idolo/.test(it.kind)) || its.sort((a, d) => (d.r[2] - d.r[0]) * (d.r[3] - d.r[1]) * d.h - (a.r[2] - a.r[0]) * (a.r[3] - a.r[1]) * a.h)[0]; const t = pe ? [pe.x, pe.z] : [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2];
        const free = (x, z) => In.cell(b, lv, x, z) === C.FLOOR; let at = null, bd = 1e9; for (let z = r[1] + 0.3; z <= r[3] - 0.3; z += 0.25) for (let x = r[0] + 0.3; x <= r[2] - 0.3; x += 0.25) { if (!free(x, z)) continue; const d = Math.abs(Math.hypot(x - t[0], z - t[1]) - Math.min(3.4, Math.max(r[2] - r[0], r[3] - r[1]) * 0.6)); if (d < bd) { bd = d; at = [x, z]; } } at = at || [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2];
        G.inSim++; try { body.sleeping = false; body.inside = b.id; body.x = b.x + at[0] / TL; body.y = b.y + at[1] / TL; body.tx = body.x; body.ty = body.y; body.path = null; body.moving = false; } finally { G.inSim--; }
        G.Avatar.attach(body, 0); G.Cam3D.attach(G.Avatar.pos(), 0); S.time = o.hour / 24; if (G.Atmos.flush) G.Atmos.flush(); for (const d of p.doors) G.Possess.apply(w => { In.useDoor(b, d.id, 'destrancar', w); return In.useDoor(b, d.id, 'abrir', w); });
        const LZ = G.Luz3D, b0 = LZ ? LZ.BUDGET : 0; if (LZ) LZ.BUDGET = 400; let nf = 0; const baked = () => { const q = LZ && LZ.state ? LZ.state(b.id) : null; return !LZ || (p.shell && p.shell.kind === 'aberta') || !!(q && q.sig && !q.jsig); };
        // (a noble house's rooms and front are dressed in slices, once their people's pieces have come: the wait for the files is no frame,
        // and behind no picture the workers may take more of one — Realm.folga)
        const vestida = () => !(G.Sala3D && G.Sala3D.pronta && !G.Sala3D.pronta(b, p)) && !(G.Fachada3D && G.Fachada3D.pronta && !G.Fachada3D.pronta(b)), chega = () => !(G.Nobre3D && G.Nobre3D.estado && G.Nobre3D.estado(b.style) === 'vindo');
        try { let q = 0; while (nf < o.frames && (nf < 30 || !baked() || !vestida())) { if (G.Realm) G.Realm.folga = 12; if (nf % 5 === 0 && G.Fachada3D && G.Fachada3D.pronta && !G.Fachada3D.pronta(b)) S.clock += 0.3; /* (the town's chunks look at themselves by the world's clock, stopped here: without it the front waits for its chunk for ever) */ G.Main.frameFor(33); await new Promise(k => setTimeout(k, 15)); if (!chega() && vestida() === false && q++ < 1200) { await new Promise(k => setTimeout(k, 250)); continue; } nf++; } } finally { if (LZ) LZ.BUDGET = b0; if (G.Realm) G.Realm.folga = 1; }
        // (the way in: the street before the door, the sill, two steps in, the middle — the plan's own path to where the body stands)
        const e = p.entrance, d = p.doors[e.door], w = p.walls[d.wall], L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]) || 1; let nx = -(w.b[1] - w.a[1]) / L, nz = (w.b[0] - w.a[0]) / L; if ((p.lot.w / 2 - e.x) * nx + (p.lot.w / 2 - e.z) * nz > 0) { nx = -nx; nz = -nz; }
        const pi = In.pathIn(b, { x: at[0], z: at[1], lv }), pts = [[e.x + nx * 3.4, e.z + nz * 3.4], [e.x + nx * 0.4, e.z + nz * 0.4], ...((pi && pi.pts) || []).filter(q => q[2] === lv0).map(q => [q[0], q[1]]), at]; const seq = [pts[0], pts[1]]; let len = 0; for (let k = 2; k < pts.length; k++) len += Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]);
        const ponto = s => { let left = s; for (let k = 2; k < pts.length; k++) { const q = Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]); if (left <= q && q > 0) return [pts[k - 1][0] + (pts[k][0] - pts[k - 1][0]) * left / q, pts[k - 1][1] + (pts[k][1] - pts[k - 1][1]) * left / q]; left -= q; } return at; }; seq.push(ponto(Math.min(1.8, len * 0.45)), ponto(len * 0.75));
        window.__s = { id: b.id, lv, t, at, h: pe ? pe.h : 1, seq, fora: [nx, nz] }; return { sala: room.fn, m2: +In.roomArea(room).toFixed(0), peca: pe ? pe.kind : 'nenhuma', nf, assada: baked(), vestida: vestida() && chega() && !(G.Nobre3D && G.Nobre3D.estado && G.Sala3D && G.Sala3D.CASAS && G.Sala3D.CASAS.has(b.type) && G.Nobre3D.estado(b.style) === 'falhou'), fontes: LZ ? LZ.sources(b, p).length : 0, coisas: G.Dentro3D ? G.Dentro3D.plan(b, p, true).list.length : 0 };
      }, Object.assign({ hour, frames: +process.env.FRAMES || 600 }, c));
      if (!st.vestida) errs.push(`${c.civ} ${hour} h: a casa não acabou de se vestir`);
      console.log(`  ${c.civ} ${hour} h: ${st.sala} de ${st.m2} m², a peça ${st.peca}, ${st.coisas} coisas, ${st.fontes} fontes de luz${st.assada ? '' : ' — A LUZ NÃO ACABOU DE ASSAR'}${st.vestida ? '' : ' — A CASA NÃO ACABOU DE SE VESTIR'} (${st.nf} quadros)`);
      const passos = CAMS.flatMap(k => (k === 'porta' ? [0, 1, 2, 3].map(i => 'porta' + (i + 1)) : [k]));
      for (const cam of passos) {
        // (the room's view by the game's own eye and cut: its frames in the small window)
        if (cam === 'vista') { await page.setViewportSize(SMALL); const ok = await page.evaluate(async () => { window.dispatchEvent(new Event('resize')); [G.Cam3D.cutBoxes, G.Cam3D.keepBoxes] = window.__cut; const C3 = G.Cam3D; C3.attach(G.Avatar.pos(), 0); for (let k = 0; k < 6; k++) G.Main.frameFor(33); const on = C3.vista(true); for (let k = 0; k < 120 && on && C3.vistaK() < 0.985; k++) { G.Main.frameFor(33); if (k % 8 === 0) await new Promise(r => setTimeout(r, 10)); } return on; });
          if (!ok) { console.log(`  ${c.civ}: a «Vista da sala» não tem canto livre neste cômodo (ou ele é a céu aberto)`); await page.evaluate(() => { G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => []; G.Main.frameFor(33); }); continue; } }
        await page.setViewportSize(BIG);
        await page.evaluate(k => {
          window.dispatchEvent(new Event('resize')); const s = window.__s, Sp = G.Space, TL = Sp.TILE, b = G.S.buildings.get(s.id), p = Sp.planNow(b), l = p.levels.find(q => q.lv === s.lv), X0 = b.x * TL, Z0 = b.y * TL, Y0 = Sp.plinth(b).y0 + (l ? l.y : 0), cam = G.Realm.camera();
          if (k !== 'vista') { const i = k === 'perto' ? -1 : +k.slice(5) - 1, e = i < 0 ? s.at : s.seq[i], para = i === 0 || i === 1 ? [s.seq[1][0] - s.fora[0] * 3, s.seq[1][1] - s.fora[1] * 3] : s.t; let y = Y0 + 1.6; if (i === 0) y = Math.max(Sp.footAt(b.x + e[0] / TL, b.y + e[1] / TL) + 1.6, Y0 + 0.6);
            cam.position.set(X0 + e[0], y, Z0 + e[1]); cam.lookAt(X0 + para[0], Y0 + (i === 0 || i === 1 ? 1.4 : Math.min(1.5, Math.max(0.7, s.h * 0.7))), Z0 + para[1]); cam.fov = i < 0 ? 66 : 62; }
          cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); const scene = G.Realm.scene(); if (!(G.Post3D && G.Post3D.render && G.Post3D.render(scene, cam))) G.Realm.renderer().render(scene, cam);
        }, cam);
        const f = path.join(OUT, `${TIPO}-${c.civ}-${hour}h-${cam}-${TAG}.png`); await page.screenshot({ path: f, timeout: 900000 }); fotos++; console.log(`foto ${f}`);
        if (cam === 'vista') await page.evaluate(() => { G.Cam3D.vista(false); G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => []; G.Main.frameFor(33); }); // (the photo's own eyes again, with no cut)
      }
    }
    const me = await page.evaluate(() => JSON.stringify(G.modErr || {})); if (me !== '{}') errs.push('erros de módulo: ' + me); await page.close();
  }
  await browser.close(); if (falta.size) console.log(`sem um «${TIPO}» de pé em ${WORLDS.join(', ')}: ${[...falta].join(', ')}`);
  const bad = [...new Set(errs)]; if (!fotos) bad.push('nenhuma foto');
  console.log(bad.length ? 'FALHOU | sonda-fotos |\n' + bad.slice(0, 10).join('\n') : `PASSOU | sonda-fotos | ${fotos} fotos de «${TIPO}», nenhum erro nem aviso`); process.exit(bad.length ? 1 : 0);
})();
