// indice: diz ao jogo que pinturas existem (arte/indice.js). Rode depois de juntar arte nova:  node oficina/indice.js
// A tabuleta sem pintura aparece com o selo do seu povo e não cai das arcas.
const fs = require('fs'), path = require('path'); const R = path.resolve(__dirname, '..');
const ls = d => { try { return fs.readdirSync(path.join(R, 'arte', d)); } catch (e) { return []; } }; const tem = f => fs.existsSync(path.join(R, 'arte', f));
const A = { cartas: {}, gente: {}, molduras: {}, versos: {}, medalhas: {} }; let kb = 0; const faltas = [];
for (const o of ['cartas', 'gente']) for (const p of ls(o)) { if (p === 'exemplo' || !fs.statSync(path.join(R, 'arte', o, p)).isDirectory()) continue;
  for (const f of ls(o + '/' + p)) { if (!f.endsWith('.webp')) continue; const k = f.slice(0, -5), b = o + '/' + p + '/' + k; if (!tem(b + '-r.jpg')) { faltas.push(b + '-r.jpg'); continue;
    } A[o][p + '.' + k] = tem(b + '-z.jpg') ? 2 : 1; } }
for (const o of ['molduras', 'versos', 'medalhas']) for (const f of ls(o)) if (f.endsWith('.webp') && tem(o + '/' + f.slice(0, -5) + '-r.jpg')) A[o][f.slice(0, -5)] = 1;
const anda = d => { for (const f of ls(d)) { const g = path.join(R, 'arte', d, f), s = fs.statSync(g); s.isDirectory() ? anda(d + '/' + f) : kb += s.size / 1024; } }; anda('');
A.mini = ls('mini').length > 6 ? 1 : 0; if (!A.mini) faltas.push('mini (rode oficina/minis.js)');
fs.writeFileSync(path.join(R, 'arte/indice.js'), "'use strict';\n// que pinturas existem (feito por oficina/indice.js; 2: com a altura, 1: sem)\n(window.T = window.T || {}).ARTE = " +
  JSON.stringify(A).replace(/\},"/g, '},\n  "') + ';\n');
console.log(Object.keys(A).filter(k => k !== 'mini').map(k => k + ' ' + Object.keys(A[k]).length).join(' · '), '·', (kb / 1024).toFixed(1), 'MB' + (faltas.length ? ' · faltam: ' + faltas.join(' ') : ''));
