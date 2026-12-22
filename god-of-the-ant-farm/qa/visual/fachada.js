// fachada: a prova da fachada nobre em Node (js/fachada3d.js, planos/vitrine.md §7, D-1231 a D-1234) — sem navegador, < 1 min.
//   f1  o F dos seis povos, nos dois palácios, virado para os quatro lados: as faces fecham a volta do corpo e do pátio, olham para fora,
//       os cantos se acham; as aberturas são as da casca que a planta dá, no lugar delas; as colunas, os degraus e os portais, os da forma
//   f2  a vida de uma fachada com o quarteirão que se refaz atrasado: em todo quadro, ou as peças de antes ou as nobres — nunca as duas,
//       nunca nenhuma —, ao chegar, ao mudar o que ela tira, ao mudar de nível, ao ir embora; duas no máximo; a folha some com o dentro aberto
//   f3  nada sobra na cena depois do clear, do mundo novo e do prédio que some; toda forma feita é devolvida
//   f4  sem fachada o desenho do quarteirão é o mesmo de antes, vértice por vértice; a parada do olho (stoneAt) não muda com ela
//   f5  as receitas `fora` que existirem, com o seu pacote: nada falta, e o orçamento (160 mil triângulos de perto, 40 mil no segundo nível)
//   f6  os fogos da entrada (K.fogo, D-1285): a bacia que a receita põe arde de noite, com alguém acordado no palácio e lenha do povo — e só
//       assim —, no lugar dela, virada para os quatro lados; some com a fachada
//   node qa/visual/fachada.js [PASTA_DO_JOGO]     (com a pasta, as receitas e os pacotes dela: para um ateliê) — ONLY=f1,f2
'use strict';
const fs = require('fs'), path = require('path'); const F0 = require('./fidelidade-lib.js'); const { G, THREE, scene } = F0.load(); const JOGO = path.resolve(process.argv[2] || path.join(__dirname, '..', '..'));
const B3 = G.Build3D, Fa = G.Fachada3D, Sa = G.Sala3D, N = G.Nobre3D, T = G.Space.TILE; const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const agora = () => Number(process.hrtime.bigint()) / 1e6;
const POVOS = ['grego', 'egipcio', 'romano', 'asteca', 'nordico', 'classico'], LADOS = ['S', 'E', 'N', 'W']; let ruins = 0; const t00 = agora();
const ok = (c, m) => { if (!c) { ruins++; if (ruins < 40) console.log('  FALHOU ' + m); } return c; }; const parte = (k, titulo, f) => { if (ONLY && !ONLY.includes(k)) return; const n = ruins, t = agora(); const r = f(); console.log(`${ruins === n ? 'ok    ' : 'FALHOU'} ${k} ${titulo} — ${r} (${((agora() - t) / 1000).toFixed(1)} s)`); };
// (a palace by hand, its lot of the degree's size, its front to a side)
const LOTE = { palacio: 6, grande_palacio: 8, palacio_colossal: 10 }; let ID = 100;
function poe(tipo, povo, s, x, y) { const n = LOTE[tipo], D = G.BDEF[tipo], w = D.w, h = D.h, In = G.Interiors; D.w = D.h = n; try { const b = F0.put(tipo, povo, ID++, { x: x === undefined ? 20 : x, y: y === undefined ? 20 : y, record: false });
  b.ip = { v: In.REC_V, f: 'forma.palacio', r: 0, t: tipo, u: In.TYPES[tipo].use, s, o: (1 << n) - 1, c: povo, e: 3, k: 'ae', cl: povo === 'egipcio' ? 'q' : 't', fl: 0, d: 1, w: 1, pw: 0, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0, n }; return b; } finally { D.w = w; D.h = h; } } // (its record by hand: the founding would try every family's plan)
const mundo = (F, p) => { const c = Math.cos(F.yaw), s = Math.sin(F.yaw); return [F.o[0] + p[0] * c + p[1] * s, F.o[2] - p[0] * s + p[1] * c]; };
const larga = q => { for (const k in q) if (q[k] && q[k].dispose) q[k].dispose(); };

parte('f1', 'o F dos palácios, seis povos, quatro lados', () => {
  let faces = 0, vaos = 0; for (const tipo of ['palacio', 'grande_palacio', 'palacio_colossal']) for (const povo of POVOS) for (const s of LADOS) {
    F0.blank(); const b = poe(tipo, povo, s), nm = `${tipo} ${povo} ${s}`; const F = Fa.fora(b); if (!ok(F, nm + ': sem F')) continue; const S = B3.shellOf(b); ok(F.side === s, nm + ': virado para ' + F.side);
    // (the street's side: the way in of the shell in front of the middle, out in +z)
    { const e = S.entrance, w = mundo(F, [0, F.D / 2]); const d = { S: [0, 1], N: [0, -1], E: [1, 0], W: [-1, 0] }[s]; ok(Math.abs(w[0] - (F.o[0] + d[0] * F.D / 2)) < 0.01 && Math.abs(w[1] - (F.o[2] + d[1] * F.D / 2)) < 0.01, nm + ': o +z não é a rua'); ok(e.side === s, nm + ': a entrada da casca noutro lado'); }
    const R = S.shell.r, C = S.shell.court; const noCorpo = (X, Z) => { const x = X - b.x * T, z = Z - b.y * T; return x > R[0] && x < R[2] && z > R[1] && z < R[3] && !(C && x > C[0] && x < C[2] && z > C[1] && z < C[3]); };
    for (const k of [...F.corpo, ...F.patio]) { const V = F.lados[k]; faces++; for (const t of [-0.45, 0, 0.45]) { const q = d => mundo(F, [V.o[0] + V.u[0] * V.len * t + V.n[0] * d, V.o[1] + V.u[1] * V.len * t + V.n[1] * d]); ok(noCorpo(...q(-0.15)), `${nm}: ${k} sem parede atrás`);
        if (tipo !== 'palacio_colossal') ok(!noCorpo(...q(0.15)), `${nm}: ${k} olha para dentro`); }
      for (const j of [0, 1]) { const v = V.viz[j]; if (v) ok(F.lados[v].viz[1 - j] === k && F.lados[v].cantos[1 - j] === V.cantos[j], `${nm}: ${k} e ${v} não se acham no canto`); else ok(false, `${nm}: ${k} com uma ponta solta`); } }
    // (the shell's openings, turned into the frame: each one of F's, and F's outer ones no more than those)
    let casca = 0; for (const h of S.holes) { const w = S.byId.get(h.wall); if (h.kind !== 'janela') continue; const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), X = b.x * T + w.a[0] + (w.b[0] - w.a[0]) * h.at / L, Z = b.y * T + w.a[1] + (w.b[1] - w.a[1]) * h.at / L; const l = S.levels.find(q => q.lv === w.lv); casca++;
      const y = l.y + h.sill - F.risco.Hp; const ha = F.corpo.some(k => { const V = F.lados[k]; return V.vaos.some(v => { const q = mundo(F, [V.o[0] + V.u[0] * (v.u0 + v.u1) / 2, V.o[1] + V.u[1] * (v.u0 + v.u1) / 2]); return Math.hypot(q[0] - X, q[1] - Z) < w.t / 2 + 0.06 && Math.abs(v.y0 - y) < 0.02 && Math.abs(v.y1 - v.y0 - h.h) < 0.02 && Math.abs(v.u1 - v.u0 - h.w) < 0.02; }); }); ok(ha, `${nm}: a janela da casca em ${X.toFixed(1)}, ${Z.toFixed(1)} não está no F`); }
    const meus = F.corpo.reduce((a, k) => a + F.lados[k].vaos.filter(v => v.tipo === 'janela').length, 0); if (tipo !== 'palacio_colossal') ok(meus === casca, `${nm}: ${meus} janelas no F, ${casca} na casca`); vaos += meus;
    ok(F.degraus.length === F.risco.treads.length && F.escada, nm + ': os degraus'); ok(F.colunas.length === F.risco.cols.reduce((a, c) => a + c.pts.length, 0), nm + ': as colunas'); ok(F.roupa.ids.length === (/egipcio|asteca/.test(povo) ? 1 + 2 * F.risco.alas.length + (povo === 'asteca' ? 1 : 0) : 1), nm + ': as faixas pintadas na roupa: ' + F.roupa.ids.join(' ')); ok(F.portais.length > 0, nm + ': sem portal'); ok(F.telhados.length === (/egipcio|asteca/.test(povo) ? 0 : F.risco.alas.length), nm + ': os telhados');
    ok(Math.abs(Math.sqrt((F.o[0] - (b.x + b.w / 2) * T) ** 2 + (F.o[2] - (b.y + b.h / 2) * T) ** 2)) < 0.01, nm + ': fora do meio do lote'); ok(JSON.stringify(Fa.fora(b).lados) === JSON.stringify(F.lados), nm + ': o F muda de uma vez para outra'); }
  return `${faces} faces, ${vaos} janelas`;
});

// ------------------------------ a stand-in pack, and the town's chunk redrawn late ------------------------------
let gen = 1, liga = true; const REAL = {}; for (const k of ['on', 'nivel', 'gen', 'want', 'ready', 'trim', 'tile', 'mural', 'modelo', 'geo', 'mat']) REAL[k] = N[k];
let feitas = 0, soltas = 0; const BG = THREE.BufferGeometry; const conta = g => { feitas++; g.addEventListener('dispose', () => soltas++); return g; };
const RCT = Sa.receita, REC = new Map(); const geos = [0, 1].map(k => { const g = new THREE.CylinderGeometry(0.5, 0.5, 6, k ? 6 : 24); return g; });
function fingePacote() {
  N.on = () => liga; N.nivel = () => (liga ? 2 : 0); N.gen = () => gen; N.want = N.ready = () => liga; const m = new THREE.MeshBasicMaterial(); N.mat = () => m; N.trim = () => ({ set: 't', v: [0, 1], h: 0.3, len: 3 }); N.tile = () => ({ set: 't', m: [1, 1] }); N.mural = () => null;
  N.modelo = (p, n) => (n === 'coluna' || n === 'folha' ? { set: 't', box: [-0.5, -3, -0.5, 0.5, 3, 0.5], lod: [1, 1] } : null); N.geo = (p, n, l) => geos[l ? 1 : 0]; Sa.receita = (p, f) => (f === 'fora' ? REC.get(p) || null : RCT(p, f)); }
function devolve() { for (const k in REAL) N[k] = REAL[k]; Sa.receita = RCT; }
const R3 = G.Realm, camera = { position: { x: 0, y: 2, z: 0 } }; const RS = { scene: R3.scene, camera: R3.camera, three: R3.three }; const palco = new THREE.Scene(); R3.scene = () => palco; R3.camera = () => camera; R3.three = () => THREE;
const CH = 16; // (the town's chunks, drawn again as the realm's stream does it: when their signature is another — looked at some frames late)
function Quadra(bs) { const Q = { t: 0, ch: new Map(), feitos: 0 }; for (const b of bs) { const k = Math.floor(b.x / CH) + ',' + Math.floor(b.y / CH); if (!Q.ch.has(k)) Q.ch.set(k, { x: Math.floor(b.x / CH) * CH, y: Math.floor(b.y / CH) * CH, sig: null, P: null }); }
  Q.passo = atraso => { Q.t++; if (Q.t % atraso) return; for (const c of Q.ch.values()) { const s = B3.sig(c.x, c.y, CH); if (s === c.sig) continue; c.sig = s; const g = B3.nearGeo(c.x, c.y, CH); c.P = g.solid ? g.solid.attributes.position.array.slice() : new Float32Array(0); larga(g); Q.feitos++; } };
  // (is there a plain column there: a point of the picture at its capital's foot, by its place in the world)
  Q.tem = (X, Y, Z, r) => { for (const c of Q.ch.values()) { const P = c.P; for (let i = 0; P && i < P.length; i += 3) if (Math.abs(P[i + 1] - Y) < 0.02 && Math.hypot(P[i] - X, P[i + 2] - Z) < r) return true; } return false; };
  return Q; }
const nobreAli = (X, Z) => { let ha = false; palco.updateMatrixWorld(true); const M = new THREE.Matrix4(), v = new THREE.Vector3(); for (const g of palco.children) { if (!g.visible) continue; for (const m of g.children) if (m.isInstancedMesh && m.name === 'sala:coluna') for (let k = 0; k < m.count; k++) { m.getMatrixAt(k, M); v.setFromMatrixPosition(M).applyMatrix4(g.matrix); if (Math.hypot(v.x - X, v.z - Z) < 0.2) ha = true; } } return ha; };
const sigGrupo = g => { g.updateMatrixWorld && g.updateMatrixWorld(true); return g; };

parte('f2', 'chegar, mudar, abrir, ir embora: nunca as duas, nunca nenhuma', () => {
  fingePacote(); let quadros = 0, trocas = 0;
  for (const [povo, s] of [['grego', 'S'], ['romano', 'W'], ['asteca', 'E'], ['classico', 'N']]) {
    F0.blank(); Fa.clear(); const b = poe('palacio', povo, s), nm = `${povo} ${s}`; let modo = 1; REC.clear(); REC.set(povo, (F, K) => { const cs = modo === 1 ? F.colunas : F.colunas.slice(0, 2); K.toma(cs); K.toma(F.roupa); for (const c of cs) K.modelo('coluna', { p: [c.x, c.y + c.h / 2, c.z] }); for (const p of F.portais) K.folha('folha', { p: [p.x, p.y, p.z] }); });
    const F = Fa.fora(b); const cols = F.colunas.map(c => [...mundo(F, [c.x, c.z]), F.o[1] + c.y + c.h - 0.18, c.r * 2.1]); const Q = Quadra([b]); Q.passo(1);
    const frente = F.yaw, longe = d => { camera.position.x = F.o[0] + Math.sin(frente) * (12 + d); camera.position.z = F.o[2] + Math.cos(frente) * (12 + d); };
    const roda = (n, atraso, q) => { for (let k = 0; k < n; k++) { Q.passo(atraso); Fa.tick(1 / 30, { X: camera.position.x, Z: camera.position.z }); quadros++; if (q) q(k); if (k % 3) continue; cols.forEach((c, i) => { const a = Q.tem(c[0], c[2], c[1], c[3]), n2 = nobreAli(c[0], c[1]); ok(a !== n2, `${nm} quadro ${k}: a coluna ${i} ${a ? 'duas vezes' : 'nenhuma vez'}`); }); } };
    longe(90); roda(20, 3); ok(!palco.children.length, nm + ': feita de longe'); longe(50); roda(60, 7); ok(palco.children.length === 2, nm + ': não chegou'); ok(Fa.info()[0].nivel === 1, nm + ': de longe no nível de perto'); ok(!Fa.busy(), nm + ': ainda ocupada');
    const nv = () => palco.children.flatMap(g => g.children).find(m => m.name === 'sala:coluna').geometry; ok(nv() === geos[1], nm + ': a forma de longe'); longe(10); roda(8, 7); ok(nv() === geos[0], nm + ': a forma de perto'); longe(29); roda(4, 7); ok(nv() === geos[0], nm + ': sem folga entre os níveis');
    const folha = () => palco.children.some(g => g.visible && g.children.some(m => m.name === 'sala:folha')); ok(folha(), nm + ': sem a folha'); const ab = B3.isOpen, pn = Sa.penduradas; B3.isOpen = () => true; roda(1, 7); ok(folha(), nm + ': a folha da fachada foi embora antes de a de dentro pender'); Sa.penduradas = () => true; roda(1, 7); ok(!folha(), nm + ': a folha com o dentro aberto'); B3.isOpen = ab; Sa.penduradas = pn; roda(1, 7); ok(folha(), nm + ': a folha não voltou');
    const n0 = Q.feitos; modo = 2; gen++; roda(70, 5); ok(Q.feitos === n0 + 1, `${nm}: ${Q.feitos - n0} vezes o quarteirão ao mudar o que ela tira`); const n1 = Q.feitos; gen++; roda(40, 5); ok(Q.feitos === n1, nm + ': o quarteirão refeito sem mudar o que ela tira');
    longe(64); roda(30, 5); ok(palco.children.length === 2, nm + ': largada dentro da folga'); longe(80); roda(60, 9); ok(!palco.children.length && !Fa.info().length, nm + ': não foi embora'); trocas += Q.feitos;
    longe(20); roda(60, 7); liga = false; roda(60, 7); ok(!palco.children.length, nm + ': fica na qualidade sem a arte nobre'); liga = true; }
  // (three of them about the eye: two; and the one of the farthest never)
  F0.blank(); Fa.clear(); REC.clear(); const tres = [poe('palacio', 'grego', 'S', 16, 16), poe('palacio', 'grego', 'S', 24, 16), poe('palacio', 'grego', 'S', 33, 16)]; REC.set('grego', (F, K) => { K.toma(F.colunas); for (const c of F.colunas) K.modelo('coluna', { p: [c.x, c.y, c.z] }); });
  const Q = Quadra(tres); Q.passo(1); camera.position.x = 23 * T; camera.position.z = 24 * T; for (let k = 0; k < 90; k++) { Q.passo(5); Fa.tick(1 / 30, { X: camera.position.x, Z: camera.position.z }); } ok(Fa.info().length === 2 && Fa.info().every(q => q.id !== tres[2].id && q.mostra), 'três palácios: ' + JSON.stringify(Fa.info().map(q => q.id)));
  devolve(); return `${quadros} quadros, ${trocas} vezes o quarteirão desenhado`;
});

parte('f3', 'nada sobra', () => {
  fingePacote(); F0.blank(); Fa.clear(); REC.clear(); const f0 = feitas, s0 = soltas; const obra = Sa.obra; Sa.obra = (p, S, o) => { const ob = obra(p, S, o), l = ob.larga; ob.larga = () => { for (const g of ob.geos) conta(g); l(); ob.solta = true; }; TODAS.push(ob); return ob; }; const TODAS = [];
  REC.set('grego', (F, K) => { K.toma(F.colunas); for (const k of F.corpo) K.parede(k, { tile: 'x' }); for (const k of F.podio) K.parede(k, { tile: 'x', ate: F.lados[k].h }); });
  const roda = (Q, n) => { for (let k = 0; k < n; k++) { Q.passo(4); Fa.tick(1 / 30, { X: camera.position.x, Z: camera.position.z }); } };
  for (const como of ['clear', 'mundo', 'prédio']) { const b = poe('palacio', 'grego', 'S'); camera.position.x = 23 * T; camera.position.z = 29 * T; const Q = Quadra([b]); roda(Q, 60); ok(palco.children.length === 2, como + ': não chegou'); ok(palco.children[0].children.length > 0, como + ': vazia');
    if (como === 'clear') Fa.clear(); else if (como === 'mundo') F0.blank(); else { F0.drop(b); roda(Q, 1); } ok(!palco.children.length && !Fa.info().length, como + ': sobrou na cena'); if (como === 'clear') F0.drop(b); }
  Sa.obra = obra; ok(TODAS.length && TODAS.every(o => o.solta), 'uma obra não foi devolvida'); ok(feitas > f0 && feitas - f0 === soltas - s0, `${feitas - f0} formas feitas, ${soltas - s0} devolvidas`); devolve(); return `${TODAS.length} obras, ${feitas - f0} formas devolvidas`;
});

parte('f4', 'sem fachada, o de antes; e o que é sólido não muda', () => {
  fingePacote(); let n = 0; const arr = b => { const g = B3.nearGeo(b.x, b.y, 1); const a = [g.solid.attributes.position.array.slice(), g.solid.attributes.color.array.slice()]; larga(g); return a; }; const igual = (a, c) => a.every((v, i) => v.length === c[i].length && v.every((q, j) => q === c[i][j]));
  for (const povo of POVOS) { F0.blank(); Fa.clear(); REC.clear(); const b = poe('palacio', povo, 'E'); const antes = arr(b), topo = B3.tops.get(b.id); const F = Fa.fora(b); const pts = []; for (let k = 0; k < 400; k++) { const h = j => (G.hash(k, j, 5) % 1000) / 1000 - 0.5; const q = mundo(F, [h(1) * F.W, h(2) * F.D]); pts.push([q[0], F.o[1] + (h(3) + 0.5) * F.alto, q[1]]); } const pedra = () => pts.map(p => (B3.stoneAt(b, ...p) ? 1 : 0)).join(''); const p0 = pedra();
    REC.set(povo, (F2, K) => { K.toma(F2.telhados); K.toma(F2.degraus); K.toma(F2.itens); K.toma(F2.roupa); }); camera.position.x = F.o[0] + 30; camera.position.z = F.o[2]; for (let k = 0; k < 20; k++) Fa.tick(1 / 30, { X: 0, Z: 0 }); const com = arr(b); ok(com[0].length < antes[0].length, povo + ': nada saiu do quarteirão'); ok(B3.tops.get(b.id) >= topo - 1e-6, povo + ': o alto do prédio desceu sem o telhado'); ok(pedra() === p0, povo + ': o que para o olho mudou'); n += (antes[0].length - com[0].length) / 9;
    Fa.clear(); ok(igual(arr(b), antes), povo + ': o quarteirão não voltou a ser o de antes'); }
  devolve(); return `${Math.round(n / 6)} triângulos de antes tirados em média`;
});

parte('f5', 'as receitas `fora` e o seu orçamento', () => {
  const ditas = []; if (process.argv[2]) for (const p of POVOS) { const f = path.join(JOGO, 'js', `sala-${p}.js`); if (fs.existsSync(f)) (0, eval)(fs.readFileSync(f, 'utf8')); }
  N.init(THREE, R3); const m = new THREE.MeshBasicMaterial();
  for (const povo of POVOS) { if (!Sa.receita(povo, 'fora')) continue; for (const f of fs.readdirSync(path.join(JOGO, 'js')).filter(f => f === `nobre-${povo}.js` || f.startsWith(`nobre-${povo}-`)).sort((a, c) => a.length - c.length)) (0, eval)(fs.readFileSync(path.join(JOGO, 'js', f), 'utf8'));
    for (const tipo of ['palacio', 'grande_palacio', 'palacio_colossal']) for (const s of ['S', 'W']) { F0.blank(); const b = poe(tipo, povo, s); const q = [0, 1].map(lod => { const c = Fa.comeca(b, { lod, mat: () => m }); for (const ob of c.obras) while (!ob.anda(1000)); const r = { tri: c.obras.reduce((a, o) => a + o.custo.tri, 0), ch: c.obras.reduce((a, o) => a + o.custo.chamadas, 0), falta: c.obras.flatMap(o => [...o.falta]), toma: [...c.toma].sort().join(',') }; for (const o of c.obras) o.larga(); return r; });
      ok(!q[0].falta.length, `${povo} ${tipo}: falta ${q[0].falta.join(', ')}`); ok(q[0].toma === q[1].toma, `${povo} ${tipo}: tira outra coisa no segundo nível`); ok(q[0].tri <= 160000, `${povo} ${tipo}: ${Math.round(q[0].tri)} triângulos de perto (160 mil)`); ok(q[1].tri <= 40000, `${povo} ${tipo}: ${Math.round(q[1].tri)} no segundo nível (40 mil)`); if (s === 'S') ditas.push(`${povo} ${tipo} ${Math.round(q[0].tri / 1000)} mil / ${Math.round(q[1].tri / 1000)} mil, ${q[0].ch} chamadas`); } }
  return ditas.join('; ') || 'nenhum povo tem a sua ainda';
});
parte('f6', 'os fogos da entrada: a causa e o lugar', () => {
  fingePacote(); let n = 0; const A = G.Atmos, R = G.Render, V = { lit: A.lit, luz: A.luzPeca, noite: R.nightness }; const est = { noite: 1, gente: 1, lenha: 1 }; let pediu = '';
  A.lit = () => !!est.gente; A.luzPeca = (b, k) => { pediu = k; return est.lenha ? { luz: k } : null; }; R.nightness = () => est.noite;
  for (const s of LADOS) { F0.blank(); Fa.clear(); REC.clear(); const b = poe('palacio', 'grego', s), nm = 'grego ' + s; REC.set('grego', (F, K) => { K.toma(F.colunas); for (const c of F.colunas) K.modelo('coluna', { p: [c.x, c.y, c.z] }); for (const g of [-1, 1]) K.fogo([g * 6, 2.2, 10.6], { r: 0.31, alto: 0.7 }); });
    const F = Fa.fora(b), Q = Quadra([b]); Q.passo(1); camera.position.x = F.o[0] + Math.sin(F.yaw) * 25; camera.position.z = F.o[2] + Math.cos(F.yaw) * 25; const roda = k => { for (; k > 0; k--) { Q.passo(3); Fa.tick(1 / 30, { X: camera.position.x, Z: camera.position.z }); } }; const fs = () => Fa.flames.length;
    Object.assign(est, { noite: 1, gente: 1, lenha: 1 }); roda(40); if (!ok(fs() === 2, `${nm}: ${fs()} fogos de noite`)) continue; n += fs(); ok(pediu === 'braseiro-estado', nm + ': a lenha de outro fogo: ' + pediu);
    Fa.flames.forEach((q, i) => { const w = mundo(F, [(i ? 1 : -1) * 6, 10.6]); ok(Math.hypot(q.x - w[0], q.z - w[1]) < 0.01 && Math.abs(q.y - F.o[1] - 2.2) < 0.01 && q.lt.r === 0.31 && q.lt.alto === 0.7, `${nm}: o fogo ${i} fora do lugar`); }); ok(new Set(Fa.flames.map(q => q.key)).size === 2, nm + ': dois fogos com o mesmo nome');
    for (const [k, v, m] of [['noite', 0, 'de dia'], ['gente', 0, 'sem ninguém acordado'], ['lenha', 0, 'sem lenha']]) { est[k] = v; roda(1); ok(fs() === 0, `${nm}: arde ${m}`); est[k] = 1; roda(1); ok(fs() === 2, `${nm}: não volta a arder depois de ${m}`); }
    camera.position.x = F.o[0] + 200; roda(40); ok(fs() === 0, nm + ': arde sem a fachada'); }
  A.lit = V.lit; A.luzPeca = V.luz; R.nightness = V.noite; Fa.clear(); devolve(); return `${n} fogos`;
});
R3.scene = RS.scene; R3.camera = RS.camera; R3.three = RS.three; for (const k in G.modErr || {}) if (G.modErr[k]) { ruins++; console.log('  FALHOU erro de módulo: ' + k + ' ' + G.modErr[k]); }
console.log(ruins ? `FALHOU: ${ruins}` : `PASSOU (${((agora() - t00) / 1000).toFixed(0)} s)`); process.exit(ruins ? 1 : 0);
