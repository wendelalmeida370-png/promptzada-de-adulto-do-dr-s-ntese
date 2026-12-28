// quadro-fotos: o quadro da porta de cada povo (P.quadro, D-1493), antes de um tipo do jogo o usar, visto pelo olho dos desenhos do livro
// (interiores-3-onda-b.md §2.1: 0,95 m atrás de quem para no vão, 0,60 m para o lado largo, a 1,50 m; a parede da rua dá lugar, como no jogo).
// Casas das provas (qa/casa-prova.js) com portas verdadeiras das duas cidades (qa/casa-portas.json), erguidas num mundo novo: para quem faz a
// receita (B2), a folha e a luz (B4) e as peças (B5: a que ainda não tem modelo aparece pela sua caixa) verem o que as suas mãos mudam.
//   bash qa/navegador.sh node qa/visual/quadro-fotos.js PASTA [povo,…]
//      env: SUB (a subida: terreo, lanco, telhado, jirau — a mais comum de cada povo, se não dita), HORA (10.5), NOITE (20.5; 0, só de dia),
//      OLHO=soleira (o olho de quem está no vão, com a folha da porta aberta à frente dele), Q (media), W, H (960×540), GENTE=1 (com quem
//      esteja lá), SEM=1 (a terra sem oleiro nem curtume: o jarro de barro cru, a tira de palha)
//   por povo, a porta mais à esquerda e a mais à direita (o espelho) de dia, e a primeira de noite, com o fogo aceso e as esteiras de seis pessoas abertas (de
//   dia nenhuma: ninguém mora ali, e a esteira de ninguém não se desenha): PASTA/quadro-<povo>-<e|d|n>.jpg e a folha de todas, PASTA/quadros.jpg
'use strict';
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'); const path = require('path'), fs = require('fs'); const OUT = path.resolve(process.argv[2] || '.'); fs.mkdirSync(OUT, { recursive: true }); const ROOT = path.join(__dirname, '..', '..');
const PORTAS = (d => d.portas || d)(JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'casa-portas.json'), 'utf8'))), POVOS = (process.argv[3] || 'romano,grego,egipcio,asteca,nordico,classico').split(',').filter(Boolean);
const W = +process.env.W || 960, H = +process.env.H || 540, HORA = +process.env.HORA || 10.5, NOITE = process.env.NOITE === undefined ? 20.5 : +process.env.NOITE;
// (the first cities have no houses in the two towns: the doors of Rome's, whose sizes they share)
const casas = POVOS.map(povo => { const L = PORTAS.filter(p => p[0] === (povo === 'classico' ? 'romano' : povo)), por = {}; for (const p of L) por[p[5]] = (por[p[5]] || 0) + p[6]; const sub = process.env.SUB || Object.keys(por).sort((a, b) => por[b] - por[a])[0];
  const D = L.filter(p => p[5] === sub).sort((a, b) => a[3] / a[1] - b[3] / b[1]); if (!D.length) return null; const q = p => ({ povo, t: 'house', W: p[1], D: p[2], u: p[3], dw: p[4], sub, n: Math.max(p[1], p[2]) > 3.45 ? 2 : 1, lugares: 6, casais: 1 }); return [q(D[0]), q(D[D.length - 1])]; }).filter(Boolean);
(async () => {
  const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=4096', '--enable-unsafe-swiftshader'] }); const page = await browser.newPage({ viewport: { width: 320, height: 180 } }); const errs = [];
  page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 400)); });
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } }); await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  page.setDefaultTimeout(+process.env.ESPERA || 600000); await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForFunction(() => window.G && G.Ground3D && (!G.Ground3D.texReady || G.Ground3D.texReady()) && (!G.Movel3D || !G.Movel3D.wantAll || G.Movel3D.wantAll()), null, { polling: 300 });
  await page.addScriptTag({ content: 'var module = {};' }); await page.addScriptTag({ path: path.join(__dirname, '..', 'casa-prova.js') });
  const r = await page.evaluate(o => {
    G.Realm.setQuality(o.Q); G.Main.newGame({ type: 'ilha', size: 64, tribes: 2, temper: 'normal', clima: 'variado', seed: 7 }); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true; for (let k = 0; k < 20; k++) G.debug.step(0.1);
    // (a world of the first day has no potter yet: his ware and the hides said had, but with SEM=1)
    if (!o.sem) for (const f of G.S.factions.values()) { const O = (G.S.orig = G.S.orig || { p: {}, had: {}, q: {}, pano: 1, tear: {} }), h = O.had[f.id] || (O.had[f.id] = {}); for (const m of ['barro', 'couro']) h[m] = h[m] || G.S.day || 1; }
    const S = G.S, C = module.exports(G), sets = [...S.settlements.values()], At = G.Atmos, ids = [], mal = []; for (const par of o.casas) ids.push(par.map(q => { let b = null; for (const sl of [0.6, 1.6]) for (const set of sets) if (!b) b = C.ergue(Object.assign({ slope: sl }, q), set); const p = b && G.Space.planNow(b); if (!p || !p.quadro) { mal.push(`${q.povo} ${q.sub} ${q.W}×${q.D} porta ${q.u}: ${b ? JSON.stringify(p && p.errs) : 'sem lote'}`); return 0; } return b.id; }));
    // (somebody at home, said by the proof's hand: the fire of the kitchen lit, and by night the lamps)
    const nossas = new Set(ids.flat()), fire = At.fire, lit = At.lit; At.fire = b => (b && nossas.has(b.id) ? { k: 1, why: 'cozinha', txt: 'a prova cozinha' } : fire(b)); At.lit = b => (b && nossas.has(b.id) ? true : lit(b));
    const P = G.Post3D, was = P && P.render, body = [...S.villagers.values()].filter(v => v.age >= 20 && v.age < 50 && !v.inside && !v.aboard && G.Possess.can(v).ok).sort((a, c) => a.id - c.id)[0]; if (!body) return { mal: ['faltou gente'] }; window.__body = body.id;
    if (P) P.render = () => true; G.Modes.enter(body); for (let k = 0; k < 400 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); if (P) P.render = was; G.Modes.menu(true); G.Cam3D.OPT.follow = false; G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => [];
    // (by day the mats of the night lie rolled, and nobody lives here to open one: not drawn till the evening)
    const dela = G.Sala3D.owns; G.Sala3D.owns = function (c, it) { return (!!it.noite && S.time < 0.75) || dela.apply(this, arguments); };
    document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => { e.style.visibility = 'hidden'; });
    if (!o.gente) { const up = G.People3D.update; G.People3D.update = function (r3, f) { const av = G.People3D.avatar, back = []; G.People3D.avatar = null; for (const v of S.villagers.values()) if (!v.held) { back.push(v); v.held = 1; } try { return up.call(this, r3, f); } finally { for (const v of back) v.held = null; G.People3D.avatar = av; } }; }
    return { ids, mal }; }, { Q: process.env.Q || 'media', casas, gente: !!process.env.GENTE, sem: !!process.env.SEM });
  for (const m of r.mal) errs.push(m);
  const foto = (id, hora) => page.evaluate(o => {
    const S = G.S, Sp = G.Space, In = G.Interiors, TL = Sp.TILE, b = S.buildings.get(o.id), p = Sp.planNow(b), e = p.entrance, n = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side || b.ip.s], v = S.villagers.get(window.__body), m = p.rooms.find(q => q.lv === 0), lado = p.quadro.espelho ? -1 : 1;
    // (the drawings' eye, out of the door on its wide side, and the front wall giving way before it, a hand past its inner face — the door's frame stands 4 cm proud
    // of it, and a side of it seen edge-on stays as a hairline in a cut that ends there: T-2726 —; or the one on the sill)
    const olho = o.soleira ? [e.x - n[0] * 0.12, e.z - n[1] * 0.12] : [e.x + n[0] * 0.95 + n[1] * 0.6 * lado, e.z + n[1] * 0.95 - n[0] * 0.6 * lado], alto = o.soleira ? 1.6 : 1.5, mira = o.soleira ? 1.15 : 1.19; let at = null, bd = 1e9;
    for (let z = m.r[1] + 0.3; z < m.r[3] - 0.2; z += 0.1) for (let x = m.r[0] + 0.3; x < m.r[2] - 0.2; x += 0.1) { if (In.cell(b, 0, x, z) !== In.CELL.FLOOR) continue; const d = Math.hypot(x - olho[0], z - olho[1]); if (d < bd) { bd = d; at = [x, z]; } }
    G.inSim++; try { v.sleeping = false; v.inside = b.id; v.x = b.x + at[0] / TL; v.y = b.y + at[1] / TL; v.tx = v.x; v.ty = v.y; v.path = null; v.moving = false; } finally { G.inSim--; } G.Avatar.attach(v, 0); G.Cam3D.attach(G.Avatar.pos(), 0); S.time = o.hora / 24; if (G.Atmos.flush) G.Atmos.flush();
    if (!o.soleira) { const y = Sp.plinth(b).y0, w = p.walls[p.doors[e.door].wall], X0 = b.x * TL, Z0 = b.y * TL, d = 0.1 + w.t / 2, cx = n[0] ? [n[0] > 0 ? w.a[0] - d : -4, n[0] > 0 ? TL * b.w + 4 : w.a[0] + d] : [m.r[0] + 0.005, m.r[2] - 0.005], cz = n[1] ? [n[1] > 0 ? w.a[1] - d : -4, n[1] > 0 ? TL * b.h + 4 : w.a[1] + d] : [m.r[1] + 0.005, m.r[3] - 0.005];
      const caixa = [X0 + cx[0], y - 2, Z0 + cz[0], X0 + cx[1], y + p.levels.find(l => l.lv === 0).h - 0.02, Z0 + cz[1]]; G.Cam3D.cutBoxes = () => [caixa]; }
    const R3 = G.Realm, LZ = G.Luz3D, P = G.Post3D, was = P && P.render; if (LZ) LZ.BUDGET = 400; if (P) P.render = () => true; const pronto = () => { const q = LZ && LZ.state ? LZ.state(b.id) : null; return G.Build3D.isOpen(b.id) && !(G.Build3D.emObra && G.Build3D.emObra()) && (!LZ || !!(q && q.sig && !q.jsig)); };
    const ds = In.doorState; In.doorState = (c, i, ...r) => (c && c.id === b.id && i === e.door ? { state: 'aberta', by: 'prova' } : ds(c, i, ...r)); let k = 0;
    try { while (k < 90 && (k < 24 || !pronto())) { R3.folga = 12; G.Main.frameFor(33); k++; } window.dispatchEvent(new Event('resize'));
      const cam = R3.camera(), Y = Sp.plinth(b).y0 + p.levels.find(l => l.lv === 0).y, X = b.x * TL + olho[0], Z = b.y * TL + olho[1], F = G.Avatar.pos(), foco = { X: F.X, Y: F.Y, Z: F.Z }, olha = () => { cam.position.set(X, Y + alto, Z); cam.lookAt(X - n[0] * 3, Y + mira, Z - n[1] * 3); cam.fov = 58; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); };
      for (let j = 0; j < 2; j++) { olha(); R3.frame(0.033, foco, 12); } if (P) P.render = was; olha(); R3.frame(0.001, foco, 0);
      return { jpg: R3.canvas().toDataURL('image/jpeg', 0.9), k, pronto: pronto(), quadro: p.quadro, itens: p.items.map(i => i.kind) };
    } finally { In.doorState = ds; if (P) P.render = was; }
  }, { id, hora, soleira: process.env.OLHO === 'soleira' });
  const F = []; if (r.ids) { await page.setViewportSize({ width: W, height: H }); for (let i = 0; i < r.ids.length; i++) for (const [k, l, h] of [[0, 'e', HORA], [1, 'd', HORA], [0, 'n', NOITE]]) { const id = r.ids[i][k]; if (!id || !h) continue; const t = Date.now(), f = await foto(id, h), nome = `quadro-${casas[i][k].povo}-${l}`; fs.writeFileSync(path.join(OUT, nome + '.jpg'), Buffer.from(f.jpg.split(',')[1], 'base64')); F.push([nome, f.jpg]);
    console.log(`${nome}: ${casas[i][k].sub}, porta a ${casas[i][k].u} de ${casas[i][k].W} m, folha ${f.quadro.folha}${f.quadro.espelho ? ', no espelho' : ''}${f.quadro.falta.length ? ', falta ' + f.quadro.falta.join(' ') : ''}; ${f.k} quadros${f.pronto ? '' : ' (a luz por acabar)'}, ${Math.round((Date.now() - t) / 1000)} s`); } }
  if (F.length) { const u = await page.evaluate(async L => { const c = document.createElement('canvas'), w = 640, h = 360, n = 3; c.width = n * (w + 6) + 6; c.height = Math.ceil(L.length / n) * (h + 6) + 6; const x = c.getContext('2d'); x.fillStyle = '#181410'; x.fillRect(0, 0, c.width, c.height); for (let k = 0; k < L.length; k++) { const i = new Image(); i.src = L[k][1]; await i.decode(); x.drawImage(i, 6 + (k % n) * (w + 6), 6 + Math.floor(k / n) * (h + 6), w, h); } return c.toDataURL('image/jpeg', 0.88); }, F); fs.writeFileSync(path.join(OUT, 'quadros.jpg'), Buffer.from(u.split(',')[1], 'base64')); }
  const me = await page.evaluate(() => JSON.stringify(G.modErr || {})); if (me !== '{}') errs.push('erros de módulo: ' + me); await browser.close();
  console.log(errs.length ? 'FALHOU | quadro-fotos | ' + errs.slice(0, 5).join(' / ') : `PASSOU | quadro-fotos | ${F.length} fotos, nenhum erro`); process.exit(errs.length ? 1 : 0);
})().catch(e => { console.log('FALHOU | quadro-fotos | ' + (e && e.stack || e)); process.exit(1); });
