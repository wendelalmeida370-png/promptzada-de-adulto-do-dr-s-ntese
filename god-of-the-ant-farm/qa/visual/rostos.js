// rostos: the faces and the bodies of the people tested without a browser (22a — D-553 to D-556), through the skin bent on the CPU
// as the shader bends it (qa/visual/corpo-rig.js) and the shapes summed as the shader sums them (G.Body3D.morphOf):
//   r1 os alvos       every target of G.Feicao on every mesh: numbers, inside a box, the eyes followed whole or grown
//   r2 a pálpebra     the closed lids cover the globe — rays from the front find no eye behind them —, with the eyes of every
//                     extreme of the face's genes; open, they see the eye; and wide with fright there is eye behind all their rim (L-2835)
//                     and the eye's glint gives from far the light it gives from near (L-2882)
//   r3 a boca         at rest the mouth closes — rays from the front find no inside of the mouth —; open, they find its dark,
//                     the teeth, the tongue; and the open jaw does not go into the neck
//   r4 o cabelo e o chapéu  no hair and no hat lets the head through it, for every face of the genes taken to its edge and a
//                     hundred faces of real genomes (counted against the same hair on the head of no shape)
//   r14 o chapéu sobre o cabelo  every hat with every hair the game's own clothes put on one head (P3.outfit, asked of thousands of people), drawn by the game and
//                     looked at over the faces of r4: no hair comes through a closed hat (2 mm), no part of a crown, a laurel, a band of feathers is under
//                     the hair or the skin (2 mm), the ring touches what it lies on at the brow and the temples (3 mm); and from far, half a pixel (L-2836).
//                     And of the hair nothing is lost: four centimetres below the rim no point of it moves by more than 3 mm (a braid keeps its length, its tips stay
//                     where the bare head has them), and beside the hat no bald patch opens in it — but under a hood, that gathers it, and the nemes, worn shaven.
//                     And a ring stays level: a face raises it, leans it, widens it, never bends it (1 mm). TABELA=1 every pair's numbers, PAR='coroa trancas,…' only those
//   r5 o pano         the skirts, the toga, the blouse keep a fat body and a pregnant one inside them (against the same cloth on
//                     the body of no shape)
//   r6 o coto         a lost arm, a lost leg: what was past the cut is gone into a round end near it
//   r7 a feição       G.Feicao.of: the same person twice is the same; the colour of the genome; the height in its ±8%; a
//                     child's face firming into its own; a starving body thinner, a smith's stronger, nobody's by the house
//   r8 a criança      a child's proportions (D-639): the head bigger, the legs and arms shorter, the height of the age kept, all
//                     smooth in the years and 1 in a grown one; the look carries them for the rig (L.headK, legK, armK, trunkK);
//                     and the grey of the years (D-635) from the gene's age, never before it
//   r9 a luz segue a forma  the normal of a shaped face and body is the shaped surface's, not the modelled head's (D-1426, L-2812)
//                     and between a child's eyes it is the skin's one sees, not a fold's under it (L-2880)
//   r10 o tronco da criança  from three to seventeen, boy and girl: a belly no deeper than the chest (two centimetres), no waist, the hips
//                     no wider than the chest by a hand — nobody under eighteen reads as a pregnant woman nor as a grown man (L-2819)
//   r11 a trança      a braid lies on the chest of everyone who wears one, never inside it (L-2820), bareheaded and under each hat (L-2836)
//   r12 a cor de quem está longe  the skin and the hair as the body paints them, for the crowd's simple heads (L-2827)
//   r13 a pele sem fresta  the skin as the game draws it is one closed surface: no gap at the mouth's corners, no triangle turned about (L-2834);
//                     and no age folds the face's skin on itself (L-2876)
//   node qa/visual/rostos.js
const path = require('path'), fs = require('fs'), vm = require('vm');
const L0 = require('./corpo-rig.js'); const { G, THREE, P3, B3, A, bend, MESH } = L0;
const ROOT = path.resolve(__dirname, '..', '..');
const run = f => vm.runInThisContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), { filename: f });
if (!G.Rosto) run('js/rosto.js');
if (!G.Genoma) run('js/genoma.js');
const Fe = G.Feicao, RI = G.Rosto.IDX, NT = Fe.NT, X = Fe.IDX;
const fails = []; const ok = (name, c, info) => { console.log(`${c ? 'PASSOU' : 'FALHOU'} | rostos ${name} | ${info}`); if (!c) fails.push(name); };
const ONLY = (process.env.ONLY || '').split(',').filter(Boolean); const want = k => !ONLY.length || ONLY.includes(k);
const D = G.BODYMESH, face = D.face, MD = G.Esqueleto.HOJE.MED; // (the measures: D-1461)
 const v2 = D.v >= 2 && !!face;

// a body posed at the origin facing +Z, with a shape (w: the weights of G.Feicao.ALVOS) and a face (the channels of G.Rosto)
function posed(o) {
  o = o || {}; const L = Object.assign({}, L0.LOOK, o.look || {}); const p = A.POSE0(); if (o.st === 'bind') Object.assign(p, { elL: 0, elR: 0, knL: 0, knR: 0, shLr: D.roll - 0.05, shRr: -(D.roll - 0.05) }); else if (o.st !== 'rest') Object.assign(p, A.pose(o.st || 'idle', 0.3, 0));
  L.ground = 0; L.fe = { w: o.w || new Float32Array(NT), girth: o.girth || 1 };
  const fc = G.Rosto.fresh(); for (const k in (o.face || {})) fc[RI[k]] = o.face[k]; p.face = fc;
  B3.begin(); P3.body(0, 0, 0, 0, Math.PI / 2, p, L, null); B3.end();
  return { L, p };
}
// a mesh bent as the shader bends it: the shapes summed (morphOf) on the points as modelled, then the skin, the cloth
function bentM(name, w, girth) {
  const m = MESH[name]; const d = B3.morphOf(name, w); const keep = m.pos;
  if (d) { const q = new Float32Array(keep.length); for (let i = 0; i < q.length; i++) q[i] = keep[i] + d[i]; m.pos = q; }
  const buf = B3._buf(), at = (B3.bones().length * 3 + 43) * 4 + 3, g0 = buf[at]; if (girth) buf[at] = girth; // (the person's girth where the shader reads it: texel 43.w)
  try { return bend(m, 0); } finally { m.pos = keep; buf[at] = g0; }
}
// the first thing a ray meets (Möller–Trumbore), among the triangles of the meshes given: [t, zone]
function hit(meshes, o, d, far) {
  let best = far ? -1 : 1e9, bz = -1;
  for (const { m, P, tris } of meshes) for (const t of tris) {
    const a = m.idx[t * 3], b = m.idx[t * 3 + 1], c = m.idx[t * 3 + 2];
    const ax = P[a * 3], ay = P[a * 3 + 1], az = P[a * 3 + 2];
    const e1x = P[b * 3] - ax, e1y = P[b * 3 + 1] - ay, e1z = P[b * 3 + 2] - az, e2x = P[c * 3] - ax, e2y = P[c * 3 + 1] - ay, e2z = P[c * 3 + 2] - az;
    const px = d[1] * e2z - d[2] * e2y, py = d[2] * e2x - d[0] * e2z, pz = d[0] * e2y - d[1] * e2x; const det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-12) continue;
    const inv = 1 / det, tx = o[0] - ax, ty = o[1] - ay, tz = o[2] - az; const u = (tx * px + ty * py + tz * pz) * inv; if (u < 0 || u > 1) continue;
    const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x; const v = (d[0] * qx + d[1] * qy + d[2] * qz) * inv; if (v < 0 || u + v > 1) continue;
    const tt = (e2x * qx + e2y * qy + e2z * qz) * inv; if (tt > 1e-6 && (far ? tt > best : tt < best)) { best = tt; bz = m.zone[a]; }
  }
  return [best, bz];
}
// the triangles of a mesh within a box (the head, the face): what the rays look at
function near(name, P, lo, hi) { const m = MESH[name]; const tris = []; for (let t = 0; t < m.idx.length / 3; t++) { const a = m.idx[t * 3]; if (P[a * 3] > lo[0] && P[a * 3] < hi[0] && P[a * 3 + 1] > lo[1] && P[a * 3 + 1] < hi[1] && P[a * 3 + 2] > lo[2] && P[a * 3 + 2] < hi[2]) tris.push(t); } return { m, P, tris }; }
const w0 = () => new Float32Array(NT);
const EXT = ['olhosAfast', 'olhoTam', 'palpebra', 'olhosFundos', 'arcada', 'macas', 'cranio', 'rostoLongo'];

if (!v2) { ok('o bodymesh v2 (a cabeça nova)', false, `js/bodymesh.js v${D.v}, sem face: gere de novo (arte/corpo.py corpoM corpoF corpoM_1 corpoF_1)`); }
else {
  // ------------------------------ r1 the targets ------------------------------
  if (want('r1')) {
    let bad = 0, big = 0, moved = 0, worst = 0, wn = ''; const Mo = B3._morph;
    for (let i = 0; i < Mo.buf.length; i++) if (!Number.isFinite(Mo.buf[i])) bad++;
    // (each target within its own reach: the face's a few centimetres, the body's a span, a stump's the limb it takes in)
    for (let m = 0; m < Mo.names.length; m++) for (let k = 0; k < NT; k++) { const h = (m * NT + k) * 4, o = Mo.hdr[h], c = Mo.hdr[h + 2]; if (o < 0) continue; const T = Fe.ALVOS[k];
      const lim = /^coto/.test(T.name) ? 0.7 : T.kind === 'corpo' ? 0.2 : 0.035;
      for (let i = 0; i < c; i++) { const j = (o + i) * 4, l = Math.hypot(Mo.buf[j], Mo.buf[j + 1], Mo.buf[j + 2]); if (l > 0) moved++; if (l > lim) { big++; if (l > worst) { worst = l; wn = T.name + ' em ' + Mo.names[m]; } } } }
    // (the eyeballs move whole with the targets that move them: the globe keeps its shape)
    const d = B3.morphOf('corpoM', Object.assign(w0(), { [X.olhosAfast]: 1 })); const m = MESH.corpoM; let spread = 0; const eyeD = [];
    for (let i = 0; i < m.n; i++) if (m.zone[i] === 26) eyeD.push([d[i * 3], d[i * 3 + 1], d[i * 3 + 2]]);
    for (const q of eyeD) spread = Math.max(spread, Math.hypot(q[0] - eyeD[0][0], q[1] - eyeD[0][1], q[2] - eyeD[0][2]));
    const ER = Mo.errs || {}; // (the runs in half floats, D-642: what a half loses — under a third of a millimetre in a stump of 70 cm, less than a tenth in the body, a fiftieth in the face: never a pixel of a face at the closest eye)
    ok('r1 os alvos', !bad && !big && moved > 1000 && spread < 1e-6 && Math.abs(eyeD[0][0] - 0.0035) < 0.0008 && (Mo.err || 0) < 3e-4 && ER.rosto < 2e-5 && ER.corpo < 8e-5,
      `${NT} alvos em ${Mo.names.length} malhas: ${B3.MORPH.texels} texels (${(B3.MORPH.bytes / 1048576).toFixed(1)} MB na placa em meia precisão, eram ${(B3.MORPH.full / 1048576).toFixed(1)}: o maior erro ${((Mo.err || 0) * 1000).toFixed(3)} mm — no rosto ${((ER.rosto || 0) * 1000).toFixed(4)}, no corpo ${((ER.corpo || 0) * 1000).toFixed(3)}, nos cotos ${((ER.coto || 0) * 1000).toFixed(3)}), feitos em ${B3.MORPH.ms.toFixed(0)} ms · números inválidos ${bad} · deslocamentos além do alcance de cada alvo (o rosto 3,5 cm, o corpo 20 cm, o coto 70 cm) ${big}${big ? ` (o maior ${(worst * 100).toFixed(1)} cm, ${wn})` : ''} · o olho afastado anda inteiro (${(eyeD[0][0] * 1000).toFixed(1)} mm, desvio ${spread.toExponential(1)})`);
  }
  // ------------------------------ r2 the lids ------------------------------
  if (want('r2')) {
    // (the globe as it is drawn — a child's is lower, greater and nearer the nose —: how much it grew and where its middle went, by its own points)
    const globo = w => { const m = MESH.corpoM, d = B3.morphOf('corpoM', w), at = (i, k) => m.pos[i * 3 + k] + d[i * 3 + k]; return face.eyes.map(c => { let a = -1, b = -1, far = 0;
      for (let i = 0; i < m.n; i++) { if ((m.zone[i] !== 26 && m.zone[i] !== 27) || Math.sign(m.pos[i * 3]) !== Math.sign(c[0])) continue; if (a < 0) a = i; const l = Math.hypot(m.pos[i * 3] - m.pos[a * 3], m.pos[i * 3 + 1] - m.pos[a * 3 + 1], m.pos[i * 3 + 2] - m.pos[a * 3 + 2]); if (l > far) { far = l; b = i; } }
      const k = Math.hypot(at(b, 0) - at(a, 0), at(b, 1) - at(a, 1), at(b, 2) - at(a, 2)) / far; return { k, c: [0, 1, 2].map(j => at(a, j) - k * (m.pos[a * 3 + j] - c[j])) }; }); };
    const crescido = Object.assign(w0(), { [X.dobra]: 1 }), crianca = gene => Object.assign(w0(), { [X.infancia]: 1, [X.crianca]: 1, [X.olhoTam]: gene });
    const cases = [['nenhum', w0()], ['a dobra do crescido', crescido], ['criança', crianca(0)], ['criança, olho pequeno', crianca(-0.9)], ['criança, olho grande', crianca(1.4)]];
    for (const n of EXT) for (const s of [-2, 2]) cases.push([`${n} ${s > 0 ? '+' : '−'}`, Object.assign(w0(), { [X.dobra]: 1, [X[n]]: s * 0.45 })]);
    let leak = 0, seen = 0, worst = '', shot = 0;
    for (const [name, w] of cases) for (const [blink, mustSee] of [[1, false], [0, true]]) {
      posed({ w, face: { blink } }); const P = bentM('corpoM', w);
      const H = [near('corpoM', P, [-0.09, 1.61, 0.02], [0.09, 1.77, 0.2])];
      let eye = 0, rays = 0;
      for (const { k, c } of globo(w))
        for (let i = -6; i <= 6; i++) for (let j = -5; j <= 5; j++) { const o = [c[0] + i * k * 0.0018, c[1] + j * k * 0.0018, 0.4]; const [t, z] = hit(H, o, [0, 0, -1]); rays++; if (z === 26 || z === 27) eye++; }
      shot += rays; if (mustSee) { if (eye > 20) seen++; } else if (eye > 0) { leak++; if (!worst) worst = `${name}: ${eye} de ${rays} raios acham o olho`; }
    }
    ok('r2 a pálpebra fechada cobre o globo', leak === 0 && seen === cases.length,
      `${cases.length} rostos (a dobra do crescido com os extremos dos genes do olho e da testa, a criança com três olhos): fechados, ${leak ? 'O OLHO À MOSTRA — ' + worst : 'nenhum raio acha o olho'}; abertos, ${seen} de ${cases.length} veem o olho · ${shot} raios`);
    // (of each ball only what a lid ever leaves bare is drawn, L-2835: in the faces that open the eyes the widest there is ball behind every point of the lids' rim — seen from the ball's middle —,
    // and next to nothing of it past them)
    { let borda = 0, falta = 0, longe = 0, alto = 0; const conta = [];
      for (const nome of ['corpoM', 'corpoF', 'corpoM_1', 'corpoF_1']) { const m = MESH[nome], I = B3.indice(nome), J = { idx: I, zone: m.zone }, dos = l => { const o = []; for (let t = 0; t < l.length; t += 3) if (m.zone[l[t + 2]] === 26 || m.zone[l[t + 2]] === 27) o.push(t / 3); return o; };
        const bola = dos(I); conta.push([nome, bola.length, dos(m.idx).length]);
        for (const [, w] of cases) for (const face of [{ wide: 1 }, { wide: 1, gazeY: 0.6 }, { wide: 1, gazeY: -0.6 }, { wide: 1, gazeX: 0.6 }]) { posed({ w, face }); const P = bentM(nome, w);
          for (const lado of [-1, 1]) { const lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < m.n; i++) if ((m.zone[i] === 26 || m.zone[i] === 27) && m.pos[i * 3] * lado > 0) for (let a = 0; a < 3; a++) { lo[a] = Math.min(lo[a], P[i * 3 + a]); hi[a] = Math.max(hi[a], P[i * 3 + a]); }
            const c = lo.map((v, a) => (v + hi[a]) / 2);
            for (let i = 0; i < m.n; i++) { if (m.zone[i] !== 28 || m.pos[i * 3] * lado < 0) continue; const v = [0, 1, 2].map(a => P[i * 3 + a] - c[a]), l = Math.hypot(...v), d = v.map(x => x / l); borda++; longe = Math.max(longe, Math.acos(d[2])); alto = Math.max(alto, Math.abs(d[1])); if (hit([{ m: J, P, tris: bola }], c, d)[0] > 1) falta++; } } } }
      ok('r2 o olho desenhado até onde as pálpebras se abrem', falta === 0 && borda > 1000 && conta.every(([, a, b]) => a > 0 && a < b * 0.45), `${borda} pontos da borda das pálpebras nos olhos mais arregalados de ${cases.length} rostos (até ${(longe * 57.296).toFixed(0)}° da frente do olho, ${(Math.asin(alto) * 57.296).toFixed(0)}° para cima e para baixo): ${falta} sem olho atrás · os triângulos dos olhos que se desenham: ${conta.map(([n, a, b]) => `${n} ${a} de ${b}`).join(' · ')}`); }
    // (the calm eye, D-557, D-558: at rest the upper lid over the top of the iris — a tenth or so of it, a child's less, wider awake: L-2821 — and the lower one at its rim, no
    // white above or below; wide, the white above it — rays from the front down the middle of each eye, against the painted iris. And over the lid's edge its fold, L-2831: some of the
    // lid and then the brow's flesh, not the whole dome of it bare — against the globe's own radius, 19 mm here and 12 in life: these heads have great eyes)
    const r = face.eyeR, col = (f, w) => { posed({ w, face: f }); const P = bentM('corpoM', w); const H = [near('corpoM', P, [-0.09, 1.61, 0.02], [0.09, 1.77, 0.2])]; const out = [];
      for (const { k, c } of globo(w)) { const iris = r * k * Math.sqrt(1 - 0.809 * 0.809); let top = -1, bot = 1, nua = 0; for (let j = -60; j <= 60; j++) { const dy = j * 0.0004; const [t, z] = hit(H, [c[0], c[1] + dy, 0.4], [0, 0, -1]); if (z === 26 || z === 27) { top = Math.max(top, dy); bot = Math.min(bot, dy); } else if (j > 0 && (z === 22 || z === 28)) nua++; } out.push([(iris - top) / (2 * iris), (bot + iris) / (2 * iris), nua * 0.0004 / (r * k)]); } return out; };
    const rest = col({}, crescido), wide = col({ wide: 1 }, crescido), menor = col({}, crianca(0)), susto = col({ wide: 1 }, crianca(0)), antes = col({}, w0());
    const calm = rest.every(([u, l]) => u >= 0.07 && u <= 0.2 && Math.abs(l) <= 0.07) && menor.every(([u, l]) => u >= 0.02 && u <= 0.15 && Math.abs(l) <= 0.07), awe = [...wide, ...susto].every(([u]) => u < -0.02);
    const dobra = [...rest, ...menor].every(q => q[2] >= 0.1 && q[2] <= 0.6), pc = (l, i) => l.map(q => (q[i] * 100).toFixed(0) + '%').join(' e ');
    ok('r2 o olho calmo no repouso, o branco só no arregalado', calm && awe, `em repouso a pálpebra de cima cobre ${pc(rest, 0)} da íris (de 7 a 20%), a de baixo a ${pc(rest, 1)} da borda dela (até 7%); na criança, ${pc(menor, 0)} (de 2 a 15%) e ${pc(menor, 1)} · arregalado: ${[...wide, ...susto].map(([u]) => (u < 0 ? 'branco acima, ' + (-u * 100).toFixed(0) + '%' : 'SEM branco acima')).join(', ')}`);
    ok('r2 a dobra da pálpebra', dobra, `a pálpebra à mostra acima do olho, no meio dele, em raios do globo: ${rest.map(q => q[2].toFixed(2)).join(' e ')} no crescido, ${menor.map(q => q[2].toFixed(2)).join(' e ')} na criança (de 0,1 a 0,6; a cabeça como modelada, sem dobra, ${antes.map(q => q[2].toFixed(2)).join(' e ')})`);
    // (the glint, L-2882: the shader's own sum on a ball seen by pixels of four widths, in radii of the ball — a portrait, and three, six and a half and eleven metres off on a screen of 1080 —, each at 64 places of the grid)
    { const t = /float gr = ([\d.]+) \+ dot\(gf, gf\) \* ([\d.]+)[^;]*;\s*float gl = smoothstep\(1\.0 - ([\d.]+) \* gr, 1\.0 - ([\d.]+) \* gr, hl\) \* ([\d.]+) \/ gr;/.exec(fs.readFileSync(path.join(ROOT, 'js/body3d.js'), 'utf8'));
      const [, r0, k, fora, dentro, forca] = (t || [0, 0, 0, 0, 0, 0]).map(Number), g = [-0.15, 0.1, 1].map((v, i, l) => v / Math.hypot(...l)), dir = (x, y) => [x, y, Math.sqrt(Math.max(0, 1 - x * x - y * y))];
      const degrau = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
      const luz = q => { const n = Math.ceil(1 / q) + 1; let soma = 0; for (let v = 0; v < 64; v++) for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) { const x = (i + v * 0.618034 % 1) * q, y = (j + v * 0.754878 % 1) * q; if (x * x + y * y >= 1) continue;
        const d = dir(x, y), dx = dir(x + q, y), dy = dir(x, y + q); let f2 = 0, hl = 0; for (let a = 0; a < 3; a++) { const f = Math.abs(dx[a] - d[a]) + Math.abs(dy[a] - d[a]); f2 += f * f; hl += d[a] * g[a]; } const gr = r0 + f2 * k; soma += degrau(1 - fora * gr, 1 - dentro * gr, hl) * forca / gr; }
        return soma / 64 * q * q / Math.PI * 100; };
      const l = t ? [0.03, 0.17, 0.35, 0.6].map(luz) : [];
      ok('r2 o brilho do olho dá de longe a mesma luz que de perto', l.length && l.every(v => v > 0.5 && Math.abs(v / l[0] - 1) < 0.35), t ? `branco em ${l[0].toFixed(2)}% do globo num retrato; ${l.slice(1).map((v, i) => `${v.toFixed(2)}% a ${['3', '6,5', '11'][i]} m`).join(', ')} (o olho do jogo numa tela de 1080 pontos)` : 'a conta do brilho no b3eye do body3d.js já não é a que se mede aqui'); }
  }
  // ------------------------------ r3 the mouth ------------------------------
  if (want('r3')) {
    const rays = (P, w) => { const H = [near('corpoM', P, [-0.06, 1.54, 0.03], [0.06, 1.68, 0.2])]; let inside = 0, n = 0; for (let i = -10; i <= 10; i++) for (let j = -6; j <= 6; j++) { const [t, z] = hit(H, [i * 0.0022, 1.6145 + j * 0.0012, 0.4], [0, 0, -1]); n++; if (z === 23 || z === 24 || z === 25) inside++; } return [inside, n]; };
    const out = []; let closed = true, opens = true, neck = 0;
    for (const [name, w] of [['nenhum', w0()], ['lábios +', Object.assign(w0(), { [X.labios]: 0.9 })], ['boca larga', Object.assign(w0(), { [X.bocaLarga]: 0.8 })], ['velho', Object.assign(w0(), { [X.velho]: 1, [X.anciao]: 1 })], ['criança', Object.assign(w0(), { [X.infancia]: 1 })]]) {
      posed({ w }); let [a, n] = rays(bentM('corpoM', w), w); if (a > 0) closed = false;
      posed({ w, face: { jaw: 1 } }); const P = bentM('corpoM', w); const [b] = rays(P, w); if (b < 20) opens = false;
      // (the open jaw stays out of the neck: no point of the chin within the neck's round below the jaw)
      const m = MESH.corpoM; for (let i = 0; i < m.n; i++) { if (m.zone[i] !== 0) continue; const y = P[i * 3 + 1], z = P[i * 3 + 2], x = P[i * 3]; if (m.pos[i * 3 + 2] > 0.06 && m.pos[i * 3 + 1] < 1.6 && m.pos[i * 3 + 1] > 1.53 && y < 1.53 && Math.hypot(x, z + 0.01) < 0.045) neck++; }
      out.push(`${name}: fechada ${a}/${n}, aberta ${b}`);
    }
    ok('r3 a boca: fecha em repouso, abre por dentro, a mandíbula fora do pescoço', closed && opens && neck === 0, `${out.join(' · ')} · pontos do queixo no pescoço: ${neck}`);
  }
  // ------------------------------ r4 hair and hats ------------------------------
  // (the rays of r4 and r5 look only at the triangles of their bin — the piece's triangles kept by the directions they span: from
  // the head's middle, or round the hips' line)
  const binned = (m, P, key, NA, NB) => { const B = Array.from({ length: NA * NB }, () => []);
    for (let t = 0; t < m.idx.length / 3; t++) { let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; const ks = [];
      for (let q = 0; q < 3; q++) { const i = m.idx[t * 3 + q]; ks.push(key(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])); }
      // (a triangle across the seam of the angle goes in both ends)
      let as = ks.map(k => k[0]); if (Math.max(...as) - Math.min(...as) > NA / 2) as = as.map(a => (a < NA / 2 ? a + NA : a));
      for (const a of as) { a0 = Math.min(a0, a); a1 = Math.max(a1, a); } for (const k of ks) { b0 = Math.min(b0, k[1]); b1 = Math.max(b1, k[1]); }
      for (let a = Math.floor(a0); a <= Math.floor(a1); a++) for (let b = Math.max(0, Math.floor(b0)); b <= Math.min(NB - 1, Math.floor(b1)); b++) B[((a % NA) + NA) % NA * NB + b].push(t); }
    return { m, P, B, NA, NB, key }; };
  const hitB = (H, o, d, k, far) => { const a = ((Math.floor(k[0]) % H.NA) + H.NA) % H.NA, b = Math.max(0, Math.min(H.NB - 1, Math.floor(k[1]))); return hit([{ m: H.m, P: H.P, tris: H.B[a * H.NB + b] }], o, d, far); };
  // (the points of a mesh the game draws, with the shape w and no pose: a head is one bone)
  const pontos = (name, w) => { const P = Float32Array.from(B3.pontos(name)), d = B3.morphOf(name, w); if (d) for (let i = 0; i < P.length; i++) P[i] += d[i]; return P; };
  const rostosR4 = () => {
    // (none: the grown head as everyone wears it, with the fold of the lid — flesh over the eye, under every rim; no hat and no hair moves with it, L-2831)
    const faces = [['nenhum', Object.assign(w0(), { [X.dobra]: 1 })]]; for (const n of ['cranio', 'testa', 'orelhas', 'rostoLongo']) for (const s of [-2.2, 2.2]) faces.push([`${n} ${s > 0 ? '+' : '−'}`, Object.assign(w0(), { [X.dobra]: 1, [X[n]]: s * 0.4 })]);
    faces.push(['criança', Object.assign(w0(), { [X.infancia]: 1 })], ['criança 6', Object.assign(w0(), { [X.infancia]: 1 - 0.352 })], ['velho', Object.assign(w0(), { [X.dobra]: 1, [X.velho]: 1, [X.anciao]: 1 })]);
    for (let k = 0; k < 30; k++) faces.push(['genoma ' + k, Fe.of({ id: 9000 + k, age: 30, g: k % 2 ? 'f' : 'm', genoma: G.Genoma.founder(9000 + k, ['nordico', 'grego', 'romano', 'egipcio', 'asteca'][k % 5], 0, 4242) }).w]);
    return faces; };
  if (want('r4')) {
    // (a point of the scalp out past the hair or the hat that covers it: along the ray from the head's middle, the scalp farther
    // than the piece — counted for the head of no shape and for each face; a face may never let more through than none)
    const HC = [0, 1.69, -0.01], NA = 72, NB = 36;
    const sph = (x, y, z) => { const dx = x - HC[0], dy = y - HC[1], dz = z - HC[2]; return [(Math.atan2(dx, dz) / (2 * Math.PI) + 0.5) * NA, (Math.atan2(dy, Math.hypot(dx, dz)) / Math.PI + 0.5) * NB]; };
    const scalp = MESH.corpoM; const scalpIdx = []; for (let i = 0; i < scalp.n; i++) if (scalp.zone[i] === 0 && scalp.pos[i * 3 + 1] > 1.72) scalpIdx.push(i);
    const pieces = (process.env.DBGP ? [process.env.DBGP] : ['curto', 'longo', 'trancas', 'coque', 'rabo', 'chanel', 'peruca', 'entradas', 'crespo', 'cacheado', 'ondulado', 'gorro', 'elmo', 'chapeu', 'capuz', 'lenco', 'galea', 'nemes', 'coroa', 'louro', 'penacho']).filter(n => MESH[n]);
    const HAIR = new Set(['curto', 'longo', 'trancas', 'coque', 'rabo', 'chanel', 'peruca', 'entradas', 'crespo', 'cacheado', 'ondulado']), OPEN = new Set(['penacho', 'louro', 'coroa']);
    const faces = rostosR4();
    const base = {}, report = []; let worse = 0, tested = 0;
    for (const [fname, w] of faces) {
      posed({ w }); const S0 = bentM('corpoM', w), S1 = pontos('corpoM', w);
      for (const name of pieces) {
        // (the baby's face only under hair; a child's — six years — under the hood and the cap of the cold and a child ruler's crown:
        // the helmets and the hats of the trades are the grown ones', look3d.js)
        if (fname === 'criança' && !HAIR.has(name)) continue;
        if (fname === 'criança 6' && !HAIR.has(name) && !['capuz', 'gorro', 'coroa'].includes(name)) continue;
        // (an open one: as the game lays it on a bare head, js/chapeu3d.js)
        const aro = OPEN.has(name) && B3.posto ? B3.posto(name, null, 0).malha : null, S = aro ? S1 : S0, H = aro ? binned({ idx: B3.indice(aro), zone: [] }, pontos(aro, w), sph, NA, NB) : binned(MESH[name], bentM(name, w), sph, NA, NB); let out = 0;
        for (const i of scalpIdx) { const x = S[i * 3], y = S[i * 3 + 1], z = S[i * 3 + 2]; const dx = x - HC[0], dy = y - HC[1], dz = z - HC[2], l = Math.hypot(dx, dy, dz);
          const [t] = hitB(H, HC, [dx / l, dy / l, dz / l], sph(x, y, z), true); tested++; if (t > 0.06 && t < 1 && l > t + 0.001) { out++; if (process.env.DBG && fname === process.env.DBG && name === process.env.DBGP) console.log('out', name, fname, scalp.pos[i * 3].toFixed(3), scalp.pos[i * 3 + 1].toFixed(3), scalp.pos[i * 3 + 2].toFixed(3), 'scalp', l.toFixed(4), 'piece', t.toFixed(4)); } } // (past the piece's outer face: the last it meets)
        // (an open headdress — the feathers, the laurel, a crown — does not cover the head: only the band must not sink in, a little)
        if (base[name] === undefined) base[name] = out; else if (out > base[name] + 2 + (OPEN.has(name) ? base[name] * 0.15 : 0)) { worse++; if (report.length < 6) report.push(`${name} com ${fname}: ${out} pontos da cabeça para fora (sem forma: ${base[name]})`); }
      }
    }
    ok('r4 o cabelo e o chapéu sem a cabeça passar', worse === 0, `${pieces.length} peças × ${faces.length} rostos (os extremos do crânio, da testa, das orelhas, do rosto, a criança, o velho, trinta genomas), ${tested} raios: ${worse ? report.join(' · ') : 'nenhum deixa passar mais que a cabeça sem forma'}`);
  }
  // ------------------------------ r14 the hats on the hair ------------------------------
  if (want('r14')) {
    // the pairs, from the game's own clothes: every people and trade, both sexes, from a child to the old, poor and rich, who governs, who is cold, who wears an order's robe
    const pares = new Map(), PAPEIS = ['agricultor', 'pastor', 'pescador', 'vinhateiro', 'cacador', 'guerreiro', 'sacerdote', 'anciao', 'escriba', 'lenhador', 'construtor', 'mercador', 'ferreiro', 'tecelao', 'contrabandista', 'reina', 'ordem']; let gente = 0;
    { const kF = G.Fac.ofV, kE = G.Eco, kA = G.Atmos, d0 = P3.dressOf({}); let frio = 0, posses = 0; G.Fac.ofV = v => v._fac || null; G.Eco = { homeOf: v => v._home || null }; G.Atmos = Object.assign({}, kA || {}, { dress: () => Object.assign({}, d0, { code: 100 + frio * 10 + posses, cold: frio, rich: posses }) });
      try { for (const civ of ['nordico', 'romano', 'grego', 'egipcio', 'asteca', 'classico']) for (const g of ['m', 'f']) for (const age of [6, 12, 16, 24, 45, 64]) for (const papel of PAPEIS) for (const f of [0, 2]) for (let k = 0; k < 6; k++) {
        const id = 2000 + gente++; frio = f; posses = k % 4; const v = { id, g, age, role: papel === 'reina' || papel === 'ordem' ? 'mercador' : papel, civ, home: 1, _home: { type: k % 2 ? 'hut' : 'sobrado', coin: k % 3 * 100 }, genoma: G.Genoma.founder(id, civ, 0, 5) }; if (papel === 'reina') v._fac = { id: 1, civ, leader: id }; if (papel === 'ordem') v.robe = '#5a4a3a';
        const o = P3.outfit(v); if (o.hatM) { const n = o.hatM + ' ' + (o.hairM || ''); pares.set(n, (pares.get(n) || 0) + 1); } } } finally { G.Fac.ofV = kF; G.Eco = kE; G.Atmos = kA; } }
    // the rays: from the middle of the head all round (three degrees), and level ones from its axis at the height of the brow (five degrees, three millimetres)
    const HC = [0, 1.69, -0.012], NA = 120, NB = 60, TAU = Math.PI * 2, DIR = []; for (let a = 0; a < NA; a++) for (let b = 0; b < NB; b++) { const g = (a + 0.5) / NA * TAU, e = ((b + 0.5) / NB - 0.5) * Math.PI; DIR.push([Math.sin(g) * Math.cos(e), Math.sin(e), Math.cos(g) * Math.cos(e)]); }
    const raios = (P, I, f) => { const V = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], g = [0, 0, 0], e = [0, 0, 0]; for (let t = 0; t < I.length; t += 3) {
      for (let k = 0; k < 3; k++) { const i = I[t + k] * 3, q = V[k]; for (let c = 0; c < 3; c++) q[c] = P[i + c] - HC[c]; g[k] = Math.atan2(q[0], q[2]); e[k] = Math.atan2(q[1], Math.hypot(q[0], q[2])); if (k && g[k] - g[0] > Math.PI) g[k] -= TAU; if (k && g[0] - g[k] > Math.PI) g[k] += TAU; }
      let a0 = Math.min(...g), a1 = Math.max(...g), b0 = Math.min(...e), b1 = Math.max(...e); const cc = Math.cos(Math.min(1.5, (a1 - a0) / 2)); if (b1 > 0) b1 = Math.atan(Math.tan(b1) / cc); if (b0 < 0) b0 = Math.atan(Math.tan(b0) / cc); if (a1 - a0 > 2.4) { a0 = 0; a1 = TAU - 1e-6; if (b1 > 0) b1 = 1.57; else b0 = -1.57; }
      if (b1 < -0.8) continue; const [A, B, C] = V, ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, N = nx * nx + ny * ny + nz * nz, D = nx * A[0] + ny * A[1] + nz * A[2]; if (N < 1e-20) continue;
      for (let b = Math.max(0, Math.ceil((b0 / Math.PI + 0.5) * NB - 0.5)); b <= Math.min(NB - 1, Math.floor((b1 / Math.PI + 0.5) * NB - 0.5)); b++) for (let a = Math.ceil(a0 / TAU * NA - 0.5); a <= Math.floor(a1 / TAU * NA - 0.5); a++) {
        const o = (((a % NA) + NA) % NA) * NB + b, d = DIR[o], q = nx * d[0] + ny * d[1] + nz * d[2]; if (Math.abs(q) < 1e-14) continue; const s = D / q; if (s <= 0) continue; const x = d[0] * s - A[0], y = d[1] * s - A[1], z = d[2] * s - A[2];
        const u = ((y * vz - z * vy) * nx + (z * vx - x * vz) * ny + (x * vy - y * vx) * nz) / N, w = ((uy * z - uz * y) * nx + (uz * x - ux * z) * ny + (ux * y - uy * x) * nz) / N; if (u >= 0 && w >= 0 && u + w <= 1) f(o, s, q / Math.sqrt(N), nx * d[0] + nz * d[2]); } } };
    // (the farthest the rays meet; of a hat only its outer side, that looks at us — of a ring, what looks away from the head's axis: its inside is in the hair —, and of a hood the nearest: past its neck there is its collar)
    const longe = (P, I, ate) => { const R = new Float32Array(NA * NB).fill(-1); raios(P, I, (o, s) => { if (s > R[o] && s < (ate || 9)) R[o] = s; }); return R; };
    const fora = (P, I, perto, aro) => { const R = new Float32Array(NA * NB).fill(-1); raios(P, I, (o, s, c, h) => { if (c > 0.35 && s > 0.03 && (!aro || h > 0) && (R[o] < 0 || (perto ? s < R[o] : s > R[o]))) R[o] = s; }); return R; };
    const NF = 72, NY = 40, Y0 = 1.72, DY = 0.003, Z0 = -0.018, fatias = (P, I, dentro) => { const R = new Float32Array(NF * NY).fill(dentro ? 9 : -1), D = TAU / NF, q = [0, 0, 0, 0]; for (let t = 0; t < I.length; t += 3) { const v = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3], y0 = Math.min(P[v[0] + 1], P[v[1] + 1], P[v[2] + 1]), y1 = Math.max(P[v[0] + 1], P[v[1] + 1], P[v[2] + 1]);
      for (let k = Math.max(0, Math.ceil((y0 - Y0) / DY)); k <= Math.min(NY - 1, Math.floor((y1 - Y0) / DY)); k++) { const y = Y0 + k * DY; let n = 0; for (let e = 0; e < 3 && n < 4; e++) { const a = v[e], b = v[(e + 1) % 3]; if ((P[a + 1] < y) === (P[b + 1] < y)) continue; const f = (y - P[a + 1]) / (P[b + 1] - P[a + 1]); q[n++] = P[a] + (P[b] - P[a]) * f; q[n++] = P[a + 2] + (P[b + 2] - P[a + 2]) * f - Z0; }
        if (n < 4) continue; let g0 = Math.atan2(q[0], q[1]), g1 = Math.atan2(q[2], q[3]); if (g1 - g0 > Math.PI) g1 -= TAU; else if (g0 - g1 > Math.PI) g0 -= TAU; const dx = q[2] - q[0], dz = q[3] - q[1];
        for (let j = Math.ceil(Math.min(g0, g1) / D); j <= Math.floor(Math.max(g0, g1) / D); j++) { const s = Math.sin(j * D), c = Math.cos(j * D), den = s * dz - c * dx; if (Math.abs(den) < 1e-12) continue; const w = (q[0] * dz - q[1] * dx) / den, o = (((j % NF) + NF) % NF) * NY + k; if (w > 0.03 && (dentro ? w < R[o] : w > R[o])) R[o] = w; } } } return R; };
    // what the game draws of a person in the two, in a level: its meshes, and which of the hats' numbers the row tells the hair (texel 24.w; js/body3d.js)
    // (what hangs loose from a hat covers nothing: the kerchief's knot at the nape and its ribbons)
    const SOLTO = { lenco: 1.7 }, veste = (hat, d) => { const I = B3.indice(d), P = B3.pontos(d), y = SOLTO[hat]; return y ? Array.from(I).filter((_, t) => P[I[t - t % 3] * 3 + 1] > y) : I; };
    // (how far a hat moves the hair that falls: the points four centimetres or more under its rim, straight below it on the round of the head, and the lowest one of all)
    const cai = (d, c) => { const P = B3.pontos(d.hair), Q = d.vaga && B3.apertado ? B3.apertado(d.hair, d.vaga, Float32Array.from(P)) : P, aba = new Float32Array(NA).fill(9); let m = 0, y0 = 9, y1 = 9;
      for (let t = 0; t < c.I.length; t += 3) { const g = [], e = []; for (let k = 0; k < 3; k++) { const i = c.I[t + k] * 3, x = c.P[i] - HC[0], z = c.P[i + 2] - HC[2]; g.push(Math.atan2(x, z)); e.push(Math.atan2(c.P[i + 1] - HC[1], Math.hypot(x, z))); if (g[k] - g[0] > Math.PI) g[k] -= TAU; if (g[0] - g[k] > Math.PI) g[k] += TAU; }
        const b = Math.min(...e); for (let a = Math.floor(Math.min(...g) / TAU * NA) - 3; a <= Math.floor(Math.max(...g) / TAU * NA) + 3; a++) { const o = ((a % NA) + NA) % NA; if (b < aba[o]) aba[o] = b; } } // (the rim, three columns to each side: a cheek guard hangs beside the lock)
      for (let i = 0; i < P.length; i += 3) { const x = P[i] - HC[0], y = P[i + 1] - HC[1], z = P[i + 2] - HC[2], h = Math.hypot(x, z); y0 = Math.min(y0, P[i + 1]); y1 = Math.min(y1, Q[i + 1]); if ((aba[Math.floor((Math.atan2(x, z) / TAU + 1) % 1 * NA)] - Math.atan2(y, h)) * Math.hypot(h, y) > 0.04) m = Math.max(m, Math.hypot(Q[i] - P[i], Q[i + 1] - P[i + 1], Q[i + 2] - P[i + 2])); }
      return y0 < 1.6 ? Math.max(m, y1 - y0) : m; };
    if (process.env.PAR) for (const p of [...pares.keys()]) if (!process.env.PAR.split(',').includes(p)) pares.delete(p); // (some pairs only, while working on them)
    // (how much a face bends a ring: the heights its places move by, twenty-four round the head, against the nearest leaning plane)
    const torce = (n, w) => { const P = B3.pontos(n), d = B3.morphOf(n, w), S = new Float64Array(24), N = new Float64Array(24); if (!d) return 0; for (let i = 0; i < P.length; i += 3) { const a = Math.round((Math.atan2(P[i], P[i + 2] - Z0) / TAU + 1) * 24) % 24; S[a] += d[i + 1]; N[a]++; } let q = [0, 0, 0], m = 0; for (let a = 0; a < 24; a++) { if (!N[a]) return 0; S[a] /= N[a]; const p = a / 24 * TAU; q = [q[0] + S[a] / 24, q[1] + S[a] * Math.cos(p) / 12, q[2] + S[a] * Math.sin(p) / 12]; } for (let a = 0; a < 24; a++) m = Math.max(m, Math.abs(S[a] - q[0] - q[1] * Math.cos(a / 24 * TAU) - q[2] * Math.sin(a / 24 * TAU))); return m * 1000; };
    const PB = B3.bones().length * 3, desenha = (hat, hair, lv) => { const out = Object.assign({}, P3.outfit({ id: 7, g: 'm', age: 30, civ: 'nordico', role: 'anciao' }), { hatM: hat, hairM: hair || null, beard: null }); posed({ look: { out, lod: lv } });
      const on = B3.meshes().filter(m => m.n > 0).map(m => m.name), de = n => on.find(m => n && (m === n || m.startsWith(n + '_') || m.startsWith(n + '~'))) || null; return { pele: de('corpoM'), hat: de(hat), hair: de(hair), vaga: B3._buf()[(PB + 24) * 4 + 3] | 0 }; };
    const ABERTO = new Set(['coroa', 'louro', 'penacho']), CRIANCA = new Set(['capuz', 'gorro', 'coroa']), TOL = [[2, 3], [6.4, 6.4], [13.9, 13.9]], NUA = [1, 1.6, 7.7], faces = rostosR4(), poucas = new Set(['nenhum', 'cranio +', 'cranio −', 'criança 6', 'velho', 'genoma 1']), res = {}, mal = []; let casos = 0, torto = 0;
    for (const lv of [0, 1, 2]) { const ds = [...pares.keys()].map(p => { const [hat, hair] = p.split(' '); return [p, hat, desenha(hat, hair, lv)]; });
      for (const [fname, w] of faces) { if (fname === 'criança' || (lv && !poucas.has(fname))) continue; const pn = ds[0][2].pele, Ps = pontos(pn, w), Is = B3.indice(pn), pele = longe(Ps, Is, 0.17), peleF = fatias(Ps, Is), chapeus = {}, cabelos = {};
        for (const [p, hat, d] of ds) { if (fname === 'criança 6' && !CRIANCA.has(hat)) continue; casos++; const c = chapeus[d.hat] = chapeus[d.hat] || { P: pontos(d.hat, w), I: veste(hat, d.hat) }; c.fora = c.fora || fora(c.P, c.I, hat === 'capuz', ABERTO.has(hat)); const e = res[p] = res[p] || [0, 1, 2].map(() => [0, 0, 0, 0]);
          const h = d.hair ? (cabelos[d.hair] = cabelos[d.hair] || { P: pontos(d.hair, w), I: B3.indice(d.hair) }) : null, Ph = h ? (d.vaga && B3.apertado ? B3.apertado(d.hair, d.vaga, h.P.slice()) : h.P) : null, Ih = h && h.I, R = Ph ? longe(Ph, Ih) : pele; let a = 0, vao = 0, nu = 0, onde = '';
          for (let o = 0; o < R.length; o++) { const f = c.fora[o]; if (f < 0 || f < pele[o] - 0.0005) { if (ABERTO.has(hat) && f > 0 && pele[o] - f > a) { a = pele[o] - f; onde = 'pele'; } continue; } if (R[o] - f > a) { a = R[o] - f; onde = `${Math.round((Math.floor(o / NB) + 0.5) / NA * 360)}°,${Math.round(((o % NB + 0.5) / NB - 0.5) * 180)}°`; } }
          if (!lv && ABERTO.has(hat) && !c.torce) { c.torce = torce(d.hat, w) + 1e-9; torto = Math.max(torto, c.torce); if (c.torce > 1) mal.push([c.torce, `${p} com ${fname}: o rosto torce o aro ${c.torce.toFixed(1)} mm`]); }
          if (hat === 'nemes' && d.hair) { a = Math.max(a, 0.05); onde = 'cabelo sob o nemes'; }
          if (ABERTO.has(hat)) { c.dentro = c.dentro || fatias(c.P, c.I, true); const F = Ph ? fatias(Ph, Ih) : null; for (let j = -14; j <= 14; j++) { const o = ((j + NF) % NF) * NY; let k0 = -1, m = 9; for (let k = 0; k < NY; k++) { const q = c.dentro[o + k]; if (q > 8) continue; if (k0 < 0) k0 = k; if (hat !== 'louro' && k > k0 + 9) break; m = Math.min(m, q - Math.max(peleF[o + k], F ? F[o + k] : -1)); } if (m < 9 && m > vao) vao = m; } }
          if (Ph && hat !== 'capuz' && hat !== 'nemes') { const Q = h.longe = h.longe || longe(h.P, Ih); c.tapa = c.tapa || longe(c.P, c.I); let q = ''; for (let o = 0; o < Q.length; o++) if (c.tapa[o] < pele[o] && pele[o] > 0 && Q[o] > pele[o] + 0.002 && R[o] < pele[o]) { nu += (pele[o] * 100 * Math.PI / NB) ** 2 * Math.cos(((o % NB + 0.5) / NB - 0.5) * Math.PI); q = `${Math.round((Math.floor(o / NB) + 0.5) / NA * 360)}°,${Math.round(((o % NB + 0.5) / NB - 0.5) * 180)}°`; } if (nu > NUA[lv]) mal.push([nu / NUA[lv], `${p} com ${fname} (nível ${lv}): ${nu.toFixed(1)} cm² de pele no cabelo, ${q}`]);
            if (fname === 'nenhum') { const q = cai(d, c) * 1000; e[lv][3] = q; if (q > 3) mal.push([q / 3, `${p} (nível ${lv}): o cabelo que cai move-se ${q.toFixed(1)} mm`]); } }
          if (a * 1000 > TOL[lv][0]) mal.push([a * 1000 / TOL[lv][0], `${p} com ${fname} (nível ${lv}): ${(a * 1000).toFixed(1)} mm ${ABERTO.has(hat) ? 'enterrado' : 'para fora'}, ${onde}`]); if (vao * 1000 > TOL[lv][1]) mal.push([vao * 1000 / TOL[lv][1], `${p} com ${fname} (nível ${lv}): ${(vao * 1000).toFixed(1)} mm de luz`]);
          e[lv][0] = Math.max(e[lv][0], a * 1000); e[lv][1] = Math.max(e[lv][1], vao * 1000); e[lv][2] = Math.max(e[lv][2], nu); } } }
    if (process.env.TABELA) for (const p of [...pares.keys()].sort()) console.log(`  ${p.padEnd(18)} ${String(pares.get(p)).padStart(5)} pessoas | ${res[p].map(e => `${e[0].toFixed(1)} / ${e[1].toFixed(1)} / ${e[2].toFixed(1)} / ${e[3].toFixed(1)}`).join(' | ')}`);
    mal.sort((a, b) => b[0] - a[0]); if (process.env.TABELA) for (const m of mal) console.log('  mal: ' + m[1]); const pior = (i, j) => Math.max(...Object.values(res).map(e => e[i][j])).toFixed(1);
    ok('r14 o chapéu sobre o cabelo', !mal.length && pares.size > 20, `${pares.size} pares que a roupa do jogo veste (${gente} pessoas), ${casos} casos; o que sai do chapéu ou fica por cima do aro, de perto e nos dois níveis de longe: ${[0, 1, 2].map(i => pior(i, 0)).join(' / ')} mm; a luz entre o aro e a cabeça: ${[0, 1, 2].map(i => pior(i, 1)).join(' / ')} mm; o que um rosto torce um aro: ${torto.toFixed(1)} mm; o que se move do cabelo a 4 cm da aba para baixo: ${[0, 1, 2].map(i => pior(i, 3)).join(' / ')} mm; a pele aberta no cabelo ao lado do chapéu: ${[0, 1, 2].map(i => pior(i, 2)).join(' / ')} cm²${mal.length ? ` — ${mal.length} casos maus: ${mal.slice(0, 5).map(m => m[1]).join(' · ')}` : ''}`);
  }
  // ------------------------------ r5 the cloth ------------------------------
  if (want('r5')) {
    // (a point of the body out past the cloth that goes round it, along the ray from the hips' line: counted for the body of no
    // shape, and for the fat, the pregnant and the strong one — the cloth carries the shape and its girth, never letting more through)
    const NA = 72, NB = 60; const cyl = (x, y, z) => [(Math.atan2(x, z) / (2 * Math.PI) + 0.5) * NA, (y - 0.4) / 1.1 * NB];
    const report = []; let worse = 0, tested = 0;
    for (const [body, fem] of [['corpoM', false], ['corpoF', true]]) for (const name of ['saiaC', 'saiaL', 'toga', 'bata']) {
      const piece = MESH[name]; if (!piece) continue; let base = -1;
      for (const [fname, w] of [['nenhum', w0()], ['gordo', Object.assign(w0(), { [X.gordo]: 1.2 })], ['grávida', Object.assign(w0(), { [X.gestante]: 1 })], ['forte', Object.assign(w0(), { [X.musculo]: 1.1, [X.ombros]: 0.9 })]]) { const girth = Fe.girth(w); // (the shape's own girth)
        posed({ w, girth, look: { fem }, st: process.env.ST }); const S = bentM(body, w, girth); const Bm = MESH[body];
        const H = binned(piece, bentM(name, w, girth), cyl, NA, NB);
        // (the points of the trunk under a blouse or a toga, of the hips and the thighs under a skirt — by the bone that carries them:
        // the arms hang outside a blouse, and are no part of it)
        const own = new Set((name === 'bata' || name === 'toga' ? ['pel', 'spine', 'chest'] : ['pel', 'spine', 'thL', 'thR', 'hpHL', 'hpHR']).map(b => G.BODYMESH.bones.indexOf(b)));
        const y0 = name === 'bata' ? 0.95 : 0.6, y1 = name === 'bata' ? 1.3 : 0.98; let out = 0, n = 0;
        for (let i = 0; i < Bm.n; i++) { const x = S[i * 3], y = S[i * 3 + 1], z = S[i * 3 + 2]; if (Bm.zone[i] !== 0 || !own.has(Bm.bi[i * 4]) || y < y0 || y > y1) continue; const l = Math.hypot(x, z); if (l < 0.02) continue;
          const [t] = hitB(H, [0, y, 0], [x / l, 0, z / l], cyl(x, y, z)); tested++; n++; if (t < 0.6 && l > t + 0.008) { out++; if (process.env.DBG && fname !== 'nenhum') console.log('out', name, body, fname, Bm.pos[i * 3].toFixed(3), Bm.pos[i * 3 + 1].toFixed(3), Bm.pos[i * 3 + 2].toFixed(3), 'body r', l.toFixed(3), 'cloth r', t.toFixed(3)); } }
        if (base < 0) base = out; else if (out > base + Math.max(4, n * 0.01)) { worse++; report.push(`${name} em ${body} ${fname}: ${out} de ${n} pontos para fora (sem forma ${base})`); }
      }
    }
    ok('r5 o pano sem o corpo passar (gordo, grávida, forte)', worse === 0, `${tested} raios: ${worse ? report.slice(0, 6).join(' · ') : 'saiaC, saiaL, toga e bata nos dois corpos: nenhuma forma deixa passar mais que o corpo sem forma'}`);
  }
  // ------------------------------ r6 the stumps ------------------------------
  if (want('r6')) {
    const res = []; let good = true;
    for (const [n, side, leg] of [['cotoBracoE', 1, false], ['cotoBracoD', -1, false], ['cotoPernaE', 1, true], ['cotoPernaD', -1, true]]) {
      const w = Object.assign(w0(), { [X[n]]: 1 }); const d = B3.morphOf('corpoM', w), m = MESH.corpoM; let far = 0, moved = 0, worst = 0;
      for (let i = 0; i < m.n; i++) { const x = m.pos[i * 3] + d[i * 3], y = m.pos[i * 3 + 1] + d[i * 3 + 1], z = m.pos[i * 3 + 2] + d[i * 3 + 2]; if (Math.hypot(d[i * 3], d[i * 3 + 1], d[i * 3 + 2]) > 1e-4) moved++;
        if (leg) { if (Math.sign(m.pos[i * 3]) === side && m.pos[i * 3 + 1] < 0.4) { worst = Math.max(worst, 0.55 - y); if (y < 0.48) far++; } }
        else { const t = (x * side - MD.ombroX) * Math.sin(MD.roll) + (MD.ombroY - y) * Math.cos(MD.roll); if (Math.sign(m.pos[i * 3]) === side && Math.abs(m.pos[i * 3]) > 0.3) { worst = Math.max(worst, t); if (t > 0.3) far++; } } }
      if (far || moved < 50) good = false; res.push(`${n}: ${moved} pontos recolhidos, ${far} além do coto`);
    }
    ok('r6 o coto fecha', good, res.join(' · '));
  }
}
// ------------------------------ r7 the shape of a person ------------------------------
if (want('r7')) {
  const Ge = G.Genoma; const g = Ge.founder(77, 'grego', 0, 9); const v = { id: 77, age: 30, g: 'm', genoma: g, hunger: 20, hp: 100, role: 'agricultor' };
  const a = Fe.of(v), b = Fe.of(Object.assign({}, v)); const same = a === b || (a.skin === b.skin && a.alt === b.alt && a.w.every((x, i) => x === b.w[i]));
  const P = Ge.pheno(g); const skinOk = a.skin === Ge.skinHex(P[0], P[1]);
  let altOk = true; for (let k = 0; k < 400; k++) { const o = Fe.of({ id: 5000 + k, age: 30, g: 'm', genoma: Ge.founder(5000 + k, 'nordico', 0, 3) }); if (!(Math.abs(o.alt - 1) <= 0.0801)) altOk = false; }
  const kid = Fe.of({ id: 77, age: 2, g: 'm', genoma: g }), grown = Fe.of({ id: 77, age: 25, g: 'm', genoma: g });
  const firm = Math.abs(kid.w[X.mandibula]) <= Math.abs(grown.w[X.mandibula]) + 1e-6 && kid.w[X.infancia] > 0.8 && grown.w[X.infancia] < 0.01;
  const mid = 'g'.repeat(Ge.LEN); // (a genome at the middle of every gene: what the life does shows whole)
  const starving = Fe.of({ id: 78, age: 30, g: 'm', genoma: mid, hunger: 100, hp: 50 }), fed = Fe.of({ id: 79, age: 30, g: 'm', genoma: mid, hunger: 20, hp: 100 });
  const smith = Fe.of({ id: 80, age: 30, g: 'm', genoma: mid, role: 'ferreiro' }), scribe = Fe.of({ id: 81, age: 30, g: 'm', genoma: mid, role: 'escriba' });
  const thin = starving.w[X.magro] > fed.w[X.magro] + 0.2;
  const strong = smith.w[X.musculo] > scribe.w[X.musculo];
  const rich = Fe.of({ id: 82, age: 30, g: 'm', genoma: mid, home: 1, elite: { dono: 82 } }), poor = Fe.of({ id: 83, age: 30, g: 'm', genoma: mid });
  const noClass = rich.w[X.gordo] === poor.w[X.gordo];
  ok('r7 a feição de uma pessoa', same && skinOk && altOk && firm && thin && strong && noClass,
    `a mesma pessoa duas vezes: ${same ? 'a mesma' : 'OUTRA'} · a pele do genoma: ${skinOk ? 'sim' : 'NÃO'} · a altura de 400 nórdicos nos ±8%: ${altOk ? 'sim' : 'NÃO'} · o rosto da criança firmando no seu (mandíbula ${kid.w[X.mandibula].toFixed(2)} → ${grown.w[X.mandibula].toFixed(2)}, infância ${kid.w[X.infancia].toFixed(2)} → ${grown.w[X.infancia].toFixed(2)}) · quem passa fome mais magro (${starving.w[X.magro].toFixed(2)} contra ${fed.w[X.magro].toFixed(2)}) · o ferreiro mais forte que o escriba (${smith.w[X.musculo].toFixed(2)} contra ${scribe.w[X.musculo].toFixed(2)}) · a casa rica não engorda (${noClass ? 'igual' : 'DIFERENTE'})`);
}
// ------------------------------ r8 the child's proportions, the grey of the years ------------------------------
if (want('r8')) {
  const Ge = G.Genoma; const g = Ge.founder(88, 'romano', 0, 11); const rows = []; let mono = true, keep = 0, last = null, adult = true;
  for (let a = 0; a <= 40; a += 0.5) { const p = Fe.of({ id: 88, age: a, g: 'f', genoma: g }).prop; const h = MD.bacia * p.perna + MD.troncoTodo * p.tronco + MD.topo * p.cabeca; keep = Math.max(keep, Math.abs(h - MD.altura));
    if (last && (p.perna < last.perna - 1e-9 || p.braco < last.braco - 1e-9 || p.cabeca > last.cabeca + 1e-9)) mono = false; last = p;
    if (a >= 15 && (Math.abs(p.perna - 1) > 1e-6 || Math.abs(p.braco - 1) > 1e-6 || Math.abs(p.cabeca - 1) > 1e-6)) adult = false; if ([1, 5, 10, 15].includes(a)) rows.push(`${a} anos: cabeça ${p.cabeca.toFixed(2)}, perna ${p.perna.toFixed(2)}, braço ${p.braco.toFixed(2)}, tronco ${p.tronco.toFixed(2)}`); }
  // (the head of each age, D-1429: with 1.24 at three it was a small man's)
  const daIdade = [[3, 1.55], [6, 1.34], [9, 1.17], [12, 1.05]].every(([a, k]) => Math.abs(G.Esqueleto.HOJE.proporcao(a).cabeca - k) < 0.02);
  const L = P3.look({ id: 88, age: 3, g: 'f', genoma: g, civ: 'romano', skin: '#d8a888', hair: '#3a2a1a' }); const fp = L.fe && L.fe.prop;
  const carried = !!fp && L.headK === fp.cabeca && L.legK === fp.perna && L.armK === fp.braco && L.trunkK === fp.tronco;
  // (the grey: none before the gene's age, then rising to its white; two people of one age greying apart by their genes)
  let greyOk = true; const ages = []; for (let k = 0; k < 60; k++) { const gg = Ge.founder(9000 + k, 'grego', 0, 5); let prev = -1; for (let a = 20; a <= 90; a++) { const o = Fe.of({ id: 9000 + k, age: a, g: 'm', genoma: gg }); if (o.greyT < prev - 1e-9 || (a < o.cinza && o.greyT > 0)) greyOk = false; prev = o.greyT; } ages.push(Fe.of({ id: 9000 + k, age: 50, g: 'm', genoma: gg }).cinza); }
  ages.sort((a, b) => a - b); const spread = ages[ages.length - 1] - ages[0];
  ok('r8 a criança e o grisalho', mono && adult && daIdade && keep < 1e-6 && carried && greyOk && spread > 15, `${rows.join(' · ')} · a altura guardada: o maior desvio ${keep.toExponential(1)} · liso e crescendo: ${mono ? 'sim' : 'NÃO'} · 1 no crescido: ${adult ? 'sim' : 'NÃO'} · a cabeça de cada idade (1,55 aos três, 1,17 aos nove): ${daIdade ? 'sim' : 'NÃO'} · o retrato os leva: ${carried ? 'sim' : 'NÃO'} · o grisalho de 60 gregos começa dos ${ages[0].toFixed(0)} aos ${ages[ages.length - 1].toFixed(0)} anos, nunca antes do gene: ${greyOk ? 'sim' : 'NÃO'}`);
}
// ------------------------------ r9 the light follows the form ------------------------------
// The surface is worked out again from the triangles of the shaped mesh — the points of one place welded, each corner by its angle — and
// the modelled normal is turned as the surface turned: that is the light's truth. Against it, the normal the shader makes (B3.normalOf)
// and the one the shader used until now (the modelled head's, whoever wore it).
if (want('r9')) {
  const surf = (m, P) => { // (the smooth normal of each welded place)
    if (!m._weld) { const map = new Map(), id = new Int32Array(m.n); for (let i = 0; i < m.n; i++) { const k = `${Math.round(m.pos[i * 3] * 2e4)},${Math.round(m.pos[i * 3 + 1] * 2e4)},${Math.round(m.pos[i * 3 + 2] * 2e4)}`; let q = map.get(k); if (q === undefined) map.set(k, q = map.size); id[i] = q; } m._weld = { id, n: map.size }; }
    const W = m._weld, N = new Float64Array(W.n * 3); const v = [0, 0, 0];
    if (!m._voz) { const o = m.pos, M = B3.normalOf(Object.keys(MESH).find(k => MESH[k] === m), null); m._voz = Float32Array.from({ length: m.idx.length / 3 }, (_, t) => { const [a, b, c] = [0, 1, 2].map(k => m.idx[t * 3 + k] * 3), e = [0, 1, 2].map(k => o[b + k] - o[a + k]), f = [0, 1, 2].map(k => o[c + k] - o[a + k]), n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; const s = [a, b, c].reduce((q, i) => q + n[0] * M[i] + n[1] * M[i + 1] + n[2] * M[i + 2], 0) / 3 / (Math.hypot(...n) || 1); return Math.min(1, Math.max(0, (s - 0.15) / 0.3)); }); } // (one folded under its neighbours, against the very normals of its corners, has no say: L-2880)
    for (let t = 0; t < m.idx.length; t += 3) for (let c = 0; c < 3; c++) { const a = m.idx[t + c] * 3, b = m.idx[t + (c + 1) % 3] * 3, d = m.idx[t + (c + 2) % 3] * 3; const e = [P[b] - P[a], P[b + 1] - P[a + 1], P[b + 2] - P[a + 2]], f = [P[d] - P[a], P[d + 1] - P[a + 1], P[d + 2] - P[a + 2]];
      v[0] = e[1] * f[2] - e[2] * f[1]; v[1] = e[2] * f[0] - e[0] * f[2]; v[2] = e[0] * f[1] - e[1] * f[0]; const l = Math.hypot(...v), ef = e[0] * f[0] + e[1] * f[1] + e[2] * f[2], ee = e[0] ** 2 + e[1] ** 2 + e[2] ** 2, ff = f[0] ** 2 + f[1] ** 2 + f[2] ** 2, g = l < 1e-14 ? 0 : m._voz[t / 3] * Math.atan2(l, ef) / l * Math.min(1, 10 * l / Math.max(ee, ff, ee + ff - 2 * ef)) ** 2; const q = W.id[m.idx[t + c]] * 3; // (a sliver's direction is worth nothing: L-2877)
      for (let k = 0; k < 3; k++) N[q + k] += v[k] * g; }
    for (let i = 0; i < W.n; i++) { const l = Math.hypot(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]) || 1; for (let k = 0; k < 3; k++) N[i * 3 + k] /= l; } return N; };
  const rot = (a, b, n) => { const c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2], v = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; if (c < -0.99) return n; const d = (v[0] * n[0] + v[1] * n[1] + v[2] * n[2]) / (1 + c); return [n[0] * c + v[1] * n[2] - v[2] * n[1] + v[0] * d, n[1] * c + v[2] * n[0] - v[0] * n[2] + v[1] * d, n[2] * c + v[0] * n[1] - v[1] * n[0] + v[2] * d]; };
  const DG = 180 / Math.PI, ang = (a, b, i) => Math.acos(Math.max(-1, Math.min(1, a[0] * b[i] + a[1] * b[i + 1] + a[2] * b[i + 2]))) * DG;
  const FACE = i => m => m.zone[i] === 0 && m.pos[i * 3 + 1] > 1.6 && m.pos[i * 3 + 2] > 0; const med = (l, q) => { l.sort((a, b) => a - b); return l.length ? l[Math.min(l.length - 1, Math.floor(l.length * q))] : 0; };
  const mede = (name, w, sel) => { const m = MESH[name], d = B3.morphOf(name, w), P = m.pos, Q = new Float32Array(P.length); for (let i = 0; i < Q.length; i++) Q[i] = P[i] + d[i]; const A0 = surf(m, P), A1 = surf(m, Q), id = m._weld.id, NN = B3.normalOf(name, w), N0 = B3.normalOf(name, null); const novo = [], velho = [];
    for (let i = 0; i < m.n; i++) { if (!sel(i)(m)) continue; const q = id[i] * 3, n = N0.subarray(i * 3, i * 3 + 3); let t = rot(A0.subarray(q, q + 3), A1.subarray(q, q + 3), n);
      // (a child's face is lit by its own surface, by as much of a child as it is: the grown face's fine carving goes with the years it has not lived, L-2875)
      const kc = w[X.infancia] * Math.max(0, Math.min(1, (A0[q] * n[0] + A0[q + 1] * n[1] + A0[q + 2] * n[2] - 0.8) / 0.12)); if (kc > 0) { t = [0, 1, 2].map(j => t[j] + (A1[q + j] - t[j]) * kc); const l = Math.hypot(...t); t = t.map(x => x / l); }
      velho.push(ang(t, N0, i * 3)); novo.push(ang(t, NN, i * 3)); } return { novo, velho }; };
  // the faces of a hundred and twenty real genomes, and the child, the old, the fat, the pregnant bodies
  const nv = [], vv = []; let pior = 0, piorQ = ''; const Ge = G.Genoma, civs = ['nordico', 'grego', 'romano', 'egipcio', 'asteca'];
  for (let k = 0; k < 120; k++) { const age = [30, 8, 70, 45, 4][k % 5], g = k % 2 ? 'f' : 'm'; const w = Fe.of({ id: 8800 + k, age, g, role: 'agricultor', hunger: 20, hp: 100, genoma: Ge.founder(8800 + k, civs[k % 5], 0, 5) }).w; const r = mede(g === 'f' && age >= 16 ? 'corpoF' : 'corpoM', w, FACE); nv.push(...r.novo); vv.push(...r.velho); const p = med(r.novo, 0.95); if (p > pior) { pior = p; piorQ = `${age} anos, ${civs[k % 5]}`; } }
  const corpo = {}; for (const [nome, t, name] of [['gordo', 'gordo', 'corpoM'], ['grávida', 'gravida', 'corpoF'], ['magro', 'magro', 'corpoM'], ['criança', 'infancia', 'corpoM']]) { if (X[t] === undefined) continue; const r = mede(name, Object.assign(w0(), { [X[t]]: 1 }), i => m => m.zone[i] === 0); corpo[nome] = [med(r.velho, 0.95), med(r.novo, 0.95)]; }
  const m0 = med(vv, 0.5), m1 = med(nv, 0.5), p0 = med(vv, 0.95), p1 = med(nv, 0.95); let ruim = 0; const Mo = B3._morph; let usado = 0; for (let h = 0; h < Mo.hdr.length; h += 4) if (Mo.hdr[h] >= 0) usado = Math.max(usado, Mo.hdr[h] + Mo.hdr[h + 2]); for (let i = 3; i < usado * 4; i += 4) { const u = Mo.half[i] & 0x7fff; if (u < 0x400 || u > 0x7bff) ruim++; }
  ok('r9 a luz segue a forma', p1 < 0.4 * p0 && m1 < 2 && p1 < 6 && ruim === 0 && Object.values(corpo).every(([a, b]) => b < 0.5 * a || b < 3), `120 rostos: a normal erra ${m1.toFixed(1)}° no meio e ${p1.toFixed(1)}° nos piores 5 % (a de antes, da cabeça modelada: ${m0.toFixed(1)}° e ${p0.toFixed(1)}°) · o pior rosto ${pior.toFixed(1)}° (${piorQ}) · o corpo, os piores 5 %: ${Object.entries(corpo).map(([k, [a, b]]) => `${k} ${a.toFixed(1)}° → ${b.toFixed(1)}°`).join(', ')} · números fora dos meios finitos: ${ruim}`);
  // (a triangle the modeller folded under its neighbours has no say in the light: one nobody sees gave its direction to the bridge of the nose of every child, a tab of brightness between the
  // eyes, L-2880. The light's normal there against the triangles that nothing covers from in front, beside what the modelled one does)
  const mc = MESH.corpoM, IC = B3.indice('corpoM'), dentro = (i, x, y0, y1) => Math.abs(mc.pos[i * 3]) < x && mc.pos[i * 3 + 1] > y0 && mc.pos[i * 3 + 1] < y1 && mc.pos[i * 3 + 2] > 0.085, TC = [];
  for (let t = 0; t < IC.length; t += 3) if (mc.zone[IC[t]] === 0 && [0, 1, 2].every(c => dentro(IC[t + c], 0.035, 1.67, 1.775))) TC.push([IC[t] * 3, IC[t + 1] * 3, IC[t + 2] * 3]);
  const vista = P => { const N = new Float64Array(mc.n * 3), F = TC.map(q => { const [a, b, c] = q, e = [0, 1, 2].map(k => P[b + k] - P[a + k]), f = [0, 1, 2].map(k => P[c + k] - P[a + k]); return { q, n: [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], c: [0, 1, 2].map(k => (P[a + k] + P[b + k] + P[c + k]) / 3) }; });
    for (const f of F) { if (f.n[2] < 0.12 * Math.hypot(...f.n)) continue; const [x, y, z] = f.c; if (F.some(({ q: [a, b, c] }) => { const D = (P[b + 1] - P[c + 1]) * (P[a] - P[c]) + (P[c] - P[b]) * (P[a + 1] - P[c + 1]); if (Math.abs(D) < 1e-14) return false; const u = ((P[b + 1] - P[c + 1]) * (x - P[c]) + (P[c] - P[b]) * (y - P[c + 1])) / D, v = ((P[c + 1] - P[a + 1]) * (x - P[c]) + (P[a] - P[c]) * (y - P[c + 1])) / D; return u >= 0 && v >= 0 && u + v <= 1 && u * P[a + 2] + v * P[b + 2] + (1 - u - v) * P[c + 2] > z + 2e-4; })) continue; for (const i of f.q) for (let k = 0; k < 3; k++) N[i + k] += f.n[k]; }
    return N; };
  const longe3 = (S, N, i) => { const s = [S[i], S[i + 1], S[i + 2]], l = Math.hypot(...s); return l < 1e-12 ? null : ang(s.map(v => v / l), N, i); }, V0 = vista(mc.pos), M0 = B3.normalOf('corpoM', null), cana = [3, 6, 9, 12, 15].map(age => { const w = Fe.of({ id: 9100 + age, age, g: age % 2 ? 'f' : 'm', role: 'crianca', hunger: 20, hp: 100, genoma: Ge.founder(9100 + age, civs[age % 5], 0, 5) }).w, d = B3.morphOf('corpoM', w), V1 = vista(mc.pos.map((q, i) => q + d[i])), M1 = B3.normalOf('corpoM', w); let max = 0, n = 0; for (let i = 0; i < mc.n; i++) { if (mc.zone[i] !== 0 || !dentro(i, 0.012, 1.69, 1.75)) continue; const a = longe3(V0, M0, i * 3), b = longe3(V1, M1, i * 3); if (a === null || b === null) continue; n++; max = Math.max(max, b - a); } return [age, max, n]; });
  ok('r9 a cana do nariz sem nesga', cana.every(([, g, n]) => g < 10 && n >= 25), `o que a luz se afasta da pele que se vê entre os olhos, a mais do que na cabeça modelada (até 10°): ${cana.map(([a, g, n]) => `${a} anos ${g.toFixed(1)}° (${n} pontos)`).join(' · ')}`);
}
// ------------------------------ r10 the child's trunk ------------------------------
if (want('r10')) {
  const m = MESH.corpoM, B = B3.bones(), braco = new Uint8Array(m.n); for (let i = 0; i < m.n; i++) { let a = 0; for (let k = 0; k < 4; k++) if (/^(sh|el|hd|fg|tb)/.test(B[m.bi[i * 4 + k]])) a += m.bw[i * 4 + k]; braco[i] = a > 100 ? 1 : 0; }
  const corte = (w, y) => { const P = m._q; let x1 = 0, f = -9, b = 9; for (let i = 0; i < m.n; i++) { if (m.zone[i] || braco[i] || Math.abs(m.pos[i * 3 + 1] - y) > 0.02) continue; if (Math.abs(P[i * 3]) > 0.27) continue; x1 = Math.max(x1, Math.abs(P[i * 3])); f = Math.max(f, P[i * 3 + 2]); b = Math.min(b, P[i * 3 + 2]); } return [x1 * 200, (f - b) * 100, f * 100]; };
  const out = []; let bom = true;
  for (const age of [3, 6, 8, 10, 12, 14, 15, 16]) for (const g of ['m', 'f']) { let pior = -9, cint = 9, quad = 0; for (let k = 0; k < 12; k++) { const w = Fe.of({ id: 9900 + age * 40 + k, age, g, role: 'crianca', hunger: 20, hp: 100, genoma: G.Genoma.founder(9900 + k, ['nordico', 'grego', 'egipcio', 'asteca'][k % 4], 0, 5) }).w; const d = B3.morphOf('corpoM', w); m._q = m.pos.map((q, i) => q + d[i]);
      const peito = corte(w, 1.3), meio = [1.18, 1.12, 1.06].map(y => corte(w, y)), quadril = corte(w, 0.9); pior = Math.max(pior, ...meio.map(c => c[1] - peito[1])); cint = Math.min(cint, ...meio.map(c => c[0] / peito[0])); quad = Math.max(quad, quadril[0] / peito[0]); }
    const c = pior <= (age < 8 ? 3.5 : 2) && cint > (age <= 14 ? 0.89 : 0.8) && quad < 1.2; if (!c) bom = false; out.push(`${age}${g} ${pior.toFixed(1)}/${cint.toFixed(2)}/${quad.toFixed(2)}${c ? '' : ' RUIM'}`); }
  ok('r10 o tronco da criança', bom, `o ventre mais fundo que o peito (cm: até 2 dos 8 anos em diante, 3,5 antes) / a cintura pelo peito (de 0,89 para cima até os 14 anos, de 0,8 aos 16; a do homem feito, 0,74) / os quadris pelo peito (até 1,2), o pior de doze genomas: ${out.join(' · ')}`);
}
// ------------------------------ r11 the braids ------------------------------
if (want('r11')) {
  const front = (m, P, x, y) => { let best = -9; const I = m.idx; for (let t = 0; t < I.length; t += 3) { const a = I[t] * 3, b = I[t + 1] * 3, c = I[t + 2] * 3; if ((P[a] < x && P[b] < x && P[c] < x) || (P[a] > x && P[b] > x && P[c] > x) || (P[a + 1] < y && P[b + 1] < y && P[c + 1] < y) || (P[a + 1] > y && P[b + 1] > y && P[c + 1] > y)) continue; const d = (P[b + 1] - P[c + 1]) * (P[a] - P[c]) + (P[c] - P[b]) * (P[a + 1] - P[c + 1]); if (Math.abs(d) < 1e-12) continue; const u = ((P[b + 1] - P[c + 1]) * (x - P[c]) + (P[c] - P[b]) * (y - P[c + 1])) / d, v = ((P[c + 1] - P[a + 1]) * (x - P[c]) + (P[a] - P[c]) * (y - P[c + 1])) / d; if (u < 0 || v < 0 || u + v > 1) continue; best = Math.max(best, u * P[a + 2] + v * P[b + 2] + (1 - u - v) * P[c + 2]); } return best; };
  const out = [], ruins = []; let bom = true; const hats = B3.posto && G.Chapeu3D ? Object.keys(G.Chapeu3D.ASSENTO).filter(h => !G.Chapeu3D.ASSENTO[h].raspa && !G.Chapeu3D.ASSENTO[h].junta) : []; // (not the nemes, over no hair, nor the hood, that gathers it)
  for (const [age, g, body] of [[3, 'f', 'corpoM'], [9, 'f', 'corpoM'], [15, 'f', 'corpoM'], [17, 'f', 'corpoM'], [30, 'f', 'corpoF'], [30, 'm', 'corpoM']]) { const w = Fe.of({ id: 9150 + age, age, g, hunger: 20, hp: 100, role: 'crianca', genoma: G.Genoma.founder(70005, 'asteca', 0.4, 4242) }).w; const mv = n => { const d = B3.morphOf(n, w); return MESH[n].pos.map((q, i) => q + d[i]); }; const P = mv(body), H = mv('trancas'), T = MESH.trancas;
    // (the front half of the rope, height by height: what of it is under the chest)
    const conta = H => { let n = 0, dentro = 0, fundo = 0; for (let i = 0; i < T.n; i++) { if (T.pos[i * 3 + 1] > 1.42 || Math.abs(T.pos[i * 3]) < 0.04 || T.pos[i * 3 + 2] < 0) continue; n++; const z = front(MESH[body], P, H[i * 3], H[i * 3 + 1]) - H[i * 3 + 2]; if (z > 0.004) dentro++; if (z > fundo) fundo = z; } const c = dentro / n < 0.15 && fundo < 0.012; if (!c) bom = false; return [c, `${dentro}/${n}, até ${(fundo * 1000).toFixed(0)} mm`]; };
    const [c, q] = conta(H); out.push(`${age}${g} ${q}${c ? '' : ' RUIM'}`);
    for (const h of hats) { const Q = B3.apertado('trancas', B3.posto(h, 'trancas', 0).vaga, Float32Array.from(H)); if (Q.every((x, i) => Math.abs(x - H[i]) < 1e-4 || T.pos[i - i % 3 + 1] > 1.42)) continue; const [c, q] = conta(Q); if (!c) ruins.push(`${h} ${age}${g} ${q}`); } } // (where the hat moves none of it: as bareheaded)
  ok('r11 a trança sobre o peito', bom, `pontos da trança mais de 4 mm dentro do peito (até 15 %, e nenhum a mais de 12 mm): ${out.join(' · ')}; sob cada um dos ${hats.length} chapéus que a deixam cair: ${ruins.length ? `RUIM ${ruins.join(' · ')}` : hats.length ? 'o mesmo' : 'por olhar'}`);
}
// ------------------------------ r12 the colour of who is far ------------------------------
if (want('r12')) {
  // (the far crowd's colours by the body's own door, G.Body3D.corDe, L-2827: the same numbers as the shader's, an orange gene no longer one, no brighter nor darker, nothing of chance;
  // a pale skin may show the blood under it, L-2833 — up to the saturation of a rosy one, 0.45, never past it)
  const b = fs.readFileSync(path.join(ROOT, 'js/body3d.js'), 'utf8'); const mesmas = /smoothstep\(0\.25, 0\.7, ch\) \* smoothstep\(0\.015, 0\.12, l\)/.test(b) && /sm\(0\.25, 0\.7, ch\) \* sm\(0\.015, 0\.12, l\)/.test(b) && /skin = b3hum\(skin\); skin \*= mix\(vec3\(1\.02, 0\.99, 1\.0\), vec3\(1\.03, 0\.965, 0\.9\), smoothstep\(0\.3, 0\.7, dot\(skin, vec3\(0\.2126, 0\.7152, 0\.0722\)\)\)\); skin \*= 1\.0 \+ 0\.5 \* smoothstep\(0\.17, 0\.04,/.test(b) && /const t = sm\(0\.3, 0\.7, lum\(\)\); r \*= 1\.02 \+ 0\.01 \* t; g \*= 0\.99 - 0\.025 \* t; b \*= 1 - 0\.1 \* t; const q = 1 \+ 0\.5 \* \(1 - sm\(0\.04, 0\.17, lum\(\)\)\);/.test(b);
  const lum = c => c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722, S = c => 1 - Math.min(c.r, c.g, c.b) / Math.max(c.r, c.g, c.b, 1e-6); const out = []; let bom = mesmas;
  for (const [nome, hex] of [['rosada', '#f7e0cc'], ['azeitona', '#cd9869'], ['morena', '#a3704a'], ['escura', '#553924']]) { const a = new THREE.Color(hex), c = B3.corDe(hex, 'pele'), d = B3.corDe(hex, 'pele', c); const k = lum(c) / lum(a); if (!(S(c) <= Math.max(S(a) + 0.02, 0.45) && k > 0.96 && k < 1.55 && d === c && c.r >= c.g && c.g >= c.b)) bom = false; out.push(`${nome} ${S(a).toFixed(2)} → ${S(c).toFixed(2)}`); }
  ok('r12 a cor de quem está longe', bom, `a saturação dos genes e a pintada (linear): ${out.join(' · ')} · as contas do sombreador e da porta, as mesmas: ${mesmas ? 'sim' : 'NÃO'}`);
}
// ------------------------------ r13 no gap in the skin ------------------------------
if (want('r13')) {
  // (welded by place, every edge of the skin is run as often one way as the other: closed — whatever a shape or a word does to it, no tooth and no sky shows through. A corner
  // left on the middle of another's edge, or a triangle turned about, leaves edges alone: the two of the mouth were so in the file)
  const soltas = (m, I) => { const mp = new Map(), id = i => { const k = [0, 1, 2].map(a => Math.round(m.pos[i * 3 + a] * 2e4)).join(); if (!mp.has(k)) mp.set(k, mp.size); return mp.get(k); }, E = new Map(); let n = 0;
    for (let t = 0; t < I.length; t += 3) { if (m.zone[I[t]] !== 0) continue; const v = [id(I[t]), id(I[t + 1]), id(I[t + 2])]; for (let c = 0; c < 3; c++) { const a = v[c], b = v[(c + 1) % 3]; if (a === b) continue; const k = Math.min(a, b) * 1e6 + Math.max(a, b); E.set(k, (E.get(k) || 0) + (a < b ? 1 : -1)); } }
    for (const q of E.values()) if (q) n += Math.abs(q); return n; };
  const nomes = Object.keys(MESH).filter(n => /^corpo/.test(n)), jogo = nomes.map(n => soltas(MESH[n], B3.indice(n))), ficheiro = nomes.map(n => soltas(MESH[n], MESH[n].idx));
  ok('r13 a pele sem fresta', jogo.every(n => n === 0) && nomes.length >= 6, `as arestas soltas da pele que o jogo desenha: ${nomes.map((n, i) => `${n} ${jogo[i]}`).join(' · ')} (no ficheiro, ${ficheiro.join(', ')}: os dois cantos da boca)`);
  // (and the shape furthest from the modelled head, a child's, turns none of the face's triangles over: folded on itself under the eye, the skin had a crease there, L-2876)
  const viradas = (nome, alvo) => { const m = MESH[nome], I = B3.indice(nome), P = m.pos, d = B3.morphOf(nome, Object.assign(w0(), { [X[alvo]]: 1 })); let n = 0;
    const face3 = (t, k) => { const v = [0, 1, 2].map(c => [0, 1, 2].map(a => P[I[t + c] * 3 + a] + k * d[I[t + c] * 3 + a])), e = [0, 1, 2].map(a => v[1][a] - v[0][a]), f = [0, 1, 2].map(a => v[2][a] - v[0][a]); return [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; };
    for (let t = 0; t < I.length; t += 3) { if (m.zone[I[t]] !== 0 || P[I[t] * 3 + 1] < 1.55) continue; const a = face3(t, 0), b = face3(t, 1); if (a[0] * b[0] + a[1] * b[1] + a[2] * b[2] < 0) n++; } return n; };
  const idades = { corpoM: ['infancia', 'adolescente', 'dobra', 'velho', 'anciao'], corpoF: ['dobra', 'velho', 'anciao'] }, vira = Object.keys(idades).map(n => idades[n].map(t => viradas(n, t))); // (the woman's body is worn from eighteen on, when nothing of the child is left: rule 745)
  ok('r13 a cara sem pele dobrada', vira.flat().every(n => n === 0), `os triângulos da cara que uma idade vira do avesso: ${vira.map((l, i) => { const n = Object.keys(idades)[i]; return `${n} ${l.map((q, j) => `${idades[n][j]} ${q}`).join(', ')}`; }).join(' · ')}`);
}
console.log(fails.length ? `FALHOU: ${fails.join(', ')}` : 'TUDO PASSOU');
process.exit(fails.length ? 1 : 0);
