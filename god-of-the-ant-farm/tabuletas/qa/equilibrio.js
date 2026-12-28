// equilíbrio: o cérebro joga contra si mesmo com as primeiras caixas, aos milhares, em até três trabalhadores, e imprime as tábuas.
//   node qa/equilibrio.js [partidas por par = 200] [forca = 2]      CASA=saturnalia  SEM=1 (sem o detalhe)  EXP=1 (baralhos com a expansão e a relíquia)
//   W=1 (quantos trabalhadores)  SALVA=arquivo.json guarda a soma bruta; LE=a.json,b.json soma as guardadas em vez de jogar. A promessa (CONTRATO.md §2.6) no fim: sai com 1 se não se cumpre.
const { Worker, isMainThread, workerData, parentPort } = require('worker_threads'); const path = require('path');
for (const f of ['base', 'cartas-dados', 'regra-tabelas', 'regra', 'ia']) require(path.join(__dirname, '..', 'js', f + '.js'));
const T = globalThis.T, R = T.Regra, IA = T.IA, C = T.CARTAS; const POVOS = Object.keys(T.POVOS).filter(p => p !== 'formigas');
const caixa = p => T.CARTAS_IDS.filter(i => C[i].povo === p && C[i].exp === 0);
const mais = (o, k, n) => { o[k] = (o[k] || 0) + (n === undefined ? 1 : n); };

// uma partida do cérebro contra ele: devolve o que aconteceu, para somar
function partida(sem, a, b, o) {
  const ac = new T.Acaso(T.mistura(sem, 991)); const dono = sem & 1;
  const s = R.nova({ semente: sem, lados: [{ povo: a.povo, baralho: a.ids }, { povo: b.povo, baralho: b.ids }], casa: o.casa, opcoes: { dono, semDobra: 1 } }); const fita = R.comeca(s), lider = [];
  const q = i => ({ forca: o.forcas ? o.forcas[i] : o.forca, jeito: o.jeitos ? o.jeitos[i] : {}, acaso: ac });
  for (let i = 0; i < 2; i++) { const t = IA.troca(R.vista(s, i), q(i)); if (t.length) R.troca(s, i, t); }
  while (s.fase !== 'fim') {
    for (const i of [dono, 1 - dono]) { const m = IA.antes(R.vista(s, i), q(i)); if (m && R.podeMilagre(s, i, m.alvo || undefined) === true) fita.push(...R.milagre(s, i, m.alvo || undefined)); }
    let v; while ((v = R.vez(s)).length) { const i = v[0]; R.escolhe(s, i, IA.escolhe(R.vista(s, i), q(i))); }
    const antes = s.lados.map(l => l.gloria); const f = R.revela(s); fita.push(...f); lider.push([s.lados[0].gloria, s.lados[1].gloria, antes]);
  }
  return { s, fita, lider };
}
module.exports = { partida, caixa, T };

function trabalha({ pares, n, base, o }) {
  const S = { par: {}, carta: {}, poder: {}, ofer: {}, dest: {}, conj: {}, mil: {}, drama: {} };
  for (const [a, b] of pares) for (let k = 0; k < n; k++) {
    const pa = k & 1 ? b : a, pb = k & 1 ? a : b; const d = p => ({ povo: p, ids: o.exp ? IA.monta(T.CARTAS_IDS.filter(i => C[i].povo === p), p) : caixa(p) });
    const { s, fita, lider } = partida(base + k * 7919 + POVOS.indexOf(a) * 100003 + POVOS.indexOf(b) * 1000003, d(pa), d(pb), o); const w = s.fim.vence, vp = w ? pb : pa, D = S.drama;
    mais(S.par, a + '|' + b + '|' + (vp === a && a !== b ? 'a' : a === b ? (w ? 'b' : 'a') : 'b')); mais(D, 'partidas'); if (s.fim.por === 'destino') mais(D, 'destinofinal');
    // o drama: trocas de liderança, quem estava atrás na quarta e virou, decididas antes da sexta, a última que decide
    let l0 = 0, tr = 0; for (const [x, y] of lider) { const q = Math.sign(x - y); if (q && l0 && q !== l0) tr++; if (q) l0 = q; } mais(D, 'trocas', tr); mais(D, 'virou' + Math.min(4, tr));
    const g4 = lider[3]; if (g4[0] !== g4[1]) { mais(D, 'atras4'); if ((g4[0] < g4[1] ? 0 : 1) === w) mais(D, 'virou4'); }
    let dec = 7; for (let r = 0; r < 7; r++) { let resto = 0; for (let j = r + 1; j < 7; j++) resto += s.caminho[j].v; if (Math.abs(lider[r][0] - lider[r][1]) > resto) { dec = r + 1; break;
      } } mais(D, 'dec' + dec); if (dec < 6) mais(D, 'antes6');
    const g6 = lider[5]; const l6 = Math.sign(g6[0] - g6[1]); if (!l6 || (l6 > 0 ? 0 : 1) !== w) mais(D, 'ultima');
    mais(D, 'sobra', s.lados[0].chamas + s.lados[1].chamas); mais(D, 'gloria', s.lados[0].gloria + s.lados[1].gloria); mais(D, 'dif', Math.abs(s.lados[0].gloria - s.lados[1].gloria));
    let vi = null, of = null, r = 0;
    for (const p of fita) {
      if (p.e === 'rodada') { of = p.oferenda; r = p.r; } if (p.e === 'vira') { vi = p; mais(D, 'acesas', (p.acesas[0] ? 1 : 0) + (p.acesas[1] ? 1 : 0)); }
      if (p.e === 'duelo') {
        mais(D, 'rodadas'); if (p.vence < 0) mais(D, 'empates');
        for (let i = 0; i < 2; i++) for (const k of [vi.ids[i] + (vi.acesas[i] ? '*' : '')]) { const x = S.carta[k] = S.carta[k] || [0, 0, 0, 0]; x[0]++; if (p.vence === i) x[1]++;
          if (p.vence < 0) x[2]++; if (w === i) x[3]++; }
        const x = S.ofer[of] = S.ofer[of] || [0, 0, 0]; x[0]++; if (p.vence < 0) x[1]++; if (vi.f[0] !== vi.f[1] && p.vence >= 0 && (vi.f[0] > vi.f[1] ? 0 : 1) !== p.vence) x[2]++;
      }
      if (p.e === 'poder') { const x = S.poder[p.p] = S.poder[p.p] || [0, 0, 0]; x[0]++; if (p.nada) x[1]++; if (p.lado === w) x[2]++; }
      if (p.e === 'destino') mais(S.dest, p.chave); if (p.e === 'conjunto') { mais(S.conj, p.chave); if (p.lado === w) mais(S.conj, p.chave + '+'); }
      if (p.e === 'milagre') { const x = S.mil[p.povo] = S.mil[p.povo] || [0, 0, 0]; x[0]++; if (p.lado === w) x[1]++; x[2] += r; }
    }
  }
  return S;
}
if (!isMainThread) { parentPort.postMessage(trabalha(workerData)); }
else if (require.main === module) (async () => {
  const n = +process.argv[2] || 200, o = { forca: +process.argv[3] || 2, casa: process.env.CASA || null, exp: +process.env.EXP || 0 }, W = +process.env.W || 3, t0 = Date.now(), pares = [];
  for (let i = 0; i < 6; i++) for (let j = i; j < 6; j++) if (i !== j || !process.env.SEM) pares.push([POVOS[i], POVOS[j]]);
  const part = Math.ceil(n / W), S = {};
  const soma = (a, b) => { for (const k in b) if (typeof b[k] === 'number') a[k] = (a[k] || 0) + b[k]; else a[k] = soma(a[k] || (Array.isArray(b[k]) ? [] : {}), b[k]); return a; };
  if (process.env.LE) for (const f of process.env.LE.split(',')) soma(S, JSON.parse(require('fs').readFileSync(f, 'utf8'))); else
  for (const r of await Promise.all(Array.from({ length: W },
    (_, k) => new Promise((ok, no) => { const w = new Worker(__filename, { workerData: { pares, n: part, base: (+process.env.BASE || 1) + k * 50000017, o } }); w.on('message', ok); w.on('error', no); })))) soma(S, r);
  const pc = (a, b) => (b ? (100 * a / b).toFixed(1) : '-').padStart(5), D = S.drama, N = D.partidas; let ruim = 0; const acusa = t => { ruim++; console.log('  FORA: ' + t); };
  console.log(`${N} partidas, força ${o.forca}${o.casa ? ', casa ' + o.casa : ''}, ${((Date.now() - t0) / 1000).toFixed(0)} s\n\nPOVO × POVO (o da linha vence, %)`);
    console.log(' '.repeat(10) + POVOS.map(p => p.slice(0, 6).padStart(7)).join('') + '   geral');
  for (const a of POVOS) {
    let v = 0, t = 0, l = a.padEnd(10); for (const b of POVOS) { if (a === b) { l += '      ·'; continue; } const k = POVOS.indexOf(a) < POVOS.indexOf(b) ? a + '|' + b : b + '|' + a,
      x = S.par[k + '|a'] || 0, y = S.par[k + '|b'] || 0, g = k.startsWith(a + '|') ? x : y; v += g; t += x + y; l += '  ' + pc(g, x + y);
      if (a < b && (g / (x + y) < 0.41 || g / (x + y) > 0.59)) acusa(`${a} × ${b}: ${pc(g, x + y)} %`); }
    console.log(l + '   ' + pc(v, t)); if (v / t < 0.46 || v / t > 0.54) acusa(`${a}: ${pc(v, t)} % (46 a 54)`);
  }
  console.log(`\nO DRAMA  trocas de liderança por partida ${(D.trocas / N).toFixed(2)} · quem estava atrás na 4ª ainda vira ${pc(D.virou4, D.atras4)} %` +
    ` · decididas antes da 6ª ${pc(D.antes6 || 0, N)} % · a última rodada decide ${pc(D.ultima, N)} %`);
  console.log(`  empates ${pc(D.empates, D.rodadas)} % das rodadas · tabuleta do destino ${pc(D.destinofinal || 0, N)} %` +
    ` · acesas por lado ${(D.acesas / N / 2).toFixed(2)} · chamas que sobram ${(D.sobra / N / 2).toFixed(2)}` +
    ` · glória total ${(D.gloria / N).toFixed(1)}, diferença ${(D.dif / N).toFixed(1)}`);
  if (D.virou4 / D.atras4 < 0.3) acusa('viradas da 4ª abaixo de 30 %'); if ((D.antes6 || 0) / N > 0.35) acusa('decididas cedo demais');
  const tot = {}; for (const k in S.carta) { const id = k.replace('*', ''); const x = tot[id] = tot[id] || [0, 0, 0, 0]; for (let j = 0; j < 4; j++) x[j] += S.carta[k][j]; }
  const vv = x => (x[1] + x[2] / 2) / x[0]; const L = Object.keys(tot).filter(k => tot[k][0] >= 30).sort((a, b) => vv(tot[b]) - vv(tot[a]));
  for (const id of L) { const t = tot[id][1] / tot[id][0]; if (tot[id][0] >= 120 && (t > 0.8 || t < 0.25) && !process.env.CASA) acusa(`${id}: vence ${pc(t, 1)} % das rodadas em que joga (${tot[id][0]})`); }
  if (!process.env.SEM) {
    console.log('\nAS TABULETAS (jogadas · vence a rodada · empata · acesa · ganha a partida)');
    for (const id of L) { const x = tot[id], z = S.carta[id + '*'] || [0, 0];
      console.log(`  ${id.padEnd(26)} f${C[id].f} ${(C[id].p + ' ' + C[id].n).padEnd(13)} ${String(x[0]).padStart(5)}  ${pc(x[1], x[0])}  ${pc(x[2], x[0])}  ${pc(z[0], x[0])}(${pc(z[1], z[0])})  ${pc(x[3], x[0])}`); }
    console.log('\nOS PODERES (vezes · «hoje não» · de quem ganhou)'); for (const k of Object.keys(R.PODERES)) if (S.poder[k]) { const x = S.poder[k];
      console.log(`  ${k.padEnd(12)} ${String(x[0]).padStart(6)}  ${pc(x[1], x[0])}  ${pc(x[2], x[0])}`); }
    console.log('\nAS OFERENDAS (vezes · empates · a menor força escrita venceu)'); for (const k of Object.keys(R.OFERENDAS)) if (S.ofer[k]) { const x = S.ofer[k];
      console.log(`  ${k.padEnd(12)} ${String(x[0]).padStart(6)}  ${pc(x[1], x[0])}  ${pc(x[2], x[0])}`); }
    console.log('\nOS DESTINOS (por mil partidas)  ' + R.DESTINOS.map(d => `${d.k} ${(1000 * (S.dest[d.k] || 0) / N).toFixed(1)}`).join(' · '));
    console.log('OS CONJUNTOS (por mil; quem fez ganhou %)  ' + R.CONJUNTOS.map(d => `${d.k} ${(1000 * (S.conj[d.k] || 0) / N).toFixed(1)} (${pc(S.conj[d.k + '+'] || 0, S.conj[d.k]).trim()})`).join(' · '));
    console.log('OS MILAGRES (usados · de quem ganhou % · rodada média)  ' + Object.keys(R.MILAGRES).map(k => { const x = S.mil[k] || [0, 0, 0];
      return `${k} ${x[0]} (${pc(x[1], x[0]).trim()}; ${(x[2] / x[0]).toFixed(1)})`; }).join(' · '));
  }
  if (process.env.SALVA) require('fs').writeFileSync(process.env.SALVA, JSON.stringify(S));
  console.log(ruim ? `\n${ruim} fora da promessa` : '\ntudo dentro da promessa'); process.exit(ruim ? 1 : 0);
})();
