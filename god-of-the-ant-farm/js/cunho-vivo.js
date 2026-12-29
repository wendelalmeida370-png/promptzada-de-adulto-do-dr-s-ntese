'use strict';
// ============================================================
//  CunhoVivo: the living coin — the money of each people as a
//  piece one could hold: struck relief with real height, metal
//  that shines where the fingers wore it and is dark in the
//  folds, and it turns. Only seen: it reads the world by pure
//  doors, writes nothing in it and draws nothing from its chance
//  (what varies from strike to strike is the hash of its key, and
//  a head of hair is the hash of whose it is).
//
//  Of the Romans and the Greeks, one face is who governs — the
//  nose, the brow, the years, the beard, the baldness of the
//  person who stands in the palace, and the hair as the 3D
//  combs it: G.Cunho.traco, G.Feicao, G.Look3D.HAIRWAYS —, and
//  the other WHAT THAT PEOPLE DID: a town taken, or taken back,
//  a battle won, a reign that begins, the great building of its
//  capital (its own form: G.Forma), its port, its grain, or the
//  tool it lives by. The others have their two sides: the ring
//  of copper and its marks, the cut silver and somebody else's
//  coin, the bean, the mantle, the coil beside its tablet. The
//  signs on the metal are invented marks, the same that
//  js/cunho.js strikes: the words are the page's.
//
//  THE DOORS (x: whatever G.Moeda takes — a people's number, a
//  person, a building, a civilization's name — or what it answered)
//    G.CunhoVivo.palco(x, { lugar, quem })  → the piece that turns, as HTML for a page, with the
//                             words of its two faces. lugar: a name for the place (it lies there as it
//                             was left, though the page is drawn again); quem: v => how who looks calls
//                             the one who governs. Its size is the css's: --d
//    G.CunhoVivo.gaveta(f)  → the same in a drawer that is opened, for the panel of a people in the god's view: its
//                             common money, and beside it the one of the great value
//    G.CunhoVivo.de(x)      → { chave, civ, forma, nome, lados: [front, back] }, each side { k, job, t, s }: the key
//                             that says all the strike depends on, the job of the workshop, the words
//    G.CunhoVivo.feito(f)   → what the people f puts on the other face: { feito, t, s, … }
//    G.CunhoVivo.figura(M, px), .imagem(M, px) → the small ones, 25 to 64 px: an address, a canvas — or null
//                             while it is struck. Nobody asks them but G.Moeda (fig, src, imagem), which
//                             answers with the drawing it has, and the page takes the relief as it is ready
//    G.CunhoVivo.prepara(x) → strikes the great faces before their page is opened
//    G.CunhoVivo.texturas(x, lado, n) → FOR THE 3D, not wired yet: the strike as two small textures —
//                             rel (the normal, and the height in alpha), cor (the colour, and the roughness in
//                             alpha) —, so that one day the coins of a treasury (moeda_disco, of the noble
//                             packs) carry the face of the king of that very people. Null while it is struck
//
//  HOW IT IS MADE
//    The workshop (OFICINA) is one closed function, with nothing of the page nor of the game in it: the
//    same words run in a worker, in the page in slices of 4 ms, and in Node. A job of plain numbers goes in;
//    a strike comes out: a height field sculpted with exact distances, and what each grain of it needs to be
//    lit again at every frame — which way it looks, how much sky its fold sees, how high the horizon stands
//    around it, its colour, its wear. The turning (vira) shows the relief itself from the side: the nose
//    hides the cheek, and the rim is seen. Of what is round all through, the ring and the bean, a nod shows both
//    sides at once: the near one is carried by the nod alone and then only turns (dobra, filaDobra), the far one
//    lies under it square by square (abas, casca). What a page shows first is struck in half a second; a worker then
//    strikes it once more by a finer hand (fino), at twice the size and four grains made one, and it takes the
//    place of the first unseen: a hair finer than a grain is a line there.
//    Two hands (MAO): the Greek deep, on a thick flan, few and large locks; the Roman low and dry. A head is
//    half a head cut down its middle; its hair is that person's own, all their life (cabeleira), and so is
//    what a woman makes of it and wears with it (JEITO, joias). A building is told as a die-cutter tells it
//    (fachada, fileiras): fewer columns and thicker, the god in the door.
//
//  HOW MUCH OF IT A FRAME DRAWS (passo, pinta)
//    All of it, where the machine does it in 3 ms, and while it moves as long as it takes no more than 7, or two
//    fifths of the frame. Where not: at rest, two halves of one same moment, the even rows and then the odd
//    ones, shown when both are there; in flight, the light face (leve), a quarter of the grains, each the area
//    of four. Left alone, thirty times a second; under a finger that holds still, not once; shut, covered or out
//    of sight, nothing runs, and nothing is struck.
//
//  WHAT COMES LATER
//    A new deed for the other face: a die in FEITOS, and who reads it in feito(f), with what it weighs. A new
//    great building: its front in fachada(F). A new people's money: its two sides in PECAS, and its line in
//    lados(M). What is not struck is a body (corpo): R says where it is round and where it was cut.
// ============================================================
(function (G) {
  const CV = G.CunhoVivo = {};

  // ============================================================================================
  //  THE WORKSHOP: pure. No page, no world, no chance: numbers in, numbers out. It stands alone
  //  (nothing outside it is named inside it), so that the same text runs here in slices, in a
  //  Worker from a blob, and in Node.
  // ============================================================================================
  const OFICINA = function () {
    const PI = Math.PI, cl = (x, a, b) => (x < a ? a : x > b ? b : x), lerp = (a, b, t) => a + (b - a) * t, sm = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
    const hash = i => { let x = (i | 0) * 374761393 + 668265263; x = (x ^ (x >>> 13)) * 1274126177; x = x ^ (x >>> 16); return ((x >>> 0) % 100000) / 100000; }; // (the house's own: G.hash)
    const palavra = s => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0; return h & 0x7fffffff; };
    // the dice of a strike: the same word, the same throws
    const dados = s => { let k = palavra(String(s)) % 900000; const d = () => hash(k++) * 2 - 1; d.u = () => hash(k++); return d; };

    // ------------------------------ the bench ------------------------------
    // N × N pixels over a window of the drawing, from (x0, y0), w units wide; H: the heights, in the same units
    function banca(N, x0, y0, w) { const n = N * N; return { N, n, x0, y0, k: N / w, H: new Float32Array(n), D: new Float32Array(n), T: new Float32Array(n), S: new Float32Array(n), E: new Int32Array(n), e: 0 }; }
    // a smooth line through points, in short straight pieces (a point with a third number is a corner)
    function linha(P, fecha, passo) {
      const n = P.length, at = i => (fecha ? P[(i + n) % n] : P[cl(i, 0, n - 1)]), o = []; passo = passo || 0.6;
      for (let i = 0; i < (fecha ? n : n - 1); i++) {
        const a = at(i), b = at(i + 1), p = a[2] ? a : at(i - 1), q = b[2] ? b : at(i + 2), l = Math.hypot(b[0] - a[0], b[1] - a[1]);
        // (the pull of the neighbours never longer than the piece itself: two points close together do not make a loop)
        const kp = Math.min(1 / 6, 0.36 * l / (Math.hypot(b[0] - p[0], b[1] - p[1]) || 1)), kq = Math.min(1 / 6, 0.36 * l / (Math.hypot(q[0] - a[0], q[1] - a[1]) || 1));
        const cx = a[0] + (b[0] - p[0]) * kp, cy = a[1] + (b[1] - p[1]) * kp, dx = b[0] - (q[0] - a[0]) * kq, dy = b[1] - (q[1] - a[1]) * kq, m = Math.max(2, Math.ceil(l / passo));
        for (let j = 0; j < m; j++) { const t = j / m, s = 1 - t, A = s * s * s, B = 3 * s * s * t, C = 3 * s * t * t, E = t * t * t; o.push(A * a[0] + B * cx + C * dx + E * b[0], A * a[1] + B * cy + C * dy + E * b[1]); }
      }
      if (!fecha) o.push(P[n - 1][0], P[n - 1][1]); return o;
    }
    // for every pixel within r of a line: how far it is, where along the line (0 to 1), and on which side. The exact distance: no blur
    function perto(b, L, r, fecha, j0, j1, seg) {
      const { N, k, x0, y0, D, T, S, E } = b, n = L.length / 2, m = fecha ? n : n - 1; let acc = seg && seg.acc;
      if (!acc) { acc = new Float64Array(m + 1); for (let j = 0; j < m; j++) { const q = (j + 1) % n; acc[j + 1] = acc[j] + Math.hypot(L[q * 2] - L[j * 2], L[q * 2 + 1] - L[j * 2 + 1]); } }
      const B = seg || { e: ++b.e, x0: N, y0: N, x1: -1, y1: -1, acc, m }, e = B.e, len = acc[m] || 1, fn = typeof r === 'function';
      for (let j = j0 || 0; j < (j1 === undefined ? m : Math.min(m, j1)); j++) {
        const q = (j + 1) % n, ax = L[j * 2], ay = L[j * 2 + 1], dx = L[q * 2] - ax, dy = L[q * 2 + 1] - ay, l2 = dx * dx + dy * dy || 1e-9, R = (fn ? Math.max(r(acc[j] / len), r(acc[j + 1] / len)) : r) + 0.8 / k, R2 = R * R;
        const X0 = Math.max(0, Math.floor((Math.min(ax, ax + dx) - R - x0) * k)), X1 = Math.min(N - 1, Math.ceil((Math.max(ax, ax + dx) + R - x0) * k)), Y0 = Math.max(0, Math.floor((Math.min(ay, ay + dy) - R - y0) * k)), Y1 = Math.min(N - 1, Math.ceil((Math.max(ay, ay + dy) + R - y0) * k));
        if (X0 > X1 || Y0 > Y1) continue; if (X0 < B.x0) B.x0 = X0; if (Y0 < B.y0) B.y0 = Y0; if (X1 > B.x1) B.x1 = X1; if (Y1 > B.y1) B.y1 = Y1;
        const t0 = acc[j] / len, t1 = (acc[j + 1] - acc[j]) / len, il = 1 / l2, ik = 1 / k;
        for (let y = Y0; y <= Y1; y++) { const py = y0 + (y + 0.5) * ik - ay; let px = x0 + (X0 + 0.5) * ik - ax; for (let i = y * N + X0, z = y * N + X1; i <= z; i++, px += ik) {
          let t = (px * dx + py * dy) * il; t = t < 0 ? 0 : t > 1 ? 1 : t; const ex = px - dx * t, ey = py - dy * t, d2 = ex * ex + ey * ey; if (d2 > R2) continue;
          if (E[i] !== e || d2 < D[i]) { E[i] = e; D[i] = d2; T[i] = t0 + t1 * t; S[i] = dx * ey - dy * ex; }
        } }
      }
      return B;
    }
    // a width or a height along a line, from a few numbers
    const rampa = P => (typeof P === 'function' ? P : typeof P === 'number' ? () => P : t => { const u = cl(t, 0, 1) * (P.length - 1), i = Math.min(P.length - 2, Math.floor(u)); return P[i] + (P[i + 1] - P[i]) * sm(0, 1, u - i); });
    // a stroke of the burin along points P, w wide on each side: f(i, u, t, c) — u from -1 (left of the way) to 1, t along, c how much of the pixel it covers
    // (f2, if any, takes the ground just outside it, m wide: 0 at the edge to 1)
    function risco(b, P, w, f, o) {
      o = o || {}; const L = typeof P[0] === 'number' ? P : linha(P, false, o.passo || 0.5), W = rampa(w), m = o.f2 ? o.m || 0.5 : 0, B = perto(b, L, m ? t => W(t) + m : W);
      tinge(b, B, W, m, f, o, B.y0, B.y1);
    }
    const tinge = (b, B, W, m, f, o, ya, yb) => { const { N, k, D, T, S, E } = b; for (let y = ya; y <= yb; y++) for (let i = y * N + B.x0, z = y * N + B.x1; i <= z; i++) { if (E[i] !== B.e) continue; const d = Math.sqrt(D[i]), t = T[i], h = W(t); if (h <= 0) continue; const c = (h - d) * k + 0.5;
      if (m && c < 1 && d < h + m) o.f2(i, d < h ? 0 : (d - h) / m, t, c < 0 ? 0 : c); if (c <= 0) continue; const u = d < h ? d / h : 1; f(i, S[i] < 0 ? -u : u, t, c > 1 ? 1 : c); } };
    // (the same for a stroke that goes over half the piece: with pauses)
    function* risca(b, L, w, f) { const W = rampa(w); let B = null; for (let j = 0, n = L.length / 2; j < n; j += 40) { B = perto(b, L, W, false, j, j + 40, B); yield; } for (let y = B.y0; y <= B.y1; y += 16) { tinge(b, B, W, 0, f, null, y, Math.min(B.y1, y + 15)); yield; } }
    // how deep inside a closed line each pixel lies (negative: outside), counted up to r
    function* dentro(b, P, r, passo) {
      const L = typeof P[0] === 'number' ? P : linha(P, true, passo || 0.8), { N, n, k, x0, y0, D, E } = b, m = L.length / 2, out = new Float32Array(n), xs = []; let B = null;
      for (let j = 0; j < m; j += 8) { B = perto(b, L, r, true, j, j + 8, B); yield; }
      for (let y = 0; y < N; y++) {
        const py = y0 + (y + 0.5) / k; xs.length = 0; for (let j = 0; j < m; j++) { const q = (j + 1) % m, ay = L[j * 2 + 1], by = L[q * 2 + 1]; if ((ay <= py) !== (by <= py)) xs.push(L[j * 2] + (py - ay) / (by - ay) * (L[q * 2] - L[j * 2])); }
        xs.sort((p, q) => p - q); let c = 0; for (let x = 0, i = y * N; x < N; x++, i++) { const px = x0 + (x + 0.5) / k; while (c < xs.length && xs[c] <= px) c++; const d = E[i] === B.e ? Math.min(r, Math.sqrt(D[i])) : r; out[i] = c & 1 ? d : -d; }
        if ((y & 31) === 31) yield;
      }
      return out;
    }
    // a soft hand over a great volume — never over a feature: three passes of a flat brush
    function* macio(b, A, r) {
      const { N, n, k } = b, R = Math.max(1, Math.round(r * k)), q = 1 / (2 * R + 1), t = new Float32Array(n);
      for (let p = 0; p < 3; p++) {
        for (let y = 0; y < N; y++) { const o = y * N; let s = A[o] * R; for (let x = 0; x <= R; x++) s += A[o + x]; for (let x = 0; x < N; x++) { t[o + x] = s * q; s += A[o + (x + R + 1 < N ? x + R + 1 : N - 1)] - A[o + (x > R ? x - R : 0)]; } if ((y & 63) === 63) yield; }
        const S = new Float64Array(N); for (let x = 0; x < N; x++) { let s = t[x] * R; for (let y = 0; y <= R; y++) s += t[y * N + x]; S[x] = s; }
        for (let y = 0; y < N; y++) { const o = y * N, a = (y + R + 1 < N ? y + R + 1 : N - 1) * N, z = (y > R ? y - R : 0) * N; for (let x = 0; x < N; x++) { A[o + x] = S[x] * q; S[x] += t[a + x] - t[z + x]; } if ((y & 63) === 63) yield; }
      }
      return A;
    }
    // a hill (or a hollow, h under nought) of the great volumes: a bell on an ellipse, turned by a; f: a mask it is kept in
    function monte(b, cx, cy, rx, ry, a, h, f, A) {
      const { N, k, x0, y0 } = b, c = Math.cos(a || 0), s = Math.sin(a || 0), R = Math.max(rx, ry) * 1.7; A = A || b.H;
      const X0 = Math.max(0, Math.floor((cx - R - x0) * k)), X1 = Math.min(N - 1, Math.ceil((cx + R - x0) * k));
      for (let y = Math.max(0, Math.floor((cy - R - y0) * k)), Y1 = Math.min(N - 1, Math.ceil((cy + R - y0) * k)); y <= Y1; y++) for (let x = X0; x <= X1; x++) {
        const dx = x0 + (x + 0.5) / k - cx, dy = y0 + (y + 0.5) / k - cy, u = (dx * c + dy * s) / rx, v = (dy * c - dx * s) / ry, q = u * u + v * v; if (q >= 2.89) continue; const i = y * N + x; A[i] += h * (Math.exp(-q * 1.7) - 0.0074) * (f ? f[i] : 1); }
    }
    const colina = u => (1 - u * u) * (1 - u * u), cupula = u => Math.sqrt(Math.max(0, 1 - u * u)); // (two sections: a soft one, a round one)
    const PX = (b, i) => b.x0 + ((i % b.N) + 0.5) / b.k, PY = (b, i) => b.y0 + (((i / b.N) | 0) + 0.5) / b.k;
    // grain: a smooth noise over the plane
    const no = (x, y, s) => hash((x | 0) * 73 + (y | 0) * 9973 + s * 131); const grao = (x, y, s) => { const X = Math.floor(x), Y = Math.floor(y), u = sm(0, 1, x - X), v = sm(0, 1, y - Y); return lerp(lerp(no(X, Y, s), no(X + 1, Y, s), u), lerp(no(X, Y + 1, s), no(X + 1, Y + 1, s), u), v) * 2 - 1; };

    // ------------------------------ the metal ------------------------------
    // what a strike is made of. cor: what it gives back of the light where it is worn bright; fundo: over the field; dobra: what lies in its folds (the patina);
    // fosco: 0 a metal, 1 a thing that shines little (clay, skin, cloth). casca: how far the brown skin that copper grows takes the shine from it, where fewer fingers came. All in light, not in the page's numbers
    const MAT = {
      prata: { cor: [0.965, 0.95, 0.92], dobra: [0.140, 0.124, 0.142], fundo: [0.600, 0.578, 0.572], tom: 0.62, fosco: 0 },
      pratafria: { cor: [0.915, 0.94, 0.96], dobra: [0.09, 0.105, 0.15], fundo: [0.505, 0.54, 0.585], tom: 0.45, nuvem: 0.16, fosco: 0 },
      pratavelha: { cor: [0.80, 0.78, 0.74], dobra: [0.070, 0.058, 0.078], fundo: [0.40, 0.375, 0.365], tom: 0.75, nuvem: 0.20, fosco: 0 },
      ouro: { cor: [1.0, 0.765, 0.315], dobra: [0.40, 0.105, 0.028], fundo: [0.76, 0.47, 0.140], fosco: 0 },
      cobre: { cor: [0.62, 0.150, 0.052], dobra: [0.040, 0.014, 0.010], fundo: [0.200, 0.045, 0.020], verde: [0.120, 0.150, 0.098], nuvem: 0.36, casca: 0.95, fosco: 0 },
      barro: { cor: [0.49, 0.295, 0.182], dobra: [0.15, 0.075, 0.042], fundo: [0.40, 0.226, 0.131], nuvem: 0.16, brilho: 0.004, liso: 0, fosco: 1 },
      pele: { cor: [0.262, 0.097, 0.047], dobra: [0.034, 0.012, 0.008], fundo: [0.128, 0.043, 0.023], nuvem: 0.52, brilho: 0.008, liso: 0.12, fosco: 1 },
      seca: { cor: [0.400, 0.205, 0.112], dobra: [0.080, 0.034, 0.020], fundo: [0.245, 0.110, 0.060], nuvem: 0.35, brilho: 0.008, liso: 0.1, fosco: 1 },
      polpa: { cor: [0.088, 0.026, 0.025], dobra: [0.013, 0.005, 0.006], fundo: [0.052, 0.015, 0.016], nuvem: 0.34, brilho: 0.007, liso: 0.12, fosco: 1 },
      algodao: { cor: [0.90, 0.835, 0.70], dobra: [0.36, 0.27, 0.17], fundo: [0.83, 0.755, 0.615], nuvem: 0.05, fosco: 1 },
      corda: { cor: [0.60, 0.42, 0.215], dobra: [0.17, 0.095, 0.04], fundo: [0.50, 0.335, 0.165], nuvem: 0.12, fosco: 1 },
      tinta1: { cor: [0.47, 0.040, 0.032], dobra: [0.14, 0.012, 0.012], fundo: [0.40, 0.034, 0.028], nuvem: 0.16, fosco: 1 },
      tinta2: { cor: [0.030, 0.235, 0.235], dobra: [0.010, 0.065, 0.075], fundo: [0.026, 0.20, 0.205], nuvem: 0.16, fosco: 1 },
    };
    const NQ = 128, COR = 1.25, NADA = -32768, ACENO = 0.62; // (the cells of the half of the sky, to a side; the brightest a colour may be; no grain; how far a finger may nod a piece)
    const NM = Object.keys(MAT), FILME = [[0, 1, 1, 1], [0.22, 1.05, 0.965, 0.80], [0.45, 1.0, 0.84, 0.80], [0.68, 0.84, 0.79, 0.95], [1, 0.70, 0.82, 1.02]], filme = (t, q) => { let j = 0; while (j < 3 && t > FILME[j + 1][0]) j++; const a = FILME[j], b = FILME[j + 1]; return lerp(a[q + 1], b[q + 1], (t - a[0]) / (b[0] - a[0])); };
    // from the heights to all that a light asks of them: where each point looks, how much of the sky it sees (counted against the heights round it, not
    // painted), how high the ground stands round it in eight directions (so that the light throws its shadows), the wear of what stands highest, the patina of the
    // folds, and which way the metal ran under the blow (the rays of the field: when a struck coin is tipped, two sheaves of light turn over it like the spokes of a wheel).
    // p: { N, k, H, A (what is there, 0 to 1), M (the material of each pixel, or nothing), cx, cy (where the blow fell), baixo (how many times lower than the Greek's its relief was struck:
    // the fingers and the dirt know what stands and what lies, and not how high — counted by the height alone, a low piece came out clean and pale) }
    function* assa(p, o) {
      o = o || {}; let { N, k, H } = p, n = N * N; const z = (o.z || 1) * k, fi = o.fino ? 1 : 0; let nx = new Float32Array(n), ny = new Float32Array(n), nz = new Float32Array(n), oclu = new Float32Array(n), glo = new Float32Array(n), R = new Float32Array(n), Gn = new Float32Array(n), B = new Float32Array(n), raio = new Uint8Array(n), lus = new Float32Array(n);
      let hor = []; for (let d = 0; d < 8; d++) hor.push(new Uint8Array(n));
      // (the ground's mean about each point: the wear and the folds are told against it)
      const m1 = Float32Array.from(H), bb = { N, n, k }; yield* macio(bb, m1, 3.0); const m2 = Float32Array.from(H); yield* macio(bb, m2, 0.6);
      const PAS = [1, 2, 3.2, 5, 8, 12.5, 19, 28].map(s => s * N / 256), LONJ = [1, 1, 1, 1, 0.95, 0.80, 0.58, 0.34], ST = []; // (LONJ: a shadow thins out with the way it goes)
      for (let d = 0; d < 8; d++) for (const s of PAS) { const x = Math.round(Math.cos(d * PI / 4) * s), y = Math.round(Math.sin(d * PI / 4) * s); ST.push([x, y, 1 / Math.max(1, Math.hypot(x, y))]); }
      const DX = [0, 1, 2, 3, 4, 5, 6, 7].map(d => Math.cos(d * PI / 4)), DY = DX.map((_, d) => Math.sin(d * PI / 4)); // (of a body in the round, the sky is counted from the slope itself: its own steepness hides nothing from it)
      const seed = o.semente || 1, dorso = o.dorso || 0, bx = p.baixo || 1; let A = p.A, V = A ? Float32Array.from(A) : null, RD = p.R; if (V) yield* macio(bb, V, 1.6); // (V: the outline, softened: which way it looks, and how near it is)
      let M = p.M; const mats = NM.map(m => MAT[m]), base = mats[NM.indexOf(o.mat || 'prata')], CX = p.cx === undefined ? 50 : p.cx, CY = p.cy === undefined ? 50 : p.cy;
      const longe = p.longe, D2 = o.T ? p.D2 : null, outra = (i, j) => A[j] <= 0 || M[j] !== M[i] && Math.abs(H[j] - H[i]) > 0.9, viz = (i, j, o) => (!outra(i, i + j) ? H[i + j] : outra(i, i + o) ? H[i] : 2 * H[i] - H[i + o]); // (of two things that lie one on the other, the slope of each is measured against itself)
      for (let y = 0; y < N; y++) {
        const ym = y > 0 ? -N : 0, yp = y < N - 1 ? N : 0;
        for (let x = 0, i = y * N; x < N; x++, i++) {
          if (A && A[i] <= 0) { nz[i] = 1; continue; }
          const xm = x > 0 ? -1 : 0, xp = x < N - 1 ? 1 : 0;
          let a = H[i + xm + ym], b = H[i + ym], c0 = H[i + xp + ym], e0 = H[i + xm], f0 = H[i + xp], g1 = H[i + xm + yp], h1 = H[i + yp], j0 = H[i + xp + yp]; if (longe) { a = viz(i, xm + ym, xp + yp); b = viz(i, ym, yp); c0 = viz(i, xp + ym, xm + yp); e0 = viz(i, xm, xp); f0 = viz(i, xp, xm); g1 = viz(i, xm + yp, xp + ym); h1 = viz(i, yp, ym); j0 = viz(i, xp + yp, xm + ym); }
          const gx = (3 * (c0 - a) + 10 * (f0 - e0) + 3 * (j0 - g1)) / 32 * z, gy = (3 * (g1 - a) + 10 * (h1 - b) + 3 * (j0 - c0)) / 32 * z; // (Scharr's weights: no direction steeper than another)
          const l = 1 / Math.sqrt(1 + gx * gx + gy * gy); nx[i] = -gx * l; ny[i] = -gy * l; nz[i] = l;
          // (at the edge of a body that is round all about it turns away to the side, where the other half of it begins: no slope is asked of the last grains. What was cut or cast keeps its own bevel to the end)
          const we = !o.redondo ? 0 : longe ? 0.6 * sm(0.72, 0.58, V[i]) : sm(0.985, 0.70, V[i]); if (we && y > 0 && y < N - 1 && x > 0 && x < N - 1) { const ex = V[i - 1] - V[i + 1], ey = V[i - N] - V[i + N], el = we / (Math.hypot(ex, ey) || 1), X = nx[i] * (1 - we) + ex * el, Y = ny[i] * (1 - we) + ey * el, Z = nz[i] * (1 - we) + (longe ? 0.28 : 0.10) * we, L = 1 / Math.hypot(X, Y, Z); nx[i] = X * L; ny[i] = Y * L; nz[i] = Z * L; }
          // (and there no grain of a bright metal stands steeper than its neighbours: the dark of the room, that only the steepest one saw, was a row of dashes along the edge of the silver)
          if (dorso && !o.redondo && V[i] < 0.90 && !(M ? mats[M[i]] : base).fosco) { const c = 0.40 * sm(0.90, 0.74, V[i]); if (nz[i] < c) { const e = Math.sqrt((1 - c * c) / Math.max(1e-6, 1 - nz[i] * nz[i])); nx[i] *= e; ny[i] *= e; nz[i] = c; } }
          // (the brink of a struck piece is one line all round it: there the metal falls away inside of a grain, and each would look its own way)
          let we2 = 0; if (D2 && D2[i] < 1.15) { we2 = sm(1.15, 0.45, D2[i]); const ex = PX(p, i) - 50, ey = PY(p, i) - 50, el = 0.60 * we2 / (Math.hypot(ex, ey) || 1), X = nx[i] * (1 - we2) + ex * el, Y = ny[i] * (1 - we2) + ey * el, Z = nz[i] * (1 - we2) + 0.80 * we2, L = 1 / Math.hypot(X, Y, Z); nx[i] = X * L; ny[i] = Y * L; nz[i] = Z * L; }
          // (a metal that was handled is no mirror: a fine grain, thicker here than there, breaks what it sees)
          const as = grao(x * 0.036 * 256 / N + 110, y * 0.036 * 256 / N + 110, seed + 11) * 0.5 + 0.5; if (o.lixa && !(M && mats[M[i]].fosco)) { const j = o.lixa * (0.35 + 0.65 * as), X = nx[i] + (hash(i * 5 + seed) - 0.5) * j, Y = ny[i] + (hash(i * 5 + seed + 2) - 0.5) * j, L = 1 / Math.hypot(X, Y, nz[i]); nx[i] = X * L; ny[i] = Y * L; nz[i] *= L; }
          let s = 0, c = 0; const h0 = H[i]; for (let d = 0; d < 8; d++) { let m = 0, m0 = 0; for (let q = 0; q < 8; q++) { const e = ST[d * 8 + q], X = x + e[0], Y = y + e[1]; if (X < 0 || Y < 0 || X >= N || Y >= N) break; const t = (H[Y * N + X] - h0) * z * e[2]; if (t * LONJ[q] > m) m = t * LONJ[q]; if (t > m0) m0 = t; if (q < 3) c += t; } hor[d][i] = (m > 3.98 ? 255 : m * 64) * (1 - we) * (1 - we2); let f = m0 * m0 / (1 + m0 * m0); if (dorso) { const t = gx * DX[d] + gy * DY[d]; if (t > 0) f = Math.max(0, f - t * t / (1 + t * t)); } s += f; }
          const ao = lerp(1 - s / 8, 1, Math.max(we, we2)), cav = c / 24 * (1 - we) * (1 - we2), mt = M ? mats[M[i]] : base, fo = mt.fosco;
          // (the wear: what stands over the ground round it, polished by the fingers; the patina: what lies under it)
          const alto = H[i] - m1[i], g0 = grao(x * 0.05 * 256 / N + 50, y * 0.05 * 256 / N + 50, seed + 3), w = lerp(sm(-0.1, 1.2, (alto * 0.7 - cav * 0.8) * bx + 0.12), 0.45, we), ca = mt.casca ? 1 - mt.casca * sm(0.42, -0.22, grao(x * 0.021 * 256 / N + 10, y * 0.021 * 256 / N + 10, seed + 13) + 0.5 * grao(x * 0.075 * 256 / N + 10, y * 0.075 * 256 / N + 10, seed + 14)) : 1, wd = dorso ? sm(dorso * 0.35, dorso * 0.95, H[i] + g0 * dorso * 0.22) * sm(0.12, 0.02, cav) * ca : 0, fundo = sm(0.16, 0.72, (1 - ao) * bx * bx) * 0.62 + sm(0.03, 0.62, ((m2[i] - H[i]) * 1.5 * (1 - we) * (1 - we2) + cav * 0.5) * bx) * 0.80, g = grao(x * 0.045 * 256 / N, y * 0.045 * 256 / N, seed) * 0.5 + 0.5;
          // (and it is no line drawn round things: it lies thick here and thin there, as it was rubbed; half as much on the side the light comes from, where the fingers slide off the figure; and
          // round a small sign, or a bead, there is hardly a corner for it to stay in)
          let su = 1; if (!fo) { const a2 = x > 1 && x < N - 2 && y > 1 && y < N - 2 ? (m1[i + 2] - m1[i - 2]) * 0.6 + (m1[i + 2 * N] - m1[i - 2 * N]) * 0.8 : 0, b2 = sm(1.5, 0.5, H[i]); su = (0.50 + 0.50 * sm(-0.5, 0.4, grao(x * 0.022 * 256 / N + 70, y * 0.022 * 256 / N + 70, seed + 9) + 0.35 * grao(x * 0.09 * 256 / N + 70, y * 0.09 * 256 / N + 70, seed + 10))) * lerp(1, 0.5, sm(0.0, 0.12, a2 * N / 256) * b2) * lerp(1, 0.45, b2 * sm(1.5, 0.5, m1[i] - H[i])); }
          const pt = cl(fundo * su * (1 - 0.45 * w) + 0.06 * g, 0, 0.96) * (fo ? 0.85 : 1), v = mt.verde ? sm(0.16, 0.46, cav + 0.20 * grao(x * 0.15 * 256 / N + 20, y * 0.15 * 256 / N + 20, seed + 12) + 0.24 * (g - 0.5)) * 0.82 : 0, gr = (1 + (no(x >> fi, y >> fi, seed) - 0.5) * (fo ? 0.05 : 0.075) * (1 - 0.7 * w)) * (mt.nuvem ? 1 + mt.nuvem * (0.62 * grao(x * 0.026 * 256 / N + 30, y * 0.026 * 256 / N + 30, seed + 7) + 0.38 * grao(x * 0.085 * 256 / N + 30, y * 0.085 * 256 / N + 30, seed + 8)) * (1 - 0.5 * w) : 1);
          // (old silver: where no finger comes the skin turns gold, then rose, then a steel blue, as a thin film does)
          const tm = mt.tom ? cl(0.10 + 0.85 * sm(0.12, 0.75, 1 - ao) + 0.30 * (g - 0.5) + 0.28 * sm(33, 46, Math.hypot(PX(p, i) - 50, PY(p, i) - 50)) - 0.5 * w, 0, 1) : 0;
          for (let q = 0; q < 3; q++) { let a = lerp(mt.fundo[q], mt.cor[q], fo ? 0.5 + 0.5 * w : 0.2 + 0.8 * Math.max(w, 0.42 * wd)); a = lerp(a, mt.dobra[q], pt); if (v) a = lerp(a, mt.verde[q], v); if (tm) a *= 1 + mt.tom * (filme(tm, q) - 1); (q === 0 ? R : q === 1 ? Gn : B)[i] = a * gr; }
          oclu[i] = (0.22 + 0.78 * ao) * ao; glo[i] = (0.06 + 0.94 * Math.max(w, 0.7 * wd)) * (1 - pt * 0.8) * (1 - fo * 0.985) * (mt.liso === undefined ? 1 : mt.liso) * (o.lixa && !fo ? 1 - 0.45 * as : 1); // (liso: a dry skin is not even as smooth as clay)
          const X = PX(p, i) - CX, Y = PY(p, i) - CY; raio[i] = Math.round((Math.atan2(Y, X) + PI) / (2 * PI) * 255) & 255; lus[i] = (1 - fo) * (1 - pt) * sm(8, 30, Math.hypot(X, Y)) * (0.35 + 0.65 * sm(0.75, 0.97, l)) * (1 - 0.5 * w);
        }
        if ((y & 3) === 3) yield;
      }
      // (struck at twice the size, four grains into one: the sky they see, their colour and their wear, the mean of what there is of each. And where they look: when the four do not look
      // the same way — the two sides of a furrow finer than a grain, the brink of a leaf — they are parted in two, and the grain has two looks, each with its own sky and its own wear and
      // its share of the place. A light then gives each its answer, and the eye their mean: a hair finer than a grain is a line, and not a row of dots)
      let dois = null, duas = null;
      if (fi) {
        const m = N >> 1, q = m * m, D = [0, 1, N, N + 1], F = [nx, ny, nz, oclu, glo, R, Gn, B, lus], S = F.map(() => new Float32Array(q)), ho = hor.map(() => new Uint8Array(q)), h = new Float32Array(q), a = A && new Float32Array(q), v = A && new Float32Array(q), mt = M && new Uint8Array(q), rd = RD && new Uint8Array(q), ra = new Uint8Array(q), X = new Float64Array(9), p = [1, 1, 1, 1], L2 = []; dois = new Uint16Array(q);
        // (of the grains j + D[e] whose bit is in b, their sum, weighed by what there is of them; → how far they look one way)
        const junta = (j, b) => { X[0] = X[1] = X[2] = 0; for (let e = 0; e < 4; e++) if (b >> e & 1) { const t = j + D[e], u = p[e]; X[0] += u * nx[t]; X[1] += u * ny[t]; X[2] += u * nz[t]; } return Math.sqrt(X[0] * X[0] + X[1] * X[1] + X[2] * X[2]); };
        const media = (j, b, w, f0, f1) => { const l = junta(j, b); X[0] /= l; X[1] /= l; X[2] /= l; for (let f = f0; f < f1; f++) { let r = 0; for (let e = 0; e < 4; e++) if (b >> e & 1) r += p[e] * F[f][j + D[e]]; X[f] = r / w; } X[4] *= l * l / (w * w); };
        for (let y = 0; y < m; y++) {
          for (let x = 0, i = y * m; x < m; x++, i++) {
            const j = (y * N + x) * 2; let w = 0, s = 0, b = j, c = -1; for (let e = 0; e < 4; e++) { const t = j + D[e], u = p[e] = A ? A[t] : 1; w += u; s += u * H[t]; if (u > c) { c = u; b = t; } }
            // (where two matters meet, a grain is of the one there is more of, and the other is its second look: with the matter of its first quarter and the colour of all four, clay shone like silver)
            let k2 = 0; if (M && w > 0) { let u = 0; for (let e = 0; e < 4; e++) if (p[e] > 0 && M[j + D[e]] !== M[b]) { k2 |= 1 << e; u += p[e]; } if (u > w / 2) { c = -1; for (let e = 0; e < 4; e++) if (k2 >> e & 1 && p[e] > c) { c = p[e]; b = j + D[e]; } } }
            if (A) { a[i] = w / 4; v[i] = (V[j] + V[j + 1] + V[j + N] + V[j + N + 1]) / 4; } if (M) mt[i] = M[b]; if (RD) rd[i] = RD[b]; ra[i] = raio[b]; if (w <= 0) { S[2][i] = 1; h[i] = H[j]; continue; } h[i] = s / w;
            for (let d = 0; d < 8; d++) { const T = hor[d]; ho[d][i] = (p[0] * T[j] + p[1] * T[j + 1] + p[2] * T[j + N] + p[3] * T[j + N + 1]) / w; }
            const l = junta(j, 15); let me = l + 0.02 * w; if (!k2 && l < 0.98 * w && L2.length < 65000 * 9) for (let e = 1; e < 8; e++) { const r = junta(j, e) + junta(j, 15 - e); if (r > me) { me = r; k2 = e; } }
            let wa = w, wb = 0; if (k2) { for (let e = 0; e < 4; e++) if (k2 >> e & 1) wb += p[e]; if (wb > w / 2) { wb = w - wb; k2 = 15 - k2; } wa = w - wb; if (wb < 0.05 * w) { k2 = 0; wa = w; } }
            media(j, 15 - k2, wa, 3, 9); for (let f = 0; f < 9; f++) S[f][i] = X[f]; if (k2) { media(j, k2, wb, 3, 8); dois[i] = L2.length / 9 + 1; for (let f = 0; f < 8; f++) L2.push(X[f]); L2.push(wb / w); }
          }
          if ((y & 15) === 15) yield;
        }
        N = m; n = q; k /= 2; H = h; A = a; V = v; M = mt; RD = rd; raio = ra; hor = ho; [nx, ny, nz, oclu, glo, R, Gn, B, lus] = S; duas = new Uint32Array(L2.length / 3 + 3); duas.L = L2;
      }
      // (the horizons were asked at a few steps: smoothed, no shadow ends in a line)
      { const T = new Uint8Array(n); for (const Z of hor) { for (let y = 0; y < N; y++) for (let x = 0, i = y * N, u = 0; x < N; x++, i++) { if (!x) u = Z[i] * 3 + Z[i + 1] + Z[i + 2]; T[i] = u / 5; u += Z[i + (x < N - 3 ? 3 : N - 1 - x)] - Z[i - (x > 1 ? 2 : x)]; } yield; for (let x = 0; x < N; x++) for (let y = 0, i = x, u = 0; y < N; y++, i += N) { if (!y) u = T[i] * 3 + T[i + N] + T[i + 2 * N]; Z[i] = u / 5; u += T[i + (y < N - 3 ? 3 : N - 1 - y) * N] - T[i - (y > 1 ? 2 : y) * N]; } yield; } }
      // (piso: a body meets its other side at the middle of its thickness — no cut goes deeper —, unless something lies behind it: atras)
      // (each row's first and last grain; and all that a light asks of a grain, in three words: where it looks — a cell of the half of the sky, the last bit thrown by the dice so
      // that no band is seen on a smooth cheek —, the sky it sees and its polish; the ray it lies on, its sheen, how much of it there is, how little of a metal it is; its colour)
      const de = new Int16Array(N), ate = new Int16Array(N), usa = new Uint8Array(NQ * NQ), P1 = new Uint32Array(n), P2 = new Uint32Array(n), P3 = new Uint32Array(n), olha = (x, y, z, i) => { const e = 0.5 / Math.sqrt(1 + z), u = cl(((x * e + 0.5) * NQ + hash(i * 3 + 1) - 0.5) | 0, 0, NQ - 1), v = cl(((y * e + 0.5) * NQ + hash(i * 3 + 2) - 0.5) | 0, 0, NQ - 1), c = v * NQ + u; usa[c] = 1; return c; }, ceu = (o, g) => Math.round(o * 511) << 14 | Math.round(cl(g, 0, 1) * 511) << 23, tinge3 = (r, g, b) => (Math.round(cl(r / COR, 0, 1) * 2047) | Math.round(cl(g / COR, 0, 1) * 2047) << 11 | Math.round(cl(b / COR, 0, 1) * 1023) << 22) >>> 0, piso = A && !o.atras ? 0 : -120, NOD = Math.tan(ACENO + 0.03) * k; let sobra = -1, alt = 0, soma = 0, conta1 = 0, baixo = 0, matte = 0, metal = 0;
      for (let y = 0; y < N; y++) {
        let a = N, z1 = -1, cimo = -200, fundo1 = 200; for (let x = 0, i = y * N; x < N; x++, i++) {
          const al = A ? Math.round(cl(A[i], 0, 1) * 255) : 255; if (!al) continue; if (x < a) a = x; z1 = x; soma += H[i]; conta1++; if (H[i] > alt) alt = H[i]; if (H[i] > cimo) cimo = H[i]; if (H[i] < fundo1) fundo1 = H[i]; if (H[i] < baixo && baixo > piso) baixo = Math.max(H[i], piso); const t = M ? mats[M[i]] : base, fo = Math.round(t.fosco * 255); if (fo) matte = 1; if (fo < 255) metal = 1;
          const c = olha(nx[i], ny[i], nz[i], i);
          const sh = t.brilho ? t.brilho : fo ? 0.06 : lus[i]; // (of a thing that is no metal: the sheen of a seed's skin)
          P1[i] = (c | ceu(oclu[i], glo[i])) >>> 0; P2[i] = (raio[i] | Math.round(cl(sh, 0, 1) * 255) << 8 | al << 16 | (fo & 254) << 24) >>> 0; P3[i] = tinge3(R[i], Gn[i], B[i]);
          const g = dois ? dois[i] : 0; if (g) { const e = (g - 1) * 9, T = duas.L; P2[i] = (P2[i] | 1 << 24) >>> 0; duas[g * 3] = (olha(T[e], T[e + 1], T[e + 2], i) | ceu(T[e + 3], T[e + 4])) >>> 0; duas[g * 3 + 1] = tinge3(T[e + 5], T[e + 6], T[e + 7]); duas[g * 3 + 2] = Math.round(T[e + 8] * 256); }
        } de[y] = a; ate[y] = z1; if (z1 >= a) sobra = Math.max(sobra, ((o.T || 0) + cimo) * NOD - Math.min(y, N - 1 - y), (o.T ? o.T * 1.15 : -Math.max(fundo1, piso)) * NOD - Math.min(y, N - 1 - y)); if ((y & 7) === 7) yield;
      }
      const U = []; for (let c = 0; c < NQ * NQ; c++) if (usa[c]) U.push(c); yield;
      // (the outline: which way it looks, for the grains near it; the last bit says whether the thing is round there — its two sides close over the edge — or has a wall between them)
      const nor = new Int16Array(n); if (A) { for (let y = 2; y < N - 2; y++) { for (let x = 2, i = y * N + 2; x < N - 2; x++, i++) { if (A[i] <= 0 || (A[i - 2] > 0 && A[i + 2] > 0 && A[i - 2 * N] > 0 && A[i + 2 * N] > 0)) continue; nor[i] = (Math.round(Math.atan2(V[i - N] - V[i + N], V[i - 1] - V[i + 1]) / PI * 16383) || 1) * 2 | (o.redondo || RD && RD[i] ? 1 : 0); } if ((y & 63) === 63) yield; } }
      // (the last two grains before the edge look where the ones behind them look: there the slope falls into the void, and it would be a dark thread between the face and the rim)
      if (A && !o.redondo && !D2) for (let i = 0; i < n; i++) { const t = nor[i] / 32767 * PI; if (!nor[i]) continue; const j = i - Math.round(Math.cos(t) * 3) - Math.round(Math.sin(t) * 3) * N; if (j < 0 || j >= n || nor[j] || A[j] <= 0) continue; P1[i] = P1[j]; P2[i] = (P2[i] & 0xff0000 | P2[j] & 0xff00ffff) >>> 0; P3[i] = P3[j]; if (dois) dois[i] = dois[j]; for (let q = 0; q < 8; q++) hor[q][i] = hor[q][j]; }
      // (and of what is round the very last one, which is only partly there and so lies lower than all the others, looks its own way, but is no fold: it has the colour, the wear and the sky of the one behind it.
      // Not of another matter: where the silver wire goes out over the rim of the clay, a grain of clay had the colour of silver, and drawn out by the turn it was a pale smear on the clay's side)
      if (A && o.redondo) for (let i = 0; i < n; i++) { if (!nor[i] || A[i] > 0.996) continue; const t = nor[i] / 32767 * PI, j = i - Math.round(Math.cos(t) * 2) - Math.round(Math.sin(t) * 2) * N; if (j < 0 || j >= n || A[j] <= 0.996) continue; if ((P2[i] ^ P2[j]) >>> 25) { P2[i] = (P2[i] & 0xfeffffff) >>> 0; if (dois) dois[i] = 0; continue; } P1[i] = (P1[i] & 16383 | P1[j] & -16384) >>> 0; P2[i] = (P2[i] & 0xfeff00ff | P2[j] & 0xff00) >>> 0; P3[i] = P3[j]; if (dois) dois[i] = 0; for (let q = 0; q < 8; q++) hor[q][i] = hor[q][j]; }
      yield;
      // (the rim, seen when the piece tips: how the hammer left it, by the angle. Four numbers to a step: how bright, how it leans, the fine lines where the metal was strained — from the one
      // brink down, or from the other up —, and how far down it a crack of the edge goes)
      const aro = new Float32Array(4096); for (let j = 0; j < 1024; j++) { const t = j / 1024 * 2 * PI, x = Math.cos(t), y = Math.sin(t), v = hash(j * 7 + seed); aro[j * 4] = 0.90 + 0.13 * grao(x * 6 + 40, y * 6 + 40, seed) + 0.07 * grao(x * 24 + 90, y * 24 + 90, seed + 1); aro[j * 4 + 1] = 0.13 * grao(x * 5 + 60, y * 5 + 60, seed + 2) + 0.05 * grao(x * 17 + 60, y * 17 + 60, seed + 3); aro[j * 4 + 2] = v < 0.10 ? 0.25 + 5 * v : v > 0.92 ? -0.2 - 5 * (v - 0.92) : 0; }
      for (const [t, w, l] of o.rachas || []) { const c = Math.round(((t / (2 * PI)) % 1 + 1) % 1 * 1024), m = Math.max(2, Math.round(w / 45 / (2 * PI) * 1024)); for (let j = -m; j <= m; j++) { const e = (c + j + 1024 & 1023) * 4 + 3; aro[e] = Math.max(aro[e], l * (1 - Math.abs(j) / (m + 1))); } }
      // (and of a struck piece, where its outline begins and ends in each row, to a hair: between two grains, there where half of the metal is. How thick it is there; which way it looks)
      const orla = o.T ? { a0: new Float32Array(N + 1), a1: new Float32Array(N + 1), t0: new Float32Array(N + 1), t1: new Float32Array(N + 1), g0: new Float32Array(N + 1), g1: new Float32Array(N + 1), b0: new Float32Array(N).fill(-1e4), b1: new Float32Array(N).fill(-1e4), y0: N, y1: -1, z: 0 } : null; if (orla) {
        let sz = 0, cz = 0; for (let y = 0; y < N; y++) { let x = de[y]; const o1 = y * N; while (x <= ate[y] && A[o1 + x] < 0.5) x++; if (x > ate[y]) continue; let z1 = ate[y]; while (A[o1 + z1] < 0.5) z1--; if (y < orla.y0) orla.y0 = y; orla.y1 = y;
          const a0 = x > 0 ? A[o1 + x - 1] : 0, b0 = z1 < N - 1 ? A[o1 + z1 + 1] : 0; orla.a0[y] = x + 0.5 - (A[o1 + x] - 0.5) / Math.max(0.01, A[o1 + x] - a0); orla.a1[y] = z1 + 0.5 + (A[o1 + z1] - 0.5) / Math.max(0.01, A[o1 + z1] - b0); sz += H[o1 + x] + H[o1 + z1]; cz += 2; }
        orla.z = cz ? sz / cz : 0; const { y0, y1 } = orla; for (const [a, t, g, s] of [[orla.a0, orla.t0, orla.g0, -1], [orla.a1, orla.t1, orla.g1, 1]]) { a[y1 + 1] = a[y1]; for (let y = y0; y <= y1; y++) { const u = Math.max(y0, y - 3), d = Math.min(y1, y + 3), q = Math.atan2(y + 0.5 - N / 2, a[y] - N / 2), n = Math.atan2(-s * (a[d] - a[u]), s * (d - u)); t[y] = y - y0 < 4 || y1 - y < 4 ? q : n; g[y] = 1 + 0.13 * grao(Math.cos(q) * 1.7 + 30, Math.sin(q) * 1.7 + 30, seed + 12); } t[y1 + 1] = t[y1]; g[y1 + 1] = g[y1]; }
        for (let x = 0; x < N; x++) { let y = y0; while (y <= y1 && A[y * N + x] < 0.5) y++; if (y > y1) continue; let z = y1; while (A[z * N + x] < 0.5) z--; const a = y > 0 ? A[(y - 1) * N + x] : 0, b = z < N - 1 ? A[(z + 1) * N + x] : 0, c = A[y * N + x], d = A[z * N + x]; orla.b0[x] = y - (c - 0.5) / Math.max(0.01, c - a); orla.b1[x] = z + (d - 0.5) / Math.max(0.01, d - b); } } // (b0, b1: the same by columns, told from the middle of the rows)
      yield; const Q = new Int16Array(n); for (let i = 0; i < n; i++) Q[i] = A && Math.round(cl(A[i], 0, 1) * 255) === 0 ? NADA : Math.round(cl(H[i], piso, 120) * 256); yield; const c3 = q => (cl(lerp(base.fundo[q], base.cor[q], 0.55) / COR, 0, 1));
      return { N, k, sobra: Math.ceil((sobra + 1) / 2) * 2, fino: fi, T: o.T || 0, corpo: dorso ? 1 : 0, camadas: o.camadas || 0, redondo: o.redondo ? 1 : 0, longe: p.longe ? 1 : 0, nivel: (p.nivel || 0) * 256, sala: dorso ? 1 : 0, metalAro: (Math.round(c3(0) * 2047) | Math.round(c3(1) * 2047) << 11 | Math.round(c3(2) * 1023) << 22) >>> 0, H: Q, P1, P2, P3, dois, duas: duas && Uint32Array.from(duas), hor, de, ate, alt, baixo, plano: conta1 ? soma / conta1 : 0, matte, metal, usa: Uint16Array.from(U), aro, nor, orla };
    }
    // The same piece at half the size, four grains into one: what a slow machine lights while the coin flies, laid at twice its size. The four look up to eight ways; they are parted in two by the
    // way they look, as in the finer strike, and nothing that shines goes out because it is small
    function* metade(q) {
      const Nq = q.N, N = Nq >> 1, n = N * N, D4 = [0, 1, Nq, Nq + 1], P1 = new Uint32Array(n), P2 = new Uint32Array(n), P3 = new Uint32Array(n), H = new Int16Array(n).fill(NADA), nor = new Int16Array(n), dois = new Uint16Array(n), hor = q.hor.map(() => new Uint8Array(n)), de = new Int16Array(N), ate = new Int16Array(N), usa = new Uint8Array(NQ * NQ), Y = [0, 0], L = new Float64Array(72), S = new Float64Array(18), DE4 = new Int32Array(8), G2 = new Uint32Array(n * 3 >> 1); let c = 0, dg = 1;
      const olha = (p1, p3, w) => { const o = (p1 & 16383) * 3, j = c++ * 9; L[j] = DIR[o]; L[j + 1] = DIR[o + 1]; L[j + 2] = DIR[o + 2]; L[j + 3] = w; L[j + 4] = p1 >>> 23; L[j + 5] = p1 >>> 14 & 511; L[j + 6] = p3 & 2047; L[j + 7] = p3 >>> 11 & 2047; L[j + 8] = p3 >>> 22; };
      const junta = (g, d) => { for (let e = 0; e < 9; e++) S[d + e] = 0; for (let j = 0; j < c; j++) { if (g >= 0 && (Y[0] >> j & 1) !== g) continue; const w = L[j * 9 + 3]; for (let e = 0; e < 9; e++) S[d + e] += (e === 3 ? 1 : L[j * 9 + e]) * w; } };
      const palavras = d => { const w = S[d + 3], l = Math.hypot(S[d], S[d + 1], S[d + 2]) || 1, z = S[d + 2] / l, e = 0.5 / Math.sqrt(1 + z), u = cl(((S[d] / l * e + 0.5) * NQ) | 0, 0, NQ - 1), v = cl(((S[d + 1] / l * e + 0.5) * NQ) | 0, 0, NQ - 1), k = v * NQ + u; usa[k] = 1; return [(k | Math.round(S[d + 5] / w) << 14 | Math.round(S[d + 4] / w * (l * l / (w * w))) << 23) >>> 0, (Math.round(S[d + 6] / w) | Math.round(S[d + 7] / w) << 11 | Math.round(S[d + 8] / w) << 22) >>> 0]; };
      for (let y = 0; y < N; y++) {
        let a = N, z = -1; for (let x = 0, i = y * N; x < N; x++, i++) {
          const j = (y * Nq + x) * 2; let w = 0, h = 0, b = j, m = -1, br = 0; c = 0;
          for (let e = 0; e < 4; e++) { const t = j + D4[e], p2 = q.P2[t], al = p2 >>> 16 & 255; if (q.H[t] === NADA || !al) continue; const g = p2 & 0x1000000 && q.duas ? q.dois[t] * 3 : 0, u = g ? q.duas[g + 2] / 256 : 0; w += al; h += al * q.H[t]; br += al * (p2 >>> 8 & 255); if (al > m) { m = al; b = t; } DE4[c] = t; olha(q.P1[t], q.P3[t], al * (1 - u)); if (u) { DE4[c] = t; olha(q.duas[g], q.duas[g + 1], al * u); } }
          if (!w) continue; let ou = 0, wo = 0; for (let k = 0; k < c; k++) if ((q.P2[DE4[k]] ^ q.P2[b]) >>> 25) { ou |= 1 << k; wo += L[k * 9 + 3]; } if (wo > w / 2) { ou = (1 << c) - 1 - ou; m = -1; for (let k = 0; k < c; k++) if (!(ou >> k & 1) && L[k * 9 + 3] > m) { m = L[k * 9 + 3]; b = DE4[k]; } } // (of two matters, the one there is more of)
          if (x < a) a = x; z = x; H[i] = h / w; nor[i] = q.nor[b]; for (let d = 0; d < 8; d++) { const T = q.hor[d]; let t = 0; for (let e = 0; e < 4; e++) t += T[j + D4[e]] * (q.P2[j + D4[e]] >>> 16 & 255); hor[d][i] = t / w; }
          junta(-1, 0); let dupla = 0; if (ou) { Y[0] = ou; junta(0, 0); junta(1, 9); if (S[12] > 0.05 * w) dupla = 1; else junta(-1, 0); } else if (Math.hypot(S[0], S[1], S[2]) < 0.978 * w) {
            let p = 0, r = 0, f = 2; for (let k = 1; k < c; k++) if (L[k * 9 + 3] > L[p * 9 + 3]) p = k; const dot = (k, o) => L[k * 9] * L[o * 9] + L[k * 9 + 1] * L[o * 9 + 1] + L[k * 9 + 2] * L[o * 9 + 2]; for (let k = 0; k < c; k++) { const g = dot(k, p) - 0.0005 * L[k * 9 + 3]; if (g < f) { f = g; r = k; } }
            Y[0] = 0; for (let k = 0; k < c; k++) if (dot(k, r) > dot(k, p)) Y[0] |= 1 << k; junta(0, 0); junta(1, 9); if (S[12] > S[3]) { for (let e = 0; e < 9; e++) { const t = S[e]; S[e] = S[9 + e]; S[9 + e] = t; } } if (S[12] > 0.05 * w) dupla = 1; else junta(-1, 0);
          }
          const [k1, k3] = palavras(0), p2 = q.P2[b]; P1[i] = k1; P3[i] = k3; P2[i] = (p2 & 255 | Math.round(br / w) << 8 | Math.round(w / 4) << 16 | (p2 >>> 25) << 25) >>> 0; if (dupla && dg * 3 + 3 < G2.length) { const [d1, d3] = palavras(9); G2[dg * 3] = d1; G2[dg * 3 + 1] = d3; G2[dg * 3 + 2] = Math.round(S[12] / w * 256); dois[i] = dg++; P2[i] = (P2[i] | 0x1000000) >>> 0; }
        } de[y] = a; ate[y] = z; if ((y & 3) === 3) yield;
      }
      const U = []; for (let j = 0; j < NQ * NQ; j++) if (usa[j]) U.push(j); const O = q.orla; let orla = null; if (O) {
        orla = { y0: O.y0 >> 1, y1: O.y1 >> 1, z: O.z }; const vale = y => (y < O.y0 ? O.y0 : y > O.y1 ? O.y1 : y); for (const [k, f] of [['a0', 0.5], ['a1', 0.5], ['g0', 1], ['g1', 1]]) { const T = orla[k] = new Float32Array(N + 1); for (let y = 0; y <= N; y++) T[y] = (O[k][vale(2 * y)] + O[k][vale(2 * y + 1)]) / 2 * f; } for (const k of ['t0', 't1']) { const T = orla[k] = new Float32Array(N + 1); for (let y = 0; y <= N; y++) T[y] = O[k][vale(2 * y)]; }
        for (const k of ['b0', 'b1']) { const T = orla[k] = new Float32Array(N); for (let x = 0; x < N; x++) { const a = O[k][2 * x], b = O[k][2 * x + 1], m = a < -1e3 ? b : b < -1e3 ? a : (a + b) / 2; T[x] = m < -1e3 ? -1e4 : (m + 0.5) / 2 - 0.5; } } }
      return Object.assign({}, q, { N, k: q.k / 2, sobra: Math.ceil((q.sobra + 2) / 4) * 2, H, P1, P2, P3, hor, nor, de, ate, dois, duas: G2.slice(0, dg * 3), usa: Uint16Array.from(U), orla });
    }
    // ------------------------------ the light ------------------------------
    // The room stands still and the piece turns in it. What a metal sees where it looks: a broad window up on the left, the grey of the walls, a tall narrow window far on
    // the right (nothing of it at rest but a thread of light on the far slopes: it is there for the coin that tips that way), a dark floor and its warm glow. Then the lamp:
    // a lobe, tight on what the fingers wore and wide in the field; the wheel of light, the two sheaves that turn over a struck field; the shadow the relief throws.
    // All that depends only on where a grain looks is reckoned once a frame, for the directions the piece has; a grain then costs a few look-ups. Nothing is allocated here
    const TB = 1024, SALA = [new Float32Array(TB + 1), new Float32Array(TB + 1)], TOM = new Uint8Array(4352), GX = new Float32Array(256), GY = new Float32Array(256), DIR = new Float32Array(NQ * NQ * 3);
    { const S = [[[-1, 0.11], [-0.82, 0.15], [-0.62, 0.075], [-0.45, 0.062], [-0.3, 0.095], [-0.15, 0.145], [0, 0.235], [0.15, 0.39], [0.3, 0.68], [0.45, 1.12], [0.58, 1.6], [0.7, 1.4], [0.85, 0.8], [1, 0.5]],
        [[-1, 0.075], [-0.86, 0.20], [-0.74, 0.12], [-0.55, 0.05], [-0.35, 0.055], [-0.15, 0.085], [0, 0.135], [0.15, 0.20], [0.3, 0.33], [0.42, 0.72], [0.52, 1.45], [0.6, 1.85], [0.68, 1.35], [0.78, 0.60], [0.9, 0.34], [1, 0.24]]]; // (the first for what is flat, the second, darker, for what is round)
      for (let q = 0; q < 2; q++) for (let i = 0; i <= TB; i++) { const T = S[q], r = i / TB * 2 - 1; let j = 0; while (j < T.length - 2 && r > T[j + 1][0]) j++; const [a, p] = T[j], [c, z] = T[j + 1], t = (r - a) / (c - a); SALA[q][i] = Math.exp(lerp(Math.log(p), Math.log(z), sm(0, 1, t) * 0.35 + 0.65 * t)); }
      for (let i = 0; i < 4352; i++) { const t = cl(1 - Math.exp(-i / 1024 * 1.5), 0, 1), s = t <= 0.0031308 ? t * 12.92 : 1.055 * Math.pow(t, 1 / 2.4) - 0.055; TOM[i] = Math.round(4 + 248 * s); }
      for (let i = 0; i < 256; i++) { GX[i] = Math.cos(i / 255 * 2 * PI - PI); GY[i] = Math.sin(i / 255 * 2 * PI - PI); }
      for (let v = 0; v < NQ; v++) for (let u = 0; u < NQ; u++) { let a = (u + 0.5) / NQ * 2 - 1, b = (v + 0.5) / NQ * 2 - 1, q = a * a + b * b; if (q > 0.995) { const e = Math.sqrt(0.995 / q); a *= e; b *= e; q = 0.995; } const s = Math.sqrt(2 - q), o = (v * NQ + u) * 3; DIR[o] = a * s; DIR[o + 1] = b * s; DIR[o + 2] = 1 - q; } }
    const LUZ = { chave: [-0.50, -0.62, 0.60], fria: [0.72, 0.42, 0.55], ceu: [-0.42, -0.907, 0], fenda: [0.965, -0.26, 0] };
    // one face under the light of a frame, by where a grain looks. m, of a metal: 0 the room, 1 the lamp on a worn point, 2 in the field, 3 the cold light from behind (7: on a worn
    // point), 4 what the polish adds of the room, 5 and 6 how warm; f, of a thing that shines little: 0 the air, 1 the lamp, 2 the room on its sheen, 3 and 4 the lamp's lobes, 5 the cold light, broad (as tight as a metal has it, it set white sparks in the clay), 6 and 7 how warm
    const face = () => ({ m: new Float32Array(NQ * NQ * 8), f: new Float32Array(NQ * NQ * 8), som: new Float32Array(257), roda: new Float32Array(257), v: new Float64Array(18), h0: null, h1: null, df: 0 }), FA = face(), FB = face();
    const uni = (v, o) => { const l = 1 / (Math.hypot(v[o], v[o + 1], v[o + 2]) || 1); v[o] *= l; v[o + 1] *= l; v[o + 2] *= l; }, LM = 2.72; // (LM: more light than this no colour is asked to give back)
    // P.v: 0 the eye, 3 the window's way, 6 the narrow window's, 9 the lamp, 12 and 15 the half-way of the eye and the two lamps, all told in the face's own frame
    function mira(P, q) {
      const v = P.v; uni(v, 3); uni(v, 6); uni(v, 9); for (let j = 0; j < 3; j++) { v[12 + j] = v[9 + j] + v[j]; v[15 + j] += v[j]; } uni(v, 12); uni(v, 15); const vx = v[0], vy = v[1], vz = v[2], ux = v[3], uy = v[4], uz = v[5], wx = v[6], wy = v[7], wz = v[8], kx = v[9], ky = v[10], kz = v[11], ax = v[12], ay = v[13], az = v[14], bx = v[15], by = v[16], bz = v[17], vu = vx * ux + vy * uy + vz * uz, vw = vx * wx + vy * wy + vz * wz, U = q.usa, S = SALA[q.sala], S2 = SALA[1], fo = q.matte, me = q.metal, ro = q.sala, M = P.m, F = P.f;
      for (let j = 0, n = U.length; j < n; j++) {
        const c = U[j], x = DIR[c * 3], y = DIR[c * 3 + 1], z = DIR[c * 3 + 2], o = c * 8, nv = 2 * (x * vx + y * vy + z * vz), nu = x * ux + y * uy + z * uz, r = nv * nu - vu, w = nv * (x * wx + y * wy + z * wz) - vw; let a = x * ax + y * ay + z * az, b = x * bx + y * by + z * bz; a = a > 0 ? a * a : 0; b = b > 0 ? b * b : 0;
        const i = r <= -1 ? 0 : r >= 1 ? TB : ((r * 0.5 + 0.5) * TB) | 0, g = (w - 0.76) * 5.2, h = w > 0.2 ? 0.62 / (1 + g * g * g * g) + 0.13 * (w - 0.2) : 0, tr = nv * nv * 0.5 - 1, at = !ro || tr > 0.15 ? 1 : 1 + (tr - 0.15) * 0.60, e = (S[i] + h) * at, f = r > 0.05 ? 0 : r < -0.55 ? 1 : (0.05 - r) / 0.6; // (f: how much of what it sees is the floor; at: where a round thing turns away, it sees the dark cloth behind it)
        let q1 = a * -0.996682 + 1; const la = 0.00331776 / (q1 * q1); q1 = a * -0.9375 + 1; const lb = 0.0625 / (q1 * q1); q1 = b * -0.9744 + 1; const lc = 0.0256 / (q1 * q1);
        if (me) { M[o] = e; M[o + 1] = la * 1.7; M[o + 2] = lb * 0.10; M[o + 3] = lc * 0.03; M[o + 4] = (S2[i] + h * 1.5) * at - e; M[o + 7] = lc * 0.17; M[o + 5] = (0.99 + 0.20 * f) * E1; M[o + 6] = (1.015 - 0.24 * f) * E2; }
        if (fo) { const t = 0.5 + 0.5 * nu, nl = x * kx + y * ky + z * kz, di = nl > 0 ? nl * 0.80 : 0, am = 0.145 + 0.26 * t; F[o] = am; F[o + 1] = di; F[o + 2] = e; F[o + 3] = la * 1.1; F[o + 4] = lb; F[o + 5] = b * b * 0.07; F[o + 6] = (0.155 + 0.25 * t + di * 1.03) / (am + di) * E1; F[o + 7] = (0.13 + 0.28 * t + di * 0.94) / (am + di) * E2; }
      }
      const ad = ((Math.atan2(ky, kx) / (PI / 4)) % 8 + 8) % 8, d0 = Math.floor(ad) % 8, el = 64 * Math.max(0.02, kz) / Math.sqrt(Math.max(0.02, 1 - kz * kz)); P.h0 = q.hor[d0]; P.h1 = q.hor[(d0 + 1) % 8]; P.df = Math.round((ad - Math.floor(ad)) * 256);
      const fo2 = 0.82 * (0.42 + 0.58 * sm(0.08, 0.50, kz)); for (let i = 0; i <= 256; i++) { P.som[i] = 1 - fo2 * sm(el * 0.42, el * 2.3, i); const e = (GX[i & 255] * ax + GY[i & 255] * ay) / 0.15; P.roda[i] = 0.42 * Math.exp(-e * e) / 255; }
    }
    // ------------------------------ the turning ------------------------------
    // A thing with two faces, turned about its upright axis and nodding a little: not a picture squeezed, but the relief itself seen from there. Each row is walked once, from
    // the side near the eye to the far one, keeping how far it already reached: a grain is laid from there to its own far edge, and one that ends before is hidden — the nose
    // hides the cheek, the brow the eye. Before a run of grains comes the rim of the metal, down to the other face; and of a round thing (a bean, a ring) what the other side
    // shows past the edge. Then the grains of the row are lit, and then laid: each gives every place of the page exactly the share of it that it covers, counted in 256ths, so
    // that nothing jumps when the piece breathes. Small functions, whole numbers, two channels to a multiplication: a phone does this sixty times a second
    const E1 = 1024 * COR / 2047, E2 = 1024 * COR / 1023, I5 = 1 / 511, I2 = 1 / 255, MAXG = 1600;
    const GI = new Int32Array(MAXG), BN = new Int32Array(MAXG), GA = new Int32Array(MAXG), GE = new Int32Array(MAXG), GR = new Int32Array(MAXG), GV = new Int32Array(MAXG); // (the grains of a row: which, from, to, red and blue, green and how much of it there is)
    const SX = new Int32Array(MAXG), SA = new Int32Array(MAXG), SR = new Int32Array(MAXG), SE = new Int32Array(MAXG), RI = new Int32Array(MAXG), RF = new Int32Array(MAXG), RW = new Int32Array(MAXG), RE = new Int32Array(MAXG), PS = new Float32Array(MAXG), PW = new Float32Array(MAXG), PT = new Float32Array(MAXG); // (the shares of a row — from, to, how much, in which run of grains —, and of each run where its side begins, where its face, where it ends, and how wide its side is)
    const V0 = { q: null, r: null, W: 0, s: 1, xa: 0, xz: 0, tz: 0, hx: 0, x00: 0, bx: 0, by: 0, T: 0, Tb: 0, ax: 1, fr: 1, aba: false, volta: false, vem: 1, costas: false, np: 0, n: 0, mx: 0, off0: 0, dy: 0, ra: 0, rb: 0, yz: 0, ach: 1, zt: 0, mr: 1, L: 0, R: 0, nb: 0, ne: 0, nr: 0 }; let CR = 0, CV = 0;
    const poeCor = (t0, t1, t2) => { CR = TOM[t0 > 4096 ? 4096 : t0 | 0] | TOM[t2 > 4096 ? 4096 : t2 | 0] << 16; CV = TOM[t1 > 4096 ? 4096 : t1 | 0] | 0xff0000; };
    // the rim at the height z of its thickness (-1 to 1), where the outline looks to t (i: a grain of it): what the hammer closed — a barrel, dark about its middle, with the fine lines of the
    // strained metal, and the cracks of the brink running down it
    function beira(q, P, i, t, z, fr) {
      const v = P.v, nx = Math.cos(t), ny = Math.sin(t), j = ((t / (2 * PI) + 1) * 1024 & 1023) << 2, tw = q.aro[j + 1], nz = 0.30 * z + 0.52 * z * z * z + tw * 0.5, c = 1 - 0.5 * tw * tw, x0 = nx * c - ny * tw, y0 = ny * c + nx * tw, h = Math.sqrt(Math.max(0.05, 1 - nz * nz)); let x = x0 * h, y = y0 * h, n3 = nz, d = 0.06 - (x * v[0] + y * v[1] + nz * v[2]); if (d > 0) { x += v[0] * d; y += v[1] * d; n3 += v[2] * d; d = 1 / Math.hypot(x, y, n3); x *= d; y *= d; n3 *= d; } // (what turns away from the eye is seen at a graze, never from behind)
      const nu = x * v[3] + y * v[4] + n3 * v[5], p3 = q.T ? q.metalAro : q.P3[i], fo = q.T ? 0 : q.P2[i] >>> 24;
      if (fo > 127) { const nl = x * v[9] + y * v[10] + n3 * v[11], cm = q.camadas ? 0.42 + 0.58 * Math.sqrt(Math.abs(Math.sin((z + 1) * 0.5 * q.camadas * PI))) : 1, l = (0.145 + 0.13 * (1 + nu) + (nl > 0 ? nl * 0.80 : 0)) * (0.74 + 0.16 * z) * cm * fr; // (camadas: a thing folded over and over shows its folds there)
        poeCor((p3 & 2047) * l * E1 * 1.03, ((p3 >>> 11) & 2047) * l * E1, (p3 >>> 22) * l * E2 * 0.96); return; }
      const nv = 2 * (x * v[0] + y * v[1] + n3 * v[2]), r = nv * nu - (v[0] * v[3] + v[1] * v[4] + v[2] * v[5]), w = nv * (x * v[6] + y * v[7] + n3 * v[8]) - (v[0] * v[6] + v[1] * v[7] + v[2] * v[8]); let a = x * v[12] + y * v[13] + n3 * v[14], b = x * v[15] + y * v[16] + n3 * v[17]; a = a > 0 ? a * a : 0; b = b > 0 ? b * b : 0;
      const li = q.aro[j + 2], ra = q.aro[j + 3], so = (li > 0 ? z > 1 - 2 * li : li < 0 && z < -1 - 2 * li) ? 0.74 : 1, fe = ra > 0 && z > 1 - 2 * ra ? 0.20 : 1;
      const g = (w - 0.76) * 5.2, e = (SALA[q.sala][r <= -1 ? 0 : r >= 1 ? TB : ((r * 0.5 + 0.5) * TB) | 0] + (w > 0.2 ? 0.62 / (1 + g * g * g * g) + 0.13 * (w - 0.2) : 0)) * (0.56 + 0.14 * z + 0.20 * z * z) * q.aro[j] * so * fe; let q1 = a * -0.9375 + 1; const lb = 0.0625 / (q1 * q1) * 0.16; q1 = b * -0.9744 + 1; const l = (e + (lb + 0.0256 / (q1 * q1) * 0.05) * so * fe) * fr; poeCor((p3 & 2047) * l * E1, ((p3 >>> 11) & 2047) * l * E1, (p3 >>> 22) * l * E2);
    }
    // where a struck piece begins and ends in the row y of the drawing (F.L, F.R; no row: L beyond R): of all the heights of its rim, the one that reaches farthest. Its middle stands out a
    // little, as a hammered rim does
    const PANCA = 0.45;
    function contorno(F, y) {
      const Q = F.q.orla, ida = F.s > 0, A = ida ? Q.a0 : Q.a1, B = ida ? Q.a1 : Q.a0, G0 = ida ? Q.g0 : Q.g1, TA = ida ? Q.t0 : Q.t1, N = F.q.N, m = F.mr, kx = F.xa / 1048576, x0 = (F.x00 - F.xa / 2) / 1048576; let l = 1e6, r = -1e6;
      for (let j = 0; j <= m; j++) {
        const u = j / m, yy = y < Q.y1 ? (y > Q.y0 ? y : Q.y0) : Q.y1, z = (F.zt + F.Tb * G0[yy]) * u - F.Tb * G0[yy], ry = y + F.dy - z * F.by; if (ry < Q.y0 || ry > Q.y1) continue; const i = ry | 0, f = ry - i, a = A[i] + (A[i + 1] - A[i]) * f, b = B[i] + (B[i + 1] - B[i]) * f, p = z * F.bx, c = F.aba ? PANCA * F.vem * F.q.k * kx * (1 - (2 * u - 1) * (2 * u - 1)) * Math.abs(Math.cos(TA[i])) : 0;
        const e = x0 + (ida ? a : N - a) * kx + p - c, d = x0 + (ida ? b : N - b) * kx + p; if (e < l) l = e; if (d > r) r = d;
      } F.L = l * 256; F.R = r * 256;
    }
    const larg = (x, F) => (F.x00 + (F.s > 0 ? x : F.q.N - 1 - x) * F.xa) >> 12; // (where a column of the drawing falls, before its height carries it)
    // (sobe: the outline passes somewhere inside its last grain, i. A side that rises there at once, cut or folded, stands so much of a grain past the next one, j, as there is of this one — of 256 —; one
    // that rises by degrees does not. Grain by grain the edge of the cut silver, turned, was a stair)
    const sobe = (q, i, j) => { const p = q.P2[i] >>> 16 & 255, h = q.H[j]; return p > 254 || h === NADA || h < 256 ? 0 : cl((q.H[i] / h - 0.35) / 0.3, 0, 1) * p * I2; };
    // (canto: where the side of a body that is turned and nodded at once begins, in the row y, whose first grain stands in the row g of the drawing. Each row of a cut outline is a wall from the one face to
    // the other, which the nod carries over many rows of the page: this one cuts each of them at another height, and past the end of the outline there is no wall but air. The whole side, laid there too,
    // was a block with steps at the far corner. CW: how much of this holds, of one. Where the outline does not go back by degrees, but once and then no more — the end of the cord that goes round the
    // mantle —, the side goes on along the row, as everywhere)
    let CW = 0;
    function canto(F, y, g) {
      const q = F.q, r = F.r, N = q.N, H = q.H, s = F.s, up = F.by > 0 ? 1 : -1, passo = Math.abs(F.by), tb = (F.T * F.by - F.dy) * up, X = s > 0 ? q.de : q.ate; const g0 = g; let c = 1e9, salto = 0;
      for (;; g += up) {
        const x = X[g], i = g * N + x, f = g + up, fim = f < 0 || f >= N || q.ate[f] < q.de[f] || Math.abs(X[f] - x) > 24 || !q.nor[f * N + X[f]] || q.nor[f * N + X[f]] & 1; if (!q.nor[i] || q.nor[i] & 1) return -1e9; salto = Math.max(salto, (x - X[(g - g0) * up < 5 ? g0 : g - 5 * up]) * s);
        const h = ((y - g) * up - (fim ? (q.P2[i] >>> 16 & 255) * I2 - 0.5 : 0.5) - tb) * 256 / passo; let b = 0; if (h < 0 && r) for (let m = 0, t = g * N + N - 1 - x; m < 12; m++, t -= s) if (r.H[t] > b) b = r.H[t];
        if (h <= H[i] || h <= H[i + s]) { const e = larg(x, F) + F.tz + (h < -b ? -b : h) * F.xz / 1024 | 0; if (e < c) c = e; } if (fim || h <= -b) { CW = fim ? 1 : sm(0, 3, (x - X[g0]) * s - salto); break; }
      } return c - F.hx | 0;
    }
    // (is the outline round by the grain g? The last one of its row, going out, knows)
    function redonda(q, g, s) { for (let j = 0, x = g % q.N; j < 12 && x - s >= 0 && x - s < q.N && q.H[g - s] !== NADA; j++, x -= s) g -= s; return q.nor[g] & 1; }
    // a run of grains begins at x, with the grain g: what comes before it (what the other side of a round thing shows past the edge, then the rim). → how far the row has reached
    function comeca(F, y, x, X, h, prim, g) {
      const q = F.q, r = F.r, N = q.N, s = F.s, hx = F.hx, vx = FA.v[0], vy = FA.v[1]; let st = X - hx, n = F.n; const n0 = n;
      if (q.orla) { if (prim) { // (a struck piece: the rim from the one face to the other, which a nod carries over several rows of the drawing)
        st = F.L; if (F.aba) { const Q = q.orla, ida = s > 0, A = ida ? Q.a0 : Q.a1, TA = ida ? Q.t0 : Q.t1, G0 = ida ? Q.g0 : Q.g1, yy = y < Q.y1 ? (y > Q.y0 ? y : Q.y0) : Q.y1, tb = F.Tb * G0[yy], e = F.zt + tb, m = Math.min(300, Math.max(1, Math.ceil(e * F.bx * 0.9))), kx = F.xa / 1048576, x0 = (F.x00 - F.xa / 2) / 1048576, c = PANCA * F.vem * q.k * kx;
          for (let j = 1; j <= m; j++) { const u = j / m, z = e * u - tb, ry = y + F.dy - (z - e * 0.5 / m) * F.by; if (ry < Q.y0 || ry > Q.y1) continue; const i = ry | 0, t = TA[i], ct = Math.cos(t); if (ct * vx + Math.sin(t) * vy <= 0) continue; const ye = y + F.dy - z * F.by, i2 = ye < Q.y0 ? Q.y0 : ye > Q.y1 ? Q.y1 : ye | 0, a = A[i2] + (A[i2 + 1] - A[i2]) * (ye > i2 ? ye - i2 : 0); beira(q, FA, 0, t, (u - 0.5 / m) * 2 - 1, F.fr); GE[n] = (x0 + (ida ? a : N - a) * kx + z * F.bx - c * (1 - (2 * u - 1) * (2 * u - 1)) * Math.abs(ct)) * 256 | 0; GR[n] = CR; GV[n] = CV; GI[n++] = -1; } }
      } } else if (F.volta && !F.costas) {
        const RH = (r.abas || r).H, t = (q.longe ? g / N | 0 : y) * N + N - 1, lim = Math.min(240, Math.ceil(F.bx * r.alt / Math.max(0.03, F.ax)) + 2); let xo = x; for (let j = 0; j < 7 && RH[t - xo] === NADA && xo + s >= 0 && xo + s < N; j++) xo += s; if (RH[t - xo] === NADA) xo = x; else for (let j = 0; j < 7 && xo - s >= 0 && xo - s < N && RH[t - xo + s] !== NADA; j++) xo -= s;
        if (q.longe && prim && q.P2[g] >>> 25) for (let j = 0; j < 9 && xo + s >= 0 && xo + s < N && !(r.P2[t - xo] >>> 25) && RH[t - xo - s] !== NADA; j++) xo += s; // (where the wire just comes out from over the clay, its back shows a grain sooner than its face: what begins here is the clay, all of its side)
        const nada = RH[t - xo] === NADA, onde = xb => larg(xb, F) - hx - (Math.imul(RH[t - xb], F.xz) >> 10) | 0, fundo = !nada ? onde(xo) : F.by && !q.longe && redonda(q, g, s) ? X - hx : larg(xo, F) - hx | 0; // (a round thing that nods has no wall under the first grain of a row: what lies lower there the nod carried to other rows)
         let xm = -1, best = fundo; for (let j = 0, xb = xo; j < lim && xb >= 0 && xb < N; j++, xb += s) { if (RH[t - xb] === NADA) { if (q.longe && q.matte && !nada) continue; break; } const X1 = onde(xb); if (X1 < best) { best = X1; xm = xb; } } // (past the wire there may be air, and then the side of the clay)
        // (a row that begins with the silver that lies on the clay: it has its own back, and past that, deeper, may stand the side of the clay. That one first, up to where the silver's back begins: it
        // ended where the silver lay over it, and hung there torn)
        let ali = 0, inicio = 1e9; if (q.longe && prim && xm >= 0 && !nada && !(q.P2[g] >>> 25) && !(r.P2[t - xo] >>> 25) && r.P2[t - xm] >>> 25) {
          let xp = -1, bp = fundo; for (let j = 0, xb = xo; j < lim && xb >= 0 && xb < N && RH[t - xb] !== NADA && !(r.P2[t - xb] >>> 25); j++, xb += s) { const X1 = onde(xb); if (X1 < bp) { bp = X1; xp = xb; } }
          if (best < bp - 128) { let c = 0, g1 = 0; for (let xb = xm; r.P2[t - xb] >>> 25; xb -= s) { GI[n] = t - xb; cores(r, FB, F.fr, n, n + 1); c = GR[n]; g1 = GV[n] & 255; GV[n] = g1 | 0xff0000; GI[n] = -2; GE[n++] = Math.min(bp, onde(xb)); }
            GI[n] = -2; GR[n] = Math.imul(c, 200) >>> 8 & 0xff00ff; GV[n] = Math.imul(g1, 200) >>> 8 | 0xff0000; GE[n++] = bp; ali = 1; if (best < st) st = best; } best = bp; xm = xp;
        }
        if (!nada && !ali && !q.matte) { const p = (r.P2[t - xo] >>> 16 & 255) * I2, x1 = xo + s; if (p < 1 && x1 >= 0 && x1 < N && RH[t - x1] !== NADA) { const b = Math.min(fundo + (1 - p) * 2 * hx, onde(x1) - sobe(r, t - xo, t - x1) * 2 * hx) | 0; inicio = xm >= 0 && (xm - x1) * s > 0 && best < b ? best : b; } }
        const esp = X - hx - fundo, meio = 1180 * F.bx | 0, xf = xm < 0 || RH[t - xm] < 1280 ? xo : xm;
        if (q.longe && !ali && X - hx - best > meio && RH[t - xo] !== NADA && ((r.P2[t - xo] ^ q.P2[g]) >>> 25 || (r.P2[t - xf] ^ q.P2[g]) >>> 25)) { // (behind the edge of the one thing it is the other that the far side shows: of this one no more is known than that it is as thick there as everywhere)
          st -= meio; GI[n] = g; cores(q, FA, F.fr, n, n + 1); GR[n] = (GR[n] >>> 1) & 0x7f007f; GV[n] = (GV[n] >>> 1) & 0x7f | 0xff0000; GI[n] = -2; GE[n++] = st + 256; xm = -2; }
        else if (inicio < 1e9) st = Math.min(st, inicio); else if (best < st) st = best; if (xm === -1 && esp > 40 && RH[t - xo] !== NADA) xm = xo; // (the last grain of the other side is always there, be it a hair wide: the edge goes from its colour to that of this side's first. In some rows with it and in others without, it was a comb)
        if (xm >= 0) for (let xb = xm; (xb - xo) * s >= 0; xb -= s) { const i = t - xb; if (RH[i] === NADA) continue; const e = onde(xb), e0 = GE[n - 1], vao = q.longe && n > n0 && (r.P2[i] ^ r.P2[i - s]) >>> 25 ? e - e0 - 640 : 0;
          if (vao > 640) for (let j = 0, c = GR[n - 1], g1 = GV[n - 1] & 255; j < 6; j++) { const w = 226 - 28 * j; GI[n] = -2; GE[n] = e0 + vao * (j + 1) / 6 | 0; GR[n] = Math.imul(c, w) >>> 8 & 0xff00ff; GV[n++] = Math.imul(g1, w) >>> 8 | 0xff0000; } // (between the thing that lies below and the one that stands over it: the first one's own side, going into the dark under the other)
          GI[n] = i; cores(r, FB, F.fr, n, n + 1); GV[n] |= 0xff0000; GI[n] = -2; if (xb === xo) { GE[n++] = e < st + 24 ? st + 24 : e; break; } GE[n++] = e; }
        let i = q.longe || q.H[y * N + x] === NADA ? g : y * N + x; for (let j = N; !q.nor[i] && j < 4 * N; j += N) i = q.nor[i - j] ? i - j : q.nor[i + j] ? i + j : i; // (a nod begins a row a grain or two inside of the outline: whether it is cut or round there, the outline's own grain knows. Farther in there is no edge at all)
        if (esp > 40 && q.nor[i] && !(q.nor[i] & 1)) { const m = Math.min(300, Math.ceil(esp / 256)); const t = q.nor[i] * (PI / 32767); for (let j = 1; j <= m; j++) { beira(q, FA, i, t, (j - 0.5) / m * 2 - 1, F.fr); GE[n] = fundo + esp * j / m | 0; GR[n] = CR; GV[n] = CV; GI[n++] = -1; } }
      }
      if (F.vem < 1 && !q.orla) { const e = X - hx, f = F.vem; st = e - (e - st) * f | 0; for (let j = n0; j < n; j++) GE[j] = e - (e - GE[j]) * f | 0; }
      if (prim && F.by && !q.orla && !F.costas && !q.longe) { const c = canto(F, y, g / N | 0); if (c > st) st = Math.min(st + (c - st) * CW, X - hx) | 0; }
      let mx = F.mx < st ? st : F.mx; if (mx < 0) mx = 0; let k = n0; for (let j = n0; j < n; j++) { const e = GE[j]; if (e <= mx) continue; GA[k] = mx; GE[k] = e; GR[k] = GR[j]; GV[k] = GV[j]; GI[k++] = GI[j]; mx = e; } F.n = k; F.mx = mx;
    }
    // the grains of row y, when the piece does not nod
    function fila(F, y) {
      const q = F.q, N = q.N, H = q.H, s = F.s, xa = F.xa, xz = F.xz, hx = F.hx, tz = F.tz, x0 = q.de[y], x1 = q.ate[y]; let i = y * N + (s > 0 ? x0 : x1) | 0, xq = F.x00 + (s > 0 ? x0 : N - 1 - x1) * xa | 0, n = 0, mx = 0, corre = false, prim = true;
      for (let m = x1 - x0; m >= 0; m--, i = i + s | 0, xq = xq + xa | 0) {
        const h = H[i]; if (h === NADA) { corre = false; continue; } const X = (xq >> 12) + tz + (Math.imul(h, xz) >> 10) | 0, e = X + hx | 0;
        if (!corre) { corre = true; F.n = n; F.mx = mx; comeca(F, y, i - y * N, X, h, prim, i); n = F.n; mx = F.mx; prim = false; }
        if (e <= mx) continue; GI[n] = i; GA[n] = mx; GE[n] = e; n++; mx = e;
      } return n;
    }
    // A thing without a struck rim ends, above and below, somewhere inside of a place of the page: by whole rows its edge was a stair, and moved in steps, one or two in every breath.
    // (doMeio: how much there is, of 255, of the thing at the middle of its thickness, where its outline is: that line the nod carries all of it alike, by tb — and that of a thing which lies over another by
    // as much more as it lies higher. QB, QH: the grain of it that is seen there, and how high)
    let QB = -1, QH = 0;
    function doMeio(q, i, tb, yz) {
      const N = q.N, n = N * N, H = q.H, P2 = q.P2, dois = q.nivel !== 0; let m = 0;
      for (let l = dois ? 1 : 0; l >= 0; l--) { const s = l ? q.nivel * yz + tb : tb, f = Math.floor(s), u = s - f, k = i - f * N, g = k - N, a = k >= 0 && k < n && H[k] !== NADA && (!dois || P2[k] >>> 25 === 0 === (l === 1)) ? (P2[k] >>> 16 & 255) * (1 - u) : 0, b = g >= 0 && g < n && H[g] !== NADA && (!dois || P2[g] >>> 25 === 0 === (l === 1)) ? (P2[g] >>> 16 & 255) * u : 0; if (a + b > m) { m = a + b; QB = a > b ? k : g; QH = l ? q.nivel : 0; } }
      return m;
    }
    // (doFio: the wire that shows past the edge of the clay: the first grain out there that is nothing but wire, of which the clay has no part)
    function doFio(q, c, d) { const n = q.N * q.N; for (let m = 0; m < 5; m++, c -= d) { if (c < 0 || c >= n || q.H[c] === NADA) return -1; if (!(q.P2[c] >>> 24)) return c; } return -1; }
    // (quanto: and how much of the place i the grain j covers, that is seen there. off: how many rows it stands from its own; e: how far past the middle of the place it was really carried — less than
    // nothing: it falls short. There is as much of it as of the grains between which the middle of the place falls; and where it falls short, and nothing of what comes after it reaches the place, only
    // what it reaches)
    function quanto(F, i, j, off, e, tb) {
      const q = F.q, N = q.N, n2 = N * N, H = q.H, P2 = q.P2, yz = F.yz, up = F.by > 0 ? 1 : -1, d = up * N | 0, k = e < 0 ? j + d : j - d, al = P2[j] >>> 16 & 255, a2 = k >= 0 && k < n2 && H[k] !== NADA ? P2[k] >>> 16 & 255 : 0; let a = al + (a2 - al) * Math.min(1, Math.abs(e));
      if (e < 0) { let r = e; for (let m = 1, g = j + d; r < 0; m++, g += d) { if (g < 0 || g >= n2 || H[g] === NADA) { a = Math.min(a, 255 * (1 + r)); break; } const p = m + (H[g] * yz + tb - off) * up; if (p > r) r = p; } }
      const g = j - d; if (g >= 0 && g < n2 && H[g] !== NADA) { const p = (H[g] * yz + tb - off) * up; if (p > 0 && p < 1) a = Math.max(a, (P2[g] >>> 16 & 255) * p); } // (the last grain but one stands higher, and may be carried farther than the last)
      a = Math.max(a, doMeio(q, i, tb, yz)); if (e > 0) for (let m = 1, g = j + d; a < 255 && g >= 0 && g < n2 && H[g] !== NADA; m++, g += d) { const l = off - m * up; if ((l - tb - (q.nivel && !(P2[g] >>> 25) ? q.nivel * yz : 0)) * up < 0) break; if ((H[g] * yz + tb - l) * up >= 0) a = Math.max(a, P2[g] >>> 16 & 255); } // (what is thinner than the nod carries its top — the end of a cord — is there between its foot and its top as well)
      return a < 0 ? 0 : a > 255 ? 255 : a | 0;
    }
    // … and when it nods: the height carries a grain up or down as well, so that each place asks which row of the drawing shows there; past the outline, the rim (of a body, whose two
    // sides meet at the middle of its thickness, the wall goes down to there and no further: what lies lower is another thing, behind it)
    // (curto: a rim that is only a row or two thick shows the mean of itself, not now its one brink and now the other)
    function filaNod(F, y) {
      const q = F.q, N = q.N, n2 = N * N, H = q.H, s = F.s, by = F.by, yz = F.yz, np = F.np, e2 = F.T + F.Tb, off0 = F.off0, ra = F.ra, rb = F.rb; let x0 = N, x1 = -1; for (let j = Math.max(0, y - rb); j <= y - ra && j < N; j++) { if (q.de[j] < x0) x0 = q.de[j]; if (q.ate[j] > x1) x1 = q.ate[j]; }
      // (off: how many rows the height carries what is seen here. From the neighbour's, up while the metal still stands over the eye's way, or down until it does)
      let n = 0, mx = 0, corre = false, prim = true, off = off0; const o1 = y * N, up = by > 0 ? 1 : -1, curto = Math.max(0.3, 1 - 1 / Math.max(1, (F.zt + F.Tb) * Math.abs(by))), tb = F.T * by - F.dy, fim = up > 0 ? ra : rb, longe = q.longe, corpo = !q.orla, nor = q.nor; let nb = 0, so = -1, ms = 0, ne = 0, nr = 0, parte = false, novo = false, vazio = false, ux = 0;
      for (let m = x1 - x0, x = s > 0 ? x0 : x1, xq = F.x00 + (s > 0 ? x : N - 1 - x) * F.xa | 0; m >= 0; m--, x = x + s | 0, xq = xq + F.xa | 0) {
        const i0 = o1 + x | 0; let j = i0 - Math.imul(off, N) | 0, h = j >= 0 && j < n2 ? H[j] : NADA, zp = -1;
        if (h !== NADA && (h * yz + tb - off) * up >= -0.5) { for (;;) { const j2 = j - up * N | 0, h2 = j2 >= 0 && j2 < n2 ? H[j2] : NADA; if (h2 === NADA) { if (np && (q.orla || (h * yz + tb - off) * up > 0.75)) zp = 0; break; } if ((h2 * yz + tb - off - up) * up < -0.5) break; j = j2; h = h2; off = off + up | 0; } }
        else { let fora = h === NADA, jq = -1, oq = 0, eq = -1; if (fora && corpo) off = (up > 0 ? rb : ra) + up; for (;;) { if ((off - fim) * up <= 0) { j = -1; break; } off = off - up | 0; j = i0 - Math.imul(off, N) | 0; h = j >= 0 && j < n2 ? H[j] : NADA; if (h === NADA) { fora = true; continue; } const eu = (h * yz + tb - off) * up; if (corpo && eu < -0.5 && eu > eq) { eq = eu; jq = j; oq = off; } if (eu >= -0.5) { if (fora && np && q.orla) zp = 0; else if (fora && (h * yz + tb - off) * up > 0.75) { if (np) zp = 0; else if (off * up < (longe && h > 1280 ? (h - 512) * yz * up : 0)) continue; } break; } fora = false; } if (j < 0) { off = off0; if (corre) { corre = false; RE[nr++] = mx; } let a = 0, hq = 0; if (jq >= 0) { a = quanto(F, i0, jq, oq, eq, tb); hq = H[jq]; } else if (corpo) { a = doMeio(q, i0, tb, yz) | 0; jq = QB; hq = QH; }
          if (a <= 3 && so < 0) continue; const X = (xq >> 12) + F.tz + (Math.imul(hq, F.xz) >> 10) | 0, e = X + F.hx | 0; if (e > mx) { const v = Math.max(mx, X - F.hx); if (so < 0) { so = n; ms = mx; vazio = false; RI[nr] = RF[nr] = v; RW[nr] = 0; if (n && v === mx) { SX[ne] = RI[nr] = RF[nr] = ux; SE[ne] = mx; SR[ne] = nr; SA[ne] = parte ? SA[ne - 1] : 255; ne++; } } parte = true; ux = v; if (vazio) SE[ne - 1] = a > 3 ? Math.min(SE[ne - 1], v) : Math.max(SE[ne - 1], e); if (a > 3 || !vazio) { SX[ne] = a > 3 ? v : mx; SE[ne] = e; SR[ne] = nr; SA[ne++] = a > 3 ? a : 0; } vazio = a <= 3; if (a > 3) { GI[n] = jq; GA[n] = v; GE[n] = e; BN[nb++] = n++; mx = e; } } continue; } } // (nothing reaches the middle of the place: what comes nearest)
        let mist = 0, be = -1; if (corpo) { const e = (h * yz + tb - off) * up; let beira = nor[j] !== 0; if (e < 0 && !beira) { const g = j + up * N | 0, hg = g >= 0 && g < n2 ? H[g] : NADA; beira = hg === NADA || nor[g] !== 0 || (hg * yz + tb - off) * up < -1; } if (beira) { be = quanto(F, i0, j, off, e, tb); if (longe && be < 255 && e > 0 && !(q.P2[j] >>> 25)) for (let m = 1, g = j - up * N | 0, ar = false; m < 26; m++, g -= up * N) { if (g < 0 || g >= n2 || H[g] === NADA) ar = true; else if (ar) { be = 255; break; } } // (between two turns of the wire no cloth is seen: what lies under it nobody knows, and its own flank goes down to there)
          if (be < 4) { off = off0; if (corre) { corre = false; RE[nr++] = mx; } continue; } if (be > 254 && (q.P2[j] >>> 16 & 255) === 255) be = -1; } }
        if (zp === 0) { // (below the brink: the rim, and how far down it. The brink itself passes through the place: there the two share it)
          const Q = q.orla, b = Q ? up > 0 ? Q.b0[x] : Q.b1[x] : -1e4; if (b > -1e3) { const u = (b + F.zt * by - F.dy - y) * up; if (u < -0.5) zp = -1; else { zp = Math.min(1, Math.max(0, u / (F.zt + F.Tb) / (by * up))); if (u < 0.5) mist = Math.round((u + 0.5) * 256); } } else zp = Math.min(1, Math.max(0, (F.T - (off + F.dy) / by) / e2)); }
        else if ((h * yz + tb - off) * up > 1.5) { const hw = (off - tb) / yz | 0, c = j - up * N | 0, d = j + up * N | 0, pousa = longe && h > 1280 && c >= 0 && c < n2 && H[c] !== NADA && q.P2[c] >>> 25 > 0 && !(q.P2[j] >>> 25), fio = longe && q.nivel < 0 && off * up < 0 && q.P2[j] >>> 25 ? doFio(q, c, up * N | 0) : -1; if (pousa && hw < h - (corre ? 1180 : 512)) { h = H[c]; j = c; } else if (fio >= 0) { j = fio; h = H[j]; } else if (corre || pousa) { h = hw; if (corre && d >= 0 && d < n2 && H[d] !== NADA) j = d; } } // (below the brink of what has no rim, or of a thing that lies on another: its own side, at the height where the eye meets it — but where the row begins: comeca lays the whole side there. pousa: under a wire that lies on another thing there is air, and that other's own rim. And the clay that lies before the wire ends at its own outline: below it, the wire)
        const X = zp >= 0 ? (xq >> 12) + ((F.T - e2 * zp) * F.bx * 256 | 0) | 0 : (xq >> 12) + F.tz + (Math.imul(h, F.xz) >> 10) | 0, e = X + F.hx | 0;
        if (!corre) { corre = novo = true; vazio = false; F.n = n; F.mx = so < 0 ? mx : ms; comeca(F, y, x, X, zp >= 0 ? 0 : h, prim, j); const w = F.n > n ? GA[n] : F.mx; if (corpo) { if (so < 0) { RF[nr] = X - F.hx; parte = false; } RW[nr] = Math.max(0, X - F.hx - w); RI[nr] = Math.min(w, RF[nr]); if (so >= 0) { while (ne && SR[ne - 1] === nr && SX[ne - 1] >= w) ne--; if (ne && SR[ne - 1] === nr && SE[ne - 1] > w) SE[ne - 1] = w; if (X - F.hx > w) { SX[ne] = w; SE[ne] = X - F.hx; SR[ne] = nr; SA[ne++] = 0; } } }
          if (so >= 0) { const z = F.n; let k = so; while (k < n && GA[k] < w) k++; if (k > so && GE[k - 1] > w) GE[k - 1] = w; nb -= n - k; for (let c = n; c < z; c++, k++) { GI[k] = GI[c]; GA[k] = GA[c]; GE[k] = GE[c]; GR[k] = GR[c]; GV[k] = GV[c]; } F.n = k; so = -1; } // (its side lies over the places before it that its brink hardly reached: as far as it goes, they are its)
          n = F.n; mx = F.mx; prim = false; }
        if (e <= mx) continue; if (zp >= 0) { beira(q, FA, j, q.nor[j] * (PI / 32767), (1 - 2 * zp) * curto, F.fr); if (mist) { const c = CR, g = CV; beira(q, FA, j, q.nor[j] * (PI / 32767), 0.92, F.fr); GR[n] = (Math.imul(CR, 256 - mist) + Math.imul(c, mist)) >>> 8 & 0xff00ff; GV[n] = (Math.imul(CV & 255, 256 - mist) + Math.imul(g & 255, mist)) >>> 8 | 0xff0000; GI[n] = -1; } else { GR[n] = CR; GV[n] = CV; GI[n] = -1; } } else { GI[n] = j; if (corpo) { const v = Math.max(mx, X - F.hx); if (be >= 0) { if (!parte && v > RF[nr]) { SX[ne] = ux; SE[ne] = mx; SR[ne] = nr; SA[ne++] = 255; } BN[nb++] = n; } if (be >= 0 || parte) { SX[ne] = parte && so < 0 && !novo ? mx : v; SE[ne] = e; SR[ne] = nr; SA[ne++] = be >= 0 ? be : 255; parte = be >= 0; } ux = v; novo = false; } } so = -1; GA[n] = mx; GE[n] = e; n++; mx = e;
      } if (corre || so >= 0) RE[nr++] = mx; F.nb = nb; F.ne = ne; F.nr = nr; return n;
    }
    // What a row covers of each place of the page: the share of the grains that are seen there (SA), or, as far as its side reaches, that of the most covered place: the turn carries the outline along
    // the row, from the one face to the other. (And two grains farther: where the edge stands steep, the side's own beginning is softened already.) Told grain by grain, the side of a brink that hardly
    // reached a row stood there whole, a line of its own over the edge. From the last run to the first: where one ends the next goes on, and a side may reach as far as that
    // (only where something is told: all the rest of a run is whole)
    function reparte(F, out, od, dir) {
      const g = 2 * F.hx, fim = F.W - 1; let ini = fim + 1, a = F.ne, maior = 0; for (let r = 0; r < F.nr; r++) maior = Math.max(maior, RW[r]); const ate = Math.min(fim, RE[F.nr - 1] - 1 >> 8) + 1; PS.fill(-1, ate, Math.min(MAXG, ate + (maior >> 7) + 4));
      for (let r = F.nr - 1; r >= 0; r--) {
        const l = RW[r], w = (l + Math.min(l, 2 * g)) / 256, wi = w | 0, wf = w - wi, p0 = Math.max(0, RI[r] >> 8), p1 = Math.min(fim, RE[r] - 1 >> 8), lado = Math.min(RF[r] >> 8, p1 + 1), z = a; while (a > 0 && SR[a - 1] === r) a--;
        if (p1 + 1 < ini && r < F.nr - 1) PS.fill(-1, p1 + 1, ini); if (p0 < ini) { PS.fill(255, p0, Math.min(ini, p1 + 1)); PS.fill(0, p0, Math.min(ini, lado)); } for (let p = Math.max(ini, lado); p <= p1; p++) PW[p] = -1;
        for (let k = a; k < z; k++) for (let p = Math.max(p0, SX[k] >> 8); p <= p1 && p << 8 < SE[k]; p++) PW[p] = PT[p] = 0;
        for (let k = a; k < z; k++) for (let x = Math.max(p0 << 8, SX[k]), e = SE[k], p = x >> 8; p <= p1 && p << 8 < e; p++) { const f = Math.min(e, p + 1 << 8) - Math.max(x, p << 8); PT[p] += f * SA[k]; PW[p] += f; }
        for (let k = a, p = p0; k < z; k++) for (p = Math.max(p, SX[k] >> 8); p <= p1 && p << 8 < SE[k]; p++) { const c = PW[p] > 0 ? PT[p] / PW[p] : p < lado ? 0 : 255; if (p < ini || c > PS[p]) PS[p] = c; } for (let p = Math.max(ini, lado); p <= p1; p++) if (PW[p] < 0) PS[p] = 255; if (p0 < ini) ini = p0;
        if (w > 0) for (let k = a - 1, p = p0, e = lado; ; e = Math.min(p1 + 1, SE[k] + 255 >> 8)) { for (; p < e; p++) { let c = PS[p]; if (c > 254) continue; const u = PS[p + wi] * (1 - wf) + PS[p + wi + 1] * wf; if (u > c) c = u; for (let m = wi; m > 0 && c < 254; m--) if (PS[p + m] > c) c = PS[p + m]; PS[p] = c; } if (++k >= z) break; p = Math.max(p, SX[k] >> 8); }
      }
      let p = 0; const tira = e => { for (; p < e; p++) { const c = PS[p]; if (c < 0 || c > 254) continue; const i = od + Math.imul(dir, p), k = out[i], al = (k >>> 24) * c * I2 + 0.5 | 0; out[i] = al < 2 ? 0 : (al << 24 | k & 0xffffff) >>> 0; } };
      for (let r = 0, k = 0; r < F.nr; r++) { const p1 = Math.min(fim, RE[r] - 1 >> 8) + 1; p = Math.max(p, RI[r] >> 8); tira(Math.min(p1, RF[r] >> 8)); for (; k < F.ne && SR[k] === r; k++) { p = Math.max(p, SX[k] >> 8); tira(Math.min(p1, SE[k] + 255 >> 8)); } }
    }
    // the light the grains a to z of the row give back. Of a metal first (the hot road), then of things that shine little
    // (a grain of a finer strike may have two looks — the bit 24 of P2 —: dois says which of duas is the second, with its sky, its colour and its share of the place, in 256ths)
    const NAOD = new Uint16Array(1), NAOS = new Uint32Array(3);
    function cores(q, P, fr, a, z) { if (q.matte) coresMistas(q, P, fr, a, z); else coresMetal(q.P1, q.P2, q.P3, q.dois || NAOD, q.duas || NAOS, P.h0, P.h1, P.m, P.som, P.roda, P.df | 0, fr, a, z); }
    function coresMetal(P1, P2, P3, DO, DU, H0, H1, M, SOM, RODA, df, fr, a, z) {
      const dg = 256 - df | 0; for (let j = a; j < z; j++) { const i = GI[j]; if (i < 0) continue; const p1 = P1[i], p2 = P2[i], p3 = P3[i], g = (p1 >>> 23) * I5, oc = ((p1 >>> 14) & 511) * I5, o = (p1 & 16383) << 3, s = SOM[(Math.imul(H0[i], dg) + Math.imul(H1[i], df)) >> 8];
        let l = (((M[o] + g * M[o + 4]) * (0.38 + 0.62 * s) + M[o + 3] + g * M[o + 7]) * oc + (M[o + 1] * g + M[o + 2] + RODA[p2 & 255] * ((p2 >>> 8) & 255)) * s) * fr; if (l > LM) l = LM;
        GR[j] = TOM[((p3 & 2047) * M[o + 5] * l) | 0] | TOM[((p3 >>> 22) * M[o + 6] * l) | 0] << 16; GV[j] = TOM[(((p3 >>> 11) & 2047) * E1 * l) | 0] | (p2 & 0xff0000);
        if (p2 & 0x1000000) {
          const e = DO[i] * 3 | 0, q1 = DU[e], q3 = DU[e + 1], w = DU[e + 2] | 0, u = 256 - w | 0, g2 = (q1 >>> 23) * I5, o2 = (q1 & 16383) << 3; let l2 = (((M[o2] + g2 * M[o2 + 4]) * (0.38 + 0.62 * s) + M[o2 + 3] + g2 * M[o2 + 7]) * ((q1 >>> 14) & 511) * I5 + (M[o2 + 1] * g2 + M[o2 + 2] + RODA[p2 & 255] * ((p2 >>> 8) & 255)) * s) * fr; if (l2 > LM) l2 = LM;
          GR[j] = (Math.imul(GR[j], u) + Math.imul(TOM[((q3 & 2047) * M[o2 + 5] * l2) | 0] | TOM[((q3 >>> 22) * M[o2 + 6] * l2) | 0] << 16, w)) >>> 8 & 0xff00ff; GV[j] = (Math.imul(GV[j] & 255, u) + Math.imul(TOM[(((q3 >>> 11) & 2047) * E1 * l2) | 0], w)) >>> 8 | (p2 & 0xff0000);
        } }
    }
    function coresMistas(q, P, fr, a, z) {
      const P1 = q.P1, P2 = q.P2, P3 = q.P3, H0 = P.h0, H1 = P.h1, F = P.f, M = P.m, SOM = P.som, RODA = P.roda, DO = q.dois, DU = q.duas, df = P.df | 0, dg = 256 - df | 0;
      for (let j = a; j < z; j++) { const i = GI[j]; if (i < 0) continue; const p2 = P2[i], s = SOM[(Math.imul(H0[i], dg) + Math.imul(H1[i], df)) >> 8], fo = p2 >>> 25; let p1 = P1[i], p3 = P3[i], w = 0;
        for (;;) { const g = (p1 >>> 23) * I5, oc = ((p1 >>> 14) & 511) * I5, o = (p1 & 16383) << 3; let t0, t1, t2;
        if (fo) { const mk = fo / 127, k0 = (F[o + 3] * g + F[o + 4] * ((p2 >>> 8) & 255) * I2) * s, k1 = k0 * mk * 1024 * fr, kb = k1 / (1 + k1 * 0.0005); let l = ((F[o] * mk + F[o + 2] * (1 - mk) + F[o + 5]) * oc + F[o + 1] * s * mk + k0 * (1 - mk)) * fr; if (l > LM) l = LM; t0 = ((p3 & 2047) * F[o + 6] * l + kb * 0.62) | 0; t1 = (((p3 >>> 11) & 2047) * E1 * l + kb * 0.60) | 0; t2 = ((p3 >>> 22) * F[o + 7] * l + kb * 0.55) | 0; }
        else { let l = (((M[o] + g * M[o + 4]) * (0.38 + 0.62 * s) + M[o + 3] + g * M[o + 7]) * oc + (M[o + 1] * g + M[o + 2] + RODA[p2 & 255] * ((p2 >>> 8) & 255)) * s) * fr; if (l > LM) l = LM; t0 = ((p3 & 2047) * M[o + 5] * l) | 0; t1 = (((p3 >>> 11) & 2047) * E1 * l) | 0; t2 = ((p3 >>> 22) * M[o + 6] * l) | 0; }
        const c = TOM[t0 > 4096 ? 4096 : t0] | TOM[t2 > 4096 ? 4096 : t2] << 16, v = TOM[t1 > 4096 ? 4096 : t1]; if (w) { GR[j] = (Math.imul(GR[j], 256 - w) + Math.imul(c, w)) >>> 8 & 0xff00ff; GV[j] = (Math.imul(GV[j] & 255, 256 - w) + Math.imul(v, w)) >>> 8 | (p2 & 0xff0000); break; }
        GR[j] = c; GV[j] = v | (p2 & 0xff0000); if (!(p2 & 0x1000000)) break; const e = DO[i] * 3; p1 = DU[e]; p3 = DU[e + 1]; w = DU[e + 2]; if (!w) break; } }
    }
    // the edges of the thing: a grain that is only half there is weighed by what there is of it — but not where a struck piece ends (its table says where) nor where its rim shows (GI -1), be it
    // before the face or after it: there the two are joined, and those grains, drawn out by the turn, were holes through which the cloth showed, and the brink a row of dark dashes
    function beiras(F, n) { const v = FA.v, nor = F.q.nor, junta = F.volta, disco = !!F.q.orla; for (let j = 0; j < n; j++) { const g = GV[j]; let al = g >>> 16; if (al === 255) continue; if (disco) { let z = j + 1; while (z < n && GI[z] !== -1 && GV[z] >>> 16 < 255) z++; if (j === 0 || GI[j - 1] === -1 || z === n || GI[z] === -1) { while (j < z) GV[j++] |= 0xff0000; j--; continue; } } const i = GI[j], t = i < 0 ? 0 : nor[i] * (PI / 32767), d = i >= 0 && junta ? (Math.cos(t) * v[0] + Math.sin(t) * v[1]) * 16 : 0; if (d > 0) al += (255 - al) * (d < 1 ? d : 1) * F.vem | 0; const c = GR[j]; GR[j] = ((c & 255) * al * I2 | 0) | ((c >>> 16) * al * I2 | 0) << 16; GV[j] = ((g & 255) * al * I2 | 0) | al << 16; } }
    // a place of the page not wholly covered: the colour is the mean of what covers it
    const meia = (c, g) => { const a = g >>> 24; if (a < 2) return 0; const f = 255 / ((g >>> 16) / 256) / 256; return (a << 24 | Math.min(255, (c >>> 16) * f) << 16 | Math.min(255, (g & 65535) * f) << 8 | Math.min(255, (c & 65535) * f)) >>> 0; };
    const porCima = (k, v, w) => { if (!(v >>> 24)) return k; const a = k >>> 24, b = w >>> 24 > 250 ? 255 - a : Math.min(v >>> 24, 255 - a), t = a + b, m = d => ((k >>> d & 255) * a + (v >>> d & 255) * b) / t | 0; return (t << 24 | m(16) << 16 | m(8) << 8 | m(0)) >>> 0; }; // (… and over what lies there already: where the near side ends the far one goes on — w: the next place —, and the two together fill this one)
    // the grains laid in their row of the page, from place od on, dir the way it runs. pulo: a grain drawn out wider than this is a cliff — one thing standing over another, the coil
    // over the tablet —, and what is seen there is the side of the one that stands, going into the dark at its foot, never a blend of the two (nor: the outline's own grains are the foot of no
    // cliff: there the thing itself rises. Of two matters a lower step will do: it is surely another thing)
    let LL = 0, LX = 0, LC = 0, LG = 0, RB = 0, RD = null, RA = null; const media = (a, b) => (a & b) + (((a ^ b) & 0xfefefe) >>> 1); // (of two things that lie one on the other, the last cliff laid: where, and its colour — the side of a thing is one side, not a stripe for each row)
    const rasa = (i, N) => { const y = i / N | 0, x = i - y * N; return x - RD[y] < RB || RA[y] - x < RB; }; // (near its outline a round thing falls away by itself, as steep as any cliff: seen from the side that is its own flank, not the foot of another thing)
    function deita(out, od, dir, n, N, pulo, nor, P2) {
      let p = -1, c = 0, g = 0; for (let j = 0; j < n; j++) {
        let a = GA[j], e = GE[j], cr = GR[j], cv = GV[j], pr = 0, pv = 0; const a0 = a, ing = e - a > 384 && j > 0 && GI[j] >= 0 && (GI[j - 1] === -2 || GI[j - 1] >= 0 && Math.abs(GI[j] % N - GI[j - 1] % N) <= 1); // (ing: a steep side, drawn out by the turn: it goes from the colour of its foot to that of its top)
        if (ing) {
          pr = GR[j - 1]; pv = GV[j - 1]; let z = j, w = e - a; while (z < j + 2 && z + 1 < n && GI[z + 1] >= 0 && GE[z + 1] - GA[z + 1] > 384) { z++; if (GE[z] - GA[z] > w) w = GE[z] - GA[z]; }
          const t = z + 1 < n && GI[z + 1] >= 0 ? z + 1 : z, g0 = GI[j - 1];
          // (from the rim of the clay to the wire that goes out over it there is shade, as in the rows below, where comeca lays it)
          if (LL && g0 >= 0 && nor[g0] && P2[g0] >>> 25 && !(P2[GI[j]] >>> 25)) { cr = pr = Math.imul(pr, 200) >>> 8 & 0xff00ff; cv = pv = Math.imul(pv & 255, 200) >>> 8 | cv & 0xff0000; }
          else if ((w > pulo || LL && w * 1.8 > pulo && GI[j - 1] >= 0 && (P2[GI[t]] ^ P2[GI[j - 1]]) >>> 25) && GI[j - 1] >= 0 && !nor[GI[j - 1]] && !nor[GI[j]] && !(RB && rasa(GI[j], N))) { j = z; e = GE[z]; cr = GR[t]; cv = GV[t]; if (LL) { if (Math.abs(a0 - LX) < 900) { cr = media(media(cr, LC), LC); cv = media(media(cv, LG), LG); } LX = a0; LC = cr; LG = cv; } pr = (cr >>> 1) & 0x7f007f; pv = (cv >>> 1) & 0x7f | cv & 0xff0000; }
        }
        while (a < e) { const u = a >> 8; if (u !== p) { if (p >= 0) { const i = od + Math.imul(dir, p); out[i] = (g >>> 24) === 255 ? (0xff000000 | ((c >>> 8) & 0xff00ff) | (g & 0xff00)) >>> 0 : porCima(meia(c, g), out[i], out[i + dir]); } p = u; c = 0; g = 0; } const u1 = (u + 1) << 8, f = (e < u1 ? e : u1) - a | 0;
          if (ing) { const t = ((a + f / 2 - a0) * 256 / (e - a0)) | 0, w = 256 - t; c = c + Math.imul((Math.imul(pr, w) + Math.imul(cr, t)) >>> 8 & 0xff00ff, f) | 0; g = g + Math.imul((Math.imul(pv, w) + Math.imul(cv, t)) >>> 8 & 0xff00ff, f) | 0; } else { c = c + Math.imul(cr, f) | 0; g = g + Math.imul(cv, f) | 0; } a = a + f | 0; }
      }
      if (p >= 0) { const i = od + Math.imul(dir, p); out[i] = (g >>> 24) === 255 ? (0xff000000 | ((c >>> 8) & 0xff00ff) | (g & 0xff00)) >>> 0 : porCima(meia(c, g), out[i], out[i + dir]); } return p;
    }
    // The outline of the piece, softened: from the middle of one row to the middle of the next it is a straight line, and each place of the page takes the share of itself that lies inside. (A row
    // alone knows how much of a place it covers from side to side, never from top to bottom: where the edge lies almost flat, that was a stair, and the brink of the coin a comb)
    const passou = (x, a, b) => { const d = b - a; if (d < 0.01 && d > -0.01) return x > a ? x - a : 0; const p = x > a ? x - a : 0, q = x > b ? x - b : 0; return (p * p - q * q) / (2 * d); };
    // (M: of each row, 1 its first edge is a brink, 2 its last one is: the others are softened already, by how much there is of their last grain. 8: reparte told how much it covers of each place: only where its edge stands steep is there something left to do. → the first and the last place touched)
    const TOCA = [0, 0]; function apara(out, W, N, dir, s, L, R, M) {
      let c0 = W, c1 = -1; for (let y = 0; y < N; y++) {
        const v = M[y], vu = y > 0 ? M[y - 1] : 0, vd = y < N - 1 ? M[y + 1] : 0; if (!((v || vu | vd) & 3)) continue; const dita = (v | vu | vd) & 8; if (dita && !v) continue; const z = v ? y : vu ? y - 1 : y + 1, me = (L[z] + R[z]) / 512, o = y * W + dir; let ate = -1;
        for (let lado = 0; lado < 2; lado++) {
          if (!((v || vu | vd) >> lado & 1)) continue; const E = lado ? R : L; if (dita && (!vu || !vd || Math.abs(E[y - 1] - E[y]) > 1024 || Math.abs(E[y + 1] - E[y]) > 1024)) continue; const e = v ? E[y] / 256 : me, u = ((vu ? E[y - 1] / 256 : me) + e) / 2, d = ((vd ? E[y + 1] / 256 : me) + e) / 2, lo = Math.max(0, Math.floor(Math.min(u, e, d))), hi = Math.min(W - 1, Math.ceil(Math.max(u, e, d)) - 1), viz = (lado ? u > d : u < d) ? -W : W; let p0 = (passou(lo, u, e) + passou(lo, e, d)) / 2;
          for (let p = lo; p <= hi; p++) {
            const p1 = (passou(p + 1, u, e) + passou(p + 1, e, d)) / 2, c = p1 - p0, i = o + (s > 0 ? p : -p), k0 = out[i]; p0 = p1; let k = k0; if (k >>> 24 < 6) { const j = i + viz; k = j >= 0 && j < out.length ? out[j] : 0; if (k >>> 24 < 6) k = out[i + (lado ? -s : s)]; } if (!(k >>> 24)) continue;
            const al = lado ? (p <= ate ? k0 >>> 24 : 255) - c * 255 : c * 255; out[i] = al < 1.5 ? 0 : ((al > 254.5 ? 255 : al + 0.5 | 0) << 24 | k & 0xffffff) >>> 0;
          } if (hi >= lo) { if (!lado) ate = hi; const a = s > 0 ? lo : W - 1 - hi, b = s > 0 ? hi : W - 1 - lo; if (a < c0) c0 = a; if (b > c1) c1 = b; }
        }
      } TOCA[0] = c0; TOCA[1] = c1;
    }
    // Of a round thing that nods no row of the page is a row of either side: its height carries each grain aside and up or down at once. So the near side is first carried by the nod alone, column by
    // column: where each row of the page crosses it (dobra), and from there on it is a thing that only turns. The far side, where it comes round into sight, is laid under it square by square, each square
    // between four grains on the places it covers, as much of each as it takes (casca). The two share the outline, so that no cloth shows between them. (Sought grain by grain from the neighbour's, a row
    // began a place or two too soon or too late; and the far side, read along a row of its own, stood where the nod had not carried it: the edge of the bean was torn in strips)
    // fora: a point just outside of the thing stands where the outline passes, by how much there is of it there and of the next grain, at the middle of the thickness: → FX, FY, how far from its own
    // place. (Outside is a grain of which there is less than half, too: its middle is beyond the outline. With a height of its own, it hid the foot of the flank: cloth was seen through the piece)
    let FX = 0, FY = 0, DIAG = false; function fora(q, x, y) {
      const N = q.N, H = q.abas.H, P2 = q.P2, i = y * N + x, seu = x >= 0 && x < N && y >= 0 && y < N && q.H[i] !== NADA ? P2[i] >>> 16 & 255 : 0, e = x > 0 && y >= 0 && y < N && H[i - 1] !== NADA, d = x < N - 1 && y >= 0 && y < N && H[i + 1] !== NADA, u = y > 0 && H[i - N] !== NADA, b = y < N - 1 && H[i + N] !== NADA, f = 1.5 - seu * I2; FX = d ? f - (P2[i + 1] >>> 16 & 255) * I2 : e ? (P2[i - 1] >>> 16 & 255) * I2 - f : 0; FY = b ? f - (P2[i + N] >>> 16 & 255) * I2 : u ? (P2[i - N] >>> 16 & 255) * I2 - f : 0; DIAG = false;
      if (!d && !e && !b && !u) for (let c = 0; c < 4; c++) { const sx = c & 1 ? 1 : -1, sy = c & 2 ? 1 : -1, x1 = x + sx, y1 = y + sy; if (x1 < 0 || x1 >= N || y1 < 0 || y1 >= N || H[y1 * N + x1] === NADA) continue; const m = f - (P2[y1 * N + x1] >>> 16 & 255) * I2; FX = sx * m; FY = sy * m; DIAG = true; return; }
    }
    // XC, GC: where a column falls in a row of the page, and with which grain; X2, G2: the last time that it falls there, when (DUAS) it falls there twice, going up and coming down again behind a fold:
    // what the nod alone hides the turn may show. UA, UB: the columns that such a row has. (All in 256ths, whole numbers: this is asked of every grain, at every frame)
    const VAZIO = 0x7fffffff, DUAS = 0x40000000, SO = DUAS - 1; let XC = new Int32Array(0), GC = XC, X2 = XC, G2 = XC; const UA = new Int32Array(MAXG), UB = new Int32Array(MAXG);
    function dobra(F, q, mv, linhas, campo) {
      const N = q.N | 0, H = q.abas.H, H0 = q.H, P2 = q.P2, de = q.de, ate = q.ate, sx = F.s > 0 ? 1 : -1, xa = F.xa * sx | 0, x00 = F.x00 + (sx > 0 ? 0 : N - 1) * F.xa | 0, xz = F.xz | 0, yz = Math.round(F.yz * 65536) | 0, dy = Math.round((F.dy - mv) * 256) | 0, n = N * linhas, dir = yz < 0 ? -1 : 1, passo = campo < 0 ? 1 : 2, par = campo < 0 ? 0 : campo; if (XC.length < n) { XC = new Int32Array(n); GC = new Int32Array(n); X2 = new Int32Array(n); G2 = new Int32Array(n); }
      const XX = XC, GG = GC, vz = Math.imul(dir, N); XX.fill(VAZIO, 0, n); UA.fill(N, 0, linhas); UB.fill(-1, 0, linhas); let y0 = 0, y1 = N - 1; while (y0 < N && ate[y0] < de[y0]) y0++; while (y1 > y0 && ate[y1] < de[y1]) y1--;
      // (from the side near the eye to the far one: who comes first stands before the others. 0 is the row that was, 1 the one that comes)
      for (let c = y1 - y0 + 2, y = dir > 0 ? y0 : y1; c > 0; c--, y = y + dir | 0) {
        const v = y - dir | 0, ha = y >= y0 && y <= y1, hv = v >= y0 && v <= y1, a = Math.min(ha ? de[y] : N, hv ? de[v] : N), z = Math.max(ha ? ate[y] : -1, hv ? ate[v] : -1), o = Math.imul(y, N), y1q = (y << 8) - dy | 0, y0q = (v << 8) - dy | 0;
        for (let x = a, u = sx > 0 ? a : N - 1 - a | 0; x <= z; x = x + 1 | 0, u = u + sx | 0) {
          let i1 = o + x | 0, i0 = i1 - vz | 0, h1 = ha ? H[i1] : NADA, h0 = hv ? H[i0] : NADA, d1 = 0, d0 = 0; if (h1 === NADA || h0 === NADA) { if (h1 === h0) continue; // (the outline passes between the two: as in fora)
            if (h1 === NADA) { d1 = -dir * (384 - ((P2[i0] >>> 16 & 255) + (ha && H0[i1] !== NADA ? P2[i1] >>> 16 & 255 : 0))) | 0; h1 = 0; i1 = i0; } else { d0 = dir * (384 - ((P2[i1] >>> 16 & 255) + (hv && H0[i0] !== NADA ? P2[i0] >>> 16 & 255 : 0))) | 0; h0 = 0; i0 = i1; } }
          const Y1 = y1q + d1 + (Math.imul(h1, yz) >> 8) | 0, Y0 = y0q + d0 + (Math.imul(h0, yz) >> 8) | 0; let l = (Y0 < Y1 ? Y0 : Y1) + 255 >> 8; const fim = (Y0 < Y1 ? Y1 : Y0) + 255 >> 8; if (l < 0) l = 0; if (passo === 2 && (l & 1) !== par) l = l + 1 | 0; if (l >= fim) continue;
          const xq = x00 + Math.imul(x, xa) >> 12, X0 = xq + (Math.imul(h0, xz) >> 10) | 0, dx = xq + (Math.imul(h1, xz) >> 10) - X0 | 0, d = Y1 - Y0 | 0; for (; l < fim && l < linhas; l = l + passo | 0) { const k = Math.imul(l, N) + u | 0, t = (l << 8) - Y0 | 0, X = X0 + Math.imul(dx, t) / d | 0, g = (d > 0 ? t + t < d : t + t > d) ? i0 : i1; if (XX[k] !== VAZIO) { GG[k] = GG[k] ^ DUAS; X2[k] = X; G2[k] = g; continue; } XX[k] = X; GG[k] = g; if (u < UA[l]) UA[l] = u; if (u > UB[l]) UB[l] = u; }
        }
      }
    }
    // (what the row found from its place m on begins before what it had, a crest no wider than a hair that stands nearer to the eye: that stays on top, and the rest shows before it, between and past it)
    const KI = new Int32Array(MAXG), KA = new Int32Array(MAXG), KE = new Int32Array(MAXG), KR = new Int32Array(MAXG), KV = new Int32Array(MAXG);
    function porBaixo(m, n) {
      let k = 0, j = m, a = 0; for (let i = 0; i <= m; i++) { const lim = i < m ? GA[i] : 1e9;
        while (j < n && GA[j] < lim) { const b = Math.max(GA[j], a), e = Math.min(GE[j], lim); if (e > b) { KI[k] = GI[j]; KA[k] = b; KE[k] = e; KR[k] = GR[j]; KV[k++] = GV[j]; } if (GE[j] > lim) break; j++; }
        if (i < m) { KI[k] = GI[i]; KA[k] = GA[i]; KE[k] = a = GE[i]; KR[k] = GR[i]; KV[k++] = GV[i]; } }
      GI.set(KI.subarray(0, k)); GA.set(KA.subarray(0, k)); GE.set(KE.subarray(0, k)); GR.set(KR.subarray(0, k)); GV.set(KV.subarray(0, k)); return k;
    }
    function filaDobra(F, l, out, od, dir) {
      const N = F.q.N, hx = F.hx, o = l * N, fim = UB[l]; let n = 0, mx = 0, corre = false, m = 0, st0 = 0; for (let u = UA[l]; u <= fim; u++) {
        const X = XC[o + u]; if (X === VAZIO) { corre = false; continue; }
        if (!corre) {
          // (a run that begins at a fold, not at the outline: from the outline to there it comes back by the side behind the fold, column after column. Where the next column falls once, the outline
          // passes between the two, and there is the foot of that side, however steep; where none falls, the fold closes upon itself: it has no foot)
          corre = true; let v = u - 1, st = X - hx; if (GC[o + u] & DUAS) {
            let z = v = u; while (z < fim && XC[o + z + 1] !== VAZIO && GC[o + z + 1] & DUAS) { z++; if (X2[o + z] < X2[o + v]) v = z; }
            const pe = z < fim && XC[o + z + 1] !== VAZIO ? F.x00 + z * F.xa >> 12 : VAZIO; if (pe < X2[o + v]) v = z; st = Math.min(X2[o + v], pe) - hx;
          } else st = Math.min(st, (F.x00 + u * F.xa >> 12) - hx);
          if (m) { n = porBaixo(m, n); mx = GE[n - 1]; m = 0; } if (n && st < st0 - 128) { m = n; mx = 0; } st0 = st;
          // (there may be a place or two of nothing between the end of the far side and there: it takes that one's colour, and goes from it to its own; a crumb of the outline, that covers little of its place, does not count)
          if (st > mx) { mx = st; let z = -1; for (let p = (st >> 8) + 1, ate = Math.max(n > m ? GE[n - 1] + 255 >> 8 : 0, p - 5); p >= ate; p--) { const c = out[od + dir * p] >>> 24; if (c > 127) { z = p; break; } if (c > 7 && z < 0) z = p; }
            if (z >= 0) { const c = out[od + dir * z]; GI[n] = -2; GA[n] = Math.min(z << 8, st); GE[n] = mx = (z + 1) << 8; GR[n] = c & 255 | (c >>> 16 & 255) << 16; GV[n++] = c >>> 8 & 255 | 0xff0000; } }
          for (; v >= u; v--) { const e = X2[o + v] + hx | 0; if (e <= mx) continue; GI[n] = G2[o + v] & SO; GA[n] = mx; GE[n] = e; n++; mx = e; }
        }
        const e = X + hx | 0; if (e <= mx) continue; GI[n] = GC[o + u] & SO; GA[n] = mx; GE[n] = e; n++; mx = e;
      } return m ? porBaixo(m, n) : n;
    }
    // (from the colour in which the far side ends the row goes over to its own by degrees, B wide, be there one grain on the way or four: done by the wide ones alone, it was a comb, row beside row)
    function funde(n, B) {
      let z = -1, r0 = 0, v0 = 0; for (let j = 0; j < n; j++) { if (GI[j] === -2) { z = GE[j]; r0 = GR[j]; v0 = GV[j]; continue; } if (z < 0) continue; const d = GE[j] - z; if (d >= B || GA[j] > GE[j - 1]) { z = -1; continue; } const t = (d * 256 / B) | 0, w = 256 - t; GR[j] = (Math.imul(r0, w) + Math.imul(GR[j], t)) >>> 8 & 0xff00ff; GV[j] = (Math.imul(v0, w) + Math.imul(GV[j], t)) >>> 8 & 0xff | GV[j] & 0xff0000; }
    }
    // DC, DG: of each place of the page red and blue, green and share; DE, DD: where a row begins and ends; DA, DZ: the places touched in it. QP: the four points of each square
    let DC = new Uint32Array(0), DG = DC; const DE = new Float32Array(MAXG), DD = new Float32Array(MAXG), DA = new Int16Array(MAXG), DZ = new Int16Array(MAXG), QP = new Float32Array(MAXG * 8), RQ = new Float32Array(4096 * 8), RG = new Int32Array(4096);
    // abas (reckoned with the strike, not at the first nod): the squares between four grains of a face that may be seen from behind, row after row (IL: the first of each row). Of each, IX: its last corner; S: from how much of a tilt on, in 64ths: it has
    // to be steeper than the look, and as high over the outline as it is far in from it (a square of the outline itself: always); IG, IH: how it falls, which says at once whether it looks at the eye
    // (H: the heights of the grains whose middle is inside of the outline)
    function* abas(q) {
      const N = q.N, H = q.H.slice(), P2 = q.P2; for (let i = 0; i < H.length; i++) if (H[i] !== NADA && (P2[i] >>> 16 & 255) < 128) H[i] = NADA; yield; const D = new Uint16Array((N + 2) * (N + 2)), L = N + 2, k = q.k / 256, IL = new Int32Array(N + 2), IX = [], S = [], IG = [], IH = [];
      for (let y = 0; y < N; y++) { for (let x = 0, i = y * N, j = (y + 1) * L + 1; x < N; x++, i++, j++) if (H[i] !== NADA) D[j] = Math.min(D[j - 1] + 5, D[j - L] + 5, D[j - L - 1] + 7, D[j - L + 1] + 7); if ((y & 63) === 63) yield; }
      for (let y = N - 1; y >= 0; y--) { for (let x = N - 1, j = (y + 1) * L + N; x >= 0; x--, j--) if (D[j]) D[j] = Math.min(D[j], D[j + 1] + 5, D[j + L] + 5, D[j + L + 1] + 7, D[j + L - 1] + 7); if (!(y & 63)) yield; }
      for (let y = 0; y <= N; y++) { for (let x = 0; x <= N; x++) {
        const c = (y + 1) * L + x + 1, dc = D[c], dd = D[c - 1], db = D[c - L], da = D[c - L - 1]; if (!dc && !dd && !db && !da) continue; const i = y * N + x, hc = dc ? H[i] : 0, hd = dd ? H[i - 1] : 0, hb = db ? H[i - N] : 0, ha = da ? H[i - N - 1] : 0, gx = hb + hc - ha - hd >> 1, gy = hc + hd - ha - hb >> 1;
        const v = !dc || !dd || !db || !da ? 255 : Math.min(254, 66 * Math.min(Math.sqrt(gx * gx + gy * gy) * k, Math.max(ha, hb, hc, hd) * k * 5.2 / Math.min(da, db, dc, dd))) | 0; if (v > 15) { IX.push(x); S.push(v); IG.push(gx); IH.push(gy); }
      } IL[y + 1] = IX.length; if ((y & 31) === 31) yield; } return { H, IL, IX: Int16Array.from(IX), S: Uint8Array.from(S), IG: Int16Array.from(IG), IH: Int16Array.from(IH) };
    }
    // LX0, LY0, LI0: where the points of two rows stand, kept for the squares of the next (LS: which row each one is of)
    const LX0 = new Float32Array(MAXG * 2), LY0 = new Float32Array(MAXG * 2), LI0 = new Int32Array(MAXG * 2), LS = new Int32Array(MAXG * 2);
    function casca(F, r, mv, linhas, campo) {
      const N = r.N, H = r.abas.H, W = F.W, s = F.s, ax = F.xa / 4096, x00 = F.x00 / 4096, kx = -F.xz / 1024, ky = -F.yz, dy = F.dy - mv, { IL, IX, S, IG, IH } = r.abas, so = Math.min(255, Math.max(1, 64 * r.k / Math.hypot(F.bx / F.ax, F.by))) | 0, tx = -s * kx / ax; let n = 0, m = 0; if (DC.length < W * linhas) { DC = new Uint32Array(W * linhas); DG = new Uint32Array(W * linhas); }
      for (let l = 0; l < linhas; l++) { DE[l] = 1e6; DD[l] = -1e6; DA[l] = W; DZ[l] = -1; } LS.fill(-9, 0, 2 * MAXG);
      // (the point x of the row y, in its place k; the far side's own columns run against ours)
      const ponto = (x, y, k) => { const h = x >= 0 && x < N && y >= 0 && y < N ? H[y * N + x] : NADA, u = s > 0 ? N - 1 - x : x; if (h === NADA) { fora(r, x, y); if (FX && FY && !DIAG) { const m = FX * FY / (FX * FX + FY * FY), fx = FX; FX = FY * m; FY = fx * m; } LX0[k] = x00 + (u + (s > 0 ? -FX : FX)) * ax; LY0[k] = y + FY - dy; LI0[k] = -1; } else { LX0[k] = x00 + u * ax + h * kx; LY0[k] = y + h * ky - dy; LI0[k] = y * N + x; } LS[k] = y; };
      // (from the side near the eye to the far one: who comes first stands before the others)
      const vy = ky > 0 ? -1 : 1, vx = s > 0 ? -1 : 1; for (let c = 0, y = vy > 0 ? 0 : N; c <= N; c++, y += vy) for (let j = IL[y + 1] - IL[y], o = vx > 0 ? IL[y] : IL[y + 1] - 1; j > 0; j--, o += vx) {
        if (S[o] < so) continue; if (S[o] < 255 && 1 + IH[o] * ky + IG[o] * tx > 0) continue; const x = IX[o], kc = (y & 1) * MAXG + x + 1, kb = (y & 1 ^ 1) * MAXG + x + 1, kd = kc - 1, ka = kb - 1; if (LS[kc] !== y) ponto(x, y, kc); if (LS[kd] !== y) ponto(x - 1, y, kd); if (LS[kb] !== y - 1) ponto(x, y - 1, kb); if (LS[ka] !== y - 1) ponto(x - 1, y - 1, ka);
        const xa = LX0[ka], ya = LY0[ka], xb = LX0[kb], yb = LY0[kb], xc = LX0[kc], yc = LY0[kc], xd = LX0[kd], yd = LY0[kd];         let l = Math.ceil(Math.min(ya, yb, yc, yd)); if (campo >= 0 && (l & 1) !== campo) l++; if (l >= Math.max(ya, yb, yc, yd)) continue; const g = LI0[kc] >= 0 ? LI0[kc] : LI0[kd] >= 0 ? LI0[kd] : LI0[kb] >= 0 ? LI0[kb] : LI0[ka]; if (g < 0) continue;
        // (a square of the outline itself that looks away waits for the end, and goes under all: bent as they are, half of it may be seen, and through the hole it would leave the cloth is)
        const vira = S[o] === 255 && ((xc - xa) * (yd - yb) - (yc - ya) * (xd - xb)) * s <= 0; if (vira && m === RG.length) continue; const T = vira ? RQ : QP, p = (vira ? m : n) * 8; T[p] = xa; T[p + 1] = ya; T[p + 2] = xb; T[p + 3] = yb; T[p + 4] = xc; T[p + 5] = yc; T[p + 6] = xd; T[p + 7] = yd;
        if (vira) RG[m++] = g; else { GI[n++] = g; if (n === MAXG) { deitaQuadros(F, r, n, linhas, campo); n = 0; } }
      }
      if (n) deitaQuadros(F, r, n, linhas, campo); for (let j = 0; j < m; j += MAXG) { n = Math.min(MAXG, m - j); QP.set(RQ.subarray(j * 8, (j + n) * 8)); GI.set(RG.subarray(j, j + n)); deitaQuadros(F, r, n, linhas, campo); }
    }
    // (the squares found: lit, and each laid in the rows of the page that its middle line crosses, from where to where; under what is there already)
    function deitaQuadros(F, r, n, linhas, campo) {
      const W = F.W, passo = campo < 0 ? 1 : 2, W1 = W * 256 - 1; cores(r, FB, F.fr, 0, n); for (let j = 0; j < n; j++) { const c = j * 8, xa = QP[c], ya = QP[c + 1], xb = QP[c + 2], yb = QP[c + 3], xc = QP[c + 4], yc = QP[c + 5], xd = QP[c + 6], yd = QP[c + 7], cr = GR[j], cv = GV[j] | 0xff0000, fim = Math.min(Math.max(ya, yb, yc, yd), linhas); let l = Math.max(0, Math.ceil(Math.min(ya, yb, yc, yd))); if (passo === 2 && (l & 1) !== campo) l++;
        for (; l < fim; l += passo) { let lo = 1e9, hi = -1e9, x; if (ya <= l !== yb <= l) { x = xa + (xb - xa) * (l - ya) / (yb - ya); if (x < lo) lo = x; if (x > hi) hi = x; } if (yb <= l !== yc <= l) { x = xb + (xc - xb) * (l - yb) / (yc - yb); if (x < lo) lo = x; if (x > hi) hi = x; }
          if (yc <= l !== yd <= l) { x = xc + (xd - xc) * (l - yc) / (yd - yc); if (x < lo) lo = x; if (x > hi) hi = x; } if (yd <= l !== ya <= l) { x = xd + (xa - xd) * (l - yd) / (ya - yd); if (x < lo) lo = x; if (x > hi) hi = x; }
          if (lo < 0) lo = 0; if (hi > W1) hi = W1; if (!(hi > lo)) continue; if (lo < DE[l]) DE[l] = lo; if (hi > DD[l]) DD[l] = hi; let a = lo | 0; const e = hi | 0, o = l * W; if (a >> 8 < DA[l]) DA[l] = a >> 8; if (e >> 8 > DZ[l]) DZ[l] = e >> 8;
          while (a < e) { const p = a >> 8, u1 = (p + 1) << 8, i = o + p; let f = (e < u1 ? e : u1) - a | 0; a += f; const ja = DG[i] >>> 16; if (ja + f * 255 > 65280) f = (65280 - ja) / 255 | 0; if (f > 0) { DC[i] += Math.imul(cr, f); DG[i] += Math.imul(cv, f); } }
        } }
    }
    // (… and a few places that no square quite covers, between two that are whole, are theirs: a crumb of cloth in the middle of a bean)
    function tiraFila(out, od, dir, W, l) {
      let z = -9; for (let p = DA[l], i = l * W + p; p <= DZ[l]; p++, i++) { const g = DG[i], c = DC[i], o = od + dir * p; if (!g) continue; DC[i] = DG[i] = 0; if ((g >>> 24) < 255) { out[o] = meia(c, g); continue; }
        out[o] = (0xff000000 | ((c >>> 8) & 0xff00ff) | (g & 0xff00)) >>> 0; if (z < p - 1 && z > p - 9) for (let j = z + 1; j < p; j++) { const e = od + dir * j; out[e] = (out[e] >>> 24 > 60 ? out[e] | 0xff000000 : out[od + dir * z]) >>> 0; } z = p; }
    }
    // q, r: the bakes of the two faces (r may be missing); a: the turn (within a quarter of one from the face q: beyond it the caller gives the other face); b0: the nod; out: a
    // Uint32Array of W × N (W: N + 2 margem(q, r)), what is not the thing left clear. o.sobra: so many rows more above it and as many below (out: W × (N + 2 sobra(q, r)): an even number), for a
    // piece that nods: its rim goes past the rows of its face, and without them the coin was cut flat there
    // → { sx, sy, sh, x0, x1 }: how the page draws it: x' = sx x, y' = sh x + sy y, about the middle; the columns that were touched. o.campo: 0 or 1, only the even rows or the odd
    // ones, of a picture that is made in two times (o.orla: { L, R, M }, three rows of numbers that whoever asks keeps from the one to the other)
    const SAI = { sx: 1, sy: 1, sh: 0, dy: 0, x0: 0, x1: 0 }, ORLA = { L: new Float32Array(MAXG), R: new Float32Array(MAXG), M: new Uint8Array(MAXG) }, LARGO = 1.35, margem = (q, r) => Math.ceil((Math.max(q.alt, -q.baixo, r ? r.alt : 0, r ? -r.baixo : 0) + q.T + 0.5) * q.k * 0.92) + 2, sobra = (q, r) => Math.max(q.sobra, r ? r.sobra : 0);
    function vira(q, r, a, b0, out, W, o) {
      const F = V0, N = q.N, k = q.k, ca = Math.max(0.0005, Math.cos(a)), sa = Math.sin(a), b = b0 * ca, cb = Math.cos(b), sb = Math.sin(b), g = Math.min(1 / ca, LARGO), ax = ca * g, bx = Math.abs(sa) * g * k, by = -sb / (ca * cb) * k, L0 = o && o.luz || LUZ.chave, v = FA.v;
      // (the room, told in the frame of each face)
      v[0] = 0; v[1] = 0; v[2] = 1; for (let j = 0; j < 3; j++) { v[3 + j] = LUZ.ceu[j]; v[6 + j] = LUZ.fenda[j]; v[9 + j] = L0[j]; v[15 + j] = LUZ.fria[j]; } uni(v, 15); for (let j = 0; j < 18; j += 3) { if (j === 12) continue; const x = v[j], y = v[j + 1], z = v[j + 2], y1 = y * cb + z * sb, z1 = z * cb - y * sb; v[j] = x * ca - z1 * sa; v[j + 1] = y1; v[j + 2] = x * sa + z1 * ca; }
      // (it nods from here on: later, its wall came out whole at once, above or below, a tick of the edge twice in every breath)
      const nod = Math.abs(by) > 0.012, costas = nod && !!r && q.redondo && !q.longe, volta = costas || !!(r && r.corpo && bx > 0.001 * k); if (volta) for (let j = 0; j < 18; j += 3) { FB.v[j] = -v[j]; FB.v[j + 1] = v[j + 1]; FB.v[j + 2] = -v[j + 2]; } mira(FA, q); if (volta) mira(FB, r);
      const campo = o && o.campo >= 0 ? o.campo : -1, passo = campo < 0 ? 1 : 2, mv = o && o.sobra || 0, linhas = N + 2 * mv, { L, R, M } = o && o.orla || ORLA; if (passo === 1) out.fill(0); SAI.sx = 1 / g; SAI.sy = cb; SAI.sh = sa * sb / (g * ca);
      // (xa: a step of the drawing, in 2^20ths of a place; xz: what a unit of height carries a grain; tz: the half of the thickness)
      F.q = q; F.r = r; F.W = W; F.s = sa >= 0 ? 1 : -1; F.T = q.T; F.Tb = r ? r.T : q.T; F.fr = o && o.forca || 1; F.ax = ax; F.bx = bx; F.by = nod ? by : 0; F.ach = q.orla ? 1 - 0.55 * sm(0.80, 1.32, Math.abs(a)) : 1; F.yz = F.by * F.ach / 256; F.zt = q.T + (q.orla ? q.orla.z * F.ach : 0); F.mr = q.orla ? Math.min(40, 1 + Math.ceil((F.zt + F.Tb) * 1.15 * Math.max(Math.abs(F.by), F.T && bx > 0.01 ? bx * 0.4 : 0))) : 1; F.xa = Math.round(ax * 1048576) | 0; F.xz = Math.round(bx * F.ach * 1024) | 0; F.tz = Math.round(q.T * bx * 256) | 0; F.hx = Math.round(ax * 128) | 0; F.x00 = (Math.round((W / 2 - N / 2 * ax) * 1048576) + (F.xa >> 1)) | 0; F.aba = q.T > 0 && bx > 0.01; F.volta = volta; F.costas = costas; F.vem = Math.min(1, bx / (0.08 * k)); // (vem: what a piece shows of its thickness beyond that thickness itself — the barrel of its rim, a far side a little larger than the near one — comes in by degrees as it leaves the flat: all at once, its edge ticked by one to three places whenever a finger brought it past the middle)
      // (the mean plane of the piece moves as one: by whole rows here, and by what is left of a row — dy — when the page lays the drawing down. Rounded away, it was a tick at each row, in a piece that hardly breathes)
      const tb = (q.T + q.plano * F.ach) * by; F.off0 = nod ? Math.round(tb) | 0 : 0; SAI.dy = tb - F.off0; F.dy = nod ? SAI.dy : 0;
      if (nod) { const so = Math.round((q.alt * F.ach + q.T) * by - F.dy), d = Math.round((q.T ? Math.min(q.baixo, -F.Tb * 1.15) : q.baixo) * by - F.dy); F.ra = Math.min(so, d, 0) - (q.orla ? 0 : 1) | 0; F.rb = Math.max(so, d, 0) + (q.orla ? 0 : 1) | 0; F.np = q.T ? Math.ceil((q.T + F.Tb) * Math.abs(by)) | 0 : 0; }
      LL = q.longe; LX = -99999; RB = q.redondo ? Math.round(3 * k) : 0; RD = q.de; RA = q.ate; const s = F.s, dir = s > 0 ? 0 : W - 1, pulo = q.redondo && !q.longe ? 1e9 : Math.round(1970 * bx * F.ach / k), disco = !!q.orla; let c0 = W, c1 = -1;
      if (costas) { dobra(F, q, mv, linhas, campo); casca(F, r, mv, linhas, campo); }
      for (let l = campo === 1 ? 1 : 0; l < linhas; l += passo) {
        const od = l * W, y = l - mv; if (passo === 2) out.fill(0, od, od + W); M[l] = 0; if (!nod && (y < 0 || y >= N || q.ate[y] < q.de[y])) continue; if (disco) { contorno(F, y); if (F.R - F.L < 32) continue; } if (costas) { const tem = DD[l] > DE[l]; if (tem) tiraFila(out, od + dir, s, W, l); const n = filaDobra(F, l, out, od + dir, s); if (!n && !tem) continue; let p0 = DA[l], p1 = DZ[l]; L[l] = DE[l] - F.hx; R[l] = DD[l]; if (n) { cores(q, FA, F.fr, 0, n); for (let j = 0; j < n; j++) GV[j] |= 0xff0000; funde(n, 290 * k | 0); p0 = Math.min(p0, GA[0] >> 8); p1 = Math.max(p1, deita(out, od + dir, s, n, N, pulo, q.nor, q.P2)); L[l] = Math.min(L[l], GA[0]); R[l] = Math.max(R[l], GE[n - 1]); } M[l] = 7; c0 = Math.min(c0, s > 0 ? p0 : W - 1 - p1); c1 = Math.max(c1, s > 0 ? p1 : W - 1 - p0); continue; }
        let n = nod ? filaNod(F, y) : fila(F, y); if (!n) continue;
        if (disco) { const R1 = F.R | 0; while (n > 1 && GA[n - 1] >= R1) n--; GE[n - 1] = R1; L[l] = F.L; R[l] = F.R; M[l] = 3; } // (it ends where its table says, not at the last grain that was found)
        else { const a0 = GI[0] < 0 ? 255 : q.P2[GI[0]] >>> 16 & 255, a1 = GI[n - 1] < 0 ? 255 : q.P2[GI[n - 1]] >>> 16 & 255; L[l] = GA[0] + (255 - a0) * (GE[0] - GA[0]) * I2; R[l] = GE[n - 1] - (255 - a1) * (GE[n - 1] - GA[n - 1]) * I2; M[l] = (GI[0] < 0 ? 1 : 0) | (GI[n - 1] < 0 ? 2 : 0) | (nod && F.ne ? 12 : 4); }
        cores(q, FA, F.fr, 0, n); if (nod) for (let c = 0; c < F.nb; c++) GV[BN[c]] |= 0xff0000; beiras(F, n); const p1 = deita(out, od + dir, s, n, N, pulo, q.nor, q.P2), p0 = GA[0] >> 8, d0 = s > 0 ? p0 : W - 1 - p1, d1 = s > 0 ? p1 : W - 1 - p0; if (nod && F.ne) reparte(F, out, od + dir, s); if (d0 < c0) c0 = d0; if (d1 > c1) c1 = d1; }
      if (campo) { apara(out, W, linhas, dir, s, L, R, M); if (TOCA[0] < c0) c0 = TOCA[0]; if (TOCA[1] > c1) c1 = TOCA[1]; }
      SAI.x0 = c0; SAI.x1 = c1; return SAI;
    }
    // a face at rest, or tipped a little: straight from its own drawing. out: N × N
    const acende = (q, a, b, out, o) => vira(q, null, a, b, out, q.N, o);

    // ------------------------------ the head ------------------------------
    // A head looks to the right in a frame of a hundred: the brow near (65, 38), the chin near (67, 71), the ear near (44, 49). First the great volumes, then the
    // line of the profile, then the lids, the wing of the nose, the lips, the ear; then the hair, lock over lock. t: the numbers of the person (G.Cunho.traco and a
    // few more); each of them moves the line and the volumes together
    const cru = { fem: 0, id: 45, tex: 1, calvo: 0, barba: 0, testa: 0, arcada: 0, ponte: 0, nariz: 0, ponta: 0, labios: 0, queixo: 0, mandibula: 0, longo: 0, cranio: 0, orelha: 0, gordo: 0, macas: 0, fundo: 0, olho: 0, asa: 0, pent: 0 };
    // desde: the age at which this hand begins to cut the years
    function perfil(t, desde) {
      const f = t.fem, velho = cl((t.id - (desde || 46)) / 28, 0, 1), moco = cl((29 - t.id) / 10, 0, 1), L = y => y + (y - 41) * 0.06 * t.longo - (y > 41 ? (y - 41) * (f * 0.080 + moco * 0.018 * (1 - f)) : 0);
      const bx = 65.4 + t.arcada * 1.9 * (f ? 0.45 : 1) - f * 1.1 - moco * 0.5, gr = Math.max(0, t.nariz), nx = 72.4 + t.nariz * (1 - 0.20 * Math.abs(t.nariz)) * (f ? 1.7 : 2.0) - f * 2.0 - moco * 0.7 + velho * 0.5, ny = L(54.3 + t.nariz * 0.6 + gr * 0.25 - t.ponta * 1.4 + velho * 1.1 - f * 1.1), pb = t.ponte * 1.7 - f * 0.65, la = t.labios * (f ? 0.42 : 0.95) - f * 0.20 - velho * 0.9 * (f ? 0.9 : 1), qx = 67.2 + t.queixo * (f ? 1.5 : 2.4) - f * 2.2 - moco * 0.5 + velho * 0.5, tx = t.testa * 1.6 + f * 0.5 + moco * 0.3, go = Math.max(0, t.gordo), pa = velho * 1.1 + go * 1.8, nf = f * 2.0 + moco * (1 - f) * 0.9;
      const frente = [[45, 13], [52, 15], [57.8 + tx * 0.4, 19.5], [61.7 + tx * 0.8, 25.4], [64.0 + tx, 31.2], [lerp(65, bx, 0.75) + tx * 0.35, 35.6], [bx, 38.4], [64.8 + pb * 0.75 + (bx - 65.4) * 0.35, 41.3], [66.2 + pb + t.nariz * 0.4, L(44.8)], [lerp(66.2 + pb, nx, 0.45) + pb * 0.42 + t.nariz * 0.15, L(49.1)], [nx - 0.60 - gr * 0.12, ny - 2.15 - gr * 0.3], [nx, ny - 0.35], [nx - 0.22, ny + 1.15 + gr * 0.1], [nx - 1.60 - gr * 0.2, ny + 2.25 + gr * 0.2], [69 + t.nariz * 0.8 - f, L(57) + velho * 0.4 + gr * 0.4], [67.1 - f * 0.5, L(57.3), 1], [67.3 + la * 0.25 - f * 0.55, L(59)], [68.5 + la - f * 0.35, L(60.9)], [68.3 + la * 0.9 - f * 0.35, L(62.1)], [66.9 - f * 0.5, L(62.65), 1], [67.9 + la - f * 0.5, L(64)], [67.7 + la * 0.9 - f * 0.5, L(65.4)], [65.9 + (qx - 67.2) * 0.3 - f * 0.45, L(67.7)], [qx + 0.1, L(71)], [qx - 0.35 - f * 0.25, L(73.8)], [qx - 3.4 + f * 0.6, L(76.7) - f * 0.3], [59.2, L(78.2) + pa * 0.8 - f * 0.6], [55.6 + pa * 0.7 - f * 0.4, L(81.0) + pa], [55.6 + go * 1.4 + velho * 0.8 - f * 0.7, 85.0], [57.4 + go - f * 0.6, 89], [61.8 + go * 0.5, 93], [68, 98], [74, 108, 1]];
      // (the back of the head: a skull is nearly as deep, from the brow to the nape, as it is high)
      const c = t.cranio * 0.9 + 1.6; const nuca = [[16, 108, 1], [24, 95], [28.8 + nf - go, 85], [30.4 + nf - go, 78.6], [30.2 + nf - go * 1.2, 72.6], [27 + nf * 0.6, 66], [22.7 - c * 0.5, 59], [19.7 - c, 48], [20.2 - c, 36.5], [24.2 - c * 0.7, 26], [32, 17 - c * 0.3]];
      const corte = [[-40, 72, 1], [22, 77.6, 1], [30, 83.4], [38.6, 88], [47.6, 90.2], [56, 89.8], [63.4, 87.4, 1], [120, 60, 1], [120, -40, 1], [-40, -40, 1]]; // (where the neck is cut: one clean curve)
      return { L, velho, moco, bx, nx, ny, qx, la, go, cr: c, frente, nuca, corte, todo: frente.concat(nuca) };
    }
    // the bare head: b, a bench whose window is in the head's own frame; q: how the hand of this people works — { alto: how high, seco: how dry the cuts }
    function* rosto(b, t, F, q) {
      const { H, N, n, k } = b, L = F.L, f = t.fem, vl = F.velho, go = F.go, mo = F.moco; const d = yield* dentro(b, F.todo, 16), dt = yield* dentro(b, F.corte, 4); const IN = new Float32Array(n), V0 = new Float32Array(n);
      // (half a head cut down its middle: the line of the profile is where it is thinnest, and from there it rises toward the ear, the nose and the mouth lower than the cheek. It leaves the
      // field by a short shoulder, never by a wall)
      for (let i = 0; i < n; i++) { const D = d[i]; if (D <= 0) continue; IN[i] = cl(D / 1.6, 0, 1); const e = Math.min(1, D / (15.5 + 1.5 * sm(56, 66, PX(b, i)))); V0[i] = e * (2 - e); }
      yield; yield* macio(b, V0, 1.0);
      for (let i = 0; i < n; i++) { const w = cl(d[i] / 1.7, 0, 1); H[i] = d[i] <= -0.2 ? 0 : 1.25 * Math.sqrt(1 - (1 - w) * (1 - w)) + 5.9 * V0[i]; if (dt[i] < 4) IN[i] *= cl(dt[i] / 1.2, 0, 1); } yield;
      const M = (x, y, rx, ry, a, h) => monte(b, x, L(y), rx, ry, a, h, IN);
      // the skull, the bosses of the forehead, the temple's hollow behind the brow
      M(37, 33, 22, 20, 0, 1.5); M(58, 28.5, 8, 9, 0.3, 0.55 + 0.25 * t.testa + 0.35 * f); M(52.6, 37.4, 4.6, 6.6, 0.2, -0.85 - 0.75 * vl + 0.25 * f); yield;
      // the cheekbone: a long ridge that comes down from the ear to the wing of the nose; the plane of the cheek under it, hollow in the lean; the mass of the jaw before the ear; the muzzle; the chin
      const ma = 1 + 0.45 * t.macas; risco(b, [[45.5, L(47.4)], [50, L(48.6)], [55, L(50.9)], [59.6, L(54.6)]], [3.4, 4.2, 4.4, 3.0], (i, u, s) => { H[i] += (0.95 - 0.27 * f + 0.2 * vl) * ma * colina(u) * sm(0, 0.3, s) * sm(1, 0.72, s) * IN[i]; });
      M(48.6, 63.6, 5.2, 8.2, -0.2, 0.62 + 0.5 * t.mandibula - 0.42 * f + 0.3 * go); M(55.2, 60.6, 4.0, 7.2, 0.45, -0.62 - 0.85 * vl + 0.8 * go + 0.38 * f - 0.25 * t.macas); if (f) M(57.6, 55.6, 5.0, 4.6, 0.3, 0.34 * (1 - vl)); yield;
      M(62.6, 61.6, 6.2, 6.6, 0, 0.42); M(F.qx - 3.2 - f * 0.2, 71.4, 4.4 - f * 0.7, 4.0 - f * 0.6, 0.1, 1.0 + 0.35 * t.queixo - f * 0.22);
      // the socket: under the brow, deepest by the bridge, and it comes up into the cheek without an edge
      const fu = 1 + 0.3 * t.fundo + 0.25 * vl - 0.12 * f; M(62.8, 43.0, 3.2, 3.8, 0.1, -1.25 * fu); M(57.8, 43.4, 6.2, 3.7, -0.10, -1.05 * fu); M(65.6, 49.6, 1.9, 6.4, -0.42, -0.55); M(F.nx - 3.7, L(50.6), 1.3, 5.6, -0.55, 0.34); M(F.nx - 2.3, F.ny - 0.2, 2.3, 2.1, 0, 0.55); yield;
      // the brow: the forehead's own shelf, that breaks over the socket and goes down behind into the temple; its hairs
      const ar = 1 + 0.4 * t.arcada - f * 0.55; const sob = [[F.bx + 0.2, 39.7], [F.bx - 2.4, 38.3], [59.4, 37.7 + vl * 0.5], [55.4, 39.3 + vl * 1.0], [52.2, 42.8 + vl * 0.6]];
      risco(b, sob, [2.2, 3.4, 3.4, 2.8, 1.4].map(w => w * (1 - f * 0.15)), (i, u, s) => { const e = u < 0 ? (1 + u) * (1 + u) * (1 - 2 * u) : u < 0.7 ? Math.pow(1 - (u / 0.7) ** 2, 1.1) : 0; H[i] += (1.15 - 0.5 * s) * ar * e * IN[i]; });
      if (q.pelo !== 0) for (let j = 0; j < 9; j++) { const s = j / 8, x = lerp(F.bx - 1.8, 54.4, s), y = 38.5 - Math.sin(s * PI * 0.8) * 1.3 + s * 1.9 + vl * 0.6; risco(b, [[x + 0.9, y + 0.6], [x - 0.2, y - 0.5], [x - 1.7, y - 0.8 + s * 0.6]], [0.16, 0.38, 0.1], (i, u) => { H[i] -= (0.24 - f * 0.11) * colina(u) * IN[i]; }); } yield;
      yield* olho(b, t, F, q);
      // the wing of the nose, the groove that goes round it, the nostril
      const as = 1 + 0.22 * t.asa - f * 0.16; M(67.2 - f * 0.4, F.ny + 0.3 - (F.ny - L(54.6)) * 0.4, 1.9 * as, 1.6 * as, 0.3, 1.25);
      risco(b, [[67.0, L(57.5)], [65.0 - t.asa * 0.4, L(56.8)], [64.1 - t.asa * 0.5, L(54.4)], [65.0, L(52.3)], [66.4, L(51.0)]], [0.35, 0.75, 0.9, 0.7, 0.15], (i, u) => { H[i] -= 0.72 * colina(u) * IN[i]; });
      risco(b, [[67.6, L(56.6)], [69.1, L(56.0)], [F.nx - 2.0, F.ny + 1.1]], [0.3, 0.58, 0.3], (i, u) => { H[i] -= 1.0 * colina(u) * IN[i]; }); yield;
      // the mouth: two quiet rolls that lose themselves in the corner, the cut between them, the hollow under the lower one
      const lb = (1 + 0.3 * t.labios + f * 0.34) * (1 - 0.5 * vl), cx = 60.9 - (t.boca || 0) * 0.7 + f * 0.9, my = L(62.75);
      M(65, 59.6, 2.6, 2.4, 0.1, 0.25);
      risco(b, [[69.4 + F.la, L(60.9)], [67.2, L(60.65)], [64.6, L(61.35)], [cx + 0.6, my + 0.1]], [1.2, 1.3 * lb, 1.0 * lb, 0.25], (i, u, s) => { H[i] += 0.78 * lb * (1 - s * 0.7) * Math.pow(1 - u * u, 0.9) * IN[i]; });
      risco(b, [[68.8 + F.la, L(64.35)], [66.5, L(64.7)], [64, L(64.35)], [cx + 0.8, my + 0.5]], [1.2, 1.5 * lb, 1.2 * lb, 0.25], (i, u, s) => { H[i] += 0.95 * lb * (1 - s * 0.7) * Math.pow(1 - u * u, 0.9) * IN[i]; });
      risco(b, [[68.6, L(62.65)], [65.8, L(62.7)], [63.2, L(62.95)], [cx, my + 0.15], [cx - 0.9, my + 0.5 + vl * 0.7]], [0.38, 0.46, 0.44, 0.38, 0.15], (i, u, s) => { H[i] -= 1.0 * colina(u) * (1 - 0.3 * s) * cl(d[i] / 0.7, 0, 1); });
      M(cx - 1.4, 63.5, 2.0, 2.9, 0.2, -0.30); M(64.6, 67.7, 3.0, 1.4, 0.05, -0.55 + f * 0.1); yield;
      // the fold from the wing to beside the mouth: nobody has it under thirty-five; then a cut on the side of the lip and the cheek's roll on the other
      const su = 0.95 * vl + 0.3 * go + cl((t.id - 35) / 14, 0, 1) * (0.34 - f * 0.10); if (su > 0) risco(b, [[64.4, L(55.6)], [62.0, L(57.4)], [59.2, L(60.8)], [57.8, L(65.0)], [58.0, L(69)]], 4.2, (i, u, s) => { const x = u * 4.2; H[i] += su * (x < 0 ? -0.62 * Math.exp(-((x / 1.9) ** 2)) : 1.0 * Math.exp(-(((x - 1.7) / 1.5) ** 2)) - 0.62 * Math.exp(-((x / 0.6) ** 2))) * sm(0, 0.30, s) * sm(1, 0.45, s) * IN[i]; });
      // the neck: it begins under the edge of the jaw, which stands clear from the chin to its angle under the ear and there goes into the neck without a line
      { const J = linha([[69, L(77.4) + go], [62.6, L(77.7) + go], [57.4, L(76.7) + go * 1.4 + vl * 0.5 - f * 0.4], [52.0 + f * 0.4, L(73.8) + go * 1.2 + vl * 0.6 - f * 1.3], [47.9 - t.mandibula * 0.8 + f * 0.8, L(69.4) - f * 2.0], [45.9 - t.mandibula * 0.8 + f * 0.7, L(64.6) - f * 1.7], [44.6 + f * 0.4, L(58.6) - f], [43.6, L(53)]], false, 0.6), fdo = rampa([2.3, 2.5, 2.6, 2.4, 1.9, 1.15, 0.5, 0]), mol = rampa([0.9, 0.9, 1.0, 1.4, 2.3, 3.4, 4, 4]), a = f ? 0.80 : 1; let B = null; for (let j = 0, m = J.length / 2; j < m; j += 8) { B = perto(b, J, 13, false, j, j + 8, B); yield; }
        for (let y = B.y0; y <= B.y1; y++) for (let i = y * N + B.x0, z = y * N + B.x1; i <= z; i++) { if (b.E[i] !== B.e || d[i] <= 0) continue; const s = b.S[i] < 0 ? Math.sqrt(b.D[i]) : -Math.sqrt(b.D[i]), T = b.T[i], w = mol(T); if (s <= -w) continue; const D = Math.sqrt(b.D[i]); H[i] -= fdo(T) * a * (1 - 0.35 * go) * sm(-w * 0.7, w, s) * sm(13, 2.5, D) * cl(d[i] / 4, 0, 1); } } yield;
      M(53, 84, 7, 9, 0, -1.0 * (f ? 0.8 : 1)); // (the throat, lower than the nape)
      risco(b, [[38.6, 56], [41.2, 65], [46.0, 77.5], [54.2, 90.6]], [0.6, 3.4, 3.8, 2.4], (i, u, s) => { H[i] += (f ? 0.48 : 1.15) * (1 - 0.4 * go) * (1 - 0.35 * mo) * colina(u) * sm(0, 0.3, s) * IN[i]; });
      M(52.0, 83, 2.6, 6.4, -0.5, -0.55 + 0.4 * go); if (!f) M(56.4 + go, 83.6, 1.8, 2.5, 0, (0.62 - go * 0.4) * (1 - 0.5 * mo)); yield;
      yield* anos(b, t, F, IN); { yield; const s = palavra('pele' + t.id + t.nariz + t.queixo) % 977; for (let i = 0; i < n; i++) { if (IN[i] > 0) H[i] += IN[i] * (0.10 * grao(PX(b, i) * 0.21 + 30, PY(b, i) * 0.21 + 30, s) + 0.035 * grao(PX(b, i) * 0.7 + 30, PY(b, i) * 0.7 + 30, s + 1)); if (i % 20000 === 19999) yield; } } yield; // (a hand cut it: no skin is a perfect curve)
      // (the cut of the neck: a brink a little raised, then down to the field)
      for (let i = 0; i < n; i++) { if (dt[i] >= 4) continue; const w = cl(dt[i] / 1.9 + 0.1, 0, 1); H[i] = (H[i] + 0.35 * Math.exp(-(((dt[i] - 1.9) / 0.7) ** 2)) * IN[i]) * Math.sqrt(1 - (1 - w) * (1 - w)); d[i] = Math.min(d[i], dt[i]); } yield;
      return d;
    }
    // the eye, seen from the side as the old dies cut it: the globe between two lids that meet behind; the upper one a roll with its fold, the lower finer
    function* olho(b, t, F, q) {
      const { H, k, n } = b, f = t.fem, vl = F.velho, g = 0.96 + 0.07 * (t.olho || 0) + f * 0.05 + F.moco * 0.02, X = x => 60 + (x - 60) * g + (F.bx - 65.4) * 0.4 - t.fundo * 0.25, Y = y => 44.3 + (y - 44.3) * g, p = (x, y, c) => (c ? [X(x), Y(y), 1] : [X(x), Y(y)]);
      // (the opening: a wedge, its point behind, open toward the nose, where the ball itself is the edge)
      const A = p(55.9, 45.7), P1 = p(58.0, 43.5 + vl * 0.35), P2 = p(60.6, 42.55 + vl * 0.35), P3 = p(62.8, 43.0), Q1 = p(62.4, 45.9), Q2 = p(59.7, 46.5), cx = X(60.2), cy = Y(44.4), S0 = Float32Array.from(H);
      const bola = i => 1.30 * Math.sqrt(Math.max(0, 1 - ((PX(b, i) - cx) / (4.9 * g)) ** 2 - ((PY(b, i) - cy) / (4.2 * g)) ** 2)); // (the ball: it stands low in its socket)
      const da = yield* dentro(b, [[A[0], A[1], 1], P1, P2, [P3[0], P3[1], 1], p(63.35, 44.35), [Q1[0], Q1[1], 1], Q2], 3, 0.4);
      for (let i = 0; i < n; i++) { if (da[i] < -0.3) continue; H[i] = lerp(H[i], S0[i] - 0.30 + bola(i), cl(da[i] * k + 0.5, 0, 1)); } yield;
      // (the glance: one arc cut shallow, and the drill's point before it, half under the lid)
      risco(b, [p(61.5, 42.5), p(60.7, 44.2), p(61.2, 46.3)], [0.1, 0.34, 0.1], (i, u) => { H[i] -= 0.17 * colina(u); }, { passo: 0.3 }); risco(b, [p(62.2, 43.55), p(62.2, 44.3)], [0.60, 0.62], (i, u) => { H[i] -= 0.62 * colina(u); }, { passo: 0.3 });
      // (the upper lid: it goes round the ball and hangs over it, and runs on past the corner toward the temple; over it, its fold. The lower one, thinner, ends under it)
      const roda = (P, w, h, e0) => risco(b, P, w, (i, u, s, c) => { const e = u > 0 ? Math.pow(1 - u * u * u * u, 0.6) : Math.pow(1 - u * u, 0.8); H[i] = lerp(H[i], Math.max(H[i], S0[i] - 0.15 + bola(i) + h * e * (e0 ? sm(1, 0.72, s) * 0.75 + 0.25 : sm(0, 0.12, s))), c); }, { passo: 0.3 });
      roda([p(53.9, 46.1), [A[0] - 0.1, A[1] - 0.35], [P1[0] - 0.1, P1[1] - 0.55], [P2[0], P2[1] - 0.6], [P3[0] + 0.1, P3[1] - 0.4], p(63.8, 43.4)], [0.2, 0.55, 0.85, 0.92, 0.75, 0.3], 0.62); yield;
      risco(b, [p(54.0, 44.3 + vl * 0.5), p(56.6, 41.8 + vl * 0.6), p(60, 40.6 + vl * 0.5), p(63.1, 41.2)], [0.2, 0.75, 0.75, 0.3], (i, u) => { H[i] -= (0.42 + 0.2 * t.fundo) * colina(u); });
      roda([[A[0], A[1] + 0.35], [Q2[0], Q2[1] + 0.35], [Q1[0], Q1[1] + 0.35]], [0.2, 0.55, 0.38], 0.40, 1);
      if (vl > 0) risco(b, [p(55.4, 47.9), p(58.4, 49.5), p(61.8, 48.9)], [0.4, 1.1, 0.4], (i, u) => { H[i] -= 0.4 * vl * colina(u); }); yield;
    }
    // the years: the lines of the forehead, the crow's feet, the bag under the eye, the jowl, the cords of the neck
    function* anos(b, t, F, IN) {
      const H = b.H, L = F.L, v = F.velho, f = t.fem, m = cl((t.id - 34) / 14, 0, 1) * (f ? 0.4 : 1); const c = (P, w, h) => risco(b, P, w, (i, u) => { H[i] -= h * colina(u) * IN[i]; });
      // (a line of the years is no cut: a soft trough, the skin risen a little beside it)
      const ruga = (P, w, h) => { const W = rampa(w); risco(b, P, s => W(s) * 2.2, (i, u, s) => { const x = u * 2.2; H[i] -= h * (Math.exp(-x * x * 1.6) - 0.42 * Math.exp(-(((Math.abs(x) - 1.35) / 0.55) ** 2))) * sm(0, 0.25, s) * sm(1, 0.7, s) * IN[i]; }); };
      if (m > 0) { ruga([[F.bx - 2.0, 33.4], [59.5, 32.8], [54.5, 34.4]], [0.5, 0.75, 0.4], 0.20 * m + 0.26 * v); ruga([[F.bx - 1.0, 37.7], [F.bx - 2.2, 34.8]], [0.5, 0.4], 0.34 * m); }
      if (v > 0) {
        ruga([[F.bx - 3.0, 29.8], [59, 29.0], [53.5, 30.8]], [0.5, 0.75, 0.4], 0.42 * v); ruga([[F.bx - 4.0, 26.4], [57.6, 25.8], [53, 27.4]], [0.4, 0.65, 0.3], 0.32 * v);
        for (const [x, y] of [[50.0, 42.4], [49.2, 45.8], [50.4, 49.2]]) ruga([[54.2, 45.6 + (y - 45.8) * 0.30], [52.2, 45.7 + (y - 45.8) * 0.72], [x, y]], [0.45, 0.5, 0.3], 0.34 * v);
        risco(b, [[54.8, 48.4], [58.4, 50.4], [62.4, 49.4]], [0.6, 1.7, 0.5], (i, u) => { H[i] += 0.42 * v * colina(u); }); ruga([[54.0, 50.0], [58.2, 52.4], [62.6, 51.2]], [0.5, 0.9, 0.4], 0.40 * v); yield;
        // (the flesh that has come down: beside the chin, over the edge of the jaw, in the cords of the throat)
        monte(b, 54.6, L(73.4), 4.6, 3.6, 0.35, (0.85 + 0.2 * f) * v, IN); ruga([[58.4, L(68.6)], [57.9, L(72)], [59.0, L(76)]], [0.6, 1.0, 0.7], 0.50 * v);
        risco(b, [[57.0, L(80.5)], [55.8, 85.5], [57.0, 91]], [0.6, 1.4, 0.8], (i, u) => { H[i] += (0.7 + 0.25 * f) * v * colina(u) * IN[i]; }); ruga([[53.6, L(79)], [52.8, 85], [54.2, 91]], [0.6, 1.0, 0.6], 0.55 * v); yield;
      }
    }
    // the ear: the rim turned over, the inner fold that forks above, the shell, the small flap before it, the lobe
    function* orelha(b, t, F, alto) {
      const { H, k, n } = b, s = 1.24 * (1 + 0.10 * t.orelha + 0.08 * F.velho - t.fem * 0.10), ex = 43.8, ey = 48.4, ci = Math.cos(0.14), si = Math.sin(0.14), p = (x, y) => [ex + (x * ci - y * si) * s, ey + (x * si + y * ci) * s], h = alto || 7.4;
      const de = yield* dentro(b, [p(2.0, 1.0), p(2.3, -2.2), p(1.2, -5.2), p(-1.6, -6.2), p(-3.9, -4.2), p(-4.1, -0.9), p(-3.0, 2.6), p(-1.8, 5.2), p(-0.5, 7.0), p(1.0, 6.4), p(1.3, 3.6)], 4, 0.4);
      for (let i = 0; i < n; i++) { if (de[i] > 0.02) { const c = cl(de[i] * k + 0.5, 0, 1); H[i] = lerp(H[i], h - 0.1 - 1.7 * sm(0.4, 2.4, de[i]), c); } else if (de[i] > -0.9) H[i] -= 0.8 * (1 + de[i] / 0.9); } yield;
      risco(b, [p(0.9, -0.4), p(1.9, -2.2), p(1.1, -4.6), p(-1.5, -5.5), p(-3.3, -3.8), p(-3.4, -0.9), p(-2.4, 2.3), p(-1.2, 4.6), p(0.1, 5.6)], [0.4, 0.62, 0.8, 0.95, 0.95, 0.85, 0.9, 1.25, 1.45], (i, u, q, c) => { H[i] = lerp(H[i], Math.max(H[i], h + 1.35 * cupula(u)), c); }, { passo: 0.4 });
      risco(b, [p(0.6, -3.1), p(-1.0, -2.9), p(-1.7, -0.9), p(-1.1, 1.5), p(0.0, 2.9)], [0.25, 0.55, 0.72, 0.7, 0.45], (i, u) => { H[i] += 1.3 * colina(u); }, { passo: 0.4 }); risco(b, [p(-1.6, -1.6), p(-1.6, -3.0), p(-0.6, -4.2)], [0.5, 0.42, 0.1], (i, u) => { H[i] += 0.9 * colina(u); }, { passo: 0.4 });
      monte(b, ...p(0.35, 0.3), 1.0 * s, 1.6 * s, 0.1, -1.5); risco(b, [p(1.7, -0.7), p(1.5, 1.0), p(1.2, 2.2)], [0.4, 0.95, 0.4], (i, u) => { H[i] += 1.35 * colina(u); }, { passo: 0.4 }); yield;
    }

    // ------------------------------ the hair ------------------------------
    // a lock: a curved horn of hair, broad and then a point, the furrows of the comb closing toward the point, the burin's line round it; it lies over what is there.
    // L: its way (pairs of numbers); w: half its width; o: { base: the ground it lies on, alto: how far its end rises, h: how round it is, sulcos: how many furrows, fundo: how deep }
    function mecha(b, L, w, o, d) {
      const { H } = b, W = s => w * (0.60 + 0.40 * sm(0, 0.34, s)) * Math.pow(1 - Math.pow(s, 3.2), 0.8), sl = o.sulcos === undefined ? 3 : o.sulcos, B = o.base, SU = []; for (let q = 1; q <= sl; q++) SU.push([-1 + 2 * q / (sl + 1) + d() * 0.10, (0.24 + 0.05 * d()) / (sl + 1) + 0.045, 0.7 + 0.45 * d.u(), d() * 0.10]);
      const al = o.alto, hh = o.h, fd = o.fundo, inc = o.inc === undefined ? 0.28 : o.inc;
      const px = 1.2 / (b.k * w); // (a furrow is never finer than the bench can show, and its floor is round: a cusp is dark where a grain falls upon it and pale where none does — a row of dots)
      risco(b, L, W, (i, u, s, c) => {
        const wr = W(s) / w, lm = px / Math.max(0.12, wr); let g = 0; for (const [p, l0, f, o1] of SU) { const l = l0 > lm ? l0 : lm, e = (u - p - o1 * Math.sin(s * 5)) / l; if (e < 2 && e > -2) g += f * l0 / l * (1 - e * e * 0.25) * (1 - e * e * 0.25); }
        const z = B[i] + al * (0.05 + 0.95 * sm(0, 0.7, s)) + hh * (0.35 + 0.65 * wr) * Math.pow(1 - u * u, 0.5) * (1 - inc * u) - fd * g * sm(0, 0.1, s) * (0.35 + 0.65 * wr); H[i] = lerp(H[i], z, c);
      }, { m: o.m || 0.5, f2: (i, v, s, c) => { const h = H[i], f = B[i] - 0.45; if (h > f) H[i] = Math.max(f, h - (o.corte === undefined ? 0.6 : o.corte) * (1 - v) * (1 - c) * sm(0, 0.25, s)); } }); // (the burin's line never goes under the ground the locks lie on)
    }
    // the mass the locks lie on: the region R (a closed line) swollen, the ground outside it for the points that hang free
    function* massa(b, R, o) {
      const { H, n } = b, dh = yield* dentro(b, R, 16), m = new Float32Array(n);
      for (let i = 0; i < n; i++) { if (dh[i] <= -5) continue; const e = cl((dh[i] + 0.6) / o.fim, 0, 1), w = cl((dh[i] + 0.9) / 1.8, 0, 1); m[i] = o.chao * Math.sqrt(1 - (1 - w) * (1 - w)) + o.massa * e * (2 - e); } yield; yield* macio(b, m, 1.1); for (let i = 0; i < n; i++) if (dh[i] > -5) m[i] = Math.max(m[i], H[i] + o.sobre * sm(-0.5, 2.5, dh[i]));
      for (let i = 0; i < n; i++) { const c = sm(-0.7, 0.4, dh[i]); if (c > 0) H[i] = lerp(H[i], Math.max(H[i] * 0.35 + m[i] * 0.65, m[i] - 0.3), c); if (dh[i] < 0.6) m[i] = lerp(Math.max(H[i] + 0.3, o.solo || 0.9), Math.max(m[i], H[i]), sm(-2.2, 0.6, dh[i])); if (i % 40000 === 39999) yield; } yield; return { m, dh };
    }
    // a fan of locks: from the line of the roots to the line of the points, n of them, by tufts whose points draw together; each an S and then a hook.
    // o: a lock's own and { w, s: how far it sways, gancho: how far the point turns (in half turns), lado: which way (1, -1, 0: by tufts), tufo: how near the points of a tuft come, ordem }
    const EM = (L, s) => { const m = L.length / 2 - 1, u = cl(s, 0, 1) * m, i = Math.min(m - 1, Math.floor(u)), t = u - i; return [L[i * 2] + (L[i * 2 + 2] - L[i * 2]) * t, L[i * 2 + 1] + (L[i * 2 + 3] - L[i * 2 + 1]) * t]; };
    function* leque(b, Ra, Po, n, o, d) {
      if (!o.so) yield* leque(b, Ra, Po, n + 1, Object.assign({}, o, { so: 1, gancho: o.gancho * 0.4, w: (o.w || 1) * 1.15, k: Object.assign({}, o.k, { alto: 0.1, h: o.k.h * 0.6, corte: 0.2 }) }), d);
      const A = linha(Ra, false, 0.7), Z = linha(Po, false, 0.7), K = o.k, J = []; const tf = o.tufo === undefined ? 0.35 : o.tufo; let g0 = d.u() < 0.5 ? 0 : 1;
      for (let j = 0; j < n; j++) J.push(j); if (o.ordem === -1) J.reverse(); else if (!o.ordem) J.sort((p, q) => (p % 2) - (q % 2) || p - q); yield;
      for (const j of J) {
        const s = (j + 0.5) / n, tu = Math.floor(j / 3), sg = Math.min(1, (tu * 3 + 1.5) / n), r = EM(A, s + d() * 0.22 / n), q = EM(Z, lerp(s, sg, tf) + d() * 0.20 / n); let dx = q[0] - r[0], dy = q[1] - r[1]; const l = Math.hypot(dx, dy) || 1; dx /= l; dy /= l;
        const lado = o.lado || (o.ladoDe && o.ladoDe(s)) || ((tu + g0) % 2 ? 1 : -1), sw = o.s * (1 + d() * 0.3) * l, w = K.w * (o.w || 1) * (1 + d() * 0.13), P = [], m = 12; for (let i = 0; i <= m; i++) { const t = i / m, e = lado * sw * Math.sin(2 * PI * t) * (0.62 + 0.38 * t); P.push(r[0] + dx * l * t - dy * e, r[1] + dy * l * t + dx * e); }
        let a = Math.atan2(P[2 * m + 1] - P[2 * m - 1], P[2 * m] - P[2 * m - 2]), X = P[2 * m], Y = P[2 * m + 1]; const gz = o.gancho * PI * (1 + d() * 0.2), rr = w * (o.raio || 1.15), hs = 9, st = rr * gz / hs; for (let i = 1; i <= hs; i++) { a += lado * gz / hs * (0.75 + 0.5 * i / hs); const u = st * (1.25 - 0.55 * i / hs); X += Math.cos(a) * u; Y += Math.sin(a) * u; P.push(X, Y); }
        mecha(b, P, w, K, d); yield;
      }
    }
    // the snail curls of a tight head of hair: each a ribbon rolled on itself
    function caracol(b, x, y, r, lado, a0, o, d) { const P = []; for (let j = 0; j <= 22; j++) { const s = j / 22, a = a0 + lado * s * 7.8, q = r * (1 - 0.82 * s); P.push(x + Math.cos(a) * q, y + Math.sin(a) * q); } mecha(b, P, r * 0.42, o, d); }

    // ------------------------------ what a ruler wears on the head ------------------------------
    // (the way of the band, over the brow to the knot behind; the skull and the hair that goes back move it)
    const cinta = (t, F, rec) => [[65.4 - rec * 0.5, 23], [60.8 - rec * 0.5, 24.8], [54.6 - rec * 0.3, 27.4], [46.6, 30.8], [37.6, 34.8], [28.4, 39.2], [19.6 - F.cr, 43.4]];
    // a ribbon that falls: P its way, w half its width, h where it lies; it folds as it goes
    function tira(b, P, w, h, fr) {
      const H = b.H; risco(b, P, s => w * (0.55 + 0.45 * sm(0, 0.3, s)) * (1 - 0.30 * Math.abs(Math.sin(s * 6.3 + fr))), (i, u, s, c) => { const z = Math.max(h, H[i] * 0.45 + h * 0.65) + 0.8 * Math.sin(s * 6.3 + fr) * u + 0.5 + 0.40 * Math.exp(-(((Math.abs(u) - 0.74) / 0.15) ** 2)) - 0.28 * Math.exp(-((u / 0.2) ** 2)); H[i] = lerp(H[i], z, c); }, { m: 0.55, f2: (i, v, s, c) => { if (H[i] > 1.4) H[i] -= 0.55 * (1 - v) * (1 - c); } });
      // (its fringe)
      const L = linha(P, false, 0.5), n = L.length, a = Math.atan2(L[n - 1] - L[n - 5], L[n - 2] - L[n - 6]), x = L[n - 2], y = L[n - 1]; for (let j = -1; j <= 1; j++) { const q = a + j * 0.34, px = x - Math.sin(a) * j * w * 0.55, py = y + Math.cos(a) * j * w * 0.55; risco(b, [[px, py], [px + Math.cos(q) * 1.3, py + Math.sin(q) * 1.3], [px + Math.cos(q) * 2.6, py + Math.sin(q) * 2.6 + 0.2]], [0.26, 0.3, 0.42], (i, u, s, c) => { H[i] = lerp(H[i], Math.max(H[i], h * 0.8 + 0.7 * cupula(u)), c); }); }
    }
    function* faixa(b, C, base, o) {
      const H = b.H, w = o.w || 1.8, z = o.z || 1.5, dh = o.dh; risco(b, C, w, (i, u, s, c) => { if (dh) c *= sm(-0.6, 0.3, dh[i]); const v = Math.abs(u), h = base[i] + z + 0.45 * Math.pow(1 - v * v, 0.5) + 0.42 * Math.exp(-(((v - 0.78) / 0.12) ** 2)) - 0.18 * Math.exp(-(((v - 0.5) / 0.12) ** 2)); H[i] = lerp(H[i], h, c); }, { m: 0.8, f2: (i, v, s, c) => { H[i] -= 1.15 * (1 - v) * (1 - c) * (dh ? sm(-0.6, 0.3, dh[i]) : 1); } }); yield;
    }
    // a leaf: pointed, folded along its rib, the small veins
    function folha(b, x, y, a, l, w, o) {
      const H = b.H, cu = o.curva || 0, P = []; for (let j = 0; j <= 8; j++) { const s = j / 8, q = a + cu * (s - 0.3); P.push(x, y); x += Math.cos(q) * l / 8; y += Math.sin(q) * l / 8; }
      risco(b, P, s => w * Math.pow(Math.sin(PI * Math.pow(cl(s, 0, 1), 0.82)), 0.85) + 0.06, (i, u, s, c) => { const v = Math.abs(u); const z = (o.base ? o.base[i] : o.z0 || 0) + o.z + o.h * (1 - Math.pow(v, 1.5)) * (0.55 + 0.45 * Math.sin(s * PI)) + 0.42 * o.h * Math.exp(-((u / 0.13) ** 2)) - 0.42 * o.h * Math.exp(-(((v - 0.3) / 0.11) ** 2)) - 0.16 * o.h * Math.max(0, Math.sin((s * 5.5 - v * 1.1) * 2 * PI)) * sm(0.3, 0.5, v) * sm(1, 0.8, v); H[i] = lerp(H[i], z, c); }, { m: 0.6, f2: (i, v, s, c) => { H[i] -= (o.corte === undefined ? 0.7 : o.corte) * (1 - v) * (1 - c); } });
    }
    const baga = (b, x, y, r, base, z) => { const { H, N, k, x0, y0 } = b; for (let Y = Math.max(0, Math.floor((y - r - 0.6 - y0) * k)); Y <= Math.min(N - 1, (y + r + 0.6 - y0) * k); Y++) for (let X = Math.max(0, Math.floor((x - r - 0.6 - x0) * k)); X <= Math.min(N - 1, (x + r + 0.6 - x0) * k); X++) { const D = Math.hypot(x0 + (X + 0.5) / k - x, y0 + (Y + 0.5) / k - y), i = Y * N + X, c = cl((r - D) * k + 0.5, 0, 1), g = base ? base[i] : 0; if (c < 1 && D < r + 0.5) H[i] -= 0.4 * (1 - cl((D - r) / 0.5, 0, 1)); if (c > 0) H[i] = lerp(H[i], g + z + r * 0.95 * Math.sqrt(Math.max(0, 1 - (D / r) ** 2)), c); } };
    function* louro(b, C, base, o, d) {
      const L = linha(C, false, 0.4), m = L.length / 2, at = s => { const j = cl(Math.round(s * (m - 1)), 0, m - 1), q = Math.max(0, j - 6), p = Math.min(m - 1, j + 6); return [L[j * 2], L[j * 2 + 1], Math.atan2(L[q * 2 + 1] - L[p * 2 + 1], L[q * 2] - L[p * 2])]; }; const n = o.n || 8;
      for (let j = 0; j < n; j++) { const s = 0.2 + j / (n - 1) * 0.76, [x, y, a] = at(s), l = o.l * (1 - 0.18 * Math.abs(s - 0.5)) * (1 + d() * 0.07); for (const [q, e] of [[-1, 0.44], [1, 0.42], [0, 0]]) folha(b, x + (q ? 0 : 0.6), y + q * 0.35, a + q * e + d() * 0.06, q ? l : l * 0.92, o.w, { base, z: q ? o.z : o.z + 0.55, h: o.h, curva: -q * 0.35 + d() * 0.1 }); baga(b, x + Math.sin(a) * 1.9 - Math.cos(a) * 0.4, y - Math.cos(a) * 1.9 - Math.sin(a) * 0.4, 0.62, base, o.z + 0.7); yield; }
    }

    // ------------------------------ the flan ------------------------------
    // the piece of metal under the die: never round, its edge soft, a crack or two where the blow opened it; the field a little hollow, drawn out toward the edge by the
    // strike; the die set a hair off the middle, so that one side keeps a crescent the die did not touch
    // o: { r, irr: how far from round, racha: cracks, fora: how far off the middle, perolas: { n, r, q }, linha }
    function* disco(N, o, d) {
      const b = banca(N, 0, 0, 100), { H, n, k } = b, A = new Float32Array(n); const F = []; for (let j = 2; j < 9; j++) F.push([j, d() * o.irr * o.r / Math.pow(j, 0.85), d() * PI]); const TR = new Float64Array(2049); for (let q = 0; q < 2049; q++) { let r = o.r; for (const [j, u, f] of F) r += u * Math.cos((q / 1024 - 1) * PI * j + f); TR[q] = r; } const R = a => { const u = ((a / PI + 1) % 2 + 2) % 2 * 1024, q = u | 0; return TR[q] + (TR[q + 1] - TR[q]) * (u - q); }; // (the outline by the angle: asked at every grain)
      const fa = d() * PI, fd = o.fora * (0.55 + 0.45 * d.u()), ex = Math.cos(fa) * fd, ey = Math.sin(fa) * fd, Rd = o.dado || o.r - 1.2, fl = palavra('veio' + d.u()); b.ex = ex; b.ey = ey; b.cx = 50 + ex; b.cy = 50 + ey; b.R = R;
      const LA = new Float32Array(1025); for (let q = 0; q < 1025; q++) { const a = (q / 512 - 1) * PI; LA[q] = o.labio * (o.solto ? sm(-0.30, 0.55, grao(Math.cos(a) * 1.4 + 40, Math.sin(a) * 1.4 + 40, fl + 7)) : 1); } // (the lip the die pushed up: all round, or only here and there)
      // (where the blow opened the edge: a wedge, wide at the brink and a hair's line inward)
      const rac = []; for (let j = 0; j < (o.racha || 0); j++) { const a = d() * PI, l = 3.6 + d.u() * 5.2, P = []; let q = a; for (let s = 0; s <= 6; s++) { const r = R(a) + 1.4 - (l + 1.4) * s / 6; P.push([50 + Math.cos(q) * r, 50 + Math.sin(q) * r]); q += d() * 0.018; } const w = 0.55 + d.u() * 0.5; rac.push([P, w]); (b.rachas = b.rachas || []).push([a, w * 1.9, 0.45 + 0.35 * d.u(), l]); }
      b.D2 = new Float32Array(n);
      for (let y = 0; y < N; y++) { for (let x = 0, i = y * N; x < N; x++, i++) {
        const X = (x + 0.5) / k - 50, Y = (y + 0.5) / k - 50, r = Math.hypot(X, Y), a = Math.atan2(Y, X), e = (R(a) - r); b.D2[i] = e; A[i] = cl(e * k + 0.5, 0, 1); if (e < -1.5) continue; // (a hair outside as well: a slope is measured against the metal, not against the void)
        const rd = Math.hypot(X - ex, Y - ey), w = cl(e / o.gume, 0, 1); H[i] = 0.9 - 0.75 * (1 - (r / o.r) ** 2) + LA[((a / PI + 1) * 512) | 0] * sm(Rd - 1.3, Rd + 1.2, rd) - o.gume * 0.95 * (1 - Math.sqrt(1 - (1 - w) * (1 - w)));
        // (the metal that ran, near the edge: broken rays, each of its own length, a little bent; the skin of the metal; the hand's unevenness)
        const q = a + 0.05 * grao(r * 0.10 + 30, a * 1.6 + 30, fl + 4), c = sm(0.02, 0.42, grao(a * 3.1 + 60, r * 0.13 + 60, fl + 5)) * sm(25, 41, r);
        H[i] += o.corre * c * (grao(q * 46 + 200, r * 0.05, fl) + 0.7 * grao(q * 97 + 400, r * 0.08, fl + 1)) + 0.012 * grao(X * 1.05 + 90, Y * 1.05 + 90, fl + 2) + o.onda * (0.5 * grao(X * 0.16 + 60, Y * 0.16 + 60, fl + 3) + grao(X * 0.062 + 60, Y * 0.062 + 60, fl + 6));
      } if ((y & 3) === 3) yield; }
      for (const [P, w] of rac) { risco(b, P, [w * 1.7, w * 1.15, w * 0.6, w * 0.3, 0.06], (i, u, s, c) => { H[i] -= (2.6 * (1 - s) + 0.5) * (1 - u * u) * c; if (s < 0.34) A[i] *= 1 - c * sm(0.34, 0.22, s) * sm(1, 0.55, Math.abs(u)); }, { m: 0.9, f2: (i, v, s, c) => { H[i] -= 0.5 * (1 - v) * (1 - v) * (1 - c) * (1 - s); } }); yield; }
      if (o.perolas) { const { n: q, r, w } = o.perolas, ga = d() * PI; for (let j = 0; j < q; j++) { const a = j / q * 2 * PI + d() * 0.008, x = 50 + ex + Math.cos(a) * r, y = 50 + ey + Math.sin(a) * r; if (R(Math.atan2(y - 50, x - 50)) - Math.hypot(x - 50, y - 50) < 0.4) continue; conta(b, x, y, w * (1 + d() * 0.12), 0.92 * (1 - 0.72 * sm(0.35, 0.95, Math.cos(a - ga)))); if (j % 6 === 5) yield; } }
      if (o.aro) risco(b, Array.from({ length: 73 }, (_, j) => [50 + ex + Math.cos(j / 36 * PI) * o.aro, 50 + ey + Math.sin(j / 36 * PI) * o.aro]), 0.6, (i, u) => { H[i] += 0.8 * colina(u); });
      b.A = A; return b;
    }
    // the years in other people's hands: small dents and hairlines, after all the rest is struck
    function* marcas(m, d, q) {
      const { H, n, N, k } = m; for (let j = 0; j < q; j++) { const a = d() * PI, r = Math.sqrt(d.u()) * 42, x = 50 + Math.cos(a) * r, y = 50 + Math.sin(a) * r, s = 0.22 + d.u() * d.u() * 0.5; if (H[Math.floor(y * k) * N + Math.floor(x * k)] > 1.6) continue; monte(m, x, y, s * (1 + d.u()), s, d() * PI, -0.10 - 0.16 * d.u()); }
      for (let j = 0; j < q * 0.6; j++) { const a = d() * PI, r = Math.sqrt(d.u()) * 38, x = 50 + Math.cos(a) * r, y = 50 + Math.sin(a) * r, e = d() * PI, l = 1.5 + d.u() * 4; risco(m, [[x, y], [x + Math.cos(e) * l * 0.5 + d() * 0.2, y + Math.sin(e) * l * 0.5], [x + Math.cos(e) * l, y + Math.sin(e) * l]], [0.05, 0.2, 0.05], (i, u, t, c) => { H[i] -= 0.055 * (1 - u * u) * c; }); } yield;
    }
    // a bead raised on the field
    const conta = (b, x, y, r, h) => { const { H, N, k, x0, y0 } = b; for (let Y = Math.max(0, Math.floor((y - r - y0) * k)); Y <= Math.min(N - 1, (y + r - y0) * k); Y++) for (let X = Math.max(0, Math.floor((x - r - x0) * k)); X <= Math.min(N - 1, (x + r - x0) * k); X++) { const D = Math.hypot(x0 + (X + 0.5) / k - x, y0 + (Y + 0.5) / k - y) / r; if (D < 1) H[Y * N + X] += h * r * Math.sqrt(1 - D * D); } };
    // the figure laid on the flan: the relief of a bench of its own, s its scale, only where there is metal; the wear flattens what stands highest
    function* assenta(m, b, s, o) {
      const { H, n, D2 } = m, RE = b.H; const gasto = o.gasto || 0; let alt = 0; for (let i = 0; i < n; i++) if (RE[i] > alt) alt = RE[i]; const topo = alt * (1 - gasto); yield;
      for (let i = 0; i < n; i++) { let g = RE[i]; if (g === 0) continue; if (g > topo) g = topo + (g - topo) * 0.35; const e = sm(-0.2, 2.6, D2[i]); H[i] = g > 0 ? Math.max(H[i], H[i] * 0.35 + g * s * e) : H[i] + g * s * e; } yield;
    }

    // ------------------------------ the other face: what a people did ------------------------------
    // a plate: the inside of a closed line laid over what is there, z high, its edge rounded over r and h; f(i, depth, x, y): what is worked on it; corte: the burin's line round it
    function placa(b, P, z, o) { const M = molde(P, o), B = perto(b, M.L, Math.max(M.r, M.m), true); talha(b, M, B, z, B.y0, B.y1); }
    // (the same for a great one, or one whose face is long to count: with pauses)
    function* placas(b, P, z, o) { const M = molde(P, o), R = Math.max(M.r, M.m), q = Math.max(3, Math.round(80 / Math.max(3.4, R))); let B = null; for (let j = 0; j < M.n; j += q) { B = perto(b, M.L, R, true, j, j + q, B); yield; } for (let y = B.y0; y <= B.y1; y += 20) { talha(b, M, B, z, y, Math.min(B.y1, y + 19)); yield; } }
    // (either, by how much of the piece it takes)
    function* chapa(b, P, z, o) { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const p of P) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); } if ((x1 - x0) * (y1 - y0) > 240) yield* placas(b, P, z, o); else placa(b, P, z, o); }
    const molde = (P, o) => { o = o || {}; const L = typeof P[0] === 'number' ? P : linha(P, true, o.passo || 0.7); return { o, L, n: L.length / 2, r: o.r || 1.2, m: o.m === undefined ? 0.55 : o.m, h: o.h === undefined ? 0.8 : o.h, ct: o.corte === undefined ? 0.6 : o.corte }; };
    function talha(b, M, B, z, ya, yb) {
      const { H, N, k, x0, y0, D, E } = b, { o, L, n, r, m, h, ct } = M, xs = [];
      for (let y = ya; y <= yb; y++) {
        const py = y0 + (y + 0.5) / k; xs.length = 0; for (let j = 0; j < n; j++) { const q = (j + 1) % n, ay = L[j * 2 + 1], by = L[q * 2 + 1]; if ((ay <= py) !== (by <= py)) xs.push(L[j * 2] + (py - ay) / (by - ay) * (L[q * 2] - L[j * 2])); } xs.sort((p, q) => p - q); let c = 0;
        for (let x = B.x0, i = y * N + B.x0; x <= B.x1; x++, i++) { const px = x0 + (x + 0.5) / k; while (c < xs.length && xs[c] <= px) c++; const di = E[i] === B.e ? Math.sqrt(D[i]) : 1e3, dn = c & 1; if (!dn && di > m) continue; const sd = dn ? di : -di, cv = cl(sd * k + 0.5, 0, 1);
          if (cv < 1 && di < m && H[i] > 0.2) H[i] = Math.max(0.2, H[i] - ct * (1 - di / m) * (1 - cv)); if (cv <= 0) continue; const e = Math.min(1, Math.max(0, sd) / r); let q = (typeof z === 'function' ? z(px, py) : z) + h * Math.sqrt(1 - (1 - e) * (1 - e)); if (o.f) q += o.f(sd, px, py, i); H[i] = lerp(H[i], q, cv); }
      }
    }
    const ret = (x, y, X, Y) => [[x, y, 1], [X, y, 1], [X, Y, 1], [x, Y, 1]], muda = (P, x, y, e, a, vira) => { const c = Math.cos(a || 0), s = Math.sin(a || 0); return P.map(p => { const u = p[0] * (vira ? -1 : 1) * e, v = p[1] * e; return p[2] ? [x + u * c - v * s, y + u * s + v * c, 1] : [x + u * c - v * s, y + u * s + v * c]; }); };
    // a rod: a round bar from here to there
    const vara = (b, P, w, z, o) => { const H = b.H, h = o && o.h || 0.8; risco(b, P, w, (i, u, s, c) => { H[i] = lerp(H[i], z + h * cupula(u) + (o && o.f ? o.f(u, s) : 0), c); }, { m: 0.45, f2: (i, v, s, c) => { if (H[i] > 0.2) H[i] = Math.max(0.2, H[i] - 0.5 * (1 - v) * (1 - c)); } }); };
    const cava = (b, P, w, h) => { const H = b.H; risco(b, P, w, (i, u) => { H[i] -= h * colina(u); }); }; // (a line cut)
    // a round or an oval shield seen from the front: the flat rim with its rivets, the swell, a ring, the boss
    function* escudo(b, x, y, rx, ry, a, z, tipo) {
      const E = Array.from({ length: 28 }, (_, j) => [x + Math.cos(j / 14 * PI) * rx * Math.cos(a) - Math.sin(j / 14 * PI) * ry * Math.sin(a), y + Math.cos(j / 14 * PI) * rx * Math.sin(a) + Math.sin(j / 14 * PI) * ry * Math.cos(a)]), c = Math.cos(a), s = Math.sin(a);
      placa(b, E, z, { r: 0.7, h: 0.7, corte: 0.8, f: (d, px, py) => { const u = ((px - x) * c + (py - y) * s) / rx, v = (-(px - x) * s + (py - y) * c) / ry, q = Math.hypot(u, v); if (q > 0.86) return 0.35; const dm = 1.35 * (1 - q * q); let g = dm - 0.45 * Math.exp(-(((q - 0.84) / 0.035) ** 2)); if (tipo === 'romano') { g += 0.75 * Math.exp(-((u / 0.09) ** 2)) * sm(0.86, 0.6, Math.abs(v)) + 1.7 * Math.sqrt(Math.max(0, 1 - (q / 0.24) ** 2)); g += 0.4 * Math.exp(-(((Math.abs(v) - 0.45 - 0.2 * Math.abs(u)) / 0.05) ** 2)); } else { g += 0.5 * Math.exp(-(((q - 0.55) / 0.045) ** 2)) + 1.2 * Math.sqrt(Math.max(0, 1 - (q / 0.2) ** 2)); } return g; } });
      const n = Math.round((rx + ry) * 1.1); for (let j = 0; j < n; j++) { const e = j / n * 2 * PI, u = Math.cos(e) * rx * 0.93, v = Math.sin(e) * ry * 0.93; conta(b, x + u * c - v * s, y + u * s + v * c, 0.42, 0.9); } yield;
    }
    // the helmet, looking to the right, with its crest of hair
    function* capacete(b, x, y, e, z, povo, vira) {
      const P = Q => muda(Q, x, y, e, 0, vira), g = povo === 'grego', H = b.H;
      // (the crest: hair set on a ridge, combed outward)
      const cr = linha(P(g ? [[7.6, -8.6], [3, -12.4], [-3.4, -12.8], [-9, -9], [-11.6, -2], [-12.6, 6.4]] : [[6.4, -10.4], [1.6, -13.4], [-4, -13], [-8.8, -9.2], [-10.6, -3.4], [-10.8, 2.4]]), false, 0.4);
      risco(b, cr, t => e * (g ? 2.9 : 2.5) * (0.75 + 0.25 * Math.sin(t * PI)) * (1 - 0.35 * sm(0.75, 1, t)), (i, u, s, c) => { H[i] = lerp(H[i], z + 0.6 + 1.0 * Math.pow(1 - u * u, 0.6) - 0.42 * Math.pow(Math.abs(Math.sin(s * 47 + u * 0.8)), 6), c); }, { m: 0.6, f2: (i, v, s, c) => { if (H[i] > 0.2) H[i] = Math.max(0.2, H[i] - 0.7 * (1 - v) * (1 - c)); } }); yield;
      const casco = g ? [[-6.6, 5.6], [-8, -1.4], [-6.4, -7.4], [-0.6, -10.4], [5.4, -8.6], [8.3, -3.6], [8.9, 0.2, 1], [9.4, 6.6, 1], [7.9, 6.9, 1], [7.5, 2.6], [5.4, 1.5], [2.6, 2.4, 1], [5.2, 3.9], [7.1, 4.6, 1], [8.1, 12.6, 1], [5.2, 13], [0.6, 9.4], [-3.4, 8.8], [-8.6, 10.6, 1], [-9.4, 8.8, 1]] : [[-7, 4.6], [-8, -2], [-6, -8], [-0.4, -10.8], [5.6, -8.6], [8.2, -3.4], [10.6, -1.4, 1], [10, 0.2, 1], [6.6, 0.2], [6.2, 3.6], [7, 8.2], [4.2, 10.6], [1, 8], [-0.4, 3.4], [-4.4, 5], [-10.6, 8.2, 1], [-11, 6.4, 1]];
      placa(b, P(casco), z + 1, { r: 3.4 * e, h: 2.7, corte: 0.9 }); cava(b, P([[-7.4, 1.2], [-1, -1.6], [4.6, -3.6], [8.2, -3.2]]), 0.45 * e, 0.8); vara(b, P(g ? [[8.7, 0.2], [5.4, 0.2], [1.6, 2.2], [4.8, 4.6], [6.6, 5]] : [[10, -0.6], [4, -0.9], [-2, 1.4], [-9.6, 6]]), 0.42 * e, z + 3.4, { h: 0.5 }); if (!g) { cava(b, P([[-0.6, 3], [2.4, 1.4], [6.4, 0.8]]), 0.4 * e, 0.7); conta(b, ...P([[3.6, 5]])[0], 0.9 * e, 0.8); }
      for (const [q, w] of [[[[-3.6, -3.4], [-1.2, -6.6], [2.2, -6.4], [2, -4]], 0.5]]) cava(b, P(q), w * e, 0.5); yield;
    }
    // the cuirass on its post, the tongues of leather under it
    function* couraca(b, x, y, e, z) {
      const P = Q => muda(Q, x, y, e, 0), H = b.H; for (let j = 0; j < 7; j++) { const u = -6.6 + j * 2.2; placa(b, P([[u - 1.05, 6, 1], [u + 1.05, 6, 1], [u + 1.1, 13.4 - Math.abs(j - 3) * 0.35], [u, 14.2 - Math.abs(j - 3) * 0.35], [u - 1.1, 13.4 - Math.abs(j - 3) * 0.35]]), z, { r: 0.8 * e, h: 0.9 }); } yield;
      for (const s of [-1, 1]) for (let j = 0; j < 3; j++) placa(b, muda([[7.6, -8.6 + j * 1.6, 1], [11.6, -6 + j * 2, 1], [11, -4.4 + j * 2, 1], [7, -6.8 + j * 1.6, 1]], x, y, e, 0, s < 0), z, { r: 0.6 * e, h: 0.7 });
      placa(b, P([[-4.6, -10.4], [-8.4, -9.4], [-9.2, -4.6], [-7.6, 1], [-7.7, 6], [-4, 8], [0, 9.2], [4, 8], [7.7, 6], [7.6, 1], [9.2, -4.6], [8.4, -9.4], [4.6, -10.4], [2.8, -7.6], [0, -6.8], [-2.8, -7.6]]), z + 1.1, { r: 3.4 * e, h: 2.0, corte: 0.9 });
      const M = (u, v, r1, r2, h) => monte(b, x + u * e, y + v * e, r1 * e, r2 * e, 0, h); M(-3.9, -3.6, 4, 3, 1.15); M(3.9, -3.6, 4, 3, 1.15); M(0, 6.6, 3, 2, 0.6); for (const s of [-1, 1]) { M(s * 1.8, 1, 1.7, 1.4, 0.55); M(s * 1.8, 3.9, 1.7, 1.4, 0.55); conta(b, x + s * 4.2 * e, y - 3.2 * e, 0.55 * e, 0.9); }
      cava(b, P([[0, -6], [0, 7]]), 0.5 * e, 0.7); cava(b, P([[-7.4, -1.2], [-3.6, -0.2], [0, -1.6], [3.6, -0.2], [7.4, -1.2]]), 0.5 * e, 0.6); cava(b, P([[-6.8, 5], [-3.4, 6.6], [0, 8]]), 0.4 * e, 0.45); cava(b, P([[6.8, 5], [3.4, 6.6], [0, 8]]), 0.4 * e, 0.45); yield;
    }
    // a spear: shaft and leaf
    function lanca(b, x, y, a, l, z) { const c = Math.cos(a), s = Math.sin(a); vara(b, [[x, y], [x + c * l, y + s * l]], 0.62, z, { h: 0.8 }); placa(b, muda([[l - 1, 0, 1], [l + 1.6, -1.5], [l + 7, 0, 1], [l + 1.6, 1.5]], x, y, 1, a), z + 0.2, { r: 1.4, h: 1.1, f: () => 0 }); cava(b, muda([[l, 0], [l + 5.6, 0]], x, y, 1, a), 0.22, -0.35); }
    // a palm: the rib and its two combs of leaves, tied with a ribbon
    function* palma(b, P, l, z, d) { const L = linha(P, false, 0.4), m = L.length / 2, n = 17, H = b.H; for (let j = 0; j < n; j++) { const s = 0.18 + 0.82 * j / n, q = EM(L, s), q2 = EM(L, Math.min(1, s + 0.02)), a = Math.atan2(q2[1] - q[1], q2[0] - q[0]), c = l * (0.65 + 0.45 * Math.sin(s * PI * 0.95)) * (1 - 0.35 * s); for (const k of [-1, 1]) folha(b, q[0], q[1], a + k * (0.62 - 0.32 * s), c, 0.98, { z0: z, z: 0, h: 1.1, curva: -k * 0.35, corte: 0.6 }); if (j % 4 === 3) yield; } vara(b, L, t => 0.75 * (1 - 0.6 * t), z + 1.0, { h: 0.6 }); folha(b, L[2 * m - 2], L[2 * m - 1], Math.atan2(L[2 * m - 1] - L[2 * m - 3], L[2 * m - 2] - L[2 * m - 4]), l * 0.7, 0.8, { z0: z, z: 0.2, h: 1 }); yield; }
    // a crown of leaves about the field: two boughs that meet above, tied below; tipo: how the leaves sit
    function* coroa(b, x, y, r, z, o, d) {
      const n = o.n || 13, l = o.l || 7.6, w = o.w || 1.5, ab = o.abre || 0.24, de0 = o.de || 0.10; for (const s of [-1, 1]) { const A = j => PI / 2 + s * (de0 + (PI - de0 - ab) * j); vara(b, Array.from({ length: 30 }, (_, j) => [x + Math.cos(A(j / 29)) * r, y + Math.sin(A(j / 29)) * r]), 0.42, z, { h: 0.5 });
        for (let j = 0; j < n; j++) { const a = A((j + 0.4) / n), q = a + s * PI / 2, X = x + Math.cos(a) * r, Y = y + Math.sin(a) * r, e = 1 - 0.25 * j / n; folha(b, X, Y, q - s * 0.52, l * e, w * e, { z0: z, z: 0.2, h: 0.95, curva: s * 0.45 }); folha(b, X, Y, q + s * 0.50, l * e, w * e, { z0: z, z: 0.2, h: 0.95, curva: -s * 0.15 }); if (o.bagas && j % 2) baga(b, X + Math.cos(a) * 1.9, Y + Math.sin(a) * 1.9, 0.75, null, z + 0.6); if (j % 3 === 2) yield; }
        const f = A(0.985); folha(b, x + Math.cos(f) * r, y + Math.sin(f) * r, f + s * PI / 2, l * 0.7, w * 0.8, { z0: z, z: 0.2, h: 0.9 }); }
      if (o.de) return; for (const s of [-1, 1]) { tira(b, [[x, y + r], [x + s * 3.6, y + r + 1.4], [x + s * 6.4, y + r - 0.4], [x + s * 9.4, y + r + 1.2]], 0.95, z, s); } baga(b, x, y + r, 1.35, null, z + 0.7); yield;
    }
    // a town, seen from afar: a plain wall and its merlons, two towers, and between them the gate, with its leaves thrown back
    function* cidade(b, x, y, w, h, z) {
      const dente = (u, v, n, t, z1) => { for (let j = 0; j < n; j++) placa(b, ret(u + (v - u) * (j + 0.14) / n, t - 1.25, u + (v - u) * (j + 0.70) / n, t + 0.2), z1, { r: 0.4, h: 0.4, corte: 0.3 }); }, t = y - h * 0.56; placa(b, ret(x - w / 2, t, x + w / 2, y), z, { r: 0.6, h: 0.5 }); dente(x - w / 2, x - 8.6, 4, t, z + 0.1); dente(x + 8.6, x + w / 2, 4, t, z + 0.1); yield;
      placa(b, ret(x - 4, t - 0.4, x + 4, y), z + 0.3, { r: 0.5, h: 0.4 }); placa(b, [[x - 2.6, y, 1], [x - 2.6, y - h * 0.36], [x, y - h * 0.58], [x + 2.6, y - h * 0.36], [x + 2.6, y, 1]], 0.3, { r: 0.3, h: 0, corte: 0, m: 0 });
      for (const q of [-1, 1]) { placa(b, [[x + q * 2.6, y, 1], [x + q * 2.6, y - h * 0.40, 1], [x + q * 1.1, y - h * 0.33, 1], [x + q * 1.1, y - 0.5, 1]], z + 0.5, { r: 0.3, h: 0.3, corte: 0 }); placa(b, ret(x + q * 5.9 - 2.5, y - h, x + q * 5.9 + 2.5, y), z + 0.9, { r: 1.7, h: 1.2, corte: 0.6 }); dente(x + q * 5.9 - 2.8, x + q * 5.9 + 2.8, 3, y - h, z + 1.0); placa(b, ret(x + q * 5.9 - 0.45, y - h * 0.74, x + q * 5.9 + 0.45, y - h * 0.46), z + 0.7, { r: 0.3, h: 0, corte: 0, m: 0 }); } yield; }
    // the ground line, and the marks under it
    function* exergo(m, y, S, d, n, nu) { const l = Math.sqrt(Math.max(0, 40.5 * 40.5 - (y - 50) * (y - 50))); if (!nu) risco(m, [[50 - l, y], [50 + l, y]], 0.55, (i, u) => { m.H[i] += 0.95 * Math.pow(1 - u * u, 0.6); }); for (let j = 0; j < n; j++) sinal(m, S[Math.floor(d.u() * S.length) % S.length], 50 + (j - (n - 1) / 2) * 4.6, y + 4.6 + d() * 0.2, d() * 0.12, 0.60, 0.40, 0.74); for (const e of [-1, 1]) sinal(m, PONTOS[0], 50 + e * (n / 2 * 4.6 + 0.9), y + 4.6, 0, 0.60, 0.40, 0.74); yield; }

    // (a bench of the same grain over a wider window: what is drawn on it comes out e times smaller, its middle (x, y) in the middle; then laid over the other)
    const menor = (b, e, x, y) => { const c = banca(b.N, x + (b.x0 - 50) / e, y + (b.y0 - 50) / e, 100 / e); c.D = b.D; c.T = b.T; c.S = b.S; c.E = b.E; b.E.fill(0); return c; }, sobre = (b, c) => { for (let i = 0; i < b.n; i++) if (c.H[i] > 0.25) b.H[i] = c.H[i]; b.E.fill(0); b.e = 0; };
    // A die-cutter's licence. Of a long row of columns, as many as there is room for, an even number of them, thicker, with the way in wider than the rest; a row behind another is not seen. Of the
    // windows behind them, one to each space; of those of a long wall, as many as can be told apart. deus: who lives in a temple stands in its door, seen between the two columns of the middle
    const INC = 0.60, fileiras = (E, e, deus) => {
      const porAltura = (Q, a, b) => { const M = new Map(); for (const q of Q) { const k = q[a] + '/' + q[b]; if (!M.has(k)) M.set(k, []); M.get(k).push(q); } return [...M.values()]; }, some = new Set(), poe = [], R = [], larga = (V, x) => { const L = V.length ? [[]] : []; for (let i = 0; i < V.length; i++) { const g = i ? x(V[i]) - x(V[i - 1]) : 0, m = (x(V[V.length - 1]) - x(V[0])) / Math.max(1, V.length - 1); if (i && g > m * 2.4) L.push([]); L[L.length - 1].push(V[i]); } return L; };
      for (const Q of porAltura(E.filter(q => q[0] === 'c' && !q[6]), 3, 4)) { const v = Math.max(...Q.map(q => q[1])); for (const q of Q) some.add(q); const V = Q.filter(q => q[1] === v).sort((p, q) => p[2] - q[2]).filter((q, i, A) => !i || q[2] - A[i - 1][2] > 0.05);
        for (const L of larga(V, q => q[2])) { const n = Math.min(L.length, Math.max(...L.map(q => q[7] || 1))), x0 = L[0][2], x1 = L[L.length - 1][2], W = (x1 - x0) * e, m = n < 4 ? n : Math.min(n, Math.max(4, 2 * Math.floor((W / 6.4 + 1) / 2))), g = (x1 - x0) / (m - 2 + 1.35), xs = m < 4 ? L.slice(0, m).map((q, j) => (m > 1 ? x0 + (x1 - x0) * j / (m - 1) : x0)) : Array.from({ length: m }, (_, j) => x0 + g * (j + (j >= m / 2 ? 0.35 : 0))), r = Math.min(m < 4 ? Math.max(L[0][5], 1.05 / e) : cl(0.19 * g * e, 1.05, 2.0) / e, Math.max(0.6 / e, 0.115 * (L[0][4] - L[0][3]))); for (const x of xs) poe.push(['c', v, x, L[0][3], L[0][4], r, 0]); if (m > 3) R.push({ v, xs, y0: L[0][3], y1: L[0][4], r }); } }
      const portas = E.filter(q => q[0] === 'o' && q[7]);
      for (const Q of porAltura(E.filter(q => q[0] === 'o' && !q[7]), 3, 5)) { for (const q of Q) some.add(q); let V = Q.slice().sort((p, q) => p[2] - q[2]); const w0 = q => q[4] - q[2], meio = q => (q[2] + q[4]) / 2, abre = (q, x, l) => { const w = Math.min(l, Math.max(w0(q), 1.8 / e)); poe.push(['o', q[1], x - w / 2, q[3], x + w / 2, q[5], q[6], 0]); };
        for (const f of R) { const D = V.filter(q => q[1] <= f.v && meio(q) > f.xs[0] - f.r && meio(q) < f.xs[f.xs.length - 1] + f.r); if (D.length < 2) continue; V = V.filter(q => !D.includes(q)); for (let j = 1; j < f.xs.length; j++) { const x = (f.xs[j] + f.xs[j - 1]) / 2, l = f.xs[j] - f.xs[j - 1]; if (deus && 2 * j === f.xs.length || portas.some(p => Math.abs(meio(p) - x) < l * 0.5 && p[5] > D[0][3])) continue; abre(D[0], x, l * 0.40); } }
        for (const L of larga(V, meio)) { const n = L.length, a = meio(L[0]), b = meio(L[n - 1]), m = n < 2 ? n : Math.max((b - a) * e > 3.4 ? 2 : 1, Math.min(n, Math.floor((b - a) * e / 5.6) + 1)); for (let j = 0; j < m; j++) abre(L[0], m < 2 ? (a + b) / 2 : a + (b - a) * j / (m - 1), m < 2 ? 9 : (b - a) / (m - 1) * 0.5); } }
      const f = deus && R.sort((p, q) => q.v - p.v)[0]; if (f) { const m = f.xs.length / 2, l = f.xs[m] - f.xs[m - 1] - f.r * 1.2; for (const p of portas) if (Math.abs((p[2] + p[4]) / 2 - (f.xs[m] + f.xs[m - 1]) / 2) < l) some.add(p); poe.push(['e', f.v + 0.1, (f.xs[m] + f.xs[m - 1]) / 2, f.y0, (f.y1 - f.y0) * 0.84, 1, l]); }
      return E.filter(q => !some.has(q)).concat(poe).map((q, i) => [q[1] + (q[0] === 'c' ? 0.2 : 0) + i * 1e-5, q]).sort((p, q) => p[0] - q[0]).map(q => (q[1][1] % 1 ? [q[1][0], Math.floor(q[1][1]), ...q[1].slice(2)] : q[1]));
    };
    // somebody of stone or of bronze, standing: the weight on one leg, the cloak over the shoulder and round the waist, a hand on the hip and the other on the spear, the head turned to look aside
    function* figura(b, x, y, h, z, arma) { const u = h / 10, H = b.H, P = Q => muda(Q, x, y, u), g = Math.min(1, u / 2.4); if (arma) lanca(b, x + 2.35 * u, y, -PI / 2, h * 1.02 - 7, z);
      for (const [X, l] of [[-0.62, -0.25], [0.72, 0.3]]) placa(b, P([[X - 0.42, -0.35], [X + l, 0.12], [X + 0.42, -0.35], [X, -0.6]]), z + 0.3, { r: 0.5 * u, h: 0.6 * g, corte: 0.3 }); // (feet)
      vara(b, P([[-1.35, -7.45], [-2.35, -6.0], [-1.35, -4.75]]), t => u * (0.44 - 0.14 * t), z + 0.2, { h: 0.9 * g });
      placa(b, P([[-1.35, -0.25, 1], [-1.45, -2.2], [-1.2, -4.3], [-1.45, -5.6], [-1.75, -6.8], [-1.45, -7.75], [-0.5, -8.15], [0.45, -8.15], [1.35, -7.8], [1.65, -6.9], [1.25, -5.5], [1.0, -4.4], [1.45, -2.3], [1.5, -0.25, 1], [0.7, -0.45], [0.1, -0.2], [-0.6, -0.4]]), z + 0.5, { r: 1.25 * u, h: 1.5 * g + 0.4, corte: 0.6 }); yield;
      monte(b, x + 0.55 * u, y - 2.7 * u, 0.62 * u, 1.2 * u, 0.1, 0.75 * g); monte(b, x - 0.66 * u, y - 6.6 * u, 0.62 * u, 0.55 * u, 0, 0.4 * g); monte(b, x + 0.6 * u, y - 6.65 * u, 0.62 * u, 0.55 * u, 0, 0.4 * g);
      // (the folds: falling from the hip, hanging between the knees; the roll of cloth that crosses from the shoulder)
      for (const [Q, w, k] of [[[[-0.95, -4.3], [-1.05, -2.2], [-0.95, -0.5]], 0.15, 0.6], [[[-0.45, -4.4], [-0.42, -2.4], [-0.5, -0.6]], 0.17, 0.75], [[[0.02, -4.2], [0.1, -2.2], [0.12, -0.4]], 0.18, 0.8], [[[1.1, -2.6], [1.12, -1.4], [1.02, -0.5]], 0.15, 0.6], [[[0.62, -1.7], [0.6, -0.5]], 0.13, 0.5], [[[-1.1, -5.4], [-0.4, -4.95], [0.7, -5.1]], 0.12, 0.45]]) cava(b, P(Q), w * u, k * g);
      vara(b, P([[-1.5, -7.6], [-0.5, -6.3], [0.55, -5.2], [1.15, -4.55]]), t => u * (0.30 + 0.12 * Math.sin(t * PI)), z + 1.5 * g + 0.6, { h: 0.7 * g, f: v => -0.3 * g * Math.pow(Math.abs(Math.cos(v * 3.1)), 5) }); vara(b, P([[-1.2, -4.45], [0, -4.25], [1.1, -4.55]]), 0.30 * u, z + 1.4 * g + 0.6, { h: 0.7 * g, f: v => -0.25 * g * Math.pow(Math.abs(Math.cos(v * 3.1)), 5) }); yield;
      vara(b, P([[1.3, -7.5], [2.3, -6.55], [2.4, -7.7]]), t => u * (0.44 - 0.12 * t), z + 0.9 * g + 0.2, { h: 0.9 * g }); if (arma) conta(b, x + 2.36 * u, y - 7.85 * u, 0.36 * u, 0.9);
      // (the head, from the side; the hair bound with a band, a knot behind)
      const C = Q => muda(Q, x + 0.05 * u, y - 9.0 * u, u * 0.92); vara(b, P([[-0.02, -7.9], [0, -8.7]]), 0.46 * u, z + 0.5, { h: 0.8 * g }); placa(b, C([[-0.6, 0.35], [-0.72, -0.25], [-0.45, -0.8], [0.1, -0.98], [0.55, -0.72], [0.68, -0.3], [0.72, -0.1], [0.98, 0.16], [0.76, 0.26], [0.78, 0.44], [0.68, 0.54], [0.6, 0.86], [0.2, 0.92], [-0.2, 0.7]]), z + 0.9, { r: 0.7 * u, h: 1.4 * g + 0.2, corte: 0.6, passo: 0.3 });
      placa(b, C([[-0.62, 0.62], [-0.98, 0.2], [-0.88, -0.45], [-0.5, -0.95], [0.12, -1.14], [0.62, -0.82], [0.66, -0.5], [0.2, -0.42], [0.0, -0.05], [-0.18, 0.35]]), z + 1.5 * g + 0.6, { r: 0.4 * u, h: 0.7 * g, corte: 0.3, passo: 0.3, f: (o, X, Y) => -0.34 * g * Math.pow(Math.abs(Math.cos(Math.atan2(Y - y + 9.1 * u, X - x + 0.1 * u) * 9)), 4) }); baga(b, x - 0.86 * u, y - 8.62 * u, 0.34 * u, null, z + 0.8); vara(b, C([[0.68, -0.52], [0.1, -0.46], [-0.85, 0.02]]), 0.13 * u, z + 2.0 * g + 0.6, { h: 0.5 * g }); conta(b, x + 0.52 * u, y - 9.1 * u, 0.12 * u, 0.7); yield; }
    const FEITOS = {
      // a town taken: a tree with its branches lopped, dressed in the arms of the field — the helmet, and under a hand of bare trunk the cuirass; at one end of the beam a shield by its strap,
      // at the other the sword in its sheath before two spears; the greaves at its foot —, and under the ground line, small, the town
      *conquista(b0, m, q, d, S) { const g = q.povo === 'grego', b = menor(b0, g ? 0.98 : 0.94, 50, 50.6), H = b.H, x = 50, y0 = 73.6, pende = (P, w) => vara(b, P, w || 0.34, 1.9, { h: 0.5 }); b0.leg = g ? [[150, 212, 39.6], [-32, 30, 39.6]] : [[150, 210, 38.6], [-30, 30, 38.6]];
        vara(b, [[18, y0 + 0.5], [50, y0 + 0.7], [82, y0 + 0.5]], 0.66, 1.0, { h: 0.8 }); yield* cidade(b, x, 84.8, 35, 8.6, 1.2);
        lanca(b, x + 7.6, y0, -1.205, 46.5, 0.9); lanca(b, x + 26.4, y0, -1.905, 46, 0.9); yield;
        vara(b, [[x + 0.3, y0], [x - 0.4, 52], [x + 0.2, 30], [x, 19]], t => 2.05 - 0.45 * t, 1.3, { h: 1.6, f: (u, s) => 0.22 * Math.sin(s * 74 + u * 3) + 0.18 * Math.sin(u * 7 + s * 9) }); for (const [X, Y, a, l] of [[x + 0.6, 69.2, -0.75, 4.4], [x - 0.8, 65.6, -2.3, 3.8], [x + 0.6, 36.4, -0.5, 3.4]]) vara(b, [[X, Y], [X + Math.cos(a) * l, Y + Math.sin(a) * l]], 0.95, 1.5, { h: 1.1 });
        vara(b, [[x - 21, 42.2], [x - 11, 40.8], [x, 41.2], [x + 11, 40.6], [x + 21, 42.4]], 1.35, 1.6, { h: 1.4, f: (u, s) => 0.18 * Math.sin(s * 61 + u * 2) }); for (const e of [-1, 1]) conta(b, x + e * 20.6, 42.3, 1.0, -0.35); for (const [X, Y, r] of [[-3.4, 73.2, 1.9], [3.2, 73.4, 1.7], [0.2, 73, 2.1], [-6, 73.6, 1.2], [5.8, 73.7, 1.1]]) baga(b, x + X, Y, r, null, 1.0); yield;
        const X1 = x - 19.6, ry = g ? 9.8 : 11.6; pende([[X1 + 1.4, 40.8], [X1 - 4.4, 50.4]]); pende([[X1 + 1.8, 40.8], [X1 + 5.4, 50]]); yield* escudo(b, X1, 47.6 + ry, g ? 9.8 : 7.8, ry, 0.09, 2.0, q.povo);
        pende([[x + 17.6, 40.8], [x + 15.8, 49]]); pende([[x + 18.4, 40.8], [x + 20.4, 53.6]]); { const P = Q => muda(Q, x + 17.6, 54.6, 1, -0.30); placa(b, P([[-1.75, -6.4, 1], [1.75, -6.4, 1], [1.5, 9.6], [0.9, 13.4], [0, 14.6], [-0.9, 13.4], [-1.5, 9.6]]), 2.1, { r: 1.7, h: 1.5 }); for (const v of [-3.6, 2.6, 10.6]) vara(b, P([[-1.9, v], [1.9, v]]), 0.5, 3.3, { h: 0.5 }); vara(b, P([[0, -6.6], [0, -11.4]]), 0.95, 2.3, { h: 1.2, f: (u, t) => -0.3 * Math.pow(Math.abs(Math.cos(t * 9)), 6) }); placa(b, P(g ? [[-2.9, -7.5], [0, -6.3], [2.9, -7.5], [2.6, -6.1], [0, -5.3], [-2.6, -6.1]] : ret(-2.7, -7.6, 2.7, -5.9)), 2.7, { r: 0.7, h: 0.9 }); baga(b, ...P([[0, -12.2]])[0], 1.35, null, 2.4); } yield;
        for (const e of [-1, 1]) { const P = Q => muda(Q, x + e * 7.4, 67, 1, -e * 0.16); placa(b, P([[-2, -5.4], [-2.5, -1.8], [-1.9, 2], [-1.7, 5.4, 1], [1.7, 5.4, 1], [1.9, 2], [2.5, -1.8], [2, -5.4], [0, -6.6]]), 1.7, { r: 2.0, h: 1.8 }); monte(b, x + e * 7.4 - e * 0.6, 62.8, 1.7, 1.6, 0, 0.7); cava(b, P([[0, -2.8], [0, 4.8]]), 0.4, 0.4); } yield;
        yield* couraca(b, x, 49.4, 1.0, 2.8); yield* capacete(b, x - 0.7, 24.4, 0.88, 3.0, q.povo); sobre(b0, b); },
      // a town that is theirs again: its gate stands open, hung with leaves, and a palm on each side of the way
      *volta(b, m, q, d, S) { const g = q.povo === 'grego', H = b.H; b.leg = g ? [[158, 202, 39.6], [-22, 22, 39.6]] : [[160, 200, 38.6], [-20, 20, 38.6]]; yield* exergo(m, 77.4, S, d, 4); const x = 50, y0 = 77, am = (u, v, n, t, z) => { for (let j = 0; j < n; j++) placa(b, ret(u + (v - u) * (j + 0.12) / n, t - 2.6, u + (v - u) * (j + 0.66) / n, t + 0.3), z, { r: 0.7, h: 0.6, corte: 0.4 }); }, fiada = (o, X, Y) => { const f = (y0 - Y) / 3.1, r = Math.floor(f); if (r > 1) return 0; const c = Math.abs((X / 5.4 + (r & 1) * 0.5) % 1), v = Math.min(f - r, 1 - f + r) * 3.1, u = Math.min(c, 1 - c) * 5.4; return -0.35 * Math.max(Math.exp(-((v / 0.32) ** 2)), Math.exp(-((u / 0.32) ** 2))); };
        yield* palma(b, [[24.6, 77], [18.6, 64], [17.6, 50], [22, 35.4]], 8.0, 1.0, d); yield* palma(b, [[75.4, 77], [81.4, 64], [82.4, 50], [78, 35.4]], 8.0, 1.0, d);
        placa(b, ret(x - 12, 36, x + 12, y0), 1.6, { r: 0.7, h: 0.6 }); am(x - 12, x + 12, 5, 36, 1.7); yield;
        // (the way through: dark; the arch over it; the two leaves thrown back against its sides, their planks and their bands)
        placa(b, [[x - 8.4, y0, 1], [x - 8.4, 54.6], [x - 6, 48.4], [x, 45.4], [x + 6, 48.4], [x + 8.4, 54.6], [x + 8.4, y0, 1]], 0.2, { r: 0.4, h: 0, corte: 0, m: 0 }); vara(b, [[x - 9.3, y0], [x - 9.3, 54.6], [x - 6.6, 47.6], [x, 44.4], [x + 6.6, 47.6], [x + 9.3, 54.6], [x + 9.3, y0]], 1.15, 2.6, { h: 1.0, f: (u, t) => -0.35 * Math.pow(Math.abs(Math.cos(t * 44)), 16) }); yield;
        for (const e of [-1, 1]) { placa(b, [[x + e * 8.2, y0, 1], [x + e * 8.2, 54.6], [x + e * 7.2, 51], [x + e * 3.9, 54.4, 1], [x + e * 3.9, 74.8, 1]], (X) => 2.4 - 0.32 * Math.abs(X - x - e * 8.2), { r: 0.5, h: 0.4, f: (o, X) => -0.3 * Math.pow(Math.abs(Math.cos((X - x - e * 8.2) * 2.2)), 14) }); for (const Y of [59, 70.4]) vara(b, [[x + e * 8, Y], [x + e * 4.1, Y - 0.4]], 0.6, 2.4, { h: 0.7 }); } yield;
        for (const e of [-1, 1]) { const X = x + e * 16.6; placa(b, ret(X - 5.6, 30.4, X + 5.6, y0), 3.0, { r: 3.6, h: 2.6, corte: 0.9, f: fiada }); vara(b, [[X - 6.2, 33], [X + 6.2, 33]], 0.8, 4.8, { h: 0.9 }); am(X - 6.4, X + 6.4, 4, 30.6, 4.2); placa(b, [[X - 1.1, 48.4, 1], [X - 1.1, 42.6], [X, 41.2], [X + 1.1, 42.6], [X + 1.1, 48.4, 1]], 3.2, { r: 0.4, h: 0, corte: 0, m: 0 }); placa(b, ret(X - 0.7, 57, X + 0.7, 63.6), 3.6, { r: 0.4, h: 0, corte: 0, m: 0 }); yield; }
        // (the garland: leaves on a rope from tower to tower, its two ends hanging)
        const L = linha([[x - 12.6, 35], [x - 8, 40.4], [x, 42.6], [x + 8, 40.4], [x + 12.6, 35]], false, 0.4); for (let j = 0; j < 15; j++) { const s = 0.02 + j / 15, p = EM(L, s), p2 = EM(L, s + 0.02), a = Math.atan2(p2[1] - p[1], p2[0] - p[0]), e = j < 7 ? 1 : -1; for (const k of [-1, 1]) folha(b, p[0], p[1], (e > 0 ? a : a + PI) + k * 0.5, 4.6, 1.15, { z0: 4.0, z: 0.3, h: 1.0, curva: -k * 0.3 }); if (j % 4 === 3) yield; } baga(b, x, 42.4, 1.3, null, 4.6); for (const e of [-1, 1]) { baga(b, x + e * 12.6, 34.8, 1.3, null, 5.2); tira(b, [[x + e * 12.6, 35.4], [x + e * 13.8, 40], [x + e * 12.4, 44.6], [x + e * 14, 49]], 0.95, 4.9, e); } yield; },
      // a field won: the shield over the crossed spears, the helmet, the palm
      *batalha(b, m, q, d, S) { const g = q.povo === 'grego'; if (!g) b.leg = [[-46, 46, 37.4], [134, 226, 37.4]]; lanca(b, 27, 80, -0.98, 64, 1.0); lanca(b, 73, 80, -PI + 0.98, 64, 1.0); yield* palma(b, [[29, 78], [22.6, 64], [21.6, 48], [27.6, 32], [35, 25]], 9.2, 1.0, d); yield* palma(b, [[71, 78], [77.4, 64], [78.4, 48], [72.4, 32], [65, 25]], 9.2, 1.0, d); yield* escudo(b, 50, 56, g ? 17.5 : 13.6, g ? 17.5 : 20, 0, 2.4, q.povo); yield* capacete(b, 49.4, 28.4, 1.32, 3.4, q.povo); for (const s of [-1, 1]) tira(b, [[50, 79], [50 + s * 5, 82], [50 + s * 9.4, 79.8], [50 + s * 14.4, 82.4]], 1.2, 1.2, s); baga(b, 50, 78.6, 1.7, null, 1.6); },
      // a new reign: the sceptre with the band of the kings tied round it (the Greek); the ivory seat and the wreath over it (the Roman)
      *reinado(b, m, q, d, S) {
        if (q.povo === 'grego') { yield* coroa(b, 50, 50, 38, 0.9, { n: 16, l: 6.6, w: 1.32, bagas: 1 }, d);
          // (the sceptre behind; the seat of the kings from the side: the back's scroll, the turned feet, the cushion, the stool; on it the band, its ends hanging)
          const B0 = b; b = menor(B0, 0.80, 49.2, 47.4); const H = b.H; vara(b, [[70, 76], [62, 16.6]], 0.85, 1.0, { h: 1, f: (u, t) => -0.3 * Math.exp(-((((t * 8) % 1 - 0.5) / 0.1) ** 2)) }); baga(b, 61.6, 16.6, 1.6, null, 1.2); for (const e of [-1, 0, 1]) folha(b, 61.7, 15.6, -PI / 2 - 0.1 + e * 0.7, 5.6, 1.3, { z0: 1.2, z: e ? 0 : 0.4, h: 1, curva: -e * 0.8 }); yield;
          const pe = (x, y0, y1, z) => { vara(b, [[x, y0], [x, y1]], t => 1.0 + 0.75 * Math.exp(-(((t - 0.16) / 0.10) ** 2)) + 0.55 * Math.exp(-(((t - 0.52) / 0.06) ** 2)) + 0.8 * Math.exp(-(((t - 0.96) / 0.07) ** 2)), z, { h: 1.3, f: (u, t) => -0.45 * Math.exp(-(((t - 0.30) / 0.02) ** 2)) - 0.45 * Math.exp(-(((t - 0.72) / 0.02) ** 2)) }); };
          pe(35.4, 57, 76, 1.2); pe(57.6, 57, 76, 1.2); vara(b, [[35.4, 69.4], [57.6, 69.4]], 0.7, 1.3); pe(32, 57.6, 78, 2.6); pe(62, 57.6, 78, 2.6); vara(b, [[32, 70.6], [62, 70.6]], 0.85, 2.4); yield;
          vara(b, [[31.4, 59], [30.6, 46], [28.4, 34], [25.6, 26.4], [22.4, 23.4], [20.8, 25.8], [23, 27.6]], t => 2.0 - 0.7 * t, 2.6, { h: 1.4 }); for (const y of [34, 40, 46]) vara(b, [[29.4 + (y - 34) * 0.1, y], [35 + (y - 34) * 0.1, y - 0.6]], 0.6, 1.8); vara(b, [[30.8, 46.6], [46, 46.2], [61.4, 46.8]], 1.15, 2.8, { h: 1.1 }); baga(b, 62.4, 46.8, 1.7, null, 3.0); vara(b, [[60.6, 47], [60.2, 52], [61.4, 57]], t => 1.0 + 0.6 * Math.exp(-(((t - 0.5) / 0.14) ** 2)), 2.7, { h: 1.1 }); yield;
          placa(b, ret(29.6, 55.4, 64.4, 59.2), 3.2, { r: 1.2, h: 0.9 }); for (let j = 0; j < 8; j++) conta(b, 33 + j * 4, 57.3, 0.72, 0.9); placa(b, [[31.4, 55.6, 1], [32, 52.4], [40, 51], [50, 50.8], [58, 51.2], [62, 52.6], [62.6, 55.6, 1]], 3.1, { r: 2.4, h: 1.7 }); cava(b, [[33, 54.4], [47, 53.4], [61, 54.4]], 0.3, 0.45); placa(b, ret(64.8, 74.8, 80.6, 77.6), 1.8, { r: 0.9, h: 0.9 }); for (const x of [67, 78.4]) placa(b, ret(x - 1.4, 77.4, x + 1.4, 79.6), 1.6, { r: 0.6, h: 0.7 }); yield;
          const f = (P, w, z) => risco(b, P, w, (i, u, t, c) => { const v = Math.abs(u); H[i] = lerp(H[i], z + 0.5 * Math.sqrt(1 - (2 * t - 1) ** 2) + 0.4 * Math.exp(-(((v - 0.74) / 0.14) ** 2)), c); }, { m: 0.7, f2: (i, v, t, c) => { if (H[i] > 0.2) H[i] = Math.max(0.2, H[i] - 0.8 * (1 - v) * (1 - c)); } }); const E = (a0, a1) => Array.from({ length: 16 }, (_, j) => { const e = a0 + (a1 - a0) * j / 15; return [46.4 + Math.cos(e) * 8.4, 48.6 + Math.sin(e) * 2.7]; }); f(E(-PI, 0), 1.05, 3.6); f(E(PI, 0), 1.5, 5.0); for (const e of [-1, 1]) tira(b, [[46.4 + e * 8.2, 49], [46.4 + e * 9.6, 54], [46.4 + e * 7.8, 59.4], [46.4 + e * 9.8, 65.4]], 1.25, 4.4, e); yield; sobre(B0, b);
        } else { yield* exergo(m, 78, S, d, 4); b.leg = [[-44, 24, 37.4], [156, 224, 37.4]];
          for (const [s, z] of [[1, 1.4], [-1, 2.6]]) { const P = [[50 - s * 17, 77.4], [50 - s * 14.6, 71], [50 - s * 4, 64.6], [50 + s * 8, 60.6], [50 + s * 14.6, 54]]; vara(b, P, t => 2.3 - 0.7 * Math.sin(t * PI), z, { h: 1.6 }); cava(b, P, 0.5, 0.5); placa(b, ret(50 - s * 17 - 3, 75.8, 50 - s * 17 + 3, 77.8), z + 0.6, { r: 0.7, h: 0.8 }); } baga(b, 50, 63, 2.0, null, 3.6); yield;
          placa(b, ret(29.6, 50.4, 70.4, 54.4), 3.4, { r: 1.2, h: 1.0 }); for (let j = 0; j < 9; j++) conta(b, 32.8 + j * 4.3, 52.4, 0.8, 0.9); placa(b, [[30, 50.6, 1], [31, 47.2], [40, 46], [50, 45.8], [60, 46], [69, 47.2], [70, 50.6, 1]], 3.0, { r: 2.6, h: 1.8 }); cava(b, [[31.4, 49.4], [50, 48.4], [68.6, 49.4]], 0.35, 0.45); for (const s of [-1, 1]) for (let j = 0; j < 4; j++) vara(b, [[50 + s * (19.4 + j * 0.2) - s * j * 0.7, 54.4], [50 + s * (19.8 + j * 0.3) - s * j * 0.7, 58.6]], 0.4, 2.2); yield;
          yield* coroa(b, 50, 32, 9.8, 2.0, { n: 7, l: 5.6, w: 1.45, abre: 0.02 }, d); } },
      // the great work: its own form seen from the front, cut in five planes. fachada: { w, h, els }, in metres from the middle of its foot
      *obra(b, m, q, d, S) { const g = q.povo === 'grego', F = q.job.fachada, H = b.H, Rm = g ? 39 : 36.4, roda = F.els.some(E => E[0] === 'A' || E[0] === 'T'), al = roda ? 1 : cl(F.w / F.h / 1.9, 1, 1.32), fora = []; for (const E of F.els) { const [k, , ...a] = E; if (k === 'q' || k === 'f' || k === 't') fora.push(...a[0]); else if (k === 'c') fora.push([a[0], a[2]]); else if (k === 'm') fora.push([a[0], a[2]], [a[0] + a[3] * 0.7, a[1] + (a[2] - a[1]) * 0.7]); else if (k === 'b') fora.push([a[0] - a[3], a[2]], [a[0] + a[3], a[2]]); else if (k === 'd' || k === 'e') fora.push([a[0], a[1] + a[2]]); else if (k === 'A') { const [ra, rb, h] = a, B = rb * INC, h1 = h * 0.9 + B, up = ra * 0.13; fora.push([ra, B * 0.6], [ra * 0.7, B * 0.16], [ra, h1], [ra * 0.7, h1 + B * 0.71 + up], [0, h1 + B + up]); } else if (k === 'T') { const [R, , yc, t, up, , , An] = a, h = yc + An[An.length - 1][1] * up; fora.push([R, 0], [R, h], [R * 0.87, h + R * 0.5 * t], [R * 0.5, h + R * 0.87 * t], [0, h + R * t]); } else fora.push([a[0], a[1]], [a[2], a[3]], [a[0], a[3]]); }
        // (as large as the field lets it: its feet and its shoulders inside the ring; its ground line where that asks for it. A wide one is cut a little taller than it stands)
        let e = 0, y0 = 70; for (let f = 15; f <= 26; f += 0.5) { let s = 1e3; for (const [x, y1] of fora) { const y = y1 * al, q2 = x * x + y * y; if (q2 < 0.01) continue; const D = f * f * y * y - q2 * (f * f - Rm * Rm); s = Math.min(s, (f * y + Math.sqrt(Math.max(0, D))) / q2); } if (s > e) { e = s; y0 = 50 + f; } }
        const X = x => 50 + x * e, Y = y => y0 - y * e * al, px = 1 / b.k, topo = Math.min(...fora.map(p => Y(p[1]))), E = fileiras(F.els, e, q.job.deus), cs = E.filter(E => E[0] === 'c' && !E[6]); let c = 0;
        yield* exergo(m, y0, S, d, y0 > 71 ? 3 : 4, F.els[0][0] === 'A'); if (y0 < 71.5) formiga(b, 50, y0 + 13.6, 0.92, -0.06, 0.7); // (the mark of the house that struck it)
        // (the boughs of the wreath begin clear above its shoulders; where no room is left for them, the marks go round)
        { let yo = y0; for (const [x, y] of fora) if (Math.hypot(x * e, Y(y) - 50) > 33.4) yo = Math.min(yo, Y(y)); const de = Math.acos(cl((yo - 56.6) / 38.4, -1, 1)), n = Math.round((PI - de - 0.24) * 38.4 / 5.1); if (g && topo > 22 && n > 8) yield* coroa(b, 50, 50, 38.4, 0.9, { n, de, l: 6.4, w: 1.28, bagas: 1 }, d); else { const l = Math.asin(cl((y0 - 55.5) / 37.4, -1, 1)) * 180 / PI; b.leg = [[180 - l, 360 + l, g ? 39.6 : 38.6]]; } }
        // (what is behind lies low: the roof lowest, the wall behind the columns at a third of their height, a wing that steps forward between the two; the columns stand highest, and what they carry)
        const larg = Math.max(0, ...E.map(E => (E[0] === 'f' ? E[2][2][0] - E[2][0][0] : 0))), NIVEL = [0.9, 1.2, 1.7, 2.4, 2.9], carrega = a => cs.find(c => Math.abs(a[1] - c[4]) < 0.75 && a[0] <= c[2] + c[5] * 2 && a[2] >= c[2] - c[5] * 2);
        for (const [k, v, ...a] of E) { let z = NIVEL[v];
          if (k === 'r' || k === 'q') { const P = k === 'q' ? a[0].map(p => [X(p[0]), Y(p[1]), 1]) : ret(X(a[0]), Y(a[3]), X(a[2]), Y(a[1])), y1 = Math.max(...P.map(p => p[1])), y2 = Math.min(...P.map(p => p[1])), hp = y1 - y2, w = Math.max(...P.map(p => p[0])) - Math.min(...P.map(p => p[0])), chao = y1 > y0 - 0.4, lp = Math.max(0.2, 0.6 * px);
            if (k === 'r' && hp < 7 && w > hp * 2.4 && chao) { const n = Math.max(1, Math.round(hp / 1.9)); yield* chapa(b, P, 2.7, { r: 0.45, h: 0.35, corte: 0.45, f: (o, x, y) => { const t = (y - y2) / hp * n, j = Math.min(n - 1, Math.floor(t)); return 0.55 * j - (j ? 0.55 * Math.exp(-(((t - j) / 0.14) ** 2)) : 0); } }); }
            else { if (k === 'r' && hp < 6 && carrega(a)) z = 3.3; yield* chapa(b, P, z, { r: 0.7, h: 0.45, corte: 0.45, f: hp < 7 || w < 6 || k === 'q' ? null : (o, x, y) => { const q = (y1 - y) / 2.7, r = Math.floor(q); if (r > 1) return 0; const t = Math.min(q - r, 1 - q + r) * 2.7, u = Math.abs(((x - 50) / 5.4 + (r & 1) * 0.5) % 1), c = Math.min(u, 1 - u) * 5.4; return -0.26 * Math.max(Math.exp(-((t / lp) ** 2)), Math.exp(-((c / lp) ** 2))); } }); } }
          else if (k === 's') { const n = Math.min(12, Math.max(3, Math.round((a[3] - a[1]) * e * al / Math.max(1.5, 4 * px)))), t = Y(a[3]), f = Y(a[1]); yield* chapa(b, ret(X(a[0]), t, X(a[2]), f), Math.max(z, 2.2), { r: 0.3, h: 0.1, f: (o, x, y) => 0.9 * (y - t) / (f - t) - 0.6 * Math.pow(Math.abs(Math.cos((y - t) / (f - t) * n * PI)), 8) }); }
          else if (k === 'b') { const w = a[3] * e, x = X(a[0]), t = Y(a[2]), f = Y(a[1]); placa(b, ret(x - w, t, x + w, f), z, { r: 0.4, h: 0.3, f: (o, X) => 1.5 * Math.sqrt(Math.max(0, 1 - ((X - x) / w) ** 2)) - (f - t > 2.6 ? 0.8 * Math.pow(Math.abs(Math.cos(Math.asin(cl((X - x) / w, -1, 1)) * 5)), 10) : 0) }); vara(b, [[x - w * 1.02, t], [x + w * 1.02, t]], 0.5, z + 1.1, { h: 0.6 }); }
          else if (k === 'c') { const w = Math.max(0.6, a[3] * e), x = X(a[0]), t = Y(a[2]), f = Y(a[1]); if (a[4]) { vara(b, [[x, f], [x, t]], w, z, { h: Math.min(2.4, w * 0.7), f: u => -0.3 * Math.pow(Math.abs(Math.cos(Math.asin(cl(u, -1, 1)) * 7)), 6) }); } else { vara(b, [[x, f], [x, t]], s1 => w * (1 - 0.14 * s1 + 0.05 * Math.sin(s1 * PI)), 3.0, { h: Math.min(2.3, 0.9 + w * 0.8), f: w * b.k > 3.2 ? u => -0.36 * Math.pow(Math.abs(Math.sin(Math.asin(cl(u, -1, 1)) * 3)), 4) : undefined }); placa(b, ret(x - w * 1.5, t - 0.3, x + w * 1.5, t + Math.max(1.0, w * 0.6)), 4.1, { r: 0.45, h: 0.6, corte: 0.35 }); placa(b, ret(x - w * 1.4, f - Math.max(0.8, w * 0.5), x + w * 1.4, f + 0.2), 3.9, { r: 0.4, h: 0.6, corte: 0.35 }); } }
          else if (k === 'f') { const P = a[0].map(p => [X(p[0]), Y(p[1]), 1]), [A, C, B] = P, w = B[0] - A[0], hp = A[1] - C[1], t = cl(w / 40, 0.62, 1), leva = !!carrega([a[0][0][0], a[0][0][1] - 0.9, a[0][2][0]]) || v > 2, z1 = leva ? 3.0 : 1.9; placa(b, P, z1 - 0.8, { r: 0.4, h: 0.1 }); vara(b, P, 0.95 * t, z1, { h: 1.0 }); vara(b, [A, B], 0.75 * t, z1, { h: 0.9 });
            // (its horns, and the palm leaf at its peak; within it a bough on each side of what is there)
            if (w > 13 && w > larg * e * 0.85) { for (const [u, l] of [[-1.15, 2.3], [1.15, 2.3], [-0.6, 3.0], [0.6, 3.0], [0, 3.6]]) folha(b, C[0], C[1] - 0.4, -PI / 2 + u, l * t * 1.1, 0.72 * t, { z0: z1 + 0.2, z: 0, h: 0.8, curva: u * 0.3, corte: 0.4 }); baga(b, C[0], C[1] - 0.6, 0.8 * t, null, z1 + 0.7); for (const [Q, s] of [[A, -1], [B, 1]]) for (const [u, l] of [[1.25, 2.4], [0.65, 2.5], [0.1, 2.3]]) folha(b, Q[0], Q[1] - 0.2, -PI / 2 + s * u, l * t, 0.62 * t, { z0: z1 + 0.2, z: 0, h: 0.7, curva: -s * 0.4, corte: 0.4 }); }
            if (hp > 5.6 && w > 24) for (const s of [-1, 1]) for (const [u, l] of [[0.16, 0.19], [-0.24, 0.13]]) folha(b, C[0] + s * w * 0.07, A[1] - hp * 0.26, (s > 0 ? 0 : PI) + s * u, w * l, 0.9 * t, { z0: z1 - 0.7, z: 0, h: 0.9, curva: s * 0.2, corte: 0.3 }); }
          else if (k === 't') { const Q = a[0].map(p => [X(p[0]), Y(p[1]), 1]), pa = Math.max(2.3, 4.6 * px); yield* chapa(b, Q, 0.75 + 0.12 * v, { r: 0.7, h: 0.3, f: (o, x) => -0.34 * Math.pow(Math.abs(Math.cos((x - 50) / pa * PI)), 5) + 0.12 }); }
          else if (k === 'l') { if (Y(a[1]) - Y(a[3]) > 0.36) placa(b, ret(X(a[0]), Y(a[3]), X(a[2]), Y(a[1])), carrega(a) ? 3.5 : z + 0.3, { r: 0.4, h: 0.4, corte: 0.3 }); } else if (k === 'o') { const w = (a[2] - a[0]) * e, r = a[4]; if (w * b.k < 1.6) continue; const x0 = X(a[0]), x1 = X(a[2]), t = Y(a[3]), f = Y(a[1]); placa(b, r ? [[x0, f, 1], [x0, t + w * 0.5], [x0 + w * 0.15, t + w * 0.15], [(x0 + x1) / 2, t], [x1 - w * 0.15, t + w * 0.15], [x1, t + w * 0.5], [x1, f, 1]] : ret(x0, t, x1, f), Math.max(0.35, z - (w > 2.4 ? 1.3 : 0.9)), { r: 0.3, h: 0, corte: 0, m: 0 }); if (w > 1.8) vara(b, [[x0 - 0.3, f], [x0 - 0.3, t - 0.3], [x1 + 0.3, t - 0.3], [x1 + 0.3, f]].map(p => [p[0], p[1], 1]), 0.45, z + 0.1, { h: 0.5 }); }
          else if (k === 'd') { const r = Math.max(0.6, a[2] * e); baga(b, X(a[0]), Y(a[1]), r, null, Math.max(z, 2.2)); }
          else if (k === 'm') { const r = a[3] * e, x = X(a[0]), y = Y(a[1]), h = y - Y(a[2]); yield* chapa(b, Array.from({ length: 15 }, (_, j) => [x - Math.cos(j / 14 * PI) * r, y - Math.sin(j / 14 * PI) * h, j === 0 || j === 14 ? 1 : 0]), z, { r: r * 0.8, h: Math.min(3, r * 0.45), f: (o, u, w) => { const t = cl((y - w) / h, 0, 1), k1 = Math.sqrt(Math.max(0.01, 1 - t * t)); return -0.32 * Math.pow(Math.abs(Math.cos(Math.asin(cl((u - x) / (r * k1), -1, 1)) * 5)), 10); } }); }
          else if (k === 'A') { const [ra, rb, h, nb, na, at] = a, A = ra * e, B = rb * e * INC, hh = h * e * 0.9, vr = Math.min(0.24, PI * A / nb * 0.34 / (hh / na)), cy = y0 - B - hh, x0 = 50, el = (r, u) => [x0 + Math.cos(u) * A * r, cy + Math.sin(u) * B * r], volta = (r, n) => Array.from({ length: n }, (_, j) => el(r, j / n * 2 * PI));
            // (seen from above and before it. The far side stands up behind, with its row of posts and the masts that carry the awning; the seats go down in six great steps, and so the floor lies lower
            // than the middle of the rim: r(x, y), which step the eye meets there)
            const am = 0.60, r0 = 0.33, up = A * 0.062, borda = (u, h) => { const p = el(1, u); return [p[0], p[1] - h * Math.pow(Math.max(0, -Math.sin(u)), 0.45)]; }, alto = [[...el(1, PI), 1]]; for (let j = 1; j < 30; j++) alto.push(borda(PI + PI * j / 30, up)); alto.push([...el(1, 2 * PI), 1]);
            for (let j = 0; j < 13; j++) { const u = PI + PI * (j + 0.5) / 13, p = borda(u, up), q = borda(u, up + A * 0.07); vara(b, [p, q], 0.42, 1.3, { h: 0.8 }); conta(b, q[0], q[1], 0.62, 0.9); }
            placa(b, alto, 2.1, { r: 0.5, h: 0.5, f: (o, x, y) => { const s1 = cl((x - x0) / A, -1, 1), y1 = cy - B * Math.sqrt(1 - s1 * s1), v = (y1 - y) / up; return v < 0.12 || v > 0.70 ? 0.1 : -0.9 * Math.pow(Math.abs(Math.sin(Math.acos(s1) * 21)), 1.4); } }); yield;
            const onde = (x, y) => { const X = (x - x0) / A, p = (y - cy) / B - am, r = (am * p + Math.sqrt(am * am * p * p + (1 - am * am) * (X * X + p * p))) / (1 - am * am); return [r, Math.atan2(p + am * r, X)]; };
            yield* placas(b, volta(1, 64), 3.0, { r: 0.5, h: 0.5, f: (o, x, y) => { const [r, u] = onde(x, y); if (r > 0.955) return 0.75; if (r < r0) return -3.0; const g = (r - r0) / (0.955 - r0) * 6, j = Math.floor(g), t = g - j; let q = -2.9 + 0.55 * (j + sm(0.02, 0.36, t)) - 0.42 * Math.exp(-(((t - 0.02) / 0.10) ** 2)); if (j > 0) q -= 0.5 * Math.pow(Math.abs(Math.cos(u * 6)), 70); return q; } }); yield;
            for (let j = 1; j < 6; j++) { const r = r0 + (0.955 - r0) * (j + 0.68) / 6, n = Math.round(r * A * 2 * PI / 1.55); for (let i = 0; i < n; i++) { const u = (i + 0.4 * d.u()) / n * 2 * PI; if (Math.sin(u) > 0.45 || Math.pow(Math.abs(Math.cos(u * 6)), 70) > 0.25 || d.u() > 0.9) continue; conta(b, x0 + Math.cos(u) * r * A, cy + B * (Math.sin(u) * r + am * (1 - r)), 0.56, 0.9); } } yield;
            const P = []; for (let j = 0; j <= 30; j++) { const u = PI * j / 30, p = el(1, u); P.push([p[0], p[1], j % 30 ? 0 : 1]); } for (let j = 30; j >= 0; j--) { const u = PI * j / 30, p = el(1, u); P.push([p[0], p[1] + hh, j % 30 ? 0 : 1]); }
            yield* placas(b, P, (x) => 1.6 + 3.0 * Math.sqrt(Math.max(0, 1 - ((x - x0) / A) ** 2)), { r: 0.5, h: 0.5, corte: 0.6, f: (o, x, y) => { const s1 = cl((x - x0) / A, -1, 1), th = Math.asin(s1) / PI * nb, y1 = (y - cy - B * Math.sqrt(1 - s1 * s1)) / hh * na, an = Math.floor(cl(y1, 0, na - 0.001)), v = y1 - an, u = th - Math.floor(th) - 0.5, lar = PI * A * Math.cos(Math.asin(s1)) / nb * 0.62; let q = v < 0.13 ? 0.55 : 0; q += 0.7 * Math.exp(-(((0.5 - Math.abs(u)) / 0.085) ** 2)); if (lar < 0.55 || v < 0.2) return q; if (an === 0 && at) return Math.abs(u) < 0.15 && v > 0.42 && v < 0.74 ? q - 1.0 : q; const U = u / 0.30, Vv = (v - 0.28 - vr) / vr; return (Math.abs(U) < 1 && v > 0.28 + vr) || (v <= 0.28 + vr && U * U + Vv * Vv < 1) ? -1.7 : q; } }); yield;
            // (the edge that is near us: a tooth over each arch)
            for (let j = 0; j < nb; j++) { const u = PI * (j + 0.5) / nb, p = el(1, u), w = PI * A / nb * Math.sin(u) * 0.33; if (w > 0.4) placa(b, [[p[0] - w, p[1] + 0.5, 1], [p[0] - w, p[1] - 0.5], [p[0], p[1] - 1.5], [p[0] + w, p[1] - 0.5], [p[0] + w, p[1] + 0.5, 1]], 2.6 + 3.0 * Math.sin(u), { r: 0.6, h: 0.5, corte: 0.4 }); } yield; }
          else if (k === 'T') { // (the seats: every point of the slope finds how far from the floor it is and at which angle; each row its riser and its tread, the stairs cut through them)
            const [R, r0, yc, t, up, a0, a1, An, Es] = a, Hh = An[An.length - 1][1], s = Hh * up / (R - r0), el = (r, u, h) => [50 + Math.cos(u) * r * e, Y(yc - Math.sin(u) * r * t + (h === undefined ? (r - r0) * s : h))], arco = (r, u0, u1, n, h) => Array.from({ length: n + 1 }, (_, j) => { const p = el(r, lerp(u0, u1, j / n), h); return j % n ? p : [p[0], p[1], 1]; }), w = Math.max(0.24, 1.5 / (b.k * e)), kz = 2.5 / Hh, tt = t * t - s * s;
            yield* placas(b, [...arco(R, a0, a1, 40), ...arco(r0, a1, a0, 24)], 0.9, { r: 0.4, h: 0, f: (o, x, y) => {
              const dx = (x - 50) / e, dy = (y0 - y) / e - yc, q = dy + s * r0, r = (Math.sqrt(q * q * s * s + tt * (q * q + t * t * dx * dx)) - q * s) / tt, sn = -(dy - s * (r - r0)) / (t * r); let u = Math.atan2(sn, dx / r); if (u < a0 - 0.5) u += 2 * PI; let j = 0; while (j < An.length - 1 && r > An[j][0]) j++; const ri = j ? An[j - 1][0] : r0, hb = j ? An[j - 1][1] : 0, v = r - ri; let z = kz * (hb + (An[j][1] - hb) * sm(0, w, v)) - 0.16 * Math.exp(-((v / w) ** 2)) + 0.10 * Math.exp(-(((v - w * 1.5) / (w * 0.8)) ** 2));
              for (const [ra, rb, U] of Es) if (r > ra && r < rb) for (const g of U) { const d = Math.abs(u - g) * r; if (d < 0.75) z -= 0.42 * (1 - sm(0.34, 0.75, d)) - 0.05 * Math.cos(v / Math.max(0.1, An[j][0] - ri) * 4 * PI) * (d < 0.5 ? 1 : 0); } return z; } }); yield;
            placa(b, arco(r0 * 0.98, 0, 2 * PI, 40, 0).slice(0, -1), 0.95, { r: 0.4, h: 0.1 }); risco(b, arco(r0 * 0.80, 0, 2 * PI, 40, 0), 0.3, (i, u) => { H[i] -= 0.22 * colina(u); }); if (a0 < 3) { const p = el(0.01, 0, 0); placa(b, ret(p[0] - 1.1, p[1] - 1.5, p[0] + 1.1, p[1] + 0.8), 1.2, { r: 0.4, h: 0.6 }); placa(b, ret(p[0] - 1.5, p[1] - 2.0, p[0] + 1.5, p[1] - 1.3), 1.5, { r: 0.3, h: 0.4 }); } yield;
            // (the two walls that hold the seats, down to the ground, with their coping; and the wall behind the last row)
            for (const g of [1, -1]) { const G2 = g > 0 ? a0 : a1, Q = g > 0 ? PI : 2 * PI, P = [el(r0, G2, 0), el(R, G2)], C = Math.abs(Q - G2) > 0.05 ? arco(R, G2, Q, 6).slice(1) : [], x2 = 50 - g * R * e, fi = 2.4, lp = Math.max(0.16, 0.55 * px); placa(b, [[P[0][0], y0, 1], [P[0][0], P[0][1], 1], [P[1][0], P[1][1], 1], ...C, [x2, y0, 1]].map(p => [p[0], p[1], p[2] || 0]), 1.9, { r: 0.6, h: 0.5, corte: 0.4, f: (o, x, y) => { const q = (y0 - y) / fi, r = Math.floor(q), v = Math.min(q - r, 1 - q + r) * fi, u = Math.abs(((x - 50) / 5.0 + (r & 1) * 0.5) % 1), c = Math.min(u, 1 - u) * 5.0; return -0.22 * Math.max(Math.exp(-((v / lp) ** 2)), Math.exp(-((c / lp) ** 2))); } }); vara(b, P.map(p => [p[0], p[1], 1]), 0.7, 2.5, { h: 0.8 }); if (C.length) vara(b, [[P[1][0], P[1][1] + 0.4], [P[1][0], y0]], 0.5, 2.2, { h: 0.6 }); }
            vara(b, arco(R, a0 < 3 ? PI : a0, a0 < 3 ? 2 * PI : a1, 40), 0.75, 3.3, { h: 0.9 }); yield; }
          else if (k === 'e') { const x = X(a[0]), y = Y(a[1]), h = a[2] * e * al, u = h / 10; z = Math.max(z, a[4] ? 2.2 : 3.2); if (a[4]) placa(b, ret(x - a[4] * e / 2, y - h * 1.13, x + a[4] * e / 2, y), 0.4, { r: 0.3, h: 0, corte: 0, m: 0 }); if (h > 13) yield* figura(b, x, y, h, z, a[3]); else if (h > 2) { if (a[3] && h > 7) lanca(b, x + 2.1 * u, y, -PI / 2, h * 0.92, z - 0.2);
            placa(b, muda([[-1.35, 0, 1], [-1.2, -2.6], [-1.0, -4.6], [-1.75, -6.4], [-1.5, -7.9], [-0.55, -8.3], [0.55, -8.3], [1.5, -7.9], [1.75, -6.4], [1.05, -4.6], [1.35, -2.6], [1.5, 0, 1]], x, y, u), z, { r: 1.3 * u, h: 1.3 * u, corte: 0.5 }); baga(b, x, y - h * 0.905, 0.8 * u, null, z + 0.25); if (h > 7) for (const P of [[[-1.3, -7.6], [-0.2, -5.4], [1.3, -4.6]], [[-1.3, -6.2], [-0.4, -4.2], [0.9, -3.4]], [[-0.7, -3.6], [-0.75, -0.3]], [[0.05, -3.2], [0.1, -0.3]], [[0.75, -3], [0.85, -0.3]]]) cava(b, muda(P, x, y, u), 0.2 * u, 0.32 * u); } }
          if (++c % 3 === 0) yield; }
        yield; },
      // a small house of baths: not its bare wall, but what is done in it — the water that a lion's mask pours into the basin, in its niche of shell; at the sides the scraper and the flask of oil
      *agua(b, m, q, d, S) { const g = q.povo === 'grego', H = b.H, x = 50, y0 = 80.4; b.leg = g ? [[226, 314, 39.6]] : [[222, 318, 38.6]]; yield* exergo(m, y0, S, d, 3);
        const arco = [[27.4, 31], [28.6, 25], [33.6, 18.6], [41, 14.8], [50, 13.6], [59, 14.8], [66.4, 18.6], [71.4, 25], [72.6, 31]];
        yield* placas(b, [[27.4, y0 - 5, 1], ...arco, [72.6, y0 - 5, 1]], 0.7, { r: 1.4, h: 0.5, f: (o, X, Y) => { if (Y > 36) return 0; const u = Math.atan2(36 - Y, X - x), l = Math.hypot(X - x, 36 - Y); return 1.5 * sm(6, 22, l) * (0.55 - Math.pow(Math.abs(Math.cos(u * 6.5)), 3)) ; } }); yield;
        vara(b, arco, 1.35, 2.0, { h: 1.2, f: (u, t) => -0.3 * Math.pow(Math.abs(Math.cos(t * 46)), 14) - 0.35 * Math.exp(-((u / 0.18) ** 2)) });
        for (const e of [-1, 1]) { const X = x + e * 24.4; vara(b, [[X, y0 - 3], [X, 33]], t => 2.0 * (1 - 0.13 * t), 2.0, { h: 1.9, f: u => -0.36 * Math.pow(Math.abs(Math.sin(Math.asin(cl(u, -1, 1)) * 3)), 4) }); placa(b, ret(X - 3.2, 29.6, X + 3.2, 31.4), 3.4, { r: 0.5, h: 0.7 }); placa(b, [[X - 3, 31.2, 1], [X + 3, 31.2, 1], [X + 2.1, 33.8, 1], [X - 2.1, 33.8, 1]], 2.8, { r: 0.7, h: 0.9 }); placa(b, ret(X - 2.8, y0 - 4.2, X + 2.8, y0 - 2.4), 3.0, { r: 0.8, h: 0.8 }); placa(b, ret(X - 3.4, y0 - 2.5, X + 3.4, y0), 2.8, { r: 0.5, h: 0.7 }); yield; }
        // (the mask: the mane in two rounds of locks, the brow, the broad nose, the cheeks; the water leaves its mouth)
        const my = 33.6; for (const [n, r, l, w, z] of [[8, 7.2, 10.2, 1.9, 1.4], [8, 5.6, 8.0, 1.75, 2.3], [6, 4.6, 5.6, 1.5, 3.1]]) { for (let j = 0; j < n; j++) for (const s of [-1, 1]) { const a = PI / 2 - 0.42 - (PI - 0.52) * j / (n - 1), c = s * Math.cos(a), i = Math.sin(a), L = l * (1 + d() * 0.12), X = x + c * r, Y = my + i * r; vara(b, [[X, Y], [X + c * L * 0.36, Y + i * L * 0.36], [X + c * L * 0.55 + s * L * 0.16, Y + i * L * 0.50 + L * 0.24], [X + c * L * 0.52 + s * L * 0.06, Y + i * L * 0.50 + L * 0.62]], u => w * (0.8 + 0.42 * u - 0.95 * u * u * u * u), z, { h: 1.3, f: u => -0.4 * Math.pow(Math.abs(Math.cos(u * 3.4 + 0.4)), 4) }); } yield; }
        for (const e of [-1, 1]) { placa(b, [[x + e * 4.4, my - 7.8], [x + e * 7.6, my - 8.6], [x + e * 7.9, my - 5.2], [x + e * 5.8, my - 4.4]], 3.4, { r: 1.2, h: 1.1 }); monte(b, x + e * 6.1, my - 6.6, 0.9, 1.0, e * 0.5, -0.9); }
        placa(b, [[x, my - 8.4], [x + 4.6, my - 7.2], [x + 7, my - 2.6], [x + 6.2, my + 2.4], [x + 3.8, my + 6], [x, my + 7.2], [x - 3.8, my + 6], [x - 6.2, my + 2.4], [x - 7, my - 2.6], [x - 4.6, my - 7.2]], 3.4, { r: 4.6, h: 2.6, corte: 0.8 });
        for (const e of [-1, 1]) { monte(b, x + e * 2.9, my - 3.3, 2.3, 1.0, e * 0.30, 1.0); monte(b, x + e * 2.4, my + 2.7, 2.2, 1.6, e * 0.4, 1.1); placa(b, [[x + e * 1.5, my - 0.9, 1], [x + e * 2.7, my - 2.2], [x + e * 4.4, my - 1.9, 1], [x + e * 3.1, my - 0.8]], 4.2, { r: 0.5, h: 0.2, corte: 0.7, passo: 0.3 }); conta(b, x + e * 2.9, my - 1.45, 0.62, 0.9); for (const [u, v] of [[1.6, 2.2], [2.8, 2.0], [2.2, 3.2]]) conta(b, x + e * u, my + v, 0.28, 0.6); }
        placa(b, [[x - 1.1, my - 6], [x + 1.1, my - 6], [x + 1.0, my - 0.8], [x + 2.1, my + 0.8], [x + 1.0, my + 1.9], [x - 1.0, my + 1.9], [x - 2.1, my + 0.8], [x - 1.0, my - 0.8]], 5.3, { r: 1.1, h: 1.0, corte: 0.5 }); placa(b, [[x - 2.9, my + 4.0], [x, my + 3.3], [x + 2.9, my + 4.0], [x + 2.2, my + 6.4], [x, my + 7.2], [x - 2.2, my + 6.4]], 1.6, { r: 0.5, h: 0, corte: 0 }); yield;
        for (const [a, c, w] of [[-1.6, -7.2, 0.62], [-0.8, -3.4, 0.7], [0, 0.2, 0.8], [0.8, 3.7, 0.7], [1.6, 7.3, 0.62]]) vara(b, [[x + a, my + 4.8], [x + a * 1.25 + c * 0.32, my + 10], [x + c * 0.8, my + 19], [x + c, my + 27.4]], t => w * (1 + 0.25 * Math.sin(t * 21 + a * 3)), 2.6, { h: 0.9 }); yield;
        // (the basin: its water seen a little from above, with the rings the fall makes; the fluted bowl, the foot)
        const by = 61.4, RB = 20.4, el = (r1, r2, n) => Array.from({ length: n }, (_, j) => [x + Math.cos(j / n * 2 * PI) * r1, by + Math.sin(j / n * 2 * PI) * r2]);
        placa(b, [[x - RB, by, 1], [x - 18.6, by + 5], [x - 13.4, by + 8.8], [x - 5, by + 11, 1], [x + 5, by + 11, 1], [x + 13.4, by + 8.8], [x + 18.6, by + 5], [x + RB, by, 1]], (X) => 2.2 + 2.6 * Math.sqrt(Math.max(0, 1 - ((X - x) / RB) ** 2)), { r: 1.2, h: 0.6, corte: 0.7, f: (o, X, Y) => { const t = cl((Y - by) / 11, 0, 1), c = RB * (1 - 0.72 * t * t); return t < 0.22 ? 0 : -0.5 * Math.pow(Math.abs(Math.cos(Math.asin(cl((X - x) / c, -1, 1)) * 8)), 5); } });
        placa(b, el(RB + 0.7, 3.9, 44), 4.4, { r: 0.8, h: 0.7, corte: 0.5 }); placa(b, el(RB - 1.4, 2.8, 44), 2.6, { r: 0.4, h: 0, corte: 0, m: 0, f: (o, X, Y) => { const r = Math.hypot((X - x) / 6.4, (Y - by) / 0.95); return 0.34 * Math.cos(r * 6.2) * Math.exp(-r * 0.4); } }); for (const [u, v] of [[-7.4, -0.3], [-3.4, 0.4], [0.2, 0.7], [3.7, 0.4], [7.4, -0.3]]) conta(b, x + u, by + v, 0.72, 0.9); yield;
        vara(b, [[x, by + 10.4], [x, y0 - 3.6]], t => 3.4 - 1.5 * Math.sin(cl(t, 0, 1) * PI) + 0.7 * t, 3.0, { h: 2.0, f: u => -0.34 * Math.pow(Math.abs(Math.cos(Math.asin(cl(u, -1, 1)) * 4)), 6) }); vara(b, [[x - 3.6, by + 11.2], [x + 3.6, by + 11.2]], 0.8, 4.6, { h: 0.9 }); placa(b, ret(x - 6.4, y0 - 4, x + 6.4, y0 - 1.9), 3.4, { r: 0.8, h: 0.8 }); placa(b, ret(x - 8, y0 - 2, x + 8, y0), 3.0, { r: 0.6, h: 0.7 }); yield;
        // (the scraper of bronze on its peg; the round flask on its strap)
        { const X = 16.2; conta(b, X + 0.4, 38.4, 0.9, 0.9); vara(b, [[X + 0.4, 38.8], [X + 1.4, 41], [X + 0.6, 43.4], [X - 0.6, 41], [X + 0.4, 38.8]], 0.36, 1.4, { h: 0.5 }); placa(b, [[X - 0.6, 42.4, 1], [X + 1.6, 42.4, 1], [X + 1.5, 53], [X + 2.7, 58], [X + 1.8, 63.4], [X - 2.2, 65.6], [X - 3.6, 64.2], [X - 0.6, 61.8], [X + 0.3, 58], [X - 0.6, 53]], 1.3, { r: 0.9, h: 1.0 }); cava(b, [[X + 0.5, 44], [X + 0.5, 52]], 0.4, 0.45); }
        { const X = 83.8; conta(b, X, 38.4, 0.9, 0.9); vara(b, [[X, 38.6], [X - 3, 47.6]], 0.36, 1.3, { h: 0.5 }); vara(b, [[X, 38.6], [X + 3, 47.6]], 0.36, 1.3, { h: 0.5 }); placa(b, Array.from({ length: 20 }, (_, j) => [X + Math.cos(j / 10 * PI) * 4.9, 54 + Math.sin(j / 10 * PI) * 5.4]), 1.4, { r: 4.4, h: 2.6, corte: 0.7, f: (o, u, v) => -0.35 * Math.exp(-(((v - 52.4) / 0.35) ** 2)) - 0.35 * Math.exp(-(((v - 55.8) / 0.35) ** 2)) }); placa(b, ret(X - 1.2, 46.2, X + 1.2, 49.4), 1.8, { r: 0.7, h: 1.0 }); placa(b, ret(X - 2.4, 45, X + 2.4, 46.6), 2.0, { r: 0.6, h: 0.9 }); } yield; },
      // a small house of books: the round box they are carried in, the rolls standing in it with the knobs of their rods and their tags, its lid against it; and the pot of ink with its reed
      *livros(b, m, q, d, S) { const g = q.povo === 'grego', H = b.H, y0 = 77.6, x = 48.6, RX = 14.6, ty = 47.6; b.leg = g ? [[150, 206, 39.6], [-26, 16, 39.6]] : [[150, 206, 38.6], [-26, 16, 38.6]]; yield* exergo(m, y0, S, d, 4);
        // (the lid, leaning behind it on the right: a round of wood with its rim and its knob)
        const cx = 69.2, cy = 62.6, L = (r1, r2, n) => muda(Array.from({ length: n }, (_, j) => [Math.cos(j / n * 2 * PI) * r1, Math.sin(j / n * 2 * PI) * r2]), cx, cy, 1, 0.20); placa(b, muda(L(9.4, 15, 40).map(p => [p[0] - cx, p[1] - cy]), cx + 1.7, cy + 0.3, 1), 1.1, { r: 0.8, h: 0.8 }); placa(b, L(9.4, 15, 40), 2.0, { r: 0.8, h: 0.8, f: (o, X, Y) => { const c = Math.cos(0.20), s = Math.sin(0.20), u = ((X - cx) * c + (Y - cy) * s) / 9.4, v = (-(X - cx) * s + (Y - cy) * c) / 15, r = Math.hypot(u, v); return (r > 0.84 ? 0.4 : 0) - 0.4 * Math.exp(-(((r - 0.84) / 0.03) ** 2)) - 0.3 * Math.exp(-(((r - 0.5) / 0.03) ** 2)); } }); baga(b, cx, cy, 1.9, null, 3.0); yield;
        // (the mouth of the box, dark; the rolls, those behind first)
        const E = (r1, r2, n, Y) => Array.from({ length: n }, (_, j) => [x + Math.cos(j / n * 2 * PI) * r1, Y + Math.sin(j / n * 2 * PI) * r2]); placa(b, E(RX, 4.6, 40, ty), 1.6, { r: 0.7, h: 0.6 }); placa(b, E(RX - 1.5, 3.5, 40, ty), 0.4, { r: 0.4, h: 0, corte: 0, m: 0 }); yield;
        for (const [u, v, h, a, w] of [[-7.6, -1.6, 20.6, -0.07, 2.9], [-1.4, -2.2, 25.4, 0.02, 3.1], [5.2, -1.8, 22.2, 0.09, 2.9], [-10, 0.8, 16.4, -0.16, 2.8], [-4.4, 1.2, 20.2, -0.03, 3.2], [2.2, 1.6, 17.4, 0.05, 3.1], [8.8, 0.8, 18.4, 0.15, 2.9]]) { const X = x + u, Y = ty + v, tx = X + Math.sin(a) * h, t = Y - Math.cos(a) * h, z = 1.6 + (v > 0 ? 1.4 : 0) + 0.02 * u;
          vara(b, [[X, Y + 1.6], [tx, t]], w, z, { h: 2.0, f: (s1, s) => -0.35 * Math.exp(-(((s1 - 0.42) / 0.10) ** 2)) * (s < 0.97 ? 1 : 0) }); placa(b, muda(Array.from({ length: 22 }, (_, j) => [Math.cos(j / 11 * PI) * w * 1.04, Math.sin(j / 11 * PI) * w * 0.52]), tx, t, 1, a), z + 2.2, { r: 0.5, h: 0.5, corte: 0.6 }); placa(b, muda(Array.from({ length: 18 }, (_, j) => [Math.cos(j / 9 * PI) * w * 0.66, Math.sin(j / 9 * PI) * w * 0.30]), tx, t, 1, a), z + 1.7, { r: 0.3, h: 0.1, corte: 0, m: 0 });
          vara(b, [[tx, t], [tx + Math.sin(a) * 2.6, t - 2.6]], 0.6, z + 2.0, { h: 0.8 }); baga(b, tx + Math.sin(a) * 3, t - 3.1, 0.95, null, z + 2.0); if (u === -4.4 || u === 8.8 || u === -7.6) { const s = u > 0 ? 1 : -1; vara(b, [[tx + s * w * 0.5, t + 0.6], [tx + s * (w + 1.0), t + 2.6]], 0.3, z + 2.4, { h: 0.4 }); placa(b, muda([[-1.5, 0, 1], [1.5, 0, 1], [1.5, 4.2, 1], [0, 5.2, 1], [-1.5, 4.2, 1]], tx + s * (w + 1.2), t + 2.4, 1, -s * 0.14), z + 2.2, { r: 0.5, h: 0.5 }); } yield; }
        // (the box in front of them: its staves, two bands, the strap)
        const frente = []; for (let j = 0; j <= 24; j++) { const u = PI - PI * j / 24; frente.push([x + Math.cos(u) * RX, ty + Math.sin(u) * 4.6, j % 24 ? 0 : 1]); } for (let j = 0; j <= 24; j++) { const u = PI * j / 24; frente.push([x + Math.cos(u) * RX, y0 - 4.2 + Math.sin(u) * 4.2, j % 24 ? 0 : 1]); }
        const banda = (Y, r2) => Array.from({ length: 25 }, (_, j) => { const u = PI - PI * j / 24; return [x + Math.cos(u) * (RX + 0.2), Y + Math.sin(u) * r2]; }), alto = X => 1.8 + 3.4 * Math.sqrt(Math.max(0, 1 - ((X - x) / (RX + 0.4)) ** 2));
        placa(b, frente, alto, { r: 0.8, h: 0.6, corte: 0.7, f: (o, X) => -0.4 * Math.pow(Math.abs(Math.cos(Math.asin(cl((X - x) / RX, -1, 1)) * 5.5)), 18) }); for (const [Y, r2] of [[ty + 0.7, 4.6], [ty + 7.4, 4.5], [y0 - 7.8, 4.3]]) { const P = banda(Y, r2); risco(b, P, 1.0, (i, u, s, c) => { H[i] = lerp(H[i], alto(x - RX + 2 * RX * (0.5 - 0.5 * Math.cos(s * PI))) + 0.7 + 0.7 * Math.sqrt(Math.max(0, 1 - u * u)), c); }); } yield;
        placa(b, ret(x - 2.4, ty + 8.6, x + 2.4, ty + 14.4), 6.0, { r: 0.7, h: 0.8 }); placa(b, ret(x - 1.1, ty + 10, x + 1.1, ty + 13), 5.4, { r: 0.3, h: 0, corte: 0, m: 0 }); vara(b, [[x - 14.8, ty + 8], [x - 18.6, ty + 14], [x - 17.8, ty + 22], [x - 14.6, ty + 25]], 0.7, 1.6, { h: 0.8 });
        // (the ink: a squat pot, the reed left in it)
        const px = 25.6, E2 = (r1, r2, Y) => Array.from({ length: 22 }, (_, j) => [px + Math.cos(j / 11 * PI) * r1, Y + Math.sin(j / 11 * PI) * r2]); placa(b, [[px - 3, y0 - 6.4], [px - 4.4, y0 - 3.6], [px - 3.8, y0 - 0.6], [px, y0 + 0.4], [px + 3.8, y0 - 0.6], [px + 4.4, y0 - 3.6], [px + 3, y0 - 6.4]], 1.8, { r: 3.4, h: 2.4, corte: 0.7, f: (o, X, Y) => -0.35 * Math.exp(-(((Y - y0 + 4.2) / 0.35) ** 2)) }); placa(b, E2(3.4, 1.3, y0 - 6.6), 3.6, { r: 0.5, h: 0.6 }); placa(b, E2(2.2, 0.75, y0 - 6.6), 1.8, { r: 0.3, h: 0, corte: 0, m: 0 }); vara(b, [[px + 0.4, y0 - 6.4], [px - 2.4, y0 - 15], [px - 4.4, y0 - 24.4]], t => 0.62 - 0.12 * t, 3.4, { h: 0.9, f: (u, t) => 0.3 * Math.exp(-(((t - 0.55) / 0.02) ** 2)) }); yield; },
      // a harbour: the bow of a ship on the waves, her eye open
      *porto(b, m, q, d, S) { const g = q.povo === 'grego', H = b.H; if (!g) b.leg = [[-52, -4, 37.4], [176, 232, 37.4]];
        for (let j = 0; j < 6; j++) { const x = 17 + j * 7.6; vara(b, [[x, 57], [x - 9.4, 77]], 0.62, 1.0); placa(b, muda([[-1.1, 0], [-1.2, 5], [0, 6.6], [1.2, 5], [1.1, 0]], x - 9, 76, 1, 0.44), 1.1, { r: 0.8, h: 0.6 }); } yield;
        if (g) for (let j = 0; j < 6; j++) yield* escudo(b, 14.6 + j * 7.2, 43.2 + (j > 4 ? -0.8 : 0), 3.5, 3.5, 0, 1.3, 'grego');
        else { // (the Roman's, a ship that carries soldiers: the tower on its deck, and the cloth of the company on its pole)
          const X = 25.4; vara(b, [[X, 47], [X, 21.4]], 0.62, 1.2); placa(b, muda([[-5.8, 0, 1], [5.8, 0, 1], [6.3, 10.8], [4.2, 11.7], [2.1, 10.8], [0, 11.8], [-2.1, 10.8], [-4.2, 11.7], [-6.3, 10.8]], X, 24.4, 1), 1.6, { r: 1.0, h: 0.8, f: (e, x, y) => 0.42 * Math.sin((x - X) * 0.95 + (y - 24) * 0.16) * sm(24.6, 30, y) }); cava(b, [[X - 5.7, 33.4], [X, 34.1], [X + 5.7, 33.4]], 0.35, 0.45); vara(b, [[X - 6.9, 24.2], [X + 6.9, 24.2]], 0.72, 2.5, { h: 0.7 }); baga(b, X, 20.6, 1.3, null, 1.5); yield;
          placa(b, ret(37.6, 29.4, 53.4, 47.6), 1.4, { r: 1.4, h: 0.9, f: (e, x, y) => { const r = Math.floor((y - 29.4) / 2.3), c = (((x - 37.6) / 5.2 + (r & 1) * 0.5) % 1 + 1) % 1; return -(Math.abs(((y - 29.4) / 2.3) % 1) < 0.15 || c < 0.07 ? 0.38 : 0); } }); for (let j = 0; j < 4; j++) placa(b, ret(36.6 + j * 4.75, 25.2, 39.6 + j * 4.75, 29.6), 1.7, { r: 0.7, h: 0.7 }); vara(b, [[36.2, 30.2], [54.8, 30.2]], 0.85, 2.0, { h: 0.7 });
          for (const x of [42.2, 48.8]) placa(b, [[x - 1.2, 40.6, 1], [x - 1.2, 35.4], [x, 33.8], [x + 1.2, 35.4], [x + 1.2, 40.6, 1]], 0.9, { r: 0.4, h: 0, corte: 0.3 }); yield; }
        yield* placas(b, [[8, 45.4, 1], [28, 47], [46, 46.2], [58, 43], [66.4, 37], [70.4, 30.4, 1], [73.8, 31.2, 1], [73, 40], [72.6, 47], [74.4, 52.4], [80, 55.4, 1], [80, 60.6, 1], [72, 61.2], [62, 65.4], [48, 69], [28, 70.8], [8, 71, 1]], 2.0, { r: 9, h: 2.5, corte: 0.8, passo: 1.6 }); yield;
        cava(b, [[8, 63.4], [30, 63.8], [50, 62.4], [66, 58.4]], 0.4, 0.35); cava(b, [[8, 67.2], [30, 67.2], [48, 65.6], [60, 62.4]], 0.4, 0.35); vara(b, [[8, 46.6], [28, 48.4], [46, 47.6], [59, 44.2], [67.4, 38], [71.4, 31]], 0.95, 4.2, { h: 0.8 }); vara(b, [[8, 53.4], [28, 54.8], [46, 54], [62, 50.6], [72.4, 45.6]], 0.8, 4.4, { h: 0.7 }); vara(b, [[8, 59.6], [30, 60.6], [50, 59.4], [66, 57.6], [76, 57.8]], 1.05, 4.3, { h: 0.8 });
        for (const [y, t] of [[55.6, -0.05], [57.9, 0], [60.2, 0.05]]) placa(b, muda([[-7, -1.0, 1], [5.2, -1.15, 1], [7.4, 0, 1], [5.2, 1.15, 1], [-7, 1.0, 1]], 79, y, 1, t), 3.2, { r: 0.9, h: 0.8 }); yield;
        vara(b, [[70.8, 40], [73.4, 31], [73.2, 23.6], [68.8, 18.4], [63.4, 18.8], [62.2, 23], [65.6, 24.6], [67.2, 22.2]], t => 2.5 - 1.5 * t, 3.4, { h: 1.3 }); placa(b, [[58.2, 50.8, 1], [61.4, 48], [65.8, 47.4], [69.6, 49.6, 1], [66, 52.4], [61.6, 52.8]], 4.8, { r: 0.8, h: 0.8 }); cava(b, [[59.4, 50.8], [62, 49.2], [65.6, 48.8], [68.4, 49.7]], 0.3, 0.35); baga(b, 64.2, 50.3, 1.55, null, 4.7); cava(b, [[64.2, 50.2], [64.3, 50.4]], 0.6, 1.0); yield;
        for (let j = 0; j < 3; j++) { const y = 74.2 + j * 3.5, P = []; for (let i = 0; i <= 126; i++) { const x = 6 + i * 0.7, a = x * 0.52 + j * 2.1; P.push([x, y + 1.15 * Math.sin(a) + 0.34 * Math.sin(2 * a + 0.9)]); } risco(b, P, 1.0, (i, u, s1, c) => { H[i] = lerp(H[i], Math.max(H[i], 1.0 + (u < 0 ? 0.9 * (1 - u * u) : 0.9 * (1 - u))), c); }, { m: 0.4, f2: (i, v, s1, c) => { if (H[i] > 0.4) H[i] = Math.max(0.4, H[i] - 0.5 * (1 - v) * (1 - c)); } }); yield; }
        if (g) golfinho(b, 31, 29.6, 1.25, -0.12, 1.5); yield; },
      // barns filled: the ear of what it sows, an ant on its leaf (the Greek); the measure with the ears in it (the Roman)
      *colheita(b, m, q, d, S) { const tipo = q.job.grao || 'trigo'; if (q.povo === 'grego') { b.leg = [[146, 214, 38.6], [-46, -12, 38.6]]; yield* espiga(b, [49.6, 92], [47.6, 40], 1.5, 2.0, tipo, d); folha(b, 50.2, 84, -0.92, 32, 3.5, { z0: 1.2, z: 0, h: 1.5, curva: 0.75 }); yield; formiga(b, 66.6, 63.8, 1.0, -0.72, 2.9); yield; }
        else { yield* exergo(m, 79, S, d, 4); b.leg = [[-30, 26, 37.4], [154, 210, 37.4]]; for (const [a, l] of [[-0.62, 0.9], [0.62, 0.9], [-0.32, 1], [0.32, 1], [0, 1.06]]) yield* espiga(b, [50 + Math.sin(a) * 6, 58], [50 + Math.sin(a) * 31 * l, 58 - Math.cos(a) * 31 * l], 0.62, 1.4 + (a === 0 ? 0.9 : 0) + (Math.abs(a) < 0.5 ? 0.4 : 0), tipo, d);
          for (const x of [-10.6, 0, 10.6]) placa(b, ret(50 + x - 2.1, 74, 50 + x + 2.1, 79), 1.4, { r: 0.8, h: 0.8 }); yield; placa(b, [[34.4, 51, 1], [65.6, 51, 1], [62.6, 75.6, 1], [37.4, 75.6, 1]], 2.6, { r: 9, h: 2.2, passo: 1.6, f: (o, x) => -0.35 * Math.pow(Math.abs(Math.cos((x - 50) * 0.62)), 12) }); for (const [y, w] of [[52.2, 17.2], [63, 15.6], [74.2, 14.2]]) { yield; vara(b, [[50 - w, y], [50, y + 0.9], [50 + w, y]], 1.15, 4.0, { h: 0.9, f: (u, t) => 0.9 * Math.sin(t * PI) - 0.9 }); for (let j = -2; j <= 2; j++) conta(b, 50 + j * w * 0.36, y + 0.85, 0.6, 0.9); } yield; } },
      // a people with nothing told yet: the tool it lives by
      *ferramenta(b, m, q, d, S) { if (q.povo === 'grego') yield* coroa(b, 50, 50, 37.6, 0.9, { n: 14 }, d); else { b.leg = [[-50, 50, 37.4], [130, 230, 37.4]]; } const c = menor(b, q.povo === 'grego' ? 0.76 : 0.84, 48, 53); yield* (FERR[q.job.x] || FERR.arado)(c, d); yield; sobre(b, c); },
    };
    function golfinho(b, x, y, e, a, z) { placa(b, muda([[13.3, 4.7], [10.2, 2.3], [9, 0.2], [6.2, -2.4], [2.6, -3.9], [0.6, -7.6, 1], [-1.8, -4.4], [-5.6, -3], [-9.4, 0.4], [-13.8, 0.2, 1], [-12, 3], [-13.2, 7, 1], [-9, 4], [-5.2, 1.6], [0, 0.9], [1.2, 4.6, 1], [3.4, 1.6], [6.6, 3], [9.6, 4.4], [12.6, 5.9], [13.6, 5.7]], x, y, e, a), z, { r: 3, h: 1.9 }); const p = muda([[7.6, 0.9], [12.4, 5], [8.6, 3.2], [3, 0.1], [-6, 0]], x, y, e, a); conta(b, p[0][0], p[0][1], 0.55 * e, 0.8); cava(b, [p[1], p[2]], 0.25, 0.4); cava(b, [p[2], p[3], p[4]], 0.35, 0.3); }
    function formiga(b, x, y, e, a, z) { const P = Q => muda(Q, x, y, e, a); for (const Q of [[[1.2, 0.4], [2.4, 3.2], [4.4, 4.4]], [[0, 0.5], [0.2, 3.4], [-1.2, 5]], [[-0.9, 0.4], [-2.6, 2.8], [-4.6, 3.8]], [[1.2, -0.4], [2.4, -3.2], [4.4, -4.4]], [[0, -0.5], [0.2, -3.4], [-1.2, -5]], [[-0.9, -0.4], [-2.6, -2.8], [-4.6, -3.8]], [[4.4, -0.4], [6, -1.8], [7.8, -1.6]], [[4.4, 0.4], [6, 1.8], [7.8, 1.6]]]) vara(b, P(Q), 0.32, z, { h: 0.4 }); placa(b, P([[-1.8, 0], [-3.6, -1.7], [-6, -1.5], [-7.2, 0], [-6, 1.5], [-3.6, 1.7]]), z + 0.3, { r: 1.5, h: 1.3 }); placa(b, P([[2, 0], [0.6, -1.1], [-1.4, -0.8], [-2, 0], [-1.4, 0.8], [0.6, 1.1]]), z + 0.4, { r: 1, h: 1 }); placa(b, P([[5, 0], [4.2, -1.3], [2.6, -1.2], [1.9, 0], [2.6, 1.2], [4.2, 1.3]]), z + 0.4, { r: 1.1, h: 1.1 }); }
    // an ear of grain from its foot to its tip: the swollen grains in three rows, each with its beard (long in barley, short in wheat); rice hangs, sorghum is a ball of seeds
    function* espiga(b, A, B, e, z, tipo, d) {
      const dx = B[0] - A[0], dy = B[1] - A[1], l = Math.hypot(dx, dy), a = Math.atan2(dy, dx), at = (s, o) => [A[0] + dx * s - Math.sin(a) * o, A[1] + dy * s + Math.cos(a) * o], H = b.H; vara(b, [A, at(0.4, 0.5 * e), at(0.75, 0)], 0.75 * Math.sqrt(e), z - 0.3, { h: 0.7 });
      if (tipo === 'sorgo') { for (let j = 0; j < 46; j++) { const s = 0.42 + 0.62 * (j / 46), w = 8.4 * e * Math.sin(PI * cl((s - 0.36) / 0.76, 0, 1)); for (const o of [-0.75, -0.25, 0.25, 0.75]) { const p = at(s + d() * 0.02, (o + d() * 0.12) * w); baga(b, p[0], p[1], 1.25 * e, null, z + 0.9 * (1 - o * o)); } if (j % 4 === 3) yield; } return; }
      if (tipo === 'arroz') { for (let j = 0; j < 7; j++) { const s = 0.5 + j * 0.07, k = j % 2 ? 1 : -1, p = at(s, 0), P = [p, [p[0] + k * 7 * e, p[1] - 6 * e], [p[0] + k * 13 * e, p[1] - 2 * e], [p[0] + k * 16 * e, p[1] + 7 * e]], L = linha(P, false, 0.4); vara(b, L, 0.32, z - 0.2, { h: 0.4 }); for (let i = 0; i < 9; i++) { const q = EM(L, 0.22 + i * 0.095), q2 = EM(L, 0.25 + i * 0.095), t = Math.atan2(q2[1] - q[1], q2[0] - q[0]); folha(b, q[0], q[1], t + (i % 2 ? 0.45 : -0.45), 4.6 * e, 1.15 * e, { z0: z, z: 0.2, h: 1.1, curva: 0 }); } yield; } return; }
      const cv = tipo === 'cevada' || tipo === 'milho', n = 9, ar = cv ? 27 : 9; for (let j = 0; j < n; j++) { const s = 0.40 + 0.6 * j / n, w = 1 - 0.35 * j / n; for (const k of [-1, 1]) { const p = at(s, k * 2.6 * e * w), t = a + k * 0.46 * w, q = [p[0] + Math.cos(t) * 8.4 * e, p[1] + Math.sin(t) * 8.4 * e], f = a + k * (0.30 * w + 0.02); risco(b, [q, [q[0] + Math.cos(f) * ar * e, q[1] + Math.sin(f) * ar * e]], c => 0.46 * (1 - 0.6 * c), (i, u, c, cv1) => { H[i] = lerp(H[i], Math.max(H[i], z - 0.3 + 0.75 * cupula(u) * (1 - 0.5 * c)), cv1); }); } if (j % 3 === 2) yield; }
      for (let j = n - 1; j >= 0; j--) { const s = 0.40 + 0.6 * j / n, w = 1 - 0.35 * j / n; for (const k of [-1, 1]) { const p = at(s, k * 1.5 * e * w); folha(b, p[0], p[1], a + k * 0.55 * w, 10.4 * e * (0.75 + 0.25 * w), 2.55 * e * w, { z0: z, z: 0.3, h: 2.0 * Math.sqrt(e), curva: -k * 0.3, corte: 0.8 }); } const p = at(s + 0.04, 0); folha(b, p[0], p[1], a, 9.6 * e * (0.75 + 0.25 * w), 2.3 * e * w, { z0: z, z: 1.0, h: 1.9 * Math.sqrt(e), corte: 0.8 }); yield; }
    }
    const FERR = {
      // (the plough: the beam, the sole and its iron, the stilt; the yoke at its head)
      *arado(b) { vara(b, [[18, 38], [38, 43], [53, 55], [60, 71]], t => 1.7 + 0.8 * t, 2.0, { h: 1.7 }); vara(b, [[19.6, 27.4], [18.4, 38], [19, 49]], t => 1.2 + 0.6 * Math.sin(t * PI), 2.4, { h: 1.2 }); for (const y of [30, 34.4, 42, 46.4]) vara(b, [[17, y], [13.6, y + 0.6]], 0.55, 2.0); yield; vara(b, [[45, 73], [45.8, 50]], 0.95, 1.6); vara(b, [[64, 73], [70.4, 56], [78.2, 40.4], [75.6, 32.6], [70.4, 33.4]], t => 2.3 - 0.9 * t, 2.6, { h: 1.6 }); vara(b, [[36, 74.2], [52, 74], [68, 72]], t => 2.6 - 0.3 * t, 2.8, { h: 1.8 }); yield; placa(b, [[20.6, 77.4, 1], [30, 71.4], [40, 70.4], [43.4, 74], [40, 77.4], [30, 78.2]], 3.2, { r: 2.6, h: 1.7 }); cava(b, [[23, 77], [32, 74.4], [42, 74]], 0.35, 0.5); for (const x of [37.6, 40.4]) conta(b, x, 73.8, 0.7, 0.9); vara(b, [[58, 60], [63, 58.4], [68.4, 60.4]], 0.9, 3.2); yield; },
      // (the trident and two fish)
      *tridente(b) { vara(b, [[50, 80], [50, 34]], 1.05, 2.0, { h: 1.3 }); for (const s of [-1, 1]) { vara(b, [[50, 36], [50 + s * 7, 34.6], [50 + s * 9.4, 28], [50 + s * 9, 20]], t => 1.1 - 0.35 * t, 2.2, { h: 1.1 }); placa(b, muda([[0, -6, 1], [2, 0.6, 1], [0, -0.4], [-2, 0.6, 1]], 50 + s * 9, 21, 1), 2.3, { r: 0.8, h: 0.9 }); } vara(b, [[50, 36], [50, 20]], 1.0, 2.4, { h: 1.1 }); placa(b, muda([[0, -6.4, 1], [2.2, 0.6, 1], [0, -0.4], [-2.2, 0.6, 1]], 50, 19.6, 1), 2.5, { r: 0.8, h: 0.9 }); for (const y of [38, 41]) vara(b, [[47.8, y], [52.2, y]], 0.8, 2.8); yield; golfinho(b, 31.4, 56, 1.0, -PI / 2 + 0.2, 1.6); golfinho(b, 68.6, 56, 1.0, -PI / 2 - 0.2, 1.6); yield; },
      // (the pick and the lamp of the mine)
      *picareta(b) { vara(b, [[33, 79], [58, 27]], 1.45, 1.8, { h: 1.4 }); placa(b, [[30.6, 40.4, 1], [38, 31.6], [47.4, 25.6], [58.6, 23.2], [70, 25.6], [79, 33.6, 1], [69.4, 31.4], [61.4, 31.6], [52, 32.6], [43, 35.4]], 2.4, { r: 3, h: 2.0 }); vara(b, [[52.8, 25.4], [59.4, 34.6]], 2.4, 3.6, { h: 1.0 }); yield; placa(b, [[52, 66], [56, 61], [64, 59.6], [72, 61.4], [80, 60.4, 1], [79.6, 63.4, 1], [74, 67.4], [66, 70.4], [57, 70]], 1.8, { r: 4, h: 2.0 }); baga(b, 63.4, 63.6, 2.2, null, 3.0); placa(b, [[78.4, 60.4], [77.6, 55.6], [80.4, 50.6], [82.4, 55.4], [81.4, 60.2]], 1.8, { r: 1.4, h: 1.0 }); yield; },
      // (the axe and the wedge)
      *machado(b) { vara(b, [[37, 80], [44, 52], [52, 22]], t => 1.7 - 0.2 * t, 2.0, { h: 1.6 }); placa(b, [[46.4, 26.4, 1], [58.4, 24.4], [70.6, 18.6, 1], [75.4, 30], [72.4, 43.4, 1], [62, 38], [44.4, 36.4, 1]], 2.6, { r: 4.5, h: 2.0 }); vara(b, [[70.6, 19.4], [74.4, 30], [72, 42.6]], 0.7, 3.4, { h: 0.5 }); vara(b, [[45, 24], [43.6, 38]], 2.3, 3.6, { h: 1.0 }); yield; placa(b, [[58, 58, 1], [72, 58, 1], [66.4, 78, 1], [63.6, 78, 1]], 1.8, { r: 2.4, h: 1.5 }); yield; },
      // (the bow and its arrow)
      *arco(b) { vara(b, [[30, 78], [34, 74.6], [44, 65], [62.4, 58], [66.6, 50], [62.4, 42], [44, 35], [34, 25.4], [30, 22]], t => 0.9 + 1.1 * Math.sin(t * PI), 2.0, { h: 1.4 }); vara(b, [[32.6, 76], [32.6, 24]], 0.35, 1.4); yield; lanca(b, 26, 50, 0, 46, 2.6); for (let j = 0; j < 3; j++) for (const s of [-1, 1]) folha(b, 27 + j * 3.4, 50, PI + s * 0.7, 6, 1.2, { z0: 2.4, z: 0, h: 0.8 }); vara(b, [[64.8, 53.4], [64.8, 46.6]], 2.1, 3.0, { h: 1 }); yield; },
    };
    // ------------------------------ the money that is not struck ------------------------------
    // Bodies, not dies: their heights are told from the middle of their own thickness, so that the two sides of one thing meet at its edge.
    const corpo = (N, redondo) => { const b = banca(N, 0, 0, 100); b.redondo = redondo; // (round: its two sides close over the edge, with no wall between. Of what is round only here and there, R says where)
      b.A = new Float32Array(b.n); b.M = new Uint8Array(b.n); b.cx = b.cy = 50; b.H.fill(-60); b.corpo = 1; return b; };
    // (one pixel of a body: laid if it stands over what is there)
    const poe = (b, i, z, c, mt) => { if (c <= 0) return; if (b.A[i] <= 0 || z > b.H[i]) { b.H[i] = b.A[i] <= 0 ? z : lerp(b.H[i], z, c); if (c > 0.5 || b.A[i] <= 0) b.M[i] = mt; } if (c > b.A[i]) b.A[i] = c; };
    // (the ground just outside a body takes the height of its edge: a slope is measured against the thing, not against the void)
    function* fecha(b) { const { N, n, H, A } = b; for (let p = 0; p < 3; p++) { const V = []; for (let i = 0; i < n; i++) { if (A[i] > 0 || H[i] > -59) continue; let s = 0, c = 0; for (const o of [-1, 1, -N, N]) { const j = i + o; if (j >= 0 && j < n && H[j] > -59) { s += H[j]; c++; } } if (c) V.push(i, s / c); } for (let j = 0; j < V.length; j += 2) H[V[j]] = V[j + 1]; yield; } for (let i = 0; i < n; i++) if (H[i] <= -59) H[i] = -12; }
    // what is worked on a body is told against the body: f draws on an empty bench the height of a grain, and it is added
    function* lavra(b, f) { const c = banca(b.N, b.x0, b.y0, b.N / b.k); c.D = b.D; c.T = b.T; c.S = b.S; c.E = b.E; b.E.fill(0); yield* f(c); for (let i = 0; i < b.n; i++) if (b.A[i] > 0) b.H[i] += c.H[i]; b.E.fill(0); b.e = 0; yield; }
    const giro = (P, x, y, e, a) => muda(P, x, y, e, a);
    // a punch: the sunk field, the metal pushed up round it, the sign left standing in it. forma: its outline; f(P): how its points go to the bench
    function punca(c, x, y, a, e, fundo, forma, sinais) {
      const P = Q => giro(Q, x, y, e, a), H = c.H; placa(c, P(forma), 0, { r: 1.1 * e, h: -fundo, corte: 0, m: 0 }); risco(c, linha(P(forma), true, 0.6).concat(P(forma)[0].slice(0, 2)), 0.9 * e, (i, u) => { H[i] += 0.32 * colina(u); });
      for (const [Q, w] of sinais) { const L = P(Q); if (Q.length === 1) conta(c, L[0][0], L[0][1], w * e, 1.15); else risco(c, L, w * e, (i, u) => { H[i] = Math.max(H[i], -fundo + fundo * 1.05 * Math.pow(Math.max(0, 1 - u * u), 0.5)); }); }
    }
    const OVAL = (a, b) => Array.from({ length: 14 }, (_, j) => [Math.cos(j / 7 * PI) * a, Math.sin(j / 7 * PI) * b]);
    const PUNCAS = {
      balanca: [[[[-3.3, -1.9], [0, -2.5], [3.3, -1.9]], 0.42], [[[0, -3.6], [0, 3]], 0.42], [[[-1.5, 3.2], [1.5, 3.2]], 0.42], [[[-3.3, -1.9], [-4.4, 0.7]], 0.24], [[[-3.3, -1.9], [-2.2, 0.7]], 0.24], [[[3.3, -1.9], [4.4, 0.7]], 0.24], [[[3.3, -1.9], [2.2, 0.7]], 0.24], [[[-4.5, 0.8], [-3.3, 1.8], [-2.1, 0.8]], 0.5], [[[4.5, 0.8], [3.3, 1.8], [2.1, 0.8]], 0.5], [[[-3.3, 0.4]], 0.62]],
      peso: [[[[0, 0]], 0.95], [[[-2.4, -2.2]], 0.95], [[[2.4, -2.2]], 0.95], [[[-2.4, 2.2]], 0.95], [[[2.4, 2.2]], 0.95]],
      lotus: [[[[0, 3.8], [0, 0.6]], 0.42], [[[0, 0.8], [-0.9, -1.2], [0, -3.6]], 0.45], [[[0, 0.8], [0.9, -1.2], [0, -3.6]], 0.45], [[[0, 0.8], [-2.2, -0.6], [-3.3, -3]], 0.5], [[[0, 0.8], [2.2, -0.6], [3.3, -3]], 0.5], [[[0, 1], [-2.6, 0.9], [-4.2, -0.8]], 0.42], [[[0, 1], [2.6, 0.9], [4.2, -0.8]], 0.42]],
      roseta: [[[[0, 0]], 0.9]].concat(Array.from({ length: 6 }, (_, j) => { const a = j / 6 * 2 * PI + 0.26; return [[[Math.cos(a) * 1.5, Math.sin(a) * 1.5], [Math.cos(a) * 3.3, Math.sin(a) * 3.3]], 0.72]; })),
      besouro: [[[[0, -1.2], [-1.6, 0.6], [-1.1, 3], [0, 3.5]], 0.5], [[[0, -1.2], [1.6, 0.6], [1.1, 3], [0, 3.5]], 0.5], [[[0, -1], [0, 3.4]], 0.32], [[[-1.5, -1.6], [0, -2.4], [1.5, -1.6]], 0.62], [[[0, -3.2]], 0.7]].concat(...[-1, 1].map(s => [[[[s * 1.3, -0.4], [s * 3, -1.2], [s * 3.6, -2.8]], 0.3], [[[s * 1.6, 1], [s * 3.4, 1], [s * 4.2, 2]], 0.3], [[[s * 1.2, 2.6], [s * 2.6, 3.4], [s * 3, 4.6]], 0.3]])),
    };
    // Egypt's: copper by weight, beaten round and closed end over end. lado 0: the punches of the scale; 1: the lap of the ends, the cut that tried the metal, the clay with the seal of who weighed it
    function* anel(job) {
      const b = corpo(job.N, 1), d = dados(job.semente), { N, k, H } = b, lado = job.lado ? 1 : 0, esp = lado ? -1 : 1, s = palavra(String(job.semente)) % 991, CO = NM.indexOf('cobre'), BA = NM.indexOf('barro'), Rm = 34.6, on = [0.5, 0.35, 0.25].map((a, j) => [j + 2, a, hash(s + j) * 6.3]);
      const RC = t => { let r = Rm; for (const [j, a, f] of on) r += a * Math.cos(j * t + f); return r; }, LA = t => 10.5 - 1.2 * Math.exp(-((t / 0.7) ** 2)) + 0.4 * Math.cos(2 * t + 1);
      // (the blows of the hammer that beat the rod flat, one after the other: each a round shallow dish with a soft brim, that takes away a part of the ones before it. Here and there the edge of
      // the tool left a plane; and over a third of the way round, where it was planished last, they hardly show)
      const GB = 168, GA2 = 40, hb = j => hash(s + j + lado * 500), BT = new Float32Array(GB * 6), PERTO = Array.from({ length: GA2 }, () => []); for (let j = 0; j < GB; j++) {
        const t = ((j * 0.618034) % 1 + 0.03 * hb(j * 7)) * 2 * PI - PI, u = -0.98 + 1.96 * hb(j * 7 + 1), c = RC(t) + u * LA(t), R1 = j % 23 === 7 ? 4.6 : 3.0 + 2.5 * hb(j * 7 + 2), a = hb(j * 7 + 4) * 2 * PI, g = j % 23 === 7 ? 0.13 : 0.03 * hb(j * 7 + 5); BT.set([Math.sin(t) * c, -Math.cos(t) * c, 1 / R1, j % 23 === 7 ? 0.06 : 0.30 + 0.42 * hb(j * 7 + 3), Math.cos(a) * g, Math.sin(a) * g], j * 6);
        const m = Math.floor((t + PI) / (2 * PI) * GA2), l = Math.ceil(R1 * 1.2 / 22 / (2 * PI) * GA2); for (let q = -l; q <= l; q++) PERTO[((m + q) % GA2 + GA2) % GA2].push(j); }
      const liso = t => 0.16 + 0.84 * sm(-0.62, 0.05, Math.cos(t - on[1][2]) + 0.35 * grao(t * 1.7 + 60, 3.5, s + 9));
      const golpes = (t, X, Y) => { let h = 0; for (const j of PERTO[Math.min(GA2 - 1, (t + PI) / (2 * PI) * GA2 | 0)]) { const o = j * 6, dx = X - BT[o], dy = Y - BT[o + 1], d = Math.sqrt(dx * dx + dy * dy) * BT[o + 2]; if (d >= 1.32) continue; const p = BT[o + 3]; h = lerp(h, BT[o + 4] * dx + BT[o + 5] * dy - p * (1 - d * d), sm(1.10, 0.78, d)) + (d > 0.84 ? 0.24 * p * colina((d - 1.08) / 0.24) : 0); } return h; };
      for (let y = 0; y < N; y++) { for (let x = 0, i = y * N; x < N; x++, i++) {
        const X = ((x + 0.5) / k - 50) * esp, Y = (y + 0.5) / k - 50, r = Math.hypot(X, Y); if (r < 12 || r > 48) continue; let t = Math.atan2(X, -Y); const w = LA(t), c = RC(t), u = (r - c) / w, e = w - Math.abs(r - c); if (e < -1) continue; const v = Math.min(1, Math.abs(u));
        // (a band beaten flat on both faces, its edges round; the planes the hammer left)
        const q = 6.6 * Math.pow(Math.max(0, 1 - Math.pow(v, 4)), 0.5); const f = golpes(t, X, Y) * liso(t) + 0.30 * grao(t * 3.4 + 40 + lado * 9, u * 1.1 + 40, s) + 0.05 * grao(X * 0.9 + 70, Y * 0.9 + 70, s + 2); poe(b, i, q + f * sm(1, 0.6, v), cl(e * k + 0.5, 0, 1), CO);
      } if ((y & 7) === 7) yield; }
      yield* fecha(b); const P = (t, u) => { const c = RC(t) + u * LA(t); return [50 + Math.sin(t) * c * esp, 50 - Math.cos(t) * c]; };
      // (the lap: one end drawn thin and beaten down over the other, at the top)
      yield* lavra(b, function* (c) {
        const L = [[-0.30, -0.98, 1], [-0.38, -0.5], [-0.41, 0], [-0.38, 0.5], [-0.30, 0.98, 1], [0.1, 1.02], [0.52, 1.0, 1], [0.60, 0], [0.52, -1.0, 1], [0.1, -1.02]].map(([t, u, a]) => { const p = P(lado ? -t : t, u); return a ? [p[0], p[1], 1] : p; });
        const A0 = P(lado ? 0.41 : -0.41, 0), A1 = P(lado ? -0.6 : 0.6, 0), dx = A1[0] - A0[0], dy = A1[1] - A0[1], l2 = dx * dx + dy * dy; placa(c, L, (x, y) => 1.25 * sm(1, 0.1, ((x - A0[0]) * dx + (y - A0[1]) * dy) / l2), { r: 1.2, h: 0.35, corte: 0 }); yield;
        risco(c, L.slice(0, 5), 0.6, (i, u) => { c.H[i] -= 0.6 * colina(u); });
        for (let j = 0; j < 7; j++) { const t = -0.2 + d.u() * 0.6, p = P(lado ? -t : t, d() * 0.6); monte(c, p[0], p[1], 2.6, 2.0, d() * PI, -0.7); }
        if (!lado) { const Q = ['balanca', 'peso', 'lotus', 'roseta', 'besouro'], T = [PI, 2.28, -2.28, 1.36, -1.36], g = Math.floor(d.u() * 5); for (let j = 0; j < 5; j++) { const t = T[j] + d() * 0.05, p = P(t, d() * 0.06), q = j ? Q[1 + (g + j) % 4] : Q[0]; punca(c, p[0], p[1], t + PI + d() * 0.10, j ? 1.12 : 1.34, 1.6, q === 'balanca' || q === 'besouro' ? OVAL(5.4, 5.2) : q === 'lotus' ? OVAL(5.2, 5.2) : [[-4.4, -4.2], [0, -4.7], [4.4, -4.2], [4.8, 0], [4.4, 4.2], [0, 4.7], [-4.4, 4.2], [-4.8, 0]], PUNCAS[q]); yield; } }
        else { // (the chisel's cut across the band, bright; the tally of the weighings; the beaten planes)
          for (const [t, l, w] of [[-1.92, 0.95, 1.5], [-1.72, 0.5, 0.9]]) risco(c, [P(t, 1.02), P(t + 0.03, 1 - l * 0.6), P(t + 0.02, 1 - l * 1.1)], [w, w * 0.8, 0.1], (i, u, q) => { c.H[i] -= (3.4 * (1 - q) + 0.8) * (1 - Math.abs(u)); }, { m: 0.8, f2: (i, v, q, k1) => { c.H[i] += 0.35 * (1 - v) * (1 - k1) * (1 - q); } });
          for (let j = 0; j < 6; j++) { const p = P(1.25 + j * 0.135, -0.05 + 0.3 * (j % 2 ? 1 : -1)); monte(c, p[0], p[1], 1.7, 1.7, 0, -1.7); } yield; } });
      const db = dados(job.semente + 'barro'), [cx, cy] = P(PI * 0.985, 0.02), LU = linha(Array.from({ length: 18 }, (_, j) => { const a = j / 9 * PI, r = 15.4 + db() * 0.9; return [cx - esp * Math.cos(a) * r * 1.12, cy + Math.sin(a) * r * 0.90]; }), true, 0.7), de = yield* dentro(b, LU, 9);
      // (the lump of clay is pressed on the other side. It was soft: it sagged round the band, and from this side its lip is seen, holding the edge of the metal. Its two sides meet at the middle of
      // the thickness, as those of all that is round — a slab that hung over nothing was torn as soon as the ring tipped)
      if (!lado) { for (let i = 0; i < b.n; i++) { const c = cl(de[i] * k + 0.5, 0, 1); if (c <= 0) continue; const e = cl(de[i] / 3.8, 0, 1), x = PX(b, i), y = PY(b, i); poe(b, i, (3.5 + 0.7 * grao(x * 0.3 + 30, y * 0.3 + 30, s + 5) + 0.2 * grao(x * 1.1 + 30, y * 1.1 + 30, s + 6)) * Math.sqrt(1 - (1 - e) * (1 - e)), c, BA); } }
      else { // (a lump of river clay pressed over the band, and the seal in it: the lotus between two buds, in its ring)
        const B2 = new Float32Array(b.n); for (let i = 0; i < b.n; i++) { const c = cl(de[i] * k + 0.5, 0, 1); if (c <= 0) continue; const e = cl(de[i] / 8, 0, 1), X = PX(b, i) - cx, Y = PY(b, i) - cy; B2[i] = (12.4 + 0.35 * grao(X * 0.35 + 30, Y * 0.35 + 30, s + 5) + 0.12 * grao(X * 1.3 + 30, Y * 1.3 + 30, s + 6)) * Math.sqrt(1 - (1 - e) * (1 - e)); if (B2[i] > H[i] || b.A[i] <= 0) { H[i] = b.A[i] > 0 ? lerp(H[i], B2[i], c) : B2[i]; if (c > 0.5 || b.A[i] <= 0) b.M[i] = BA; b.A[i] = Math.max(b.A[i], c); } } yield;
        yield* lavra(b, function* (c) { punca(c, cx, cy, 0, 1.9, 2.0, OVAL(5.5, 4.7), [[[[-3.4, 3.0], [0, 3.7], [3.4, 3.0]], 0.3]].concat(PUNCAS.lotus.map(([Q, w]) => [Q.map(p => [p[0] * 0.84, p[1] * 0.84]), w]), [-1, 1].map(q => [[[q * 4, 1.6]], 0.55]))); yield; for (const [a, r] of [[2.5, 12.6], [2.75, 13.4], [0.5, 12.8]]) monte(c, cx + Math.cos(a) * r, cy + Math.sin(a) * r * 0.8, 3, 1.8, a, -0.8); }); }
      return b;
    }
    // the North's: silver by weight. A bar with the nicks of all who tried it; and the quarter of a coin from far away, with what is left of a king nobody here knew
    function* barra(job) {
      const b = corpo(job.N), d = dados(job.semente), { N, k, H } = b, lado = job.lado ? 1 : 0, esp = lado ? -1 : 1, s = palavra(String(job.semente)) % 991, PR = NM.indexOf('pratafria'), E = x => (lado ? 100 - x : x); b.R = new Uint8Array(b.n);
      // (the bar: cast in a groove of stone, beaten; one end broken off)
      const a0 = -0.20, c0 = [45, 80.5], ca = Math.cos(a0), sa = Math.sin(a0), L2 = 41, W = u => 9.8 + 0.7 * Math.sin(u * 2.1 + 0.4) + 0.35 * Math.sin(u * 5.3);
      for (let y = 0; y < N; y++) { for (let x = 0, i = y * N; x < N; x++, i++) {
        const X = E((x + 0.5) / k) - c0[0], Y = (y + 0.5) / k - c0[1], u = X * ca + Y * sa, v = Y * ca - X * sa, uu = u / L2, w = W(uu); const fim = u > 0 ? L2 - 1.4 + 1.0 * grao(v * 0.5 + 20, 7, s) + 0.10 * v - u : L2 + u - 0.055 * v * v; const e = Math.min(w - Math.abs(v), fim); if (e < -1) continue;
        const q = Math.min(1, Math.abs(v) / w), r = u > 0 ? sm(0, 1.6, fim) * 0.25 + 0.75 : Math.sqrt(1 - (1 - cl(fim / 7, 0, 1)) ** 2); const f = 0.5 * grao(u * 0.13 + 40, v * 0.12 + 40 + lado * 7, s) + 0.16 * grao(u * 0.5 + 40, v * 0.4 + 40, s + 1) + 0.05 * grao(u * 1.4 + 80, v * 1.4 + 80, s + 2); poe(b, i, (8.2 * Math.pow(Math.max(0, 1 - Math.pow(q, 3.0)), 0.5) + f * sm(1, 0.6, q)) * r, cl(e * k + 0.5, 0, 1), PR); if (u < L2 - 3) b.R[i] = 1;
      } if ((y & 7) === 7) yield; }
      // (the quarter: the strike itself — another people's, of this very world when it has one —, cut with two blows)
      const M2 = yield* PECAS[job.moeda.peca](Object.assign({}, job.moeda, { N })), an = lado ? 0.55 : -0.30, ap = lado ? [E(38.5), 57.5] : [38.5, 57.5], mg = 1.17, cor = lado ? [PI - (0.16 + 0.04) - an, 1] : [0.16 - an, -1]; // (cor: where, on the coin, the lower cut runs)
      { const c1 = Math.cos(-an), s1 = Math.sin(-an), lo = cor[0], sg = cor[1], T = 4.6; for (let y = 0; y < N; y++) { for (let x = 0, i = y * N; x < N; x++, i++) {
        const X = (x + 0.5) / k - ap[0], Y = (y + 0.5) / k - ap[1], u = (X * c1 - Y * s1) / mg, v = (X * s1 + Y * c1) / mg; // (into the coin's own drawing)
        let a = (Math.atan2(v, u) - lo) * sg; a = ((a % (2 * PI)) + 2 * PI) % (2 * PI); if (a > PI) a -= 2 * PI; const r = Math.hypot(u, v), lim = 1.55 + 0.02 * Math.sin(r * 0.5); const e0 = r * Math.sin(Math.max(-1.5, Math.min(1.5, a))), e1 = r * Math.sin(Math.max(-1.5, Math.min(1.5, lim - a))) + 0.35 * grao(r * 0.35, 4, s + 7); const e = Math.min(a < -1.5 ? -9 : e0, a > lim + 1.5 ? -9 : e1); if (e < -0.6) continue;
        const px = u + 50, py = v + 50; if (px < 1 || py < 1 || px > 99 || py > 99) continue; const fx = px * k - 0.5, fy = py * k - 0.5, ix = Math.floor(fx), iy = Math.floor(fy), q = iy * N + ix, tx = fx - ix, ty = fy - iy; const am = A => lerp(lerp(A[q], A[q + 1], tx), lerp(A[q + N], A[q + N + 1], tx), ty); const al = am(M2.A); if (al <= 0.01) continue;
        const chan = cl(e / 1.7, 0, 1); poe(b, i, T + am(M2.H) * (0.75 + 0.25 * chan) - 1.5 * (1 - chan) * (1 - chan), Math.min(al, cl(e * k + 0.5, 0, 1)), PR); b.R[i] = 0;
      } if ((y & 7) === 7) yield; } }
      yield* fecha(b); const P = (u, v) => { const X = u * ca - v * sa + c0[0], Y = u * sa + v * ca + c0[1]; return [E(X), Y]; };
      yield* lavra(b, function* (c) {
        const corte = (u, l, w, g, baixo) => risco(c, [P(u, baixo ? 10.8 : -10.8), P(u + g * 0.5, baixo ? 10.8 - l * 0.5 : -10.8 + l * 0.5), P(u + g, baixo ? 10.8 - l : -10.8 + l)], [w, w * 0.75, 0.12], (i, q, t) => { c.H[i] -= (3.6 * (1 - t) + 0.7) * (1 - Math.abs(q)); }, { m: 0.9, f2: (i, v, t, k1) => { c.H[i] += 0.4 * (1 - v) * (1 - k1) * (1 - t); } });
        if (!lado) { for (const [u, l, w, g, z] of [[-29, 10.6, 1.6, 1.0, 0], [-18.6, 13, 2.0, -0.8, 0], [-6, 9.4, 1.4, 0.6, 0], [6, 12.4, 1.8, 0.9, 0], [-23, 8, 1.3, 0.8, 1], [0, 7.4, 1.2, -0.5, 1], [29, 8, 1.2, 0.4, 1]]) corte(u + d() * 0.8, l, w, g, z); yield;
          for (const [u, v] of [[14.6, 3], [19.4, 0.4], [23, 4], [29.6, -3]]) { const p = P(u, v), a = 0.8 + d() * 0.3; risco(c, [[p[0] - Math.cos(a) * 1.7, p[1] - Math.sin(a) * 1.7], [p[0] + 0.4, p[1] - 0.4], [p[0] + Math.cos(a) * 1.7, p[1] + Math.sin(a) * 1.7]], [0.2, 0.75, 0.2], (i, q) => { c.H[i] -= 1.1 * (1 - Math.abs(q)); }, { m: 0.8, f2: (i, v1, t, k1) => { c.H[i] += 0.35 * (1 - v1) * (1 - k1); } }); } }
        else { // (it was an arm-ring once: two rows of the smith's punch, a bead in every triangle)
          for (let j = 0; j < 16; j++) for (const q of [-1, 1]) { const u = -34 + j * 4.6, Q = [P(u - 1.95, q * 6.6), P(u + 1.95, q * 6.6), P(u, q * 2.1)].map(p => [p[0], p[1], 1]); placa(c, Q, 0, { r: 0.8, h: -1.25, corte: 0, m: 0 }); const o = P(u, q * 5.1); conta(c, o[0], o[1], 0.72, 1.2); if (j % 5 === 4) yield; } corte(9, 10, 1.5, 0.7, 1); corte(-22, 8, 1.2, -0.6, 0); yield; } });
      return b;
    }
    // Mexico's small money: the bean of the cacao, dry in its thin skin. lado 1: the scar where it hung, the skin cracked, the dark kernel in the crack
    function* grao1(job) {
      const b = corpo(job.N, 1), d = dados(job.semente), { N, k, H } = b, lado = job.lado ? 1 : 0, esp = lado ? -1 : 1, s = palavra(String(job.semente)) % 991, PE = NM.indexOf('pele'), PO = NM.indexOf('polpa'), SE = NM.indexOf('seca'), a0 = -0.92, ca = Math.cos(a0), sa = Math.sin(a0);
      // (the outline, the same on both faces: an egg that was squeezed among the others in the pod — flat along one side, and dented here and there)
      const cova = (u, c, l) => { const q = (u - c) / l; return q > -1 && q < 1 ? colina(q) : 0; }, MEIA = (u, m) => { const t = (u + 1) / 2, e = m < 0 ? 0.055 * sm(-0.66, -0.26, u) * sm(0.66, 0.18, u) + 0.022 * cova(u, 0.54, 0.17) : 0.034 * cova(u, -0.38, 0.24) + 0.026 * cova(u, 0.42, 0.18); return 27.6 * Math.pow(Math.max(0, Math.sin(PI * Math.pow(t, 0.90))), 0.50) * (1 + 0.05 * Math.sin(u * 3.3)) * (1 - e); }, EIXO = u => 2.6 * Math.cos(u * 1.5) - 1.6, domo = (u, q) => 17.5 * Math.sqrt(Math.max(0, 1 - Math.pow(q, 2.25))) * Math.pow(Math.max(0, 1 - u * u * u * u), 0.42);
      for (let y = 0; y < N; y++) { for (let x = 0, i = y * N; x < N; x++, i++) {
        const X = ((x + 0.5) / k - 50) * esp, Y = (y + 0.5) / k - 50, u = (X * ca + Y * sa) / 45, v0 = Y * ca - X * sa; if (Math.abs(u) > 1.03) continue; const v = v0 - EIXO(u), w = Math.max(0.01, MEIA(cl(u, -1, 1), v)), q = Math.abs(v) / w, e = Math.min((1 - q) * w * 0.94, (1 - Math.abs(u)) * 45 * 1.5); if (e < -1) continue;
        const qq = Math.min(1, q), th = Math.asin(cl(v / w, -1, 1)) * 0.80;
        // (the fibres under the dry skin: they run from tip to tip and over the edge, wander, and part in two; between them the skin sinks as paper does; its own fine wrinkles across; and
        // what is left on it of the pulp it lay in, a paler dust that holds to the fibres — little of it on the steep sides, where the turn draws a grain out into a line)
        const fio = (n, a, p, z, l) => { const f = th * n + a * grao(u * 2.1 + 30, th * 1.5 + 30 + l * 11, s + z) + 0.14 * grao(u * 9 + 30, th * 5 + 30, s + z + 9), r = Math.round(f), g = Math.abs(f - r) * 2; return Math.pow(1 - g, p) * sm(-0.55, 0.35, grao(u * 2.4 + 50 + r * 3.7, r * 7.3, s + z + 3)); };
        // (each side has its own fibres, and where they go over the edge they are the same ones: they move the outline, and two sides with two outlines let the cloth be seen between them)
        const lado2 = sm(0.70, 0.96, qq), une = lado * sm(0.80, 0.97, qq), pelos = (n, a, p, z) => (une >= 1 ? fio(n, a, p, z, 0) : une > 0 ? lerp(fio(n, a, p, z, 1), fio(n, a, p, z, 0), une) : fio(n, a, p, z, lado)), v1 = pelos(5.4, 0.95, 4.2, 0), v2 = pelos(14, 1.5, 2.6, 20), ru = 0.10 * grao(u * 9 + 60, th * 22 + 60, s + 4) + 0.085 * grao(u * 42 + 60, th * 17 + 60, s + 7) + 0.50 * grao(u * 2.6 + 60, th * 2.4 + 60, s + 6), po = 0.55 * grao(u * 3.1 + 80, th * 3.4 + 80, s + 11) + 0.30 * grao(u * 13 + 80, th * 9 + 80, s + 12) + 0.36 * v1 + 0.26 * v2 + 0.95 * (no(x, y, s + 13) - 0.5) * (1 - 0.6 * lado2) - 0.26 * lado2;
        const br = sm(0.72, 0.97, qq) * sm(1, 0.90, Math.abs(u)); // (at the brink a fibre stands out to the side, not up: it goes over the edge and is seen on it)
        poe(b, i, domo(u, Math.max(0, qq - br * (0.036 * v1 + 0.016 * v2))) + (0.80 * v1 + 0.30 * v2 + ru) * sm(1, 0.72, qq) * sm(1, 0.86, Math.abs(u)), cl((e + 0.5 * br * v1) * k + 0.5, 0, 1), po + br * (0.62 * v1 + 0.42 * v2) > 0.40 ? SE : PE);
      } if ((y & 3) === 3) yield; }
      yield* fecha(b); const P = (u, v) => { const U = u * 45, V = v * MEIA(cl(u, -1, 1), v) + EIXO(u); return [50 + (U * ca - V * sa) * esp, 50 + U * sa + V * ca]; };
      // (where the skin let go: along a fibre, as it tears — a flake as wide as long was a little heart to the eye —; the kernel, dark and smooth, a step under it, with the crack it dried with; the skin
      // torn, and on the side it was torn from, curled up: its shadow lies on the kernel)
      const lasca = function* (Q, racha) { const L = linha(Q.map(q => P(q[0], q[1])), true, 0.5), de = yield* dentro(b, L, 2.6); let mx = 0, my = 0; for (const q of Q) { const p = P(q[0], q[1]); mx += p[0] / Q.length; my += p[1] / Q.length; } let feito = 0;
        for (let i = 0; i < b.n; i++) { if (de[i] <= -2.6 || b.A[i] <= 0) continue; if (++feito % 1100 === 0) yield; const X = PX(b, i), Y = PY(b, i), g = grao(X * 0.8 + 40, Y * 0.8 + 40, s + 21), D = de[i] + 0.35 * g, c = cl(D * k + 0.5, 0, 1), lm = sm(0.15, 0.80, ((mx - X) * 0.60 + (my - Y) * 0.80) / (Math.hypot(X - mx, Y - my) || 1) + 0.35 * grao(X * 0.35 + 40, Y * 0.35 + 40, s + 23)); // (lm: how far this piece of the brink is on the side that curls)
          if (c > 0) { const Xe = (X - 50) * esp, u = cl((Xe * ca + (Y - 50) * sa) / 45, -1, 1), v = (Y - 50) * ca - Xe * sa - EIXO(u); H[i] = lerp(H[i], domo(u, Math.min(1, Math.abs(v) / MEIA(u, v))) - 0.55 - 0.65 * sm(0, 2.2, D) + 0.22 * grao(X * 0.26 + 40, Y * 0.26 + 40, s + 22), c); if (c > 0.5) b.M[i] = PO; } else { const o = -D; H[i] += (0.22 + 1.25 * lm) * colina(cl((o - 0.55) / 1.9, -1, 1)); } } yield;
        if (racha) yield* lavra(b, function* (c) { risco(c, racha.map(q => P(q[0], q[1])), [0.10, 0.34, 0.08], (i, u) => { c.H[i] -= 0.8 * (1 - Math.abs(u)); }); }); };
      if (!lado) { yield* lasca([[0.16, -0.36], [0.30, -0.28], [0.44, -0.27], [0.55, -0.15], [0.66, -0.20], [0.70, -0.33], [0.77, -0.44], [0.69, -0.55], [0.56, -0.50], [0.44, -0.52], [0.30, -0.43]], [[0.32, -0.36], [0.50, -0.37], [0.69, -0.35]]); yield* lavra(b, function* (c) { risco(c, [P(-0.94, 0.1), P(-0.6, 0.56), P(-0.1, 0.72), P(0.4, 0.64), P(0.9, 0.12)], 1.3, (i, u) => { c.H[i] += 0.9 * colina(u); }); risco(c, [P(-0.94, 0.1), P(-0.6, 0.56), P(-0.1, 0.72), P(0.4, 0.64), P(0.9, 0.12)], 0.4, (i, u) => { c.H[i] -= 0.8 * colina(u); }); yield; }); }
      else { yield* lasca([[-0.46, -0.10], [-0.30, -0.06], [-0.16, -0.15], [0.02, -0.05], [0.20, -0.13], [0.42, -0.16], [0.24, -0.02], [0.10, 0.14], [-0.06, 0.12], [-0.2, 0.08], [-0.34, 0.10]], [[-0.30, 0.02], [-0.08, 0.0], [0.14, -0.02]]); yield* lavra(b, function* (c) { risco(c, [P(0.42, -0.16), P(0.56, -0.10), P(0.70, -0.16)], [0.5, 0.3, 0.05], (i, u) => { c.H[i] -= 1.1 * (1 - Math.abs(u)); }); risco(c, [P(-0.46, -0.10), P(-0.6, -0.02), P(-0.74, -0.06)], [0.5, 0.3, 0.05], (i, u) => { c.H[i] -= 1.1 * (1 - Math.abs(u)); });
        const h = P(-0.90, -0.02), E1 = Array.from({ length: 12 }, (_, j) => [h[0] + Math.cos(j / 6 * PI) * 3.6, h[1] + Math.sin(j / 6 * PI) * 2.7]); risco(c, linha(E1, true, 0.4), 0.8, (i, u) => { c.H[i] += 1.0 * colina(u); }); monte(c, h[0], h[1], 2.6, 2.0, 0, -1.9); conta(c, h[0], h[1], 0.8, 1); yield; }); }
      return b;
    }
    // Mexico's great money: a mantle of cotton in five folds, bound with a cord of maguey. lado 0: the woven borders and the knot; 1: the plain cloth, the hem, the cord that crosses
    function* manta(job) {
      const b = corpo(job.N), d = dados(job.semente), { N, k, H } = b, lado = job.lado ? 1 : 0, s = palavra(String(job.semente)) % 991; b.camadas = 5; const AL = NM.indexOf('algodao'), CD = NM.indexOf('corda'), T1 = NM.indexOf('tinta1'), T2 = NM.indexOf('tinta2'), cx = 50, cy = 50, Rx = 41, Ry = 33.5;
      // (the folds: at the foot each under one comes out a little farther than the one over it; at the head they turn. The cord bites into the outline, one corner of the topmost hangs down.
      // What is seen of them from the side is laid with the edge, camadas)
      const F = [0, 1, 2, 3, 4].map(j => ({ dx: d() * 0.6, dy: d() * 0.35, z: 2.6 + j * 1.15, r: 6.2 + d() * 1.4 })), sino = (v, l) => Math.exp(-((v / l) ** 2)), canto = (X, Y) => (lado ? 0 : Math.exp(-((X - 39) * (X - 39) + (Y - 31) * (Y - 31)) / 150));
      const cor = (x, y) => { const p = sino(x - cx, 3.4) + sino(y - cy, 3.4); return Math.min(1.25, p); }; // (where the cord presses)
      // (how far the cloth is drawn from where it would lie flat, toward the cords: its thread, its borders and its hem go with it)
      const pano = (X, Y) => { const n = grao(X * 0.10 + 40, Y * 0.10 + 40, s + 15), m = Math.min(1, Math.abs(X) / 6) * Math.min(1, Math.abs(Y) / 6); return [-Math.sign(X) * 1.0 * sino(Y, 7) * sm(2, 12, Math.abs(X)) + 0.35 * n * m, -Math.sign(Y) * 1.35 * sino(X, 7.5) * sm(2, 12, Math.abs(Y)) + 1.7 * canto(X, Y) + 0.40 * grao(X * 0.13 + 70, Y * 0.09 + 70, s + 16) * m]; };
      for (let j = 0; j < 5; j++) { const f = F[j], top = j === 4; for (let y = 0; y < N; y++) { for (let x = 0, i = y * N; x < N; x++, i++) {
        const X = (x + 0.5) / k - cx - f.dx, Y = (y + 0.5) / k - cy - f.dy, bx = sino(X, 7), by = sino(Y, 7), qc = j > 2 ? canto(X, Y) : 0, rx = Rx - 2.3 * by + 0.35 * grao(Y * 0.22 + 20, j * 5 + 3, s) + 0.8 * qc, ry = Ry - 1.0 - 2.2 * bx + 0.35 * grao(X * 0.2 + 20, j * 5 + 9, s) + (Y > 0 ? (4 - j) * 0.95 * (1 - 0.75 * bx) : 0) + 2.0 * qc, qx = Math.abs(X) - rx + f.r, qy = Math.abs(Y) - ry + f.r, e = f.r - Math.hypot(Math.max(0, qx), Math.max(0, qy)) - Math.min(0, Math.max(qx, qy)); if (e < -1) continue;
        const r = cl(e / 2.4, 0, 1); let z = f.z + 1.9 * Math.sqrt(1 - (1 - r) * (1 - r)) - 1.7 * qc; if (top) { z += 2.0 * sm(0, 14, e) - 3.2 * cor(X + cx, Y + cy) * sm(0, 6, e) + 0.55 * grao(X * 0.07 + 20, Y * 0.07 + 20, s + 9);
          // (the soft folds that run to the cord; the thread of the weave)
          const a = Math.atan2(Y, X), q = pano(X, Y); z += 0.62 * Math.sin(a * 14 + 2.2 * grao(X * 0.1 + 9, Y * 0.1 + 9, s + 2)) * Math.exp(-(((Math.min(Math.abs(X), Math.abs(Y)) - 4.5) / 4.2) ** 2)) * sm(2, 9, e); z += 0.10 * (Math.sin((X - q[0]) * 7.4) + Math.sin((Y - q[1]) * 7.4)) * (N > 200 ? 1 : 0); }
        poe(b, i, z, cl(e * k + 0.5, 0, 1), AL);
      } if ((y & (top ? 11 : 31)) === (top ? 11 : 31)) yield; } }
      const pinta = (P, mt, h) => { const L = linha(P, true, 0.7); for (let j = 0; j < L.length; j += 2) { const q = pano(L[j] - cx, L[j + 1] - cy); L[j] += q[0]; L[j + 1] += q[1]; } const B = perto(b, L, 0.5, true), n = L.length / 2, xs = []; for (let y = B.y0; y <= B.y1; y++) { const py = (y + 0.5) / k; xs.length = 0; for (let j = 0; j < n; j++) { const q = (j + 1) % n, ay = L[j * 2 + 1], by = L[q * 2 + 1]; if ((ay <= py) !== (by <= py)) xs.push(L[j * 2] + (py - ay) / (by - ay) * (L[q * 2] - L[j * 2])); } xs.sort((p, q) => p - q); let c = 0; for (let x = B.x0, i = y * N + B.x0; x <= B.x1; x++, i++) { const px = (x + 0.5) / k; while (c < xs.length && xs[c] <= px) c++; if ((c & 1) && b.A[i] > 0.5) { b.M[i] = mt; H[i] += h; } } } };
      if (!lado) { // (the two borders: the red band between two lines of blue-green, and in the white of the cotton small temples of three steps, one on its feet and one on its head: never a bent line by itself, which repeated in a row is another sign, L-2311d)
        for (const g of [-1, 1]) { const Y0 = cy + g * 21.8, r = (x0, y0, x1, y1) => ret(x0, Math.min(y0, y1), x1, Math.max(y0, y1)); pinta(r(cx - 39, Y0 - 5.4, cx + 39, Y0 + 5.4), T1, 0.22); yield; for (const q of [-1, 1]) pinta(r(cx - 39, Y0 + q * 7.0 - 0.75, cx + 39, Y0 + q * 7.0 + 0.75), T2, 0.22); yield;
          for (let j = -4; j <= 4; j++) { if (!j) continue; const x = cx + j * 8.6, q = j & 1 ? g : -g, G0 = [[3.9, 3.6], [3.9, 1.2], [2.5, 1.2], [2.5, -1.2], [1.1, -1.2], [1.1, -3.6]]; pinta(G0.concat(G0.map(p => [-p[0], p[1]]).reverse()).map(p => [x + p[0], Y0 - q * p[1], 1]), AL, 0.25); if (j % 2) yield; } yield; } }
      else { for (const g of [-1, 1]) pinta(ret(cx - 39, cy + g * 29.6 - 0.7, cx + 39, cy + g * 29.6 + 0.7), g > 0 ? T1 : T2, 0.2); yield* lavra(b, function* (c) { for (const x of [-31.5, 31.5]) for (let j = 0; j < 17; j++) { const y = cy - 28 + j * 3.5; if (Math.abs(y - cy) < 4) continue; const q = pano(x, y - cy); risco(c, [[cx + x + q[0], y + q[1]], [cx + x + q[0] + 0.1, y + q[1] + 1.9]], 0.46, (i, u) => { c.H[i] += 0.42 * colina(u); }); } risco(c, [[cx + 34, cy - 31], [cx + 33.6, cy - 12], [cx + 32.4, cy], [cx + 33.8, cy + 12], [cx + 34.4, cy + 31]], 0.6, (i, u) => { c.H[i] -= 1.0 * colina(u); }); yield; }); }
      // (the cord: two strands laid one round the other, sunk into the cloth)
      const fio = (P, w0, z) => { const W = rampa(w0); const L = linha(P, false, 0.4), l = (() => { let q = 0; for (let j = 2; j < L.length; j += 2) q += Math.hypot(L[j] - L[j - 2], L[j + 1] - L[j - 1]); return q; })(); risco(b, L, w0, (i, u, t, c) => { const w = W(t), q = t * l / 3.1 + u * 0.55, f = Math.abs(q - Math.floor(q) - 0.5) * 2, zz = (z === null ? H[i] + 0.2 : z) + w * 0.95 * cupula(u) - 0.55 * Math.pow(f, 5) + 0.12 * Math.sin(t * l * 5 + u * 7); if (b.A[i] <= 0) { H[i] = zz; b.A[i] = c; b.M[i] = CD; } else { H[i] = lerp(H[i], Math.max(H[i], zz), c); if (c > 0.5 && zz >= H[i] - 0.01) b.M[i] = CD; b.A[i] = Math.max(b.A[i], c); } }, { m: 0.7, f2: (i, v, t, c) => { if (b.A[i] > 0) H[i] -= 0.7 * (1 - v) * (1 - c); } }); };
      const zc = lado ? 7.8 : 7.6; fio([[cx - 39.6, cy + 0.6], [cx - 20, cy - 0.3], [cx, cy], [cx + 20, cy + 0.4], [cx + 39.6, cy - 0.4]], 1.75, zc); yield; fio([[cx + 0.5, cy - 31.4], [cx - 0.3, cy - 16], [cx, cy], [cx + 0.3, cy + 16], [cx - 0.4, cy + 32.0]], 1.75, zc + (lado ? 2.6 : 1.2)); yield;
      if (!lado) { fio([[cx - 4.6, cy + 2.6], [cx - 1.4, cy + 4.2], [cx + 3.4, cy + 2.2], [cx + 4.6, cy - 1.8], [cx + 1, cy - 4.4], [cx - 3.6, cy - 2.6]], 1.95, zc + 2.6); fio([[cx + 1.6, cy + 1], [cx + 7.4, cy + 6.6], [cx + 11.4, cy + 12.8], [cx + 10.8, cy + 18.4]], [1.7, 1.6, 1.5, 1.35], null); fio([[cx - 1.8, cy + 0.6], [cx - 8.4, cy + 5.6], [cx - 14.6, cy + 7.6], [cx - 19, cy + 12.6]], [1.7, 1.6, 1.5, 1.35], null); yield; fio([[cx - 4.4, cy - 1.8], [cx - 0.4, cy - 0.4], [cx + 3.4, cy + 2.4]], 2.1, zc + 4.4);
        for (const [x, y, a] of [[cx + 10.8, cy + 18.6, 1.7], [cx - 19.2, cy + 12.8, 2.3]]) for (let j = -2; j <= 2; j++) risco(b, [[x, y], [x + Math.cos(a + j * 0.24) * 3.8, y + Math.sin(a + j * 0.24) * 3.8]], [0.5, 0.18], (i, u, t, c) => { if (b.A[i] <= 0) return; H[i] = Math.max(H[i], lerp(H[i], H[i] + 0.7, c)); if (c > 0.4) b.M[i] = CD; }); yield; }
      yield* fecha(b); return b;
    }
    // the first cities': a coil of thick silver wire, to be cut to the weight, on the scribe's tablet. lado 0: the coil and the sum pressed in the clay; 1: the tablet's back, a seal rolled over it
    function* espira(job) {
      const b = corpo(job.N, 1), d = dados(job.semente), { N, k, H } = b, lado = b.atras = job.lado ? 1 : 0, s = (b.longe = 1, b.nivel = job.lado ? -6.7 : 8.4, palavra(String(job.semente)) % 991), PR = NM.indexOf('pratavelha'), BA = NM.indexOf('barro'), E = x => (lado ? 100 - x : x), ta = lado ? -0.09 : 0.09, tc = [E(60), 40], ca = Math.cos(ta), sa = Math.sin(ta);
      const TX = (u, v) => [tc[0] + u * ca - v * sa, tc[1] + u * sa + v * ca], rx = 32.5, ry = 33;
      // (the rod: two turns and a half. Beaten round and never quite: the smith turned it between the blows, and each left its plane — three rows of them, of a length that is never the same —;
      // thicker here than there, wound by hand; drawn thin at the inner end, cut with the chisel at the outer one; and the notches of those who tried it)
      const C = [E(36.4), 62.6], P = [], w = 3.95, hp = (j, q) => hash(s + j * 5 + q), NP = [30, 26, 33]; for (let j = 0; j <= 90; j++) { const t = j / 90, a = 0.6 + t * 2 * PI * 2.55, r = 26.9 - 18.6 * t + 0.5 * Math.sin(a * 2 + 1) + 0.30 * grao(t * 26 + 10, 5, s); P.push([C[0] + (lado ? -1 : 1) * Math.cos(a) * r, C[1] + Math.sin(a) * r * 0.97]); }
      const L = linha(P, false, 0.5), dx0 = L[8] - L[0], dy0 = L[9] - L[1], l0 = Math.hypot(dx0, dy0), menos = (a, e) => { const q = Math.max(0, 0.07 - Math.abs(a - e)) / 0.07; return Math.min(a, e) - q * q * 0.0175; };
      const plano = (q, t, u) => { const x = t * NP[q] + hp(q, 900), j = Math.floor(x), m = sm(0.74, 1, x - j), de = [-0.62, 0.10, 0.80][q], A = de + 0.26 * (hp(j, q) * 2 - 1), B = de + 0.26 * (hp(j + 1, q) * 2 - 1), g = lerp(A, B, m), r = lerp(0.84 + 0.13 * hp(j, q + 40), 0.84 + 0.13 * hp(j + 1, q + 40), m); return (r - u * Math.sin(g)) / Math.cos(g); };
      const grossa = t => w * (1 + 0.14 * grao(t * 13 + 30, 9, s)) * lerp(0.56, 1, sm(1, 0.90, t));
      const bobina = z0 => risca(b, L, grossa, (i, u, t, c) => { const g = grossa(t) / w, a = t > 0.05 ? 99 : ((PX(b, i) - L[0]) * dx0 + (PY(b, i) - L[1]) * dy0) / l0 - 0.25 * u; if (a < -0.3) return; // (a: how far from the cut)
        let h = cupula(u); for (let q = 0; q < 3; q++) h = menos(h, plano(q, t, u)); if (a < 7) h = Math.min(h, -0.55 + 0.50 * a); for (const [q, e] of [[0.115, 1], [0.128, 1], [0.44, -1]]) { const n = (t - q) * 272 / 0.75; if (n > -1 && n < 1 && u * e > -0.45) h -= 0.30 * colina(n) * sm(-0.45, 0.1, u * e); }
        poe(b, i, z0 + w * (g * h + (g - 1) * 0.6) + 0.10 * grao(t * 150, u * 1.6 + 20, s + 2) * sm(1, 0.6, Math.abs(u)), c * cl(a * k + 0.5, 0, 1), PR); });
      const bolo = function* () { for (let y = 0; y < N; y++) { for (let x = 0, i = y * N; x < N; x++, i++) {
        const X = (x + 0.5) / k - tc[0], Y = (y + 0.5) / k - tc[1], u = X * ca + Y * sa, v = Y * ca - X * sa, R = 8.5, ex = rx + 0.7 * grao(v * 0.09 + 20, 3, s) - 0.0018 * v * v, ey = ry + 0.7 * grao(u * 0.09 + 20, 8, s) - 0.0018 * u * u, qx = Math.abs(u) - ex + R, qy = Math.abs(v) - ey + R, e = R - Math.hypot(Math.max(0, qx), Math.max(0, qy)) - Math.min(0, Math.max(qx, qy)); if (e < -1) continue; const r = cl(e / 7.5, 0, 1); let z = 6.6 * Math.pow(1 - (1 - r) * (1 - r), 0.5) + 1.2 * sm(4, 26, e) + 0.45 * grao(u * 0.12 + 40, v * 0.12 + 40, s + 3) + 0.13 * grao(u * 0.9 + 40, v * 0.9 + 40, s + 4); if (e > 5 && grao(u * 1.7 + 90, v * 1.7 + 90, s + 5) > 0.86) z -= 0.4; poe(b, i, z, cl(e * k + 0.5, 0, 1), BA);
      } if ((y & 7) === 7) yield; } };
      const dedo = (cu, cv, an) => { const p = TX(cu, cv), q = Math.ceil(9 * k), X0 = Math.round((p[0] - b.x0) * k), Y0 = Math.round((p[1] - b.y0) * k), cs = Math.cos(an + ta), sn = Math.sin(an + ta); for (let y = Math.max(0, Y0 - q); y < Math.min(N, Y0 + q); y++) for (let x = Math.max(0, X0 - q); x < Math.min(N, X0 + q); x++) { const i = y * N + x; if (b.A[i] <= 0) continue; const X = (x - X0) / k, Y = (y - Y0) / k, u = X * cs + Y * sn, v = Y * cs - X * sn, e = u * u / 30 + v * v / 56; if (e >= 1) continue; const m = sm(1, 0.55, e);
        const r = Math.hypot(u, v > 1.6 ? 0.45 * (v - 1.6) : v - 1.6) + 0.5 * grao(u * 0.3 + 20, v * 0.3 + 20, s + 8); H[i] += m * (-0.75 + 0.14 * Math.cos(r * 2 * PI / 1.05) * sm(-0.55, 0.1, grao(u * 0.35 + 50, v * 0.35 + 50, s + 9))); } }; // (the thumb of who made it, pressed at the corner while it was wet: the lines go round its middle and run out below)
      if (lado) yield* bobina(b.nivel); yield* bolo(); if (!lado) dedo(24, 25.5, -0.35); yield* fecha(b);
      if (!lado) { // (the sum: the big and the small end of a round reed pressed upright or slanting, in ruled cases: invented, nobody's number)
        yield* lavra(b, function* (c) {
          for (const v of [-20.5, -8, 4.5, 17]) risco(c, [TX(-31, v), TX(31, v + 0.5)], 0.36, (i, u) => { c.H[i] -= 0.75 * colina(u); }); risco(c, [TX(3.6, -32), TX(3.2, 32)], 0.36, (i, u) => { c.H[i] -= 0.75 * colina(u); }); yield;
          const redondo = (u, v, r) => { const p = TX(u, v); placa(c, Array.from({ length: 14 }, (_, j) => [p[0] + Math.cos(j / 7 * PI) * r, p[1] + Math.sin(j / 7 * PI) * r]), 0, { r: r * 0.55, h: -r * 0.85, corte: 0, m: 0 }); }, lua = (u, v, r, a) => { const Q = []; for (let j = 0; j <= 8; j++) { const t = -PI / 2 + PI * j / 8; Q.push([Math.cos(t) * r * 2.1 - r * 0.6, Math.sin(t) * r]); } Q.push([-r * 0.6, r, 1], [-r * 0.6, -r, 1]); const p = TX(u, v); placa(c, giro(Q, p[0], p[1], 1, a + ta), 0, { r: r * 0.8, h: -r * 0.95, corte: 0, m: 0 }); };
          for (const [v, l] of [[-26.4, 'oollo ll'], [-14.2, 'olll oo'], [-1.8, 'ooll oll'], [10.8, 'loo lo'], [24, 'ool lll']]) { let u = -27; for (const q of l) { if (q === 'o') { redondo(u, v + d() * 0.3, 1.95); u += 5.4; } else if (q === 'l') { lua(u, v + d() * 0.3, 1.5, PI / 2 + d() * 0.10); u += 4.6; } else u = 7.6; } yield; } });
        yield* bobina(b.nivel); yield* fecha(b); }
      else { // (the seal, rolled: a frieze that begins again — the horned beast before the tree, the ears of barley —, between two lines)
        yield* lavra(b, function* (c) { for (const v0 of [-15.5, 13.5]) { for (const v of [-11.4, 11.4]) risco(c, [TX(-31.4, v0 + v), TX(31.4, v0 + v + 0.3)], 0.5, (i, u) => { c.H[i] += 0.55 * colina(u); }); placa(c, [TX(-31.5, v0 - 10.6), TX(31.5, v0 - 10.3), TX(31.5, v0 + 10.7), TX(-31.5, v0 + 10.4)].map(p => [p[0], p[1], 1]), 0, { r: 0.8, h: -0.7, corte: 0, m: 0 }); yield;
          for (let j = -2; j <= 2; j++) { const u0 = j * 19.5 + (v0 > 0 ? 7 : -2), f = c.H, liga = (Q, w, h) => risco(c, Q.map(p => TX(u0 - p[0], v0 + p[1])), w, (i, u, t, k1) => { if (Math.abs((PX(c, i) - tc[0]) * ca + (PY(c, i) - tc[1]) * sa) > 30.6) return; f[i] = Math.max(f[i], lerp(f[i], -0.6 + h * cupula(u), k1)); });
            // (the beast)
            liga([[6.8, 0.6], [3.4, 0.2], [-0.6, 1]], [2.0, 2.3, 2.1], 1.9); liga([[1, 0], [-0.6, -3.4], [-1.6, -5]], [1.6, 1.1, 0.95], 1.7); liga([[-1.4, -5], [-3.4, -4.2]], [1.2, 0.6], 1.6); for (const q of [[[-1.2, -5.8], [0.6, -8.6], [3.6, -9.4], [5.4, -7.4]], [[-1.8, -5.8], [-1, -8.4], [1.6, -7.8]]]) liga(q, [0.55, 0.35], 1.3); for (const q of [-0.4, 1.4, 5.8, 7.6]) liga([[q, 1.6], [q - 0.3, 5], [q + 0.2, 8.8]], [0.8, 0.5, 0.55], 1.4); liga([[8.6, 0], [9.6, 1.8], [9.2, 3.6]], 0.4, 1.2);
            liga([[-7, 9.2], [-7, -8.4]], 0.5, 1.4); for (let q = 0; q < 5; q++) for (const e of [-1, 1]) liga([[-7, 4.4 - q * 2.7], [-7 + e * (1.5 + q % 2 * 0.2), 2.4 - q * 2.7], [-7 + e * 2.3, 0.9 - q * 2.7]], [0.5, 0.42, 0.25], 1.3); yield; } } }); }
      return b;
    }

    // ------------------------------ the two peoples that strike a face ------------------------------
    // how each hand cuts: the Greek deep and full, few and large locks, the field empty; the Roman lower and drier, short hair combed forward, pearls round the field, the years cut
    // sooner and deeper. nuca: between what and what the hair is cut short behind (0: to the root of the neck)
    const MAO = {
      grego: { T: 6.6, s: 1.02, cy: 49.8, alto: 1.0, gasto: 0.08, disco: { r: 46.3, irr: 0.026, fora: 1.8, gume: 3.6, labio: 0.75, solto: 1, racha: 2, dado: 44.6, corre: 0.016, onda: 0.20 }, fita: 'faixa', nuca: [-0.10, 0.20], sinais: [[-42, 44, 39.6], [198, 226, 39.6]], k: { w: 2.15, h: 1.9, alto: 1.35, fundo: 0.75, sulcos: 3 }, vezes: 1, s1: 0.13, gancho: 0.75 },
      romano: { T: 2.8, s: 0.95, cy: 49.8, alto: 0.46, gasto: 0.12, disco: { r: 46.5, irr: 0.013, fora: 2.0, gume: 1.8, labio: 0.45, racha: 1, dado: 45.6, corre: 0.008, onda: 0.03, perolas: { n: 66, r: 43.2, w: 0.92 } }, fita: 'louro', nuca: [-0.02, 0.46], anos: 38, sinais: [[-46, 47, 38.6], [147, 214, 38.6]], k: { w: 1.62, h: 1.35, alto: 1.0, fundo: 0.55, sulcos: 2 }, vezes: 1.4, s1: 0.09, gancho: 0.55 },
    };
    // the head of hair that is this person's own, all the life of it: where the whorl stands and which way it turns, how short it is cut behind, how thick its locks and how far
    // they sway, what they do over the brow (0 forward, 1 few and full, 2 parted, 3 cut even), how far down before the ear; of a woman the waves, the knot, what fell loose
    function cabeleira(quem) { const p = dados(quem + 'cabelo'); return { rx: 1 + 4 * p(), ry: 2.2 + 2.7 * p(), gira: p.u() < 0.5 ? 1 : -1, nuca: p.u(), grosso: 1 + 0.16 * p(), ginga: 1 + 0.3 * p(), testa: Math.floor(p.u() * 4), vai: p.u() < 0.4 ? 0 : p.u() < 0.6 ? 1 : -1, suica: 2.6 * p(), ondas: 4.6 + 1.2 * p(), funda: 1 + 0.35 * p(), no: p(), alto: p(), rolo: p.u() < 0.45, soltas: Math.floor(p.u() * 3), roda: p.u() < 0.5, modo: p.u(), colar: Math.floor(p.u() * 4 + 2) % 4, brinco: Math.floor(p.u() * 3) }; }
    // what this hand makes of what the 3D has a woman wear. Of a knot: 0 at the nape (theirs whose hair is rolled about the face: the roll runs into it), 1 a long roll along the nape, 2 high behind
    // the crown, 3 under the cloak drawn over the head, from forty on; of a plait: 4 over the shoulder, 5 wound about the head; 6 the hair loose, or in a tail
    const JEITO = (t, c) => (t.pent === 1 ? (c.roda ? 5 : 4) : t.pent ? 6 : c.rolo ? 0 : t.id >= 40 && c.modo < 0.3 ? 3 : c.modo < 0.5 ? 2 : c.modo < 0.75 ? 0 : 1);
    // the hair of a man, fan over fan: the nape, the temple, the brow; then the crown over the band's place, from the band up to the whorl
    // c: what is this person's own (cabeleira)
    function* cabeloHomem(b, t, F, q, d, c) {
      const v = t.tex === 3 ? 1.7 : t.tex === 2 ? 0.8 : 0, rec = t.calvo === 1 ? 7.5 : F.velho * 2, cr = F.cr, pe = t.calvo === 2 ? 0 : t.pent, rente = pe === 2 ? -0.62 - 0.16 * c.nuca : pe === 4 ? -0.2 : lerp(q.nuca[0], q.nuca[1], c.nuca) * (1 - 0.6 * F.moco) * (t.tex >= 2 ? 0.6 : 1), D = (x, y) => [x - cr * cl((45 - x) / 25, 0, 1) * (y < 60 ? 1 : 0.4) + t.testa * 1.1 * cl((x - 50) / 12, 0, 1) - rec * cl((x - 45) / 15, 0, 1) * (y < 40 ? 1 : 0.3), y > 52 && x < 44 ? 52 + (y - 52) * (1 - rente) : y], T = P => P.map(p => D(p[0], p[1])), K = Object.assign({}, q.k, { base: null, w: q.k.w * c.grosso * (1 - 0.1 * F.velho) }), calvo = t.calvo === 2;
      // (the crown, moved with its whorl; the line of the skull stays)
      const Tw = P => P.map(p => { const w = Math.exp(-(((p[0] - 31) / 13) ** 2) - ((p[1] - 21) / 9) ** 2) * sm(12, 19, p[1]) * sm(18.5, 25, p[0]); return D(p[0] + c.rx * w, p[1] + c.ry * w); });
      const R = calvo ? T([[47.5, 39], [50.6, 43.4], [50, 51.6], [47.4, 51.4], [46.6, 45], [43, 42], [39.6, 45.6], [38.8, 53.4], [37, 61], [33, 67], [26.6, 65.4], [21, 57.6], [18.2, 47.5], [18.4, 38.6], [21.4, 33.4], [29, 32.8], [38, 35]]) : T([[60.4, 20], [62.6, 25.4], [60.4, 30.6], [56, 33.6], [54, 39.4], [51, 44.4], [50, 52], [47.4, 51.6], [46.6, 45], [43, 41.6], [39.6, 45], [38.6, 53.4], [36.8, 61.4], [32.8, 67.4], [26.4, 66], [20.4, 58], [17.6 - v, 47.5], [17.6 - v, 35.4], [21.6 - v, 24], [30, 14.4 - v], [41.6, 10.4 - v], [52.6, 12.8 - v]]);
      const { m, dh } = yield* massa(b, R, { chao: 1.1, massa: 6.6, fim: 15, sobre: 0.6 }); K.base = m; const cor = cinta(t, F, rec), tx = t.tex, sw = ([0.05, 0.62, 1.1, 1.0][tx] * q.s1 + (tx === 0 ? 0.03 : 0)) * c.ginga, gz = [0.30, 0.72, 1.4, 1.8][tx] * q.gancho * c.ginga, nv = q.vezes * (tx >= 2 ? 1.12 : 1) / c.grosso, N = n => Math.max(2, Math.round(n * nv));
      if (!calvo) risco(b, cor, 4.8, (i, u) => { m[i] -= 1.0 * colina(u); }); // (the band presses the hair it is tied over)
      if (tx === 3) { // (a tight head: snail curls, row under row, the small ones about the face)
        const e = 5.0 * c.grosso / Math.sqrt(q.vezes), C = [], em = (x, y) => { const X = Math.round((x - b.x0) * b.k), Y = Math.round((y - b.y0) * b.k); return X < 0 || Y < 0 || X >= b.N || Y >= b.N ? -9 : dh[Y * b.N + X]; }; for (let j = 0; j < 17; j++) for (let i = 0; i < 14; i++) { const x = 12 + (i + (j & 1) * 0.5) * e + d() * 0.5, y = 8 + j * e * 0.84 + d() * 0.5, g = em(x, y); if (g > 0.9) C.push([x, y, g]); }
        C.sort((p, w) => p[1] - w[1] || p[0] - w[0]); for (const [x, y, g] of C) { caracol(b, x, y, e * (g < 3 ? 0.50 : 0.60) * (1 + d() * 0.08), x > 40 ? 1 : -1, d() * PI, Object.assign({}, K, { alto: 0.25, h: K.h * 0.92, corte: 0.7 }), d); yield; }
        if (pe === 3) yield* rabo(b, T, K, d); if (calvo) for (let i = 0; i < b.n; i++) dh[i] = Math.max(dh[i], b.dc[i]); return { m, dh, cor }; }
      const L = (ra, po, n, o, Q, Z) => leque(b, (Q || T)(ra), (Z || Q || T)(po), N(n), Object.assign({ k: K, s: sw, gancho: gz }, o), d), vai = tx < 2 ? c.vai : 0;
      // (the nape: three falls, the longest first, their ends turned)
      yield* L([[37, 53], [32, 56], [25, 54], [21, 48]], [[37.4, 63], [33.4, 69.4], [27, 69.4], [21.4, 62]], 6, { w: 1.02 });
      yield* L([[40, 45], [34, 49], [26, 48], [19.6, 43]], [[39.6, 56.4], [35, 61.6], [25.8, 60.8], [18.4, 54]], 7, {});
      yield* L([[41.6, 35.4], [34, 39], [27, 42], [20, 43.6]], [[41.6, 46], [36, 53], [25.6, 53.4], [17.4, 49]], 7, {});
      // (the temple and the lock before the ear)
      if (calvo) { yield* L([[48.6, 38.4], [46.4, 39]], [[50.6, 52], [48, 51]], 2, { w: 0.8, lado: 1, ordem: 1 }); yield* L([[46, 36.6], [40, 35], [34, 34.4]], [[45.4, 44], [40, 45.6], [36, 47]], 4, { w: 0.85 }); } else { yield* L([[52.6, 30], [48, 33.6], [44.6, 36.6]], [[51.8, 42.4 + c.suica * 0.4], [49.8, 51 + c.suica], [47.4, 49.6 + c.suica]], 3, { w: 0.78, lado: 1, ordem: 1 }); yield* L([[56, 26.6], [50, 30], [42, 33.6]], [[56, 34.4], [52, 41.6], [44, 43.4]], 5, { w: 0.92, lado: vai }); }
      if (!calvo) {
        // (over the brow)
        const lo = q.fita === 'louro'; if (rec < 6) { if (c.testa === 1) yield* L([[60, 24.4], [56.6, 26.4], [52.6, 28.4]], lo ? [[64.6, 27.6], [61.4, 32.4], [55.6, 35.6]] : [[65.8, 23.6], [63.8, 30], [57.6, 33.8]], 2.6, { w: 1.42, lado: 1, ordem: -1, tufo: 0, gancho: gz * 1.25 }); // (few and full)
          else if (c.testa === 2) yield* L([[60.4, 24], [57, 26], [52.6, 28]], lo ? [[65, 28.6], [60, 34], [54.4, 37.4]] : [[65.8, 24.8], [62.4, 32.2], [55.6, 36.2]], 4.4, { w: 0.98, ladoDe: s => (s < 0.4 ? 1 : -1), tufo: 0.2 }); // (parted: down on each side)
          else if (c.testa === 3) yield* L([[60.6, 23.6], [57, 25.6], [52.6, 28]], lo ? [[65.4, 29.4], [61.4, 34], [55.6, 36.6]] : [[66.6, 26.6], [63.6, 31.6], [57, 34.6]], 5, { w: 0.8, lado: 1, ordem: -1, tufo: 0, s: sw * 0.5, gancho: gz * 0.5 }); // (cut even)
          else yield* L([[60, 24.6], [57, 26], [52.6, 28]], lo ? [[64, 27], [61.6, 31], [56, 34]] : [[65.2, 22.6], [64.8, 27.6], [59, 31.4]], lo ? 3.4 : 3.6, { w: 1.06, lado: 1, ordem: -1, tufo: 0.1 }); } else yield* L([[60, 24.6], [56, 27]], [[63, 28.4], [58.4, 33.4]], 2, { w: 0.8, tufo: 0.1 });
        // (the crown: what goes back from the whorl; what ends under the band; what comes forward; the line of the skull; the whorl)
        yield* L([[41.6, 14.4], [34, 16], [28.4, 18.6], [26.2, 24.4]], [[26.8, 15], [20.4, 21.2], [17.5, 29.6], [17.1, 39.8]], 6, { w: 1.12, tufo: 0.1, lado: -1, ordem: 1 }, Tw, T); // (from the whorl along the skull's own line, wherever the whorl stands)
        yield* L([[52, 14.6], [43, 20.4], [34, 26], [21.4, 33]], [[60, 24], [49, 29.8], [36, 35.4], [19.4, 42.4]], 9, { lado: vai }, Tw);
        yield* L([[33.4, 15], [33.2, 19.4], [30, 22.4], [24.4, 22.2]], [[50, 14.6], [45, 24], [33.2, 32.8], [18.6, 33.8]], 8, { lado: vai }, Tw);
        yield* L([[49, 12.4], [40.6, 12], [32, 15.4]], [[61.6, 18.4], [53, 12.2], [43.6, 10.6]], 3, { w: 1.0, lado: 1, ordem: 1, tufo: 0 }); yield* L([[25.6, 20], [21, 26]], [[18, 31.6], [16.8, 39.4]], 2, { w: 1.0, lado: -1, ordem: -1, tufo: 0 });
        { const o = T([[28.4 + 0.5 * c.rx, 18.0 + 0.3 * c.ry]])[0]; for (const j of [4, 0, 3, 1, 2]) { const a = (c.gira > 0 ? -0.35 : 0.35) + j * 0.62 + d() * 0.16, l = 3.4 + 3.2 * d.u() + (j === 0 ? 1.6 : 0), P = []; for (let i = 0; i <= 10; i++) { const s = i / 10, e = a + s * 0.95 * c.gira, r = 0.6 + l * s; P.push(o[0] + Math.cos(e) * r, o[1] + Math.sin(e) * r * 0.94); } mecha(b, P, K.w * (0.66 + 0.16 * d.u()), K, d); } } yield;
      }
      if (pe === 3) yield* rabo(b, T, K, d);
      if (calvo) for (let i = 0; i < b.n; i++) dh[i] = Math.max(dh[i], b.dc[i]); return { m, dh, cor };
    }
    // the hair of a woman: long strands waved together, drawn from the brow over the ear to the knot at the nape; two that fell loose; the knot wound on itself
    function* cabeloMulher(b, t, F, q, d, c) {
      const cr = F.cr, D = (x, y) => [x - cr * cl((45 - x) / 25, 0, 1) * (y < 60 ? 1 : 0.4) + t.testa * 1.0 * cl((x - 50) / 12, 0, 1), y], T = P => P.map(p => D(p[0], p[1])), tx = t.tex, onda = [0.35, 1, 1.15, 1.2][tx] * c.funda;
      const pe = t.pent, je = JEITO(t, c), alto = je === 2, baixo = [[[30.6, 58], [25, 59.4], [19.8, 56]], [[32, 58], [27, 61.5], [21.4, 57.4]], [[35.6, 62], [35.4, 72], [35.6, 81.4], [30.4, 87.6], [22.6, 86.6], [18.4, 78.6], [17.6, 68], [17.6, 57.6]], [[30.6, 57], [25, 58], [19.4, 54.4]]][pe];
      const R = T([[61.2, 18], [62.6, 23.4], [60, 28.6], [56.6, 32.6], [53.4, 37.6], [50.8, 43], [47, 45.4], [42.6, 43.8], [39, 47.4], [35.6, 53]].concat(baixo, [[17.2, 47.5], [17.4, 35.4], [21.4, 24], [30.4, 13.8], [42.4, 9.8], [54, 11.8]]));
      const { m, dh } = yield* massa(b, R, { chao: 1.1, massa: 6.6, fim: 15, sobre: 0.6 }); const K = Object.assign({}, q.k, { base: m, alto: 0.55, corte: 0.7, inc: 0.12 }), cor = cinta(t, F, 0); risco(b, cor, 4.6, (i, u) => { m[i] -= 0.9 * colina(u); }); yield;
      const G0 = linha(T(alto ? [[62, 24.6], [58.8, 30.4], [54.6, 35.4], [49, 38.8], [42, 39.8], [34, 39.4], [26.4, 37], [20.6, 33.4]] : [[62, 24.6], [58.8, 30.4], [54.6, 35.6], [50, 40.6], [43.4, 42.4], [37, 46.4], [30, 52], [23.6, 54.6]]), false, 0.7), G1 = linha(T(alto ? [[61, 17.6], [54.4, 11.8], [43.2, 9.8], [32.8, 12.2], [25, 18], [20.2, 26]] : [[61, 17.6], [54.4, 11.8], [43.2, 9.8], [31.2, 13.4], [22.8, 21.8], [17.9, 32.8], [16.9, 43], [19.4, 52.4]]), false, 0.7), n = Math.round(9 * (q.vezes > 1 ? 1.35 : 1) / c.grosso), am = 0.95 * onda;
      for (const so of [1, 0]) for (let j = 0; j < n; j++) { const f = (j + (so ? 0 : 0.5)) / n, P = [], M = 44, fz = d() * 0.05; for (let i = 0; i <= M; i++) { const s = i / M, a = EM(G0, s), z = EM(G1, s), a1 = EM(G0, Math.min(1, s + 0.02)), z1 = EM(G1, Math.min(1, s + 0.02)); const e = f + 0.10 * Math.sin(f * PI) * (1 - s), x = lerp(a[0], z[0], e), y = lerp(a[1], z[1], e); let tx1 = lerp(a1[0], z1[0], e) - x, ty1 = lerp(a1[1], z1[1], e) - y; const l = Math.hypot(tx1, ty1) || 1; const o = am * Math.sin(2 * PI * (s * c.ondas + fz) + f * 0.8) * sm(0, 0.08, s) * sm(1, 0.85, s); P.push(x - ty1 / l * o, y + tx1 / l * o); }
        const esp = (q.vezes > 1 ? 1.75 : 2.35) * c.grosso; longa(b, P, esp * (so ? 1.2 : 1), so ? Object.assign({}, K, { h: K.h * 0.5, corte: 0.2 }) : K, d); yield; }
      // (to a high knot the hair of the temple and of the nape is drawn up)
      if (alto) { const N0 = linha(T([[51, 40.4], [44.6, 42.4], [38.4, 46.6], [33.8, 51.6], [27.6, 55.4], [21.6, 53.6], [18.4, 46.4]]), false, 0.7), n2 = Math.round(8 * (q.vezes > 1 ? 1.35 : 1) / c.grosso); for (const so of [1, 0]) for (let j = 0; j < n2; j++) { const f = (j + (so ? 0 : 0.5)) / n2, a = EM(N0, f), z = D(lerp(24.4, 17.4, f), lerp(33.2, 36.2, f)), P = [], dx = z[0] - a[0], dy = z[1] - a[1], l = Math.hypot(dx, dy); for (let i = 0; i <= 30; i++) { const s = i / 30, o = (2.4 - 1.2 * f) * Math.sin(s * PI) + 0.30 * onda * Math.sin(2 * PI * (s * l / 11 + f * 0.7)) * sm(0, 0.2, s) * sm(1, 0.75, s); P.push(a[0] + dx * s + dy / l * o, a[1] + dy * s - dx / l * o); } longa(b, P, (q.vezes > 1 ? 1.5 : 1.95) * c.grosso * (so ? 1.2 : 1), so ? Object.assign({}, K, { h: K.h * 0.5, corte: 0.2 }) : K, d); if (j % 2) yield; } yield; }
      // (of some, the hair about the face is rolled on itself, from the brow over the ear to the knot)
      if (c.rolo && je !== 5) { const H = b.H, rolo = T([[61.4, 23.8], [58, 29.2], [53.8, 34.2], [49.2, 38.9], [43, 40.8], [36.4, 44.8], [29.6, 50.2], [23.4, 53]]), nr = q.vezes > 1 ? 23 : 18, ha = q.k.h / 1.9;
        risco(b, rolo, [1.5, 2.5, 2.7, 2.6, 2.4, 2.1, 1.6], (i, u, s, k1) => { const f = s * nr + u * 0.6, e = f - Math.floor(f), g = Math.abs(2 * e - 1), z = m[i] + 0.5 + ha * (2.5 * cupula(u * 0.96) * (1 - 0.30 * g * g * g) - 0.16 * (1 + Math.cos(2 * PI * e * 3)) * cupula(u)); H[i] = lerp(H[i], z, k1); }, { m: 0.6, f2: (i, v, s, k1) => { H[i] -= 0.9 * (1 - v) * (1 - k1); } }); yield; }
      // (what the 3D has her wear at the nape: the knot is the coque's; a braid that comes from behind the ear over the shoulder; the hair loose; or tied in a tail)
      if (pe === 2) { const K2 = Object.assign({}, K, { alto: 0.7, nasce: 0.26 }), nl = Math.round(7 * (q.vezes > 1 ? 1.3 : 1) / c.grosso); for (const so of [1, 0]) for (let j = 0; j < nl; j++) { const f = (j + (so ? 0 : 0.5)) / nl, P = [], x0 = lerp(39.6, 18.8, f), y0 = lerp(46.4, 42, f) + 4 * Math.sin(f * PI), x1 = lerp(35.2, 18.4, f), y1 = 80.5 + 6 * Math.sin(f * PI * 0.9) + d() * 1.2; for (let i = 0; i <= 26; i++) { const s = i / 26; P.push(...D(lerp(x0, x1, s) + 1.25 * onda * Math.sin(2 * PI * (s * 2.6 + f * 0.25)) * sm(0, 0.15, s) - 1.6 * Math.sin(s * PI) * (0.5 - f), lerp(y0, y1, s))); } longa(b, P, (q.vezes > 1 ? 1.5 : 2.0) * c.grosso * (so ? 1.2 : 1), so ? Object.assign({}, K2, { h: K.h * 0.5, corte: 0.2 }) : K2, d); if (j % 2) yield; } }
      if (je === 5) { const P = T([[32, 52.8], [26.6, 54.2], [20.4, 50.8], [17.2, 41.8], [18, 31.4], [22.6, 22.2], [30, 16], [39.4, 13], [49, 13.6], [57, 17.4], [62.6, 23.2]]), W = [0.8, 2.0, 3.1, 3.4, 3.5, 3.5, 3.4, 3.3, 3.1, 2.7, 1.5]; tranca(b, P, W, m, 1.7, 23 / c.grosso); const w = rampa(W); risco(b, P, W, (i, u, s, c1) => { m[i] = lerp(m[i], m[i] + 1.4 + w(s) * 0.55 * cupula(u), c1); }); yield; } // (the band is tied over it)
      if (je === 4) { const base = Float32Array.from(b.H); tranca(b, T([[27.5, 53.6], [32.6, 58.6], [34.0, 65.6], [33.6, 73.6], [36.0, 81.4], [41.6, 89]]), [3.2, 3.3, 3.1, 2.8, 2.4, 1.9], base, 0.9, 11 / c.grosso); yield; laco(b, T([[36.4, 82.2], [37.6, 84.2]]), 2.7, base); yield; }
      if (pe === 3) yield* rabo(b, T, K, d);
      return { m, dh, cor, D, je };
    }
    // the roll: the hair turned up over itself from the temple, over the ear, to the back of the head, ever thicker, its strands lying across it
    function* rolo(b, r, q, d, c) {
      const H = b.H, P = [[55.6, 33.4], [50.4, 38.2], [44.4, 41.2], [38.4, 45.4], [33.6, 51], [28, 55.6], [21.6, 56], [16.8, 51.8], [15.4, 45.2]].map(p => r.D(p[0], p[1])), W = [0.9, 1.7, 2.2, 2.7, 3.3, 3.9, 4.2, 3.7, 2.2].map(w => w * (1 + 0.09 * c.no)), w = rampa(W), n = (q.vezes > 1 ? 30 : 25) / c.grosso, h = q.k.h / 1.9;
      risco(b, P, W, (i, u, s, k1) => { const f = Math.pow(s, 0.86) * n + u * (0.7 + 1.5 * s) + 0.35 * Math.sin(s * 11), e = f - Math.floor(f), g = Math.abs(2 * e - 1), o = w(s), z0 = 0.9 + o * 1.34 * cupula(u * 0.97), z = Math.max(z0, H[i] * 0.72 + z0 * 0.42) + h * (0.72 * (1 - g * g * g) - 0.17 * (1 + Math.cos(2 * PI * e * 3))) * cupula(u * 0.96); H[i] = lerp(H[i], z, k1); }, { m: 0.7, f2: (i, v, s, k1) => { if (H[i] > 0.7) H[i] = Math.max(0.7, H[i] - 0.9 * (1 - v) * (1 - k1)); } }); yield;
    }
    // the cloak drawn over the head: it lies on the crown, stands off where the knot is under it, and falls in long folds that all hang from the top; the bust's own cut cuts it
    function* veu(b, F, r, d, c) {
      const { H, n } = b, T = P => P.map(p => r.D(p[0], p[1]).concat(p[2] || [])), frente = [[53, 9.4], [47.6, 15.2], [42.6, 23.6], [39.2, 33], [37.4, 42], [36.6, 50], [36.8, 58], [35.8, 67], [33.6, 76], [32, 88]], P = T(frente.concat([[32, 98, 1], [8, 98, 1], [11.4, 84], [11.2, 74], [10, 64.6], [7.8, 55.6], [7.6, 46], [10.2, 34], [15.4, 22.6], [23.8, 13.4], [34.4, 7.8], [45, 6.6]]));
      const dv = yield* dentro(b, P, 16), dt = yield* dentro(b, [[-40, 20, 1], [-4, 46], [6.6, 61], [14.4, 70.8], [22, 77.6]].concat(F.corte.slice(2)), 4), S = Float32Array.from(H), Z = new Float32Array(n); yield; yield* macio(b, S, 1.6);
      for (let i = 0; i < n; i++) { if (dv[i] <= -2) continue; const e = cl((dv[i] + 0.6) / 14, 0, 1), w = cl((dv[i] + 0.9) / 2, 0, 1), z = 1.2 * Math.sqrt(1 - (1 - w) * (1 - w)) + 6.0 * e * (2 - e), s = S[i] + 0.9 * sm(-1, 2, dv[i]), g = cl(0.5 + (s - z) / 3, 0, 1); Z[i] = lerp(z, s, g) + 0.75 * g * (1 - g); if (i % 40000 === 39999) yield; } yield;
      // (the folds, all from the top of the head: narrow there and wide below, each rising slowly and falling short on the side of the face; some die on the way, some begin where the knot lifts the cloth)
      const A = linha(T([[45, 8], [34.8, 9.6], [24.8, 15], [17, 23.8], [12, 34.8], [9.7, 46], [10, 55.6], [12.6, 64.6], [14.6, 74], [15, 84]]), false, 0.7), B0 = linha(T([[50.8, 12], [46, 18], [41.8, 26], [38.6, 35], [36.6, 43.4], [35.6, 51], [35.6, 59], [34.4, 68], [32, 77], [30.4, 88]]), false, 0.7), nf = 9;
      for (let j = 0; j < nf; j++) { const f = (j + 0.45 + 0.25 * d()) / nf, s0 = j % 3 === 1 ? 0.30 + 0.10 * d.u() : 0.03 + 0.08 * d.u(), s1 = j % 4 === 2 ? 0.74 : 1, P = [], w0 = 0.52 + 0.10 * d.u(), h = 1.05 + 0.45 * d.u(), fz = d() * 0.9; for (let i = 0; i <= 26; i++) { const s = lerp(s0, s1, i / 26), a = EM(A, s), z = EM(B0, s), g = f + 0.05 * Math.sin(s * 5 + fz); P.push([lerp(a[0], z[0], g), lerp(a[1], z[1], g)]); }
        const larg = s => { const S1 = lerp(s0, s1, s), a = EM(A, S1), z = EM(B0, S1); return Math.max(0.35, w0 * 1.75 * Math.hypot(a[0] - z[0], a[1] - z[1]) / nf) * (0.45 + 0.55 * sm(0, 0.22, s)) * (1 - 0.6 * sm(0.8, 1, s) * (s1 < 1 ? 1 : 0)); }; risco(b, P, larg, (i, u, s, k1) => { Z[i] += h * sm(0, 0.28, s) * (s1 < 1 ? sm(1, 0.7, s) : 1) * Math.pow(sm(-1, 0.42, u), 1.4) * sm(1, 0.50, u) * k1; }); yield; }
      for (let i = 0; i < n; i++) { if (dv[i] <= -1.2) continue; const k1 = sm(-0.5, 0.45, dv[i]) * sm(-0.35, 0.45, dt[i]); if (k1 > 0) H[i] = lerp(H[i], Math.max(Z[i], 0.9), k1); else if (H[i] > 1.2 && dt[i] > 0) H[i] -= 0.8 * (1 + dv[i] / 1.2); if (i % 60000 === 59999) yield; } yield;
      // (the hem: the edge turned in, and the line of its thread)
      const B = T(frente); risco(b, B, 0.85, (i, u, s, k1) => { if (dt[i] > 0) H[i] += 0.62 * cupula(u) * k1 * sm(0, 0.5, dt[i]); }); yield; const n1 = linha(B, false, 1.2), B2 = []; for (let j = 2; j < n1.length - 2; j += 4) { const a = Math.atan2(n1[j + 3] - n1[j - 1], n1[j + 2] - n1[j - 2]); B2.push([n1[j] - Math.sin(a) * -2.3, n1[j + 1] + Math.cos(a) * -2.3]); }
      risco(b, B2, 0.4, (i, u, s, k1) => { if (dt[i] > 0 && dv[i] > 0.5) H[i] -= 0.45 * colina(u) * k1; }); yield;
    }
    // what she wears at the neck, of her own: 0 nothing; 1 a row of pearls; 2 a cord with small drops; 3 two rows of small ones. And at the ear: 0 two pearls, 1 a ring, 2 a drop
    function* joias(b, dc, c) {
      const { N, k } = b, no = s => [lerp(31.4, 57.6, s), 77.6 + 5.4 * Math.sin(s * PI) + s * 3.4], dentro1 = (x, y) => dc[Math.round((y - b.y0) * k) * N + Math.round((x - b.x0) * k)] > 0.3, H = b.H;
      if (c.colar === 1) for (let j = 0; j < 12; j++) { const [x, y] = no(j / 11); if (dentro1(x, y)) baga(b, x, y, 0.95, H, 0.1); }
      else if (c.colar === 2) { const P = []; for (let j = 0; j <= 16; j++) P.push(no(-0.04 + j / 16 * 1.08)); risco(b, P, 0.62, (i, u, s, k1) => { if (dc[i] < 0.2) return; const e = Math.abs((((s * 34 + u * 0.7) % 1) + 1) % 1 - 0.5) * 2; H[i] += (0.85 * cupula(u) - 0.30 * e * e) * k1; }); yield; for (let j = 1; j < 11; j++) { const [x, y] = no((j + 0.5) / 11.4); if (dentro1(x, y + 2.6)) gota(b, x, y + 0.5, 2.0 + 0.5 * Math.sin(j / 11 * PI), 0.64); } }
      else if (c.colar === 3) for (const e of [0, 1]) for (let j = 0; j < 17; j++) { const [x, y] = no((j + e * 0.5) / 16.5); if (dentro1(x, y - 1 + e * 2.3)) baga(b, x, y - 1 + e * 2.3, 0.66, H, 0.1); } yield;
    }
    // a small drop that hangs from (x, y)
    function gota(b, x, y, l, w) { const H = b.H; risco(b, [[x, y], [x + 0.08, y + l * 0.55], [x, y + l]], [w * 0.34, w * 0.75, w], (i, u, s, k1) => { H[i] = Math.max(H[i], H[i] + (0.35 + 0.75 * cupula(u)) * k1); }, { m: 0.4, f2: (i, v, s, k1) => { if (H[i] > 1) H[i] -= 0.35 * (1 - v) * (1 - k1); } }); }
    function brinco(b, c) {
      const H = b.H; if (c.brinco === 1) { const P = []; for (let j = 0; j <= 14; j++) { const a = -1.9 + j / 14 * 6.6; P.push([43.4 + Math.cos(a) * 1.75, 60.5 + Math.sin(a) * 2.1]); } risco(b, P, [0.36, 0.5, 0.62, 0.5, 0.36], (i, u, s, k1) => { H[i] = lerp(H[i], Math.max(H[i], 5.5 + 0.8 * cupula(u)), k1); }, { m: 0.35, f2: (i, v, s, k1) => { H[i] -= 0.35 * (1 - v) * (1 - k1); } }); }
      else if (c.brinco === 2) { baga(b, 43.5, 58.6, 0.95, null, 5.6); risco(b, [[43.5, 59.7], [43.4, 62.2], [43.4, 64.2]], [0.36, 0.72, 1.05], (i, u, s, k1) => { H[i] = lerp(H[i], Math.max(H[i], 5.3 + 1.2 * cupula(u)), k1); }, { m: 0.4, f2: (i, v, s, k1) => { H[i] -= 0.4 * (1 - v) * (1 - k1); } }); }
      else { baga(b, 43.5, 58.7, 1.0, null, 5.6); baga(b, 43.4, 61.2, 1.35, null, 5.4); }
    }
    // the hair drawn back and tied: a tail that swells below its ribbon and ends thin
    function* rabo(b, T, K, d) {
      const base = Float32Array.from(b.H), Q = linha(T([[20.6, 51.4], [14.4, 56.6], [12.6, 65], [14.4, 73.4], [12.6, 81.4]]), false, 0.5), K2 = Object.assign({}, K, { base, alto: 0.9 }), m2 = Q.length / 2;
      for (const [e, g] of [[-1.9, 1.25], [1.9, 1.3], [-0.9, 1.1], [1.0, 1.1], [0, 1]]) { const L = []; for (let j = 0; j < m2; j += 3) { const s = j / m2, k2 = Math.min(m2 - 1, j + 1), k0 = Math.max(0, k2 - 1), a = Math.atan2(Q[k2 * 2 + 1] - Q[k0 * 2 + 1], Q[k2 * 2] - Q[k0 * 2]), o = e * (0.35 + 0.95 * Math.sin(PI * Math.min(1, s * 1.05))) + 0.7 * Math.sin(s * 9 + e); L.push(Q[j * 2] - Math.sin(a) * o, Q[j * 2 + 1] + Math.cos(a) * o); } longa(b, L, 1.75 * g, K2, d); yield; }
      laco(b, T([[17.6, 53.8], [16.2, 55.3]]), 3.1, base); yield;
    }
    // the ribbon round a braid or a tail: two turns across it
    function laco(b, at, l, base) {
      const H = b.H, a = Math.atan2(at[1][1] - at[0][1], at[1][0] - at[0][0]); for (const e of [-0.6, 0.6]) { const x = at[0][0] + Math.cos(a) * e * 1.5, y = at[0][1] + Math.sin(a) * e * 1.5; risco(b, [[x - Math.sin(a) * l, y + Math.cos(a) * l], [x + Math.cos(a) * 0.5, y + Math.sin(a) * 0.5], [x + Math.sin(a) * l, y - Math.cos(a) * l]], [0.55, 0.8, 0.55], (i, u, s, c) => { H[i] = lerp(H[i], H[i] * 0.5 + base[i] * 0.5 + 1.9 + 0.7 * cupula(u), c); }, { m: 0.4, f2: (i, v, s, c) => { H[i] -= 0.4 * (1 - v) * (1 - c); } }); }
    }
    // a braid of three: two rows of pads that lean to the middle, each a lock with its own hairs, one row half a step behind the other. P its way, w half its width, n how many to a side
    function tranca(b, P, w, base, z, n) {
      const H = b.H, W = rampa(w); risco(b, P, w, (i, u, s, c) => { const v = Math.abs(u), lado = u < 0 ? 0 : 0.5, f = s * n + lado + 0.62 * v, e = f - Math.floor(f), p = 1 - (2 * e - 1) * (2 * e - 1), o = W(s); H[i] = lerp(H[i], base[i] + z + o * (0.52 * Math.sqrt(Math.max(0, 1 - v * v)) + 0.26 * Math.sqrt(Math.max(0, p))) - 0.13 * o * (0.5 + 0.5 * Math.cos(e * 6 * PI)) * p, c); }, { m: 0.55, f2: (i, v, s, c) => { if (H[i] > 0.4) H[i] = Math.max(0.3, H[i] - 0.65 * (1 - v) * (1 - c)); } });
    }
    // a long strand: of one width almost to its end
    // (nasce: over how much of its way it comes out of the hair it is laid on, where it has no end of its own there)
    function longa(b, L, w, o, d) { const W = s => w * (0.62 + 0.38 * sm(0, 0.12, s)) * (1 - 0.45 * sm(0.82, 1, s)), na = o.nasce || 0; const { H } = b, sl = o.sulcos, SU = []; for (let q = 1; q <= sl; q++) SU.push([-1 + 2 * q / (sl + 1) + d() * 0.1, 0.24 / (sl + 1) + 0.045, 0.7 + 0.45 * d.u()]); const px = 1.2 / (b.k * w), B = o.base;
      risco(b, L, W, (i, u, s, c) => { let g = 0; if (s < na) c *= sm(0, na, s); for (const [p, l0, f] of SU) { const l = Math.max(l0, px), e = (u - p) / l; if (e < 2 && e > -2) g += f * l0 / l * (1 - e * e * 0.25) * (1 - e * e * 0.25); } H[i] = lerp(H[i], B[i] + o.alto + o.h * 0.9 * Math.pow(1 - u * u, 0.5) * (1 - (o.inc || 0) * u) - o.fundo * g, c); }, { m: 0.5, f2: (i, v, s, c) => { if (H[i] > 0.6) H[i] = Math.max(0.6, H[i] - (o.corte || 0.5) * (1 - v) * (1 - c) * (s < na ? sm(0, na, s) : 1)); } }); } // (round a figure the field is not cut)
    // the knot at the nape: strands wound one inside the other, tied at the root
    function* coque(b, r, q, d, seu) {
      const { H, N } = b, cima = r.je === 2, c = cima ? r.D(16.2 + 0.4 * seu.no, 29.4 + 1.6 * seu.alto) : r.D(18.6 + 0.8 * seu.no, 56 + 2.6 * seu.alto), rx = (cima ? 6.7 : 7.6) * (1 + 0.13 * seu.no), ry = (cima ? 6.2 : 6.6) * (1 + 0.13 * seu.no), B = new Float32Array(b.n), E = Array.from({ length: 16 }, (_, j) => [c[0] + Math.cos(j / 8 * PI) * rx, c[1] + Math.sin(j / 8 * PI) * ry]), de = yield* dentro(b, E, 7); for (let i = 0; i < b.n; i++) { const e = cl((de[i] + 0.6) / 6.4, 0, 1), w1 = cl((de[i] + 0.9) / 1.8, 0, 1); B[i] = de[i] > -1.4 ? 1.0 * Math.sqrt(1 - (1 - w1) * (1 - w1)) + 4.0 * e * (2 - e) : 0.9; if (de[i] > 0) H[i] = Math.max(H[i] * 0.3 + B[i] * 0.7, B[i]); else if (de[i] > -0.9 && H[i] > 0.5) H[i] -= 0.5 * (1 + de[i] / 0.9); } yield;
      const K = Object.assign({}, q.k, { base: B, alto: 0.3, inc: 0.1, corte: 0.65 }), w = q.vezes > 1 ? 1.55 : 1.95; for (const [r0, r1, a0, vo] of [[0.93, 0.80, 2.5, 1.02], [0.80, 0.62, 5.6, 1.1], [0.60, 0.36, 1.6, 1.2], [0.36, 0.05, 4.2, 1.1]]) { const P = []; for (let i = 0; i <= 26; i++) { const s = i / 26, a = a0 - s * vo * 2 * PI, e = lerp(r0, r1, s) - 0.10; P.push(c[0] + Math.cos(a) * rx * e, c[1] + Math.sin(a) * ry * e); } longa(b, P, w, K, d); yield; }
      for (const s of [-1, 0, 1]) { const x = c[0] + rx * 0.86, y = c[1] - 1.6; risco(b, [[x + s * 1.15 - 0.6, y - 4.4], [x + s * 1.15 + 0.5, y], [x + s * 1.15 - 0.4, y + 4.6]], [0.5, 0.72, 0.5], (i, u, t1, c1) => { H[i] = lerp(H[i], 7.4 + 0.8 * cupula(u), c1); }, { m: 0.4, f2: (i, v, s1, c1) => { H[i] -= 0.5 * (1 - v) * (1 - c1); } }); } yield;
    }
    function* mechasSoltas(b, r, q, d, c) { const K = Object.assign({}, q.k, { base: Float32Array.from(b.H), alto: 0.5, h: q.k.h * 0.75, sulcos: 2 }); for (const P of [[[38.4, 51], [36.6, 55.6], [37.4, 60.4], [35.4, 65.2], [36.8, 69.6], [39.2, 71.4]], [[35.8, 53], [33.6, 58], [34.6, 63], [32.4, 68], [33.4, 72.6], [35.6, 74.8]]].slice(0, c.soltas)) { mecha(b, linha(P.map(p => r.D(p[0], p[1])), false, 0.5), 1.0, K, d); yield; } }
    // the beard: 1 the moustache, 2 a short one, 3 a full one: fan over fan from the edge of the jaw up to the cheek
    function* barba(b, t, F, q, d) {
      const L = F.L, dq = F.qx - 67.2, D = (x, y) => [x + dq * cl((x - 54) / 12, 0, 1), L(y)], T = P => P.map(p => D(p[0], p[1])), tx = t.tex, sw = [0.05, 0.11, 0.12, 0.1][tx], gz = [0.45, 0.75, 1.05, 1.5][tx];
      if (t.barba >= 2) {
        const c = t.barba === 3, R = T(c ? [[50.4, 48], [52.8, 55.4], [57, 61], [61, 64.4], [63.4, 67.2], [66.4, 67.6], [68.6, 70.6], [69.6, 76], [66.4, 81.6], [59.6, 83.4], [52.8, 80.6], [46.6, 75], [43.4, 67.6], [43.8, 59], [46.8, 52]] : [[50.2, 48], [52, 56.6], [55.8, 63], [60.8, 66.4], [64.4, 67.8], [67.8, 70.6], [68, 74.8], [64.2, 78.2], [57.6, 79.4], [50.6, 76], [45.2, 70], [43.8, 60], [46.8, 52]]);
        const { m } = yield* massa(b, R, { chao: 1.0, massa: c ? 4.6 : 3.8, fim: c ? 10 : 8, sobre: c ? 0.9 : 0.5 }); const K = Object.assign({}, q.k, { base: m, alto: c ? 1.15 : 0.5, h: q.k.h * (c ? 0.92 : 0.5), fundo: q.k.fundo * (c ? 1 : 0.5), w: q.k.w * (c ? 0.86 : 0.62), sulcos: c ? q.k.sulcos : 1 }), nv = q.vezes * (c ? 1 : 1.5), LQ = (ra, po, n, o) => leque(b, T(ra), T(po), Math.round(n * nv), Object.assign({ k: K, s: sw, gancho: gz * (c ? 1 : 0.6) }, o), d);
        if (c) {
          yield* LQ([[46, 68], [52, 74], [59, 76.6], [66, 74]], [[47.4, 77.4], [54, 83.4], [62.4, 84.6], [69.8, 79.4]], 7, { w: 1.06 }); yield* LQ([[45, 61], [50.6, 68], [58, 71.6], [66.6, 70.4]], [[45, 71.6], [51.4, 78.4], [60.4, 80.6], [70.4, 75.6]], 7, {});
          yield* LQ([[46.6, 55], [50.6, 61], [56.6, 65.6], [62, 68]], [[45.4, 64.6], [50.4, 71.4], [57.6, 74.8], [65.4, 74.6]], 7, { w: 0.92 }); yield* LQ([[49, 49.6], [51.8, 56], [56.4, 61.4]], [[46.8, 57.6], [50.4, 65], [57, 69]], 5, { w: 0.8 });
          mecha(b, linha([D(65.6, 67.4), D(66.4, 69.6), D(66, 72.4), D(67.6, 74.6)], false, 0.4), K.w * 0.85, K, d);
        } else for (const [ra, po, n] of [[[[45.6, 66], [51, 73], [59, 76], [66.6, 73.6]], [[47, 72.4], [53.4, 79.4], [60.4, 80.8], [67.8, 77.8]], 9], [[[45, 60], [49.6, 67.6], [57, 72], [66.8, 70]], [[45, 67.6], [50.6, 74.6], [58.6, 78], [68.4, 74]], 9], [[[46.4, 54], [50, 61.6], [56, 67.6], [65, 68.2]], [[45.6, 62], [49.8, 69.4], [56.6, 74], [66.4, 71.8]], 8], [[[49, 49.4], [51.4, 57], [56, 63.6], [62, 66.8]], [[47.4, 56], [50.6, 64], [55.4, 69.4], [62.4, 71.4]], 8]]) yield* LQ(ra, po, n, {});
      }
      if (t.barba) { const B2 = Float32Array.from(b.H), kk = q.k.h / 1.9; for (const [P, w, a] of [[[[68, L(58.6)], [66, L(59.4)], [63, L(61)], [60.2, L(64.8)], [59.6, L(69.4)]], 1.5, 1.2], [[[66.6, L(58)], [64, L(58.8)], [61, L(61)], [58.8, L(64.6)]], 1.15, 0.9], [[[68.7, L(58.2)], [68.2, L(59.8)], [66.6, L(61.2)]], 0.95, 0.8]]) mecha(b, linha(P, false, 0.4), w, { base: B2, alto: a * 0.7 * kk, h: 1.25 * kk, sulcos: 3, fundo: 0.5 * kk, corte: 0.6 }, d); } yield;
    }
    // the marks of each die: signs of no tongue, each a closed thing with a point in it or beside it — the lozenge, the eye, the cell, the house, the seed, the drop, the grain —, or beads
    // alone. At no turn of the coin can one be taken for a letter (an arch within an arch read as an «A», three waves as an «E»: L-2311d), nor for a sign of anybody's faith (a crescent
    // with a point in its mouth: L-2311k). A new one is looked at in eight turns before it is cut
    const SINAIS = {
      romano: ['M0 -2.6L2 0L0 2.6L-2 0ZM0 0V.1', 'M-2.5 0C-1.1 -2.5 1.1 -2.5 2.5 0C1.1 2.5 -1.1 2.5 -2.5 0ZM0 0V.1', 'M-2.4 0L-1.2 -2.1L1.2 -2.1L2.4 0L1.2 2.1L-1.2 2.1ZM0 0V.1', 'M0 -2.8L2.4 0L0 2.8L-2.4 0ZM0 -1L.8 0L0 1L-.8 0Z', 'M-1.9 2.3L-1.9 -.5L0 -2.6L1.9 -.5L1.9 2.3ZM0 .6V.7', 'M0 -2.7L1.3 -1.1L.8 2.6L-.8 2.6L-1.3 -1.1ZM-2.3 .9V1M2.3 .9V1', 'M0 -1.9L1.4 0L0 1.9L-1.4 0ZM-2.7 0V.1M2.7 0V.1'],
      grego: ['M-2.7 0C-1.2 -2 1.2 -2 2.7 0C1.2 2 -1.2 2 -2.7 0ZM0 0V.1', 'M0 -2.6C1.7 -1 1.7 1 0 2.6C-1.7 1 -1.7 -1 0 -2.6ZM-2.4 0V.1M2.4 0V.1', 'M-2.6 0C-2 -1.9 2 -1.9 2.6 0C2 1.9 -2 1.9 -2.6 0ZM-1 0V.1M1 0V.1', 'M0 2.8C.5 1 1.7 .2 1.7 -.9C1.7 -2 .9 -2.5 0 -2.5C-.9 -2.5 -1.7 -2 -1.7 -.9C-1.7 .2 -.5 1 0 2.8ZM-2 1.5V1.6M2 1.5V1.6', 'M0 -2.7C.8 -1.1 2 -.2 2 1C2 2.1 1.1 2.7 0 2.7C-1.1 2.7 -2 2.1 -2 1C-2 -.2 -.8 -1.1 0 -2.7ZM0 1V1.1', 'M0 2.4C-1.3 1.6 -2.7 .1 -2.5 -1.3C-1.4 -2.4 1.4 -2.4 2.5 -1.3C2.7 .1 1.3 1.6 0 2.4ZM-1 -.7V-.6M1 -.7V-.6'],
    }, PONTOS = ['M0 -1.7V-1.6M0 0V.1M0 1.7V1.8', 'M0 -1V-.9M0 1V1.1'];
    // the marks in the field: small closed things nobody can read, each cut by one punch — one breadth, its corners a little heavier, as a wedge leaves them. D: the marks as the die of the
    // house writes them (M L H V C Z). h: how high over the field they stand
    function sinal(b, D, x, y, a, e, w, h) {
      const { H } = b, V = D.match(/[MLHVCZ]|-?\d*\.?\d+/g), P = []; let i = 0, c = '', X = 0, Y = 0, L = null; const num = () => +V[i++];
      while (i < V.length) { if (/[A-Z]/.test(V[i])) c = V[i++]; if (c === 'M') { X = num(); Y = num(); L = [[X, Y]]; P.push(L); c = 'L'; } else if (c === 'L') { X = num(); Y = num(); L.push([X, Y, 1]); } else if (c === 'H') { X = num(); L.push([X, Y, 1]); } else if (c === 'V') { Y = num(); L.push([X, Y, 1]); } else if (c === 'C') { L.curva = 1; const q = [X, Y, num(), num(), num(), num(), num(), num()]; for (let j = 1; j <= 8; j++) { const t = j / 8, s = 1 - t; L.push([s * s * s * q[0] + 3 * s * s * t * q[2] + 3 * s * t * t * q[4] + t * t * t * q[6], s * s * s * q[1] + 3 * s * s * t * q[3] + 3 * s * t * t * q[5] + t * t * t * q[7]]); } X = q[6]; Y = q[7]; } else if (c === 'Z') { if (!L.curva) L.push([L[0][0], L[0][1], 1]); } else i++; }
      const co = Math.cos(a), si = Math.sin(a), g = p => [x + (p[0] * co - p[1] * si) * e, y + (p[0] * si + p[1] * co) * e, p[2]], z0 = H[cl(Math.floor((y - b.y0) * b.k), 0, b.N - 1) * b.N + cl(Math.floor((x - b.x0) * b.k), 0, b.N - 1)], corta = (Q, W) => risco(b, Q, W, (j, u, s, k1) => { H[j] = Math.max(H[j], lerp(H[j], z0 + h * Math.pow(1 - u * u, 0.55), k1)); });
      for (const l of P) { const Q = l.map(g); if (Q.length === 2) conta(b, Q[0][0], Q[0][1], w * 1.45, h / (w * 1.45)); else if (l.curva) corta(Q, w); else for (let j = 1; j < Q.length; j++) corta([Q[j - 1], Q[j]], [w * 1.25, w * 0.85, w * 1.25]); }
    }
    // The marks round the edge, one close to the other as they follow it, two or three and then a point that parts them; none in a crack nor over the figure (b), and somewhere along the way
    // two or three that the fingers have almost rubbed out. A: from which angle to which, and how far from the middle
    function* legenda(m, S, d, A, b) {
      const gasta = Math.floor(d.u() * A.length), onde = d.u(), E = 0.60, W = 0.40, fio = (m.rachas || []).map(([a, , , l]) => { const R = m.R(a), c = Math.cos(a), s = Math.sin(a); return [50 - m.ex + c * (R - l), 50 - m.ey + s * (R - l), 50 - m.ex + c * R, 50 - m.ey + s * R]; });
      const rente = (x, y) => fio.some(([p, q, X, Y]) => { const dx = X - p, dy = Y - q, t = cl(((x - p) * dx + (y - q) * dy) / (dx * dx + dy * dy), 0, 1); return Math.hypot(x - p - dx * t, y - q - dy * t) < 4.4; });
      for (let q = 0; q < A.length; q++) { const [de, ate, r] = A[q], L = (ate - de) * PI / 180 * r, F = []; let l = 0, n = 2 + Math.floor(d.u() * 2); while (l + 3.2 < L) { if (n-- > 0) { F.push([l + 1.6, S[Math.floor(d.u() * S.length) % S.length]]); l += 4.5; } else { F.push([l + 0.55, PONTOS[Math.floor(d.u() * 2) % 2]]); l += 2.6; n = 2 + Math.floor(d.u() * 2); } }
        const sobra = (L - l + 1.3) / 2, g0 = q === gasta ? Math.floor(onde * F.length) : -9; for (let j = 0; j < F.length; j++) { const a = de * PI / 180 + (F[j][0] + sobra) / r, R = r + d() * 0.22, x = 50 + Math.cos(a) * R, y = 50 + Math.sin(a) * R, g = d() * 0.16; let livre = !rente(x, y); if (b && livre) for (let e = 0; e < 24 && livre; e++) { const R = e < 12 ? 2.7 : 1.4, X = Math.round((x + Math.cos(e * PI / 6) * R - b.x0) * b.k), Y = Math.round((y + Math.sin(e * PI / 6) * R - b.y0) * b.k); if (X >= 0 && Y >= 0 && X < b.N && Y < b.N && b.H[Y * b.N + X] > 0.3) livre = false; }
          if (livre) sinal(m, F[j][1], x, y, a + PI / 2 + g, E * (1 + d() * 0.05), W, 0.74 * (j >= g0 && j < g0 + 3 ? 0.32 : 1 + d() * 0.15)); if (j & 1) yield; } yield; } }
    // the obverse: who governs
    function* rei(job) {
      const q = MAO[job.povo], N = job.N, d = dados(job.semente), t = Object.assign({}, cru, job.t), F = perfil(t, q.anos), c = cabeleira(job.quem || 0); const m = yield* disco(N, q.disco, d); m.x0 = -m.ex; m.y0 = -m.ey; const s = q.s, b = banca(N, 44.6 - (50 + m.ex) / s, q.cy - (50 + m.ey) / s, 100 / s); b.D = m.D; // (the die fell a little to the side: all it bears went with it)
            const dc = yield* rosto(b, t, F, q); b.dc = dc; let r; if (t.fem) { yield* joias(b, dc, c); yield* orelha(b, t, F, 6.6); r = yield* cabeloMulher(b, t, F, q, d, c); if (r.je < 3 || t.pent === 3) yield* mechasSoltas(b, r, q, d, c); } else { r = yield* cabeloHomem(b, t, F, q, d, c); if (t.barba) yield* barba(b, t, F, q, d); yield* orelha(b, t, F, 7.6); } const { m: base, cor, dh } = r;
      if (t.fem) { brinco(b, c); yield; } const v = r.je === 3; // (v: the ribbons are under the cloak)
      const nk = cor[cor.length - 1]; if (q.fita === 'faixa') { yield* faixa(b, cor, base, { dh }); if (!v) { tira(b, [[nk[0] + 0.4, nk[1] + 0.4], [nk[0] - 5, nk[1] + 5], [nk[0] - 5.4, nk[1] + 12], [nk[0] - 9, nk[1] + 19]], 1.75, 1.5, 0.4); tira(b, [[nk[0] + 0.8, nk[1] + 0.4], [nk[0] - 2.2, nk[1] + 8], [nk[0] - 0.4, nk[1] + 17], [nk[0] - 3.4, nk[1] + 27]], 1.75, 2.0, 1.9); } }
      else { yield* louro(b, cor, base, { n: 7, l: 11, w: 2.15, z: 1.2, h: 1.05 }, d); if (!v) { tira(b, [[nk[0] + 0.4, nk[1] + 0.4], [nk[0] - 4, nk[1] + 6], [nk[0] - 3.4, nk[1] + 13], [nk[0] - 6.8, nk[1] + 19]], 1.15, 1.4, 0.4); tira(b, [[nk[0] + 0.8, nk[1] + 0.4], [nk[0] - 1.2, nk[1] + 9], [nk[0] + 1, nk[1] + 17], [nk[0] - 1.6, nk[1] + 25]], 1.15, 1.9, 1.9); } }
      if (v) { yield* veu(b, F, r, d, c); } else { yield; for (const [e, w] of [[-0.9, 1.35], [0.9, 1.35]]) risco(b, [[nk[0] + 0.6, nk[1]], [nk[0] - 1.6 + e, nk[1] + e * 2.4], [nk[0] + 0.8 + e * 0.4, nk[1] + e * 2.9], [nk[0] + 0.8, nk[1]]], [0.7, w * 0.62, w * 0.6, 0.6], (i, u, s2, c) => { b.H[i] = lerp(b.H[i], Math.max(b.H[i], 5.4 + 1.0 * cupula(u)), c); }, { m: 0.5, f2: (i, v, s2, c) => { b.H[i] -= 0.6 * (1 - v) * (1 - c); } }); yield; if (r.je === 0 || r.je === 2) yield* coque(b, r, q, d, c); else if (r.je === 1) yield* rolo(b, r, q, d, c); } // (last: the ribbons fall behind it)
      yield* legenda(m, SINAIS[job.povo], d, q.sinais, { N, H: b.H, k: m.k, x0: m.x0, y0: m.y0 });
      // (a small figure never turns, and it is read at a glance: there the Roman too strikes deep. vulto: the head by itself, as high as it was sculpted, before either hand flattened it)
      const al = job.mini ? Math.max(0.72, q.alto) : q.alto; yield* assenta(m, b, s * al, q); m.baixo = 1 / al; m.vulto = b.H; m.x0 = m.y0 = 0; yield* marcas(m, d, 16); return m;
    }
    // the reverse
    function* verso(job) { const q = MAO[job.povo], d = dados(job.semente), m = yield* disco(job.N, q.disco, d), b = banca(job.N, -m.ex, -m.ey, 100); b.D = m.D; m.x0 = -m.ex; m.y0 = -m.ey; yield* FEITOS[job.feito](b, m, Object.assign({ povo: job.povo, job }, q), d, SINAIS[job.povo]); m.E.fill(0); m.e = 0; if (b.leg) yield* legenda(m, SINAIS[job.povo], d, b.leg, b); yield* assenta(m, b, q.alto * 0.92, q); m.baixo = 1 / q.alto; m.x0 = m.y0 = 0; yield* marcas(m, d, 14); return m; }
    const PECAS = { rei, verso, anel, barra, grao: grao1, manta, espira };
    // (fino: struck at twice the size and brought down four grains into one: it takes four times as long, and it is a finer hand)
    function* golpe(job) { const m = yield* PECAS[job.peca](job.fino ? Object.assign({}, job, { N: job.N * 2 }) : job); const q = yield* assa(m, { fino: job.fino, z: job.z || 1.25, mat: job.mat || 'prata', semente: palavra(String(job.semente)) % 997, dorso: m.corpo ? 8 : 0, atras: m.atras, redondo: m.redondo, camadas: m.camadas, T: job.povo && !m.corpo ? MAO[job.povo].T : 0, lixa: 0.13, rachas: m.rachas }); if (job.mini) q.vulto = m.vulto; else { q.leve = yield* metade(q); if (q.redondo && !q.longe) for (const f of [q, q.leve]) f.abas = yield* abas(f); } return q; }
    // ------------------------------ what leaves the workshop ------------------------------
    // a small figure: the strike lit at rest, for reduz to bring down to its size. alto: of a struck coin, where the head is (0 the field, 255 the head; the rim between) — by the head itself, never by
    // how high the metal stands: the Roman, half as deep, lost its nose in the field
    function* miuda(job) {
      const q = yield* golpe(job), N = q.N, px = new Uint32Array(N * N); acende(q, job.a || 0, job.b || 0, px, job.luz); if (q.corpo) return { N, px, alto: null };
      yield; const alto = new Uint8Array(N * N), V = q.vulto; for (let i = 0; i < alto.length; i++) alto[i] = q.H[i] === NADA ? 0 : 255 * Math.max(V ? sm(0.8, 2.3, V[i]) : 0, 0.72 * sm(44.8, 46.6, Math.hypot(i % N + 0.5 - N / 2, (i / N | 0) + 0.5 - N / 2) * 100 / N)); return { N, px, alto };
    }
    // n × n grains brought down to m × m: each place the mean of what falls in it, weighed by how much of it there is, and as light, not as numbers — a bright nick stays bright.
    // fundo: of the smallest, how much darker the field is under the figure (0 to 1), as an old coin is that many fingers polished: at a fingernail's size the head has to be seen at a glance
    function reduz(px, n, m, alto, fundo) {
      const out = new Uint8ClampedArray(m * m * 4), e = n / m, f = alto ? fundo || 0 : 0;
      for (let y = 0; y < m; y++) for (let x = 0; x < m; x++) {
        const y0 = y * e, y1 = Math.min(n, y0 + e) - 1e-6, x0 = x * e, x1 = Math.min(n, x0 + e) - 1e-6; let r = 0, g = 0, b = 0, a = 0, s = 0;
        for (let j = y0 | 0; j < y1; j++) { const h = Math.min(y1, j + 1) - Math.max(y0, j); for (let i = x0 | 0; i < x1; i++) { const w = h * (Math.min(x1, i + 1) - Math.max(x0, i)), c = px[j * n + i], al = (c >>> 24) * w; s += w; if (!al) continue; const k = f ? 1 + f * (0.62 * alto[j * n + i] / 255 - 0.5) : 1, R = (c & 255) * k, V = ((c >>> 8) & 255) * k, B = ((c >>> 16) & 255) * k; r += R * R * al; g += V * V * al; b += B * B * al; a += al; } }
        if (a > 0) { const o = (y * m + x) * 4; out[o] = Math.sqrt(r / a); out[o + 1] = Math.sqrt(g / a); out[o + 2] = Math.sqrt(b / a); out[o + 3] = a / s; }
      }
      return out;
    }
    // the strike as two textures of n × n, for a coin of the 3D. rel: which way each place looks (r to the right, g up, b out) and, in a, how high it stands; cor: its colour (sRGB, the folds
    // already a little dark) and, in a, how rough it is (what the fingers wore shines). The first row is the top of the coin; past its outline, the field goes on
    function texturas(q, n) {
      const N = q.N, e = N / n, alt = new Float32Array(n * n), rel = new Uint8Array(n * n * 4), cor = new Uint8Array(n * n * 4), srgb = t => (t = cl(t, 0, 1), 255 * (t <= 0.0031308 ? t * 12.92 : 1.055 * Math.pow(t, 1 / 2.4) - 0.055));
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
        let h = 0, r = 0, g = 0, b = 0, gl = 0, k = 0; const y1 = Math.max((y * e | 0) + 1, (y + 1) * e | 0), x1 = Math.max((x * e | 0) + 1, (x + 1) * e | 0);
        for (let j = y * e | 0; j < y1; j++) for (let i = x * e | 0; i < x1; i++) { const o = j * N + i; if (q.H[o] === NADA) continue; const c = q.P3[o], p = q.P1[o], oc = 0.4 + 0.6 * ((p >>> 14) & 511) / 511; h += q.H[o] / 256; r += (c & 2047) / 2047 * COR * oc; g += ((c >>> 11) & 2047) / 2047 * COR * oc; b += (c >>> 22) / 1023 * COR * oc; gl += (p >>> 23) / 511; k++; }
        const o = y * n + x, o4 = o * 4; alt[o] = k ? h / k : 0; k = k || 1; cor[o4] = srgb(r / k); cor[o4 + 1] = srgb(g / k); cor[o4 + 2] = srgb(b / k); cor[o4 + 3] = 255 * (0.52 - 0.34 * gl / k);
      }
      let a0 = Infinity, a1 = -Infinity; for (const h of alt) { if (h < a0) a0 = h; if (h > a1) a1 = h; } const un = n / 100, at = (x, y) => alt[cl(y, 0, n - 1) * n + cl(x, 0, n - 1)];
      for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
        const gx = (3 * (at(x + 1, y - 1) - at(x - 1, y - 1)) + 10 * (at(x + 1, y) - at(x - 1, y)) + 3 * (at(x + 1, y + 1) - at(x - 1, y + 1))) / 32 * un, gy = (3 * (at(x - 1, y + 1) - at(x - 1, y - 1)) + 10 * (at(x, y + 1) - at(x, y - 1)) + 3 * (at(x + 1, y + 1) - at(x + 1, y - 1))) / 32 * un, l = 1 / Math.sqrt(1 + gx * gx + gy * gy), o = (y * n + x) * 4;
        rel[o] = 127.5 - 127.5 * gx * l; rel[o + 1] = 127.5 + 127.5 * gy * l; rel[o + 2] = 127.5 + 127.5 * l; rel[o + 3] = 255 * (at(x, y) - a0) / Math.max(1e-6, a1 - a0);
      }
      return { n, rel, cor, alto: (a1 - a0) / 100 }; // (alto: how high the relief stands, in widths of the coin)
    }
    function* faz(job) { return yield* (job.mini ? miuda : golpe)(job); } // (the one job a hand of the mint knows)
    const leva = (v, L) => { L = L || new Set(); if (ArrayBuffer.isView(v)) L.add(v.buffer); else if (v && typeof v === 'object') for (const x of Object.values(v)) leva(x, L); return [...L]; }; // (what goes with it from the worker, given and not copied)
    return { faz, leva, golpe, reduz, texturas, acende, vira, margem, sobra, ACENO, assa, banca, linha, risco, dentro, macio, monte, PECAS, MAO, MAT, NM, LUZ, perfil, cru, dados, palavra };
  };

  // ------------------------------ what the world says ------------------------------
  // the front of a building, from its own form (G.Forma), as plain numbers for the workshop: metres from the middle of its foot, five planes from the back to the front
  const r2 = x => Math.round(x * 100) / 100;
  function fachada(F) {
    if (!F) return null; const L = F.L, X = u => r2(u - L / 2), T = F.els.filter(e => e.k === 'cavea' && e.arco && e.arco[1] - e.arco[0] > 1.5); if (T.length) return teatro(F, T); // (a ring of seats: seen a little from above, as the old dies showed it)
    for (const e of F.els) { if (e.k === 'tambor') return { w: r2(2 * e.r), h: r2(e.y1 + e.r * 1.04), els: [['A', 0, e.r, e.r, r2(e.y1), Math.round(e.arcos * 0.5), e.andares, 0]] };
      if (e.k === 'arcada') { let a = 0, b = 0; for (const p of e.pts) { a = Math.max(a, Math.abs(p[0] - L / 2)); b = Math.max(b, Math.abs(p[1] - L / 2)); } return { w: r2(2 * a), h: r2(e.y1 + b * 1.04), els: [['A', 0, r2(a), r2(b), r2(e.y1), Math.round(e.pts.length * 0.62), 4, 1]] }; } }
    return planos(F.els, X, r => r[3]);
  }
  // the seats of a theatre rising round their floor, and before them the stage, turned to us with its columns, as a die-cutter turns it
  function teatro(F, T) {
    const c = T[0].c, A = T.map(t => t.arco), a0 = Math.max(...A.map(a => a[0]).filter(a => a < 3.2)), a1 = Math.min(...A.map(a => a[1]).filter(a => a > 6.2)), M = new Map(); for (const t of T) for (const [r, h] of t.aneis) M.set(r2(r), r2(h)); const An = [...M].sort((p, q) => p[0] - q[0]), r0 = r2(Math.min(...T.map(t => t.fundo))), [R, H] = An[An.length - 1];
    const D = F.els.filter(e => (e.r && e.r.length === 4 ? e.r[1] : e.pts ? e.pts[0][1] : 0) > c[1] && !e.piso), W = D.filter(e => e.k === 'bloco'), col = D.find(e => e.k === 'colunata'), vira = !col || !W.length || col.pts[0][1] < W.reduce((s, e) => s + (e.r[1] + e.r[3]) / 2, 0) / W.length;
    const S = planos(D, u => r2(u - c[0]), vira ? r => -r[1] : r => r[3]), t = 0.72, up = 0.9, yc = r2((S ? S.h : 0) + 0.32 * r0 * t), els = S ? S.els : []; for (const e of els) e[1] = 1.4 + e[1] * 0.65;
    els.unshift(['T', 0, R, r0, yc, t, up, r2(a0), r2(a1), An, T.filter(q => q.escadas).map(q => [r2(q.fundo), r2(q.aneis[0][0]), q.escadas.a.map(r2)])]); return { w: r2(2 * R), h: r2(yc + R * t + H * up), els };
  }
  // what is square with the street, cut in planes: V, how near to us the front of a thing is
  function planos(els, X, V) {
    const E = [], add = (k, v, ...a) => E.push([k, v, ...a]), Vp = V([0, 1, 0, 1]);
    for (const e of els) {
      if (e.oculto || e.piso || e.fino) continue;
      if (e.k === 'bloco') { if (e.y1 - e.y0 > 0.1) add('r', V(e.r), X(e.r[0]), r2(e.y0), X(e.r[2]), r2(e.y1)); }
      else if (e.k === 'talude') add('q', e.r[3], [[X(e.r[0]), r2(e.y0)], [X(e.r1[0]), r2(e.y1)], [X(e.r1[2]), r2(e.y1)], [X(e.r[2]), r2(e.y0)]]);
      else if (e.k === 'piramide') add('q', e.c[1] + e.e, [[X(e.c[0] - e.e), r2(e.y0)], [X(e.c[0]), r2(e.y1)], [X(e.c[0] + e.e), r2(e.y0)]]);
      else if (e.k === 'escalonada') for (const [s, y0, y1] of e.niveis) add('r', e.c[1] + s, X(e.c[0] - s), r2(y0), X(e.c[0] + s), r2(y1));
      else if (e.k === 'escada') add('s', Math.max(e.a[1], e.b[1]), X(e.a[0] - e.w / 2), r2(Math.min(e.a[2], e.b[2])), X(e.a[0] + e.w / 2), r2(Math.max(e.a[2], e.b[2])));
      else if (e.k === 'colunata') { const m = new Map(); for (const p of e.pts) { const k = Math.round(p[0] * 5); if (!m.has(k) || m.get(k)[1] * Vp < p[1] * Vp) m.set(k, p); } for (const p of m.values()) add('c', p[1] * Vp + e.r, X(p[0]), r2(e.y0), r2(e.y1), e.r, 0, m.size); }
      else if (e.k === 'coluna' && e.r > 1.2 && e.y1 - e.y0 < 2 * e.r) add('b', e.c[1] + e.r, X(e.c[0]), r2(e.y0), r2(e.y1), e.r); // (the drum under a dome)
      else if (e.k === 'pano' && e.mat === 'tegula' && e.p.length === 4) { const y = e.p.map(p => p[2]), a = X(Math.min(...e.p.map(p => p[0]))), z = X(Math.max(...e.p.map(p => p[0]))), y0 = r2(Math.min(...y)), y1 = r2(Math.max(...y)); if (y1 > y0) add('t', Math.max(...e.p.map(p => p[1])), [[a, y0], [a, y1], [z, y1], [z, y0]]); }
      else if (e.k === 'coluna') { if (e.y1 - e.y0 > 1.4) add('c', e.c[1] + e.r, X(e.c[0]), r2(e.y0), r2(e.y1), e.r, e.r > 1.4 ? 1 : 0); }
      else if (e.k === 'telhado') { const o = e.ov || 0, a = X(e.r[0] - o), z = X(e.r[2] + o), m = (a + z) / 2, y0 = r2(e.y0), y1 = r2(e.y1); if (e.ao === 'v') add(e.quatro ? 't' : 'f', V(e.r) + o, [[a, y0], [m, y1], [z, y0]]); else { const c = e.quatro ? Math.min((z - a) / 2, (e.r[3] - e.r[1]) / 2 + o) : 0; add('t', V(e.r) + o, [[a, y0], [a + c, y1], [z - c, y1], [z, y0]]); } }
      else if (e.k === 'faixa') add('l', V(e.r) + 0.05, X(e.r[0]), r2(e.y0), X(e.r[2]), r2(e.y1));
      else if (e.k === 'porta') { if (e.na === 'frente') add('o', e.v + 0.06, X(e.u - e.w / 2), r2(e.y0), X(e.u + e.w / 2), r2(e.y1), 0, 1); }
      else if (e.k === 'janelas') { if (e.na === 'frente') { const n = e.n || 0, w = (e.ate - e.de) / (n ? 2 * n + 1 : 1); if (n) for (let j = 0; j < n; j++) add('o', e.em + 0.06, X(e.de + w * (2 * j + 1)), r2(e.y0), X(e.de + w * (2 * j + 2)), r2(e.y1), 0); else add('o', e.em + 0.06, X(e.de), r2(e.y0), X(e.ate), r2(e.y1), 0); } }
      else if (e.k === 'disco') { if (e.na === 'frente') add('d', e.v + 0.6, X(e.u), r2(e.y), e.r); }
      else if (e.k === 'bola') { if (e.mat !== 'turf') add('d', e.c[1] + e.r, X(e.c[0]), r2(e.c[2]), e.r); }
      else if (e.k === 'morro') add('m', e.c[1] + e.r, X(e.c[0]), r2(e.y0), r2(e.y1), e.r);
      else if (e.k === 'estatua') add('e', e.p[1] + 0.5, X(e.p[0]), r2(e.p[2]), r2(e.h), e.lanca ? 1 : 0);
    }
    if (!E.length) return null; E.sort((a, b) => a[1] - b[1]); let v0 = Infinity, v1 = -Infinity, w = 0, h = 0; for (const e of E) { if (e[0] !== 'd' && e[0] !== 'e') { v0 = Math.min(v0, e[1]); v1 = Math.max(v1, e[1]); } const P = e[0] === 'q' || e[0] === 'f' || e[0] === 't' ? e[2] : e[0] === 'c' ? [[e[2], e[4]]] : e[0] === 'm' || e[0] === 'b' ? [[Math.abs(e[2]) + e[5], e[4]]] : e[0] === 'd' ? [[e[2], e[3] + e[4]]] : e[0] === 'e' ? [[e[2], e[3] + e[4]]] : [[e[2], e[3]], [e[4], e[5]]]; for (const p of P) { w = Math.max(w, Math.abs(p[0]) * 2); h = Math.max(h, p[1]); } }
    for (const e of E) e[1] = Math.round(cl01((e[1] - v0) / Math.max(1, v1 - v0)) * 4); return { w: r2(w), h: r2(h), els: E };
  }
  const cl01 = x => (x < 0 ? 0 : x > 1 ? 1 : x);

  // whoever governs, as the workshop needs them: what the die of the small reads (G.Cunho.traco), and five more, which only the relief is large enough to show
  const MAIS = { macas: 'macas', fundo: 'olhosFundos', olho: 'olhoTam', asa: 'narizLargo', boca: 'bocaLarga' };
  const vivo = id => (id && G.S && G.S.villagers.get(id)) || null;
  function feicao(v) {
    const t = v && G.Cunho && G.Cunho.traco(v); if (!t) return null; const w = G.Feicao.of(v).w, X = G.Feicao.IDX, o = Object.assign({}, t);
    for (const k in MAIS) o[k] = Math.min(1.4, Math.max(-1.4, Math.round(w[X[MAIS[k]]] * 5) / 5)); o.pent = penteado(v, o); return o;
  }
  // How that head wears its hair: as the 3D has it, by its own table and the same dice (look3d.js: HAIRWAYS, hairWay, outfitOf — who governs stands high, whatever the birth). 0 the knot of a
  // woman, a man's short cut; 1 a braid; 2 long and loose; 3 tied in a tail; 4 cut even at the jaw
  const PENTE = { coque: 0, curto: 0, trancas: 1, longo: 2, rabo: 3, chanel: 4 };
  function penteado(v, t) {
    const f = G.Fac.ofV(v), W = f && G.Look3D && G.Look3D.HAIRWAYS && G.Look3D.HAIRWAYS[f.civ]; if (!W) return 0; const a = v.age || 30, ok = W[t.fem ? 'f' : 'm'].filter(([, c]) => (!c.a || (a >= c.a[0] && a <= c.a[1])) && (!c.wed || v.partner) && !c.work);
    const p = ok.map(([, c]) => (c.hi || c.wed ? 2 : 1)); let x = G.hash((v.id || 0) * 13 + 48 * 7919) * p.reduce((m, n) => m + n, 0); for (let i = 0; i < ok.length; i++) { x -= p[i]; if (x < 0) return PENTE[ok[i][0]] || 0; } return 0;
  }
  const povoDe = M => (M.fac && G.S && G.S.factions.get(M.fac)) || null;
  const reiDe = f => (f && G.Politics && G.Politics.ruler && G.S.villagers ? G.Politics.ruler(f) : null);

  // ---- the deed: what a people puts on the other face. Each thing it did or has weighs so much (a wonder, for ever; a battle won, a few years), and the heaviest is struck.
  // Only what the world holds is read — a town that was another's and is theirs, a battle with its winner, a reign with its first day, a building that stands —, never what is
  // told of murders, of coups, of the executed: no coin of these peoples shows a man brought down
  const GLORIA = { maravilha: () => 88, palacio_colossal: () => 80, temple: n => (n >= 8 ? 72 : n >= 6 ? 63 : n >= 4 ? 55 : 40), grande_palacio: n => (n >= 8 ? 70 : 60), teatro: n => (n >= 10 ? 67 : n >= 8 ? 64 : 58), biblioteca: n => (n >= 4 ? 62 : 42), banhos: n => (n >= 7 ? 61 : n >= 5 ? 54 : 37), palacio: n => (n >= 6 ? 57 : 52), monument: n => (n >= 4 ? 50 : 38) };
  const MAOS = { agricultor: 'arado', pastor: 'arado', fruticultor: 'arado', pescador: 'tridente', marinheiro: 'tridente', estivador: 'tridente', mineiro: 'picareta', ferreiro: 'picareta', oleiro: 'picareta', lenhador: 'machado', construtor: 'machado', carpinteiro: 'machado', cacador: 'arco', guerreiro: 'arco', coletor: 'arco' };
  const VIVE = { arado: ['o arado', 'o povo vive do campo'], tridente: ['a pesca', 'o povo vive da água'], picareta: ['a picareta e a lamparina', 'o povo vive da pedra'], machado: ['o machado', 'o povo vive da mata'], arco: ['o arco', 'o povo vive da caça'] };
  const GRAO = { trigo: 'trigo', cevada: 'cevada', arroz: 'arroz', milho: 'milho', sorgo: 'sorgo' };
  const artigo = nm => (/^(Termas|Salinas)/.test(nm) ? 'as ' : /^(Banhos|Salões)/.test(nm) ? 'os ' : G.gen && G.gen(nm) === 'a' ? 'a ' : 'o ');
  // (a small house of baths or of books is a wall with a door: the coin shows what is done in it, not the wall. ate: the widest that is still small)
  const GESTO = { banhos: { ate: 4, feito: 'agua' }, biblioteca: { ate: 3, feito: 'livros' } };
  // (was that town theirs before? By what the world still tells: the day they lost it, the war they made for it, or the one in which it fell to the others and they stood alone)
  function nossa(s, f) {
    const S = G.S, W = (S.wz && S.wz.wars) || [], so = w => (w.a || []).join() === String(f.id) || (w.b || []).join() === String(f.id), caiu = s.name + ' caiu: ';
    return ((S.stories && S.stories.facts) || []).some(q => q.k === 'conquista' && q.set === s.id && q.fa === f.id) || W.some(w => { const g = w.goals && w.goals[f.id]; return !!g && g.k === 'reconquista' && g.set === s.id; })
      || W.some(w => so(w) && w.side && w.side[f.id] && w.side[f.id].lostSets > 0 && (w.events || []).some(e => String(e.txt).startsWith(caiu) && !String(e.txt).startsWith(caiu + f.name)));
  }
  const LEMBRA = 20; // (years — a day of the world is a year of a life — a conquest is news)
  function feito(f) {
    const S = G.S, hoje = S.day, mem = G.Fama && G.Fama.memoriaPovo ? G.Fama.memoriaPovo(f) : []; let m = null; const poe = (g, o) => { if (!m || g > m.g) { o.g = g; m = o; } };
    // (a town taken: the newest. The one the people still tells of stays longer)
    let c = null; for (const s of S.settlements.values()) if (s.fac === f.id && s.conq > 0 && s.origFac && s.origFac !== f.id && (!c || s.conq > c.conq)) c = s;
    if (c) { const a = hoje - c.conq, conta = mem.some(r => r[0] === 'conquista' && String(r[5]).includes(c.name)); const g = Math.max(conta ? 66 : 0, 100 - 1.2 * a); if (conta || a <= LEMBRA) poe(g, nossa(c, f) ? { feito: 'volta', k: c.id + '.' + c.conq, t: c.name + ' de novo nossa', s: 'o que o povo fez' } : { feito: 'conquista', k: c.id + '.' + c.conq, t: 'a tomada de ' + c.name, s: 'o que o povo fez' }); }
    // (a battle won: a trophy of arms; one at sea, the prow)
    let b = null; for (const q of (S.wz && S.wz.battles) || []) if (q.winner === f.id && !q.open && (q.kind === 'batalha' || q.kind === 'naval') && (!b || q.d >= b.d)) b = q;
    if (b && hoje - b.d <= 14) poe(93 - 2.6 * (hoje - b.d), { feito: b.naval ? 'porto' : 'batalha', k: 'b' + b.id, t: String(b.name), s: 'a vitória do povo' });
    // (who came to govern of late; the first of a people begins with it, and that is no news)
    const R = f.rulers && f.rulers[f.rulers.length - 1], v = reiDe(f); if (R && v && R.id === v.id && R.how !== 'fundacao' && hoje - R.from <= 5) poe(87 - 5 * (hoje - R.from), { feito: 'reinado', k: 'r' + v.id, t: `o começo do ${{ reino: 1, imperio: 1, parlamento: 1, tirania: 1 }[f.gov] ? 'reinado' : 'governo'} de ${v.name}`, s: 'o que o povo espera' });
    // (the great building of the capital — its own work: what it found standing in a town it took is another's —; then the port, the grain of the barns)
    const cap = S.settlements.get(f.capital); let o = null, og = 0, porto = null, celeiro = null; const G_ = {};
    for (const q of S.buildings.values()) {
      if (!q.built || q.type === 'ruin') continue; const g = GLORIA[q.type]; if (g) { if (cap && q.set === cap.id && (q.style || f.civ) === f.civ) { const p = g(q.w); if (p > og && G.Forma && G.Forma.of(q.type, f.civ, q.w)) { og = p; o = q; } } continue; }
      if (q.type !== 'doca' && q.type !== 'celeiro' && q.type !== 'farm') continue; const s = S.settlements.get(q.set); if (!s || s.fac !== f.id) continue;
      if (q.type === 'doca') { if (!porto || s === cap) porto = s; } else if (q.type === 'celeiro') celeiro = s; else if (G.Estates && G.Estates.grainFor) { const h = G.Estates.grainFor(q), k = Object.keys(G.Estates.GRAIN).find(z => G.Estates.GRAIN[z] === h); if (k) G_[k] = (G_[k] || 0) + 1; }
    }
    if (o) { const nm = G.Village.nameOf(o.type, o), em = / d[aeo]s? /.test(nm); poe(og, { feito: 'obra', k: `${o.type}.${f.civ}.${o.w}`, obra: [o.type, f.civ, o.w], t: `${artigo(nm)}${nm}${em ? ', em ' : ' de '}${cap.name}`, s: 'o que o povo ergueu' }); }
    if (porto) poe(46, { feito: 'porto', k: 'p' + porto.id, t: 'o porto de ' + porto.name, s: 'o que o povo abriu ao mar' });
    const gr = Object.keys(G_).sort((x, y) => G_[y] - G_[x] || (x < y ? -1 : 1))[0]; if (celeiro && gr) poe(35, { feito: 'colheita', grao: gr, k: gr, t: 'a colheita de ' + GRAO[gr], s: 'o que o povo guarda' });
    if (m) return m;
    // (a people who has done nothing yet: the tool it lives by)
    const n = {}; let mx = 0, x = 'arado'; for (const q of S.villagers.values()) { const k = MAOS[q.role]; if (k && q.age >= 16 && G.Fac.idOfV(q) === f.id) { n[k] = (n[k] || 0) + 1; if (n[k] > mx) { mx = n[k]; x = k; } } }
    return { feito: 'ferramenta', x, k: x, t: VIVE[x][0], s: VIVE[x][1], g: 0 };
  }
  // (read again only after two seconds of the world's clock, or when who governs changes: a page is drawn again and again, and a people is many buildings)
  let lidos = new Map(); const LE = 2;
  CV.feito = function (x) {
    const f = typeof x === 'object' && x && x.stock ? x : G.S && G.S.factions.get(x && x.fac || x); if (!f) return { feito: 'ferramenta', x: 'arado', k: 'arado', t: VIVE.arado[0], s: VIVE.arado[1], g: 0 };
    let e = lidos.get(f.id); if (!e || e.S !== G.S || e.l !== f.leader || Math.abs(G.S.clock - e.c) > LE) { e = { S: G.S, l: f.leader, c: G.S.clock, m: feito(f) }; lidos.set(f.id, e); } return e.m;
  };
  CV.esquece = () => lidos.clear();

  // ---- the two faces: the jobs of the workshop (plain numbers), a key that says all each depends on, and the words the page puts under it (never on the metal)
  const LONGE = { k: 'longe', povo: 'grego', t: { fem: 0, id: 45, tex: 2, calvo: 0, barba: 0, testa: 0.2, arcada: 0.4, ponte: 0.4, nariz: 0.6, ponta: 0, labios: 0.2, queixo: 0.4, mandibula: 0.2, longo: 0, cranio: 0, orelha: 0, gordo: 0 } }; // (the king nobody in the north has ever seen)
  const cunha = civ => !!(G.Cunho && G.Cunho.COM_ROSTO[civ]);
  const jobRei = (povo, v, mat) => { const t = feicao(v) || Object.assign({}, G.Cunho && G.Cunho.BASE), k = `${povo}:${v && t ? v.id : 0}:${Object.values(t).join(',')}`; return { k, job: { peca: 'rei', povo, t, quem: v && t ? v.id : 0, semente: k, mat } }; };
  function jobVerso(povo, m, mat) {
    const j = { peca: 'verso', povo, feito: m.feito, mat }; if (m.grao) j.grao = m.grao; if (m.x) j.x = m.x; const g = m.obra && GESTO[m.obra[0]]; if (g && m.obra[2] <= g.ate) j.feito = g.feito; else if (m.obra) { j.fachada = fachada(G.Forma.of(m.obra[0], m.obra[1], m.obra[2])); if (!j.fachada) return jobVerso(povo, { feito: 'ferramenta', x: 'arado', k: 'arado' }, mat); if (m.obra[0] === 'temple') j.deus = 1; }
    const k = `${povo}/${j.feito}:${m.k}`; j.semente = k; return { k, job: j };
  }
  // (of the peoples who cut silver by the weight: a quarter of the coin of somebody they have met, or of nobody they know)
  function alheia(f) {
    const L = f && f.rel ? Object.keys(f.rel).map(Number).sort((a, b) => a - b) : []; for (const id of L) { if (!f.rel[id] || !f.rel[id].met) continue; const o = G.S.factions.get(id), v = o && o.alive !== false && cunha(o.civ) ? reiDe(o) : null; if (v && feicao(v)) return { f: o, v }; } return null;
  }
  // M: what G.Moeda.de or G.Moeda.grande answered. so: only the front (the small figures)
  function lados(M, so) {
    const c = M.civ, f = povoDe(M), gr = /^grande:/.test(M.chave), par = (k, a, b, A, B) => { const j = l => ({ k: `${k}:${l}`, job: Object.assign({ semente: k }, l ? b : a) }); return so ? [Object.assign(j(0), A)] : [Object.assign(j(0), A), Object.assign(j(1), B)]; };
    if (cunha(c)) {
      const mat = gr ? 'ouro' : undefined, v = reiDe(f) || vivo(M.rei), r = jobRei(c, v, mat), P = G.Politics; if (gr) r.k = 'ouro:' + r.k; r.rei = v ? v.id : 0; r.t = v ? (f && P.styled ? P.styled(f, v) : v.name) : 'O rosto da cidade'; r.s = v ? 'quem governa' : 'hoje ninguém governa'; if (so) return [r];
      const m = CV.feito(f), q = jobVerso(c, m, mat); if (gr) q.k = 'ouro:' + q.k; q.t = m.t; q.s = m.s; return [r, q];
    }
    const id = M.fac || 0;
    if (c === 'egipcio') return par('anel:' + id, { peca: 'anel', lado: 0 }, { peca: 'anel', lado: 1 }, { t: 'um deben de cobre', s: 'com as marcas da balança' }, { t: 'o selo de quem pesou', s: 'e o corte de quem duvidou' });
    if (c === 'nordico') {
      const a = alheia(f), r = a ? jobRei(a.f.civ, a.v) : { k: LONGE.k, job: { peca: 'rei', povo: LONGE.povo, t: LONGE.t, semente: LONGE.k } }, q = so ? null : a ? jobVerso(a.f.civ, CV.feito(a.f)) : { k: LONGE.k, job: { peca: 'verso', povo: LONGE.povo, feito: 'porto', semente: LONGE.k } };
      const L = par('barra:' + id, { peca: 'barra', lado: 0, moeda: r.job }, q && { peca: 'barra', lado: 1, moeda: q.job }, { t: 'prata cortada, paga pelo peso', s: `um quarto de moeda ${a ? 'd' + G.Fac.oa(a.f) + ' ' + a.f.name : 'de terras longe'}` }, { t: 'o outro lado da prata', s: 'marcada pelo punção de quem a fundiu' }); L[0].k += '|' + r.k; if (q) L[1].k += '|' + q.k; return L;
    }
    if (c === 'asteca') return gr ? par('manta:' + id, { peca: 'manta', lado: 0 }, { peca: 'manta', lado: 1 }, { t: 'uma manta de algodão', s: 'dobrada em cinco e atada' }, { t: 'o avesso da manta', s: 'a costura de quem a teceu' }) : par('grao:' + id, { peca: 'grao', lado: 0 }, { peca: 'grao', lado: 1 }, { t: 'um grão de cacau', s: 'conta-se um a um' }, { t: 'a casca aberta', s: 'há falsos, de barro: por isso se vira' });
    return par('espira:' + id, { peca: 'espira', lado: 0 }, { peca: 'espira', lado: 1 }, { t: 'um siclo de prata', s: 'com a conta escrita no barro' }, { t: 'o selo rolado no barro', s: 'de quem pesou a prata' });
  }
  const dinheiro = x => (x && x.desenha && x.chave ? x : G.Moeda.de(x));
  // x: whatever G.Moeda takes, or what it answered → { chave, civ, forma, lados: [{ k, job, t, s, rei }, the other] }: pure, and never without an answer
  CV.de = function (x) { const M = dinheiro(x), L = lados(M); return { chave: L[0].k + '#' + L[1].k, civ: M.civ, forma: M.forma, nome: M.nome, lados: L }; };

  // ============================== the mint ==============================
  // One strike at a time, by the hands of a worker made from the workshop's own words; where a page allows none, on the page itself in slices of FATIA milliseconds. The money that is
  // asked first is struck first; what is asked twice is struck once
  const N1 = 352, N0 = 256, FATIA = 4, MENOR = 25, MAIOR = 64; // (the grains across of the piece that turns, and of the one the small figures are brought down from; the px between which a figure is this relief)
  const GRANDES = 4, MIUDAS = 12, OCIO = 25, SONO = 4, PACIENCIA = 40, SURDO = 60; // (how many great faces and small figures the mint keeps besides those that lie on a page; the seconds after which an idle worker goes home, those a new one is waited for, those it has to say good day at all — on some pages it never comes, and then the page strikes by itself —, and those a strike may go on without a word)
  let ofi = null; const oficina = () => ofi || (ofi = OFICINA());
  const relogio = () => (typeof performance !== 'undefined' ? performance.now() : Date.now());
  let mao = null, viva = false, fala = '', semMao = typeof Worker === 'undefined' || typeof Blob === 'undefined' || typeof URL === 'undefined' || !URL.createObjectURL, em = null, conta = 0, sai = 0, vigia = 0, nasceu = 0, calou = 0;
  const FILA = [], MAUS = new Set(), CEDE = typeof requestAnimationFrame !== 'undefined' ? f => requestAnimationFrame(f) : f => setTimeout(f, 0);
  const falha = e => G.tryRun('cunho-vivo', () => { throw e instanceof Error ? e : new Error(String(e)); }); // (a strike that breaks is told as any module's error, and the old figure stays)
  const cala = () => { clearTimeout(vigia); if (fala) URL.revokeObjectURL(fala); fala = ''; }; // (its words are let go when it has said good day, never by the clock: on a busy machine it reads them late)
  // (at every two hundredth stroke it says that it is alive)
  function trabalhador() {
    if (mao || semMao) return mao;
    try {
      fala = URL.createObjectURL(new Blob([`const O=(${OFICINA})();postMessage({ola:1});onmessage=e=>{const{n,job}=e.data;try{const g=O.faz(job);let r,c=0;do{r=g.next();if(++c%200===0)postMessage({n,vive:1})}while(!r.done);postMessage({n,v:r.value},O.leva(r.value))}catch(x){postMessage({n,erro:String(x&&x.stack||x)})}}`], { type: 'text/javascript' }));
      const m = new Worker(fala); mao = m; viva = false; nasceu = relogio(); vigia = setTimeout(desiste, PACIENCIA * 1000);
      m.onmessage = e => { if (m !== mao) return; if (e.data.ola) { viva = true; cala(); if (em && em.espera) manda(); CV.anda(true); return; } if (em && em.fora && e.data.n === em.n) { if (e.data.vive) return escuta(); if (e.data.erro) falha(e.data.erro); pronto(e.data.v || null); } };
      m.onerror = e => { if (e.preventDefault) e.preventDefault(); if (m === mao) desiste(); };
    } catch (e) { semMao = true; mao = null; cala(); }
    return mao;
  }
  // (one that stops in the middle of a strike without a word — a phone short of memory ends it so, and tells nobody — is waited for SURDO seconds; then another takes the same strike up. A second one that
  // falls silent, and the page strikes by itself. A page that slept wakes with all its clocks late: they begin again)
  const escuta = () => { clearTimeout(em.surdo); em.ouvi = relogio(); em.surdo = setTimeout(cansa, SURDO * 1000); };
  function cansa() { if (!em || !em.fora) return; if (relogio() - em.ouvi > 1.5 * SURDO * 1000 || typeof document !== 'undefined' && document.hidden) return escuta(); if (calou++) return desiste(); mao.terminate(); mao = null; viva = false; const e = em; em = null; e.fora = false; FILA.unshift(e); anda(); }
  const manda = () => { clearTimeout(em.espera); em.espera = 0; em.fora = true; mao.postMessage({ n: em.n, job: em.job }); escuta(); };
  const desiste = () => { const m = mao; mao = null; viva = false; semMao = true; cala(); if (em) clearTimeout(em.surdo); if (m) m.terminate(); for (let i = FILA.length; i--;) if (FILA[i].job.fino) FILA.splice(i, 1); if (em && em.job.fino) { em = null; anda(); } else if (em && (em.espera || em.fora)) aosPoucos(); }; // (the page forbids it, or it never answers: the slices)
  // (on the page itself, FATIA milliseconds at each frame — and where a frame takes a quarter of a second, an eighth of it: four milliseconds would strike a coin in a minute)
  function aosPoucos() {
    const e = em, g = oficina().faz(e.job); clearTimeout(e.espera); e.espera = 0; e.fora = false; let antes = relogio();
    const passo = () => { if (e !== em) return; const t = relogio(), f = Math.max(FATIA, Math.min(40, (t - antes) * 0.12)); let r; antes = t; try { do r = g.next(); while (!r.done && relogio() - t < f); } catch (x) { falha(x); return pronto(null); } if (r.done) pronto(r.value); else CEDE(passo); }; CEDE(passo);
  }
  function anda() {
    clearTimeout(sai); if (em) return; for (let i = FILA.length; i--;) if (![...FILA[i].quem].some(x => x.quer(FILA[i].k))) FILA.splice(i, 1);
    if (!FILA.length) { if (mao) sai = setTimeout(() => { if (mao && !em) { mao.terminate(); mao = null; viva = false; cala(); } }, OCIO * 1000); return; }
    const e = em = FILA.shift(); e.n = ++conta; if (!trabalhador()) aosPoucos(); else if (viva) manda(); else e.espera = setTimeout(() => { if (e === em && e.espera) aosPoucos(); }, Math.max(0, nasceu + SONO * 1000 - relogio())); // (one that is still getting up is waited for a moment, and then the page strikes what is asked and leaves it the next)
  }
  function pronto(v) {
    const e = em; em = null; clearTimeout(e.surdo); if (v) { calou = 0; const l = e.job.fino ? e.k.slice(0, -1) : e.k; if (!e.job.mini && (!e.job.fino || COFRE.has(l))) guarda(COFRE, l, v, GRANDES); for (const x of e.quem) if (x.quer(e.k)) x.veio(v, e.k); } else MAUS.add(e.k); anda();
  }
  // (vez: 2 what is on the page now, 1 a small figure, 0.5 the finer hand, 0 what may be asked for soon. quem: whoever asks, as { quer(k): is it still waiting for it, veio(v, k): here it is }. What nobody
  // waits for any more — the drawer was shut, the page was turned — leaves the queue before its turn. A die that broke is not struck again in this world)
  function pede(k, job, vez, quem) {
    if (MAUS.has(k)) return; let q = em && em.k === k ? em : FILA.find(x => x.k === k); if (!q) FILA.push(q = { k, job, vez, quem: new Set() }); else q.vez = Math.max(q.vez, vez); q.quem.add(quem);
    FILA.sort((a, b) => b.vez - a.vez); anda();
  }
  // (a store that keeps the last n it was asked for)
  const guarda = (M, k, v, n) => { M.delete(k); M.set(k, v); while (M.size > n) M.delete(M.keys().next().value); return v; };
  let COFRE = new Map(), MINI = new Map();
  G.worldHooks.push(() => { lidos.clear(); COFRE.clear(); MINI.clear(); MAUS.clear(); FILA.length = 0; PREP.L = null; if (em) { clearTimeout(em.espera); clearTimeout(em.surdo); } em = null; }); // (another world: other rulers, other deeds. The strike in hand is let go)

  // the great faces of a money: [front, back], or null while one of them is still under the hammer (and then they are asked for)
  function par(L, vez, quem) {
    const F = L.map(l => { const q = COFRE.get(l.k); return q ? guarda(COFRE, l.k, q, GRANDES) : null; }); if (F[0] && F[1]) return F;
    L.forEach((l, i) => { if (!F[i]) pede(l.k, Object.assign({ N: N1 }, l.job), vez, quem); }); return null;
  }
  // and then each of the pair F once more, by the finer hand (the job's fino), which takes the place of the first when it is ready. It works some four times as long, and so only in a worker
  // that is up: never on the page
  function afina(L, F, vez, quem) { if (viva) L.forEach((l, i) => { if (!F[i].fino) pede(l.k + '+', Object.assign({ N: N1, fino: 1 }, l.job), vez, quem); }); }
  const meus = (L, k) => !!L && L.some(l => l.k === k || l.k + '+' === k);
  // (the money one lives by is struck large as well, before its page is opened — if there is a worker to do it, and nobody's frame pays. Of several asked, the last)
  const PREP = { L: null, quer: k => meus(PREP.L, k), veio(v) { const F = v && v.fino ? null : par(PREP.L, 0, PREP); if (F) afina(PREP.L, F, 0, PREP); } };
  CV.prepara = function (x) { if (typeof document === 'undefined' || semMao) return; PREP.L = CV.de(x).lados; PREP.veio(null); };
  const SEMPRE = { quer: () => true, veio() {} }; // (whoever waits by asking again)

  // ---- the small ones: what G.Moeda shows between 25 and 64 px. Null: not yet, and it is being struck
  const pequeno = px => px >= MENOR && px <= MAIOR && typeof document !== 'undefined';
  function pequena(M) {
    const k = M.chave + '@' + (M.fac || 0), t = relogio(); let n = MINI.get(k); if (n && t < n.ate) return n; const l = lados(M, true)[0], novo = !n || n.k !== l.k; if (novo) { const e = n; n = { k: l.k, ate: 0, v: e ? e.v : null, url: e ? e.url : new Map(), tela: e ? e.tela : new Map(), feito: '', quer: q => q === 'mini:' + n.k && MINI.get(k) === n, veio(v) { n.v = v; n.feito = n.k; n.url = new Map(); n.tela = new Map(); troca(M); } }; } // (the old one serves until the new is struck)
    n.ate = t + 9000; guarda(MINI, k, n, MIUDAS); if (n.feito !== n.k) pede('mini:' + n.k, Object.assign({ mini: 1, N: N0 }, l.job), 1, n); return n; // (asked again until it comes: two peoples whom nobody rules have one key, and each its own figure)
  }
  // (the smaller, the darker its field: at 46 px the metal as it is, at 26 a head one knows at a glance)
  const FUNDO = px => 0.8 * Math.max(0, Math.min(1, (46 - px) / 20));
  function tela(e, px, z) { const m = Math.round(px * (z || 2)); let c = e.tela.get(m); if (!c) { c = document.createElement('canvas'); c.width = c.height = m; c.getContext('2d').putImageData(new ImageData(oficina().reduz(e.v.px, e.v.N, m, e.v.alto, FUNDO(px)), m, m), 0, 0); e.tela.set(m, c); } return c; }
  CV.figura = function (M, px) { if (!pequeno(px)) return null; const e = pequena(M); if (!e.v) return null; let u = e.url.get(px); if (!u) e.url.set(px, u = tela(e, px).toDataURL()); return u; };
  CV.imagem = function (M, px) { if (!pequeno(px)) return null; const e = pequena(M); return e.v ? tela(e, px, 2.5) : null; }; // (the dice table lays its coins a fifth larger than it asks for them)
  // (struck: the figures of that money that are on the page take it, and so do the coins that lie and fly)
  function troca(M) {
    for (const i of document.querySelectorAll('img.mo-fig')) { if (i.dataset.k !== M.chave) continue; const u = CV.figura(M, +i.getAttribute('width')); if (u) i.src = u; }
    const B = G.BolsaUI; if (B && B.vestida === M.chave) B.veste(M);
  }

  // ---- for the 3D, one day: not wired. The coin of the treasury (moeda_disco, of the noble packs) with the face of that people's own king.
  // lado: 0 the front, 1 the back; n: the texture's width → { n, rel, cor, alto } (as OFICINA's texturas says), or null while it is being struck: ask again at another frame
  CV.texturas = function (x, lado, n) { const L = CV.de(x).lados, F = par(L, 0, SEMPRE); return F ? oficina().texturas(F[lado ? 1 : 0], n || 256) : null; };
  // (for the proofs: a strike from its job, at once; what the mint is doing)
  CV.forja = function (job, passo) { const g = oficina().faz(job); for (;;) { const t = passo ? relogio() : 0, r = g.next(); if (passo) passo(relogio() - t); if (r.done) return r.value; } };
  CV.casa = () => ({ fila: FILA.length + (em ? 1 : 0), mao: !!mao, grandes: COFRE.size, miudas: MINI.size, prontas: [...MINI.values()].filter(e => e.v).length, finas: [...COFRE.values()].filter(q => q.fino).length }); Object.assign(CV, { oficina, OFICINA, FUNDO, N1, FATIA, fachada, OBRAS: Object.keys(GLORIA) });

  // ============================== the coin in the hand ==============================
  // <moeda-viva>: a piece of the page that lives by itself. Put in the page by its own words (G.CunhoVivo.palco), it wakes; taken away, or out of sight, it stops, and nothing of it
  // runs. How it lies — its side, its angle — is of the place, not of the element: a page that is drawn again under the finger finds the coin as the finger holds it
  const PI = Math.PI, LARGA = 1.42, DEITA = [-0.11, 0.10], BALOICO = [0.085, 0.05], VOO = 0.5, ALTO = 0.42, QUEDA = 8 * ALTO / (VOO * VOO); // (the picture's width in widths of the coin — it is thrown up, and it has a shadow —; how it lies when nobody touches it, as one holds a coin to the window: turned and nodding, some eight degrees; how far it breathes about that; how long it is in the air when it is thrown, how high — a tenth of that in widths of itself —, and the weight that brings it back)
  const LUGAR = new Map(), VIVAS = new Set(), CHAVES = new Map(), VESTIDAS = 6, DESPIDA = 8; let raf = 0, olho = null, antes = 0, ritmo = 17, sabe = 0; // (how many pieces keep their faces at once, and the seconds one keeps them that is not seen; ritmo: the milliseconds the page takes from one picture to the next; sabe: how often one was turned over: after the second time no more telling)
  const quieto = () => !!(G.JogoFX && G.JogoFX.menos ? G.JogoFX.menos() : typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const esc = s => String(s === undefined || s === null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  G.worldHooks.push(() => { LUGAR.clear(); CHAVES.clear(); });

  // the piece and its words, for a page. x: whatever G.Moeda takes. o: { lugar: the place's name, quem: v => how the one who looks calls the one who governs ('' : by the title and the name),
  // classe: a class more }
  CV.palco = function (x, o) { let h = ''; G.tryRun('cunho-vivo', () => { h = palco(x, o || {}); }); return h || G.Moeda.fig(x, 52); }; // (should it break, the page keeps the drawing it always had)
  function palco(x, o) {
    const M = dinheiro(x), P = CV.de(M), v = o.quem && P.lados[0].rei ? vivo(P.lados[0].rei) : null, n = v && o.quem(v); guarda(CHAVES, P.chave, { P, M }, 64);
    const [a, b] = P.lados, ta = n || a.t, lado = (l, t) => `<span><b>${esc(G.cap ? G.cap(t) : t)}</b><small>${esc(l.s)}</small></span>`;
    return `<div class="cv-palco${o.classe ? ' ' + o.classe : ''}" data-forma="${P.forma}"><moeda-viva data-lugar="${esc(o.lugar || 'aqui')}" data-k="${esc(P.chave)}" role="button" tabindex="0" aria-label="${esc(`${G.cap ? G.cap(M.nome) : M.nome}: de um lado, ${ta} (${a.s}); do outro, ${b.t} (${b.s}). Toque para virar.`)}"></moeda-viva><div class="cv-diz" aria-hidden="true">${lado(a, ta)}${lado(b, b.t)}</div><em class="cv-dica" aria-hidden="true">toque para virar</em></div>`;
  }

  // (in the panel of a people, in the god's view: a drawer under the money's line — nothing of it is struck until it is opened —, with the money of the great value beside the common one)
  CV.gaveta = f => { let h = ''; G.tryRun('cunho-vivo', () => { h = gaveta(f); }); return h; };
  const gaveta = f => { const M = G.Moeda.de(f), g = G.Moeda.grande(f); return `<details class="rm-moeda"><summary>Ver ${M.g === 'f' ? 'a' : 'o'} ${esc(M.curto)} de perto</summary>${CV.palco(M, { lugar: 'reino' + f.id })}${g ? CV.palco(g, { lugar: 'grande' + f.id }) : ''}</details>`; };

  function nasce(lg) {
    const c = document.createElement('canvas'), e = { lg, c, x: c.getContext('2d'), k: '', pk: null, P: null, M: null, par: null, T: null, L: null, voa: false, fina: false, meia: 0, ma: 0, mb: 0, m0: 0, m1: 0, mt: 0, pa: 9, pb: 9, pz: 0, a: 0, va: 0, alvo: 0, b: 0, vb: 0, z: 0, vz: 0, f: 0, t: (G.hash ? G.hash(lg.length * 31 + 7) : 0) * 6, dedo: null, voo: 0, ha: 0, hb: 0, da: 0, db: 0, el: null, vista: false, fora: 0, foco: false, larga: false, mau: false, calma: 0, cutucou: false, sujo: true, feito: 0, ms: 0, mi: 99, saiu: -1e9, s: null, sx: null };
    // (what the mint asks of it: is it still waiting for that strike, and here it is. A finer one takes its place on the table in the finger's own hand)
    e.quer = k => VIVAS.has(e) && e.vista && meus(e.P && e.P.lados, k); e.veio = (v, k) => { if (!v.fino) { if (e.pk !== e.k) busca(e); return; } if (!e.par || e.pk !== e.k) return; const F = e.par.slice(); F[e.P.lados[0].k + '+' === k ? 0 : 1] = v; veste(e, F); acorda(); };
    c.style.width = c.style.height = LARGA * 100 + '%'; e.s = document.createElement('canvas'); e.s.width = e.s.height = 48; e.sx = e.s.getContext('2d'); LUGAR.set(lg, e); for (const [k, q] of LUGAR) if (LUGAR.size > 6 && k !== lg && !(q.el && q.el.isConnected)) LUGAR.delete(k); return e; // (the last six places are remembered, and all that are on the page. A page drawn again wakes the new pieces before it tells the old ones to go)
  }
  // (the two faces on the table: T their picture's memory, L — when it is first asked for — that of the light ones, half as many grains across; each once for its size)
  function tabua(V, F) {
    const N = F[0].N, W = N + 2 * oficina().margem(F[0], F[1]), sobra = oficina().sobra(F[0], F[1]), H = N + 2 * sobra; if (V && V.W === W && V.N === N && V.H === H) { V.F = F; return V; } const c = document.createElement('canvas'), out = new Uint32Array(W * H); c.width = W; c.height = H;
    return { F, N, W, H, sobra, c, x: c.getContext('2d'), out, img: new ImageData(new Uint8ClampedArray(out.buffer), W, H), x0: 0, x1: -1, orla: { L: new Float32Array(H), R: new Float32Array(H), M: new Uint8Array(H) } };
  }
  function veste(e, F) {
    if (!e.par) { const L = [...LUGAR.values()].filter(q => q.par && q !== e); if (L.length >= VESTIDAS) { const q = L.filter(q => q.fora).sort((a, b) => a.fora - b.fora)[0]; if (!q) return false; despe(q); } } // (two faces weigh nine megabytes: beyond so many at once, the one out of sight the longest gives its own back)
    e.par = F; e.sujo = true; e.T = tabua(e.T, F); if (e.L) e.L = tabua(e.L, F.map(q => q.leve)); return true;
  }
  const despe = e => { e.par = e.T = e.L = e.pk = null; e.meia = 0; e.fina = false; e.c.width = e.c.height = 1; }; // (how it lies, and which side up, it remembers)
  let arrumo = 0; function arruma() { clearTimeout(arrumo); let falta = false; for (const e of LUGAR.values()) if (e.fora && e.par) { if (relogio() - e.fora >= DESPIDA * 1000) despe(e); else falta = true; } if (falta) arrumo = setTimeout(arruma, DESPIDA * 1000 + 50); }
  const busca = e => { if (!e.P || e.mau) return false; const F = par(e.P.lados, 2, e); if (!F || !veste(e, F)) return false; e.pk = e.k; afina(e.P.lados, F, 0.5, e); const i = e.el && e.el.querySelector('.cv-espera'); if (i) { i.className = 'cv-vai'; e.c.classList.add('cv-vem'); setTimeout(() => i.remove(), 600); } acorda(); return true; };
  const espera = e => { if (!e.el || e.el.querySelector('.cv-espera')) return; const i = document.createElement('img'); i.className = 'cv-espera'; i.alt = ''; i.draggable = false; i.src = G.Moeda.src(e.M, 176); e.el.appendChild(i); }; // (not struck yet: the drawing it had, until it is)
  // (it comes into sight, or goes out of it — the drawer shut, the page scrolled —: only what is seen is struck, waited for and lit)
  function mostra(e, v) { if (v && e.vista && e.pk === e.k) return; e.vista = v; e.fora = v ? 0 : e.fora || relogio(); if (!v) return arruma(); e.sujo = true; if (e.pk !== e.k && !busca(e) && !e.par) espera(e); acorda(); }
  // (a piece that breaks is told once and lies there as the drawing it was; the others go on)
  const quebra = e => { VIVAS.delete(e); e.mau = true; if (e.par) despe(e); espera(e); };
  CV.anda = nova => { if (nova) for (const e of VIVAS) if (e.par && e.pk === e.k && e.vista) afina(e.P.lados, e.par, 0.5, e); acorda(); }; // (nova: a worker has just got up, later than the first strikes)
  const acorda = () => { if (!raf && VIVAS.size) { antes = 0; raf = requestAnimationFrame(quadro); } };

  const AGORA = { e: null, dt: 0, t: 0, anda: false, um() { AGORA.anda = passo(AGORA.e, AGORA.dt, AGORA.t); } }, erros = () => (G.modErr && G.modErr['cunho-vivo']) || 0;
  function quadro(t) {
    raf = 0; const dt = antes ? Math.min(0.1, (t - antes) / 1000) : 1 / 60; if (antes) ritmo += (Math.min(250, t - antes) - ritmo) * 0.2; antes = t; let anda = false;
    for (const e of VIVAS) { if (!e.vista || !e.par || !e.el.offsetParent) continue; const n = erros(); AGORA.e = e; AGORA.dt = dt; AGORA.t = t; AGORA.anda = false; G.tryRun('cunho-vivo', AGORA.um); if (erros() > n) quebra(e); else if (AGORA.anda) anda = true; }
    if (anda && !document.hidden) raf = requestAnimationFrame(quadro); // (nothing on the table moves, nothing is asked of the next frame)
  }
  // a spring toward the side it lies on, with what the finger gave it; thrown, it turns freely and falls on the side it was thrown for; under the finger, the finger
  function passo(e, dt, t) {
    const calmo = quieto(), a0 = e.a, b0 = e.b; let vivo_ = true;
    if (e.dedo) { e.calma = 0; const k = 1 - Math.exp(-dt * 30); e.a += (e.da - e.a) * k; e.b += (e.db - e.b) * k; e.va = e.va * 0.6 + (e.a - a0) / dt * 0.4; e.voo = e.vz = 0; e.z *= Math.exp(-dt * 14); if (e.z < 0.004) e.z = 0; }
    else {
      e.t += dt; e.calma += dt; const sa = calmo ? -0.20 : DEITA[0] + BALOICO[0] * Math.sin(e.t * 0.95) + e.ha, sb = calmo ? 0.07 : DEITA[1] + BALOICO[1] * Math.sin(e.t * 0.80 + 1.4) + e.hb, n = Math.max(1, Math.ceil(dt * 120)), h = dt / n;
      if (!calmo && !sabe && !e.cutucou && e.calma > 5) { e.cutucou = true; e.va -= 5; } // (nobody touched it for five seconds: once, it tips by itself, shows how thick it is, and lies down again)
      for (let i = 0; i < n; i++) { if (e.voo > 0) { e.voo -= h; if (e.voo <= 0) e.va *= 0.42; } else e.va += (44 * (e.alvo + sa - e.a) - 7.4 * e.va) * h; e.a += e.va * h; e.vb += (44 * (sb - e.b) - 9.5 * e.vb) * h; e.b += e.vb * h; if (e.z > 0 || e.vz > 0) { e.vz -= QUEDA * h; e.z += e.vz * h; if (e.z < 0) { e.z = 0; e.vz = e.vz < -1.4 ? -e.vz * 0.26 : 0; } } }
      if (calmo && Math.abs(e.va) < 0.004 && Math.abs(e.alvo + sa - e.a) < 0.002 && Math.abs(e.vb) < 0.004 && !e.z) vivo_ = false; // (whoever asked for less movement: it lies still, tilted, until it is touched)
    }
    // (how much of it a frame draws. All of it, where the machine does it in CHEIO milliseconds — or in more, where the page shows few pictures a second: it has the time, and each of them
    // stands long before the eye. While it moves, all of it as long as it takes no more than PRESSA, or two fifths of a frame. Where not, a whole one in two frames, the even rows and then
    // the odd ones as the piece was a frame ago, shown when both are there: two moments are never seen woven in one. And when it goes fast in a slow hand — the finger that takes it, the
    // tap that throws it —, the light face, a quarter of the grains, laid at twice its size)
    const corre = e.dedo || Math.abs(e.va) > 0.3 || e.z > 0 || Math.abs(e.vb) > 0.12, anda = Math.max(Math.abs(e.a - a0), Math.abs(e.b - b0)) / dt * ritmo / 500, folga = Math.max(CHEIO, (ritmo - 20) / 4, corre ? Math.min(PRESSA, 0.42 * ritmo) : 0); // (anda: how far it would go between two of those whole ones)
    e.voa = !!corre && e.mi > folga * (e.voa ? 0.85 : 1) && anda > (e.voa ? 0.018 : 0.030);
    if (!e.sujo && vivo_) {
      if (e.meia && !e.voa) { pinta(e, 1); return true; }
      if (!corre && t - e.feito < Math.max(31, Math.min(100, 5 * e.mi))) return true; // (it breathes thirty times a second, or less where the hand is slow; it follows the finger at every frame)
      if (e.fina && e.z === e.pz && Math.abs(e.a - e.pa) + Math.abs(e.b - e.pb) < 3e-4) return true; // (a finger that holds it still: it is as it was drawn)
    }
    const modo = e.sujo || !vivo_ ? INTEIRA : e.voa ? LEVE : e.mi <= folga ? INTEIRA : PAR; e.feito = t; e.sujo = false; pinta(e, modo); return vivo_;
  }
  const ORDEM = { campo: -1, sobra: 0, orla: null }, CHEIO = 3, PRESSA = 7, INTEIRA = -1, PAR = 0, IMPAR = 1, LEVE = 2;
  // modo: all of it; its even rows, which nobody sees yet; the odd ones of that same moment, and there it is; or the light face
  function pinta(e, modo) {
    const t0 = relogio(), O = oficina(), A = modo === IMPAR ? e.ma : e.a, B = modo === IMPAR ? e.mb : e.b, f = Math.cos(A) >= 0 ? 0 : 1; let a = A - Math.round(A / (2 * PI)) * 2 * PI; if (f) a = a > 0 ? a - PI : a + PI;
    const T = modo !== LEVE ? e.T : e.L || (e.L = tabua(null, e.par.map(q => q.leve))); ORDEM.campo = modo === LEVE ? INTEIRA : modo; ORDEM.orla = T.orla; ORDEM.sobra = T.sobra; const S = O.vira(T.F[f], T.F[1 - f], a, B, T.out, T.W, ORDEM), x0 = modo === IMPAR ? Math.min(S.x0, e.m0) : S.x0, x1 = modo === IMPAR ? Math.max(S.x1, e.m1) : S.x1; e.meia = 0;
    if (modo === PAR) { e.meia = 1; e.ma = A; e.mb = B; e.m0 = x0; e.m1 = x1; e.mt = relogio() - t0; e.ms = e.ms * 0.9 + e.mt * 0.1; return; } if (f !== e.f) { e.f = f; diz(e); }
    const u0 = Math.min(x0, T.x0), u1 = Math.max(x1, T.x1); if (u1 >= u0) T.x.putImageData(T.img, 0, 0, u0, 0, u1 - u0 + 1, T.H); T.x0 = x0; T.x1 = x1; // (what the last picture touched is laid again)
    e.fina = modo !== LEVE; e.pa = A; e.pb = B; e.pz = e.z; const Z = N1 / T.N, X0 = -T.W * Z / 2, Y0 = -T.H * Z / 2;
    // (the page's picture: as many dots as the screen has, up to two for each px of the page)
    const d = e.el.offsetWidth || 176, r = Math.min(2, typeof devicePixelRatio === 'number' && devicePixelRatio || 1), w = Math.round(d * LARGA * r); if (e.c.width !== w) { e.c.width = e.c.height = w; e.x.imageSmoothingQuality = 'high'; }
    const x = e.x, k = d * r / N1, m = w / 2, up = e.z * d * r * 0.10, g = k * (1 + e.z * 0.10); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, w, w);
    // the shadow on the cloth: the piece's own outline, drawn very small and then large — a blur that costs two pictures —; near when it lies, wide and pale when it is up in the air
    const s = e.sx, q = 40 / (T.W * Z); s.setTransform(1, 0, 0, 1, 0, 0); s.globalCompositeOperation = 'source-over'; s.clearRect(0, 0, 48, 48); s.setTransform(S.sx * q, S.sh * q, 0, S.sy * q, 24, 24); s.drawImage(T.c, X0, Y0 + S.dy * Z, T.W * Z, T.H * Z); s.setTransform(1, 0, 0, 1, 0, 0); s.globalCompositeOperation = 'source-in'; s.fillStyle = '#0a0503'; s.fillRect(0, 0, 48, 48);
    const l = 48 / q * k; for (const [c, dx, dy, al] of [[1.01, 0.010, 0.030, 0.55 * Math.max(0, 1 - 2.6 * e.z)], [1.07 + 0.25 * e.z, 0.030 + 0.10 * e.z, 0.075 + 0.17 * e.z, 0.42 / (1 + 1.6 * e.z)]]) { x.globalAlpha = al; x.drawImage(e.s, m + dx * d * r - l * c / 2, m + dy * d * r - l * c / 2, l * c, l * c); }
    x.globalAlpha = 1; x.setTransform(S.sx * g, S.sh * g, 0, S.sy * g, m, m - up); x.drawImage(T.c, X0, Y0 + S.dy * Z, T.W * Z, T.H * Z); x.setTransform(1, 0, 0, 1, 0, 0);
    const ms = relogio() - t0; e.ms = e.ms * 0.9 + ms * 0.1; if (modo !== LEVE) e.mi = Math.min(ms + (modo === IMPAR ? e.mt : 0), e.mi * 1.12); // (mi: what a whole one costs here, the least of late)
  }
  const diz = e => { const p = e.el && e.el.closest('.cv-palco'); if (p) { p.classList.toggle('cv-verso', !!e.f); p.classList.toggle('cv-sabe', sabe > 1); } };

  // ---- the hand
  // a tap turns it over: it is thrown a little, it rings as what it is, and it falls on the other side
  const SOA = { grao: 'grao', manta: 'pano' }, virou = e => { sabe++; diz(e); e.calma = 0; if (G.Audio && G.Audio.ui) G.Audio.ui('moeda-vira', { mat: SOA[e.P && e.P.lados[0].job.peca] || 'metal' }); };
  function vira(e, para) {
    const s = para || (Math.sin(e.a) >= 0 ? 1 : -1); e.alvo = (Math.round(e.alvo / PI) + s) * PI; if (quieto()) { e.a = e.alvo - 0.20; e.va = 0; } else { e.voo = VOO; e.va = (e.alvo + DEITA[0] + e.ha - e.a) / VOO; e.vb += 0.9; e.vz = QUEDA * VOO / 2; } e.sujo = true; virou(e); acorda();
  }
  function toque(e, el) {
    // (a hand that breaks is told, and lets the page go on)
    const liga = (alvo, nomes, f, o) => { const g = ev => G.tryRun('cunho-vivo', () => f(ev)); for (const n of nomes) alvo.addEventListener(n, g, o); return () => { for (const n of nomes) alvo.removeEventListener(n, g, o); }; }, SOLTA = { capture: true, passive: false };
    const D = () => (e.el || el).offsetWidth || 176, solta = ev => {
      const d = e.dedo; if (!d || ev.pointerId !== d.id) return; e.dedo = null; (e.el || el).classList.remove('cv-dedo'); for (const f of d.larga) f();
      if (ev.type === 'pointerup' && !d.foi && ev.timeStamp - d.t < 600) { vira(e, d.x > d.meio ? 1 : -1); return; }
      const era = e.alvo; e.alvo = Math.round((e.a + Math.max(-14, Math.min(14, e.va)) * 0.24) / PI) * PI; e.sujo = true; if (e.alvo !== era) virou(e); acorda(); // (let go: it goes on as it was going, and lies on the side it falls to; pushed far enough, or fast, that is the other)
    }, move = ev => {
      const d = e.dedo; if (!d || ev.pointerId !== d.id) return; const r = D() / 2, dx = ev.clientX - d.x, dy = ev.clientY - d.y; if (Math.hypot(dx, dy) > 6) d.foi = 1; e.da = d.a + dx / r * 1.2; e.db = Math.max(-oficina().ACENO, Math.min(oficina().ACENO, d.b + dy / r * 0.85)); if (ev.cancelable) ev.preventDefault(); acorda();
    };
    liga(el, ['pointerdown'], ev => {
      if (ev.button) return; ev.stopPropagation(); if (e.dedo) return; const r = el.getBoundingClientRect(); e.dedo = { id: ev.pointerId, x: ev.clientX, y: ev.clientY, a: e.a, b: e.b, t: ev.timeStamp, foi: 0, meio: r.left + r.width / 2, larga: null }; e.da = e.a; e.db = e.b; e.ha = e.hb = 0; e.cutucou = true; el.classList.add('cv-dedo');
      e.dedo.larga = [liga(window, ['pointermove'], move, SOLTA), liga(window, ['pointerup', 'pointercancel'], solta, SOLTA)]; acorda();
    });
    // (a mouse that only passes over it: it leans to it, and the light runs over the metal)
    liga(el, ['pointermove'], ev => { if (ev.pointerType !== 'mouse' || e.dedo || quieto()) return; const r = el.getBoundingClientRect(); e.ha = ((ev.clientX - r.left) / r.width * 2 - 1) * 0.34; e.hb = ((ev.clientY - r.top) / r.height * 2 - 1) * 0.26; e.calma = 0; acorda(); });
    liga(el, ['pointerleave'], () => { e.ha = e.hb = 0; });
    liga(el, ['click'], ev => ev.stopPropagation()); liga(el, ['dragstart'], ev => ev.preventDefault());
    liga(el, ['keydown'], ev => { const s = ev.key === 'ArrowLeft' ? -1 : ev.key === 'ArrowRight' ? 1 : 0; if (!s && ev.key !== 'Enter' && ev.key !== ' ') return; ev.preventDefault(); ev.stopPropagation(); vira(e, s); });
    // (a page that is written again takes the element away, and the keys with it: they are given back to the new one, if it comes within the same breath. The browser says that they are gone while the
    // element is still in the page, so it is no use to ask whether it is; and a window that is left for another keeps them)
    liga(el, ['focus'], () => { e.foco = true; e.larga = false; }); liga(el, ['blur'], () => { if (document.activeElement === el) return; e.larga = true; Promise.resolve().then(() => { if (e.larga) e.foco = e.larga = false; }); });
    liga(el, ['touchstart', 'mousedown'], ev => ev.stopPropagation(), { passive: true }); // (the finger on the coin is not the finger on the game)
  }

  // (the element of a place comes to the page. segue: the page was only written again, and this is the coin that lay there a moment ago: it goes on as it was — it does not swing in anew)
  const fechada = el => !el.offsetParent || !!(el.closest && el.closest('details:not([open])'));
  function entra(el) {
    const lg = el.dataset.lugar || 'aqui', q = CHAVES.get(el.dataset.k); if (!q) return; let e = LUGAR.get(lg); if (!e) e = nasce(lg); if (e.el && e.el !== el && e.el.isConnected) e = nasce(lg + '~' + LUGAR.size); // (the same place twice in a page: each its own)
    const segue = !!e.el && e.el !== el || relogio() - e.saiu < 900, via = segue && e.vista; e.el = el; el._cv = e; e.P = q.P; e.M = q.M; e.k = q.P.chave; e.c.className = ''; el.appendChild(e.c); VIVAS.add(e); toque(e, el); if (e.dedo) el.classList.add('cv-dedo'); diz(e); if (segue && e.foco && el.focus) el.focus({ preventScroll: true });
    if (!segue) { e.foco = false; e.calma = 0; if (!e.dedo && !quieto()) { e.a = e.alvo - 1.25; e.va = 1.2; e.b = 0.30; e.vb = 0; } } // (the page opens: it swings into its place, and the light runs over it once)
    // (whether it is seen, the page's eye says a moment later: a coin in a drawer that is shut is not struck. Where there is no such eye, or the place was seen until now, at once)
    const semOlho = typeof IntersectionObserver === 'undefined'; e.vista = false; if (via || semOlho && !fechada(el)) mostra(e, true); else e.fora = e.fora || relogio();
    if (!semOlho) { if (!olho) olho = new IntersectionObserver(L => { for (const i of L) { const z = i.target._cv; if (z && z.el === i.target) G.tryRun('cunho-vivo', () => mostra(z, i.isIntersecting)); } }); olho.observe(el); }
  }
  function sai_(el) { const e = el._cv; if (olho) olho.unobserve(el); if (!e || e.el !== el) return; e.el = null; e.saiu = relogio(); e.fora = e.fora || relogio(); VIVAS.delete(e); arruma(); }
  if (typeof customElements !== 'undefined' && !customElements.get('moeda-viva')) customElements.define('moeda-viva', class extends HTMLElement { connectedCallback() { G.tryRun('cunho-vivo', () => entra(this)); } disconnectedCallback() { G.tryRun('cunho-vivo', () => sai_(this)); } });
  if (typeof document !== 'undefined' && document.addEventListener) { document.addEventListener('visibilitychange', acorda); if (typeof IntersectionObserver === 'undefined') document.addEventListener('toggle', () => G.tryRun('cunho-vivo', () => { for (const e of VIVAS) mostra(e, !fechada(e.el)); }), true); }
  // (for the proofs and the photographs: how the coin of a place lies; put at an angle, it is drawn there at once)
  CV.visto = lg => { const e = LUGAR.get(lg); return e ? { a: e.a, b: e.b, z: e.z, f: e.f, pronta: !!e.par, fino: !!e.par && !!e.par[0].fino && !!e.par[1].fino, k: e.k, corre: !!raf, voa: e.voa, viva: VIVAS.has(e) && e.vista, ms: e.ms, dedo: !!e.dedo } : null; };
  CV.poe = function (lg, a, b, z, leve) { const e = LUGAR.get(lg); if (!e || !e.par || !e.el) return false; cancelAnimationFrame(raf); raf = 0; e.a = a; e.b = b || 0; e.z = z || 0; e.va = e.vb = e.vz = e.voo = 0; e.alvo = Math.round(a / PI) * PI; pinta(e, leve ? LEVE : INTEIRA); return true; };
  CV.lembra = k => CHAVES.has(k); CV.vira = (lg, s) => { const e = LUGAR.get(lg); if (e) vira(e, s); };
})(window.G);
