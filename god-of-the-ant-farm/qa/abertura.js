// abertura: a abertura do jogo (js/abertura.js, D-1079) no que se prova sem navegador — em Node, no mundo da vitrine. (No navegador: qa/visual/abertura.js.)
//   n1  o dia: uma volta inteira em cerca de quarenta segundos, da primeira sala à última numa onda — nunca um salto, nunca as seis ao mesmo tempo —, e a
//       abertura começa de noite, com os fogos
//   n2  a fotografia e a vista ao vivo são a mesma: em nove telas, do celular em pé à tela muito larga, o trono, as chamas e a abóbada das seis salas caem no
//       mesmo lugar (a 0,2 % da altura) pela conta do corte (Ab.campo, js/capa.js) e pela câmera do jogo (Pa.daPorta) — com a aproximação do momento
//   n3  a passagem, a seco: atrás da fotografia de cada povo o corpo fica na sala certa, à hora dela, o olho parado onde ela foi tirada até ela largar; depois
//       o caminho até o trono e de volta para trás dos ombros, por onde se passa, sem salto nenhum; quem pediu menos movimento, logo atrás dos ombros; e uma arte
//       que não veio diz-se, em vez de mostrar a sala nua
//   n4  a visita não custa o mundo de ninguém (L-2319b): o que se grava sozinho não toma o lugar do mundo guardado, «Continuar» abre-o depois da visita, e só
//       quem manda salvar fica com o da vitrine; um mundo guardado estragado diz-se no menu (L-2319c)
//   n5  o menu por cima de um mundo: o pequeno mundo fica no lugar do deixado, o corpo larga-se, e nada dele é vivido nem desenhado
//   node qa/abertura.js        ONLY=n1,n3
'use strict';
const path = require('path'); const { G, M, THREE } = require(path.join(__dirname, 'visual', 'tres-node.js')).load({ extra: [], pacotes: false }); const Ab = G.Abertura, Pa = G.Passeio, C = G.CAPA;
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean), on = p => !ONLY.length || ONLY.includes(p); const bad = []; let n = 0; const ok = (c, m) => { n++; if (!c) bad.push(m); return c; };

if (on('n1')) {
  const L = Ab.LUZ, T = L.noite + L.manha + L.dia + L.tarde + L.fim, luz = (L, t) => { const T = L.noite + L.manha + L.dia + L.tarde + L.fim; t = ((t % T) + T) % T; if (t < L.noite) return 0; t -= L.noite; if (t < L.manha) return t / L.manha; t -= L.manha; if (t < L.dia) return 1; t -= L.dia; return t < L.tarde ? 1 - t / L.tarde : 0; };
  ok(T > 36 && T < 48, `n1: o dia inteiro leva ${T} s`); ok(L.manha >= 4 && L.tarde >= 4, `n1: a manhã em ${L.manha} s e a tarde em ${L.tarde} s: um salto`); let muda = 0, iguais = 0;
  for (let t = 0; t < T; t += 0.1) { const V = [0, 1, 2, 3, 4, 5].map(i => luz(L, t - i * Ab.PASSO + T)); muda = Math.max(muda, V.filter(v => v > 0.02 && v < 0.98).length); if (V.every(v => v > 0.02 && v < 0.98)) iguais++; }
  ok(muda >= 2 && muda <= 4 && !iguais, `n1: ${muda} salas a mudar ao mesmo tempo`); ok([0, 1, 2, 3, 4, 5].every(i => luz(L, Math.max(0, -i * Ab.PASSO)) === 0), 'n1: não começa de noite'); const L1 = Ab.LUZ1, T1 = L1.noite + L1.manha + L1.dia + L1.tarde + L1.fim; ok(T1 > 20 && L1.manha >= 4 && L1.tarde >= 4, `n1: uma sala por vez, o dia em ${T1} s`);
  console.log(`n1: ${T} s o dia, ${muda} salas de seis a mudar ao mesmo tempo, a manhã chega à última ${(5 * Ab.PASSO).toFixed(1)} s depois da primeira`);
}
if (on('n2') || on('n3') || on('n4') || on('n5')) M.pronto('vitrine');
const PALACIO = {}; if (Pa) for (const b of Pa.sedes ? (G.S && G.S.buildings ? Pa.sedes() : []) : []) PALACIO[Pa.povo(b)] = PALACIO[Pa.povo(b)] || b;

if (on('n2')) { let pior = 0, onde = '';
  const TELAS = [[1920, 1080], [1600, 900], [2560, 1080], [3440, 1440], [1280, 1024], [820, 1180], [390, 844], [360, 740], [844, 390]];
  for (const p in C.povos) { const b = PALACIO[p]; if (!ok(b, `n2: a vitrine não tem o palácio ${p}`)) continue; const q = Pa.daPorta(b); ok(q.f === 74 && Math.abs(q.e[1] - q.s.o[1] - 1.65) < 1e-6, `n2: o olho à porta do ${p} não é o das fotografias`);
    // (what is looked for: the throne's feet and its height, a brazier on each side, the vault over the throne: in the photograph by a camera of its own — 16:9 —, on the screen by the cut)
    const P = [q.t, [q.t[0], q.t[1] + 1.9, q.t[2]], [q.t[0], q.s.H * 0.8, -q.s.D / 2], [-3.6, 1.3, -0.1], [3.6, 1.3, -0.1]].map(a => new THREE.Vector3(...q.w(...a)));
    const olha = (f, a) => { const c = new THREE.PerspectiveCamera(f, a, 0.08, 500); c.position.set(...q.e); c.lookAt(...q.a); c.updateMatrixWorld(true); c.updateProjectionMatrix(); return v => { const u = v.clone().project(c); return [(u.x + 1) / 2, (1 - u.y) / 2]; }; }, foto = olha(74, 16 / 9);
    ok(Math.hypot(foto(P[0])[0] - C.povos[p].trono[0], foto(P[0])[1] - C.povos[p].trono[1]) < 0.002, `n2: o js/capa.js põe o trono do ${p} em ${C.povos[p].trono}, e a sala em ${foto(P[0]).map(x => x.toFixed(4))}`);
    for (const [W, H] of TELAS) for (const s of [1, 1.02, Ab.ENTRA]) { const h = Math.max(H, W / (16 / 9)), vivo = olha(Ab.campo(W, H, 16 / 9, s), W / H);
      for (const v of P) { const a = foto(v), x = W / 2 + (a[0] - 0.5) * h * 16 / 9 * s, y = H / 2 + (a[1] - 0.5) * h * s, c = vivo(v), d = Math.hypot(c[0] * W - x, c[1] * H - y) / H; if (d > pior) { pior = d; onde = `${p} ${W}×${H}`; } }
      // (the tall cut, on a screen as tall as it is or taller: its middle is the photograph's, and its height the same)
      if (W / H <= 9 / 16) ok(Math.abs(Ab.campo(W, H, 9 / 16, s) - Ab.campo(W, H, 16 / 9, s)) < 1e-9, `n2: a alta e a larga não têm o mesmo campo em ${W}×${H}`); } }
  ok(pior < 0.002, `n2: a fotografia e a vista ao vivo afastam-se ${(pior * 100).toFixed(2)} % da altura (${onde})`); console.log(`n2: seis salas, nove telas: ${(pior * 100).toFixed(4)} % da altura no pior ponto (${onde || '—'})`);
}

// (the 3D put on: a picture that is not there — no renderer —, its eye a real one; the dark of the body's screen told at once)
const FINGE = () => { window.WebGL2RenderingContext = function () { }; const R3 = G.Realm, cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 2000); Object.assign(R3, { ready: () => true, start() { }, stop() { }, canvas: () => global.document.createElement('canvas'), camera: () => cam, setOpacity() { }, setDepth() { }, frame() { }, renderer: () => null }); G.Input3D.init = () => { }; G.IncUI.fade = (a, b, d, f) => { if (f) fila.push(f); }; return cam; }; const fila = [];
if (on('n3')) { const cam = FINGE(), M3 = G.Modes, C3 = G.Cam3D; const quadro = (dt = 1 / 30) => { const F = fila.splice(0); for (const f of F) f(); M3.frame(dt); }; const N = G.Nobre3D, est = N.estado; let relogio = performance.now(); const p0 = performance.now; performance.now = () => relogio; const medidas = [];
  for (const p in C.povos) for (const caso of ['noite', 'dia', 'quieto', 'nua']) { const b = PALACIO[p], q = Pa.daPorta(b), hora = C.povos[p][caso === 'dia' ? 'dia' : 'noite']; let pronta = 0, falhou = 0; if (M3.state !== 'GOD') M3.larga(); Pa.fim(); if (G.S.avatar) G.Possess.release('deus'); N.estado = () => (caso === 'nua' ? 'falhou' : 'pronta');
    const foi = Pa.entra({ povo: p, hora, quieto: caso === 'quieto', dedos: false, lente: () => 70, pronto: () => { pronta++; return 1.2; }, falhou: () => { falhou++; } }); if (!ok(foi && M3.state === 'INC', `n3 ${p} ${caso}: a passagem não começou (${M3.state})`)) continue;
    const v = G.Possess.body(); ok(v && v.inside === b.id && G.Interiors.roomAt ? true : !!v, `n3 ${p} ${caso}: ninguém na sala`); const at = Pa.ponto(b, 'trono'); ok(v && v.inside === b.id && Math.hypot(v.x - b.x - at.x / 4, v.y - b.y - at.z / 4) < 0.2, `n3 ${p} ${caso}: o corpo não está diante do trono`); ok(Math.abs(G.S.time * 24 - hora) < 0.05, `n3 ${p} ${caso}: são ${(G.S.time * 24).toFixed(2)} h, a fotografia é das ${hora}`);
    let k = 0; const passo = () => { relogio += 33; quadro(); k++; }; while (!pronta && !falhou && k < 3000) passo();
    if (caso === 'nua') { ok(falhou === 1 && !pronta, `n3 ${p}: a arte que não veio não é dita (${k} quadros)`); continue; } if (!ok(pronta === 1 && !falhou, `n3 ${p} ${caso}: a sala não ficou pronta em ${k} quadros`)) continue;
    const d0 = Math.hypot(cam.position.x - q.e[0], cam.position.y - q.e[1], cam.position.z - q.e[2]);
    if (caso === 'quieto') { while (Pa.filmando() && k < 3400) passo(); ok(d0 > 0.3 && !Pa.filmando(), `n3 ${p}: com menos movimento o olho não está atrás dos ombros`); continue; }
    ok(d0 < 0.001 && Math.abs(cam.fov - 70) < 0.001, `n3 ${p} ${caso}: ao largar a fotografia o olho está a ${d0.toFixed(3)} m de onde ela foi tirada, campo ${cam.fov.toFixed(2)}`);
    // (the way: nowhere through a thing or a wall, never more than an eye can follow, its end the game's own eye — which indoors stands behind the wall at the
    // body's back, and cuts it: the last second, from the one to the other, is that eye's)
    let toca = 0, vel = 0, gira = 0, perto = 99, l = cam.position.clone(), o = cam.getWorldDirection(l.clone()), k0 = k; const T = q.w(...q.t);
    while (Pa.filmando() && k < 3600) { passo(); const c = cam.position, d = cam.getWorldDirection(c.clone()); const F = Pa.filmando(); if (F && F.volta < 0 && C3.solidAll(c.x, c.y, c.z)) toca++; vel = Math.max(vel, c.distanceTo(l) * 30.3); gira = Math.max(gira, d.angleTo(o) * 30.3 * 180 / Math.PI); perto = Math.min(perto, Math.hypot(c.x - T[0], c.z - T[2])); l = c.clone(); o = d; }
    const s = (k - k0) * 0.033; for (let i = 0; i < 3; i++) { passo(); vel = Math.max(vel, cam.position.distanceTo(l) * 30.3); l = cam.position.clone(); } const B = G.Avatar.pos(), fim = Math.hypot(cam.position.x - B.X, cam.position.z - B.Z);
    ok(!toca, `n3 ${p} ${caso}: o olho atravessa um sólido em ${toca} quadros`); ok(vel < 4 && gira < 75, `n3 ${p} ${caso}: o olho salta (${vel.toFixed(1)} m/s, ${gira.toFixed(0)}°/s)`); ok(perto < 3.2, `n3 ${p} ${caso}: não chega ao trono (${perto.toFixed(1)} m)`); ok(fim > 1.2 && fim < 6 && s > 6 && s < 14, `n3 ${p} ${caso}: acaba a ${fim.toFixed(1)} m do corpo, em ${s.toFixed(1)} s`); ok(!Pa.filmando() && G.Modes.olho === null, `n3 ${p} ${caso}: o olho não voltou ao corpo`); medidas.push(`${p} ${s.toFixed(1)} s, ${vel.toFixed(1)} m/s`); }
  N.estado = est; performance.now = p0; console.log('n3: ' + medidas.join(' · '));
}
if (on('n4')) { const Main = G.Main, Sv = G.Save; let dito = ''; const diz = Ab.diz; Ab.diz = t => { if (t) dito = t; }; const abre = k => { const o = JSON.parse(k); return Main.openSave(o, '', true); };
  const texto = G.Save.serialize(); // (the exhibition's)
  M.novo({ seed: 77, type: 'ilha', size: 64, tribes: 2 }); M.viver(3); Main.visita = false; ok(Sv.save(true), 'n4: o mundo de quem joga não se gravou'); const seu = G.S.seed, nota = Sv.info(); ok(nota, 'n4: sem a nota do mundo guardado');
  ok(abre(texto) === true && Main.visita === true && Main.mode === 'game', 'n4: a visita não abriu'); const v0 = G.S.seed; ok(v0 !== seu, 'n4: o mundo da visita é o mesmo'); ok(Sv.save(true) === false, 'n4: a visita gravou-se sozinha por cima do mundo guardado'); ok(JSON.stringify(Sv.info()) === JSON.stringify(nota), 'n4: a nota do mundo guardado mudou');
  Main.toMenu(); ok(Main.visita === false && Main.mode === 'menu', 'n4: no menu a visita continua'); Main.continueGame(); ok(G.S.seed === seu && Main.mode === 'game' && !Main.visita, `n4: «Continuar» abriu outro mundo (${G.S.seed}, o seu é ${seu})`);
  ok(abre(texto) && Sv.save(false) && Main.visita === false, 'n4: quem manda salvar na visita não fica com ela'); Main.toMenu(); Main.continueGame(); ok(G.S.seed === v0, 'n4: o mundo salvo na visita não é o que «Continuar» abre');
  Main.toMenu(); const G0 = Sv.read; Sv.read = cb => cb(null); Main.continueGame(); Sv.read = G0; ok(Main.mode === 'menu' && /parece danificado/.test(dito), `n4: um mundo estragado não se diz no menu (${Main.mode}, «${dito}»)`); Ab.diz = diz;
}
if (on('n5')) { FINGE(); const Main = G.Main, M3 = G.Modes; let vivos = 0, desenhos = 0; const u = G.Render.update, f = G.Render.frame; M.pronto('vitrine'); const p = Object.keys(C.povos)[0]; G.Nobre3D.estado = () => 'pronta'; Pa.entra({ povo: p, hora: 21.5, lente: () => 74, pronto: () => 1, falhou() { } }); ok(M3.state === 'INC', 'n5: sem corpo');
  const S0 = G.S, st = global.setTimeout; const T = []; global.setTimeout = (f, ms) => { T.push([ms, f]); return T.length; }; Main.toMenu(); global.setTimeout = st; ok(Main.mode === 'menu' && M3.state === 'GOD' && !Pa.filmando(), `n5: no menu o corpo não se largou (${M3.state})`); ok(G.S === S0, 'n5: o mundo pequeno fez-se antes de a abertura aparecer'); for (const [, f] of T.sort((a, b) => a[0] - b[0])) f(); ok(G.S && G.S !== S0 && Main.mode === 'menu' && G.S.villagers.size > 0, 'n5: o mundo pequeno não tomou o lugar do deixado');
  // (the opening before the eye: said by it — in Node there is no page —; and nothing of the world is lived nor drawn)
  const on0 = Ab.on; Ab.on = () => true; G.Render.update = () => { vivos++; }; G.Render.frame = () => { desenhos++; }; const c0 = G.S.clock; for (let i = 0; i < 20; i++) Main.frameFor(33); ok(!vivos && !desenhos && G.S.clock === c0, `n5: atrás da abertura o mundo vive (${vivos} passos, ${desenhos} desenhos)`); Ab.on = on0; G.Render.update = u; G.Render.frame = f; }
const e = M.erros(); if (!M.limpo()) bad.push('erros do jogo: ' + JSON.stringify(e.mod) + ' ' + e.console.slice(0, 4).join(' | '));
for (const m of bad.slice(0, 30)) console.log('  FALHOU ' + m); console.log(bad.length ? `FALHOU: ${bad.length} de ${n}` : `PASSOU: ${n} conferências`); process.exit(bad.length ? 1 : 0);
