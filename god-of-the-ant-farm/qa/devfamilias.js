// devfamilias: as famílias que o modo desenvolvedor faz (F2 → «+20 famílias», e o preparo da Guerra Mundial) — L-219.
//   node qa/devfamilias.js
// O «+N famílias» sorteava a idade de cada filho sem olhar a dos pais: uma mãe de 18 anos com um filho de 14, e o
// verificador acusava S1 («mãe nasceu só 4 anos antes»); o macaco da regressão achou um. Aqui: duzentas famílias num mundo
// novo, e cada filho nasce quando a mãe e o pai já eram gente crescida (18 anos: D-1196).
// E as famílias que chegam de barco (L-2544: um homem de 19 anos desembarcou com um filho de 10): quatrocentos barcos, e em cada um
// os pais já crescidos quando cada filho nasceu, e dois anos ao menos entre um irmão e o outro.
const M = require('./nodemundo.js');
const G = M.load({ qa: true, dev: true });
M.novo({ seed: 7, type: 'continente', size: 96, tribes: 3 });
const n0 = G.S.nextId;
for (let k = 0; k < 10; k++) G.Dev.act.fam(20);
let kids = 0, gap = Infinity;
for (const v of G.S.villagers.values()) {
  if (v.id < n0) continue;
  for (const k of ['mother', 'father']) { const q = v[k] && G.S.villagers.get(v[k]); if (q) { kids++; gap = Math.min(gap, v.born - q.born); } }
}
// (the boats: only what steps ashore — the boat itself never sails here)
let barcos = 0, filhos = 0, perto = Infinity, irmaos = Infinity, sem = 0;
G.inSim++; try {
  for (let k = 0; k < 400; k++) { const L = G.S.boats.length; G.Events.immigrants(); if (G.S.boats.length === L) continue; const P = G.S.boats.pop().people; if (!P.some(p => p.kid)) { sem++; continue; } barcos++;
    const pais = P.filter(p => !p.kid).slice(0, 2), ks = P.filter(p => p.kid).map(p => p.age); filhos += ks.length;
    for (const y of ks) perto = Math.min(perto, Math.min(pais[0].age, pais[1].age) - y - 1); // (a year off: each age gets a part of a year of its own as they land)
    if (ks.length > 1) irmaos = Math.min(irmaos, Math.abs(ks[0] - ks[1])); }
} finally { G.inSim--; }
const bad = QA.check().filter(q => q.sys === 'fam' && q.sev <= 2).map(q => `S${q.sev} ${q.msg}`);
const e = M.erros(); const mods = Object.keys(e.mod);
const ok = kids > 0 && gap >= 18 && barcos > 40 && perto >= 18 && irmaos >= 2 && !bad.length && !mods.length && !e.console.length;
console.log(`${ok ? 'PASSOU' : 'FALHOU'} | devfamilias as famílias do modo desenvolvedor: e as que chegam de barco: cada filho nasce de gente crescida | ${kids} laços de filho; a menor distância: ${gap.toFixed(1)} anos; ${barcos} barcos com ${filhos} filhos (${sem} sem nenhum): a menor distância ${perto} anos, entre irmãos ${irmaos}; o verificador: ${bad.length ? bad.length + ' acusações, ex.: ' + bad[0] : 'limpo'}; módulos ${mods.join(', ') || 'nenhum'}`);
process.exit(ok ? 0 : 1);
