// dezoito-eco: o medidor da regra dos dezoito. Não é uma prova: mede. Os mesmos mundos no jogo de antes (JOGO=PASTA) e no de depois.
//   node qa/dezoito-eco.js [mundos=103:nordico+asteca+romano,7:grego+egipcio+asteca,2024:nordico+romano+grego] [anos=40]
//   (LADO=64: o lado do mapa, o de casa; LADO=128 é o do jogo, quatro vezes mais lento)
//   node qa/dezoito-eco.js pronto:mundial [anos=6]
// Cada mundo no salto, um ano por vez. No fim de cada um e na SOMA: a gente, a comida, os guerreiros, as guerras, os mortos de guerra e de
// fome, os cativos, as noites de taverna — e quantos não tinham dezoito anos entre os que a regra guarda (cativos, presos, condenados,
// chamados às armas, mortos por mão de gente, servidos de bebida), que depois tem de dar zero.
const path = require('path');
const M = require('./nodemundo.js'); const G = M.load({ qa: true, root: process.env.JOGO ? path.resolve(process.env.JOGO) : undefined });
const A2 = process.argv[2] || '103:nordico+asteca+romano,7:grego+egipcio+asteca,2024:nordico+romano+grego';
const PRONTO = /^pronto:/.test(A2); const WORLDS = PRONTO ? [{ pronto: A2.slice(7) }] : A2.split(',').map(w => { const [s, c] = w.split(':'); return { seed: +s, civs: c.split('+') }; });
const LADO = +(process.env.LADO || 64); const YEARS = +(process.argv[3] || (PRONTO ? 6 : 40)); const r1 = x => Math.round(x * 10) / 10;
const jovem = v => !!v && v.age < 18; let C = {}; const add = (k, n) => { C[k] = (C[k] || 0) + (n === undefined ? 1 : n); };
const HAND = { war: 1, arrow: 1, massacre: 1, execution: 1, riot: 1, coup: 1, homicidio: 1, brawl: 1, sacrifice: 1, vinganca: 1 };
const wrap = (o, k, fn) => { const f0 = o && o[k]; if (f0) o[k] = function () { fn.apply(this, arguments); return f0.apply(this, arguments); }; };
wrap(G.Village, 'kill', (v, cause) => { add('mortos ' + cause); if (cause === 'war' || cause === 'arrow' || cause === 'massacre') add('mortosGuerra'); if (HAND[cause] && jovem(v)) add('jovensMortosPorGente'); });
wrap(G.War, 'enslave', v => { add('cativos'); if (jovem(v)) add('jovensPedidos'); });
wrap(G.Politics, 'declareWar', (a, b) => { const r = a && b && G.Fac.rel(a.id, b.id); if (r && r.st !== 'guerra') add('guerras'); });
wrap(G.War, 'conquer', () => add('conquistas'));
if (G.Ebrio) wrap(G.Ebrio, 'dose', v => { add('doses'); if (jovem(v)) add('jovensDoses'); });
wrap(G.Act, 'end', op => { if (op && op.def === 'taverna' && op.data && op.st !== 'ok') { add('noites'); add('servidos', op.data.servidos || 0); add('receita', op.data.receita || 0); } });
if (G.Tutela) wrap(G.Tutela, 'adota', () => add('adocoesPedidas'));
const SOMA = {}; let bad = false; const T0 = process.hrtime();
for (const w of WORLDS) {
  if (PRONTO) M.pronto(w.pronto); else M.novo({ seed: w.seed, type: 'continente', size: LADO, tribes: w.civs.length, civs: w.civs, clima: 'variado' });
  C = {}; const seen = {}; const once = (k, id) => { const s = seen[k] || (seen[k] = new Set()); if (!s.has(id)) { s.add(id); add(k); } };
  let gw = 0, ad = 0, com = 0; let n = 0;
  for (let y = 1; y <= YEARS; y++) {
    M.saltar(1, () => {
      if (++n % 4) return;
      for (const v of G.S.villagers.values()) { if (v.age >= 18) continue; const t = v.task && v.task.type; const i = v.id;
        if (v.captive) once('jovensCativos', i); if (v.jail) once('jovensPresos', i); if (t === 'condemned') once('jovensCondenados', i);
        if (t === 'band' || t === 'combat' || t === 'army' || v.unit) once('jovensEmArmas', i); if (t === 'riot' || t === 'riotguard' || v.rebel || v.coup) once('jovensEmMotim', i); if (v.secret) once('jovensEmOrdem', i); if (t === 'tavern') once('jovensNaTaverna', i); }
    });
    for (const v of G.S.villagers.values()) if (v.age >= 18 && v.age < 62 && !v.captive) { ad++; if (v.role === 'guerreiro') gw++; }
    for (const f of G.S.factions.values()) if (f.alive !== false) com += (f.stock.food || 0) / Math.max(1, G.S.villagers.size);
    if (y % 10 === 0 && y < YEARS) console.log(`  (ano ${y}: gente ${G.S.villagers.size}, cidades ${G.S.settlements.size}, guerras ${C.guerras || 0}, cativos ${C.cativos || 0}, mortos de guerra ${C.mortosGuerra || 0}, noites ${C.noites || 0}; ${process.hrtime(T0)[0]} s)`);
  }
  const S = G.S; add('gente', S.villagers.size); add('cidades', S.settlements.size); add('guerreirosPorCem', r1(100 * gw / Math.max(1, ad))); add('comidaPorPessoa', r1(com / YEARS)); add('nascidos', (S.stats && S.stats.births) || 0);
  let so = 0, ju = 0; for (const v of S.villagers.values()) if (v.age < 18 && !v.captive) { ju++; if (![...S.villagers.values()].some(o => o.age >= 18 && !o.captive && o.set === v.set && ((v.home && o.home === v.home) || o.id === v.mother || o.id === v.father || o.id === v.tutor))) so++; } add('jovens', ju); add('jovensSemAdultoPerto', so);
  add('casados', [...S.villagers.values()].filter(v => v.partner).length / 2);
  console.log(`== ${PRONTO ? w.pronto : `semente ${w.seed} (${w.civs.join(', ')})`}, ano ${Math.floor(S.day)}, ${process.hrtime(T0)[0]} s até aqui\n  ` + Object.keys(C).sort().map(k => `${k} ${r1(C[k])}`).join(', '));
  for (const k in C) SOMA[k] = (SOMA[k] || 0) + C[k];
  if (!M.limpo()) { bad = true; console.log('  ERROS: ' + JSON.stringify(M.erros()).slice(0, 600)); }
}
console.log(`SOMA (${WORLDS.length} mundo(s), ${YEARS} anos): ` + Object.keys(SOMA).sort().map(k => `${k} ${r1(SOMA[k])}`).join(', '));
process.exit(bad ? 1 : 0);
