// feras-igual: duas cópias do jogo desenham os mesmos bichos e as mesmas pessoas, byte a byte (a mudança de casa dos bichos do
// people3d.js para o feras3d.js, D-1486; serve a toda mudança que diz «só de lugar» nos dois arquivos). Em Node, sem placa.
//   node qa/visual/feras-igual.js PASTA_DE_ANTES       (≈ 5 min com a máquina cheia; uma cópia de cada vez)
//   ONLY=cidade,manada,praia,misto,gente  QUADROS=200  WORLD=metropole   ·  ESTRAGA=1: um bicho virado um milionésimo de radiano
//   no quadro 50 da cópia de agora — a prova tem de acusar (a prova da prova)
// O mesmo mundo pronto, os mesmos passos, a mesma câmera (a altura dos olhos, andando em reta e olhando para os lados), 200 quadros em
// cada lugar: a cidade com os bichos da rua e dos rebanhos, uma manada no mato com o lobo que chega, uma praia com os bichos da beira, e o «misto» — todas as espécies do
// chão e do ar juntas, mais do que as linhas da pele (as que sobram vão nas peças), com gestos, garras e mortos. Em cada quadro: a lista
// das malhas da cena na ordem em que foram postas; de cada uma a vista, a conta, as matrizes e as cores inteiras (as linhas além da conta
// também: a memória que fica), as linhas da pele dos bichos e a do corpo das pessoas; quantos desenhados, quantos fora do olho, quem, o
// verificador do desenho; e o acaso do mundo e o do que só se vê, no fim.
// G-G6: a parte «gente» — quarenta pessoas de todas as idades (do colo aos velhos) num descampado, umas andando e correndo, outras sentadas,
// deitadas, comendo ou rezando, outras no ofício, 200 quadros com o mundo parado (só o relógio anda) —: a tabela das linhas dos corpos inteira,
// osso por osso, igual (a prova dos números do corpo num lugar só, js/esqueleto.js: D-1461). ONLY=gente, ≈ 1 min; ESTRAGA=1 vira o ombro.
const fs = require('fs'), path = require('path'), cp = require('child_process'), crypto = require('crypto');
const AQUI = path.resolve(__dirname, '..', '..');
const N = +(process.env.QUADROS || 200), PARTES = (process.env.ONLY || 'cidade,manada,praia,misto,gente').split(',');

// ------------------------------ one copy of the game, drawn (a process of its own) ------------------------------
if (process.argv[2] === '--desenha') {
  const root = process.argv[3], out = process.argv[4];
  // (the clock the drawing reads — the marker over a head, a boat's rock — goes by the proof's frames, not by the machine)
  let agora = 1000; Object.defineProperty(global, 'performance', { value: { now: () => agora }, configurable: true });
  let cam = null; const T = require('./tres-node.js').load({ root, qa: false, camera: () => cam }); const { G, M, scene, THREE } = T;
  G.Realm.setQuality('alta'); const P3 = G.People3D;
  cam = new THREE.PerspectiveCamera(60, 16 / 9, 0.1, 1600);
  const h = b => crypto.createHash('sha1').update(b).digest('hex').slice(0, 20);
  const bytes = a => Buffer.from(a.buffer, a.byteOffset, a.byteLength);
  // (the shapes themselves: their points, faces and what each casts — once, when everything is made)
  const formas = () => { const L = []; scene.traverse(o => { if (!o.isMesh) return; const g = o.geometry, p = g.attributes.position; L.push([o.isInstancedMesh ? 'I' : 'M', o.castShadow, o.receiveShadow, o.renderOrder, o.frustumCulled, o.material.type || '', p ? h(bytes(p.array)) : '', g.index ? h(bytes(g.index.array)) : ''].join()); }); return L; };
  const quadro = () => { const L = [];
    scene.traverse(o => { if (!o.isMesh && !o.isSprite) return; let s = `${o.visible ? 1 : 0}`;
      if (o.isInstancedMesh) s += ` n${o.count} m${h(bytes(o.instanceMatrix.array))}${o.instanceColor ? ' c' + h(bytes(o.instanceColor.array)) : ''}`;
      else if (o.isSprite) s += ` ${[...o.position.toArray(), ...o.scale.toArray()].join()}`;
      else if (o.geometry.isInstancedBufferGeometry) { s += ` n${o.geometry.instanceCount}`; for (const k of Object.keys(o.geometry.attributes)) { const a = o.geometry.attributes[k]; if (a.isInstancedBufferAttribute) s += ` ${k}${h(bytes(a.array))}`; } }
      L.push(s); });
    const F3 = G.Fauna3D, B3 = G.Body3D;
    return { malhas: L, bichos: h(bytes(F3.U.value.image.data)), corpos: h(bytes(B3._buf())), contas: [P3.count, P3.culled, P3.crowd, P3.beasts, P3.beastSkins, P3.bculled, P3.memSize(), F3.rows].join(), quem: P3.bdrawn.join(), confere: P3.check().join(' | ') }; };
  const R = { formas: formas(), partes: {}, erros: null };
  const conta = {};
  // a walk of N frames from (x0, y0) toward (x1, y1), in tiles: the body two metres ahead of the eye, the head turning from side to side
  const anda = (nome, x0, y0, x1, y1, a30, parado) => { const TL = G.Space.TILE, HM = G.Space.HM; const F = []; const c = conta[nome] = { pele: 0, pecas: 0, fora: 0, gente: 0, gestos: new Set(), quais: new Set(), atos: new Set(), limpo: 0 };
    if (![x0, y0, x1, y1].every(Number.isFinite)) throw new Error('o passeio «' + nome + '» não tem lugar: ' + [x0, y0, x1, y1]);
    c.onde = [x0, y0, x1, y1].map(q => +q.toFixed(1)).join(' ');
    P3.clear(); const dir = Math.atan2(y1 - y0, x1 - x0);
    for (let f = 0; f < N; f++) { const u = f / N, x = x0 + (x1 - x0) * u, y = y0 + (y1 - y0) * u; agora += 1000 / 30; if (parado) G.S.clock += 1 / 30; else if (f % 3 === 0) M.viver(0.1); if (a30) a30(f, x, y);
      const Y = G.W.groundH(x, y) * HM, yaw = dir + Math.sin(f * 0.045) * (parado ? 0.2 : 1.1);
      cam.position.set(x * TL, Y + 1.7, y * TL); cam.lookAt(x * TL + Math.cos(yaw) * 10, Y + 1.2, y * TL + Math.sin(yaw) * 10); cam.updateMatrixWorld();
      if (process.env.ESTRAGA && f === 50) { const s = P3.beastVis(P3.bdrawn[0]); if (s) s.yaw += 1e-6; if (parado) { const r = P3.rig; P3.rig = function (a, b, c, d, p, L) { p.shLp += 1e-6; P3.rig = r; return r.call(P3, a, b, c, d, p, L); }; } }
      P3.update(1 / 30, { X: x * TL + Math.cos(yaw) * 2, Y, Z: y * TL + Math.sin(yaw) * 2 }); const q = quadro(); F.push(q);
      c.pele += P3.beastSkins; c.pecas += P3.beasts - P3.beastSkins; c.fora += P3.bculled; c.gente += P3.count + P3.crowd; if (!q.confere) c.limpo++; for (const w of P3.walkers) c.atos.add(w[4]);
      for (const id of P3.bdrawn) { const a = G.S.animals.get(id), s = P3.beastVis(id); if (a) c.quais.add(a.kind); if (s && s.gn && s.gk > 0.2) c.gestos.add(s.gn); } }
    R.partes[nome] = F; };
  const S = M.pronto(process.env.WORLD || 'metropole'); M.viver(1); const W = G.W, NN = S.w || W.N || Math.sqrt(S.type.length);
  const seco = (x, y) => W.inb(x, y) && S.type[W.idx(Math.floor(x), Math.floor(y))] > G.T.RIVER;
  // (the place, by asking the world the same way in both copies: the longest dry walk out of a point, eight ways)
  const reta = (x, y, m) => { let b = null; for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; let d = 0; while (d < m && seco(x + Math.cos(a) * (d + 1), y + Math.sin(a) * (d + 1))) d++; if (!b || d > b[0]) b = [d, x + Math.cos(a) * d, y + Math.sin(a) * d]; } return b; };
  const cidade = [...S.settlements.values()].sort((p, q) => G.Village.pop(q.id) - G.Village.pop(p.id) || p.id - q.id)[0];
  // (open ground far from the towns, with no tree or water near; and a tile of beach with the sea beside it)
  const livre = (praia) => { let best = null; for (let y = 8; y < NN - 8; y += 3) for (let x = 8; x < NN - 8; x += 3) { const t = S.type[W.idx(x, y)]; if (praia ? t !== G.T.SAND : !(t === G.T.GRASS || t === G.T.MEADOW)) continue;
    let bom = 0, mar = 0; for (let j = -6; j <= 6; j++) for (let i = -6; i <= 6; i++) { const q = S.type[W.idx(x + i, y + j)]; if (q <= G.T.SEA) mar++; else if (q === G.T.GRASS || q === G.T.MEADOW || q === G.T.SAND) bom++; }
    let dc = 1e9; for (const s of S.settlements.values()) dc = Math.min(dc, Math.hypot(s.cx - x, s.cy - y)); const n = (praia ? Math.min(mar, 60) + bom * 0.5 : bom) + Math.min(dc, 30); if (!best || n > best[0]) best = [n, x + 0.5, y + 0.5]; } return best; };
  const DEF = G.Animals.DEF; const poe = (k, x, y, extra) => (DEF[k] && seco(x, y) ? G.Animals.spawn(k, x, y, Object.assign({ grown: 1 }, extra)) : null);
  // (the middle of a big town has few beasts of its own: its animals and its herds' are set in the street, round the walk)
  if (PARTES.includes('cidade')) { const K = ['cao', 'gato', 'pombo', 'vaca', 'ovelha', 'cabra', 'porco', 'peru', 'cavalo'].filter(k => DEF[k]); const b = reta(cidade.cx, cidade.cy, 12);
    for (let k = 0; k < 40; k++) { const a = k * 2.4, d = 1 + Math.sqrt(k) * 1.1, u = k / 40; const x = cidade.cx + (b[1] - cidade.cx) * u + Math.cos(a) * d, y = cidade.cy + (b[2] - cidade.cy) * u + Math.sin(a) * d; if (W.inb(x, y) && W.walkable(W.idx(Math.floor(x), Math.floor(y)))) poe(K[k % K.length], x, y); }
    anda('cidade', cidade.cx, cidade.cy, b[1], b[2]); }
  if (PARTES.includes('manada')) { const p = livre(false); const L = []; for (let k = 0; k < 44; k++) { const a = k * 2.4, d = 1.2 + Math.sqrt(k) * 0.9; const q = poe(['zebra', 'bison', 'deer', 'cavalo'][k & 3] || 'deer', p[1] + Math.cos(a) * d, p[2] + Math.sin(a) * d, k % 6 === 5 ? { age: 0.3 } : {}); if (q) L.push(q); }
    const b = reta(p[1], p[2], 9); anda('manada', p[1], p[2], b[1], b[2], f => { if (f === 60) for (let k = 0; k < 4; k++) poe('wolf', p[1] + 5 + k, p[2] + 4, { hunger: 1 }); if (f === 120 && L[0]) G.Animals.kill(L[0], null, 'other'); }); }
  if (PARTES.includes('praia')) { const p = livre(true); const K = ['seal', 'walrus', 'penguin', 'croc', 'turtle', 'heron', 'gull', 'flamingo', 'otter', 'frog', 'hippo', 'duck']; for (let k = 0; k < 30; k++) { const a = k * 2.4, d = 1 + Math.sqrt(k) * 0.9; poe(K[k % K.length], p[1] + Math.cos(a) * d, p[2] + Math.sin(a) * d); }
    const b = reta(p[1], p[2], 9); anda('praia', p[1], p[2], b[1], b[2]); }
  // (every kind of the ground and the air round one point — more than the skin's rows —, then the gestures of each, the holds, the dead)
  if (PARTES.includes('misto')) { const p = livre(false); const L = []; let k = 0; for (const kd of Object.keys(DEF)) { if (DEF[kd].cls === 'water') continue; for (let j = 0; j < 2; j++) { const a = k * 2.4, d = 1 + Math.sqrt(k) * 0.42; const q = poe(kd, p[1] + Math.cos(a) * d, p[2] + Math.sin(a) * d, j ? { age: 0.4 } : {}); if (q) { L.push(q); if (DEF[kd].cls === 'air' && j) q.z = 6; } k++; } }
    const Ge = G.Gestos, nomes = Object.keys(Ge.DEF || Ge.G || Ge.LIST || {}); const b = reta(p[1], p[2], 5);
    anda('misto', p[1], p[2], b[1], b[2], f => { L.forEach((a, i) => { if (a.dead || (f + i * 3) % 40) return; const pode = nomes.filter(n => Ge.can(a.kind, n)); if (pode.length) G.Animals.gesture(a, pode[(f + i) % pode.length], 1.2, L[(i + 1) % L.length].id, i & 1 ? 1 : -1); }); if (f % 25 === 24) { const a = L[(f * 7) % L.length]; if (!a.dead) G.Animals.kill(a, null, 'other'); } }); }
  // (forty people of all ages, set by the proof's hand the same in both copies; the world still: nobody goes anywhere of their own)
  if (PARTES.includes('gente')) { const p = livre(false), TL = G.Space.TILE; const V = [...S.villagers.values()].filter(v => !v.aboard && !v.jail && !v.captive && !v.carrier).sort((a, b) => a.age - b.age || a.id - b.id); const L = [];
    for (let k = 0; k < 40; k++) L.push(V[Math.round(k * (V.length - 1) / 39)]);
    const ANDA = ['walk', 'run', 'walk', 'carry'], SENTA = ['sit', 'eat', 'sleep', 'pray', 'sittalk', 'cook', 'rest', 'read'], FAZ = ['chop', 'mine', 'dig', 'hammer', 'harvest', 'fish', 'talk', 'dance', 'wave', 'weave', 'fight', 'sweep'];
    for (const v of S.villagers.values()) if (!L.includes(v)) { v.x = 2; v.y = 2; v.px = 2; v.py = 2; }
    L.forEach((v, k) => { v.inside = 0; v.sleeping = false; v.path = null; v.task = null; v.carry = k % 12 === 3 ? { k: 'wood', n: 4 } : null; v.g0 = undefined; const a = k * 2.4, d = 0.9 + Math.sqrt(k) * 0.62; v.x = p[1] + 3 + Math.cos(a) * d; v.y = p[2] + Math.sin(a) * d; v.dir = k; });
    L[0].age = 0.4; L[1].age = 1.5; L[38].age = 74; L[39].age = 83;
    anda('gente', p[1] - 4, p[2], p[1] - 2, p[2], f => L.forEach((v, k) => { if (k % 3 === 0) { const sp = ANDA[(k / 3 | 0) % 4] === 'run' ? 2.6 : 1.2, w = f * 0.02 + k; v.moving = true; v.act = ANDA[(k / 3 | 0) % 4] === 'run' ? 'run' : ''; v.x += Math.cos(w) * sp / 30 / TL; v.y += Math.sin(w) * sp / 30 / TL; }
      else { v.moving = false; const A = k % 3 === 1 ? SENTA : FAZ; v.act = A[((k / 3 | 0) + (f / 70 | 0)) % A.length]; if (v.act === 'sleep') v.sleeping = true; else v.sleeping = false; v.actT = (f / 30) % 2; } }), true);
    conta.gente.idades = [L[0].age, L[39].age].map(q => +q.toFixed(1)).join(' a '); }
  R.fim = { mundo: S.rng, vista: G.VR(), dia: S.day, relogio: S.clock, gente: S.villagers.size, bichos: S.animals.size };
  const e = M.erros(); R.erros = JSON.stringify(e); for (const n in conta) { conta[n].gestos = conta[n].gestos.size; conta[n].quais = conta[n].quais.size; conta[n].atos = conta[n].atos.size; } R.conta = conta;
  fs.writeFileSync(out, JSON.stringify(R)); process.exit(0);
}

// ------------------------------ the two of them, compared ------------------------------
const de = process.argv[2]; if (!de) { console.log('uso: node qa/visual/feras-igual.js PASTA_DE_ANTES'); process.exit(2); }
const antes = fs.existsSync(path.join(de, 'index.html')) ? path.resolve(de) : path.join(path.resolve(de), 'god-of-the-ant-farm');
const fails = []; const ok = (n, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | feras-igual ${n} | ${info}`); if (!c) fails.push(n); };
const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'feras-igual-'));
const roda = (root, nome, env) => { const f = path.join(tmp, nome + '.json'); const r = cp.spawnSync(process.execPath, ['--max-old-space-size=6000', __filename, '--desenha', root, f], { encoding: 'utf8', env: Object.assign({}, process.env, env), maxBuffer: 1 << 26 }); if (!fs.existsSync(f)) { console.log((r.stderr || r.stdout || '').slice(0, 3000)); throw new Error('a cópia não desenhou: ' + root); } const J = JSON.parse(fs.readFileSync(f, 'utf8')); fs.unlinkSync(f); return J; };
let A, B; try { A = roda(antes, 'antes', { ESTRAGA: '' }); B = roda(AQUI, 'agora', {}); } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
ok('as malhas da cena, na mesma ordem e da mesma forma', JSON.stringify(A.formas) === JSON.stringify(B.formas), `${A.formas.length} antes, ${B.formas.length} agora`);
for (const n of PARTES) { const P = A.partes[n], Q = B.partes[n]; let dif = null;
  for (let f = 0; f < N && !dif; f++) { const p = P[f], q = Q[f]; for (const k of ['contas', 'quem', 'bichos', 'corpos', 'confere']) if (!dif && p[k] !== q[k]) dif = `quadro ${f}, ${k}: ${String(p[k]).slice(0, 80)} → ${String(q[k]).slice(0, 80)}`;
    if (!dif && p.malhas.length !== q.malhas.length) dif = `quadro ${f}: ${p.malhas.length} malhas → ${q.malhas.length}`; if (!dif) { const i = p.malhas.findIndex((s, j) => s !== q.malhas[j]); if (i >= 0) dif = `quadro ${f}, malha ${i}: ${p.malhas[i]} → ${q.malhas[i]}`; } }
  const c = A.conta[n]; const cheio = n === 'gente' ? c.gente >= 30 * N && c.atos >= 14 : c.pele > N && (n !== 'misto' || (c.pecas > 0 && c.gestos >= 10)) && (n !== 'cidade' || c.gente > N);
  ok(`${n}: ${N} quadros iguais byte a byte`, !dif && cheio, dif || `(${c.onde}) por quadro: ${(c.pele / N).toFixed(1)} bichos na pele, ${(c.pecas / N).toFixed(1)} nas peças, ${(c.fora / N).toFixed(1)} fora do olho, ${(c.gente / N).toFixed(1)} pessoas${c.idades ? ` de ${c.idades} anos em ${c.atos} estados` : ''}; ${c.quais} espécies, ${c.gestos} gestos; o verificador limpo em ${c.limpo}${cheio ? '' : ' — a cena está vazia demais para provar'}`); }
ok('o mundo e os dois acasos iguais no fim', JSON.stringify(A.fim) === JSON.stringify(B.fim), JSON.stringify(B.fim));
ok('nenhum erro de módulo nem aviso a mais', A.erros === B.erros, B.erros.slice(0, 300));
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'TUDO PASSOU'); process.exit(fails.length ? 1 : 0);
