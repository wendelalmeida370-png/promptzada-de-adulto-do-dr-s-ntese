// origem-eco: o medidor da economia para quem mexe nas fontes das coisas (I-2, a frente V: as fibras; D-1067). Não é uma prova: mede.
//   node qa/origem-eco.js [mundos=103:nordico+egipcio+asteca+romano,7:grego+egipcio+asteca+nordico,2024:nordico+romano+grego]
//                         [anos=40] [tipo=continente] [tam=128]
// Cada mundo do zero no salto, um ano por vez, com os povos pedidos. No fim, por povo: a gente, os mortos de fome e de guerra, os
// adultos por ofício (a média dos anos), as armas, o pano e as fibras feitos, os teares e os campos. No fim de cada mundo, a marca
// dele (as pessoas, os prédios, o acaso do mundo): num mundo só de povos sem fibra no campo, ela tem de ser a do jogo de antes.
// Rode no jogo de antes (JOGO=PASTA) e no de depois, com os mesmos mundos, e compare povo a povo.
const path = require('path');
const M = require('./nodemundo.js'); const G = M.load({ qa: true, root: process.env.JOGO ? path.resolve(process.env.JOGO) : undefined });
const WORLDS = (process.argv[2] || '103:nordico+egipcio+asteca+romano,7:grego+egipcio+asteca+nordico,2024:nordico+romano+grego').split(',').map(w => { const [s, c] = w.split(':'); return { seed: +s, civs: c.split('+') }; });
const YEARS = +(process.argv[3] || 40), TYPE = process.argv[4] || 'continente', SIZE = +(process.argv[5] || 128);
let dead = {}; const kill0 = G.Village.kill;
G.Village.kill = function (v, cause) { const s = v && G.S.settlements.get(v.set); const f = s ? s.fac : 0; const o = dead[f] || (dead[f] = {}); o[cause] = (o[cause] || 0) + 1; return kill0.apply(this, arguments); };
// (every fibre and every cloth made, by whose hands or whose building it was: the ledger's own door counted, nothing changed)
let feito = {}; const make0 = G.Depot.make; const setOf = ref => { const id = +ref.slice(2), q = ref[0] === 'v' ? G.S.villagers.get(id) : ref[0] === 'b' ? G.S.buildings.get(id) : null; const s = q && G.S.settlements.get(q.set); return s ? s.fac : ref[0] === 'f' ? id : 0; };
G.Depot.make = function (ref, k) { const r = make0.apply(this, arguments); if (r && r.ok && !r.again && (k === 'la' || k === 'linho' || k === 'algodao' || k === 'tecido')) { const o = feito[setOf(ref)] || (feito[setOf(ref)] = {}); o[k] = (o[k] || 0) + r.n; } return r; };
const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0).toString(16); };
const grown = v => v.age >= 16 && v.age < 62 && !v.captive;
const CLOTH = ['la', 'linho', 'algodao', 'tecido', 'cacau', 'incenso'];
let bad = false;
for (const w of WORLDS) {
  const t0 = Date.now(); M.novo({ seed: w.seed, type: TYPE, size: SIZE, tribes: w.civs.length, civs: w.civs, clima: 'variado' }); dead = {}; feito = {}; const campo = {};
  const S = G.S; const P = new Map(); const by = new Map();
  for (let y = 1; y <= YEARS; y++) {
    M.saltar(1);
    for (const b of S.buildings.values()) if (b.type === 'plantacao' && b.built && (b.crop === 'flax' || b.crop === 'cotton')) { const f = G.Village.facOfSet(b.set); if (!campo[f]) campo[f] = y; }
    for (const v of S.villagers.values()) { if (!grown(v)) continue; const s = S.settlements.get(v.set); if (!s) continue; let o = by.get(s.fac); if (!o) by.set(s.fac, o = { n: 0, r: {} }); o.n++; o.r[v.role] = (o.r[v.role] || 0) + 1; }
    for (const f of S.factions.values()) { let p = P.get(f.id); if (!p) P.set(f.id, p = { made: {}, low: Infinity, first: 0 }); const L = f.eco && f.eco.last; if (L && L.made) for (const k of CLOTH) p.made[k] = (p.made[k] || 0) + (L.made[k] || 0); if ((f.stock.tecido || 0) >= 1 && !p.first) p.first = y; const n = G.Fac.pop(f.id); if (f.alive !== false && n >= 4) p.low = Math.min(p.low, (f.stock.food || 0) / n); }
  }
  console.log(`== semente ${w.seed} (${w.civs.join(', ')}), ano ${YEARS}: gente ${S.villagers.size}, cidades ${S.settlements.size}; ${Math.round((Date.now() - t0) / 1000)} s`);
  for (const f of [...S.factions.values()].sort((a, b) => a.id - b.id)) {
    const p = P.get(f.id), o = by.get(f.id) || { n: 0, r: {} }, d = dead[f.id] || {}; const cnt = t => [...S.buildings.values()].filter(b => b.type === t && b.built && G.Village.facOfSet(b.set) === f.id);
    const roles = Object.entries(o.r).sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, q]) => `${k} ${(100 * q / o.n).toFixed(1)}`).join(', ');
    const crops = {}; for (const b of cnt('plantacao')) crops[b.crop] = (crops[b.crop] || 0) + 1;
    console.log(`  ${f.name} (${f.civ})${f.alive === false ? ' †' : ''}: gente ${G.Fac.pop(f.id)}, anos-adulto ${o.n}, fome ${d.hunger || 0}, guerra ${(d.war || 0) + (d.arrow || 0)}, comida/pessoa mais baixa ${p.low.toFixed(2)}`);
    console.log(`     ofícios %: ${roles}`);
    console.log(`     o dia de cada ano, somado: ${CLOTH.map(k => `${k} ${(p.made[k] || 0).toFixed(0)}`).join(', ')} | no armazém: ${CLOTH.map(k => `${k} ${(f.stock[k] || 0).toFixed(0)}`).join(', ')} | primeiro pano no ano ${p.first || '—'} | teares ${cnt('tecelagem').length}, plantações ${JSON.stringify(crops)}`);
    console.log(`     feito nos anos todos: ${Object.entries(feito[f.id] || {}).map(([k, n]) => `${k} ${(+n).toFixed(0)}`).join(', ') || 'nenhuma fibra nem pano'}${campo[f.id] ? ` | primeiro campo de fibra no ano ${campo[f.id]}` : ''}`);
    if (G.Origem && G.Origem.parts) { const q = G.Origem.parts('f:' + f.id, 'tecido'); if (q && Object.keys(q).length) console.log(`     o pano do armazém: ${Object.entries(q).map(([k, n]) => `${k} ${(+n).toFixed(1)}`).join(', ')}`); }
  }
  const ppl = [...S.villagers.values()].map(v => [v.id, v.name, v.role, v.x, v.y, v.hunger, v.energy].join()).join(';'), blds = [...S.buildings.values()].map(b => [b.id, b.type, b.x, b.y, b.set].join()).join(';');
  console.log(`  a marca: pessoas ${hash(ppl)}, prédios ${hash(blds)}, acaso ${hash(JSON.stringify(S.rng))}`);
  if (!M.limpo()) { bad = true; console.log('  ERROS: ' + JSON.stringify(M.erros()).slice(0, 400)); }
}
process.exit(bad ? 1 : 0);
