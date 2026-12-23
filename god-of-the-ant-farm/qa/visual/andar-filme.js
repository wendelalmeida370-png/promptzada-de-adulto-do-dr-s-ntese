// andar-filme: as pessoas e os bichos andando no jogo — vestidos, na luz do jogo — em vídeo, de lado e de frente: para ver um jeito de andar e o
// «antes e agora» dele (L-2860, L-2884; as frentes G6 e G8 do patch G filmam a mesma cena). Cada quadro é um passo certo do tempo: nada pula, por
// mais devagar que a máquina desenhe. O mundo fica parado; só quem está na cena anda, posto quadro a quadro pela prova (nada é salvo).
//   bash qa/navegador.sh node qa/visual/andar-filme.js filma PASTA_DO_JOGO SAIDA.mp4 CENA
//        CENA  gente    cinco pessoas (um homem, uma mulher, um velho, uma criança, um carregador) de lado, diante do palácio do povo
//              frente   as cinco vindo para a câmera
//              bicho:cavalo@1.7,3.6,9.5   um bicho no campo, de lado, em cada velocidade (m/s) por SEG segundos, uma entrando na outra
//   node qa/visual/andar-filme.js junta CIMA.mp4 BAIXO.mp4 SAIDA.mp4      um em cima do outro
//   env: POVO (romano), HORA (10), Q (alta), L, A (1280×560), FPS (24), SEG (6; de cada velocidade, num bicho: 3), NOME (a palavra no canto),
//        WORLD (vitrine), V (1.5: a velocidade das pessoas), D (1: a distância da câmera), FOTO=arquivo.png (o quadro do meio, à parte)
'use strict';
const path = require('path'), fs = require('fs'), cp = require('child_process'); const E = process.env; const [, , CMD, A1, A2, A3] = process.argv;
if (!((CMD === 'filma' && A3) || (CMD === 'junta' && A3))) { console.log('uso: node qa/visual/andar-filme.js filma JOGO SAIDA.mp4 CENA | junta CIMA.mp4 BAIXO.mp4 SAIDA.mp4 (veja o cabeçalho)'); process.exit(2); }
if (CMD === 'junta') {
  const r = cp.spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', A1, '-i', A2, '-filter_complex', '[0:v]pad=iw:ih+6:0:0:black[a];[a][1:v]vstack=inputs=2[v]', '-map', '[v]', '-c:v', 'libx264', '-preset', 'slow', '-crf', E.CRF || '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', A3], { stdio: 'inherit' });
  console.log(r.status ? 'FALHOU: o ffmpeg' : `PASSOU | ${A3} (${(fs.statSync(A3).size / 1048576).toFixed(1)} MB)`); process.exit(r.status ? 1 : 0);
}
const JOGO = path.resolve(A1), OUT = path.resolve(A2), CENA = A3, L = +E.L || 1280, A = +E.A || 560, FPS = +E.FPS || 24;
(async () => {
  const { chromium } = require(E.PLAYWRIGHT || 'playwright'); const nav = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] }); const page = await nav.newPage({ viewport: { width: 640, height: 360 } }); const erros = [];
  page.on('pageerror', e => erros.push(e.message)); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) erros.push(t.slice(0, 300)); });
  // (what flickers by the page's clock goes by the film's: a frame that takes three seconds to draw is a twenty-fourth of one)
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } const real = performance.now.bind(performance); let base = null, r0 = 0; performance.now = () => (base === null ? real() : base + (real() - r0) * 0.02); window.__real = real; window.__passa = ms => { if (base === null) base = real(); r0 = real(); base += ms; }; });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort()); await page.goto('file://' + path.join(JOGO, 'index.html')); await page.waitForTimeout(500);
  await page.waitForFunction(() => !(G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 180000, polling: 200 }); await page.waitForFunction(() => !(G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200, timeout: 180000 });
  const W = E.WORLD || 'vitrine'; await page.addScriptTag({ path: path.join(JOGO, 'worlds', W + '.js') });
  const o = { w: W, q: E.Q || 'alta', cena: CENA, povo: E.POVO || 'romano', hora: +E.HORA || 10, seg: +E.SEG || 0, v: +E.V || 1.5, d: +E.D || 1, L, A, nome: E.NOME || '' };
  const r = await page.evaluate(o => {
    const F = window.__F = {}, TL = G.Space.TILE, Sp = G.Space, R3 = G.Realm; if (G.Audio) G.Audio.mute = true; R3.setQuality(o.q); G.Save.apply(JSON.parse(G.Ready.data[o.w])); const S = G.S, N = G.N; /* (the world's own size: read after it is opened) */ G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1);
    const corpo = [...S.villagers.values()].filter(v => v.age >= 18 && v.age < 55 && !v.aboard && !v.jail && !v.captive && !v.inside && G.Possess.can(v).ok).sort((a, b) => a.id - b.id)[0]; G.Modes.enter(corpo); R3.ready();
    const mudo = on => { if (!F.p) F.p = G.Post3D.render; G.Post3D.render = on ? () => true : F.p; }; mudo(true); for (let k = 0; k < 400 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); G.Modes.menu(true); G.Cam3D.OPT.follow = false; G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => [];
    document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => { e.style.visibility = 'hidden'; });
    S.time = o.hora / 24; if (G.Atmos.flush) G.Atmos.flush(); const we = S.weather; if (we) { we.rain = 0; we.t = 1e4; }
    const tam = (w, h) => { Object.defineProperty(window, 'innerWidth', { value: w, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: h, configurable: true }); window.dispatchEvent(new Event('resize')); };
    const chao = (X, Z) => (G.People3D.groundAt ? G.People3D.groundAt(X / TL, Z / TL) : G.W.groundH(X / TL, Z / TL) * Sp.HM);
    let poe, olho, foco; // (where each one of the scene is at a time, where the eye is, what the world is drawn round)
    const T = []; let dur;
    if (o.cena === 'gente' || o.cena === 'frente') {
      const povoDe = b => b.style || (b.ip && b.ip.c) || 'classico'; const b = G.Passeio.sedes().find(q => povoDe(q) === o.povo && q.type === 'palacio') || G.Passeio.sedes().find(q => povoDe(q) === o.povo); if (!b) return { err: 'nenhum palácio ' + o.povo };
      const p = Sp.planNow(b), M = b.w * TL, d = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side] || [0, 1], yaw = Math.atan2(d[0], d[1]), O = [b.x * TL + M / 2, b.y * TL + M / 2]; const at = (x, z) => [O[0] + Math.cos(yaw) * x + Math.sin(yaw) * z, O[1] - Math.sin(yaw) * x + Math.cos(yaw) * z];
      const perto = [...S.villagers.values()].filter(v => !v.dead && !v.captive && !v.jail && !v.aboard && v !== corpo && v.role !== 'guerreiro' && !(v.st && v.st.membro)).sort((a, c) => (a.set === b.set ? 0 : 1) - (c.set === b.set ? 0 : 1) || a.id - c.id); const usados = new Set();
      const quem = f => { const v = perto.find(q => !usados.has(q.id) && f(q)); if (v) usados.add(v.id); return v; };
      // (a small world may have nobody of an age: another of its people is given the years, in this copy of the world)
      const anos = (f, sexo, n) => { const v = quem(f) || quem(q => (!sexo || q.g === sexo) && q.age >= 12); if (v && !f(v)) v.age = n; return v; };
      const g = [quem(v => v.g === 'm' && v.age >= 26 && v.age < 42), quem(v => v.g === 'f' && v.age >= 22 && v.age < 40), anos(v => v.age >= 64, 'm', 70), anos(v => v.age >= 7 && v.age < 11, '', 8.5), quem(v => v.g === 'm' && v.age >= 20 && v.age < 50)].filter(Boolean); if (g.length < 5) return { err: 'faltou gente: ' + g.length };
      dur = o.seg || 6; const X0 = -o.v * dur / 2, z0 = M / 2 + (o.cena === 'gente' ? 7.5 : 1.5); const esp = [3.0, 1.55, 0.1, -1.3, -2.8], abr = [-0.25, 0.3, -0.2, 0.35, 0];
      g.forEach((v, i) => { v.sleeping = false; v.inside = 0; v.task = null; v.act = ''; v.path = null; v.moving = true; v.held = 0; v.z = 0; if (v.wound) v.wound = 0; v.carry = i === 4 ? { k: 'food', n: 6 } : null; });
      poe = t => g.forEach((v, i) => { const q = o.cena === 'gente' ? at(X0 + o.v * t + esp[i], z0 + abr[i]) : at([-1.3, 0, 1.25, -0.6, 0.75][i] * 1.05, z0 + o.v * t + [0, 0.35, -0.1, -1.7, -1.9][i]); v.x = q[0] / TL; v.y = q[1] / TL; v.tx = v.x; v.ty = v.y; });
      olho = t => { if (o.cena === 'gente') { const x = X0 + o.v * t, e = at(x + 0.6, z0 + 7.2 * o.d), a = at(x + 0.1, z0); const y = Math.max(chao(...e), chao(...a)); return [[e[0], y + 1.45, e[1]], [a[0], chao(...a) + 1.0, a[1]], 40]; }
        const zc = z0 + o.v * t, e = at(1.0, zc + 5.6 * o.d), a = at(0, zc - 0.7); return [[e[0], Math.max(chao(...e), chao(...a)) + 1.5, e[1]], [a[0], chao(...a) + 0.95, a[1]], 40]; };
      foco = t => { const q = o.cena === 'gente' ? at(X0 + o.v * t, z0) : at(0, z0 + o.v * t); return { X: q[0], Y: chao(...q), Z: q[1] }; }; F.quem = g.map(v => `${v.name} ${v.g} ${Math.floor(v.age)}`); F.so = new Set(g.map(v => v.id)); F.b = b;
    } else {
      const [, kind, vs] = o.cena.match(/^bicho:(\w+)@([\d.,]+)$/) || []; if (!kind) return { err: 'cena desconhecida: ' + o.cena }; const V = vs.split(',').map(Number), sg = o.seg || 3; dur = sg * V.length;
      // (the pace at a time: each speed held, one eased into the next over 0.7 s; the way walked, summed once)
      const vel = t => { const k = Math.min(V.length - 1, Math.floor(t / sg)), r = t - k * sg; return k && r < 0.7 ? V[k - 1] + (V[k] - V[k - 1]) * (r / 0.7) * (r / 0.7) * (3 - 2 * r / 0.7) : V[k]; }; const cam = [0]; const dt = 1 / 240; for (let t = 0; t < dur + 1; t += dt) cam.push(cam[cam.length - 1] + vel(t) * dt); const s = t => cam[Math.max(0, Math.min(cam.length - 1, Math.round((t + 0.5) / dt)))] || 0;
      const n = Math.ceil((cam[Math.round((dur + 0.6) / dt)] + 4) / TL) + 1; const cheio = new Uint8Array(N * N); for (const b of S.buildings.values()) for (let y = Math.max(0, b.y - 1); y < Math.min(N, b.y + b.h + 1); y++) for (let x = Math.max(0, b.x - 1); x < Math.min(N, b.x + b.w + 1); x++) cheio[y * N + x] = 1;
      let best = null, bs = 1e9; for (let y = 6; y < N - 8; y++) for (let x = 4; x < N - 4 - n; x++) { let ok = true, lo = 1e9, hi = -1e9, tr = 0; for (let k = 0; k < n && ok; k++) for (let j = -1; j <= 3; j++) { const i = (y + j) * N + x + k; if (cheio[i] || S.type[i] <= G.T.RIVER || !G.W.walkable(i) || S.objAt[i] || (j < 1 && S.road && S.road[i])) { ok = false; break; } if (S.treeAt[i]) tr++; if (j < 2) { const h = G.W.groundH(x + k + 0.5, y + j + 0.5); lo = Math.min(lo, h); hi = Math.max(hi, h); } } const c = hi - lo + tr * 0.06 / Sp.HM + (/Neve|Tundra|Taiga|Deserto/.test(G.Biome.nameAt(x + (n >> 1), y)) ? 40 : 0); if (ok && c < bs) { bs = c; best = [x, y, hi - lo]; } }
      if (!best) return { err: `sem um campo de ${n} casas` }; for (let k = -1; k <= n; k++) for (let j = -1; j <= 4; j++) { const t = S.trees.get(S.treeAt[(best[1] + j) * N + best[0] + k]); if (t) G.Nature.removeTree(t); } // (the few trees of the strip out of this copy of the world: the beast and the eye go where they stood)
      for (const a of [...S.animals.values()]) { const X = a.x - best[0], Y = a.y - best[1]; if (X > -8 && X < n + 8 && Math.abs(Y) < 10) G.Animals.remove(a); }
      const sp = G.Animals.DEF[kind]; const a = G.Animals.spawn(kind, best[0] + 0.5, best[1] + 0.5, { age: sp.life * 0.4, grown: 1, state: 'idle', t: 1e6 }); a.hunger = 0; const tam3 = G.Fauna3D.sizeOf(kind), X0 = (best[0] + 0.5) * TL, Z0 = (best[1] + 0.5) * TL;
      poe = t => { a.x = (X0 + s(t)) / TL; a.y = Z0 / TL; a.tx = a.x + 1; a.ty = a.y; a.face = 1; a.state = 'idle'; a.t = 1e6; a.moving = true; a.z = 0; a.air = false; a.perch = 0; a.fx = 1; a.fy = 0; }; const D = Math.max(2.4, tam3 * 2.35) * o.d, H = tam3 * 0.42;
      olho = t => { const X = X0 + s(t), y = Math.max(chao(X, Z0), chao(X, Z0 + D)); return [[X + D * 0.12, y + H + 0.35, Z0 + D], [X, chao(X, Z0) + H, Z0], 40]; }; foco = t => ({ X: X0 + s(t), Y: chao(X0 + s(t), Z0), Z: Z0 }); F.quem = [`${sp.name}: ${V.join(', ')} m/s; campo de ${n} casas em ${best.slice(0, 2)}, ${G.Biome.nameAt(best[0], best[1])}, desnível ${(best[2] * Sp.HM).toFixed(2)} m`]; F.so = new Set();
    }
    // (only the scene's people are drawn: who else is about stands frozen, the world held)
    const up = G.People3D.update; G.People3D.update = function (d, f) { const av = G.People3D.avatar, back = []; G.People3D.avatar = null; for (const v of S.villagers.values()) if (!F.so.has(v.id) && !v.held) { v.held = 1; back.push(v); } try { return up.call(this, d, f); } finally { for (const v of back) v.held = 0; G.People3D.avatar = av; } };
    const cam = R3.camera(); const mira = t => { const [e, a, fov] = olho(t); cam.position.set(...e); cam.lookAt(...a); cam.fov = fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); };
    const pe = t => { const f = foco(t); corpo.x = f.X / TL; corpo.y = f.Z / TL; corpo.tx = corpo.x; corpo.ty = corpo.y; G.Avatar.attach(corpo, 0); G.Cam3D.attach(G.Avatar.pos(), 0); };
    F.assenta = () => { tam(320, 180); mudo(true); const t0 = window.__real(); let n = 0, firme = 0, near = -1; for (; n < 260 && window.__real() - t0 < 90000; n++) { pe(dur / 2); poe(0); mira(0); if (G.Fachada3D && G.Fachada3D.busy && n % 5 === 0 && G.Fachada3D.busy()) S.clock += 0.3; R3.folga = 6; R3.frame(0.033, foco(dur / 2), 12); const c = R3.chunkCount().near; const quieto = c === near && !(G.Fachada3D && G.Fachada3D.busy && F.b && G.Fachada3D.busy()); near = c; firme = quieto ? firme + 1 : 0; if (n > 60 && firme > 12) break; } return n; };
    const c2 = document.createElement('canvas'); c2.width = o.L; c2.height = o.A; const x2 = c2.getContext('2d');
    F.pronto = () => { tam(o.L, o.A); poe(-2); for (const id of F.so) { const s = G.People3D.visOf(id); if (s) s.snap = 1; } for (let k = 48; k > 0; k--) { poe(-k / 24); mira(-k / 24); R3.frame(1 / 24, foco(0), 0); } /* (two seconds of the way already walked: the turn and the start are over when the film begins) */ mudo(false); return R3.canvas().width; };
    F.quadro = (k, fps) => { const t = k / fps; window.__passa(1000 / fps); S.clock += 1 / fps; poe(t); mira(t); R3.frame(1 / fps, foco(t), 2); x2.drawImage(R3.canvas(), 0, 0, o.L, o.A);
      if (o.nome) { x2.font = `600 ${Math.round(o.A * 0.075)}px Georgia, serif`; x2.textBaseline = 'top'; x2.shadowColor = 'rgba(0,0,0,.85)'; x2.shadowBlur = 10; x2.fillStyle = '#fff6e0'; x2.fillText(o.nome, o.A * 0.045, o.A * 0.04); x2.shadowBlur = 0; } return c2.toDataURL('image/jpeg', 0.95); };
    // (what each one of the scene is drawn doing, in words: a picture that looks wrong says why)
    F.diz = () => [...F.so].slice(0, 5).map(id => { const s = G.People3D.visOf(id); if (!s) return id + ' —'; const p = s.pose, z = s.an && s.an.pz ? Object.keys(s.an.pz).filter(k => Math.abs(s.an.pz[k]) > 0.05).map(k => k + ' ' + s.an.pz[k].toFixed(2)).join(' ') : ''; return `${s.st}${s.an && s.an.over ? '+' + s.an.over : ''} ${s.sp.toFixed(2)} m/s, inclina ${(p.lean * 57.3).toFixed(0)}°, agacha ${(p.crouch || 0).toFixed(2)}, braço ${(p.shRp * 57.3).toFixed(0)}/${(p.elR * 57.3).toFixed(0)}° ${z}`; }).join(' | ');
    void T; return { dur, quem: F.quem };
  }, o);
  if (r.err) { console.log('FALHOU: ' + r.err); await nav.close(); process.exit(1); } console.log(r.quem.join(' · '));
  for (let v = 0; v < 6; v++) { const n = await page.evaluate(() => window.__F.assenta()); await page.waitForTimeout(400); if (n < 90 && v) break; }
  // (and the palace behind them dressed whole: its art comes in packs, a step a frame — a façade that changes its stone in the middle of the film is all one sees)
  for (let v = 0; v < 40 && !await page.evaluate(() => !window.__F.b || !G.Fachada3D || !G.Fachada3D.pronta || G.Fachada3D.pronta(window.__F.b)); v++) { await page.evaluate(() => window.__F.assenta()); await page.waitForTimeout(800); }
  await page.evaluate(() => window.__F.pronto());
  const N = Math.round(r.dur * FPS), tmp = OUT + '.meio.mp4'; const ff = cp.spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', tmp], { stdio: ['pipe', 'inherit', 'inherit'] }); const fim = new Promise(q => ff.on('close', q)); const t0 = Date.now();
  if (E.DIZ) console.log(await page.evaluate(() => window.__F.diz()));
  for (let k = 0; k < N; k++) { const u = await page.evaluate(([k, f]) => window.__F.quadro(k, f), [k, FPS]); const b = Buffer.from(u.slice(u.indexOf(',') + 1), 'base64'); if (E.FOTO && k === Math.floor(N / 2)) fs.writeFileSync(E.FOTO, b); if (!ff.stdin.write(b)) await new Promise(q => ff.stdin.once('drain', q)); }
  ff.stdin.end(); const c = await fim; await nav.close(); if (c) { console.log('FALHOU: o ffmpeg saiu ' + c); process.exit(1); } fs.renameSync(tmp, OUT);
  console.log(`${path.basename(OUT)}: ${N} quadros, ${((Date.now() - t0) / N / 1000).toFixed(2)} s cada`); if (erros.length) { console.log('na página: ' + [...new Set(erros)].slice(0, 6).join(' || ')); process.exit(1); } console.log('PASSOU | andar-filme');
})().catch(e => { console.log('FALHOU: ' + (e.stack || e)); process.exit(1); });
