// moeda-eco: o medidor do dinheiro (I-2, a frente W: a moeda de cada povo). Não é uma prova: mede.
//   node qa/moeda-eco.js [mundos=103:nordico+egipcio+asteca+romano,7:grego+egipcio+asteca+nordico,2024:nordico+romano+grego]
//                        [anos=40] [tipo=continente] [tam=128]
//   node qa/moeda-eco.js pronto:metropole [anos=4]
// Cada mundo no salto, um ano por vez. No fim, por povo: a gente, os mortos de fome e de guerra, os guerreiros, o ano em que soube a
// moeda e o ano em que teve dinheiro de verdade, o tesouro, as casas, os salários pagos e os por pagar, a comida; e, do livro-razão, de
// onde nasceu cada moeda do mundo (o código de cada D.make) e onde acabou (cada D.use), e o que se cavou de prata, de cobre e de ouro.
// Rode no jogo de antes (JOGO=PASTA) e no de depois, com os mesmos mundos, e compare a soma.
const path = require('path');
const M = require('./nodemundo.js'); const G = M.load({ qa: true, root: process.env.JOGO ? path.resolve(process.env.JOGO) : undefined });
const A2 = process.argv[2] || '103:nordico+egipcio+asteca+romano,7:grego+egipcio+asteca+nordico,2024:nordico+romano+grego';
const PRONTO = /^pronto:/.test(A2); const WORLDS = PRONTO ? [{ pronto: A2.slice(7) }] : A2.split(',').map(w => { const [s, c] = w.split(':'); return { seed: +s, civs: c.split('+') }; });
const YEARS = +(process.argv[3] || (PRONTO ? 4 : 40)), TYPE = process.argv[4] || 'continente', SIZE = +(process.argv[5] || 128);
const r1 = x => Math.round(x * 10) / 10;
let dead = {}; const kill0 = G.Village.kill;
G.Village.kill = function (v, cause) { const s = v && G.S.settlements.get(v.set); const f = s ? s.fac : 0; const o = dead[f] || (dead[f] = {}); o[cause] = (o[cause] || 0) + 1; return kill0.apply(this, arguments); };
let born = {}, gone = {}, dug = {}, wage = {};
const add = (o, k, n) => { o[k] = (o[k] || 0) + n; };
G.Depot.onMove.push(e => {
  if (e[5] === 'moedas') { if (e[3][0] === '@') add(born, e[8], e[6]); if (e[4][0] === '@') add(gone, e[8], e[6]); if (e[8] === 'salario' && e[3][0] === 'f') add(wage, e[3].slice(2), e[6]); }
  else if (['prata', 'cobre', 'ouro', 'cacau'].includes(e[5]) && e[3][0] === '@') add(dug, e[5] + ' ' + e[8], e[6]);
  else if (['prata', 'cobre', 'ouro', 'cacau'].includes(e[5]) && e[4][0] === '@') add(dug, e[5] + ' −' + e[8], e[6]);
});
const grown = v => v.age >= 16 && v.age < 62 && !v.captive;
// (the wars of each world, with the cause and, in a war for riches, the good: is it the money that sends the peoples to war?)
let wars = []; const war0 = G.Politics.declareWar;
G.Politics.declareWar = function (a, b, why) { const r = a && b && G.Fac.rel(a.id, b.id), era = r && r.st === 'guerra'; const out = war0.apply(this, arguments); if (r && !era && r.st === 'guerra') wars.push(`${Math.floor(G.S.day - ano0)}: ${a.name} × ${b.name}, ${why || '?'}${(why === 'riqueza' || why === 'rota') && G.Trade ? ' (' + (G.Trade._whyK || '?') + ')' : ''}`); return out; };
let ano0 = 0;
const line = o => Object.keys(o).sort((a, b) => o[b] - o[a]).map(k => `${k} ${r1(o[k])}`).join(', ') || 'nada';
const SOMA = { gente: 0, fome: 0, guerra: 0, tesouro: 0, casas: 0, salarios: 0, semDinheiro: 0, comMoeda: 0, comida: 0, predios: 0, cidades: 0 }; const NASCE = {}, ACABA = {}, CAVA = {}, GOV = { g: 0, a: 0 }, POR = {};
let bad = false; const T0 = process.hrtime();
for (const w of WORLDS) {
  if (PRONTO) M.pronto(w.pronto); else M.novo({ seed: w.seed, type: TYPE, size: SIZE, tribes: w.civs.length, civs: w.civs, clima: 'variado' });
  dead = {}; born = {}; gone = {}; dug = {}; wage = {}; wars = []; const S = G.S; const P = new Map(); ano0 = S.day;
  for (let y = 1; y <= YEARS; y++) {
    M.saltar(1);
    for (const f of S.factions.values()) {
      let p = P.get(f.id); if (!p) P.set(f.id, p = { tech: 0, din: 0, gw: 0, ad: 0, anosT: 0, anosD: 0, low: Infinity, unpaid: 0 });
      const n = G.Fac.pop(f.id); if (f.alive === false || n < 1) continue; const t = G.Civ.has(f.id, 'moeda'), d = G.Eco.coinage(f.id);
      if (t) { p.anosT++; if (!p.tech) p.tech = y; } if (d) { p.anosD++; if (!p.din) p.din = y; }
      if (n >= 4) p.low = Math.min(p.low, f.stock.food / n);
    }
    for (const v of S.villagers.values()) { if (!grown(v)) continue; const s = S.settlements.get(v.set), p = s && P.get(s.fac); if (!p) continue; p.ad++; if (v.role === 'guerreiro') p.gw++; if (v.unpaid) p.unpaid++; }
  }
  const el = process.hrtime(T0)[0];
  console.log(`== ${PRONTO ? w.pronto : `semente ${w.seed} (${w.civs.join(', ')})`}, ano ${S.day}: gente ${S.villagers.size}, cidades ${S.settlements.size}; ${el} s até aqui`);
  let home = new Map(); for (const h of S.buildings.values()) if (h.coin) { const f = G.Village.facOfSet(h.set); home.set(f, (home.get(f) || 0) + h.coin); }
  for (const f of S.factions.values()) {
    const p = P.get(f.id), n = G.Fac.pop(f.id); if (!p) continue; const d = dead[f.id] || {}; const fome = d.hunger || 0, gu = (d.war || 0) + (d.arrow || 0); const J = (S.ores || []).filter(o => { const b = o.mine && S.buildings.get(o.mine); return b && b.type === 'mina' && G.Village.facOfSet(b.set) === f.id; }).map(o => o.kind);
    console.log(`  ${f.name} (${f.civ})${n ? '' : ' †'}: gente ${n}, fome ${fome}, guerra ${gu}, guerreiros ${p.ad ? r1(100 * p.gw / p.ad) : 0} %, comida/pessoa mais baixa ${p.low === Infinity ? '—' : r1(p.low)} | soube a moeda no ano ${p.tech || '—'}, teve dinheiro no ano ${p.din || '—'} (${p.anosD} de ${p.anosT} anos) | tesouro ${r1(f.stock.moedas || 0)}, casas ${r1(home.get(f.id) || 0)}, salários ${r1(wage[f.id] || 0)}, por pagar ${p.ad ? r1(100 * p.unpaid / p.ad) : 0} % | ouro ${r1(f.stock.ouro || 0)}, prata ${r1(f.stock.prata || 0)}, cobre ${r1(f.stock.cobre || 0)}, cacau ${r1(f.stock.cacau || 0)} | minas: ${J.join(', ') || 'nenhuma'}`);
    SOMA.fome += fome; SOMA.guerra += gu; SOMA.tesouro += f.stock.moedas || 0; SOMA.casas += home.get(f.id) || 0; SOMA.salarios += wage[f.id] || 0; SOMA.comMoeda += p.anosD; SOMA.semDinheiro += p.anosT - p.anosD; GOV.g += p.gw; GOV.a += p.ad; SOMA.comida += f.stock.food || 0;
  }
  SOMA.gente += S.villagers.size; SOMA.cidades += S.settlements.size; for (const b of S.buildings.values()) if (b.built && b.type !== 'ruin') SOMA.predios++;
  for (const f of S.factions.values()) if (G.Origem && G.Origem.KEPT.moedas && G.Fac.pop(f.id)) console.log(`     o dinheiro de ${f.name}: no tesouro ${line(G.Origem.parts('f:' + f.id, 'moedas'))}`);
  console.log(`  as guerras (o ano, quem a quem, a causa): ${wars.join('; ') || 'nenhuma'}`);
  console.log(`  nasceram moedas: ${line(born)}\n  acabaram: ${line(gone)}\n  o que entrou e o que se gastou: ${line(dug)}`);
  for (const [a, b] of [[born, NASCE], [gone, ACABA], [dug, CAVA]]) for (const k in a) add(b, k, a[k]);
  if (!M.limpo()) { bad = true; console.log('  ERROS: ' + JSON.stringify(M.erros()).slice(0, 400)); }
}
console.log(`SOMA (${WORLDS.length} mundo(s), ${YEARS} anos): gente ${SOMA.gente}, cidades ${SOMA.cidades}, prédios ${SOMA.predios}, mortos de fome ${SOMA.fome}, de guerra ${SOMA.guerra}, guerreiros ${r1(100 * GOV.g / Math.max(1, GOV.a))} % dos adultos | tesouros ${r1(SOMA.tesouro)}, casas ${r1(SOMA.casas)}, salários ${r1(SOMA.salarios)} | anos de povo com dinheiro ${SOMA.comMoeda}, sabendo a moeda sem o material ${SOMA.semDinheiro} | comida nos armazéns ${r1(SOMA.comida)}`);
console.log(`  nasceram: ${line(NASCE)}\n  acabaram: ${line(ACABA)}\n  metais e cacau: ${line(CAVA)}`);
process.exit(bad ? 1 : 0);
