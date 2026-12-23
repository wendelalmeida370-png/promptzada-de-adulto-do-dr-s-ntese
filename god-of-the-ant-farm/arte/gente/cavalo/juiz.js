/* juiz: the measures of the horse's movement — what was wanted and what there is. The hoof is judged by the hoof (its own points in the world), never by what the machine says of itself.
     node arte/gente/cavalo/juiz.js             the table; it ends with an error if anything is out of its bounds
     node arte/gente/cavalo/juiz.js quadros SAIDA.f32 fps=24 n=48 v=3.6 [roteiro=1.7:2,3.6:3]      the frames, for filme.py: for each one the 72 turns, the 72 shifts, the way, the hour, the joints, the works */
'use strict';
const P = require('./passo.js'), fs = require('fs'), A = P.ARTIC, arg = {}; for (const a of process.argv.slice(2)) { const i = a.indexOf('='); if (i > 0) arg[a.slice(0, i)] = a.slice(i + 1); }
const H = 1 / 240, { min, max, abs, hypot } = Math;

if (process.argv[2] === 'quadros') {
  const fps = +(arg.fps || 24), K = max(1, Math.round(240 / fps)), rot = (arg.roteiro || '').split(',').filter(Boolean).map(a => a.split(':').map(Number)), n = arg.n ? +arg.n : Math.round(rot.reduce((q, a) => q + a[1], 0) * fps), v0 = rot.length ? rot[0][0] : +(arg.v || 0), s = P.cria({ v: v0 }), W = P.N * 12 + 2 + 18 + P.AJUSTES.length + 4;
  for (let i = 0; i < 720; i++) P.anda(s, v0, H); if (v0 > .1) for (let i = 0; i < 4000 && s.fase > .012; i++) P.anda(s, v0, H / 4); const w0 = s.w, B = new Float32Array(W * n); let v = v0, t = 0;
  for (let i = 0; i < n; i++) {
    const o = i * W; B.set(s.R, o); B.set(s.t, o + P.N * 9); for (let b = 0; b < P.N; b++) B[o + P.N * 9 + b * 3 + 2] = s.t[b * 3 + 2] - w0; let q = o + P.N * 12; B[q++] = s.w - w0; B[q++] = s.fase; B.set(s.junta, q); q += 18; B.set(s.ajuste, q); q += P.AJUSTES.length; B.set(s.rel, q);
    for (let k = 0; k < K; k++) { let quer = v; if (rot.length) { let a = 0, j = 0; while (j < rot.length - 1 && t >= a + rot[j][1]) a += rot[j++][1]; quer = rot[j][0]; } else quer = v0; const da = 2.4 / fps / K; v += max(-da, min(da, quer - v)); t += 1 / fps / K; P.anda(s, v, 1 / fps / K); }
  }
  fs.writeFileSync(process.argv[3], Buffer.from(B.buffer)); fs.writeFileSync(process.argv[3] + '.json', JSON.stringify({ n, W, N: P.N, nomes: P.NOMES, cab: [...P.CAB], ajustes: P.AJUSTES, juntas: P.JUNTAS, passada: s.passada })); process.exit(0);
}

let maus = 0; const linha = (nome, quer, tem, bom) => { if (!bom) maus++; console.log('  ' + nome.padEnd(46) + String(quer).padEnd(22) + tem + (bom ? '' : '   <<')); }, f = (x, n) => x.toFixed(n === undefined ? 2 : n), entre = (x, a, b) => x >= a && x <= b;
/** Where the lowest edge of each hoof is: toe and heel, in the world. */
const casco = (s, k, out) => { const p = P.PERNAS[k], t = p.tras ? A.pontaT : A.ponta, x = t[0] * p.sx; P.leva(s, p.b[5], x, 0, t[2]); out[0] = s.p[0]; out[1] = s.p[1]; out[2] = s.p[2]; P.leva(s, p.b[5], x, 0, t[2] - .122); out[3] = s.p[0]; out[4] = s.p[1]; out[5] = s.p[2]; return out; };
const NOMES4 = ['HL', 'HR', 'FL', 'FR'];
const QUER = [
  { v: 1.7, nome: 'WALK 1.7 m/s', horas: [0, .5, .25, .75], chao: [.62, .65], passada: [1.5, 1.85], joelho: [100, 130], boleto: [122, 137], cer: [.015, .04], gar: [.03, .055], voo: 0 },
  { v: 3.6, nome: 'TROT 3.6 m/s', horas: [0, .5, .5, 0], chao: [.42, .45], passada: [2.3, 2.7], joelho: [72, 88], boleto: [111, 119], cer: [.065, .09], gar: [.065, .09], voo: 2 },
  { v: 11, nome: 'GALLOP 11 m/s', horas: [0, .12, .33, .46], chao: [.195, .25], passada: [5.45, 6.05], joelho: [60, 90], boleto: [99, 108], cer: [.06, .14], gar: [.06, .16], voo: 1 }];
for (const q of QUER) {
  const s = P.cria({ v: q.v }); for (let i = 0; i < 240 * 6; i++) P.anda(s, q.v, H);
  const pousa = [[], [], [], []], sobe = [[], [], [], []], c = new Float64Array(6), ant = [null, null, null, null], J = P.JUNTAS.map(() => [999, -999]), topo = [], cer = [9, -9], gar = [9, -9], cab = [9, -9], cai = [], N = 6; let desliza = 0, afunda = 0, voos = 0, noar = 0, volta0 = 0, falta = 0, salto = 0, calc = 0, ultimo = null; const w0 = s.w, S0 = s.passada; let S = 0, ns = 0;
  for (let i = 0; volta0 < N; i++) {
    const fa = s.fase; P.anda(s, q.v, H); if (s.fase < fa) volta0++; S += s.passada; ns++; let ch = 0;
    for (let k = 0; k < 4; k++) {
      casco(s, k, c); afunda = max(afunda, -c[1], -c[4]); const noChao = min(c[1], c[4]) < .001; if (noChao) ch++;
      // (it is down from the moment an edge touches till the last edge is well off; while it is down, whatever edge is on the ground must stay)
      if (ant[k] && !noChao && min(c[1], c[4]) > .004) { ant[k] = null; sobe[k].push(s.w); } else if (noChao) { if (!ant[k]) { ant[k] = [NaN, 0, NaN, 0]; pousa[k].push(s.w); if (cai.length < 40) cai.push([k, c[2] - s.w, c[1] - c[4]]); } const a = ant[k]; if (s.rel[k] < 1) for (let e = 0; e < 2; e++) { if (c[e * 3 + 1] > .0008) a[e * 2] = NaN; else if (a[e * 2] === a[e * 2]) desliza = max(desliza, hypot(c[e * 3] - a[e * 2], c[e * 3 + 2] - a[e * 2 + 1])); else { a[e * 2] = c[e * 3]; a[e * 2 + 1] = c[e * 3 + 2]; } } }
      if (s.rel[k] < 1) falta = max(falta, s.falta[k]); }
    if (!ch) { if (!noar) voos++; noar++; } else noar = 0;
    for (let k = 0; k < J.length; k++) for (let l = 0; l < 2; l++) { const x = s.junta[k * 2 + l]; J[k][0] = min(J[k][0], x); J[k][1] = max(J[k][1], x); }
    P.leva(s, P.I.torax2, 0, 1.5, .36); cer[0] = min(cer[0], s.p[1]); cer[1] = max(cer[1], s.p[1]); P.leva(s, P.I.bacia, 0, 1.47, -.36); gar[0] = min(gar[0], s.p[1]); gar[1] = max(gar[1], s.p[1]); P.leva(s, P.I.cabeca, 0, 1.6, 1.25); cab[0] = min(cab[0], s.p[1]); cab[1] = max(cab[1], s.p[1]);
    P.leva(s, P.I.torax2, .07, 1.47, .33); const zt = s.p[2]; P.leva(s, P.I.escapulaE, .07, 1.47, .33); topo.push(s.p[2] - zt);
  }
  S /= ns; for (let k = 0; k < 4; k++) pousa[k].shift();  // (the first may have begun before the watch did)
  const h0 = pousa[0], mod = x => ((x % 1) + 1) % 1, media = L => L.reduce((a, b) => a + b, 0) / L.length, horas = pousa.map((L, k) => { let a = 0, b = 0, n = 0; for (const x of L) { let r = null; for (const z of h0) if (z <= x + 1e-6) r = z; if (r === null) continue; const d = (x - r) / S; a += Math.cos(d * 2 * Math.PI); b += Math.sin(d * 2 * Math.PI); n++; } return mod(Math.atan2(b, a) / 2 / Math.PI + .001) - .001; }),
    chao = pousa.map((L, k) => { const d = []; for (const x of L) { const u = sobe[k].find(z => z > x); if (u !== undefined) d.push((u - x) / S); } return media(d); });
  console.log('\n' + q.nome + '   stride ' + f(S) + ' m, ' + f(S / q.v, 3) + ' s'); linha('stride, m', q.passada.join('–'), f(S), entre(S, ...q.passada));
  linha('footfalls HL HR FL FR', q.horas.join(' '), horas.map(x => f(x, 3)).join(' '), horas.every((x, k) => abs(((x - q.horas[k] + .5) % 1 + 1) % 1 - .5) < .025)); linha('of the stride on the ground', q.chao.join('–'), chao.map(x => f(x, 3)).join(' '), chao.every(x => entre(x, q.chao[0] - .012, q.chao[1] + .012)));
  linha('flights in a stride', q.voo, f(voos / N, 1), Math.round(voos / N) === q.voo); linha('hoof slides on the ground, mm', '< 3', f(desliza * 1000, 3), desliza < .003); linha('hoof sinks, mm', '< 3', f(afunda * 1000, 2), afunda < .003); linha('leg short of the ground, mm', '< 25 (the sling)', f(falta * 1000, 1), falta < .025);
  const j = n => J[P.JUNTAS.indexOf(n)], g = a => f(a[0], 0) + '..' + f(a[1], 0); linha('knee, most folded', q.joelho.join('–') + '°', g(j('joelho')), entre(j('joelho')[0], ...q.joelho)); linha('fetlock under weight', q.boleto.join('–') + '°', g(j('boleto')), entre(j('boleto')[0], ...q.boleto)); linha('fetlock behind', '', g(j('boletoT')), true); linha('blade turns', '20–25°', f(j('escapula')[1] - j('escapula')[0], 1), entre(j('escapula')[1] - j('escapula')[0], 19, 26)); { const d = max(...topo) - min(...topo); linha('top of the blade slides, cm', '6–8', f(d * 100, 1), entre(d, .055, .085)); }
  linha('stifle / hock (together)', '', g(j('soldra')) + ' / ' + g(j('jarrete')), true); linha('withers rise and fall, cm', q.cer.map(x => +(x * 100).toFixed(1)).join('–'), f((cer[1] - cer[0]) * 100, 1), entre(cer[1] - cer[0], ...q.cer)); linha('croup rise and fall, cm', q.gar.map(x => +(x * 100).toFixed(1)).join('–'), f((gar[1] - gar[0]) * 100, 1), entre(gar[1] - gar[0], ...q.gar)); linha('head rise and fall, cm', q.v === 3.6 ? '< 4' : '', f((cab[1] - cab[0]) * 100, 1), q.v !== 3.6 || cab[1] - cab[0] < .04);
  if (q.v === 1.7) linha('at the fall, toe above heel, mm', '>= 0', f(min(...cai.slice(4).map(a => a[2])) * 1000, 1), min(...cai.slice(4).map(a => a[2])) > -.001);
}
// ---- what the eye catches first: the hind hoof against the fore one of its side, the elbow, the neck and the face, the hind hooves gathered in the air
{ const SF = [[0, .664], [0, .62], [0, .58], [0, .542], [.035, .535], [.06, .53]], ST = [[0, -.476], [0, -.51], [.03, -.495], [.06, -.515], [.08, -.53]], ao = (s, b, x, y, z) => { P.leva(s, P.I[b], x, y, z); return [s.p[0], s.p[1], s.p[2] - s.w]; }, GR = 180 / Math.PI;
  for (const [v, nome, perto, cot, pesc, cara] of [[1.7, 'WALK', .06, 0, [45, 62], [40, 60]], [3.6, 'TROT', .035, 0, [45, 65], [40, 60]], [11, 'GALLOP', .035, .05, [27, 43], [35, 52]]]) {
    const s = P.cria({ v }); for (let i = 0; i < 1500; i++) P.anda(s, v, H); let d = 9, e = -9, o = -9, alto = 9, pn = [999, -999], pc = [999, -999], voa = 0;
    for (let i = 0; i < 240 * 6; i++) {
      P.anda(s, v, H); for (const L of ['E', 'D']) { const x = L === 'E' ? 1 : -1, A_ = SF.map(q => ao(s, 'casco' + L, .112 * x, q[0], q[1])), B_ = ST.map(q => ao(s, 'cascoT' + L, .12 * x, q[0], q[1])); for (const a of A_) for (const b of B_) d = min(d, hypot(max(abs(a[0] - b[0]) - .11, 0), a[1] - b[1], a[2] - b[2])); const om = ao(s, 'umero' + L, A.umero[0] * x, A.umero[1], A.umero[2]), co = ao(s, 'antebraco' + L, A.antebraco[0] * x, A.antebraco[1], A.antebraco[2]), pe = ao(s, 'torax2', 0, 1.0, A.umero[2]); e = max(e, co[2] - om[2]); o = max(o, om[2] - pe[2]); }
      const a = ao(s, 'pescoco1', 0, 1.28, .54), b = ao(s, 'cabeca', 0, 1.90, .965), c = ao(s, 'cabeca', 0, 2, 1.035), g = ao(s, 'cabeca', 0, 2 - .5 * Math.sin(50 / GR), 1.035 + .5 * Math.cos(50 / GR)), n = Math.atan2(b[1] - a[1], b[2] - a[2]) * GR, h = Math.atan2(c[1] - g[1], g[2] - c[2]) * GR; pn = [min(pn[0], n), max(pn[1], n)]; pc = [min(pc[0], h), max(pc[1], h)];
      if (v > 5 && abs(s.fase - .82) < .02) alto = min(alto, ao(s, 'cascoTE', .12, 0, -.53)[1]);
    }
    console.log('\n' + nome); linha('hind hoof to the fore one of its side, mm', '> ' + perto * 1000, f(d * 1000, 0), d > perto); linha('the elbow before the point of the shoulder, mm', '< ' + cot * 1000, f(e * 1000, 0), e < cot); linha('the point of the shoulder before its rest, mm', '< 100', f(o * 1000, 0), o < .10); linha('neck over the level', pesc.join('–') + '°', f(pn[0], 0) + '..' + f(pn[1], 0), pn[0] >= pesc[0] && pn[1] <= pesc[1]); linha('face under the level', cara.join('–') + '°', f(pc[0], 0) + '..' + f(pc[1], 0), pc[0] >= cara[0] && pc[1] <= cara[1]); if (v > 5) linha('hind hoof in mid flight, cm', '> 15', f(alto * 100, 0), alto > .15);
  } }
// ---- from one gait to the next: nothing may jump, no leg may be left behind
{ const s = P.cria({ v: 0 }), D = 1 / 120, V = [], roteiro = [[0, 3], [1.7, 4], [3.6, 4], [11, 5], [3.6, 5], [1.7, 4], [0, 4]]; let v = 0; const pos = new Float64Array(P.N * 3), vel = new Float64Array(P.N * 3), an = new Float64Array(P.N * 3); let pior = 0, onde = '', falta = 0, desliza = 0, passo = 0; const ant = [null, null, null, null], c = new Float64Array(6); let i = 0, t = 0;
  for (const [quer, dur] of roteiro) for (let k = 0; k < dur / D; k++) {
    v += max(-2.6 * D, min(2.6 * D, quer - v)); if (abs(v) < 1e-9) v = 0; P.anda(s, v, D); t += D;
    for (let b = 0; b < 44; b++) { P.leva(s, b, P.CAB[b * 3], P.CAB[b * 3 + 1], P.CAB[b * 3 + 2]); for (let e = 0; e < 3; e++) { const q = b * 3 + e, x = s.p[e] - (e === 2 ? s.w : 0), u = (x - pos[q]) / D, a = (u - vel[q]) / (4 + .7 * v); if (i > 2 && abs(a) > pior) { pior = abs(a); onde = P.NOMES[b] + ' at ' + f(t) + ' s, ' + f(v) + ' m/s'; } pos[q] = x; vel[q] = u; } }
    for (let k4 = 0; k4 < 4; k4++) { casco(s, k4, c); if (s.rel[k4] < 1) { falta = max(falta, s.falta[k4]); if (ant[k4]) desliza = max(desliza, hypot(c[0] - ant[k4][0], c[2] - ant[k4][1])); else ant[k4] = [c[0], c[2]]; } else ant[k4] = null; } i++;
  }
  console.log('\nSTAND, WALK, TROT, GALLOP AND BACK'); linha('greatest jolt of a joint (1: 4 + .7 v m/s in 1/120 s)', '< 1', f(pior) + '   (' + onde + ')', pior < 1); linha('hoof slides, mm', '< 3', f(desliza * 1000, 2), desliza < .003); linha('leg short of the ground, mm', '< 60', f(falta * 1000, 1), falta < .06); }
// ---- standing: it lives, and its feet do not move; and what a frame costs
{ const s = P.cria({ v: 0 }), c = new Float64Array(6), z = [], x = [0, 0]; for (let i = 0; i < 600; i++) P.anda(s, 0, H); let q = 0, mex = 0, b0 = 0; for (let k = 0; k < 4; k++) { casco(s, k, c); z.push([c[0], c[1], c[2]]); } const lado = [9, -9], res = [9, -9], andou = [0, 0, 0, 0]; let passos = 0; for (let i = 0; i < 240 * 90; i++) { P.anda(s, 0, H); for (let k = 0; k < 4; k++) { casco(s, k, c); const ida = s.rel[k] >= 1; if (ida) { andou[k] = 1; continue; } if (andou[k]) { andou[k] = 0; z[k] = [c[0], c[1], c[2]]; passos++; } mex = max(mex, hypot(c[0] - z[k][0], c[2] - z[k][2])); } P.leva(s, P.I.bacia, 0, 1.4, -.4); lado[0] = min(lado[0], s.p[0]); lado[1] = max(lado[1], s.p[0]); res[0] = min(res[0], s.ajuste[0]); res[1] = max(res[1], s.ajuste[0]); }
  console.log('\nSTANDING, 90 s'); linha('steps to change the resting haunch', '2–12', passos, entre(passos, 2, 12)); linha('a hoof that bears moves, mm', '< 1', f(mex * 1000, 2), mex < .001); linha('the hips shift from side to side, cm', '4–9', f((lado[1] - lado[0]) * 100, 1), entre(lado[1] - lado[0], .04, .09)); linha('the breath', '', f(res[0]) + '..' + f(res[1]), res[1] - res[0] > .3);
  const e = P.cria({ v: 3.6 }), out = new Float32Array(P.N * 7); for (let i = 0; i < 3000; i++) P.anda(e, 3.6, 1 / 60); const m0 = process.memoryUsage().heapUsed, t0 = process.hrtime.bigint(); for (let i = 0; i < 20000; i++) { P.anda(e, 3.6, 1 / 60); P.ossos(e, out); } const us = Number(process.hrtime.bigint() - t0) / 1e3 / 20000; linha('a frame of one horse, thousandths of a second', '< 0.2', f(us / 1000, 3), us < 200); }
console.log(maus ? '\n' + maus + ' out of bounds' : '\nall within bounds'); process.exit(maus ? 1 : 0);
