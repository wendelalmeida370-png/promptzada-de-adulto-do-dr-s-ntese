// palco-bens: o que os seis palácios da exposição guardam — o dinheiro do povo e os bens da sua terra e do seu comércio no tesouro, as
// armas no armazém (do metal que cada um forja) e a despensa de cada sede —, tudo pelo livro. Sem isto, quem visitava «A vitrine» via
// estantes, cavaletes e cozinhas vazios: a decoração com causa só mostra o que há (A3; L-2699e).
// E sem festa no dia da visita: a fotografia da abertura vira a sala viva, e nela não havia guirlandas.
//   require('./palco-bens.js').dota(G, sim) — o palco.js, ao fazer o mundo
//   node qa/visual/palco-bens.js            — só enche o worlds/vitrine.js que já existe, sem o fazer de novo: as mesmas pessoas, os mesmos
//                                             prédios, a mesma hora; confere e grava apertado, com a sua linha no worlds/lista.js
'use strict';
const path = require('path'), fs = require('fs');
// (each people's own: what its land gives and its trade brings; what it burns in its lamps; the metal of its arms)
const POVO = {
  grego: { moedas: 900, ouro: 18, joias: 6, marfim: 3, coral: 2, incenso: 4, tecido: 30, cobre: 44, estanho: 12, azeite: 24, cera: 12, armas: { bronze: 16, ferro: 24 } },
  egipcio: { moedas: 900, ouro: 30, joias: 9, marfim: 4, incenso: 9, plumas: 5, tecido: 34, cobre: 44, azeite: 24, sebo: 12, cera: 8, armas: { bronze: 40 } },
  romano: { moedas: 900, ouro: 24, joias: 9, marfim: 2, perolas: 2, coral: 2, incenso: 4, especiarias: 3, seda: 2, tecido: 40, cobre: 40, azeite: 24, cera: 20, sebo: 12, armas: { ferro: 40 } },
  asteca: { moedas: 900, ouro: 10, joias: 6, coral: 2, perolas: 2, plumas: 10, cacau: 24, tecido: 40, cobre: 10, copal: 8, armas: { pedra: 40 } },
  nordico: { moedas: 900, ouro: 4, joias: 8, marfim: 4, pele_rara: 9, tecido: 16, cobre: 14, estanho: 8, seda: 1, oleo: 20, sebo: 20, cera: 8, armas: { ferro: 40 } },
  classico: { moedas: 900, ouro: 9, joias: 5, perolas: 3, incenso: 4, tecido: 36, cobre: 60, estanho: 20, azeite: 24, sebo: 12, cera: 6, armas: { bronze: 40 } } };
// (the larder: the food by what it is, and what a house keeps in jars)
const MESA = {
  grego: { horta: 14, cevada: 18, trigo: 10, peixe: 10, fruta: 8, leite: 4 }, egipcio: { cevada: 22, trigo: 16, horta: 14, peixe: 10, fruta: 8 },
  romano: { trigo: 26, horta: 14, carne: 10, ovos: 6, fruta: 8 }, asteca: { milho: 34, horta: 14, fruta: 10, peixe: 6 },
  nordico: { cevada: 18, carne: 14, peixe: 14, leite: 8, horta: 6 }, classico: { cevada: 26, trigo: 14, horta: 14, peixe: 6, carne: 6, fruta: 6 } };
const CASA = {
  grego: { azeite: 3, vinho: 3, queijo: 2, mel: 1 }, egipcio: { azeite: 2, vinho: 2, mel: 1 }, romano: { azeite: 3, vinho: 4, queijo: 3, carne_seca: 3, mel: 1 },
  asteca: { mel: 2, sal: 1 }, nordico: { carne_seca: 4, bacalhau: 4, queijo: 2, mel: 2 }, classico: { azeite: 2, tamaras: 2, queijo: 1 } };
const PANO = { egipcio: 'linho', asteca: 'algodao' }, SEDE = ['paco', 'palacio', 'grande_palacio', 'palacio_colossal'];
const sedes = G => [...G.S.buildings.values()].filter(b => b.built && SEDE.includes(b.type)).sort((a, b) => a.id - b.id), povo = b => (POVO[b.style] ? b.style : 'classico');

// up to what the table says, never above what the place holds (the book refuses whole what does not fit whole: T-2413); what there is already stays
function dota(G, sim) {
  const D = G.Depot, dado = {}; const ate = (ref, k, n, of) => { const a = Math.min(n - D.get(ref, k), D.room(ref, k)); if (a <= 1e-6) return 0; const r = D.make(ref, k, a, { code: 'teste', of }); return r.ok ? a : 0; };
  sim(() => {
    // (and no feast on the day of the visit: the opening's photographs were taken in halls without garlands, and the photograph one touches becomes the hall itself — L-2319am)
    for (const s of G.S.settlements.values()) { s.feast = 0; s.festPlan = { day: G.S.day, key: null, done: true }; }
    const feitos = new Set(); for (const b of sedes(G)) {
      const p = povo(b), f = G.Fac.ofSet(b.set); if (!f) continue; const d = dado[b.id] = { p };
      if (!feitos.has(f.id)) { feitos.add(f.id); const T = POVO[p]; for (const k in T) if (k !== 'armas') d[k] = ate('f:' + f.id, k, T[k], k === 'tecido' ? PANO[f.civ] || 'la' : undefined);
        const tem = D.get('f:' + f.id, 'armas'); let j = tem; for (const m in T.armas) { j += T.armas[m]; d['armas de ' + m] = ate('f:' + f.id, 'armas', j, m); } }
      let c = D.get('h:' + b.id, 'food'); for (const k in MESA[p]) if (c < 30) d[k] = ate('h:' + b.id, 'food', D.get('h:' + b.id, 'food') + MESA[p][k], k); for (const k in CASA[p]) d[k] = ate('h:' + b.id, k, CASA[p][k]);
    }
  });
  if (G.Atmos && G.Atmos.flush) G.Atmos.flush(); return dado;
}
// what each seat shows after it: the people's money in the treasury, arms on the racks, food in the kitchen
function falta(G) {
  const L = []; if (G.Atmos.flush) G.Atmos.flush(); for (const b of sedes(G)) {
    const f = G.Fac.ofSet(b.set), w = G.Atmos.within(b); const nome = `${b.type} ${povo(b)} #${b.id}`;
    if (!((f && f.stock.moedas) >= 100)) L.push(`${nome}: o tesouro sem dinheiro`); if (!(w.arsenal && w.arsenal.length)) L.push(`${nome}: nenhuma arma nos cavaletes`); if (!(G.Depot.get('h:' + b.id, 'food') >= 10)) L.push(`${nome}: a despensa vazia`); if (w.poder && w.poder.festa) L.push(`${nome}: guirlandas de festa, que a fotografia da abertura não tem`);
  } return L;
}
module.exports = { dota, falta };

if (require.main === module) {
  process.chdir(path.join(__dirname, '..', '..')); const M = require('../nodemundo.js'); const G = M.load({ qa: true, extra: ['js/dentro-poder.js'] }); M.pronto('vitrine');
  const S = G.S, sim = f => { G.inSim++; try { return f(); } finally { G.inSim--; } }; const antes = { pessoas: S.villagers.size, predios: S.buildings.size, dia: S.day, hora: S.time };
  console.log('antes:', falta(G).length, 'faltas'); const d = dota(G, sim); for (const id in d) console.log(' ', id, JSON.stringify(d[id]));
  const L = falta(G), Q = (G.QA || global.QA).check().filter(q => q.sev <= 2).map(q => `S${q.sev} ${q.sys} ${q.msg.slice(0, 160)}`); for (const q of [...L, ...Q]) console.log('FALHOU | palco-bens |', q);
  const er = M.erros(); if (!M.limpo()) L.push('erros ' + JSON.stringify(er.mod) + ' ' + er.console.slice(0, 3).join(' | '));
  if (!L.length && !Q.length && !process.env.SO_VE) {
    const str = G.Save.serialize(), W0 = path.join(process.cwd(), 'worlds'), v = fs.readFileSync(path.join(W0, 'vitrine.js'), 'utf8'), cab = v.slice(0, v.indexOf('\n', v.indexOf('//')) + 1);
    fs.writeFileSync(path.join(W0, 'vitrine.js'), cab + require('../mala.js').linha('vitrine', str)); const l = path.join(W0, 'lista.js'), t = fs.readFileSync(l, 'utf8'), m = t.match(/G\.Ready\.list\(([\s\S]*)\);\s*$/), list = JSON.parse(m[1]);
    list.vitrine.bytes = str.length; fs.writeFileSync(l, t.slice(0, m.index) + `G.Ready.list(${JSON.stringify(list, null, 1)});\n`); console.log(`worlds/vitrine.js: ${(str.length / 1e6).toFixed(1)} MB abertos`);
  }
  console.log(L.length || Q.length ? 'FALHOU' : `PASSOU | palco-bens | ${sedes(G).length} sedes com o dinheiro, as armas e a despensa; ${antes.pessoas} pessoas e ${antes.predios} prédios, como antes`); process.exit(L.length || Q.length ? 1 : 0);
}
