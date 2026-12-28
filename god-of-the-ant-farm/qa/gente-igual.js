// gente-igual: o mundo é o mesmo com o corpo velho e com o corpo novo (a chave G.Gente3D.nova, D-1413) — «nada do mundo lê a aparência», e nada do que
// só se vê escreve nele nem lhe tira a sorte. Em Node, no molde do qa/det3.js: três vidas do mesmo mundo pronto, cada uma num processo seu —
//   A  sem ninguém a olhar, com a chave em 'velha'
//   B  a gente e os bichos desenhados a cada passo, a câmera a andar pela cidade, em 'velha'
//   C  o mesmo olhar em 'nova', e a chave a trocar a meio do segundo dia (o Escape do jogador) e a voltar
// e no fim de três dias o save das três igual byte a byte, com o mesmo acaso; e o save de C aberto de novo vive mais um dia igual ao de A.
//   node qa/gente-igual.js [WORLD=cidade] [DIAS=3]          (≈ 3 min com a máquina livre; um processo de cada vez)
//   ESTRAGA=1: na vida C, um olhar que escreve um campo numa pessoa — a prova tem de acusar (a prova da prova)
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'), crypto = require('crypto');
const DIAS = +(process.env.DIAS || 3), WORLD = process.env.WORLD || 'cidade';
if (process.argv[2] === '--vive') {
  const quem = process.argv[3], out = process.argv[4]; let cam = null, agora = 1000;
  Object.defineProperty(global, 'performance', { value: { now: () => agora }, configurable: true });
  let G, M, P3, THREE; if (quem === 'A') { M = require('./nodemundo.js'); M.load({ qa: false }); G = global.G; } else { const T = require('./visual/tres-node.js').load({ qa: false, camera: () => cam }); ({ G, M, THREE } = T); G.Realm.setQuality('alta'); P3 = G.People3D; cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 1600); }
  if (G.Gente3D) G.Gente3D.nova = quem === 'C' ? 'nova' : 'velha'; else if (quem === 'C') throw new Error('sem o G.Gente3D');
  const S = M.pronto(WORLD), HM = G.Space ? G.Space.HM : 1, TL = G.Space ? G.Space.TILE : 4; const s = [...S.settlements.values()].sort((a, b) => G.Village.pop(b.id) - G.Village.pop(a.id) || a.id - b.id)[0];
  const h = t => crypto.createHash('sha1').update(t).digest('hex'); const guarda = () => { const t = G.Save.serialize(); return { h: h(t), n: t.length, t }; };
  const conta = { quadros: 0, gente: 0, bichos: 0, niveis: [0, 0, 0, 0, 0], trocas: 0 }; const passos = Math.round(DIAS * G.DAY_LEN / 0.1);
  const olha = i => { agora += 33; const a = i * 0.004, x = s.cx + Math.cos(a) * 9, y = s.cy + Math.sin(a) * 9, Y = G.W.groundH(x, y) * HM; cam.position.set(x * TL, Y + 1.7, y * TL); cam.lookAt(s.cx * TL, Y + 1.2, s.cy * TL); cam.updateMatrixWorld(); if (G.Niveis) G.Niveis.quadro(); P3.update(1 / 10, { X: x * TL, Y, Z: y * TL });
    if (G.Niveis) { const L = []; for (const v of G.S.villagers.values()) if (!v.inside && !v.aboard) L.push([((v.x - x) ** 2 + (v.y - y) ** 2) * TL * TL, v]); L.sort((p, q) => p[0] - q[0]); if (quem === 'C' && G.Gente3D.nova === 'nova') G.Niveis.reparte(L.slice(0, 400)).forEach((n, k) => { conta.niveis[k] += n; }); }
    if (process.env.ESTRAGA && quem === 'C' && i === 900) [...G.S.villagers.values()][0].hunger += 1e-9;
    conta.quadros++; conta.gente += P3.count + P3.crowd; conta.bichos += P3.beasts; };
  for (let i = 0; i < passos; i++) { M.viver(0.1); if (quem !== 'A' && i % 2 === 0) olha(i);
    if (quem === 'C' && (i === Math.round(passos * 0.5) || i === Math.round(passos * 0.6))) { conta.trocas += G.Gente3D.muda(i < passos * 0.55 ? 'velha' : 'nova') ? 1 : 0; } }
  const fim = guarda(), rng = G.S.rng, dia = G.S.day, n = G.S.villagers.size; M.abrir(JSON.parse(fim.t)); for (let i = 0; i < Math.round(G.DAY_LEN / 0.1); i++) { M.viver(0.1); if (quem !== 'A' && i % 4 === 0) olha(i); } const mais = guarda();
  fs.writeFileSync(out, JSON.stringify({ fim: fim.h, n: fim.n, rng, dia, gente: n, mais: mais.h, rngMais: G.S.rng, conta, erros: M.erros() })); process.exit(0);
}
const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'gente-igual-')); let ruins = 0; const ok = (k, c, t) => { console.log(`${c ? 'ok    ' : 'FALHOU'} ${k} ${t}`); if (!c) ruins++; };
const R = {}; try { for (const q of ['A', 'B', 'C']) { const f = path.join(tmp, q + '.json'), r = cp.spawnSync(process.execPath, ['--max-old-space-size=6000', __filename, '--vive', q, f], { encoding: 'utf8', maxBuffer: 1 << 26 }); if (!fs.existsSync(f)) { console.log((r.stderr || r.stdout || '').slice(0, 1500)); process.exit(1); } R[q] = JSON.parse(fs.readFileSync(f, 'utf8')); } } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
const { A, B, C } = R; const m = c => `${c.quadros} quadros, ${(c.gente / c.quadros).toFixed(0)} pessoas e ${(c.bichos / c.quadros).toFixed(0)} bichos em cada`;
ok('i1', A.fim === B.fim && A.rng === B.rng, `${DIAS} dias em ${WORLD}, sem olhar e a olhar o corpo de hoje (${m(B.conta)}): o save ${A.fim === B.fim ? 'igual' : 'DIFERENTE'} byte a byte, ${A.n} letras; dia ${A.dia}, ${A.gente} pessoas, acaso ${A.rng}/${B.rng}`);
ok('i2', A.fim === C.fim && A.rng === C.rng && C.conta.trocas === 2 && C.conta.niveis[0] > 0 && C.conta.gente > 0, `a olhar com a chave nova, trocada duas vezes (${m(C.conta)}; nos níveis ${C.conta.niveis.map(n => (n / C.conta.quadros).toFixed(1)).join('/')}): o save ${A.fim === C.fim ? 'igual' : 'DIFERENTE'}, acaso ${C.rng}`);
ok('i3', A.mais === B.mais && A.mais === C.mais && A.rngMais === C.rngMais, `o save aberto de novo e mais um dia: ${A.mais === C.mais && A.mais === B.mais ? 'iguais os três' : 'DIFERENTES'}`);
ok('i4', [A, B, C].every(r => !Object.keys(r.erros.mod).length && !r.erros.console.length), `nenhum erro de módulo nem aviso ${JSON.stringify(C.erros).slice(0, 200)}`);
console.log(ruins ? `FALHOU | gente-igual | ${ruins}` : 'PASSOU | gente-igual'); process.exit(ruins ? 1 : 0);
