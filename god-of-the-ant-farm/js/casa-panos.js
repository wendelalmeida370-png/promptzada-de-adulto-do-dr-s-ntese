'use strict';
// ============================================================
//  CasaPanos: the cloth of each people at home — what hangs on
//  the wall of a house with means and what lies by its fire
//  (G.Atmos.within says who has one, W.pano; the cloth() of
//  dentro3d.js hangs and lays them). Six looms, not one: Rome's
//  plain wool with the marks at its corners, the Greek key, the
//  linen of the Nile with its row of lotus, the stepped fret of
//  Mexico, the long woven tale of the north, the zigzags of the
//  first cities. Woven at the page, like the banners (D.tece), as
//  a loom does it: rows of letters, one thread's step each, so
//  every edge of a drawing is a stair. Most of a cloth is undyed:
//  it never outshines the hearth nor the people's own piece
//  (D-1547). Its thread and how deep the dye goes are the ones the
//  people has (G.Origem.pano, by Movel3D.fio / tinto).
//  Only seen: it reads what the house has and writes nothing.
// ============================================================
(function (G) {
  const D = G.Dentro3D; if (!D || !D.tece) return;
  const P = D.PANOS = {}; const CIVS = P.CIVS = ['romano', 'grego', 'egipcio', 'asteca', 'nordico', 'classico'];

  // ------------------------------ the loom ------------------------------
  // (a drawing: rows of letters — T the dyed thread, F the second one, C the undyed laid over a dyed ground, '.' the ground —; laid in as few strips as it can be: a run of one letter, and down while
  // the rows under it say the same)
  const PARTE = { T: 'tinto', F: 'fio2', C: 'cru' };
  const tiras = P.tiras = L => { const H = L.length, W = L[0].length, ja = L.map(() => new Uint8Array(W)), out = []; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const c = L[j][i]; if (c === '.' || ja[j][i]) continue; let w = 1, h = 1; while (i + w < W && L[j][i + w] === c && !ja[j][i + w]) w++;
    for (let igual = true; igual && j + h < H; h += igual ? 1 : 0) for (let q = 0; q < w; q++) if (L[j + h][i + q] !== c || ja[j + h][i + q]) { igual = false; break; } for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) ja[j + y][i + x] = 1; out.push([c, i, j, w, h]); } return out; };
  const vezes = (L, n) => L.map(r => r.repeat(n)), enche = (L, W) => L.map(r => r.repeat(Math.ceil(W / r.length)).slice(0, W)), linha = (c, W, n) => Array.from({ length: n || 1 }, () => c.repeat(W)), lado = (...B) => B[0].map((r, j) => B.map(b => b[j]).join('')), vira = L => L.slice().reverse(), espelho = L => L.map(r => r.split('').reverse().join(''));
  // (a drawing on a cloth: C(u, v, out) its sheet; from (u0, v0), a letter du wide and dv high; the strips take the folds of the sheet under them)
  const borda = (m, C, L, u0, v0, du, dv, dobras) => { for (const [c, i, j, w, h] of tiras(L)) m.pano(PARTE[c], Math.max(1, Math.round(w * du * (dobras || 1))), Math.max(1, Math.round(h * dv * 6)), (u, v) => C(u0 + (i + w * u) * du, v0 + (j + h * v) * dv, 0.0024), 1); };

  // ------------------------------ what each people draws ------------------------------
  const CHAVE = ['TTTTTTT.', 'T.....T.', 'T.TTT.T.', 'T.T...T.', 'T.TTTTT.', 'T.......', 'TTTTTTTT'], // (one line that turns in and comes out again)
    RAIOS = ['..F..', '..F..', '.FFF.', '.FFF.', 'FFFFF'], DENTE = ['TT..', 'TT..'],
    LOTUS = ['T...T...T.....', 'TT..T..TT.....', 'TT.TTT.TT..T..', '.T.TTT.T..TTT.', '.TTTTTTT..TTT.', '..TTTTT...TTT.', '...FFF.....F..', '....F......F..', 'FFFFFFFFFFFFFF'],
    GREGA = ['.....TTTTTT.', '.....T....T.', '....TT..T.T.', '....TT..TTT.', '...TTT......', '..TTTT......', '.TTTTT......', 'TTTTTTTTTTTT'], CONTA = ['FFF..', 'F.F..', 'FFF..'],
    ZIGUE = ['T.....', 'TT...T', '.TT.TT', '..TTT.', 'F..T..', 'FF...F', '.FF.FF', '..FFF.'], CUNHA = ['...T...', '..TTT..', '.TTTTT.', 'TTTTTTT'], DENTES = ['F...', 'FF.F', 'FFFF'],
    CANTO = ['TTTTTTTTTTTT', 'TTTTTTTTTTTT', 'TT..........', 'TT.FF.......', 'TT.FF.......', 'TT..........', 'TT..........', 'TT..........', 'TT..........', 'TT..........', 'TTT.........', 'TTT.........'];
  // (the tale the north weaves: the ship that sails, the tree, the stag, whoever comes to the shore — of our own drawing, in steps)
  const NAVIO = ['..........F...........', '......TTTTTTTTT.......', '......T.T.T.T.T.......', '......T.T.T.T.T.......', '......T.T.T.T.T.......', '......TTTTTTTTT.......', 'F.........F.........F.', 'FF........F........FF.', '.F........F........F..', '.FFFFFFFFFFFFFFFFFFF..', '..FFFFFFFFFFFFFFFFF...', '...FFFFFFFFFFFFFFF....'],
    ARVORE = ['....T....', '..T.T.T..', '...TTT...', '.T..T..T.', '..T.T.T..', '...TTT...', 'T...T...T', '.TT.T.TT.', '...TTT...', '....T....', '....T....', '..TTTTT..'],
    CERVO = ['T.T..T......', '.TT.TT......', '..TTT.......', '.TTTT.......', '..TTTT.....T', '....TTTTTTTT', '....TTTTTTT.', '....TTTTTTT.', '....TT...TT.', '....T.....T.', '....T.....T.', '....T.....T.'],
    GENTE = ['..FF..', '..FF..', '...F..', '.FFFF.', 'F.FF.F', 'F.FF.F', '..FF..', '.FFFF.', '.FFFF.', 'FFFFFF', '.F..F.', '.F..F.'], VAO = n => linha('.', n, 12);

  // ------------------------------ the hangings: 1.00 m wide, 1.30 high, the rod at the top, the foot at 0 ------------------------------
  const ALTO = 1.30, FUNDO = -0.028; // (its back against the wall: the box of the old model, 6 cm deep)
  // (the sheet of a hanging from its rod: h how long, k the folds in it, a how deep; the loops of its head hold it, so the folds are born there and die at the foot; the bottom of a fold in its own shade)
  const folha = P.folha = (h, k, a, f, cai) => (u, v, sai) => [(u - 0.5) * 0.93 * (1 - 0.012 * Math.sin(Math.PI * v)), ALTO - 0.045 - h * v - (cai === undefined ? 0.006 : cai) * Math.sin(Math.PI * u) * (0.4 + v) + 0.004 * Math.cos(Math.PI * 2 * k * u + f) * (1 - v), FUNDO + 0.014 + a * ((1 + Math.cos(Math.PI * 2 * k * u + f + 0.5 * v)) * (1 - 0.35 * v) + 0.4 * Math.sin(Math.PI * 2 * k * 0.43 * u + 2.2 * v + f * 3) * (0.3 + v)) + (sai || 0), 0.86 + 0.14 * Math.cos(Math.PI * 2 * k * u + f + 0.5 * v) * (1 - 0.3 * v) - 0.10 * Math.exp(-v * 14)];
  const pende = (m, C, nu, nv, lacos) => { m.vara('madeira', [-0.5, ALTO - 0.014, FUNDO + 0.02], [0.5, ALTO - 0.014, FUNDO + 0.02], 0.0125, 8); for (const s of [-1, 1]) m.vara('madeira2', [s * 0.43, ALTO - 0.012, FUNDO], [s * 0.43, ALTO - 0.012, FUNDO + 0.044], v => 0.008 + 0.003 * v, 6); // (the rod on its two pegs)
    m.pano('cru', nu, nv, C, 1); for (let i = 0; i < lacos; i++) { const u = (i + 0.5) / lacos, a = C(u, 0.004); m.fita('cru', [[a[0], a[1], a[2] + 0.002], [a[0], ALTO - 0.02, FUNDO + 0.036], [a[0], ALTO - 0.001, FUNDO + 0.02]], 0.03); } };
  // (a fringe: the ends of the warp, tied by n; each its own length and lean, by its number)
  const franja = (m, parte, C, n, L, w, no) => { for (let i = 0; i < n; i++) { const a = C((i + 0.5) / n, 1), z = G.hash(i * 13 + 5), x = (z - 0.5) * 0.01; if (no) m.vara(parte, [a[0], a[1] + 0.006, a[2]], [a[0] + x, a[1] - L - z * 0.012, a[2]], v => w * (v < 0.4 ? 0.55 : 1), 4); else m.fita(parte, [a, [a[0] + x * 0.4, a[1] - L * 0.55, a[2] + 0.001], [a[0] + x, a[1] - L - z * 0.012, a[2]]], w); } };
  const alto = (du, h) => du * 0.93 / h; // (a letter as high as it is wide, on a sheet 0.93 wide and h long)
  const PAREDE = {
    // (Rome: plain wool, the angle marks at its four corners, one woven band at the foot over its row of teeth, a short fringe)
    romano: m => { const h = 1.13, C = folha(h, 5.5, 0.0045, 0.4); pende(m, C, 24, 6, 8); const du = 1 / 76, dv = alto(du, h), sup = 5 * dv, inf = 1 - 27 * dv;
      for (const [L, u, v] of [[CANTO, 5 * du, sup], [espelho(CANTO), 1 - 17 * du, sup], [vira(CANTO), 5 * du, inf], [vira(espelho(CANTO)), 1 - 17 * du, inf]]) borda(m, C, L, u, v, du, dv, 24); borda(m, C, [...linha('F', 76), ...linha('.', 76), ...vezes(DENTE, 19), ...linha('T', 76, 4), ...linha('.', 76), ...linha('F', 76)], 0, 1 - 11 * dv, du, dv, 24); franja(m, 'cru', C, 46, 0.035, 0.009); },
    // (Greece: a fine pale cloth, the key along its foot between two lines, a row of rays over it and one under its head, small crosses sown on the field)
    grego: m => { const h = 1.17, C = folha(h, 6.5, 0.004, 1.3); pende(m, C, 28, 6, 9); const N = 9, W = N * 8, du = 1 / W, dv = alto(du, h), R = L => enche(L, W); borda(m, C, [...R(RAIOS), ...linha('T', W), ...linha('.', W), ...vezes(CHAVE, N), ...linha('.', W), ...linha('T', W, 2)], 0, 1 - 18 * dv, du, dv, 28); borda(m, C, [...linha('T', W), ...R(vira(RAIOS))], 0, 2 * dv, du, dv, 28);
      const X = ['.F.', 'FFF', '.F.']; for (let j = 0; j < 4; j++) for (let i = 0; i < (j % 2 ? 4 : 5); i++) borda(m, C, X, (8 + i * 13.5 + (j % 2) * 6.75) * du, (19 + j * 12) * dv, du, dv, 1); franja(m, 'cru', C, 62, 0.018, 0.006); },
    // (Egypt: white linen in fine pleats, the blue lines down its two selvedges, the row of lotus, open and in bud, along the foot, the long knotted fringe)
    egipcio: m => { const h = 1.09, C = folha(h, 10, 0.0028, 0.2, 0.002); pende(m, C, 40, 5, 11); const N = 5, W = N * 14, du = 1 / W, dv = alto(du, h); borda(m, C, [...linha('T', W), ...linha('.', W), ...vezes(LOTUS, N), ...linha('.', W), ...linha('T', W, 2), ...linha('.', W), ...linha('F', W)], 0, 1 - 16 * dv, du, dv, 40); for (const s of [0, 1]) for (const [a, n, c] of [[1, 1, 'T'], [3, 2, 'T'], [6, 1, 'F']]) borda(m, C, linha(c, n, Math.floor(1 / dv) - 17), s ? 1 - (a + n) * du : a * du, 0, du, dv, 1); franja(m, 'cru', C, 30, 0.075, 0.0036, 1); },
    // (Mexico: heavy cotton, the stepped fret along the foot under a row of jade rings, a narrow stair at its head, tufts of down for a fringe)
    asteca: m => { const h = 1.14, C = folha(h, 4.5, 0.005, 2.1); pende(m, C, 22, 6, 7); const N = 6, W = N * 12, du = 1 / W, dv = alto(du, h), R = L => enche(L, W); borda(m, C, [...linha('F', W), ...linha('.', W), ...R(CONTA), ...linha('.', W), ...linha('F', W), ...linha('.', W), ...vezes(GREGA, N), ...linha('.', W), ...linha('F', W)], 0, 1 - 19 * dv, du, dv, 22); borda(m, C, [...linha('F', W), ...linha('.', W), ...linha('T', W), ...R(vira(DENTES)).map(r => r.replace(/F/g, 'T'))], 0, 2 * dv, du, dv, 22);
      for (let i = 0; i < 15; i++) { const a = C((i + 0.5) / 15, 1), z = G.hash(i * 7 + 2); m.vara('pluma', [a[0], a[1] + 0.004, a[2] + 0.002], [a[0] + (z - 0.5) * 0.008, a[1] - 0.036, a[2] + 0.002], v => 0.011 * Math.sin(Math.PI * (0.1 + 0.86 * v)) + 0.0015, 6); } },
    // (the north: no curtain but a long band of heavy wool, the tale woven across it between two rows of teeth: the ship, the tree, the stag, who waits on the shore)
    nordico: m => { const h = 0.62, C = folha(h, 2.5, 0.0055, 0.9); pende(m, C, 22, 5, 9); const CENA = lado(VAO(1), NAVIO, VAO(1), GENTE, VAO(2), ARVORE, VAO(1), CERVO, VAO(1), ARVORE.map(r => r.replace(/T/g, 'F')), VAO(1), espelho(NAVIO.map(r => r.slice(0, 11))), VAO(0)), W = CENA[0].length, du = 1 / W, dv = alto(du, h), R = L => enche(L, W);
      const topo = Math.round((1 / dv - 26) / 2); borda(m, C, [...linha('T', W, 2), ...R(vira(DENTES)), ...linha('.', W, 2), ...CENA, ...linha('.', W, 2), ...R(DENTES), ...linha('T', W, 2)], 0, topo * dv, du, dv, 22); for (const v of [1.5 * dv, 1 - 2.5 * dv]) borda(m, C, linha('F', W), 0, v, du, dv, 22); franja(m, 'cru', C, 34, 0.062, 0.0046, 1); },
    // (the first cities: coarse wool, three bands as the painted cones of a wall — the zigzag, the wedges, the zigzag —, and tassels)
    classico: m => { const h = 1.10, C = folha(h, 4, 0.0055, 1.7); pende(m, C, 20, 6, 7); const W = 84, du = 1 / W, dv = alto(du, h), Z = [...linha('F', W), ...linha('.', W), ...vezes(ZIGUE, 14), ...linha('.', W), ...linha('F', W)], K = [...linha('F', W), ...vezes(CUNHA, 12), ...linha('F', W)]; borda(m, C, Z, 0, 1 - 15 * dv, du, dv, 20); borda(m, C, K, 0, 1 - 28 * dv, du, dv, 20); borda(m, C, K, 0, 4 * dv, du, dv, 20);
      for (let i = 0; i < 17; i++) { const a = C((i + 0.5) / 17, 1), z = G.hash(i * 9 + 4); m.vara('cru', [a[0], a[1] + 0.006, a[2] + 0.001], [a[0] + (z - 0.5) * 0.01, a[1] - 0.075, a[2] + 0.001], v => 0.004 + (v > 0.4 ? 0.0065 * v : 0), 5); } },
  };

  // ------------------------------ the rugs: 1.60 m by 1.00, their long side along x, a hand's thickness of wool ------------------------------
  const RW = 1.52, RD = 1.0, RH = 0.0095;
  // (laid by hand on a beaten floor: never dead flat, its sides never dead straight)
  const chao = f => (u, v, sai) => { const x = (u - 0.5) * RW, z = (v - 0.5) * RD; return [x + 0.006 * Math.sin(5.1 * v + f) * (2 * u - 1), RH - 0.0018 + 0.0022 * Math.sin(9.3 * x + 4.1 * z + f) * Math.sin(5.7 * z + f * 2) + (sai || 0) * 0.45, z * (1 - 0.012 * Math.sin(Math.PI * u + f * 0.1) ** 2)]; };
  const estende = (m, C, parte) => { m.pano(parte || 'cru', 14, 8, C, 1); const orla = (n, A) => m.pano(parte || 'cru', n, 1, (u, v) => { const a = A(u); return [a[0], a[1] * (1 - v), a[2]]; }, 1); orla(12, u => C(u, 1)); orla(12, u => C(1 - u, 0)); orla(6, u => C(1, 1 - u)); orla(6, u => C(0, u)); };
  // (a drawing at both ends of a rug, its foot at the edge and its head to the middle; du a letter across the rug, as long along it)
  const pontas = (m, C, L, du, de) => { const H = L.length, dl = du * RD / RW; for (const s of [0, 1]) borda(m, (a, b, sai) => (s ? C(1 - b, a, sai) : C(b, 1 - a, sai)), L, 0, de || 0, du, dl, 6); return H * dl; };
  const lados = (m, C, L, de, u0, dw) => { for (const s of [0, 1]) for (const [c, i, j, w, h] of tiras(L)) m.pano(PARTE[c], Math.max(1, Math.round(w / L[0].length * 12)), 1, (u, v) => { const a = u0 + (1 - 2 * u0) * (i + w * u) / L[0].length, b = de + (j + h * v) * dw; return s ? C(1 - a, 1 - b, 0.0024) : C(a, b, 0.0024); }, 1); };
  const fios = (m, C, n, L, w) => { for (const s of [0, 1]) for (let i = 0; i < n; i++) { const v = (i + 0.5) / n, a = C(s, v), z = G.hash(i * 11 + s * 7 + 3), d = s ? 1 : -1, x1 = a[0] + d * (L + z * 0.008), zz = a[2] + (z - 0.5) * 0.02; m.pano('cru', 1, 2, (u, k) => [a[0] + (x1 - a[0]) * k, 0.0065 * (1 - k) + 0.0022, a[2] + (zz - a[2]) * k * k - (u - 0.5) * w * d], 1); } };
  const CHAO = {
    romano: m => { const C = chao(0.3); estende(m, C); const W = 52, du = 1 / W; pontas(m, C, [...linha('T', W, 2), ...linha('.', W), ...vezes(DENTE, 13), ...linha('T', W), ...linha('.', W, 2), ...linha('F', W)].reverse(), du); lados(m, C, linha('F', 1), 0.045, 0.17, 0.018); fios(m, C, 34, 0.028, 0.012); },
    grego: m => { const C = chao(1.1); estende(m, C); const N = 7, W = N * 8, du = 1 / W; pontas(m, C, [...linha('T', W), ...linha('.', W), ...vezes(CHAVE, N), ...linha('.', W), ...linha('T', W, 2)].reverse(), du); lados(m, C, linha('T', 1), 0.03, 0.155, 0.016); lados(m, C, linha('F', 1), 0.062, 0.155, 0.008); fios(m, C, 46, 0.022, 0.009); },
    egipcio: m => { const C = chao(2.3); estende(m, C); const N = 4, W = N * 14, du = 1 / W; pontas(m, C, vira([...vezes(LOTUS, N), ...linha('.', W), ...linha('T', W, 2)]), du); for (const [de, c, w] of [[0.03, 'T', 0.022], [0.066, 'F', 0.009], [0.09, 'T', 0.009]]) lados(m, C, linha(c, 1), de, 0.15, w); fios(m, C, 40, 0.034, 0.010); },
    asteca: m => { const C = chao(0.9); estende(m, C); const N = 5, W = N * 12, du = 1 / W; pontas(m, C, vira([...linha('F', W), ...linha('.', W), ...vezes(GREGA, N), ...linha('.', W), ...linha('F', W, 2)]), du); lados(m, C, vezes(DENTES, 18).map(r => r.replace(/F/g, 'T')), 0.03, 0.17, 0.014); fios(m, C, 30, 0.026, 0.014); },
    // (the north's: a shaggy one, the pile standing in rows across it, the long teeth woven between)
    nordico: m => { const C = chao(1.9); estende(m, C); const W = 48, du = 1 / W, K = vira([...linha('F', W), ...vezes(CUNHA.map(r => r + '.'), 6), ...linha('T', W, 2)]); pontas(m, C, K, du, 0.012); for (const u0 of [0.3, 0.44, 0.58, 0.7]) for (let i = 0; i < 26; i++) { const z = G.hash(i * 17 + u0 * 100), v = (i + 0.2 + 0.6 * z) / 26, a = C(u0, v), g = (z - 0.5) * 0.9; m.pano(i % 5 === 2 ? 'fio2' : 'cru', 1, 2, (u, k) => [a[0] + 0.048 * k * Math.cos(g) , a[1] + 0.011 * Math.sin(Math.PI * Math.min(1, 0.15 + 0.7 * k)), a[2] + 0.048 * k * Math.sin(g) - (u - 0.5) * 0.034 * (1 - 0.45 * k)], 1); } fios(m, C, 28, 0.036, 0.016); },
    // (the first cities': wedges at either end, the zigzag across its middle)
    classico: m => { const C = chao(2.9); estende(m, C); const W = 56, du = 1 / W, dl = du * RD / RW; pontas(m, C, vira([...linha('F', W), ...linha('.', W), ...vezes(CUNHA, 8), ...linha('T', W), ...linha('.', W), ...linha('F', W, 2)]), du); const Z = [...linha('F', 54), ...linha('.', 54), ...vezes(ZIGUE, 9), ...linha('.', 54), ...linha('F', 54)]; borda(m, (a, b, sai) => C(b, 1 - a, sai), Z, 0, 0.5 - 6 * dl, 1 / 54, dl, 6); fios(m, C, 24, 0.034, 0.018); },
    // (the pelt a house keeps, woven or not: a deer's, its four legs and the neck, the edge as the knife went)
    pele: m => { const R = g => { const c = Math.cos(g), s = Math.sin(g), pe = (a, w, l) => { const d = Math.atan2(Math.sin(g - a), Math.cos(g - a)); return l * Math.exp(-(d * d) / (w * w)); }; return 1 / Math.sqrt((c * c) / 0.30 + (s * s) / 0.115) + pe(0.62, 0.15, 0.26) + pe(-0.62, 0.15, 0.26) + pe(Math.PI - 0.6, 0.15, 0.24) + pe(Math.PI + 0.6, 0.15, 0.24) + pe(Math.PI, 0.22, 0.17) + pe(0, 0.1, 0.12); };
      m.pano('pele', 56, 5, (u, v) => { const g = -u * Math.PI * 2, r = Math.min(0.78 / Math.max(0.2, Math.abs(Math.cos(g))), 0.49 / Math.max(0.05, Math.abs(Math.sin(g))), R(g)) * v * (v > 0.99 ? 0.985 + 0.03 * G.hash(Math.round(u * 56) % 56 + 9) : 1); return [Math.cos(g) * r, v > 0.99 ? 0.001 : 0.0105 * (1 - 0.35 * v * v) + 0.0012 * Math.sin(17 * r + 3 * g), Math.sin(g) * r]; }, 1); },
  };
  for (const c of CIVS) { D.tece('tapecaria-' + c, PAREDE[c]); D.tece('tapete-' + c, CHAO[c]); } D.tece('tapete-pele', CHAO.pele);

  // ------------------------------ what a house's cloth is, by its people and its purse ------------------------------
  // (its own shape, and its three threads: the undyed one — the fibre the people weaves, the dark fleece of the flock on a floor —, the dye of who can pay for it, as deep as the thread takes it and dulled by
  // the wool it is in, and the second one, of dark fleece or of earth. The feathers' down is the cotton's own)
  const mul = (c, k) => c.map(v => v * k), mistura = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  P.FIOS = { romano: { cru: [0.80, 0.62], tinto: '#7c2a26', fio2: [86, 66, 50] }, grego: { cru: [0.92, 0.74], tinto: '#34506e', fio2: [92, 72, 56] }, egipcio: { cru: [0.96, 0.84], tinto: '#2f6f86', fio2: [154, 74, 52] }, asteca: { cru: [0.88, 0.74], tinto: '#8a3a30', fio2: [44, 62, 70] }, nordico: { cru: [0.98, 0.72], tinto: '#7a3228', fio2: [58, 66, 82] }, classico: { cru: [0.82, 0.68], tinto: '#8a4a2a', fio2: [70, 52, 40] } };
  const doPovo = W => (CIVS.includes(W.civ) ? W.civ : 'classico');
  // (which shape a cloth of a house takes — said when it is laid, by its people and by whether it is a pelt —; null, the page could not weave: the workshop's plain one is drawn)
  D.pano = (k, W, C) => { const m = C.pele && k === 'tapete' ? 'tapete-pele' : `${k}-${doPovo(W)}`; return D.has(m) ? m : null; };
  // (the paint of its threads, when it is drawn: t.pcor, the dye of who can pay for it)
  D.panoTinta = function (part, t, W, look) {
    const civ = doPovo(W), MV = G.Movel3D, LK = look && look.fibra ? look : { civ, fibra: 'la' }, F = P.FIOS[civ], fio = MV && MV.fio ? MV.fio(LK) : [206, 192, 164], pt = MV && MV.trama ? MV.trama(LK) : 'wool';
    switch (part) {
      case 'cru': return [mul(fio, F.cru[t.k === 'tapete' ? 1 : 0]), pt];
      case 'tinto': { const c = G.hex2rgb(t.pcor || F.tinto); return [mul(mistura(MV && MV.tinto ? MV.tinto(LK, c, true) : c, fio, 0.18), 0.92), pt]; }
      case 'fio2': return [mistura(F.fio2, fio, 0.10), pt];
      case 'pluma': return [mul(fio, 0.98), 0];
      default: return null;
    }
  };
})(window.G);
