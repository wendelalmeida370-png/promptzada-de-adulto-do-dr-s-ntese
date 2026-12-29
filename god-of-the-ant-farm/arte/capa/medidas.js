// medidas: o que a abertura do jogo (js/abertura.js, D-1079) precisa de saber das seis salas do trono da vitrine (worlds/vitrine.js), medido
// pelas contas do próprio jogo, sem navegador nem placa: o olho à porta (js/passeio.js, Pa.daPorta: 1,65 m, campo de 74°, o mesmo do
// qa/visual/estudio.js, cams=porta), os pés do trono e as chamas, cada um na fração da fotografia 16:9; e as horas em que se fotografa.
//   node arte/capa/medidas.js PASTA [povo=dia/noite …]     → PASTA/fotos.json (as horas ditas são as das fotografias que lá estão; sem elas,
//                                                             a hora do sol de cada sala, Pa.sol, e a noite do passeio)
//     --palco=PALCO.json   e o palco para o estúdio: o mundo da vitrine e, ao lado, o PALCO.ids.json com os seus palácios
'use strict';
const fs = require('fs'), path = require('path'); const ARGS = process.argv.slice(2), PALCO = (ARGS.find(a => a.startsWith('--palco=')) || '').slice(8), [PASTA, ...HS] = ARGS.filter(a => !a.startsWith('--')); if (!PASTA) { console.log('uso: node arte/capa/medidas.js PASTA [povo=dia/noite …]'); process.exit(2); }
const { G, M, THREE } = require(path.join(__dirname, '..', '..', 'qa', 'visual', 'tres-node.js')).load({ extra: [], pacotes: false }); M.pronto('vitrine');
const Pa = G.Passeio, ditas = Object.fromEntries(HS.map(h => { const [p, v] = h.split('='); return [p, v.split('/').map(Number)]; })); const out = { povos: {} }; const r4 = x => Math.round(x * 1e4) / 1e4;
// as chamas, pela peça da planta que as tem: a altura do meio da chama sobre o pé da peça, o seu raio (m), o que ela é (b braseiro, c velas, l lar) e o
// quanto as velas de um povo abrem para os lados — os modelos são de cada povo e não se abrem aqui: medido uma vez nas fotografias (a folha --ver as mostra)
const CHAMA = { 'braseiro-estado': [1.33, 0.39, 'b'], lampadario: [1.5, 0.15, 'c'], 'fogo-comprido': [0.48, 0.6, 'l'], 'lar-redondo': [0.42, 0.8, 'l'] }, DOS_POVOS = { romano: { lampadario: [1.02, 0.15, 'c', 0.6] }, egipcio: { lampadario: null } };
if (PALCO) { const ids = { palacio: {}, grande_palacio: {} }; for (const b of Pa.sedes()) if (ids[b.type] && !ids[b.type][Pa.povo(b)]) ids[b.type][Pa.povo(b)] = b.id; fs.mkdirSync(path.dirname(path.resolve(PALCO)), { recursive: true }); fs.writeFileSync(PALCO, G.Save.serialize()); fs.writeFileSync(PALCO.replace(/\.json$/, '') + '.ids.json', JSON.stringify(ids)); }
for (const b of Pa.sedes()) {
  const povo = Pa.povo(b); if (out.povos[povo]) continue; const q = Pa.daPorta(b); if (!q) { console.log('FALHOU: sem sala do trono: ' + povo); process.exit(1); }
  const cam = new THREE.PerspectiveCamera(q.f, 16 / 9, 0.08, 500); cam.position.set(...q.e); cam.lookAt(...q.a); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
  const foto = p => { const v = new THREE.Vector3(...p).project(cam); return [r4((v.x + 1) / 2), r4((1 - v.y) / 2)]; }, fundo = p => -new THREE.Vector3(...p).applyMatrix4(cam.matrixWorldInverse).z;
  const [dia, noite] = ditas[povo] || [Pa.sol(b, 'trono'), Pa.NOITE], fogo = [];
  for (const i of q.s.itens) { const o = DOS_POVOS[povo] || {}, C = i.kind in o ? o[i.kind] : CHAMA[i.kind]; if (!C) continue; const p = q.w(i.x + Math.sign(i.x) * (C[3] || 0), i.y + C[0], i.z), z = fundo(p), [x, y] = foto(p); if (z > 0.5 && x > 0 && x < 1 && y > 0 && y < 1) fogo.push([x, y, r4(C[1] / (z * Math.tan(q.f * Math.PI / 360) * 2)), C[2]]); }
  out.povos[povo] = { dia, noite, trono: foto(q.w(...q.t)), fogo };
  console.log(povo, '#' + b.id, 'sala', [q.s.W, q.s.D, q.s.H].map(r4).join(' × '), 'trono', JSON.stringify(out.povos[povo].trono), 'horas', dia, noite, 'chamas', JSON.stringify(fogo));
}
fs.mkdirSync(PASTA, { recursive: true }); fs.writeFileSync(path.join(PASTA, 'fotos.json'), JSON.stringify(out, null, 1)); console.log('gravado ' + path.join(PASTA, 'fotos.json'));
