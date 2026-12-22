// sala: as salas nobres (js/sala3d.js — o kit K e a vida de um interior aberto) provadas em Node, sem placa: as receitas de um povo sobre o
// salão de palácios de verdade, nos quatro lados em que um palácio olha a rua, com um pacote de prova feito aqui (as faixas, os ladrilhos, os
// murais e os modelos com os nomes e as medidas de js/nobre-<povo>.js, em caixas) — e, se o pacote do povo existe, com ele.
//   node qa/visual/sala.js            (< 1 min)      env: ONLY=v1,v4  WORLD=mega  ID=29159  POVO=grego  PACOTE=PASTA (um pacote fora de js/)
//   v1 nada dentro de uma abertura; v2 nada da casca à vista (os cantos, as emendas, o encontro com o teto e o chão); v3 a figura na sua
//   medida (±15 %, sem esticar); v4 nada além das folgas da lei 1 onde um corpo anda; v5 os triângulos, as chamadas e a fatia no orçamento;
//   v6 a vida: a troca num quadro só, as peças que a receita desenha fora da mobília, tudo devolvido; v7 a sala sem receita como antes; a
//   receita que quebra é contada e o interior fica
const fs = require('fs'), path = require('path'); process.chdir(path.join(__dirname, '..', '..'));
const T = require('./tres-node.js'); const { G, M, THREE } = T.load({ extra: [] }); const Sa = G.Sala3D, N = G.Nobre3D, Sp = G.Space;
const POVO = process.env.POVO || 'grego', WORLD = process.env.WORLD || 'mega', ID = +(process.env.ID || 29159); const ONLY = process.env.ONLY ? new Set(process.env.ONLY.split(',')) : null; const quer = k => !ONLY || ONLY.has(k);
const fails = [], ok = (k, c, t) => { console.log(`${c ? '  ok   ' : '  FALHA'} ${k} ${t}`); if (!c) fails.push(`${k} ${t}`); };

// ------------------------------ the pack ------------------------------
const b64 = a => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64');
function caixa(b) { const g = new THREE.BoxGeometry(1, 1, 1), n = g.attributes.position.count, P = new Uint16Array(n * 3), O = new Int8Array(n * 2), U = new Uint16Array(n * 2); for (let i = 0; i < n; i++) { for (let a = 0; a < 3; a++) P[i * 3 + a] = g.attributes.position.array[i * 3 + a] > 0 ? 65535 : 0; const q = [0, 1, 2].map(a => g.attributes.normal.array[i * 3 + a]); let x = q[0], y = q[1]; if (q[2] < 0) { x = 1; y = 1; } O[i * 2] = x * 127; O[i * 2 + 1] = y * 127; U[i * 2] = g.attributes.uv.array[i * 2] * 65535; U[i * 2 + 1] = g.attributes.uv.array[i * 2 + 1] * 65535; }
  return { nv: n, nt: 12, p: b64(P), n: b64(O), t: b64(U), ub: [0, 0, 1, 1], i: b64(new Uint16Array(g.index.array)) }; }
function pacoteDeProva() {
  const faixas = { rodape: 0.24, moldura: 0.16, meandro: 0.32, denticulo: 0.3, cornija: 0.42, ovos: 0.12, arquitrave: 0.5, batente: 0.3, degrau: 0.15, 'borda-ondas': 0.3, 'borda-flores': 0.6, friso: 1 }; const tot = Object.values(faixas).reduce((a, h) => a + h + 0.02, 0); let v = 0; const trims = {};
  for (const k in faixas) { trims[k] = { set: 'faixas', v: [v / tot, (v + faixas[k]) / tot], h: faixas[k], len: k === 'friso' ? 7.2 : 4 }; v += faixas[k] + 0.02; }
  const cx = { 'coluna-base': [-0.42, 0, -0.42, 0.42, 0.45, 0.42], 'coluna-fuste': [-0.4, 0, -0.4, 0.4, 1, 0.4], 'coluna-capitel': [-0.5, 0, -0.45, 0.5, 0.75, 0.45], trono: [-0.6, 0, -0.5, 0.6, 2.5, 0.5], escabelo: [-0.25, 0, -0.175, 0.25, 0.16, 0.175], estatua: [-0.45, 0, -0.9, 0.45, 1.9, 0.9], braseiro: [-0.35, 0, -0.35, 0.35, 1.1, 0.35], lampadario: [-0.22, 0, -0.22, 0.22, 1.6, 0.22], 'banco-corte': [-0.55, 0, -0.21, 0.55, 0.45, 0.21], edicula: [-2.3, 0, 0, 2.3, 6, 0.35], 'mesa-conselho': [-3, 0, -0.65, 3, 0.78, 0.65], 'cadeira-alta': [-0.3, 0, -0.3, 0.3, 1.4, 0.3] };
  const modelos = {}; for (const k in cx) modelos[k] = { set: 'moveis', box: cx[k], lod: [caixa(cx[k]), caixa(cx[k])] };
  const tiles = { ortostato: [2.4, 1.1], reboco: [2.4, 1.6], marmore: [1.6, 1.6], caixao: [1.4, 1.4], seixo: [1.6, 1.6] }, murais = { emblema: [3.2, 3.2], 'painel-trono': [3, 3.4] }; const tex = { faixas: {}, moveis: {} }, t2 = {}, m2 = {};
  for (const k in tiles) { tex[k] = {}; t2[k] = { set: k, m: tiles[k] }; } for (const k in murais) { tex[k] = {}; m2[k] = { set: k, uv: [0, 0, 1, 1], m: murais[k] }; } for (const k in tex) tex[k] = { w: 1024, h: 1024 };
  return { v: 1, tex, modelos, trims, tiles: t2, murais: m2 };
}
const PASTA = process.env.PACOTE || 'js'; const arqs = fs.readdirSync(PASTA).filter(f => new RegExp(`^nobre-${POVO}(-.*)?\\.js$`).test(f)); if (arqs.length) for (const f of arqs) (0, eval)(fs.readFileSync(path.join(PASTA, f), 'utf8')); else N.receive(POVO, pacoteDeProva()); console.log(`o pacote: ${arqs.length ? arqs.join(', ') : 'o de prova'}`);
N.init(THREE, { Q: () => ({ nobre: 2, detail: 1, aniso: 1 }), renderer: () => null });
const MATS = new Map(); N.mat = (p, s, o) => { const k = s + JSON.stringify(o); let m = MATS.get(k); if (!m) MATS.set(k, m = new THREE.MeshStandardMaterial()); m.userData = { set: s, corte: o.corte }; return m; }; N.want = N.ready = p => p === POVO; N.on = () => true; N.nivel = () => 2;
const MOD = Object.assign({}, G.modErr);

// ------------------------------ the rooms ------------------------------
M.pronto(WORLD); const S0 = G.S, b = S0.buildings.get(ID); if (!b || Sa.povoDe(b) !== POVO) { console.log(`FALHOU | sala | o prédio ${ID} do mundo ${WORLD} não é do povo ${POVO}`); process.exit(1); }
const vira = (q, lado) => { if (q.ip.s === lado) return true; G.inSim++; try { const r = G.Interiors.renovate(q, { side: lado }); if (!r.ok) console.log(`  (${q.type}#${q.id}: a frente não vai para ${lado} — ${r.why})`); return r.ok; } finally { G.inSim--; } };
// (this palace turned to every side its lot lets it; a side it cannot look to, another people's palace that does — the same hall, the recipe on it)
const salas = [], casas = [b, ...[...S0.buildings.values()].filter(q => q.built && q !== b && /^(palacio|grande_palacio)$/.test(q.type) && Sp.planNow(q).levels[0].h > 6)];
for (const lado of ['E', 'S', 'N', 'W']) { const c = casas.find(q => vira(q, lado)); if (!c) { ok('v0', false, `nenhum palácio olha para ${lado}`); continue; }
  const p = Sp.planNow(c); for (const m of p.rooms.filter(q => Sa.receita(POVO, q.fn))) { const S = Sa.sala(c, p, m); const ob = Sa.obra(POVO, S, { prova: 1 }); Sa.receita(POVO, m.fn)(S, ob.K); while (!ob.anda(4)); salas.push({ nome: `${m.fn}/${lado}`, S, ob, p, m }); } }
console.log(`as salas: ${salas.map(q => `${q.nome} ${q.S.W.toFixed(1)}×${q.S.D.toFixed(1)}×${q.S.H.toFixed(1)}`).join(', ')}`);
// (every triangle of a room's own meshes: f(M, corners, uvs))
const cadaTri = (ob, f) => { for (const D of ob.dados || []) for (let i = 0; i < D.I.length; i += 3) { const a = D.I[i], c = D.I[i + 1], d = D.I[i + 2]; f(D, [a, c, d].map(k => [D.P[k * 3], D.P[k * 3 + 1], D.P[k * 3 + 2]]), [a, c, d].map(k => [D.U[k * 2], D.U[k * 2 + 1]]), a); } };
const pecaDe = (S, x, z, e) => S.itens.some(q => { const t = Math.abs(Math.sin(q.ry)) > 0.7, w = (t ? q.d : q.w) / 2 + e, d = (t ? q.w : q.d) / 2 + e; return Math.abs(x - q.x) < w && Math.abs(z - q.z) < d; });
const estrado = S => S.itens.find(q => /^estrado-trono/.test(q.kind));

if (quer('v1')) for (const { nome, S, ob } of salas) { let n = 0, onde = ''; const e = 0.015;
  cadaTri(ob, (D, P) => { for (const F of Object.values(S.lados)) { const q = P.map(p => { const x = p[0] - F.o[0], z = p[2] - F.o[1]; return [x * F.u[0] + z * F.u[1], p[1], x * F.n[0] + z * F.n[1]]; }); if (Math.min(...q.map(c => c[2])) > 0.3 || Math.max(...q.map(c => c[2])) < -1) continue;
      for (const v of F.vaos) { if (Math.max(...q.map(c => c[1])) < 0.03) continue; for (const [a, c] of [[1 / 3, 1 / 3], [0.6, 0.2], [0.2, 0.6], [0.2, 0.2], [0.02, 0.02], [0.96, 0.02], [0.02, 0.96]]) { const g = [0, 1, 2].map(k => q[0][k] * (1 - a - c) + q[1][k] * a + q[2][k] * c); if (g[0] > v.u0 + e && g[0] < v.u1 - e && g[1] > v.y0 + e && g[1] < v.y1 - e && g[2] < 0.3) { n++; onde = `${D.set} no ${F.lado}, u ${g[0].toFixed(2)} y ${g[1].toFixed(2)} s ${g[2].toFixed(2)}`; break; } } } } });
  ok('v1', !n, `${nome}: nada dentro das ${Object.values(S.lados).reduce((a, F) => a + F.vaos.length, 0)} aberturas${n ? ` — ${n} triângulos (${onde})` : ''}`); }

// (from many eyes in the room, to every place of the walls, the ceiling and the floor: the first thing met is the noble room's, before the shell)
if (quer('v2')) for (const { nome, S, ob } of salas.filter((q, k) => /^trono/.test(q.nome) || k < 2)) { const g = []; for (const c of ob.grp.children) { if (!c.isMesh && !c.isInstancedMesh) continue; const m = c.isInstancedMesh ? null : new THREE.Mesh(c.geometry, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); if (m) { m.updateMatrixWorld(); g.push(m); } }
  const alvo = []; for (const F of Object.values(S.lados)) { if (F.aberto) continue; for (let y = 0.02; y < S.H - 0.01; y += 0.083) for (const u of [-F.len / 2 + 0.004, -F.len / 2 + 0.05, -F.len / 2 + 1.13, 0.37, F.len / 2 - 0.71, F.len / 2 - 0.05, F.len / 2 - 0.004]) if (!F.vaos.some(v => u > v.u0 - 0.02 && u < v.u1 + 0.02 && y > v.y0 - 0.02 && y < v.y1 + 0.02)) alvo.push([F.o[0] + F.u[0] * u, y, F.o[1] + F.u[1] * u, F.lado]); }
  for (let x = -S.W / 2 + 0.02; x < S.W / 2; x += 0.61) for (let z = -S.D / 2 + 0.02; z < S.D / 2; z += 0.53) { alvo.push([x, S.H - 0.001, z, 'teto'], [x, 0.0125, z, 'chão']); }
  const R = new THREE.Raycaster(), O = new THREE.Vector3(), D = new THREE.Vector3(); let n = 0, onde = ''; const olhos = [[0, 1.65, S.D * 0.3], [S.W * 0.3, 1.65, -S.D * 0.2], [-S.W * 0.33, 3.2, S.D * 0.1]];
  alvo.forEach((a, k) => { const e = olhos[k % 3]; O.set(...e); D.set(a[0] - e[0], a[1] - e[1], a[2] - e[2]); const L = D.length(); D.divideScalar(L); R.set(O, D); R.far = L + 0.01; if (!R.intersectObjects(g, false).length) { O.x += 0.0017; O.y += 0.0013; R.set(O, D); if (R.intersectObjects(g, false).length) return; n++; // (a ray along the very line two triangles meet at may slip between them)
      onde = `${a[3]} (${a.slice(0, 3).map(q => q.toFixed(2))})`; } });
  ok('v2', !n, `${nome}: de ${alvo.length} olhadas, nenhuma acha a casca${n ? ` — ${n} acham (${onde})` : ''}`); }

if (quer('v3')) for (const { nome, S, ob } of salas) { let area = 0, fora = 0, pior = {}; const P0 = N.pack(POVO); const TR = Object.entries(P0.trims);
  cadaTri(ob, (D, P, U) => { const a = P[1].map((q, k) => q - P[0][k]), c = P[2].map((q, k) => q - P[0][k]); const X = [a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0]], A = Math.hypot(...X) / 2; if (A < 0.004) return; const t = Object.entries(P0.tiles).find(q => q[1].set === D.set); let mu, mv, nm;
    if (t) { [mu, mv] = t[1].m; nm = t[0]; } else { const v = (U[0][1] + U[1][1] + U[2][1]) / 3; const r = TR.find(q => q[1].set === D.set && v >= q[1].v[0] - 1e-4 && v <= q[1].v[1] + 1e-4); if (!r) return; mu = r[1].len; mv = r[1].h / (r[1].v[1] - r[1].v[0]); nm = r[0]; }
    // (the coffers are fitted to the room: square, their size near the picture's.) (metres of the wall a metre of the picture takes, along it and across: the two axes of the picture on the triangle)
    const u1 = U[1][0] - U[0][0], v1 = U[1][1] - U[0][1], u2 = U[2][0] - U[0][0], v2 = U[2][1] - U[0][1], d = u1 * v2 - u2 * v1; if (Math.abs(d) < 1e-9) return; const du = a.map((q, k) => (q * v2 - c[k] * v1) / d), dv = a.map((q, k) => (c[k] * u1 - q * u2) / d); const eu = Math.hypot(...du) / mu, ev = Math.hypot(...dv) / mv;
    // (an edge turned back to the wall — a hand wide at most — shows its picture's last line drawn out: of one colour, never a figure)
    const lu = Math.max(...U.map(q => q[0])) - Math.min(...U.map(q => q[0])), lv = (Math.max(...U.map(q => q[1])) - Math.min(...U.map(q => q[1]))) * mv; if ((lu * mu < 0.012 || lv < 0.012) && Math.min(eu, ev, 1e9) >= 0 && Math.min(Math.hypot(...a), Math.hypot(...c), Math.hypot(...a.map((q, k) => q - c[k]))) < 0.2) return;
    area += A; const med = t && nm !== 'caixao' ? Math.max(eu, 1 / eu, ev, 1 / ev) : Math.max(eu / ev, ev / eu); if (med > 1.15) { fora += A; pior[nm] = Math.max(pior[nm] || 0, med); } });
  ok('v3', fora < area * 0.02, `${nome}: ${(100 - fora / area * 100).toFixed(1)} % de ${area.toFixed(0)} m² na medida da figura${Object.keys(pior).length ? ` (fora: ${Object.entries(pior).map(q => `${q[0]} ×${q[1].toFixed(2)}`).join(', ')})` : ''}`); }

if (quer('v4')) for (const { nome, S, ob } of salas) { let n = 0, onde = ''; const E = estrado(S); const livre = (x, y, z, q) => { if (y > 2.6 || y < 0.034 || pecaDe(S, x, z, 0.13)) return; const F = Math.min(S.W / 2 - Math.abs(x), S.D / 2 - Math.abs(z)); const faixa = z < (E ? E.z + E.d / 2 : -S.D / 2 + 0.6) && Math.abs(x) < 2.4; if (F > (faixa ? 0.6 : 0.125)) { n++; onde = `${q} em (${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)})`; } };
  for (const D of ob.dados) for (let i = 0; i < D.P.length; i += 3) livre(D.P[i], D.P[i + 1], D.P[i + 2], D.set);
  const m = new THREE.Matrix4(), v = new THREE.Vector3(); for (const c of ob.grp.children) if (c.isInstancedMesh) { c.geometry.computeBoundingBox(); const B = c.geometry.boundingBox; for (let k = 0; k < c.count; k++) { c.getMatrixAt(k, m); for (const x of [B.min.x, B.max.x]) for (const y of [B.min.y + 0.05, B.max.y]) for (const z of [B.min.z, B.max.z]) { v.set(x, y, z).applyMatrix4(m); livre(v.x, v.y, v.z, c.name); } } }
  ok('v4', !n, `${nome}: nada além das folgas onde um corpo anda${n ? ` — ${n} pontos (${onde})` : ''}`); }

if (quer('v5')) { for (const { nome, S, ob } of salas) ok('v5', ob.custo.chamadas <= 45 && ob.custo.tri <= 350000, `${nome}: ${ob.custo.chamadas} chamadas, ${Math.round(ob.custo.tri)} triângulos`);
  // (a slice: as long as the kit is told, and the one piece of work it is in when the time is up. That piece, with the code warm, in the
  // processor's own time — the clock's counts what the machine gives to others: T-2401)
  const q = salas[salas.length - 2] || salas[0]; let pior = 1e9, soma = 0; for (let k = 0; k < 6; k++) { const ob = Sa.obra(POVO, q.S, {}); Sa.receita(POVO, q.m.fn)(q.S, ob.K); let m = 0, t = 0; while (!ob.pronto) { const c = process.cpuUsage(); ob.anda(0); const d = process.cpuUsage(c), u = (d.user + d.system) / 1000; m = Math.max(m, u); t += u; } if (m < pior) { pior = m; soma = t; } ob.larga(); } ok('v5', pior < 5, `o salão inteiro em ${soma.toFixed(0)} ms de trabalho, o pedaço maior ${pior.toFixed(1)} ms`); }

// ------------------------------ the life ------------------------------
if (quer('v6')) { const p = Sp.planNow(b); let vivas = 0; const feitas = new Set(); const grp = new THREE.Group(); const o = { b, p, grp, shade: m => { m.castShadow = true; m.layers.enable(6); }, lod: 0, itemsDue: false };
  let q = 0; while (Sa.due(o) && q < 2000) { Sa.make(o); q++; if (o.sala) break; } ok('v6', !!(o.salaN && o.salaN.inteira) && !o.sala && o.itemsDue && !grp.children.length, `feita em ${q} quadros, fora da vista, e a mobília pedida de novo`);
  const it = p.items.find(i => o.salaN && o.salaN.toma.has(i.id)); ok('v6', !!it && Sa.owns(o, it), `a peça da receita (${it && it.kind}) sai da mobília no mesmo quadro`); Sa.entra(o); ok('v6', !!o.sala && !o.salaN && grp.children.length === 1 && !Sa.due(o), 'a troca: a nova dentro, nada mais a fazer');
  const meshes = []; grp.traverse(c => { if (c.isMesh && !/facho/.test(c.name)) meshes.push(c); }); ok('v6', meshes.every(m => m.layers.isEnabled(6) && m.receiveShadow && m.geometry.attributes.color), `as ${meshes.length} malhas na camada das luzes de dentro, com a sombra e a cor do vértice`);
  const soltas = meshes.filter(m => m.castShadow).map(m => m.name), tri1 = o.sala.obras.reduce((a, ob) => a + ob.custo.tri, 0); o.lod = 1; for (const ob of o.sala.obras) ob.nivel(1); const tri2 = o.sala.obras.reduce((a, ob) => a + ob.custo.tri, 0); ok('v6', tri2 <= tri1 && soltas.length > 0, `de longe ${Math.round(tri2)} triângulos, de perto ${Math.round(tri1)}; ${soltas.length} malhas dão sombra`);
  for (const ob of o.sala.obras) for (const g of ob.geos) { vivas++; g.addEventListener('dispose', () => { feitas.add(g); }); } Sa.drop(o); ok('v6', feitas.size === vivas && !grp.children.length && !o.sala, `ao fechar, as ${vivas} formas devolvidas e nada fica no interior`); }

if (quer('v7')) { const outro = [...S0.buildings.values()].find(q => q.built && q.ip && Sa.povoDe(q) !== POVO && /^(paco|palacio|grande_palacio)$/.test(q.type)); if (outro) { const o = { b: outro, p: Sp.planNow(outro), grp: new THREE.Group(), lod: 0 }; ok('v7', !Sa.due(o) && !o.p.items.some(i => Sa.owns(o, i)), `o ${outro.type} de outro povo (${Sa.povoDe(outro)}), sem receita, fica como antes`); }
  const R = Sa.receita(POVO, 'trono'); const err = console.error; console.error = () => {}; try { Sa.estilo(POVO, { trono: () => { throw new Error('de propósito'); } }); const o = { b, p: Sp.planNow(b), grp: new THREE.Group(), lod: 0 }; Sa.make(o); const n = (G.modErr.Sala3D || 0) - (MOD.Sala3D || 0); ok('v7', n === 1 && !o.sala && !o.salaN && !Sa.due(o), 'a receita que quebra é contada uma vez, e o interior de antes fica'); G.modErr.Sala3D -= 1; } finally { console.error = err; Sa.estilo(POVO, { trono: R }); } }
const novo = Object.entries(G.modErr).filter(q => q[1] > (MOD[q[0]] || 0)); ok('fim', !novo.length, `nenhum erro de módulo${novo.length ? ' — ' + JSON.stringify(novo) : ''}`);
for (const { ob, nome } of salas) if (ob.falta.size) console.log(`  (falta no pacote, ${nome}: ${[...ob.falta].join(', ')})`);
console.log(fails.length ? `FALHOU | sala | ${fails.length}\n${fails.join('\n')}` : 'PASSOU | sala | as salas nobres: o kit e a vida delas'); process.exit(fails.length ? 1 : 0);
