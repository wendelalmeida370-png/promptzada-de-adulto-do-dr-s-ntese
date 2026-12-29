/* passo: how the horse moves. From its speed and the way it has gone to the place and the turn of every bone (the 72 of the contract), by arithmetic alone:
   no page, no chance, and a frame makes no object, no list and no function. (What an engine boxes by itself, numbers handed from one function to another, is some four to seven
   kilobytes a frame, that die at once: whole places go in lists borrowed for the moment — RAIZ, PREGA, SETA, ONDE, AR — and not number by number.)
     const P = require('./passo.js'), s = P.cria(); P.anda(s, 3.6, 1 / 60);      // s.R: nine numbers a bone, s.t: three — x' = R x + t, from the bind pose to the world
   The horse travels: the way it has gone, s.w metres toward +z, is in those places. Who draws it on the spot takes s.w off (and moves the ground instead).
   The feet command. Each hoof has its own hour; where it lands it stays, to the thousandth, till it rolls over its toe and leaves; between two prints it flies.
   The legs are solved from the ground up — the coffin bone, the pastern (the weight lays it down), the cannon, and then what the leg can do: before, the knee
   locked under weight and the blade sliding on the ribs; behind, stifle and hock tied to one another. The trunk rides on what the feet do; the neck, the
   belly, the ears answer it late, each by its own spring; the tail, the mane and the forelock are chains with weight, that fall, are blown and lie on the body. Change of gait: only the hour and the place of the next falls change.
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
  const RABO = [[1.345, -.655], [1.300, -.745], [1.160, -.797], [.950, -.806], [.720, -.808], [.490, -.806], [.245, -.800]]; for (let i = 0; i < 6; i++) osso('cauda' + (i + 1), i ? 'cauda' + i : 'bacia', 0, RABO[i][0], RABO[i][1]);  // (the dock is the first two and a half; the rest is hair)
  for (const a of [['barriga', 'lombar3', 0, .95, 0], ['costelas', 'torax1', 0, 1.1, .1], ['papada', 'pescoco2', 0, 1.4, .8], ['corcova', 'torax2', 0, 1.4, .4], ['ubere', 'bacia', 0, .98, -.42], ['flancoE', 'lombar2', .2, 1.1, -.28], ['flancoD', 'lombar2', -.2, 1.1, -.28], ['ombroE', 'umeroE', .17, 1.05, .42], ['ombroD', 'umeroD', -.17, 1.05, .42], ['coxaE', 'femurE', .19, 1.1, -.55], ['coxaD', 'femurD', -.19, 1.1, -.55]]) osso(...a);
  // (the mane hangs from three places of the crest, on the right: at each an upper reach, 1 to 3, and the lower reach of the same hair, 4 to 6, that comes later; and one for the few locks that fall to the left)
  const CRINA = [['torax2', -.036, 1.515, .387, 33, .074, .997], ['pescoco2', -.055, 1.745, .658, 8, .786, .618], ['pescoco4', -.050, 1.970, .967, 8, .130, .991], ['pescoco2', .055, 1.700, .621, -8, .792, .610]];  // (the bone, the place, how much the neck's side leans under it, the way the crest runs)
  for (let i = 0; i < 6; i++) osso('crina' + (i + 1), CRINA[i % 3][0], CRINA[i % 3][1], CRINA[i % 3][2], CRINA[i % 3][3]);
  { const a = H(.02, .02), b = H(.12, .03); osso('topete1', 'cabeca', 0, a[1], a[2]); osso('topete2', 'topete1', 0, b[1], b[2]); } osso('sela', 'torax1', 0, 1.41, .12); osso('arreio', 'torax2', 0, 1.0, .7); osso('crinaE', CRINA[3][0], CRINA[3][1], CRINA[3][2], CRINA[3][3]);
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
  const AJUSTES = ['respira', 'narina', 'piscaE', 'piscaD', 'peitoE', 'peitoD', 'tricepsE', 'tricepsD', 'gluteoE', 'gluteoD', 'pernaE', 'pernaD', 'barriga', 'tremor', 'raboAbre', 'raboVai', 'raboVem', 'crinaAbre', 'crinaVai', 'crinaVem'];  // (the last six are the air in the hair: how open the locks are, and the two quarters of the wave that runs down each)
  const JUNTAS = ['escapula', 'ombro', 'cotovelo', 'joelho', 'boleto', 'anca', 'soldra', 'jarrete', 'boletoT'];  // (degrees, for each side: s.junta[k * 2 + side])

  function cria(o) {
    o = o || {}; const s = {
      R: new Float64Array(N * 9), t: new Float64Array(N * 3), w: 0, tempo: 0, v: 0, fase: o.fase || 0, peso: new Float64Array([1, 0, 0]), andar: 0, parado: 1, passada: 1.68, chaos: new Float64Array(4),
      rel: new Float64Array(4), ponta: new Float64Array(8), cai: new Float64Array(8), h: new Float64Array(4), gam: new Float64Array(4), can: new Float64Array(4), um: new Float64Array(4), sai: new Float64Array(12), base: new Float64Array(4), soldra: new Float64Array(4), junta: new Float64Array(18), ajuste: new Float64Array(AJUSTES.length), fio: 0, fio2: 1, falta: new Float64Array(4), tempoV: new Float64Array(4), bz: new Float64Array(4), gira: new Float64Array(4), folga: new Float64Array(2), quer: 0, curva: 0, conta: 0,
      ang: new Float64Array(N * 3), lev: new Float64Array(N * 3), mx: new Float64Array(72), mv: new Float64Array(72), ant: new Float64Array(18), novo: 1, L: new Float64Array(9), p: new Float64Array(3), hp: new Float64Array(NP * 3), hv: new Float64Array(NP * 3), hq: new Float64Array(NP * 3), hd: new Float64Array(NP * 3), ha: new Float64Array(CAD.length * 3), a1: new Float64Array(4), a2: new Float64Array(4), q: new Float64Array(5), z0: new Float64Array(24), z1: new Float64Array(24), dz: new Float64Array(24), pas: new Float64Array(4), apoioDe: new Float64Array(4), passo: 0, ida: -1 };
    for (let i = 0; i < 4; i++) { const p = PERNAS[i]; s.rel[i] = .5; s.ponta[i * 2] = p.sx * (p.tras ? A.pontaT[0] : A.ponta[0]); s.ponta[i * 2 + 1] = (p.tras ? A.pontaT[2] : A.ponta[2]) + parada(i, 0); s.apoioDe[i] = .63; s.soldra[i] = SOLDRA; s.um[i] = F.um.g; }
    if (o.v) { s.parado = 0; const g = qual(o.v, 0); s.andar = g; s.peso.fill(0); s.peso[g] = 1; s.v = o.v; for (let i = 0; i < 4; i++) { const an = ANDARES[g], d = apoioDe(an, o.v, i), q = frac(s.fase - an.hora[i]), S = an.passada(o.v); s.rel[i] = q < d ? q / d : 1 + (q - d) / (1 - d); s.apoioDe[i] = d; const p = PERNAS[i], x = p.sx * an.largo[p.tras ? 0 : 1]; s.ponta[i * 2] = x; s.ponta[i * 2 + 1] = PRUMO[p.tras ? 0 : 1] + an.prumo[p.tras ? 0 : 1] + (q < d ? d / 2 - q : -d / 2 - (q - d)) * S; s.sai[i * 3] = x; s.sai[i * 3 + 1] = .2; s.sai[i * 3 + 2] = s.ponta[i * 2 + 1] - .05; } }
    anda(s, o.v || 0, 1e-4); return s;
  }
  const apoioDe = (a, v, i) => a.apoio(v) - (PERNAS[i].tras ? 0 : a.antes);  // (the fore foot leaves a little sooner: it must be gone when the hind one comes)
  const qual = (v, g) => { const a = [2.35, 4.8], b = [2.05, 4.3]; let k = g; while (k < 2 && v > a[k]) k++; while (k > 0 && v < b[k - 1]) k--; return k; };

  // ---- turning and placing
  function vira(R, o, a, b, c) { const ca = cos(a), sa = sin(a), cb = cos(b), sb = sin(b), cc = cos(c), sc = sin(c); R[o] = cb * cc + sb * sa * sc; R[o + 1] = -cb * sc + sb * sa * cc; R[o + 2] = sb * ca; R[o + 3] = ca * sc; R[o + 4] = ca * cc; R[o + 5] = -sa; R[o + 6] = -sb * cc + cb * sa * sc; R[o + 7] = sb * sc + cb * sa * cc; R[o + 8] = cb * ca; }  // (R = Ry Rx Rz)
  const PENDE = new Float64Array(2);  // (one more turn, about its father's x and then z: what lays an ear back. Zero but while an ear is hung)
  /** A bone from its own turn (s.ang: x, y, z) and shift (s.lev), hung on its father. */
  function pendura(s, b) {
    const L = s.L, R = s.R, t = s.t, i = b * 9, j = b * 3, p = PAI[b], x = CAB[j], y = CAB[j + 1], z = CAB[j + 2]; vira(L, 0, s.ang[j], s.ang[j + 1], s.ang[j + 2]);
    if (PENDE[0] !== 0) { const ca = cos(PENDE[0]), sa = sin(PENDE[0]), cc = cos(PENDE[1]), sc = sin(PENDE[1]); for (let k = 0; k < 3; k++) { const u = L[k] * cc - L[k + 3] * sc, w = L[k] * sc + L[k + 3] * cc, o = L[k + 6]; L[k] = u; L[k + 3] = w * ca - o * sa; L[k + 6] = w * sa + o * ca; } }
    const lx = x + s.lev[j] - (L[0] * x + L[1] * y + L[2] * z), ly = y + s.lev[j + 1] - (L[3] * x + L[4] * y + L[5] * z), lz = z + s.lev[j + 2] - (L[6] * x + L[7] * y + L[8] * z);
    if (p < 0) { for (let k = 0; k < 9; k++) R[i + k] = L[k]; t[j] = lx; t[j + 1] = ly; t[j + 2] = lz; return; }
    const P = p * 9, q = p * 3; for (let r = 0; r < 3; r++) { const a = R[P + r * 3], c = R[P + r * 3 + 1], d = R[P + r * 3 + 2]; R[i + r * 3] = a * L[0] + c * L[3] + d * L[6]; R[i + r * 3 + 1] = a * L[1] + c * L[4] + d * L[7]; R[i + r * 3 + 2] = a * L[2] + c * L[5] + d * L[8]; t[j + r] = a * lx + c * ly + d * lz + t[q + r]; }
  }
  /** Where a point of the bind pose is, carried by a bone (into s.p). */
  function leva(s, b, x, y, z) { const R = s.R, i = b * 9, j = b * 3, p = s.p; p[0] = R[i] * x + R[i + 1] * y + R[i + 2] * z + s.t[j]; p[1] = R[i + 3] * x + R[i + 4] * y + R[i + 5] * z + s.t[j + 1]; p[2] = R[i + 6] * x + R[i + 7] * y + R[i + 8] * z + s.t[j + 2]; return p; }
  /** Where the head of bone c is, carried by bone b (into s.p). */
  function onde(s, b, c) { const R = s.R, i = b * 9, j = b * 3, p = s.p, x = CAB[c * 3], y = CAB[c * 3 + 1], z = CAB[c * 3 + 2]; p[0] = R[i] * x + R[i + 1] * y + R[i + 2] * z + s.t[j]; p[1] = R[i + 3] * x + R[i + 4] * y + R[i + 5] * z + s.t[j + 1]; p[2] = R[i + 6] * x + R[i + 7] * y + R[i + 8] * z + s.t[j + 2]; return p; }
  /** A leg's bone put in the world: pitched by a, in the leg's plane turned out by w and leaning by g, its joint at m (three numbers). */
  function finca(s, b, a, g, m, w) { const R = s.R, i = b * 9, j = b * 3, ca = cos(a), sa = sin(a), cg = cos(g), sg = sin(g), cw = w ? cos(w) : 1, sw = w ? sin(w) : 0, X = CAB[j], Y = CAB[j + 1], Z = CAB[j + 2]; R[i] = cg * cw; R[i + 1] = cg * sw * sa - sg * ca; R[i + 2] = cg * sw * ca + sg * sa; R[i + 3] = sg * cw; R[i + 4] = sg * sw * sa + cg * ca; R[i + 5] = sg * sw * ca - cg * sa; R[i + 6] = -sw; R[i + 7] = cw * sa; R[i + 8] = cw * ca; s.t[j] = m[0] - (R[i] * X + R[i + 1] * Y + R[i + 2] * Z); s.t[j + 1] = m[1] - (R[i + 3] * X + R[i + 4] * Y + R[i + 5] * Z); s.t[j + 2] = m[2] - (R[i + 6] * X + R[i + 7] * Y + R[i + 8] * Z); }
  /** One spring: k its place in the state; alvo: where it is drawn; f: turns a second; am: how soon it dies (1: no swing). */
  function segue(s, k, alvo, f, am, dt) { const w = PI2 * f; let n = max(1, Math.ceil(dt * w * 2.2)); const h = dt / n; for (; n--;) { s.mv[k] += (w * w * (alvo - s.mx[k]) - 2 * am * w * s.mv[k]) * h; s.mx[k] += s.mv[k] * h; } return s.mx[k]; }

  // ---- what hangs. The tail, the mane and the forelock are chains of points with weight, hung from the bones in an air that stands still while the horse goes through it: they fall, they are late, they are blown, and they lie on the body, never in it.
  // Only the dock has muscles. The rest is hair: weight, a little stiffness, and much air in it.
  const f64 = (...a) => Float64Array.from(a), CAD = []; let NP = 0;
  /** l: the lengths of the links; ar: how the air takes hold of each (the pull, for each metre a second squared); puxa: how strongly each is drawn to where the body wants it, reto: and to go straight on from the one above (radians a second: a spring's own beat); roca: how soon a bend dies, hair rubbing on hair (a second); mole: how soon a swing does, in the air that goes along with the horse; grossa: how thick it is where it touches; planos: how many planes it lies on (0: the haunches and the legs, that are round). */
  const cadeia = (l, ar, puxa, reto, roca, mole, grossa, planos) => { CAD.push({ k: CAD.length, a: NP, n: l.length, l: Float64Array.from(l), ar, puxa, reto, roca, mole, grossa, planos }); NP += l.length + 1; };
  cadeia(RABO.slice(1).map((c, i) => sqrt((c[0] - RABO[i][0]) * (c[0] - RABO[i][0]) + (c[1] - RABO[i][1]) * (c[1] - RABO[i][1]))), f64(.02, .05, .12, .17, .21, .28), f64(150, 90, 9, 0, 0, 0), f64(0, 0, 7, 5, 4.5, 4), f64(4, 6, 13, 13, 13, 13), 2.4, f64(.040, .052, .054, .048, .058, .064), 0);
  for (let i = 0; i < 4; i++) cadeia([.11, .13], f64(.13, .22), f64(10, 5), f64(0, 9), f64(7, 11), 3.5, f64(0, 0), 1);
  cadeia([.105, .12], f64(.085, .135), f64(24, 13), f64(0, 9), f64(9, 11), 2, f64(.004, .006), 2);
  const RAIZ = f64(0, 0, 0), PREGA = f64(0, 0, 0), SETA = new Float64Array(9);  // (the root of the leg now being solved; where the chain now being moved is hung; the line `aponta` turns)
  const AR = f64(0, 0, 0), ONDE = f64(0, 0, 0, 0), REDONDO = new Float64Array(6 * 8), PLANO = new Float64Array(2 * 4), VELHO = new Float64Array(8 * 3);  // (the air; the point that is asked about and how thick it is there — numbers given to a function by hand are boxed, thirty kilobytes a frame —; what the chain now being moved may touch; where its points were: borrowed for the moment, nobody's)
  /** Is a point of a chain, ONDE (x, y, z from where the chain hangs, and its thickness), in the body? What it lacks to be out is left in s.p. perna: ask of the legs, that go through the tail and part it, not of what it lies on. */
  function toca(s, c, perna) {
    const p = s.p, x = ONDE[0], y = ONDE[1], z = ONDE[2], g = ONDE[3]; let foi = false; p[0] = p[1] = p[2] = 0;
    if (c.planos) { let q = 9, m = 0; for (let k = 0; k < c.planos * 4; k += 4) { const e = g + PLANO[k + 3] - x * PLANO[k] - y * PLANO[k + 1] - z * PLANO[k + 2]; if (e < q) { q = e; m = k; } } if (q <= 0) return false; p[0] = PLANO[m] * q; p[1] = PLANO[m + 1] * q; p[2] = PLANO[m + 2] * q; return true; }  // (it is in only if it is behind all of them, and goes out by the nearest)
    for (let k = 0; k < 48; k += 8) {
      if (k % 24 > 0 !== perna) continue; const Q = REDONDO, ex = Q[k + 3] - Q[k], ey = Q[k + 4] - Q[k + 1], ez = Q[k + 5] - Q[k + 2], X = x + p[0] - Q[k], Y = y + p[1] - Q[k + 1], Z = z + p[2] - Q[k + 2], u = lim((X * ex + Y * ey + Z * ez) / (ex * ex + ey * ey + ez * ez), 0, 1), dx = X - ex * u, dy = Y - ey * u, dz = Z - ez * u, r = mist(Q[k + 6], Q[k + 7], u) + g, d2 = dx * dx + dy * dy + dz * dz;
      if (d2 < r * r) { const d = sqrt(d2) || 1e-6, q = (r - d) / d; foi = true; p[0] += dx * q; p[1] += dy * q; p[2] += dz * q; }
    }
    return foi;
  }
  /** Chain c for dt seconds, hung at PREGA. s.hq: where the body wants each link to point (a unit vector each), in the world. */
  function cai(s, c, dt) {
    const ax = PREGA[0], ay = PREGA[1], az = PREGA[2], p = s.hp, v = s.hv, q = s.hq, d = s.hd, a = c.a * 3, n = c.n, k = c.k * 3, A = s.ha, fim = a + n * 3; let o;
    if (s.novo || dt > .25) { p[a] = ax; p[a + 1] = ay; p[a + 2] = az; for (o = a + 3; o < fim + 3; o++) p[o] = p[o - 3] + q[o] * c.l[((o - a) / 3 | 0) - 1]; for (o = a; o < fim + 3; o++) { v[o] = 0; d[o] = q[o]; } A[k] = ax; A[k + 1] = ay; A[k + 2] = az; if (dt > .25) return; }
    const N = max(1, Math.ceil(dt * 240 - 1e-6)), h = dt / N, mole = 1 - exp(-c.mole * h), pega = 1 - exp(-22 * h), bx = A[k], by = A[k + 1], bz = A[k + 2], vx = (ax - bx) / dt, vy = (ay - by) / dt, vz = (az - bz) / dt;
    for (let j = 1; j <= N; j++) {
      const u = j / N, ox = bx + (ax - bx) * u, oy = by + (ay - by) * u, oz = bz + (az - bz) * u; v[a] = vx; v[a + 1] = vy; v[a + 2] = vz;
      // the weight; the air, that takes hold of hair across it and slips along; the muscles of the dock; the stiffness of the hair, and its rubbing
      for (let i = 1; i <= n; i++) {
        o = a + i * 3; const L = c.l[i - 1], tx = (p[o] - p[o - 3]) / L, ty = (p[o + 1] - p[o - 2]) / L, tz = (p[o + 2] - p[o - 1]) / L, wx = v[o] - AR[0], wy = v[o + 1] - AR[1], wz = v[o + 2] - AR[2], al = wx * tx + wy * ty + wz * tz, nx = wx - al * tx, ny = wy - al * ty, nz = wz - al * tz, f = min(c.ar[i - 1] * sqrt(nx * nx + ny * ny + nz * nz), 90), e = min(c.ar[i - 1] * .10 * abs(al), 90) * al;
        v[o] -= h * (f * nx + e * tx); v[o + 1] -= h * (f * ny + e * ty + 9.81); v[o + 2] -= h * (f * nz + e * tz); const m = c.puxa[i - 1], m2 = m * m * h, mv = min(1.2 * m * h, 1), r = i > 1 ? c.reto[i - 1] : 0, r2 = r * r * h, rv = c.roca[i - 1] * h, g = i > 1 ? L / c.l[i - 2] : 0;
        v[o] -= mole * v[o]; v[o + 1] -= mole * v[o + 1]; v[o + 2] -= mole * (v[o + 2] - s.v);
        ONDE[0] = p[o] - ox; ONDE[1] = p[o + 1] - oy; ONDE[2] = p[o + 2] - oz; ONDE[3] = c.grossa[i - 1] + .012;
        if (!c.planos && i > 1 && toca(s, c, true)) { v[o] += 420 * h * s.p[0]; v[o + 1] += 420 * h * s.p[1]; v[o + 2] += 420 * h * s.p[2]; }  // (a hock that passes goes some way into the hair, and pushes it softly)
        if (c.planos === 1 && (p[o] - p[a]) * PLANO[0] + (p[o + 1] - p[a + 1]) * PLANO[1] + (p[o + 2] - p[a + 2]) * PLANO[2] < .012) { v[o] += pega * (vx - v[o]); v[o + 1] += pega * (vy - v[o + 1]); v[o + 2] += pega * (vz - v[o + 2]); }  // (what lies on the neck goes with it)
        for (let k = 0; k < 3; k++) { const q0 = p[o + k - 3], v0 = v[o + k - 3]; if (m) v[o + k] += m2 * (q0 + L * (d[o + k] + (q[o + k] - d[o + k]) * u) - p[o + k]) + mv * (v0 - v[o + k]); v[o + k] += r2 * (q0 + g * (q0 - (i > 1 ? p[o + k - 6] : q0)) - p[o + k]) * (i > 1 ? 1 : 0) + rv * (v0 + (i > 1 ? g * (v0 - v[o + k - 6]) : 0) - v[o + k]); }
      }
      for (o = a + 3; o < fim + 3; o++) { VELHO[o - a] = p[o]; p[o] += v[o] * h; } p[a] = ox; p[a + 1] = oy; p[a + 2] = oz;
      // it does not stretch, and it does not go in
      for (let z = 0; z < 7; z++) for (let i = 1; i <= n; i++) {
        o = a + i * 3; const L = c.l[i - 1], x = p[o] - p[o - 3], y = p[o + 1] - p[o - 2], w = p[o + 2] - p[o - 1], e = (sqrt(x * x + y * y + w * w) || 1e-9), f = (1 - L / e) * (i === 1 || z === 6 ? 1 : .5), g = i === 1 || z === 6 ? 0 : (1 - L / e) * .5; p[o] -= x * f; p[o + 1] -= y * f; p[o + 2] -= w * f; if (g) { p[o - 3] += x * g; p[o - 2] += y * g; p[o - 1] += w * g; }
        if (z === 6) continue; ONDE[0] = p[o] - ox; ONDE[1] = p[o + 1] - oy; ONDE[2] = p[o + 2] - oz; ONDE[3] = c.grossa[i - 1]; if (toca(s, c, false)) { p[o] += s.p[0]; p[o + 1] += s.p[1]; p[o + 2] += s.p[2]; } if (c.planos || i === 1) continue;
        ONDE[0] = .5 * (p[o] + p[o - 3]) - ox; ONDE[1] = .5 * (p[o + 1] + p[o - 2]) - oy; ONDE[2] = .5 * (p[o + 2] + p[o - 1]) - oz; ONDE[3] = .5 * (c.grossa[i - 1] + c.grossa[i - 2]); if (toca(s, c, false)) for (let e = 0; e < 3; e++) { p[o + e] += s.p[e]; p[o + e - 3] += s.p[e]; }
      }
      for (o = a + 3; o < fim + 3; o++) v[o] = (p[o] - VELHO[o - a]) / h;
    }
    A[k] = ax; A[k + 1] = ay; A[k + 2] = az; for (o = a; o < fim + 3; o++) d[o] = q[o];
  }
  /** Bone b goes with bone p and is besides turned the short way from where a line of the bind pose points then (SETA, the first three) to where it must (the next three); its head stands at the last three. */
  function aponta(s, b, p) {
    const x = SETA[0], y = SETA[1], z = SETA[2], X = SETA[3], Y = SETA[4], Z = SETA[5], R = s.R, i = b * 9, q = p * 9, L = s.L, ax = R[q] * x + R[q + 1] * y + R[q + 2] * z, ay = R[q + 3] * x + R[q + 4] * y + R[q + 5] * z, az = R[q + 6] * x + R[q + 7] * y + R[q + 8] * z, vx = ay * Z - az * Y, vy = az * X - ax * Z, vz = ax * Y - ay * X, k = 1 / max(1 + ax * X + ay * Y + az * Z, 1e-3), c = ax * X + ay * Y + az * Z;
    L[0] = c + vx * vx * k; L[1] = vx * vy * k - vz; L[2] = vx * vz * k + vy; L[3] = vx * vy * k + vz; L[4] = c + vy * vy * k; L[5] = vy * vz * k - vx; L[6] = vx * vz * k - vy; L[7] = vy * vz * k + vx; L[8] = c + vz * vz * k; poeR(s, b, q);
  }
  /** (R of b = L times the nine numbers of s.R at q; and its head put where SETA says.) */
  function poeR(s, b, q) { const R = s.R, L = s.L, i = b * 9, j = b * 3, T = VELHO; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) T[r * 3 + c] = L[r * 3] * R[q + c] + L[r * 3 + 1] * R[q + 3 + c] + L[r * 3 + 2] * R[q + 6 + c]; for (let e = 0; e < 9; e++) R[i + e] = T[e]; const x = CAB[j], y = CAB[j + 1], z = CAB[j + 2]; s.t[j] = SETA[6] - (R[i] * x + R[i + 1] * y + R[i + 2] * z); s.t[j + 1] = SETA[7] - (R[i + 3] * x + R[i + 4] * y + R[i + 5] * z); s.t[j + 2] = SETA[8] - (R[i + 6] * x + R[i + 7] * y + R[i + 8] * z); }

  // ---- the leg
  /** The hind leg's reach for an angle of the stifle: the hock follows it (the two cords that tie them). */
  const jarreteDe = q => { const x = .92 * (q - SOLDRA); return JARRETE + (x > 0 ? 19 * G * Math.tanh(x / (19 * G)) : x * (1 + .34 * (1 - exp(x / (16 * G))))); };  // (it never opens to a straight line; far folded, the cannon's own cord pulls it faster than the stifle)
  function alcance(q) { const h = jarreteDe(q), a = -(PI - q), b = a + (PI - h); const y = T.fe.l + T.ti.l * cos(a) + T.ca.l * cos(b), z = T.ti.l * sin(a) + T.ca.l * sin(b); return y * y + z * z; }
  /** Puts the three long bones of leg i at their hangs (from straight down, forward positive), the root at RAIZ, in a plane leaning by g; the fetlock's place is left in s.p. */
  function monta(s, i, g, a1, a2, a3) {
    const p = PERNAS[i], b = p.b, w = s.gira[i], tr = p.tras, l = p.sx > 0 ? 0 : 1, J = s.junta; finca(s, b[1], (tr ? T.fe.g : F.um.g) - a1, g, RAIZ, w); finca(s, b[2], (tr ? T.ti.g : F.an.g) - a2, g, onde(s, b[1], b[2]), w);
    finca(s, b[3], (tr ? T.ca.g : F.ca.g) - a3, g, onde(s, b[2], b[3]), w); onde(s, b[3], b[4]);
    if (tr) { J[10 + l] = a1 / G; J[12 + l] = 180 - (a1 - a2) / G; J[14 + l] = 180 - (a3 - a2) / G; } else { J[2 + l] = 180 - (a1 - F.um.g) / G; J[4 + l] = 180 - (a2 - a1) / G; J[6 + l] = 180 - (a2 - a3) / G; }
  }
  /** Leg i standing: toe on (cx, cz), the hoof pitched by teta, the pastern nu behind the cannon. The pastern hangs from the cannon and the cannon stands on the pastern: the hang that agrees with itself, by secants. Fetlock left in s.q, cannon's hang and lean too. */
  function apoia(s, i, cx, cz, teta, nu, poe) {
    const tr = PERNAS[i].tras, toe = tr ? TOE_T : TOE_F, qu = tr ? T.qu : F.qu, ay = toe[0] * cos(teta) - toe[1] * sin(teta) + max(0, -sin(teta)) * .122, az = toe[0] * sin(teta) + toe[1] * cos(teta), Q = s.q; let c = s.can[i], c0 = 0, e0 = 0, gm = s.gam[i];
    for (let k = 0; k < 7; k++) {
      const qy = -qu.l * cos(c + nu), qz = qu.l * sin(c + nu); Q[0] = cx + sin(gm) * qy; Q[1] = ay - cos(gm) * qy; Q[2] = cz + az - qz; Q[3] = c; Q[4] = gm; const gu = gm; perna(s, i, poe); const e = s.can[i] - c; gm = s.gam[i];
      if (abs(e) < 1e-6 && abs(gu - gm) < 1e-6 || k === 6) break; const n = k && abs(e - e0) > 1e-9 ? c - lim(e * (c - c0) / (e - e0), -.25, .25) : s.can[i]; c0 = c; e0 = e; c = n;
    }
  }
  /** A leg does not come to its full length with a knock: the last hundredth and a half is given ever more slowly (what is lacking, the sling gives). */
  const macio = (d, L) => { const a = L * .985, h = L - a; return d <= a ? d : a + h * Math.tanh((d - a) / h); }, LONGE = sqrt(alcance(160 * G));
  /** Solves leg i for a fetlock at s.q, its root at RAIZ. Leaves the cannon's hang in s.can, the lean of the leg in s.gam; sets the bones when `poe`. */
  function perna(s, i, poe) {
    const p = PERNAS[i], Q = s.q, dx = Q[0] - RAIZ[0], dy = Q[1] - RAIZ[1], dz = Q[2] - RAIZ[2], tx = (p.tras ? T.dx : F.dx) * p.sx, r = sqrt(dx * dx + dy * dy), g = Math.asin(lim(tx / r, -1, 1)) - atan2(dx, dy) ; let gam = g; gam = atan2(sin(gam), cos(gam)); if (abs(gam) > PI / 2) gam = atan2(sin(PI - Math.asin(lim(tx / r, -1, 1)) - atan2(dx, dy)), cos(PI - Math.asin(lim(tx / r, -1, 1)) - atan2(dx, dy)));
    s.gam[i] = gam; const cg = cos(gam), sg = sin(gam), qy = -dx * sg + dy * cg, d = sqrt(qy * qy + dz * dz), dn = baixo(qy, dz), b = p.b;
    if (p.tras) {
      let lo = 58 * G, hi = 160 * G, q = s.soldra[i]; const de = macio(d, LONGE), D2 = de * de; s.falta[i] = d - de; for (let k = 0; k < 26; k++) { const e = alcance(q) - D2; if (abs(e) < 1e-10) break; if (e > 0) hi = q; else lo = q; const dq = (alcance(q + 1e-4) - alcance(q)) * 1e4; let n = q - e / dq; if (!(n > lo && n < hi)) n = .5 * (lo + hi); q = n; } s.soldra[i] = q;
      const h = jarreteDe(q), a = -(PI - q), c = a + (PI - h), y0 = T.fe.l + T.ti.l * cos(a) + T.ca.l * cos(c), z0 = T.ti.l * sin(a) + T.ca.l * sin(c), v = dn - atan2(z0, y0), fe = v, ti = v + a, ca = v + c; s.can[i] = ca; s.a1[i] = fe; s.a2[i] = ti; if (poe) monta(s, i, gam, fe, ti, ca);
    } else {
      const l1 = F.um.l, l2 = F.vara.l, dd = macio(d, (l1 + l2) * .9992); s.falta[i] = d - dd; let um = dn - acos(lim((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1));
      let ey = -l1 * cos(um), ez = l1 * sin(um), e = sqrt((qy - ey) * (qy - ey) + (dz - ez) * (dz - ez));
      if (e > l2) { um = dn - acos(lim((l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd), -1, 1)); ey = -l1 * cos(um); ez = l1 * sin(um); e = min(sqrt((qy - ey) * (qy - ey) + (dz - ez) * (dz - ez)), l2); }
      s.um[i] = um; const g2 = baixo(qy - ey, dz - ez), la = F.an.l, lb = F.ca.l, B = acos(lim((la * la + e * e - lb * lb) / (2 * la * e), -1, 1)), an = g2 + B, ca = baixo(qy - ey + la * cos(an), dz - ez - la * sin(an)); s.can[i] = ca; s.a1[i] = um; s.a2[i] = an; if (poe) monta(s, i, gam, um, an, ca);
    }
  }

  const MUDA = [3.2, 3.6, 4.4], VOO = f64(0, 0, 0, 0, 0);  // (how soon each gait takes over, a second; the flight now being told: what a joint's old speed is worth by now, and its new one, then the same two at the end of the flight; and how much of the way is done)
  /** A joint on its way through the air: from what it was, and how fast it went, when the ground let it go (s.z0, s.dz at o) to where the ground will want it (a1), and how fast that will take it back (d1). */
  const voa = (s, o, a1, d1) => { const a0 = s.z0[o], d0 = s.dz[o]; return a0 + d0 * VOO[0] + d1 * VOO[1] + (a1 - a0 - d0 * VOO[2] - d1 * VOO[3]) * VOO[4]; };
  const abaixa = (q, teto) => q - .5 * (q - teto + sqrt((q - teto) * (q - teto) + .011));  // (an angle that comes softly under its ceiling)

  // ---- one step of time
  function anda(s, v, dt) {
    const w0 = s.w; s.w += v * dt; s.tempo += dt; s.v = v; const ds = v * dt, W = s.peso, g = qual(v, s.andar); s.andar = g;
    // the gait turns into another over about half a stride; the numbers of the two are mixed, and the feet find their new hours by themselves
    { const k = 1 - exp(-dt * MUDA[g]); let q = 0; for (let j = 0; j < 3; j++) { W[j] += ((j === g ? 1 : 0) - W[j]) * k; if (W[j] < 1e-4) W[j] = 0; q += W[j]; } for (let j = 0; j < 3; j++) W[j] /= q; }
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
    for (let q = 0; q < LOMBO.length; q++) { const n = LOMBO[q], k = I[n.n] * 3; an[k] = dobra * n.x + cede * n.c; an[k + 1] = -guina * n.y + onda * n.o; an[k + 2] = -tomba * n.z; }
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
      if (tr) { onde(s, I.bacia, b[1]); x = s.p[0]; y = s.p[1]; z = s.p[2]; }
      else {
        const bz = (s.novo ? tz : s.base[i]) - s.w, vb = s.novo ? 0 : lim((bz - s.bz[i]) / dt, -14, 14); s.bz[i] = bz;  // (the blade goes before the foot: it is already coming back when the hoof falls)
        const vai = lim((bz + vb * .022 - prumo) / .58, -1.12, 1.12), sig = segue(s, 8 + l, -vai * (11.8 - 1.4 * W[2]) * G + 1.0 * G, 13, 1, dt), escorre = .006 * (1.0 * G - sig) / (11.8 * G), desce = segue(s, 10 + l, (ch ? -.038 + .054 * sin(PI * min(r * 1.02, 1)) : -.038) * vivo, 7, .8, dt), e = b[0] * 3, c = cos(sig), q = sin(sig), dy = CAB[e + 1] - PIVO[0], dz = CAB[e + 2] - PIVO[1];
        an[e] = sig; an[e + 2] = 0; lv[e + 1] = desce + dy * c - dz * q - dy; lv[e + 2] = escorre * vivo + dy * q + dz * c - dz; lv[e] = 0; pendura(s, b[0]); onde(s, b[0], b[1]); x = s.p[0]; y = s.p[1]; z = s.p[2]; s.junta[l] = sig / G;
      }
      RAIZ[0] = x; RAIZ[1] = y; RAIZ[2] = z; const chF = chega * G, V = (1 - d) * S * vivo, VV = max((1 - d) * S, .2), k1 = lim((.055 + .040 * W[1] + .19 * W[2]) / VV, .03, .16), k2 = lim((.035 + .040 * W[1] + .15 * W[2]) / VV, .025, .12), nu = (180 - bol) * G, k6 = i * 6, z0 = s.z0, z1 = s.z1, dz = s.dz, qu_ = qu;
      if (ch) {
        s.gira[i] = 0; const fo = tr ? s.folga[p.sx > 0 ? 0 : 1] : 0, rl = tr ? rolaT : rola, teta = fo * 33 * G + (r < .10 ? chF * (1 - suave(r / .10)) : r > rl ? (tr ? ergueT : ergue) * G * Math.pow((r - rl) / (1 - rl), 1.7) : 0) * vivo; apoia(s, i, tx, tz, teta, nu - fo * 40 * G, true); const Q = s.q, px = Q[0], py = Q[1], pz = Q[2];
        // what the leg cannot reach, the blade follows down on its sling
        const fa = s.falta[i]; if (fa > 1e-9) { const q = fa / sqrt((px - x) * (px - x) + (py - y) * (py - y) + (pz - z) * (pz - z)), e = b[tr ? 1 : 0] * 3; { s.t[e] += (px - x) * q; s.t[e + 1] += (py - y) * q; s.t[e + 2] += (pz - z) * q; x += (px - x) * q; y += (py - y) * q; z += (pz - z) * q; } RAIZ[0] = x; RAIZ[1] = y; RAIZ[2] = z; perna(s, i, true); s.falta[i] = fa; }
        const pas = Q[3] + nu - fo * 40 * G; finca(s, b[4], qu.g - pas, Q[4], Q); finca(s, b[5], teta, 0, onde(s, b[4], b[5]));
        // what each joint was and how fast it went, for the moment it lets go (per flight)
        const Ts = dt * v / max(V, 1e-6), n0 = s.a1[i], n1 = s.a2[i], n2 = s.can[i], n3 = s.gam[i], n4 = teta - (qu.g - pas), n5 = tz - s.w, ok = s.h[i] < 1 && !s.novo && v > .12; for (let k = 0; k < 6; k++) { const n = k === 0 ? n0 : k === 1 ? n1 : k === 2 ? n2 : k === 3 ? n3 : k === 4 ? n4 : n5; dz[k6 + k] = ok ? (n - z0[k6 + k]) / Ts : 0; z0[k6 + k] = n; } s.base[i] = tz;
      } else {
        // where the ground will want each joint at the fall, and how fast it will then take it back: the leg solved on its next print, twice
        const falta = (1 - tau) * V, E = suave(tau) * .4 + .6 * (tau * tau * tau * (tau * (tau * 6 - 15) + 10)), e1 = k1 * (1 - exp(-tau / k1)), e2 = k2 * exp(-(1 - tau) / k2), e20 = k2 * exp(-1 / k2), e11 = k1 * (1 - exp(-1 / k1)); let nu1 = 0; for (let j = 0; j < 3; j++) if (W[j]) nu1 += W[j] * le(tr ? ANDARES[j].boletoT : ANDARES[j].boletoF, 0); nu1 = (180 - mist(nu1, 142 + (tr ? 3 : 0), s.parado)) * G;
        const m0 = s.can[i], mg = s.gam[i], ms = s.soldra[i], zq = z + falta, Q = s.q, cz = s.cai[m2 + 1]; s.can[i] = z1[k6 + 2] || m0; s.soldra[i] = s.pas[i] || ms; const h = .02; RAIZ[2] = zq + V * h; apoia(s, i, s.cai[m2], cz, chF * vivo, nu1, false); const g0 = s.a1[i], g1 = s.a2[i], g2 = s.can[i], g3 = s.gam[i]; RAIZ[2] = zq; apoia(s, i, s.cai[m2], cz, chF * vivo, nu1, false); RAIZ[2] = z; s.pas[i] = s.soldra[i];
        const f0 = s.a1[i], f1 = s.a2[i], f2 = s.can[i], f3 = s.gam[i], f4 = chF * vivo - (qu.g - Q[3] - nu1); z1[k6 + 2] = f2;
        VOO[0] = e1; VOO[1] = e2 - e20; VOO[2] = e11; VOO[3] = k2 - e20; VOO[4] = E;
        let a1 = voa(s, k6, f0, (g0 - f0) / h), a2 = voa(s, k6 + 1, f1, (g1 - f1) / h), a3 = voa(s, k6 + 2, f2, (g2 - f2) / h), gm = voa(s, k6 + 3, f3, (g3 - f3) / h), hf = voa(s, k6 + 4, f4, 0); s.base[i] = s.w + voa(s, k6 + 5, cz - s.w - falta, -V);
        const teto = (-18 + 17 * W[2]) * G; if (tr) { const w = suave(tau / .24) * suave((1 - tau) / .26) * mist(1, .4, s.parado); let q = PI - (a1 - a2); q = mist(q, sol * G * (1 + .025 * desigual(s.conta / 1.3, 30 + i)), w); a1 = mist(a1, fem * G, w); dob = max(0, 128 * G - q) * w; a2 = a1 - (PI - q); a3 = a2 + PI - jarreteDe(q); s.soldra[i] = q; } else { a1 = abaixa(a1, teto) + (z0[k6] - abaixa(z0[k6], teto)) * (1 - E) + (f0 - abaixa(f0, teto)) * E; a2 += lev; a3 = min(a3 + lev, a2 - 2.6 * G) - dob; }  // (the elbow lies against the ribs: it does not go before the point of the shoulder)
        s.can[i] = a3; s.gam[i] = gm; s.a1[i] = a1; s.a2[i] = a2;
        // the folded stifle goes out, round the belly; the foot stays on its own track
        if (tr) { const w = p.sx * 10 * G * suave(dob / (50 * G)) * vivo, zf = T.fe.l * sin(a1) + T.ti.l * sin(a2) + T.ca.l * sin(a3), yf = T.fe.l * cos(a1) + T.ti.l * cos(a2) + T.ca.l * cos(a3); s.gira[i] = w; gm += p.sx * W[2] * vivo * .085 * sin(PI * tau) - sin(w) * zf / yf; }
        // no edge of the hoof brushes the ground: what lacks (it is little) the sling of the shoulder and the hip's own give take up, the whole leg at once
        monta(s, i, gm, a1, a2, a3); const pas = a3 + nu, m = s.p; finca(s, b[4], qu.g - pas, gm, m, s.gira[i]); onde(s, b[4], b[5]); const th = qu.g - pas + hf + cas, py1 = m[1] - toe[0] * cos(th) + toe[1] * sin(th), perto = min(tau, 1 - tau), sob = .05 * perto - min(py1, py1 + .122 * sin(th)), mole = .05 * perto, sobe = .5 * (sob + sqrt(sob * sob + mole * mole)); finca(s, b[5], th, gm * (1 - E), m); s.chaos[i] = sob;
        for (let k = tr ? 1 : 0; k < 6; k++) s.t[b[k] * 3 + 1] += sobe;
      }
      s.h[i] = ch ? 0 : r; s.junta[(tr ? 16 : 8) + l] = bol;
    }
    late(s, dt, f, vivo, rabo, v); s.novo = 0; return s;
  }
  const LOMBO = [{ n: 'lombar1', c: .3, x: .30, y: .30, z: .4, o: .5 }, { n: 'lombar2', c: .5, x: .28, y: .25, z: .2, o: .5 }, { n: 'lombar3', c: .7, x: .24, y: .2, z: .1, o: .3 }, { n: 'torax1', c: .7, x: .16, y: .15, z: .05, o: -.5 }, { n: 'torax2', c: .4, x: .06, y: .1, z: 0, o: -.8 }], ORDEM = [0, 1, 2, 3, 4, 5, 6];

  const sopro = (T, k, r) => desigual(T * r, k), carga = r => r < 1 ? sin(PI * Math.pow(r, .8)) : 0;  // (a gust, r turns quicker than the clock; how hard a leg bears, by its own hour)
  // (the tail's strokes, by the clock)
  const abana = (x, parado) => { const C = 9.6, k = floor(x / C); let o = 0; for (let c = k - 1; c <= k; c++) { const t0 = (c + .30 + .22 * casa(c, 91)) * C, dois = casa(c, 94) > -.1 ? 2 : 1, lado0 = (c & 1) ? 1 : -1; for (let j = 0; j < dois; j++) { const u = x - t0 - .95 * j; if (u > 0 && u < .86) o += (j ? -lado0 : lado0) * (j ? .8 : 1) * (.92 + .08 * casa(c * 2 + j, 95)) * (u < .25 ? suave(u / .25) : 1 - suave((u - .25) / .61)); } } return o * parado; };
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
    for (let q = 0; q < MOLES.length; q++) { const b = I[MOLES[q]]; lv[b * 3 + 1] = lim(segue(s, q + 15, -ay * .0008, 5.5, .30, dt), -.015, .015); pendura(s, b); }
    // (the hide of the flank is drawn after the stifle, some thirty-five thousandths of a second late: the fold opens and closes as cloth does)
    for (let l = 0; l < 2; l++) { const c = PERNAS[l].b[2], k = I[l ? 'flancoD' : 'flancoE'] * 3; onde(s, c, c); const y1 = s.p[1], z1 = s.p[2]; onde(s, I.lombar2, c); lv[k + 1] = segue(s, 66 + l, (y1 - s.p[1]) * .26, 8.5, 1, dt); lv[k + 2] = segue(s, 68 + l, (z1 - s.p[2]) * .26, 8.5, 1, dt); }
    for (let q = 0; q < QUIETOS.length; q++) pendura(s, I[QUIETOS[q]]);
    // ears: each by itself; back a little at speed. lids. nostrils and the lips' end
    // (faster than a trot they are laid back in the head's own frame, whichever way each is turned, and spread a little: laid back in its own frame an ear that listens to the side leans in over the poll, where the forelock goes by)
    const vira1 = lim(desigual(T_ / 1.7, 51) * 2.6 - .6, -1, 1), vira2 = lim(desigual(T_ / 2.1, 52) * 2.6 - .4, -1, 1), sust = max(0, desigual(T_ / .22, 53) - .72) * 1.6 * (desigual(T_ / 2.6, 54) > .1 ? 1 : 0), tr = lim(v / 9, 0, 1), e1 = segue(s, 19, (vira1 > .35 ? 70 : 8 * vira1) * G + sust, 3.4, .6, dt), e2 = segue(s, 20, (vira2 > .55 ? -62 : 8 * vira2) * G, 3.4, .6, dt), q1 = segue(s, 21, -ay * .006, 5, .3, dt);
    const oe = I.orelhaE1 * 3, od = I.orelhaD1 * 3, vg = suave((v - 3.8) / 3.2), tras = -26 * G * tr; an[oe + 1] = e1; an[od + 1] = e2; an[oe] = tras * (1 - vg) - abs(e1) * .10 + q1; an[od] = tras * (1 - vg) - abs(e2) * .10 + q1; an[oe + 3] = q1 * .9; an[od + 3] = q1 * .9;
    { const q = frac(T_ / 4.3 + .3 * casa(floor(T_ / 4.3), 61)), k = q * 4.3; a[2] = k < .30 ? sin(PI * k / .30) : 0; a[3] = a[2]; } { const C = 7.3, c = floor(T_ / C), u = (T_ - (c + .45 + .4 * casa(c, 63)) * C) / .26; a[13] = u > 0 && u < 1 ? s.parado * sin(PI * u) * sin(PI2 * u * 3) : 0; } an[I.mandibula * 3] = 0; an[I.focinho * 3] = -a[1] * 1.5 * G; for (let k = 12; k < 22; k++) { const ore = k * 3 === oe || k * 3 === od; PENDE[0] = ore ? tras * vg : 0; PENDE[1] = ore ? (k * 3 === oe ? -9 : 9) * G * vg : 0; pendura(s, k); } PENDE[0] = 0;
    // (the upper lid turns about the globe, down across the opening, from one corner of the eye to the other: that is a blink)
    for (let l = 0; l < 2; l++) {
      const g = a[2 + l] * PISCA; if (g < 1e-4) continue; const b = l ? I.palpebraD : I.palpebraE, sx = l ? -1 : 1, sg = sin(g), cg = cos(g) - 1, L = s.L, R = s.R, F = I.cabeca * 9, i = b * 9, j = b * 3, x = CAB[j], y = CAB[j + 1], z = CAB[j + 2]; L[0] = 1 + cg; L[1] = sg * sx * SOBE[0]; L[2] = sg * sx * SOBE[1]; L[3] = -L[1]; L[4] = 1 + cg * SOBE[0] * SOBE[0]; L[5] = cg * SOBE[0] * SOBE[1]; L[6] = -L[2]; L[7] = L[5]; L[8] = 1 + cg * SOBE[1] * SOBE[1];
      for (let r = 0; r < 3; r++) { const A0 = R[F + r * 3], A1 = R[F + r * 3 + 1], A2 = R[F + r * 3 + 2]; for (let c = 0; c < 3; c++) R[i + r * 3 + c] = A0 * L[c] + A1 * L[3 + c] + A2 * L[6 + c]; s.t[j + r] += (A0 - R[i + r * 3]) * x + (A1 - R[i + r * 3 + 1]) * y + (A2 - R[i + r * 3 + 2]) * z; }
    }
    // the mane. Each place of the crest has its hair in two reaches; on the right it lies on the neck's side, and what falls to the left lies on the other
    const RR = s.R, hq = s.hq, hp = s.hp, brisa = .34, ag = .30 + .05 * v;  // (a breath of air even in a closed yard; the way's own wind comes in gusts, quicker the faster it goes)
    for (let i = 0; i < 4; i++) {
      const C = CRINA[i], c = CAD[i + 1], o = c.a * 3, f = I[C[0]], F = f * 9, N3 = MANE[i], m = leva(s, f, C[1], C[2], C[3]), hx = m[0], hy = m[1], hz = m[2]; for (let e = 0; e < 3; e++) { PLANO[e] = RR[F + e * 3] * N3[0] + RR[F + e * 3 + 1] * N3[1] + RR[F + e * 3 + 2] * N3[2]; const w = RR[F + e * 3] * N3[3] + RR[F + e * 3 + 1] * N3[4] + RR[F + e * 3 + 2] * N3[5]; hq[o + 3 + e] = w; hq[o + 6 + e] = w; } PLANO[3] = 0;
      const solta = v * (.055 + .13 * sopro(T_, 110 + i, ag * 3.1)) + brisa * .6 * sopro(T_, 120 + i, .5); AR[0] = PLANO[0] * solta + brisa * sopro(T_, 105, .37); AR[1] = PLANO[1] * solta + .05 * v * sopro(T_, 114 + i, ag * 2.6); AR[2] = PLANO[2] * solta + .16 * v * (1 + .35 * sopro(T_, 130 + i, ag * 1.7)) + brisa * sopro(T_, 106, .31); PREGA[0] = hx; PREGA[1] = hy; PREGA[2] = hz; cai(s, c, dt);
      const l1 = c.l[0], l = l1 + c.l[1]; const X = (hp[o + 3] - hp[o]) / l1, Y = (hp[o + 4] - hp[o + 1]) / l1, Z = (hp[o + 5] - hp[o + 2]) / l1, x2 = hp[o + 6] - hp[o], y2 = hp[o + 7] - hp[o + 1], z2 = hp[o + 8] - hp[o + 2], n2 = sqrt(x2 * x2 + y2 * y2 + z2 * z2); SETA[0] = N3[3]; SETA[1] = N3[4]; SETA[2] = N3[5]; SETA[6] = hx; SETA[7] = hy; SETA[8] = hz; if (i < 3) { SETA[3] = X; SETA[4] = Y; SETA[5] = Z; aponta(s, I.crina1 + i, f); } SETA[3] = x2 / n2; SETA[4] = y2 / n2; SETA[5] = z2 / n2; aponta(s, i < 3 ? I.crina4 + i : I.crinaE, f);
    }
    // the forelock: on the brow while the way is slow; the wind of the gallop puts it back over the poll, between the ears, in a low arch (its first reach does not go the whole way over)
    {
      const vai = suave((v / 11 - .52) / .36), deita = 3.50 * segue(s, 36, vai, 1.1, 1, dt), c = CAD[5], o = c.a * 3, f = I.cabeca, F = f * 9, b1 = I.topete1, b2 = I.topete2, m = onde(s, f, b1), hx = m[0], hy = m[1], hz = m[2]; for (let e = 0; e < 3; e++) { const w = RR[F + e * 3 + 1] * HD[0] + RR[F + e * 3 + 2] * HD[1]; PLANO[e] = RR[F + e * 3 + 1] * HN[0] + RR[F + e * 3 + 2] * HN[1]; PLANO[4 + e] = RR[F + e * 3 + 1] * .98 - RR[F + e * 3 + 2] * .20; hq[o + 3 + e] = w * cos(deita * .80) + PLANO[e] * sin(deita * .80); hq[o + 6 + e] = w * cos(deita) + PLANO[e] * sin(deita); } PLANO[3] = -.012; PLANO[7] = -.010;
      AR[0] = .10 * v * sopro(T_, 141, ag * 2.2) + brisa * sopro(T_, 105, .37); AR[1] = .08 * v * sopro(T_, 142, ag * 2.7); AR[2] = .10 * v * sopro(T_, 143, ag * 1.9) + brisa * sopro(T_, 106, .31); PREGA[0] = hx; PREGA[1] = hy; PREGA[2] = hz; cai(s, c, dt);
      let x0 = hx, y0 = hy, z0 = hz; for (let k = 0; k < 2; k++) {
        const e = o + 3 + k * 3, l = c.l[k], X = (hp[e] - hp[e - 3]) / l, Y = (hp[e + 1] - hp[e - 2]) / l, Z = (hp[e + 2] - hp[e - 1]) / l, x = RR[F] * X + RR[F + 3] * Y + RR[F + 6] * Z, y = RR[F + 1] * X + RR[F + 4] * Y + RR[F + 7] * Z, z = RR[F + 2] * X + RR[F + 5] * Y + RR[F + 8] * Z; let g = atan2(y * HN[0] + z * HN[1], y * HD[0] + z * HD[1]); if (g < -1.2) g += PI2; const lado = Math.asin(lim(x, -.95, .95));  // (told in the head: how far it has gone up and over, how far to a side)
        const cg = cos(g), sg = sin(g), cl = cos(lado), sl = sin(lado), W3 = VELHO, a1 = HN[0] * sl, a2 = HN[1] * sl; W3[9] = cl; W3[10] = a2; W3[11] = -a1; W3[12] = -a2; W3[13] = cl + HN[0] * HN[0] * (1 - cl); W3[14] = HN[0] * HN[1] * (1 - cl); W3[15] = a1; W3[16] = W3[14]; W3[17] = cl + HN[1] * HN[1] * (1 - cl);  // (first the lean to a side, about the brow's own normal; then the pitch)
        const R = s.R, i = (k ? b2 : b1) * 9, L = s.L; for (let c3 = 0; c3 < 3; c3++) { const A0 = W3[9 + c3], A1 = W3[12 + c3], A2 = W3[15 + c3]; L[c3] = A0; L[3 + c3] = cg * A1 + sg * A2; L[6 + c3] = -sg * A1 + cg * A2; }
        for (let r = 0; r < 3; r++) for (let c3 = 0; c3 < 3; c3++) R[i + r * 3 + c3] = R[F + r * 3] * L[c3] + R[F + r * 3 + 1] * L[3 + c3] + R[F + r * 3 + 2] * L[6 + c3]; const j = i / 3; s.t[j] = x0 - (R[i] * CAB[j] + R[i + 1] * CAB[j + 1] + R[i + 2] * CAB[j + 2]); s.t[j + 1] = y0 - (R[i + 3] * CAB[j] + R[i + 4] * CAB[j + 1] + R[i + 5] * CAB[j + 2]); s.t[j + 2] = z0 - (R[i + 6] * CAB[j] + R[i + 7] * CAB[j + 1] + R[i + 8] * CAB[j + 2]); if (!k) { const m = onde(s, b1, b2); x0 = m[0]; y0 = m[1]; z0 = m[2]; }
      }
    }
    // the tail. The dock is lifted, more the faster it goes, and arches; the hair falls from it, comes late behind the croup, and is thrown up and down by the horse's own leaps
    // (standing it hangs quiet; every six to fourteen seconds one stroke, or two, the sides by turns: the dock goes up and to the side in a quarter of a second and the hair after it, as a lash, round the haunch)
    leva(s, I.bacia, 0, 1.34, -.66); const cy = s.p[1]; if (zero) s.mx[40] = cy; const mola = lim((segue(s, 40, cy, .6, 1, dt) - cy) * 3.0, -.34, .34);  // (it is a live thing: it holds its own height while the croup leaps under it)
    const ib = I.bacia, IB = ib * 9, leme = .8 * atan2(RR[IB + 7], RR[IB + 4]), rb = CAD[0], ro = rb.a * 3;  // (the dock holds itself against the pelvis's swing, or the tail would be thrown up and down like a plank)
    for (let i = 0; i < 6; i++) {
      const ab = abana(T_ - .035 * i, s.parado), te = RUMO[i] + rabo * ERGUE_R[i] + abs(ab) * ABX[i] - leme + (i < 2 ? mola : 0), be = ab * ABZ[i] + (W[0] * .035 + W[1] * .055 + W[2] * .04) * vivo * sin(PI2 * (f - .05 - .03 * i)) * (i < 3 ? 1 : 0), cb = cos(be), x = sin(be), y = -cos(te) * cb, z = -sin(te) * cb, e = ro + 3 + i * 3; for (let r = 0; r < 3; r++) hq[e + r] = RR[IB + r * 3] * x + RR[IB + r * 3 + 1] * y + RR[IB + r * 3 + 2] * z;
    }
    { const m = leva(s, ib, 0, RABO[0][0], RABO[0][1]), hx = m[0], hy = m[1], hz = m[2]; let k = 0; for (let l = 0; l < 2; l++) { const sx = l ? -1 : 1; for (let j = 0; j < PERTO.length; j++) { const c = PERTO[j]; for (let e = 0; e < 2; e++) { const q = c[e], m = leva(s, I[q[0]] + (q[4] ? l : 0) * PASSO_P, q[1] * sx, q[2], q[3]); REDONDO[k + e * 3] = m[0] - hx; REDONDO[k + e * 3 + 1] = m[1] - hy; REDONDO[k + e * 3 + 2] = m[2] - hz; } REDONDO[k + 6] = c[2]; REDONDO[k + 7] = c[3]; k += 8; } }
      AR[0] = v * .15 * sopro(T_, 97, ag * 1.6) + brisa * sopro(T_, 105, .37); AR[1] = v * .09 * sopro(T_, 98, ag * 1.9); AR[2] = v * (.12 + .06 * sopro(T_, 99, ag * 1.3)) + brisa * sopro(T_, 106, .31); PREGA[0] = hx; PREGA[1] = hy; PREGA[2] = hz; cai(s, rb, dt); }
    for (let i = 0, ant = ib; i < 6; i++) { const e = ro + 3 + i * 3, l = rb.l[i], b = I.cauda1 + i; SETA[0] = 0; SETA[1] = (RABO[i + 1][0] - RABO[i][0]) / l; SETA[2] = (RABO[i + 1][1] - RABO[i][1]) / l; for (let k = 0; k < 3; k++) { SETA[3 + k] = (hp[e + k] - hp[e + k - 3]) / l; SETA[6 + k] = hp[e + k - 3]; } aponta(s, b, ant); ant = b; }
    // what each lock does by itself: the wind of the way opens the mass, and a wave runs down it, quicker and wider the faster the horse goes; standing, hardly a breath
    { const abre = suave((v - 2.4) / 7.6), anda = .10 + .42 * suave(v / 3.6) + .48 * abre, r = .35 + .25 * v; s.fio = (s.fio + PI2 * r * dt) % PI2; s.fio2 = (s.fio2 + PI2 * r * .83 * dt) % PI2; a[14] = abre * (.85 + .22 * sopro(T_, 151, ag * 1.4)) + .28 * anda; a[15] = anda * cos(s.fio); a[16] = anda * sin(s.fio); a[17] = abre * (.80 + .25 * sopro(T_, 152, ag * 1.8)) + .28 * anda; a[18] = anda * cos(s.fio2); a[19] = anda * sin(s.fio2); }
    // the work of the masses: full while the leg bears and pushes, flat while it hangs
    for (let l = 0; l < 2; l++) {
      const h = s.rel[l], d = s.rel[2 + l], forca = (.35 + .35 * W[1] + .65 * W[2]) * vivo;
      a[4 + l] = segue(s, 52 + l, d > 1 ? forca * sin(PI * lim((d - 1) * 1.5, 0, 1)) : .25 * forca * carga(d), 6, .7, dt); a[6 + l] = segue(s, 54 + l, forca * carga(d) + .10 * s.parado, 7, .6, dt); a[8 + l] = segue(s, 56 + l, forca * carga(h) + .10 * s.parado, 6, .6, dt); a[10 + l] = segue(s, 58 + l, forca * carga(min(h * 1.0, 2)) * (h > .4 ? 1 : .7), 7, .6, dt);
    }
  }
  const RUMO = RABO.slice(1).map((c, i) => atan2(RABO[i][1] - c[1], RABO[i][0] - c[0])), ERGUE_R = [.80, 1.50, 1.05, 0, 0, 0], ABX = [.42, .28, -.05, 0, 0, 0], ABZ = [.82, .98, 1.02, 0, 0, 0];  // (how far each link of the tail points back from straight down; how much of that is added as it is carried; the stroke: up and to the side, and its end forward, round the haunch)
  const PASSO_P = I.tibiaD - I.tibiaE, PERTO = [[['bacia', .095, 1.25, -.620, 0], ['tibiaE', .130, .90, -.545, 1], .125, .105], [['tibiaE', .130, .90, -.545, 1], ['canelaTE', .118, .565, -.668, 1], .100, .046], [['canelaTE', .118, .565, -.668, 1], ['canelaTE', .118, .20, -.655, 1], .046, .036]];  // (what the tail may meet, on each side: the haunch, the shin, the cannon; its two ends and how thick it is at each)
  const MANE = CRINA.map(c => { const b = c[4] * G, l = c[1] < 0 ? -1 : 1, n = [l * cos(b), sin(abs(b)) * c[6], -sin(abs(b)) * c[5]], d = [n[1] * n[0], -1 + n[1] * n[1], n[1] * n[2]], m = sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); return f64(n[0], n[1], n[2], d[0] / m, d[1] / m, d[2] / m); });  // (the neck's side at each place, and how hair hangs on it when all is still)
  const PISCA = 70 * G, SOBE = [-.530 * HD[0] + .848 * HN[0], -.530 * HD[1] + .848 * HN[1]];  // (how far a lid goes to shut the eye; the way up across the opening, as cavalo.py has it: OE2)
  const MOLES = ['coxaE', 'coxaD', 'ombroE', 'ombroD'], QUIETOS = ['papada', 'corcova', 'ubere', 'flancoE', 'flancoD', 'sela', 'arreio'];

  /** The place and the turn (a quaternion x, y, z, w) of every bone, seven numbers each, into `out`: what a page wants. */
  function ossos(s, out) { const R = s.R; for (let b = 0, o = 0; b < N; b++, o += 7) { const i = b * 9, m = onde(s, b, b); out[o] = m[0]; out[o + 1] = m[1]; out[o + 2] = m[2]; const a = R[i], e = R[i + 4], c = R[i + 8], w = sqrt(max(0, 1 + a + e + c)) / 2, x = sqrt(max(0, 1 + a - e - c)) / 2, y = sqrt(max(0, 1 - a + e - c)) / 2, z = sqrt(max(0, 1 - a - e + c)) / 2; out[o + 3] = R[i + 7] < R[i + 5] ? -x : x; out[o + 4] = R[i + 2] < R[i + 6] ? -y : y; out[o + 5] = R[i + 3] < R[i + 1] ? -z : z; out[o + 6] = w; } return out; }
  return { cria, anda, ossos, leva, N, NOMES, I, PAI, CAB, ANDARES, AJUSTES, JUNTAS, PERNAS, ARTIC: A, desigual, PRUMO, ar, ar7 };
});
