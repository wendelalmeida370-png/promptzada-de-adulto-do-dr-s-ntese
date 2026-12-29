// maos: what the hands hold, tested without a browser (seconds, no WebGL): the rig of js/people3d.js and its forms loaded in
// node, as corpo-rig.js loads them.
//   node qa/visual/maos.js   → the proofs: every form made and in its budget, its size the one the table says; the load is
//                              read from the world's record (the good, its marks, the gear, the people's ways — the same for
//                              every town); in every grip the palms on the thing and the thing outside the trunk, above the
//                              ground; the weight in the pose; the reach down to a load on the ground and the lift from there;
//                              the world's people reaching, lifting and setting down as the world's acts say; the torch and the
//                              spear given up for the load; a load set down while the hands work
// (G.People3D's rig and forms are the game's own: nothing here is a copy of them)
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.resolve(__dirname, '..', '..');
global.window = global; global.G = {}; window.G = G;
global.localStorage = { getItem: () => null, setItem() { }, removeItem() { } };
global.atob = s => Buffer.from(s, 'base64').toString('binary');
global.performance = global.performance || { now: () => Date.now() };
const run = f => vm.runInThisContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), { filename: f });
run('js/lib/three.min.js'); global.THREE = THREE;
run('js/util.js');
G.worldHooks = G.worldHooks || []; G.mapHooks = G.mapHooks || [];
let night = 0;
G.W = G.W || {}; G.Render = { nightness: () => night }; G.Art = { CLOTH: {}, icon: () => null }; G.Fac = { ofV: v => (v._fac ? { civ: v._fac, id: 1, leader: 0 } : null), idOfV: v => (v._fac ? 1 : null), get: () => null, hex: () => '#884422' }; // (idOfV: the kit asks for the people of each one — 20h)
try { run('js/civs.js'); } catch (e) { } // (the peoples' colours, for the clothes)
run('js/esqueleto.js'); run('js/mala.js'); run('js/bodymesh.js'); run('js/body3d.js'); run('js/niveis3d.js'); run('js/people3d.js'); run('js/feras3d.js');
// (20a: what the hands hold is the inventory's — G.Inv.held, D-336 —, and the body's animation is in the anim-*.js after people3d.js)
run('js/itens.js');
// (20c: the inventory is a module of the world — as it loads it hangs on the Depot's doors and the acts' hooks; here, with no world,
// those are bare shelves that answer nothing: what the hands hold, G.Inv.held, asks none of them — T-1367)
G.Depot = G.Depot || { addKind() { }, onMove: [], may: () => ({ ok: false }), move: () => 0, weight: () => 0, parse: r => String(r).split(':') };
G.Act = G.Act || { hooks: { tick: [], possess: [] } }; G.Eco = G.Eco || { name: k => k };
run('js/inventario.js'); { const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'); const a = html.indexOf('<!-- 22a: os personagens — os arquivos do 3D'), b = html.indexOf('<!-- 22c:', a); for (const m of html.matchAll(/<script src="(js\/[^"]+)"><\/script>/g)) if (/^js\/(anim-|vida|social-clips|duo-clips|grupo-clips|rosto)/.test(m[1]) || (a >= 0 && b > a && m.index > a && m.index < b)) run(m[1]); } // (the body's files in the page's order: the animation and the life that is seen, 22c; the look and the clothes, 22a)
const scene = new THREE.Scene();
const realm = { scene: () => scene, Q: () => ({ view: 420, npcs: 36, detail: 1 }) };
G.People3D.init(THREE, realm);
const P3 = G.People3D, A = G.Anim3D, B = P3.B, MD = G.Esqueleto.HOJE.MED; // (the measures: D-1461)
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | maos ${name} | ${info}`); if (!c) fails.push(name); };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
let pid = 100;
const person = o => Object.assign({ id: pid++, age: 30, g: 'm', role: null, civ: 'nordico', skin: '#d8a888', hair: '#3a2a1a', face: 1, act: '', carry: null, gear: null, moving: false }, o);

// ------------------------------ 1. the forms ------------------------------
{ const bad = [], info = [];
  for (const k in P3.FORM) {
    const gs = P3.heldGeo(k); if (!gs || !gs.length) { bad.push(`${k}: sem malha`); continue; }
    let tris = 0; const bb = new THREE.Box3(); let nan = 0;
    for (const g of gs) { tris += (g.index ? g.index.count : g.attributes.position.count) / 3; g.computeBoundingBox(); bb.union(g.boundingBox); for (const a of g.attributes.position.array) if (!Number.isFinite(a)) nan++; }
    const sz = bb.getSize(V()); const want = P3.FORM[k].sz;
    const off = [sz.x / want[0], sz.y / want[1], sz.z / want[2]];
    if (nan) bad.push(`${k}: ${nan} números inválidos`);
    if (tris > 460) bad.push(`${k}: ${tris} triângulos (orçamento de coisa pequena: até ~400)`);
    if (off.some(f => f < 0.72 || f > 1.32)) bad.push(`${k}: tamanho ${sz.x.toFixed(2)}×${sz.y.toFixed(2)}×${sz.z.toFixed(2)} contra a tabela ${want.join('×')}`);
    // (its middle at the origin: the rig places it by its middle)
    const c = bb.getCenter(V()); if (c.length() > Math.max(...want) * 0.22) bad.push(`${k}: o meio fora da origem (${c.x.toFixed(2)}, ${c.y.toFixed(2)}, ${c.z.toFixed(2)})`);
    info.push(`${k} ${tris}`);
  }
  ok('cada forma feita, no orçamento, do tamanho da tabela e com o meio na origem', !bad.length, bad.slice(0, 5).join(' · ') || info.join(', ')); }

// ------------------------------ 2. the load is the world's record ------------------------------
{ const cases = [
    [{ carry: { k: 'wood', n: 4 } }, 'lenha', 'bracos'], [{ carry: { k: 'stone', n: 2 } }, 'pedra', 'baixo'], [{ carry: { k: 'stone', n: 4 } }, 'pedras', 'baixo'],
    [{ carry: { k: 'food', n: 3, berries: 1 } }, 'cesta', 'peito', 'tint'], [{ carry: { k: 'food', n: 2, crate: 1, fish: 'arenque', fishCol: '#a8c0d0' } }, 'caixaPeixe', 'peito', 'tint'],
    [{ carry: { k: 'sal', n: 3, crate: 1 } }, 'caixa', 'peito'], [{ carry: { k: 'water', n: 1, jar: 1 } }, 'jarro', 'cabeca'], [{ carry: { k: 'water', n: 1 } }, 'balde', 'lado'],
    [{ carry: { k: 'vinho', n: 2 }, _fac: 'grego' }, 'anfora', 'ombro'], [{ carry: { k: 'vinho', n: 2 }, _fac: 'nordico' }, 'barril', 'abraco'],
    [{ carry: { k: 'sal', n: 3 }, _fac: 'asteca' }, 'saco', 'costas'], [{ carry: { k: 'food', n: 3, basket: '#d8902a' }, _fac: 'egipcio' }, 'cesta', 'cabeca', 'tint'],
    [{ gear: 'rede' }, 'rede', 'ombro'], [{ gear: 'remo' }, 'remo', 'ombro'], [{ carry: { k: 'food', n: 4, meat: 'cervo' } }, 'carne', 'ombro'], [{ carry: { k: 'food', n: 3, hay: 1 } }, 'fardo', 'costas', 'tint'],
    [{ carry: { k: 'food', n: 1, fish: 'truta' } }, 'peixe', 'lado', 'tint'], [{ carry: { k: 'food', n: 4, fish: 'truta' } }, 'cambada', 'lado', 'tint'], [{ carry: { k: 'moedas', n: 6 } }, 'bolsa', 'lado'],
    [{ carry: { k: 'joias', n: 1 } }, 'caixinha', 'peito'], [{ carry: { k: 'tecido', n: 2 } }, 'rolo', 'ombro', 'tint'], [{ carry: { k: 'ceramica', n: 2 } }, 'potes', 'peito'], [{ carry: { k: 'queijo', n: 2 } }, 'queijo', 'peito'],
  ];
  const bad = []; let same = true;
  for (const [o, form, grip, tint] of cases) {
    const v = person(o); const civ = o._fac || 'nordico'; const H = P3.held(v, civ);
    if (!H) { bad.push(`${JSON.stringify(o)}: nada na mão`); continue; }
    if (H.form !== form || H.grip !== grip) bad.push(`${JSON.stringify(o.carry || o.gear)} (${civ}): ${H.form}/${H.grip}, esperado ${form}/${grip}`);
    if (tint && !H.tint) bad.push(`${H.form}: sem a cor do que leva`);
    if (!(H.kg > 0) || !H.size) bad.push(`${H.form}: peso ${H.kg}`);
    if (P3.held(v, civ) !== H) same = false; // (the same load, the same thing — not made again each frame)
  }
  const none = P3.held(person({}), 'nordico') === null && P3.held(person({ carry: { k: 'wood', n: 0 } }), 'nordico') === null;
  ok('a carga é o registro do mundo: o bem, as marcas, o equipamento, o jeito do povo — e nada na mão sem carga', !bad.length && none && same, bad.slice(0, 4).join(' · ') || `${cases.length} cargas, todas certas; sem carga, nada; a mesma carga, a mesma coisa`); }

// ------------------------------ 3. in every grip: the palms on it, it outside the trunk, above the ground ------------------------------
// (the palms, the thing's own grip points, the trunk as an ellipse in its frame)
const PALM_OF = {
  peito: (w, h, d) => [[w / 2 + 0.012, -h * 0.15, 0.02], [-(w / 2 + 0.012), -h * 0.15, 0.02]], baixo: (w, h, d) => [[w / 2 + 0.012, -h * 0.3, 0], [-(w / 2 + 0.012), -h * 0.3, 0]],
  abraco: (w, h, d) => [[w * 0.33, 0.02, d * 0.4], [-w * 0.33, 0.02, d * 0.4]], bracos: (w, h) => [[0.22, -h * 0.5 - 0.01, 0.03], [-0.22, -h * 0.5 - 0.01, 0.03]],
};
function stand(H, o) {
  o = o || {}; const L = P3.look(person(Object.assign({ carry: { k: 'food', n: 1 } }, o.v || {}))); L.held = H; L.carry = true; L.ground = 0; L.plant = [{ on: 0 }, { on: 0 }]; if (o.reach) L.reach = o.reach; if (o.str) L.str = o.str;
  const st = o.st || 'carry', t = o.t === undefined ? 0.7 : o.t, sp = o.sp || 0;
  const pose = Object.assign(A.POSE0(), A.hold(A.pose(st, t, sp), L, st, t, sp)); pose.holdW = 1;
  const R = P3.rig(0, 0, 0, Math.PI / 2, pose, L);
  return { R, L, pose };
}
function measure(H, R) {
  const C = R[B.carry]; const s = 1; void s;
  const palms = P3.palms(R); const out = { d: 0, inTrunk: 0, low: 1e9, nan: 0 };
  for (const m of R) for (const e of m.elements) if (!Number.isFinite(e)) out.nan++;
  const P = (PALM_OF[H.grip] || (() => [null, null]))(H.size[0], H.size[1], H.size[2]);
  for (let q = 0; q < 2; q++) { if (!P[q] || !H.hands.includes(q ? 'R' : 'L')) continue; const g = V(P[q][0], P[q][1], P[q][2]).applyMatrix4(C); out.d = Math.max(out.d, g.distanceTo(palms[q])); }
  // (the thing's box, corners and faces, against the trunk: an ellipse 0.19 × 0.12 m from the waist to the shoulders)
  const ci = R[B.chest].clone().invert(); const [w, h, d] = H.size;
  for (const x of [-0.5, 0, 0.5]) for (const y of [-0.5, 0, 0.5]) for (const z of [-0.5, 0, 0.5]) {
    const p = V(x * w, y * h, z * d).applyMatrix4(C); out.low = Math.min(out.low, p.y);
    const l = p.clone().applyMatrix4(ci); if (l.y > 0.02 && l.y < 0.5 && (l.x / 0.19) ** 2 + (l.z / 0.12) ** 2 < 1) out.inTrunk++;
  }
  return out;
}
{ const loads = [[{ k: 'food', n: 2, crate: 1, fish: 'arenque', fishCol: '#a8c0d0' }], [{ k: 'stone', n: 2 }], [{ k: 'stone', n: 4 }], [{ k: 'food', n: 3, berries: 1 }], [{ k: 'wood', n: 4 }], [{ k: 'vinho', n: 2 }, 'nordico'], [{ k: 'joias', n: 1 }], [{ k: 'ceramica', n: 2 }], [{ k: 'queijo', n: 2 }]];
  const bad = [], info = [];
  for (const [c, civ] of loads) {
    const H = P3.held(person({ carry: c }), civ || 'nordico');
    for (const [st, t, sp] of [['carry', 0.7, 0], ['carry', 3.1, 0], ['carryWalk', 0.4, 1.3], ['carryWalk', 2.2, 1.3], ['carryWalk', 4.5, 1.3]]) {
      const { R } = stand(H, { st, t, sp }); const m = measure(H, R);
      if (m.nan) bad.push(`${H.form} ${st}: ${m.nan} números inválidos`);
      if (m.d > 0.035) bad.push(`${H.form} ${st} t=${t}: a palma a ${(m.d * 100).toFixed(1)} cm da pegada`);
      if (m.inTrunk) bad.push(`${H.form} ${st}: ${m.inTrunk} pontos dentro do tronco`);
      if (m.low < -0.02) bad.push(`${H.form} ${st}: abaixo do chão (${m.low.toFixed(2)})`);
    }
    const m0 = measure(H, stand(H).R); info.push(`${H.form}/${H.grip} ${(m0.d * 100).toFixed(1)} cm`);
  }
  ok('em cada pegada de duas mãos, parado e andando: as palmas na coisa (≤3,5 cm), a coisa fora do tronco e acima do chão', !bad.length, bad.slice(0, 5).join(' · ') || info.join(', ')); }
// (the other grips: on the shoulder the right hand on it, on the head the left hand on it and the thing over the head; hanging
// from the fist the thing under the palm; on the back the thing behind the trunk)
{ const bad = [], info = [];
  const one = (c, civ, gear) => P3.held(person(gear ? { gear } : { carry: c }), civ || 'nordico');
  { const H = one({ k: 'sal', n: 3 }); const { R } = stand(H); const pr = P3.palms(R)[1]; const C = R[B.carry]; const loc = pr.clone().applyMatrix4(C.clone().invert());
    const on = Math.abs(loc.x) < H.size[0] / 2 + 0.05 && Math.abs(loc.y) < H.size[1] / 2 + 0.05 && Math.abs(loc.z) < H.size[2] / 2 + 0.05; const sh = V(-MD.ombroX, MD.ombroDY, 0).applyMatrix4(R[B.chest]);
    if (!on) bad.push(`saco no ombro: a mão direita fora dele (${loc.x.toFixed(2)}, ${loc.y.toFixed(2)}, ${loc.z.toFixed(2)})`);
    if (C.elements[13] < sh.y) bad.push('saco no ombro: abaixo do ombro'); info.push('ombro'); }
  { const H = one({ k: 'water', n: 1, jar: 1 }); const { R } = stand(H); const head = V().setFromMatrixPosition(R[B.head]); const C = R[B.carry]; const pl = P3.palms(R)[0]; const loc = pl.clone().applyMatrix4(C.clone().invert());
    if (C.elements[13] - H.size[1] / 2 < head.y + 0.2) bad.push(`jarro na cabeça: o fundo a ${(C.elements[13] - H.size[1] / 2 - head.y).toFixed(2)} m do pescoço`);
    if (Math.hypot(loc.x, loc.z) > H.size[0] / 2 + 0.05 || Math.abs(loc.y) > H.size[1] / 2 + 0.05) bad.push('jarro na cabeça: a mão esquerda longe dele');
    if (Math.abs(C.elements[5] - 1) > 0.02) bad.push('jarro na cabeça: não está de pé'); info.push('cabeça'); }
  for (const c of [{ k: 'water', n: 1 }, { k: 'moedas', n: 4 }, { k: 'food', n: 1, fish: 'truta' }]) { const H = one(c); const { R } = stand(H, { st: 'carryWalk', t: 1.1, sp: 1.2 }); const pr = P3.palms(R)[1]; const C = R[B.carry];
    const top = V(0, H.size[1] / 2, 0).applyMatrix4(C); if (Math.hypot(pr.x - C.elements[12], pr.z - C.elements[14]) > 0.03 || pr.y < C.elements[13]) bad.push(`${H.form} pendurado: não está sob a palma`);
    if (C.elements[13] - H.size[1] / 2 < -0.02) bad.push(`${H.form} pendurado: arrasta no chão`); void top; info.push(H.form); }
  { const H = one({ k: 'sal', n: 3 }, 'asteca'); const { R } = stand(H); const loc = V().setFromMatrixPosition(R[B.carry]).applyMatrix4(R[B.chest].clone().invert());
    if (!(loc.z < -0.12)) bad.push(`nas costas: o saco não está atrás do tronco (z ${loc.z.toFixed(2)})`); info.push('costas'); }
  ok('no ombro, na cabeça, pendurado da mão e nas costas: cada coisa onde a pegada diz, a mão nela', !bad.length, bad.slice(0, 4).join(' · ') || info.join(', ')); }

// ------------------------------ 3b. the load and the head: the shoulder it rests on, the palm on it (L-2854) ------------------------------
// (every load the game's own tables give — each good, each mark the load's reader looks at, each gear, in the hands of each people —, on the
// thinnest, the stoutest, the tallest, the smallest body of a people's founders and a woman's, standing and at four moments of the walk and
// of the run; with every hair, beard, hat and helmet there is. The shapes are the ones drawn: the thing's own triangles, the skin's own points)
{ const B3 = G.Body3D, BM = G.BODYMESH, bytes = require('../mala.js').bytes;
  if (!G.Rosto) run('js/rosto.js'); if (!G.Genoma) run('js/genoma.js'); if (!G.ItemArt) { run('js/itemforma.js'); run('js/itemarte.js'); }
  const TR = new THREE.Triangle(), Q1 = V();
  // the thing: its triangles; what of it is over a point — inside (its winding number, by a ray) and how far the skin of it is
  const THING = {}; const thing = f => { if (THING[f]) return THING[f]; const T = [], bb = new THREE.Box3(); for (const g of P3.heldGeo(f)) { g.computeBoundingBox(); bb.union(g.boundingBox); const p = g.attributes.position.array, I = g.index.array; for (let i = 0; i < I.length; i += 3) { TR.setFromAttributeAndIndices(g.attributes.position, I[i], I[i + 1], I[i + 2]); if (TR.getArea() > 1e-9) for (let k = 0; k < 3; k++) T.push(p[I[i + k] * 3], p[I[i + k] * 3 + 1], p[I[i + k] * 3 + 2]); } } return (THING[f] = { T, bb }); };
  const inside = (F, p) => { if (!F.bb.containsPoint(p)) return false; const T = F.T; let n = 0; // (a ray a little off the axes)
    const dx = 0.013, dy = 1, dz = 0.0071; for (let i = 0; i < T.length; i += 9) { const ax = T[i] - p.x, ay = T[i + 1] - p.y, az = T[i + 2] - p.z, bx = T[i + 3] - p.x, by = T[i + 4] - p.y, bz = T[i + 5] - p.z, cx = T[i + 6] - p.x, cy = T[i + 7] - p.y, cz = T[i + 8] - p.z;
      const u = dx * (cy * bz - cz * by) + dy * (cz * bx - cx * bz) + dz * (cx * by - cy * bx), v = dx * (ay * cz - az * cy) + dy * (az * cx - ax * cz) + dz * (ax * cy - ay * cx), w = dx * (by * az - bz * ay) + dy * (bz * ax - bx * az) + dz * (bx * ay - by * ax);
      if (!((u >= 0 && v >= 0 && w >= 0) || (u <= 0 && v <= 0 && w <= 0))) continue; const det = u + v + w; if (!det) continue;
      if ((u * (ax * dx + ay * dy + az * dz) + v * (bx * dx + by * dy + bz * dz) + w * (cx * dx + cy * dy + cz * dz)) / det > 0) n += det > 0 ? 1 : -1; }
    return n !== 0; };
  const near = (F, p, max) => { let d = max === undefined ? 9 : max; const T = F.T; for (let i = 0; i < T.length; i += 9) { let out = false; for (let k = 0; k < 3; k++) { const q = k === 0 ? p.x : k === 1 ? p.y : p.z; if (Math.min(T[i + k], T[i + 3 + k], T[i + 6 + k]) - q > d || q - Math.max(T[i + k], T[i + 3 + k], T[i + 6 + k]) > d) { out = true; break; } } if (out) continue;
    TR.a.set(T[i], T[i + 1], T[i + 2]); TR.b.set(T[i + 3], T[i + 4], T[i + 5]); TR.c.set(T[i + 6], T[i + 7], T[i + 8]); TR.closestPointToPoint(p, Q1); d = Math.min(d, Q1.distanceTo(p)); } return d; };
  // the skin: the points of a mesh of the body, moved by a person's shape, bent by the rows the drawing wrote
  const SK = {}; const sk = n => SK[n] || (SK[n] = { n: BM.meshes[n].n, pos: B3.pontos(n), bi: bytes(BM.meshes[n].bi), bw: bytes(BM.meshes[n].bw) });
  const pts = (n, keep, max) => { const m = sk(n), o = []; for (let i = 0; i < m.n; i++) if (keep(m.pos[i * 3], m.pos[i * 3 + 1], m.pos[i * 3 + 2], m, i)) o.push(i); const st = Math.max(1, Math.floor(o.length / (max || 1e9))); return o.filter((x, k) => k % st === 0); };
  const skin = (n, L, list) => { const m = sk(n), buf = B3._buf(), d = L.fe ? B3.morphOf(n, L.fe.w) : null; return list.map(i => { let x = 0, y = 0, z = 0; const px = m.pos[i * 3] + (d ? d[i * 3] : 0), py = m.pos[i * 3 + 1] + (d ? d[i * 3 + 1] : 0), pz = m.pos[i * 3 + 2] + (d ? d[i * 3 + 2] : 0);
    for (let k = 0; k < 4; k++) { const w = m.bw[i * 4 + k] / 255; if (!w) continue; const o = m.bi[i * 4 + k] * 12; x += w * (buf[o] * px + buf[o + 1] * py + buf[o + 2] * pz + buf[o + 3]); y += w * (buf[o + 4] * px + buf[o + 5] * py + buf[o + 6] * pz + buf[o + 7]); z += w * (buf[o + 8] * px + buf[o + 9] * py + buf[o + 10] * pz + buf[o + 11]); } return V(x, y, z); }); };
  const CRANIO = {}, OMBRO = {}, BRACO = {}; const iB = n => BM.bones.indexOf(n), arm = new Set(['faR', 'elHR'].map(iB)), mao = new Set(['hdR', 'fgR', 'tbR'].map(iB)), MAO = {};
  for (const c of ['corpoM', 'corpoF']) { CRANIO[c] = pts(c, (x, y) => y > 1.575, 400); OMBRO[c] = pts(c, (x, y, z) => x < -0.05 && x > -0.34 && y > 1.4 && y < 1.575); BRACO[c] = pts(c, (x, y, z, m, i) => arm.has(m.bi[i * 4]), 200); MAO[c] = pts(c, (x, y, z, m, i) => mao.has(m.bi[i * 4]), 200); }
  // (what goes on a head: every mesh of the skin that reaches over the chin and is not a body; every helmet of the catalogue)
  const PECAS = Object.keys(BM.meshes).filter(n => !/_\d$/.test(n) && !/^corpo/.test(n) && B3.pontos(n) && BM.meshes[n].n && (() => { const p = B3.pontos(n); let h = 0; for (let i = 1; i < p.length; i += 3) h = Math.max(h, p[i]); return h > 1.62; })());
  const ELMOS = G.Itens.KINDS.elmo.mats.map(m => 'elmo.' + m); const PP = {}; for (const n of PECAS) PP[n] = pts(n, (x, y) => y > 1.575, 300);
  // the loads, asked of the code: the goods' table, the marks and the gears its reader names, the peoples
  const src = fs.readFileSync(path.join(ROOT, 'js/people3d.js'), 'utf8'), rd = src.slice(src.indexOf('function loadForm('), src.indexOf('function mergeParts(')); const marks = [...new Set([...rd.matchAll(/\bc\.([a-zA-Z]+)\b/g)].map(m => m[1]))].filter(m => !['k', 'n', 'fishCol'].includes(m)), gears = [...new Set([...rd.matchAll(/gear === '(\w+)'/g)].map(m => m[1]))];
  const povos = [...new Set(['classico', ...Object.keys(G.CIVS || G.Civ && G.Civ.CIVS || {})])]; for (const c of ['nordico', 'grego', 'romano', 'egipcio', 'asteca']) if (!povos.includes(c)) povos.push(c);
  const CARGAS = new Map(); for (const civ of povos) { const put = o => { const H = P3.held(person(o), civ); if (H) { const q = CARGAS.get(H.form + '/' + H.grip); if (!q || H.kg > q.kg) CARGAS.set(H.form + '/' + H.grip, H); } };
    for (const n of [1, 4]) { for (const k in P3.GOOD) put({ carry: { k, n } }); for (const m of marks) put({ carry: { k: 'food', n, [m]: 1 } }); } for (const g of gears) put({ gear: g }); }
  const OMB = [...CARGAS.values()].filter(H => H.grip === 'ombro');
  // the bodies: of a few hundred founders, those at the edges
  const FO = []; for (let i = 0; i < 360; i++) for (const [age, g] of [[10, 'm'], [14, 'f'], [30, 'm'], [30, 'f'], [66, 'm']]) { const civ = povos[i % povos.length], v = person({ id: 50000 + i, age, g, genoma: G.Genoma.founder(50000 + i, civ, 0.4, 4242) }); const L = P3.look(v); if (L.fe) FO.push({ v: Object.assign({}, v), s: L.s, girth: L.fe.girth }); }
  const by = (f, l) => l.reduce((a, b) => (f(b) > f(a) ? b : a)), ad = FO.filter(q => q.v.age >= 18); const CORPOS = [['a mais magra', by(q => -q.girth, ad)], ['a mais gorda', by(q => q.girth, ad)], ['a mais alta', by(q => q.s, FO)], ['a mais baixa que carrega', by(q => -q.s, FO)], ['uma mulher', by(q => -Math.abs(q.girth - 1), ad.filter(q => q.v.g === 'f'))]];
  const MOM = [['carry', 0.7, 0], ...[0, 1.57, 3.14, 4.71].map(t => ['carryWalk', t, 1.3]), ...[0, 1.57, 3.14, 4.71].map(t => ['run', t, 3.2])];
  const NADA = Object.assign({}, P3.NO_INV);
  const veste = (q, o) => { const v = person(Object.assign({}, q.v, { id: q.v.id })); const L = P3.look(v); L.torch = L.lantern = false; L.ground = 0; L.plant = [{ on: 0 }, { on: 0 }]; L.inv = Object.assign({}, NADA, { cabeca: o && o.elmo || null }); L.out = Object.assign({}, L.out, { hatM: null, hairM: null, beard: null }, o && o.peca ? { [/^(barba|curta|bigode)$/.test(o.peca) ? 'beard' : PP[o.peca].cabelo ? 'hairM' : 'hatM']: o.peca } : null); return L; };
  { const HA = new Set([].concat(...Object.values(G.Look3D.HAIRS || {})).filter(x => typeof x === 'string')); for (const n of PECAS) PP[n].cabelo = HA.has(n) || /^(curto|chanel|longo|ondulado|cacheado|crespo|coque|trancas|rabo|entradas|peruca|careca)$/.test(n); }
  const poe = (H, L, [st, t, sp], look) => { L.held = H; L.carry = true; const pose = Object.assign(A.POSE0(), A.hold(A.pose(st, t, sp), L, st, t, sp)); pose.holdW = 1; if (look) pose.lookY = look; let R; B3.begin(); const r0 = P3.rig; P3.rig = function (...a) { return (R = r0.apply(this, a)); }; try { P3.body(0, 0, 0, 0, Math.PI / 2, pose, L, null); } finally { P3.rig = r0; } B3.end(); return { R, pose, inv: R[B.carry].clone().invert() }; };
  const dentro = (F, P, inv) => { let n = 0, deep = 0; for (const p of P) { p.applyMatrix4(inv); if (inside(F, p)) { n++; deep = Math.max(deep, near(F, p)); } } return [n, deep]; };
  const pecas = (o, L, R) => { if (o.peca) return skin(o.peca, L, PP[o.peca]); const b = G.ItemArt.raw(o.elmo, 0).pos, a = []; for (let i = 0; i < b.length; i += 9) if (b[i + 1] > 0.035) a.push(V(b[i], b[i + 1], b[i + 2]).applyMatrix4(R[B.head])); return a; };
  // (what is soft on a head — a straw brim, cloth, hair — gives where the thing presses it; metal and bone do not)
  const DURAS = new Set(['elmo', 'galea', 'coroa', 'penacho']), MOLE = 0.035;
  const TAB = {}, bad = []; let casos = 0; const row = k => TAB[k] || (TAB[k] = { cr: 0, crN: 0, pe: 0, peQ: '', sink: 0, far: 0, palm: 0, elb: [999, 0], arm: 0, mao: 0, reach: 0, reachP: 0, palha: 0, meio: -9, boca: 9 });
  const vaso = H => H.size[1] > H.size[2] && H.size[1] >= H.size[0]; // (tall: it lies down on the shoulder, its top forward and up)
  // (the head, in every grip — bare, and what rides ON a head sits in the crown of it by a finger's breadth, as it always has; on the shoulder with everything worn too)
  for (const H of CARGAS.values()) { const F = thing(H.form), T = row(H.form + '/' + H.grip);
    for (const [cn, q] of CORPOS) { const L = veste(q), body = L.fem ? 'corpoF' : 'corpoM';
      for (const m of MOM) { const { R, inv } = poe(H, L, m); casos++;
        const [n, deep] = dentro(F, skin(body, L, CRANIO[body]), inv); if (n > T.crN) T.crN = n; T.cr = Math.max(T.cr, deep); if (deep > (H.grip === 'cabeca' ? 0.015 : 0.01)) bad.push(`${H.form}/${H.grip}, ${cn}, ${m[0]}: ${n} de ${CRANIO[body].length} pontos da cabeça dentro da coisa, até ${(deep * 100).toFixed(1)} cm`);
        if (H.grip !== 'ombro') continue;
        // (the shoulder: how deep in the thing its skin goes, how far the thing is from it)
        let sink = 0, far = 9; for (const p of skin(body, L, OMBRO[body])) { p.applyMatrix4(inv); if (inside(F, p)) { sink = Math.max(sink, near(F, p)); far = 0; } else if (far > 0) far = near(F, p, far); }
        T.sink = Math.max(T.sink, sink); T.far = Math.max(T.far, far); if (sink > 0.02) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: ${(sink * 100).toFixed(1)} cm afundada nele`); if (far > 0.006) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: a ${(far * 100).toFixed(1)} cm dele, no ar`);
        // (the hand: the middle of the palm at the thing's skin, near its front; the arm as one keeps it: the elbow under the shoulder, bent
        // but not folded; no forearm through the thing)
        const p = P3.palms(R)[1], pl = p.clone().applyMatrix4(inv), dp = near(F, pl); T.palm = Math.max(T.palm, dp); if (dp > 0.035) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: a palma a ${(dp * 100).toFixed(1)} cm dela`);
        const c = V().setFromMatrixPosition(R[B.carry]).applyMatrix4(R[B.chest].clone().invert()), pc = p.clone().applyMatrix4(R[B.chest].clone().invert()); if (pc.z < 0.08 / L.s) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: a mão não está à frente (${(pc.z * 100).toFixed(0)} cm)`); if (c.z > 0.001) bad.push(`${H.form} no ombro: o peso à frente do pescoço`);
        // (and on the shoulder: its middle no farther out than four centimetres past the arm's joint — on grown bodies; the ten-year-old,
        // who carries none of these in the game, is held to the bare head alone. What is tall has its mouth up)
        const jx = V().setFromMatrixPosition(R[B.shR]).applyMatrix4(R[B.chest].clone().invert()).x, alem = (jx - c.x) * L.s; if (q.v.age >= 16) { T.meio = Math.max(T.meio, alem); if (alem > 0.042) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: o meio ${(alem * 100).toFixed(1)} cm para fora da junta do ombro`); }
        if (vaso(H)) { const e = R[B.carry].elements, up = Math.asin(e[5] / Math.hypot(e[4], e[5], e[6])) * 180 / Math.PI; T.boca = T.boca === 9 ? up : Math.min(T.boca, up); if (up < (m[0] === 'run' ? 0 : 10)) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: a boca a ${up.toFixed(0)}° do horizonte`); }
        const S = V().setFromMatrixPosition(R[B.shR]), E = V().setFromMatrixPosition(R[B.faR]), W = V().setFromMatrixPosition(R[B.hdR]); const an = S.clone().sub(E).angleTo(W.clone().sub(E)) * 180 / Math.PI; T.elb = [Math.min(T.elb[0], an), Math.max(T.elb[1], an)]; if (an < 35 || an > 150 || E.y > S.y) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: o cotovelo a ${an.toFixed(0)}°${E.y > S.y ? ', acima do ombro' : ''}`);
        { const [, d2] = dentro(F, skin(body, L, BRACO[body]), inv); T.arm = Math.max(T.arm, d2); if (d2 > 0.02) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: o antebraço ${(d2 * 100).toFixed(1)} cm dentro dela`);
          // (the fingers close on it: no deeper than their own thickness and a little)
          const [, d3] = dentro(F, skin(body, L, MAO[body]), inv); T.mao = Math.max(T.mao, d3); if (d3 > 0.04) bad.push(`${H.form} no ombro, ${cn}, ${m[0]}: os dedos ${(d3 * 100).toFixed(1)} cm dentro dela`); }
        // (how far it reaches out from the body's middle — the wall, the door)
        for (let i = 0; i < F.T.length; i += 9) { const w = V(F.T[i], F.T[i + 1], F.T[i + 2]).applyMatrix4(R[B.carry]); T.reach = Math.max(T.reach, Math.abs(w.x)); }
      } }
    if (H.grip !== 'ombro') continue;
    // (all there is to wear on a head: on a grown body and on the smallest)
    for (const q of [CORPOS[4][1], CORPOS[3][1]]) for (const o of [...PECAS.map(peca => ({ peca })), ...ELMOS.map(elmo => ({ elmo }))]) { const L = veste(q, o); for (const m of [MOM[0], MOM[1], MOM[3], MOM[6]]) { const { R, inv } = poe(H, L, m); casos++;
      const P = pecas(o, L, R);
      const [n, deep] = dentro(F, P, inv); if (o.peca === 'chapeu') { T.palha = Math.max(T.palha, deep); for (let i = 0; i < F.T.length; i += 9) T.reachP = Math.max(T.reachP, Math.abs(V(F.T[i], F.T[i + 1], F.T[i + 2]).applyMatrix4(R[B.carry]).x)); } if (deep > T.pe) { T.pe = deep; T.peQ = o.peca || o.elmo; } const mole = o.peca && !DURAS.has(o.peca); if (deep > (mole ? MOLE : 0.01)) bad.push(`${H.form} no ombro: ${n} de ${P.length} pontos de «${o.peca || o.elmo}» dentro da coisa, até ${(deep * 100).toFixed(1)} cm`); } }
  }
  const c1 = x => (x * 100).toFixed(1); console.log(`  a carga e a cabeça: ${CARGAS.size} cargas (${OMB.length} ao ombro), ${CORPOS.map(([n, q]) => `${n} ${(q.s * 1.75).toFixed(2)} m, corpo ${q.girth.toFixed(2)}`).join('; ')}; ${PECAS.length} cabelos, barbas e chapéus, ${ELMOS.length} elmos; ${casos} posturas`);
  for (const k in TAB) { const T = TAB[k]; console.log(`  ${k.padEnd(20)} cabeça: ${String(T.crN).padStart(3)} pontos dentro, até ${c1(T.cr).padStart(4)} cm` + (k.endsWith('/ombro') ? ` · o que ela veste: até ${c1(T.pe)} cm ${T.peQ} (a aba de palha ${c1(T.palha)}) · ombro: afunda ${c1(T.sink)}, longe ${c1(T.far)} cm · palma ${c1(T.palm)} cm · cotovelo ${T.elb.map(x => x.toFixed(0)).join('–')}° · antebraço dentro ${c1(T.arm)}, dedos ${c1(T.mao)} cm · alcança ${(T.reach * 100).toFixed(0)} cm para o lado (com o chapéu de palha ${(T.reachP * 100).toFixed(0)}) · o meio ${T.meio > 0 ? '+' : ''}${c1(T.meio)} cm da junta${T.boca < 9 || vaso({ size: P3.FORM[k.split('/')[0]].sz }) ? ` · a boca a ${T.boca.toFixed(0)}°` : ''}` : '')); }
  if (process.env.QA_VERB) { const Z = {}; for (const b of bad) { const k = b.replace(/[\d.]+/g, '#'); Z[k] = [(Z[k] ? Z[k][0] : 0) + 1, Math.max(Z[k] ? Z[k][1] : 0, +(b.match(/([\d.]+)(?: cm|°)/) || [0, 0])[1])]; } for (const k in Z) console.log('   ', k, Z[k].join(' × ')); }
  ok('a cabeça livre em toda pegada, a carga pousada no ombro (nem no ar nem afundada), a palma nela, à frente, o braço como se aguenta uma hora', !bad.length, bad.length ? `${bad.length} faltas: ` + bad.filter((x, i, a) => a.findIndex(y => y.slice(0, 12) === x.slice(0, 12)) === i).slice(0, 9).join(' · ') : `${CARGAS.size} cargas, ${CORPOS.length} corpos, ${MOM.length} momentos, ${PECAS.length + ELMOS.length} coisas na cabeça`); 
  // (and turned to look at someone, toward the load or away from it: the head still out of it, what it wears no deeper than the brim bends)
  { const vira = []; for (const H of OMB) { const F = thing(H.form); for (const q of [CORPOS[2][1], CORPOS[4][1]]) for (const o of [null, ...PECAS.map(peca => ({ peca })), ...ELMOS.map(elmo => ({ elmo }))]) for (const ly of [-1, 1]) { const L = veste(q, o), body = L.fem ? 'corpoF' : 'corpoM', { R, inv } = poe(H, L, MOM[0], ly);
      const [, d] = dentro(F, !o ? skin(body, L, CRANIO[body]) : pecas(o, L, R), inv); if (d > (!o ? 0.01 : o.peca && !DURAS.has(o.peca) ? 0.045 : 0.02)) vira.push(`${H.form}, olhando ${ly < 0 ? 'para a' : 'para longe da'} carga, ${o ? o.peca || o.elmo : 'a cabeça nua'}: ${(d * 100).toFixed(1)} cm`); } }
    ok('quem leva a carga e olha para o lado não mete a cabeça nela', !vira.length, vira.slice(0, 9).join(' · ') || 'para os dois lados, com tudo o que se usa na cabeça'); }
  // (one thing, drawn once: whoever has on the shoulder the very thing the trade keeps on the back — the fisher of a people of nets, the
  // sailor with the oar — is not drawn with two; and all that the catalogue lets one keep on the back, with every load on the shoulder and
  // every bale on the back: no point of either inside the other, making room with the lift and, with no gesture, in a third of a second)
  { const dois = [], cruza = []; let n = 0; const so = (k, L, w) => { L.reach = w ? { X: 0.4, Y: 0, Z: 0, w } : null; return poe(k, L, MOM[0]).R; };
    const NAS = []; for (const k in G.Itens.KINDS) for (const m of G.Itens.KINDS[k].mats || []) if (G.Itens.fits(k + '.' + m, 'costas') && P3.toolGeo(k + '.' + m, 0)) { NAS.push(k + '.' + m); break; }
    const solid = key => { const g = P3.toolGeo(key, 0), p = g.attributes.position.array, I = g.index.array, T = []; for (const i of I) T.push(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]); g.computeBoundingBox(); return { T, bb: g.boundingBox }; };
    const CHEIAS = new Set(['escudo']); // (the closed shapes a point can be inside of)
    for (const H of [...OMB, ...[...CARGAS.values()].filter(H => H.larga)]) for (const key of NAS) for (const peca of [null, 'chapeu']) { const L = veste(CORPOS[4][1], peca ? { peca } : null); L.inv = Object.assign({}, NADA, { costas: key }); n++; const k0 = key.split('.')[0];
      const R = so(H, L, 0), X = P3.RX; if (k0 === H.form) { if (X.kB) dois.push(`${key} no ombro e nas costas`); continue; } if (!X.kB) { dois.push(`${key} sumiu das costas de quem leva ${H.form}`); continue; }
      const F = thing(H.form), p = P3.toolGeo(key, 0).attributes.position, ic = R[B.carry].clone().invert(), at = X.costas.clone(), q = V(); let hit = 0; for (let i = 0; i < p.count; i++) { q.fromBufferAttribute(p, i).applyMatrix4(at).applyMatrix4(ic); if (inside(F, q)) hit++; }
      if (CHEIAS.has(k0)) { const S = solid(key), ib = at.clone().invert(); for (let i = 0; i < F.T.length; i += 3) { q.set(F.T[i], F.T[i + 1], F.T[i + 2]).applyMatrix4(R[B.carry]).applyMatrix4(ib); if (inside(S, q)) hit++; } }
      if (hit) cruza.push(`${key} por dentro de ${H.form} (${hit} de ${p.count} pontos)`); if (peca) continue;
      const passo = (a, b) => { const e = a.elements, f = b.elements; return Math.max(V(e[4], e[5], e[6]).normalize().angleTo(V(f[4], f[5], f[6]).normalize()), V(e[12], e[13], e[14]).distanceTo(V(f[12], f[13], f[14])) * 2); };
      let last = null, max = 0; for (let k = 0; k <= 40; k++) { so(H, L, k / 40); const M = X.costas.clone(); if (last) max = Math.max(max, passo(last, M)); last = M; } if (max > 0.12) cruza.push(`${key} salta ao levantar ${H.form}`);
      // (the world takes the load with no gesture, and gives it back: sixty frames a second)
      const mem = {}; last = null; max = 0; L.reach = null; for (let k = 0; k < 60; k++) { const tem = k < 5 || k > 30; if (P3.abreCostas) { L.held = tem ? H : null; P3.abreCostas(mem, L, 1 / 60); } const R = poe(tem ? H : null, L, MOM[0]).R; const M = R[B.chest].clone().invert().multiply(X.costas); if (last) max = Math.max(max, passo(last, M)); last = M; } if (max > 0.15) cruza.push(`${key} salta quando ${H.form} some das mãos sem gesto`); }
    ok('uma coisa só: a rede e o remo do ombro não se veem também nas costas, e o que fica nas costas abre lugar à carga, sem salto', !dois.length && !cruza.length, [...new Set(dois), ...cruza].slice(0, 9).join(' · ') || `${n} casos, ${NAS.length} coisas do catálogo`); }
  // (a bale swung to the back: round by the shoulder, never through the trunk or the head, the hands on it and then on its ropes, no jump)
  { const mau = []; let n = 0; const LG = [...CARGAS.values()].filter(H => H.larga); if (!LG.length) mau.push('nenhuma carga larga vai às costas');
    for (const H of LG) for (const q of [CORPOS[2][1], CORPOS[4][1]]) { const F = thing(H.form), L = veste(q), body = L.fem ? 'corpoF' : 'corpoM', TR0 = pts(body, (x, y) => y > 1.05 && Math.abs(x) < 0.17, 300); let last = null, ml = [null, null];
      for (let k = 0; k <= 60; k++) { const w = 1 - k / 60; L.reach = w ? { X: 0.5 * L.s, Y: 0.22, Z: 0, w } : null; const { R, inv } = poe(H, L, MOM[0]); n++; const [m, d] = dentro(F, skin(body, L, TR0), inv); if (d > 0.03) mau.push(`${H.form}, a ${(k / 60).toFixed(2)} do caminho: ${m} pontos do corpo ${(d * 100).toFixed(0)} cm dentro dele`);
        const c = V().setFromMatrixPosition(R[B.carry]); if (last && c.distanceTo(last) > 0.09) mau.push(`${H.form} salta ${(c.distanceTo(last) * 100).toFixed(0)} cm num quadro`); last = c;
        P3.palms(R).forEach((p, i) => { p = p.clone(); if (ml[i] && p.distanceTo(ml[i]) > 0.1) mau.push(`a mão salta ${(p.distanceTo(ml[i]) * 100).toFixed(0)} cm a levar ${H.form}`); ml[i] = p; }); } L.reach = null; }
    ok('o que é largo de mais para um ombro vai às costas, em volta do corpo', !mau.length, [...new Set(mau)].slice(0, 9).join(' · ') || `${LG.map(H => H.form).join(', ')}: ${n} quadros`); } }

// ------------------------------ 4. the weight in the pose ------------------------------
{ const light = P3.held(person({ carry: { k: 'food', n: 1, berries: 1 } }), 'nordico'), heavy = P3.held(person({ carry: { k: 'stone', n: 4 } }), 'nordico'), crate = P3.held(person({ carry: { k: 'food', n: 4, crate: 1 } }), 'nordico');
  const lean = H => stand(H).pose.lean, knee = H => stand(H).pose.knL;
  const lL = lean(light), lC = lean(crate), lH = lean(heavy); const kid = stand(crate, { str: 0.35 }).pose.lean;
  const bucket = P3.held(person({ carry: { k: 'water', n: 1 } }), 'nordico'); const sw = stand(bucket).pose.sway;
  const back = P3.held(person({ carry: { k: 'sal', n: 3 } }), 'asteca'); const lb = lean(back);
  const c1 = lL > lC && lC > lH && kid < lC && knee(heavy) > knee(light) && sw < 0 && lb > 0.1;
  ok('o peso na pose: mais pesado, mais para trás e os joelhos mais dobrados; uma criança se inclina mais com a mesma caixa; o balde inclina para o outro lado; a carga nas costas curva para a frente', c1,
    `inclinação (negativa: para trás) cesta ${lL.toFixed(2)} · caixa ${lC.toFixed(2)} · pedras ${lH.toFixed(2)} · a caixa numa criança ${kid.toFixed(2)} · joelho pedras ${knee(heavy).toFixed(2)} contra cesta ${knee(light).toFixed(2)} · balde: ${sw.toFixed(2)} · nas costas ${lb.toFixed(2)}`); }

// ------------------------------ 5. the reach down to a load on the ground, and the lift ------------------------------
{ const H = P3.held(person({ carry: { k: 'food', n: 2, crate: 1, fish: 'arenque', fishCol: '#a8c0d0' } }), 'nordico');
  const P = [0, H.size[1] / 2, 0.62]; // (a crate on the ground before the feet — the body faces +Z with yaw π/2)
  const rows = []; const bad = [];
  for (const w of [1, 0.75, 0.5, 0.25, 0]) {
    const { R, pose } = stand(H, { reach: { X: P[0], Y: P[1], Z: P[2], w } }); const m = measure(H, R); const c = V().setFromMatrixPosition(R[B.carry]);
    rows.push({ w, y: +c.y.toFixed(2), palm: +(m.d * 100).toFixed(1), crouch: +pose.crouch.toFixed(2) });
    if (m.nan) bad.push(`w=${w}: números inválidos`); if (m.d > 0.045) bad.push(`w=${w}: a palma a ${(m.d * 100).toFixed(1)} cm`); if (m.inTrunk) bad.push(`w=${w}: dentro do tronco`); if (m.low < -0.025) bad.push(`w=${w}: abaixo do chão`);
  }
  const atGround = Math.abs(rows[0].y - P[1]) < 0.03, rises = rows.every((r, i) => !i || r.y >= rows[i - 1].y - 0.005), bends = rows[0].crouch > 0.3 && rows[4].crouch < 0.1;
  ok('levantar do chão: com o alcance inteiro a caixa está no chão diante dos pés e o corpo agachado; ela sobe até o peito sem largar as mãos', !bad.length && atGround && rises && bends, bad.slice(0, 3).join(' · ') || rows.map(r => `w ${r.w}: y ${r.y} m, palma ${r.palm} cm, agachado ${r.crouch}`).join(' · '));
  // (the empty hands reaching for it, before the world puts it in them)
  const L = P3.look(person({})); L.ground = 0; L.plant = [{ on: 0 }, { on: 0 }]; L.reach = { X: P[0], Y: P[1], Z: P[2], w: 1, wid: H.size[0] };
  const pose = Object.assign(A.POSE0(), A.hold(A.pose('idle', 0.7, 0), L, 'idle', 0.7, 0)); const R = P3.rig(0, 0, 0, Math.PI / 2, pose, L); const pl = P3.palms(R);
  const dl = pl[0].distanceTo(V(P[0] + H.size[0] / 2, P[1], P[2])), dr = pl[1].distanceTo(V(P[0] - H.size[0] / 2, P[1], P[2]));
  ok('as mãos vazias alcançam a caixa no chão antes de o mundo passá-la às mãos', Math.max(dl, dr) < 0.06, `palma esquerda a ${(dl * 100).toFixed(1)} cm, direita a ${(dr * 100).toFixed(1)} cm do lado da caixa; agachado ${pose.crouch.toFixed(2)}`); }

// ------------------------------ 6. the world's people: reaching, lifting, setting down as the world's acts say ------------------------------
{ const v = person({ act: 'lift' }); const s = { yaw: Math.PI / 2, X: 0, Z: 0 }; const steps = []; const dt = 1 / 30;
  const L0 = () => { const L = P3.look(v); L.ground = 0; return L; };
  for (let k = 0; k < 24; k++) { const L = L0(); P3.reachOf(s, v, L, 0, 0, 0, dt); steps.push(['alcança', L.reach ? +L.reach.w.toFixed(2) : 0, !!L.held]); }
  v.carry = { k: 'food', n: 2, crate: 1, fish: 'arenque', fishCol: '#a8c0d0' }; // (the world's contact: the crate passes to the hands)
  let liftY = []; for (let k = 0; k < 20; k++) { const L = L0(); P3.reachOf(s, v, L, 0, 0, 0, dt); const pose = Object.assign(A.POSE0(), A.hold(A.pose('carry', k * dt, 0), L, 'carry', k * dt, 0)); pose.holdW = 1; L.plant = [{ on: 0 }, { on: 0 }]; const R = P3.rig(0, 0, 0, Math.PI / 2, pose, L); liftY.push(+R[B.carry].elements[13].toFixed(2)); if (k === 6) v.act = ''; } // (G.Act.ANIM.carregar.act: walking with it)
  v.act = 'lift'; let put = []; for (let k = 0; k < 20; k++) { const L = L0(); P3.reachOf(s, v, L, 0, 0, 0, dt); put.push(L.reach ? +L.reach.w.toFixed(2) : 0); } // (G.Act.ANIM.pousar.act: the same gesture, with the load in the hands)
  v.carry = null; v.act = ''; const L = L0(); P3.reachOf(s, v, L, 0, 0, 0, dt); const after = L.held === null;
  const reached = steps[steps.length - 1][1] > 0.95 && !steps.some(q => q[2]);
  const lifted = liftY[0] < 0.35 && liftY[liftY.length - 1] > 0.9 && liftY.every((y, i) => !i || y >= liftY[i - 1] - 0.01);
  const setdown = put[put.length - 1] > 0.95 && put.every((w, i) => !i || w >= put[i - 1]);
  ok('os moradores: no ato de levantar as mãos vão até a caixa (nada na mão até o mundo passar a caixa); a caixa sobe de onde as mãos estavam; no ato de pousar ela desce; tirada pelo mundo, some da mão', reached && lifted && setdown && after,
    `alcance ${steps.slice(-1)[0][1]} · a caixa subindo ${liftY.slice(0, 3).join(', ')} … ${liftY.slice(-2).join(', ')} m · pousando ${put.slice(-1)[0]} · depois: ${after ? 'mãos vazias' : 'ainda na mão'}`); }

// ------------------------------ 7. the torch and the spear given up; a load set down while the hands work ------------------------------
{ night = 1;
  const torch2 = P3.look(person({ id: 300, moving: true, carry: { k: 'food', n: 2, crate: 1 } })).torch, torch1 = P3.look(person({ id: 303, moving: true, carry: { k: 'water', n: 1 } })).torch, torch0 = P3.look(person({ id: 306, moving: true })).torch;
  night = 0;
  // (the spear in the hand is the inventory's kit — G.Inv.held, a key with its material, 'lanca.pedra' —: the Greek warrior's (the
  // Norse one carries an axe), in the hand without a load, stowed on the back under one — T-1367)
  const isSpear = k => !!k && G.Itens.parse(k)[0] === 'lanca';
  const Ls = P3.look(person({ role: 'guerreiro', civ: 'grego', carry: { k: 'sal', n: 2 } })), spear = isSpear(Ls.inv.mao) || !isSpear(Ls.inv.costas), spear0 = isSpear(P3.look(person({ role: 'guerreiro', civ: 'grego' })).inv.mao);
  const Lw = P3.look(person({ act: 'chop', carry: { k: 'wood', n: 2 } }));
  let down = null; if (Lw.held) { Lw.ground = 0; Lw.plant = [{ on: 0 }, { on: 0 }]; const pose = Object.assign(A.POSE0(), A.hold(A.pose('swing', 0.3, 0), Lw, 'swing', 0.3, 0)); const R = P3.rig(0, 0, 0, Math.PI / 2, pose, Lw); down = R[B.carry].elements[13] - Lw.held.size[1] / 2; }
  ok('de noite, a caixa de duas mãos tira a tocha (o balde numa mão, não); a carga no ombro guarda a lança; trabalhando, a carga espera no chão ao lado', torch0 && !torch2 && torch1 && spear0 && !spear && Lw.held && Lw.held.grip === 'chao' && Math.abs(down) < 0.02,
    `tocha: sem carga ${torch0}, com a caixa ${torch2}, com o balde ${torch1} · lança: ${spear0} → ${spear} · cortando lenha: ${Lw.held ? Lw.held.grip : '-'} com o fundo a ${down === null ? '-' : down.toFixed(3)} m do chão`); }

// ------------------------------ 22c: the things of daily life (D-612) ------------------------------
// (the cup at the lips, the bonds on both wrists, the crutch from under the arm to where the lost leg's foot stands, the ball clear
// of the thigh — each thing given in the hand as the inventory would (L.inv), driven by the game's animator in the gesture that
// holds it; and each one drawn: the bonds in two pieces, one on each wrist)
if (!G.ItemArt) { run('js/itemforma.js'); run('js/itemarte.js'); }
{ const IA = G.ItemArt; const bad = [], info = [];
  const INV0 = { mao: null, outra: null, costas: null, cinto: null, cabeca: null, corpo: null, real: false };
  // (a body driven by the animator in a state, 60 frames a second, walking at sp along +Z; each frame measured)
  function drive(st, o, each) {
    const L = Object.assign(P3.look(person({ age: o.age || 30 })), { plant: [{ on: 0 }, { on: 0 }], ground: 0, gnd: null, held: null, carry: false, reach: null, pair: null, lod: 0, inv: Object.assign({}, INV0, o.inv) });
    const mem = A.memory(), pose = A.POSE0(), I = {}; const dt = 1 / 60; let z = 0;
    for (let i = 0; i < Math.round((o.T || 2.6) / dt); i++) {
      const t = i * dt; z += (o.sp || 0) * dt; const C = A.CLIPS[st];
      Object.assign(I, { st, t, sp: o.sp || 0, yaw: Math.PI / 2, yawV: 0, acc: 0, X: 0, Z: z, ground: 0, s: L.s, run: 0, walk: o.sp ? 1 : 0, over: o.over || null, overK: o.over ? (t % 2) / 2 : undefined, clipK: C ? (C.loop ? (t / C.dur) % 1 : Math.min(1, t / C.dur)) : undefined, drunk: 0, tired: 0, id: 7, porte: null, clock: t });
      A.drive(mem, I, pose, L, dt); const R = P3.rig(0, 0, z, Math.PI / 2, pose, L); each(R, pose, L, t);
    }
  }
  const at = (F, p) => V(p[0], p[1], p[2]).applyMatrix4(F);
  // the cup: at the belly upright; at the sip its rim's near side at the lips, tipped toward the face (the drink, ato-beber)
  for (const key of ['caneca.madeira', 'caneca.barro']) { const m = IA.marks(key); let near = 9, tilt = 0, upright = 1, tipped = false;
    drive('ato-beber', { inv: { mao: key } }, (R, pose, L, t) => { if (!pose.tool) return; const F = R[B.tool]; const hi = R[B.head].clone().invert(); const up = V(F.elements[4], F.elements[5], F.elements[6]).normalize();
      const rim = at(F, m.boca).applyMatrix4(hi), upH = up.clone().transformDirection(hi); const toF = V(0, 0, -1); const inR = toF.sub(upH.clone().multiplyScalar(-upH.z)).normalize(); const lip = rim.add(inR.multiplyScalar(0.042));
      const d = lip.distanceTo(V(0, 0.075, 0.11)); if (d < near) { near = d; tilt = Math.acos(Math.max(-1, Math.min(1, upH.y))) * 180 / Math.PI; tipped = upH.z < -0.15; }
      if (t < 0.2 || t > 2.3) upright = Math.min(upright, up.y); });
    if (near > 0.035) bad.push(`${key}: a borda a ${(near * 100).toFixed(1)} cm dos lábios no gole`); // (3 cm short: the cape over the shoulder, T-1622) if (!(tilt > 30 && tilt < 85) || !tipped) bad.push(`${key}: no gole inclinada ${tilt.toFixed(0)}° (${tipped ? 'para o rosto' : 'não para o rosto'})`);
    if (upright < 0.9) bad.push(`${key}: segurada na barriga deitada (o eixo para cima ${upright.toFixed(2)})`);
    info.push(`${key.split('.')[1]}: a borda a ${(near * 100).toFixed(1)} cm dos lábios, ${tilt.toFixed(0)}°`); }
  // the bonds: the other palm on its place, each ring round its wrist — standing (the posture), walking (the clip over the stride)
  for (const [st, sp, over] of [['bound', 0, null], ['walk', 1.1, 'bound-andar']]) for (const key of ['grilhoes.corda', 'grilhoes.ferro']) { let wr = 0, wl = 0, lp = 0, n = 0;
    const C = G.ItemForma.cuffs, off = IA.grip(key).off;
    drive(st, { sp, over, T: 2, inv: { mao: key } }, (R, pose, L, t) => { if (t < 0.6) return; n++;
      // (the right ring in the right fist's frame, the left in the left's — as the drawing puts them: G.People3D's RX.alg)
      const rR = at(R[B.tool], C.WR), wR = V().setFromMatrixPosition(R[B.hdR]); wr = Math.max(wr, rR.distanceTo(wR));
      const FL = new THREE.Matrix4().copy(R[B.hdL]).multiply(new THREE.Matrix4().makeTranslation(-MD.palmaX, -MD.palmaY, 0)).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2 + (pose.tool ? pose.wristL || 0 : 0))).multiply(new THREE.Matrix4().makeTranslation(-0.051, 0, 0));
      const rL = at(FL, C.WL), wL = V().setFromMatrixPosition(R[B.hdL]); wl = Math.max(wl, rL.distanceTo(wL)); lp = Math.max(lp, at(R[B.tool], off).distanceTo(P3.palms(R)[0])); });
    if (!n || wr > 0.03 || wl > 0.03 || lp > 0.015) bad.push(`${key} ${over || st}: a argola direita a ${(wr * 100).toFixed(1)} cm do pulso, a esquerda a ${(wl * 100).toFixed(1)}, a outra palma a ${(lp * 100).toFixed(1)} cm do lugar dela`);
    else info.push(`${key.split('.')[1]} ${over || st}: argolas a ${(Math.max(wr, wl) * 100).toFixed(1)} cm dos pulsos`); }
  // the crutch: under that armpit, the palm on it, its foot on the ground where the lost leg's foot stands — never under it, swung low
  for (const [side, sp] of [['mao', 0], ['mao', 1.1], ['outra', 1.1]]) { let pad = [9, 0], palm = 0, low = 9, high = 0, kY = [9, 0], ok = 0, n = 0, slip = 0; let last = null;
    drive(sp ? 'walk' : 'idle', { sp, T: 3, inv: { [side]: 'muleta.madeira' } }, (R, pose, L, t) => { if (t < 0.5) return; n++; const CR = P3.CR; if (!CR.ok) return; ok++;
      const sh = V().setFromMatrixPosition(R[CR.k ? B.shR : B.shL]); const dp = CR.A.distanceTo(sh); pad = [Math.min(pad[0], dp), Math.max(pad[1], dp)];
      palm = Math.max(palm, P3.palms(R)[CR.k].distanceTo(CR.G)); low = Math.min(low, CR.T.y); high = Math.max(high, CR.T.y); kY = [Math.min(kY[0], CR.kY), Math.max(kY[1], CR.kY)];
      // (a foot of the crutch down — under a centimetre — keeps its place, as a foot planted does)
      if (CR.T.y < 0.01 && last && last.y < 0.01) slip = Math.max(slip, Math.hypot(CR.T.x - last.x, CR.T.z - last.z) * (sp ? 1 : 0)); last = { x: CR.T.x, y: CR.T.y, z: CR.T.z }; });
    const want = side === 'mao' ? 1 : 0;
    if (ok < n || P3.CR.k !== want) bad.push(`muleta na ${side}: ${ok} de ${n} quadros com ela, do lado ${P3.CR.k}`);
    if (pad[0] < 0.1 || pad[1] > 0.2) bad.push(`muleta na ${side}: a almofada a ${(pad[0] * 100).toFixed(0)}–${(pad[1] * 100).toFixed(0)} cm do ombro`);
    if (palm > 0.012) bad.push(`muleta na ${side}: a palma a ${(palm * 100).toFixed(1)} cm dela`); if (low < -0.005 || high > 0.08) bad.push(`muleta na ${side}: o pé dela de ${(low * 100).toFixed(1)} a ${(high * 100).toFixed(1)} cm do chão`);
    if (kY[0] < 0.9 || kY[1] > 1.1) bad.push(`muleta na ${side}: esticada de ${kY[0].toFixed(2)} a ${kY[1].toFixed(2)}`); if (slip > 0.012) bad.push(`muleta na ${side}: o pé dela escorrega ${(slip * 100).toFixed(1)} cm num quadro`);
    if (!bad.some(b => b.startsWith('muleta na ' + side))) info.push(`muleta ${side}${sp ? ' andando' : ''}: a palma a ${(palm * 100).toFixed(1)} cm, o pé de ${(low * 100).toFixed(1)} a ${(high * 100).toFixed(1)} cm`); }
  // the ball: carried by a child walking, clear of the thigh, above the ground
  { let worst = 9, low = 9; const r = 0.072; const c0 = IA.marks('bola.couro').centro;
    drive('walk', { sp: 0.9, T: 2, age: 8, inv: { mao: 'bola.couro' } }, (R, pose, L, t) => { if (t < 0.5) return; const c = at(R[B.tool], c0); const th = V().setFromMatrixPosition(R[B.thR]), kn = V().setFromMatrixPosition(R[B.snR]);
      const ax = kn.clone().sub(th); const u = Math.max(0, Math.min(1, c.clone().sub(th).dot(ax) / ax.lengthSq())); worst = Math.min(worst, c.distanceTo(th.clone().add(ax.multiplyScalar(u)))); low = Math.min(low, c.y - r * L.s); });
    if (worst < r * 0.75 + 0.07 || low < 0) bad.push(`a bola a ${(worst * 100).toFixed(1)} cm do eixo da coxa, o fundo a ${(low * 100).toFixed(1)} cm do chão`); else info.push(`a bola a ${(worst * 100).toFixed(0)} cm da coxa`); }
  // and drawn: each thing in the frame of the hand that holds it — the bonds in two pieces
  { const v = person({ act: 'bound' }); const L = P3.look(v); L.inv = Object.assign({}, INV0, { mao: 'grilhoes.ferro' }); L.ground = 0; L.plant = [{ on: 0 }, { on: 0 }];
    const pose = Object.assign(A.POSE0(), A.pose('bound', 0, 0)); P3.toolsReset(); G.Body3D.begin(); P3.body(0, 0, 0, 0, Math.PI / 2, pose, L, null); G.Body3D.end();
    const drawn = P3.tools().filter(x => x[0] === 'grilhoes.ferro'); if (drawn.length !== 2) bad.push(`os grilhões desenhados em ${drawn.length} pedaço(s), não em dois`); }
  ok('as coisas do dia (22c): a caneca nos lábios, os grilhões nos dois pulsos, a muleta debaixo do braço até o chão, a bola longe da coxa', !bad.length, bad.length ? bad.slice(0, 6).join(' · ') : info.join(' · ')); }

// ------------------------------ 20a: what is worn — the helmet, the cuirass — and the hair under the helmet ------------------------------
// (the warrior's helmet is the inventory's kit, G.Inv.held(v).cabeca: drawn in its shape on the head, the hat and the hair of the
// outfit giving way to it; a cuirass the outfit's yoked garments give way to — D-349, D-350. Then the worn and the stowed things
// against the body that moves, in every pose, by the game's own rig and the skin bent on the CPU: qa/visual/vestir.js)
if (!G.ItemArt) { run('js/itemforma.js'); run('js/itemarte.js'); } // (the things' shapes, as the game has them: the helmet has no shape of old)
{ const w = person({ role: 'guerreiro', civ: 'grego' }), L = P3.look(w); const head = L.inv.cabeca, bad = [];
  if (!head || G.Itens.parse(head)[0] !== 'elmo') bad.push(`o guerreiro sem elmo do kit (${head})`);
  const out = L.out || {}; if (out.hatM || out.hairM) bad.push(`com o elmo, o chapéu «${out.hatM}» e o cabelo «${out.hairM}» desenhados`);
  const bare = P3.look(person({ role: 'agricultor', civ: 'grego' })); if (bare.inv.cabeca || !bare.out || !bare.out.hairM) bad.push('sem elmo, sem cabelo');
  const pose = A.POSE0(); L.ground = 0; L.plant = [{ on: 0 }, { on: 0 }]; P3.toolsReset(); G.Body3D.begin(); P3.body(0, 0, 0, 0, Math.PI / 2, pose, L, null); G.Body3D.end();
  const drawn = P3.tools().map(x => x[0]); if (head && !drawn.includes(head)) bad.push(`o elmo ${head} não desenhado (${drawn.join(', ')})`);
  ok('o elmo do kit desenhado na cabeça do guerreiro, sem o chapéu e o cabelo da roupa por baixo (sem elmo, o cabelo de sempre)', !bad.length, bad.length ? bad.join(' · ') : `${w.civ}: ${head} desenhado; a roupa sem chapéu e sem cabelo; o agricultor de cabelo «${bare.out.hairM}»`);}
{ const r = require('child_process').spawnSync(process.execPath, [path.join(__dirname, 'vestir.js')], { encoding: 'utf8', timeout: 900000 });
  const lines = String(r.stdout || '').split('\n').filter(l => /^(PASSOU|FALHOU) \| vestir /.test(l));
  for (const l of lines) { const m = l.match(/^(PASSOU|FALHOU) \| vestir (.*?) \| (.*)$/); if (m) ok('vestir: ' + m[2], m[1] === 'PASSOU', m[3]); }
  if (!lines.length || r.status !== 0 && !lines.some(l => l.startsWith('FALHOU'))) ok('vestir: a prova das coisas vestidas rodou', false, (r.stderr || r.error || '').toString().slice(0, 300)); }

console.log(fails.length ? `FALHAS: ${fails.join(', ')}` : 'TUDO PASSOU');
process.exit(fails.length ? 1 : 0);
