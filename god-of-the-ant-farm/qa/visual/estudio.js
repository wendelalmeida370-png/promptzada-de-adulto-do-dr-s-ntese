// estudio: o estúdio ao vivo da vitrine (planos/vitrine.md §7, D-1230): um navegador que fica aberto com o palco (qa/visual/palco.js)
// carregado e o corpo num salão, e que tira fotos a pedido em segundos, relendo do disco o que o ateliê mudou — as receitas
// (js/sala-<povo>.js, js/sala-<povo>-fora.js), o pacote do povo (js/nobre-<povo>*.js), o js/sala3d.js, o js/nobre3d.js, o js/fachada3d.js e o mapa do conselho (js/mapa3d.js, js/mapa-arte.js) — sem abrir o jogo
// de novo. Parado, não segura a vaga do qa/navegador.sh nem gasta processador: toma a vaga só enquanto desenha. No máximo três
// estúdios abertos na máquina (o quarto é recusado; ESTUDIOS=N muda o teto); sem pedido por 60 min, fecha sozinho e devolve a memória.
//   node qa/visual/estudio.js abre PASTA --mundo PALCO.json [--jogo PASTA_DO_JOGO] [--q media|alta|ultra] [--dorme MIN]
//        abre (≈ 1 min; volta quando está pronto; o navegador fica, com o diário em PASTA/estudio.log)
//   node qa/visual/estudio.js pede PASTA "povo=grego sala=trono hora=10 cams=porta,trono,detalhe:0,1.6,1,0,1.2,-4 tag=a1"
//        pede fotos e espera por elas: o caminho de cada uma, os números da sala e os erros do console desde o pedido de antes
//          povo   grego | egipcio | romano | asteca | nordico | classico      tipo  palacio (o padrão) | grande_palacio | id=NÚMERO
//          sala   trono | conselho | audiencia | banquete | patio | …: o cômodo pela sua função (o primeiro; sala=aposento:2, o segundo)
//          hora   uma ou mais (hora=10,21.5)     q  a qualidade (fica)     w, h  o tamanho (1280×720)     tag  o nome das fotos
//          ss     2: desenhada no dobro do tamanho e reduzida (a foto para o dono: o contorno fino, sem os defeitos da placa simulada)
//          gente  1 com a gente do lugar (o padrão), 0 sem ninguém (o corpo do estúdio nunca aparece)     limpo=1 sem a fachada nobre
//          jogo   PASTA_DO_JOGO: as receitas e os pacotes desta pasta (a de quem pede), sem ele os da pasta com que o estúdio abriu — um
//                 estúdio só serve a muitas mãos, cada uma na sua árvore; o resto do jogo (o motor) é sempre o de quem abriu, e o que
//                 difere é dito (D-1295)
//          chuva  0 a 1 (0)     fov  o ângulo de todas as câmeras do pedido     refaz=1 desfaz os interiores abertos antes (depois de um remendo)
//          cams   porta (da porta para o trono, 1,65 m), trono (de perto), volta (do trono para a porta), alto (de um canto), teto, chao,
//                 lado (a parede da direita, de frente), detalhe:x,y,z,x,y,z[,fov] (do olho ao alvo, no quadro do S: o meio do chão na
//                 origem, a porta em +z, o trono em −z), rua (a fachada, da praça, à altura do olho), rua-lado (de três quartos),
//                 rua-alto (por cima dos telhados), rua-perto (diante do portal), fora:x,y,z,x,y,z[,fov] (no quadro do F: o meio do
//                 lote no chão da soleira, a rua em +z), volta-lote:GRAUS (de fora, em volta do prédio)
//   node qa/visual/estudio.js folha PASTA [n=12] [cols=3] [tag=a1]     uma folha com as últimas fotos (PASTA/folha.png)
//   node qa/visual/estudio.js roda PASTA ARQUIVO.js     roda um remendo na página (o motor em prova; o que ele devolve é dito)
//   node qa/visual/estudio.js estado PASTA   ·   node qa/visual/estudio.js fecha PASTA
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const [, , CMD, DIR0, ...REST] = process.argv; const USO = 'uso: node qa/visual/estudio.js abre|pede|folha|roda|estado|fecha PASTA …  (veja o cabeçalho do arquivo)';
if (!CMD || !DIR0) { console.log(USO); process.exit(2); }
const DIR = path.resolve(DIR0); const F = n => path.join(DIR, n); const POVOS = ['grego', 'egipcio', 'romano', 'asteca', 'nordico', 'classico']; const MAX = +(process.env.ESTUDIOS || 3);
const opt = k => { const i = REST.indexOf('--' + k); return i >= 0 ? REST[i + 1] : undefined; };
const lê = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { return null; } };
const vivo = pid => { try { process.kill(pid, 0); return true; } catch (e) { return false; } };
const espera = ms => new Promise(r => setTimeout(r, ms));
const estado = () => { const e = lê(F('estudio.json')); return e && vivo(e.pid) ? e : null; };
// a lock of the machine held while this process — or this hand — holds it (flock: gone with who holds it): → a function that lets it go, or null
function tranca(file) { return new Promise(res => { const c = cp.spawn('bash', ['-c', `exec 9>"${file}"; flock -n 9 || { echo não; exit 1; }; echo sim; cat >/dev/null`], { stdio: ['pipe', 'pipe', 'ignore'] });
  c.stdout.once('data', d => (String(d).startsWith('sim') ? res(() => c.stdin.end()) : res(null))); c.once('error', () => res(null)); }); }

// ------------------------------ who asks ------------------------------
async function pede(txt, tipo) {
  let e = estado(); if (!e) { console.log(`FALHOU: nenhum estúdio aberto em ${DIR} (node qa/visual/estudio.js abre ${DIR} --mundo PALCO.json)`); return 1; }
  while (e && e.estado === 'abrindo') { await espera(500); e = estado(); } if (!e) { console.log('FALHOU: o estúdio fechou ao abrir; veja ' + F('estudio.log')); return 1; }
  const n = Date.now() + '-' + process.pid; fs.writeFileSync(F('pedidos/' + n + '.tmp'), JSON.stringify({ tipo: tipo || 'fotos', txt })); fs.renameSync(F('pedidos/' + n + '.tmp'), F('pedidos/' + n + '.json'));
  for (;;) { const r = lê(F('respostas/' + n + '.json')); if (r) { for (const l of r.linhas) console.log(l); return r.ok ? 0 : 1; } if (!estado()) { console.log('FALHOU: o estúdio caiu; veja ' + F('estudio.log')); return 1; } await espera(150); }
}
async function abre() {
  const e0 = estado(); if (e0) { console.log(`o estúdio de ${DIR} já está aberto (${e0.estado})`); return 0; }
  const mundo = opt('mundo'); if (!mundo || !fs.existsSync(mundo) || !fs.existsSync(mundo.replace(/\.json$/, '') + '.ids.json')) { console.log('FALHOU: diga o palco: --mundo PALCO.json (node qa/visual/palco.js PALCO.json o faz, com o PALCO.ids.json ao lado)'); return 1; }
  for (const d of ['pedidos', 'respostas', 'fotos']) fs.mkdirSync(F(d), { recursive: true }); for (const d of ['pedidos', 'respostas']) for (const f of fs.readdirSync(F(d))) fs.unlinkSync(F(d + '/' + f));
  try { fs.unlinkSync(F('estudio.json')); } catch (e) { }
  const log = fs.openSync(F('estudio.log'), 'w'); const c = cp.spawn(process.execPath, [__filename, '_fica', DIR, ...REST], { detached: true, stdio: ['ignore', log, log] }); c.unref();
  for (;;) { await espera(300); const e = estado(); if (e && e.estado === 'pronto') { console.log(`o estúdio está aberto (${e.segundos} s): ${e.q}, o jogo de ${e.jogo}, o palco com ${e.palcos}`); return 0; }
    if (!vivo(c.pid)) { console.log(fs.readFileSync(F('estudio.log'), 'utf8').trim().split('\n').slice(-6).join('\n')); return 1; } }
}
// ------------------------------ the page's side (only G) ------------------------------
function PAGINA(G) {
  const E = window.__E = { ids: null, body: 0, aberto: 0, t: [] }; const S = () => G.S, Sp = G.Space, B3 = G.Build3D, R3 = G.Realm;
  const tick = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); }); // (the pictures decode, the packs come: between frames, never a timer left)
  const pausa = ms => new Promise(r => setTimeout(r, ms));
  const FOLGA = 24; // (nothing is drawn while a hall settles: the works of a frame take many times their milliseconds, as behind the game's own curtain, Realm.folga — on a busy machine a hall took 300 frames, and five minutes: T-2539)
  E.tam = (w, h) => { Object.defineProperty(window, 'innerWidth', { value: w, configurable: true }); Object.defineProperty(window, 'innerHeight', { value: h, configurable: true }); window.dispatchEvent(new Event('resize')); };
  // the picture is drawn only when asked: the frames that settle a hall live everything but the drawing
  let surdo = false; const desenho = { p: null, r: null };
  E.abre = async function (save, ids, q) {
    E.ids = ids; R3.setQuality(q); G.Save.apply(JSON.parse(save)); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) { G.Audio.mute = true; }
    const w = S(); if (G.Modes.state !== 'INC') { const body = [...w.villagers.values()].filter(o => o.age >= 18 && o.age < 55 && !o.aboard && !o.jail && !o.captive && !o.inside && G.Possess.can(o).ok).sort((a, c) => a.id - c.id)[0]; if (!body) throw new Error('ninguém para o corpo'); E.body = body.id;
      G.Modes.enter(body); if (!R3.renderer()) R3.ready(); cala(); for (let k = 0; k < 400 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); if (G.Modes.state !== 'INC') throw new Error('o corpo não entrou'); }
    G.Modes.menu(true); G.Cam3D.OPT.follow = false; G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => []; // (the photo's eye is another: the game eye's cut and weave stay out of the picture)
    document.querySelectorAll('#inc-hud, #hud, #inc-root, #inc-label, #inc-compass, #inc-news, .toast').forEach(e => { e.style.visibility = 'hidden'; });
    // (the body that holds the hall open is never in the picture — held in the drawing's eyes alone —; nor anyone, asked without people)
    const up = G.People3D.update; G.People3D.update = function (r, f) { const v = S().villagers.get(E.body), av = G.People3D.avatar, was = v && v.held; const back = []; G.People3D.avatar = null; if (v) v.held = 1; if (E.semGente) for (const o of S().villagers.values()) if (!o.held) { back.push(o); o.held = 1; } try { return up.call(this, r, f); } finally { if (v) v.held = was; for (const o of back) o.held = null; G.People3D.avatar = av; } };
    const sc = G.Movel3D.script; G.Movel3D.script = (f, done) => sc(f + (f.includes('?') ? '' : '?v=' + (++E.v)), done); // (a pack made again is read again: never the browser's copy)
    E.v = 0; espia(); return { pessoas: S().villagers.size, q: R3.q };
  };
  // (what the noble room of each open inside is at: asked of the Sala3D as build3d.js asks it — and one that is never made, its kit not there, not waited for)
  function espia() { const Sa = G.Sala3D; if (!Sa || Sa.__e) return; Sa.__e = 1; E.salas = new Map(); const due = Sa.due, make = Sa.make; Sa.due = o => { const r = due.call(Sa, o); const q = E.salas.get(o.b.id) || { tries: 0 }; if (q.o !== o || (r && !q.due)) q.tries = 0; /* (a hall made anew — another quality — is waited for from the start: T-2404) */ q.o = o; q.due = r; E.salas.set(o.b.id, q); return r; }; Sa.make = o => { const q = E.salas.get(o.b.id); if (q) q.tries++; return make.call(Sa, o); }; }
  function cala() { if (surdo) return; surdo = true; const r = R3.renderer(); if (G.Post3D) { desenho.p = G.Post3D.render; G.Post3D.render = () => true; } else { desenho.r = r.render; r.render = () => { }; } }
  function fala() { if (!surdo) return; surdo = false; const r = R3.renderer(); if (desenho.p) G.Post3D.render = desenho.p; if (desenho.r) r.render = desenho.r; desenho.p = desenho.r = null; }
  // what the workshop changed, run again: the insides open dropped, their pictures given back, the files in the page's own order
  E.rele = function (arqs, nobre, casa) {
    // (the packs come by their own files, from the folder of whoever asks)
    { let b = document.querySelector('base'); if (!b) { b = document.createElement('base'); document.head.prepend(b); } b.href = casa; }
    B3.insideClear(); if (G.Fachada3D && G.Fachada3D.clear) G.Fachada3D.clear(); const N = G.Nobre3D; const feitos = N ? N.FEITOS.slice() : [];
    if (nobre && N) { if (N.clear) N.clear(); else N.quality(); }
    for (const [f, src] of arqs) { try { (0, eval)(src + '\n//# sourceURL=' + f + '?v=' + (++E.v)); } catch (e) { console.error('[estúdio]', f, 'não roda:', e.message); } }
    if (nobre && G.Nobre3D) { G.Nobre3D.init(R3.three(), R3); for (const c of feitos) if (/^bens/.test(c) && !G.Nobre3D.FEITOS.includes(c)) G.Nobre3D.FEITOS.push(c); } // (the goods' packs are said by js/dentro-poder3d.js, which is not run again here: without this line their things went back to the workshop's plain ones, and the photograph lied)
    for (const M of [G.Sala3D, G.Fachada3D]) if (M && M.init) M.init(R3.three(), R3); espia();
  };
  const predio = o => { const id = o.id || (E.ids[o.tipo] || {})[o.povo]; const b = id && S().buildings.get(+id); if (!b) throw new Error(`o palco não tem ${o.tipo} ${o.povo}${o.id ? ' #' + o.id : ''}`); return b; };
  const FR = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] };
  const quadro = (o, yaw) => (x, y, z) => [o[0] + Math.cos(yaw) * x + Math.sin(yaw) * z, o[1] + y, o[2] - Math.sin(yaw) * x + Math.cos(yaw) * z];
  // where each camera stands and looks, by its name: in the room's own frame, or the front's
  function camera(nome, C) {
    const [k, resto] = nome.split(':'); const n = (resto || '').split(',').map(Number); const { s, w, f } = C;
    if (k === 'fora' && n.length >= 6) return { e: f(n[0], n[1], n[2]), a: f(n[3], n[4], n[5]), fov: n[6] || 55, rua: 1 };
    const M = C.M, m = M / 2;
    if (k === 'rua') return { e: f(M * 0.06, 1.65, m + 15), a: f(0, C.alto * 0.42, m - 2), fov: 62, rua: 1 };
    if (k === 'rua-lado') return { e: f(M * 0.62, 1.8, m + 11), a: f(-M * 0.06, C.alto * 0.36, m - 3), fov: 62, rua: 1 };
    if (k === 'rua-alto') return { e: f(M * 0.5, M * 0.34 + 7, m + 17), a: f(0, C.alto * 0.3, 0), fov: 55, rua: 1 };
    if (k === 'rua-perto') return { e: f(1.1, 1.65, m + 4.2), a: f(0, 2.9, m - 3), fov: 66, rua: 1 };
    if (k === 'volta-lote') { const a = (n[0] || 0) * Math.PI / 180, r = M * 0.75 + 12; return { e: f(Math.sin(a) * r, 5.5, Math.cos(a) * r), a: f(0, C.alto * 0.35, 0), fov: 55, rua: 1 }; }
    if (!s) throw new Error(`a câmera «${nome}» pede uma sala`);
    const D = s.D / 2, W2 = s.W / 2, H = s.H; const th = s.itens.find(i => /^trono/.test(i.kind)); const T = th ? [th.x, th.y + 1.15, th.z] : [0, 1.4, -D + 1];
    if (k === 'porta') return { e: w(0, 1.65, D - 0.45), a: w(T[0] * 0.5, Math.max(2.0, H * 0.27), -D), fov: 74 };
    if (k === 'trono') return { e: w(T[0] + 1.0, T[1] + 0.35, T[2] + 3.4), a: w(T[0], T[1] + 0.1, T[2]), fov: 50 };
    if (k === 'volta') return { e: w(T[0], T[1] + 0.6, Math.min(T[2] + 0.9, D - 2)), a: w(0, 1.7, D), fov: 74 };
    if (k === 'alto') return { e: w(W2 - 0.5, Math.min(H - 0.5, 6.4), D - 0.5), a: w(-W2 * 0.35, H * 0.14, -D * 0.6), fov: 78 };
    if (k === 'teto') return { e: w(0, 1.65, D * 0.55), a: w(0, H, -D * 0.35), fov: 78 };
    if (k === 'chao') return { e: w(0, 3.6, D * 0.75), a: w(0, 0, -D * 0.12), fov: 70 };
    if (k === 'lado') return { e: w(-W2 * 0.25, 1.65, 0), a: w(W2, H * 0.4, 0), fov: 78 };
    if (k === 'detalhe' && n.length >= 6) return { e: w(n[0], n[1], n[2]), a: w(n[3], n[4], n[5]), fov: n[6] || 50 };
    throw new Error(`câmera desconhecida: «${nome}»`);
  }
  // (the body stands on the photographed room's own storey: left on the ground floor, the frame's real lights went to the lamps of the room below, and every
  // chamber upstairs came out grey at night in the studio, and in the studio alone — T-2415)
  const pousa = (b, x, z, dentro, lv) => { const v = S().villagers.get(E.body), TL = Sp.TILE, a = S().avatar; G.inSim++; try { if (a && a.id === v.id) { a.use = null; a.lv = dentro ? lv || 0 : null; a.via = dentro ? b.id : 0; } v.sleeping = false; v.inside = dentro ? b.id : 0; v.x = x / TL; v.y = z / TL; v.tx = v.x; v.ty = v.y; v.path = null; v.moving = false; } finally { G.inSim--; } G.Avatar.attach(v, 0); G.Cam3D.attach(G.Avatar.pos(), 0); if (dentro && v.inside !== b.id) throw new Error('o corpo do estúdio ficou preso noutro prédio (um trecho mexeu nele, como o passeio): feche o estúdio e abra de novo'); };
  // the hall made whole before a picture: its plan's light baked, its pack in and decoded, the recipe's room made, the chunks about it near
  async function assenta(b, fora, max) {
    const LZ = G.Luz3D, bu = LZ ? LZ.BUDGET : 0; if (LZ) LZ.BUDGET = 400; const t0 = performance.now(); let n = 0, why = ''; cala();
    const povo = b.style || (b.ip && b.ip.c) || 'classico', N = G.Nobre3D, Fa = G.Fachada3D; /* (from inside the front counts too: the lattice in a hall's windows is its front's, and the first picture of each palace was taken before it had come — L-2319aj) */ const frente = () => !!Fa && !!Fa.busy && Fa.busy() && !(!fora && Fa.pronta && Fa.pronta(b)); const pronto = () => { why = '';
      if (n < 45) { why = 'os primeiros quadros'; return false; } /* (said: on a busy machine a frame takes three seconds, the ninety of the limit ended at the 29th, and the room was photographed bare with nothing said to be missing — T-2417) */ const c = R3.chunkCount().near; if (c !== E.near) { E.near = c; why = 'os quarteirões'; return false; }
      if (!fora) { const o = B3.isOpen(b.id); if (!o) { why = 'o interior não abriu'; return false; } const q = LZ && LZ.state ? LZ.state(b.id) : null; if (LZ && !(q && q.sig && !q.jsig)) { why = 'a luz'; return false; } }
      if (G.Movel3D && G.Movel3D.busy && G.Movel3D.busy() || (!fora && B3.emObra && B3.emObra())) { why = 'os móveis'; return false; } // (made in pieces, some a frame: D-1071)
      if (N && N.on() && N.FEITOS.includes(povo) && !N.ready(povo)) { why = 'o pacote'; return false; }
      if (!fora) { const q = E.salas.get(b.id); if (!q && G.Sala3D.rooms && N && N.on() && G.Sala3D.rooms(b, Sp.planNow(b)).length) { why = 'a sala nobre'; return false; } /* (not even asked for yet — the first photo of each palace came undressed: T-2531) */ if (q && q.due && !(q.tries > 40 && !q.o.sala)) { why = 'a sala nobre'; return false; } if (q && q.o && !q.o.salaErro && G.Sala3D.pronta && !G.Sala3D.pronta(b, Sp.planNow(b), true)) { why = 'a sala nobre'; return false; } /* (made whole is not yet hung: it waits for the furniture made again without its pieces, T-2455) */ if (q && q.o && q.o.sala && N && N.sondaPronta && N.nivel() > 1 && !N.sondaPronta(b.id)) { why = 'o reflexo do salão'; return false; } }
      if (!fora && N && N.on() && G.Dentro3D && G.Dentro3D.drawn) { const q = E.salas.get(b.id), d = q && q.o && G.Dentro3D.drawn(q.o); if (d && /:.*0/.test(d.gsig || '')) { why = 'o pacote dos bens'; return false; } } // (the goods' own packs come after the people's: their things were photographed as the workshop's plain ones — T-2243)
      if (frente()) { why = 'a fachada'; return false; } return true; };
    /* (a people's first hall: its pack comes, its pictures decode, its rooms are made in slices of a few ms — on a busy machine many frames more than a hall's change of hour, T-2531) */ /* (and never a picture of a room half dressed: two hands that ask by turns, each with its own tree, have the whole palace dressed again each time — five minutes were not enough, and three pictures were made of bare walls: T-2540) */ const falta = () => /quadros|pacote|sala nobre|reflexo|móveis|fachada/.test(why); let firme = 0; try { while (n < max * (falta() ? 12 : 1) && performance.now() - t0 < (falta() ? 900000 : 90000)) { if (n % 5 === 0 && frente()) S().clock += 0.3; /* (the town's chunks look at themselves by the world's clock, stopped here) */ R3.folga = FOLGA; G.Main.frameFor(33); n++; if (pronto()) { if (++firme >= 4) break; } else { firme = 0; await (why === 'o pacote' || why === 'a sala nobre' ? pausa(12) : tick()); } } } finally { if (LZ) LZ.BUDGET = bu; fala(); }
    return { n, ms: Math.round(performance.now() - t0), falta: why };
  }
  E.fotos = async function (o) {
    const b = predio(o), TL = Sp.TILE, p = Sp.planNow(b), M = b.w * TL; if (!p || !p.ok) throw new Error('a planta não se arma'); const pl = Sp.plinth(b); const d = FR[p.side] || FR.S; const yaw = Math.atan2(d[0], d[1]);
    const [fn, k] = String(o.sala || 'trono').split(':'); const rooms = p.rooms.filter(m => m.fn === fn); const C = { M, alto: (B3.tops && B3.tops.get(b.id) ? B3.tops.get(b.id) - pl.y0 : p.shell.eave + 3) || 9, f: quadro([b.x * TL + M / 2, pl.y0, b.y * TL + M / 2], yaw), s: null, w: null };
    const pedeSala = o.cams.some(c => !/^(rua|fora|volta-lote)/.test(c)); if (pedeSala) { const m = rooms[(+k || 1) - 1]; if (!m) throw new Error(`${b.type} ${o.povo} não tem «${o.sala}» (tem ${[...new Set(p.rooms.map(q => q.fn))].join(', ')})`); C.s = G.Sala3D.sala(b, p, m); C.w = quadro(C.s.o, C.s.yaw); }
    if (o.q && o.q !== R3.q) { R3.setQuality(o.q); if (G.Nobre3D && G.Nobre3D.quality) G.Nobre3D.quality(); } if (o.refaz) { B3.insideClear(); if (G.Fachada3D && G.Fachada3D.clear) G.Fachada3D.clear(); }
    E.semGente = o.gente === 0; const w = S().weather; if (w) { w.rain = o.chuva || 0; w.t = Math.max(w.t || 0, 100); } if (G.Fachada3D) G.Fachada3D.off = !!o.limpo;
    const cams = o.cams.map(c => [c, camera(c, C)]); const out = [];
    for (const rua of [0, 1]) { const L = cams.filter(c => !!c[1].rua === !!rua); if (!L.length) continue; if (R3.QUAL) { const near = R3.Q().near; void near; }
      for (const hora of o.horas) {
        S().time = hora / 24; S().clock += 1.01; if (G.Atmos.flush) G.Atmos.flush();
        // (the body that holds the hall open: in the hall, or on the square before the front, by the eye)
        if (!rua) { const In = G.Interiors, s = C.s; let at = null, bd = 1e9; for (let z = -s.D / 2 + 0.4; z < s.D / 2 - 0.3; z += 0.3) for (let x = -s.W / 2 + 0.4; x < s.W / 2 - 0.3; x += 0.3) { const q = C.w(x, 0, z); if (In.cell(b, s.lv, q[0] - b.x * TL, q[2] - b.y * TL) !== In.CELL.FLOOR) continue; const e = Math.hypot(x, z - s.D * 0.2); if (e < bd) { bd = e; at = q; } } at = at || C.w(0, 0, 0); pousa(b, at[0], at[2], true, s.lv); }
        else { const q = L[0][1].e; pousa(b, q[0], q[2], false); }
        const ss = o.ss || 1; E.tam(320, 180); const st = await assenta(b, rua, o.max || 260); E.tam(o.w * ss, o.h * ss);
        for (const [nome, c] of L) { const t0 = performance.now(); const cam = R3.camera(); if (rua) pousa(b, c.e[0], c.e[2], false); const f0 = G.Avatar.pos ? G.Avatar.pos() : null; const foco = rua ? { X: c.e[0], Y: c.e[1] - 1.6, Z: c.e[2] } : { X: f0.X, Y: f0.Y, Z: f0.Z };
          const e = c.e.slice(); if (rua) { const y = Sp.groundY ? Sp.groundY(e[0], e[2]) : G.W.hAt(e[0] / TL, e[2] / TL) * Sp.HM; e[1] = Math.max(e[1], y + 1.5); }
          const olha = () => { cam.position.set(...e); cam.lookAt(...c.a); cam.fov = o.fov || c.fov; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); };
          cala(); try { for (let j = 0; j < (rua ? 6 : 2); j++) { olha(); R3.frame(0.033, foco, 12); } } finally { fala(); } olha(); R3.frame(0.001, foco, 0);
          let tela = R3.canvas(); if (ss > 1) { const c2 = document.createElement('canvas'); c2.width = o.w; c2.height = o.h; const x2 = c2.getContext('2d'); x2.imageSmoothingEnabled = true; x2.imageSmoothingQuality = 'high'; x2.drawImage(tela, 0, 0, o.w, o.h); tela = c2; } const png = tela.toDataURL('image/png'); const info = R3.memory(); out.push({ nome: nome.split(':')[0], hora, png, ms: Math.round(performance.now() - t0), calls: info.calls, tris: info.tris, fogo: G.FX3D && G.FX3D.doFogo ? G.FX3D.doFogo() : R3.U.time.value }); await tick(); }
        E.tam(320, 180); const q2 = E.salas.get(b.id), o2 = q2 && B3.isOpen(b.id) ? q2.o : null; out.push({ nota: 1, hora, rua, st, sala: C.s ? { W: +C.s.W.toFixed(2), D: +C.s.D.toFixed(2), H: +C.s.H.toFixed(2), lado: p.side, rico: C.s.rico, precioso: C.s.precioso } : null, nobre: o2 && o2.sala ? 1 : 0, id: b.id });
      } }
    return out;
  };
  E.folha = async function (L, cols, w) { // (the last photos on one sheet, their names under them)
    const ims = await Promise.all(L.map(([n, u]) => new Promise((r, j) => { const i = new Image(); i.onload = () => r([n, i]); i.onerror = j; i.src = u; }))); const h = Math.max(...ims.map(([, i]) => Math.round(w * i.height / i.width))), rows = Math.ceil(ims.length / cols);
    const c = document.createElement('canvas'); c.width = cols * (w + 6) + 6; c.height = rows * (h + 24) + 6; const x = c.getContext('2d'); x.fillStyle = '#15130f'; x.fillRect(0, 0, c.width, c.height); x.font = '14px sans-serif'; x.fillStyle = '#e8dfca'; x.imageSmoothingQuality = 'high';
    ims.forEach(([n, i], k) => { const X = 6 + (k % cols) * (w + 6), Y = 6 + Math.floor(k / cols) * (h + 24); x.drawImage(i, X, Y, w, Math.round(w * i.height / i.width)); x.fillText(n, X + 2, Y + h + 16); }); return c.toDataURL('image/png'); };
}
// ------------------------------ the studio itself ------------------------------
async function fica() {
  const t0 = Date.now(); const JOGO = path.resolve(opt('jogo') || path.join(__dirname, '..', '..')), MUNDO = path.resolve(opt('mundo')), Q = opt('q') || 'alta', DORME = +(opt('dorme') || 60) * 60000;
  let sala = null; for (let k = 1; k <= MAX && !sala; k++) sala = await tranca(`/tmp/gotaf-estudio-${k}.lock`); if (!sala) { console.log(`FALHOU: já há ${MAX} estúdios abertos nesta máquina — peça a um deles, ou feche um (estudio.js fecha PASTA)`); process.exit(1); }
  const diz = (est, mais) => { fs.writeFileSync(F('estudio.tmp'), JSON.stringify(Object.assign({ pid: process.pid, estado: est, jogo: JOGO, q: Q }, mais || {}))); fs.renameSync(F('estudio.tmp'), F('estudio.json')); }; diz('abrindo');
  // (the queue's slot — the same two locks as qa/navegador.sh —, held only while drawing)
  const VAGAS = +(process.env.VAGAS || 2); const vaga = async () => { for (let v = 0; ; v++) { for (let i = 1; i <= VAGAS; i++) { const l = await tranca(`/tmp/gotaf-navegador-${i}.lock`); if (l) return l; } if (!v) console.log('esperando uma vaga do navegador…'); await espera(700); } };
  // (a studio is about 2 GB: with less than 3 free on the machine it waits, or the system takes some program down; MEMORIA: another floor, for a machine with room to swap)
  const livre = () => { try { return +/MemAvailable:\s+(\d+)/.exec(fs.readFileSync('/proc/meminfo', 'utf8'))[1] / 1048576; } catch (e) { return 99; } }; const PISO = +(process.env.MEMORIA || 3); for (let v = 0; livre() < PISO; v++) { if (!v) console.log(`esperando memória (${livre().toFixed(1)} GB livres, precisa de ${PISO})…`); await espera(3000); }
  const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'); let solta = await vaga(); const tv = Date.now();
  const nav = await chromium.launch({ args: ['--js-flags=--max-old-space-size=4096', '--enable-unsafe-swiftshader'] }); const page = await nav.newPage({ viewport: { width: 320, height: 180 } }); const erros = []; let fim = false;
  const sai = async (c, why) => { if (fim) return; fim = true; console.log(why); try { await nav.close(); } catch (e) { } if (solta) solta(); sala(); try { fs.unlinkSync(F('estudio.json')); } catch (e) { } process.exit(c); };
  process.on('SIGTERM', () => sai(0, 'fechado')); process.on('SIGINT', () => sai(0, 'fechado')); nav.on('disconnected', () => sai(1, 'o navegador caiu')); page.on('crash', () => sai(1, 'FALHOU: a página do estúdio caiu (quase sempre a máquina sem memória: feche o que sobra) — abra de novo'));
  page.on('pageerror', e => erros.push(e.message)); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) erros.push(t.slice(0, 1200)); });
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } }); await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  try {
    await page.goto('file://' + path.join(JOGO, 'index.html'), { timeout: 240000 }); await page.waitForFunction(() => !!(window.G && G.Main && G.Realm && G.Build3D), null, { polling: 100, timeout: 240000 }); // (a full machine takes minutes to open it: T-2537)
    await page.waitForFunction(() => !(G.Ground3D && G.Ground3D.texReady) || G.Ground3D.texReady(), null, { polling: 100, timeout: 180000 }); await page.waitForFunction(() => !(G.Movel3D && G.Movel3D.wantAll) || G.Movel3D.wantAll(), null, { polling: 100, timeout: 180000 });
    await page.evaluate(`(${PAGINA.toString()})(window.G)`); const r = await page.evaluate(async ([s, i, q]) => window.__E.abre(s, i, q), [fs.readFileSync(MUNDO, 'utf8'), lê(MUNDO.replace(/\.json$/, '') + '.ids.json'), Q]);
    console.log(`aberto em ${Math.round((Date.now() - t0) / 1000)} s (${Math.round((Date.now() - tv) / 1000)} s com a vaga): ${JSON.stringify(r)}`);
  } catch (e) { console.log(erros.slice(0, 6).join('\n')); await sai(1, 'FALHOU ao abrir: ' + (e.stack || e).toString().slice(0, 900)); return; }
  if (solta) { solta(); solta = null; }
  // (what the page has of each of the game's files: what changed since is run again — the workshop's —, or said: the game's
  // — by what is written in each, not by its date: the same file in two folders is the same file)
  const lido = new Map(); const carimbo = (J, f) => { const a = path.join(J, 'js', f); try { const s = fs.statSync(a), k = a + ':' + s.mtimeMs + ':' + s.size; if (!lido.has(k)) lido.set(k, require('crypto').createHash('sha1').update(fs.readFileSync(a)).digest('base64')); return lido.get(k); } catch (e) { return ''; } }; const VIVOS = /^(nobre3d|sala3d|fachada3d|mapa3d|mapa-arte|sala-[\w-]+)\.js$/, PACOTE = /^nobre-[\w-]+\.js$/;
  const lista = J => fs.readdirSync(path.join(J, 'js')).filter(f => f.endsWith('.js')); const tem = new Map(lista(JOGO).map(f => [f, carimbo(JOGO, f)]));
  const ordem = J => { const h = fs.readFileSync(path.join(J, 'index.html'), 'utf8'); return [...h.matchAll(/<script src="js\/([^"]+)"><\/script>/g)].map(m => m[1]).filter(f => VIVOS.test(f)); };
  async function rele(L, J) { const mud = lista(J).filter(f => tem.get(f) !== carimbo(J, f)); if (!mud.length) return; const vivos = mud.filter(f => VIVOS.test(f)), pac = mud.filter(f => PACOTE.test(f)), jogo = mud.filter(f => !VIVOS.test(f) && !PACOTE.test(f));
    if (jogo.length) L.push(`aviso: o motor do estúdio é outro nestes arquivos do jogo, que ele não relê — feche e abra de novo para ver: ${jogo.map(f => 'js/' + f).join(', ')}`); if (!vivos.length && !pac.length) return;
    const nobre = !!pac.length || vivos.includes('nobre3d.js'); const arqs = ordem(J).filter(f => f !== 'nobre3d.js' || nobre).map(f => ['js/' + f, fs.readFileSync(path.join(J, 'js', f), 'utf8')]); for (const f of vivos.concat(pac)) tem.set(f, carimbo(J, f));
    await page.evaluate(([a, n, c]) => window.__E.rele(a, n, c), [arqs, nobre, 'file://' + J + '/']); L.push(`relido: ${vivos.concat(pac).map(f => 'js/' + f).join(', ')}`); }
  // (between two requests the page sleeps — its clocks and its animations frozen —, and this hand waits for a file: a studio idle costs nothing)
  const cdp = await page.context().newCDPSession(page); const dorme = on => cdp.send('Page.setWebLifecycleState', { state: on ? 'frozen' : 'active' }).catch(e => console.log('dormir: ' + e.message));
  const chega = () => new Promise(r => { let w = null; const t = setTimeout(fim1, 5000); function fim1() { clearTimeout(t); if (w) w.close(); r(); } w = fs.watch(F('pedidos'), fim1); if (fs.readdirSync(F('pedidos')).some(f => f.endsWith('.json'))) fim1(); });
  const fotos = []; const hh = h => String(h).replace('.', 'h');
  async function atende(q) {
    const L = [], t1 = Date.now(); let ok = true; const e0 = erros.length; const kv = {}; for (const a of String(q.txt || '').trim().split(/\s+/)) { const i = a.indexOf('='); if (i > 0) kv[a.slice(0, i)] = a.slice(i + 1); }
    if (q.tipo === 'folha') { const F1 = fotos.filter(f => !kv.tag || f.tag === kv.tag).slice(-(+kv.n || 12)); if (!F1.length) return { ok: false, linhas: ['FALHOU: nenhuma foto ainda'] };
      const u = await page.evaluate(([l, c, w]) => window.__E.folha(l, c, w), [F1.map(f => [path.basename(f.f, '.png'), 'data:image/png;base64,' + fs.readFileSync(f.f).toString('base64')]), +kv.cols || Math.min(3, F1.length), +kv.w || 640]); fs.writeFileSync(F('folha.png'), Buffer.from(u.split(',')[1], 'base64')); return { ok: true, linhas: ['folha ' + F('folha.png')] }; }
    // (a cam's numbers have commas: the names cut only where a name begins)
    const cams = (kv.cams || 'porta,trono').split(/,(?=[a-z])/); const o = { povo: kv.povo || 'grego', tipo: kv.tipo || 'palacio', id: kv.id, sala: kv.sala || 'trono', horas: (kv.hora || '10').split(',').map(Number), cams, w: +kv.w || 1280, h: +kv.h || 720, q: kv.q, gente: kv.gente === undefined ? 1 : +kv.gente, chuva: +kv.chuva || 0, limpo: +kv.limpo || 0, refaz: +kv.refaz || 0, fov: +kv.fov || 0, max: +kv.max || 0, ss: Math.max(1, Math.min(3, +kv.ss || 1)) };
    const larga = await vaga(); solta = larga; const t2 = Date.now();
    try {
      if (q.tipo === 'roda') { const v = await page.evaluate(async src => { const r = await (0, eval)(src); return r === undefined ? null : typeof r === 'string' ? r : JSON.stringify(r); }, fs.readFileSync(q.txt, 'utf8')); L.push('devolveu: ' + v); }
      else { const J = path.resolve(kv.jogo || JOGO); if (!fs.existsSync(path.join(J, 'index.html'))) throw new Error(`jogo=${kv.jogo}: não há jogo nessa pasta`); await rele(L, J); const T = await page.evaluate(x => window.__E.fotos(x), o); let k = 0;
        for (const f of T) { if (f.nota) { L.push(`${o.tipo} ${o.povo} #${f.id}, ${f.rua ? 'a rua' : o.sala + ' ' + JSON.stringify(f.sala) + (f.nobre ? ', a sala nobre desenhada' : ', sem sala nobre')}, ${hh(f.hora)}: assentou em ${f.st.n} quadros, ${(f.st.ms / 1000).toFixed(1)} s${f.st.falta ? ' — AINDA FALTAVA: ' + f.st.falta : ''}`); continue; }
          const same = T.filter(x => !x.nota && x.nome === f.nome && x.hora === f.hora).length > 1 ? '-' + (++k) : ''; const file = F(`fotos/${o.povo}-${o.tipo === 'palacio' ? '' : o.tipo + '-'}${/^(rua|fora|volta-lote)/.test(f.nome) ? '' : o.sala.replace(':', '') + '-'}${hh(f.hora)}-${f.nome}${same}${kv.tag ? '-' + kv.tag : ''}.png`); fs.writeFileSync(file, Buffer.from(f.png.split(',')[1], 'base64')); fotos.push({ f: file, tag: kv.tag }); L.push(`foto ${file} (${(f.ms / 1000).toFixed(1)} s, ${f.calls} chamadas, ${Math.round(f.tris / 1000)} mil triângulos, os fogos aos ${f.fogo.toFixed(3)} s)`); } }
      const me = await page.evaluate(() => { const m = JSON.stringify(G.modErr || {}); G.modErr = {}; return m; }); if (me !== '{}') { ok = false; L.push('ERROS DE MÓDULO: ' + me); }
    } catch (e) { ok = false; L.push('FALHOU: ' + (e.message || e).toString().split('\n')[0]); }
    solta = null; larga(); for (const x of [...new Set(erros.slice(e0))].slice(0, 12)) { ok = false; L.push('console: ' + x); } erros.length = 0;
    L.push(`${ok ? 'PRONTO' : 'COM ERROS'} em ${((Date.now() - t2) / 1000).toFixed(1)} s${t2 - t1 > 1500 ? ` (e ${((t2 - t1) / 1000).toFixed(0)} s esperando a vaga)` : ''}`); return { ok, linhas: L };
  }
  diz('pronto', { segundos: Math.round((Date.now() - t0) / 1000), palcos: Object.values(lê(MUNDO.replace(/\.json$/, '') + '.ids.json')).slice(0, 2).map(o => Object.keys(o).length).reduce((a, b) => a + b) + ' palácios' });
  await dorme(true); let ult = Date.now(); for (;;) { const P = fs.readdirSync(F('pedidos')).filter(f => f.endsWith('.json')).sort();
    if (!P.length) { if (Date.now() - ult > DORME) { await sai(0, 'sem pedido há muito tempo: fechado sozinho'); return; } await chega(); continue; }
    const f = P[0], q = lê(F('pedidos/' + f)); fs.unlinkSync(F('pedidos/' + f)); let r; if (q && q.tipo === 'fecha') { fs.writeFileSync(F('respostas/' + f), JSON.stringify({ ok: true, linhas: ['fechado'] })); await espera(300); await sai(0, 'fechado'); return; }
    await dorme(false); try { r = await atende(q || {}); } catch (e) { r = { ok: false, linhas: ['FALHOU: ' + (e.stack || e)] }; } console.log(`[${f}] ${q && q.txt}\n  ` + r.linhas.join('\n  ')); fs.writeFileSync(F('respostas/' + f + '.tmp'), JSON.stringify(r)); fs.renameSync(F('respostas/' + f + '.tmp'), F('respostas/' + f)); await dorme(true); ult = Date.now(); }
}
(async () => {
  void POVOS; let c = 0;
  if (CMD === '_fica') { await fica(); return; } if (CMD === 'abre') c = await abre(); else if (CMD === 'pede') c = await pede(REST.join(' ')); else if (CMD === 'folha') c = await pede(REST.join(' '), 'folha'); else if (CMD === 'roda') c = await pede(path.resolve(REST[0]), 'roda');
  else if (CMD === 'fecha') { if (!estado()) console.log('já estava fechado'); else { c = await pede('', 'fecha'); while (estado()) await espera(100); } } else if (CMD === 'estado') { const e = estado(); console.log(e ? JSON.stringify(e) : 'fechado'); } else { console.log(USO); c = 2; } process.exit(c);
})();
