// casa-retrato: a prova da ideia da onda B — a casa fala da família que mora nela (planos/interiores-3-onda-b.md §3, §8). Nasce vazia na B0:
// cada frente da onda acrescenta a sua parte ao PARTES, e a B7 fecha. Uma parte por escrever diz «VAZIA» e de quem é, nunca «PASSOU».
//   node qa/casa-retrato.js                      ONLY=r1 node qa/casa-retrato.js      (em Node; MUNDO=metropole)
//   r1 os campos contra o mundo: o retrato (within(b).casa) e o que a casa guarda de si (G.Lar.comodos, nasceu, riscos, lote, uso, mudou) em
//      toda casa com planta do mundo pronto: a forma combinada, os cômodos com todos os que moram nela, uma vez cada; quantos já dizem algo
//   r3 o olhar, pela planta: do olho do livro (qa/casa-olho.js), em toda casa do mundo pronto que a conta da porta compõe — a peça do povo no terço do meio
//      do quadro a 58°, o sinal com 6 em 100 da altura dele a 68°, onde se come à vista, e a primeira coisa na linha da porta nunca uma cama (a cama-altar é a
//      peça do povo); antes desta onda, 88 casas em 199 na metrópole e 142 em 283 na mega mostravam uma. O do olho de verdade (C3.last), por escrever: a B4
//   r6 os casos ruins do que a casa sabe (qa/casa-sabe.js, da B1) e das plantas (qa/casas-povo.js, da B2); os da B7 por escrever
//   r4 as horas · r5 os pregos · r7 o mundo igual com e sem quem olhe · r8 as duas cidades: por escrever
//   bash qa/navegador.sh node qa/casa-retrato.js dez PASTA        r2, as dez portas, pelo desenho do jogo:
//      por rua (a mais rica e a mais pobre de cada povo do mundo pronto: ruas() da qa/casa-prova.js), dez casas vizinhas desenhadas do olho
//      da soleira, na mesma hora e sem ninguém, e lidas a 64 × 36 pontos. Entre duas do mesmo povo: quantos pontos em cada 100 mudam de cor
//      além da tolerância (a média de todos os pares da rua ≥ 12); entre dois povos: quantos mudam de cinza (≥ 30). Essas duas também uma rua de
//      plantas ao acaso as passa (o jogo de antes da onda: 43 a 76, 46 a 54), e por isso a terceira: de quem é esta porta? — só pelas linhas da
//      figura, sem a cor nem a luz e com o espelho, a porta mais parecida é do mesmo povo em 75 de cada 100 (o jogo de antes: 56; 2 em 10 no
//      romano, 1 em 10 no nórdico). E a folha das dez portas de cada rua (PASTA/dez-<povo>-<rica|pobre>.png), para um olho humano, e PASTA/dez.json
//      env: MUNDO (metropole), POVOS (romano,grego,egipcio,asteca,nordico), RUAS (as duas), HORA (10.5), Q (media), N (10), QUADROS (70),
//      JOGO (a pasta de uma cópia do jogo: o antes), MEDE=1 (só mede: o que não chega ao alvo é dito, não acusado)
'use strict';
const path = require('path'), fs = require('fs');
const ALVO = { mesmo: 12, outro: 30, dono: 75, sinal: 5 }, TOL = 24, PW = 64, PH = 36; // (the tolerance: 24 of 255 in any of the three colours, or in the grey)
// THE GAME OF BEFORE THE WAVE (the v31, 28/12/2026), measured by this very part — what the wave has to beat — is in qa/AUDIT.md, D-1495
const fails = [], diz = (n, st, i) => { console.log(`${st} | casa-retrato ${n} | ${i}`); if (st === 'FALHOU') fails.push(n); };
const fim = () => { console.log(fails.length ? `FALHOU (${fails.join(', ')})` : 'PASSOU (o que está escrito)'); process.exit(fails.length ? 1 : 0); };
if (process.argv[2] === 'dez') dez().catch(e => { console.log('FALHOU | casa-retrato r2 | ' + (e && e.stack || e)); process.exit(1); }); else emNode();

function emNode() {
  const M = require('./nodemundo.js'), G = M.load({ qa: true, pacotes: false }); const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), want = k => !ONLY.length || ONLY.includes(k); const MUNDO = process.env.MUNDO || 'metropole'; const In = G.Interiors, L = G.Lar;
  const PARTES = {
    r1() {
      M.pronto(MUNDO); const S = G.S, out = [], T = ['hut', 'house', 'sobrado', 'insula', 'barraco'], VAZIO = G.Atmos.CASA, K = Object.keys(VAZIO), diz1 = {}; let n = 0; const mora = new Map(); for (const v of S.villagers.values()) if (v.home) { if (!mora.has(v.home)) mora.set(v.home, []); mora.get(v.home).push(v.id); }
      const obj = o => !!o && typeof o === 'object' && !Array.isArray(o), mal = (b, t) => out.push(`${b.type}#${b.id}: ${t}`);
      for (const b of S.buildings.values()) { if (!b.built || !T.includes(b.type) || !b.ip) continue; n++;
        const c = G.Atmos.within(b).casa; if (!obj(c)) { mal(b, 'sem o retrato'); continue; } for (const k of K) { if (!(k in c)) mal(b, 'falta ' + k); else if (Array.isArray(VAZIO[k]) !== Array.isArray(c[k])) mal(b, `${k} de outra forma`); if (c[k] && (!Array.isArray(c[k]) || c[k].length)) diz1[k] = (diz1[k] || 0) + 1; } for (const k in c) if (!K.includes(k)) mal(b, 'um campo de fora: ' + k);
        const Q = L.comodos(b), quem = Q.flatMap(q => q.fam).sort((x, y) => x - y); if (JSON.stringify(quem) !== JSON.stringify((mora.get(b.id) || []).sort((x, y) => x - y))) mal(b, `os cômodos têm ${quem.length} e moram ${(mora.get(b.id) || []).length}`); const camas = Q.flatMap(q => q.camas.map(String)); if (new Set(camas).size !== camas.length) mal(b, 'uma cama em dois cômodos');
        const o = L.nasceu(b); if (o !== null && !(['povo', 'maos', 'comprada', 'dada', 'aluguel'].includes(o.como) && o.dia <= S.day)) mal(b, 'nasceu ' + JSON.stringify(o)); if (o) diz1.nasceu = (diz1.nasceu || 0) + 1; for (const k of ['riscos', 'lote', 'uso']) if (!obj(L[k](b))) mal(b, k + ' não é um registro'); if (Object.keys(L.riscos(b)).length > 12) mal(b, 'mais de doze riscos'); }
      for (const v of S.villagers.values()) if (typeof L.mudou(v) !== 'string') { out.push(`#${v.id}: o código da mudança não é uma palavra`); break; }
      const e = M.erros(); if (Object.keys(e.mod).length) out.push('erros: ' + JSON.stringify(e.mod).slice(0, 200)); const D = Object.entries(diz1).map(([k, q]) => `${k} ${q}`).join(', ');
      diz('r1 os campos contra o mundo', out.length ? 'FALHOU' : 'PASSOU', out.length ? out.slice(0, 5).join(' / ') + ` (${out.length})` : `${n} casas de ${MUNDO}, a forma combinada em todas; já dizem algo: ${D || 'nenhum (a B1 e a B6 os enchem)'}`);
    },
    r2: 'no navegador: bash qa/navegador.sh node qa/casa-retrato.js dez PASTA',
    // (the plan's half of it, the B2's; the drawing's own eye, with the body in the frame, is the B4's to ask)
    r3() {
      M.pronto(MUNDO); const O = require('./casa-olho.js')(G), out = [], DENTRO = { S: [0, -1], N: [0, 1], E: [-1, 0], W: [1, 0] }, r1 = x => Math.round(x * 10) / 10; let n = 0, lado = 0, alto = 100, come = 100, bes = 0, todas = 0, cama = 0, r3 = 0, atras = 0;
      for (const b of [...G.S.buildings.values()].sort((a, c) => a.id - c.id)) {
        if (!b.built || !b.ip || !['hut', 'house', 'sobrado'].includes(b.ip.t)) continue; const p = In.plan(b); if (!p || !p.ok || !p.entrance) continue; const Q = p.quadro, e = p.entrance, d = DENTRO[p.side || b.ip.s], lv = p.entryLv || 0, nm = `${b.ip.c} ${b.type}#${b.id}`; todas++;
        // (what one meets first, straight in from the door: a hand and a half to each side of its middle)
        const k = d[0] ? 0 : 1, linha = p.items.filter(i => i.lv === lv && !i.noite && !(i.y > 0.5) && Math.min(i.r[3 - k], (k ? e.x : e.z) + 0.3) - Math.max(i.r[1 - k], (k ? e.x : e.z) - 0.3) > 0.02).map(i => [d[k] > 0 ? i.r[k] - (k ? e.z : e.x) : (k ? e.z : e.x) - i.r[k + 2], i]).filter(q => q[0] > -0.3).sort((a, c) => a[0] - c[0]), um = linha.length ? linha[0][1] : null;
        if (um && um.places) { cama++; if (Q && um.id === Q.heroi) bes++; else if (Q) out.push(`${nm}: a primeira coisa na linha da porta é uma cama (${um.kind})`); } if (!Q || b.ip.ab) continue; n++; // (a house its family left has not its things: they took them)
        const C = O.olho(p), y0 = p.levels.find(l => l.lv === Q.lv).y, acha = id => p.items.find(i => i.id === id), meio = i => [(i.r[0] + i.r[2]) / 2, y0 + (i.y || 0) + i.h / 2, (i.r[1] + i.r[3]) / 2];
        const tela = (P, graus) => { const v = P.map((x, q) => x - C.E[q]), dot = a => v[0] * a[0] + v[1] * a[1] + v[2] * a[2], z = dot(C.f), th = Math.tan(graus * Math.PI / 360); return [dot(C.r) / z / (th * C.asp), dot(C.u) / z / th]; };
        const h = acha(Q.heroi), s = acha(Q.sinal), m = acha(Q.postos.mesa || Q.postos.banco); const x = Math.abs(tela(meio(h), 58)[0]);
        // (but the Roman hut with a loft: no fire burns under one, and its stove and its altar are on the wall beside — R3 of the contract, §2.2 —: in the frame, then)
        const R3 = b.ip.c === 'romano' && Q.subida === 'jirau'; if (R3) r3++; else lado = Math.max(lado, x); if (x > (R3 ? 0.9 : 1 / 3)) out.push(`${nm}: a peça do povo a ${r1(150 * x)} em 100 do meio do quadro`);
        if (!s) out.push(`${nm}: sem o sinal`); else { const c = meio(s), a = 50 * (tela([c[0], c[1] + s.h / 2, c[2]], 68)[1] - tela([c[0], c[1] - s.h / 2, c[2]], 68)[1]); alto = Math.min(alto, a); if (a < 6) out.push(`${nm}: o sinal com ${r1(a)} em 100 da altura`); }
        if (!m) { if (!(Q.falta || []).includes('mesa')) out.push(`${nm}: não se vê onde comem`); } else {
          // (the plan's part: with nobody before it and the street door's leaf out of the way, that move; how many those two hide from who has just stopped there is said)
          const q = Object.assign({}, p, { quadro: Object.assign({}, Q, { parede: m.id }) }), v = O.ve(q, { W: 112, H: 63, corpo: 0, folha: 0 }).parede; come = Math.min(come, v); if (v < 40) out.push(`${nm}: do lugar de comer (${m.kind}) veem-se ${r1(v)} em 100`); if (!(O.ve(q, { W: 112, H: 63 }).parede > 0)) atras++; }
      }
      diz('r3 o olhar, pela planta: a B2', out.length || n < 3 ? 'FALHOU' : 'PASSOU', `${n} casas de ${MUNDO} que a conta da porta compõe: a peça do povo a ${r1(150 * lado)} em 100 do meio do quadro, no pior (o terço: 50); em ${r3} cabanas romanas de jirau, na parede do lado, como o livro a põe; o sinal com ${r1(alto)} em 100 da altura ou mais; de onde se come vê-se ao menos ${r1(come)}, e em ${atras} só quando quem entra dá um passo; uma cama é a primeira coisa na linha da porta em ${cama} de ${todas}: ${bes} a cama-altar do Nilo, ${cama - bes} em casas que guardam a planta${out.length ? ' · ' + out.slice(0, 5).join(' / ') + ` (${out.length})` : ''}`);
      diz('r3', 'VAZIA', 'B4 — os raios do olho de verdade (C3.last), com o corpo no quadro, a 58° e a 68°');
    },
    r4: 'B1 e B6 — as seis horas do §4: a mesa nua fora da ceia, a esteira da criança aberta antes da dos pais',
    r5: 'B6 — os pregos: quem sai leva a ferramenta, quem volta a pendura; a mesma coisa nunca em dois lugares',
    // (the cases of the B1 — what a house knows — and of the B2 — the plans — are their own proofs', the parts that take a minute; the B7's still to write)
    r6() { const f = require('./casa-sabe.js').roda(G, (process.env.CASOS || 's3,s5,s9').split(',')); diz('r6 os casos ruins: a B1 (qa/casa-sabe.js)', f.length ? 'FALHOU' : 'PASSOU', f.length ? f.join(', ') : 'o lote, os riscos, o save na ceia e na noite, a planta de antes, a morte à mesa, a casa que cai, doze, ninguém, a cabana, o órfão, duas famílias'); 
      // (the B2's: the tight rooms, the hut of 2.20 m the engine refuses and says why, and the night in the homes it lays out — a program of its own, with its own world)
      const c = require('child_process').spawnSync(process.execPath, [path.join(__dirname, 'casas-povo.js')], { env: Object.assign({}, process.env, { ONLY: 'h3,h7' }), encoding: 'utf8' }), l = (c.stdout || '').split('\n').filter(q => /^(PASSOU|FALHOU) \| casas-povo/.test(q)); diz('r6 os casos ruins: a B2 (qa/casas-povo.js)', c.status === 0 && l.length === 2 ? 'PASSOU' : 'FALHOU', l.map(q => q.split(' | ').slice(1).join(': ')).join(' · ') || (c.stderr || 'nada disse').slice(-300));
      diz('r6', 'VAZIA', 'B7 — o deus que leva a comida à mesa, o corpo que leva a ferramenta na bolsa'); },
    r7: 'B7 — o mundo igual com e sem quem olhe',
    r8: 'B4 e B6 — a rua mais rica e a mais pobre, e as cidades com e sem olaria e tear (o palco: qa/visual/palco-casas.js, SEM=1)',
  };
  let vazias = 0; for (const k in PARTES) { if (!want(k)) continue; if (typeof PARTES[k] === 'function') PARTES[k](); else { vazias++; diz(k, 'VAZIA', PARTES[k]); } } void vazias; fim();
}

async function dez() {
  const OUT = path.resolve(process.argv[3] || '.'); fs.mkdirSync(OUT, { recursive: true }); const ROOT = path.resolve(process.env.JOGO || path.join(__dirname, '..')), MUNDO = process.env.MUNDO || 'metropole', N = +process.env.N || 10; const POVOS = (process.env.POVOS || 'romano,grego,egipcio,asteca,nordico').split(',');
  const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'); const browser = await chromium.launch({ args: ['--js-flags=--max-old-space-size=8192', '--enable-unsafe-swiftshader'] }); const page = await browser.newPage({ viewport: { width: 320, height: 180 } }); page.setDefaultTimeout(0);
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => { const t = m.text(); if ((m.type() === 'warning' || m.type() === 'error') && !/ERR_FAILED|fonts|GL Driver|GroupMarker|software WebGL/.test(t)) errs.push('console: ' + t.slice(0, 400)); });
  await page.addInitScript(() => { window.requestAnimationFrame = () => 0; try { localStorage.clear(); } catch (e) { } }); await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  page.setDefaultTimeout(+process.env.ESPERA || 600000); await page.goto('file://' + path.join(ROOT, 'index.html')); await page.waitForFunction(() => window.G && G.Ground3D && (!G.Ground3D.texReady || G.Ground3D.texReady()) && (!G.Movel3D || !G.Movel3D.wantAll || G.Movel3D.wantAll()), null, { polling: 300 });
  await page.addScriptTag({ path: path.join(ROOT, 'worlds', MUNDO + '.js') }); await page.addScriptTag({ content: 'var module = {};' }); await page.addScriptTag({ path: path.join(__dirname, 'casa-prova.js') }); await page.evaluate(() => { window.__prova = module.exports; });
  const ruas = await page.evaluate(o => {
    G.Realm.setQuality(o.Q); G.Save.apply(JSON.parse(G.Ready.data[o.MUNDO])); G.Main.mode = 'game'; document.querySelector('#menu').classList.add('hidden'); G.UI.showHUD(true); G.UI.setSpeed(1); if (G.Audio) G.Audio.mute = true; const S = G.S;
    const R = window.__prova(G).ruas({ n: o.N, povos: o.POVOS }).filter(r => !r.poucas); const body = [...S.villagers.values()].filter(v => v.age >= 18 && v.age < 55 && !v.aboard && !v.jail && !v.captive && !v.inside && G.Possess.can(v).ok).sort((a, c) => a.id - c.id)[0]; if (!body) return null; window.__body = body.id;
    const P = G.Post3D, was = P && P.render; if (P) P.render = () => true; G.Modes.enter(body); for (let k = 0; k < 400 && G.Modes.state !== 'INC'; k++) G.Main.frameFor(33); if (P) P.render = was; G.Modes.menu(true); G.Cam3D.OPT.follow = false; G.Cam3D.cutBoxes = () => []; G.Cam3D.keepBoxes = () => [];
    // (nobody in the picture, nor the body that holds the inside open: the house alone — in the drawing's eyes only)
    const up = G.People3D.update; G.People3D.update = function (r, f) { const av = G.People3D.avatar, back = []; G.People3D.avatar = null; for (const v of S.villagers.values()) if (!v.held) { back.push(v); v.held = 1; } try { return up.call(this, r, f); } finally { for (const v of back) v.held = null; G.People3D.avatar = av; } };
    return R; }, { Q: process.env.Q || 'media', MUNDO, N, POVOS });
  if (!ruas || !ruas.length) { diz('r2 dez portas', 'FALHOU', 'nenhuma rua de dez casas'); await browser.close(); fim(); return; }
  const foto = id => page.evaluate(o => {
    const S = G.S, Sp = G.Space, In = G.Interiors, TL = Sp.TILE, b = S.buildings.get(o.id), p = Sp.planNow(b); if (!p || !p.ok || !p.entrance) return { err: 'sem planta' }; const e = p.entrance, lv = e.lv || 0, n = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[p.side || b.ip.s], v = S.villagers.get(window.__body);
    // (the eye: on the sill, a palm in from the wall's face, at the height of who stands there)
    const olho = [e.x - n[0] * 0.12, e.z - n[1] * 0.12]; let at = null, bd = 1e9; const l = p.levels.find(q => q.lv === lv); for (const m of p.rooms) if (m.lv === lv) for (let z = m.r[1] + 0.3; z < m.r[3] - 0.2; z += 0.2) for (let x = m.r[0] + 0.3; x < m.r[2] - 0.2; x += 0.2) { if (In.cell(b, lv, x, z) !== In.CELL.FLOOR) continue; const d = Math.hypot(x - olho[0], z - olho[1]); if (d < bd) { bd = d; at = [x, z]; } } if (!at) return { err: 'sem chão' };
    G.inSim++; try { v.sleeping = false; v.inside = b.id; v.x = b.x + at[0] / TL; v.y = b.y + at[1] / TL; v.tx = v.x; v.ty = v.y; v.path = null; v.moving = false; } finally { G.inSim--; } G.Avatar.attach(v, 0); G.Cam3D.attach(G.Avatar.pos(), 0); S.time = o.hora / 24; if (G.Atmos.flush) G.Atmos.flush();
    const R3 = G.Realm, LZ = G.Luz3D, b0 = LZ ? LZ.BUDGET : 0, P = G.Post3D, was = P && P.render; if (LZ) LZ.BUDGET = 400; if (P) P.render = () => true; let k = 0; const pronto = () => { const q = LZ && LZ.state ? LZ.state(b.id) : null; return G.Build3D.isOpen(b.id) && (!LZ || !!(q && q.sig && !q.jsig)); };
    // (the street door open, as it is while somebody stands on its sill: nobody is there but the eye, and the leaf shut a hand before it was
    // the whole picture — T-2723)
    const ds = In.doorState; In.doorState = (c, i, ...r) => (c && c.id === b.id && i === e.door ? { state: 'aberta', by: 'prova' } : ds(c, i, ...r));
    try {
    try { while (k < o.quadros && (k < 24 || !pronto())) { R3.folga = 12; G.Main.frameFor(33); k++; } } finally { if (LZ) LZ.BUDGET = b0; if (P) P.render = was; }
    const cam = R3.camera(), Y = Sp.plinth(b).y0 + (l ? l.y : 0), X = b.x * TL + olho[0], Z = b.y * TL + olho[1]; const olha = () => { cam.position.set(X, Y + 1.6, Z); cam.lookAt(X - n[0] * 3, Y + 1.15, Z - n[1] * 3); cam.fov = 58; cam.updateProjectionMatrix(); cam.updateMatrixWorld(true); }; const F = G.Avatar.pos(), foco = { X: F.X, Y: F.Y, Z: F.Z };
    if (P) P.render = () => true; try { for (let j = 0; j < 2; j++) { olha(); R3.frame(0.033, foco, 12); } } finally { if (P) P.render = was; } olha(); R3.frame(0.001, foco, 0);
    const c = document.createElement('canvas'); c.width = o.w; c.height = o.h; const x = c.getContext('2d'); x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; const tela = R3.canvas(); x.drawImage(tela, 0, 0, o.w, o.h); const d = x.getImageData(0, 0, o.w, o.h).data, px = []; for (let i = 0; i < d.length; i += 4) px.push(d[i], d[i + 1], d[i + 2]);
    return { px, png: tela.toDataURL('image/jpeg', 0.9), tipo: b.type, k, pronto: pronto() };
    } finally { In.doorState = ds; }
  }, { id, hora: +process.env.HORA || 10.5, quadros: +process.env.QUADROS || 70, w: PW, h: PH });
  const F = []; for (const r of ruas) { r.nome = `${r.povo} ${r.rica ? 'rica' : 'pobre'}`; r.fotos = []; for (const id of r.casas) { const t = Date.now(), f = await foto(id); if (f.err) { console.log(`${r.nome} #${id}: ${f.err}`); continue; } f.id = id; r.fotos.push(f); F.push([r, f]); console.log(`${r.nome} ${f.tipo}#${id} ${f.k} quadros${f.pronto ? '' : ' (a luz por acabar)'} ${Math.round((Date.now() - t) / 1000)} s`); }
    // (the sheet of the ten doors)
    const png = await page.evaluate(async L => { const w = 320, h = 180, c = document.createElement('canvas'); c.width = 5 * (w + 6) + 6; c.height = Math.ceil(L.length / 5) * (h + 6) + 6; const x = c.getContext('2d'); x.fillStyle = '#181410'; x.fillRect(0, 0, c.width, c.height); for (let k = 0; k < L.length; k++) { const i = new Image(); i.src = L[k]; await i.decode(); x.drawImage(i, 6 + (k % 5) * (w + 6), 6 + Math.floor(k / 5) * (h + 6), w, h); } return c.toDataURL('image/png'); }, r.fotos.map(f => f.png)); fs.writeFileSync(path.join(OUT, `dez-${r.povo}-${r.rica ? 'rica' : 'pobre'}.png`), Buffer.from(png.split(',')[1], 'base64')); }
  const cor = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 3) if (Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])) > TOL) n++; return 300 * n / a.length; }; const Y = (a, i) => 0.299 * a[i] + 0.587 * a[i + 1] + 0.114 * a[i + 2], cinza = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 3) if (Math.abs(Y(a, i) - Y(b, i)) > TOL) n++; return 300 * n / a.length; };
  const med = l => (l.length ? l.reduce((a, b) => a + b, 0) / l.length : 0), r1 = x => Math.round(x * 10) / 10, conta = { ruas: {}, povos: {} }, baixo = [];
  for (const r of ruas) { const l = []; for (let i = 0; i < r.fotos.length; i++) for (let j = i + 1; j < r.fotos.length; j++) l.push(cor(r.fotos[i].px, r.fotos[j].px)); const m = r1(med(l)); conta.ruas[r.nome] = { media: m, menor: r1(Math.min(...l)), gemeas: l.filter(q => q < 5).length, pares: l.length }; if (m < ALVO.mesmo) baixo.push(`${r.nome} ${m}`); }
  const de = p => F.filter(([r]) => r.povo === p).map(q => q[1]), PV = [...new Set(ruas.map(r => r.povo))]; for (let i = 0; i < PV.length; i++) for (let j = i + 1; j < PV.length; j++) { const l = []; for (const a of de(PV[i])) for (const b of de(PV[j])) l.push(cinza(a.px, b.px)); const m = r1(med(l)); conta.povos[PV[i] + '-' + PV[j]] = m; if (m < ALVO.outro) baixo.push(`${PV[i]}-${PV[j]} ${m}`); }
  // whose door is it? the nearest of all the others by the lines alone: the grey, evened out of its light by what is around each point; a door on
  // the other side has the house in a mirror (P.quadro), so the better of the two ways counts
  const linhas = px => { const g = [], out = []; for (let i = 0; i < px.length; i += 3) g.push(Y(px, i)); const em = (v, m) => Math.min(m - 1, Math.max(0, v)); for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) { let q = 0; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) q += g[em(y + j, PH) * PW + em(x + i, PW)]; out.push(Math.log((g[y * PW + x] + 6) / (q / 25 + 6))); } const m = med(out), k = Math.sqrt(out.reduce((a, v) => a + (v - m) * (v - m), 0)) || 1; return out.map(v => (v - m) / k); };
  const igual = (a, b) => { let q = 0, e = 0; for (let y = 0; y < PH; y++) for (let x = 0; x < PW; x++) { q += a[y * PW + x] * b[y * PW + x]; e += a[y * PW + x] * b[y * PW + PW - 1 - x]; } return Math.max(q, e); };
  const T = F.map(([r, f]) => ({ povo: r.povo, l: linhas(f.px) })), acha = {}; for (const a of T) { let quem = null, d = -9; for (const b of T) if (b !== a) { const v = igual(a.l, b.l); if (v > d) { d = v; quem = b.povo; } } const c = acha[a.povo] = acha[a.povo] || [0, 0]; c[1]++; if (quem === a.povo) c[0]++; }
  conta.dono = { em100: T.length ? Math.round(100 * Object.values(acha).reduce((q, c) => q + c[0], 0) / T.length) : 0, povos: acha }; if (PV.length > 1 && conta.dono.em100 < ALVO.dono) baixo.push(`de quem é a porta ${conta.dono.em100}`);
  const me = await page.evaluate(() => JSON.stringify(G.modErr || {})); await browser.close(); if (me !== '{}') errs.push('erros de módulo: ' + me);
  fs.writeFileSync(path.join(OUT, 'dez.json'), JSON.stringify({ mundo: MUNDO, hora: +process.env.HORA || 10.5, alvo: ALVO, tolerancia: TOL, conta, casas: ruas.map(r => [r.nome, r.casas]) }, null, 1));
  for (const k in conta.ruas) console.log(`  ${k}: ${conta.ruas[k].media} em cada 100 (o par mais igual ${conta.ruas[k].menor}; ${conta.ruas[k].gemeas} de ${conta.ruas[k].pares} pares gêmeos)`); console.log('  entre povos, em cinza: ' + Object.entries(conta.povos).map(([k, m]) => `${k} ${m}`).join(', ')); console.log(`  de quem é a porta, só pelas linhas: ${conta.dono.em100} em cada 100 (${Object.entries(acha).map(([k, c]) => `${k} ${c[0]} de ${c[1]}`).join(', ')})`);
  if (errs.length) diz('r2 dez portas', 'FALHOU', errs.slice(0, 4).join(' / ')); else diz('r2 dez portas', baixo.length ? (process.env.MEDE ? 'MEDIDO' : 'FALHOU') : 'PASSOU', baixo.length ? 'abaixo do alvo: ' + baixo.join(', ') : `as ${ruas.length} ruas ≥ ${ALVO.mesmo}, os povos ≥ ${ALVO.outro}, o dono da porta ≥ ${ALVO.dono}`); fim();
}
