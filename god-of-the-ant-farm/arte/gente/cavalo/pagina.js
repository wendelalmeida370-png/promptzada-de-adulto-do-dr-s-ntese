/* pagina: the horse's skin where there is no Python — it opens cavalo-pagina.json and .bin (pele.py writes them) and dresses the bones of passo.js with it, on the processor. No library, no DOM, no memory made per frame.
     const m = peleCavalo.abre(json, arrayBuffer), V = new Float32Array(3 * m.n), N = new Float32Array(3 * m.n), T = new Float32Array(3 * m.n);      m.f its triangles (u16), m.c its colours (0..1), m.k how rough (a fifth or less: water)
     m.fita (4 a point) and FIO (GLSL): a page's hair is few broad ribbons; with these its shader draws in each the hairs it stands for, and lets the light through between them
     m.uv (2 a point) and RELEVO (GLSL): the skin's sheet, cavalo-relevo.png — how the fine skin turns the light at each place, and how much of the sky it sees; it goes with T, that on the skin is the way the coat runs
     each frame: passoCavalo.anda(s, metresASecond, dt); peleCavalo.veste(m, s, passoCavalo.PAI, V, N, T);      V the places, N the ways out, T the way each hair runs (on the skin, the coat's; nothing on the eyes)
     node arte/gente/cavalo/pagina.js PASTA QUADROS.f32 SAIDA.f32      the frames that juiz.js wrote, dressed here: pele.py confere holds them against its own */
(function (raiz, faz) { if (typeof module === 'object' && module.exports) module.exports = faz(); else (raiz.GENTE = raiz.GENTE || {}).peleCavalo = faz(); })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const { sqrt, atan2, acos, min, max } = Math, lim = x => min(1, max(0, x)), TIPO = { i8: Int8Array, u8: Uint8Array, i16: Int16Array, u16: Uint16Array };

  /** The model: numbers of life size, out of the whole numbers of the file. */
  function abre(j, buf) {
    const m = { n: j.pontos, ossos: j.ossos, I: Object.fromEntries(j.ossos.map((a, i) => [a, i])) };
    for (const a in j.listas) { const l = j.listas[a], q = new TIPO[l.tipo](buf, l.inicio, l.por * l.quantos); m[a === 'n' ? 'normal' : a] = l.um ? Float32Array.from(q, x => x / l.um) : q; }
    const n = m.n, w = new Float32Array(4 * n); for (let p = 0; p < n; p++) { let s = 0; for (let k = 0; k < 4; k++) s += m.w[p * 4 + k]; for (let k = 0; k < 4; k++) w[p * 4 + k] = m.w[p * 4 + k] / s; } m.w = w; m.tp = new Uint8Array(n); for (let p = 0; p < n; p++) { let x = 0; for (let k = 0; k < 4; k++) if (m.i[p * 4 + k] === m.I.topete1 || m.i[p * 4 + k] === m.I.topete2) x += w[p * 4 + k]; m.tp[p] = x > .3 ? 1 : 0; }
    if (m.fita) { const q = new Float32Array(4 * n); q.set(m.fita, 4 * n - m.fita.length); m.fita = q; }  // (across its ribbon, along it, the ribbon's number, its half breadth: nothing on the skin and the eyes)
    m.pele = 0; while (m.pele < n && m.reg[m.pele] !== 255) m.pele++;  // (the skin comes first: eyes and hair take no correction)
    m.regioes = j.regioes.map((bs, r) => ({ b: bs.map(a => m.I[a]), G: Float64Array.from(j.chamadas[r].flat()) })); m.obras = j.obras; m.nf = m.F.length / n / 3; m.no = m.O.length / n; m.pelo = j.pelo; m.ch = new Float64Array(6 * m.nf); m.ob = new Float64Array(2 * m.no); m.q = new Float64Array(72); m.M = new Float64Array(12); m.n0 = saidas(m); return m;
  }
  /** The ways out of the bare form (by the angles of the faces): the works push along these. What a seam of the sheet parted counts as one point, or the two sides would be pushed two ways and the skin would open. */
  function saidas(m) {
    const g = m.gemeos || [], u = Uint16Array.from({ length: m.n }, (_, p) => p); for (let k = 0; k < g.length; k += 2) u[g[k]] = g[k + 1];
    const N = new Float64Array(3 * m.n), v = m.v, f = m.f.map(p => u[p]), e = new Float64Array(9), l = [0, 0, 0];
    for (let t = 0; t < f.length; t += 3) {
      for (let k = 0; k < 3; k++) { const a = f[t + k] * 3, b = f[t + (k + 1) % 3] * 3; let s = 0; for (let x = 0; x < 3; x++) { e[k * 3 + x] = v[b + x] - v[a + x]; s += e[k * 3 + x] ** 2; } l[k] = sqrt(s) || 1e-12; for (let x = 0; x < 3; x++) e[k * 3 + x] /= l[k]; }
      let nx = e[1] * e[5] - e[2] * e[4], ny = e[2] * e[3] - e[0] * e[5], nz = e[0] * e[4] - e[1] * e[3]; const s = sqrt(nx * nx + ny * ny + nz * nz) || 1e-12; nx /= s; ny /= s; nz /= s;
      for (let k = 0; k < 3; k++) { const p = (k + 2) % 3, a = acos(max(-1, min(1, -(e[k * 3] * e[p * 3] + e[k * 3 + 1] * e[p * 3 + 1] + e[k * 3 + 2] * e[p * 3 + 2])))), i = f[t + k] * 3; N[i] += nx * a; N[i + 1] += ny * a; N[i + 2] += nz * a; }
    }
    for (let p = 0; p < N.length; p += 3) { const s = sqrt(N[p] ** 2 + N[p + 1] ** 2 + N[p + 2] ** 2) || 1; N[p] /= s; N[p + 1] /= s; N[p + 2] /= s; } for (let k = 0; k < g.length; k += 2) N.copyWithin(3 * g[k], 3 * g[k + 1], 3 * g[k + 1] + 3); return Float32Array.from(N);
  }

  /** One frame: s of passo.js (s.R the 72 turns, by rows; s.t the 72 shifts; s.ajuste the works), into V, N and T. PAI: the fathers. */
  function veste(m, s, PAI, V, N, T) {
    const R = s.R, t = s.t, a = s.ajuste, q = m.q, nf = m.nf, no = m.no, ch = m.ch, ob = m.ob, I = m.I;
    // how far each joint is bent on its father, about the axis that runs from side to side
    for (let b = 0; b < 72; b++) { const p = PAI[b]; if (p < 0) { q[b] = 0; continue; } const P = p * 9, B = b * 9; q[b] = atan2(R[P + 2] * R[B + 1] + R[P + 5] * R[B + 4] + R[P + 8] * R[B + 7], R[P + 2] * R[B + 2] + R[P + 5] * R[B + 5] + R[P + 8] * R[B + 8]); }
    // what the joints of each region call: a line and its bend, for each of the shapes
    for (let r = 0; r < 5; r++) { const { b, G } = m.regioes[r], nb = b.length; for (let k = 0; k < nf; k++) { let x = G[k]; for (let i = 0; i < nb; i++) { const u = q[b[i]]; x += u * G[(1 + i) * nf + k] + u * u * G[(1 + nb + i) * nf + k]; } ch[r * nf + k] = x; } }
    for (let k = 0; k < nf; k++) ch[5 * nf + k] = m.pelo.vezes * a[m.pelo.ajuste + k];  // (the hair's shapes are called by the air)
    // the works, left and right: breath, nostrils, lids, breast, triceps, buttock, thigh, belly, the shiver; and the two that the thigh and the shin call
    for (let l = 0; l < 2; l++) { const o = l * no, L = l ? 'D' : 'E', fe = q[I['femur' + L]], ti = q[I['tibia' + L]]; ob[o] = (a[0] - .3) * 1.4; ob[o + 1] = a[1]; ob[o + 2] = a[2 + l]; for (let k = 0; k < 4; k++) ob[o + 3 + k] = (a[4 + k * 2 + l] - .15) * 1.5; ob[o + 7] = a[12]; ob[o + 8] = a[13]; ob[o + 9] = lim((-fe - .03) / .32); ob[o + 10] = lim((ti - .45) / .6) * lim((fe + .35) / .35); }
    const v = m.v, F = m.F, O = m.O, n0 = m.n0, w = m.w, bi = m.i, reg = m.reg, M = m.M, nn = m.normal, tg = m.tg;
    for (let p = 0, e = 0; p < m.n; p++, e += 3) {
      let x = v[e], y = v[e + 1], z = v[e + 2]; const r = reg[p];
      if (r < 6) { const o = r * nf; for (let k = 0, f = e * nf; k < nf; k++, f += 3) { const c = ch[o + k]; x += c * F[f]; y += c * F[f + 1]; z += c * F[f + 2]; } }
      if (p < m.pele) { let d = 0; const o = v[e] >= 0 ? 0 : no; for (let k = 0, f = p * no; k < no; k++) d += ob[o + k] * O[f + k]; x += d * n0[e]; y += d * n0[e + 1]; z += d * n0[e + 2]; }
      M.fill(0); for (let k = 0; k < 4; k++) { const u = w[p * 4 + k]; if (!u) continue; const b = bi[p * 4 + k], B = b * 9, D = b * 3; for (let i = 0; i < 9; i++) M[i] += u * R[B + i]; M[9] += u * t[D]; M[10] += u * t[D + 1]; M[11] += u * t[D + 2]; }
      V[e] = M[0] * x + M[1] * y + M[2] * z + M[9]; V[e + 1] = M[3] * x + M[4] * y + M[5] * z + M[10]; V[e + 2] = M[6] * x + M[7] * y + M[8] * z + M[11];
      if (N) { gira(M, nn, N, e); if (m.tp[p] && N[e + 1] < 0) { N[e] = -N[e]; N[e + 1] = -N[e + 1]; N[e + 2] = -N[e + 2]; } } if (T) gira(M, tg, T, e);  // (blown over the poll the forelock shows its other side)
    }
    return V;
  }
  function gira(M, de, para, e) { const x = de[e], y = de[e + 1], z = de[e + 2], a = M[0] * x + M[1] * y + M[2] * z, b = M[3] * x + M[4] * y + M[5] * z, c = M[6] * x + M[7] * y + M[8] * z, s = 1 / (sqrt(a * a + b * b + c * c) || 1); para[e] = a * s; para[e + 1] = b * s; para[e + 2] = c * s; }

  /** GLSL (ES 3.00, or 1.00 with the derivatives): the hairs of a ribbon. q: m.fita. Returns how much of the pixel is hair (it goes to the alpha, with alpha to coverage: no sorting, no blending; on a screen without antialiasing, cut it at a half), a number that is that hair's own (its tone, how its light runs) and where across it the pixel is, -1 to 1 (its roundness). They stand close at the root, part as they go down, and no two end at the same place; where many fit in a pixel, only their share is told; and from near each is seen to be two, or four. Those at a lock's two sides are finer and end sooner: no lock has a cut side (the sheets of ribbons side by side, over the crest and between the ears, keep to the middle of x: they are not thinned at every edge). */
  const FIO = `
vec3 umaRisca(vec4 q, float a) {
  float h = fract(sin(floor(a) * 12.9898 + floor(q.z * 255. + .5) * 78.233) * 43758.5453);
  float x = fract(a) * 2. - 1.;
  float b = smoothstep(.55, 1., abs(q.x * 2. - 1.));
  float fim = .55 + .45 * sqrt(h) - .28 * b;
  float larg = mix(1.3, .62, smoothstep(.10, .70, q.y)) * (1. - .4 * b) * (1. - smoothstep(fim - .25, fim, q.y));
  float w = max(fwidth(a), 1e-4);
  float c = smoothstep(larg + w, larg - w, abs(x));
  return vec3(mix(c, min(larg, 1.), smoothstep(.5, 1.5, w)), h, x);
}
vec3 fiosDaFita(vec4 q) {
  if (q.w < .004) return vec3(1., .5, 0.);
  float a = (q.x + .045 * sin(q.y * 8. + q.z * 44.) * q.y) * clamp(floor(q.w * 40. + .5), 5., 26.);
  float e = clamp(log2(.36 / max(fwidth(a), 1e-4)), 0., 2.);
  float k = exp2(floor(e));
  return mix(umaRisca(q, a * k), umaRisca(q, a * k * 2.), smoothstep(0., 1., fract(e)));
}
`;

  /** GLSL (ES 3.00): the fine skin's own light on a page's triangle. folha: cavalo-relevo.png, as it is (no flip, no colour space), with mipmaps; n, t: the way out and the way the coat runs there, as veste leaves them (between the points of a triangle they need not be whole). Returns the way out with its bones and veins, and how much of the sky the place sees (what light comes from all round is worth that much there). */
  const RELEVO = `
vec4 relevoDaPele(sampler2D folha, vec2 uv, vec3 n, vec3 t) {
  vec3 m = texture(folha, uv).xyz; vec2 d = (m.xy * 255. - 128.) / 127.;
  n = normalize(n); t -= n * dot(n, t); t /= max(length(t), 1e-4);
  return vec4(normalize(n * sqrt(max(1. - dot(d, d), .04)) + t * d.x + cross(n, t) * d.y), m.z);
}
`;

  return { abre, veste, FIO, RELEVO };
});
if (typeof require === 'function' && require.main === module) {
  const fs = require('fs'), path = require('path'), P = require('./passo.js'), S = module.exports, [pasta, quadros, saida] = process.argv.slice(2), le = a => { const b = fs.readFileSync(a); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); };
  const m = S.abre(JSON.parse(fs.readFileSync(path.join(pasta, 'cavalo-pagina.json'))), le(path.join(pasta, 'cavalo-pagina.bin'))), j = JSON.parse(fs.readFileSync(quadros + '.json')), B = new Float32Array(le(quadros)), V = new Float32Array(3 * m.n), N = new Float32Array(3 * m.n), T = new Float32Array(3 * m.n), sai = []; let gasto = 0;
  for (let i = 0; i < j.n; i++) { const o = i * j.W, a = o + j.N * 12 + 2 + 18, s = { R: B.subarray(o, o + j.N * 9), t: B.subarray(o + j.N * 9, o + j.N * 12), ajuste: B.subarray(a, a + j.ajustes.length) }; const t0 = process.hrtime.bigint(); S.veste(m, s, P.PAI, V, N, T); gasto = Number(process.hrtime.bigint() - t0) / 1e6; sai.push(Buffer.from(V.buffer.slice(0))); }
  fs.writeFileSync(saida, Buffer.concat(sai)); console.log(m.n + ' points, ' + m.f.length / 3 + ' triangles; dressed in ' + gasto.toFixed(2) + ' ms');
}
