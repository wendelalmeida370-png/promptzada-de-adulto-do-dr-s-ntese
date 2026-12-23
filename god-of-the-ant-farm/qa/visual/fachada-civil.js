// fachada-civil: a prova das fachadas nobres dos prédios civis — a grande biblioteca (a receita `saber`) e os banhos (`banhos`; js/fachada3d.js,
// D-1286, D-1298) — em Node, sem navegador, < 1 min.
//   c1  o F de cada povo que tem a forma, virado para os quatro lados: as faces fecham a volta da cela e olham para fora; toda porta da rua está
//       numa parede; as colunas, os telhados e o que fica no pátio, os da forma
//   c2  as receitas que existirem, com o pacote do povo: nada falta, o orçamento (160 mil triângulos de perto, 40 mil no segundo nível), e tudo
//       dentro do lote e do que a forma alcança (nada enterrado, nada no ar acima do telhado)
//   c3  o que uma receita de um povo empresta à outra (Sa.oficina.<povo>) existe na ordem em que a página carrega os arquivos
//   node qa/visual/fachada-civil.js [PASTA_DO_JOGO] — ONLY=c1,c2
'use strict';
const path = require('path'), vm = require('vm'), fs = require('fs'); const F0 = require('./fidelidade-lib.js'); const { G, THREE } = F0.load(); const JOGO = path.resolve(process.argv[2] || path.join(__dirname, '..', '..')), js = path.join(JOGO, 'js');
const Fa = G.Fachada3D, Sa = G.Sala3D, N = G.Nobre3D, In = G.Interiors, R3 = G.Realm; const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null; const POVOS = (process.env.POVOS || 'grego,egipcio,romano,asteca,nordico,classico').split(','), LADOS = ['S', 'E', 'N', 'W'];
const TIPOS = [['biblioteca', 'saber', [4]], ['termas', 'banhos', [5, 7]]].filter(t => G.BDEF[t[0]]); let ruins = 0, ID = 100; const agora = () => Number(process.hrtime.bigint()) / 1e6;
const ok = (c, m) => { if (!c) { ruins++; if (ruins < 40) console.log('  FALHOU ' + m); } return c; };
const parte = (k, titulo, f) => { if (ONLY && !ONLY.includes(k)) return; const n = ruins, t = agora(); const r = f(); console.log(`${ruins === n ? 'ok    ' : 'FALHOU'} ${k} ${titulo} — ${r} (${((agora() - t) / 1000).toFixed(1)} s)`); };
function poe(tipo, povo, n, s) { const D = G.BDEF[tipo], w = D.w, h = D.h; D.w = D.h = n; try { const b = F0.put(tipo, povo, ID++, { x: 20, y: 20, record: false }); const fm = G.Forma.of(tipo, povo, n);
  b.ip = { v: In.REC_V, f: ((fm.els[0].risco) || {}).fam || 'forma.salao', r: 0, t: tipo, u: In.TYPES[tipo].use, s, o: (1 << n) - 1, c: povo, e: 3, k: 'ae', cl: 'q', fl: 0, d: 1, w: 1, pw: 0, h: [], m: 0, fx: [], dr: {}, hh: 0, nm: 0, vz: 0, ab: 0, n }; b.w = b.h = n; return b; } finally { D.w = w; D.h = h; } }
const casos = f => { let q = 0; for (const [tipo, fn, NS] of TIPOS) for (const povo of POVOS) for (const n of NS) { if (!G.Forma.has(tipo, povo, n)) continue; q++; f(tipo, fn, povo, n); } return q; };

parte('c1', 'o F dos prédios civis, quatro lados', () => { let faces = 0, portas = 0;
  const q = casos((tipo, fn, povo, n) => { for (const s of LADOS) { F0.blank(); const b = poe(tipo, povo, n, s), nm = `${tipo} ${povo} ${n} ${s}`; const F = Fa.fora(b); if (!ok(F, nm + ': sem F')) continue; ok(F.fn === fn && Fa.fn(b) === fn, `${nm}: a receita é ${F.fn}`); ok(F.side === s, `${nm}: virado para ${F.side}`);
    for (const k of F.corpo) { const V = F.lados[k]; if (!ok(V, `${nm}: sem ${k}`)) continue; faces++; ok(V.len > 1 && V.h > 1 && Math.abs(Math.hypot(V.n[0], V.n[1]) - 1) < 1e-6, `${nm}: ${k} sem tamanho`); }
    for (const p of F.portais) { portas++; ok(p.w > 0.6 && p.h > 1.8 && Object.values(F.lados).some(V => Math.abs((p.x - V.o[0]) * V.n[0] + (p.z - V.o[1]) * V.n[1]) < 0.35), `${nm}: uma porta fora de toda parede`); }
    const pc = F.form.els.filter(e => e.k === 'colunata').reduce((a, e) => a + e.pts.length, 0); ok(F.colunas.length === pc, `${nm}: ${F.colunas.length} colunas de ${pc}`); ok(JSON.stringify(Fa.fora(b).lados) === JSON.stringify(F.lados), nm + ': o F muda de uma vez para outra'); } });
  return `${q} formas, ${faces} faces, ${portas} portas`; });

const VEIO = new Set(); const pacote = povo => { N.init(THREE, R3); if (VEIO.has(povo)) return; VEIO.add(povo); for (const f of fs.readdirSync(js).filter(f => new RegExp('^nobre-' + povo + '(-\\d+)?(-p\\d+)?\\.js$').test(f))) vm.runInThisContext(fs.readFileSync(path.join(js, f), 'utf8'), { filename: f }); };
parte('c2', 'as receitas `saber` e `banhos`, o seu orçamento e o seu lugar', () => { const out = [], mat = new THREE.MeshBasicMaterial();
  casos((tipo, fn, povo, n) => { if (!Sa.receita(povo, fn)) return; pacote(povo); for (const lod of [0, 1]) { F0.blank(); const b = poe(tipo, povo, n, 'S'), nm = `${tipo} ${povo} ${n} ${lod ? 'longe' : 'perto'}`; const s = Fa.comeca(b, { lod, mat: () => mat }); if (!ok(s, nm + ': a receita não começou')) continue; for (const o of s.obras) while (!o.anda(1000));
    const tri = Math.round(s.obras.reduce((a, o) => a + o.custo.tri, 0)), ch = s.obras.reduce((a, o) => a + o.custo.chamadas, 0), falta = s.obras.flatMap(o => [...(o.falta || [])]); ok(!falta.length, `${nm}: falta ${falta.join(', ')}`); ok(tri < (lod ? 40000 : 160000), `${nm}: ${tri} triângulos`);
    const F = Fa.fora(b), [ox, oy, oz] = F.o, B = new THREE.Box3(), q = new THREE.Box3(), M = new THREE.Matrix4(); for (const o of s.obras) { o.grp.updateMatrixWorld(true); o.grp.traverse(m => { if (!m.isMesh) return; m.geometry.computeBoundingBox(); if (m.isInstancedMesh) for (let i = 0; i < m.count; i++) { m.getMatrixAt(i, M); B.union(q.copy(m.geometry.boundingBox).applyMatrix4(M.premultiply(m.matrixWorld))); } else B.union(q.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld)); }); }
    B.translate(new THREE.Vector3(-ox, -oy, -oz)); const m = n * G.Space.TILE / 2 + 0.75, y1 = Math.max(...F.els.map(e => e.y1 || 0)) + 2.2; ok(B.min.x > -m && B.max.x < m && B.min.z > -m && B.max.z < m, `${nm}: sai do lote (${[B.min.x, B.max.x, B.min.z, B.max.z].map(v => v.toFixed(2)).join(' ')}, o lote ${m.toFixed(2)})`); ok(B.min.y > -0.6 && B.max.y < y1, `${nm}: de ${B.min.y.toFixed(2)} a ${B.max.y.toFixed(2)} (a forma até ${y1.toFixed(2)})`);
    out.push(`${nm}: ${tri} tri, ${ch} chamadas`); for (const o of s.obras) o.larga(); } }); return out.join('; ') || 'nenhuma ainda'; });

parte('c3', 'o que uma receita empresta à outra vem antes dela', () => { const html = fs.readFileSync(path.join(JOGO, 'index.html'), 'utf8'), ordem = [...html.matchAll(/<script src="js\/([\w-]+\.js)"/g)].map(m => m[1]); let q = 0;
  for (const f of ordem.filter(f => /^sala-\w+-(saber|banhos)\.js$/.test(f))) { const t = fs.readFileSync(path.join(js, f), 'utf8'), povo = /^sala-(\w+)-/.exec(f)[1]; const pede = [...new Set([...t.matchAll(/\bg\.(\w+)\(/g)].map(m => m[1]))]; for (const n of pede) { q++; const dono = ordem.slice(0, ordem.indexOf(f)).find(a => new RegExp(`Sa\\.oficina\\.${povo} = Object\\.assign\\(Sa\\.oficina\\.${povo} \\|\\| \\{\\}, \\{[^}]*\\b${n}\\b`).test(fs.existsSync(path.join(js, a)) ? fs.readFileSync(path.join(js, a), 'utf8') : '')); ok(dono && Sa.oficina && Sa.oficina[povo] && typeof Sa.oficina[povo][n] === 'function', `${f}: ninguém antes dele dá o «${n}» do ${povo}`); } }
  return `${q} emprestadas`; });

console.log(ruins ? 'FALHOU: ' + ruins : 'PASSOU'); process.exit(ruins ? 1 : 0);
