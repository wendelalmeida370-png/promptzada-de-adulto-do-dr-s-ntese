'use strict';
// juiz: the judge of the walk. It asks passo.js for a person's parts and measures them as a gait laboratory would, from the places and
// turns alone (never from the tables they were made from), beside what is known of real people: the numbers are a ruler here, nothing else.
//   node juiz.js                     the five, one line a measure: wanted | measured
//   node juiz.js curva jovem         that person's joints each 5 % of the stride
//   node juiz.js corpos              the bodies, as JSON (for boneco.py)
//   node juiz.js poses SAIDA < LISTA [{ "nome": …, "s": [metres, …], "nu": 0|1 }, …] → Float32 rows of passo's parts (for filme.py)
const P = require('./passo.js'), fs = require('fs'), G = Math.PI / 180, I = P.I, V3 = new Float64Array(3);
const pt = (O, i, x, y, z) => { P.mat.ponto(V3, 0, O, i * 7, O, i * 7 + 3, x, y, z); return [V3[0], V3[1], V3[2]]; };
const eixo = (O, i, x, y, z) => { const a = pt(O, i, x, y, z), o = i * 7; return [a[0] - O[o], a[1] - O[o + 1], a[2] - O[o + 2]]; };
const pitch = (O, i) => { const d = eixo(O, i, 0, -1, 0); return Math.atan2(-d[2], -d[1]) / G; }; // (of a bone that hangs: plus = its end goes back)
const giro = (O, i) => { const z = eixo(O, i, 0, 0, 1); return Math.atan2(z[0], z[2]) / G; }, cai = (O, i) => { const x = eixo(O, i, 1, 0, 0); return Math.asin(x[1]) / G; };
const inclina = (O, i) => { const y = eixo(O, i, 0, 1, 0); return Math.atan2(y[2], y[1]) / G; };

// The life of a walk: forty steps with it on. How unlike each other the steps are (as a deviation: their length in %, how high the toe comes in cm, how
// far the hand gets and the trunk leans in degrees), and how often the head looks aside. A hop is not counted among the steps.
function vive(nome) {
  const p = P.GENTE[nome], W = P.prepara(p, p.v), O = new Float64Array(P.TAM), c = W.c, N = 40, R = { passo: [], ponta: [], braco: [], tronco: [], topo: [], fundo: [], vao: [] }; W.nu = 0; let olha = 0, em = 0;
  const lp = p.carga && p.carga.lado === 1 ? 'D' : 'E', dp = v => { const m = v.reduce((a, b) => a + b, 0) / v.length; return [Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / v.length), m]; };
  for (let k = 2; k < N; k++) { const a = P.marca(W, k), b = P.marca(W, k + 1), l = k & 1 ? 'E' : 'D'; let alto, mao = -99, tr = 0, sobe = [], hy = []; const pulo = [-1, 0, 1].some(d => P.pula(W, k + d));
    for (let i = 0; i < 48; i++) { P.pose(W, a + (b - a) * i / 48, O); const y = pt(O, I['ponta' + l], 0, -c.hBola, c.ponta)[1]; sobe.push(y); hy.push(O[1] * 100); mao = Math.max(mao, -pitch(O, I['antebraco' + lp])); tr += inclina(O, I.peito) / 48; const g = Math.abs(giro(O, I.cabeca)) > 6; if (g && !em) olha++; em = g; }
    alto = Math.max(...sobe.slice(14, 34)); if (!pulo) { P.pose(W, a, O); R.vao.push(Math.abs(O[I.peE * 7] - O[I.peD * 7]) * 100); if (!(k & 1)) { R.topo.push(Math.max(...hy)); R.fundo.push(Math.min(...hy.slice(0, 20))); } } if (!pulo) { if (k & 1) R.passo.push(b - a); else R.ponta.push(alto * 100); (k & 1 ? R.braco : R.tronco).push(k & 1 ? mao : tr); if (!(k & 1)) (R.passo2 = R.passo2 || []).push(b - a); } }
  const q = [dp(R.passo), dp(R.passo2)]; return { passo: (q[0][0] / q[0][1] + q[1][0] / q[1][1]) * 50, ponta: dp(R.ponta)[0], braco: dp(R.braco)[0], tronco: dp(R.tronco)[0], topo: dp(R.topo)[0], fundo: dp(R.fundo)[0], vao: dp(R.vao), olha: (P.marca(W, N) - P.marca(W, 2)) / p.v / olha };
}

function mede(nome, nu = 1) {
  const p = P.GENTE[nome], W = P.prepara(p, p.v), O = new Float64Array(P.TAM), n = 200, m = { nome, W, p }; W.nu = nu;
  const C = m.C = { joelho: [], coxa: [], quadril: [], tornozelo: [], pe: [], dedos: [], baciaY: [], baciaX: [], baciaGira: [], baciaCai: [], tronco: [], troncoCai: [], peitoGira: [], peitoY: [], ombroY: [], cabecaY: [], cabecaPitch: [], cabecaGira: [], barrigaY: [], braco: [], cotovelo: [], bracoD: [], cotoveloD: [], cotX: [], maoZ: [], limpo: [], maoAng: [], anteAng: [], dedAng: [], cabecaX: [], solOmbro: [], solSaco: [], solBarY: [], solBarX: [], coluna: [], mole: P.MOLES.map(() => []) };
  for (let i = 0; i < n; i++) { const s = W.T * i / n; P.pose(W, s, O); const th = pitch(O, I.coxaE), sh = pitch(O, I.canelaE), ft = (() => { const z = eixo(O, I.peE, 0, 0, 1); return -Math.atan2(z[1], Math.hypot(z[0], z[2])) / G; })(), tz = eixo(O, I.pontaE, 0, 0, 1), tp = -Math.atan2(tz[1], Math.hypot(tz[0], tz[2])) / G;
    const a = eixo(O, I.coxaE, 0, -1, 0), b = eixo(O, I.canelaE, 0, -1, 0); C.joelho.push(Math.acos(Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])) / G); C.coxa.push(-th); C.quadril.push(-th + inclina(O, I.bacia)); C.tornozelo.push(sh - ft); C.pe.push(ft); C.dedos.push(ft - tp);
    C.baciaY.push(O[1] * 100); C.baciaX.push(O[0] * 100); C.baciaGira.push(giro(O, I.bacia)); C.baciaCai.push(cai(O, I.bacia)); const q = [0, 1, 2].map(k => O[I.pescoco1 * 7 + k] - O[k]); C.tronco.push(Math.atan2(q[2], q[1]) / G); C.troncoCai.push(-cai(O, I.peito)); C.peitoGira.push(giro(O, I.peito)); C.peitoY.push(O[I.peito * 7 + 1] * 100); C.ombroY.push((O[I.bracoE * 7 + 1] + O[I.bracoD * 7 + 1]) * 50); C.cabecaY.push(O[I.cabeca * 7 + 1] * 100); C.cabecaPitch.push(inclina(O, I.cabeca)); C.cabecaGira.push(giro(O, I.cabeca)); C.barrigaY.push(O[I.barriga * 7 + 1] * 100);
    C.cabecaX.push(O[I.cabeca * 7] * 100); { const lg = p.carga && p.carga.lado === -1 ? 'D' : 'E', y = pt(O, I.peito, (lg === 'E' ? 1 : -1) * W.c.ombroX, W.c.ombroY, 0)[1]; C.solOmbro.push((O[I['braco' + lg] * 7 + 1] - y) * 100); C.solSaco.push(p.carga ? (O[I.carga * 7 + 1] - y) * 100 : 0); const b = pt(O, I.lombar, 0, W.c.dorsoY * .25, W.c.barrigaZ); C.solBarY.push((O[I.barriga * 7 + 1] - b[1]) * 100); C.solBarX.push((O[I.barriga * 7] - b[0]) * 100); C.coluna.push(inclina(O, I.peito) - inclina(O, I.bacia)); P.MOLES.forEach((x, k) => C.mole[k].push(O[P.TAM - P.MOLES.length + k])); }
    const livre = p.carga && p.carga.lado === 1 ? 'D' : 'E'; for (const [l, x, y] of [[livre, 'braco', 'cotovelo'], [livre === 'E' ? 'D' : 'E', 'bracoD', 'cotoveloD']]) { C[x].push(-pitch(O, I['braco' + l])); const u = eixo(O, I['braco' + l], 0, -1, 0), v = eixo(O, I['antebraco' + l], 0, -1, 0); C[y].push(Math.acos(Math.min(1, u[0] * v[0] + u[1] * v[1] + u[2] * v[2])) / G); }
    const L = p.carga && p.carga.lado === 1 ? 'D' : 'E'; C.anteAng.push(-pitch(O, I['antebraco' + L])); C.maoAng.push(-pitch(O, I['mao' + L])); C.dedAng.push(-pitch(O, I['dedos' + L]));
    const c = W.c, y = [pt(O, I.pontaE, 0, -c.hBola, c.ponta * .9), pt(O, I.pontaE, 0, -c.hBola, 0), pt(O, I.peE, 0, -c.tornozelo, -c.calcanhar + c.rCalc)].map(k => k[1]); C.limpo.push(Math.min(...y) * 1000); }
  m.n = n; m.at = (k, f) => { const t = C[k], x = ((f % 1 + 1) % 1) * n, i = x | 0; return t[i] + (t[(i + 1) % n] - t[i]) * (x - i); };
  m.faixa = k => [Math.min(...C[k]), Math.max(...C[k])]; m.onde = (k, s) => { let b = 0; C[k].forEach((v, i) => { if ((v - C[k][b]) * s > 0) b = i; }); return b / n * 100; };
  // the slip: every point of the sole that is on the ground in two frames running, how far it goes there (mm a stance), and how deep a foot ever goes under
  W.nu = 0; let pior = 0, fundo = 0; const c = W.c, sola = []; for (let a = -.5; a <= .3; a += .05) sola.push([I.peE, 0, -c.tornozelo + c.rCalc - c.rCalc * Math.cos(a), -c.calcanhar + c.rCalc - c.rCalc * Math.sin(a) * -1]); for (const z of [0, .3, .6, .9, 1]) sola.push([I.pontaE, 0, -c.hBola, c.ponta * z]); sola.push([I.peE, 0, -c.tornozelo, c.bola * .5]);
  for (let l = 0; l < 2; l++) { let ant = null, soma = sola.map(() => 0), total = 0; for (let s = 0; s < W.T * 6; s += p.v / 240) { P.pose(W, s, O); const q = sola.map(([i, x, y, z]) => pt(O, i + l, x, y, z)); q.forEach((a, i) => { fundo = Math.min(fundo, a[1] * 1000); if (ant) { if (a[1] < .0008 && ant[i][1] < .0008) { soma[i] += Math.hypot(a[0] - ant[i][0], a[2] - ant[i][2]) * 1000; pior = Math.max(pior, soma[i]); } else soma[i] = 0; } }); ant = q; } }
  m.desliza = pior; m.fundo = fundo; W.nu = nu;
  // when each part gets there: the phase of its own first beat (a stride's for the turns, a step's for the drops), in % of the stride
  const bate = (k, h, fn) => { let a = 0, b = 0; for (let i = 0; i < n; i++) { const v = fn ? fn(i) : C[k][i], x = 2 * Math.PI * h * i / n; a += v * Math.cos(x); b += v * Math.sin(x); } return { f: ((Math.atan2(b, a) / (2 * Math.PI * h) * 100) % (100 / h) + 100 / h) % (100 / h), a: Math.hypot(a, b) * 2 / n }; }; m.bate = bate; m.vive = vive(nome); return m;
}
const f1 = x => (x === undefined || x !== x ? '—' : (Math.abs(x) < .05 ? 0 : x).toFixed(1)), fx = a => a.map(f1).join(' a ');
// what is known of people, for each of the five (young and at ease; seventy-two; seven; a hundred and twenty kilos; a sack of thirty)
// (the rulers of the old one's arms, elbows and chin and of the laden one's free arm are the second critique's own: an old round back hangs its arms behind and lifts the chin to see)
const QUER = [
  ['cadência (passos/min)', m => f1(m.W.fs * 120), '112–120', '100–118', '140–160', '100–115', '112–122'],
  ['passo (cm)', m => f1(m.W.T * 50), '72–76', '40–48', '43–50', '58–66', '57–64'],
  ['apoio (% da passada)', m => f1(m.W.D * 100), '61–63', '65–69', '60–63', '64–67', '64–67'],
  ['joelho no contato', m => f1(m.at('joelho', 0)), '5', '10–16', '5–10', '4–8', '8–14'],
  ['joelho cede (12–15 %)', m => f1(Math.max(...[.11, .12, .13, .14, .15, .16].map(f => m.at('joelho', f)))), '16–18', '15–22', '14–22', '18–25', '18–26'],
  ['joelho a 40 %', m => f1(m.at('joelho', .4)), '4–8', '9–16', '5–10', '4–9', '8–15'],
  ['joelho na saída da ponta', m => f1(m.at('joelho', m.W.D)), '35–40', '24–34', '35–42', '32–40', '32–40'],
  ['joelho dobrado ao máximo', m => f1(Math.max(...m.C.joelho)) + ' aos ' + f1(m.onde('joelho', 1)), '60–62 aos 70–73', '42–52 aos 73–78', '60–68 aos 72–75', '52–60 aos 74–77', '52–60 aos 73–76'],
  ['joelho antes do calcanhar', m => f1(m.at('joelho', .97)), '2–6', '8–14', '3–9', '3–8', '6–12'],
  ['tornozelo no contato', m => f1(m.at('tornozelo', 0)), '-3–3', '-2–6', '-4–4', '-4–4', '-2–6'],
  ['tornozelo, empurrão (mín. 55–70 %)', m => f1(Math.min(...[.58, .6, .62, .64, .66, .68, .7].map(f => m.at('tornozelo', f)))), '-15–-20', '-6–-14', '-12–-20', '-8–-16', '-8–-16'],
  ['tornozelo, dobra (máx. 30–55 %)', m => f1(Math.max(...[.3, .35, .4, .42, .45, .5, .55].map(f => m.at('tornozelo', f)))), '8–14', '8–15', '8–15', '8–15', '9–16'],
  ['dedos dobrados à saída', m => f1(m.at('dedos', m.W.D - .01)), '25–30', '15–28', '22–30', '18–30', '18–30'],
  ['o calcanhar descola (%)', m => { let i = Math.round(m.n * .15); while (i < m.n * .6 && m.C.pe[i] < 1) i++; return f1(i / m.n * 100); }, '34–42', '36–48', '32–40', '36–44', '34–44'],
  ['a ponta passa sobre o chão (mm)', m => { let b = 99; for (let i = Math.round(m.n * (m.W.D + .12)); i < m.n * .92; i++) b = Math.min(b, m.C.limpo[i]); return f1(b); }, '12–15', '7–11', '12–20', '10–16', '9–15'],
  ['escorrega (mm por apoio)', m => f1(m.desliza), '< 3', '< 3', '< 3', '< 3', '< 3'],
  ['entra no chão (mm)', m => f1(m.fundo), '> -1', '> -1', '> -1', '> -1', '> -1'],
  ['bacia, sobe e desce (cm)', m => { const [a, b] = m.faixa('baciaY'); return f1(b - a) + ' (baixa aos ' + f1(m.onde('baciaY', -1) % 50) + ')'; }, '4–5', '1–2,5', '2–4', '2,5–4', '2–4'],
  ['bacia, de lado (cm)', m => { const [a, b] = m.faixa('baciaX'); return f1(b - a); }, '3,5–4,5', '5–8', '2,5–4', '7–12', '3–6'],
  ['bacia gira (± graus)', m => { const [a, b] = m.faixa('baciaGira'); return f1((b - a) / 2); }, '4–5', '1,5–3', '4–7', '3–5', '2–4'],
  ['bacia cai do lado livre', m => f1(m.faixa('baciaCai')[1]) + ' aos ' + f1(m.onde('baciaCai', 1)), '4–5', '2–5', '4–6', '3–6', '3–6'],
  ['tronco à frente', m => fx(m.faixa('tronco')), '1–3', '8–20', '0–6', '-8–0', '3–10'],
  ['peito tomba (± graus)', m => { const [a, b] = m.faixa('troncoCai'); return f1((b - a) / 2) + (Math.abs(a + b) > 1 ? ' em volta de ' + f1((a + b) / 2) : ''); }, '1–2,5', '3–5', '1–3', '4–7', '1–2 em volta de 5–10'],
  ['peito gira contra a bacia (±)', m => { const [a, b] = m.faixa('peitoGira'); return f1((b - a) / 2); }, '5–8', '1–2,5', '4–7', '2–4', '0,5–2'],
  ['cabeça: inclinação', m => fx(m.faixa('cabecaPitch')), '±2', '-11–-5', '±3', '±3', '±5'],
  ['cabeça: giro (±)', m => { const [a, b] = m.faixa('cabecaGira'); return f1((b - a) / 2); }, '< 2', '< 2', '< 2', '< 2', '< 2'],
  ['braço E, ou o livre (atrás a frente)', m => fx(m.faixa('braco')), '-20–-25 a 10–15', '-18–-25 a -8–0', '-18–-30 a 10–20', '-14–-22 a 4–12', '-17–-24 a 10–18'],
  ['braço D, ou o que segura', m => fx(m.faixa('bracoD')), 'outro', 'outro', 'outro', 'outro', 'segura'],
  ['cotovelo E, ou o livre', m => fx(m.faixa('cotovelo')), '10–15 a 30–40', '20 a 32', '12–20 a 35–50', '15–40', '10–15 a 30–45'],
  ['cotovelo D, ou o que segura', m => fx(m.faixa('cotoveloD')), 'outro', 'outro', 'outro', 'outro', '> 90'],
  ['cabeça, de lado (cm)', m => { const [a, b] = m.faixa('cabecaX'); return f1(b - a); }, '3–5', '5–9', '3–5', '9–13', '4–7'],
  ['de lado, o mais longe: bacia, peito, cabeça (% da passada)', m => f1(m.onde('baciaX', 1)) + ' · ' + f1(m.onde('troncoCai', m.bate('troncoCai', 1).f < 50 ? 1 : -1)) + ' · ' + f1(m.onde('cabecaX', 1)), '26–32', '27–28 · 30 · 32–33', '26–32', '27–28 · 31–32', '27–28 · 30 · 32–33'],
  ['passo a passo: comprimento (%), ponta (cm), braço, tronco (graus); um olhar a cada (s)', m => { const v = m.vive; return [v.passo, v.ponta, v.braco, v.tronco].map(x => x.toFixed(2)).join(' · ') + ' · ' + f1(v.olha); }, '3–4 · 0,5 · 4–5 · 1 · 3–5', '5 · 0,5 · 3–4 · 1 · 3–5', '3–5 · 0,5 · 4–8 · 1 · 3–5', '3–4 · 0,5 · 4–5 · 1 · 3–5', '3–4 · 0,5 · 4–5 · 1 · 3–5'],
  ['a bacia de um passo ao outro: o alto, o baixo (desvio, cm)', m => m.vive.topo.toFixed(2) + ' · ' + m.vive.fundo.toFixed(2), '0,15–0,35 · 0,1–0,25', 'menos', 'menos', '0,15–0,35 · 0,1–0,25', '0,15–0,35 · 0,1–0,25'],
  ['entre os tornozelos no contato (cm), e o seu desvio', m => m.vive.vao[1].toFixed(1) + ' ± ' + m.vive.vao[0].toFixed(1), '5–9 ± 1', '10–15', '7–11 ± 1,5', '14–22', '11–17'],
  ['a barriga sobre a cintura: desce (cm, aos %); de lado (cm)', m => { const [a, b] = m.faixa('solBarY'), [c, d] = m.faixa('solBarX'); return f1(a) + ' a ' + f1(b) + ', aos ' + f1(m.onde('solBarY', -1) % 50) + '; ±' + f1((d - c) / 2); }, '', '', '', '-1,5–-2,5; 1,5–2', ''],
  ['o ombro da carga cede (cm, aos %)', m => m.p.carga ? f1(m.faixa('solOmbro')[0] - m.C.solOmbro.reduce((x, y) => x + y) / m.n) + ' aos ' + f1(m.onde('solOmbro', -1)) : '', '', '', '', '', '-1,5–-2 aos 7–12'],
  ['o saco assenta: o meio, a ponta da frente, a de trás (cm, aos %)', m => { if (!m.p.carga) return ''; const k = [0, 1, 2].map(i => { const t = m.C.mole[i]; let b = 0; t.forEach((v, j) => { if (v > t[b]) b = j; }); return f1(t[b] * 100) + ' aos ' + f1(b / m.n * 100); }); return k.join(' · '); }, '', '', '', '', '1,5 aos 8–10 · 2 aos 13 · 2,5 aos 16'],
  ['quem chega: bacia, peito, braço, antebraço, mão, dedos (% da passada, giro)', m => { const q = (k, s) => { let v = m.bate(k, 1).f + (s ? 50 : 0); v = (v + 50) % 100 - 50; return f1(v); }; return [q('baciaGira', 1), q('peitoGira', 0), q('braco', 1), q('anteAng', 1), q('maoAng', 1), q('dedAng', 1)].join(' · '); }, 'uma depois da outra', '', '', '', ''],
  ['quem desce: bacia, peito, ombros, barriga (% da passada)', m => ['baciaY', 'peitoY', 'ombroY', 'barrigaY'].map(k => f1((m.bate(k, 2).f + 25) % 50)).join(' · '), 'uma depois da outra', '', '', '', ''],
];
const NOMES = Object.keys(P.GENTE);
if (require.main === module) {
  const a = process.argv.slice(2);
  if (a[0] === 'corpos') { const o = {}; for (const n of NOMES) { const W = P.prepara(P.GENTE[n], P.GENTE[n].v); o[n] = { ...W.c, T: W.T, D: W.D, v: P.GENTE[n].v, lado: P.GENTE[n].carga ? P.GENTE[n].carga.lado : 0, anos: P.GENTE[n].anos }; } console.log(JSON.stringify({ partes: P.PARTES, linha: P.LINHA, setores: P.SETORES, aneis: P.ANEIS, moles: P.MOLES, tam: P.TAM, corpos: o })); }
  else if (a[0] === 'poses') { const L = JSON.parse(fs.readFileSync(0, 'utf8')), tot = L.reduce((n, x) => n + x.s.length, 0), F = new Float32Array(tot * P.TAM), O = new Float64Array(P.TAM), cache = {}; let o = 0; for (const x of L) { const W = cache[x.nome] = cache[x.nome] || P.prepara(P.GENTE[x.nome], P.GENTE[x.nome].v); W.nu = x.nu ? 1 : 0; for (const s of x.s) { P.pose(W, s * (x.passadas ? W.T : 1), O); F.set(O, o); o += P.TAM; } } fs.writeFileSync(a[1], Buffer.from(F.buffer)); }
  else if (a[0] === 'curva') { const m = mede(a[1] || 'jovem'); console.log('   %  joelho  coxa  tornoz.  pé  dedos  baciaY  peitoY  cabY  braco  cotov.  mao  giroB  giroP  cai  tomba'); for (let i = 0; i < 100; i += 4) console.log(String(i).padStart(4) + ['joelho', 'coxa', 'tornozelo', 'pe', 'dedos', 'baciaY', 'peitoY', 'cabecaY', 'braco', 'cotovelo', 'maoAng', 'baciaGira', 'peitoGira', 'baciaCai', 'troncoCai'].map(k => f1(m.at(k, i / 100)).padStart(7)).join('')); }
  else { const M = (a.length ? a : NOMES).map(n => mede(n)); for (const [t, fn, ...q] of QUER) { console.log(t); M.forEach(m => console.log('    ' + m.nome.padEnd(8) + (q[NOMES.indexOf(m.nome)] || '').padEnd(24) + ' | ' + fn(m))); } }
}
module.exports = { mede, QUER, NOMES };
