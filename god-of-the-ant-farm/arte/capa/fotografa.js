// fotografa: as doze fotografias da abertura do jogo (js/abertura.js, D-1079), todas outra vez — cada povo de dia e à noite, a sala do trono
// vista da porta —, e delas as figuras (capa/) e os seus dados (js/capa.js). Roda-se quando as salas do trono mudam:
//   node arte/capa/fotografa.js PASTA [grego romano …: só estes povos agora, os outros como estão na PASTA] [--falta: só as que a PASTA não tem]
//                                     [--so-corta: sem fotografar, com as doze que lá estão]
//     1. arte/capa/medidas.js   o palco (o mundo da vitrine, worlds/vitrine.js) e as medidas: a hora do sol de cada sala, o trono, as chamas
//     2. qa/visual/estudio.js   o estúdio aberto nesta árvore, as fotografias (3840×2160, sem gente, a câmera «porta»: 1,65 m, 74°; com a fachada, que
//                               no lugar vivo se vê pelas janelas), e fechado
//     3. arte/capa/corta.py     o corte: a larga e a alta, cada conjunto debaixo do seu peso
//   Fica na PASTA: <povo>-dia.png, <povo>-noite.png, fotos.json, relogio.json (o segundo do relógio dos fogos em que cada uma foi tirada: a sala viva
//   começa com as mesmas chamas, L-2319am) e folha.jpg — esta, para se olhar antes do commit do capa/ e do js/capa.js.
//   env: PYTHON (um Python com o Pillow e o NumPy; python3), LARGURA (3840), Q (alta), e as do estúdio (VAGAS, MEMORIA, PLAYWRIGHT). ≈ 2 GB de
//   memória; ≈ 15 min com a máquina livre. Uma fotografia a que ainda faltava coisa pede-se outra vez; à terceira, para e diz.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process'); const POVOS = ['grego', 'egipcio', 'romano', 'asteca', 'nordico', 'classico'], [, , PASTA0, ...RESTO] = process.argv;
const SO = RESTO.filter(a => !a.startsWith('--')), soCorta = RESTO.includes('--so-corta'), falta = RESTO.includes('--falta'); if (!PASTA0 || SO.some(p => !POVOS.includes(p))) { console.log('uso: node arte/capa/fotografa.js PASTA [grego romano …] [--falta] [--so-corta]'); process.exit(2); }
const PASTA = path.resolve(PASTA0), JOGO = path.join(__dirname, '..', '..'), EST = path.join(PASTA, 'estudio'), PALCO = path.join(PASTA, 'palco.json'), ESTUDIO = path.join(JOGO, 'qa', 'visual', 'estudio.js'), W = +(process.env.LARGURA || 3840), H = Math.round(W * 9 / 16);
const roda = (cmd, args, mudo) => { const r = cp.spawnSync(cmd, args, { cwd: JOGO, encoding: 'utf8', maxBuffer: 1 << 26, stdio: ['ignore', mudo ? 'pipe' : 'inherit', 'inherit'] }); if (mudo && r.stdout) process.stdout.write(r.stdout); return r; };
const para = m => { console.log('FALHOU: ' + m); process.exit(1); }, node = (f, ...a) => { if (roda(process.execPath, [f, ...a]).status) para(path.relative(JOGO, f)); };
fs.mkdirSync(PASTA, { recursive: true }); const tem = (p, n) => fs.existsSync(path.join(PASTA, `${p}-${n}.png`));
if (soCorta) { if (!fs.existsSync(path.join(PASTA, 'fotos.json'))) node(path.join(__dirname, 'medidas.js'), PASTA); } else {
  node(path.join(__dirname, 'medidas.js'), PASTA, '--palco=' + PALCO); const { povos } = JSON.parse(fs.readFileSync(path.join(PASTA, 'fotos.json'), 'utf8')); node(ESTUDIO, 'abre', EST, '--mundo', PALCO, '--jogo', JOGO, '--q', process.env.Q || 'alta'); const faltou = [], REL = path.join(PASTA, 'relogio.json'), rel = fs.existsSync(REL) ? JSON.parse(fs.readFileSync(REL, 'utf8')) : {};
  try {
    for (const p of SO.length ? SO : POVOS) for (const [nome, h] of [['dia', povos[p].dia], ['noite', povos[p].noite]]) { let feita = null; if (falta && tem(p, nome)) continue;
      for (let k = 0; k < 3 && !feita; k++) { const r = roda(process.execPath, [ESTUDIO, 'pede', EST, `povo=${p} sala=trono hora=${h} cams=porta w=${W} h=${H} gente=0 tag=abertura`], true), f = (/^foto (.+\.png) \(/m.exec(r.stdout) || [])[1]; if (!r.status && f && !/AINDA FALTAVA|sem sala nobre/.test(r.stdout)) { feita = f; const s = /os fogos aos ([\d.]+) s/.exec(r.stdout); if (s) rel[`${p}-${nome}`] = +s[1]; else delete rel[`${p}-${nome}`]; } }
      if (feita) { fs.copyFileSync(feita, path.join(PASTA, `${p}-${nome}.png`)); fs.writeFileSync(REL, JSON.stringify(rel, null, 1)); } else faltou.push(`${p}-${nome}`); }
  } finally { roda(process.execPath, [ESTUDIO, 'fecha', EST]); }
  if (faltou.length) para('estas fotografias não saíram inteiras: ' + faltou.join(', '));
}
{ const sem = POVOS.flatMap(p => ['dia', 'noite'].filter(n => !tem(p, n)).map(n => p + '-' + n)); if (sem.length) para(`faltam na PASTA: ${sem.join(', ')} (.png)`); }
if (roda(process.env.PYTHON || 'python3', [path.join(__dirname, 'corta.py'), PASTA, '--ver', path.join(PASTA, 'folha.jpg')]).status) para('o corte (PYTHON=… com o Pillow e o NumPy)');
console.log(`PRONTO: olhe ${path.join(PASTA, 'folha.jpg')}; depois, git add capa js/capa.js`);
