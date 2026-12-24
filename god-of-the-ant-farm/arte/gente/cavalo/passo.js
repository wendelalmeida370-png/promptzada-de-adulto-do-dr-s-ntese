/* passo: how the horse moves. From its speed and the way it has gone to the place and the turn of every bone (the 72 of the contract), by arithmetic alone:
   no page, no chance, nothing made in memory from one frame to the next.
     const P = require('./passo.js'), s = P.cria(); P.anda(s, 3.6, 1 / 60);      // s.R: nine numbers a bone, s.t: three — x' = R x + t, from the bind pose to the world
   The feet command. Each hoof has its own hour; where it lands it stays, to the thousandth, till it rolls over its toe and leaves; between two prints it flies.
   The legs are solved from the ground up — the coffin bone, the pastern (the weight lays it down), the cannon, and then what the leg can do: before, the knee
   locked under weight and the blade sliding on the ribs; behind, stifle and hock tied to one another. The trunk rides on what the feet do; the neck, the
   belly, the mane, the tail answer it late, each by its own spring. Change of gait: only the hour and the place of the next falls change.
   The frame: metres, +y up, the head to +z, the left side +x. A pitch turns y to z: positive, what hangs goes back. Angles inside are radians. */
(function (raiz, faz) { if (typeof module === 'object' && module.exports) module.exports = faz(); else (raiz.GENTE = raiz.GENTE || {}).passoCavalo = faz(); })(typeof self !== 'undefined' ? self : this, function () {
  'use strict';
  const G = Math.PI / 180, PI2 = Math.PI * 2, { sin, cos, atan2, acos, sqrt, abs, min, max, floor, exp, PI } = Math;
  // ---- the bones, as cavalo.py has them (pele.py holds the two lists together)
  const O = [];
  const osso = (n, pai, x, y, z) => { O.push([n, pai, x, y, z]); };
  const A = { escapula: [.085, 1.40, .385], umero: [.150, .985, .655], antebraco: [.142, .815, .478], canela: [.116, .446, .492], quartela: [.112, .180, .490], casco: [.112, .086, .560], ponta: [.112, 0, .664], femur: [.125, 1.165, -.575], tibia: [.178, .872, -.402], canelaT: [.118, .522, -.640], quartelaT: [.118, .187, -.645], cascoT: [.120, .086, -.577], pontaT: [.120, 0, -.476] };
  const HD = [-sin(50 * G), cos(50 * G)], HN = [cos(50 * G), sin(50 * G)], H = (s, t, x) => [x || 0, 2.0 + HD[0] * s + HN[0] * t, 1.035 + HD[1] * s + HN[1] * t];
  osso('raiz', null, 0, 1.2, -.05); osso('bacia', 'raiz', 0, 1.36, -.36); osso('lombar1', 'raiz', 0, 1.36, -.36); osso('lombar2', 'lombar1', 0, 1.35, -.24); osso('lombar3', 'lombar2', 0, 1.335, -.12); osso('torax1', 'lombar3', 0, 1.325, 0); osso('torax2', 'torax1', 0, 1.33, .22);
  osso('pescoco1', 'torax2', 0, 1.28, .54); osso('pescoco2', 'pescoco1', 0, 1.42, .68); osso('pescoco3', 'pescoco2', 0, 1.58, .775); osso('pescoco4', 'pescoco3', 0, 1.74, .86); osso('cabeca', 'pescoco4', 0, 1.90, .965);
  for (const [n, p, h] of [['mandibula', 'cabeca', H(.125, -.075)], ['lingua1', 'mandibula', H(.36, -.13)], ['lingua2', 'lingua1', H(.45, -.12)], ['palpebraE', 'cabeca', H(.245, -.058, .078)], ['palpebraD', 'cabeca', H(.245, -.058, -.078)], ['orelhaE1', 'cabeca', H(.05, 0, .045)], ['orelhaE2', 'orelhaE1', H(0, .07, .055)], ['orelhaD1', 'cabeca', H(.05, 0, -.045)], ['orelhaD2', 'orelhaD1', H(0, .07, -.055)], ['focinho', 'cabeca', H(.47, -.07)]]) osso(n, p, h[0], h[1], h[2]);
  const PF = ['escapula', 'umero', 'antebraco', 'canela', 'quartela', 'casco'], PT = ['femur', 'tibia', 'canelaT', 'quartelaT', 'cascoT'];
  for (const [c, topo] of [[PF, 'torax2'], [PT, 'bacia']]) for (const [L, sx] of [['E', 1], ['D', -1]]) { let p = topo; for (const b of c) { osso(b + L, p, A[b][0] * sx, A[b][1], A[b][2]); p = b + L; } }
  { const c = [[1.345, -.655], [1.322, -.728], [1.262, -.772], [1.17, -.795], [1.07, -.803], [.97, -.806]]; for (let i = 0; i < 6; i++) osso('cauda' + (i + 1), i ? 'cauda' + i : 'bacia', 0, c[i][0], c[i][1]); }
  for (const a of [['barriga', 'lombar3', 0, .95, 0], ['costelas', 'torax1', 0, 1.1, .1], ['papada', 'pescoco2', 0, 1.4, .8], ['corcova', 'torax2', 0, 1.4, .4], ['ubere', 'bacia', 0, .98, -.42], ['flancoE', 'lombar2', .2, 1.1, -.28], ['flancoD', 'lombar2', -.2, 1.1, -.28], ['ombroE', 'umeroE', .17, 1.05, .42], ['ombroD', 'umeroD', -.17, 1.05, .42], ['coxaE', 'femurE', .19, 1.1, -.55], ['coxaD', 'femurD', -.19, 1.1, -.55]]) osso(...a);
  { const c = [[1.5, .47], [1.60, .575], [1.71, .665], [1.81, .75], [1.91, .86], [1.975, .955]], d = ['torax2', 'pescoco1', 'pescoco2', 'pescoco3', 'pescoco4', 'cabeca']; for (let i = 0; i < 6; i++) osso('crina' + (i + 1), d[i], 0, c[i][0], c[i][1]); }
  { const a = H(.02, .02), b = H(.12, .03); osso('topete1', 'cabeca', 0, a[1], a[2]); osso('topete2', 'topete1', 0, b[1], b[2]); } osso('sela', 'torax1', 0, 1.41, .12); osso('arreio', 'torax2', 0, 1.0, .7); osso('livre', 'raiz', 0, 1.2, -.05);
  const N = O.length, NOMES = O.map(o => o[0]), I = {}; NOMES.forEach((n, i) => { I[n] = i; }); const PAI = Int16Array.from(O, o => o[1] === null ? -1 : I[o[1]]), CAB = new Float64Array(N * 3); O.forEach((o, i) => { CAB[i * 3] = o[2]; CAB[i * 3 + 1] = o[3]; CAB[i * 3 + 2] = o[4]; });

  // ---- small tools
  const lim = (x, a, b) => x < a ? a : x > b ? b : x, suave = x => { x = lim(x, 0, 1); return x * x * (3 - 2 * x); }, mist = (a, b, t) => a + (b - a) * t, frac = x => x - floor(x), volta = x => x - floor(x + .5), baixo = (y, z) => atan2(z, -y);  // (baixo: how far a hanging line points forward of straight down)
  /** The unevenness of the way: a smooth curve through numbers that depend only on where one is. */
  const casa = (i, k) => { let h = Math.imul((i | 0) ^ 0x9E3779B9, 0x85EBCA6B) ^ Math.imul(k + 11, 0xC2B2AE35); h ^= h >>> 15; h = Math.imul(h, 0x2C1B3C6D); h ^= h >>> 13; return ((h >>> 0) / 4294967295) * 2 - 1; };
  const desigual = (x, k) => { const i = floor(x), f = x - i, u = f * f * f * (f * (f * 6 - 15) + 10); return casa(i, k) * (1 - u) + casa(i + 1, k) * u; };
  /** A closed curve through hours and values, never past its own keys (a monotone cubic): built once. */
  function curva(q, aberta) {
    const n = q.length, X = q.map(a => a[0]), Y = q.map(a => a[1]), D = new Float64Array(n), at = (i, V, p) => aberta ? V[lim(i, 0, n - 1)] : V[((i % n) + n) % n] + p * floor(i / n), T = new Float64Array(256);
    for (let i = 0; i < n; i++) { const d0 = (Y[i] - at(i - 1, Y, 0)) / max(X[i] - at(i - 1, X, 1), 1e-9), d1 = (at(i + 1, Y, 0) - Y[i]) / max(at(i + 1, X, 1) - X[i], 1e-9); D[i] = d0 * d1 <= 0 ? 0 : 2 / (1 / d0 + 1 / d1); }
    for (let k = 0; k < 256; k++) { const x = k / 256; let i = n - 1; while (i > 0 && x < X[i]) i--; let x0 = X[i]; if (x < X[0]) { i = n - 1; x0 = X[i] - 1; } const j = (i + 1) % n, h = (j ? X[j] : X[0] + 1) - X[i] || 1, u = lim((x - x0) / h, 0, 1), a = Y[i], b = Y[j], u2 = u * u, u3 = u2 * u; T[k] = a * (2 * u3 - 3 * u2 + 1) + h * D[i] * (u3 - 2 * u2 + u) + b * (3 * u2 - 2 * u3) + h * D[j] * (u3 - u2); }
    return T;
  }
  const le = (T, x) => { x = frac(x) * 256; const i = x | 0, f = x - i; return T[i] * (1 - f) + T[(i + 1) & 255] * f; };

  // ---- the three gaits. The hours of the feet are HL, HR, FL, FR; the curves of the trunk run over one stride from the fall of the left hind.
  const seno = (n, fase, a) => { const T = new Float64Array(256); for (let k = 0; k < 256; k++) T[k] = a * cos(PI2 * n * (k / 256 - fase)); return T; };  // (highest at `fase`)
  /* A foot's own hour is told in two halves: 0 to 1 while it stands, 1 to 2 while it flies. Curves of the foot over that: the fetlock (degrees, before the joint: 142 standing), the hoof's pitch while it stands. */
  const pe = (q) => curva(q.map(([h, v]) => [h / 2, v]));
  /* In the air each joint goes from where the ground left it to where the ground will want it; on that way these are added (degrees over the flight, nothing at both ends): the fold of the knee, the fold of stifle and hock, the forearm carried forward before the cannon, the humerus. */
  const ar = (...q) => curva([[0, 0], ...q]);
  const ar7 = (...q) => ar(...q.map((v, i) => [.14 * (i + 1) - (i === 6 ? .04 : 0), v]));  // (at seven hours of the flight)
  const ar8 = (...q) => curva(q.map((v, i) => [.14 * (i + 1) - (i === 6 ? .04 : 0), v]));  // (the hind leg's way in the air is told whole: how open the stifle is and where the thigh hangs, at the same seven hours)
  const ANDARES = [
    { nome: 'passo', hora: [0, .5, .25, .75], passada: v => 1.68 * sqrt(lim(v, .25, 2.4) / 1.7), apoio: v => .626 - .02 * (v - 1.7), antes: .006, largo: [.100, .082], prumo: [-.078, .0], cede: seno(2, .30, 1.2 * G), dobraF: ar7(32, 54, 65, 62, 40, 16, 3), soldraV: ar8(118, 101, 95, 98, 107, 119, 128), ancaV: ar8(4, 15, 24, 33, 40, 45, 47), leva: ar7(16, 28, 37, 43, 33, 15, 4), cascoF: ar7(5, 7, 1, -10, -16, -13, -7), cascoT: ar7(5, 7, 2, -9, -14, -10, -4),
      boletoF: pe([[0, 156], [.18, 137], [.45, 129], [.72, 133], [.90, 158], [1, 178], [1.14, 194], [1.34, 194], [1.56, 176], [1.78, 160], [1.97, 155]]), boletoT: pe([[0, 158], [.16, 140], [.42, 131], [.70, 134], [.90, 148], [1, 160], [1.14, 192], [1.32, 196], [1.54, 176], [1.78, 159], [1.97, 157]]), rola: .80, rolaT: .90, ergue: 50, ergueT: 36, chega: -4,
      cernelha: seno(2, .53, .013), garupa: seno(2, .34, .021), tomba: seno(1, .91, -4.8 * G), guina: seno(1, 0, -4.4 * G), dobra: seno(2, .05, 1.6 * G), lado: seno(1, .31, .020), onda: seno(1, .06, 3.4 * G), aceno: seno(2, .33, 1), acena: 5.2 * G, estica: 0, altura: [.004, -.006], junta: 0, rabo: .06, ofega: 0 },
    { nome: 'trote', hora: [0, .5, .485, .985], passada: v => 2.34 * Math.pow(lim(v, 1.8, 6) / 3.6, .62), apoio: v => lim(.440 - .025 * (v - 3.6), .33, .50), antes: .035, largo: [.091, .053], prumo: [-.130, -.062], cede: seno(2, .47, -3.2 * G), dobraF: ar7(56, 86, 96, 86, 56, 22, 6), soldraV: ar8(131, 106, 87, 80, 88, 106, 130), ancaV: ar8(-6, 7, 23, 38, 49, 52, 44), leva: ar7(14, 32, 47, 56, 44, 19, 5), cascoF: ar7(6, 7, 2, -6, -12, -13, -7), cascoT: ar7(4, 5, 1, -4, -6, -4, -2),
      boletoF: pe([[0, 154], [.22, 128], [.48, 115], [.72, 126], [.90, 160], [1, 186], [1.13, 206], [1.34, 208], [1.58, 184], [1.80, 160], [1.97, 153]]), boletoT: pe([[0, 156], [.22, 130], [.48, 117], [.72, 128], [.90, 160], [1, 180], [1.13, 206], [1.32, 206], [1.56, 180], [1.80, 159], [1.97, 155]]), rola: .77, rolaT: .82, ergue: 56, ergueT: 50, chega: 0,
      cernelha: seno(2, .455, .037), garupa: seno(2, .47, .041), tomba: seno(1, .72, -2.0 * G), guina: seno(1, 0, -2.2 * G), dobra: seno(2, .02, 1.4 * G), lado: seno(1, .22, .006), onda: seno(1, .05, 1.2 * G), aceno: seno(2, .24, 1), acena: .8 * G, estica: 6 * G, altura: [-.014, -.018], junta: .06, rabo: .26, ofega: 0 },
    { nome: 'galope', hora: [0, .136, .335, .465], passada: v => 5.6 * Math.pow(lim(v, 4, 17) / 11, .55), apoio: v => lim(.216 * Math.pow(11 / lim(v, 4, 17), .55), .19, .36), antes: 0, largo: [.052, .040], prumo: [-.080, -.080], cede: seno(1, .5, 0), dobraF: ar7(48, 84, 102, 104, 84, 38, 10), soldraV: ar8(118, 84, 66, 72, 89, 105, 121), ancaV: ar8(3, 21, 40, 53, 60, 62, 59), leva: ar7(-2, 14, 30, 39, 36, 19, 7), cascoF: ar7(7, 8, 2, -5, -11, -12, -7), cascoT: ar7(6, 6, -1, -13, -13, -4, 0),
      boletoF: pe([[0, 156], [.20, 124], [.48, 104], [.72, 118], [.90, 158], [1, 190], [1.12, 212], [1.32, 214], [1.60, 188], [1.82, 162], [1.97, 155]]), boletoT: pe([[0, 158], [.20, 128], [.48, 108], [.72, 122], [.90, 160], [1, 186], [1.12, 218], [1.34, 228], [1.60, 190], [1.82, 162], [1.97, 157]]), rola: .74, rolaT: .84, ergue: 62, ergueT: 48, chega: 2,
      cernelha: curva([[0, .036], [.20, .024], [.36, -.008], [.54, -.044], [.69, .010], [.84, .042]]), garupa: curva([[.0, .000], [.12, -.036], [.24, .006], [.35, -.006], [.48, .040], [.68, .050], [.86, .030]]), tomba: seno(1, .56, -1.2 * G), guina: seno(1, .06, -2.0 * G), dobra: curva([[.02, 14.5 * G], [.20, 4 * G], [.38, -7 * G], [.54, -6 * G], [.72, 5 * G], [.88, 16 * G]]), lado: seno(1, .3, .003), onda: seno(1, .1, .6 * G), aceno: curva([[.94, -1], [.12, -.55], [.32, .7], [.47, 1], [.62, .35], [.78, -.7]].sort((a, b) => a[0] - b[0])), acena: 4.2 * G, estica: 27 * G, altura: [-.016, -.040], junta: .10, rabo: .52, ofega: 1 }
  ];
  // how each leg of the four is made: its bones, the side, where its toe stands when the leg is plumb, how far ahead of plumb the middle of its stance falls
  const PERNAS = [{ tras: 1, L: 'E', sx: 1 }, { tras: 1, L: 'D', sx: -1 }, { tras: 0, L: 'E', sx: 1 }, { tras: 0, L: 'D', sx: -1 }].map(p => Object.assign(p, { b: Int16Array.from(p.tras ? [-1, I['femur' + p.L], I['tibia' + p.L], I['canelaT' + p.L], I['quartelaT' + p.L], I['cascoT' + p.L]] : PF.map(n => I[n + p.L])) }));
  const yz = (a, b) => { const y = A[b][1] - A[a][1], z = A[b][2] - A[a][2]; return { l: sqrt(y * y + z * z), g: baixo(y, z) }; };
  const F = { um: yz('umero', 'antebraco'), an: yz('antebraco', 'canela'), ca: yz('canela', 'quartela'), qu: yz('quartela', 'casco'), vara: yz('antebraco', 'quartela'), dx: A.quartela[0] - A.umero[0] }, T = { fe: yz('femur', 'tibia'), ti: yz('tibia', 'canelaT'), ca: yz('canelaT', 'quartelaT'), qu: yz('quartelaT', 'cascoT'), dx: A.quartelaT[0] - A.femur[0] };
  const SOLDRA = PI - (T.fe.g - T.ti.g), JARRETE = PI - (T.ca.g - T.ti.g), JOELHO = PI - abs(F.an.g - F.ca.g);  // (the angles in the standing square)
  const TOE_F = [A.casco[1], A.casco[2] - A.ponta[2]], TOE_T = [A.cascoT[1], A.cascoT[2] - A.pontaT[2]];  // (the coffin joint from the toe's edge)
  const PIVO = [1.275, .470];  // (what the blade turns about on the ribs)
  const PRUMO = [A.pontaT[2] - .012, A.ponta[2] - .045];  // (where the toe is at the middle of its stance: each gait moves it a little, `prumo`)
  const PASSINHO = .10, FRENTE = [.055, -.035];  // (and the two fore ones: never a pair of posts)
  const parada = (i, quer) => i < 2 ? (quer === i + 1 ? PASSINHO : 0) : FRENTE[i - 2];  // (how far ahead of its fellow the resting hind foot stands)
  const AJUSTES = ['respira', 'narina', 'piscaE', 'piscaD', 'peitoE', 'peitoD', 'tricepsE', 'tricepsD', 'gluteoE', 'gluteoD', 'pernaE', 'pernaD', 'barriga', 'tremor'];
  const JUNTAS = ['escapula', 'ombro', 'cotovelo', 'joelho', 'boleto', 'anca', 'soldra', 'jarrete', 'boletoT'];  // (degrees, for each side: s.junta[k * 2 + side])

  function cria(o) {
    o = o || {}; const s = {
      R: new Float64Array(N * 9), t: new Float64Array(N * 3), w: 0, tempo: 0, v: 0, fase: o.fase || 0, peso: new Float64Array([1, 0, 0]), andar: 0, parado: 1, passada: 1.68, chaos: new Float64Array(4),
      rel: new Float64Array(4), ponta: new Float64Array(8), cai: new Float64Array(8), h: new Float64Array(4), gam: new Float64Array(4), can: new Float64Array(4), um: new Float64Array(4), sai: new Float64Array(12), base: new Float64Array(4), soldra: new Float64Array(4), junta: new Float64Array(18), ajuste: new Float64Array(AJUSTES.length), falta: new Float64Array(4), tempoV: new Float64Array(4), bz: new Float64Array(4), gira: new Float64Array(4), folga: new Float64Array(2), quer: 0, curva: 0, conta: 0,
      ang: new Float64Array(N * 3), lev: new Float64Array(N * 3), mx: new Float64Array(72), mv: new Float64Array(72), ant: new Float64Array(18), novo: 1, L: new Float64Array(9), p: new Float64Array(3), a1: new Float64Array(4), a2: new Float64Array(4), q: new Float64Array(5), z0: new Float64Array(24), z1: new Float64Array(24), dz: new Float64Array(24), pas: new Float64Array(4), apoioDe: new Float64Array(4), passo: 0, ida: -1 };
    for (let i = 0; i < 4; i++) { const p = PERNAS[i]; s.rel[i] = .5; s.ponta[i * 2] = p.sx * (p.tras ? A.pontaT[0] : A.ponta[0]); s.ponta[i * 2 + 1] = (p.tras ? A.pontaT[2] : A.ponta[2]) + parada(i, 0); s.apoioDe[i] = .63; s.soldra[i] = SOLDRA; s.um[i] = F.um.g; }
    if (o.v) { s.parado = 0; const g = qual(o.v, 0); s.andar = g; s.peso.fill(0); s.peso[g] = 1; s.v = o.v; for (let i = 0; i < 4; i++) { const an = ANDARES[g], d = apoioDe(an, o.v, i), q = frac(s.fase - an.hora[i]), S = an.passada(o.v); s.rel[i] = q < d ? q / d : 1 + (q - d) / (1 - d); s.apoioDe[i] = d; const p = PERNAS[i], x = p.sx * an.largo[p.tras ? 0 : 1]; s.ponta[i * 2] = x; s.ponta[i * 2 + 1] = PRUMO[p.tras ? 0 : 1] + an.prumo[p.tras ? 0 : 1] + (q < d ? d / 2 - q : -d / 2 - (q - d)) * S; s.sai[i * 3] = x; s.sai[i * 3 + 1] = .2; s.sai[i * 3 + 2] = s.ponta[i * 2 + 1] - .05; } }
    anda(s, o.v || 0, 1e-4); return s;
  }
  const apoioDe = (a, v, i) => a.apoio(v) - (PERNAS[i].tras ? 0 : a.antes);  // (the fore foot leaves a little sooner: it must be gone when the hind one comes)
  const qual = (v, g) => { const a = [2.35, 4.8], b = [2.05, 4.3]; let k = g; while (k < 2 && v > a[k]) k++; while (k > 0 && v < b[k - 1]) k--; return k; };

  // ---- turning and placing
  function vira(R, o, a, b, c) { const ca = cos(a), sa = sin(a), cb = cos(b), sb = sin(b), cc = cos(c), sc = sin(c); R[o] = cb * cc + sb * sa * sc; R[o + 1] = -cb * sc + sb * sa * cc; R[o + 2] = sb * ca; R[o + 3] = ca * sc; R[o + 4] = ca * cc; R[o + 5] = -sa; R[o + 6] = -sb * cc + cb * sa * sc; R[o + 7] = sb * sc + cb * sa * cc; R[o + 8] = cb * ca; }  // (R = Ry Rx Rz)
  /** A bone from its own turn (s.ang: x, y, z) and shift (s.lev), hung on its father. */
  function pendura(s, b) {
    const L = s.L, R = s.R, t = s.t, i = b * 9, j = b * 3, p = PAI[b], x = CAB[j], y = CAB[j + 1], z = CAB[j + 2]; vira(L, 0, s.ang[j], s.ang[j + 1], s.ang[j + 2]);
    const lx = x + s.lev[j] - (L[0] * x + L[1] * y + L[2] * z), ly = y + s.lev[j + 1] - (L[3] * x + L[4] * y + L[5] * z), lz = z + s.lev[j + 2] - (L[6] * x + L[7] * y + L[8] * z);
    if (p < 0) { for (let k = 0; k < 9; k++) R[i + k] = L[k]; t[j] = lx; t[j + 1] = ly; t[j + 2] = lz; return; }
    const P = p * 9, q = p * 3; for (let r = 0; r < 3; r++) { const a = R[P + r * 3], c = R[P + r * 3 + 1], d = R[P + r * 3 + 2]; R[i + r * 3] = a * L[0] + c * L[3] + d * L[6]; R[i + r * 3 + 1] = a * L[1] + c * L[4] + d * L[7]; R[i + r * 3 + 2] = a * L[2] + c * L[5] + d * L[8]; t[j + r] = a * lx + c * ly + d * lz + t[q + r]; }
  }
  /** Where a point of the bind pose is, carried by a bone (into s.p). */
  function leva(s, b, x, y, z) { const R = s.R, i = b * 9, j = b * 3, p = s.p; p[0] = R[i] * x + R[i + 1] * y + R[i + 2] * z + s.t[j]; p[1] = R[i + 3] * x + R[i + 4] * y + R[i + 5] * z + s.t[j + 1]; p[2] = R[i + 6] * x + R[i + 7] * y + R[i + 8] * z + s.t[j + 2]; return p; }
  /** A leg's bone put in the world: pitched by a, in the leg's plane turned out by w and leaning by g, its joint at (x, y, z). */
  function finca(s, b, a, g, x, y, z, w) { const R = s.R, i = b * 9, j = b * 3, ca = cos(a), sa = sin(a), cg = cos(g), sg = sin(g), cw = w ? cos(w) : 1, sw = w ? sin(w) : 0, X = CAB[j], Y = CAB[j + 1], Z = CAB[j + 2]; R[i] = cg * cw; R[i + 1] = cg * sw * sa - sg * ca; R[i + 2] = cg * sw * ca + sg * sa; R[i + 3] = sg * cw; R[i + 4] = sg * sw * sa + cg * ca; R[i + 5] = sg * sw * ca - cg * sa; R[i + 6] = -sw; R[i + 7] = cw * sa; R[i + 8] = cw * ca; s.t[j] = x - (R[i] * X + R[i + 1] * Y + R[i + 2] * Z); s.t[j + 1] = y - (R[i + 3] * X + R[i + 4] * Y + R[i + 5] * Z); s.t[j + 2] = z - (R[i + 6] * X + R[i + 7] * Y + R[i + 8] * Z); }
  /** One spring: k its place in the state; alvo: where it is drawn; f: turns a second; am: how soon it dies (1: no swing). */
  function segue(s, k, alvo, f, am, dt) { const w = PI2 * f; let n = max(1, Math.ceil(dt * w * 2.2)); const h = dt / n; for (; n--;) { s.mv[k] += (w * w * (alvo - s.mx[k]) - 2 * am * w * s.mv[k]) * h; s.mx[k] += s.mv[k] * h; } return s.mx[k]; }

  // ---- the leg
  /** The hind leg's reach for an angle of the stifle: the hock follows it (the two cords that tie them). */
  const jarreteDe = q => { const x = .92 * (q - SOLDRA); return JARRETE + (x > 0 ? 19 * G * Math.tanh(x / (19 * G)) : x * (1 + .34 * (1 - exp(x / (16 * G))))); };  // (it never opens to a straight line; far folded, the cannon's own cord pulls it faster than the stifle)
  function alcance(q) { const h = jarreteDe(q), a = -(PI - q), b = a + (PI - h); const y = T.fe.l + T.ti.l * cos(a) + T.ca.l * cos(b), z = T.ti.l * sin(a) + T.ca.l * sin(b); return y * y + z * z; }
  /** Puts the three long bones of leg i at their hangs (from straight down, forward positive), the root at (x, y, z), in a plane leaning by g; the fetlock's place is left in s.p. */
  function monta(s, i, x, y, z, g, a1, a2, a3) {
    const p = PERNAS[i], b = p.b, w = s.gira[i], tr = p.tras, l = p.sx > 0 ? 0 : 1, J = s.junta; finca(s, b[1], (tr ? T.fe.g : F.um.g) - a1, g, x, y, z, w); let m = leva(s, b[1], CAB[b[2] * 3], CAB[b[2] * 3 + 1], CAB[b[2] * 3 + 2]); finca(s, b[2], (tr ? T.ti.g : F.an.g) - a2, g, m[0], m[1], m[2], w);
    m = leva(s, b[2], CAB[b[3] * 3], CAB[b[3] * 3 + 1], CAB[b[3] * 3 + 2]); finca(s, b[3], (tr ? T.ca.g : F.ca.g) - a3, g, m[0], m[1], m[2], w); leva(s, b[3], CAB[b[4] * 3], CAB[b[4] * 3 + 1], CAB[b[4] * 3 + 2]);
    if (tr) { J[10 + l] = a1 / G; J[12 + l] = 180 - (a1 - a2) / G; J[14 + l] = 180 - (a3 - a2) / G; } else { J[2 + l] = 180 - (a1 - F.um.g) / G; J[4 + l] = 180 - (a2 - a1) / G; J[6 + l] = 180 - (a2 - a3) / G; }
  }
  /** Leg i standing: toe on (cx, cz), the hoof pitched by teta, the pastern nu behind the cannon. The pastern hangs from the cannon and the cannon stands on the pastern: the hang that agrees with itself, by secants. Fetlock left in s.q, cannon's hang and lean too. */
  function apoia(s, i, x, y, z, cx, cz, teta, nu, poe) {
    const tr = PERNAS[i].tras, toe = tr ? TOE_T : TOE_F, qu = tr ? T.qu : F.qu, ay = toe[0] * cos(teta) - toe[1] * sin(teta) + max(0, -sin(teta)) * .122, az = toe[0] * sin(teta) + toe[1] * cos(teta), Q = s.q; let c = s.can[i], c0 = 0, e0 = 0, gm = s.gam[i];
    for (let k = 0; k < 7; k++) {
      const qy = -qu.l * cos(c + nu), qz = qu.l * sin(c + nu); Q[0] = cx + sin(gm) * qy; Q[1] = ay - cos(gm) * qy; Q[2] = cz + az - qz; Q[3] = c; Q[4] = gm; const gu = gm; perna(s, i, x, y, z, Q[0], Q[1], Q[2], 0, 0, poe); const e = s.can[i] - c; gm = s.gam[i];
      if (abs(e) < 1e-6 && abs(gu - gm) < 1e-6 || k === 6) break; const n = k && abs(e - e0) > 1e-9 ? c - lim(e * (c - c0) / (e - e0), -.25, .25) : s.can[i]; c0 = c; e0 = e; c = n;
    }
  }
  /** A leg does not come to its full length with a knock: the last hundredth and a half is given ever more slowly (what is lacking, the sling gives). */
  const macio = (d, L) => { const a = L * .985, h = L - a; return d <= a ? d : a + h * Math.tanh((d - a) / h); }, LONGE = sqrt(alcance(160 * G));
  /** Solves leg i for a fetlock at (px, py, pz), its root at (x, y, z). Leaves the cannon's hang in s.can, the lean of the leg in s.gam; sets the bones when `poe`. t: how free the humerus is of the locked knee (0: locked), hum: where the free humerus would hang. */
  function perna(s, i, x, y, z, px, py, pz, solto, hum, poe) {
    const p = PERNAS[i], dx = px - x, dy = py - y, dz = pz - z, tx = (p.tras ? T.dx : F.dx) * p.sx, r = sqrt(dx * dx + dy * dy), g = Math.asin(lim(tx / r, -1, 1)) - atan2(dx, dy) ; let gam = g; gam = atan2(sin(gam), cos(gam)); if (abs(gam) > PI / 2) gam = atan2(sin(PI - Math.asin(lim(tx / r, -1, 1)) - atan2(dx, dy)), cos(PI - Math.asin(lim(tx / r, -1, 1)) - atan2(dx, dy)));
    s.gam[i] = gam; const cg = cos(gam), sg = sin(gam), qy = -dx * sg + dy * cg, d = sqrt(qy * qy + dz * dz), dn = baixo(qy, dz), b = p.b;
    if (p.tras) {
      let lo = 58 * G, hi = 160 * G, q = s.soldra[i]; const de = macio(d, LONGE), D2 = de * de; s.falta[i] = d - de; for (let k = 0; k < 26; k++) { const e = alcance(q) - D2; if (abs(e) < 1e-10) break; if (e > 0) hi = q; else lo = q; const dq = (alcance(q + 1e-4) - alcance(q)) * 1e4; let n = q - e / dq; if (!(n > lo && n < hi)) n = .5 * (lo + hi); q = n; } s.soldra[i] = q;
      const h = jarreteDe(q), a = -(PI - q), c = a + (PI - h), y0 = T.fe.l + T.ti.l * cos(a) + T.ca.l * cos(c), z0 = T.ti.l * sin(a) + T.ca.l * sin(c), v = dn - atan2(z0, y0), fe = v, ti = v + a, ca = v + c; s.can[i] = ca; s.a1[i] = fe; s.a2[i] = ti; if (poe) monta(s, i, x, y, z, gam, fe, ti, ca);
    } else {
      const l1 = F.um.l, l2 = F.vara.l, dd = macio(d, (l1 + l2) * .9992); s.falta[i] = d - dd; let um = dn - acos(lim((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1)); um = mist(um, hum, solto);
      let ey = -l1 * cos(um), ez = l1 * sin(um), e = sqrt((qy - ey) * (qy - ey) + (dz - ez) * (dz - ez));
      if (e > l2) { um = dn - acos(lim((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1)); ey = -l1 * cos(um); ez = l1 * sin(um); e = min(sqrt((qy - ey) * (qy - ey) + (dz - ez) * (dz - ez)), l2); }
      s.um[i] = um; const g2 = baixo(qy - ey, dz - ez), la = F.an.l, lb = F.ca.l, B = acos(lim((la * la + e * e - lb * lb) / (2 * la * e), -1, 1)), an = g2 + (F.an.g >= F.vara.g ? B : B), ca = baixo(qy - ey + la * cos(an), dz - ez - la * sin(an)); s.can[i] = ca; s.a1[i] = um; s.a2[i] = an; if (poe) monta(s, i, x, y, z, gam, um, an, ca);
    }
  }

  // ---- one step of time
  function anda(s, v, dt) {
    const w0 = s.w; s.w += v * dt; s.tempo += dt; s.v = v; const ds = v * dt, W = s.peso, g = qual(v, s.andar); s.andar = g;
    // the gait turns into another over about half a stride; the numbers of the two are mixed, and the feet find their new hours by themselves
    { const k = 1 - exp(-dt * [3.2, 3.6, 4.4][g]); let q = 0; for (let j = 0; j < 3; j++) { W[j] += ((j === g ? 1 : 0) - W[j]) * k; if (W[j] < 1e-4) W[j] = 0; q += W[j]; } for (let j = 0; j < 3; j++) W[j] /= q; }
    const anda_ = v > .12 ? 1 : 0; s.parado += ((anda_ ? 0 : 1) - s.parado) * (1 - exp(-dt * (anda_ ? 5 : 3))); if (s.parado < 1e-4) s.parado = 0; const vivo = 1 - s.parado;
    let S = 0, rola = 0, rolaT = 0, ergueT = 0, ergue = 0, chega = 0, largoT = 0, largoF = 0; for (let j = 0; j < 3; j++) if (W[j]) { const a = ANDARES[j]; S += W[j] * a.passada(v); rola += W[j] * a.rola; rolaT += W[j] * a.rolaT; ergueT += W[j] * a.ergueT; ergue += W[j] * a.ergue; chega += W[j] * a.chega; largoT += W[j] * a.largo[0]; largoF += W[j] * a.largo[1]; }
    S *= 1 + .020 * desigual(s.w / 2.3, 1); const veloz = max(v, .55); s.passada = S; const df = anda_ ? max(ds / S, .55 * dt * lim(v / .55, 0, 1) / max(S, .8)) : 0; s.fase = frac(s.fase + df); s.conta += df; const f = s.fase;
    // ---- the hours of the feet
    let noChao = 0; for (let i = 0; i < 4; i++) if (s.rel[i] < 1) noChao++;
    for (let i = 0; i < 4; i++) {
      const p = PERNAS[i], r0 = s.rel[i]; let hora = 0, d = 0; if (g !== 2 || 1) { let c = 0, z = 0; for (let j = 0; j < 3; j++) if (W[j]) { const a = ANDARES[j]; c += W[j] * cos(PI2 * a.hora[i]); z += W[j] * sin(PI2 * a.hora[i]); d += W[j] * apoioDe(a, v, i); } hora = abs(c) + abs(z) < 1e-3 ? ANDARES[g].hora[i] : atan2(z, c) / PI2; }
      hora += .006 * desigual(s.w / 1.9, 20 + i); d = lim(d, .19, .72);
      if (s.parado < .5 && anda_) {
        // (on the ground it is the way that tells the hour — a foot leaves when the body has gone past it, sooner if it is late in the dance —; in the air a late foot hurries and an early one waits; none goes back)
        const real = r0 < 1 ? r0 * d : d + (r0 - 1) * (1 - d), erro = volta(f - hora - real); let pr = PRUMO[p.tras ? 0 : 1]; for (let j = 0; j < 3; j++) if (W[j]) pr += W[j] * ANDARES[j].prumo[p.tras ? 0 : 1];
        if (r0 < 1) { const geo = .5 - (s.ponta[i * 2 + 1] - s.w - pr) / (d * S); s.rel[i] = min(max(r0 + df / d * (abs(erro) < .012 ? 0 : lim(erro * 5, 0, 1.6) + 1), geo < 1 ? min(geo, r0 + 3 * df / d) : 1.0001), 1.02); if (geo < r0 + df / d && abs(erro) < .012) s.rel[i] = max(r0, geo); }
        else { const q = r0 + max(df * (1 + lim(erro * 5, -.5, .9)), 0) / (1 - d); s.rel[i] = q >= 2 ? 0 : q; }
      } else if (r0 >= 1) { s.rel[i] = r0 + dt / .42; if (s.rel[i] >= 2) s.rel[i] = 0; }  // (standing: what was in the air comes down, and the legs are squared one by one)
      else if (s.ida === i) { s.rel[i] = r0 + dt / .30; if (s.rel[i] >= 1) { s.rel[i] = 1; s.ida = -1; } }
      else s.rel[i] = r0 < .3 ? min(r0 + dt / .7, .3) : r0 > .62 ? max(r0 - dt * .8, .62) : r0;
      s.apoioDe[i] = d;
    }
    // standing, one hind leg rests and the other bears; after a while (half a minute, more or less) they change: the foot steps a hand's breadth forward and stands on its toe, that hip lets go
    { const q = desigual(s.tempo / 19 + .35, 97), quieto = !anda_ && s.parado > .97; for (let l = 0; l < 2; l++) { const alvo = quieto && s.quer === l + 1 && s.rel[l] < 1 && s.ida !== l && abs(s.ponta[l * 2 + 1] - s.w - A.pontaT[2] - PASSINHO) < .05 ? 1 : 0; s.folga[l] = lim(segue(s, 6 + l, alvo, alvo ? .42 : 1.1, 1, dt), 0, 1); }
      if (!quieto) s.quer = 0; else if (s.quer === 0 || (s.quer === 1 ? q < -.10 : q > .10)) s.quer = q >= 0 ? 1 : 2; }
    if (!anda_ && s.parado > .5 && noChao === 4) { let pior = .055, k = -1; for (let i = 0; i < 4; i++) { const p = PERNAS[i], e = abs(s.ponta[i * 2 + 1] - s.w - (p.tras ? A.pontaT[2] : A.ponta[2]) - parada(i, s.quer)) + abs(s.ponta[i * 2] - p.sx * .105); if (e > pior) { pior = e; k = i; } } if (k >= 0 && s.ida < 0) s.ida = k; } else if (anda_) s.ida = -1;

    // ---- the trunk, from the hour of the stride
    let cer = 0, gar = 0, tomba = 0, guina = 0, dobra = 0, lado = 0, onda = 0, ace = 0, estica = 0, rabo = 0, junta = 0, nod = 0, cede = 0; for (let j = 0; j < 3; j++) if (W[j]) { const a = ANDARES[j], q = W[j] * vivo; cede += q * le(a.cede, f); cer += q * (le(a.cernelha, f) * (j ? 1 : lim(v / 1.7, .3, 1.2)) + a.altura[1]); gar += q * (le(a.garupa, f) + a.altura[0]); tomba += q * le(a.tomba, f); guina += q * le(a.guina, f); dobra += q * le(a.dobra, f); lado += q * le(a.lado, f); onda += q * le(a.onda, f); nod = le(a.aceno, f); ace += q * nod * a.acena; estica += q * a.estica * (j === 2 ? .87 + .13 * nod : 1); rabo += q * a.rabo; junta += q * a.junta; }
    s.curva = dobra * W[2]; const T_ = s.tempo, q1 = 1 + .03 * desigual(s.w / 1.7, 3); cer *= q1; gar *= 1 + .03 * desigual(s.w / 1.7, 4);
    // standing: the weight goes from hip to hip, and each breath lifts the ribs
    const folga = s.folga[1] - s.folga[0], pesa = s.parado * (segue(s, 0, lim(desigual(T_ / 5.2, 7) * 2.4, -1, 1), .30, 1, dt) * .25 * (1 - abs(folga)) + folga); lado += .030 * pesa; tomba += -8.6 * G * pesa; gar -= .014 * abs(pesa);
    const an = s.ang, lv = s.lev, b0 = I.raiz * 3; const pitch = -(cer - gar) / .74; an[b0] = pitch; an[b0 + 1] = guina * .12; an[b0 + 2] = tomba * .25; lv[b0] = lado; lv[b0 + 1] = (cer + gar) * .5 + .020 * (cer - gar); lv[b0 + 2] = s.w;
    const B = I.bacia * 3; an[B] = -dobra * .72; an[B + 1] = guina; an[B + 2] = tomba * .75; lv[B + 2] = dobra * .02;
    // the back bends with the croup: the loin most, the ribs little; at the walk a wave goes from side to side
    for (const n of LOMBO) { const k = I[n.n] * 3; an[k] = dobra * n.x + cede * n.c; an[k + 1] = -guina * n.y + onda * n.o; an[k + 2] = -tomba * n.z; }
    // (the bent back lowers both its ends: the trunk is set again so that withers and croup are where the gait wants them)
    for (let k = 0; k < 7; k++) pendura(s, ORDEM[k]);
    for (let q = 0; q < 2; q++) { leva(s, I.torax2, 0, 1.48, .42); const ew = 1.48 + cer - s.p[1]; leva(s, I.bacia, 0, 1.47, -.36); const ec = 1.47 + gar - s.p[1]; an[b0] -= (ew - ec) / .78; lv[b0 + 1] += (ew + ec) * .5 + (ew - ec) * -.06; for (let k = 0; k < 7; k++) pendura(s, ORDEM[k]); }
    // ---- the neck and the head: what they do comes a little after what the withers do
    leva(s, I.torax2, 0, 1.48, .42); const cy = s.p[1], vy = s.novo ? 0 : (cy - s.ant[0]) / dt; s.ant[0] = cy;
    const alto = segue(s, 1, cy - 1.48 + vy * .020, 9, .9, dt), acena = segue(s, 2, ace, 6, .85, dt), est = segue(s, 3, estica, 2.4, 1, dt), acH = segue(s, 22, acena, 7, 1, dt), esH = segue(s, 23, est, 7, 1, dt), sorte = vivo * 1.3 * G * desigual(s.conta / 3.4, 13), olha = s.parado * segue(s, 4, desigual(T_ / 3.6, 9) * 9 * G, .5, 1, dt) + vivo * 1.2 * G * desigual(s.w / 6, 9), baixa = s.parado * segue(s, 5, desigual(T_ / 6.1, 10) * 8 * G, .3, 1, dt);
    const fica = W[1] * vivo * .95 + W[2] * vivo * .30 + W[0] * vivo * .2, corr = lim(alto / .50, -.14, .14) * fica;  // (how much the neck gives so that the head stays where it was)
    const pg = -pitch * .75, P1 = I.pescoco1 * 3; an[P1] = est * .66 + acena * .55 + corr * .62 + pg * .5 + baixa * .5 + sorte - cede * 1.35; an[P1 + 3] = est * .40 + acena * .30 + corr * .34 + pg * .3 + baixa * .3; an[P1 + 6] = est * .02 + acena * .10; an[P1 + 9] = -esH * .42 - acH * .12 - corr * .3; an[P1 + 12] = -esH * .98 - acH * .55 - corr * .62 - sorte * .7 - pg * .5 + 1.2 * G * sin(PI2 * 2 * f - .6) * vivo * (W[0] + W[1] * .4) - baixa * .4;
    const giro = -(guina * .12 + onda * .6) - lado * 1.2; an[P1 + 1] = giro * .5 + olha * .22; an[P1 + 4] = giro * .3 + olha * .25; an[P1 + 7] = giro * .1 + olha * .25; an[P1 + 10] = olha * .2; an[P1 + 13] = olha * .3; an[P1 + 2] = -tomba * .10; an[P1 + 14] = -olha * .3 + .8 * G * desigual(s.w / 3.1 + T_ * .23, 12);
    for (let k = 7; k < 12; k++) pendura(s, k);

    // ---- the legs, from the ground up
    for (let i = 0; i < 4; i++) {
      const p = PERNAS[i], tr = p.tras, r = s.rel[i], ch = r < 1, d = s.apoioDe[i], toe = tr ? TOE_T : TOE_F, qu = tr ? T.qu : F.qu, m2 = i * 2, m3 = i * 3, b = p.b, meio = 2 * d * S;
      let bol = 0, dob = 0, sol = 0, fem = 0, lev = 0, cas = 0; for (let j = 0; j < 3; j++) if (W[j]) { const a = ANDARES[j]; bol += W[j] * le(tr ? a.boletoT : a.boletoF, r / 2); if (!ch) { if (tr) { sol += W[j] * le(a.soldraV, r - 1); fem += W[j] * le(a.ancaV, r - 1); } else dob += W[j] * le(a.dobraF, r - 1); lev += W[j] * le(a.leva, r - 1); cas += W[j] * le(tr ? a.cascoT : a.cascoF, r - 1); } }
      { const q = G * (1 + .05 * desigual(s.conta / 1.3, 30 + i)) * mist(1, .45, s.parado); dob *= q; lev *= q; cas *= q; } bol = mist(bol, 142 + (tr ? 3 : 0) + (ch ? 0 : 34 * sin(PI * (r - 1)) * sin(PI * (r - 1))), s.parado);
      // where the hoof is, or will be: the way still to go till it lands, then half of what it will stand through
      let pr = PRUMO[tr ? 0 : 1]; for (let j = 0; j < 3; j++) if (W[j]) pr += W[j] * ANDARES[j].prumo[tr ? 0 : 1]; const alvoX = p.sx * mist(tr ? largoT : largoF, .105, s.parado), prumo = mist(pr, tr ? A.pontaT[2] : A.ponta[2], s.parado); let tau = 0; let tx = s.ponta[m2], tz = s.ponta[m2 + 1];
      if (!ch) { tau = r - 1; const falta = (1 - tau) * (1 - d) * S * vivo; s.cai[m2] = alvoX; s.cai[m2 + 1] = s.w + falta + prumo + d * S * .5 * vivo + parada(i, s.quer) * s.parado + .016 * desigual(s.conta / 1.1, 40 + i) * vivo; }
      if (ch && s.h[i] >= 1) { s.ponta[m2] = tx = s.cai[m2]; s.ponta[m2 + 1] = tz = s.cai[m2 + 1]; }  // (it has just touched: here it stays)
      // the root of the leg: the hip, or the point of the shoulder that the blade carries over the ribs
      let x, y, z; const l = p.sx > 0 ? 0 : 1;
      if (tr) { leva(s, B / 3, CAB[b[1] * 3], CAB[b[1] * 3 + 1], CAB[b[1] * 3 + 2]); x = s.p[0]; y = s.p[1]; z = s.p[2]; }
      else {
        const bz = (s.novo ? tz : s.base[i]) - s.w, vb = s.novo ? 0 : lim((bz - s.bz[i]) / dt, -14, 14); s.bz[i] = bz;  // (the blade goes before the foot: it is already coming back when the hoof falls)
        const vai = lim((bz + vb * .022 - prumo) / .58, -1.12, 1.12), sig = segue(s, 8 + l, -vai * (11.8 - 1.4 * W[2]) * G + 1.0 * G, 13, 1, dt), escorre = .006 * (1.0 * G - sig) / (11.8 * G), desce = segue(s, 10 + l, (ch ? -.038 + .054 * sin(PI * min(r * 1.02, 1)) : -.038) * vivo, 7, .8, dt), e = b[0] * 3, c = cos(sig), q = sin(sig), dy = CAB[e + 1] - PIVO[0], dz = CAB[e + 2] - PIVO[1];
        an[e] = sig; an[e + 2] = 0; lv[e + 1] = desce + dy * c - dz * q - dy; lv[e + 2] = escorre * vivo + dy * q + dz * c - dz; lv[e] = 0; pendura(s, b[0]); leva(s, b[0], CAB[b[1] * 3], CAB[b[1] * 3 + 1], CAB[b[1] * 3 + 2]); x = s.p[0]; y = s.p[1]; z = s.p[2]; s.junta[l] = sig / G;
      }
      const chF = chega * G, V = (1 - d) * S * vivo, VV = max((1 - d) * S, .2), k1 = lim((.055 + .040 * W[1] + .19 * W[2]) / VV, .03, .16), k2 = lim((.035 + .040 * W[1] + .15 * W[2]) / VV, .025, .12), nu = (180 - bol) * G, k6 = i * 6, z0 = s.z0, z1 = s.z1, dz = s.dz, qu_ = qu;
      if (ch) {
        s.gira[i] = 0; const fo = tr ? s.folga[p.sx > 0 ? 0 : 1] : 0, rl = tr ? rolaT : rola, teta = fo * 33 * G + (r < .10 ? chF * (1 - suave(r / .10)) : r > rl ? (tr ? ergueT : ergue) * G * Math.pow((r - rl) / (1 - rl), 1.7) : 0) * vivo; apoia(s, i, x, y, z, tx, tz, teta, nu - fo * 40 * G, true); const Q = s.q; let px = Q[0], py = Q[1], pz = Q[2];
        // what the leg cannot reach, the blade follows down on its sling
        const fa = s.falta[i]; if (fa > 1e-9) { const q = fa / sqrt((px - x) * (px - x) + (py - y) * (py - y) + (pz - z) * (pz - z)), e = b[tr ? 1 : 0] * 3; { s.t[e] += (px - x) * q; s.t[e + 1] += (py - y) * q; s.t[e + 2] += (pz - z) * q; x += (px - x) * q; y += (py - y) * q; z += (pz - z) * q; } perna(s, i, x, y, z, px, py, pz, 0, 0, true); s.falta[i] = fa; }
        const pas = Q[3] + nu - fo * 40 * G; finca(s, b[4], qu.g - pas, Q[4], px, py, pz); const m = leva(s, b[4], CAB[b[5] * 3], CAB[b[5] * 3 + 1], CAB[b[5] * 3 + 2]); finca(s, b[5], teta, 0, m[0], m[1], m[2]);
        // what each joint was and how fast it went, for the moment it lets go (per flight)
        const Ts = dt * v / max(V, 1e-6), n0 = s.a1[i], n1 = s.a2[i], n2 = s.can[i], n3 = s.gam[i], n4 = teta - (qu.g - pas), n5 = tz - s.w, ok = s.h[i] < 1 && !s.novo && v > .12; for (let k = 0; k < 6; k++) { const n = k === 0 ? n0 : k === 1 ? n1 : k === 2 ? n2 : k === 3 ? n3 : k === 4 ? n4 : n5; dz[k6 + k] = ok ? (n - z0[k6 + k]) / Ts : 0; z0[k6 + k] = n; } s.base[i] = tz;
      } else {
        // where the ground will want each joint at the fall, and how fast it will then take it back: the leg solved on its next print, twice
        const falta = (1 - tau) * V, E = suave(tau) * .4 + .6 * (tau * tau * tau * (tau * (tau * 6 - 15) + 10)), e1 = k1 * (1 - exp(-tau / k1)), e2 = k2 * exp(-(1 - tau) / k2), e20 = k2 * exp(-1 / k2), e11 = k1 * (1 - exp(-1 / k1)); let nu1 = 0; for (let j = 0; j < 3; j++) if (W[j]) nu1 += W[j] * le(tr ? ANDARES[j].boletoT : ANDARES[j].boletoF, 0); nu1 = (180 - mist(nu1, 142 + (tr ? 3 : 0), s.parado)) * G;
        const m0 = s.can[i], mg = s.gam[i], ms = s.soldra[i], zq = z + falta, Q = s.q, cz = s.cai[m2 + 1]; s.can[i] = z1[k6 + 2] || m0; s.soldra[i] = s.pas[i] || ms; const h = .02; apoia(s, i, x, y, zq + V * h, s.cai[m2], cz, chF * vivo, nu1, false); const g0 = s.a1[i], g1 = s.a2[i], g2 = s.can[i], g3 = s.gam[i]; apoia(s, i, x, y, zq, s.cai[m2], cz, chF * vivo, nu1, false); s.pas[i] = s.soldra[i];
        const f0 = s.a1[i], f1 = s.a2[i], f2 = s.can[i], f3 = s.gam[i], f4 = chF * vivo - (qu.g - Q[3] - nu1); z1[k6 + 2] = f2;
        const vai = (k, a1, d1) => { const a0 = z0[k6 + k], d0 = dz[k6 + k]; return a0 + d0 * e1 + d1 * (e2 - e20) + (a1 - a0 - d0 * e11 - d1 * (k2 - e20)) * E; };
        let a1 = vai(0, f0, (g0 - f0) / h), a2 = vai(1, f1, (g1 - f1) / h), a3 = vai(2, f2, (g2 - f2) / h), gm = vai(3, f3, (g3 - f3) / h), hf = vai(4, f4, 0); s.base[i] = s.w + vai(5, cz - s.w - falta, -V);
        const teto = (-18 + 17 * W[2]) * G; if (tr) { const w = suave(tau / .24) * suave((1 - tau) / .26) * mist(1, .4, s.parado); let q = PI - (a1 - a2); q = mist(q, sol * G * (1 + .025 * desigual(s.conta / 1.3, 30 + i)), w); a1 = mist(a1, fem * G, w); dob = max(0, 128 * G - q) * w; a2 = a1 - (PI - q); a3 = a2 + PI - jarreteDe(q); s.soldra[i] = q; } else { const C = q => q - .5 * (q - teto + sqrt((q - teto) * (q - teto) + .011)); a1 = C(a1) + (z0[k6] - C(z0[k6])) * (1 - E) + (f0 - C(f0)) * E; a2 += lev; a3 = min(a3 + lev, a2 - 2.6 * G) - dob; }  // (the elbow lies against the ribs: it does not go before the point of the shoulder)
        s.can[i] = a3; s.gam[i] = gm; s.a1[i] = a1; s.a2[i] = a2;
        // the folded stifle goes out, round the belly; the foot stays on its own track
        if (tr) { const w = p.sx * 10 * G * suave(dob / (50 * G)) * vivo, zf = T.fe.l * sin(a1) + T.ti.l * sin(a2) + T.ca.l * sin(a3), yf = T.fe.l * cos(a1) + T.ti.l * cos(a2) + T.ca.l * cos(a3); s.gira[i] = w; gm += p.sx * W[2] * vivo * .085 * sin(PI * tau) - sin(w) * zf / yf; }
        // no edge of the hoof brushes the ground: what lacks (it is little) the sling of the shoulder and the hip's own give take up, the whole leg at once
        monta(s, i, x, y, z, gm, a1, a2, a3); const pas = a3 + nu, m = s.p; finca(s, b[4], qu.g - pas, gm, m[0], m[1], m[2], s.gira[i]); leva(s, b[4], CAB[b[5] * 3], CAB[b[5] * 3 + 1], CAB[b[5] * 3 + 2]); const th = qu.g - pas + hf + cas, py1 = m[1] - toe[0] * cos(th) + toe[1] * sin(th), perto = min(tau, 1 - tau), sob = .05 * perto - min(py1, py1 + .122 * sin(th)), mole = .05 * perto, sobe = .5 * (sob + sqrt(sob * sob + mole * mole)); finca(s, b[5], th, gm * (1 - E), m[0], m[1], m[2]); s.chaos[i] = sob;
        for (let k = tr ? 1 : 0; k < 6; k++) s.t[b[k] * 3 + 1] += sobe;
      }
      s.h[i] = ch ? 0 : r; s.junta[(tr ? 16 : 8) + l] = bol;
    }
    late(s, dt, f, vivo, rabo, v); s.novo = 0; return s;
  }
  const LOMBO = [{ n: 'lombar1', c: .3, x: .30, y: .30, z: .4, o: .5 }, { n: 'lombar2', c: .5, x: .28, y: .25, z: .2, o: .5 }, { n: 'lombar3', c: .7, x: .24, y: .2, z: .1, o: .3 }, { n: 'torax1', c: .7, x: .16, y: .15, z: .05, o: -.5 }, { n: 'torax2', c: .4, x: .06, y: .1, z: 0, o: -.8 }], ORDEM = [0, 1, 2, 3, 4, 5, 6];

  /** What comes late: breath, belly, ears, nostrils, lids, mane, tail, and the work of the great masses. */
  function late(s, dt, f, vivo, rabo, v) {
    const an = s.ang, lv = s.lev, W = s.peso, T_ = s.tempo, a = s.ajuste, zero = s.novo; for (let k = 12; k < 22; k++) { an[k * 3] = an[k * 3 + 1] = an[k * 3 + 2] = 0; }
    // the breath: by itself while it stands, quicker as it goes, one to a stride at the gallop
    const rit = mist(.20, .85, lim(v / 6, 0, 1)), gal = W[2] * vivo; s.passo = frac(s.passo + rit * dt); const res = mist(.5 - .5 * cos(PI2 * s.passo), .5 - .5 * cos(PI2 * (f - .55)), gal), fundo = .92 + .08 * lim(v / 5, 0, 1); a[0] = res * fundo; a[1] = segue(s, 12, .06 + .34 * res * fundo + .70 * lim((v - 2) / 7, 0, 1), 2, 1, dt);
    const co = I.costelas * 3; lv[co] = 0; lv[co + 1] = 0; pendura(s, I.costelas);
    // the trunk's own jolts drive the soft things
    leva(s, I.lombar3, 0, 1.1, 0); const y = s.p[1], x = s.p[0]; const vy = zero ? 0 : (y - s.ant[1]) / dt, vx = zero ? 0 : (x - s.ant[2]) / dt, ay = zero ? 0 : lim((vy - s.ant[3]) / dt, -25, 25), ax = zero ? 0 : lim((vx - s.ant[4]) / dt, -12, 12); s.ant[1] = y; s.ant[2] = x; s.ant[3] = vy; s.ant[4] = vx;
    // (the belly is late, and it is drawn up when the back is bent and the legs come together)
    const ba = I.barriga * 3; lv[ba + 1] = lim(segue(s, 13, -ay * .0013 + s.curva * .11, 3.4, .34, dt), -.024, .044) - .004 * res; lv[ba] = lim(segue(s, 14, -ax * .0016, 2.6, .32, dt), -.02, .02); a[12] = lv[ba + 1] / .040; pendura(s, I.barriga);
    for (const n of MOLES) { const k = I[n] * 3; lv[k + 1] = lim(segue(s, MOLES.indexOf(n) + 15, -ay * .0008, 5.5, .30, dt), -.015, .015); pendura(s, I[n]); }
    // (the hide of the flank is drawn after the stifle, some thirty-five thousandths of a second late: the fold opens and closes as cloth does)
    for (let l = 0; l < 2; l++) { const t = PERNAS[l].b[2] * 3, k = I[l ? 'flancoD' : 'flancoE'] * 3; leva(s, t / 3, CAB[t], CAB[t + 1], CAB[t + 2]); const y1 = s.p[1], z1 = s.p[2]; leva(s, I.lombar2, CAB[t], CAB[t + 1], CAB[t + 2]); lv[k + 1] = segue(s, 66 + l, (y1 - s.p[1]) * .26, 8.5, 1, dt); lv[k + 2] = segue(s, 68 + l, (z1 - s.p[2]) * .26, 8.5, 1, dt); }
    for (const n of QUIETOS) pendura(s, I[n]);
    // ears: each by itself; back a little at speed. lids. nostrils and the lips' end
    const vira1 = lim(desigual(T_ / 1.7, 51) * 2.6 - .6, -1, 1), vira2 = lim(desigual(T_ / 2.1, 52) * 2.6 - .4, -1, 1), sust = max(0, desigual(T_ / .22, 53) - .72) * 1.6 * (desigual(T_ / 2.6, 54) > .1 ? 1 : 0), tr = lim(v / 9, 0, 1), e1 = segue(s, 19, (vira1 > .35 ? 70 : 8 * vira1) * G + sust, 3.4, .6, dt), e2 = segue(s, 20, (vira2 > .55 ? -62 : 8 * vira2) * G, 3.4, .6, dt), q1 = segue(s, 21, -ay * .006, 5, .3, dt);
    const oe = I.orelhaE1 * 3, od = I.orelhaD1 * 3; an[oe + 1] = e1; an[od + 1] = e2; an[oe] = -26 * G * tr - abs(e1) * .10 + q1; an[od] = -26 * G * tr - abs(e2) * .10 + q1; an[oe + 3] = q1 * .9; an[od + 3] = q1 * .9;
    const pis = x => { const q = frac(T_ / 4.3 + .3 * casa(floor(T_ / 4.3), 61)), k = q * 4.3; return k < .30 ? sin(PI * k / .30) : 0; }; a[2] = pis(0); a[3] = a[2]; { const C = 7.3, c = floor(T_ / C), u = (T_ - (c + .45 + .4 * casa(c, 63)) * C) / .26; a[13] = u > 0 && u < 1 ? s.parado * sin(PI * u) * sin(PI2 * u * 3) : 0; } an[I.mandibula * 3] = 0; an[I.focinho * 3] = -a[1] * 1.5 * G; for (let k = 12; k < 22; k++) pendura(s, k);
    // the mane: six hangers along the crest, each a pendulum on the neck; the wind of the way lifts them back
    leva(s, I.pescoco3, 0, 1.75, .8); const ny = s.p[1], nx = s.p[0], nvy = zero ? 0 : (ny - s.ant[5]) / dt, nvx = zero ? 0 : (nx - s.ant[6]) / dt, nay = zero ? 0 : lim((nvy - s.ant[7]) / dt, -30, 30), nax = zero ? 0 : lim((nvx - s.ant[8]) / dt, -10, 10); s.ant[5] = ny; s.ant[6] = nx; s.ant[7] = nvy; s.ant[8] = nvx; const vento = lim(v / 11, 0, 1.2);
    for (let i = 0; i < 6; i++) { const k = (I.crina1 + i) * 3, fr = 1.75 + .06 * ((i * 5) % 3) - .2 * vento, am = i / 6; an[k + 2] = lim(segue(s, 24 + i, -(nay * mist(.012, .0042, vento) * (1 + .15 * sin(i * 2.1)) + nax * .05 + vento * (.11 + .07 * sin(PI2 * (f - .10 - am * .12)) + .05 * desigual(s.w / 1.4 + i * .2, 70)) + W[1] * vivo * (.05 + .05 * sin(PI2 * (2 * f - .12 - am * .14)))), fr, .34, dt), -.62, .05); an[k] = segue(s, 30 + i, vento * (.86 + .13 * sin(PI2 * (f - .06 - am * .18))) + nay * .004, fr * 1.1, .24, dt); an[k + 1] = 0; pendura(s, I.crina1 + i); }
    const deita = mist(0, 1, lim((vento - .52) / .36, 0, 1)); for (let i = 0; i < 2; i++) { const k = (I.topete1 + i) * 3; an[k] = -lim(segue(s, 36 + i, -nay * .0012 * (1 - deita) + deita * deita * (3 - 2 * deita) * (i ? .72 : 3.56) + vento * .05 * sin(PI2 * (2 * f + i * .2)), 2.1, .5, dt), -.02, 3.8); an[k + 2] = segue(s, 38 + i, nax * .03 + (.06 + .14 * vento) * desigual(s.w / 1.7 + T_ * .4, 81) - .10 * vento, 1.8, .3, dt); pendura(s, I.topete1 + i); }
    // the tail: carried by the dock, more as it goes faster; a wave runs down it, each joint after the one before
    leva(s, I.bacia, 0, 1.34, -.66); const cy = s.p[1], cx = s.p[0], zRabo = s.p[2], cvy = zero ? 0 : (cy - s.ant[9]) / dt, cvx = zero ? 0 : (cx - s.ant[10]) / dt, cay = zero ? 0 : lim((cvy - s.ant[11]) / dt, -30, 30), cax = zero ? 0 : lim((cvx - s.ant[12]) / dt, -10, 10); s.ant[9] = cy; s.ant[10] = cx; s.ant[11] = cvy; s.ant[12] = cvx;
    const RAB = [.62, .24, .05, -.08, -.17, -.20], ar_ = .62 * vento * vivo, passaS = v / max(s.passada, .5);
    const RB = s.R, ib = I.bacia * 9, leme = .8 * Math.atan2(RB[ib + 7], RB[ib + 4]);  // (the dock holds the tail against the pelvis's swing, or it would be thrown up and down like a plank)
    // (standing it hangs quiet; every six to fourteen seconds one stroke, or two, the sides by turns. The dock lifts a little and goes to the side in a quarter of a second; the hair follows as a lash, each joint behind the one above,
    // wraps forward round the haunch, strikes the thigh, and falls back slowly, swinging out what is left)
    const abana = x => { const C = 9.6, k = floor(x / C); let o = 0; for (let c = k - 1; c <= k; c++) { const t0 = (c + .30 + .22 * casa(c, 91)) * C, dois = casa(c, 94) > -.1 ? 2 : 1, lado0 = (c & 1) ? 1 : -1; for (let j = 0; j < dois; j++) { const u = x - t0 - .95 * j; if (u > 0 && u < .86) o += (j ? -lado0 : lado0) * (j ? .8 : 1) * (.92 + .08 * casa(c * 2 + j, 95)) * (u < .25 ? suave(u / .25) : 1 - suave((u - .25) / .61)); } } return o * s.parado; };
    // (a thigh that goes back meets the tail and carries it before itself: never through it)
    leva(s, I.canelaTE, CAB[I.canelaTE * 3], CAB[I.canelaTE * 3 + 1], CAB[I.canelaTE * 3 + 2]); const dE = lim((.06 + zRabo - s.p[2]) / .34, 0, 1); leva(s, I.canelaTD, CAB[I.canelaTD * 3], CAB[I.canelaTD * 3 + 1], CAB[I.canelaTD * 3 + 2]); const dD = lim((.06 + zRabo - s.p[2]) / .34, 0, 1), leva_ = max(dE, dD) * (W[1] + .35 * W[2]) * vivo + .62 * W[2] * vivo;
    for (let i = 0; i < 6; i++) {
      const k = (I.cauda1 + i) * 3, ab = abana(T_ - .021 * i), en = abana(T_ - .13 - .018 * i), at = f - .045 * i * passaS, atr = f - (.03 + .012 * i) * passaS;
      an[k] = segue(s, 40 + i, rabo * RAB[i] * 1.35 + abs(ab) * ABX[i] + leva_ * ENCOSTA[i] - lim(cay, -14, 14) * (i < 2 ? .0020 : .0036) + ar_ * (1 - .7 * W[1] - .65 * W[2]) * ONDA[i] * sin(PI2 * at) + W[1] * vivo * .055 * sin(PI2 * 2 * at) * (i > 0 ? 1 : .3), 3.0 - .22 * i, .36, dt) - (i ? 0 : leme);
      an[k + 2] = segue(s, 46 + i, ab * ABZ[i] - cax * .02 + (W[0] * .035 - W[1] * .075) * (i < 4 ? .55 : .3) * sin(PI2 * atr) * vivo + .012 * desigual(s.w / 2 + T_ * .3, 95 + i), 3.4 - .20 * i, .34, dt); an[k + 1] = segue(s, 60 + i, -en * ABY[i], 3.0, .5, dt); pendura(s, I.cauda1 + i);
    }
    // the work of the masses: full while the leg bears and pushes, flat while it hangs
    for (let l = 0; l < 2; l++) {
      const h = s.rel[l], d = s.rel[2 + l], ca = r => r < 1 ? sin(PI * Math.pow(r, .8)) : 0, forca = (.35 + .35 * W[1] + .65 * W[2]) * vivo;
      a[4 + l] = segue(s, 52 + l, d > 1 ? forca * sin(PI * lim((d - 1) * 1.5, 0, 1)) : .25 * forca * ca(d), 6, .7, dt); a[6 + l] = segue(s, 54 + l, forca * ca(d) + .10 * s.parado, 7, .6, dt); a[8 + l] = segue(s, 56 + l, forca * ca(h) + .10 * s.parado, 6, .6, dt); a[10 + l] = segue(s, 58 + l, forca * ca(min(h * 1.0, 2)) * (h > .4 ? 1 : .7), 7, .6, dt);
    }
  }
  const ENCOSTA = [.10, .10, .08, .06, .04, 0], ABX = [.30, .06, -.02, -.03, -.02, 0], ABY = [0, .08, .27, .40, .40, .34], ABZ = [.42, .26, .20, .16, .12, .08], ONDA = [.10, .16, .24, .30, .34, .36];  // (the dock's stroke: lifted, wrapped forward, thrown to the side; and the wave that runs down the tail at the gallop)
  const MOLES = ['coxaE', 'coxaD', 'ombroE', 'ombroD'], QUIETOS = ['papada', 'corcova', 'ubere', 'flancoE', 'flancoD', 'sela', 'arreio', 'livre'];

  /** The place and the turn (a quaternion x, y, z, w) of every bone, seven numbers each, into `out`: what a page wants. */
  function ossos(s, out) { const R = s.R; for (let b = 0, o = 0; b < N; b++, o += 7) { const i = b * 9, m = leva(s, b, CAB[b * 3], CAB[b * 3 + 1], CAB[b * 3 + 2]); out[o] = m[0]; out[o + 1] = m[1]; out[o + 2] = m[2]; const a = R[i], e = R[i + 4], c = R[i + 8], w = sqrt(max(0, 1 + a + e + c)) / 2, x = sqrt(max(0, 1 + a - e - c)) / 2, y = sqrt(max(0, 1 - a + e - c)) / 2, z = sqrt(max(0, 1 - a - e + c)) / 2; out[o + 3] = R[i + 7] < R[i + 5] ? -x : x; out[o + 4] = R[i + 2] < R[i + 6] ? -y : y; out[o + 5] = R[i + 3] < R[i + 1] ? -z : z; out[o + 6] = w; } return out; }
  return { cria, anda, ossos, leva, N, NOMES, I, PAI, CAB, ANDARES, AJUSTES, JUNTAS, PERNAS, ARTIC: A, desigual, PRUMO, ar, ar7 };
});
