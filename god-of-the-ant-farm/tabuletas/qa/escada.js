// a escada dos adversários e o nó: node qa/escada.js [partidas = 200]   — a força 2 no meio de verdade; quase ninguém foge do nó; a gentileza dos primeiros cai aos poucos
const path = require('path'); for (const f of ['base', 'cartas-dados', 'regra-tabelas', 'regra', 'ia', 'colecao', 'jornada']) require(path.join(__dirname, '..', 'js', f + '.js'));
const T = globalThis.T, R = T.Regra, IA = T.IA, N = +(process.argv[2] || 200), P = T.Jornada.ORDEM; let mau = 0;
const caixa = p => T.Colecao.primeira(p), JE = { ousado: .5, avaro: .4, blefe: .4, paciente: .5 };
function joga(sem, q, no) {
  const a = P[sem % 6], b = P[(sem * 5 + 1) % 6]; const s = R.nova({ semente: sem * 7 + 3, lados: [{ povo: a, baralho: caixa(a) }, { povo: b, baralho: caixa(b) }], casa: null, opcoes: { semDobra: no ? 0 : 1 } }); R.comeca(s); const ac = new T.Acaso(sem), o = q.map(x => Object.assign({ acaso: ac }, x)); let pediu = 0;
  while (s.fase !== 'fim') {
    for (const i of [0, 1]) { const m = IA.antes(R.vista(s, i), o[i]); if (m && R.podeMilagre(s, i, m.alvo || undefined) === true) R.milagre(s, i, m.alvo || undefined); }
    if (no) for (const i of [0, 1]) if (R.podeDobrar(s, i) === true && IA.dobra(R.vista(s, i), o[i])) { R.dobra(s, i); pediu++; R.responde(s, 1 - i, IA.aceita(R.vista(s, 1 - i), o[1 - i])); if (s.fase === 'fim') return { w: s.fim.vence, por: s.fim.por, pediu }; }
    let v; while ((v = R.vez(s)).length) R.escolhe(s, v[0], IA.escolhe(R.vista(s, v[0]), o[v[0]])); R.revela(s);
  } return { w: s.fim.vence, por: s.fim.por, pediu };
}
const duelo = (x, y) => { let v = 0; for (let k = 0; k < N; k++) { const t = k & 1, r = joga(k >> 1, t ? [y, x] : [x, y]); if (r.w === (t ? 1 : 0)) v++; } return v / N; };
const f = n => ({ forca: n, jeito: JE }), pc = x => (100 * x).toFixed(1) + '%';
const u = { '1 x 2': duelo(f(1), f(2)), '2 x 3': duelo(f(2), f(3)), '1 x 3': duelo(f(1), f(3)) }; for (const k in u) console.log('força ' + k + ': o mais fraco vence ' + pc(u[k]));
let rec = 0, ped = 0; for (let k = 0; k < N; k++) { const r = joga(9000 + k, [f(2), f(2)], 1); if (r.pediu) ped++; if (r.por === 'recusa') rec++; } console.log('com o nó: puxado em ' + pc(ped / N) + ' das partidas; acabam em fuga ' + pc(rec / N)); if (rec / N > .08) { mau++; console.log('NÃO: foge-se demais'); }
for (const n of [0, 2, 4, 6, 8, 10]) { const g = { contas: { vitorias: n }, jornada: { perdeu: {} } }, b = T.Jornada.brando(g, 'x'); console.log('com ' + n + ' vitórias, o rival distraído ' + pc(b) + ': quem joga bem (força 2) vence ' + pc(duelo(f(2), { forca: 1, jeito: Object.assign({ brando: b }, JE) }))); }
if (u['1 x 2'] > .44 || u['2 x 3'] > .46) { mau++; console.log('NÃO: a escada tem um degrau que não se sente'); } process.exit(mau ? 1 : 0);
