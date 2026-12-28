'use strict';
// ============================================================
//  Chapeu3D: how a hat sits on a head with hair (L-2836). Every
//  hat was modelled on a bald head and every hair without a hat;
//  drawn together, the crown went under the hair and the tight
//  curls came out through a helmet. Here, once for each pair —
//  the first time somebody wears it, never every frame —:
//   · an open hat (the crown, the laurel, the band of feathers)
//     gets a ring of its own for each hair: a clean oval laid on
//     the hair's own outline, its height, its thickness and its
//     points or leaves the size they were made;
//   · each point of the hair gets how much each hat presses it
//     (one number a hat), toward the middle of the head: under a
//     closed hat it stays inside, under a ring it makes room for
//     it, and past the rim it swells out again: from four
//     centimetres down it is as it was, a braid keeps its length;
//   · under the nemes there is no hair at all.
//  Pure: only arrays of numbers in and out — js/body3d.js asks,
//  keeps and draws. Nothing of the world is read or written.
// ============================================================
(function (G) {
  const H = G.Chapeu3D = {};
  // How each hat sits — whoever adds a hat to the people's outfits (js/look3d.js) says it here (rule 880). vaga: its place among the
  // numbers of each hair's point; fecha: a closed one, nothing comes through it; junta: the hair that falls is gathered inside it, by the
  // neck; raspa: worn on a shaven head; solto: what of it hangs loose under this height — a knot, its ribbons — presses no hair; anel: a
  // ring — as it was modelled (r its radius, y and z its middle, inc how far it leaned to the front, e and a half its thickness and its
  // height; fio its half where only a thin twig shows) and where it lies now (frente, tras: its height over the brow and behind); joias:
  // what stands on it and keeps its size
  H.ASSENTO = {
    chapeu: { vaga: 0, fecha: 1 }, gorro: { vaga: 1, fecha: 1 }, capuz: { vaga: 2, fecha: 1, junta: 1 }, lenco: { vaga: 3, fecha: 1, solto: 1.7 }, elmo: { vaga: 4, fecha: 1 }, galea: { vaga: 5, fecha: 1 },
    coroa: { vaga: 6, anel: { r: 0.094, y: 1.7621, z: -0.0208, inc: 0, e: 0.009, a: 0.0144, frente: 1.776, tras: 1.776 }, joias: 'pontas' },
    louro: { vaga: 7, anel: { r: 0.1, y: 1.7581, z: -0.0248, inc: 0.22, e: 0.0055, a: 0.0055, fio: 0.004, frente: 1.774, tras: 1.784 }, joias: 'folhas' },
    penacho: { vaga: 8, anel: { r: 0.1, y: 1.7531, z: -0.0228, inc: 0.18, e: 0.011, a: 0.0154, frente: 1.774, tras: 1.786 }, joias: 'penas' },
    nemes: { raspa: 1 },
  };
  H.VAGAS = 12;
  const C0 = H.MEIO = [0, 1.69, -0.012]; // (the middle of the head: the hair is pressed toward it)
  const FUNDO = H.FUNDO = 0.26; // (a press is kept in a byte b: (b / 255)² of so many metres — a third of a millimetre a step where it is small, and the long hair whole inside a hood)
  const TAU = Math.PI * 2, clamp = (x, a, b) => (x < a ? a : x > b ? b : x), suave = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

  // ------------------------------ the outline of a head, by angle and height ------------------------------
  const NF = 48, NY = 34, Y0 = 1.7, DY = 0.004, Z0 = -0.018;
  // (the farthest the mesh goes from the head's axis at each angle and each height; -1 where it is not there)
  function contorno(m, zona) {
    const P = m.pos, I = m.idx, R = new Float32Array(NF * NY).fill(-1), D = TAU / NF, q = [0, 0, 0, 0];
    for (let t = 0; t < I.length; t += 3) {
      if (zona !== undefined && m.zone[I[t]] !== zona) continue; const v = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3], ys = v.map(i => P[i + 1]);
      const k0 = Math.max(0, Math.ceil((Math.min(...ys) - Y0) / DY)), k1 = Math.min(NY - 1, Math.floor((Math.max(...ys) - Y0) / DY));
      for (let k = k0; k <= k1; k++) {
        const y = Y0 + k * DY; let n = 0;
        for (let e = 0; e < 3 && n < 4; e++) { const a = v[e], b = v[(e + 1) % 3], p = P[a + 1], r = P[b + 1]; if ((p < y) === (r < y)) continue; const f = (y - p) / (r - p); q[n++] = P[a] + (P[b] - P[a]) * f; q[n++] = P[a + 2] + (P[b + 2] - P[a + 2]) * f - Z0; }
        if (n < 4) continue; let g0 = Math.atan2(q[0], q[1]), g1 = Math.atan2(q[2], q[3]); if (g1 - g0 > Math.PI) g1 -= TAU; else if (g0 - g1 > Math.PI) g0 -= TAU;
        const dx = q[2] - q[0], dz = q[3] - q[1];
        for (let j = Math.ceil(Math.min(g0, g1) / D); j <= Math.floor(Math.max(g0, g1) / D); j++) { const s = Math.sin(j * D), c = Math.cos(j * D), den = s * dz - c * dx; if (Math.abs(den) < 1e-12) continue; const r = (q[0] * dz - q[1] * dx) / den, o = (((j % NF) + NF) % NF) * NY + k; if (r > R[o]) R[o] = r; }
      }
    }
    return R;
  }
  const no = (R, j, y) => { const k = clamp((y - Y0) / DY, 0, NY - 1.001), f = Math.floor(k), a = R[j * NY + f], b = R[j * NY + f + 1]; return a < 0 || b < 0 ? -1 : a + (b - a) * (k - f); };

  // ------------------------------ the oval of a ring ------------------------------
  const cosenos = (a, p) => { let s = 0; for (let k = 0; k < a.length; k++) s += a[k] * Math.cos(k * p); return s; };
  // (the smoothest oval — a few cosines of the angle — nearest to t, each angle by its weight w)
  function oval(t, w, n) {
    const A = [], b = []; for (let r = 0; r < n; r++) { A.push(new Float64Array(n)); b.push(0); }
    for (let j = 0; j < t.length; j++) { const p = j * TAU / NF; for (let r = 0; r < n; r++) { const c = Math.cos(r * p); b[r] += w[j] * t[j] * c; for (let k = 0; k < n; k++) A[r][k] += w[j] * c * Math.cos(k * p); } }
    for (let i = 0; i < n; i++) { if (i) A[i][i] += 0.02 * i * i; }
    for (let i = 0; i < n; i++) for (let r = 0; r < n; r++) { if (r === i) continue; const f = A[r][i] / A[i][i]; for (let k = i; k < n; k++) A[r][k] -= f * A[i][k]; b[r] -= f * b[i]; }
    return b.map((x, i) => x / A[i][i]);
  }
  // where a ring lies on this hair (none: on the bare head): C its line, by the angle from the front, m how far it leans in with the head under it.
  // It is laid a little into the hair (PRESSO), never into the skin, and over a bare brow next to thick hair it stays by the brow
  const PRESSO = 0.005, RENTE = [0.0025, 0.0015]; // (and how far off the skin it stays, near and a few steps off)
  H.anel = function (kind, pele, cabelo, lv) {
    const g = H.ASSENTO[kind].anel, h = g.a * 0.87, VS = [-h, -h / 2, 0, h / 2, h], N2 = NF / 2, K = contorno(pele, 0), Q = cabelo ? contorno(cabelo) : null; const S = [], F = [], ys = p => g.frente + (g.tras - g.frente) * (1 - Math.cos(p)) / 2;
    for (let j = 0; j <= N2; j++) { const yc = ys(j * TAU / NF), o = (NF - j) % NF; const s = VS.map(v => Math.max(no(K, j, yc + v), no(K, o, yc + v))); S.push(s);
      F.push(VS.map((v, i) => { if (!Q) return -1; const r = (Math.max(no(Q, j, yc + v), s[i]) + Math.max(no(Q, o, yc + v), s[i])) / 2; return r - s[i] < 0.0015 ? -1 : r; })); } // (both sides as one: a ring is not lopsided)
    const m = oval(S.map((s, j) => { const c = s.map((r, i) => Math.max(r, F[j][i])); return clamp((s[0] - s[4] + c[0] - c[4]) / (4 * h), 0.12, 0.7); }), S.map(() => 1), 3), inc = j => cosenos(m, j * TAU / NF);
    const Sk = S.map((s, j) => Math.max(...s.map((r, i) => r + inc(j) * VS[i]))), Fk = F.map((f, j) => { let s = 0, n = 0; f.forEach((r, i) => { if (r > 0) { s += r + inc(j) * VS[i]; n++; } }); return n > 2 ? s / n : -1; });
    const rente = RENTE[lv | 0], quer = j => (Fk[j] > 0 ? Math.max(Sk[j] + rente + 0.002, Fk[j] - PRESSO) : Sk[j] + rente + 0.002), t = Sk.map((s, j) => quer(j)), w = t.map(() => 1); let C = null;
    for (let it = 0; it < 40; it++) { C = oval(t, w, 4);
      for (let j = 0; j <= N2; j++) { const c = cosenos(C, j * TAU / NF), alto = Fk[j] > 0 ? Fk[j] - 0.001 : Sk[j] + rente + 0.0038; let W = Fk[j] > 0 ? 0.5 : 2, T = quer(j);
        if (c > alto) { W = j * TAU / NF < 1.85 ? 30 : 8; T = alto; } if (c < Sk[j] + rente) { W = 100; T = Sk[j] + rente + 0.0005; } w[j] = (w[j] + W) / 2; t[j] = (t[j] + T) / 2; } }
    return { kind, C, m, y: ys, K: Sk, F: Fk, leito: g.fio ? -0.2 * g.fio : 0.35 * g.e }; // (leito: how deep under the ring's line the hair lies; a twig is hardly pressed in)
  };
  // (the frame of the ring at an angle: a point of its line, outward across it, along it, and how it leans)
  function posto(R, p) { const c = cosenos(R.C, p); let d = 0; for (let k = 1; k < R.C.length; k++) d -= k * R.C[k] * Math.sin(k * p); const s = Math.sin(p), z = Math.cos(p), l = Math.hypot(c, d), tx = (d * s + c * z) / l, tz = (d * z - c * s) / l;
    return { x: c * s, y: R.y(p), z: Z0 + c * z, tx, tz, nx: -tz, nz: tx, a: Math.atan(cosenos(R.m, p)) }; }

  // ------------------------------ an open hat laid on its ring ------------------------------
  // each point goes with the place of the ring it stood on: across, up and along it as it was — a leaf, a feather, a point of the crown whole, turned and carried, never stretched;
  // only the ring between them is longer or shorter. The rings themselves were thinned to a bent wire of a few points — a crown on a bald head showed the steps and the splinters of its
  // rim — and each is drawn again round, by its own measures; so are the five points of the crown, plain cones, that grow out of it
  // (a point: how high, and half how wide along the ring and across it — as it was modelled, and its foot inside the band)
  const PONTA = [[0.001, 0.015, 0.0065], [0.0135, 0.0148, 0.0086], [0.0185, 0.0108, 0.0078], [0.032, 0.0065, 0.0052], [0.0435, 0.003, 0.0028], [0.0468, 0.0016, 0.0015]], BICO = 0.0482;
  H.poe = function (kind, m, R, lv) {
    const A = H.ASSENTO[kind], g = A.anel, P = m.pos, n = P.length / 3; const L = [];
    const local = (x, y, z) => { const p = Math.atan2(x, z - g.z); return [p, Math.hypot(x, z - g.z) - g.r, y - g.y + g.r * Math.sin(g.inc) * Math.cos(p)]; };
    for (let i = 0; i < n; i++) L.push(local(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]));
    const perto = (a, b) => { let d = b - a; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
    const banda = q => Math.abs(q[2]) < g.a * 1.25 && Math.abs(q[1]) < g.e * 1.6, pontas = A.joias === 'pontas', comPenas = A.joias === 'penas';
    // (the places that keep their size: the five points, the leaves in pairs above and below the ring, the nine feathers)
    const casa = q => { // → [the angle it goes with, how much of it goes with that and not with its own]
      if (pontas) return q.length > 5 ? [q[6], 1] : [q[0], 0];
      if (A.joias === 'folhas') { let b = 0, bd = 9; for (let k = 0; k < 22; k++) { const a = k / 22 * TAU; if (Math.abs(Math.sin(a / 2)) < 0.17 || (k % 2 ? 1 : -1) * q[2] < -0.002) continue; const c = a + 0.16 * Math.sign(Math.sin(a) || 1), d = Math.abs(perto(c, q[0])); if (d < bd) { bd = d; b = c; } } return [b, suave(0.0055, 0.0085, Math.hypot(q[1], q[2]))]; } // (a leaf goes with the place it grows from)
      return [q[0], 0]; };
    let T = []; if (!pontas) for (let t = 0; t < m.idx.length; t += 3) T.push([m.idx[t], m.idx[t + 1], m.idx[t + 2], m.zone[m.idx[t + 2]]]);
    const de = Array.from({ length: n }, (_, i) => i), e = g.fio || g.e, a = g.fio || g.a, NT = lv ? 24 : pontas ? 48 : comPenas ? 40 : 32, NS = lv ? 6 : 8, noAro = A.joias !== 'folhas' ? q => Math.abs(q[2]) < g.a * 1.25 : q => Math.hypot(q[1], q[2]) < g.a * 1.3;
    if (!pontas) T = T.filter(t => { const k = noAro(L[t[0]]) + noAro(L[t[1]]) + noAro(L[t[2]]), l = Math.max(Math.abs(perto(L[t[0]][0], L[t[1]][0])), Math.abs(perto(L[t[1]][0], L[t[2]][0])), Math.abs(perto(L[t[2]][0], L[t[0]][0]))); return k < 3 && !(!comPenas && l > 0.35 && (k === 2 || t.slice(0, 3).every(i => Math.hypot(L[i][1], L[i][2]) < 0.009))); }); // (longer than a leaf: of the wire)
    if (comPenas) { for (const t of T) t[3] = 18; for (const q of L) if (noAro(q)) { q[1] = clamp(q[1], -0.4 * g.e, 0.4 * g.e); q[2] = clamp(q[2], -0.4 * g.a, 0.4 * g.a); } } // (the feet of the feathers, inside the band)
    if (A.joias === 'folhas') for (const q of L) if (noAro(q)) { const k = Math.min(1, 0.35 * e / (Math.hypot(q[1], q[2]) || 1)); q[1] *= k; q[2] *= k; } // (and those of the leaves, inside the twig)
    // (which point of the modelled one a place of the drawn one takes its bones and its shade from: the nearest round the ring)
    const viz = (p, f) => { let b = 0, bd = 9; for (let k = 0; k < n; k++) { const d = Math.abs(perto(L[k][0], p)); if (f(k) && d < bd) { bd = d; b = k; } } return b; };
    { const n0 = L.length; for (let i = 0; i < NT; i++) { const b = viz(i * TAU / NT, comPenas ? k => m.zone[k] === 13 : k => noAro(L[k])); for (let j = 0; j < NS; j++) {
      const f = (j + (NS > 6 ? 0.5 : 0)) * TAU / NS, i2 = (i + 1) % NT, j2 = (j + 1) % NS, v = (x, y) => n0 + x * NS + y, z = m.zone[b];
      L.push([i * TAU / NT, Math.cos(f) * e, Math.sin(f) * a, Math.cos(f) * a, Math.sin(f) * e]); de.push(b); T.push([v(i, j), v(i2, j), v(i2, j2), z], [v(i, j), v(i2, j2), v(i, j2), z]); } } }
    if (pontas) for (let k = 0; k < 5; k++) { const p = k * TAU / 5, n0 = L.length, S = lv ? 6 : 10, V = lv ? PONTA.filter((_, i) => i !== 2) : PONTA, b = viz(p, i => L[i][2] > 0.03), z = m.zone[b], v = (x, y) => n0 + x * S + y % S;
      V.forEach(([y, l, r], i) => { const [y2, l2] = V[Math.min(i + 1, V.length - 1)], [y1, l1] = V[Math.max(i - 1, 0)], sobe = i ? (l1 - l2) / (y2 - y1) : 0; for (let j = 0; j < S; j++) { const f = j * TAU / S, c = Math.cos(f), t = Math.sin(f); L.push([p + t * l / (g.r + c * r), c * r, y, c * l, Math.max(0, sobe) * l, t * r, p]); de.push(b); } });
      L.push([p, 0, BICO, 0, 1, 0, p]); de.push(b); const C = n0 + V.length * S; for (let i = 0; i < V.length; i++) for (let j = 0; j < S; j++) { if (i === V.length - 1) T.push([v(i, j), v(i, j + 1), C, z]); else T.push([v(i, j), v(i, j + 1), v(i + 1, j + 1), z], [v(i, j), v(i + 1, j + 1), v(i + 1, j), z]); } }
    // (each leaf lies on the hair by its inner edge: neither in the air before it nor in it)
    if (A.joias === 'folhas') { const F = new Map(), K = L.map(casa); K.forEach(([b, k], i) => { if (k > 0.5) F.set(b, Math.min(F.has(b) ? F.get(b) : 9, L[i][1])); }); L.forEach((q, i) => { const [b, k] = K[i]; if (F.has(b)) q[1] -= clamp(F.get(b) + 0.0005, -0.015, 0.015) * k; }); }
    const N = L.length, pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), joia = new Uint8Array(N * 2), onde = new Float32Array(N), leva = (q, p0, o) => { // (one point by the place p0: along the ring from it as far as it was)
      const s = posto(R, p0), t = perto(p0, q[0]) * (g.r + q[1]), a0 = s.a, v = q[2]; let r = 0, y = 0; const topo = g.a * 0.9;
      // (what stands on the band rises straighter than the band leans)
      const b = clamp(v, -9, topo); r = -Math.sin(a0) * b; y = Math.cos(a0) * b; let a = a0; if (v > topo) { a = a0 * (A.joias === 'folhas' ? 0.6 : 0.45); const am = (a + a0) / 2, c = Math.min(v - topo, 0.008), d = v - topo - c; r -= Math.sin(am) * c + Math.sin(a) * d; y += Math.cos(am) * c + Math.cos(a) * d; }
      const f = r + Math.cos(a) * q[1]; o[0] = s.x + s.nx * f + s.tx * t; o[1] = s.y + y + Math.sin(a) * q[1]; o[2] = s.z + s.nz * f + s.tz * t; o[3] = a; o[4] = s; return o; };
    const o1 = [], o2 = [], penas = []; if (A.joias === 'penas') for (let k = 0; k < 9; k++) { const a = (k / 8 - 0.5) * 2.5, p = Math.PI - a, s = posto(R, p), y = g.y - g.r * Math.sin(g.inc) * Math.cos(p); const d = [Math.sin(a), 1, -Math.cos(a) * 0.75 - 0.45], l = Math.hypot(...d);
      penas.push({ p, b: [Math.sin(p) * g.r, y, g.z + Math.cos(p) * g.r], d: d.map(x => x / l), v: [s.x - Math.sin(p) * g.r, s.y - y, s.z - g.z - Math.cos(p) * g.r] }); }
    for (let i = 0; i < N; i++) {
      const q = L[i], s0 = m.nor, j = de[i] * 3, c = Math.cos(q[0]), s = Math.sin(q[0]); let nx = s0[j], ny = s0[j + 1], nz = s0[j + 2]; if (q.length > 3) { const t = q[5] || 0; nx = q[3] * s + t * c; ny = q[4]; nz = q[3] * c - t * s; } const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      if (penas.length && !banda(q)) { // (a feather goes whole with its foot; between two of them, by how near each is)
        const x = P[j], y = P[j + 1], z = P[j + 2]; let W = 0, wm = 0; const v = [0, 0, 0]; for (const f of penas) { const e = [x - f.b[0], y - f.b[1], z - f.b[2]], h = Math.max(0, e[0] * f.d[0] + e[1] * f.d[1] + e[2] * f.d[2]), d2 = (e[0] - h * f.d[0]) ** 2 + (e[1] - h * f.d[1]) ** 2 + (e[2] - h * f.d[2]) ** 2, w = 1 / (d2 + 1e-5) ** 2; W += w; if (w > wm) { wm = w; onde[i] = f.p; } for (let a = 0; a < 3; a++) v[a] += w * f.v[a]; }
        pos[i * 3] = x + v[0] / W; pos[i * 3 + 1] = y + v[1] / W; pos[i * 3 + 2] = z + v[2] / W; nor[i * 3] = nx; nor[i * 3 + 1] = ny; nor[i * 3 + 2] = nz; joia[i] = 1; continue; }
      const [p, k] = casa(q); onde[i] = k > 0.5 ? p : q[0]; leva(q, q[0], o1); if (k > 0) { leva(q, p, o2); for (let a = 0; a < 3; a++) o1[a] += (o2[a] - o1[a]) * k; if (k > 0.5) { o1[3] = o2[3]; o1[4] = o2[4]; joia[i] = 1; } }
      pos[i * 3] = o1[0]; pos[i * 3 + 1] = o1[1]; pos[i * 3 + 2] = o1[2];
      const u = nx * s + nz * c, t = nx * c - nz * s, S = o1[4], f = Math.cos(o1[3]) * u - Math.sin(o1[3]) * ny; nor[i * 3] = S.nx * f + S.tx * t; nor[i * 3 + 1] = Math.sin(o1[3]) * u + Math.cos(o1[3]) * ny; nor[i * 3 + 2] = S.nz * f + S.tz * t;
    }
    // (the colour of a triangle is its last corner's: where the band meets the feathers a corner is of both)
    const zone = new Uint8Array(N * 2), dupla = new Map(), idx = [], src = de.slice(); for (let i = 0; i < N; i++) zone[i] = m.zone[de[i]];
    for (const [a, b, c, z] of T) { if (zone[c] === z) { idx.push(a, b, c); continue; } if (zone[a] === z) { idx.push(b, c, a); continue; } if (zone[b] === z) { idx.push(c, a, b); continue; } let d = dupla.get(c); if (d === undefined) { dupla.set(c, d = src.length); src.push(de[c]); zone[d] = z; } idx.push(a, b, d); }
    const M = src.length, P2 = new Float32Array(M * 3), N2 = new Float32Array(M * 3); P2.set(pos); N2.set(nor); for (const [a, b] of dupla) for (let k = 0; k < 3; k++) { P2[b * 3 + k] = pos[a * 3 + k]; N2[b * 3 + k] = nor[a * 3 + k]; joia[b] = joia[a]; }
    // (the place of the ring each one moves with, when a face has another skull: a point of the crown, a leaf, a feather move whole)
    const sob = new Int32Array(M); for (let i = 0; i < N; i++) sob[i] = Math.round((onde[i] / TAU + 2) * AROS) % AROS; for (const [a, b] of dupla) sob[b] = sob[a];
    return { pos: P2, nor: N2, zone: zone.slice(0, M), joia: joia.slice(0, M), leito: (g.fio || g.e) + R.leito, idx: new Uint16Array(idx), de: Int32Array.from(src), sob, n: M };
  };

  // the places round the head a ring moves with, when a face has another skull (js/body3d.js, shapes): where each is, and what they all do together — the movements d, three numbers a
  // place, made the nearest that keep the ring level and oval: raised or leaned whole, longer or wider
  const AROS = H.AROS = 240;
  H.aoRedor = j => { const p = j / AROS * TAU; return [0.1 * Math.sin(p), 1.777, Z0 + 0.1 * Math.cos(p)]; };
  H.firme = d => { for (let c = 0; c < 3; c++) { const o = new Float64Array(AROS); for (let k = 0; k < (c === 1 ? 3 : 5); k++) { const b = j => { const p = ((k + 1) >> 1) * j / AROS * TAU; return k % 2 ? Math.cos(p) : k ? Math.sin(p) : Math.SQRT1_2; }; let q = 0; for (let j = 0; j < AROS; j++) q += d[j * 3 + c] * b(j) * 2 / AROS; for (let j = 0; j < AROS; j++) o[j] += q * b(j); } for (let j = 0; j < AROS; j++) d[j * 3 + c] = o[j]; } return d; };

  // the gold on the brow of the nemes was modelled in the air, seven millimetres before the cloth: it goes back, whole, until its foot is on the band (m.pos itself is moved)
  H.pousa = function (m) {
    const P = m.pos, I = m.idx, Z = m.zone, ouro = [], frente = y => { let b = -1; for (let t = 0; t < I.length; t += 3) { if (Z[I[t]] === 13) continue; const v = [0, 1, 2].map(k => I[t + k] * 3), c = []; for (let e = 0; e < 3; e++) { const p = v[e], q = v[(e + 1) % 3]; if ((P[p] < 0) === (P[q] < 0)) continue; const f = P[p] / (P[p] - P[q]); c.push(P[p + 1] + (P[q + 1] - P[p + 1]) * f, P[p + 2] + (P[q + 2] - P[p + 2]) * f); }
      if (c.length === 4 && (c[0] < y) !== (c[2] < y)) b = Math.max(b, c[1] + (c[3] - c[1]) * (y - c[0]) / (c[2] - c[0])); } return b; }; // (the cloth in the middle of the brow, height by height)
    let pe = 9; for (let i = 0; i < Z.length; i++) if (Z[i] === 13) { ouro.push(i); pe = Math.min(pe, P[i * 3 + 1]); } let ar = 9;
    for (const i of ouro) if (P[i * 3 + 1] < pe + 0.02) { const y = P[i * 3 + 1], f = Math.max(frente(y), frente(y + 0.007), frente(y + 0.014)); if (f > 0) ar = Math.min(ar, P[i * 3 + 2] - f); } if (ar > -0.001 && ar < 0.05) for (const i of ouro) P[i * 3 + 2] -= ar + 0.005; };

  // ------------------------------ the room a hat leaves for the hair ------------------------------
  // from the middle of the head, in every direction (two degrees and a half a cell), how far the hair may go: to a little under the hat where there is hat, and past its rim
  // out again as fast as it goes along
  const NA = 144, NB = 72, FOLGA = 0.0032, ORELHA = 0.008, SOLTA = 1.25, ABRE = 0.036;
  // (and by ABRE from the rim the hair is as it was, how far off the head soever it hangs: the room by the angle alone cut the braids short on the chest, L-2836)
  const abre = d => { const t = d / ABRE; return t >= 1 ? 0.6 : Math.min(0.6, 0.02 * (t / (1 - t)) ** 2); };
  H.sala = function (m, pele, junta, solto) { // → r the room, a how far each direction is from the hat, in radians (0: under it)
    const S = new Float32Array(NA * NB).fill(9), V = new Float32Array(NA * NB).fill(9), aberto = !!m.joia, folga = aberto ? 0.0004 : FOLGA, E = new Float32Array(NA * NB), O = new Float32Array(NA * NB), L = new Float32Array(NA * NB);
    raios(m, m.joia, (o, r, canto, no, anel) => { r -= anel ? m.leito * no : folga; const T = canto || (!aberto && no < 0.35) ? V : S; if (T[o] >= 9 || (junta ? r < T[o] : r > T[o])) T[o] = r; }, solto); // (its outer side: the farthest — but of a hood, whose neck has its collar outside it, the nearest)
    for (let i = 0; i < S.length; i++) { if (S[i] >= 9) S[i] = V[i]; if (junta) S[i] = Math.min(S[i], 0.09 + 0.12 * suave(-0.45, -0.05, ((i % NB + 0.5) / NB - 0.5) * Math.PI)); }
    // (the ears of some faces open the hair over them more than the hat: a wider room there — but not under the skin, while the hat itself is over it)
    if (!aberto && !junta) for (let i = 0; i < S.length; i++) if (S[i] < 9) S[i] -= O[i] = ORELHA * suave(0.55, 0.25, Math.hypot(Math.abs((((i / NB) | 0) + 0.5) / NA * TAU - Math.PI) - Math.PI + 1.33, ((i % NB + 0.5) / NB - 0.5) * Math.PI - 0.2));
    // (the least of the cells about it, for between two of them the room is even: under the rim and a cell past it. But a hat that lies tight on the head still leaves the
    // hair over the skin)
    for (let a = 0; a < NA; a++) for (let b = 0; b < NB; b++) { const o = a * NB + b; let e = 9; for (let i = -1; i < 2; i++) { const c = ((a + i + NA) % NA) * NB + b; e = Math.min(e, S[c], b ? S[c - 1] : 9, b < NB - 1 ? S[c + 1] : 9); } E[o] = junta ? e : aberto && S[o] < 9 ? S[o] : Math.max(e, Math.min(S[o] + O[o] * 0.6 + folga - 0.0008, pele[o] + 0.0024)); L[o] = S[o] < 9 ? 0 : 9; }
    // (past the rim the room opens out again; under the hat it may only leap as a brim does: what stands on a helmet, as its crest, makes no room)
    for (let volta = 0; volta < 6; volta++) { const s = volta % 2 ? -1 : 1; let muda = 0;
      for (let j = 0; j < NB; j++) { const b = s > 0 ? j : NB - 1 - j, dv = Math.PI / NB * 0.11, dh = TAU / NA * Math.cos(((b + 0.5) / NB - 0.5) * Math.PI) * 0.11, dd = Math.hypot(dh, dv), ah = dh / 0.11, av = dv / 0.11, ad = dd / 0.11, c0 = b - s, tem = c0 >= 0 && c0 < NB;
        for (let i = 0; i < NA + 8; i++) { const a = ((s > 0 ? i : -i) + NA) % NA, o = a * NB + b, x = ((a - s + NA) % NA) * NB, y = ((a + s + NA) % NA) * NB, f = aberto || (S[o] < 9 && b > NB * 0.7) ? SOLTA : S[o] < 9 ? 4 : 2;
          let e = E[x + b] + dh * f; if (tem) e = Math.min(e, E[a * NB + c0] + dv * f, E[x + c0] + dd * f, E[y + c0] + dd * f); if (e < E[o]) { if (E[o] - e > 5e-4) muda++; E[o] = e; }
          e = L[x + b] + ah; if (tem) e = Math.min(e, L[a * NB + c0] + av, L[x + c0] + ad, L[y + c0] + ad); if (e < L[o]) { if (L[o] - e > 5e-3) muda++; L[o] = e; } } }
      if (!muda && volta) break; }
    for (let i = 0; i < S.length; i++) if (L[i] > 0) { E[i] += abre(L[i] * clamp(E[i], 0.11, 0.2)); if (!aberto) E[i] = Math.max(E[i], pele[i] + 0.0025); }
    return { r: E, a: L };
  };
  // (every cell whose ray leaves m by its outer side, and how far)
  function raios(m, joia, f, solto) {
    const P = m.pos, I = m.idx, V = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], g = [0, 0, 0], e = [0, 0, 0];
    for (let t = 0; t < I.length; t += 3) { if (solto && P[I[t] * 3 + 1] < solto) continue;
      const [A, B, C] = V, anel = !!joia && !joia[I[t]] && !joia[I[t + 1]] && !joia[I[t + 2]]; // (of an open hat, the ring itself)
      for (let k = 0; k < 3; k++) { const i = I[t + k] * 3, q = V[k]; for (let c = 0; c < 3; c++) q[c] = P[i + c] - C0[c]; g[k] = Math.atan2(q[0], q[2]); e[k] = Math.atan2(q[1], Math.hypot(q[0], q[2])); if (k && g[k] - g[0] > Math.PI) g[k] -= TAU; if (k && g[0] - g[k] > Math.PI) g[k] += TAU; }
      const ux = B[0] - A[0], uy = B[1] - A[1], uz = B[2] - A[2], vx = C[0] - A[0], vy = C[1] - A[1], vz = C[2] - A[2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, D = nx * A[0] + ny * A[1] + nz * A[2];
      // (its corners: the tip of a point, the end of a ribbon are thinner than a cell)
      if (m.nor && !anel) for (let k = 0; k < 3; k++) { const i = I[t + k] * 3, q = V[k], r = Math.hypot(...q); if ((joia && !joia[I[t + k]]) || m.nor[i] * q[0] + m.nor[i + 1] * q[1] + m.nor[i + 2] * q[2] < (joia ? 0.1 : 0.35) * r * Math.hypot(m.nor[i], m.nor[i + 1], m.nor[i + 2])) continue; const a = Math.floor(g[k] / TAU * NA - 0.5), b = Math.floor((e[k] / Math.PI + 0.5) * NB - 0.5); for (let j = 0; j < 4; j++) { const y = b + (j >> 1); if (y >= 0 && y < NB) f((((a + (j & 1)) % NA + NA) % NA) * NB + y, r, true); } }
      if (D <= 0 || (joia && nx * (A[0] + B[0] + C[0]) + nz * (A[2] + B[2] + C[2]) <= 0)) continue; // (the inside of a ring lies in the hair)
      let a0 = Math.min(...g), a1 = Math.max(...g), b0 = Math.min(...e), b1 = Math.max(...e); const c = Math.cos(Math.min(1.5, (a1 - a0) / 2)); if (b1 > 0) b1 = Math.atan(Math.tan(b1) / c); if (b0 < 0) b0 = Math.atan(Math.tan(b0) / c); // (seen from the middle an edge bends to the top)
      if (a1 - a0 > 2.4) { a0 = 0; a1 = TAU - 1e-6; if (b1 > 0) b1 = 1.57; else b0 = -1.57; }
      for (let b = Math.max(0, Math.ceil((b0 / Math.PI + 0.5) * NB - 0.5)); b <= Math.min(NB - 1, Math.floor((b1 / Math.PI + 0.5) * NB - 0.5)); b++) for (let a = Math.ceil(a0 / TAU * NA - 0.5); a <= Math.floor(a1 / TAU * NA - 0.5); a++) {
        const d = direcao(a, b), q = nx * d[0] + ny * d[1] + nz * d[2]; if (q < 1e-14) continue; const r = D / q, x = d[0] * r - A[0], y = d[1] * r - A[1], z = d[2] * r - A[2], N = nx * nx + ny * ny + nz * nz;
        const u = ((y * vz - z * vy) * nx + (z * vx - x * vz) * ny + (x * vy - y * vx) * nz) / N, w = ((uy * z - uz * y) * nx + (uz * x - ux * z) * ny + (ux * y - uy * x) * nz) / N; if (u >= 0 && w >= 0 && u + w <= 1) f((((a % NA) + NA) % NA) * NB + b, r, false, q / Math.sqrt(N), anel); }
    }
  }
  const DIR = []; function direcao(a, b) { const k = ((a % NA) + NA) % NA; let d = DIR[k * NB + b]; if (!d) { const g = (k + 0.5) / NA * TAU, e = ((b + 0.5) / NB - 0.5) * Math.PI; d = DIR[k * NB + b] = [Math.sin(g) * Math.cos(e), Math.sin(e), Math.cos(g) * Math.cos(e)]; } return d; }
  function naSala(S, x, y, z) { const f = ((Math.atan2(x, z) / TAU + 1) % 1) * NA - 0.5, g = clamp((Math.atan2(y, Math.hypot(x, z)) / Math.PI + 0.5) * NB - 0.5, 0, NB - 1.001), a = Math.floor(f), b = Math.floor(g), u = f - a, w = g - b, a0 = ((a + NA) % NA) * NB + b, a1 = ((a + 1 + NA) % NA) * NB + b;
    return (S[a0] * (1 - w) + S[a0 + 1] * w) * (1 - u) + (S[a1] * (1 - w) + S[a1 + 1] * w) * u; }

  H.pele = function (m) { const S = new Float32Array(NA * NB); raios(m, null, (o, r, canto) => { if (!canto && r < 0.16) S[o] = Math.max(S[o], r); }); return S; }; // (the skin of the head, the same way)

  // (where on the head a point of a hair or of a hat sits: by its direction from the middle, a little over the skin; what falls past the jaw is where it is)
  H.naCabeca = S => { const o = []; return (x, y, z) => { const a = x - C0[0], b = y - C0[1], c = z - C0[2], l = Math.hypot(a, b, c) || 1, k = suave(-0.7, -0.2, Math.atan2(b, Math.hypot(a, c))), r = k > 0 ? naSala(S, a, b, c) : 0, f = r > 0.05 ? 1 + k * (Math.min(1, (r + 0.006) / l) - 1) : 1; o[0] = C0[0] + a * f; o[1] = C0[1] + b * f; o[2] = C0[2] + c * f; return o; }; };

  const AMOSTRA = [[1 / 3, 1 / 3, 1 / 3], [0.5, 0.5, 0], [0, 0.5, 0.5], [0.5, 0, 0.5], [0.8, 0.2, 0], [0.2, 0.8, 0], [0, 0.8, 0.2], [0, 0.2, 0.8], [0.2, 0, 0.8], [0.8, 0, 0.2], [0.6, 0.2, 0.2], [0.2, 0.6, 0.2], [0.2, 0.2, 0.6]];
  // how much each point of a hair is pressed by a hat: bytes (FUNDO). sala: the room above; pele: the skin, that the hair stays over under a ring and goes no deeper than a millimetre below under a
  // closed hat (a point sunk to the bone over the rim would drag the lock that comes out below it into the temple, and leave a hole of skin); R: the ring of an open hat, under which
  // the hair makes a bed as deep as half its thickness. A triangle is looked at in its middle and along its edges too: the hair of far away has few points, and a chord of
  // it would cross the band, or go into the brow
  H.aperta = function (m, sala, pele, R, lv) {
    const P = m.pos, I = m.idx, n = P.length / 3, s = new Float32Array(n), g = R ? H.ASSENTO[R.kind].anel : null, D = new Float32Array(n * 4), M = new Float32Array(n).fill(1);
    for (let i = 0; i < n; i++) { const x = P[i * 3] - C0[0], y = P[i * 3 + 1] - C0[1], z = P[i * 3 + 2] - C0[2], l = Math.hypot(x, y, z) || 1; D[i * 4] = x / l; D[i * 4 + 1] = y / l; D[i * 4 + 2] = z / l; D[i * 4 + 3] = l; if (sala) M[i] = 1 - suave(0.75 * ABRE, 1.05 * ABRE, naSala(sala.a, x, y, z) * l); } // (M: how free a point is to give way — a triangle that passes under the rim pulls in its corner there, never the one that hangs far below)
    const sobra = (x, y, z) => { // (how far past the room a place is, along its own ray)
      const l = Math.hypot(x, y, z); let e = sala ? l - naSala(sala.r, x, y, z) : -1;
      if (R) { const X = x + C0[0], Z = z + C0[2] - Z0, r = Math.hypot(X, Z), p = Math.atan2(X, Z), dy = y + C0[1] - R.y(p); if (Math.abs(dy) < 0.06) { const mm = cosenos(R.m, p), f = Math.max(0, Math.abs(dy) - g.a * Math.cos(Math.atan(mm)) - 0.004), k = r - (cosenos(R.C, p) - mm * dy - R.leito + SOLTA * f + abre(f)); if (k > 0) e = Math.max(e, k * l / Math.max(r + mm * y, 0.3 * l)); } }
      return e; };
    const FUNDURA = R ? 0.001 : -0.001, chao = (i, a) => { const l = D[i * 4 + 3]; return pele ? Math.max(0, Math.min(a, l - naSala(pele, D[i * 4], D[i * 4 + 1], D[i * 4 + 2]) - FUNDURA)) : a; };
    for (let i = 0; i < n; i++) { let a = 0; for (let k = 0; k < 3; k++) { const l = D[i * 4 + 3] - a; if (l < 0.04) break; const e = sobra(D[i * 4] * l, D[i * 4 + 1] * l, D[i * 4 + 2] * l); if (e <= 1e-5) break; a = Math.min(a + e, D[i * 4 + 3]); } s[i] = chao(i, a); }
    // (then the faces between the points, only those near the hat — the others stay as they are —, by two rules in turn: no face goes past the room, and where the hat does not cover it none goes
    // under the skin, or a bald patch opens beside it — the long faces of the hair of far away, a corner pressed under the crown, cut through the skull above it. Now and then the two ask
    // opposite things of the same corner; the last rounds let the first one go by CEDE: a ring a little deeper in the hair nobody sees, a patch of skin in dark hair anybody does)
    const TOL = [0.0003, R ? 0.0035 : 0.0015, 0.0035][lv], CEDE = [0.001, R ? 0.0045 : 0.0035, 0.007][lv], SOBRE = [0.0006, 0.0012, 0.002][lv], T = [], A = new Float32Array(n); for (let i = 0; i < n; i++) A[i] = sala ? naSala(sala.a, D[i * 4], D[i * 4 + 1], D[i * 4 + 2]) * D[i * 4 + 3] : 0;
    for (let t = 0; t < I.length; t += 3) { let L = 0, d = 9; for (let k = 0; k < 3; k++) { const i = I[t + k], j = I[t + (k + 1) % 3]; d = Math.min(d, A[i]); L = Math.max(L, Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2])); } if (d < ABRE + L * 0.7) T.push(t, L > 0.012 ? AMOSTRA.length : 4); }
    const VOLTAS = 3, V = new Int8Array(n).fill(-1); // (the round each point last moved in: a triangle none of whose points moved since it was looked at is as it was)
    for (let volta = 0; volta < VOLTAS + 4; volta++) { let mexeu = 0;
      for (let j = 0; j < T.length; j += 2) if (!volta || Math.max(V[I[T[j]]], V[I[T[j] + 1]], V[I[T[j] + 2]]) >= volta - 1) for (let h = 0; h < T[j + 1]; h++) { const w = AMOSTRA[h], t = T[j]; let x = 0, y = 0, z = 0, x0 = 0, y0 = 0, z0 = 0;
        for (let k = 0; k < 3; k++) { const i = I[t + k] * 4, l0 = w[k] * D[i + 3], l = l0 - w[k] * s[I[t + k]]; x += D[i] * l; y += D[i + 1] * l; z += D[i + 2] * l; x0 += D[i] * l0; y0 += D[i + 1] * l0; z0 += D[i + 2] * l0; }
        let d = sobra(x, y, z), sobe = false;
        if (d < (volta < VOLTAS ? TOL : CEDE)) { if (!pele) continue; const l = Math.hypot(x, y, z), c = naSala(pele, x, y, z) + SOBRE; if (l > c - 0.0002 || Math.hypot(x0, y0, z0) < c + 0.001 || (d > -0.0005 && (volta < VOLTAS || !lv) && naSala(sala.a, x, y, z) * l < 0.003)) continue; d = l - c; sobe = true; }
        let q = 0; for (let k = 0; k < 3; k++) q += w[k] * w[k] * (sobe ? (s[I[t + k]] > 0 ? 1 : 0) : M[I[t + k]]); if (q < 0.03) continue;
        for (let k = 0; k < 3; k++) { const i = I[t + k], a = Math.max(0, s[i] + d * w[k] / q * 0.8 * (sobe ? 1 : M[i])); if (Math.abs(a - s[i]) > 1e-6) { s[i] = a; V[i] = volta; mexeu++; } } }
      if (!mexeu) break; }
    const B = new Uint8Array(n); for (let i = 0; i < n; i++) B[i] = Math.min(255, Math.ceil(Math.sqrt(Math.max(0, chao(i, s[i]) - 1e-5) / FUNDO) * 255)); return B;
  };
  // (a point pressed, as the shader presses it)
  H.pressa = function (x, y, z, byte, o) { const a = x - C0[0], b = y - C0[1], c = z - C0[2], k = (byte / 255) ** 2 * FUNDO / (Math.hypot(a, b, c) || 1); o[0] = x - a * k; o[1] = y - b * k; o[2] = z - c * k; return o; };
})(window.G);
