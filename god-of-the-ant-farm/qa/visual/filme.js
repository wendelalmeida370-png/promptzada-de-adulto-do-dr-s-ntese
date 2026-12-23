// filme: o passeio pelos palácios em vídeo (D-1242) — os planos do filme do próprio jogo (G.Passeio.planos: o olho anda pela fachada e
// pelos salões), desenhados quadro por quadro num passo certo (nada pula, por mais devagar que a máquina desenhe), cada plano num arquivo
// (o que já está feito não se faz de novo: uma prova cortada no meio continua de onde parou), e a montagem: as passagens, o nome de cada
// palácio, a trilha.
//   bash qa/navegador.sh node qa/visual/filme.js filma PASTA      os planos (env abaixo); PARTE=1/2 e PARTE=2/2 em duas vagas
//   node qa/visual/filme.js meio PASTA PASTA_24               metade do desenho (D-1208): as tomadas filmadas com FPS=12 ganham o quadro do
//                                                                 meio, feito pelo movimento; as que já têm 24 são copiadas — a montagem lê a PASTA_24
//   node qa/visual/filme.js monta PASTA SAIDA.mp4 [TRILHA.wav]    a montagem (o ffmpeg; as letras pelo navegador, sem vaga: uma página só; FONTES=PASTA)
//   node qa/visual/filme.js tempos PASTA                          só os tempos: PASTA/cenas.json, de que segundo a que segundo cada palácio fica na
//                                                                 tela — o que a trilha lê (python arte/trilha.py PASTA/cenas.json TRILHA.wav; D-1280)
//   env: SAVE (um save .json) ou WORLD (um mundo pronto; vitrine), Q (alta), L, A (1280×720), FPS (24), JOGO (a pasta do jogo),
//        ROTEIRO — «povo[:tipo]=plano[@hora],plano;…» (os planos por nome: rua, alto, porta, lado, teto, trono, volta, conselho, audiencia,
//        banquete, patio; sem a hora, a mais bonita daquele lugar, a do passeio: G.Passeio.sol, D-1198; sem isto, o de sempre), RITMO (1: a
//        duração de cada plano multiplicada), GENTE (0: só o lugar, sem gente nem bichos), SO=povo:plano,… (só estes
//        planos do roteiro agora, com os números dele: os melhores primeiro)
const path = require('path'), fs = require('fs'), cp = require('child_process');
const [, , CMD, DIR, ...REST] = process.argv; if (!CMD || !DIR || !/^(filma|meio|monta|tempos)$/.test(CMD)) { console.log('uso: node qa/visual/filme.js filma|meio|monta|tempos PASTA … (veja o cabeçalho)'); process.exit(2); }
const OUT = path.resolve(DIR); fs.mkdirSync(OUT, { recursive: true }); const JOGO = path.resolve(process.env.JOGO || path.join(__dirname, '..', '..'));
const E = process.env, L = +E.L || 1280, A = +E.A || 720, FPS = +E.FPS || 24, Q = E.Q || 'alta', RITMO = +E.RITMO || 1;
// (what G.Passeio.planos gives, by its place in the list: the front twice, the hall's five, then the other rooms by their own names)
const NOMES = ['rua', 'alto', 'porta', 'lado', 'teto', 'trono', 'volta'];
const PADRAO = 'grego=rua,porta,teto,trono@21.5;egipcio=rua,porta,lado,trono@21.5;romano=rua,porta,teto,volta@21.5;asteca=rua,porta,lado,trono@21.5;nordico=rua,porta,teto,trono@21.5;classico=rua,porta,lado,trono@21.5';
const cenas = () => (E.ROTEIRO || PADRAO).split(';').map(t => { const [quem, ps] = t.split('='), [povo, tipo] = quem.split(':'); return { povo, tipo: tipo || '', planos: ps.split(',').map(x => { const [n, h] = x.split('@'); return { n, h: h === undefined || h === '' ? null : +h }; }) }; });

async function filma() {
  const { chromium } = require(E.PLAYWRIGHT || 'playwright'); const [pi, pn] = (E.PARTE || '1/1').split('/').map(Number);
  const fila = []; cenas().forEach((c, k) => c.planos.forEach((p, i) => fila.push({ c, p, k, i, arq: path.join(OUT, `${String(k).padStart(2, '0')}-${c.povo}-${i}-${p.n}.mp4`) })));
  const so = E.SO ? new Set(E.SO.split(',')) : null; const minha = fila.filter(f => (so ? so.has(f.c.povo + ':' + f.p.n) : f.k % pn === pi - 1)).filter(f => !fs.existsSync(f.arq)); fs.writeFileSync(path.join(OUT, 'roteiro.json'), JSON.stringify(cenas())); if (!minha.length) { console.log('PASSOU | filme | nada a fazer'); return 0; }
  const nav = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] }); const page = await nav.newPage({ viewport: { width: 640, height: 360 } }); const erros = [];
  page.on('pageerror', e => erros.push(e.message)); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) erros.push(t.slice(0, 300)); });
  // (what flickers by the page's clock — the flames, the dust, the smoke — goes by the film's: a frame that takes three seconds to draw is a
  // twenty-fourth of one; inside a frame it hardly walks, so a budget of milliseconds still ends)
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } const real = performance.now.bind(performance); let base = null, r0 = 0; performance.now = () => (base === null ? real() : base + (real() - r0) * 0.02); window.__real = real; window.__passa = ms => { if (base === null) base = real(); r0 = real(); base += ms; }; }); await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('file://' + path.join(JOGO, 'index.html'), { timeout: 240000 }); await page.waitForTimeout(500); // (T-2537: a full machine)
  await page.waitForFunction(() => !(G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { timeout: 400000, polling: 200 }); await page.waitForFunction(() => !(G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 200, timeout: 400000 });
  let save = E.SAVE ? fs.readFileSync(E.SAVE, 'utf8') : null; if (!save) { const W = E.WORLD || 'vitrine'; await page.addScriptTag({ path: path.join(JOGO, 'worlds', W + '.js') }); save = await page.evaluate(w => G.Ready.data[w], W); }
  await page.evaluate(([s, q, nomes, gente]) => {
    const F = window.__F = { b: null, surdo: 0 }; if (G.Audio) G.Audio.mute = true; G.Realm.setQuality(q); G.Main.openSave(JSON.parse(s), ''); G.UI.setSpeed(1);
    F.tam = (w, h) => { Object.defineProperty(window, 'innerWidth', { value: w, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: h, configurable: true }); window.dispatchEvent(new Event('resize')); };
    // (the frames that settle a place live everything but the picture for the eye; the hall's own reflection is drawn by the renderer itself)
    const cala = on => { if (!G.Post3D) return; if (!F.p) F.p = G.Post3D.render; G.Post3D.render = on ? () => true : F.p; };
    const povo = b => b.style || (b.ip && b.ip.c) || 'classico';
    F.acha = (p, t) => { const s = G.Passeio.sedes(); return s.find(b => povo(b) === p && (!t || b.type === t)) || null; };
    // (the light of the hour in: the sky's, the room's own baked, the people's art drawn, the hall's reflection taken again)
    // (the page breathes between the frames: its loop held, the people's art — files that load, pictures that decode — never came, and the hall was filmed
    // bare: T-2532)
    const ar = ms => new Promise(r => setTimeout(r, ms));
    F.assenta = async (max, quer) => { const t0 = window.__real(); let n = 0, ok = 0; const b = F.b, LZ = G.Luz3D, N = G.Nobre3D; const bu = LZ ? LZ.BUDGET : 0; if (LZ) LZ.BUDGET = 200; cala(true);
      try { while (n < max && window.__real() - t0 < 60000) { window.__passa(33); G.Main.frameFor(33); n++; await ar(F.falta && F.falta.length ? 12 : 0); if (n < 30 || (quer && !quer())) { ok = 0; continue; } const q = LZ && LZ.state ? LZ.state(b.id) : null; const pack = N && N.on && N.on() && N.FEITOS && N.FEITOS.includes(povo(b)) ? N.ready(povo(b)) : true; const sala = !G.Sala3D || !G.Sala3D.pronta || G.Sala3D.pronta(b, G.Space.planNow(b), true), reflexo = !(N && N.SONDA && N.nivel() > 1 && N.SONDA.ped.has(b.id)) || N.sondaPronta(b.id); F.falta = [pack || 'o pacote', sala || 'a sala', reflexo || 'o reflexo', !q || (q.sig && !q.jsig) || 'a luz', !(G.Movel3D && G.Movel3D.busy && G.Movel3D.busy() || G.Build3D.emObra && G.Build3D.emObra()) || 'os móveis', !(G.Fachada3D && G.Fachada3D.busy && G.Fachada3D.busy()) || 'a fachada'].filter(x => x !== true); if (!F.falta.length) { if (++ok > 24) break; } else ok = 0; } }
      finally { cala(false); if (LZ) LZ.BUDGET = bu; } return { n, ok: ok > 24, ms: Math.round(window.__real() - t0), falta: quer && !quer() ? ['a chegada'] : F.falta }; };
    F.vai = (p, t) => { const b = F.acha(p, t); if (!b) return null; F.b = b; F.chegou = 0; const k = G.Passeio.sedes().indexOf(b); if (!G.Passeio.vai(k, 'trono', { chega: () => { F.chegou = 1; } })) return null; return b.id; };
    F.hora = h => { G.S.time = (h === null ? G.Passeio.sol(F.b, G.Passeio.doPlano(F.q)) : h) / 24; if (G.Atmos && G.Atmos.flush) G.Atmos.flush(); const w = G.S.weather; if (w) { w.rain = 0; w.t = Math.max(w.t || 0, 100); } };
    F.plano = n => { const L = G.Passeio.planos(F.b); const i = nomes.indexOf(n); const q = i >= 0 ? L[i] : L.find(o => o.sala === n); F.q = q || null; F.sem = !gente ? () => true : q ? G.Passeio.fora(q, true) : null; return q ? q.s : 0; };
    // (the place alone: the beasts out of the picture too — they are not read by the drawing, nothing else of the frame knows)
    if (!gente) { const P3 = G.People3D, u0 = P3.update; P3.update = function () { const S = G.S, a = S.animals; S.animals = Array.isArray(a) ? [] : new a.constructor(); try { return u0.apply(this, arguments); } finally { S.animals = a; } }; }
    F.olho = k => { G.Modes.olho = (rdt, cam) => { G.Cam3D.solta(); G.Passeio.poe(cam, F.q, F.q.s * Math.max(0, Math.min(1, k))); G.People3D.fora = F.sem; return true; }; }; // (the tour's own way of the eye: a straight look, or the curved one over the map)
    F.quadro = (k, ms) => { F.olho(k); window.__passa(ms); G.Main.frameFor(ms); return G.Realm.canvas().toDataURL('image/jpeg', 0.96); };
  }, [save, Q, NOMES, E.GENTE !== '0']);
  let atual = ''; const t0 = Date.now(); const bad = [];
  for (const f of minha) {
    const quem = f.c.povo + ':' + f.c.tipo;
    if (atual !== quem) { const id = await page.evaluate(([p, t]) => window.__F.vai(p, t), [f.c.povo, f.c.tipo]); if (!id) { bad.push(`${quem}: nenhum palácio, ou o corpo não vai`); continue; } await page.evaluate(() => window.__F.tam(640, 360)); let r = null; for (let j = 0; j < 8 && !(r && r.ok); j++) r = await page.evaluate(() => window.__F.assenta(400, () => window.__F.chegou)); if (!r.ok) console.log(`${quem}: o salão não assentou ${JSON.stringify(r)}`); atual = quem; }
    const s = await page.evaluate(([n, h]) => { const s = window.__F.plano(n); if (s) { window.__F.hora(h); window.__F.olho(0); } return s; }, [f.p.n, f.p.h]); if (!s) { bad.push(`${quem}: não há o plano ${f.p.n}`); continue; }
    await page.evaluate(() => window.__F.tam(640, 360)); await page.evaluate(() => window.__F.assenta(300)); await page.evaluate(([w, h]) => window.__F.tam(w, h), [L, A]); await page.evaluate(() => { for (let i = 0; i < 8; i++) window.__F.quadro(0, 33); }); // (the hall's reflection: a face a frame)
    const N = Math.max(2, Math.round(s * RITMO * FPS)); const tmp = f.arq + '.meio.mp4'; const ff = cp.spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', tmp], { stdio: ['pipe', 'inherit', 'inherit'] }); const fim = new Promise(r => ff.on('close', r));
    const t1 = Date.now(); for (let i = 0; i < N;) { const lote = await page.evaluate(([i, n, N, ms]) => { const out = []; for (let j = i; j < Math.min(N, i + n); j++) out.push(window.__F.quadro(j / (N - 1), ms)); return out; }, [i, 6, N, 1000 / FPS]); for (const u of lote) { const b = Buffer.from(u.split(',')[1], 'base64'); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); } if (!i) { fs.writeFileSync(f.arq.replace('.mp4', '.jpg'), Buffer.from(lote[0].split(',')[1], 'base64')); } i += lote.length; }
    ff.stdin.end(); const c = await fim; if (c) { bad.push(`${path.basename(f.arq)}: o ffmpeg saiu ${c}`); continue; } fs.renameSync(tmp, f.arq); console.log(`${path.basename(f.arq)} ${N} quadros, ${((Date.now() - t1) / N / 1000).toFixed(2)} s cada (${Math.round((Date.now() - t0) / 1000)} s)`);
  }
  await nav.close(); for (const e of [...new Set(erros)].slice(0, 8)) bad.push('na página: ' + e); if (bad.length) { console.log('FALHOU:\n' + bad.join('\n')); return 1; } console.log('PASSOU | filme'); return 0;
}

// the shots made, in their order, each with the second it comes in (one into the next over X, a new palace out of the black over XP), and how long
// the whole is
const X = 0.7, XP = 1.1, XF = 1.4, NOME = 4.6; // (the last shot goes into the black, and the game's own name comes out of it for the last chord)
function linha() {
  const C = JSON.parse(fs.readFileSync(path.join(OUT, 'roteiro.json'), 'utf8')); const dura = f => +cp.execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString(); const P = [];
  C.forEach((c, k) => c.planos.forEach((p, i) => { const f = path.join(OUT, `${String(k).padStart(2, '0')}-${c.povo}-${i}-${p.n}.mp4`); if (fs.existsSync(f)) P.push({ f, d: dura(f), povo: c.povo, n: p.n, noite: p.h !== null && p.h !== undefined && (p.h > 19 || p.h < 5.5), primeiro: !P.length || P[P.length - 1].k !== k, k }); else console.log('falta ' + path.basename(f)); }));
  let t = 0; P.forEach((p, i) => { p.x = !i ? 0 : p.primeiro ? XP : X; p.t0 = t - p.x; t = p.t0 + p.d; }); return { P, fim: t - XF + NOME, acaba: t };
}
// (half the drawing: the shots filmed at half the pace get the frame between two of theirs, made by the motion — measured against a shot filmed whole, the
// Norse hall by its door: the frames made are 0.976 like the true ones, the ones kept 0.996, two neighbours 0.8 —; what was filmed whole is copied. The
// first and the last frame are held at the ends, or the motion's filter eats them)
function meio() {
  const para = path.resolve(REST[0] || OUT + '-' + FPS); fs.mkdirSync(para, { recursive: true }); const de = f => cp.execFileSync('ffprobe', ['-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=nb_frames,r_frame_rate', '-of', 'csv=p=0', f]).toString().trim().split(',');
  const L = fs.readdirSync(OUT).filter(n => /^\d\d-\w+-\d-\w+\.mp4$/.test(n)).sort(); if (!L.length) { console.log('FALHOU: nenhuma tomada em ' + OUT); return 1; } let mal = 0;
  if (fs.existsSync(path.join(OUT, 'roteiro.json'))) fs.copyFileSync(path.join(OUT, 'roteiro.json'), path.join(para, 'roteiro.json'));
  for (const n of L) { const a = path.join(OUT, n), b = path.join(para, n); if (fs.existsSync(b)) continue; const [r, q] = de(a);
    if (r === FPS + '/1') { fs.copyFileSync(a, b); console.log(`${n} já tem ${FPS} por segundo (${q})`); continue; }
    const m = 2 * +q - 1, tmp = path.join(para, 'fazendo-' + n); const x = cp.spawnSync('ffmpeg', ['-nostdin', '-y', '-loglevel', 'error', '-i', a, '-vf', `tpad=start_mode=clone:start=2:stop_mode=clone:stop=2,minterpolate=fps=${FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,trim=start_frame=4:end_frame=${4 + m},setpts=N/${FPS}/TB`, '-r', String(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', tmp], { stdio: 'inherit' });
    if (x.status || +de(tmp)[1] !== m) { console.log(`FALHOU: ${n}`); mal++; continue; } fs.renameSync(tmp, b); console.log(`${n} ${r} ${q} → ${m}`); }
  console.log(mal ? `FALHOU: ${mal}` : `PASSOU | ${L.length} tomadas em ${para}`); return mal ? 1 : 0;
}
// (what the music reads: each palace from the first of its picture out of the black; and each shot, whose place is heard under it)
function tempos() {
  const { P, fim } = linha(); if (!P.length) { console.log('FALHOU: nenhum plano em ' + OUT); return 1; } const c = P.filter(p => p.primeiro).map((p, i) => ({ povo: p.povo, t0: +(i ? p.t0 + XP * 0.55 : 0).toFixed(3) })); c.forEach((q, i) => { q.t1 = i < c.length - 1 ? c[i + 1].t0 : +fim.toFixed(3); });
  fs.writeFileSync(path.join(OUT, 'cenas.json'), JSON.stringify({ fim: +fim.toFixed(3), cenas: c, planos: P.map(p => ({ povo: p.povo, n: p.n, noite: p.noite, t0: +p.t0.toFixed(3), t1: +(p.t0 + p.d).toFixed(3) })) }, null, 1)); console.log(`PASSOU | tempos | ${fim.toFixed(1)} s: ` + c.map(q => `${q.povo} ${q.t0}`).join(', ')); return 0;
}

// the cut: each palace's shots one into the next, a longer passage between two palaces, its name over its first seconds, the music under it all
async function monta() {
  const saida = path.resolve(REST[0] || path.join(OUT, 'filme.mp4')), trilha = REST[1] ? path.resolve(REST[1]) : '';
  const TIT = { grego: ['O palácio grego', 'o marfim e o mar'], egipcio: ['O palácio egípcio', 'a noite de estrelas sobre o papiro'], romano: ['O palácio romano', 'a aula do mármore'], asteca: ['O palácio asteca', 'o jaguar e as plumas'], nordico: ['O salão nórdico', 'a floresta entalhada'], classico: ['As primeiras cidades', 'o salão do grifo'] };
  const { P, fim: t, acaba } = linha(); if (!P.length) { console.log('FALHOU: nenhum plano em ' + OUT); return 1; }
  // (the letters, drawn by the browser on nothing: with the two open typefaces of FONTES=PASTA — nome.woff2, Cinzel; corpo.woff2, Cormorant Garamond italic,
  // both OFL —, or else the machine's serif)
  const fonte = (n, fam) => { const f = E.FONTES && path.join(E.FONTES, n + '.woff2'); return f && fs.existsSync(f) ? `@font-face{font-family:${fam};src:url(data:font/woff2;base64,${fs.readFileSync(f).toString('base64')}) format('woff2');font-weight:100 900}` : ''; };
  const FT = `<style>${fonte('nome', 'FNome')}${fonte('corpo', 'FCorpo')}</style>`;
  const { chromium } = require(E.PLAYWRIGHT || 'playwright'); const nav = await chromium.launch(); const page = await nav.newPage({ viewport: { width: L, height: A } }); const letra = async (nome, a, b, meio) => { const f = path.join(OUT, `letra-${nome}.png`);
    await page.setContent(FT + `<body style="margin:0;width:${L}px;height:${A}px;display:flex;flex-direction:column;${meio ? 'justify-content:center;align-items:center;text-align:center' : `justify-content:flex-end;align-items:flex-start;padding:0 0 ${A * 0.11}px ${L * 0.06}px;box-sizing:border-box`}"><div style="font:600 ${A * (meio ? 0.092 : 0.058)}px FNome,'Trajan Pro','Liberation Serif',Georgia,serif;letter-spacing:.06em;color:#f6dca2;text-shadow:0 2px 18px rgba(0,0,0,.85),0 0 3px rgba(0,0,0,.7)">${a}</div><div style="font:italic 500 ${A * (meio ? 0.046 : 0.038)}px FCorpo,'Liberation Serif',Georgia,serif;letter-spacing:.04em;color:#f1e8d6;margin-top:${A * 0.012}px;text-shadow:0 1px 12px rgba(0,0,0,.9)">${b}</div></body>`); await page.evaluate(() => document.fonts.ready); await page.screenshot({ path: f, omitBackground: true }); return f; };
  const lets = []; for (const p of P) if (p.primeiro) { const t = TIT[p.povo] || [p.povo, '']; lets.push(await letra(p.povo, t[0], t[1])); } const nome = await letra('nome', 'God of the Ant Farm', 'os seis palácios', true); await nav.close();
  const args = ['-nostdin', '-y', '-loglevel', 'error']; for (const p of P) args.push('-i', p.f); for (const l of lets) args.push('-loop', '1', '-framerate', String(FPS), '-i', l); args.push('-loop', '1', '-framerate', String(FPS), '-i', nome, '-f', 'lavfi', '-i', `color=c=black:s=${L}x${A}:r=${FPS}:d=${(NOME + 1).toFixed(2)}`); if (trilha) args.push('-i', trilha);
  const fil = []; P.forEach((p, i) => fil.push(`[${i}:v]settb=AVTB,fps=${FPS},format=yuv420p[v${i}]`)); let cor = 'v0';
  for (let i = 1; i < P.length; i++) { fil.push(`[${cor}][v${i}]xfade=transition=${P[i].primeiro ? 'fadeblack' : 'fade'}:duration=${P[i].x}:offset=${P[i].t0.toFixed(3)}[x${i}]`); cor = 'x' + i; }
  const nN = P.length + lets.length; fil.push(`[${nN + 1}:v]settb=AVTB,fps=${FPS},format=yuv420p[preto]`, `[${cor}][preto]xfade=transition=fade:duration=${XF}:offset=${(acaba - XF).toFixed(3)}[xf]`); cor = 'xf';
  let j = 0; for (const p of P) if (p.primeiro) { const a = p.t0 + 0.9, b = p.t0 + 4.6; fil.push(`[${P.length + j}:v]format=rgba,fade=t=in:st=${a.toFixed(2)}:d=0.7:alpha=1,fade=t=out:st=${(b - 0.8).toFixed(2)}:d=0.8:alpha=1[l${j}]`); fil.push(`[${cor}][l${j}]overlay=0:0:enable='between(t,${a.toFixed(2)},${b.toFixed(2)})':shortest=0[o${j}]`); cor = 'o' + j; j++; }
  { const a = acaba - 0.35, b = t; fil.push(`[${nN}:v]format=rgba,fade=t=in:st=${a.toFixed(2)}:d=1:alpha=1,fade=t=out:st=${(b - 1.1).toFixed(2)}:d=1:alpha=1[ln]`, `[${cor}][ln]overlay=0:0:enable='between(t,${a.toFixed(2)},${b.toFixed(2)})':shortest=0[on]`); cor = 'on'; }
  fil.push(`[${cor}]fade=t=in:st=0:d=0.8[vf]`); if (trilha) fil.push(`[${nN + 2}:a]afade=t=out:st=${(t - 1.6).toFixed(2)}:d=1.6[af]`);
  args.push('-filter_complex', fil.join(';'), '-map', '[vf]'); if (trilha) args.push('-map', '[af]', '-c:a', 'aac', '-b:a', '192k'); args.push('-t', t.toFixed(2), '-c:v', 'libx264', '-preset', 'slow', '-crf', E.CRF || '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida);
  const r = cp.spawnSync('ffmpeg', args, { stdio: 'inherit' }); if (r.status) { console.log('FALHOU: a montagem'); return 1; } console.log(`PASSOU | filme montado: ${saida} (${t.toFixed(1)} s, ${(fs.statSync(saida).size / 1048576).toFixed(1)} MB)`); return 0;
}
(CMD === 'filma' ? filma() : CMD === 'meio' ? Promise.resolve(meio()) : CMD === 'tempos' ? Promise.resolve(tempos()) : monta()).then(c => process.exit(c)).catch(e => { console.log('FALHOU: ' + (e.stack || e)); process.exit(1); });
