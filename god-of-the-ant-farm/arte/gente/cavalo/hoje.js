/* hoje: the horse that is in the game today, posed by the game's own code (its mesh, its bones, its gaits), for lado.py to set beside the new one.
     node arte/gente/cavalo/hoje.js SAIDA.json METROS_POR_SEGUNDO QUADROS_POR_SEGUNDO QUANTOS      (SAIDA.json.f32: the places of its points, frame after frame) */
const fs = require('fs'), path = require('path'), vm = require('vm'), JOGO = path.join(__dirname, '..', '..', '..', 'js');
global.window = global; global.G = { worldHooks: [] }; const le = a => fs.readFileSync(path.join(JOGO, a), 'utf8'), roda = a => vm.runInThisContext(le(a), { filename: a });
['lib/three.min.js', 'mala.js', 'faunamesh.js', 'fauna-anim.js', 'fauna3d.js'].forEach(roda); vm.runInThisContext(le('util.js').match(/G\.hash = \(i\) => \{[\s\S]*?\n {2}\};/)[0]); ['fauna-gestos.js', 'fauna-gesto3d.js', 'fauna-receitas.js'].forEach(roda);
const FA = G.FaunaAnim, D = G.FAUNAMESH, B = FA.B, k = 'cavalo', nome = D.species[k].mesh, f0 = D.forms[nome], form = { J: new Float32Array(f0.bind), box: f0.box, meta: f0.meta };
const [saida, v_, fps_, n_] = process.argv.slice(2), v = +v_ || 0, fps = +fps_ || 30, n = +n_ || 1, LL = (form.J[B.flL0 * 3 + 1] + form.J[B.hlL0 * 3 + 1]) / 2, andar = FA.gaitOf(v, LL, form.meta, k), S = FA.strideOf(andar, LL, v);
const m = G.Fauna3D.unpack(D.meshes[nome]), I4 = new THREE.Matrix4(), gt = {}, P = [], anda = v > .04; if (anda) FA.gaitInto(gt, k, form.meta, v, LL, 0);
for (let i = 0; i < n; i++) {
  const st = { v, ph: anda ? (v * i / fps / S) % 1 : 0, t: 3 + i / fps, graze: 0, look: 0, id: 7, ears: 0, tail: Math.min(1, v / 8), jaw: 0, sit: 0, young: 0, kind: k }; if (anda) st.gt = gt;
  const E = (FA[form.meta.fam] || FA.quad)(THREE, I4, form, { browse: false, swish: 1 }, st).map(r => r.elements), p = new Float32Array(m.n * 3);
  for (let q = 0; q < m.n; q++) for (let c = 0; c < 4; c++) { const w = m.bw[q * 4 + c] / 255; if (!w) continue; const b = m.bi[q * 4 + c], e = E[b], X = m.pos[q * 3] - form.J[b * 3], Y = m.pos[q * 3 + 1] - form.J[b * 3 + 1], Z = m.pos[q * 3 + 2] - form.J[b * 3 + 2]; for (let a = 0; a < 3; a++) p[q * 3 + a] += w * (e[a] * X + e[4 + a] * Y + e[8 + a] * Z + e[12 + a]); }
  P.push(Buffer.from(p.buffer));
}
fs.writeFileSync(saida + '.f32', Buffer.concat(P)); fs.writeFileSync(saida, JSON.stringify({ pontos: m.n, triangulos: m.idx.length / 3, andar: anda ? andar : 'parado', passada: S, idx: [...m.idx], zona: [...m.zone] })); console.log('today: ' + m.n + ' points, ' + m.idx.length / 3 + ' triangles; ' + (anda ? andar + ', a stride of ' + S.toFixed(2) + ' m' : 'standing'));
