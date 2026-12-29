// figuras: the game's own beasts and people, posed and handed over as plain meshes for the art's bas-reliefs and drawings
// (arte/nobre/relevo.py: Figura). Nothing here is a copy of the game's shapes: the skins of js/faunamesh.js and
// js/bodymesh.js, bent by the game's own rigs (G.FaunaAnim, G.People3D.rig), as qa/visual/bichos-pose.js and corpo-rig.js do.
//   node arte/nobre/figuras.js PEDIDO.json SAIDA            → SAIDA.json (what is where) and SAIDA.bin (the numbers)
// PEDIDO: [{ id, bicho: 'cavalo', passo: 'gallop' | 'trot' | 'walk' | 'stand', fase, gesto: 'rear', quando: seconds, sela: 0..1 (graze),
//            ossos: { neck0: [x, y, z] … } (a turn more of a bone, radians, in the beast's own axes), jovem }
//          { id, gente: 'idle' (a state of G.Anim3D), t, sp, fem, pose: { shRp: -1.2 … } (over the state's), veste: ['saiaC', 'capa', 'galea'] }]
// Every one stands at the origin on the ground, facing +Z, in metres.
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.resolve(__dirname, '..', '..'); const [, , PED, OUT] = process.argv;
const pedido = JSON.parse(fs.readFileSync(PED, 'utf8'));
const L = require(path.join(ROOT, 'qa/visual/corpo-rig.js')); const { G, THREE, P3, B3, A } = L;
const run = f => vm.runInThisContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), { filename: f });
let FA = null; const forms = {};
function fauna() { if (FA) return; for (const f of ['mala', 'faunamesh', 'fauna-anim', 'fauna3d', 'fauna-gestos', 'fauna-gesto3d', 'fauna-receitas']) run('js/' + f + '.js'); FA = G.FaunaAnim; }
const I4 = new THREE.Matrix4(); const sp0 = { browse: false, swish: 1 };

function bicho(q) {
  fauna(); const D = G.FAUNAMESH, B = FA.B, NB = FA.BONES.length; const mn = D.species[q.bicho].mesh;
  const f = forms[mn] || (forms[mn] = { J: new Float32Array(D.forms[mn].bind), box: D.forms[mn].box, meta: D.forms[mn].meta }); const m = G.Fauna3D.unpack(D.meshes[mn]); const J = f.J;
  if (!f.hull && G.Fauna3D.hullOf) f.hull = G.Fauna3D.hullOf(mn, n => G.Fauna3D.unpack(D.meshes[n]));
  const LL = (J[B.flL0 * 3 + 1] + J[B.hlL0 * 3 + 1]) * 0.5; const v = { walk: 0.3, trot: 0.9, gallop: 1.8 }[q.passo] || 0;
  const st = { v: v * Math.sqrt(9.8 * LL), ph: q.fase || 0, t: q.t || 0, graze: q.sela || 0, look: q.olha || 0, id: q.n || 0, ears: q.orelhas || 0, tail: q.cauda === undefined ? 0.4 : q.cauda, jaw: q.boca || 0, sit: q.sentado || 0, young: q.jovem || 0, kind: q.bicho, dt: 1 / 30 };
  if (q.gesto) { const d = G.Gestos.DEF[q.gesto].d; st.gx = { gn: q.gesto, gt: q.quando === undefined ? (d > 0 ? d * 0.45 : 1.3) : q.quando, gk: 1, gd: d, gv: q.modo || 0, pn: null, pk: 0 }; }
  const R = FA.quad(THREE, I4, f, sp0, st).map(r => r.clone());
  // (a turn more of a bone: everything that hangs from it turns with it about its joint)
  for (const k in q.ossos || {}) { const b0 = B[k], a = q.ossos[k]; const e = R[b0].elements, T = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(a[0], a[1], a[2], 'YXZ'));
    const M = new THREE.Matrix4().makeTranslation(e[12], e[13], e[14]).multiply(T).multiply(new THREE.Matrix4().makeTranslation(-e[12], -e[13], -e[14]));
    for (let b = 0; b < NB; b++) { let p = b; while (p >= 0 && p !== b0) p = p === FA.PARENT[p] ? -1 : FA.PARENT[p]; if (p === b0) R[b].premultiply(M); } }
  const P = new Float32Array(m.n * 3); const e = R.map(r => r.elements);
  for (let i = 0; i < m.n; i++) { const x = m.pos[i * 3], y = m.pos[i * 3 + 1], z = m.pos[i * 3 + 2]; let X = 0, Y = 0, Z = 0;
    for (let k = 0; k < 4; k++) { const w = m.bw[i * 4 + k] / 255; if (!w) continue; const b = m.bi[i * 4 + k], M = e[b]; const px = x - J[b * 3], py = y - J[b * 3 + 1], pz = z - J[b * 3 + 2];
      X += w * (M[0] * px + M[4] * py + M[8] * pz + M[12]); Y += w * (M[1] * px + M[5] * py + M[9] * pz + M[13]); Z += w * (M[2] * px + M[6] * py + M[10] * pz + M[14]); }
    P[i * 3] = X; P[i * 3 + 1] = Y; P[i * 3 + 2] = Z; }
  const juntas = {}; for (let b = 0; b < NB; b++) juntas[FA.BONES[b]] = [e[b][12], e[b][13], e[b][14]].map(x => +x.toFixed(4));
  { const nz = f.meta.nose, h = B.head, M = e[h]; if (nz) { const p = [0, 1, 2].map(k => nz[k] - J[h * 3 + k]); juntas.nariz = [0, 1, 2].map(k => +(M[k] * p[0] + M[4 + k] * p[1] + M[8 + k] * p[2] + M[12 + k]).toFixed(4)); } }
  return { partes: [{ nome: 'corpo', P, idx: m.idx, zone: m.zone, reg: m.reg, reg2: m.reg2 }], juntas };
}

const LK = Object.assign({}, L.LOOK);
function gente(q) {
  const look = Object.assign({}, LK, { fem: !!q.fem }); const p = A.POSE0(); const t = q.t || 0, sp = q.sp || 0, st = q.gente;
  for (let k = 0; k < 40; k++) A.blend(p, A.pose(st, t - (40 - k) * 0.01, sp), 0.05, 12);
  Object.assign(p, q.pose || {}); if (q.chao !== 0 && !/swim|jump|fall|climb/.test(st)) look.ground = 0;
  B3.begin(); P3.body(0, 0, 0, 0, Math.PI / 2, p, look, null); B3.end();
  const NBn = G.BODYMESH.bones.length, TW = B3._tw(), buf = B3._buf(), pb = NBn * 12; const V = k => [buf[pb + k * 4], buf[pb + k * 4 + 1], buf[pb + k * 4 + 2]].map(x => +x.toFixed(4)); void TW;
  const nomes = ['quadril', 'pescoco', null, null, 'ombroE', 'cotE', 'punhoE', 'ombroD', 'cotD', 'punhoD', 'coxaE', 'joelhoE', 'peE', 'coxaD', 'joelhoD', 'peD']; const juntas = {}; nomes.forEach((n, i) => { if (n) juntas[n] = V(22 + i); });
  const mats = {}; for (const b of ['head', 'chest', 'pel', 'hdL', 'hdR', 'tool']) { const o = G.BODYMESH.bones.indexOf(b) * 12; mats[b] = Array.from(buf.slice(o, o + 12)).map(x => +x.toFixed(5)); }
  const partes = [q.fem ? 'corpoF' : 'corpoM'].concat(q.veste || ['saiaC', 'curto']).map(nome => { const m = L.MESH[nome]; if (!m) throw new Error('sem a malha ' + nome); return { nome, P: L.bend(m, 0, q.vento ? { t: t, wind: q.vento } : null), idx: m.idx, zone: m.zone }; });
  return { partes, juntas, mats };
}

const man = [], bufs = []; let off = 0; const put = a => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); bufs.push(b); const pad = (4 - b.length % 4) % 4; if (pad) bufs.push(Buffer.alloc(pad)); const o = off; off += b.length + pad; return o; };
for (const q of pedido) {
  const r = q.bicho ? bicho(q) : gente(q);
  man.push({ id: q.id, juntas: r.juntas, mats: r.mats, partes: r.partes.map(p => ({ nome: p.nome, n: p.P.length / 3, tris: p.idx.length / 3, p: put(p.P), i: put(new Uint32Array(p.idx)), z: put(new Uint8Array(p.zone)), r: p.reg ? put(p.reg) : -1 })) });
}
fs.writeFileSync(OUT + '.bin', Buffer.concat(bufs)); fs.writeFileSync(OUT + '.json', JSON.stringify(man)); console.log('figuras: ' + man.length + ', ' + (off / 1048576).toFixed(1) + ' MB');
