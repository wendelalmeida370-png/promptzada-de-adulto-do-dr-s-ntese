// pontas — nenhum ponto do mundo desenhado sem direção (L-2639). Um ponto cuja normal é zero (a ponta de um cone armado em
// anéis: todos os vizinhos são o mesmo ponto) vira «não é um número» na placa, e o triângulo inteiro sai preto, com um clarão em
// volta. Em Node, um minuto: todo tipo de prédio dos seis povos, de perto e de longe, pela malha que o próprio jogo monta; e a
// porta por onde toda forma entra (o Geo do realm3d.js), com a ponta de propósito.
//   node qa/visual/pontas.js [tipo,…] [povo,…]        (ONLY=p1,p2)
'use strict';
const path = require('path');
const F = require(path.join(__dirname, 'fidelidade-lib.js')); const { G, THREE } = F.load(); const R3 = G.Realm, B3 = G.Build3D;
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null, quer = p => !ONLY || ONLY.includes(p); let ruins = 0; const ok = (c, t) => { console.log((c ? '  ok    ' : '  FALHA ') + t); if (!c) ruins++; return c; };
const POVOS = (process.argv[3] || 'romano,grego,egipcio,asteca,nordico,classico').split(','), TIPOS = process.argv[2] ? process.argv[2].split(',') : Object.keys(G.BDEF);
// the points of a geometry with no direction, and the numbers that are none
function olha(g) { const at = g.attributes || {}; let sem = 0, nan = 0, n = 0; const N = at.normal && at.normal.array; if (N) { n = N.length / 3; for (let i = 0; i < N.length; i += 3) if (!(Math.hypot(N[i], N[i + 1], N[i + 2]) > 0.5)) sem++; }
  for (const k of Object.keys(at)) { const A = at[k].array; if (A instanceof Float32Array) for (let i = 0; i < A.length; i++) if (!Number.isFinite(A[i])) nan++; } return { sem, nan, n }; }

if (quer('p1')) { // the door itself: a cone of rings whose tip has no direction, a triangle that is a line
  R3.shapes(); const g = R3.Geo(), n = 8, pos = [], nor = []; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, b = (i + 1) / n * Math.PI * 2; const p = [[0, 1, 0], [Math.sin(a), 0, Math.cos(a)], [Math.sin(b), 0, Math.cos(b)]]; p.forEach((q, k) => { pos.push(...q); const l = Math.SQRT2; nor.push(...(k ? [q[0] / l, 1 / l, q[2] / l] : [0, 0, 0])); }); }
  const antes = olha({ attributes: { normal: { array: new Float32Array(nor) } } }).sem; g.put({ attributes: { position: { array: new Float32Array(pos) }, normal: { array: new Float32Array(nor) } }, index: null }, new THREE.Matrix4(), '#c8a85a'); g.tri([0, 0, 0], [1, 0, 0], [2, 0, 0], '#ffffff'); const q = g.build(true); const d = olha(q), N = q.attributes.normal.array;
  ok(antes === n && d.sem === 0 && d.nan === 0, `p1 a porta: a ponta de um cone chega sem direção em ${antes} triângulos e sai com a deles (${d.sem} sem)`);
  let fora = 0; for (let i = 0; i < n; i++) { const a = (i + 0.5) / n * Math.PI * 2; if (N[i * 9] * Math.sin(a) + N[i * 9 + 2] * Math.cos(a) > 0.4 && N[i * 9 + 1] > 0.4) fora++; } ok(fora === n, `p1 e olha para fora e para cima, cada uma do seu lado (${fora} de ${n})`); }

if (quer('p2')) { let casas = 0, pontos = 0, mal = 0; const maus = new Map(), t0 = Date.now(); // every type of building of every people, as the game builds it: near, and from afar
  for (const povo of POVOS) for (const t of TIPOS) { if (!G.BDEF[t]) continue; F.blank(); let b; try { b = F.put(t, povo, 41); } catch (e) { b = null; } if (!b) continue; const L = []; try { const r = B3.nearGeo(b.x, b.y, 1); for (const k of ['solid', 'glass', 'plants', 'water']) if (r && r[k]) L.push(['perto/' + k, r[k]]); const lg = B3.farGeo(b.x, b.y, 1); if (lg) L.push(['longe', lg]); } catch (e) { mal++; maus.set(`${povo} ${t}: ${e.message.split('\n')[0]}`, 1); continue; }
    casas++; for (const [k, g] of L) { const d = olha(g); pontos += d.n; if (d.sem || d.nan) { mal++; maus.set(`${povo} ${t} ${k}: ${d.sem} sem direção, ${d.nan} que não são número`, 1); } if (g.dispose) g.dispose(); } }
  ok(!mal && casas > 60, `p2 ${casas} prédios dos seis povos, de perto e de longe: ${(pontos / 1e6).toFixed(2)} milhões de pontos, todos com direção e todo número um número (${Math.round((Date.now() - t0) / 1000)} s)`); for (const q of [...maus.keys()].slice(0, 12)) console.log('        ' + q); }

console.log(ruins ? `FALHOU: ${ruins}` : 'PASSOU | pontas | nenhum ponto do mundo desenhado sem direção'); process.exit(ruins ? 1 : 0);
