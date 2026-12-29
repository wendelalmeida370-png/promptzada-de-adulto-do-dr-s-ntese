// fontes-eco: o medidor de quem mexe nas fontes do que arde e do que se corta (I-2, a frente Y: o óleo do peixe, o sebo, o chifre, o
// copal; D-1180). Não é uma prova: mede.
//   node qa/fontes-eco.js [mundos=103:nordico+egipcio+asteca+romano,7:grego+egipcio+asteca+nordico] [anos=40] [tipo=continente] [tam=128]
//   node qa/fontes-eco.js pronto:metropole [dias=10]
// Cada mundo no salto, um ano por vez (um mundo pronto, no passo). No fim, por povo: a gente, os mortos de fome e de guerra, a comida,
// o tesouro, as casas; as noites de taverna com a casa a servir e, delas, as que tiveram luz paga (pelo livro: a venda e a
// vela, a lamparina ou o ocote gastos nessa noite, na mesma casa); e, do livro-razão, de onde nasceu cada bem que
// arde ou se corta (o código do D.make) e onde acabou (o do D.use), e os negócios de cada povo (as feiras, as caravanas, os navios).
// Rode no jogo de antes (JOGO=PASTA) e no de depois, com os mesmos mundos, e compare povo a povo e a soma.
const path = require('path');
const M = require('./nodemundo.js'); const G = M.load({ qa: true, root: process.env.JOGO ? path.resolve(process.env.JOGO) : undefined });
const A2 = process.argv[2] || '103:nordico+egipcio+asteca+romano,7:grego+egipcio+asteca+nordico'; const PRONTO = /^pronto:/.test(A2);
const WORLDS = PRONTO ? [{ pronto: A2.slice(7) }] : A2.split(',').map(w => { const [s, c] = w.split(':'); return { seed: +s, civs: c.split('+') }; });
const YEARS = +(process.argv[3] || (PRONTO ? 10 : 40)), TYPE = process.argv[4] || 'continente', SIZE = +(process.argv[5] || 128);
const LUZ = ['azeite', 'oleo', 'cera', 'sebo', 'chifre', 'chifre_boi', 'incenso', 'copal', 'couro']; const TROCA = { feira: 1, troca: 1, caravana: 1, frete: 1, 'navio-luxo': 1, desembarque: 1 };
const r1 = x => Math.round(x * 10) / 10; const add = (o, k, n) => { o[k] = (o[k] || 0) + n; };
let dead = {}; const kill0 = G.Village.kill;
G.Village.kill = function (v, cause) { const s = v && G.S.settlements.get(v.set); const f = s ? s.fac : 0; add(dead[f] || (dead[f] = {}), cause, 1); return kill0.apply(this, arguments); };
const facOf = ref => { const id = +String(ref).slice(2), t = ref[0], S = G.S; if (t === 'f') return id; if (t === 'v') { const v = S.villagers.get(id), s = v && S.settlements.get(v.set); return s ? s.fac : 0; } if (t === 'b' || t === 't' || t === 'e' || t === 'k' || t === 'q') { const b = S.buildings.get(id); return b ? G.Village.facOfSet(b.set) : 0; } if (t === 'h') { const h = S.houses && S.houses.get ? S.houses.get(id) : null, b = h ? S.buildings.get(h.b) : S.buildings.get(id); return b ? G.Village.facOfSet(b.set) : 0; } return 0; };
let led = {}, NOITES = {};
G.Depot.onMove.push(e => { const k = e[5], code = e[8];
  if (LUZ.includes(k)) { if (e[3][0] === '@') add(led[facOf(e[4])] || (led[facOf(e[4])] = {}), `${k} +${code || '?'}`, e[6]); else if (e[4][0] === '@') add(led[facOf(e[3])] || (led[facOf(e[3])] = {}), `${k} −${code || '?'}`, e[6]); else if (code === 'atacado' || code === 'taverna-povo') add(led[facOf(e[4])] || (led[facOf(e[4])] = {}), `${k} →taverna`, e[6]); }
  // (the nights, by the ledger: a night a house sold in, and a night it burnt a light in; from one noon to the next)
  if (e[3][0] === 'b' && /^(vela|lamparina|ocote|lenha|taverna|taverna-caneca)$/.test(code)) { const b = G.S.buildings.get(+e[3].slice(2)); if (b && b.type === 'taverna') { const f = facOf(e[3]), n = NOITES[f] || (NOITES[f] = { casa: new Set(), luz: new Set() }), q = b.id + ':' + Math.floor(G.S.day + G.S.time - 0.5); n.casa.add(q); if (/^(vela|lamparina|ocote)$/.test(code)) n.luz.add(q); } }
  if (TROCA[code]) { const f = facOf(e[3]) || facOf(e[4]); add(led[f] || (led[f] = {}), 'negócios', 1); } });
const line = o => Object.keys(o || {}).filter(k => k !== 'negócios').sort().map(k => `${k} ${r1(o[k])}`).join(', ') || 'nada';
const SOMA = { gente: 0, fome: 0, guerra: 0, comida: 0, tesouro: 0, casas: 0, negocios: 0, predios: 0, cidades: 0, noites: 0, comluz: 0 }; const BENS = {}; let bad = false;
for (const w of WORLDS) {
  const t0 = Date.now(); if (PRONTO) M.pronto(w.pronto); else M.novo({ seed: w.seed, type: TYPE, size: SIZE, tribes: w.civs.length, civs: w.civs, clima: 'variado' });
  dead = {}; led = {}; NOITES = {}; const S = G.S; const P = new Map(); const see = () => { for (const f of S.factions.values()) { const n = G.Fac.pop(f.id); if (f.alive === false || n < 4) continue; const p = P.get(f.id) || { low: Infinity }; P.set(f.id, p); p.low = Math.min(p.low, (f.stock.food || 0) / n); } };
  for (let y = 1; y <= YEARS; y++) { if (PRONTO) M.viver(G.DAY_LEN); else M.saltar(1); see(); }
  let built = 0; for (const b of S.buildings.values()) if (b.built && b.type !== 'ruin') built++;
  console.log(`== ${PRONTO ? w.pronto : `semente ${w.seed} (${w.civs.join(', ')})`}, ${PRONTO ? 'dia' : 'ano'} ${YEARS}: gente ${S.villagers.size}, cidades ${S.settlements.size}, prédios ${built}, comida feita ${Math.round(S.stats.foodProduced)}; ${Math.round((Date.now() - t0) / 1000)} s`);
  SOMA.predios += built; SOMA.cidades += S.settlements.size;
  for (const f of S.factions.values()) {
    const n = G.Fac.pop(f.id), d = dead[f.id] || {}, p = P.get(f.id) || { low: Infinity }, L = led[f.id] || {}, N = NOITES[f.id] || { casa: new Set(), luz: new Set() }; let houses = 0; for (const b of S.buildings.values()) if (b.built && b.hh !== undefined && G.Village.facOfSet(b.set) === f.id) houses++;
    SOMA.gente += n; SOMA.noites += N.casa.size; SOMA.comluz += N.luz.size; SOMA.fome += d.hunger || 0; SOMA.guerra += (d.war || 0) + (d.arrow || 0); SOMA.comida += f.stock.food || 0; SOMA.tesouro += f.stock.moedas || 0; SOMA.casas += houses; SOMA.negocios += L['negócios'] || 0; for (const k in L) add(BENS, k, L[k]);
    console.log(`  ${f.name} (${f.civ}): gente ${n}, fome ${d.hunger || 0}, guerra ${(d.war || 0) + (d.arrow || 0)}, comida ${Math.round(f.stock.food || 0)} (a mais baixa por pessoa ${p.low === Infinity ? '—' : p.low.toFixed(2)}), tesouro ${Math.round(f.stock.moedas || 0)}, negócios ${L['negócios'] || 0}; noites de taverna ${N.casa.size}, com luz paga ${N.luz.size}; no armazém: ${LUZ.map(k => `${k} ${r1(f.stock[k] || 0)}`).join(', ')}`);
    console.log(`     ${line(L)}`);
  }
  if (!M.limpo()) { bad = true; console.log('  ERROS: ' + JSON.stringify(M.erros()).slice(0, 400)); }
}
console.log('SOMA: ' + Object.keys(SOMA).map(k => `${k} ${Math.round(SOMA[k])}`).join(', '));
console.log('OS BENS: ' + line(BENS));
process.exit(bad ? 1 : 0);
